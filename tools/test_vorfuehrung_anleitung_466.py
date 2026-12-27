#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Vorfuehrung in der Anleitung, ohne Tastatur (Build 466).

GEFUNDEN AM GERAET (MiSTer ohne Tastatur und ohne Pad): Kapitel 3 oeffnet
eine Anleitung und blieb darin stehen. _auf_konsole() liess ohne Tastatur
den Puls weg, und nur der Puls fragt das Drehbuch. Der Betrachter bekam
weder eine Taste noch sein Ende.

Geprueft am echten _auf_konsole() mit dem echten Ablauf der Vorfuehrung und
einem Programm, das von selbst nicht aufhoert:
  1. ohne Tastatur kommen die Tasten in die Konsole, danach ist Schluss
  2. nehmen Konsole oder Kernel sie nicht an, endet die Station trotzdem
  3. eine echte Taste bricht ab
  4. mit Tastatur geht alles den bisherigen Weg
  5. oeffnet ein Mensch die Anleitung, bleibt es bei MiSTers Uebersetzung

Ausfuehren:
    python3 tools/test_vorfuehrung_anleitung_466.py
"""
import os
import sys
import time
import types

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

# Der Pruefstand haelt die Uhr an, hier laeuft sie.
time.monotonic = time.perf_counter
fm = H.fm
import fe.demo as DEMO                                   # noqa: E402
import fe.vorfuehrung as V                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


class Eingabe(object):
    """Das echte Eingabegeraet: gibt zur gesetzten Zeit eine Taste her."""

    def __init__(self, ziel=None, taste=None, nach=0.0):
        self.ziel, self.taste = ziel, taste
        self.ab = time.monotonic() + nach
        self.eingespeist, self.griffe, self.gefragt = [], [], 0

    def inject_ziel(self, code=None):
        return self.ziel

    def inject(self, code, pause=None):
        self.eingespeist.append(code)

    def grab(self, an, ausser=None):
        self.griffe.append((an, ausser))

    def read_action(self, timeout=None):
        self.gefragt += 1
        if self.taste and time.monotonic() >= self.ab:
            t, self.taste = self.taste, None
            return t
        if timeout:
            time.sleep(timeout)
        return None


class Konsole(object):
    zu = False

    def fileno(self):
        return 77

    def close(self):
        self.zu = True


TIOCSTI = 0x5412
fm.termios.TIOCSTI = TIOCSTI
fm.termios.tcflush = lambda *a: None
getippt = []
verweigern = [False]


def _ioctl(fd, was, wert=0, *rest):
    if was == TIOCSTI:
        if verweigern[0]:
            raise OSError(5, "Probe")
        getippt.append((fd, wert))
    return 0


fm.fcntl.ioctl = _ioctl
WARTET = [sys.executable, "-c", "import time; time.sleep(60)"]
_popen = fm.subprocess.Popen
laufen = []


def _start(befehl, **kw):
    # Ohne preexec_fn und Umleitung: die Konsole hier ist keine echte.
    p = _popen(befehl)
    laufen.append(p)
    return p


fe = H.make_frontend(page=1)
for _n in ("textkonsole_grafik_aus", "textkonsole_grafik_an",
           "enter_console_mode", "back_to_frontend", "set_cursor_blink",
           "_zurueck_auf_tty1", "_vt_modus_freigeben", "draw"):
    setattr(fe, _n, lambda *a, **k: None)
SCHRITTE = ("right", "right", "down", "left", "up", "ok", "filter")
ZEICHEN = (b"\033[6~\033[6~\033[B\033[5~\033[A\r\t")
TASTATUR = types.SimpleNamespace(name="Probe Keyboard", path="/dev/null")
NUR_PAD = types.SimpleNamespace(name="Probe Pad", path="/dev/null")


def station(eingabe, konsole=True, dauer=2.0):
    """Wie Vorfuehrung._anleitung_live(): Rueckgabe, Dauer in Sekunden."""
    getippt[:] = []
    fe.inp = eingabe
    tty = Konsole() if konsole else None
    fe._konsole_oeffnen = lambda eigene: (tty, 3 if tty else None)
    v = V.Vorfuehrung(fe, fm, None, None)
    fm.subprocess.Popen = _start
    t0 = time.monotonic()
    try:
        akt = v._ablauf_zeigen(
            lambda: fe._auf_konsole(WARTET, WARTET, "probe", grafik=True,
                                    grenze=8.0, eigene_konsole=True,
                                    puls=fe._anleitung_pult,
                                    musik_weiter=True),
            dauer, SCHRITTE, 0.1, erster=0.1, name="Anleitung")
    finally:
        fm.subprocess.Popen = _popen
    return akt, time.monotonic() - t0


def text():
    return b"".join(z for _fd, z in getippt)


# ---------------------------------------------------------------------------
print("Test 1: ohne Tastatur - blaettern und schliessen")
# ---------------------------------------------------------------------------
for name, ziel in (("kein Geraet", None), ("nur ein Pad", NUR_PAD)):
    e = Eingabe(ziel)
    akt, sek = station(e)
    check("%s: die Tasten des Drehbuchs, so wie eine Konsole sie liefert"
          % name, text() == ZEICHEN, text())
    check("... Zeichen fuer Zeichen in die Konsole des Betrachters",
          all(fd == 77 and len(z) == 1 for fd, z in getippt))
    check("... am Ende der Station ist Schluss, nicht erst nach der Grenze",
          1.8 <= sek < 6.0 and laufen[-1].poll() is not None, sek)
    check("... durchgelaufen, nicht abgebrochen", akt is None, akt)
    check("... nichts eingespeist und kein Griff nach dem Pad",
          e.eingespeist == [] and e.griffe == [],
          (e.eingespeist, e.griffe))
    check("... danach wieder das echte Eingabegeraet", fe.inp is e)

# ---------------------------------------------------------------------------
print()
print("Test 2: die Tasten kommen nicht an - die Station endet trotzdem")
# ---------------------------------------------------------------------------
protokoll = []
_log = fm.LOG
fm.LOG = lambda t, *a: protokoll.append(t)
verweigern[0] = True
akt, sek = station(Eingabe(), dauer=1.5)
verweigern[0] = False
fm.LOG = _log
check("der Kernel lehnt ab: beendet, ohne Abbruch",
      akt is None and 1.3 <= sek < 5.5, (akt, sek))
check("... eine Zeile im Protokoll, nicht eine je Taste",
      len([z for z in protokoll if "kommen nicht" in z]) == 1, protokoll)
check("... und der Puls lief weiter",
      not [z for z in protokoll if "Puls fehlgeschlagen" in z], protokoll)
akt, sek = station(Eingabe(), konsole=False, dauer=1.5)
check("keine Konsole: ebenso",
      akt is None and 1.3 <= sek < 5.5 and getippt == [], (akt, sek))

# ---------------------------------------------------------------------------
print()
print("Test 3: eine echte Taste bricht ab")
# ---------------------------------------------------------------------------
akt, sek = station(Eingabe(taste="ok", nach=0.5), dauer=6.0)
check("sofort beendet, und die Taste kommt bei der Vorfuehrung an",
      akt == "ok" and sek < 4.0, (akt, sek))

# ---------------------------------------------------------------------------
print()
print("Test 4: mit Tastatur wie bisher")
# ---------------------------------------------------------------------------
e = Eingabe(TASTATUR)
fe.ANLEITUNG_RAUS_FRIST = 0.3
akt, sek = station(e)
T = fe.ANLEITUNG_TASTEN
check("eingespeist wird in die Tastatur, zuletzt Escape",
      e.eingespeist[:len(SCHRITTE)] == [T[s] for s in SCHRITTE]
      and fm.KEY_ESC in e.eingespeist[len(SCHRITTE):], e.eingespeist)
check("nichts direkt in die Konsole", getippt == [], getippt)
check("das echte Geraet wird nicht gelesen: dort kaemen die eigenen "
      "Tasten zurueck", e.gefragt == 0 and akt is None, (e.gefragt, akt))
check("das Pad ist gegriffen, die Tastatur bleibt frei",
      (True, "/dev/null") in e.griffe, e.griffe)

# ---------------------------------------------------------------------------
print()
print("Test 5: ein Mensch oeffnet die Anleitung, ohne Tastatur")
# ---------------------------------------------------------------------------
gerufen = []
_warten = fe._warten_auf
fe._warten_auf = lambda proc, grenze, name="", puls=None: (
    gerufen.append((grenze, puls)), proc.kill(), proc.wait())
fe.inp = e = Eingabe(NUR_PAD)
fe._konsole_oeffnen = lambda eigene: (Konsole(), 3)
fm.subprocess.Popen = _start
try:
    fe._auf_konsole(WARTET, WARTET, "probe", grafik=True, grenze=8.0,
                    eigene_konsole=True, puls=fe._anleitung_pult)
finally:
    fm.subprocess.Popen = _popen
    fe._warten_auf = _warten
check("kein eigener Puls, das Pad bleibt bei MiSTer",
      gerufen == [(8.0, None)] and e.griffe == [] and e.gefragt == 0,
      (gerufen, e.griffe, e.gefragt))
check("das Kennzeichen tragen nur die Drehbuecher",
      DEMO._Hand.drehbuch is True and V.Ablauf.drehbuch is True
      and not hasattr(fm.InputManager, "drehbuch"))

for p in laufen:
    if p.poll() is None:
        p.kill()

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("Alles in Ordnung.")
