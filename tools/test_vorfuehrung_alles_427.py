#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vorfuehrung: Netplay und alles, was Dragend kann (Build 427).

NUTZERWUNSCH: "ich haette gerne das Netplay und alles mit in die
Vorfuehrung eingebaut - es soll alles gezeigt werden, damit jeder sieht,
was Dragend mittlerweile alles kann: Funktionen, Menues, einfach alles -
fehlerfrei!"

GEPRUEFT WIRD:
  1. Neun Kapitel, lueckenlos; Kapitel 7 (Town und Netplay) und 8 (alles)
     mit ihren Seiten und Stationen; der Rundgang durch das Systemmenue
     trifft jede genannte Gruppe wirklich.
  2. Die Seiten Kapitel 7, 8 und 9 in de/en, in jedem Town- und
     Netplay-Zustand, mit den echten Werten aus dem Systemmenue.
  3. Die Netplay-Station: der echte Bildschirm mit Raeumen - beigetreten
     wird nie (kein run_core), netplay.ini bleibt Byte fuer Byte.
  4. Erste Hilfe, Speicherplatz, Netzwerk, Geheimnisse laufen durch, ohne
     dass ein Script startet oder etwas geschrieben wird.
  5. Die Hand drueckt in allen Bildschirmen nur hoch und runter (nie A).
  6. Texte und Doku: neun Kapitel.

Ausfuehren:
    python3 tools/test_vorfuehrung_alles_427.py
"""
import os
import re
import shutil
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

fm = H.fm
import fe.vorfuehrung as V                               # noqa: E402
import fe.bench as BENCH                                 # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.netplay_raeume as NP                           # noqa: E402
import fe.town as TOWN                                   # noqa: E402
import fe.translations as _TR                            # noqa: E402
from fe.translations import t                            # noqa: E402


def set_lang(s):
    _TR.CURRENT_LANG = s

fm.time.monotonic = time.perf_counter
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="vf427_")
LOGS = []

# ---------------------------------------------------------------------
print("Test 1: Kapitel und Schritte")
# ---------------------------------------------------------------------
f = H.make_frontend(page=0)
v = V.Vorfuehrung(f, fm, S, BENCH, MENU=MENU, log=LOGS.append)
st = v.schritte()
check("neun Kapitel mit Titel de/en",
      [k for k, _ in V.KAPITEL] == list(range(1, 10))
      and all(de and en for _k, (de, en) in V.KAPITEL))
check("lueckenlos und aufsteigend",
      sorted(set(s_.kapitel for s_ in st)) == list(range(1, 10))
      and [s_.kapitel for s_ in st] == sorted(s_.kapitel for s_ in st))
k7 = [s_.name for s_ in st if s_.kapitel == 7]
k8 = [s_.name for s_ in st if s_.kapitel == 8]
check("Kapitel 7: Seite, Town-Menue, Tafel, Fenster, Netplay-Raeume",
      k7 == ["zusammen", "town_menue", "town_tafel", "town_fenster",
             "netplay"], k7)
check("Kapitel 8: Seite, ganzes Systemmenue, Erste Hilfe, Speicherplatz, "
      "Netzwerk, Geheimnisse, Testbild",
      k8 == ["alles"] + ["menue_" + g[10:] for g in V.MENUE_RUNDGANG]
      + ["erste_hilfe", "speicherplatz", "netzwerk", "geheimnisse",
         "testbild"], k8)
check("Kapitel 9: das Ergebnis",
      [s_.name for s_ in st if s_.kapitel == 9] == ["ergebnis"])
check("Rundgang mit einer Ansage am Anfang",
      [bool(s_.ansage) for s_ in st if s_.name.startswith("menue_")]
      == [True] + [False] * (len(V.MENUE_RUNDGANG) - 1))
gruppen = MENU.system_items()["folders"]
check("jede Gruppe des Rundgangs gibt es im Systemmenue (de)",
      all(t(g) in gruppen for g in V.MENUE_RUNDGANG),
      [g for g in V.MENUE_RUNDGANG if t(g) not in gruppen])
zusammen = set(V.MENUE_RUNDGANG) | {"sys_group_look", "sys_group_town"}
check("zusammen mit Kapitel 4 und 7: jede Gruppe des Systemmenues",
      all(any(t(g) == name for g in zusammen) for name in gruppen
          if name not in ("Cores", "Scripts", t("sys_suche"))), sorted(gruppen))
v._kat = (None, V.DEMO._system_kategorie(f))
for name in ["menue_" + g[10:] for g in V.MENUE_RUNDGANG]:
    sta = [s_ for s_ in st if s_.name == name][0]
    LOGS[:] = []
    akt = sta.ausfuehren(0.3)
    check("%s: die Gruppe wird geoeffnet" % name,
          akt is None and not any("uebersprungen" in z for z in LOGS)
          and f.page == 1 and f.nav_path and f.nav_path[0] in gruppen,
          (akt, LOGS, getattr(f, "nav_path", None)))

# ---------------------------------------------------------------------
print()
print("Test 2: die Seiten in jedem Zustand")
# ---------------------------------------------------------------------
_np = (NP.zustand, NP.raeume)
_town = TOWN.laden
BOT = {"server": "http://192.168.1.5:8091", "schluessel": "k" * 24,
       "name": "Anna"}
fehler = []
for sprache in ("de", "en"):
    set_lang(sprache)
    for W, Hh in ((1920, 1080), (640, 480), (320, 240)):
        H.set_screen(W, Hh)
        fe2 = H.make_frontend(page=0)
        v2 = V.Vorfuehrung(fe2, fm, S, BENCH, MENU=MENU)
        for town in ({}, {"webhook": "https://x"}, BOT):
            TOWN.laden = (lambda d: lambda pfad=None: dict(
                TOWN.vorgaben(), **d))(town)
            for zust in (NP.KEIN_NETPLAY, NP.AUS, NP.KEIN_SERVER,
                         NP.NICHT_BEREIT, NP.BEREIT):
                NP.zustand = (lambda z: lambda *a, **k: (z, "/x"))(zust)
                NP.raeume = lambda o: [1, 2]
                for name in ("zusammen", "alles", "ergebnis"):
                    try:
                        se = getattr(v2, "seite_" + name)()
                        se.zeichnen(fe2, fm, 0, True)
                        se.zeichnen(fe2, fm, 999, True)
                    except Exception as e:               # noqa: BLE001
                        fehler.append((sprache, W, name, zust, repr(e)))
check("alle Seiten, alle Zustaende, de/en, drei Aufloesungen",
      fehler == [], fehler[:3])
set_lang("de")
H.set_screen(640, 480)
f = H.make_frontend(page=0)
v = V.Vorfuehrung(f, fm, S, BENCH, MENU=MENU, log=LOGS.append)
v._kat = (None, V.DEMO._system_kategorie(f))
st = v.schritte()


def texte(seite):
    return " ".join(" ".join(str(x) for x in b[1:]) for b in seite.bloecke)


TOWN.laden = lambda pfad=None: dict(TOWN.vorgaben(), **BOT)
NP.zustand = lambda *a, **k: (NP.BEREIT, "/x")
NP.raeume = lambda o: [1, 2, 3]
q = texte(v.seite_zusammen())
check("Seite 7: Town mit Bot als Anna, Netplay mit 3 Raeumen, Einrichten "
      "mit dem Pad", "mit Town-Bot (als Anna)" in q and "3 Räume offen" in q
      and "mit dem Pad" in q, q[:300])
TOWN.laden = lambda pfad=None: TOWN.vorgaben()
NP.zustand = lambda *a, **k: (NP.KEIN_NETPLAY, None)
q = texte(v.seite_zusammen())
check("ohne Town und Netplay: ehrlich, mit dem Weg per Script",
      "nicht eingerichtet" in q and "noch nicht installiert" in q
      and "Frontend Netplay Einrichten" in q)
q = texte(v.seite_alles())
for h in ("RETROACHIEVEMENTS", "ATTRACT", "BIBLIOTHEK", "HEFTE",
          "STREAMEN", "SICHER", "GEHEIMNISSE", "BROWSER"):
    check("Seite 8 nennt %s" % h, h in q)
gr = v._einstellungen()
alle = dict(kv for w in gr.values() for kv in w)
check("Seite 8 zeigt echte Werte aus dem Systemmenue",
      V.wert_aus_beschriftung(alle["attract"]) in q
      and V.wert_aus_beschriftung(alle["kultboy_an"]) in q)
q = texte(v.seite_ergebnis())
check("Ergebnis: Town und Netplay", "Town" in q and "Netplay" in q
      and v.seite_ergebnis().kapitel == 9)
(NP.zustand, NP.raeume) = _np
TOWN.laden = _town

# ---------------------------------------------------------------------
print()
print("Test 3: die Netplay-Station")
# ---------------------------------------------------------------------
JOIN = os.path.join(TMP, "_Join")
os.makedirs(JOIN)
MGL = ('<mistergamedescription><rbf>_Netplay/_Cores/SNES_netplay</rbf>'
       '<netplay kind="room" id="a1b2c3d4"/></mistergamedescription>')
open(os.path.join(JOIN, "Bert - Super Mario World (SNES).mgl"),
     "w").write(MGL)
INI = os.path.join(TMP, "netplay.ini")
open(INI, "wb").write(b"[netplay]\nserver=x:7845\nkey=GEHEIM\n")
vorher = open(INI, "rb").read()
gestartet = []
skripte = []
f.run_core = lambda *a, **k: gestartet.append(a)
f.run_script = lambda *a, **k: skripte.append(a)
NP.zustand = lambda *a, **k: (NP.BEREIT, JOIN)
gezeichnet = []
_text = f.fb.text
f.fb.text = lambda x, y, txt, *a, **k: (gezeichnet.append(str(txt)),
                                        _text(x, y, txt, *a, **k))
sta = [s_ for s_ in st if s_.name == "netplay"][0]
LOGS[:] = []
akt = sta.ausfuehren(3.0)
check("der echte Bildschirm mit dem Raum", any(
    "Bert" in g and "Super Mario World" in g for g in gezeichnet),
    (gezeichnet[:5], LOGS))
check("nie beigetreten, nichts geschrieben, kein Abbruch",
      gestartet == [] and skripte == [] and akt is None
      and open(INI, "rb").read() == vorher, (gestartet, akt))
NP.zustand = lambda *a, **k: (NP.KEIN_NETPLAY, None)
del gezeichnet[:]
akt = sta.ausfuehren(1.5)
check("ohne Netplay: der Hinweis, was fehlt", akt is None and any(
    "Netplay" in g for g in gezeichnet))
NP.zustand = _np[0]

# ---------------------------------------------------------------------
print()
print("Test 4: Erste Hilfe, Speicherplatz, Netzwerk, Geheimnisse")
# ---------------------------------------------------------------------
for name in ("erste_hilfe", "speicherplatz", "netzwerk", "geheimnisse",
             "testbild"):
    sta = [s_ for s_ in st if s_.name == name][0]
    LOGS[:] = []
    t0 = time.perf_counter()
    akt = sta.ausfuehren(2.0)
    dauer = time.perf_counter() - t0
    check("%s: laeuft durch, nichts gestartet (%.1f s)" % (name, dauer),
          akt is None and skripte == [] and gestartet == []
          and not any("fehlt" in z or "Fehler" in z for z in LOGS)
          and dauer < 30, LOGS)

LOGS[:] = []
check("fehlt ein Bildschirm: uebersprungen und gesagt, kein Abbruch",
      v._schirm_live("gibt_es_nicht", (), "Test")(1.0) is None
      and any("fehlt" in z for z in LOGS), LOGS)

# ---------------------------------------------------------------------
print()
print("Test 5: die Hand drueckt nie A")
# ---------------------------------------------------------------------
erlaubt = {"up", "down"}
check("alle festen Drehbuecher nur hoch/runter", all(
    set(x) <= erlaubt for x in (V.NETPLAY_TASTEN, V.BLAETTERN_TASTEN,
                                V.EIGENER_TEST_TASTEN,
                                V.TOWN_FENSTER_TASTEN)))
q = open(V.__file__, encoding="utf-8").read()
aufrufe = re.findall(r"_schirm_live\(\s*\"(\w+)\",\s*([^,]+),", q)
inline = [a for _m, a in aufrufe if a.strip().startswith("(")]
check("auch die direkt eingetragenen", aufrufe and all(
    set(re.findall(r'"(\w+)"', a)) <= erlaubt for a in inline), aufrufe)
check("Netplay einrichten laeuft nicht live",
      "netplay_einrichten_bildschirm" not in q)

# ---------------------------------------------------------------------
print()
print("Test 6: Texte und Doku")
# ---------------------------------------------------------------------
import fe.translations as TR                             # noqa: E402
qt = open(TR.__file__, encoding="utf-8").read()
check("Menuepunkt: neun Kapitel",
      # Build 468: im Menue steht nur noch "Vorführung"
      '"sys_vorfuehrung": {"en": "Presentation", "de": "Vorführung"}' in qt)
for name in ("HANDBUCH.md", "MANUAL_EN.md"):
    d = open(os.path.join(REPO, "docs", name), encoding="utf-8").read()
    check("%s: Build 427, Kapitel 7 und 8" % name,
          ("Seit Build 427: neun Kapitel" in d
           or "Since build 427: nine chapters" in d)
          and ("Kapitel 8" in d or "chapter 8" in d))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
