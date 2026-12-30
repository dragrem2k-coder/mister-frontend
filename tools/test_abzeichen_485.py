#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 485: Das Abzeichen "Hybrid & Ports" kommt auch beim Update an.

Alle Installer lassen vorhandene Abzeichen liegen. Beim Update laeuft
ausserdem noch der alte Installer von der Karte. Geprueft wird deshalb der
ganze Weg: echter Installer-Block, danach der Start von Dragend.

  1  das Paket: beide Dateien gleich, das alte Original richtig benannt
  2  der Tausch: nur das alte Original, sonst nichts
  3  Karte nach dem Installer, mit altem und mit eigenem Bild
  4  Dragend ruft es vor dem ersten Bild
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
import fe.hybride as HY                                     # noqa: E402

SYSART = os.path.join(REPO, "frontend", "sysart")
fails = []
TMP = tempfile.mkdtemp(prefix="abz485_")


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if not cond else ""))
    if not cond:
        fails.append(label)


def lies(*teile):
    with open(os.path.join(*teile), "rb") as f:
        return f.read()


ALT = b"ART1" + b"altes Schild" * 9
EIGEN = b"ART1" + b"eigenes Bild" * 9       # so lang wie das alte
NEU = lies(SYSART, HY.ABZEICHEN)
nummer = [0]


def karte(alt=ALT, neu=NEU):
    nummer[0] += 1
    d = os.path.join(TMP, "k%d" % nummer[0], "sysart")
    os.makedirs(d)
    for name, daten in ((HY.ABZEICHEN, alt), (HY.ABZEICHEN_NEU, neu)):
        if daten is not None:
            with open(os.path.join(d, name), "wb") as f:
                f.write(daten)
            os.utime(os.path.join(d, name), (1790000000, 1790000000))
    return d


print("Test 1: das Paket")
check("beide Dateien sind dasselbe Bild",
      NEU == lies(SYSART, HY.ABZEICHEN_NEU) and NEU[:4] == b"ART1")
check("das neue gilt nicht als das alte",
      (len(NEU), hashlib.sha1(NEU).hexdigest()) != HY.ABZEICHEN_ALT
      and len(NEU) != HY.ABZEICHEN_ALT[0])
try:
    r = subprocess.run(["git", "show", "0647f4f:frontend/sysart/"
                        + HY.ABZEICHEN], cwd=REPO, stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL)
    vorher = r.stdout if r.returncode == 0 else None
except OSError:
    vorher = None
if vorher is None:
    print("       (ohne Verlauf von git - uebersprungen)")
else:
    check("Groesse und Pruefsumme sind die aus Build 482",
          (len(vorher), hashlib.sha1(vorher).hexdigest()) == HY.ABZEICHEN_ALT)
    d = karte(vorher)
    check("das echte alte Bild wird getauscht",
          HY.abzeichen_erneuern(d) and lies(d, HY.ABZEICHEN) == NEU)

print("Test 2: der Tausch")
HY.ABZEICHEN_ALT = (len(ALT), hashlib.sha1(ALT).hexdigest())
d = karte()
os.utime(os.path.join(d, HY.ABZEICHEN_NEU), (1800000000, 1800000000))
check("das alte Original: getauscht", HY.abzeichen_erneuern(d) is True
      and lies(d, HY.ABZEICHEN) == NEU)
check("mit der Zeit der neuen Datei, nicht mit der Uhr",
      os.stat(os.path.join(d, HY.ABZEICHEN)).st_mtime == 1800000000)
check("beim naechsten Start passiert nichts mehr",
      HY.abzeichen_erneuern(d) is False)
check("nichts bleibt liegen",
      sorted(os.listdir(d)) == [HY.ABZEICHEN, HY.ABZEICHEN_NEU],
      os.listdir(d))
for was, daten in (("gleich gross", EIGEN), ("groesser", EIGEN + b"x")):
    d = karte(daten)
    check("eigenes Bild, %s: bleibt" % was,
          HY.abzeichen_erneuern(d) is False
          and lies(d, HY.ABZEICHEN) == daten)
gelesen = []
HY.open = lambda *a: gelesen.append(a) or open(*a)
HY.abzeichen_erneuern(d)
del HY.open
check("andere Groesse: das Bild wird gar nicht erst gelesen", gelesen == [])
for was, neu in (("fehlt", None), ("ist leer", b""), ("ist kaputt", b"xx")):
    d = karte(neu=neu)
    check("die neue Datei %s: das alte bleibt" % was,
          HY.abzeichen_erneuern(d) is False
          and lies(d, HY.ABZEICHEN) == ALT)
check("gar kein Abzeichen, kein Ordner: kein Fehler",
      HY.abzeichen_erneuern(karte(alt=None)) is False
      and HY.abzeichen_erneuern(os.path.join(TMP, "nix")) is False)
d = karte()
echt = os.replace


def kaputt(*_a):
    raise OSError("Karte voll")


os.replace = kaputt
try:
    ging = HY.abzeichen_erneuern(d)
finally:
    os.replace = echt
check("Schreiben scheitert: das alte bleibt, kein Rest",
      ging is False and lies(d, HY.ABZEICHEN) == ALT
      and len(os.listdir(d)) == 2, os.listdir(d))

print("Test 3: der ganze Weg")


def block(name, anfang):
    with open(os.path.join(REPO, "Scripts", name), encoding="utf-8") as f:
        z = f.read().split("\n")
    a = next(i for i, x in enumerate(z) if x.startswith(anfang))
    return "\n".join(z[a:z.index("fi", a) + 1])


def q(pfad):
    return "'" + pfad.replace("\\", "/") + "'"


for name, var in (("Frontend_Install.sh", "SRC_DIR"),
                  ("Frontend_Install_Remote.sh", "SRC_DIR"),
                  ("Frontend_Install_Offline.sh", "SRC")):
    teil = block(name, 'if [ -d "$%s/frontend/sysart" ]; then' % var)
    for was, alt, soll in (("altes Schild", ALT, NEU),
                           ("eigenes Bild", EIGEN, EIGEN)):
        d = karte(alt, neu=None)
        open(os.path.join(d, ".abzeichen_v1"), "w").close()
        r = subprocess.run(
            ["bash", "-c", "%s=%s\nFRONTEND_DIR=%s\nsay() { :; }\n"
             "step() { :; }\nFORCE_OVERWRITE_SYSART=ZUFALLSZOCK.art\n%s"
             % (var, q(REPO), q(os.path.dirname(d)), teil)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        vorher = lies(d, HY.ABZEICHEN)
        HY.abzeichen_erneuern(d)
        check("%s, %s" % (name, was), r.returncode == 0 and vorher == alt
              and lies(d, HY.ABZEICHEN) == soll,
              (r.returncode, r.stdout[-200:], os.listdir(d)[:5]))

print("Test 4: Dragend")
with open(os.path.join(REPO, "frontend", "frontend.py"),
          encoding="utf-8") as f:
    s = f.read()
ruf = s.find("if HYBRIDE.abzeichen_erneuern(SYSART_BASE):\n            LOG(")
stellen = (s.find("\nclass Frontend:"), ruf, s.find("self._im_start = True"))
check("beim Start, vor dem Einlesen und dem ersten Bild",
      s.count("abzeichen_erneuern(") == 1 and 0 < stellen[0] < stellen[1]
      < stellen[2], stellen)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
