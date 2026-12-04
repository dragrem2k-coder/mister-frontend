#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arcade: eine Zeile je Spiel, die Version beim Start waehlen (Build 379).

NUTZER: "bitte bei Arcade nur eine Version vom Spiel anzeigen und beim
Start auch fragen, welche Version man starten will!"

GEPRUEFT WIRD:
  1. fe/versionen.py: Arcade-Spiele (.mra, Art "core") mit gleichem
     Anzeigenamen sind EIN Titel; .rbf und Hacks nicht. Die Reihenfolge:
     ohne Klammer (Hauptfassung) vor World, USA, Europe, Japan. Fassungen
     aus "extra" (_alternatives) kommen nur zu Titeln der Liste dazu. Eine
     gemerkte Wahl (auch eine aus _alternatives) steht vorn.
  2. Im Frontend: oberste Ebene der Arcade-Kategorie - je Spiel eine
     Zeile, die Fassungen aus _Arcade/_alternatives/ sind dabei; im
     Ordner _alternatives selbst ebenfalls eine Zeile je Spiel. Andere
     Kategorien bekommen keine "extra".
  3. arcade_version_fragen(): fragt nur bei mehreren Fassungen, die
     jetzige vorgewaehlt und mit "*"; die Wahl startet und wird gemerkt;
     B bricht ab; nach "Version waehlen" im Kontextmenue nicht noch
     einmal.
  4. Der Startweg fragt bei Arcade vor run_core(); Konsolenspiele
     bleiben, wie sie waren.

Ausfuehren:
    python3 tools/test_arcade_versionen.py
"""
import json
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.versionen as V                                 # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="arcade_vers_")
_alt_wahl = V.WAHL_FILE
V.WAHL_FILE = os.path.join(TMP, "versionen.json")
V._wahl_cache[0] = None


def mra(name, ordner="/media/fat/_Arcade"):
    return (name, "core", "%s/%s.mra" % (ordner, name))


ALT = "/media/fat/_Arcade/_alternatives"
SF_W = mra("Street Fighter II (World 910522)")
SF_U = mra("Street Fighter II (USA 910522)")
SF_J = mra("Street Fighter II (Japan 911210)", ALT + "/_Street Fighter II")
PM = mra("Pac-Man")
PM_M = mra("Pac-Man (Midway, Rev 1)", ALT + "/_Pac-Man")
GAL = mra("Galaga")
HACK = mra("Pac-Man (Hack Speedup)")
RBF = ("Galaga", "core", "/media/fat/_Arcade/cores/galaga.rbf")
NUR_ALT = mra("Ms. Pac-Man (bootleg)", ALT + "/_Ms. Pac-Man")

try:
    # -----------------------------------------------------------------
    print("Test 1: das Buendeln")
    # -----------------------------------------------------------------
    check("Arcade-Spiel erkannt (.mra), .rbf nicht",
          V.ist_arcade(SF_W) and not V.ist_arcade(RBF))
    check("Schluessel: ARCADE + Anzeigename",
          V.schluessel(SF_W) == V.schluessel(SF_U)
          == ("ARCADE", "street fighter ii"), V.schluessel(SF_W))
    check("ein Hack bleibt eigen", V.schluessel(HACK) is None)
    check("pfad(): bei 'core' das arg, bei 'game' das erste Feld",
          V.pfad(SF_W) == SF_W[2]
          and V.pfad(("x", "game", ("/r/x.sfc", ".sfc", "SNES"))) ==
          "/r/x.sfc")
    liste, gruppen = V.buendeln([SF_U, SF_W, PM, GAL, HACK, RBF], {}, (),
                                extra=[SF_J, PM_M, NUR_ALT])
    check("je Spiel eine Zeile, an der Stelle der ersten Fassung",
          [x[0] for x in liste] == ["Street Fighter II (World 910522)",
                                    "Pac-Man", "Galaga",
                                    "Pac-Man (Hack Speedup)", "Galaga"],
          [x[0] for x in liste])
    check("World vor USA vor Japan, die Japan-Fassung aus _alternatives",
          [f[0] for f in gruppen[SF_W[2]]] == [SF_W[0], SF_U[0], SF_J[0]],
          [f[0] for f in gruppen[SF_W[2]]])
    check("Hauptfassung ohne Klammer zuerst, dann die Alternative",
          [f[0] for f in gruppen[PM[2]]] == [PM[0], PM_M[0]])
    check("ein Titel nur in _alternatives kommt nicht in die Liste",
          NUR_ALT not in liste
          and all(NUR_ALT not in v for v in gruppen.values()))
    V.wahl_speichern(V.schluessel(SF_J), SF_J[2])
    liste, gruppen = V.buendeln([SF_U, SF_W, PM], V.wahl_laden(), (),
                                extra=[SF_J, PM_M])
    check("gemerkte Wahl aus _alternatives steht in der Liste",
          liste[0] == SF_J and SF_J[2] in gruppen, liste[0])
    os.remove(V.WAHL_FILE)
    V._wahl_cache[0] = None

    # -----------------------------------------------------------------
    print()
    print("Test 2: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    node = {"items": [SF_U, SF_W, PM, GAL],
            "folders": {"_alternatives": {"items": [], "folders": {
                "_Street Fighter II": {"items": [SF_J], "folders": {}},
                "_Pac-Man": {"items": [PM_M], "folders": {}},
                "_Varianten": {"items": [
                    mra("Galaga (Namco rev. B)", ALT + "/_Varianten"),
                    mra("Galaga (Midway set 1)", ALT + "/_Varianten")],
                    "folders": {}}}}}}
    fe.cats = [("Arcade", node, "ARCADE"),
               ("SNES", {"items": [], "folders": {}}, "SNES")]
    fe.cat_i, fe.nav_path, fe.item_i = 0, [], 0
    items = fe._display_items()
    namen = [x[0] for x in items]
    check("oberste Ebene: der Ordner und je Spiel eine Zeile",
          namen == ["_alternatives/", "Street Fighter II (World 910522)",
                    "Pac-Man", "Galaga"], namen)
    sf = items[1]
    fass = fe._versionen_zum_eintrag(sf)
    check("Street Fighter II: drei Fassungen, auch die aus _alternatives",
          fass and len(fass) == 3 and SF_J in fass, fass)
    gal = fe._versionen_zum_eintrag(items[3])
    check("Galaga: die zwei aus einem fremden Unterordner zaehlen mit",
          gal and len(gal) == 3, gal)
    fe.nav_path = ["_alternatives", "_Varianten"]
    fe.item_i = 0
    unten = fe._display_items()
    check("im Unterordner: die zwei Galaga-Fassungen sind EINE Zeile",
          len(unten) == 1, [x[0] for x in unten])
    fe.nav_path = []
    fe.cats[0] = ("Arcade", node, "ARCADE")
    fe.cat_i = 1
    check("andere Kategorien: keine Fassungen von aussen",
          fe._arcade_alternativen(node) == ())
    fe.cat_i = 0

    # -----------------------------------------------------------------
    print()
    print("Test 3: beim Start fragen")
    # -----------------------------------------------------------------
    gefragt = []

    def waehle(antwort):
        def _w(titel, opts, initial=0, hint_key=None, lines=None):
            gefragt.append((titel, list(opts), initial))
            return antwort
        return _w

    fe._wizard_choice = waehle(2)
    erg = fe.arcade_version_fragen(sf[0], sf[2])
    check("gefragt, mit Titel, die jetzige vorgewaehlt und mit *",
          gefragt and "Street Fighter II" in gefragt[0][0]
          and gefragt[0][2] == 0 and gefragt[0][1][0].startswith("* "),
          gefragt)
    check("die gewaehlte Fassung startet", erg == (SF_J[0], SF_J[2]), erg)
    check("... und ist gemerkt",
          json.load(open(V.WAHL_FILE)).get("ARCADE|street fighter ii")
          == SF_J[2])
    items = fe._display_items()
    check("danach steht sie in der Liste", items[1] == SF_J, items[1])
    del gefragt[:]
    fe._wizard_choice = waehle(None)
    check("B: nicht starten", fe.arcade_version_fragen(SF_J[0], SF_J[2])
          is None)
    del gefragt[:]
    check("ein Spiel mit nur einer Fassung: keine Frage",
          fe.arcade_version_fragen("Donkey Kong",
                                   "/media/fat/_Arcade/Donkey Kong.mra")
          == ("Donkey Kong", "/media/fat/_Arcade/Donkey Kong.mra")
          and not gefragt)
    fe._version_schon_gewaehlt = SF_J[2]
    check("nach 'Version waehlen' im Kontextmenue: keine zweite Frage",
          fe.arcade_version_fragen(SF_J[0], SF_J[2]) == (SF_J[0], SF_J[2])
          and not gefragt and fe._version_schon_gewaehlt is None)
    fe._wizard_choice = waehle(0)
    fe.item_i = 1
    gew = fe.version_waehlen()
    check("version_waehlen() geht auch bei Arcade und merkt sich den Pfad",
          gew is not None and fe._version_schon_gewaehlt == V.pfad(gew)
          and fe._vorgemerkte_aktion == "ok", gew)

    # -----------------------------------------------------------------
    print()
    print("Test 4: der Startweg")
    # -----------------------------------------------------------------
    q = open(H.FRONTEND_PY, encoding="utf-8").read()
    zweig = q.split('                        elif kind == "core":')[1]
    zweig = zweig.split("elif kind ==")[0]
    check("Arcade: erst fragen, dann run_core() mit der Wahl",
          "arcade_version_fragen(label, arg)" in zweig
          and zweig.index("arcade_version_fragen") <
          zweig.index("self.run_core(arg, label=label)")
          and "label, arg = _gew" in zweig)
    check("B kehrt zur Liste zurueck, ohne zu starten",
          "if _gew is None:" in zweig and "continue" in zweig.split(
              "if _gew is None:")[1].split("label, arg")[0])
finally:
    V.WAHL_FILE = _alt_wahl
    V._wahl_cache[0] = None
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
