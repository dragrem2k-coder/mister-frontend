#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aehnliche Spiele ohne Netz und der Filter "gespielt" (Build 412).

NUTZER: "1,2 und 5 machen wir" - 1: Filter Gespielt/Ungespielt (als
Kategorie merkbar), 2: "Aehnliche Spiele" ohne Netz aus Genre, Jahr und
Entwickler.

GEPRUEFT WIRD:
  1. fe/aehnlich.py: Merkmale, Punkte, Mindestpunkte, Reihenfolge
     (Punkte, eigene Wertung, Name), andere Fassungen desselben Spiels
     fallen weg, doppelte Treffer nur einmal, ohne Daten nichts.
  2. fe/filter.py: Feld "gespielt" - Werte nur, wenn sie vorkommen,
     passt(), anwenden(), Text, gemerkt und wieder geladen.
  3. Frontend, aehnliche Spiele: Kontextmenue nur mit Daten, eigene
     Liste "Aehnlich wie ...", B fuehrt genau zurueck (Kategorie, Ordner,
     Zeile) und die Liste verschwindet; eine zweite ersetzt die erste;
     ohne Treffer eine Meldung.
  4. Frontend, Filter: der Listenfilter "nie gespielt", der Merker gilt
     nach einem Spiel nicht mehr; ein gemerkter Filter wird nach dem
     Spiel neu gebaut (Spiel faellt heraus, leere Kategorie verschwindet).
  5. Der Filterdialog passt auch mit fuenf Feldern auf die Roehre.
"""
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.aehnlich as AE                                 # noqa: E402
import fe.filter as FILTER                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


META = {
    "Super Mario World (USA)": {"genre": "Platform", "year": "1990",
                                "developer": "Nintendo", "players": "1-2"},
    "Super Mario World (Europe)": {"genre": "Platform", "year": "1990",
                                   "developer": "Nintendo", "players": "1-2"},
    "Yoshi's Island (USA)": {"genre": "Platform", "year": "1995",
                             "developer": "Nintendo", "players": "1"},
    "Donkey Kong Country (USA)": {"genre": "Platform", "year": "1994",
                                  "developer": "Rare", "players": "1-2"},
    "Donkey Kong Country (Europe)": {"genre": "Platform", "year": "1994",
                                     "developer": "Rare", "players": "1-2"},
    "F-Zero (USA)": {"genre": "Racing", "year": "1990",
                     "developer": "Nintendo", "players": "1"},
    "Pilotwings (USA)": {"genre": "Simulation", "year": "1990",
                         "developer": "Nintendo", "players": "1"},
    "Tetris Attack (USA)": {"genre": "Puzzle", "year": "1996",
                            "developer": "Intelligent Systems",
                            "players": "1-2"},
    "Ohne Daten": {},
}

print("Test 1: fe/aehnlich.py")
m = AE.merkmale(META["Super Mario World (USA)"])
check("Merkmale", m["gattung"] == "Platform" and m["jahr"] == 1990
      and m["entwickler"] == "nintendo" and m["spieler"] == 2, m)
check("ohne Gattung und Entwickler: nicht brauchbar",
      not AE.brauchbar(AE.merkmale({})) and AE.brauchbar(m))
yi = AE.merkmale(META["Yoshi's Island (USA)"])
dkc = AE.merkmale(META["Donkey Kong Country (USA)"])
fz = AE.merkmale(META["F-Zero (USA)"])
check("Punkte: Gattung+Genre 4, Entwickler 2, Jahr 1 (5 Jahre)",
      AE.punkte(m, yi) == 7)
check("Punkte: Gattung+Genre 4, Jahr 1 (4 Jahre), beide zu zweit 0,5",
      AE.punkte(m, dkc) == 5.5)
check("Punkte: Entwickler und gleiches Jahr reichen (4)",
      AE.punkte(m, fz) == 4)
kand = [(n, "game", ("/x/%s.sfc" % n, ".sfc", "SNES")) for n in META] + [
    ("Ordner/", "folder", "Ordner"), ("kaputt",)]
erg = AE.aehnliche("Super Mario World (USA)", META["Super Mario World (USA)"],
                   kand, lambda l: META.get(l, {}))
namen = [e[0] for e in erg]
check("Reihenfolge nach Punkten, ohne das Spiel selbst und seine Fassungen",
      namen[:2] == ["Yoshi's Island (USA)", "Donkey Kong Country (Europe)"]
      and "Super Mario World (Europe)" not in namen, namen)
check("von zwei Fassungen eines Treffers nur eine",
      len([n for n in namen if n.startswith("Donkey Kong")]) == 1)
check("unter den Mindestpunkten nicht dabei (Tetris Attack, ohne Daten)",
      "Tetris Attack (USA)" not in namen and "Ohne Daten" not in namen)
check("Ordner und kaputte Eintraege uebergangen",
      all(e[1] == "game" for e in erg))
erg2 = AE.aehnliche("Super Mario World (USA)",
                    META["Super Mario World (USA)"],
                    [k for k in kand if k[0] in ("F-Zero (USA)",
                                                 "Pilotwings (USA)")],
                    lambda l: META.get(l, {}),
                    wertung_fn=lambda l: 90 if l == "Pilotwings (USA)"
                    else None)
check("Gleichstand: eigene Wertung zuerst",
      [e[0] for e in erg2] == ["Pilotwings (USA)", "F-Zero (USA)"])
check("ohne brauchbare Daten: nichts",
      AE.aehnliche("Ohne Daten", {}, kand, lambda l: META.get(l, {})) == [])
check("hoechstens ANZAHL", len(AE.aehnliche(
    "X", META["Super Mario World (USA)"],
    [("Spiel %d" % i, "game", ("/x", ".sfc", "SNES")) for i in range(50)],
    lambda l: META["Yoshi's Island (USA)"])) == AE.ANZAHL)

print("Test 2: fe/filter.py, Feld gespielt")
gespielt = {"Super Mario World (USA)"}
fn = gespielt.__contains__
w = FILTER.werte_sammeln(kand, lambda l: META.get(l, {}), fn)
check("beide Werte, wenn beides vorkommt",
      w["gespielt"] == ["gespielt", "ungespielt"])
check("ohne Funktion: keine Werte",
      FILTER.werte_sammeln(kand, lambda l: META.get(l, {}))["gespielt"] == [])
check("nur einer, wenn nur einer vorkommt",
      FILTER.werte_sammeln(kand[:1], lambda l: {}, fn)["gespielt"]
      == ["gespielt"])
check("passt: gespielt / ungespielt / None zaehlt als nie",
      FILTER.passt({}, {"gespielt": "gespielt"}, True)
      and not FILTER.passt({}, {"gespielt": "gespielt"}, False)
      and FILTER.passt({}, {"gespielt": "ungespielt"}, None)
      and not FILTER.passt({}, {"gespielt": "ungespielt"}, True))
nie = FILTER.anwenden(kand, lambda l: META.get(l, {}),
                      {"gespielt": "ungespielt", "genre": "Platform"}, fn)
check("anwenden: nie gespielte Jump'n'Runs, Ordner bleiben",
      [e[0] for e in nie if e[1] == "game"] == [
          "Super Mario World (Europe)", "Yoshi's Island (USA)",
          "Donkey Kong Country (USA)", "Donkey Kong Country (Europe)"]
      and ("Ordner/", "folder", "Ordner") in nie)
check("Text", FILTER.wert_text("gespielt", "ungespielt", fm.t)
      == fm.t("filter_gespielt_ungespielt")
      and FILTER.beschriftung({"gespielt": "gespielt"}, fm.t)
      == fm.t("filter_gespielt_gespielt"))
check("Feld steht in FELDER (Dialog, Kurzfassung)",
      FILTER.FELDER[-1] == "gespielt" and FILTER.aktiv({"gespielt": "x"}))
_alt_datei = FILTER.KATEGORIEN_DATEI
FILTER.KATEGORIEN_DATEI = os.path.join(H._WT_ORDNER, "filter_test.json")
try:
    name = FILTER.merken("SNES", {"gespielt": "ungespielt"}, fm.t)
    check("merken und laden", name and FILTER.gemerkte_laden()[0]["filter"]
          == {"gespielt": "ungespielt"}, name)
finally:
    try:
        os.remove(FILTER.KATEGORIEN_DATEI)
    except OSError:
        pass
    FILTER.KATEGORIEN_DATEI = _alt_datei

print("Test 3: Frontend, aehnliche Spiele")
TITEL = list(META)
_get_meta = fm.get_meta
fm.get_meta = lambda sk, label: META.get(label, {}) if sk == "SNES" else {}


def frontend():
    f = H.make_frontend(page=1, titles=TITEL)
    knoten = {"folders": {"Unterordner": {"folders": {}, "items": [
        ("Yoshi's Island (USA)", "game", ("/f/y.sfc", ".sfc", "SNES"))]}},
        "items": [it for it in f.cats[0][1]["items"]
                  if it[0] != "Yoshi's Island (USA)"]}
    f.cats.insert(0, ("SNES (9)", knoten, "SNES"))
    f.cat_i = 0
    f.page = 1
    f.nav_path = []
    f.item_i = 0
    f.scroll = 0
    return f


def markieren(f, label):
    items = f._display_items()
    f.item_i = [i for i, e in enumerate(items) if e[0] == label][0]


try:
    f = frontend()
    markieren(f, "Super Mario World (USA)")
    check("Kontextmenue-Bedingung: mit Daten ja, ohne nein, Ordner nein",
          f._aehnlich_moeglich(f._display_items()[f.item_i])
          and not f._aehnlich_moeglich(("Ohne Daten", "game",
                                        ("/f/o.sfc", ".sfc", "SNES")))
          and not f._aehnlich_moeglich(("Unterordner/", "folder", "x")))
    f.item_i = f.item_i                         # Stelle merken
    vorher = (f.cat_i, list(f.nav_path), f.item_i)
    zahl_kats = len(f.cats)
    msg = f.aehnliche_zeigen()
    items = f._display_items()
    check("eigene Liste 'Aehnlich wie ...', geoeffnet, Yoshi aus dem "
          "Unterordner zuerst",
          f.cats[f.cat_i][0] == fm.t("aehnlich_cat", "Super Mario World")
          and f.page == 1 and items[0][0] == "Yoshi's Island (USA)"
          and len(f.cats) == zahl_kats + 1
          and msg == fm.t("aehnlich_gefunden", len(items)),
          [e[0] for e in items])
    check("die Eintraege sind startbar wie ueberall (gleiche Tupel)",
          items[0] == ("Yoshi's Island (USA)", "game",
                       ("/f/y.sfc", ".sfc", "SNES")))
    f.item_i = 1
    markieren(f, "Donkey Kong Country (USA)") if any(
        e[0] == "Donkey Kong Country (USA)" for e in items) else None
    f.aehnliche_zeigen()
    check("zweite Suche aus der Liste: ersetzt sie (nur eine)",
          len([c for c in f.cats if c[0].startswith(
              fm.t("aehnlich_cat", "")[:6])]) == 1
          and len(f.cats) == zahl_kats + 1)
    f._go_back_or_confirm_quit()
    check("B: zurueck zum Ausgangsspiel, Liste verschwunden",
          (f.cat_i, f.nav_path, f.item_i) == vorher and f.page == 1
          and len(f.cats) == zahl_kats
          and f._display_items()[f.item_i][0] == "Super Mario World (USA)")
    f._go_back_or_confirm_quit()
    check("danach B wie immer (zur Hauptseite)", f.page == 0)
    f = frontend()
    f.nav_path = ["Unterordner"]
    f.item_i = 0
    f.aehnliche_zeigen()
    f._go_back_or_confirm_quit()
    check("aus einem Unterordner: auch dorthin zurueck",
          f.nav_path == ["Unterordner"] and f.page == 1
          and f._display_items()[f.item_i][0] == "Yoshi's Island (USA)")
    f = frontend()
    markieren(f, "Tetris Attack (USA)")
    n = len(f.cats)
    check("keine Treffer: Meldung, keine Liste",
          f.aehnliche_zeigen() == fm.t("aehnlich_keine")
          and len(f.cats) == n and f.cat_i == 0)
    f = frontend()
    markieren(f, "Super Mario World (USA)")
    f.aehnliche_zeigen()
    f.cats = [c for c in f.cats if c[2] is not None] + f.cats[-2:]
    f.cat_i = 0
    f._go_back_or_confirm_quit()
    check("Liste schon weg (Neuaufbau): B wie immer, kein Absturz",
          f.page == 0)

    print("Test 4: Frontend, Filter gespielt")
    f = frontend()
    f._playtime_cache = {"Super Mario World (USA)": {"seconds": 600,
                                                     "launches": 2},
                         "F-Zero (USA)": {"seconds": 0, "launches": 0}}
    f._filter = {"gespielt": "ungespielt"}
    f._filter_cache = None
    namen = [e[0] for e in f._display_items() if e[1] == "game"]
    check("Listenfilter 'nie gespielt'",
          "Super Mario World (USA)" not in namen and "F-Zero (USA)" in namen)
    f._playtime_cache = dict(f._playtime_cache, **{
        "F-Zero (USA)": {"seconds": 300, "launches": 1}})
    namen = [e[0] for e in f._display_items() if e[1] == "game"]
    check("nach einem Spiel (neue Spielzeit): Merker gilt nicht mehr",
          "F-Zero (USA)" not in namen)
    f._filter = {}
    f._filter_cache = None
    _laden = FILTER.gemerkte_laden
    FILTER.gemerkte_laden = lambda: [{"name": "SNES / nie gespielt",
                                      "kat": "SNES (9)",
                                      "filter": {"gespielt": "ungespielt"}}]
    try:
        f._playtime_cache = {}
        f.cats.append(("SNES / nie gespielt (8)",
                       f._gemerkte_kategorie(FILTER.gemerkte_laden()[0]),
                       "SNES"))
        f._playtime_cache = {n: {"seconds": 60, "launches": 1}
                             for n in TITEL if n != "Pilotwings (USA)"}
        check("nach dem Spiel: gemerkter Filter neu gebaut",
              f._sync_gemerkte_gespielt() == 1
              and [c[0] for c in f.cats if c[0].startswith(
                  "SNES / nie")] == ["SNES / nie gespielt (1)"])
        f._playtime_cache = {n: {"seconds": 60, "launches": 1}
                             for n in TITEL}
        f._sync_gemerkte_gespielt()
        check("alles gespielt: die Kategorie verschwindet",
              not [c for c in f.cats if c[0].startswith("SNES / nie")])
        f._playtime_cache = {}
        f._sync_gemerkte_gespielt()
        check("wieder etwas ungespielt: sie kommt wieder",
              [c[0] for c in f.cats if c[0].startswith("SNES / nie")]
              == ["SNES / nie gespielt (9)"])
    finally:
        FILTER.gemerkte_laden = _laden
    check("ohne gemerkte gespielt-Filter: nichts zu tun",
          f._sync_gemerkte_gespielt() == 0)
    quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
    i = quelle.index("self._sync_recent_category()\n        # Build 412")
    check("nach jedem Spiel aufgerufen (neben 'Zuletzt gespielt')",
          "self._sync_gemerkte_gespielt()" in quelle[i:i + 300])

    print("Test 5: der Filterdialog auf der Roehre")
    for w, h in ((320, 240), (640, 480), (1920, 1080)):
        H.set_screen(w, h)
        f = frontend()
        f._playtime_cache = {"Super Mario World (USA)": {"seconds": 1}}
        texte = []
        echt = f.fb.text

        def auf(x, y, s, scale=2, fg=None, bg=None, *a, **k):
            texte.append((x, y, s, scale))
            return echt(x, y, s, scale, fg, bg, *a, **k)
        f.fb.text = auf
        echt_clear = f.fb.clear

        def leeren(*a, **k):
            del texte[:]                      # nur der Dialog zaehlt
            return echt_clear(*a, **k)
        f.fb.clear = leeren
        bilder = []
        echt_flip = f.fb.flip

        def flip(*a, **k):
            bilder.append(list(texte))        # das Bild des Dialogs
            return echt_flip(*a, **k)
        f.fb.flip = flip
        f.inp.read_action = lambda timeout=None: "back"
        f.filter_bildschirm()
        texte = bilder[0] if bilder else []
        boxen = [(x, y, x + len(s) * 8 * sc, y + 8 * sc, s)
                 for x, y, s, sc in texte]
        ueber = [(a[4], b[4]) for i, a in enumerate(boxen)
                 for b in boxen[i + 1:]
                 if a[0] < b[2] and b[0] < a[2] and a[1] < b[3]
                 and b[1] < a[3]]
        check("%dx%d: alle Zeilen da, nichts ueberlappt, im Bild"
              % (w, h), any(fm.t("filter_gespielt") == x[2] for x in texte)
              and not ueber and all(b[2] <= w and b[3] <= h
                                    for b in boxen), ueber[:3])
finally:
    fm.get_meta = _get_meta
    H.set_screen(640, 480)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
