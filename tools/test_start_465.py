#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schneller im Menue (Build 465), gemessen am Geraet nach dem Einschalten.

Der Aufbau des Systemmenues, das Lesen seiner Core-Ordner und die
Levelrechnung hielten das erste Menuebild um 0,4 bis 0,7 s auf.

  1. SpaeterKnoten: jeder Zugriff liefert den ganzen Knoten, gebaut wird
     einmal, der Knoten bleibt derselbe.
  2. Start: bis zum ersten Bild baut niemand das Systemmenue und niemand
     liest seine Core-Ordner. Danach ist der Inhalt derselbe wie frueher.
  3. Die Zahl der Eintraege stimmt, sobald sie gezeigt wird.
  4. Wer sofort hineingeht, sieht alles. Umschalter arbeiten wie bisher.
  5. Der Schalter und "Neu einlesen": wie bis Build 464.
  6. Gleich nach dem ersten Bild wird es gebaut, vor dem Nachzug.
  7. Das hoechste Level: dieselbe Antwort wie die volle Rechnung.
  8. Core-Ordner und Kopie der Spieleliste: dasselbe wie frueher.

Ausfuehren:
    python3 tools/test_start_465.py
"""
import copy
import glob
import os
import pickle
import random
import shutil
import sys
import tempfile
import threading

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.achievements as AC                             # noqa: E402
import fe.game_state as G                                # noqa: E402
import fe.scan as SC                                     # noqa: E402

fails = []
TMP = tempfile.mkdtemp()
FAT = os.path.join(TMP, "fat")


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def lege(*teile):
    p = os.path.join(FAT, *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").close()
    return p


print("Test 1: SpaeterKnoten")
VOLL = {"folders": {"Optionen": {"folders": {}, "items": [("a", "x", None)]}},
        "items": [("b", "y", None)]}


def spaet():
    zahl = []
    return SC.SpaeterKnoten(lambda: zahl.append(1) or copy.deepcopy(VOLL)), \
        zahl


ZUGRIFFE = {
    "[]": lambda k: k["items"] == VOLL["items"],
    "get": lambda k: k.get("folders", {}) == VOLL["folders"],
    "in": lambda k: "items" in k,
    "for": lambda k: sorted(k) == ["folders", "items"],
    "len": lambda k: len(k) == 2,
    "bool": lambda k: bool(k),
    "==": lambda k: k == VOLL,
    "== andersherum": lambda k: VOLL == k,
    "!=": lambda k: not (k != VOLL),
    "keys": lambda k: sorted(k.keys()) == ["folders", "items"],
    "values": lambda k: len(list(k.values())) == 2,
    "items": lambda k: dict(k.items()) == VOLL,
    "dict()": lambda k: dict(k) == VOLL,
    "**": lambda k: dict(**k) == VOLL,
    "copy": lambda k: k.copy() == VOLL,
    "deepcopy": lambda k: copy.deepcopy(k) == VOLL,
    "pickle": lambda k: pickle.loads(pickle.dumps(k)) == VOLL
    and type(pickle.loads(pickle.dumps(k))) is dict,
    "repr": lambda k: "Optionen" in repr(k),
    "pop": lambda k: k.pop("items") == VOLL["items"],
    "setdefault": lambda k: k.setdefault("items", 1) == VOLL["items"],
    "setzen": lambda k: k.__setitem__("_merker", 1) is None
    and k["items"] == VOLL["items"] and k["_merker"] == 1,
    "ueberschreiben": lambda k: k.__setitem__("items", []) is None
    and k["items"] == [],
    "zaehlen": lambda k: SC._count_tree_items(k) == 2,
}
for name, f in sorted(ZUGRIFFE.items()):
    k, zahl = spaet()
    ok = f(k)
    check("%-15s ganzer Knoten, einmal gebaut" % name,
          ok and zahl == [1] and k.fertig, (ok, zahl))
k, zahl = spaet()
check("Ansehen allein baut nichts",
      isinstance(k, dict) and not k.fertig and id(k) and zahl == [])
check("bauen() sagt, ob es gebaut hat", (k.bauen(), k.bauen())
      == (True, False) and zahl == [1])


def kaputt():
    versuch.append(1)
    if len(versuch) == 1:
        raise OSError("Karte weg")
    return copy.deepcopy(VOLL)


versuch = []
k = SC.SpaeterKnoten(kaputt)
try:
    k.get("items")
    check("ein Fehler beim Bauen kommt an", False)
except OSError:
    check("ein Fehler beim Bauen kommt an", not k.fertig)
check("    der naechste Zugriff versucht es wieder", k == VOLL)



class Horcher(dict):
    """Sieht nach, wie der Knoten dasteht, waehrend er gefuellt wird."""

    def keys(self):
        stand_beim_fuellen.append(k.fertig)
        return dict.keys(self)

    def __iter__(self):
        return iter(self.keys())


stand_beim_fuellen = []
k = SC.SpaeterKnoten(lambda: Horcher(copy.deepcopy(VOLL)))
k.bauen()
check("fertig heisst er erst, wenn alles drin ist",
      stand_beim_fuellen == [False] and k.fertig and k == VOLL,
      stand_beim_fuellen)

# zwei Faeden zugleich: beide sehen alles, das erste Ergebnis bleibt
tor, gebaut = threading.Barrier(2, timeout=5), []


def langsam():
    tor.wait()
    gebaut.append(copy.deepcopy(VOLL))
    return gebaut[-1]


k, sah = SC.SpaeterKnoten(langsam), []
faeden = [threading.Thread(target=lambda: sah.append(k["folders"]))
          for _ in range(2)]
[f.start() for f in faeden]
[f.join(8) for f in faeden]
check("zwei Faeden zugleich: keiner wartet ewig, beide sehen dasselbe",
      len(gebaut) == 2 and len(sah) == 2 and sah[0] is sah[1]
      and k == VOLL, (len(gebaut), sah))


print()
print("Test 2: der Start")
lege("_Console", "NES_20260101.rbf")
lege("_RA_Cores", "SNES_20260101.rbf")
lege("_Utility", "Werkzeug_20260101.rbf")
lege("_Utilities", "Werkzeug_20260101.rbf")
lege("_Other", "Dies_20260101.rbf")
lege("_Computer", "Minimig_20260101.rbf")
lege("_Arcade", "1942.mra")
SC.BASE = G.BASE = FAT
SC.ARCADE_TREE_CACHE = os.path.join(TMP, "arcade.pkl")
ORT = fm.scan_scripts.__globals__
ORT["SCRIPTS_DIR"] = os.path.join(FAT, "Scripts")
lege("Scripts", "Mein_Skript.sh")
gebaut, ordner = [], []
echt_items, echt_ordner = fm.system_items, SC._folder_items


def items(*a, **k):
    gebaut.append(threading.current_thread().name)
    return echt_items(*a, **k)


fm.system_items = items
SC._folder_items = lambda d, *a, **k: ordner.append(os.path.basename(d)) \
    or echt_ordner(d, *a, **k)
SPIEL = ("A", "game", ("/x/A.sfc", ".sfc", "SNES", "_Console/SNES",
                       (2, "f", 1)))
fm.scan_games = lambda **k: [
    ("SNES", {"folders": {}, "items": [SPIEL] * 900}, "SNES")]
FLAG = os.path.join(TMP, "spaeter_aus")
import fe.settings as SE                                 # noqa: E402
SE.SYSTEMMENUE_SPAETER_AUS_FLAG = FLAG


def system(f):
    n = [c for c in f.cats if c[0] == "System"]
    assert len(n) == 1 and n[0][2] is None
    return n[0][1]


def bau():
    del gebaut[:], ordner[:]
    return H.make_frontend(page=0)


H.set_screen(1920, 1080)
open(FLAG, "w").close()
frueher = bau()
check("Schalter: wie bis Build 464 gleich beim Aufbau",
      len(gebaut) == 1 and type(system(frueher)) is dict)
vorbild = copy.deepcopy(dict(system(frueher)))
check("    mit Skripten und Core-Ordnern",
      "Mein Skript" in repr(vorbild) and "SNES" in repr(vorbild)
      and "NES" in repr(vorbild))
check("    Ordner, die nirgends erscheinen, liest niemand",
      not {"_Utilities", "_Other"} & set(ordner), ordner)
os.remove(FLAG)

fe = bau()
check("Start: das Systemmenue ist noch nicht gebaut",
      gebaut == [] and not system(fe).fertig, gebaut)
check("    seine Core-Ordner sind nicht gelesen",
      not {"_Console", "_RA_Cores"} & set(ordner), ordner)
check("    die der Hauptseite schon", "_Computer" in ordner, ordner)
check("    die Kategorien sind dieselben wie frueher",
      [(c[0], c[2]) for c in fe.cats] == [(c[0], c[2]) for c in frueher.cats])
fe.draw()
check("    auch das Bild der Hauptseite baut es nicht", gebaut == [], gebaut)
check("Inhalt: genau wie frueher", system(fe) == vorbild and len(gebaut) == 1)


print()
print("Test 3: die Zahl der Eintraege")
SOLL = SC._count_tree_items(vorbild)
fe = bau()
i = [c[0] for c in fe.cats].index("System")
z = fe._kat_zaehlwerk()["zahlen"]
check("noch offen: keine falsche Zahl", z[i] is None and gebaut == [], z)
check("    der groesste Balken stimmt trotzdem", fe._kat_groesste() == 900)
check("    andere Kategorien zaehlen, ohne es zu bauen",
      all(fe._kat_eintraege(j) == SC._count_tree_items(c[1])
          for j, c in enumerate(fe.cats) if j != i) and gebaut == [])
check("gezeigt: die richtige Zahl", fe._kat_eintraege(i) == SOLL > 0)
check("    auch beim zweiten Mal, gebaut wird nur einmal",
      fe._kat_eintraege(i) == SOLL and len(gebaut) == 1, gebaut)
fe._kat_zahlen_cache = fe._kat_titel = None
check("    ist es gebaut, zaehlt es wie alle anderen",
      fe._kat_zaehlwerk()["zahlen"][i] == SOLL)
check("ausserhalb der Liste: 0", fe._kat_eintraege(len(fe.cats)) == 0
      and fe._kat_eintraege(-1) == 0)
fe = bau()
nur_system = [c for c in fe.cats if c[0] == "System"]
fe.cats, fe._kat_zahlen_cache, fe._kat_titel = nur_system, None, None
check("nur das Systemmenue da: kein Fehler", fe._kat_groesste() == 1
      and gebaut == [])
for ansicht in fm.ANSICHTEN_HAUPT:
    gemalt = []
    f = bau()
    j = [c[0] for c in f.cats].index("System")
    f.cat_i = j
    f.aktuelle_ansicht_haupt = lambda a=ansicht: a
    echt_text = f.fb.text

    def text(x, y, s, *a, **k):
        gemalt.append(str(s))
        return echt_text(x, y, s, *a, **k)
    f.fb.text = text
    try:
        f.draw()
    finally:
        f.fb.text = echt_text
    check("Ansicht %-11s kein None, keine falsche 0" % ansicht,
          not any("None" in s for s in gemalt)
          and not any(s.startswith("0 E") for s in gemalt), gemalt)


f = bau()
f.cat_scroll = 0
f.cats += [("Dahinter", {"folders": {}, "items": [SPIEL] * 3}, "SNES")]
gemalt = []
f.fb.texte = lambda liste: gemalt.extend(e[2] for e in liste)
f._dash_zeilen_zeichnen(f.dashboard_geometrie(f.kat_layout()),
                        len(f.cats), 0)
j = gemalt.index("System")
check("Dashboard, alle Zeilen in einem Zug: die richtige Zahl",
      gemalt[j + 1] == str(SOLL) and gemalt[-1] == "3", gemalt)


print()
print("Test 4: gleich hineingehen, umschalten")
fe = bau()
i = [c[0] for c in fe.cats].index("System")
fe.cat_i = i
fe._enter_category()
check("hineingehen: alle Ordner da", fe.page == 1 and
      [e[0] for e in fe._display_items()] and
      len(fe._display_items()) == len(vorbild["folders"])
      + len(vorbild["items"]), fe._display_items())
fe = bau()
fe._refresh_system_category()
check("umschalten, bevor es gebaut war: fertig und vollstaendig",
      system(fe) == vorbild and type(system(fe)) is dict)
del ordner[:]
fe._cores_gemerkt = None
cores = fe._cores_fuers_systemmenue()
n = len(ordner)
check("Core-Ordner: gemerkt, beim naechsten Mal ohne Lesen",
      fe._cores_fuers_systemmenue() is cores and len(ordner) == n, ordner)
check("Core-Ordner dafuer: nur diese, kein Arcade",
      sorted(set(ordner)) == ["_Console", "_RA_Cores"]
      and len(cores) == 2, (ordner, cores))
echt_baum = SC._arcade_tree_cached
SC._arcade_tree_cached = lambda *a, **k: 1 / 0
fe._cores_gemerkt = None
try:
    ok = fe._cores_fuers_systemmenue() == cores
except ZeroDivisionError:
    ok = False
SC._arcade_tree_cached = echt_baum
check("    auch der Arcade-Baum bleibt liegen", ok)


print()
print("Test 5: neu einlesen")
fe = bau()
fe.build_categories(force_rescan=True)
check("im Betrieb wird es wie bisher gleich gebaut",
      gebaut and type(system(fe)) is dict and system(fe) == vorbild)
del gebaut[:]
fe.build_categories()
check("    auch ohne Zwang", len(gebaut) == 1 and type(system(fe)) is dict)


print()
print("Test 6: nach dem ersten Bild")
fe = bau()
folge = []


class Schluss(Exception):
    pass


fe.play_boot_animation = lambda: None
fe._show_max_level_boot_effect = lambda: None
fe.draw = lambda *a, **k: folge.append(("bild", len(gebaut)))
fe._nachzug_starten = lambda: folge.append(("nachzug", len(gebaut)))
wiz = fm.setup_wizard_done
fm.setup_wizard_done = lambda: (_ for _ in ()).throw(Schluss())
try:
    fe.run()
except Schluss:
    pass
finally:
    fm.setup_wizard_done = wiz
check("erst das Bild, dann das Systemmenue, dann der Nachzug",
      folge == [("bild", 0), ("nachzug", 1)], folge)
check("    mit demselben Inhalt", system(fe).fertig and system(fe) == vorbild)
fe._system_nachziehen()
check("    ein zweites Mal tut nichts", len(gebaut) == 1)

fe = bau()
zeilen, echt_log = [], fm.LOG
fm.system_items = lambda *a, **k: 1 / 0
fm.LOG = zeilen.append
try:
    fe._system_nachziehen()
    ruhig = True
except ZeroDivisionError:
    ruhig = False
finally:
    fm.system_items, fm.LOG = items, echt_log
check("ein Fehler dabei haelt den Start nicht auf und steht im Protokoll",
      ruhig and any("ZeroDivisionError" in z for z in zeilen), zeilen)
check("    beim Hineingehen klappt es dann", system(fe) == vorbild)
fm.system_items = echt_items
SC._folder_items = echt_ordner


_q = open(H.FRONTEND_PY, encoding="utf-8").read()
_q = _q[_q.index("_fe = Frontend()"):]
_z = _q.index("_fe._system_nachziehen()")
check("Bench, --show und --demo: vor der Messung, nicht mittendrin",
      all(w in _q[:_z] for w in ('"--bench"', '"--show"', '"--demo"'))
      and _z < _q.index("BENCH.lauf(") and _z < _q.index("SHOW.lauf(")
      and _z < _q.index("_fe._nachzug_starten()"))


print()
print("Test 7: das hoechste Level")
wuerfel = random.Random(465)
echt = AC.load_playtime, AC.compute_milestone_progress
stand = {}
AC.load_playtime = lambda: {}
AC.compute_milestone_progress = lambda: dict(stand)
gleich, hoch = True, 0
try:
    for _ in range(400):
        stand.update(
            playtime_seconds=wuerfel.choice((0, 359999, 360000, 10 ** 6)),
            launches=wuerfel.choice((499, 500, 900)),
            systems=wuerfel.choice((9, 10, 12)),
            completed=wuerfel.choice((24, 25, 40)))
        voll = AC.compute_frontend_level() >= AC.FRONTEND_LEVEL_MAX
        gleich &= AC.hoechstes_level() is voll
        hoch += voll
finally:
    AC.load_playtime, AC.compute_milestone_progress = echt
grenze = {"playtime_seconds": 360000, "launches": 500, "systems": 10,
          "completed": 25}
AC.compute_milestone_progress = lambda: dict(stand)
stand.update(grenze)
genau = [AC.hoechstes_level()]
for feld in grenze:
    stand.update(grenze)
    stand[feld] -= 1
    genau.append(AC.hoechstes_level())
AC.compute_milestone_progress = echt[1]
check("genau an der Grenze ja, knapp darunter nein",
      genau == [True] + [False] * 4, genau)
check("400 Staende: immer dieselbe Antwort", gleich and 0 < hoch < 400, hoch)
bild = []
f = bau()
f.fb.flip = lambda *a, **k: bild.append(1)
f.inp.read_action = lambda *a, **k: None
echt_h = fm.hoechstes_level
try:
    fm.hoechstes_level = lambda: False
    f._show_max_level_boot_effect()
    check("nicht das hoechste: kein Effekt", bild == [])
    fm.hoechstes_level = lambda: True
    f._show_max_level_boot_effect()
    check("das hoechste: der Effekt kommt wie bisher", bild == [1])
finally:
    fm.hoechstes_level = echt_h


print()
print("Test 8: Core-Ordner und Kopie der Spieleliste")
for n in ("b.rbf", "a.mgl", "C.mra", ".versteckt.rbf", "x.txt", "Y.RBF",
          "Zaehler_20260101.rbf", "ohne", "zwei.mra.txt"):
    lege("_Probe", n)
P = os.path.join(FAT, "_Probe")


def alt_items(d):
    import re
    files = sorted(glob.glob(os.path.join(d, "*.mra"))
                   + glob.glob(os.path.join(d, "*.rbf"))
                   + glob.glob(os.path.join(d, "*.mgl")))
    raus = []
    for f in files:
        name = os.path.splitext(os.path.basename(f))[0]
        raus.append((re.sub(r"_\d{8}[a-zA-Z]?$", "", name), "core", f))
    return raus


soll = [e for e in alt_items(P) if not e[2].endswith(".RBF")]
check("Ordner: dieselben Eintraege in derselben Reihenfolge",
      G._folder_items(P) == soll and len(soll) == 4, G._folder_items(P))
for n, z in (("b.rbf", 300), ("a.mgl", 100), ("C.mra", 200),
             ("Zaehler_20260101.rbf", 300)):
    os.utime(os.path.join(P, n), (z, z))
check("    nach Zeit sortiert, neueste zuerst",
      [e[0] for e in G._folder_items(P, by_mtime=True)]
      == ["b", "Zaehler", "C", "a"], G._folder_items(P, by_mtime=True))
check("    fehlender Ordner: leer",
      G._folder_items(os.path.join(TMP, "gibtsnicht")) == [])


def alt_kopie(node):
    """Wie bis Build 464: ohne "_"-Merker, alles neu."""
    neu = dict((k, v) for k, v in node.items()
               if not (isinstance(k, str) and k.startswith("_")))
    if isinstance(neu.get("items"), list):
        neu["items"] = list(neu["items"])
    if isinstance(neu.get("folders"), dict):
        neu["folders"] = dict((n, alt_kopie(s) if isinstance(s, dict) else s)
                              for n, s in neu["folders"].items())
    return neu


def baum(tiefe):
    n = {"folders": {}, "items": [("s%d" % wuerfel.randrange(99), "game", 1)
                                  for _ in range(wuerfel.randrange(4))]}
    if wuerfel.random() < 0.3:
        n["_display_items_cache"] = [1]
    if wuerfel.random() < 0.2:
        n["_alternativen"] = {}
        n["eigen"] = 7
    if wuerfel.random() < 0.1:
        del n["items"]
        n["_nur_merker"] = 1        # zwei Schluessel, aber nicht die beiden
    if tiefe:
        for i in range(wuerfel.randrange(4)):
            n["folders"]["o%d" % i] = baum(tiefe - 1)
    return n


def alle(node):
    yield node
    for s in node.get("folders", {}).values():
        for x in alle(s):
            yield x


ok = eigen = True
for _ in range(200):
    cats = [("K%d" % i, baum(3), "SNES", "mehr")[:3 + i % 2] for i in range(3)]
    sicher = copy.deepcopy(cats)
    neu = SC._frisch(cats)
    ok &= neu == [(c[0], alt_kopie(c[1]), c[2]) + tuple(c[3:]) for c in cats]
    alte = set()
    for c in cats:
        for n in alle(c[1]):
            alte.update((id(n), id(n.get("folders")), id(n.get("items", n))))
    for c in neu:
        for n in alle(c[1]):
            eigen &= not {id(n), id(n["folders"]),
                          id(n.get("items", n))} & alte
            n["_merker"] = 1
            n.setdefault("items", []).append("neu")
    ok &= cats == sicher
check("Kopie: 200 Baeume, Inhalt wie frueher, das Original bleibt heil", ok)
check("    kein Knoten und keine Liste gehoert beiden", eigen)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLER (%d): %s" % (len(fails), "; ".join(fails)))
    sys.exit(1)
print("ALLES GRUEN")
