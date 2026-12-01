#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Markierungsbalken mit Hintergrundbild (Build 374).

NUTZER, mit Foto: "wenn ich ein Hintergrundbild habe und etwas auswaehlen
will, sind die Markierungsbalken viel laenger als die eigentliche Schrift
- so wird teilweise viel vom Hintergrundbild verdeckt."

GEPRUEFT WIRD:
  1. _markier_breite(): ohne Bild die volle Breite, mit Bild die Schrift
     plus je 4 Punkte Rand, nie breiter als voll.
  2. Hauptseite (Liste) und Spieleliste mit Hintergrundbild: der Balken
     endet hinter der Schrift; rechts davon steht das Bild. Die Spur
     (was beim Weitergehen geraeumt wird) ist genau so breit.
  3. Ohne Bild: wie bisher die volle Breite.
  4. Weiterblaettern ueber den leichten Weg ergibt dasselbe Bild wie ein
     voller Neuaufbau - und laesst keinen Rest des alten Balkens stehen.

Ausfuehren:
    python3 tools/test_markierung_schmal.py
"""
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def bild_vorlage(fb):
    """Ein buntes Hintergrundbild (Streifen), so gross wie der Schirm."""
    zeile = bytearray()
    for x in range(fb.width):
        zeile += bytes(((x * 7) % 256, (x * 3) % 256, 90, 0))
    return bytes(zeile) * fb.height


H.set_screen(1920, 1080)

# ---------------------------------------------------------------------------
print("Test 1: die Breite")
# ---------------------------------------------------------------------------
fe = H.make_frontend(page=0)
fe.fb.hintergrund_setzen(None, None)
check("ohne Bild: volle Breite", fe._markier_breite(900, 5, 3) == 900)
fe.fb.hintergrund_setzen(bild_vorlage(fe.fb), ("test",))
check("mit Bild: Schrift plus Rand", fe._markier_breite(900, 5, 3)
      == 5 * 24 + 24)
check("mit Bild: nie breiter als voll", fe._markier_breite(100, 50, 3)
      == 100)
check("mit Bild: mindestens ein Zeichen breit",
      fe._markier_breite(900, 0, 3) == 24)

# ---------------------------------------------------------------------------
print()
print("Test 2: Hauptseite mit Bild")
# ---------------------------------------------------------------------------
fe._force_full_redraw = True
fe.fb.mark_full_redraw()
fe.draw()
L = getattr(fe, "_kat_layout", None)
sel_y = [y for y, sp in fe._kat_spur.items() if sp[2] > 0]
spuren = dict(fe._kat_spur)
name = fe.cats[fe.cat_i][0]
s = fm._skala(fe.fb.width, fe.fb.height)
breiten = sorted(set(sp[2] for sp in spuren.values()))
markiert = [sp for sp in spuren.values() if sp[3] > 8 * s]
check("die markierte Zeile hat eine Spur", len(markiert) == 1, markiert)
if markiert:
    mx, my, mw, mh = markiert[0]
    check("... so breit wie die Schrift plus Rand",
          mw == min(len(name), 999) * 8 * s + 8 * s
          or mw == fe._markier_breite(mw + 1, len(name), s),
          (mw, len(name)))
    # Rechts neben dem Balken steht das Bild.
    zl = fe.fb.stride
    px_x = mx + mw + 6 * s
    o = (my + mh // 2) * zl + px_x * 4
    check("rechts neben dem Balken steht das Hintergrundbild",
          bytes(fe.fb.buf[o:o + 3]) == bytes(fe.fb.hintergrund[o:o + 3]),
          (bytes(fe.fb.buf[o:o + 4]), bytes(fe.fb.hintergrund[o:o + 4])))
    o2 = (my + 1) * zl + (mx + 2) * 4
    check("im Balken steht nicht das Bild",
          bytes(fe.fb.buf[o2:o2 + 3]) != bytes(fe.fb.hintergrund[o2:o2 + 3]))

    # Der Puls-Takt zeichnet die markierte Zeile selbst neu - auch dort
    # schmal.
    fe._draw_dynamic_cats()
    check("der Puls-Takt zeichnet den Balken genauso schmal",
          bytes(fe.fb.buf[o:o + 3]) == bytes(fe.fb.hintergrund[o:o + 3]))

# Weiterblaettern ueber den leichten Weg = voller Neuaufbau
alt = fe.cat_i
fe.cat_i = (fe.cat_i + 1) % len(fe.cats)
leicht = fe._draw_navigate_cats(alt)
if not leicht:
    fe.draw()
nach_leicht = bytes(fe.fb.buf)
fe._force_full_redraw = True
fe.fb.mark_full_redraw()
fe.draw()
check("Hauptseite: weitergeblaettert = voller Neuaufbau (kein Rest)",
      nach_leicht == bytes(fe.fb.buf), leicht)

# ---------------------------------------------------------------------------
print()
print("Test 3: Spieleliste mit Bild")
# ---------------------------------------------------------------------------
fl = H.make_frontend(page=1, titles=["Alpha", "Beta Langer Name", "Gamma"])
fl.fb.hintergrund_setzen(bild_vorlage(fl.fb), ("test",))
fl._force_full_redraw = True
fl.fb.mark_full_redraw()
fl.draw()
sp = [v for v in fl._zeilen_spur.values() if v[3] > 8 * s]
check("die markierte Zeile hat eine Spur", len(sp) == 1, sp)
if sp:
    x0, y0, w0, h0 = sp[0]
    voll = fl.view["list_right"] - fl.view["list_x"] - 2 * s
    check("... schmaler als die volle Breite", w0 < voll, (w0, voll))
fl.item_i = 1
leicht = fl._draw_navigate_items(0)
if not leicht:
    fl.draw()
nach = bytes(fl.fb.buf)
fl._force_full_redraw = True
fl.fb.mark_full_redraw()
fl.draw()
check("Spieleliste: weitergeblaettert = voller Neuaufbau (kein Rest)",
      nach == bytes(fl.fb.buf), leicht)

# ---------------------------------------------------------------------------
print()
print("Test 4: ohne Bild wie bisher")
# ---------------------------------------------------------------------------
fo = H.make_frontend(page=1, titles=["Alpha", "Beta"])
fo.fb.hintergrund_setzen(None, None)
fo._force_full_redraw = True
fo.fb.mark_full_redraw()
fo.draw()
sp = [v for v in fo._zeilen_spur.values() if v[3] > 8 * s]
voll = fo.view["list_right"] - fo.view["list_x"] - 2 * s
check("ohne Bild: der Balken ist so breit wie die Liste",
      sp and sp[0][2] == voll, (sp, voll))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
