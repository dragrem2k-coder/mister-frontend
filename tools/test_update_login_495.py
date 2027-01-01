#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Beim Update unter dem Dragend-OSD steht nicht mehr der Login da (Build 495).

NUTZER: "beim updaten wenn ich im osd modus bin ... kommt der login prompt vom
mister". Am Geraet mitgeschnitten: Der Installer lief auf tty3, vorn lag tty1.

Die Kette: Der Installer loescht /tmp/frontend.lock, das Hauptprogramm haelt
Dragend fuer beendet und zeigt sein Menue, skript_vorn() (Build 486) holt das
Bild zurueck, und weil auch das Umschalten nach Dragend fragt, kommt tty1.

  1. Das Hauptprogramm verhaelt sich so, wie es hier nachgebaut ist.
  2. Der Nachbau zeigt den Fehler, und mit Build 495 kommt tty3.
  3. Konsole eines Programms finden, Konsole nach vorn holen.
  4. Der alte Installer ruft schon dieses neue Modul: aufrufer_retten().
  5. Die vier Skripte: aus Dragend gestartet bleibt die Sperrdatei, sonst wird
     beendet und aufgeraeumt wie bisher.

Ausfuehren:
    python3 tools/test_update_login_495.py
"""
import os
import re
import subprocess
import sys
import tempfile
import types

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.osd_paket as OSDP                              # noqa: E402

fm = H.fm
WURZEL = os.path.dirname(_HIER)
TMP = tempfile.mkdtemp(prefix="login495_")
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lies(*teile):
    with open(os.path.join(WURZEL, *teile), encoding="utf-8") as f:
        return f.read()


def schreib(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(text if isinstance(text, bytes) else text.encode())


SPERRE = os.path.join(TMP, "frontend.lock")
AKTIV = os.path.join(TMP, "active")
TTY0 = os.path.join(TMP, "tty0")
schreib(TTY0, "")

# Der Kernel: VT_ACTIVATE schaltet um, aber nur aus dem Textmodus
kernel = types.SimpleNamespace(grafik=False, rufe=[])


def ioctl(_fd, was, wert=0):
    kernel.rufe.append((was, wert))
    if was == 0x4B3A:
        kernel.grafik = wert != 0
    elif was == 0x5606 and not kernel.grafik:
        schreib(AKTIV, "tty%d\n" % wert)
    return 0


sys.modules["fcntl"] = types.SimpleNamespace(
    **dict({k: getattr(sys.modules["fcntl"], k)
            for k in dir(sys.modules.get("fcntl"))
            if not k.startswith("__")} if "fcntl" in sys.modules else {},
           ioctl=ioctl))
OSDP.konsole_holen.__defaults__ = (AKTIV, TTY0)
OSDP.lebenszeichen.__defaults__ = (SPERRE,)


def vorn():
    with open(AKTIV) as f:
        return f.read().strip()


class Haupt:
    """Das Hauptprogramm, soweit es die Sperrdatei und die Konsole angeht"""

    def __init__(self, bild=True):
        self.bild, self.ueber = bild, False

    def lebt(self):
        return os.path.exists(SPERRE) and open(SPERRE).read().isdigit()

    def fremd(self):
        return int(vorn()[3:]) >= 3 and self.lebt()

    def sekunde(self):                          # dosd_anfang(), 1. Minute
        if self.bild and not self.lebt():
            self.bild = False                   # KEY_F12 | UPSTROKE

    def frage(self, wort, frist=1.0):
        if wort == "stand":
            return ("bild" if self.bild else
                    "ueber" if self.ueber else "menue")
        if wort == "bild" and not self.bild:    # menu_dosd_bild()
            if not self.fremd():
                schreib(AKTIV, "tty1\n")
            self.bild = True
        if wort == "zu" and self.ueber:         # dosd_ueber_zu()
            self.ueber, self.bild = False, True
        return "ja"


print("Test 1: so steht es im Hauptprogramm")
patch = lies("dragend_osd", "quelltext", "dragend_osd.patch")
code = re.sub(r"^\+", "", patch, flags=re.M)


def rumpf(kopf):
    return re.search(re.escape(kopf) + r"\n\{.*?^\}", code, re.M | re.S).group(0)


check("dragend_lebt() liest die Sperrdatei",
      "fopen(SPERRE" in rumpf("static int dragend_lebt()"))
check("und die ist /tmp/frontend.lock", re.search(
    r'#define SPERRE\s+"/tmp/frontend.lock"', code) is not None
    and OSDP.SPERRE == "/tmp/frontend.lock"
    and fm.LOCKFILE == "/tmp/frontend.lock")
anfang = rumpf("static uint32_t dosd_anfang(uint32_t c)")
check("ohne Dragend zeigt es in der ersten Minute sein Menue",
      re.search(r"!dragend_lebt\(\)\)\s+\{[^}]*return KEY_F12 \| UPSTROKE",
                anfang) is not None and "60000" in anfang)
check("eine fremde Konsole braucht ein lebendes Dragend",
      "video_vt_vorn(0) >= 3 && dragend_lebt()"
      in rumpf("int dosd_fremde_konsole()"))
check("sonst kommt tty1", "if (!dosd_fremde_konsole()) video_chvt(1);"
      in rumpf("void menu_dosd_bild()"))
check("die Leitung heisst gleich", '#define TOR "%s"' % OSDP.TOR in code)

print("Test 2: der ganze Ablauf")


def start():
    schreib(SPERRE, "998")
    schreib(AKTIV, "tty3\n")
    kernel.grafik = False
    del kernel.rufe[:]
    return Haupt()


h = start()
os.remove(SPERRE)                       # der alte Installer
h.sekunde()
was = OSDP.skript_vorn(h)               # ohne Konsole, wie in Build 486
check("der Nachbau zeigt den gemeldeten Fehler: Login vorn",
      vorn() == "tty1" and was == "menue -> ja", (vorn(), was))

fm.Frontend.SKRIPT_FERTIG = os.path.join(TMP, "fertig")
fm.Frontend.SKRIPT_TAFEL_TAKT = 0.0
fm.Frontend.SKRIPT_VORN_AUS = os.path.join(TMP, "aus")
H.set_screen(1920, 1080)
FE = H.make_frontend(page=0)
FE.draw()
zeilen = []
fm.LOG = zeilen.append
gefragt = []
echt_von = OSDP.konsole_von
OSDP.konsole_von = lambda pid, proc="/proc": gefragt.append(pid) or 3
haupt = [None]
sys.modules["tafel"] = types.SimpleNamespace(Draht=lambda: haupt[0])
PROC = types.SimpleNamespace(pid=4711)


def puls_von(pfad):
    raus = {}
    FE._rueckkehr_wache_stoppen = lambda: None
    FE._auf_konsole = lambda w, r, name="", **k: raus.update(k)
    FE.run_script(pfad)
    del FE._auf_konsole
    return raus["wache"]


INST = "/media/fat/Scripts/Frontend_Install.sh"
haupt[0] = h = start()
puls = puls_von(INST)
del zeilen[:]
puls(PROC)
check("alles in Ordnung: nichts getan, nichts protokolliert",
      vorn() == "tty3" and not zeilen and not kernel.rufe, zeilen)
check("gefragt ist die Konsole des Skripts", gefragt == [4711], gefragt)
os.remove(SPERRE)
h.sekunde()
check("(das Menue liegt darueber)", not h.bild)
puls(PROC)
check("das Skript liegt wieder vorn", h.bild and vorn() == "tty3", vorn())
check("die Sperrdatei ist wieder da, mit Dragends Nummer",
      open(SPERRE).read() == str(os.getpid()))
check("beides steht im Protokoll", len(zeilen) == 2, zeilen)
h.sekunde()
check("danach bleibt es dabei", h.bild)
# Bild an, aber tty1 vorn: genau so stand es auf dem MiSTer
haupt[0] = h = start()
schreib(AKTIV, "tty1\n")
puls = puls_von(INST)
puls(PROC)
check("liegt schon der Login vorn, kommt das Skript zurueck",
      vorn() == "tty3")
haupt[0] = h = start()
h.ueber, h.bild = True, False
puls_von(INST)(PROC)
check("die Tafel geht wie bisher zu", h.bild and not h.ueber)
schreib(AKTIV, "tty2\n")
h.frage = lambda wort, frist=1.0: "skript"
puls_von(INST)(PROC)
check("ein Skript aus dem MiSTer-Menue bleibt vorn", vorn() == "tty2")
h.frage = lambda wort, frist=1.0: None
schreib(AKTIV, "tty1\n")
puls_von(INST)(PROC)
check("antwortet niemand, wird nichts umgeschaltet", vorn() == "tty1")
OSDP.konsole_von = lambda pid, proc="/proc": 1
haupt[0] = start()
schreib(AKTIV, "tty1\n")
puls_von(INST)(PROC)
check("laeuft das Skript selbst auf tty1, bleibt es dort", vorn() == "tty1"
      and not kernel.rufe)
schreib(AKTIV, "tty3\n")
puls_von(INST)(PROC)
check("und holt es auch nicht dorthin", vorn() == "tty3")
OSDP.konsole_von = echt_von

print("Test 3: die Konsole finden und holen")
P = os.path.join(TMP, "proc")


def prozess(nr, name, eltern, tty, zeile):
    schreib("%s/%s/stat" % (P, nr), "%s (%s) S %d 1 1 %d 1 0 0 0\n"
            % (0 if nr == "self" else nr, name, eltern, tty))
    schreib("%s/%s/cmdline" % (P, nr), zeile.replace(" ", "\0"))


prozess("10", "a) S 9 (b", 1, 0x403, "x")
prozess("11", "ssh", 1, 0x8800, "x")        # pts/0
prozess("14", "ssh3", 1, 0x8803, "x")       # pts/3
prozess("12", "dienst", 1, 0, "x")
prozess("13", "seriell", 1, 0x440, "x")     # ttyS0
for nr, soll in (("10", 3), ("11", 0), ("12", 0), ("13", 0), ("14", 0), ("99", 0)):
    check("Programm %s: Konsole %d" % (nr, soll),
          OSDP.konsole_von(nr, P) == soll, OSDP.konsole_von(nr, P))
start()
check("liegt sie schon vorn, geschieht nichts",
      OSDP.konsole_holen(3) is False and not kernel.rufe)
schreib(AKTIV, "tty1\n")
kernel.grafik = True
check("aus dem Grafikmodus heraus geht es auch",
      OSDP.konsole_holen(3) is True and vorn() == "tty3", kernel.rufe)
schreib(SPERRE, "5")
check("eine vorhandene Sperrdatei bleibt", OSDP.lebenszeichen(7) is False
      and open(SPERRE).read() == "5")
check("nicht schreibbar: kein Absturz", OSDP.lebenszeichen(
    7, os.path.join(TMP, "gibt", "es", "nicht")) is False)

print("Test 4: das neue Modul, vom alten Installer gerufen")
TOR = os.path.join(TMP, "tor")


def rette(tty=0x403, dragend="/usr/bin/python3 /x/zwei_frontend.py",
          tor=True, sperre=False):
    for n, da in ((TOR, tor), (SPERRE, sperre)):
        if da:
            schreib(n, "1")
        elif os.path.exists(n):
            os.remove(n)
    prozess("998", "python3", 1, 0, dragend)
    prozess("1727", "bash", 998, 0x403, "/bin/bash -c x")
    prozess("1728", "bash", 1727, 0x403, "bash Frontend_Install.sh")
    prozess("self", "python3", 1728, tty, "python3 osd_paket.py frage")
    geholt = []
    was = OSDP.aufrufer_retten(P, SPERRE, TOR, geholt.append)
    return was, geholt, (open(SPERRE).read()
                         if os.path.exists(SPERRE) else None)


was, geholt, nr = rette()
check("Lebenszeichen zurueck und tty3 nach vorn",
      was and geholt == [3] and nr == "998", (was, geholt, nr))
for name, k in (("ohne das Dragend-OSD", {"tor": False}),
                ("ueber SSH gestartet", {"tty": 0x8800}),
                ("aus dem MiSTer-Menue (tty2)", {"tty": 0x402}),
                ("nicht aus Dragend", {"dragend": "/media/fat/MiSTer"})):
    was, geholt, nr = rette(**k)
    check("%s: nichts" % name, not was and not geholt and nr is None,
          (was, geholt, nr))
was, geholt, nr = rette(sperre=True)
check("Sperrdatei da: nichts", not was and not geholt and nr == "1")

gerufen = []


def rette_kaputt():
    gerufen.append("rette")
    raise RuntimeError("Probe")


alt = OSDP.aufrufer_retten, OSDP.frage, OSDP.anwenden
OSDP.aufrufer_retten = rette_kaputt
OSDP.frage = lambda ort, q: gerufen.append("frage")
OSDP.anwenden = lambda ort, q: gerufen.append("anwenden")
rc = [OSDP.main([w, "--quelle", TMP, "--wurzel", TMP])
      for w in ("frage", "anwenden")]
check("vor beiden Aufrufen, ein Fehler haelt das Update nicht auf",
      gerufen == ["rette", "frage", "rette", "anwenden"] and rc == [0, 0],
      gerufen)
OSDP.aufrufer_retten, OSDP.frage, OSDP.anwenden = alt
for n in ("Install", "Install_Remote", "Install_Offline"):
    sh = lies("Scripts", "Frontend_%s.sh" % n)
    check("%s ruft es aus dem neuen Paket" % n,
          re.search(r'python3 "\$OSD_PAKET" frage', sh) is not None)

print("Test 5: die Skripte")
STUB = '''LOCKFILE="$1"; GROSS="$2"; LEBT="$3"
say() { echo "$*"; }; step() { :; }; sleep() { :; }
cut() { echo "$GROSS"; }
kill() {
    if [ "$1" = "-0" ]; then return "$LEBT"; fi
    echo "KILL $*"; LEBT=1
}
'''


def block(name):
    sh = lies("Scripts", "Frontend_%s.sh" % name)
    return re.search(r'^if \[ -f "\$LOCKFILE" \]; then\n.*?^fi$', sh,
                     re.M | re.S).group(0)


def lauf(name, pid, gross, lebt):
    schreib(SPERRE, pid)
    skript = os.path.join(TMP, "lauf.sh")
    schreib(skript, STUB + block(name).replace("$PPID", "4712") + "\n")
    p = subprocess.run(["bash", skript.replace("\\", "/"),
                        SPERRE.replace("\\", "/"), gross,
                        "0" if lebt else "1"], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    return p.stdout.decode("utf-8", "replace"), os.path.exists(SPERRE), \
        p.returncode


for name in ("Install", "Install_Remote", "Install_Offline", "Update"):
    for wie, pid, gross in (("aus Dragend", "998", "998"),
                            ("direkt aus Dragend", "4712", "1")):
        aus, da, rc = lauf(name, pid, gross, True)
        check("%s, %s: Sperrdatei bleibt, niemand beendet" % (name, wie),
              da and "KILL" not in aus and rc == 0, (da, rc, aus))
    aus, da, rc = lauf(name, "998", "77", True)
    check("%s von aussen: beendet und aufgeraeumt" % name,
          not da and "KILL 998" in aus, (da, rc, aus))
    aus, da, rc = lauf(name, "998", "77", False)
    check("%s, verwaiste Sperrdatei: weg" % name,
          not da and "KILL" not in aus, (da, aus))
aus, da, rc = lauf("Uninstall", "998", "998", True)
check("Uninstall beendet Dragend weiter immer", not da and "KILL 998" in aus)
for n in sorted(os.listdir(os.path.join(WURZEL, "Scripts"))):
    if not n.endswith(".sh") or n in ("Frontend_Uninstall.sh",
                                      "Frontend_Start.sh"):
        continue
    lose = [z for z in lies("Scripts", n).split("\n")
            if re.match(r'\s*rm -f.*(LOCKFILE|frontend\.lock)', z)]
    if lose:
        check("%s loescht die Sperrdatei ungefragt" % n, False, lose)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alles in Ordnung.")
