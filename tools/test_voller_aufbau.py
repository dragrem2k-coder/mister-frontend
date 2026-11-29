#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ein verlangter voller Aufbau raeumt frei (Build 360).

DER BEFUND, sein Foto vom 29.11.: nach Resident Evil stand unter der
Liste ein Rest der Leiste "Wie war's?" (Build 346) - "Resident Evil
0h 20min", der Spielspass in Gelb -, darueber der Musiktitel und die
letzte Listenzeile. Die Leiste malt ueber das fertige Bild, ohne
clear(). Danach setzte das Frontend _force_full_redraw und zeichnete
neu - aber der Aufbau der Liste fragte nur, ob sich Kategorie und
Puffer-Generation geaendert hatten, und nahm den schnellen Weg:
Listenblock, Panel und Fusszeile neu, alles andere blieb stehen.

GEPRUEFT WIRD, jeweils gegen eine zweite Instanz, die frisch zeichnet:
  1. Seite 1 (Liste): Leiste ueber dem Bild, dann wie nach einem Spiel
     zurueck - der Schirm ist das frische Bild.
  2. Dasselbe mit irgendeinem Rest im Puffer, ueber den Weg der
     Hauptschleife (erst der leichte Pfad, der lehnt ab, dann draw()).
  3. Seite 0 (Hauptseite, Liste): derselbe Rest, derselbe Weg.
  4. Danach ist das Verlangen eingeloest: der naechste Schritt nimmt
     wieder den leichten Pfad, und das Bild stimmt weiter.

Ausfuehren:
    python3 tools/test_voller_aufbau.py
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


TITEL = ["Spiel %02d" % i for i in range(40)]


def instanz(page, b=1920, h=1080):
    H._zwischenspeicher_leeren()
    H.set_screen(b, h)
    f = H.make_frontend(page=page, titles=TITEL)
    f.ansicht_setzen("liste")
    try:
        f.ansicht_haupt_setzen("liste")
    except Exception:                                    # noqa: BLE001
        pass
    f._force_full_redraw = True
    f.draw()
    return f


def frisch(f, ref):
    """ref auf denselben Stand wie f bringen und ganz neu zeichnen."""
    ref.page, ref.cat_i, ref.item_i = f.page, f.cat_i, f.item_i
    ref.scroll, ref.cat_scroll = f.scroll, f.cat_scroll
    ref.fb.mark_full_redraw()
    ref._force_full_redraw = True
    ref.draw()
    return bytes(ref.fb.mm)


def rest_malen(f):
    """Irgendetwas ueber das Bild, ohne clear() - unten ueber die ganze
    Breite, wie die Leiste."""
    fb = f.fb
    fb.rect(0, fb.height - 200, fb.width, 200, (200, 30, 30))
    fb.text(20, fb.height - 150, "REST", 3, (255, 255, 0))
    fb.flip()


def hauptschleife_schritt(f, neu):
    """So zeichnet die Hauptschleife einen Schritt: erst der leichte
    Pfad, lehnt er ab, der volle."""
    if f.page == 1:
        alt = f.item_i
        f.item_i = neu
        if not f._draw_navigate_items(alt):
            f.draw()
    else:
        alt = f.cat_i
        f.cat_i = neu
        if not f._draw_navigate_cats(alt):
            f.draw()


for b, h in ((1920, 1080), (320, 240)):
    print("--- %dx%d ---" % (b, h))
    # -------------------------------------------------------------------
    print("Test 1: die Leiste 'Wie war's?' und zurueck")
    # -------------------------------------------------------------------
    f = instanz(1, b, h)
    ref = instanz(1, b, h)
    f.item_i = 5
    f._force_full_redraw = True
    f.draw()
    f._wertung_leiste_zeichnen("Resident Evil", 1200, 72)
    check("die Leiste steht auf dem Schirm", bytes(f.fb.mm) != frisch(f, ref))
    f._wertung_fertig(None, "PSX", "Resident Evil")
    check("danach: der Schirm ist das frische Bild",
          bytes(f.fb.mm) == frisch(f, ref))
    check("und das Verlangen ist eingeloest (ohne leichten Pfad)",
          f._force_full_redraw is False)
    check("und der Puffer auch", bytes(f.fb.buf) == bytes(ref.fb.buf))

    # -------------------------------------------------------------------
    print("Test 2: ein Rest, dann ein Schritt wie in der Hauptschleife")
    # -------------------------------------------------------------------
    rest_malen(f)
    f._force_full_redraw = True
    hauptschleife_schritt(f, 6)
    check("Seite 1: der Schirm ist das frische Bild",
          bytes(f.fb.mm) == frisch(f, ref))

    # -------------------------------------------------------------------
    print("Test 4: das Verlangen ist eingeloest")
    # -------------------------------------------------------------------
    check("nach dem vollen Aufbau steht es nicht mehr",
          f._force_full_redraw is False)
    gen = f.fb.full_redraw_gen
    hauptschleife_schritt(f, 7)
    check("der naechste Schritt ist wieder der leichte, ohne clear()",
          f.fb.full_redraw_gen == gen)
    check("und das Bild stimmt", bytes(f.fb.mm) == frisch(f, ref))

    # -------------------------------------------------------------------
    print("Test 3: Hauptseite")
    # -------------------------------------------------------------------
    g = instanz(0, b, h)
    gref = instanz(0, b, h)
    n_kat = len(g.cats)
    check("die Hauptseite hat mindestens zwei Kategorien", n_kat >= 2, n_kat)
    g.cat_i = 0
    g._force_full_redraw = True
    g.draw()
    rest_malen(g)
    g._force_full_redraw = True
    hauptschleife_schritt(g, 1)
    check("Seite 0: der Schirm ist das frische Bild",
          bytes(g.fb.mm) == frisch(g, gref))
    rest_malen(g)
    g._force_full_redraw = True
    g.draw()
    check("Seite 0, direkt draw(): ebenso",
          bytes(g.fb.mm) == frisch(g, gref))

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
