#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seitenweises Blaettern haelt am Anfang und Ende der Liste an (Build 463).

NUTZER: "kurz bevor man das Ende erreicht, landet man ploetzlich wieder am
Anfang der Liste (mit einem gewissen Versatz) ... Nach einigem Hin- und
Herblaettern konnte ich das Systemmenue nicht mehr finden."

  1. nav_anwenden(): fuer jede Laenge und Weite kommt man mit "rechts" ans
     Ende und mit "links" an den Anfang, nie rueckwaerts, nichts wird
     uebersprungen, und am Rand bleibt man stehen.
  2. Ein Eintrag weit laeuft weiter herum.
  3. Reihen im Raster und in der Kachelwand: erste und letzte Reihe halten,
     die Spalte bleibt.
  4. Dasselbe durch die echte Hauptschleife, in jeder Ansicht. "System" ist
     durch Blaettern zu erreichen.

Ausfuehren:
    python3 tools/test_blaettern_ende_463.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


class Inp:
    def __init__(self, sprung=1, gestaut=0):
        self.k, self.g = sprung, gestaut

    def sprung_abholen(self):
        return self.k

    def gestaute_schritte(self, act, maximal=None):
        return self.g


class Fe:
    """Nur die Felder, die nav_anwenden() anfasst"""

    def __init__(self, i, n, page=1, **k):
        self.page, self.n = page, n
        self.item_i = self.cat_i = i
        self.cats = list(range(n))
        self.inp = Inp(**k)

    def marquee_reset(self):
        pass

    def geh(self, act, weite, **k):
        fm.Frontend.nav_anwenden(self, act, list(range(self.n)), weite, **k)
        return self.item_i if self.page else self.cat_i


def weg(i, n, act, weite, mal=60, page=1, **k):
    f = Fe(i, n, page)
    return [i] + [f.geh(act, weite, **k) for _ in range(mal)]


print("Test 1: eine Seite weiter")
schlecht = []
for n in range(1, 42):
    for w in range(2, 24):
        for page in (0, 1):
            r = weg(0, n, "right", w, page=page)
            li = weg(n - 1, n, "left", w, page=page)
            if r[-1] != n - 1 or li[-1] != 0 \
                    or any(not 0 <= b - a <= w for a, b in zip(r, r[1:])) \
                    or any(not 0 <= a - b <= w for a, b in zip(li, li[1:])) \
                    or any(b - a != w and b != n - 1
                           for a, b in zip(r, r[1:])) \
                    or any(a - b != w and b != 0
                           for a, b in zip(li, li[1:])):
                schlecht.append((n, w, page, r[:8], li[:8]))
check("41 Laengen, 22 Weiten, beide Seiten: immer vorwaerts bis zum Rand, "
      "dort bleibt es stehen", not schlecht, schlecht[:2])
check("der gemeldete Fall: 20 Kategorien, 15 je Seite",
      weg(0, 20, "right", 15, 3, page=0) == [0, 15, 19, 19],
      weg(0, 20, "right", 15, 3, page=0))
check("und zurueck", weg(19, 20, "left", 15, 3, page=0) == [19, 4, 0, 0])
f = Fe(3, 100, gestaut=4)
check("gestaute Druecke zaehlen weiter mit", f.geh("right", 10) == 53,
      f.item_i)
check("auch die halten am Ende", f.geh("right", 10) == 99, f.item_i)
f = Fe(0, 0)
check("leere Liste und keine Kategorien: kein Fehler",
      f.geh("right", 5) == 0 and Fe(0, 0, 0).geh("right", 5) == 0)

print("Test 2: ein Eintrag weiter laeuft herum")
check("vom letzten auf den ersten und zurueck",
      weg(9, 10, "down", 1, 1) == [9, 0] and weg(0, 10, "up", 1, 1) == [0, 9]
      and weg(9, 10, "right", 1, 1) == [9, 0]
      and weg(0, 10, "left", 1, 1) == [0, 9])
f = Fe(7, 10, sprung=4)
check("3x/4x haelt erst an, dann geht es herum (Build 336)",
      [f.geh("down", 1), f.geh("down", 1)] == [9, 0])

print("Test 3: Reihen")
schlecht = []
for n in range(1, 40):
    for sp in range(2, 9):
        for i in range(n):
            for act in ("down", "up"):
                for zahl in (1, 2, 3):
                    f = Fe(i, n, gestaut=zahl - 1)
                    ist = f.geh(act, sp, reihe=True)
                    letzte = (n - 1) // sp
                    z = i // sp + (zahl if act == "down" else -zahl)
                    z = max(0, min(letzte, z))
                    soll = min(n - 1, z * sp + i % sp)
                    if ist != soll:
                        schlecht.append((n, sp, i, act, zahl, ist, soll))
check("Spalte bleibt, erste und letzte Reihe halten", not schlecht,
      schlecht[:3])
f = Fe(8, 20, sprung=3)
check("mit 3x ebenso", f.geh("down", 5, reihe=True) == 18, f.item_i)
f = Fe(4, 5)
check("nur eine Spalte: laeuft herum wie eine Liste",
      f.geh("down", 1, reihe=True) == 0)


class _Ende(BaseException):
    pass


def fahren(page, ansicht, folge, start=0, n=None):
    """run() mit diesen Tasten. -> Platz nach jeder Taste"""
    H.set_screen(1920, 1080)
    f = H.make_frontend(page=page, titles=[
        "Spiel %03d" % k for k in range(n)] if page and n else None)
    if page == 0:
        system = [c for c in f.cats if c[0] == "System"][0]
        f.cats = [("Kategorie %02d" % k, f.cats[0][1], f.cats[0][2])
                  for k in range(n - 1)] + [system]
        f.aktuelle_ansicht_haupt = lambda *a, **k: ansicht
        f.cat_i = start
    else:
        f.aktuelle_ansicht = lambda *a, **k: ansicht
        f.item_i = start
    f._weihnacht_an = False
    # Der Ausstieg beendet den Prozess (os._exit) - hier nicht
    f._beenden = lambda *a, **k: None
    f.inp.wache_starten = lambda *a, **k: None
    f.play_boot_animation = lambda *a, **k: None
    f._show_max_level_boot_effect = lambda *a, **k: None
    f.inp = Taub(f.inp)
    rest, orte = list(folge), []

    def naechste():
        H.NOW[0] += 1.0
        orte.append(f.cat_i if page == 0 else f.item_i)
        if not rest:
            raise _Ende()
        return rest.pop(0)
    f.next_action = naechste
    alt = (fm.setup_wizard_done, fm.update_check_enabled,
           fm.crt_pending_confirm)
    fm.setup_wizard_done = lambda: True
    fm.update_check_enabled = fm.crt_pending_confirm = lambda: False
    try:
        f.run()
    except _Ende:
        pass
    finally:
        (fm.setup_wizard_done, fm.update_check_enabled,
         fm.crt_pending_confirm) = alt
    sp = getattr(f, "_kat_raster_spalten" if page == 0
                 else "_raster_spalten", 1)
    return orte, sp, f


class Taub:
    """Die echte Eingabe, aber es liegt nie etwas an"""

    def __init__(self, echt):
        self.__dict__["echt"] = echt

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def __setattr__(self, n, v):
        setattr(self.echt, n, v)

    def sprung_abholen(self):
        return 1

    def gestaute_schritte(self, act, maximal=None):
        return 0


print("Test 4: durch die Hauptschleife")
for page, ansichten in ((0, ("liste", "raster", "galerie", "kachelwand",
                             "dashboard", "karussell")),
                        (1, ("liste", "raster", "galerie", "coverflow"))):
    n = 47 if page == 0 else 130
    for a in ansichten:
        name = "%s, %s: " % ("Hauptseite" if page == 0 else "Spiele", a)
        flaeche = a in ("raster", "kachelwand")
        vor, zur = ("right", "left") if a in ("liste", "dashboard") \
            else ("down", "up")
        hin, sp, f = fahren(page, a, [vor] * 60, n=n)
        her, _sp, _f = fahren(page, a, [zur] * 60, n - 1, n=n)
        gerade = all(y >= x for x, y in zip(hin, hin[1:])) and all(
            y <= x for x, y in zip(her, her[1:]))
        if flaeche:
            check(name + "Spalten bekannt", sp > 1, sp)
            check(name + "in der Spalte bis in die letzte Reihe und zurueck",
                  gerade and hin[-1] == (n - 1) // sp * sp
                  and her[-1] == (n - 1) % sp, (sp, hin[:9], her[:9]))
        else:
            check(name + "bis zum letzten Eintrag und zurueck",
                  gerade and hin[-1] == n - 1 and her[-1] == 0
                  and hin[1] > 1, (hin[:9], her[:9]))
            if page == 0:
                check(name + "'System' ist erreicht",
                      f.cats[f.cat_i][0] == "System")
        einzel = ("down", "up") if a in ("liste", "dashboard") \
            else ("right", "left")
        o, _sp, _f = fahren(page, a, [einzel[1], einzel[0]], n=n)
        check(name + "einzeln laeuft es herum", o == [0, n - 1, 0], o)

print()
if fails:
    print("FEHLER: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alles in Ordnung.")
