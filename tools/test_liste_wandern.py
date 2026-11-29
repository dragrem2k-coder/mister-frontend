#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Spieleliste wandert ohne Vollbild (Build 358).

NUTZERWUNSCH: "alles soll fluessig und gut laufen".

DER BEFUND (Bench 28, Abschnitt L und B): haelt man in einer langen
Liste die Taste, wandert ab dem Listenrand das Fenster mit - und dann
lehnt der leichte Pfad ab, es laeuft der Aufbau ueber
_draw_page_items_impl(). Der nimmt zwar den schnellen Weg (kein
clear()), schickte am Ende aber JEDES Mal das ganze Bild hinaus: 7,91 MB
auf 1080p. Seit Build 358 gehen dort nur Kopf, Listenblock, Fusszeile
und - wenn gezeichnet - das Panel hinaus.

EIN RECHTECK-FLIP IST DIE RISKANTESTE ART VON OPTIMIERUNG in diesem
Frontend: was er zu wenig kopiert, bleibt als Rest des vorigen Bildes
auf dem Schirm (Build 80, 122, 125, 128). Deshalb prueft dieser Test
nicht die Rechtecke, sondern den SCHIRM (fb.mm):

  1. Nach JEDEM Schritt ist der Schirm gleich dem Puffer - durch die
     ganze Liste, runter und wieder hoch, auf 1080p, 720p, der Roehre
     (320x240) und hochkant.
  2. Und gleich einem vollen Aufbau an derselben Stelle (Vergleich mit
     einer zweiten Instanz, die jedes Mal ganz neu zeichnet).
  3. Mit Meldung in der Fusszeile, ohne Cover-Spalte, mit
     ausgelassenem Panel (Taste gehalten, "Cover beim Scrollen" aus).
  4. Beim Wandern kein Vollbild, und es geht wirklich weniger hinaus.
  5. Suche aktiv oder Rechteck-Flip abgeschaltet: das ganze Bild, wie
     bisher.
  6. GEGENPROBE: fehlt der Listenblock in den Rechtecken, wird der
     Vergleich rot.
  7. Der Bench misst das Wandern (Abschnitt U).

Nebenbei gefunden und behoben (Test 1 und 3 vergleichen nach JEDEM
Schritt, auch im leichten Pfad): die Panel-Flaeche des leichten Pfads
endete an der Spalte statt an der Karte (hochkant 6 Bildzeilen oben),
und waehrend einer Meldung wurde die Fusszeile nicht aufgefrischt (der
Kartenschatten blieb im Puffer).

Ausfuehren:
    python3 tools/test_liste_wandern.py
"""
import os
import shutil
import struct
import sys
import tempfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

if not os.environ.get("DRAGEND_LIB"):
    for _k in (os.path.join(_REPO, "frontend", "c", "libdragend_x86.so"),
               os.path.join(_REPO, "frontend", "libdragend_x86.so")):
        if os.path.exists(_k):
            os.environ["DRAGEND_LIB"] = _k
            break

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as A                                       # noqa: E402
import fe.settings as S                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="liste_wandern_")
BASIS = os.path.join(TMP, "art")
os.makedirs(os.path.join(BASIS, "SNES"))
TITEL = (["Spiel %03d" % i for i in range(30)]
         + ["Ein ausgesprochen langer Spieltitel Nummer %03d mit Anhang" % i
            for i in range(30, 60)]
         + ["S%d" % i for i in range(60, 90)])


def cover(pfad, w, h, nr):
    punkt = bytes(((nr * 37) % 256, (nr * 91) % 256, (nr * 53) % 256, 255))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h)
                + zlib.compress(punkt * (w * h), 1))


# Jedes dritte Spiel ohne Cover - dann steht der Platzhalter da, und das
# Panel nimmt einen anderen Weg.
for i, t in enumerate(TITEL):
    if i % 3:
        cover(os.path.join(BASIS, "SNES", t + ".art"), 400, 533, i)

fm.ART_BASE = A.ART_BASE = BASIS
fm.ART_HD = A.ART_HD = BASIS
A._art_index_cache.clear()
A.THUMB_CACHE_DIR = os.path.join(TMP, "tc")
os.makedirs(A.THUMB_CACHE_DIR)
fm.SYSART_BASE = A.SYSART_BASE = os.path.join(_REPO, "frontend", "sysart")
S.PULSE_EFFECT_DISABLED_FLAG = os.path.join(TMP, "kein_puls")
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()


def spieleliste(breite, hoehe, titel=TITEL, syskey="SNES"):
    H._zwischenspeicher_leeren()
    H.set_screen(breite, hoehe)
    f = H.make_frontend(page=1)
    fm.ART.auslagern = None
    f.lader.beenden()
    n_, node, _k = f.cats[f.cat_i]
    f.cats[f.cat_i] = (n_, node, syskey)
    node["items"] = [(t, "game", ("/f/%d.sfc" % i, ".sfc", syskey, None,
                                  None))
                     for i, t in enumerate(titel)]
    node.pop("_display_items_cache", None)
    f.ansicht_setzen("liste")
    # Warm: alle Miniaturen in den RAM, damit kein Schritt an einem
    # nachgeladenen Cover haengt.
    for i in range(len(titel)):
        f.item_i = i
        f._force_full_redraw = True
        f.draw()
    f.item_i = 0
    f.scroll = 0
    f._force_full_redraw = True
    f.draw()
    return f


def schritt(f, ziel, message=None):
    alt = f.item_i
    f.item_i = ziel
    gen = f.fb.full_redraw_gen
    f._wander_flip = False
    if not f._draw_navigate_items(alt):
        f.draw(message=message)
    return f.fb.full_redraw_gen != gen


def gang(label, f, ref, ziele, message=None, mit_ref=True):
    """Schritt fuer Schritt; nach jedem: Schirm == Puffer, und (mit_ref)
    Schirm == voller Aufbau derselben Stelle in der zweiten Instanz."""
    ungleich_puffer, ungleich_voll = [], []
    gewandert = vollbilder = rechteck = 0
    if message:
        # Die Meldung steht schon, bevor gescrollt wird - so wie im
        # Betrieb. (Bis Build 359 setzte sie erst der erste Schritt:
        # das Frontend liess ein schon eingeloestes _force_full_redraw
        # stehen, der leichte Pfad lehnte deshalb einmal ab, und der
        # volle Aufbau bekam die Meldung. Seit Build 360 wird das
        # Verlangen beim Aufbau eingeloest.)
        f.draw(message=message)
    for z in ziele:
        alt_scroll = f.scroll
        if schritt(f, z, message):
            vollbilder += 1
        if f.scroll != alt_scroll:
            gewandert += 1
            if getattr(f, "_wander_flip", False):
                rechteck += 1
        if bytes(f.fb.mm) != bytes(f.fb.buf):
            ungleich_puffer.append(z)
        if mit_ref:
            ref.item_i = z
            ref.scroll = f.scroll
            ref._force_full_redraw = True
            ref.draw(message=message)
            if bytes(ref.fb.mm) != bytes(f.fb.mm):
                ungleich_voll.append(z)
    check("%s: Schirm = Puffer nach jedem Schritt" % label,
          not ungleich_puffer, "abweichend bei %s" % ungleich_puffer[:6])
    if mit_ref:
        check("%s: Schirm = voller Aufbau nach jedem Schritt" % label,
              not ungleich_voll, "abweichend bei %s" % ungleich_voll[:6])
    check("%s: das Fenster ist gewandert, ueber Rechtecke" % label,
          gewandert >= 10 and rechteck == gewandert,
          "%d gewandert, %d mit Rechtecken" % (gewandert, rechteck))
    check("%s: kein Vollbild" % label, vollbilder == 0, vollbilder)
    return gewandert


N = len(TITEL)
RUNTER = list(range(1, N))
HOCH = list(range(N - 2, -1, -1))

try:
    # -------------------------------------------------------------------
    print("Test 1 und 2: durch die ganze Liste, runter und hoch")
    # -------------------------------------------------------------------
    for b, h in ((1920, 1080), (1280, 720), (320, 240), (1080, 1920)):
        f = spieleliste(b, h)
        ref = spieleliste(b, h)
        gang("%dx%d runter" % (b, h), f, ref, RUNTER)
        gang("%dx%d hoch" % (b, h), f, ref, HOCH)

    # -------------------------------------------------------------------
    print()
    print("Test 3: Meldung, keine Cover-Spalte, Panel ausgelassen")
    # -------------------------------------------------------------------
    f = spieleliste(1920, 1080)
    ref = spieleliste(1920, 1080)
    gang("mit Meldung", f, ref, list(range(1, 40)), message="Eine Meldung")
    ohne = ["Ordner %02d" % i for i in range(60)]
    f = spieleliste(1920, 1080, ohne, syskey=None)
    ref = spieleliste(1920, 1080, ohne, syskey=None)
    _ohne_art = not f.hat_artspalte(f._display_items(), None)
    gang("ohne Cover-Spalte (%s)" % ("keine" if _ohne_art else "mit"),
         f, ref, list(range(1, 59)))
    # Taste gehalten, "Cover beim Scrollen" aus: das Panel wird beim
    # Wandern ausgelassen und bleibt stehen - Puffer und Schirm zeigen
    # dann beide das alte Cover; ein voller Aufbau zeigte das neue,
    # deshalb hier nur der Vergleich mit dem Puffer.
    f = spieleliste(1920, 1080)
    _alt_skip = f._scroll_skip_vsync
    f._scroll_skip_vsync = lambda: True
    _alt_sofort = fm.cover_sofort_enabled
    fm.cover_sofort_enabled = lambda: False
    try:
        gang("Panel ausgelassen", f, None, list(range(1, 50)), mit_ref=False)
    finally:
        f._scroll_skip_vsync = _alt_skip
        fm.cover_sofort_enabled = _alt_sofort

    # -------------------------------------------------------------------
    print()
    print("Test 4: es geht wirklich weniger hinaus")
    # -------------------------------------------------------------------
    f = spieleliste(1920, 1080)
    gezaehlt = []
    echt = f.fb.flip_rechtecke

    def zaehl(rs, skip_vsync=False):
        rs = list(rs)
        n = echt(rs, skip_vsync=skip_vsync)
        gezaehlt.append(n)
        return n
    f.fb.flip_rechtecke = zaehl
    for z in range(1, 50):
        alt_scroll = f.scroll
        del gezaehlt[:]
        schritt(f, z)
        if f.scroll != alt_scroll:
            break
    f.fb.flip_rechtecke = echt
    voll = f.fb.size
    check("beim Wandern: Rechtecke statt %.2f MB" % (voll / 1048576.0),
          gezaehlt and 0 < sum(gezaehlt) < voll,
          "%.2f MB" % (sum(gezaehlt) / 1048576.0 if gezaehlt else 0))
    f = spieleliste(1920, 1080)
    f._scroll_skip_vsync = lambda: True
    fm.cover_sofort_enabled = lambda: False
    f.fb.flip_rechtecke = zaehl
    try:
        for z in range(1, 50):
            alt_scroll = f.scroll
            del gezaehlt[:]
            schritt(f, z)
            if f.scroll != alt_scroll:
                break
    finally:
        f.fb.flip_rechtecke = echt
        fm.cover_sofort_enabled = _alt_sofort
    check("Panel ausgelassen: unter 70 %% des Bildes",
          gezaehlt and sum(gezaehlt) < 0.7 * voll,
          "%.2f MB" % (sum(gezaehlt) / 1048576.0 if gezaehlt else 0))

    # -------------------------------------------------------------------
    print()
    print("Test 5: Suche und abgeschalteter Rechteck-Flip - ganzes Bild")
    # -------------------------------------------------------------------
    f = spieleliste(1920, 1080)
    f._search_mode = True
    f._search_query = ""
    vollbild = []
    echt_voll = f.fb.flip

    def voll_zaehl(skip_vsync=False):
        vollbild.append(1)
        return echt_voll(skip_vsync)
    f.fb.flip = voll_zaehl
    for z in range(1, 40):
        schritt(f, z)
    f.fb.flip = echt_voll
    check("Suche aktiv: beim Wandern das ganze Bild",
          len(vollbild) >= 10 and not f._wander_flip, len(vollbild))
    check("Suche aktiv: Schirm = Puffer", bytes(f.fb.mm) == bytes(f.fb.buf))
    f._search_mode = False
    _flag = os.path.join(TMP, "rechteck_flip_aus")
    _alt_flag = S.RECHTECK_FLIP_AUS_FLAG
    S.RECHTECK_FLIP_AUS_FLAG = _flag
    open(_flag, "w").close()
    H._zwischenspeicher_leeren()
    try:
        f = spieleliste(1920, 1080)
        del vollbild[:]
        echt_voll = f.fb.flip
        f.fb.flip = voll_zaehl
        for z in range(1, 40):
            schritt(f, z)
        f.fb.flip = echt_voll
        check("Rechteck-Flip aus: beim Wandern das ganze Bild",
              len(vollbild) >= 10 and not f._wander_flip, len(vollbild))
    finally:
        S.RECHTECK_FLIP_AUS_FLAG = _alt_flag
        os.unlink(_flag)
        H._zwischenspeicher_leeren()

    # Die Bedingungen einzeln, ohne den Umweg ueber einen Schritt:
    f = spieleliste(1920, 1080)
    _L = f.layout_items(True)
    f._search_mode = True
    check("_wander_rechtecke(): bei aktiver Suche None",
          f._wander_rechtecke(_L, True, None, f.items_visible) is None)
    f._search_mode = False
    check("_wander_rechtecke(): sonst Rechtecke",
          bool(f._wander_rechtecke(_L, True, None, f.items_visible)))
    # Nach einem VOLLEN Aufbau (clear) muss der ganze Schirm neu sein -
    # auch dort, wo die Rechtecke nicht hinreichen. Dafuer steht vorher
    # Unsinn auf dem Schirm (ganz links, ganz rechts, zwischen Liste und
    # Fusszeile).
    for _x, _y in ((2, 300), (f.fb.width - 3, 300), (2, 900)):
        _o = _y * f.fb.stride + _x * 4
        f.fb.mm[_o:_o + 4] = b"\x12\x34\x56\x78"
    f._force_full_redraw = True
    f.draw()
    check("nach einem vollen Aufbau: der ganze Schirm = Puffer",
          bytes(f.fb.mm) == bytes(f.fb.buf))
    # Ohne Verlangen, aber mit neuem Hintergrund (full_redraw_gen weiter,
    # wie beim Wischen der Konsole): clear(), also das ganze Bild.
    for _x, _y in ((2, 300), (f.fb.width - 3, 300), (2, 900)):
        _o = _y * f.fb.stride + _x * 4
        f.fb.mm[_o:_o + 4] = b"\x12\x34\x56\x78"
    f._force_full_redraw = False
    f._voll_flip_faellig = False
    f.fb.full_redraw_gen += 1
    f.draw()
    check("nach neuem Hintergrund (clear): der ganze Schirm = Puffer",
          bytes(f.fb.mm) == bytes(f.fb.buf) and not f._wander_flip)
    # Dasselbe, wenn der verlangte Aufbau in einen Wanderschritt faellt
    # (der leichte Pfad verbraucht das Verlangen und lehnt ab).
    for z in range(1, 60):
        alt_scroll = f.scroll
        schritt(f, z)
        if f.scroll != alt_scroll:
            break
    for _x, _y in ((2, 300), (f.fb.width - 3, 300), (2, 900)):
        _o = _y * f.fb.stride + _x * 4
        f.fb.mm[_o:_o + 4] = b"\x12\x34\x56\x78"
    f._force_full_redraw = True
    schritt(f, f.item_i + 1)
    check("verlangter Aufbau beim Wandern: ganzes Bild, Schirm = Puffer",
          not f._wander_flip and bytes(f.fb.mm) == bytes(f.fb.buf))
    schritt(f, f.item_i + 1)
    check("... und der Schritt danach wieder ueber Rechtecke",
          f._wander_flip)
    # Die Flaeche des Panels im leichten Pfad: die ganze KARTE (sie ragt
    # ART_CARD_PAD*s ueber die Spalte, dazu 3*s Schatten).
    for b_, h_ in ((1920, 1080), (1080, 1920)):
        f = spieleliste(b_, h_)
        _L = f.layout_items(True)
        s_ = _L["s"]
        f._flip_spuren = []
        f.item_i = 1
        f._art_panel_aktualisieren(f.view, f.view.get("syskey"), 1, _L)
        sp = f._flip_spuren
        f._flip_spuren = None
        ax0 = fm.art_spalte_x0(_L["list_right"], h_, s_)
        ay0 = _L["oy"]
        aw = (f.fb.width - _L["ox"]) - ax0
        ah = fm.art_spalte_h(aw, ay0, _L["footer_y"], s_, f.fb.width, h_)
        kx0 = ax0 - fm.ART_CARD_PAD * s_
        ky0 = ay0 - fm.ART_CARD_PAD * s_
        kx1 = min(f.fb.width, ax0 + aw + fm.ART_CARD_PAD * s_ + 3 * s_)
        ky1 = min(f.fb.height, ay0 + ah + fm.ART_CARD_PAD * s_ + 3 * s_)
        gross = [r for r in sp if r[2] > aw]
        check("%dx%d: leichter Pfad meldet die ganze Karte samt Schatten"
              % (b_, h_),
              any(r[0] <= kx0 and r[1] <= ky0 and r[0] + r[2] >= kx1
                  and r[1] + r[3] >= ky1 for r in gross), (sp, (kx0, ky0, kx1, ky1)))

    # -------------------------------------------------------------------
    print()
    print("Test 6: GEGENPROBE - ein fehlender Listenblock faellt auf")
    # -------------------------------------------------------------------
    f = spieleliste(1920, 1080)
    echt_r = f._wander_rechtecke

    def ohne_block(*a, **k):
        r = echt_r(*a, **k)
        return [r[0]] + r[2:] if r else r
    f._wander_rechtecke = ohne_block
    abw = 0
    for z in range(1, 40):
        schritt(f, z)
        if bytes(f.fb.mm) != bytes(f.fb.buf):
            abw += 1
    check("ohne Listenblock: der Vergleich wird rot", abw > 0, abw)
    fq = open(fm.__file__, encoding="utf-8").read()
    check("der volle Weg bleibt der Rueckfall",
          "if _wander:\n                fb.flip_rechtecke(_wander" in fq
          and "            else:\n                fb.flip(skip_vsync=_skip_vsync)"
          in fq)

    # -------------------------------------------------------------------
    print()
    print("Test 7: der Bench misst es (Abschnitt U, Bench 29)")
    # -------------------------------------------------------------------
    import fe.bench as B
    check("Bench-Nummer 29", B.BENCH_VERSION >= 29, B.BENCH_VERSION)
    f = spieleliste(1920, 1080)
    zeilen = []
    B._abschnitt_u(zeilen.append, f, S, A, fm)
    liste = [z for z in zeilen if z.strip().startswith("liste ")]
    check("U misst die Listenansicht", len(liste) == 1, zeilen[:8])
    if liste:
        teile = liste[0].split()
        check("U: beim Wandern kein Vollbild in der Liste",
              "0/40" in teile, liste[0])
    lauf = open(B.__file__, encoding="utf-8").read()
    _l = lauf[lauf.index("def lauf("):]
    check("U laeuft nach Q und vor R",
          _l.find("_abschnitt_q(") < _l.find("_abschnitt_u(")
          < _l.find("_abschnitt_r("))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
