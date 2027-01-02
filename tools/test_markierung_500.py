#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 500: "Markierungs-Schimmer: AUS" gilt auch in der Spieleliste.

NUTZER, mit zwei Fotos: Im Hauptmenue sei der Schimmer bei AUS weg, in der
Liste eines Systems leuchte die Zeile weiter. AUS hielt nur das Pulsieren
an, der Balken blieb ganz in der Systemfarbe."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402
fm = H.fm

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  " + str(extra)[:300]))
    if not cond:
        fails.append(label)


def anteil(f, farbe, kasten):
    """Wie viel von kasten hat genau diese Farbe?"""
    fb, (x, y, b, h) = f.fb, kasten
    soll = bytes((farbe[2], farbe[1], farbe[0]))
    n = 0
    for z in range(y, y + h):
        r = bytes(fb.buf[z * fb.stride + x * 4:z * fb.stride + (x + b) * 4])
        n += sum(r[i:i + 3] == soll for i in range(0, len(r), 4))
    return n / float(b * h)


def bild(f):
    """Ohne die Fusszeile: Dort wechselt der Text mit der Zeit."""
    st = f.fb.stride
    return bytes(f.fb.buf[:st * int(len(f.fb.buf) // st * 0.86)])


for breite, hoehe in ((1920, 1080), (640, 480), (320, 240)):
    # am MiSTer einzeln: breite=320
    if sys.argv[1:] and "breite=%d" % breite not in sys.argv:
        continue
    print("%dx%d" % (breite, hoehe))
    H.set_screen(breite, hoehe)
    for an in (True, False):
        wo = "AN" if an else "AUS"
        fm.pulse_effect_enabled = lambda an=an: an
        f = H.make_frontend(page=1)
        f._pulse_factor = lambda: 1.0
        f.item_i = 2
        f.draw()
        akzent = fm.accent_for(f._item_syskey(f.view["items"][2],
                                              f.view.get("syskey")))
        y = f.view["list_y"] + 2 * f.view["rowh"] - 3 * f.view["s"]
        balken = f._zeilen_spur[y]
        voll = anteil(f, akzent, balken)
        ruhig = anteil(f, f._markier_farben(akzent)[0], balken)
        if an:
            check("AN: der Balken hat die Systemfarbe", voll > 0.5, voll)
        else:
            s = f.view["s"]
            strich = anteil(f, akzent, (balken[0], y, 3 * s, balken[3]))
            check("AUS: ruhige Flaeche, nur links ein Strich", ruhig > 0.5
                  and 0 < voll < 0.15 and strich > 0.95,
                  (ruhig, voll, strich))
        vorher = bild(f)
        f._draw_dynamic_items()
        check("%s: der leichte Zeichenweg malt dasselbe" % wo,
              bild(f) == vorher)
        # einen Schritt weiter und zurueck: nichts bleibt stehen
        f.item_i = 3
        f.draw()
        f.item_i = 2
        f.draw()
        check("%s: nach hin und zurueck dasselbe Bild" % wo,
              bild(f) == vorher)
        # langer Name: die Laufschrift
        f.item_i = 1
        f.draw()
        a = bild(f)
        f.draw_list_row(1)
        check("%s: auch mit Laufschrift" % wo, bild(f) == a)

        f = H.make_frontend(page=0)
        f._pulse_factor = lambda: 1.0
        f.aktuelle_ansicht_haupt = lambda: "liste"
        f.cat_i = 1
        f.draw()
        vorher = bild(f)
        f._draw_dynamic_cats()
        check("%s: Hauptseite als Liste, beide Wege gleich" % wo,
              bild(f) == vorher)
        L = f.layout_cats()
        k = (L["ox"] - 4 * L["s"],
             L["y0"] + (f.cat_i - f.cat_scroll) * L["rowh"] - 4 * L["s"],
             60 * L["s"], 11 * L["s"])
        akzent = fm.accent_for(f.cats[1][2])
        voll = anteil(f, akzent, k)
        check("%s: Hauptseite, %s" % (wo, "Systemfarbe" if an else "ruhig"),
              voll > 0.4 if an else 0 < voll < 0.1, voll)

print("Farben")
fm.pulse_effect_enabled = lambda: False
for name in fm.THEME_ORDER:
    fm.apply_theme(name)
    hell = [sum(a * b for a, b in zip(c, (3, 6, 1))) / 10.0
            for c in f._markier_farben(fm.accent_for("SNES"))
            + (fm.C_BG,)]
    check("%s: Schrift gut lesbar, Flaeche zu sehen" % name,
          abs(hell[0] - hell[1]) > 90 and f._markier_farben(
              fm.accent_for("SNES"))[0] != fm.C_BG, hell)
print("FEHLER: %s" % fails if fails else "Alles in Ordnung.")
sys.exit(1 if fails else 0)
