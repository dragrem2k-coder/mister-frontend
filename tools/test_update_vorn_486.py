#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Update bleibt zu sehen und wartet nicht ohne Ende (Build 486).

NUTZER: "habe dann auch jetzt geklickt und auf einmal war ich im unseren osd
und nix mehr passierte". Das Menue des Dragend-OSD lag ueber dem Installer,
und der wartete dahinter auf eine Taste.

  1. skript_vorn(): was das Hauptprogramm antwortet und was dann geschieht.
  2. Nur fuer unsere Installer, nur unter dem Dragend-OSD, mit Schalter.
  3. Im Puls von run_script(): laufend nachgesehen, ein Fehler schaltet nur
     das Nachsehen ab, die Tafel am Ende kommt trotzdem.
  4. Der Installer: am Ende geht es ohne Taste weiter, mit Taste sofort. Nach
     einem Fehler wartet er wie bisher.
  5. Ueber die echte Leitung (tafel.Draht), wo es sie gibt (Linux). Das
     Hauptprogramm ist nachgebildet, geantwortet wird wie in befehle().

Ausfuehren:
    python3 tools/test_update_vorn_486.py
"""
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time as ZEIT
import types

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.osd_paket as OSDP                              # noqa: E402

fm = H.fm
WURZEL = os.path.dirname(_HIER)
OSD = os.path.join(WURZEL, "dragend_osd")
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lies(*teile):
    with open(os.path.join(WURZEL, *teile), encoding="utf-8") as f:
        return f.read()


class Haupt:
    """Das Hauptprogramm, wie befehle() in dragend_osd.patch antwortet"""

    def __init__(self, stand):
        self.stand, self.wurde = stand, []

    def frage(self, wort, frist=1.0):
        self.wurde.append(wort)
        if self.stand is None or self.stand == "":
            return self.stand
        if wort == "stand":
            return self.stand
        if wort == "zu" and self.stand == "ueber":
            self.stand = "bild"
        if wort == "bild" and self.stand in ("menue", "ueber"):
            self.stand = "bild"
        return "ja"


print("Test 1: was geantwortet wird und was dann geschieht")
for stand, soll, nachher in (
        ("bild", ["stand"], "bild"),
        ("ueber", ["stand", "zu"], "bild"),
        ("menue", ["stand", "bild"], "bild"),
        ("skript", ["stand"], "skript"),
        ("kern", ["stand"], "kern"),
        ("", ["stand"], ""),
        (None, ["stand"], None)):
    d = Haupt(stand)
    was = OSDP.skript_vorn(d)
    check("Stand %r" % stand, d.wurde == soll and d.stand == nachher
          and bool(was) == (len(soll) > 1), (d.wurde, was))

print("Test 2: nur fuer unsere Installer, nur unter dem Dragend-OSD")
TMP = tempfile.mkdtemp(prefix="vorn486_")
fm.Frontend.SKRIPT_FERTIG = os.path.join(TMP, "fertig")
fm.Frontend.SKRIPT_TAFEL_TAKT = 0.0
OSDP.lebenszeichen.__defaults__ = (os.path.join(TMP, "sperre"),)  # Build 495
fm.Frontend.SKRIPT_VORN_AUS = os.path.join(TMP, "aus")
H.set_screen(1920, 1080)
FE = H.make_frontend(page=0)
FE.draw()
haupt = Haupt("ueber")
sys.modules.pop("tafel", None)
INST = "/media/fat/Scripts/Frontend_Install.sh"
zeilen, echt_log = [], fm.LOG
fm.LOG = zeilen.append
check("ohne das Dragend-OSD nichts, auch keine Zeile im Protokoll",
      FE._skript_vorn_halten(INST) is None and not zeilen, zeilen)
fm.LOG = echt_log
sys.modules["tafel"] = types.SimpleNamespace(Draht=lambda: haupt)
for name, soll in (("Frontend_Install.sh", True),
                   ("Frontend_Install_Remote.sh", True),
                   ("Frontend_Update.sh", True),
                   ("Frontend_Rueckfall.sh", True),
                   ("Frontend_OSD_Beta.sh", True),
                   ("update_all.sh", False),
                   ("Frontend_Boxart_Download.sh", False),
                   ("Dragend_OSD_Test.sh", False)):
    da = FE._skript_vorn_halten("/media/fat/Scripts/" + name)
    check("%s: %s" % (name, "bleibt vorn" if soll else "wie bisher"),
          (da is not None) == soll)
for name in OSDP.BLEIBT_VORN:
    check("%s gibt es" % name,
          os.path.isfile(os.path.join(WURZEL, "Scripts", name)))
open(FE.SKRIPT_VORN_AUS, "w").close()
check("mit dem Schalter nichts", FE._skript_vorn_halten(INST) is None)
os.remove(FE.SKRIPT_VORN_AUS)


def kaputt():
    raise OSError("weg")


sys.modules["tafel"] = types.SimpleNamespace(Draht=kaputt)
check("keine Leitung: kein Absturz", FE._skript_vorn_halten(INST) is None)
sys.modules["tafel"] = types.SimpleNamespace(Draht=lambda: haupt)

print("Test 3: im Puls von run_script()")


def puls_von(pfad):
    raus = {}
    FE._rueckkehr_wache_stoppen = lambda: None
    FE._auf_konsole = lambda w, r, name="", **k: raus.update(k)
    FE.run_script(pfad)
    del FE._auf_konsole
    return raus["wache"]


haupt.stand, haupt.wurde = "bild", []
puls = puls_von(INST)
puls(None)
check("nichts darueber: nur nachgesehen", haupt.wurde == ["stand"])
for darueber in ("ueber", "menue", "ueber"):
    haupt.stand = darueber
    ZEIT.sleep(0.02)
    check("%r: kein Abbruch des Skripts" % darueber, puls(None) is False)
    check("%r: wieder vorn" % darueber, haupt.stand == "bild")
haupt.stand, haupt.wurde = "ueber", []
fremd = puls_von("/media/fat/Scripts/update_all.sh")
fremd(None)
check("update_all: das Menue bleibt", haupt.wurde == []
      and haupt.stand == "ueber")
gemalt, zaehler = [], []
FE._skript_tafel = gemalt.append


def boese(_proc):
    zaehler.append(1)
    raise RuntimeError("Probe")


puls = FE._skript_wache_puls(boese)
for _ in range(3):
    puls(None)
    ZEIT.sleep(0.02)
check("ein Fehler schaltet nur das Nachsehen ab", zaehler == [1])
with open(FE.SKRIPT_FERTIG, "w") as f:
    f.write("0\n")
puls(None)
check("die Tafel am Ende kommt trotzdem", gemalt == ["0"], gemalt)
haupt.stand = "ueber"
puls = FE._skript_wache_puls(FE._skript_vorn_halten(INST))
puls(None)
check("auch wenn das Skript schon fertig ist, kommt es nach vorn",
      haupt.stand == "bild" and gemalt == ["0", "0"])
del FE._skript_tafel

print("Test 4: der Installer wartet am Ende nicht ohne Ende")
sh = lies("Scripts", "Frontend_Install.sh")
teil = re.search(r"^pause_before_exit\(\) \{.*?^\}", sh, re.M | re.S).group(0)
rufe = [z.strip() for z in sh.replace(teil, "").split("\n")
        if z.strip().startswith("pause_before_exit")]
mit = [z for z in rufe if re.search(r'" \d+$', z)]
check("genau einer geht von selbst weiter", len(mit) == 1, rufe)
check("und zwar der vor dem Neustart, nach 20 s",
      mit and mit[0].endswith(" 20") and re.search(
          re.escape(mit[0]) + r'\s+exec bash "\$UPDATE_SCRIPT"', sh))
check("nach einem Fehler wird gewartet", len(rufe) == 6
      and all(z == "pause_before_exit" for z in rufe if z not in mit), rufe)


def lauf(ruf, taste_nach=None, hoechstens=6.0):
    """-> Sekunden bis zum Ende, oder None"""
    p = subprocess.Popen(["bash", "-c", teil + "\n" + ruf + "\necho FERTIG"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    t0 = ZEIT.perf_counter()
    if taste_nach is not None:
        ZEIT.sleep(taste_nach)
        p.stdin.write(b"x")
        p.stdin.flush()
    while p.poll() is None and ZEIT.perf_counter() - t0 < hoechstens:
        ZEIT.sleep(0.05)
    dauer = ZEIT.perf_counter() - t0
    if p.poll() is None:
        p.stdin.write(b"x")
        p.stdin.flush()
        p.communicate()
        return None
    check("danach geht es weiter", b"FERTIG" in p.communicate()[0])
    return dauer


d = lauf('pause_before_exit "Probe ..." 2', hoechstens=20)
check("ohne Taste geht es nach der Frist weiter", d and d >= 1.8, d)
d = lauf('pause_before_exit "Probe ..." 60', 0.2, hoechstens=20)
check("mit Taste sofort", d and d < 15, d)
check("ohne Frist wird gewartet", lauf("pause_before_exit",
                                       hoechstens=4) is None)

print("Test 5: die echte Leitung")
patch = lies("dragend_osd", "quelltext", "dragend_osd.patch")
for wort in ('!strcmp(wort, "stand")', '!strcmp(wort, "zu")',
             '!strcmp(wort, "bild")', '? "ueber" : "menue"'):
    check("das Hauptprogramm kennt %s" % wort, wort in patch)
sys.modules.pop("tafel", None)
sys.path.append(OSD)
import tafel                                             # noqa: E402
if not hasattr(socket, "AF_UNIX") or sys.platform == "win32":
    print("  --   uebersprungen: diese Leitung gibt es nur unter Linux")
else:
    tor = os.path.join(TMP, "tor.sock")
    s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    s.bind(tor)
    haupt = Haupt("ueber")

    def antworten():
        while True:
            text, wer = s.recvfrom(200)
            nr, _, wort = text.decode("ascii").partition(" ")
            if wort == "ende":
                return
            s.sendto(("%s %s" % (nr, haupt.frage(wort))).encode(), wer)
    th = threading.Thread(target=antworten, daemon=True)
    th.start()
    tafel.Draht.__init__.__defaults__ = (tor,)
    puls = puls_von(INST)
    puls(None)
    check("'ueber': wieder vorn", haupt.wurde == ["stand", "zu"]
          and haupt.stand == "bild", haupt.wurde)
    haupt.stand = "menue"
    ZEIT.sleep(0.02)
    puls(None)
    check("'menue': wieder vorn", haupt.stand == "bild", haupt.wurde)
    tafel.Draht(tor).schicken("ende")
    th.join(3)
    s.close()
    os.remove(tor)
    ZEIT.sleep(0.02)
    t0 = ZEIT.perf_counter()
    check("niemand da: es geht weiter", puls(None) is False
          and ZEIT.perf_counter() - t0 < 1.0)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alles in Ordnung.")
