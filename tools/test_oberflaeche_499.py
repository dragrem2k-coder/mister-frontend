#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 499: Menue als Kacheln, Erfolge als Abzeichen, eckige Hauptseite und
durchsichtige Flaechen auf dem eigenen Hintergrundbild.

  1. Ohne Hintergrundbild aendert das Glas keinen Bildpunkt.
  2. Mit Bild ist jeder schnelle Schritt bitgenau wie ein voller Aufbau.
  3. Was das Glas soll: kein Kasten hinter der Schrift, Rand sauber, Schalter.
  4. Mit der C-Bibliothek kommt dasselbe heraus wie ohne (nur wo es sie gibt).
  5. Alle Kacheln gleich gross, im Bild, ohne Ueberlappen.
  6. Eigene Abzeichen und der Schalter abzeichen_rund gehen vor.
  7. Der Kachelsatz passt zu sysart/ und sysart_foto/.
  8. Menue auf X und Erfolge: Tasten, Texte, Schalter, kein Streifen am Rand.
  9. Installer und Dragend PC bringen den Ordner mit.

Ausfuehren:
    python3 tools/test_oberflaeche_499.py [teil ...] [breite=320 ...]
"""
import hashlib
import json
import os
import random
import re
import shutil
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                      # noqa: E402
import fe.art as A                                        # noqa: E402
import fe.glas as GLAS                                    # noqa: E402
import fe.kacheln as K                                    # noqa: E402
import fe.settings as S                                   # noqa: E402
import fe.symbole as SYMBOLE                              # noqa: E402
import fe.translations as TR                              # noqa: E402

fm = H.fm
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FE = os.path.join(REPO, "frontend")
SYSART = os.path.join(FE, "sysart")
ECKIG = os.path.join(SYSART, "eckig")
A.SYSART_BASE = fm.SYSART_BASE = SYSART
A.SYSART_FOTO_BASE = fm.SYSART_FOTO_BASE = os.path.join(FE, "sysart_foto")
K.BASIS = ECKIG
for _n in ("LIMIT", "ORIGINAL_MIN", "SCALED_MIN"):
    setattr(A.ART, _n, 100000)
A.ART.ORIGINAL_BUDGET = A.ART.SCALED_BUDGET = 1 << 33
NUR = {int(a) for a in sys.argv[1:] if a.isdigit()}
# breite=320: nur diese Aufloesung, am MiSTer dauern alle zusammen zu lange
BREITE = [int(a[7:]) for a in sys.argv[1:] if a.startswith("breite=")]
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond or extra == "" else "  %s" % (extra,)))
    if not cond:
        fails.append(label)


def teil(n, text):
    if NUR and n not in NUR:
        return False
    print("\nTeil %d: %s" % (n, text))
    return True


TMP = tempfile.mkdtemp(prefix="oberflaeche_")
for _n, _v in (("ANSICHT_HAUPT_FILE", "a"), ("HAUPT_STIL_FILE", "b"),
               ("PULSE_EFFECT_DISABLED_FLAG", "kein_puls")):
    setattr(S, _n, os.path.join(TMP, _v))
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()
GLAS.AUS = os.path.join(TMP, "glas_aus")
K.AUS = os.path.join(TMP, "abzeichen_rund")
LISTE = fm.Frontend.MENUE_LISTE = os.path.join(TMP, "menue_liste")
A.THUMB_CACHE_BASE = os.path.join(TMP, "thumbs")
A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")
os.makedirs(A.THUMB_CACHE_DIR, exist_ok=True)

KEYS = ["FAVORITES", "CONTINUE", "RECENT", "COLLECTIONS", "NES", "SNES",
        "GAMEBOY", "GBC", "GBA", "N64", "Genesis", "SMS", "MegaCD", "PSX",
        "Saturn", "TGFX16", "NEOGEO", "ATARI2600", "ARCADE", "S32X",
        "GAMEGEAR", "ATARILYNX", "COLECOVISION", "SYSTEM"]
HAUPT = ("liste", "raster", "galerie", "kachelwand", "dashboard", "karussell")
SPIELE = ("liste", "raster", "galerie")
_BILDER = {}


def grund(w, h, hell=0):
    """Ein unruhiges Bild, damit jeder verrutschte Punkt auffaellt."""
    if (w, h, hell) not in _BILDER:
        rnd = random.Random(w + hell)
        zeile = bytes(rnd.randrange(hell, 256) for _ in range(w * 4 + 4 * h))
        _BILDER[w, h, hell] = b"".join(
            zeile[4 * (y * 7 % h):4 * (y * 7 % h) + w * 4] for y in range(h))
    return _BILDER[w, h, hell]


def seite(w, h, ansicht, spiele=False, bild=None, panel=True):
    S.ansicht_haupt_schreiben(ansicht if not spiele else "liste")
    H._zwischenspeicher_leeren()
    H.set_screen(w, h)
    f = H.make_frontend(page=1 if spiele else 0)
    f._ansicht_haupt = None
    f._last_input_time = 0
    A.ART.auslagern = None
    if spiele:
        f.cats = [("SNES", {"folders": {}, "items": [
            ("Ein Spiel mit Namen %d - Teil %d" % (i, i % 7), "game",
             ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
            for i in range(60)]}, "SNES")]
        f.cat_i = 0
        f.ansicht_setzen(ansicht)
    else:
        f.cats = [(k, {"items": [], "folders": {}}, k) for k in KEYS]
        f.cat_i = f.cat_scroll = 0
    fm.glas_farbe_setzen()
    if not panel:
        type(f.fb).glas_panel = None
    f.fb.hintergrund_setzen(bild, "probe" if bild else None)
    return f


def malen(f, voll=False):
    if voll:
        f.fb.mark_full_redraw()
        f._force_full_redraw = True
    f.draw()
    f.fb.auftraege_raus()
    return hashlib.sha256(bytes(f.fb.buf)).hexdigest()


def unterschied(a, b):
    a, b = memoryview(bytes(a)).cast("I"), memoryview(bytes(b)).cast("I")
    wo = [i for i in range(len(a)) if a[i] != b[i]]
    return len(wo), wo[:3]


GROESSEN = ((1920, 1080), (1280, 720), (640, 480), (320, 240))


def faelle(groessen):
    for w, h in groessen:
        if BREITE and w not in BREITE:
            continue
        for a in HAUPT:
            if w >= 1280 or a not in S.ANSICHTEN_HAUPT_NUR_HD:
                yield w, h, a, False
        for a in SPIELE:
            yield w, h, a, True


# ---------------------------------------------------------------------------
if teil(1, "ohne Hintergrundbild kein Unterschied durch das Glas"):
    for w, h, a, sp in faelle(((1920, 1080), (320, 240))):
        werte = []
        for panel in (True, False):
            f = seite(w, h, a, sp, None, panel)
            w1 = malen(f)
            f.cat_i, f.item_i = (0, 5) if sp else (7, 0)
            werte.append((w1, malen(f)))
        check("%s %s %d" % ("Spiele" if sp else "Hauptseite", a, w),
              werte[0] == werte[1])

# ---------------------------------------------------------------------------
if teil(2, "mit Bild: schneller Schritt wie voller Aufbau"):
    for w, h, a, sp in faelle(GROESSEN):
        feld = "item_i" if sp else "cat_i"
        f = seite(w, h, a, sp, grund(w, h))
        malen(f)
        schlecht = []
        # vor, zurueck, ueber den Rand der Seite und ans Ende
        for ziel in (1, 2, 1, 6, 9, 13, 23, 22, 0):
            setattr(f, feld, ziel)
            malen(f)
            schnell = bytes(f.fb.buf)
            malen(f, voll=True)
            if schnell != bytes(f.fb.buf):
                schlecht.append((ziel, unterschied(schnell, f.fb.buf)))
        check("%s %s %d" % ("Spiele" if sp else "Hauptseite", a, w),
              not schlecht, schlecht[:2])

# ---------------------------------------------------------------------------
if teil(3, "was das Glas tut"):
    f = seite(640, 480, "liste", bild=grund(640, 480))
    fb, bg = f.fb, f.fb.hintergrund
    zl = fb.stride
    PANEL, CBG = fm.C_PANEL, fm.C_BG

    def leer():
        fb.auftraege_raus()
        fb.buf[:] = bg

    def punkt(x, y, von=None):
        o = y * zl + x * 4
        return bytes((fb.buf if von is None else von)[o:o + 4])

    dunkel = GLAS.dunkel(fb)
    check("die Karte ist dunkler als das Bild",
          sum(dunkel[:4000]) < sum(bg[:4000]) * 0.8)
    check("sie entsteht nur einmal", GLAS.dunkel(fb) is dunkel)
    leer()
    fb.rect(10, 12, 50, 20, PANEL)
    fb.auftraege_raus()
    check("Flaeche in Kartenfarbe zeigt das Bild",
          punkt(10, 12) == punkt(10, 12, dunkel)
          and punkt(59, 31) == punkt(59, 31, dunkel)
          and punkt(60, 31) == punkt(60, 31, bg)
          and punkt(59, 32) == punkt(59, 32, bg))
    leer()
    fb.rect(10, 12, 50, 20, (200, 10, 10))
    fb.auftraege_raus()
    check("jede andere Farbe deckt", punkt(30, 20) == fb.px((200, 10, 10)))
    for name, x, y, b, h in (("links oben", -9, -5, 60, 40),
                             ("rechts unten", 600, 450, 90, 60),
                             ("ganz draussen", 700, 500, 20, 20)):
        # Genau die Punkte, die eine deckende Flaeche faerben wuerde
        for wie, malt in (
                ("rect", lambda c: fb.rect(x, y, b, h, c)),
                ("rund", lambda c: fb.rect_rounded(x, y, b, h, c, 6)),
                ("viele", lambda c: fb.rect_viele(((x, y, b, h),), c))):
            leer()
            malt((201, 11, 13))
            fb.auftraege_raus()
            deckt = bytes(fb.buf)
            rot = bytes(fb.px((201, 11, 13)))
            leer()
            malt(PANEL)
            fb.auftraege_raus()
            falsch = [(px, py) for px in range(0, 640) for py in range(
                max(0, y - 2), min(480, y + h + 2))
                if punkt(px, py) != punkt(px, py, dunkel if punkt(
                    px, py, deckt) == rot else bg)]
            check("Karte am Rand, %s: %s" % (wie, name), not falsch,
                  (len(falsch), falsch[:3]))
    for name, loch in (("mitten", (150, 130, 60, 50)),
                       ("bis zum Rand", (100, 120, 200, 90)),
                       ("ragt heraus", (80, 90, 90, 400)),
                       ("daneben", (400, 20, 30, 30))):
        fb.auftraege_raus()
        fb.buf[:] = b"\x07" * len(fb.buf)
        fb.karte_mit_schatten(100, 100, 200, 140, 4, PANEL, (0, 0, 0), 8,
                              hintergrund_rgb=CBG)
        fb.auftraege_raus()
        ganz = bytes(fb.buf)
        fb.buf[:] = b"\x07" * len(fb.buf)
        fb.karte_mit_schatten(100, 100, 200, 140, 4, PANEL, (0, 0, 0), 8,
                              aussparen=loch, hintergrund_rgb=CBG)
        fb.auftraege_raus()
        falsch = []
        for px in range(96, 310):
            for py in range(96, 250):
                if not (108 <= py < 232 and loch[0] <= px < loch[0] + loch[2]
                        and loch[1] <= py < loch[1] + loch[3]) \
                        and punkt(px, py) != punkt(px, py, ganz):
                    falsch.append((px, py))
                innen = (100 <= px < 300 and 108 <= py < 232
                         and not (loch[0] <= px < loch[0] + loch[2]
                                  and loch[1] <= py < loch[1] + loch[3]))
                frei = not (100 <= px < 300 and 100 <= py < 240) or (
                    108 <= py < 232 and not innen)
                p = punkt(px, py)
                if innen and p != punkt(px, py, dunkel) \
                        or frei and p != b"\x07" * 4:
                    falsch.append((px, py))
        check("Aussparung bleibt stehen: " + name, not falsch,
              (len(falsch), falsch[:3]))
    T = "Spiel Ägäis 12"
    for name, x, y, k in (("mitten", 40, 40, 2), ("rechts", 560, 100, 2),
                          ("links", -12, 140, 2), ("unten", 60, 470, 2),
                          ("gross", 20, 200, 4), ("klein", 20, 300, 1)):
        leer()
        vorher = bytes(fb.buf)
        fb.text(x, y, T, k, (250, 250, 250), CBG)
        fb.auftraege_raus()
        eins = bytes(fb.buf)
        fb.text(x, y, T, k, (250, 250, 250), CBG)
        fb.auftraege_raus()
        zweimal = eins == bytes(fb.buf)
        aussen = any(punkt(px, py) != punkt(px, py, vorher)
                     for px in range(0, 640) for py in (y - 1, y + 8 * k)
                     if 0 <= py < 480)
        innen = sum(punkt(px, py) == punkt(px, py, vorher)
                    for px in range(max(0, x), min(640, x + len(T) * 8 * k))
                    for py in range(max(0, y), min(480, y + 8 * k)))
        glas = eins != vorher
        # Ob am Bildrand ueberhaupt etwas kommt, entscheidet text() wie immer
        fb.text(x, y, T, k, (250, 250, 250), (1, 2, 3))
        fb.auftraege_raus()
        kasten = bytes(fb.buf) != eins
        check("Schrift %s: zweimal gleich, nichts daneben, Bild scheint durch"
              % name, zweimal and not aussen and innen > 20
              and glas == kasten, (zweimal, aussen, innen, glas, kasten))
    # Wird der Text kuerzer, bleibt vom alten nichts stehen, wo der neue
    # mit Leerzeichen aufgefuellt ist
    leer()
    fb.text(40, 40, "XXXXXXXX", 2, (250,) * 3, CBG)
    fb.text(40, 40, "        ", 2, (250,) * 3, CBG)
    fb.auftraege_raus()
    check("Leerzeichen stellen das Bild wieder her", bytes(fb.buf) == bg)
    leer()
    fb.text(40, 40, "AB", 2, (250,) * 3, (1, 2, 3))
    fb.auftraege_raus()
    check("fremde Hintergrundfarbe: Kasten wie immer",
          punkt(40, 55) == fb.px((1, 2, 3)))
    # Bildwechsel: nichts Gemerktes vom alten Bild
    fb.text(40, 40, T, 2, (250,) * 3, CBG)
    neu = grund(640, 480, 90)
    fb.hintergrund_setzen(neu, "zwei")
    fb.auftraege_raus()
    fb.buf[:] = neu
    fb.text(40, 40, "        ", 2, (250,) * 3, CBG)
    fb.text(40, 80, T, 2, (250,) * 3, CBG)
    fb.rect(300, 300, 50, 50, PANEL)
    fb.auftraege_raus()
    zwei = bytes(fb.buf)
    check("neues Bild, neues Glas", punkt(41, 41) == punkt(41, 41, neu)
          and punkt(310, 310) == punkt(310, 310, GLAS.dunkel(fb))
          and punkt(310, 310) != punkt(310, 310, dunkel))
    hell, rand = GLAS._lesbar(fb, (90, 96, 120))
    check("gedaempfte Schrift wird auf dem Bild heller",
          max(hell) >= 190 and sum(rand) < 60, (hell, rand))
    open(GLAS.AUS, "w").close()
    fm.glas_farbe_setzen()
    check("glas_aus schaltet es ab", fb.glas_panel is None)
    os.remove(GLAS.AUS)
    fm.glas_farbe_setzen()
    check("und ohne die Datei ist es wieder an", fb.glas_panel == fm.C_PANEL)
    # Lange Laufschrift: nie ueber das Ende hinaus
    fb.auftraege_raus()
    fb.buf[:] = neu
    fb.text_window(40, 40, "ABCDEFGHIJ", 900, 4, 2, (250,) * 3, CBG)
    fb.auftraege_raus()
    a = bytes(fb.buf)
    fb.buf[:] = neu
    fb.text(40, 40, "GHIJ", 2, (250,) * 3, CBG)
    fb.auftraege_raus()
    check("Laufschrift bleibt am Ende stehen", a == bytes(fb.buf))

# ---------------------------------------------------------------------------
if teil(4, "mit C wie ohne C"):
    FB = fm.fe.framebuffer.Framebuffer
    HAKEN = ("rechteck_kopierer", "flaechen_fueller", "text_zeichner",
             "zeilen_kopierer", "zeiger_leerer", "auftrag_ausfuehrer",
             "adresse_von")
    if A._LIB is None or FB.auftrag_ausfuehrer is None:
        print("  --   keine C-Bibliothek auf diesem Rechner")
    else:
        alt = {n: FB.__dict__.get(n) for n in HAKEN}
        for w, h, a, sp in faelle(((1920, 1080), (320, 240))):
            bilder = []
            for mit_c in (True, False):
                for n in HAKEN:
                    setattr(FB, n, alt[n] if mit_c else None)
                f = seite(w, h, a, sp, grund(w, h))
                malen(f)
                setattr(f, "item_i" if sp else "cat_i", 9)
                malen(f)
                bilder.append(bytes(f.fb.buf))
            for n in HAKEN:
                setattr(FB, n, alt[n])
            check("%s %s %d" % ("Spiele" if sp else "Hauptseite", a, w),
                  bilder[0] == bilder[1], unterschied(*bilder))

# ---------------------------------------------------------------------------
if teil(5, "alle Kacheln gleich gross und im Bild"):
    for w, h in GROESSEN:
        f = seite(w, h, "raster")
        geo = f._kat_raster_geo(f.kat_layout())
        n = geo["spalten"] * geo["zeilen"]
        felder = [f._kachel_feld(geo, i) for i in range(n)]
        d = 3 * geo["s"]
        check("%d: quadratisch" % w, geo["kachel_b"] == geo["kachel_h"]
              == geo["cov_b"] == geo["cov_h"])
        check("%d: im Bild" % w, all(
            x >= 0 and x + b <= w and y >= geo["oben"] - 2 * d
            and y + hh <= geo["name_y"] + d for x, y, b, hh in felder),
            (felder[0], felder[-1], geo["name_y"]))
        ueber = [(i, j) for i in range(n) for j in range(i)
                 if felder[i][0] + d < felder[j][0] + felder[j][2] - d
                 and felder[j][0] + d < felder[i][0] + felder[i][2] - d
                 and felder[i][1] + d < felder[j][1] + felder[j][3] - d
                 and felder[j][1] + d < felder[i][1] + felder[i][3] - d]
        check("%d: kein Ueberlappen" % w, not ueber, ueber[:3])
        roh = f.raster_geometrie(f.kat_layout())
        e = d + geo.get("wachs", 0)
        oben = felder[0][1] + e - roh["oben"]
        unten = roh["unten"] - (felder[-1][1] + felder[-1][3] - e)
        check("%d: senkrecht in der Mitte" % w, abs(oben - unten) <= 2
              and oben >= 0, (oben, unten))
        # Alle Kacheln haben an derselben Stelle denselben Rand
        malen(f)
        s, kb = geo["s"], geo["kachel_b"]
        raender = set()
        for i in range(1, min(n, len(KEYS))):
            x, y, _b, _h = felder[i]
            e = d + geo.get("wachs", 0)
            o = (y + e + kb // 2) * f.fb.stride + (x + e) * 4
            raender.add(bytes(f.fb.buf[o:o + 4]))
        check("%d: ueberall derselbe Rand" % w,
              raender == {bytes(f.fb.px(K.RAND))}, raender)
    f = seite(1920, 1080, "galerie")
    geo = f._kat_galerie_geo(f.kat_layout())
    check("Galerie: quadratisch", geo["gross_b"] == geo["gross_h"]
          and geo["klein_b"] == geo["klein_h"])

# ---------------------------------------------------------------------------
if teil(6, "eigene Abzeichen und Schalter gehen vor"):
    EIGEN = os.path.join(TMP, "sysart")
    shutil.copytree(SYSART, EIGEN)
    alle = K.namen(EIGEN)
    check("unveraendert: alle Kacheln", len(alle) >= 60
          and "SNES" in alle, len(alle))
    with open(os.path.join(EIGEN, "SNES.art"), "ab") as d:
        d.write(b"\0" * 16)
    check("eigenes SNES bleibt", K.namen(EIGEN) == alle - {"SNES"})
    os.remove(os.path.join(EIGEN, "NES.art"))
    check("fehlt das runde, gilt die Kachel", "NES" in K.namen(EIGEN))
    fm.SYSART_BASE = EIGEN
    f = seite(1920, 1080, "raster")
    check("und gezeichnet wird das eigene",
          f._kat_logo_pfad("SNES", "SNES") == os.path.join(EIGEN, "SNES.art")
          and f._kat_logo_pfad("GBA", "GBA") == os.path.join(ECKIG,
                                                             "GBA.art"))
    fm.SYSART_BASE = SYSART
    f = seite(1920, 1080, "raster")
    foto = f._kat_logo_pfad("SNES", "SNES", True)
    check("das Foto geht weiter vor", "sysart_foto" in foto, foto)
    eckig = malen(f)
    open(K.AUS, "w").close()
    check("abzeichen_rund: keine Kacheln", not K.namen(SYSART))
    f = seite(1920, 1080, "raster")
    check("und das Raster ist wie vor 499",
          f._kat_raster_geo(f.kat_layout()) == f.raster_geometrie(
              f.kat_layout()) and malen(f) != eckig)
    os.remove(K.AUS)
    K.BASIS = os.path.join(TMP, "gibt es nicht")
    check("fehlt der Ordner, geht es ohne", not K.namen(SYSART))
    f = seite(1920, 1080, "raster")
    malen(f)
    K.BASIS = ECKIG

# ---------------------------------------------------------------------------
if teil(7, "der Kachelsatz"):
    with open(os.path.join(ECKIG, "groessen.json"), encoding="utf-8") as d:
        groessen = json.load(d)
    runde = {n[:-4] for n in os.listdir(SYSART) if n.endswith(".art")}
    eckige = {n[:-4] for n in os.listdir(ECKIG) if n.endswith(".art")}
    check("zu jedem Abzeichen eine Kachel", runde == eckige,
          runde ^ eckige)
    check("jedes heutige Abzeichen gilt als unseres", all(
        os.path.getsize(os.path.join(SYSART, n + ".art"))
        in groessen.get(n, ()) for n in runde),
        [n for n in runde if os.path.getsize(os.path.join(
            SYSART, n + ".art")) not in groessen.get(n, ())])
    masse = set()
    for n in eckige:
        bild = A.ART._lesen(os.path.join(ECKIG, n + ".art")) if hasattr(
            A.ART, "_lesen") else None
        if bild is None:
            with open(os.path.join(ECKIG, n + ".art"), "rb") as d:
                kopf = d.read(12)
            masse.add(struct.unpack("<HH", kopf[4:8]))
        else:
            masse.add(bild[:2])
    check("alle 320 x 320", masse == {(320, 320)}, masse)
    fotos = [n for n in os.listdir(A.SYSART_FOTO_BASE) if n.endswith(".art")]
    ohne = [n for n in fotos if not K.foto_teile(
        os.path.join(A.SYSART_FOTO_BASE, n), 400, 300)]
    check("jedes Foto hat einen Umriss (neues Foto: "
          "PC-Tools/sysart_quadrat.py)", not ohne, ohne)
    for b, h in ((400, 300), (97, 73), (11, 9)):
        teile = K.foto_teile(os.path.join(A.SYSART_FOTO_BASE, "SNES.art"),
                             b, h)
        check("Umriss %dx%d liegt im Bild" % (b, h), teile and all(
            x >= 0 and y >= 0 and tb > 0 and th > 0 and x + tb <= b
            and y + th <= h for x, y, tb, th in teile))
    eigen = os.path.join(TMP, "SNES.art")
    with open(eigen, "wb") as d:
        d.write(b"anders")
    check("ein eigenes Foto wird ganz gezeigt",
          K.foto_teile(eigen, 400, 300) is None)

# ---------------------------------------------------------------------------
QUELLE = open(os.path.join(FE, "frontend.py"), encoding="utf-8").read()
AKTIONEN = sorted(set(re.findall(
    r'"(\w+)"\)\)', QUELLE[QUELLE.index("eintraege = []          # (Besch"):
                           QUELLE.index('wahl = self._wizard_choice(t("ctx_'
                                        'titel")')])))


class Tasten(object):
    def __init__(self, f, *tasten):
        self.rest = list(tasten)
        f.inp.read_action = self

    def __call__(self, timeout=None):
        return self.rest.pop(0) if self.rest else "back"


if teil(8, "Menue auf X und Erfolge"):
    check("alle Aktionen gefunden", len(AKTIONEN) >= 22, len(AKTIONEN))
    check("jede hat ein Bild", not [a for a in AKTIONEN
                                    if a not in SYMBOLE.BILDER])
    check("alle Bilder 12 x 12", all(
        len(SYMBOLE.zeilen(n)) == 12
        and all(len(z) == 12 and set(z) <= set("#.")
                for z in SYMBOLE.zeilen(n)) for n in SYMBOLE.BILDER))
    check("unbekanntes Bild: Ersatz",
          SYMBOLE.zeilen("gibtsnicht") == SYMBOLE.zeilen(SYMBOLE.FEHLT))
    p = SYMBOLE.pixel("search", 3, b"abcd", b"wxyz")
    check("Punkte: 36 x 36", len(p) == 36 * 36 * 4
          and set(p) <= set(b"abcdwxyz"))
    for sprache in ("de", "en"):
        for w, h in ((320, 240), (640, 480), (1920, 1080)):
            f = seite(w, h, "liste", True)
            zu_lang = []
            TR._LANG_CACHE = sprache if hasattr(TR, "_LANG_CACHE") else None
            tab = TR.TRANSLATIONS[sprache] if sprache in getattr(
                TR, "TRANSLATIONS", {}) else {}
            for n in (4, 12, 17, 23):
                b = f._kacheln_mass(n, "x")[4]
                zu_lang += [a for a in AKTIONEN for x in (
                    tab.get("kachel_" + a) or TR.t("kachel_" + a),)
                    if len(x) * 8 * fm._skala(w, h) > b
                    or x.startswith("kachel_")]
            check("%s %d: jeder Name passt in seine Kachel" % (sprache, w),
                  not zu_lang, sorted(set(zu_lang)))
    f = seite(1920, 1080, "liste", True)
    texte = ["Satz zu " + a for a in AKTIONEN]
    n = len(AKTIONEN)
    sp = f._kacheln_mass(n, "x")[0]

    def waehlen(f, *tasten, **kw):
        Tasten(f, *tasten)
        return f._wizard_choice("x", texte[:kw.get("n", n)],
                                kacheln=AKTIONEN[:kw.get("n", n)],
                                initial=kw.get("initial", 0))

    check("OK nimmt die markierte", waehlen(f, "ok") == 0)
    check("rechts, rechts, links", waehlen(f, "right", "right", "left",
                                           "ok") == 1)
    check("links am Anfang: ans Ende", waehlen(f, "left", "ok") == n - 1)
    check("rechts am Ende: an den Anfang",
          waehlen(f, "left", "right", "ok") == 0)
    check("runter eine Reihe", waehlen(f, "down", "ok") == sp)
    check("hoch am Anfang: letzte Reihe, hoechstens letztes Feld",
          waehlen(f, "right", "up", "ok") == min(n - 1, (n - 1) // sp * sp
                                                 + 1))
    check("runter in eine kurze Reihe", waehlen(
        f, *["down"] * ((n - 1) // sp), "ok", initial=sp - 1) == n - 1)
    check("zurueck und Esc brechen ab", waehlen(f, "right", "back") is None
          and waehlen(f, "exit") is None)
    for w, h in GROESSEN:
        for m in (1, 3, 9, 12, 13, 20, n):
            f = seite(w, h, "liste", True)
            sp, sicht, x0, y0, b, hh, lu = f._kacheln_mass(m, fm.t(
                "kachel_hint"))
            gut = (x0 + sp * b + (sp - 1) * lu <= w
                   and y0 + sicht * hh + (sicht - 1) * lu <= h * 0.95
                   and sicht >= 1 and hh >= 20)
            alles = all(waehlen(f, *["right"] * i, "ok", n=m) == i
                        for i in (0, m - 1))
            if not gut or not alles:
                check("%d: %d Kacheln passen" % (w, m), False,
                      (sp, sicht, x0, y0, b, hh, lu))
        check("%d: 1 bis %d Kacheln" % (w, n), True)
        if w > 640:
            check("%d: alles auf einer Seite" % w, sicht * sp >= n)
    gesehen = []
    f = seite(640, 480, "liste", True)
    f._menue_kacheln_zeichnen = lambda kopf, punkte, wahl: gesehen.append(
        [a for a, _x, an in punkte if an])
    Tasten(f, "back")
    f._wizard_choice("x", [fm.t("ctx_fav_aus"), fm.t("ctx_done_an")],
                     kacheln=["favorite", "completed"])
    check("Punkt nur, wo etwas an ist", gesehen == [["favorite"]], gesehen)
    open(LISTE, "w").close()
    f = seite(640, 480, "liste", True)
    f._menue_kacheln = None
    check("menue_liste: wieder die Liste", waehlen(f, "down", "ok") == 1)
    os.remove(LISTE)
    # Der Name des Spiels ohne Jahr, Genre, Spielzeit und Erfolge
    f = seite(640, 480, "liste", True)
    kopf = f._menue_kopf()
    check("Kopf: Name des Spiels", kopf[0] == f._display_items()[0][0]
          and kopf[2] is True, kopf)
    f.page = 0
    check("Kopf auf der Hauptseite: Name des Systems",
          f._menue_kopf()[2] is False and f._menue_kopf()[0])

    # --- Erfolge
    rnd = random.Random(3)
    ERF = [("Titel %d %s" % (i, "sehr lang " * (i % 9)), "Text " * (i % 30),
            [5, 10, 25][i % 3], "b%d" % i if i % 9 else None, i < 41,
            "2026-11-07 12:00:00" if i < 41 else None, i < 34)
           for i in range(109)]

    class Icons(object):
        def fehlend(self, n):
            return []

        def get(self, n):
            r = random.Random(n)
            return 64, 64, bytes(r.randrange(256) for _ in range(64)) * 256

    fm.BADGES = Icons()
    for w, h in GROESSEN:
        f = seite(w, h, "liste", True)
        sp, rn, icon, fw, fh, y0, ky, kh = f._erfolge_mass(
            fm.t("ra_raster_hint"))
        check("%d: Raster ueber der Karte, Karte im Bild" % w,
              sp * fw <= w and y0 + rn * fh <= ky and ky + kh < h
              and icon < fw and sp * rn >= 10, (sp, rn, icon, fw, fh))
        bild = f._erfolg_icon("b1", True, icon)
        offen = f._erfolg_icon("b1", False, icon)
        check("%d: Icon in der richtigen Groesse, offen dunkler" % w,
              len(bild) == len(offen) == icon * icon * 4
              and sum(offen) < sum(bild) * 0.5)
    f = seite(640, 480, "liste", True)
    sp, rn = f._erfolge_mass(fm.t("ra_raster_hint"))[:2]
    bilder = []
    f._erfolge_raster_zeichnen = \
        lambda name, zahlen, zeigt, liste, wahl, fehlt: bilder.append(
            (zahlen, zeigt, len(liste), wahl))

    def gehen(*tasten, **kw):
        del bilder[:]
        Tasten(f, *tasten)
        f._erfolge_raster("X", kw.get("liste", ERF), set(), [])
        return bilder[-1][1:]

    check("Anfang: alle", gehen() == ("alle", 109, 0))
    check("Zahlen", bilder[0][0] == (
        34, 7, 68, sum(e[2] for e in ERF[:41]), sum(e[2] for e in ERF)))
    check("OK: geschafft, offen, wieder alle",
          gehen("ok") == ("da", 41, 0) and gehen("right", "ok", "ok")
          == ("offen", 68, 0) and gehen(*["ok"] * 3) == ("alle", 109, 0))
    check("nichts geschafft: diese Gruppe fehlt",
          gehen("ok", liste=ERF[41:]) == ("offen", 68, 0))
    check("Steuerkreuz und Raender", gehen("left")[2] == 108
          and gehen("down")[2] == sp and gehen("up")[2] == 108 // sp * sp
          and gehen("left", "right")[2] == 0
          and gehen(*["down"] * (rn + 1))[2] == (rn + 1) * sp)
    for w, h in GROESSEN:
        f = seite(w, h, "liste", True)
        for g in ("alle", "da", "offen"):
            for wahl in (0, 40, 108):
                f._erfolge_raster_zeichnen("Ein Spiel mit langem Namen " * 3,
                                           (34, 7, 68, 400, 1400), g,
                                           tuple(ERF), wahl, ())
        f.fb.auftraege_raus()
        check("%d: die Seite zeichnet" % w, True)
    # Ohne Icons und ohne Pfad: kein Absturz, ein Pokal steht da
    f = seite(320, 240, "liste", True)
    f._erfolge_raster_zeichnen("X", (0, 0, 1, 0, 5), "alle", (ERF[108],), 0,
                               ("b108",))

# ---------------------------------------------------------------------------
if teil(9, "Installer und Dragend PC"):
    for n in ("Frontend_Install.sh", "Frontend_Install_Offline.sh",
              "Frontend_Install_Remote.sh"):
        q = open(os.path.join(REPO, "Scripts", n), encoding="utf-8").read()
        check(n, re.search(r'cp -f "\$SRC(_DIR)?"/frontend/sysart/eckig/\* '
                           r'"\$FRONTEND_DIR/sysart/eckig/"', q)
              and "frontend/sysart_foto/" in q)
    sys.path.insert(0, os.path.join(REPO, "pc_tools"))
    import dragend_pc_karte as KARTE
    regel = [r for r in KARTE.REGELN if r[0] == "frontend/sysart/eckig"]
    endungen = {os.path.splitext(n)[1] for n in os.listdir(ECKIG)}
    check("Dragend PC kopiert alle Dateien und ueberschreibt",
          len(regel) == 1 and endungen <= set(regel[0][1])
          and regel[0][3] is False, (regel, endungen))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("%d FEHLER:" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
