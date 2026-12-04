#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L+R+Start+Select ueber den Tastenzustand - fuer jedes Pad (Build 380).

NUTZER: "die L, R, Start, Select Kombi geht bei keinem System mehr" -
nach dem MiSTer-Update vom 3.12.2026, im Xbox-, D-Input- und
Switch-Modus. Auf die Frage nach Bluetooth/Kabel/SNAC: "Ja machen" -
gemeint: die Kombination fuer moeglichst alle Pads.

MiSTer sperrt im Spiel die Ereignisse (EVIOCGRAB), nicht den Zustand:
EVIOCGKEY liefert die gedrueckten Tasten auch bei einem gesperrten
Geraet. Hier wird geprueft, dass das Frontend genau das abfragt und
richtig auswertet (das Geraet ist nachgebaut - die Kernel-Seite laesst
sich ohne Hardware nicht pruefen).

GEPRUEFT WIRD:
  1. zustand_ausstieg(): Gamepad-Belegung (BTN_TL/TR/SELECT/START, xpad,
     hid-nintendo, die meisten) und Joystick-Belegung (BTN_BASE/BASE2/
     BASE5/BASE6, 8BitDo D-Input); drei von vier Tasten reichen nie.
  2. _zustand_kombi(): fragt jedes Geraet, findet die Kombination auch
     auf dem zweiten Pad; ein Geraet, dessen Abfrage scheitert, wird
     einmal protokolliert und dann ausgelassen (kein Dauer-Log).
  3. wait_game_exit(): erst nach PAD_COMBO_HOLD gehalten -> "pad_combo";
     kurz gedrueckt, losgelassen -> nichts; ohne Kombination bleibt es
     beim "menu" von MiSTer.
  4. tasten_jetzt() nutzt EVIOCGKEY (dieselbe Abfrage seit Build 321).

Ausfuehren:
    python3 tools/test_pad_zustand.py
"""
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.input as I                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


GP = {I.BTN_TL, I.BTN_TR, I.BTN_SELECT, I.BTN_START}
JS = {I.BTN_BASE, I.BTN_BASE2, I.BTN_BASE5, I.BTN_BASE6}

# ---------------------------------------------------------------------
print("Test 1: die Belegungen")
# ---------------------------------------------------------------------
check("Gamepad: L, R, Select, Start", I.zustand_ausstieg(GP) == "Gamepad")
check("Joystick-Klasse (8BitDo D-Input)", I.zustand_ausstieg(JS)
      == "Joystick")
check("mit weiteren Tasten auch", I.zustand_ausstieg(GP | {304, 305})
      == "Gamepad")
for fehlt in sorted(GP):
    if I.zustand_ausstieg(GP - {fehlt}) is not None:
        check("drei von vier reichen nicht (%d fehlt)" % fehlt, False)
check("drei von vier reichen nie", all(
    I.zustand_ausstieg(GP - {f}) is None for f in GP)
    and all(I.zustand_ausstieg(JS - {f}) is None for f in JS))
check("gemischt (L/R Gamepad, Select/Start Joystick): nein",
      I.zustand_ausstieg({I.BTN_TL, I.BTN_TR, I.BTN_BASE5, I.BTN_BASE6})
      is None)
check("die Codes stimmen mit linux/input-event-codes.h",
      (I.BTN_TL, I.BTN_TR, I.BTN_SELECT, I.BTN_START) == (310, 311, 314, 315)
      and (I.BTN_BASE, I.BTN_BASE2, I.BTN_BASE5, I.BTN_BASE6)
      == (294, 295, 298, 299))


# ---------------------------------------------------------------------
print()
print("Test 2: alle Geraete fragen")
# ---------------------------------------------------------------------
class Pad(object):
    def __init__(self, folge, fd=None, kaputt=False):
        self.folge = list(folge)
        self.fd = fd
        self.kaputt = kaputt
        self.gefragt = 0
        self.axis = {}
        self.axis_state = {}

    def tasten_jetzt(self):
        self.gefragt += 1
        if self.kaputt:
            raise OSError(19, "No such device")
        if len(self.folge) > 1:
            return self.folge.pop(0)
        return self.folge[0]

    def close(self):
        pass

    def grab(self, on):
        pass


fe = H.make_frontend(page=0)
inp = fe.inp
log = []
_log = I.LOG
I.LOG = lambda text: log.append(text)
try:
    inp.devices = {"/dev/input/event1": Pad([{30}]),
                   "/dev/input/event3": Pad([GP])}
    inp._zustand_fehler = set()
    check("das zweite Geraet haelt die Kombination",
          inp._zustand_kombi() == "Gamepad")
    kaputt = Pad([GP], kaputt=True)
    inp.devices = {"/dev/input/event7": kaputt,
                   "/dev/input/event3": Pad([set()])}
    inp._zustand_fehler = set()
    for _ in range(5):
        inp._zustand_kombi()
    check("ein Geraet mit Fehler: einmal protokolliert, dann ausgelassen",
          kaputt.gefragt == 1
          and sum("nicht lesbar" in z for z in log) == 1, log)
finally:
    I.LOG = _log

# ---------------------------------------------------------------------
print()
print("Test 3: im Spiel")
# ---------------------------------------------------------------------
r_fd, w_fd = os.pipe()
_cc = I.current_core
_hid = I._find_keyboard_hidraws
_glob = I.glob.glob
I._find_keyboard_hidraws = lambda: []
I.glob.glob = lambda muster: [] if "hidraw" in muster else _glob(muster)
inp.rescan = lambda: None
inp._rescan_takt = lambda: 1e9


def spielen(folge, kern_folge):
    """folge: Tastenzustaende je Abfrage; kern_folge: CORENAME je
    Abfrage. Jede Abfrage stellt die Uhr des Pruefstands 0,1 s vor."""
    kern = list(kern_folge)

    class Uhrpad(Pad):
        def tasten_jetzt(self):
            H.NOW[0] += 0.1
            return Pad.tasten_jetzt(self)

    I.current_core = lambda: kern.pop(0) if len(kern) > 1 else kern[0]
    inp.devices = {"/dev/input/event3": Uhrpad(folge, fd=r_fd)}
    inp.last_scan = H.NOW[0]
    return inp.wait_game_exit()


try:
    # Nach 20 Abfragen ist MiSTer "zurueck im Menue" - ohne erkannte
    # Kombination endet das Warten also mit "menu", statt ewig zu laufen.
    erg = spielen([set(), GP, GP, GP, GP, GP], ["SNES"] * 20 + ["MENU"])
    check("gehalten: zurueck ins Frontend ('pad_combo')", erg == "pad_combo",
          erg)
    erg = spielen([set(), GP, set(), set(), set(), set(), set(), set()],
                  ["SNES"] * 6 + ["MENU"])
    check("nur kurz gedrueckt: nichts, bis MiSTer zurueck im Menue ist",
          erg == "menu", erg)
    erg = spielen([set(), GP, set(), set(), set(), GP, set(), set(),
                   set()], ["SNES"] * 8 + ["MENU"])
    check("zweimal kurz (mit Pause dazwischen) ist kein Halten",
          erg == "menu", erg)
    erg = spielen([JS, JS, JS, JS, JS], ["SNES"] * 20 + ["MENU"])
    check("Joystick-Belegung ebenso", erg == "pad_combo", erg)
finally:
    I.current_core = _cc
    I._find_keyboard_hidraws = _hid
    I.glob.glob = _glob
    os.close(r_fd)
    os.close(w_fd)

# ---------------------------------------------------------------------
print()
print("Test 4: die Abfrage selbst")
# ---------------------------------------------------------------------
q = open(I.__file__, encoding="utf-8").read()
tj = q.split("def tasten_jetzt(self):")[1].split("def ")[0]
check("tasten_jetzt() fragt EVIOCGKEY", "EVIOCGKEY_96" in tj
      and I.EVIOCGKEY_96 == 0x80604518)
wg = q.split("def wait_game_exit(self")[1].split("\n    def ")[0]
check("wait_game_exit() fragt den Zustand in jeder Runde, vor dem Warten",
      wg.index("self._zustand_kombi()") < wg.index("select.select("))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
