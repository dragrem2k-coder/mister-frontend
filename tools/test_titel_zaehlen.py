#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Hauptseite zaehlt Titel statt Dateien (Build 381).

NUTZER: "auf der Hauptseite bei Arcade stehen noch 22876 Eintraege, ich
glaube, dort werden noch alle mitgezaehlt - kann man das anpassen, dass
nur eine Version gezaehlt wird? Genauso beim C64 (9212), da sind
bestimmt mehrere Versionen von jeweils einem Spiel drin."

GEPRUEFT WIRD:
  1. versionen.titel_zaehlen(): jeder Titel einmal ueber den ganzen Baum
     (Regionen, Revisionen, Arcade-Fassungen, gleiche Titel in mehreren
     Ordnern); Hacks, .rbf und Nicht-Spiele je Pfad einmal; dieselbe
     Datei in zwei Ordnern (Verknuepfung) einmal.
  2. Im Frontend: zuerst die bisherigen Zahlen (der Faden zaehlt), danach
     die Titel - fuer System-Kategorien; Favoriten und Co. zaehlen, was
     in ihnen steht. Der Faden laeuft je Kategorienliste einmal. Mit
     "Ein Eintrag je Titel: AUS" wieder die Dateien.
  3. Nach dem Zaehlen wird die Hauptseite im Leerlauf einmal neu
     gezeichnet; die Zahl neben dem Abzeichen ist dieselbe.

Ausfuehren:
    python3 tools/test_titel_zaehlen.py
"""
import os
import sys
import time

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


def spiel(name, sk="C64", ordner="/media/fat/games/C64"):
    return (name, "game", ("%s/%s.d64" % (ordner, name), ".d64", sk, None,
                           (1, "f", 1)))


def mra(name, ordner="/media/fat/_Arcade"):
    return (name, "core", "%s/%s.mra" % (ordner, name))


C64 = {"items": [spiel("Giana Sisters (1987)(Rainbow Arts)"),
                 spiel("Giana Sisters (1987)(Rainbow Arts)[cr Hotline]"),
                 spiel("Turrican (Europe)"), spiel("Turrican (Rev 1)"),
                 spiel("Turrican (Hack Endless)")],
       "folders": {"A-Z": {"items": [
           spiel("Turrican (Europe)", ordner="/media/fat/games/C64/A-Z"),
           spiel("Katakis")], "folders": {}}}}
ARC = {"items": [mra("Pac-Man"), mra("Galaga"),
                 ("Galaga", "core", "/media/fat/_Arcade/cores/galaga.rbf")],
       "folders": {"_alternatives": {"items": [], "folders": {
           "_Pac-Man": {"items": [mra("Pac-Man (Midway)",
                                      "/media/fat/_Arcade/_alternatives")],
                        "folders": {}}}},
           "_Organized": {"items": [], "folders": {"Namco": {"items": [
               mra("Pac-Man"), mra("Galaga"),
               # tuple([...]): ein eigenes Objekt wie im echten Baum
               tuple(["Galaga", "core",
                      "/media/fat/_Arcade/cores/galaga.rbf"])],
               "folders": {}}}}}}

# ---------------------------------------------------------------------
print("Test 1: Titel zaehlen")
# ---------------------------------------------------------------------
check("C64: Giana, Turrican, Turrican-Hack, Katakis = 4 (Dateien: 7)",
      V.titel_zaehlen(C64) == 4, V.titel_zaehlen(C64))
check("Arcade: Pac-Man (mit Alternative und _Organized), Galaga, das "
      ".rbf (auch in _Organized nur einmal) = 3 (Dateien: 7)",
      V.titel_zaehlen(ARC) == 3,
      V.titel_zaehlen(ARC))
check("leer und Unsinn: 0", V.titel_zaehlen({"items": [], "folders": {}})
      == 0 and V.titel_zaehlen(None) == 0)
# Zwei eigene Objekte - zwei gleiche Tupel-Konstanten wuerde Python zu
# EINEM zusammenlegen, und im Frontend sind es immer eigene Eintraege.
menue = {"items": [tuple(["Neustart", "sys", None]),
                   tuple(["Neustart", "sys", None])],
         "folders": {}}
check("Nicht-Spiele ohne Pfad: jeder Eintrag zaehlt",
      V.titel_zaehlen(menue) == 2)

# ---------------------------------------------------------------------
print()
print("Test 2: im Frontend")
# ---------------------------------------------------------------------
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
fav = {"items": [spiel("Turrican (Europe)"), spiel("Turrican (Rev 1)")],
       "folders": {}}
fe.cats = [("C64", C64, "C64"), ("Arcade", ARC, "ARCADE"),
           ("Favoriten", fav, None)]
fe._kat_zahlen_cache = None
fe._kat_titel = None
fe._kat_titel_laeuft = None
_vb = fm.versionen_buendeln
fm.versionen_buendeln = lambda: True
try:
    # Der erste Aufruf startet den Faden und rechnet selbst die Dateien
    # - der Faden kann danach beliebig schnell fertig sein.
    erst = fe._kat_eintraege(0)
    check("zuerst die bisherigen Zahlen (es wird noch gezaehlt)",
          erst == 7, erst)
    # Der Zaehler ist jetzt mit den Dateien gemerkt; sind die Titel
    # da, muss er sie von selbst nehmen - ohne dass jemand ihn leert.
    ende = time.time() + 10
    while getattr(fe, "_kat_titel", None) is None and time.time() < ende:
        time.sleep(0.01)
    check("der Faden meldet: neu zeichnen", fe._kat_titel_neu is True)
    dann = [fe._kat_eintraege(i) for i in range(3)]
    check("danach die Titel; Favoriten zaehlen ihren Inhalt",
          dann == [4, 3, 2], dann)
    check("der groesste Balken richtet sich nach den Titeln",
          fe._kat_groesste() == 4)
    zeilen = fe._kat_infozeilen(C64, "C64", 60)
    check("die Zahl neben dem Abzeichen ist dieselbe",
          fm.t("entries", 4) in zeilen, zeilen)
    laeuft = []
    _thread = fm.threading.Thread

    def _merken(*a, **k):
        laeuft.append(k.get("name"))
        return _thread(*a, **k)

    fm.threading.Thread = _merken
    # Als liefe der Faden noch: es darf kein zweiter starten.
    _fertig = fe._kat_titel
    fe._kat_titel = None
    fe._kat_titel_laeuft = tuple(id(n) for _x, n, _y in fe.cats)
    try:
        for _ in range(5):
            fe._kat_zahlen_cache = None
            fe._kat_eintraege(0)
    finally:
        fm.threading.Thread = _thread
        fe._kat_titel = _fertig
    check("solange er laeuft, kein zweiter Faden", laeuft == [], laeuft)
    fm.versionen_buendeln = lambda: False
    fe._kat_zahlen_cache = None
    check("'Ein Eintrag je Titel: AUS': wieder die Dateien",
          [fe._kat_eintraege(i) for i in range(3)] == [7, 7, 2])
finally:
    fm.versionen_buendeln = _vb

# ---------------------------------------------------------------------
print()
print("Test 3: der Leerlauf zeichnet einmal nach")
# ---------------------------------------------------------------------
q = open(H.FRONTEND_PY, encoding="utf-8").read()
haken = q.split('if getattr(self, "_kat_titel_neu", False):')[1][:400]
check("Merker loeschen, Zaehler verwerfen, auf der Hauptseite nachzeichnen",
      "self._kat_titel_neu = False" in haken
      and "self._kat_zahlen_cache = None" in haken
      and "ART._deferred_something = True" in haken
      and "self._settled_redrawn = False" in haken)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
