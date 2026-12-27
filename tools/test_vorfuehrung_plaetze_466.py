#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Hauptseite aendert sich waehrend der Vorfuehrung (Build 466).

GEFUNDEN AM GERAET: rund 70 s nach dem Start setzt Dragend im Hintergrund den
RA-Erfolgsjaeger ein. "System" rueckte eine Stelle weiter, die Vorfuehrung
kannte nur den alten Platz, und alle acht Gruppen des Systemmenues wurden
uebersprungen.

  1. eine Kategorie kommt vorn dazu: alle gemerkten Plaetze ruecken mit
  2. die Gruppen des Systemmenues werden gezeigt, am echten Ablauf
  3. danach steht das Frontend auf derselben Kategorie wie vorher
  4. neu gebaute Kategorien werden am Namen erkannt, verschwundene
     uebersprungen
  5. aendert sich nichts, bleibt alles, wie es ist

Ausfuehren:
    python3 tools/test_vorfuehrung_plaetze_466.py
"""
import os
import sys
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

fm = H.fm
import fe.bench as BENCH                                 # noqa: E402
import fe.demo as DEMO                                   # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.vorfuehrung as V                               # noqa: E402
from fe.translations import t                            # noqa: E402

fm.time.monotonic = time.perf_counter
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def knoten(*namen):
    return {"folders": {}, "items": [(n, "/x/" + n, None) for n in namen]}


GRUPPEN = ("sys_group_display", "sys_group_town") + V.MENUE_RUNDGANG
SPIELE = knoten(*["Spiel %02d" % i for i in range(40)])
SYSTEM = {"folders": dict((t(g), knoten("a", "b")) for g in GRUPPEN),
          "items": []}
LEER = {"folders": {}, "items": []}
ZOCK = ("Zufalls-Zock", LEER, None)
RA = ("RA-Erfolgsjäger (3)", knoten("r1", "r2", "r3"), None)
SNES = ("Super Nintendo", SPIELE, "SNES")
SYS = ("System", SYSTEM, None)


def aufbau(cat_i=2):
    fe = H.make_frontend(page=0)
    fe.cats = [ZOCK, SNES, SYS]
    fe.cat_i, fe.page, fe.nav_path = cat_i, 0, []
    log = []
    v = V.Vorfuehrung(fe, fm, S, BENCH, MENU=MENU, log=log.append)
    return fe, v, log


def lauf(aendern, cat_i=2, danach=None, gruppen=GRUPPEN):
    """lauf() mit einem Schritt, der die Hauptseite aendert, und danach den
    echten Stationen des Systemmenues."""
    fe, v, log = aufbau(cat_i)
    gezeigt, plaetze = [], []
    scrollen = DEMO._scrollen

    def scroll(fe_, bench, seite, dauer):
        gezeigt.append((fe_.cats[fe_.cat_i][0], tuple(fe_.nav_path)))
        return True

    def erst(dauer):
        aendern(fe)

    def sehen(dauer):
        plaetze.append((v._kat, v._liste_kat, v._wahl))

    v.schritte = lambda: (
        [V.Schritt(3, "live", "aendern", 0.1, ausfuehren=erst),
         V.Schritt(3, "live", "sehen", 0.1, ausfuehren=sehen)]
        + [V.Schritt(8, "live", g, 0.1,
                     ausfuehren=v._demo_station("einst:" + g))
           for g in gruppen]
        + [V.Schritt(8, "live", "danach", 0.1,
                     ausfuehren=lambda d: danach and danach(fe))])
    v._spiel_wahl = lambda: (1, (), SPIELE["items"][0])
    DEMO._scrollen = scroll
    try:
        ok = v.lauf()
    finally:
        DEMO._scrollen = scrollen
    return fe, v, log, ok, gezeigt, plaetze


def ra_dazu(fe):
    fe.cats = [ZOCK, RA, SNES, SYS]


ALLE = [("System", (t(g),)) for g in GRUPPEN]

# ---------------------------------------------------------------------------
print("Test 1 bis 3: der RA-Erfolgsjaeger kommt mittendrin dazu")
# ---------------------------------------------------------------------------
fe, v, log, ok, gezeigt, plaetze = lauf(ra_dazu)
kat, liste, wahl = plaetze[0]
check("Spieleliste und System: ein Platz weiter", kat == (2, 3), kat)
check("... auch die Liste zum Messen", liste[0] == 2 and len(liste) == 3
      and fe.cats[liste[0]] is SNES, liste)
check("... und das Spiel fuer Kapitel 3, sonst unveraendert",
      wahl == (2, (), SPIELE["items"][0]), wahl)
check("alle Gruppen des Systemmenues werden gezeigt", gezeigt == ALLE,
      (gezeigt, log))
check("nichts uebersprungen", not [z for z in log if "uebersprungen" in z],
      log)
check("durchgelaufen", ok is True)
check("danach steht das Frontend wieder auf System", fe.cat_i == 3,
      fe.cat_i)

fe, v, log, ok, gezeigt, plaetze = lauf(lambda f_: None, danach=ra_dazu)
check("auch wenn sie erst im letzten Schritt dazukommt", fe.cat_i == 3,
      fe.cat_i)

# ---------------------------------------------------------------------------
print()
print("Test 4: neu gebaut, verschoben, verschwunden")
# ---------------------------------------------------------------------------


def neu_gebaut(fe):
    fe.cats = [("System", dict(SYSTEM), None), RA,
               ("SNES", dict(SPIELE), "SNES"), ZOCK]


fe, v, log, ok, gezeigt, plaetze = lauf(neu_gebaut, cat_i=1)
check("neue Knoten: am Schluessel und am Namen erkannt",
      plaetze[0][0] == (2, 0) and gezeigt == ALLE, (plaetze[0], gezeigt))
check("... die Auswahl auch", fe.cat_i == 2, fe.cat_i)


def ohne_snes(fe):
    fe.cats = [ZOCK, SYS]


fe, v, log, ok, gezeigt, plaetze = lauf(ohne_snes)
check("das Spielesystem ist weg: kein Platz, keine falsche Liste",
      plaetze[0] == ((None, 1), None, None), plaetze[0])
check("... System geht weiter", gezeigt == ALLE and ok is True, gezeigt)


def zweimal(fe):
    # Zwei Eintraege mit demselben Namen: der erste gilt
    fe.cats = [("System", dict(SYSTEM), None), SNES,
               ("System", dict(SYSTEM), None)]


fe, v, log, ok, gezeigt, plaetze = lauf(zweimal)
check("zwei gleiche Namen: der erste", plaetze[0][0] == (1, 0), plaetze[0])



def doppelt(fe):
    # Derselbe Knoten geht vor demselben Namen
    fe.cats = [("System", dict(SYSTEM), None), ZOCK, SNES, SYS]


fe, v, log, ok, gezeigt, plaetze = lauf(doppelt)
check("der Knoten selbst geht vor dem Namen",
      plaetze[0][0] == (2, 3) and fe.cat_i == 3, (plaetze[0], fe.cat_i))
fe, v, log, ok, gezeigt, plaetze = lauf(ra_dazu, cat_i=99)
check("ein Platz ausserhalb der Liste: bleibt, ohne Fehler",
      fe.cat_i == 99 and not [z for z in log if "Plaetze" in z], log)

# ---------------------------------------------------------------------------
print()
print("Test 5: es aendert sich nichts")
# ---------------------------------------------------------------------------
fe, v, log, ok, gezeigt, plaetze = lauf(lambda f_: None)
check("dieselben Plaetze, alle Gruppen",
      plaetze[0][0] == (1, 2) and gezeigt == ALLE and fe.cat_i == 2,
      (plaetze[0], fe.cat_i))


def kaputt(fe):
    fe.cats = [ZOCK, RA, SNES, SYS]
    fe._category_match_key = lambda e: 1 / 0


fe, v, log, ok, gezeigt, plaetze = lauf(kaputt)
check("ein Fehler dabei beendet die Vorfuehrung nicht", ok is True
      and [z for z in log if "Plaetze" in z], log)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("Alles in Ordnung.")
