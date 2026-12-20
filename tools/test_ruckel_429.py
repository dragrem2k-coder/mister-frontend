#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Ruckel-Protokoll (Build 429).

NUTZER: "einige Sachen, die im Hintergrund laufen oder nachgerechnet
werden, fallen immer wieder ab und zu durch ein wenig Lag oder Stocken
auf" - erst messen, wer in diesem Moment rechnet.

GEPRUEFT WIRD:
  1. /proc lesen: Faden-CPU (auch mit Leerzeichen und Klammern im Namen),
     System-CPU mit Kernen und Warten auf die Karte.
  2. Das Protokoll mit einem nachgebauten /proc: aus ohne Schalterdatei
     (dann kein Abzug), Start/Ende, die Zeile mit Dragend je Faden,
     System, andere Programme, Zeitraum.
  3. Echt: ein Faden "titelzahl" rechnet 0,4 s - die Zeile nennt ihn mit
     mindestens 200 ms; der Leerlauf nach schluss() zaehlt nicht mit.
  4. Eingehaengt in die Hauptschleife: schluss() vor dem Warten auf die
     naechste Taste, merken() bei Beginn der Verarbeitung, die Zeile
     direkt nach der RUCKLER-Zeile.

Ausfuehren:
    python3 tools/test_ruckel_429.py
"""
import os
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


TMP = tempfile.mkdtemp(prefix="ruckel_")
PROC = os.path.join(TMP, "proc")


def stat_zeile(name, utime, stime):
    felder = ["S", "1"] + ["0"] * 9 + [str(utime), str(stime)] + ["0"] * 10
    return "123 (%s) %s\n" % (name, " ".join(felder))


def faden(tid, name, u, s):
    d = os.path.join(PROC, "self", "task", str(tid))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "stat"), "w").write(stat_zeile(name, u, s))


def system(belegt_user, leer, warten):
    open(os.path.join(PROC, "stat"), "w").write(
        "cpu  %d 0 0 %d %d 0 0 0 0 0\ncpu0 1 0 0 1 0 0 0 0\n"
        "cpu1 1 0 0 1 0 0 0 0\nintr 0\n" % (belegt_user, leer, warten))


# ---------------------------------------------------------------------
print("Test 1: /proc lesen")
# ---------------------------------------------------------------------
faden(101, "python3", 10, 5)
faden(102, "a (b) c", 20, 7)
system(100, 1000, 10)
check("Faden-CPU, auch mit Klammern im Namen",
      R.faden_cpu(PROC) == {101: 15, 102: 27}, R.faden_cpu(PROC))
check("System-CPU: belegt, Warten, gesamt; zwei Kerne",
      R.system_cpu(PROC) == ((100, 10, 1110), 2))
check("ohne /proc: leer, ohne Absturz",
      R.faden_cpu(os.path.join(TMP, "nix")) == {}
      and R.system_cpu(os.path.join(TMP, "nix")) == (None, 0))
check("echtes /proc: der eigene Haupt-Faden ist dabei",
      threading.main_thread().native_id in R.faden_cpu())

# ---------------------------------------------------------------------
print()
print("Test 2: das Protokoll mit nachgebautem /proc")
# ---------------------------------------------------------------------
UHR = [100.0]
SCHALTER = os.path.join(TMP, "ruckel_protokoll")
p = R.Protokoll(an_datei=SCHALTER, proc=PROC, uhr=lambda: UHR[0])
p.merken()
p.schluss()
check("ohne Schalterdatei: aus, keine Zeile",
      not p.an() and p.zeile(0.2) is None)
open(SCHALTER, "w").close()
UHR[0] += R.PRUEF_ABSTAND
check("Schalterdatei da: an (geprueft hoechstens alle 5 s)", p.an())
haupt = threading.main_thread().native_id
faden(haupt, "python3", 100, 0)
faden(101, "python3", 10, 5)
system(100, 1000, 10)
p.merken()
check("ohne schluss(): noch keine Zeile", p.zeile(0.2) is None)
UHR[0] += 0.2
faden(haupt, "python3", 106, 0)      # 60 ms
faden(101, "python3", 22, 5)         # 120 ms, ein beendeter Faden
faden(103, "python3", 3, 0)          # 30 ms, neu
system(100 + 25, 1000 + 15, 10 + 3)  # 25 Ticks belegt, 3 gewartet
p.schluss()
z = p.zeile(0.183)
check("die Zeile", z is not None and z.startswith("RUCKEL: 183 ms")
      and "Dragend 210 ms" in z and "beendet 150" in z
      and "Haupt 60" in z and "gemessen 200 ms" in z, z)
check("System: zwei Kerne, Warten auf die Karte",
      "System 2 Kerne: 116 %" in z and "Warten auf Karte/USB 14 %" in z, z)
check("andere Programme (belegt minus Dragend, nie negativ)",
      "andere Programme ~40 ms" in z, z)
# Dragend rechnete mehr, als das System als belegt meldet (Zaehler
# laufen nicht gleichzeitig): "andere" nie negativ
p.merken()
faden(haupt, "python3", 120, 0)
system(100 + 25, 1000 + 15, 10 + 3)
p.schluss()
z2 = p.zeile(0.1)
check("andere Programme nie negativ", "andere Programme ~0 ms" in (z2 or ""),
      z2)
UHR[0] += R.PRUEF_ABSTAND
os.remove(SCHALTER)
check("Schalterdatei weg: wieder aus, Abzug vergessen",
      not p.an() and p.zeile(0.2) is None)

# ---------------------------------------------------------------------
print()
print("Test 3: echt - wer rechnet, steht in der Zeile")
# ---------------------------------------------------------------------
open(SCHALTER, "w").close()
q = R.Protokoll(an_datei=SCHALTER)
stopp = threading.Event()


def rechnen():
    x = 0
    ende = time.monotonic() + 0.4
    while time.monotonic() < ende:
        x += 1
    stopp.wait(2.0)


th = threading.Thread(target=rechnen, name="titelzahl", daemon=True)
q.merken()
th.start()
time.sleep(0.5)
q.schluss()
time.sleep(0.3)                      # Leerlauf: darf nicht mitzaehlen
z = q.zeile(0.5)
stopp.set()
th.join(3)
import re                                                # noqa: E402
m = re.search(r"titelzahl (\d+)", z or "")
check("der rechnende Faden mit seinem Namen und >= 200 ms",
      m is not None and int(m.group(1)) >= 200, z)
g = re.search(r"gemessen (\d+) ms", z or "")
check("gemessen bis schluss(), nicht bis zur Zeile",
      g is not None and 450 <= int(g.group(1)) < 700, z)
check("Faeden ohne Namen: die Funktion", R.faden_namen().get(
    threading.main_thread().native_id) == "Haupt")

# ---------------------------------------------------------------------
print()
print("Test 4: in der Hauptschleife")
# ---------------------------------------------------------------------
q = open(os.path.join(REPO, "frontend", "frontend.py"), encoding="utf-8").read()
i = q.index("    def run(self):")
lauf = q[i:i + 60000]
a = lauf.index("_ruckel.schluss()")
b = lauf.index("act = self.next_action()")
c = lauf.index('LOG("RUCKLER: %.0f ms busy')
d = lauf.index("_rz = _ruckel.zeile(_busy)")
e = lauf.index("_ruckel.merken()")
f = lauf.index("_rt_prev = time.monotonic()")
check("schluss() vor dem Warten auf die naechste Taste", a < b)
check("die Zeile direkt nach der RUCKLER-Zeile - und wird geschrieben",
      c < d < c + 2500 and "if _rz:\n                                LOG(_rz)"
      in lauf[d:d + 200])
check("merken() bei Beginn der Verarbeitung", f < e < f + 200)
check("das Protokoll wird angelegt",
      "self.ruckel = RUCKEL.Protokoll()" in q
      and "import fe.ruckel as RUCKEL" in q)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
