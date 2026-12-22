#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Was im Puffer steht, muss auf den Schirm - in jeder Ansicht (Build 441).

GEFUNDEN MIT EINEM ZUFALLSLAUF ueber die echte Hauptschleife (tausende
Schritte, sechs Bildgroessen), der nach jedem Schritt drei Bilder
vergleicht: den Schirm, den Puffer und einen vollen Neuaufbau.

  1. Galerie und Coverflow der Spieleliste: war der neue Text laenger als
     der vorige, kamen seine unteren Zeilen nie auf den Schirm.
  2. Karussell bei 720p: die Unterlaengen der Namen unter den Nachbarn.
  3. Hauptseite als Liste: Kategorie mit Abzeichen -> Kategorie ohne: Rand
     und Schatten der alten Karte blieben stehen.
  4. Dashboard hochkant: Beschriftung lief aus dem Feld.
  5. Und schneller: der Seitenwechsel der Galerie-Leiste in der
     Spieleliste ohne vollen Aufbau; auf der Hauptseite bleibt dieselbe
     Karte stehen, statt die Spalte jedes Mal neu zu fuellen.

Ausfuehren:
    python3 tools/test_schirm_441.py
"""
import os
import sys

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                        # noqa: E402

fm = H.fm
import fe.art as A                                          # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


class Zaehler(object):
    """fb.clear, fb.flip und _bg_fill mitzaehlen."""

    def __init__(self, f):
        self.f, self.clear, self.flip, self.bg = f, 0, 0, 0
        fb = f.fb
        ec, ef, eb = fb.clear, fb.flip, f._bg_fill

        def clear(*a, **k):
            self.clear += 1
            return ec(*a, **k)

        def flip(*a, **k):
            self.flip += 1
            return ef(*a, **k)

        def bg(*a, **k):
            self.bg += 1
            return eb(*a, **k)
        fb.clear, fb.flip, f._bg_fill = clear, flip, bg

    def stand(self):
        return self.clear, self.flip, self.bg


def schritte(f, setzen, zuege, zeichnen=None):
    """Nach jedem Schritt: Schirm == Puffer, Puffer == voller Aufbau?
    (Schirm-Fehler, Aufbau-Fehler, volle Aufbauten beim Blaettern)."""
    fb = f.fb
    schirm = aufbau = voll = 0
    z = Zaehler(f)
    for zug in zuege:
        c0 = z.clear
        alt = setzen(zug)
        if not (zeichnen and zeichnen(alt)):
            f.draw()
        voll += z.clear - c0
        if bytes(fb.mm) != bytes(fb.buf):
            schirm += 1
            fb.mm[:] = fb.buf
        ist = bytes(fb.buf)
        f._force_full_redraw = True
        f.draw()
        if bytes(fb.buf) != ist:
            aufbau += 1
    return schirm, aufbau, voll


# ---------------------------------------------------------------------------
print("Test 1: Spieleliste - Galerie, Coverflow, Raster")
# ---------------------------------------------------------------------------
_docs = fm.docs_synopsis
fm.docs_synopsis = lambda sk, name, *a: (
    "Lorem gjpqy ipsum dolor " * (5 * (int(name.split()[1]) * 5 % 7)) or None)
try:
    for w, h in ((1920, 1080), (1280, 720), (320, 240)):
        for ansicht in ("galerie", "coverflow", "raster"):
            H.set_screen(w, h)
            f = H.make_frontend(page=1)
            n_, node, _k = f.cats[f.cat_i]
            f.cats[f.cat_i] = (n_, node, "SNES")
            node["folders"] = {}
            node["items"] = [(("Spiel %d " % i) * (1 + i % 4), "game",
                              ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
                             for i in range(45)]
            node.pop("_display_items_cache", None)
            f._spiel_infozeilen = lambda item, sk, maxc: (
                ["Zeile %d gjpq" % k
                 for k in range(int(item[0].split()[1]) * 3 % 8)], None)
            f.ansicht_setzen(ansicht)
            f.item_i = 0
            f._force_full_redraw = True
            f.draw()

            def setzen(d):
                f.item_i = (f.item_i + d) % 45
            s, a, v = schritte(f, setzen, [1] * 26 + [-1] * 6)
            was = "%dx%d %s" % (w, h, ansicht)
            check("%s: jeder Schritt kommt ganz auf den Schirm" % was,
                  s == 0, s)
            check("%s: und ist dasselbe Bild wie ein voller Aufbau" % was,
                  a == 0, a)
            if ansicht == "galerie":
                check("%s: auch der Seitenwechsel der Leiste ohne vollen "
                      "Aufbau" % was, v == 0, v)
finally:
    fm.docs_synopsis = _docs

# ---------------------------------------------------------------------------
print()
print("Test 2: Hauptseite - alle Ansichten, mit Spruengen")
# ---------------------------------------------------------------------------
for w, h in ((1280, 720), (1920, 1080), (1080, 1920), (320, 240)):
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    f.cats = [(("Kagjpqy (%d) " % i) * (1 + i % 4),
               {"items": [("x", "game", None)] * (i % 3),
                "folders": dict((str(k), {}) for k in range(i % 2))}, "SNES")
              for i in range(19)]
    for ansicht in ("liste", "raster", "galerie", "kachelwand", "dashboard",
                    "karussell"):
        f.ansicht_haupt_setzen(ansicht)
        f.cat_i = 0
        f._force_full_redraw = True
        f.draw()

        def setzen(d):
            f.cat_i = (f.cat_i + d) % 19
        s, a, _v = schritte(f, setzen, [1, 5, -5, 7, -1, 1, 1, -1] * 3)
        check("%dx%d %s: Schirm und Aufbau stimmen" % (w, h, ansicht),
              s == 0 and a == 0, (s, a))

# ---------------------------------------------------------------------------
print()
print("Test 3: Hauptseite als Liste - Kategorien mit und ohne Abzeichen")
# ---------------------------------------------------------------------------
BILDER = {"A": (304, 399), "B": (304, 399), "C": (200, 500)}


def bild(pfad, w, h, *a, **k):
    n = os.path.basename(pfad)[:1]
    if n not in BILDER:
        return None
    b, hh = BILDER[n]
    if n == "C":                         # bildhoch, wie ein eigenes Bild
        b, hh = min(b, w), min(hh, h)
    else:                                # wie die mitgelieferten: 3:4
        m = min(1.0, w / float(b), h / float(hh))
        b, hh = int(b * m), int(hh * m)
    return (b, hh, bytes(bytearray([ord(n), 40, 20, 255]) * (b * hh)))


_gs = fm.ART.get_scaled
_ck = fm._category_art_key
fm.ART.get_scaled = bild
fm._category_art_key = lambda name, sk: name[:1]
try:
    for w, h in ((1920, 1080), (1280, 720), (640, 480), (320, 240)):
        H.set_screen(w, h)
        f = H.make_frontend(page=0)
        # A/B: gleiche Karte, C: anderes Mass, X: keins
        f.cats = [(n + " Name", {"items": [], "folders": {}}, None)
                  for n in "ABXACXBCBA"]
        f.ansicht_haupt_setzen("liste")
        for weg in ("voller Zeichenweg", "leichter Weg"):
            f.cat_i = 0
            f._force_full_redraw = True
            f.draw()

            def setzen(d):
                alt = f.cat_i
                f.cat_i = (f.cat_i + d) % len(f.cats)
                return alt
            genommen = [0]

            def zeichnen(alt):
                r = f._draw_navigate_cats(alt)
                genommen[0] += bool(r)
                return r
            s, a, _v = schritte(f, setzen, [1] * 9 + [-1] * 9 + [1, 3, -2],
                                zeichnen if weg == "leichter Weg" else None)
            check("%dx%d %s: Schirm und Aufbau stimmen" % (w, h, weg),
                  s == 0 and a == 0, (s, a))
            if weg == "leichter Weg":
                check("%dx%d: der leichte Weg wurde wirklich genommen"
                      % (w, h), genommen[0] >= 4, genommen[0])
    H.set_screen(1920, 1080)
    f = H.make_frontend(page=0)
    f.cats = [(n + " Name", {"items": [], "folders": {}}, None)
              for n in "ABAB"]
    f.ansicht_haupt_setzen("liste")
    f.cat_i = 0
    f._force_full_redraw = True
    f.draw()
    z = Zaehler(f)
    f.cat_i = 1
    check("A -> B: leichter Weg", f._draw_navigate_cats(0))
    check("dieselbe Karte: die Spalte wird NICHT freigeraeumt",
          z.bg == 0, z.bg)
    # Zwischen Textzeile und Karte bleiben ein paar Bildzeilen frei. Ist
    # diese Luecke nicht mitgemeldet, kopiert der Schritt das ganze Band
    # (1080p: 4,2 statt 1,5 MB). Auch beim Sprung vom Ende zum Anfang.
    for w, h in ((1920, 1080), (1280, 720), (640, 480), (320, 240)):
        H.set_screen(w, h)
        g = H.make_frontend(page=0)
        g.cats = [("ABXC"[k % 4] + " Name", {"items": [], "folders": {}},
                   None) for k in range(g.cats_visible)]
        g.ansicht_haupt_setzen("liste")
        g.cat_i = 0
        g._force_full_redraw = True
        g.draw()
        baender = []
        _fr = g.fb.flip_rows
        g.fb.flip_rows = lambda *a, **k: (baender.append(a), _fr(*a, **k))
        n = len(g.cats)
        leicht = 0
        for ziel in list(range(1, n)) + [0, n - 1, 0]:
            alt, g.cat_i = g.cat_i, ziel
            if g._draw_navigate_cats(alt):
                leicht += 1
            else:
                g.draw()
        check("%dx%d: kein Schritt kopiert das ganze Band" % (w, h),
              leicht >= 3 and not baender, (leicht, len(baender), n))
    f.fb.mark_full_redraw()
    f.cat_i = 2
    H.set_screen(1920, 1080)
    f._draw_navigate_cats(1)
    check("Puffer nicht mehr unserer: sie wird freigeraeumt", z.bg >= 1,
          z.bg)
finally:
    fm.ART.get_scaled = _gs
    fm._category_art_key = _ck

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
