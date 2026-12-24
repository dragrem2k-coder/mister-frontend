#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nach dem Start nichts Schweres neben der Bedienung (Build 414).

NUTZER: "schau mal es ruckelt nach Kaltstart, haben wir irgendwo nen
Fehler drin? Letzten 3-4 Builds?" - gefunden (Build 411): der Index der
eigenen Sammlung fuer die gemeinsamen Wertungen rechnet auf dem MiSTer bei
20000 Spielen 2-3 Sekunden im Hintergrund, und gleich in der ersten
Herzschlag-Runde holt Dragend die Wertungen vom Bot und gleicht ab -
beides mitten im ersten Aufbau.

GEPRUEFT WIRD:
  1. Der Index laesst alle TW_INDEX_HAPPEN Spiele Luft; ohne luft (Vergleich,
     wo jemand wartet) wie bisher; dasselbe Ergebnis.
  2. Die Schluessel werden gemerkt: ein zweiter Aufbau rechnet keinen neu.
  3. Solange bedient wird, wartet der Faden - aber hoechstens
     TW_INDEX_WARTEN Sekunden am Stueck; in Ruhe wartet er nicht.
  4. Der Hintergrund-Aufbau benutzt luft.
  5. Herzschlag: in der ersten Runde Lebenszeichen und Abgleich, aber
     keine Wertungen und kein Ticker; ab der zweiten beides.
"""
import os
import sys
import threading

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.town as TOWN                                   # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


print("Test 1-2: der Index")
TITEL = ["Spiel %04d (USA)" % i for i in range(1000)]
f = H.make_frontend(page=1, titles=TITEL)
kats, _s = f._town_index_kats()
luft = []
ohne = f._town_index_bauen(kats)
f._tw_schluessel_merk = None
gezaehlt = []
_echt = fm.TW.spiel_schluessel
fm.TW.spiel_schluessel = lambda sk, l: (gezaehlt.append(1), _echt(sk, l))[1]
try:
    mit = f._town_index_bauen(kats, luft=lambda: luft.append(1))
    n1 = len(gezaehlt)
    f._town_index_bauen(kats, luft=lambda: luft.append(1))
    n2 = len(gezaehlt) - n1
finally:
    fm.TW.spiel_schluessel = _echt
check("dasselbe Ergebnis mit und ohne luft", mit == ohne and len(mit) >= 1000)
check("luft alle TW_INDEX_HAPPEN Spiele",
      len(luft) >= 2 * (1000 // f.TW_INDEX_HAPPEN), len(luft))
check("zweiter Aufbau: kein Schluessel neu gerechnet", n1 >= 1000 and n2 == 0,
      (n1, n2))

print("Test 3: warten, solange bedient wird")
geschlafen = []
_schlaf = fm._ECHT_SCHLAF
fm._ECHT_SCHLAF = geschlafen.append
try:
    f._last_input_time = H.NOW[0] - 5
    f._town_index_luft()
    ruhig = list(geschlafen)
    geschlafen[:] = []
    f._last_input_time = H.NOW[0]          # Uhr steht: "immer bedient"
    f._town_index_luft()
    bedient = list(geschlafen)
finally:
    fm._ECHT_SCHLAF = _schlaf
check("in Ruhe: nur kurz abgeben", ruhig == [0.002], ruhig)
check("bedient: wartet in 0,1-s-Schritten, hoechstens TW_INDEX_WARTEN",
      bedient[0] == 0.002 and set(bedient[1:]) == {0.1}
      and abs(sum(bedient[1:]) - f.TW_INDEX_WARTEN) < 0.2, sum(bedient))
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
check("der Hintergrund-Aufbau benutzt luft",
      "luft=self._town_index_luft" in H.nur_code(H.koerper(
          quelle, "_town_index_bereit", "Frontend")))

print("Test 5: Herzschlag")


class Ende(BaseException):
    pass


tw = TOWN.Town(pfad=os.path.join(H._WT_ORDNER, "town_ruhe.json"))
protokoll = []
runden = [0]
gewartet = [0.0]
tw.herzschlag_einmal = lambda: protokoll.append("herz")
tw.abgleichen = lambda: protokoll.append("abgleich")
tw.online_holen = lambda: protokoll.append("online")
tw.wertungen_takt = lambda: protokoll.append("wertungen")
tw.ticker_holen = lambda: protokoll.append("ticker")


def schlaf(s):
    # Build 449: eine Runde wartet in mehreren Stuecken (nach Post sehen)
    gewartet[0] += s
    if gewartet[0] < TOWN.HERZSCHLAG - 0.001:
        return
    gewartet[0] = 0.0
    runden[0] += 1
    protokoll.append("|")
    if runden[0] >= 3:
        raise Ende()


_alt = TOWN._SCHLAF
TOWN._SCHLAF = schlaf
fehler = []
_hook = threading.excepthook
threading.excepthook = lambda a: fehler.append(a.exc_type)
try:
    tw.herzschlag_starten()
    tw._faden.join(10)
finally:
    TOWN._SCHLAF = _alt
    threading.excepthook = _hook
text = " ".join(protokoll)
check("erste Runde ohne Wertungen und Ticker, danach mit",
      text == "herz abgleich online | herz abgleich online wertungen ticker "
              "| herz abgleich online wertungen ticker |", text)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
