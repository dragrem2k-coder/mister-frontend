#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 445: ein Zeichenschritt ist EIN Auftrag an libdragend.

NUTZER: "Bei Python plus C bleiben. Zuerst Punkt 1, dann 3 und 4." - Punkt 3
war: den ganzen Zeichenschritt in einem Zug an C geben statt in zwanzig
einzelnen Aufrufen.

  1  auftraege_ausfuehren() gegen die einzelnen Funktionen, mit
     Zufallsauftraegen - Puffer und Schirm Byte fuer Byte
  2  jede Zeichenfunktion des Framebuffers, gesammelt gegen einzeln
  3  wer den Puffer anfasst, sieht nie einen halben Stand
  4  Flip: zuerst zeichnen, dann warten; ohne Warten in einem Zug;
     Lochmaske und Bildwaechter wie bisher
  5  alle Ansichten: dasselbe Bild wie einzeln, und EIN Aufruf je Schritt
  6  Rueckfall: alte Bibliothek, Fehler im Aufruf
  7  die mitgelieferten Bibliotheken sind Fassung 10
"""
import array
import os
import random
import re
import struct
import sys
import threading

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
os.environ.pop("DRAGEND_EINZELN", None)
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.art as A                                              # noqa: E402

fm = H.fm
FB = fm.Framebuffer
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


AUSFUEHRER = FB.auftrag_ausfuehrer
check("die Bibliothek kann es, und es ist eingeschaltet",
      A.auftraege_da() and AUSFUEHRER is not None)
if AUSFUEHRER is None:
    sys.exit(1)


class Einzeln(object):
    """Solange dieser Block laeuft, wird nicht gesammelt."""
    def __enter__(self):
        FB.auftrag_ausfuehrer = None

    def __exit__(self, *_a):
        FB.auftrag_ausfuehrer = staticmethod(AUSFUEHRER)


def rauschen(r, n):
    return bytes(r.getrandbits(8) for _ in range(n)) if n < 4096 else \
        r.getrandbits(8 * n).to_bytes(n, "little")


print("Test 1: C gegen die einzelnen Funktionen")
SCHRIFT = rauschen(random.Random(5), 8 * 64)


def einzeln_c(dst, stride, w, h, jobs, schirm, flips):
    """Der Massstab: der Reihe nach, mit den Funktionen von frueher."""
    for art, x, y, b, hh, q, p2, p3, p4, off in jobs:
        if art == 1:
            A.rechtecke_kopieren(q, dst, stride, h, min(len(q), len(dst)),
                                 ((x, y, b, hh),))
        elif art == 2:
            A.zeilen_kopieren(dst, stride, q, p2, x, y, b, hh, off)
        elif art == 3:
            A.rechtecke_farben(dst, stride, h, len(dst), ((x, y, b, hh, p2),))
        elif hh <= 8:
            A.texte_zeichnen(dst, stride, len(dst), w, h, q[:b * 8],
                             ((x, y, 0, b, hh, p3, p4),))
        else:                   # das koennen nur Python und der Auftrag
            b = min(b, (w - x) // (8 * hh))
            if x < 0 or y < 0 or y + 8 * hh > h or b <= 0:
                continue
            for zy in range(8 * hh):
                for zx in range(b * 8 * hh):
                    bit = q[zx // (8 * hh) * 8 + zy // hh] >> (
                        zx // hh % 8) & 1
                    o = (y + zy) * stride + (x + zx) * 4
                    dst[o:o + 4] = struct.pack("<I", p3 if bit else p4)
    if flips:
        A.rechtecke_kopieren(dst, schirm, stride, h, len(dst), flips)


def zufall(r, w, h, stride, grund, wild):
    jobs = []
    for _ in range(r.randint(0, 25)):
        art = r.randint(1, 4)
        x, y = r.randint(-3, w), r.randint(-3, h)
        b, hh = r.randint(-1, w), r.randint(-1, h)
        if not wild:
            b = min(b, w - x)
        if art == 1:
            jobs.append((1, x, y, b, hh, grund, 0, 0, 0, 0))
        elif art == 2:
            x, y, b, hh = max(0, x), max(0, y), max(1, b), max(1, hh)
            if not wild:
                b = max(1, min(b, w - x))
                if x >= w:
                    continue
            sch = b * 4 + 4 * r.randint(0, 3)
            q = rauschen(r, max(4, sch * hh - r.choice((0, 0, sch, 4))))
            off = r.choice((0, 0, 4)) if len(q) > 8 else 0
            jobs.append((2, x, y, b * 4, hh, q, sch, 0, 0, off))
        elif art == 3:
            jobs.append((3, x, y, b, hh, None, r.getrandbits(32), 0, 0, 0))
        else:
            jobs.append((4, x, y, r.randint(0, 64),
                         r.choice((1, 1, 2, 3, 4, 9)), SCHRIFT,
                         0, r.getrandbits(32), r.getrandbits(32), 0))
    return jobs


def feld(jobs):
    a = array.array("q")
    for art, x, y, b, hh, q, p2, p3, p4, off in jobs:
        adr = A.puffer_adresse(q) if q is not None else 0
        if art == 1:
            a.extend((1, x, y, b, hh, adr, len(q), 0, 0))
        elif art == 2:
            a.extend((2, x, y, b, hh, adr + off, p2, len(q) - off, 0))
        elif art == 3:
            a.extend((3, x, y, b, hh, p2, 0, 0, 0))
        else:
            a.extend((4, x, y, b, hh, adr, b * 8, p3, p4))
    return a


abw, n_faelle = [], 0
for seed in range(1500):
    r = random.Random(seed)
    w, h = r.randint(1, 80), r.randint(1, 80)
    stride = w * 4 + 4 * r.choice((0, 0, 0, 2))
    n = stride * h
    grund = rauschen(r, n)
    if r.random() < .3:
        grund = bytearray(grund)
    jobs = zufall(r, w, h, stride, grund, seed % 5 == 0)
    flips = []
    for _ in range(r.randint(0, 5)):
        x, y = r.randint(0, w - 1), r.randint(0, h - 1)
        flips.append((x, y, r.randint(1, w - x), r.randint(1, h - y)))
    start, schirm = rauschen(r, n), rauschen(r, n)
    a1, s1 = bytearray(start), bytearray(schirm)
    a2, s2 = bytearray(start), bytearray(schirm)
    einzeln_c(a1, stride, w, h, jobs, s1, flips)
    ok = A.auftraege_ausfuehren(a2, stride, h, w, feld(jobs),
                                s2 if flips else None, flips)
    n_faelle += 1
    if not ok or a1 != a2 or s1 != s2:
        abw.append((seed, ok, a1 == a2, s1 == s2))
check("%d Zufallsfaelle: Puffer und Schirm gleich" % n_faelle, not abw,
      abw[:5])
r = random.Random(1)
gross = zufall(r, 64, 48, 256, rauschen(r, 256 * 48), False)
while len(gross) < 1500:
    gross += zufall(r, 64, 48, 256, rauschen(r, 256 * 48), False)
a1, s1 = bytearray(256 * 48), bytearray(256 * 48)
a2, s2 = bytearray(256 * 48), bytearray(256 * 48)
einzeln_c(a1, 256, 64, 48, gross, s1, [(0, 0, 64, 48)])
A.auftraege_ausfuehren(a2, 256, 48, 64, feld(gross), s2, [(0, 0, 64, 48)])
check("auch mit %d Auftraegen auf einmal" % len(gross),
      a1 == a2 and s1 == s2)
check("ohne Auftrag wird nur geflippt",
      A.auftraege_ausfuehren(a2, 256, 48, 64, array.array("q"), s1,
                             [(3, 4, 5, 6)]) and s1 == a1)

print("Test 2: jede Zeichenfunktion, gesammelt gegen einzeln")


def malen(f, r, n):
    fb = f.fb
    W, Hh = fb.width, fb.height
    bild = rauschen(random.Random(3), 90 * 70 * 4)
    farbe = lambda: tuple(r.randrange(256) for _ in range(3))    # noqa: E731
    for _ in range(n):
        x, y = r.randint(-20, W), r.randint(-20, Hh)
        w, h = r.randint(1, W), r.randint(1, Hh)
        was = r.randrange(12)
        if was == 0:
            fb.rect(x, y, w, h, farbe())
        elif was == 1:
            fb.rect_viele(((x, y, w, 3), (x, y + h, w, 3), (x, y, 2, h)),
                          farbe())
        elif was == 2:
            fb.rect_rounded(x, y, w, h, farbe(), r.choice((None, 4, 12)))
        elif was == 3:
            fb.karte_mit_schatten(
                x, y, w, h, r.choice((3, 9)), farbe(), farbe(),
                r.choice((4, 12)),
                aussparen=None, hintergrund_rgb=fm.C_BG)
        elif was == 4:
            fb.text(x, y, "Zeile \xe4\xf6 %d" % r.randrange(999),
                    r.choice((1, 2, 3, 9)), farbe(), farbe())
        elif was == 5:
            fb.text_window(x, y, "Eine lange Laufschrift fuer den Test",
                           r.randrange(-2, 40), r.randrange(0, 30),
                           r.randint(1, 3), farbe(), farbe())
        elif was == 6:
            fb.ecken_stempeln(x, y, w, h, farbe(), 9)
        elif was == 7:
            f.blit(x, y, 90, 70, bild)
        elif was == 8:
            f._restore_row_bg(x, y, w, h)
        elif was == 9:
            fb.text_viele([(max(0, x), max(0, y) + 12 * i, "Zeile %d" % i, 1,
                            farbe(), farbe()) for i in range(4)])
        elif was == 10:
            fb.blend_rect_fast(x, y, w, 10, fm.C_BG, farbe(), 0.3)
        elif r.random() < .15:
            fb.clear(fm.C_BG)
        else:
            fb.rect(x, y, w, 7, farbe(), scanlines=True)


abw = []
for (w, h) in ((640, 360), (320, 240)):
    H.set_screen(w, h)
    for seed in range(40):
        bilder = []
        for einzeln in (False, True):
            f = H.make_frontend(page=1)
            FB.auftrag_ausfuehrer = None if einzeln \
                else staticmethod(AUSFUEHRER)
            f.fb._rowcache.clear()
            f.fb.clear(fm.C_BG)
            malen(f, random.Random(seed), 30)
            bilder.append(bytes(f.fb.buf))
        FB.auftrag_ausfuehrer = staticmethod(AUSFUEHRER)
        if bilder[0] != bilder[1]:
            abw.append((w, h, seed))
check("80 Zufallsbilder gleich", not abw, abw[:5])

print("Test 3: niemand sieht einen halben Stand")
H.set_screen(640, 360)
f = H.make_frontend(page=1)
fb = f.fb
fb.clear(fm.C_BG)
bytes(fb.buf)
check("nach dem Lesen steht nichts mehr aus", fb._auftraege is None)
fb.rect(10, 10, 20, 20, (1, 2, 3))
check("gezeichnet wird erst einmal nicht", fb._auftraege is not None
      and bytes(fb._buf[10 * 2560 + 40:10 * 2560 + 44]) != fb.px((1, 2, 3)))
check("wer den Puffer liest, bekommt es",
      bytes(fb.buf[10 * 2560 + 40:10 * 2560 + 44]) == fb.px((1, 2, 3)))
fb.rect(10, 10, 20, 20, (9, 9, 9))
fb.buf[10 * 2560 + 40:10 * 2560 + 44] = b"abcd"
fb.rect(12, 10, 2, 1, (7, 7, 7))
check("von Hand geschrieben: die Reihenfolge stimmt",
      bytes(fb.buf[10 * 2560 + 40:10 * 2560 + 56])
      == b"abcd" + fb.px((9, 9, 9)) + fb.px((7, 7, 7)) * 2)
fb.rect(0, 0, 5, 5, (5, 5, 5))
_g = []
_t = threading.Thread(target=lambda: _g.append(bytes(fb.buf[:4])))
_t.start()
_t.join()
check("ein anderer Faden loest nichts aus", fb._auftraege is not None
      and _g[0] != fb.px((5, 5, 5)))
alt = fb._buf
fb.buf = bytearray(fb.size)
check("ein neuer Puffer: das Ausstehende landet im alten",
      bytes(alt[:4]) == fb.px((5, 5, 5)) and bytes(fb.buf[:4]) == bytes(4))
fb.buf = alt
q = bytearray(b"\x11\x22\x33\x00" * 100)
fb.rect(100, 100, 50, 50, (3, 3, 3))
fb._kartenvorlagen = {}
fb._kartenvorlagen_bytes = 0
fb.karte_mit_schatten(100, 100, 80, 60, 3, (50, 60, 70), (1, 1, 1), 6,
                      hintergrund_rgb=fm.C_BG)
fb.rect(0, 0, 2, 2, (8, 8, 8))
check("eine neue Kartenvorlage wirft das Gesammelte nicht weg",
      fb._auftraege is not None and len(fb._auftraege) // 9 >= 3)
bild = bytes(fb.buf)
with Einzeln():
    fb.rect(100, 100, 50, 50, (3, 3, 3))
    fb.karte_mit_schatten(100, 100, 80, 60, 3, (50, 60, 70), (1, 1, 1), 6,
                          hintergrund_rgb=fm.C_BG)
    fb.rect(0, 0, 2, 2, (8, 8, 8))
check("    und das Bild ist dasselbe", bild == bytes(fb.buf))
pix = bytes(bytearray(b"\x21\x43\x65\x00") * 400)
f.blit(200, 200, 20, 20, pix)
del pix
muell = [bytes(1600) for _ in range(200)]
check("die Quelle bleibt am Leben, bis gezeichnet ist",
      bytes(fb.buf[200 * 2560 + 800:200 * 2560 + 804])
      == b"\x21\x43\x65\x00")
del muell
fb.AUFTRAG_MAX = 9 * 10
for i in range(25):
    fb.rect(i, 0, 1, 1, (i, i, i))
check("es sammelt sich nicht beliebig viel an",
      len(fb._auftraege or ()) < 9 * 10)
del fb.AUFTRAG_MAX

print("Test 4: Flip")
folge = []
_wv = FB._wait_vsync
FB._wait_vsync = lambda self: folge.append(("warten",
                                            self._auftraege is None))
fb.rect(0, 0, 50, 50, (10, 20, 30))
fb.flip_rechtecke([(0, 0, 50, 50)])
check("mit Warten: vorher ist alles gezeichnet", folge == [("warten", True)],
      folge)
for _n, _f in (("flip", lambda: fb.flip()),
               ("flip_rows", lambda: fb.flip_rows(0, 50))):
    folge[:] = []
    fb.rect(0, 0, 50, 50, (10, 20, 30))
    _f()
    check("    ebenso %s" % _n, folge == [("warten", True)], folge)
check("    und es steht auf dem Schirm",
      bytes(fb.mm[:200]) == fb.px((10, 20, 30)) * 50)
folge[:] = []
rufe = []


def _mit(dst, stride, hoehe, breite, a, schirm=None, flips=()):
    rufe.append((len(a) // 9, list(flips)))
    return AUSFUEHRER(dst, stride, hoehe, breite, a, schirm, flips)


FB.auftrag_ausfuehrer = staticmethod(_mit)
fb.rect(0, 0, 50, 50, (40, 50, 60))
fb.flip_rechtecke([(0, 0, 20, 50), (10, 0, 40, 50)], skip_vsync=True)
check("ohne Warten: Zeichnen und Flip in EINEM Aufruf",
      rufe == [(1, [(0, 0, 20, 50), (10, 0, 40, 50)])] and not folge, rufe)
check("    Schirm und Puffer stimmen",
      bytes(fb.mm[:200]) == fb.px((40, 50, 60)) * 50
      and bytes(fb.buf[:200]) == bytes(fb.mm[:200]))
rufe[:] = []
fb.rect(0, 100, 640, 10, (1, 90, 1))
fb.flip_rows(100, 5, skip_vsync=True)
check("ebenso beim Zeilenband", len(rufe) == 1 and rufe[0][1]
      and bytes(fb.mm[104 * 2560:104 * 2560 + 4]) == fb.px((1, 90, 1))
      and bytes(fb.mm[105 * 2560:105 * 2560 + 4]) != fb.px((1, 90, 1)), rufe)
rufe[:] = []
fb.rect(0, 0, 9, 9, (77, 1, 1))
fb.flip(skip_vsync=True)
check("Vollbild: gezeichnet, dann kopiert",
      len(rufe) == 1 and bytes(fb.mm) == bytes(fb.buf))
fb.maske = (1, 1, (8, 8, 8))
fb.masken_kopierer = fm._c_rechtecke_maske
rufe[:] = []
fb.rect(0, 0, 9, 9, (200, 200, 200))
fb.flip_rechtecke([(0, 0, 9, 9)], skip_vsync=True)
check("mit Lochmaske bleibt der Weg von frueher",
      rufe == [(1, [])] and fb.mm[0] == 100 and fb.buf[0] == 200,
      (rufe, fb.mm[0]))
fb.maske = None
_wp = FB._waechter_pruefen
FB._waechter_pruefen = lambda self: True
fb._waechter_an, fb._waechter_letzte = True, -99.0
fb._waechter_repariert, fb._waechter_meldung = 0, 0.0
fb._waechter_soll = None
fb._rueck_proben = None
fb.mm[:] = bytes(fb.size)
fb.rect(300, 300, 5, 5, (12, 13, 14))
fb.flip_rechtecke([(300, 300, 5, 5)], skip_vsync=True)
check("der Bildwaechter repariert mit dem fertigen Bild",
      bytes(fb.mm) == bytes(fb._buf) and fb._auftraege is None
      and fb.mm[300 * 2560 + 1200] == 14)
FB._waechter_pruefen = _wp
fb._waechter_an = False
FB._wait_vsync = _wv
FB.auftrag_ausfuehrer = staticmethod(AUSFUEHRER)

print("Test 5: alle Ansichten")
A.SYSART_BASE = fm.SYSART_BASE = os.path.join(REPO, "frontend", "sysart")
# Miniaturen immer frisch rechnen: von der Karte kaemen sie als JPG und
# damit im zweiten Lauf um eine Spur anders als im ersten.
A._thumb_cache_get = lambda *a, **k: None
SPIELE = [("Spiel %02d mit Namen" % i, "game",
           ("/f/%d.sfc" % i, ".sfc", "SNES", "_Console/SNES", (0, "f", 0)))
          for i in range(40)]


def bauen(w, h):
    H.set_screen(w, h)
    g = H.make_frontend(page=1)
    fm.ART.auslagern = None
    g.cats = [("SNES", {"items": SPIELE, "folders": {}}, "SNES")] + [
        ("Kategorie %d" % i, {"items": SPIELE[:i + 2], "folders": {}}, "NES")
        for i in range(14)]
    g._spiel_infozeilen = lambda item, sk, maxc: (["1991"] * (len(item[0])
                                                             % 3), None)
    g.nav_path = []
    return g


for (w, h) in ((1920, 1080), (1080, 1920), (320, 240)):
    for seite, ansichten in ((0, ("liste", "raster", "galerie", "kachelwand",
                                  "dashboard", "karussell")),
                             (1, ("liste", "raster", "galerie",
                                  "coverflow"))):
        for ansicht in ansichten:
            laeufe = []
            viele = []
            for einzeln in (False, True):
                H.NOW[0] = 5000.0            # dieselbe Uhr (Laufschrift)
                g = bauen(w, h)
                g.page = seite
                g.cat_i = g.item_i = 0
                if seite:
                    g.ansicht_setzen(ansicht)
                else:
                    g.ansicht_haupt_setzen(ansicht)
                fm.ART.scaled.clear() if hasattr(fm.ART, "scaled") else None
                rufe[:] = []
                FB.auftrag_ausfuehrer = None if einzeln else staticmethod(_mit)
                bilder = []
                for _ in range(2):           # das Ersatzbild ist dann da
                    g._force_full_redraw = True
                    H.NOW[0] += 5
                    g.draw()
                for i in (1, 2, 3, 4, 3, 12, 13, 0):
                    H.NOW[0] += 0.5
                    vorher = len(rufe)
                    if seite:
                        alt_i, g.item_i = g.item_i, i
                        leicht = g._draw_navigate_items(alt_i)
                    else:
                        alt_i, g.cat_i = g.cat_i, i
                        leicht = g._draw_navigate_cats(alt_i)
                    if not leicht:
                        g.draw()
                    if not einzeln:
                        viele.append(len(rufe) - vorher)
                    bilder.append((bytes(g.fb.buf), bytes(g.fb.mm)))
                laeufe.append(bilder)
            FB.auftrag_ausfuehrer = staticmethod(AUSFUEHRER)
            check("%dx%d %s %-10s dasselbe Bild, hoechstens 2 Aufrufe"
                  % (w, h, "Haupt" if not seite else "Liste", ansicht),
                  laeufe[0] == laeufe[1] and max(viele) <= 2,
                  ([i for i, (a, b) in enumerate(zip(*laeufe)) if a != b],
                   viele))

import fe.bench as BENCH                                        # noqa: E402
import fe.settings as S                                         # noqa: E402
g = bauen(1920, 1080)
zeilen = []
with BENCH._Messbedingungen(A, fm, g, True):
    BENCH._abschnitt_x(zeilen.append, g, S, A, fm)
check("der Bench vergleicht alle zehn Ansichten (Abschnitt X)",
      len([z for z in zeilen if " ms " in z]) == 10
      and not any("--" in z[:8] and "nn" in z for z in zeilen), zeilen)
check("    und laesst alles, wie es war",
      "auftrag_ausfuehrer" not in g.fb.__dict__
      and FB.auftrag_ausfuehrer is AUSFUEHRER)
g.fb.rect(0, 0, 4, 4, (4, 4, 4))
with BENCH._Einzeln(g.fb):
    check("Abschnitt J und K messen einzeln", g.fb._auftraege is None
          and g.fb.auftrag_ausfuehrer is None)
check("    danach wird wieder gesammelt",
      g.fb.auftrag_ausfuehrer is not None)
_q = open(BENCH.__file__, encoding="utf-8").read()
check("    (beide stehen in diesem Block)", all(
    re.search(r"with _Einzeln\(getattr\(fe, \"fb\", None\)\):\n +"
              + n, _q) for n in ("_abschnitt_j", "_abschnitt_k")))

print("Test 6: Rueckfall")
g = bauen(640, 360)
g.fb.clear(fm.C_BG)
bytes(g.fb.buf)
FB.auftrag_ausfuehrer = staticmethod(lambda *a, **k: False)
gen = g.fb.full_redraw_gen
g.fb.rect(0, 0, 4, 4, (1, 2, 3))
bytes(g.fb.buf)
check("schlaegt es fehl: ab jetzt einzeln, und das Bild wird neu gebaut",
      FB.auftrag_ausfuehrer is None and g.fb.full_redraw_gen != gen)
g.fb.rect(0, 0, 4, 4, (1, 2, 3))
check("    und gezeichnet wird wieder",
      bytes(g.fb.buf[:4]) == g.fb.px((1, 2, 3)))
FB.auftrag_ausfuehrer = staticmethod(AUSFUEHRER)
_hat = A._HAT_AUFTRAG
A._HAT_AUFTRAG = False
check("eine aeltere Bibliothek: nicht da, kein Fehler",
      not A.auftraege_da()
      and not A.auftraege_ausfuehren(bytearray(64), 16, 4, 4,
                                     array.array("q")))
A._HAT_AUFTRAG = _hat
check("eine memoryview hat keine Adresse (dann wird einzeln gezeichnet)",
      A.puffer_adresse(memoryview(b"abcd")) is None)
g.blit(5, 5, 4, 4, memoryview(b"\x09\x08\x07\x00" * 16))
check("    und steht trotzdem da", bytes(
    g.fb.buf[5 * 2560 + 20:5 * 2560 + 24]) == b"\x09\x08\x07\x00")

print("Test 7: die mitgelieferten Bibliotheken")
for n in ("libdragend.so", "libdragend_neon.so", "libdragend_x86.so"):
    p1 = open(os.path.join(REPO, "frontend", n), "rb").read()
    p2 = open(os.path.join(REPO, "frontend", "c", n), "rb").read()
    arm = struct.unpack("<H", p1[18:20])[0] == 40
    check("%s: mit auftraege_ausfuehren, beide Kopien gleich" % n,
          b"auftraege_ausfuehren\0" in p1 and p1 == p2
          and arm == ("x86" not in n))
check("Python erwartet dieselbe Fassung",
      A.DRAGEND_LIB_VERSION == 10 == A._LIB.dragend_version())

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), fehler[:6]))
    sys.exit(1)
print("Alle Pruefungen bestanden.")
