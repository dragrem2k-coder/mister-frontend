#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dashboard: wandert das Fenster, wird die Liste in einem Zug gezeichnet
(Build 461).

  1. _dash_zeilen_zeichnen() malt dieselben Bildpunkte wie eine Zeile nach
     der anderen - auf fuenf Bildschirmen, mit langen Namen, Umlauten, einer
     halb leeren Liste, mit und ohne libdragend.
  2. fb.texte() ist dasselbe wie text() fuer jeden Eintrag, auch ueber den
     Rand hinaus.
  3. Ein Schritt mit wanderndem Fenster holt den Hintergrund der Liste
     einmal und zaehlt die Kategorien einmal.
  4. Der Merker fuer die Zahlen ueberlebt den Schritt nicht, auch nicht
     nach einem Fehler.

Ausfuehren:
    python3 tools/test_dashboard_461.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


NAMEN = ["SNES", "Grüße aus Straßburg", "X", "Ein sehr langer Name fuer eine "
         "Kategorie, der nirgends ganz hineinpasst"] + [
             "System %d" % i for i in range(26)]


def kats(n):
    return [(name, {"folders": {}, "items": [
        ("S%d" % k, "game", ("/x/%d.sfc" % k, ".sfc", "SNES", "_Console/SNES",
                             (2, "f", 1))) for k in range(i * 37 % 1200)]},
        "SNES" if i % 3 else None) for i, name in enumerate(NAMEN[:n])]


def bauen(w, h, n):
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    f.cats = kats(n)
    f._weihnacht_an = False
    f.aktuelle_ansicht_haupt = lambda *a, **k: "dashboard"
    f._kat_zahlen_cache = None
    return f


print("Test 1: dieselben Bildpunkte")
schlecht, faelle = [], 0
for w, h in ((1920, 1080), (1280, 720), (1080, 1920), (640, 480),
             (320, 240)):
    for n in (30, 5):
        f = bauen(w, h, n)
        KL = f.kat_layout()
        geo = f.dashboard_geometrie(KL)
        anzahl = min(geo["zeilen"], n)
        for c_da in (True, False):
            if not c_da:
                f.fb.auftrag_ausfuehrer = None
                f.fb._auftraege = None
            for ab in {0, max(0, n - anzahl)}:
                f.cat_scroll = ab
                for markiert in {0, anzahl - 1, anzahl // 2}:
                    bilder = []
                    for weg in (0, 1):
                        f.fb.clear((40, 10, 90))
                        f._flip_spuren = []
                        if weg:
                            f._dash_zeilen_zeichnen(geo, anzahl, markiert)
                        else:
                            for p in range(anzahl):
                                f._dash_zeile_zeichnen(
                                    geo, p, ab + p, p == markiert, True)
                        sp, f._flip_spuren = f._flip_spuren, None
                        bilder.append((bytes(f.fb.buf), sp))
                    faelle += 1
                    if bilder[0][0] != bilder[1][0]:
                        schlecht.append((w, h, n, c_da, ab, markiert))
                    # Was gemeldet wird, deckt dieselbe Hoehe ab
                    def grenzen(sp):
                        return (min(r[1] for r in sp),
                                max(r[1] + r[3] for r in sp),
                                min(r[0] for r in sp),
                                max(r[0] + r[2] for r in sp))
                    if grenzen(bilder[0][1]) != grenzen(bilder[1][1]):
                        schlecht.append(("Rechteck", w, h, ab, markiert))
check("%d Faelle" % faelle, not schlecht, schlecht[:3])

print()
print("Test 2: texte() wie text()")
f = bauen(640, 480, 5)
liste = [(10, 10, "Hallo", 2, (1, 2, 3), (4, 5, 6)),
         (600, 40, "ragt hinaus", 2, (200, 2, 3), (4, 5, 6)),
         (10, 470, "unten zu tief", 3, (1, 200, 3), (4, 5, 6)),
         (-5, 90, "links", 2, (1, 2, 200), (4, 5, 6)),
         (10, 120, "", 2, (1, 2, 3), (4, 5, 6)),
         (10, 150, "Ümläut ß", 1, (9, 9, 9), (0, 0, 0))]
for name, teil in (("alles im Bild", liste[:1] + liste[5:]),
                   ("mit Raendern", liste), ("leer", [])):
    for c_da in (True, False):
        alt = f.fb.auftrag_ausfuehrer
        if not c_da:
            f.fb.auftrag_ausfuehrer = None
        b = []
        for weg in (0, 1):
            f.fb.clear((40, 10, 90))
            if weg:
                f.fb.texte(teil)
            else:
                for z in teil:
                    f.fb.text(*z)
            b.append(bytes(f.fb.buf))
        f.fb.auftrag_ausfuehrer = alt
        check("%s, %s" % (name, "C" if c_da else "Python"), b[0] == b[1])

print()
print("Test 3: ein Schritt mit wanderndem Fenster")
f = bauen(1920, 1080, 30)
f.cat_i = 0
f.draw()
sicht = f.cats_visible
f.cat_i = sicht - 1
f.draw()
zaehlen, holen, einzeln = [], [], []
_t, _r, _e = (f._kat_titel_bereit, f._restore_row_bg, f._dash_zeile_zeichnen)
f._kat_titel_bereit = lambda: (zaehlen.append(1), _t())[1]
f._restore_row_bg = lambda *a, **k: (holen.append(a), _r(*a, **k))[1]
f._dash_zeile_zeichnen = lambda *a, **k: (einzeln.append(a), _e(*a, **k))[1]
f.cat_i = sicht
f.draw()
check("das Fenster ist gewandert", f.cat_scroll == 1, f.cat_scroll)
check("keine Zeile einzeln", einzeln == [], len(einzeln))
check("der Hintergrund der Liste einmal",
      len([a for a in holen if a[1] == f.dashboard_geometrie(
          f.kat_layout())["oben"]]) == 1, holen)
check("einmal gezaehlt", len(zaehlen) == 1, len(zaehlen))
del zaehlen[:], einzeln[:]
f.cat_i = sicht - 1
f.draw()
check("innerhalb des Fensters: zwei Zeilen einzeln", len(einzeln) == 2
      and len(zaehlen) == 1, (len(einzeln), len(zaehlen)))

print()
print("Test 4: der Merker lebt nur einen Schritt")
check("nach dem Schritt leer", f._kat_zug is None)
f._dash_tafel_zeichnen = lambda *a: 1 / 0
try:
    f._draw_cats_stil("dashboard", None, False)
    kam = False
except ZeroDivisionError:
    kam = True
check("auch nach einem Fehler", kam and f._kat_zug is None)
del f._dash_tafel_zeichnen
f.cats = kats(30)
f.cats[0][1]["items"].extend(f.cats[1][1]["items"])
f._kat_zahlen_cache = None
f._kat_titel = None
vor = f._kat_eintraege(0)
check("geaenderte Kategorien zaehlen neu", vor == 37, vor)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLE TESTS ERFOLGREICH")
