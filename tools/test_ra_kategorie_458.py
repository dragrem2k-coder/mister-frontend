#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Neue RA-Daten bauen nicht mehr das ganze Menue neu auf (Build 458).

NUTZER, 25.12.: "ab und zu reagiert die eingabe nicht ... passiert nichts
erst ein paar sekunden danach dann kam die joypad eingabe hinterher". Sein
Protokoll dazu:

    START davon scan_games()                   3841 ms
    START davon RA-Abgleich (68 ...)            500 ms
    EINGABE-STAU: down lag 8674 ms ungelesen beim Kernel

WAS HIER GEPRUEFT WIRD

  1. Der kurze Weg ergibt dieselbe Hauptseite wie ein voller Neuaufbau:
     ohne und mit vorhandener Kategorie, mit eigener Reihenfolge, mit
     ausgeblendeten Kategorien, mit "nur katalogisierte", mit Testarchiv.
  2. Auswahl und gemerkte Stellen bleiben an ihrer Kategorie.
  3. Dabei wird kein Spieleordner angefasst und nichts eingelesen.
  4. Gerechnet wird auf einem Faden, der innehaelt, solange bedient wird.
  5. Eingesetzt wird nur auf der Hauptseite und bei Ruhe.
  6. Ein Neuaufbau dazwischen macht ein laufendes Ergebnis ungueltig.
  7. Geht der Faden schief, bleibt der alte Weg.

Ausfuehren:
    python3 tools/test_ra_kategorie_458.py
"""
import os
import random
import sys
import tempfile
import threading
import time as ZEIT

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.hauptseite as HS                               # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


SYSTEME = (("NES", "NES"), ("SNES", "SNES"), ("Genesis", "Mega Drive"),
           ("GBA", "Game Boy Advance"))


def spiele_cats(anzahl=40):
    raus = []
    for sk, name in SYSTEME:
        def eintrag(i, sk=sk):
            return ("Spiel %d" % i, "game",
                    ("/f/%s/%d.rom" % (sk, i), ".rom", sk, None, None))
        node = {"items": [eintrag(i) for i in range(anzahl)],
                "folders": {"Ordner": {
                    "items": [eintrag(i) for i in range(100, 110)],
                    "folders": {"Tief": {"items": [eintrag(200)],
                                         "folders": {}}}}}}
        raus.append((name, node, sk))
    return raus


gelesen = []


def scan_ersatz(*a, **k):
    gelesen.append(1)
    return spiele_cats()


fm.scan_games = scan_ersatz
fm.ra_enabled = lambda: True
fm.lookup_ra_progress = lambda lookup, name, sk: lookup.get((name, sk))
TMP = tempfile.mkdtemp(prefix="ra458_")
HS.DATEI = os.path.join(TMP, "hauptseite.json")
katalog = [False]
fm.curated_only_active = lambda: katalog[0]


def katalog_ersatz(name, node, sk):
    """Nur Spiele mit gerader Nummer."""
    def gut(it):
        return it[1] != "game" or not it[0].startswith("Spiel ") \
            or int(it[0].split()[1]) % 2 == 0
    return (name, {"items": [i for i in node["items"] if gut(i)],
                   "folders": dict((n, katalog_ersatz(n, f, sk)[1])
                                   for n, f in node["folders"].items())}, sk)


fm.filter_curated = katalog_ersatz


def tabelle(saat):
    z = random.Random(saat)
    raus = {}
    for sk, _n in SYSTEME:
        for i in list(range(40)) + [100, 105, 200]:
            w = z.random()
            if w < .25:
                raus[("Spiel %d" % i, sk)] = (0, z.randint(5, 60))
            elif w < .4:
                raus[("Spiel %d" % i, sk)] = (z.randint(5, 9), 10)
    return raus


def bild(fe):
    """Die Hauptseite als vergleichbarer Wert (ohne die "_"-Merker)."""
    def knoten(n):
        return ([(i[0], i[1], repr(i[2])) for i in n["items"]],
                [(k, knoten(v)) for k, v in n["folders"].items()])
    return [(e[0], e[2], knoten(e[1])) for e in fe.cats]


H.set_screen(1920, 1080)
FE = H.make_frontend(page=0)
FE.inp.held = None
FE._haupt_zeichnet = 0


geduld = [500]


def warte(bedingung):
    """Bis der Faden fertig ist. Kam er einmal nicht, wird danach nicht mehr
    lange gewartet - sonst dauert ein roter Lauf Minuten."""
    for _ in range(geduld[0]):
        if bedingung():
            return
        ZEIT.sleep(0.01)
    geduld[0] = 5


def ruhe(sek=10.0):
    FE._last_input_time = fm.time.monotonic() - sek


def kurz(lookup):
    """RA-Daten treffen ein, der kurze Weg laeuft bis zum Ende."""
    FE._ra_pending_result = (lookup, True)
    ruhe()
    FE._maybe_apply_pending_ra_data()
    FE._maybe_ra_kategorie()
    warte(lambda: FE._ra_kat_ergebnis is not None)
    ruhe()
    FE._maybe_ra_kategorie()
    FE._maybe_rebuild_ra_categories()


def voll(lookup):
    FE._ra_lookup = lookup
    FE._rebuild_categories_preserving_selection()


print("Test 1: dieselbe Hauptseite wie nach einem vollen Neuaufbau")
K = HS.schluessel
alle = [K(e[0], e[2]) for e in FE.cats] + ["ra_hunter_cat"]
z = random.Random(9)
schlecht = []
laeufe = 0
mit = ohne = 0
for lauf in range(60):
    folge = [k for k in alle if k != HS.SYSTEM and z.random() < .5]
    z.shuffle(folge)
    aus = set(k for k in alle if k != HS.SYSTEM and z.random() < .12)
    if lauf % 4 == 0:
        folge, aus = [], set()
    HS.speichern(aus, folge)
    katalog[0] = z.random() < .25
    archiv = z.random() < .3
    FE._testarchiv_knoten = (
        (lambda: {"items": [("a", "game", ("x",))], "folders": {}})
        if archiv else (lambda: None))
    # Ausgangslage: ohne Daten, oder schon eine aeltere Kategorie
    voll({} if z.random() < .5 else tabelle(1000 + lauf))
    FE.cat_i = z.randrange(len(FE.cats))
    gewaehlt = FE._category_match_key(FE.cats[FE.cat_i])
    neu = {} if z.random() < .15 else tabelle(lauf)
    kurz(neu)
    a, ia = bild(FE), FE.cat_i
    hat = any(K(e[0], e[2]) == "ra_hunter_cat" for e in FE.cats)
    mit += hat
    ohne += not hat
    if gewaehlt != ("label", "RA-Erfolgsjäger") \
            and FE._category_match_key(FE.cats[ia]) != gewaehlt:
        schlecht.append((lauf, "Auswahl", gewaehlt))
    voll(neu)
    b = bild(FE)
    laeufe += 1
    if a != b:
        schlecht.append((lauf, [x[0] for x in a], [x[0] for x in b]))
check("%d Lagen, jede gleich" % laeufe, not schlecht, schlecht[:2])
check("darunter welche mit und welche ohne die Kategorie",
      mit > 20 and ohne > 3, "%d / %d" % (mit, ohne))

print()
print("Test 2: gemerkte Stellen wandern mit ihrer Kategorie")
HS.speichern(set(), ["ra_hunter_cat"])      # ganz nach vorn
katalog[0] = False
FE._testarchiv_knoten = lambda: None
voll({})
stelle = dict((K(e[0], e[2]), i) for i, e in enumerate(FE.cats))
FE.cat_i = stelle["sys:SNES"]
FE._kategorie_position = {stelle["sys:SNES"]: (7, 3, []),
                          stelle["sys:GBA"]: (2, 0, [])}
kurz(tabelle(3))
neu_s = dict((K(e[0], e[2]), i) for i, e in enumerate(FE.cats))
check("die Kategorie steht vorn", neu_s["ra_hunter_cat"] == 0, neu_s)
check("SNES bleibt gewaehlt", FE.cat_i == neu_s["sys:SNES"])
check("die Stellen haengen an SNES und GBA", FE._kategorie_position == {
    neu_s["sys:SNES"]: (7, 3, []), neu_s["sys:GBA"]: (2, 0, [])},
    FE._kategorie_position)

print()
print("Test 3: nichts wird eingelesen, kein Neuaufbau")
HS.speichern(set(), [])
voll({})
del gelesen[:]
zugriffe = []
bau = FE.build_categories
FE.build_categories = lambda *a, **k: zugriffe.append("bau")
echt_mt, echt_ld = os.path.getmtime, os.listdir
os.path.getmtime = lambda p: (zugriffe.append(p), echt_mt(p))[1]
os.listdir = lambda *p: (zugriffe.append(p), echt_ld(*p))[1]
try:
    kurz(tabelle(5))
finally:
    os.path.getmtime, os.listdir = echt_mt, echt_ld
    FE.build_categories = bau
check("die Kategorie ist da",
      any(K(e[0], e[2]) == "ra_hunter_cat" for e in FE.cats))
check("scan_games() nicht gerufen", not gelesen)
check("kein Ordner gefragt, kein Neuaufbau", not zugriffe, zugriffe[:3])
check("das alte Merkmal fuer den vollen Bau bleibt aus",
      FE._ra_categories_dirty is False)

print()
print("Test 4: gerechnet wird auf einem Faden, und er haelt inne")
voll({})
wer, halte = [], []
echt_knoten, echt_halt = FE._ra_hunter_knoten, FE._vorarbeit_innehalten
FE._ra_hunter_knoten = lambda *a, **k: (
    wer.append(threading.current_thread()), echt_knoten(*a, **k))[1]
FE._vorarbeit_innehalten = lambda: halte.append(1)
FE.RA_HAPPEN = 16
kurz(tabelle(6))
check("nicht auf dem Hauptfaden",
      wer and wer[0] is not threading.main_thread())
check("je System und alle RA_HAPPEN Spiele",
      len(halte) == 4 + (4 * 51) // 16, len(halte))
del FE.RA_HAPPEN, FE._ra_hunter_knoten, FE._vorarbeit_innehalten
check("ein Happen bleibt klein", 32 <= FE.RA_HAPPEN <= 512)

print()
print("Test 5: eingesetzt wird nur auf der Hauptseite und bei Ruhe")


def rechnen_lassen(lookup):
    voll({})
    FE._ra_pending_result = (lookup, True)
    FE._maybe_apply_pending_ra_data()
    ruhe()
    FE.page = 1
    FE._maybe_ra_kategorie()
    warte(lambda: FE._ra_kat_ergebnis is not None)


def da():
    return any(K(e[0], e[2]) == "ra_hunter_cat" for e in FE.cats)


rechnen_lassen(tabelle(7))
FE._maybe_ra_kategorie()
check("in einer Kategorie nicht, das Ergebnis wartet",
      not da() and FE._ra_kat_ergebnis is not None)
FE.page = 0
FE._last_input_time = fm.time.monotonic()
FE._maybe_ra_kategorie()
check("waehrend bedient wird auch nicht",
      not da() and FE._ra_kat_ergebnis is not None)
ruhe(FE.RA_NEUBAU_RUHE + 0.1)
FE._maybe_ra_kategorie()
check("bei Ruhe auf der Hauptseite ja", da())
vorher = FE.cats
FE._maybe_ra_kategorie()
check("und genau einmal", FE.cats is vorher)

print()
print("Test 6: ein Neuaufbau macht das laufende Ergebnis ungueltig")
rechnen_lassen(tabelle(8))
alt_ergebnis = FE._ra_kat_ergebnis
FE.page = 0
voll({})                                    # RA inzwischen ohne Daten
check("beim Aufbau verworfen", FE._ra_kat_ergebnis is None
      and FE._ra_kat_faellig is False)
FE._ra_kat_ergebnis = alt_ergebnis          # der Faden war spaeter fertig
ruhe()
FE._maybe_ra_kategorie()
check("auch wenn der Faden erst danach fertig wird",
      not da() and FE._ra_kat_ergebnis is None)

print()
print("Test 7: geht der Faden schief, bleibt der alte Weg")
voll({})
FE._ra_hunter_knoten = lambda *a, **k: 1 // 0
FE._ra_pending_result = (tabelle(9), True)
FE._maybe_apply_pending_ra_data()
FE.page = 1
FE._maybe_ra_kategorie()
warte(lambda: FE._ra_categories_dirty)
del FE._ra_hunter_knoten
check("dann wird wie frueher voll neu gebaut", FE._ra_categories_dirty)
FE.page = 0
ruhe()
FE._maybe_rebuild_ra_categories()
check("und die Kategorie kommt trotzdem", da())

print()
print("Test 8: auch der spaetere Neuversuch nimmt den kurzen Weg")
voll({})
FE._ra_fetch_ok = False
FE._ra_retry_count = 0
FE._ra_retry_next = 0.0
fm.get_ntp_sync_ok = lambda: True
fm.fetch_ra_progress_bounded = lambda timeout=5.0: [1]
fm.build_ra_lookup = lambda d: tabelle(10)
FE._maybe_retry_ra()
warte(lambda: FE._ra_fetch_ok and FE._ra_kat_faellig)
check("nur die eine Kategorie ist faellig",
      FE._ra_kat_faellig and not FE._ra_categories_dirty)
check("die Hausarbeit ruft den kurzen Weg",
      "self._maybe_ra_kategorie)" in H.nur_code(
          H.koerper(open(os.path.join(_HIER, "..", "frontend",
                                      "frontend.py"),
                         encoding="utf-8").read(), "draw")))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLE TESTS ERFOLGREICH")
