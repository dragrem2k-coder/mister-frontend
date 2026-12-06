#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Pad-Belegung aus MiSTers OSD, F9 ohne Tastatur, F9 nach der
Rueckkehr (Build 395).

NUTZER (MiSTer Pi, ein anderer 8BitDo-Empfaenger, ohne Tastatur):
"dort l,r,start,select nicht funktioniert, bei der F1 Variante geht es
aber dann bleib ich im osd hängen und Frontend läuft noch Musik" - und
"können wir die komplette define joypad buttons aus dem osd ins
frontend mit übernehmen?" - "alles andere muss aber auch wie sonst
weiter laufen".

Die Daten hier sind ECHT: seine input_054c_0cda_v4.map (152 Bytes) und
die Abschnitte aus seinem /proc/bus/input/devices.

GEPRUEFT WIRD:
  1. auswerten(): seine Datei -> A/B/X/Y, L/R, Select 312, Start 313,
     L2/R2, OSD = Select+Start; andere Groessen (v3, kaputt) -> None;
     "Taste halten" als OSD; Achsen und Merker werden nicht gedeutet.
  2. lesen(): Dateiname input_<vid>_<pid>_v4.map, fehlt -> None; nur
     gelesen (kein Schreiben im Modul).
  3. Geraete-Infos: Tasten aus "B: KEY=" (32-Bit-Woerter), Kennung.
  4. umbelegung(): nur fuer Pads OHNE Select/Start; Xbox/Switch/8BitDo
     mit Select/Start bleiben leer (alles wie bisher).
  5. ausstieg(): seine Datei -> L+R+Select, lang (OSD liegt auf
     Select+Start); OSD auf Home -> alle vier; OSD "halten" auf Start
     -> ohne Start; ohne Datei: PS-Classic-Pad 310-313, sonst None.
  6. Im Frontend: seine Tasten im Menue (Select 312 -> select, Start
     313 -> ok, Kreis 305 -> ok, L2 308 -> favorite ...), andere Pads
     unveraendert; Medientasten-Schnittstelle desselben Pads bekommt
     nichts; Tastatur bekommt keine Kombination.
  7. Im Spiel: L+R+Select 1,0 s -> zurueck; 0,3 s -> noch nicht; ein
     Xbox-Pad ohne Datei weiter nach 0,25 s mit allen vieren.
  8. F9-Ziel: mit Tastatur wie bisher; ohne Tastatur NICHT die
     Medientasten-Schnittstelle, sondern die virtuelle Tastatur;
     unbekannte Faehigkeiten -> genau die alte Wahl; der Schnellstart
     waehlt dasselbe.
  9. Virtuelle Tastatur: wird nie als Eingabe geoeffnet; ohne
     /dev/uinput kein Absturz.
 10. F9 nach der Rueckkehr: Bild sitzt -> kein F9; OSD oben -> F9 nach
     1,5 s; ohne Messung kein F9; ein Core laeuft -> Ende.
 11. Erste Hilfe nennt die Kombination.

Ausfuehren:
    python3 tools/test_osd_belegung.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.input as I                                     # noqa: E402
import fe.osd_belegung as O                              # noqa: E402
import fe.virtuelle_tastatur as V                        # noqa: E402
import fe.problemloeser as PL                            # noqa: E402
import dragend_frontend as DF                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


# Die Datei des Nutzers (input_054c_0cda_v4.map, 6.12.2026)
NUTZER_MAP = bytes.fromhex(
    "0103000000030000030300000203000031010000320100003001000033010000"
    "3601000037010000380100003901000000000000000000000000000000000000"
    "0000000000000000000000000000000000000000380100003901000031013201"
    "0000000000000000000000000000000000000000000000000000000000000000"
    "340100003501000000000000000000000000000000000000")

# Aus seinem /proc/bus/input/devices
B_TASTATUR = '''I: Bus=0003 Vendor=046d Product=4023 Version=0111
N: Name="Logitech Wireless Keyboard PID:4023"
H: Handlers=sysrq kbd leds event3
B: PROP=0
B: EV=12001f
B: KEY=3f 33fff 0 0 0 0 483ffff 17aff32d bfd44446 0 0 1 130ff3 8b17d007 ffff7bfa d941dfff ffbeffdf ffefffff ffffffff fffffffe
B: MSC=10'''
B_PAD = '''I: Bus=0003 Vendor=054c Product=0cda Version=0111
N: Name="Sony Interactive Entertainment Controller"
H: Handlers=js0 event0
B: PROP=0
B: EV=1b
B: KEY=3ff0000 0 0 0 0 0 0 0 0 0
B: ABS=3
B: MSC=10'''
B_CONSUMER = '''I: Bus=0003 Vendor=054c Product=0cda Version=0110
N: Name="Sony Interactive Entertainment Controller Consumer Control"
H: Handlers=kbd event1
B: PROP=0
B: EV=1f
B: KEY=33eff 0 0 0 0 483ffff 17aff32d bfd44446 0 0 1 130c73 b17c000 267bfa d9415fed 9e1680 4400 0 10000002
B: MSC=10'''
B_SYSTEM = '''I: Bus=0003 Vendor=054c Product=0cda Version=0110
N: Name="Sony Interactive Entertainment Controller System Control"
H: Handlers=kbd event2
B: PROP=0
B: EV=13
B: KEY=c000 100000 0 0 0
B: MSC=10'''
B_MISTER = '''I: Bus=0003 Vendor=0000 Product=0000 Version=0004
N: Name="MiSTer virtual input"
H: Handlers=sysrq kbd event5
B: PROP=0
B: EV=3
B: KEY=ffffffff ffffffff ffffffff ffffffff ffffffff ffffffff ffffffff fffffffe'''
B_EIGEN = '''I: Bus=0006 Vendor=1d6b Product=0395 Version=0001
N: Name="Dragend virtuelle Tastatur"
H: Handlers=sysrq kbd event6
B: PROP=0
B: EV=3
B: KEY=ffffffff ffffffff ffffffff ffffffff ffffffff ffffffff ffffffff fffffffe'''

PS_TASTEN = frozenset(range(304, 314))
XBOX_TASTEN = frozenset((304, 305, 307, 308, 310, 311, 314, 315, 316, 317,
                         318))

TMP = tempfile.mkdtemp(prefix="osd395_")
try:
    # -----------------------------------------------------------------
    print("Test 1: die Datei des Nutzers")
    # -----------------------------------------------------------------
    b = O.auswerten(NUTZER_MAP)
    check("152 Bytes = 38 Eintraege", len(NUTZER_MAP) == 152
          and O.MAP_GROESSE == 152)
    check("Rollen wie im OSD belegt", b and b["tasten"] == {
        "a": 305, "b": 306, "x": 304, "y": 307, "l": 310, "r": 311,
        "select": 312, "start": 313, "l2": 308, "r2": 309}, b)
    check("OSD = Select + Start zusammen, kein Halten",
          b["osd"] == frozenset((312, 313)) and b["osd_halten"] is False)
    check("andere Groesse (v3 = 128 Bytes, kaputt, leer): nicht gedeutet",
          O.auswerten(NUTZER_MAP[:128]) is None
          and O.auswerten(NUTZER_MAP + b"\0") is None
          and O.auswerten(b"") is None and O.auswerten(None) is None)
    roh = bytearray(NUTZER_MAP)
    roh[21 * 4:22 * 4] = (0x000AFFFF).to_bytes(4, "little")   # halten
    roh[22 * 4:23 * 4] = (313).to_bytes(4, "little")
    roh[8 * 4:9 * 4] = (0x300).to_bytes(4, "little")          # L = Achse
    roh[9 * 4:10 * 4] = (0x20000 | 5).to_bytes(4, "little")   # R = analog
    h = O.auswerten(bytes(roh))
    check("OSD 'Taste halten': nur Start; Achse/Merker nicht als Taste",
          h["osd"] == frozenset((313,)) and h["osd_halten"] is True
          and "l" not in h["tasten"] and "r" not in h["tasten"], h)
    roh = bytearray(NUTZER_MAP)
    roh[22 * 4:23 * 4] = bytes(4)
    check("zweite OSD-Stelle leer: die erste allein",
          O.auswerten(bytes(roh))["osd"] == frozenset((312,)))

    # -----------------------------------------------------------------
    print()
    print("Test 2: lesen - nur lesen")
    # -----------------------------------------------------------------
    MAPS = os.path.join(TMP, "inputs")
    os.makedirs(MAPS)
    check("Dateiname wie bei MiSTer",
          os.path.basename(O.datei_name(0x054c, 0x0cda))
          == "input_054c_0cda_v4.map"
          and O.MAP_ORDNER == "/media/fat/config/inputs")
    with open(O.datei_name(0x054c, 0x0cda, MAPS), "wb") as f:
        f.write(NUTZER_MAP)
    check("gelesen = ausgewertet", O.lesen(0x054c, 0x0cda, MAPS) == b)
    check("keine Datei / keine Kennung: None",
          O.lesen(0x045e, 0x028e, MAPS) is None
          and O.lesen(None, None, MAPS) is None)
    q = open(O.__file__, encoding="utf-8").read()
    check("das Modul schreibt nie (kein 'w', kein os.replace/remove)",
          '"w' not in q and "'w" not in q and "os.replace" not in q
          and "os.remove" not in q and '"rb"' in q)

    # -----------------------------------------------------------------
    print()
    print("Test 3: was ein Geraet kann")
    # -----------------------------------------------------------------
    check("PS-Classic-Pad: genau die Tasten 304-313",
          I.tasten_aus_block(B_PAD, 32) == PS_TASTEN,
          sorted(I.tasten_aus_block(B_PAD, 32)))
    check("Tastatur hat F9, Medien-Schnittstellen des Pads nicht",
          I.KEY_F9 in I.tasten_aus_block(B_TASTATUR, 32)
          and I.KEY_F9 not in I.tasten_aus_block(B_CONSUMER, 32)
          and I.KEY_F9 not in I.tasten_aus_block(B_SYSTEM, 32)
          and 1 in I.tasten_aus_block(B_CONSUMER, 32))
    check("ohne KEY-Zeile: unbekannt (None)",
          I.tasten_aus_block("N: Name=\"x\"\nB: EV=3") is None)
    check("Kennung", I.kennung_aus_block(B_PAD) == (0x054c, 0x0cda)
          and I.kennung_aus_block("N: x") == (None, None))

    # -----------------------------------------------------------------
    print()
    print("Test 4: umlegen nur, wo Select/Start fehlen")
    # -----------------------------------------------------------------
    um = O.umbelegung(b, PS_TASTEN)
    check("PS-Classic: nach der OSD-Belegung", um == {
        305: 304, 306: 305, 304: 307, 307: 308, 308: 312, 309: 313,
        312: 314, 313: 315}, um)
    check("Pad mit Select/Start (Xbox, Switch, 8BitDo): nichts",
          O.umbelegung(b, XBOX_TASTEN) == {}
          and O.umbelegung(b, None) == {} and O.umbelegung(None,
                                                           PS_TASTEN) == {})

    # -----------------------------------------------------------------
    print()
    print("Test 5: die Kombination je Pad")
    # -----------------------------------------------------------------
    GP = frozenset((310, 311, 314, 315))
    check("seine Datei: L+R+Select, lang - Start fehlt, sonst ginge das "
          "OSD auf", O.ausstieg(b, PS_TASTEN, GP)
          == (frozenset((310, 311, 312)), True, True))
    check("... als Text", O.tasten_text(frozenset((310, 311, 312)), b)
          == "L + R + Select")
    xb = {"tasten": {"l": 310, "r": 311, "select": 314, "start": 315},
          "osd": frozenset((316,)), "osd_halten": False}
    check("OSD auf Home: alle vier, kurz",
          O.ausstieg(xb, XBOX_TASTEN, GP) == (GP, False, False))
    xh = dict(xb, osd=frozenset((315,)), osd_halten=True)
    check("OSD 'Start halten': ohne Start, lang",
          O.ausstieg(xh, XBOX_TASTEN, GP)
          == (frozenset((310, 311, 314)), True, True))
    check("ohne Datei, PS-Classic: 310-313",
          O.ausstieg(None, PS_TASTEN, GP)
          == (frozenset((310, 311, 312, 313)), False, False))
    check("ohne Datei, Xbox / unbekannt: None (feste Belegungen)",
          O.ausstieg(None, XBOX_TASTEN, GP) is None
          and O.ausstieg(None, None, GP) is None)

    # -----------------------------------------------------------------
    print()
    print("Test 6: im Frontend")
    # -----------------------------------------------------------------
    fe = H.make_frontend(page=0)
    inp = fe.inp
    _info_alt = dict(I.GERAETE_INFO)
    # Test 6-9 pruefen Build 395: "Ausstieg am Pad" fest auf
    # L+R+Select+Start (Build 396 stellt das ein, siehe Test 12).
    _pa_alt = I.PAD_AUSSTIEG_FILE
    I.PAD_AUSSTIEG_FILE = os.path.join(TMP, "pad_ausstieg")
    with open(I.PAD_AUSSTIEG_FILE, "w") as f:
        f.write("lrss")

    class Dev(object):
        def __init__(self, pfad, name, kbd, folge=None):
            self.path, self.name, self.is_kbd = pfad, name, kbd
            self.fd = -1
            self.axis, self.axis_state = {}, {}
            self.folge = list(folge or [set()])

        def tasten_jetzt(self):
            H.NOW[0] += 0.1
            if len(self.folge) > 1:
                return self.folge.pop(0)
            return self.folge[0]

        def close(self):
            pass

        def grab(self, on):
            pass

    log = []
    _log = I.LOG
    I.LOG = lambda text: log.append(text)
    try:
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update({
            "/dev/input/event0": {"vid": 0x054c, "pid": 0x0cda,
                                  "tasten": PS_TASTEN},
            "/dev/input/event1": {"vid": 0x054c, "pid": 0x0cda,
                                  "tasten": I.tasten_aus_block(B_CONSUMER, 32)},
            "/dev/input/event3": {"vid": 0x046d, "pid": 0x4023,
                                  "tasten": I.tasten_aus_block(B_TASTATUR, 32)},
            "/dev/input/event7": {"vid": 0x045e, "pid": 0x028e,
                                  "tasten": XBOX_TASTEN}})
        pad = Dev("/dev/input/event0", "Sony Interactive Entertainment "
                  "Controller", False)
        med = Dev("/dev/input/event1", "Sony ... Consumer Control", True)
        tast = Dev("/dev/input/event3", "Logitech Wireless Keyboard", True)
        xbox = Dev("/dev/input/event7", "Xbox 360 Pad", False)
        for d in (pad, med, tast, xbox):
            I.osd_belegung_setzen(d, MAPS)
        check("Pad: Belegung, umgelegt, Ausstieg L+R+Select lang",
              pad.osd_belegung == b and pad.umbelegung == um
              and pad.ausstieg == (frozenset((310, 311, 312)), True, True))
        check("Medientasten-Schnittstelle desselben Pads: nichts",
              med.osd_belegung is None and med.umbelegung == {}
              and med.ausstieg is None)
        check("Tastatur: nichts; Xbox ohne Datei: nichts (wie bisher)",
              tast.ausstieg is None and tast.umbelegung == {}
              and xbox.osd_belegung is None and xbox.umbelegung == {}
              and xbox.ausstieg is None)
        # Eine zweite Schnittstelle desselben Pads mit nur einer
        # Pad-Taste, die in der Datei nicht vorkommt: bekommt nichts
        I.GERAETE_INFO["/dev/input/event9"] = {
            "vid": 0x054c, "pid": 0x0cda, "tasten": frozenset((316,))}
        neben = Dev("/dev/input/event9", "Sony ... Home", False)
        I.osd_belegung_setzen(neben, MAPS)
        check("Schnittstelle ohne eine Taste aus der Datei: nichts",
              neben.osd_belegung is None and neben.umbelegung == {}
              and neben.ausstieg is None)
        # Eine Tastatur, die MiSTer als Pad belegt bekam: im Spiel keine
        # Kombination von der Tastatur (dafuer gibt es F1/Esc)
        with open(O.datei_name(0x046d, 0x4023, MAPS), "wb") as f:
            kb = bytearray(152)
            for stelle, code in ((8, 30), (9, 31), (10, 32), (11, 33)):
                kb[stelle * 4:stelle * 4 + 4] = code.to_bytes(4, "little")
            f.write(bytes(kb))
        tast2 = Dev("/dev/input/event3", "Logitech Wireless Keyboard", True)
        I.osd_belegung_setzen(tast2, MAPS)
        check("Tastatur mit OSD-Belegung: nichts umgelegt, keine "
              "Kombination im Spiel (Buchstaben bleiben Buchstaben)",
              tast2.osd_belegung is None and tast2.umbelegung == {}
              and tast2.ausstieg is None)
        os.remove(O.datei_name(0x046d, 0x4023, MAPS))
        check("ins Log: Datei, umgelegt, Ausstieg",
              any("input_054c_0cda_v4.map" in z and "L + R + Select" in z
                  and "312->314" in z for z in log), log[-3:])

        def taste(dev, code):
            inp._select_down = {}
            inp._select_kombiniert = False
            inp.held = None
            an = inp._translate(dev, I.EV_KEY, code, 1)
            aus = inp._translate(dev, I.EV_KEY, code, 0)
            return an or aus
        check("seine Tasten im Menue: Kreis OK, Kreuz zurueck, Start OK, "
              "Select, L/R blaettern, L2 Favorit",
              [taste(pad, c) for c in (305, 306, 313, 312, 310, 311, 308)]
              == ["ok", "back", "ok", "select", "left", "right",
                  "favorite"],
              [taste(pad, c) for c in (305, 306, 313, 312, 310, 311, 308)])
        check("Xbox-Pad unveraendert (304 OK, 314 Select, 312 Favorit)",
              [taste(xbox, c) for c in (304, 305, 314, 312)]
              == ["ok", "back", "select", "favorite"])
        check("das Umlegen gilt auch fuer den Belegungs-Assistenten",
              I.umgelegt(pad, 312) == 314 and I.umgelegt(xbox, 312) == 312
              and I.umgelegt(object(), 312) == 312)

        # -------------------------------------------------------------
        print()
        print("Test 7: im Spiel")
        # -------------------------------------------------------------
        r_fd, w_fd = os.pipe()
        _cc = I.current_core
        _hid = I._find_keyboard_hidraws
        _glob = I.glob.glob
        I._find_keyboard_hidraws = lambda: []
        I.glob.glob = lambda m: [] if "hidraw" in m else _glob(m)
        inp.rescan = lambda: None
        inp._rescan_takt = lambda: 1e9
        LRS = {310, 311, 312}

        def spielen(dev, folge, kerne):
            kern = list(kerne)
            I.current_core = lambda: kern.pop(0) if len(kern) > 1 \
                else kern[0]
            dev.folge = list(folge)
            dev.fd = r_fd
            inp.devices = {dev.path: dev}
            inp._zustand_fehler = set()
            inp.last_scan = H.NOW[0]
            return inp.wait_game_exit()
        try:
            erg = spielen(pad, [set()] + [LRS] * 14, ["SNES"] * 40
                          + ["MENU"])
            check("L+R+Select 1 s gehalten: zurueck ins Frontend",
                  erg == "pad_combo" and any("ohne die OSD-Taste" in z
                                             for z in log), erg)
            erg = spielen(pad, [set()] + [LRS] * 6 + [set()] * 8,
                          ["SNES"] * 16 + ["MENU"])
            check("0,5 s gehalten: noch nicht (sonst reichen 0,25 s)",
                  erg == "menu", erg)
            erg = spielen(pad, [set()] + [set(GP)] * 6
                          + [set()] * 8, ["SNES"] * 16 + ["MENU"])
            check("die alte Gamepad-Belegung gilt fuer dieses Pad nicht "
                  "mehr (seine eigene ersetzt sie)", erg == "menu", erg)
            erg = spielen(xbox, [set(), set(GP), set(GP), set(GP),
                                 set(GP)], ["SNES"] * 20 + ["MENU"])
            check("Xbox-Pad ohne Datei: wie bisher nach 0,25 s",
                  erg == "pad_combo", erg)
        finally:
            I.current_core = _cc
            I._find_keyboard_hidraws = _hid
            I.glob.glob = _glob
            os.close(r_fd)
            os.close(w_fd)

        # -------------------------------------------------------------
        print()
        print("Test 8: wohin das F9 geht")
        # -------------------------------------------------------------
        mit = [("/dev/input/event0", pad.name, False),
               ("/dev/input/event1", med.name, True),
               ("/dev/input/event3", tast.name, True)]
        check("mit Tastatur: die Tastatur (wie bisher)",
              I.ziel_waehlen(mit) == "/dev/input/event3")
        check("ohne Tastatur: NICHT die Medien-Schnittstelle - keins",
              I.ziel_waehlen(mit[:2]) is None)
        check("Esc kann die Medien-Schnittstelle (fuer andere Tasten "
              "bleibt sie Ziel)", I.ziel_waehlen(mit[:2], 1)
              == "/dev/input/event1")
        unbekannt = [("/dev/input/event40", "Pad", False),
                     ("/dev/input/event41", "Consumer", True)]
        check("Faehigkeiten unbekannt: genau die alte Wahl",
              I.ziel_waehlen(unbekannt) == "/dev/input/event41"
              and I.ziel_waehlen(unbekannt[:1]) == "/dev/input/event40"
              and I.ziel_waehlen([]) is None)
        check("Schnellstart waehlt dasselbe",
              DF.geraet_wie_frontend("/nix", lambda: mit)
              == ("/dev/input/event3", tast.name)
              and DF.geraet_wie_frontend("/nix", lambda: mit[:2])
              == (None, None))
        inp.devices = {"/dev/input/event0": pad, "/dev/input/event1": med}
        gesendet = []
        geschrieben = []
        _senden, _write = V.senden, I.os.write
        V.senden = lambda code, halt=0.05, **k: gesendet.append(code) or True
        I.os.write = lambda fd, b_: geschrieben.append(fd) or len(b_)
        try:
            inp.inject(I.KEY_F9, pause=0)
            check("ohne Tastatur: F9 ueber die virtuelle Tastatur",
                  gesendet == [I.KEY_F9] and geschrieben == []
                  and any("virtuelle Tastatur" in z for z in log))
            tast.fd = 77
            inp.devices["/dev/input/event3"] = tast
            del gesendet[:]
            inp.inject(I.KEY_F9, pause=0)
            check("mit Tastatur: wie bisher in die Tastatur",
                  gesendet == [] and geschrieben == [77, 77])
        finally:
            V.senden, I.os.write = _senden, _write

        # -------------------------------------------------------------
        print()
        print("Test 9: die virtuelle Tastatur")
        # -------------------------------------------------------------
        _open = I.__dict__.get("open")
        inhalt = "\n\n".join((B_TASTATUR, B_PAD, B_CONSUMER, B_MISTER,
                              B_EIGEN))

        class _F(object):
            def read(self):
                return inhalt

        I.open = lambda pfad, *a, **k: _F() if pfad.startswith("/proc/") \
            else open(pfad, *a, **k)
        try:
            liste = I.scan_devices()
        finally:
            if _open is None:
                del I.open
            else:
                I.open = _open
        check("scan_devices: MiSTers und unsere virtuelle nie als Eingabe",
              [p for p, _n, _k in liste] == ["/dev/input/event3",
                                             "/dev/input/event0",
                                             "/dev/input/event1"], liste)
        check("... und merkt sich Kennung und Tasten",
              I.GERAETE_INFO["/dev/input/event0"]["vid"] == 0x054c
              and len(I.GERAETE_INFO["/dev/input/event0"]["tasten"]) >= 10)
        V._fehler_gemeldet = False
        check("ohne /dev/uinput: None, kein Absturz",
              V.holen(os.path.join(TMP, "gibtsnicht")) is None
              and V.vorhanden() is False)
        check("Name des Geraets = was scan_devices auslaesst",
              V.NAME in B_EIGEN and I._EIGENES_VIRTUELLES == V.NAME)
    finally:
        I.LOG = _log
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update(_info_alt)
        I.PAD_AUSSTIEG_FILE = _pa_alt

    # -----------------------------------------------------------------
    print()
    print("Test 10: F9 nach der Rueckkehr")
    # -----------------------------------------------------------------
    fe2 = H.make_frontend(page=0)
    f9 = []
    fe2.inp.inject = lambda code, *a, **k: f9.append(code)
    messung = [None]
    fe2._mister_last = lambda: messung[0]
    fm_log = []
    _flog = fm.LOG
    fm.LOG = lambda text: fm_log.append(text)
    try:
        fe2._f9_wiederholt = len(fe2.F9_WIEDERHOLUNGEN)   # Start vorbei
        fe2._f9_nach_rueckkehr()
        messung[0] = 1.5                       # unser Bild liegt oben
        H.NOW[0] += 2.0
        fe2._konsole_sichern()
        check("Bild sitzt: kein F9, Absicherung beendet",
              f9 == [] and fe2._f9_wiederholt == len(fe2.F9_RUECKKEHR))
        fe2._f9_nach_rueckkehr()
        messung[0] = None
        H.NOW[0] += 5.0
        fe2._konsole_sichern()
        check("ohne Messung: kein F9", f9 == [])
        messung[0] = 100.0                     # MiSTer zeichnet sein OSD
        fe2._f9_nach_rueckkehr()
        H.NOW[0] += 1.0
        fe2._konsole_sichern()
        check("OSD oben, vor 1,5 s: noch nicht", f9 == [])
        H.NOW[0] += 0.6
        fe2._konsole_sichern()
        check("OSD oben, nach 1,5 s: F9 (1/5), im Log",
              f9 == [fm.KEY_F9] and any("nach der Rueckkehr (1/5" in z
                                        for z in fm_log), fm_log[-2:])
        H.NOW[0] += 1.5
        fe2._konsole_sichern()
        check("... und weiter nach Plan (2/5)", len(f9) == 2)
        _cn = fm.CORENAME
        cn = os.path.join(TMP, "CORENAME")
        with open(cn, "w") as f:
            f.write("SNES")
        fm.CORENAME = cn
        try:
            H.NOW[0] += 5.0
            fe2._konsole_sichern()
        finally:
            fm.CORENAME = _cn
        check("ein Core laeuft: Ende, kein F9",
              len(f9) == 2 and fe2._f9_wiederholt == len(fe2.F9_RUECKKEHR))
        q = open(H.FRONTEND_PY, encoding="utf-8").read()
        rk = q.split("self.back_to_frontend(vorzeichnen=True)")[1][:400]
        check("run_core stellt sie nach der Rueckkehr scharf",
              "self._f9_nach_rueckkehr()" in rk)
    finally:
        fm.LOG = _flog

    # -----------------------------------------------------------------
    print()
    print("Test 11: Erste Hilfe")
    # -----------------------------------------------------------------
    from fe.translations import t as _t
    bef = PL.befunde([], _t, wurzel_liste=[], fat=TMP, tracker=False,
                     ausstiege=[("Sony Interactive Entertainment "
                                 "Controller", "L + R + Select")])
    treffer = [x for x in bef if "L + R + Select" in x[1]]
    check("Hinweis mit Pad und Kombination",
          treffer and treffer[0][0] == PL.HINWEIS
          and "Sony Interactive" in treffer[0][2]
          and "Taste halten" in treffer[0][2],
          treffer)
    check("ohne solche Pads: kein Hinweis",
          not [x for x in PL.befunde([], _t, wurzel_liste=[], fat=TMP,
                                     tracker=False)
               if "+ Select" in x[1]])

    # -----------------------------------------------------------------
    print()
    print("Test 12: Ausstieg am Pad - L+R+L2+R2 (Build 396)")
    # -----------------------------------------------------------------
    # NUTZER, mit dem Pruefskript am Geraet: bei L+R+Select (und mit
    # Start) meldet sich der Empfaenger ab ("No such device"), bei
    # L1+R1+L2+R2 kam "[308, 309, 310, 311]" und das Pad blieb.
    check("drei Arten, Vorgabe automatisch",
          O.ARTEN == ("auto", "lrss", "schultern"))
    check("automatisch: PS-Classic-Art -> Schultern, alle anderen wie "
          "bisher", O.art_fuer("auto", PS_TASTEN) == "schultern"
          and O.art_fuer("auto", XBOX_TASTEN) == "lrss"
          and O.art_fuer("auto", None) == "lrss"
          and O.art_fuer("auto", frozenset(range(288, 300))) == "lrss"
          and O.art_fuer("lrss", PS_TASTEN) == "lrss"
          and O.art_fuer("schultern", XBOX_TASTEN) == "schultern")
    SCH = frozenset((308, 309, 310, 311))
    check("seine Datei (OSD auf Select+Start): L+R+L2+R2, kurz",
          O.ausstieg(b, PS_TASTEN, GP, "schultern") == (SCH, False, False))
    roh = bytearray(NUTZER_MAP)
    roh[21 * 4:22 * 4] = (0xFFFF).to_bytes(4, "little")
    roh[22 * 4:23 * 4] = (308).to_bytes(4, "little")
    hl2 = O.auswerten(bytes(roh))
    check("seine zweite Einstellung (OSD: L2 halten): ohne L2, lang",
          O.ausstieg(hl2, PS_TASTEN, GP, "schultern")
          == (frozenset((310, 311, 309)), True, True))
    check("PS-Classic ohne Datei: 310, 311, 308, 309 - Text stimmt",
          O.ausstieg(None, PS_TASTEN, GP, "schultern") == (SCH, False, False)
          and O.tasten_text(SCH, None, PS_TASTEN) == "L + R + L2 + R2"
          and O.tasten_text(SCH, b) == "L + R + L2 + R2")
    check("gewoehnliches Pad ohne Datei: 310-313",
          O.ausstieg(None, XBOX_TASTEN | {312, 313}, GP, "schultern")
          == (frozenset((310, 311, 312, 313)), False, False))

    log12 = []
    _log = I.LOG
    I.LOG = lambda text: log12.append(text)
    _pa_alt = I.PAD_AUSSTIEG_FILE
    I.PAD_AUSSTIEG_FILE = os.path.join(TMP, "pad_ausstieg12")
    try:
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update({
            "/dev/input/event0": {"vid": 0x054c, "pid": 0x0cda,
                                  "tasten": PS_TASTEN},
            "/dev/input/event7": {"vid": 0x045e, "pid": 0x028e,
                                  "tasten": XBOX_TASTEN}})
        pad = Dev("/dev/input/event0", "Sony Interactive Entertainment "
                  "Controller", False)
        xbox = Dev("/dev/input/event7", "Xbox 360 Pad", False)
        xbox.axis = {I.ABS_Z: (0, 255), I.ABS_RZ: (0, 255)}
        for d in (pad, xbox):
            I.osd_belegung_setzen(d, MAPS)
        check("automatisch: sein Pad L+R+L2+R2, das Xbox-Pad wie bisher",
              I.pad_ausstieg_art() == "auto"
              and pad.ausstieg == (SCH, False, False)
              and pad.ausstieg_text == "L + R + L2 + R2"
              and pad.ausstieg_art == "schultern"
              and xbox.ausstieg is None and xbox.ausstieg_art == "lrss")
        check("ins Log", any("Ausstieg L + R + L2 + R2" in z for z in log12),
              log12[-2:])
        check("Einstellung: auto -> L+R+Select+Start -> L+R+L2+R2 -> auto",
              [I.pad_ausstieg_weiter() for _ in range(3)]
              == ["lrss", "schultern", "auto"]
              and not os.path.exists(I.PAD_AUSSTIEG_FILE))
        with open(I.PAD_AUSSTIEG_FILE, "w") as f:
            f.write("quatsch")
        check("Unsinn in der Datei: automatisch",
              I.pad_ausstieg_art() == "auto")
        with open(I.PAD_AUSSTIEG_FILE, "w") as f:
            f.write("schultern")
        inp.devices = {pad.path: pad, xbox.path: xbox}
        inp.pad_ausstieg_neu()
        check("L+R+L2+R2 eingestellt: Xbox-Pad mit Analog-Triggern",
              xbox.ausstieg == (frozenset((310, 311)), False, False)
              and xbox.ausstieg_achsen == frozenset((I.ABS_Z, I.ABS_RZ))
              and xbox.ausstieg_text == "L + R + L2 + R2")
        ohne = Dev("/dev/input/event7", "Xbox 360 Pad", False)
        I.osd_belegung_setzen(ohne, MAPS)
        check("... Pad ohne L2/R2 (weder Taste noch Achse): wie bisher, "
              "mit Hinweis im Log", ohne.ausstieg is None
              and any("geht an diesem Pad nicht" in z for z in log12))

        r_fd, w_fd = os.pipe()
        _cc = I.current_core
        _hid = I._find_keyboard_hidraws
        _glob = I.glob.glob
        I._find_keyboard_hidraws = lambda: []
        I.glob.glob = lambda m: [] if "hidraw" in m else _glob(m)
        inp.rescan = lambda: None
        inp._rescan_takt = lambda: 1e9

        def spielen12(dev, folge, kerne):
            kern = list(kerne)
            I.current_core = lambda: kern.pop(0) if len(kern) > 1 \
                else kern[0]
            dev.folge = list(folge)
            dev.fd = r_fd
            inp.devices = {dev.path: dev}
            inp._zustand_fehler = set()
            inp.last_scan = H.NOW[0]
            return inp.wait_game_exit()
        try:
            erg = spielen12(pad, [set()] + [set(SCH)] * 6,
                            ["SNES"] * 20 + ["MENU"])
            check("im Spiel: L1+R1+L2+R2 kurz gehalten -> zurueck",
                  erg == "pad_combo", erg)
            erg = spielen12(pad, [set()] + [{310, 311, 312}] * 6
                            + [set()] * 6, ["SNES"] * 16 + ["MENU"])
            check("L+R+Select loest nichts mehr aus", erg == "menu", erg)
            trig = [0]
            xbox.achse_jetzt = lambda ax: trig[0]
            erg = spielen12(xbox, [set()] + [{310, 311}] * 6 + [set()] * 6,
                            ["SNES"] * 16 + ["MENU"])
            check("Xbox: L+R ohne Trigger -> nichts", erg == "menu", erg)
            trig[0] = 255
            erg = spielen12(xbox, [set()] + [{310, 311}] * 6,
                            ["SNES"] * 20 + ["MENU"])
            check("Xbox: L+R mit durchgedrueckten Triggern -> zurueck",
                  erg == "pad_combo", erg)
        finally:
            I.current_core = _cc
            I._find_keyboard_hidraws = _hid
            I.glob.glob = _glob
            os.close(r_fd)
            os.close(w_fd)
    finally:
        I.LOG = _log
        I.GERAETE_INFO.clear()
        I.GERAETE_INFO.update(_info_alt)
        I.PAD_AUSSTIEG_FILE = _pa_alt

    import fe.menu as MEN
    mq = open(MEN.__file__, encoding="utf-8").read()
    fq = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("Menue: 'Ausstieg am Pad' unter Eingabe & Sprache, wirkt sofort",
          '(pad_ausstieg_label, "pad_ausstieg", None)' in mq
          and 'elif kind == "pad_ausstieg":' in fq
          and "self.inp.pad_ausstieg_neu()" in fq.split(
              'elif kind == "pad_ausstieg":')[1][:600]
          and _t("sys_pad_ausstieg", _t("sys_pad_ausstieg_schultern"))
          == "Ausstieg am Pad: L+R+L2+R2 -> weiter")
    bef = PL.befunde([], _t, wurzel_liste=[], fat=TMP, tracker=False,
                     ausstiege=[("Sony Pad", "L + R + L2 + R2", "art"),
                                ("Xbox Pad", "L + R + L2 + R2",
                                 "gewaehlt")])
    texte = [x[2] for x in bef if "L2 + R2" in x[1]]
    check("Erste Hilfe: automatisch (mit Grund) und eingestellt",
          len(texte) == 2 and "Schultertasten" in texte[0]
          and "deine Einstellung" in texte[1], texte)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
