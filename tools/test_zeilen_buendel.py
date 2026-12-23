#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spieleliste: Zeilen gebuendelt gezeichnet (Build 406).

NUTZERWUNSCH: "Ich will unbedingt noch das es schneller und fluessiger
laeuft" - gewaehlt: "Taste halten in langen Spielelisten".

WAS SICH GEAENDERT HAT: wandert das Fenster (Taste gehalten, ab dem
Listenrand jeder Schritt), schreibt _draw_page_items_impl() jede
sichtbare Zeile neu. Die Namen und die schmalen Randbalken der NICHT
markierten Zeilen sammelt draw_list_row() seit Build 406 und
_zeilen_buendel_zeichnen() zeichnet sie danach in EINEM Sprung nach C
(text_viele) und einem Aufruf je Farbe (rect_viele). Dazu setzt
_glyphbytes() die Schriftbytes ohne Python-Schleife je Zeichen
zusammen.

DAS DARF KEINEN EINZIGEN PUNKT AENDERN. Geprueft wird deshalb Byte fuer
Byte gegen den alten Weg (ZEILEN_BUENDELN = False, zweite Instanz):

  1. Durch die ganze Liste, runter und hoch, nach JEDEM Schritt Puffer
     und Schirm gleich - 1080p, 720p, Roehre (320x240), hochkant.
  2. Gemischte Liste (andere Systemfarben je Zeile), Favoriten,
     Durchgespielt, Ordner, Feinheiten an und aus.
  3. Laufschrift der markierten Zeile (auch marquee_tick()).
  4. Ohne C (text_zeichner fehlt): gleiches Bild ueber text().
  5. Gebuendelt heisst wirklich gebuendelt: beim Wandern zeichnet
     text() keinen Namen einer nicht markierten Zeile mehr, und
     text_viele() wird fuer die Zeilen genau einmal gerufen.
  6. _glyphbytes(): schneller Weg = alte Schleife, fuer ASCII,
     Latin-1, typografische Zeichen und Unbekanntes.
  7. GEGENPROBE: laesst das Buendel eine Zeile fallen, wird der
     Vergleich rot.

Ausfuehren:
    python3 tools/test_zeilen_buendel.py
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
import fe.framebuffer as FB                              # noqa: E402
import fe.settings as S                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="zeilen_buendel_")
BASIS = os.path.join(TMP, "art")
SYSTEME = ("SNES", "NES", "Genesis", "GBA")
for _s in SYSTEME:
    os.makedirs(os.path.join(BASIS, _s))
TITEL = (["Spiel %03d" % i for i in range(25)]
         + ["Ein ausgesprochen langer Spieltitel Nummer %03d mit Anhang" % i
            for i in range(25, 50)]
         + ["K\xf6nig der L\xf6wen „Teil %d“ – Stra\xdfe" % i
            for i in range(50, 60)]
         + ["S%d" % i for i in range(60, 80)])


def cover(pfad, w, h, nr):
    punkt = bytes(((nr * 37) % 256, (nr * 91) % 256, (nr * 53) % 256, 255))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h)
                + zlib.compress(punkt * (w * h), 1))


for i, t in enumerate(TITEL):
    if i % 3:
        for _s in SYSTEME:
            cover(os.path.join(BASIS, _s, t + ".art"), 200, 266, i)

fm.ART_BASE = A.ART_BASE = BASIS
fm.ART_HD = A.ART_HD = BASIS
A._art_index_cache.clear()
A.THUMB_CACHE_DIR = os.path.join(TMP, "tc")
os.makedirs(A.THUMB_CACHE_DIR)
fm.SYSART_BASE = A.SYSART_BASE = os.path.join(_REPO, "frontend", "sysart")
# Build 444: hier zaehlt jedes Byte, und das Ersatzbild kaeme beim ersten
# Mal gerechnet, danach als JPG-Miniatur - um eine Spur verschieden.
fm.ERSATZ.DATEI = dict.fromkeys(fm.ERSATZ.DATEI, "gibt_es_nicht.jpg")
S.PULSE_EFFECT_DISABLED_FLAG = os.path.join(TMP, "kein_puls")
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()


def spieleliste(breite, hoehe, buendeln, titel=TITEL, gemischt=False,
                ordner=False, favoriten=()):
    H._zwischenspeicher_leeren()
    H.set_screen(breite, hoehe)
    f = H.make_frontend(page=1)
    f.ZEILEN_BUENDELN = buendeln
    fm.ART.auslagern = None
    f.lader.beenden()
    n_, node, _k = f.cats[f.cat_i]
    f.cats[f.cat_i] = (n_, node, None if gemischt else "SNES")
    items = []
    for i, t in enumerate(titel):
        if ordner and i % 7 == 3:
            items.append((t, "folder", {"items": []}))
            continue
        sk = SYSTEME[i % len(SYSTEME)] if gemischt else "SNES"
        items.append((t, "game", ("/f/%d.sfc" % i, ".sfc", sk, None, None)))
    node["items"] = items
    node.pop("_display_items_cache", None)
    f._favorites_set = set(favoriten)
    f._completed_set = set(titel[5::9])
    f.ansicht_setzen("liste")
    for i in range(len(titel)):
        f.item_i = i
        f._force_full_redraw = True
        f.draw()
    f.item_i = 0
    f.scroll = 0
    f._force_full_redraw = True
    f.draw()
    return f


def schritt(f, ziel):
    alt = f.item_i
    f.item_i = ziel
    if not f._draw_navigate_items(alt):
        f.draw()


def gleich(a, b):
    return (bytes(a.fb.buf) == bytes(b.fb.buf)
            and bytes(a.fb.mm) == bytes(b.fb.mm))


def gang(label, neu, alt, ziele):
    abw = []
    gewandert = 0
    if not gleich(neu, alt):
        abw.append("start")
    for z in ziele:
        s0 = neu.scroll
        schritt(neu, z)
        schritt(alt, z)
        if neu.scroll != s0:
            gewandert += 1
        if neu.scroll != alt.scroll or not gleich(neu, alt):
            abw.append(z)
    check("%s: Bild gleich nach jedem Schritt (%d gewandert)"
          % (label, gewandert), not abw and gewandert >= 5,
          "abweichend bei %s" % abw[:6])


N = len(TITEL)
RUNTER = list(range(1, N))
HOCH = list(range(N - 2, -1, -1))

try:
    # -------------------------------------------------------------------
    print("Test 1: durch die ganze Liste, runter und hoch")
    # -------------------------------------------------------------------
    for b, h in ((1920, 1080), (1280, 720), (320, 240), (1080, 1920)):
        neu = spieleliste(b, h, True)
        alt = spieleliste(b, h, False)
        check("%dx%d: Startbild gleich" % (b, h), gleich(neu, alt))
        gang("%dx%d runter" % (b, h), neu, alt, RUNTER)
        gang("%dx%d hoch" % (b, h), neu, alt, HOCH)

    # -------------------------------------------------------------------
    print()
    print("Test 2: gemischte Liste, Favoriten, Ordner, Feinheiten")
    # -------------------------------------------------------------------
    fav = TITEL[2::4]
    _fein_alt = fm.FEIN
    try:
        for fein in (True, False):
            fm.FEIN = fein
            for b, h in ((1920, 1080), (320, 240)):
                neu = spieleliste(b, h, True, gemischt=True, ordner=True,
                                  favoriten=fav)
                alt = spieleliste(b, h, False, gemischt=True, ordner=True,
                                  favoriten=fav)
                lab = "gemischt %dx%d Feinheiten %s" % (
                    b, h, "an" if fein else "aus")
                check(lab + ": Startbild gleich", gleich(neu, alt))
                gang(lab, neu, alt, RUNTER)
                gang(lab + " hoch", neu, alt, HOCH)
    finally:
        fm.FEIN = _fein_alt

    # -------------------------------------------------------------------
    print()
    print("Test 3: Laufschrift der markierten Zeile")
    # -------------------------------------------------------------------
    neu = spieleliste(1920, 1080, True)
    alt = spieleliste(1920, 1080, False)
    abw = []
    for z in range(25, 45):
        for f in (neu, alt):
            f.item_i = z
            f.mq_off = 4
            f.mq_pause = 0
            f._force_full_redraw = True
            f.draw()
        if not gleich(neu, alt):
            abw.append(z)
        for f in (neu, alt):
            f._mq_tick_next = 0.0
            f.marquee_tick()
        if not gleich(neu, alt):
            abw.append("tick %d" % z)
    check("Laufschrift: Bild gleich (Aufbau und marquee_tick)", not abw,
          abw[:6])
    check("marquee_tick laesst kein Buendel stehen",
          getattr(neu, "_zeilen_buendel", None) is None)

    # -------------------------------------------------------------------
    print()
    print("Test 4: ohne C - text() zeichnet, gleiches Bild")
    # -------------------------------------------------------------------
    neu = spieleliste(1920, 1080, True)
    alt = spieleliste(1920, 1080, False)
    neu.fb.text_zeichner = None
    alt.fb.text_zeichner = None
    gang("ohne C runter", neu, alt, list(range(1, 45)))

    # -------------------------------------------------------------------
    print()
    print("Test 5: gebuendelt heisst wirklich gebuendelt")
    # -------------------------------------------------------------------
    neu = spieleliste(1920, 1080, True)
    zaehler = {"text_namen": 0, "viele": 0, "viele_zeilen": 0}
    echt_text, echt_viele = neu.fb.text, neu.fb.text_viele

    lx, ly = neu.view["list_x"], neu.view["list_y"]

    def z_text(x, y, s, scale=2, fg=None, bg=None, *a, **k):
        # Ein Name einer NICHT markierten Zeile: am Listenrand, gedimmt,
        # im Listenblock (darueber steht gedimmt die Eintragszahl).
        if x == lx and fg == fm.C_DIM and y >= ly:
            zaehler["text_namen"] += 1
        return echt_text(x, y, s, scale, fg, bg, *a, **k)

    def z_viele(auftraege):
        auftraege = list(auftraege)
        zaehler["viele"] += 1
        if len(auftraege) >= 5:
            zaehler["viele_zeilen"] += 1
        return echt_viele(auftraege)
    neu.fb.text = z_text
    neu.fb.text_viele = z_viele
    gewandert = 0
    neu.item_i = neu.scroll + neu.items_visible - 1
    neu._force_full_redraw = True
    neu.draw()
    for k in zaehler:
        zaehler[k] = 0
    ziel = neu.item_i
    for _ in range(10):
        s0 = neu.scroll
        ziel += 1
        schritt(neu, ziel)
        if neu.scroll != s0:
            gewandert += 1
    neu.fb.text, neu.fb.text_viele = echt_text, echt_viele
    check("10 Schritte, alle gewandert", gewandert == 10, gewandert)
    check("gebuendelt ist die Vorgabe (ZEILEN_BUENDELN)",
          type(neu).ZEILEN_BUENDELN is True)
    # Die markierte Zeile zeichnet ihren Namen weiter selbst (hell),
    # alle anderen gehen ins Buendel.
    check("text() zeichnet keinen gedimmten Zeilennamen mehr",
          zaehler["text_namen"] == 0, zaehler)
    check("text_viele() fuer die Zeilen genau einmal je Schritt",
          zaehler["viele_zeilen"] == gewandert, zaehler)

    # -------------------------------------------------------------------
    print()
    print("Test 6: _glyphbytes - schneller Weg = alte Schleife")
    # -------------------------------------------------------------------
    def glyph_alt(s):
        teile = []
        for ch in s:
            code = ord(FB.ERSATZ.get(ch, ch))
            if code <= 127:
                q, bas = (FB.FONT_AKTIV or FB.FONT8X8), code * 8
            elif 0xA0 <= code <= 0xFF:
                q, bas = FB.FONT_EXTRA, (code - 0xA0) * 8
            else:
                q, bas = (FB.FONT_AKTIV or FB.FONT8X8), 0x3F * 8
            g = bytes(q[bas:bas + 8])
            teile.append(g if len(g) == 8 else b"\x00" * 8)
        return b"".join(teile)
    probe = ("".join(chr(c) for c in range(32, 256))
             + "„“–→…中\U0001F600 \x7f\x85")
    FB._GLYPHBYTES.clear()
    kalt = FB._glyphbytes(probe)          # fuellt die Tabelle
    warm = FB._glyphbytes(probe)          # schneller Weg
    check("kalt = alte Schleife", kalt == glyph_alt(probe))
    check("warm (schneller Weg) = alte Schleife", warm == glyph_alt(probe))
    check("leerer Text", FB._glyphbytes("") == b"")
    FB._GLYPHBYTES.clear()
    FB._glyphbytes("abc")
    gemischt = FB._glyphbytes("abc\xe4„z")   # teils fehlend
    check("teils bekannt, teils neu = alte Schleife",
          gemischt == glyph_alt("abc\xe4„z"))

    # -------------------------------------------------------------------
    print()
    print("Test 7: GEGENPROBE - eine fallengelassene Zeile wird rot")
    # -------------------------------------------------------------------
    neu = spieleliste(1920, 1080, True)
    alt = spieleliste(1920, 1080, False)
    echt_z = type(neu)._zeilen_buendel_zeichnen

    def kaputt(self, buendel):
        if buendel["texte"]:
            buendel["texte"].pop()
        return echt_z(self, buendel)
    neu._zeilen_buendel_zeichnen = kaputt.__get__(neu)
    rot = False
    for z in range(1, 40):
        schritt(neu, z)
        schritt(alt, z)
        if not gleich(neu, alt):
            rot = True
            break
    check("Gegenprobe: fehlende Zeile faellt auf", rot)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
