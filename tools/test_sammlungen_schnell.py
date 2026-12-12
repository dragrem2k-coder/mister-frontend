#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Sammlungen beim Start - gezielt statt ueber den ganzen Pool
(Build 408).

NUTZERWUNSCH: "Ich will unbedingt noch das es schneller und fluessiger
laeuft" - Punkt 3, der Start. Bench 32: "davon
build_collections_category() 208 ms". Die Methode baute bei jedem
Start den ganzen Spiele-Pool (41.855 Spiele) und ein Verzeichnis
daraus, obwohl sie nur die paar Namen aus first_played.json und der
Spielzeit braucht.

Geprueft wird, dass der neue Weg DASSELBE liefert wie der alte - der
alte steht hier als Nachbau Zeichen fuer Zeichen (aus Build 407):

  1. Zufaellige Baeume: verschachtelte Ordner, gleiche Namen in
     mehreren Systemen und Ordnern (der ERSTE gewinnt), Eintraege, die
     keine Spiele sind, Kategorien ohne Systemkey (Favoriten).
  2. first_played mit Jahr und mit vollem Datum, andere Jahre, Namen,
     die es nicht (mehr) gibt.
  3. Spielzeit: zu wenige Starts, zu lange Sitzungen, gleiche
     Durchschnitte (stabile Reihenfolge), Namen ausserhalb.
  4. Nichts passt: None. Kaputter Spielzeit-Eintrag: kein Absturz.
  5. Der Pool wird dabei NICHT mehr gebaut - und spaeter, wer ihn
     braucht, bekommt ihn wie vorher.
  6. Zeit: der neue Weg ist bei 40.000 Spielen deutlich schneller.

Ausfuehren:
    python3 tools/test_sammlungen_schnell.py
"""
import os
import random
import sys
import time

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


def alter_weg(f, first_played, playtime, year):
    """build_collections_category() aus Build 407, nur mit den Daten als
    Argument statt aus den Dateien."""
    f._attract_pool = None
    pool = f._attract_games_pool()
    pool_by_name = {}
    for name, _syskey, arg in pool:
        pool_by_name.setdefault(name, arg)
    folders = {}
    discovered = sorted(name for name, y in first_played.items()
                        if y[:4] == year and name in pool_by_name)
    if discovered:
        items = [(name, "game", pool_by_name[name]) for name in discovered]
        label = fm.t("collection_discovered_this_year", year) \
            + " (%d)" % len(items)
        folders[label] = {"folders": {}, "items": items}
    quick = []
    for name, e in playtime.items():
        launches = e.get("launches", 0)
        seconds = e.get("seconds", 0)
        if launches >= f.QUICK_GAME_MIN_LAUNCHES and name in pool_by_name:
            avg = seconds / launches
            if avg <= f.QUICK_GAME_MAX_AVG_SECONDS:
                quick.append((name, avg))
    if quick:
        quick.sort(key=lambda g: g[1])
        items = [(name, "game", pool_by_name[name]) for name, _avg in quick]
        label = fm.t("collection_quick_games") + " (%d)" % len(items)
        folders[label] = {"folders": {}, "items": items}
    if not folders:
        return None
    return {"folders": folders, "items": []}


def neuer_weg(f, first_played, playtime, year):
    alt = (fm._load_first_played, fm.load_playtime, fm._current_year)
    fm._load_first_played = lambda: dict(first_played)
    fm.load_playtime = lambda: dict(playtime)
    fm._current_year = lambda: year
    try:
        return f.build_collections_category()
    finally:
        fm._load_first_played, fm.load_playtime, fm._current_year = alt


def baum(rnd, namen, tiefe=0):
    knoten = {"folders": {}, "items": []}
    for _ in range(rnd.randint(0, 30)):
        n = rnd.choice(namen)
        art = rnd.choice(("game", "game", "game", "folder", "core"))
        knoten["items"].append((n, art, ("/p/%s/%.9f" % (n, rnd.random()),)))
    if tiefe < 3:
        for i in range(rnd.randint(0, 4)):
            knoten["folders"]["O%d-%d" % (tiefe, i)] = baum(rnd, namen,
                                                            tiefe + 1)
    return knoten


H.set_screen(320, 240)
f = H.make_frontend(page=0)
JAHR = "2026"

print("Test 1-3: zufaellige Baeume, Byte fuer Byte wie der alte Weg")
gleich = 0
for runde in range(300):
    rnd = random.Random(runde)
    namen = ["Spiel %d" % i for i in range(rnd.randint(16, 60))]
    f.cats = []
    for k in range(rnd.randint(1, 6)):
        sk = rnd.choice(("SNES", "NES", "GBA", None))
        f.cats.append(("Kat %d" % k, baum(rnd, namen), sk))
    first = {}
    for n in rnd.sample(namen + ["Weg %d" % i for i in range(5)],
                        rnd.randint(0, 20)):
        first[n] = rnd.choice(("2026", "2025", "2026-03-04", "2025-12-31",
                               "2026-11-28"))
    spiel = {}
    for n in rnd.sample(namen + ["Weg %d" % i for i in range(5)],
                        rnd.randint(0, 20)):
        spiel[n] = {"launches": rnd.choice((0, 1, 2, 3, 7)),
                    "seconds": rnd.choice((0, 60, 900, 1800, 2700, 6300))}
    erwartet = alter_weg(f, first, spiel, JAHR)
    f._attract_pool = None
    neu = neuer_weg(f, first, spiel, JAHR)
    if neu == erwartet:
        gleich += 1
    else:
        print("    Runde %d weicht ab" % runde)
        break
check("300 zufaellige Sammlungen: gleich wie der alte Weg",
      gleich == 300, gleich)

print()
print("Test 4: nichts passt, kaputter Eintrag")
f.cats = [("SNES", {"folders": {}, "items": [("A", "game", ("/a",))]},
           "SNES")]
check("keine Kandidaten: None", neuer_weg(f, {}, {}, JAHR) is None)
check("Kandidaten, aber nicht im Baum: None",
      neuer_weg(f, {"B": "2026"}, {"B": {"launches": 5, "seconds": 10}},
                JAHR) is None)
r = neuer_weg(f, {}, {"A": {"launches": 3, "seconds": "kaputt"},
                      "A2": {"launches": 3, "seconds": 30}}, JAHR)
check("kaputter Spielzeit-Eintrag: kein Absturz", r is None)

print()
print("Test 5: der Pool wird nicht mehr gebaut - und spaeter wie vorher")
rnd = random.Random(7)
namen = ["Spiel %d" % i for i in range(40)]
f.cats = [("SNES", baum(rnd, namen), "SNES"), ("NES", baum(rnd, namen),
                                                "NES")]
f._attract_pool = ["alt"]
gebaut = []
_echt = type(f)._attract_games_pool


def zaehl(self):
    gebaut.append(1)
    return _echt(self)
f._attract_games_pool = zaehl.__get__(f)
neuer_weg(f, {namen[0]: "2026"}, {}, JAHR)
check("build_collections_category baut den Pool nicht",
      gebaut == [] and f._attract_pool is None)
del f._attract_games_pool
pool = f._attract_games_pool()
f._attract_pool = None
alt_pool = alter_weg(f, {}, {}, JAHR)       # baut ihn wie frueher
check("wer ihn braucht, bekommt ihn wie vorher",
      pool == f._attract_pool and alt_pool is None and len(pool) > 0)

# Ein Neuaufbau, waehrend ein Faden den Pool baut: nicht gemerkt.
_kats_alt = f.cats
f._attract_pool = None

class Wechsler(list):
    """Liste, die beim Durchgehen self.cats austauscht - so, als baute
    der Hauptfaden gerade neu auf."""
    def __iter__(self):
        f.cats = list(_kats_alt)
        return list.__iter__(self)
f.cats = Wechsler(_kats_alt)
p_alt = f._attract_games_pool()
check("Neuaufbau waehrend des Pool-Baus: Ergebnis nicht gemerkt",
      f._attract_pool is None and len(p_alt) > 0)
f.cats = _kats_alt

print()
print("Test 6: Zeit bei 40.000 Spielen")
rnd = random.Random(1)
f.cats = []
for s in range(25):
    knoten = {"folders": {}, "items": []}
    for i in range(1600):
        knoten["items"].append(("S%d Spiel %d" % (s, i), "game",
                                ("/g/%d/%d" % (s, i),)))
    f.cats.append(("Sys %d" % s, knoten, "SYS%d" % s))
first = {"S%d Spiel %d" % (rnd.randrange(25), rnd.randrange(1600)): "2026"
         for _ in range(150)}
spiel = {"S%d Spiel %d" % (rnd.randrange(25), rnd.randrange(1600)):
         {"launches": 3, "seconds": 600} for _ in range(150)}
t0 = time.perf_counter()
for _ in range(5):
    erwartet = alter_weg(f, first, spiel, JAHR)
t_alt = (time.perf_counter() - t0) / 5
t0 = time.perf_counter()
for _ in range(5):
    neu = neuer_weg(f, first, spiel, JAHR)
t_neu = (time.perf_counter() - t0) / 5
check("40.000 Spiele: gleich und schneller (alt %.1f ms, neu %.1f ms)"
      % (t_alt * 1000, t_neu * 1000), neu == erwartet and t_neu < t_alt * 0.8)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
