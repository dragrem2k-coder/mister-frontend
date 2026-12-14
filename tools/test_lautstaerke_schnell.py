#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lautstaerke durchklicken ohne Haenger (Build 420).

NUTZER: "wenn ich unter System auf Anzeige & Sound gehe und dort die
Lautstaerke von 0 % bis 100 % durchklicke, haengt das Frontend immer
kurz".

URSACHE: jeder Druck loeschte alle Menue-Klaenge und rechnete sie Wert
fuer Wert in Python neu - im Hintergrundfaden, aber mit der GIL: das
Frontend kam Sekunden lang kaum dran.

GEPRUEFT WIRD:
  1. Dieselben Klaenge wie vorher (Sinus-Klaenge, Erfolgs-Klang aus der
     Quelle, Ladeklaenge) - je Abtastwert hoechstens 1 (Ladeklaenge: 2)
     daneben, unhoerbar.
  2. Nichts wird vorher geloescht; fremde Dateien bleiben; kein .tmp.
  3. Ab dem zweiten Druck nur noch skalieren: viel schneller, ohne neu
     zu rechnen (die Grundklaenge sind gemerkt).
  4. _skalieren(): audioop und die Ersatzschleife liefern dasselbe, auch
     beim Begrenzen; die Ersatzschleife und das Rechnen der Grundklaenge
     geben die GIL regelmaessig ab (time.sleep(0)).

Ausfuehren:
    python3 tools/test_lautstaerke_schnell.py
"""
import array
import os
import shutil
import sys
import tempfile
import time
import wave

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))

import fe.audio as AU                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="lautstaerke_")
AU.SFX_DIR = os.path.join(TMP, "sfx")
os.makedirs(AU.SFX_DIR)
AU.LADE_QUELLE = os.path.join(_REPO, "frontend", "sfx_source")
AU.ACHIEVEMENT_SFX_SOURCE = os.path.join(AU.LADE_QUELLE, "achievement.wav")
AU._SFX_BASIS.clear()


def werte(pfad):
    with wave.open(pfad, "rb") as wf:
        a = array.array("h")
        a.frombytes(wf.readframes(wf.getnframes()))
    if sys.byteorder != "little":
        a.byteswap()
    return a


def abstand(a, b):
    if len(a) != len(b):
        return 10 ** 9
    return max((abs(x - y) for x, y in zip(a, b)), default=0)


# ---------------------------------------------------------------------
print("Test 1: dieselben Klaenge")
# ---------------------------------------------------------------------
open(os.path.join(AU.SFX_DIR, "eigener.wav"), "wb").write(b"meins")
AU.VOLUME = 40
geloescht = []
_rm = AU.os.remove
AU.os.remove = lambda p: (geloescht.append(p), _rm(p))
try:
    t0 = time.perf_counter()
    AU._regenerate_sfx()
    erstes = time.perf_counter() - t0
finally:
    AU.os.remove = _rm
f0, f1, dur = AU.SFX_DEFS["move"]
alt = array.array("h")
alt.frombytes(bytes(AU._synth_tone_samples(f0, f1, dur, 0.35 * 0.4, 22050)))
check("Sinus-Klang (move) wie bisher, hoechstens 1 daneben",
      abstand(werte(os.path.join(AU.SFX_DIR, "move.wav")), alt) <= 1)
roh = AU._wav_lesen(AU.ACHIEVEMENT_SFX_SOURCE)
if roh is not None:
    q = array.array("h")
    q.frombytes(roh[0])
    soll = array.array("h", [max(-32768, min(32767, int(v * 0.4)))
                             for v in q])
    check("Erfolgs-Klang aus der Quelle, auf 40 %",
          abstand(werte(os.path.join(AU.SFX_DIR, "achievement.wav")), soll)
          <= 1)
lade = AU._wav_lesen(os.path.join(AU.LADE_QUELLE, "lade_c64.wav"), True)
if lade is not None:
    q = array.array("h")
    q.frombytes(lade[0])
    soll = array.array("h", [int(v * AU.LADE_PEGEL * 0.4) for v in q])
    check("Ladeklang auf Pegel und 40 % (zweimal gerundet: hoechstens 2)",
          abstand(werte(os.path.join(AU.SFX_DIR, "lade_c64.wav")), soll)
          <= 2)
namen = sorted(f for f in os.listdir(AU.SFX_DIR))
check("alle Klaenge da (Menue, Glocken, Ladeklaenge)",
      {n + ".wav" for n in AU.SFX_DEFS} <= set(namen)
      and {n + ".wav" for n in AU.SFX_CHIME_DEFS} <= set(namen)
      and "lade_c64.wav" in namen, namen)

# ---------------------------------------------------------------------
print()
print("Test 2: nichts geloescht, nichts halb")
# ---------------------------------------------------------------------
check("vorher wird nichts geloescht", geloescht == [], geloescht)
check("fremde Datei bleibt", open(os.path.join(
    AU.SFX_DIR, "eigener.wav"), "rb").read() == b"meins")
check("kein .tmp-Rest", not any(n.endswith(".tmp") for n in namen))

# ---------------------------------------------------------------------
print()
print("Test 3: ab dem zweiten Druck nur skalieren")
# ---------------------------------------------------------------------
gerechnet = []
_synth = AU._synth_tone_samples
AU._synth_tone_samples = lambda *a: gerechnet.append(a) or _synth(*a)
zeiten = []
try:
    for v in (60, 80, 100, 0, 20):
        AU.VOLUME = v
        t0 = time.perf_counter()
        AU._regenerate_sfx()
        zeiten.append(time.perf_counter() - t0)
finally:
    AU._synth_tone_samples = _synth
check("kein Klang neu gerechnet", gerechnet == [], len(gerechnet))
check("deutlich schneller als beim ersten Mal",
      max(zeiten) < erstes / 2.0, (erstes, zeiten))
AU.VOLUME = 0
AU._regenerate_sfx()
check("bei 0 % stumm", max(abs(x) for x in werte(
    os.path.join(AU.SFX_DIR, "confirm.wav"))) == 0)
AU.VOLUME = 100
AU._regenerate_sfx()
check("bei 100 % wieder voll (Grundklang unveraendert)",
      abstand(werte(os.path.join(AU.SFX_DIR, "move.wav")),
              array.array("h", AU._SFX_BASIS["move"][0]
                          if sys.byteorder == "little" else b"")) == 0)

# ---------------------------------------------------------------------
print()
print("Test 4: Skalieren und Atempausen")
# ---------------------------------------------------------------------
probe = array.array("h", [0, 1, -1, 1000, -1000, 32767, -32768, 20000,
                          -20000, 12345] * 300)
if sys.byteorder != "little":
    probe.byteswap()
roh = probe.tobytes()
_au = AU._AUDIOOP
pausen = []
_sl = AU.time.sleep
try:
    ergebnisse = {}
    for faktor in (0.0, 0.4, 1.0, 2.0):
        mit = AU._skalieren(roh, faktor)
        AU._AUDIOOP = None
        AU.time.sleep = lambda s: pausen.append(s)
        ohne = AU._skalieren(roh, faktor)
        AU._AUDIOOP = _au
        AU.time.sleep = _sl
        ergebnisse[faktor] = (mit == ohne)
    check("audioop und Ersatzschleife gleich (auch beim Begrenzen)",
          all(ergebnisse.values()), ergebnisse)
    check("die Ersatzschleife gibt die GIL ab", len(pausen) >= 3,
          len(pausen))
    pausen[:] = []
    AU.time.sleep = lambda s: pausen.append(s)
    AU._synth_tone_samples(400, 800, 200, 0.35, 22050)
    AU.time.sleep = _sl
    check("das Rechnen eines Klangs auch",
          len(pausen) >= 22050 * 0.2 // AU.SFX_HAPPEN, len(pausen))
finally:
    AU._AUDIOOP = _au
    AU.time.sleep = _sl
check("audioop ist auf diesem Python da (sonst nur die Schleife)",
      AU._AUDIOOP is not None or sys.version_info >= (3, 13))
q = open(AU.__file__, encoding="utf-8").read()
rg = q.split("def _regenerate_sfx():")[1].split("\ndef ")[0]
check("_regenerate_sfx loescht nichts mehr", "os.remove" not in rg
      and "glob" not in rg)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
