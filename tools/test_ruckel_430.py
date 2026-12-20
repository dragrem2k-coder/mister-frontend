#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ruckel-Protokoll: wo genau (Build 430).

NUTZER-DATEN (Build 429, 1080p, 41.410 Spiele): fast immer rechnet der
Hauptfaden selbst (Raster ~250 ms je Schritt), und beim Start lag eine
Taste bis 1,8 s beim Kernel ohne RUCKLER-Zeile. Deshalb der Probenehmer:
wo steht der Hauptfaden waehrend der Arbeit, und wer blockiert die GIL?

GEPRUEFT WIRD:
  1. stelle(): die innersten drei Aufrufe als "f@datei:zeile < ...".
  2. Mit Schalter laeuft der Probenehmer, ohne nicht; aus = er endet.
  3. Die RUCKEL-Zeile nennt "Haupt bei:" die heisse Funktion; der
     Probenehmer steht nicht in der Faden-Liste.
  4. Ein langer C-Aufruf, der die GIL haelt, gibt eine GIL-STAU-Zeile mit
     dem Faden und seiner Stelle; wartende Faeden stehen nicht darin.
  5. Das Frontend reicht LOG herein.

Ausfuehren:
    python3 tools/test_ruckel_430.py
"""
import os
import re
import shutil
import sys
import tempfile
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
import fe.ruckel as R                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="ruckel430_")
SCHALTER = os.path.join(TMP, "ruckel_protokoll")

# ---------------------------------------------------------------------
print("Test 1: stelle()")
# ---------------------------------------------------------------------


def innen():
    return R.stelle(sys._getframe())


def mitte():
    return innen()


def aussen():
    return mitte()


s = aussen()
check("drei Aufrufe von innen nach aussen", re.fullmatch(
    r"innen@test_ruckel_430\.py:\d+ < mitte@test_ruckel_430\.py:\d+ < "
    r"aussen@test_ruckel_430\.py:\d+", s) is not None, s)

# ---------------------------------------------------------------------
print()
print("Test 2: der Probenehmer nur mit Schalter")
# ---------------------------------------------------------------------
LOGS = []
UHR = [0.0]
p = R.Protokoll(an_datei=SCHALTER, uhr=lambda: UHR[0])
p.log = LOGS.append
p.an()
check("ohne Schalter: kein Probenehmer", p._probenehmer is None and not any(
    th.name == R.PROBEN_NAME for th in threading.enumerate()))
open(SCHALTER, "w").close()
UHR[0] += R.PRUEF_ABSTAND
p.an()
pn = p._probenehmer
check("mit Schalter: er laeuft", pn is not None and pn.is_alive())

# ---------------------------------------------------------------------
print()
print("Test 3: wo der Hauptfaden steht")
# ---------------------------------------------------------------------


def heisse_funktion():
    x = 0
    ende = time.perf_counter() + 0.35
    while time.perf_counter() < ende:
        x += 1
    return x


p.uhr = time.monotonic
p.merken()
heisse_funktion()
p.schluss()
z = p.zeile(0.35)
check("Haupt bei: die heisse Funktion", z is not None and re.search(
    r"Haupt bei: heisse_funktion@test_ruckel_430\.py:\d+ < "
    r"<module>@test_ruckel_430\.py:\d+ \((\d+) x 10 ms\)", z) is not None, z)
n = int(re.search(r"heisse_funktion\S* < \S+ \((\d+) x", z).group(1)) \
    if z and "heisse_funktion" in z else 0
check("genug Proben (>= 10 bei 350 ms)", n >= 10, n)
check("der Probenehmer steht nicht in der Faden-Liste",
      R.PROBEN_NAME not in z.split("Faeden:")[1], z)
p.merken()
time.sleep(0.05)
p.schluss()
time.sleep(0.2)
check("Proben nur im Arbeitsfenster (danach nichts mehr)",
      sum(p._proben.values()) <= 7, p._proben)

# ---------------------------------------------------------------------
print()
print("Test 4: GIL-STAU")
# ---------------------------------------------------------------------
LOGS[:] = []
stopp = threading.Event()


def schwer():
    sum(range(60000000))           # ein C-Aufruf, haelt die GIL
    stopp.wait(2.0)


def schlaefer():
    stopp.wait(3.0)


th = threading.Thread(target=schwer, name="vorarbeit", daemon=True)
th2 = threading.Thread(target=schlaefer, name="ruhig", daemon=True)
th2.start()
t0 = time.perf_counter()
th.start()
th.join(10)
dauer = time.perf_counter() - t0
time.sleep(0.1)
stopp.set()
staus = [z for z in LOGS if z.startswith("GIL-STAU")]
if dauer < 0.25:
    print("  --   Rechner zu schnell fuer einen messbaren Stau (%.2f s)"
          % dauer)
else:
    check("GIL-STAU-Zeile mit dem Faden und seiner Stelle", any(
        "vorarbeit bei schwer@test_ruckel_430.py" in z for z in staus),
        (dauer, staus))
    check("wartende Faeden stehen nicht darin",
          not any("ruhig bei" in z for z in staus), staus)
    m = re.search(r"GIL-STAU: (\d+) ms", staus[0]) if staus else None
    check("die Zeit stimmt ungefaehr", m is not None
          and int(m.group(1)) >= 150, staus[:1])

# ---------------------------------------------------------------------
print()
print("Test 5: aus, und im Frontend")
# ---------------------------------------------------------------------
os.remove(SCHALTER)
p._geprueft = -1e9                 # beim naechsten an() neu nachsehen
p.an()
pn.join(2)
check("Schalter weg: der Probenehmer endet", not pn.is_alive()
      and p._probenehmer is None)
q = open(os.path.join(REPO, "frontend", "frontend.py"),
         encoding="utf-8").read()
check("das Frontend reicht LOG herein", "self.ruckel.log = LOG" in q)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
