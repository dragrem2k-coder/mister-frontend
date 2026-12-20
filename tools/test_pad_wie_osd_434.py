#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pad-Tasten wie im OSD (Build 434).

NUTZER: "ich hätte gerne das die tastenbelegung genauso ist wie im osd
selber". Seine Datei input_2dc8_3106_v4.map (8BitDo Ultimate): A auf der
rechten Taste (0x131 = 305), B unten (0x130 = 304), X links (308), Y oben
(307), Steuerkreuz als Hat (0x320-0x323), L2/R2 als Achsen (0x305 =
ABS_Z Maximum, 0x30b = ABS_RZ Maximum), OSD auf der Home-Taste allein.
Das Frontend nahm bisher fuer jedes Pad mit Select/Start die untere Taste
als Bestaetigen.

GEPRUEFT WIRD:
  1. auswerten(): Richtungen und L2/R2 als Taste oder Achse (KEY_EMU +
     (Achse << 1) + Seite), Merker werden nicht gedeutet.
  2. umbelegung(voll=True): jede Rolle wie im OSD, Richtungen auf Tasten
     -> BTN_DPAD_*; voll=False wie bisher. achsen(): waagerecht,
     umgekehrt, Trigger mit Seite.
  3. pad_wie_osd_aktiv(): automatisch an; aus bei "vertauschen" oder
     eigener Pad-Belegung, nicht bei einer reinen Tastatur-Belegung;
     an/aus erzwingt; weiter schaltet auto -> an -> aus -> auto; die
     Datei wird nur ueber .tmp geschrieben.
  4. Am Geraet: seine Tasten im Menue (rechts OK, unten zurueck), Hat
     und Trigger wie bisher; ein Pad mit Richtungen auf Tasten und einer
     umgekehrten Achse; ein Trigger auf einer anderen Achse.
  5. Die Belegungsdatei wird nie geschrieben; Menue, Handler, Assistent
     und "zuruecksetzen" haengen daran.

Ausfuehren:
    python3 tools/test_pad_wie_osd_434.py
"""
import json
import os
import shutil
import struct
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.input as I                                     # noqa: E402
import fe.osd_belegung as O                              # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def karte(werte):
    w = [0] * 38
    for stelle, wert in werte.items():
        w[stelle] = wert
    return struct.pack("<38I", *w)


# Die Datei des Nutzers, Wert fuer Wert aus seinem od-Auszug
NUTZER = karte({0: 0x321, 1: 0x320, 2: 0x323, 3: 0x322,
                4: 0x131, 5: 0x130, 6: 0x134, 7: 0x133,
                8: 0x136, 9: 0x137, 10: 0x13a, 11: 0x13b,
                21: 0x13c, 22: 0x13c, 23: 0x01300131,
                24: 0x20000, 25: 0x20001, 26: 0x20002, 27: 0x20003,
                28: 0x20004, 29: 0x20005,
                32: 0x305, 33: 0x30b, 34: 0x13d, 35: 0x13e,
                36: 0x60002, 37: 0x60005})
ULTIMATE_TASTEN = frozenset((304, 305, 307, 308, 310, 311, 314, 315, 316,
                             317, 318))
# Ein Arcade-Encoder: Richtungen auf Tasten, A/B unten
ARCADE = karte({0: 0x2c3, 1: 0x2c2, 2: 0x2c1, 3: 0x2c0,
                4: 0x120, 5: 0x121, 10: 0x128, 11: 0x129})
# Ein Pad mit Steuerkreuz auf HAT1, umgekehrt (rechts = Minimum), und L2
# auf ABS_BRAKE (10), zur negativen Seite gedrueckt
SELTSAM = karte({0: 0x300 + (0x12 << 1) + 0, 1: 0x300 + (0x12 << 1) + 1,
                 2: 0x300 + (0x13 << 1) + 1, 3: 0x300 + (0x13 << 1) + 0,
                 4: 0x130, 5: 0x131, 10: 0x13a, 11: 0x13b,
                 32: 0x300 + (10 << 1) + 0, 33: 0x30b})

TMP = tempfile.mkdtemp(prefix="pwo434_")
MAPS = os.path.join(TMP, "inputs")
os.makedirs(MAPS)

try:
    # -----------------------------------------------------------------
    print("Test 1: auswerten()")
    # -----------------------------------------------------------------
    b = O.auswerten(NUTZER)
    check("seine Rollen", b["tasten"] == {
        "a": 305, "b": 304, "x": 308, "y": 307, "l": 310, "r": 311,
        "select": 314, "start": 315}, b["tasten"])
    check("Steuerkreuz = Hat, rechts/runter positiv",
          b["richtung_achsen"] == {"rechts": (0x10, 1), "links": (0x10, 0),
                                   "runter": (0x11, 1), "hoch": (0x11, 0)}
          and b["richtung_tasten"] == {}, b["richtung_achsen"])
    check("L2/R2 = ABS_Z/ABS_RZ, Maximum",
          b["trigger_achsen"] == {"l2": (2, 1), "r2": (5, 1)})
    check("OSD = Home allein", b["osd"] == frozenset((0x13c,))
          and not b["osd_halten"])
    check("Werte mit Merkern (Analog 24-29, 36/37) nicht gedeutet",
          O._achse(0x20000) is None and O._achse(0x60002) is None
          and O._achse(0x400) is None and O._achse(0x2ff) is None)
    a = O.auswerten(ARCADE)
    check("Arcade: Richtungen als Tasten",
          a["richtung_tasten"] == {"rechts": 0x2c3, "links": 0x2c2,
                                   "runter": 0x2c1, "hoch": 0x2c0})
    sel = O.auswerten(SELTSAM)
    check("seltsames Pad: HAT1, L2 auf ABS_BRAKE Minimum",
          sel["richtung_achsen"]["rechts"] == (0x12, 0)
          and sel["trigger_achsen"]["l2"] == (10, 0))

    # -----------------------------------------------------------------
    print("Test 2: umbelegung() und achsen()")
    # -----------------------------------------------------------------
    check("voll: A/B und X/Y wie im OSD",
          O.umbelegung(b, ULTIMATE_TASTEN, True)
          == {305: 304, 304: 305, 308: 307, 307: 308},
          O.umbelegung(b, ULTIMATE_TASTEN, True))
    check("nicht voll: wie bisher nichts",
          O.umbelegung(b, ULTIMATE_TASTEN) == {})
    check("ohne Datei: nichts", O.umbelegung(None, None, True) == {})
    um_a = O.umbelegung(a, None, True)
    check("Arcade voll: Richtungen auf BTN_DPAD_*, A/B auf 304/305",
          um_a.get(0x2c3) == 0x223 and um_a.get(0x2c2) == 0x222
          and um_a.get(0x2c1) == 0x221 and um_a.get(0x2c0) == 0x220
          and um_a.get(0x120) == 304 and um_a.get(0x121) == 305
          and um_a.get(0x128) == 314 and um_a.get(0x129) == 315, um_a)
    check("Arcade nicht voll: Richtungen nicht",
          0x2c3 not in O.umbelegung(a, frozenset((0x120,)), False))
    r, t = O.achsen(b)
    check("seine Achsen: Hat waagerecht/senkrecht, nicht umgekehrt",
          r == {0x10: (True, False), 0x11: (False, False)}, r)
    check("seine Trigger: Z -> L2, RZ -> R2, Seite 1",
          t == {2: (I.AXIS_L2, 1), 5: (I.AXIS_R2, 1)}, t)
    r2, t2 = O.achsen(sel)
    check("seltsam: HAT1X waagerecht umgekehrt, HAT1Y nicht",
          r2 == {0x12: (True, True), 0x13: (False, False)}, r2)
    check("seltsam: ABS_BRAKE -> L2 zur negativen Seite",
          t2[10] == (I.AXIS_L2, 0) and t2[5] == (I.AXIS_R2, 1), t2)
    check("ohne Datei: keine Achsen", O.achsen(None) == ({}, {}))
    check("Pseudo-Codes wie in fe/input.py",
          (O.AXIS_L2, O.AXIS_R2) == (I.AXIS_L2, I.AXIS_R2))

    # -----------------------------------------------------------------
    print("Test 3: der Schalter")
    # -----------------------------------------------------------------
    alt = (I.PAD_WIE_OSD_FILE, I.SWAP_OK_BACK_FILE, I.KEYMAP_CUSTOM_FILE,
           I.PAD_AUSSTIEG_FILE)
    I.PAD_WIE_OSD_FILE = os.path.join(TMP, "pad_wie_osd")
    I.SWAP_OK_BACK_FILE = os.path.join(TMP, "swap_ok_back.flag")
    I.KEYMAP_CUSTOM_FILE = os.path.join(TMP, "keymap_custom.json")
    I.PAD_AUSSTIEG_FILE = os.path.join(TMP, "pad_ausstieg")
    check("Vorgabe: automatisch, an",
          I.pad_wie_osd_art() == "auto" and I.pad_wie_osd_aktiv())
    open(I.SWAP_OK_BACK_FILE, "w").close()
    check("automatisch + vertauschen an: aus", not I.pad_wie_osd_aktiv())
    os.remove(I.SWAP_OK_BACK_FILE)
    with open(I.KEYMAP_CUSTOM_FILE, "w") as f:
        json.dump({"28": "ok", "1": "exit"}, f)
    check("eigene Belegung nur Tastatur: weiter an",
          I.pad_wie_osd_aktiv())
    with open(I.KEYMAP_CUSTOM_FILE, "w") as f:
        json.dump({"28": "ok", "305": "ok"}, f)
    check("eigene Belegung mit Pad-Taste: aus", not I.pad_wie_osd_aktiv())
    with open(I.KEYMAP_CUSTOM_FILE, "w") as f:
        f.write("kaputt")
    check("kaputte Datei: wie keine (an)", I.pad_wie_osd_aktiv())
    with open(I.KEYMAP_CUSTOM_FILE, "w") as f:
        json.dump({"305": "ok"}, f)
    check("weiter: auto -> an", I.pad_wie_osd_weiter() == "an"
          and I.pad_wie_osd_aktiv())
    check("weiter: an -> aus", I.pad_wie_osd_weiter() == "aus"
          and not I.pad_wie_osd_aktiv())
    check("weiter: aus -> auto (Datei weg)",
          I.pad_wie_osd_weiter() == "auto"
          and not os.path.exists(I.PAD_WIE_OSD_FILE))
    with open(I.PAD_WIE_OSD_FILE, "w") as f:
        f.write("quatsch")
    check("unbekannter Inhalt: automatisch", I.pad_wie_osd_art() == "auto")
    os.remove(I.PAD_WIE_OSD_FILE)
    os.remove(I.KEYMAP_CUSTOM_FILE)
    check("keine .tmp-Reste", not [n for n in os.listdir(TMP)
                                   if n.endswith(".tmp")])

    # -----------------------------------------------------------------
    print("Test 4: am Geraet")
    # -----------------------------------------------------------------
    for name, roh in (("input_2dc8_3106_v4.map", NUTZER),
                      ("input_16c0_05e1_v4.map", ARCADE),
                      ("input_1234_5678_v4.map", SELTSAM)):
        with open(os.path.join(MAPS, name), "wb") as f:
            f.write(roh)
    with open(I.PAD_AUSSTIEG_FILE, "w") as f:
        f.write("lrss")
    fe = H.make_frontend(page=0)
    inp = fe.inp

    class Dev(object):
        def __init__(self, pfad, name, achsen):
            self.path, self.name, self.is_kbd = pfad, name, False
            self.fd = None
            self.axis = dict(achsen)
            self.axis_state = {a: 0 for a in achsen}

    _info = dict(I.GERAETE_INFO)
    _log = I.LOG
    log = []
    I.LOG = log.append
    try:
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update({
            "/dev/input/event1": {"vid": 0x2dc8, "pid": 0x3106,
                                  "tasten": ULTIMATE_TASTEN},
            "/dev/input/event2": {"vid": 0x16c0, "pid": 0x05e1,
                                  "tasten": frozenset(
                                      list(range(0x120, 0x12a))
                                      + [0x2c0, 0x2c1, 0x2c2, 0x2c3])},
            "/dev/input/event3": {"vid": 0x1234, "pid": 0x5678,
                                  "tasten": frozenset((304, 305, 314, 315))}})
        HAT = {0x10: (-1, 1), 0x11: (-1, 1), 2: (0, 255), 5: (0, 255)}
        pad = Dev("/dev/input/event1", "8BitDo Ultimate", HAT)
        arc = Dev("/dev/input/event2", "Arcade-Encoder", {})
        sel = Dev("/dev/input/event3", "Seltsam",
                  {0x12: (-1, 1), 0x13: (-1, 1), 10: (0, 255),
                   5: (0, 255)})
        for d in (pad, arc, sel):
            I.osd_belegung_setzen(d, MAPS)

        def taste(dev, code):
            inp._select_down = {}
            inp._select_kombiniert = False
            inp.held = None
            an = inp._translate(dev, I.EV_KEY, code, 1)
            inp._translate(dev, I.EV_KEY, code, 0)
            return an

        def achse(dev, code, wert, ruhe=0):
            inp.held = None
            dev.axis_state[code] = 0
            erg = inp._translate(dev, I.EV_ABS, code, wert)
            inp._translate(dev, I.EV_ABS, code, ruhe)
            return erg

        check("seine Tasten: rechts OK, unten zurueck, oben Musik, links "
              "Frontend-Zurueck",
              [taste(pad, c) for c in (305, 304, 307, 308)]
              == ["ok", "back", "music_next", "back_fe"],
              [taste(pad, c) for c in (305, 304, 307, 308)])
        check("L/R, Start wie bisher",
              [taste(pad, c) for c in (310, 311, 315)]
              == ["left", "right", "ok"])
        check("Hat wie bisher", [achse(pad, 0x10, 1), achse(pad, 0x10, -1),
                                 achse(pad, 0x11, 1), achse(pad, 0x11, -1)]
              == ["right", "left", "down", "up"])
        check("Trigger: L2 Favorit, R2 Bildart",
              [achse(pad, 2, 255), achse(pad, 5, 255)]
              == ["favorite", "bildart"])
        check("ins Log: wie im OSD",
              any("input_2dc8_3106_v4.map" in z and "wie im OSD" in z
                  and "305->304" in z for z in log), log[-3:])
        check("Arcade: Richtungstasten bewegen",
              [taste(arc, c) for c in (0x2c3, 0x2c2, 0x2c1, 0x2c0)]
              == ["right", "left", "down", "up"])
        check("Arcade: A bestaetigt, Select/Start",
              [taste(arc, c) for c in (0x120, 0x121, 0x129)]
              == ["ok", "back", "ok"])
        check("seltsam: HAT1X umgekehrt, HAT1Y normal",
              [achse(sel, 0x12, 1), achse(sel, 0x12, -1),
               achse(sel, 0x13, 1), achse(sel, 0x13, -1)]
              == ["left", "right", "down", "up"])
        check("seltsam: L2 auf ABS_BRAKE zur negativen Seite",
              achse(sel, 10, 0, ruhe=255) == "favorite"
              and achse(sel, 10, 255, ruhe=255) is None)
        # Schalter aus: wie bis Build 433
        I.pad_wie_osd_setzen("aus")
        for d in (pad, arc, sel):
            I.osd_belegung_setzen(d, MAPS)
        check("aus: unten wieder OK, rechts zurueck",
              [taste(pad, c) for c in (304, 305)] == ["ok", "back"])
        check("aus: keine Achsen aus der Datei",
              pad.richtungs_achsen == {} and pad.trigger_achsen == {})
        I.pad_wie_osd_setzen("auto")
        for d in (pad, arc, sel):
            I.osd_belegung_setzen(d, MAPS)
        check("Assistent bekommt die Codes wie im Betrieb",
              I.umgelegt(pad, 305) == 304)
    finally:
        I.LOG = _log
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update(_info)
        (I.PAD_WIE_OSD_FILE, I.SWAP_OK_BACK_FILE, I.KEYMAP_CUSTOM_FILE,
         I.PAD_AUSSTIEG_FILE) = alt

    # -----------------------------------------------------------------
    print("Test 5: nur lesen, und alles angeschlossen")
    # -----------------------------------------------------------------
    with open(os.path.join(MAPS, "input_2dc8_3106_v4.map"), "rb") as f:
        check("Belegungsdatei unveraendert", f.read() == NUTZER)
    OQ = open(O.__file__, encoding="utf-8").read()
    check("osd_belegung schreibt nie",
          "open(" in OQ and "\"w" not in OQ and "'w" not in OQ
          and "os.replace" not in OQ and "os.remove" not in OQ)
    FQ = open(H.FRONTEND_PY, encoding="utf-8").read()
    MQ = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "fe", "menu.py"),
              encoding="utf-8").read()
    check("Menuepunkt", '(pad_wie_osd_label, "pad_wie_osd", None)' in MQ)
    check("Handler: weiter und jedes Pad neu",
          'elif kind == "pad_wie_osd":\n' in FQ
          and "pad_wie_osd_weiter()\n                            "
              "self.inp.pad_ausstieg_neu()" in FQ)
    check("vertauschen stellt die Pads neu ein",
          "save_swap_ok_back(not swap_ok_back_enabled())\n"
          "                            # Build 434" in FQ)
    check("zuruecksetzen: wieder automatisch",
          'pad_wie_osd_setzen("auto")\n                            '
          'self.inp.pad_ausstieg_neu()' in FQ)
    check("Assistent schreibt den Stand fest",
          'pad_wie_osd_setzen("an" if pad_wie_osd_aktiv() else "aus")' in FQ
          and FQ.index('pad_wie_osd_setzen("an" if pad_wie_osd_aktiv()')
          < FQ.index("json.dump({str(k): v for k, v in new_map.items()}"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
