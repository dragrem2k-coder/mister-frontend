#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vorfuehrung: SNES/Mega Drive, ein zufaelliges Spiel, der eigene Test
und Dragend Town (Build 420).

NUTZERWUNSCH: "in der Vorfuehrung nicht mehr durch die Arcade- oder
C64-Spiele scrollen, sondern durch SNES oder Mega Drive, und in der
Vorfuehrung sollte auch noch Dragend Town gezeigt werden! Ausserdem waere
es super, irgendein SNES-Spiel zu starten anstatt Super Mario World und
dann auch wieder die Anleitung dazu sowie den Testbericht von Kultboy!
Auch die eigenen Testseiten mit Bewertung anzeigen!"

GEPRUEFT WIRD:
  1. liste_kategorie(): SNES oder Mega Drive (zufaellig, mit Ordnern
     gezaehlt), zu kurze nicht, sonst die laengste; die Messung nimmt
     dieselbe.
  2. spiele_im_baum() und spiel_waehlen(): alle startbaren Spiele (keine
     .mgl, flache zuerst); das mit den meisten Punkten (Anleitung,
     Kultboy, eigene Wertung), unter gleichen zufaellig; Spiele mit
     Kultboy-Zuordnung oder Wertung werden immer geprueft.
  3. _spiel_wahl() im Frontend: Kultboy-Datei, Wertungen, Anleitungen.
  4. Der eigene Test: Wertungskasten des Spiels, sonst der besten
     Wertung; ohne Wertungen nichts; die Hand drueckt nur hoch/runter
     und B - die Wertungsdatei bleibt Byte fuer Byte gleich.
  5. Dragend Town: Tafel und Town-Fenster nur mit Town-Bot; das Fenster
     schickt nie etwas.
  6. Die Schritte: eigener Test in Kapitel 3, Town in Kapitel 6, die
     Ansagen nennen Liste und Spiel.

Ausfuehren:
    python3 tools/test_vorfuehrung_town_test.py
"""
import json
import os
import random
import shutil
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.vorfuehrung as V                               # noqa: E402
import fe.bench as BENCH                                 # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.wertungen as WT                                # noqa: E402
import fe.kultboy as KB                                  # noqa: E402
import fe.anleitung as ANL                               # noqa: E402
import fe.town as TOWN                                   # noqa: E402

fm.time.monotonic = time.perf_counter
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="vorf420_")


def spiel(name, sk="SNES", ft=0):
    return (name, "game", ("/g/%s.sfc" % name, ".sfc", sk, "SNES.rbf",
                           (0, ft, 0)))


def knoten(items, folders=None):
    return {"items": list(items), "folders": dict(folders or {})}


# ---------------------------------------------------------------------
print("Test 1: welche Liste")
# ---------------------------------------------------------------------
class F(object):
    pass


fe = F()
fe.cats = [("Arcade", knoten([spiel("a%d" % i) for i in range(500)]),
            "ARCADE"),
           ("C64", knoten([spiel("c%d" % i) for i in range(300)]), "C64"),
           ("SNES", knoten([spiel("s%d" % i) for i in range(5)],
                           {"A": knoten([]), "B": knoten([]),
                            "C": knoten([])}), "SNES"),
           ("Mega Drive", knoten([spiel("m%d" % i) for i in range(40)]),
            "Genesis")]
gezogen = {V.liste_kategorie(fe, BENCH)[2] for _ in range(40)}
check("SNES oder Mega Drive, nicht Arcade/C64 (Ordner zaehlen mit)",
      gezogen == {"SNES", "Mega Drive"}, gezogen)
fe.cats[2] = ("SNES", knoten([spiel("s%d" % i) for i in range(3)]), "SNES")
gezogen = {V.liste_kategorie(fe, BENCH)[2] for _ in range(20)}
check("eine zu kurze SNES-Liste nicht", gezogen == {"Mega Drive"},
      gezogen)
fe.cats = fe.cats[:2]
check("ohne beide: die laengste wie bisher",
      V.liste_kategorie(fe, BENCH)[2] == "Arcade")
quelle = open(V.__file__, encoding="utf-8").read()
check("die Messung nimmt dieselbe Liste", "kat=self._liste_kat)" in quelle
      and quelle.count("kat=self._liste_kat") == 2)

# ---------------------------------------------------------------------
print()
print("Test 2: welches Spiel")
# ---------------------------------------------------------------------
baum = knoten([spiel("Oben"), spiel("Fertig", ft="mgl"),
               ("Ordner", "folder", "X")],
              {"Z": knoten([spiel("Tief")]), "A": knoten(
                  [spiel("Mitte")], {"B": knoten([spiel("Ganz tief")])})})
alle = V.spiele_im_baum(baum)
check("alle startbaren Spiele, flache zuerst, keine .mgl",
      [(p, it[0]) for p, it in alle] == [
          ([], "Oben"), (["A"], "Mitte"), (["Z"], "Tief"),
          (["A", "B"], "Ganz tief")], alle)
spiele = [([], spiel("Spiel %03d" % i)) for i in range(400)]
ANL_JA = {"Spiel 010", "Spiel 300", "Spiel 301"}
KB_JA = {"Spiel 300", "Spiel 399"}
WT_JA = {"Spiel 300", "Spiel 301", "Spiel 200"}


def anl(it):
    return it[0] in ANL_JA


def kb(it):
    return it[0] in KB_JA


def wt(it):
    return it[0] in WT_JA


gezogen = {V.spiel_waehlen(spiele, anl, kb, wt)[1][0] for _ in range(30)}
check("das mit Anleitung, Kultboy und Wertung gewinnt", gezogen
      == {"Spiel 300"}, gezogen)
KB_JA = {"Spiel 399", "Spiel 301"}
gezogen = {V.spiel_waehlen(spiele, anl, kb, wt)[1][0] for _ in range(30)}
check("ohne Stichprobe gefunden (Kultboy/Wertung immer geprueft)",
      gezogen == {"Spiel 301"}, gezogen)
KB_JA, WT_JA, ANL_JA = set(), set(), set()
gezogen = {V.spiel_waehlen(spiele, anl, kb, wt)[1][0] for _ in range(60)}
check("ohne alles: zufaellig (nicht immer dasselbe)", len(gezogen) > 20,
      len(gezogen))
check("Fehler in einer Pruefung: zaehlt nicht, bricht nicht ab",
      V.spiel_waehlen(spiele[:3], lambda it: 1 / 0, kb, wt) is not None)
check("keine Spiele: None", V.spiel_waehlen([], anl, kb, wt) is None)

# ---------------------------------------------------------------------
print()
print("Test 3: _spiel_wahl() im Frontend")
# ---------------------------------------------------------------------
TITEL = ["Spiel %02d" % i for i in range(40)]
f = H.make_frontend(page=0, titles=TITEL)
n0, node, _sk = f.cats[0]
node["folders"] = {"Nintendo": knoten([spiel("Donkey Kong Country (USA)"),
                                       spiel("Zelda (USA)")])}
node["items"] = [spiel(t_) for t_ in TITEL]
node.pop("_display_items_cache", None)
f.cats[0] = (n0, node, "SNES")
_merk = (KB.an, KB.ZUORDNUNG_FILE, ANL.anleitung_finden, ANL.betrachter_fuer,
         WT.AN_FLAG, WT.DATEI)
KB.ZUORDNUNG_FILE = os.path.join(TMP, "kultboy_zuordnung.json")
json.dump({"SNES|Donkey Kong Country (USA)": 99, "SNES|Spiel 03": 5},
          open(KB.ZUORDNUNG_FILE, "w", encoding="utf-8"))
KB.an = lambda: True
ANL.anleitung_finden = lambda sk, name: ("/m/%s.pdf" % name) if name in (
    "Donkey Kong Country (USA)", "Spiel 07") else None
ANL.betrachter_fuer = lambda pfad: "/bin/true"
WT.AN_FLAG = os.path.join(TMP, "wertungen_an")
WT.DATEI = os.path.join(TMP, "bewertungen.json")
open(WT.AN_FLAG, "w").close()
WT.schalter_neu_lesen()
WT.vergessen()
try:
    v = V.Vorfuehrung(f, fm, S, BENCH, log=lambda t_: None)
    wahl = {v._spiel_wahl()[2][0] for _ in range(10)}
    check("Anleitung und Kultboy: Donkey Kong Country, im Unterordner",
          wahl == {"Donkey Kong Country (USA)"}
          and v._spiel_wahl()[:2] == (0, ["Nintendo"]), wahl)
    g = H.make_frontend(page=0, titles=["X"])
    g.cats = [c for c in g.cats if c[2] != "SNES"]
    check("ohne SNES-Kategorie: None", V.Vorfuehrung(
        g, fm, S, BENCH)._spiel_wahl() is None)

    # -----------------------------------------------------------------
    print()
    print("Test 4: der eigene Test")
    # -----------------------------------------------------------------
    v._wahl = v._spiel_wahl()
    v._snes_live = v._snes_live  # (nur der Lesbarkeit halber)
    _w = v._warten
    v._warten = lambda s: None
    v._snes_live(0.5)
    v._warten = _w
    check("die SNES-Station steht auf dem gewaehlten Spiel",
          v._spiel and v._spiel[0] == "Donkey Kong Country (USA)"
          and f.nav_path == ["Nintendo"], (v._spiel, f.nav_path))
    _p = V.Ablauf.__init__

    def _schnell(self, echt, schritte, pause, ende, erster=None):
        _p(self, echt, schritte, pause / 20.0,
           time.monotonic() + (ende - time.monotonic()) / 20.0,
           None if erster is None else erster / 20.0)

    V.Ablauf.__init__ = _schnell
    geoeffnet = []
    _wk = f.wertungskasten

    def kasten(label, kind, arg, sk, spass=None):
        tasten = []
        while True:
            k_ = f.inp.read_action(timeout=None)
            tasten.append(k_)
            if k_ in ("back", "exit"):
                geoeffnet.append((label, sk, tasten))
                return None

    f.wertungskasten = kasten
    try:
        check("ohne eine einzige Wertung: uebersprungen",
              v._eigener_test_live(6.0) is None and geoeffnet == [])
        json.dump({"version": 1, "spiele": {
            "SNES|Spiel 05": {"label": "Spiel 05", "syskey": "SNES",
                              "spass": 91, "datum": "2026-11-01"},
            "SNES|Spiel 06": {"label": "Spiel 06", "syskey": "SNES",
                              "spass": 70, "datum": "2026-11-01"}}},
                  open(WT.DATEI, "w", encoding="utf-8"))
        WT.vergessen()
        v._eigener_test_live(6.0)
        check("Spiel nicht bewertet: der Kasten der besten Wertung",
              [g_[:2] for g_ in geoeffnet] == [("Spiel 05", "SNES")],
              geoeffnet)
        check("die Hand drueckt nur hoch/runter, dann B",
              geoeffnet and set(geoeffnet[0][2]) <= {"up", "down", "back"}
              and geoeffnet[0][2][-1] == "back"
              and set(V.EIGENER_TEST_TASTEN) <= {"up", "down"},
              geoeffnet and geoeffnet[0][2])
        d = json.load(open(WT.DATEI, encoding="utf-8"))
        d["spiele"]["SNES|Donkey Kong Country (USA)"] = {
            "label": "Donkey Kong Country (USA)", "syskey": "SNES",
            "spass": 80, "datum": "2026-11-02"}
        json.dump(d, open(WT.DATEI, "w", encoding="utf-8"))
        WT.vergessen()
        geoeffnet[:] = []
        v._eigener_test_live(6.0)
        check("Spiel bewertet: sein eigener Kasten",
              [g_[:2] for g_ in geoeffnet]
              == [("Donkey Kong Country (USA)", "SNES")], geoeffnet)
        # Der echte Kasten mit der Hand: die Datei bleibt, wie sie war.
        f.wertungskasten = _wk
        vorher = open(WT.DATEI, "rb").read()
        mtime = os.stat(WT.DATEI).st_mtime_ns
        v._eigener_test_live(6.0)
        check("der echte Wertungskasten: Datei Byte fuer Byte gleich",
              open(WT.DATEI, "rb").read() == vorher
              and os.stat(WT.DATEI).st_mtime_ns == mtime
              and not os.path.exists(WT.DATEI + ".tmp"))
        check("... und danach wieder das echte Eingabegeraet",
              not isinstance(f.inp, V.Ablauf))
        os.remove(WT.AN_FLAG)
        WT.schalter_neu_lesen()
        f.wertungskasten = kasten
        geoeffnet[:] = []
        check("Wertungen aus: nichts", v._eigener_test_live(6.0) is None
              and geoeffnet == [])

        # -------------------------------------------------------------
        print()
        print("Test 5: Dragend Town")
        # -------------------------------------------------------------
        _tl = TOWN.laden
        aufgerufen = []
        f.town_tafel_bildschirm = lambda: aufgerufen.append("tafel")
        try:
            TOWN.laden = lambda *a, **k: {}
            f.town = object()
            check("ohne Town-Bot: Tafel und Fenster uebersprungen",
                  v._town_tafel_live(5.0) is None
                  and v._town_fenster_live(5.0) is None
                  and aufgerufen == [])
            TOWN.laden = lambda *a, **k: {"server": "http://192.0.2.1:8099",
                                          "schluessel": "a" * 32}
            if not TOWN.schluessel_gueltig("a" * 32):
                TOWN.laden = lambda *a, **k: {"server": "x", "schluessel":
                                              "x"}
                _mod = TOWN.modus
                TOWN.modus = lambda d=None: "bot"
            else:
                _mod = TOWN.modus
            v._town_tafel_live(5.0)
            check("mit Town-Bot: die Tafel", aufgerufen == ["tafel"],
                  aufgerufen)

            class Stadt(object):
                gesendet = []

                def einstellungen(self):
                    return TOWN.laden()

                def verlauf(self, **kw):
                    return True, [{"art": "nachricht", "name": "Max",
                                   "text": "Hallo", "zeit": 1}]

                def online_holen(self, **kw):
                    return 0

                def nachricht(self, text, **kw):
                    Stadt.gesendet.append(text)
                    return True, 200

            f.town = Stadt()
            f.town.online_liste = []
            erg = v._town_fenster_live(5.0)
            check("das Town-Fenster: geblaettert, nie gesendet",
                  Stadt.gesendet == [] and not isinstance(f.inp, V.Ablauf),
                  (erg, Stadt.gesendet))
            check("... die Hand drueckt dort nur hoch/runter",
                  set(V.TOWN_FENSTER_TASTEN) <= {"up", "down"})
            TOWN.modus = _mod
        finally:
            TOWN.laden = _tl
    finally:
        V.Ablauf.__init__ = _p
finally:
    (KB.an, KB.ZUORDNUNG_FILE, ANL.anleitung_finden, ANL.betrachter_fuer,
     WT.AN_FLAG, WT.DATEI) = _merk
    WT.schalter_neu_lesen()
    WT.vergessen()

# ---------------------------------------------------------------------
print()
print("Test 6: die Schritte")
# ---------------------------------------------------------------------
f = H.make_frontend(page=0)
v = V.Vorfuehrung(f, fm, S, BENCH)
v._liste_kat = (3, 99, "Mega Drive")
v._wahl = (0, [], spiel("Donkey Kong Country (USA)"))
st = v.schritte()
k3 = [s_.name for s_ in st if s_.kapitel == 3]
k6 = [s_.name for s_ in st if s_.kapitel == 7]
check("Kapitel 3: der eigene Test nach dem Heft-Test",
      k3 == ["snes", "spiel", "anleitung", "heft", "eigener_test",
             "zeitreise"], k3)
check("Kapitel 7 (seit Build 427): Dragend Town (Menue, Tafel, Fenster), "
      "dann Netplay",
      k6[-4:] == ["town_menue", "town_tafel", "town_fenster", "netplay"],
      k6)
ansagen = {s_.name: " ".join(s_.ansage[1]) for s_ in st if s_.ansage}
check("die Ansagen nennen Liste und Spiel",
      "Mega Drive" in ansagen.get("liste_liste", "")
      and "Donkey Kong Country (USA)" in ansagen.get("snes", ""), ansagen)
v._liste_kat, v._wahl = None, None
st = v.schritte()
check("ohne Wahl: allgemeine Ansagen", "Super Mario World" not in " ".join(
    " ".join(s_.ansage[1]) for s_ in st if s_.ansage))
check("neun Kapitel, lueckenlos",
      sorted(set(s_.kapitel for s_ in st)) == list(range(1, 10))
      and [s_.kapitel for s_ in st] == sorted(s_.kapitel for s_ in st))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
