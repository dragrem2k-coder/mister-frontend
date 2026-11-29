#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Titelabruf des Radios haelt nichts mehr an (Build 359).

DER BEFUND: RainwaveRadio.tick() laeuft am Ende JEDES Durchgangs der
Hauptschleife (ueber MusicPlayer.tick()) und holte alle 15 Sekunden den
laufenden Titel - direkt, per HTTPS, mit einer Frist von 6 Sekunden.
Auf dem ARM des MiSTer kostet allein der TLS-Handschlag Hunderte
Millisekunden: beim Scrollen ein Haenger alle 15 Sekunden, und nach
jedem Spiel genau dieser Abruf in "Musik, Overlay" (Bench 29: Median
772 ms vor dem ersten Bild).

GEPRUEFT WIRD:
  1. tick() kehrt sofort zurueck, auch wenn der Abruf eine halbe
     Sekunde dauert; der Titel kommt danach.
  2. Waehrend ein Abruf laeuft, startet kein zweiter.
  3. Stationswechsel waehrend des Abrufs: das alte Ergebnis wird
     verworfen, danach wird die neue Station geholt.
  4. Ein Fehler wird gemeldet, der alte Titel bleibt, der naechste
     Abruf ist wieder moeglich.
  5. Im Quelltext steht der Abruf nur noch im Faden.

Ausfuehren:
    python3 tools/test_radio_faden.py
"""
import os
import sys
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))
import rainwave as R                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def antwort(titel):
    return {"sched_current": {"songs": [{"title": titel,
                                         "artists": [{"name": "Band"}]}]}}


def warten(radio, hoechstens=3.0):
    ende = time.monotonic() + hoechstens
    while radio._holt and time.monotonic() < ende:
        time.sleep(0.01)
    return not radio._holt


_echt = R._fetch_info
aufrufe = []
try:
    # -----------------------------------------------------------------------
    print("Test 1: tick() wartet nicht auf das Netz")
    # -----------------------------------------------------------------------
    tor = threading.Event()

    def langsam(sid, timeout=6):
        aufrufe.append(sid)
        tor.wait(2.0)
        return antwort("Titel %d" % sid)
    R._fetch_info = langsam
    radio = R.RainwaveRadio(sid=1)
    t0 = time.monotonic()
    radio.tick()
    dauer = time.monotonic() - t0
    check("tick() kehrt sofort zurueck (unter 50 ms)", dauer < 0.05,
          "%.1f ms" % (dauer * 1000))
    check("der Abruf laeuft", radio._holt and radio.now_playing() is None)

    # -----------------------------------------------------------------------
    print()
    print("Test 2: kein zweiter Abruf, solange einer laeuft")
    # -----------------------------------------------------------------------
    radio._last_poll = 0.0                 # Intervall erzwungen abgelaufen
    radio.tick()
    radio.tick()
    time.sleep(0.05)
    check("genau ein Abruf", len(aufrufe) == 1, aufrufe)
    tor.set()
    check("der Abruf endet", warten(radio))
    check("der Titel ist da", radio.now_playing() == "Band - Titel 1",
          radio.now_playing())
    radio._last_poll = time.monotonic()     # eben erst abgefragt
    radio.tick()
    check("innerhalb des Intervalls kein neuer Abruf", len(aufrufe) == 1
          and not radio._holt)

    # -----------------------------------------------------------------------
    print()
    print("Test 3: Stationswechsel waehrend des Abrufs")
    # -----------------------------------------------------------------------
    tor.clear()
    del aufrufe[:]
    radio._last_poll = 0.0
    radio.tick()                           # holt Station 1
    radio.set_station(4)
    radio.tick()                           # laeuft noch - nichts
    tor.set()
    warten(radio)
    check("das Ergebnis der alten Station wird verworfen",
          radio.now_playing() is None, radio.now_playing())
    radio.tick()                           # jetzt die neue Station
    warten(radio)
    check("danach wird die neue Station geholt",
          aufrufe == [1, 4] and radio.now_playing() == "Band - Titel 4",
          (aufrufe, radio.now_playing()))

    # -----------------------------------------------------------------------
    print()
    print("Test 4: ein Fehler")
    # -----------------------------------------------------------------------
    meldungen = []
    radio._log = meldungen.append

    def kaputt(sid, timeout=6):
        raise OSError("Netz weg")
    R._fetch_info = kaputt
    radio._last_poll = 0.0
    radio.tick()
    warten(radio)
    check("gemeldet, der alte Titel bleibt, der Faden ist frei",
          any("Netz weg" in m for m in meldungen)
          and radio.now_playing() == "Band - Titel 4" and not radio._holt,
          meldungen)
    R._fetch_info = langsam
    tor.set()
    radio._last_poll = 0.0
    radio.tick()
    warten(radio)
    check("der naechste Abruf klappt wieder",
          radio.now_playing() == "Band - Titel 4" and radio._fail == 0)
finally:
    R._fetch_info = _echt

# ---------------------------------------------------------------------------
print()
print("Test 5: im Quelltext")
# ---------------------------------------------------------------------------
q = open(R.__file__, encoding="utf-8").read()
_t = q[q.index("    def tick(self):"):q.index("    def _holen(self, sid):")]
_h = q[q.index("    def _holen(self, sid):"):q.index("# ─── Direkt-Test")]
check("tick() ruft das Netz nicht selbst", "_fetch_info(" not in _t
      and "threading.Thread(" in _t)
check("_holen() ruft es, im Faden", "_fetch_info(sid)" in _h
      and "self._holt = False" in _h)
_a = open(os.path.join(_REPO, "frontend", "fe", "audio.py"),
          encoding="utf-8").read()
check("MusicPlayer.tick() fragt das Radio weiter (es haengt nichts davon ab)",
      "self.radio.tick()" in _a)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f in fails:
        print("   - " + f)
    sys.exit(1)
print("ALLES GRUEN")
