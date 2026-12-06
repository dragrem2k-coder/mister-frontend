#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Pad-Belegung aus MiSTers OSD ("Define joypad buttons") lesen -
Build 395.

NUTZER (MiSTer Pi, ein anderer 8BitDo-Empfaenger): "dort l,r,start,
select nicht funktioniert" und "können wir die komplette define joypad
buttons aus dem osd ins frontend mit übernehmen?"

DER BEFUND AM GERAET: der Empfaenger meldet sich als PlayStation-
Classic-Pad (054c:0cda, hid-generic) mit genau zehn Tasten, 304 bis
313. Select und Start gibt es dort nicht als BTN_SELECT/BTN_START -
der Nutzer hat sie im OSD auf 312/313 gelegt, und genau das sind die
Codes, die das Frontend bisher fuer L2/R2 hielt. Dazu liegt sein OSD
auf Select+Start - beides steckt auch in der Kombination L+R+Select+
Start. Wer sie drueckte, oeffnete also MiSTers OSD.

WAS MiSTer SPEICHERT (gegen den Quelltext von Main_MiSTer geprueft,
input.h, und an der Datei des Nutzers nachgerechnet): je Pad eine
Datei /media/fat/config/inputs/input_<vid>_<pid>_v4.map mit
NUMBUTTONS = 38 Eintraegen zu je 32 Bit (little endian), also genau
152 Bytes. Die Stellen:

     0- 3  rechts, links, runter, hoch      8/9  L, R
     4- 7  A, B, X, Y                      10/11 Select, Start
    21/22  die OSD-Taste(n) am Pad         32/33 L2, R2

Ein Eintrag ist ein Linux-Tastencode (EV_KEY), wenn er kleiner als
KEY_EMU (0x300) ist und keine Merker in den oberen 16 Bit traegt.
Werte ab 0x300 sind Achsen/Hat-Richtungen, Merker (0x10000 ...) sind
Analogangaben - beides wird hier NICHT gedeutet.

Das OSD (osd_combo_event() in input.cpp): Stelle 21 und 22 sind zwei
Tasten, die ZUSAMMEN das OSD oeffnen. Ist 22 leer, gilt 21 allein.
Tragen die unteren 16 Bit von 21 den Merker 0xFFFF, oeffnet Taste 22
das OSD erst nach dem Halten.

NUR LESEN. Die Datei gehoert MiSTer; sie wird nie angelegt, nie
geschrieben. Eine Datei in einem anderen Format (v3, andere Groesse)
wird nicht gedeutet - dann bleibt alles wie bisher.
"""
import os

MAP_ORDNER = "/media/fat/config/inputs"
MAP_EINTRAEGE = 38
MAP_GROESSE = MAP_EINTRAEGE * 4
KEY_EMU = 0x300
OSD_1, OSD_2 = 21, 22
OSD_HALTEN_MERKER = 0xFFFF

# Rolle -> Stelle in der Datei (SYS_BTN_* in Main_MiSTer/input.h)
STELLEN = {
    "a": 4, "b": 5, "x": 6, "y": 7, "l": 8, "r": 9,
    "select": 10, "start": 11, "l2": 32, "r2": 33,
}

# Rolle -> Code, den das Frontend fuer diese Rolle kennt (fe/input.py)
STANDARD = {
    "a": 304, "b": 305, "x": 307, "y": 308, "l": 310, "r": 311,
    "l2": 312, "r2": 313, "select": 314, "start": 315,
}
BTN_SELECT, BTN_START = STANDARD["select"], STANDARD["start"]

# Die Kombination fuer den Ausstieg im Spiel, in dieser Reihenfolge
AUSSTIEG_ROLLEN = ("l", "r", "select", "start")


def datei_name(vid, pid, ordner=None):
    return os.path.join(ordner or MAP_ORDNER,
                        "input_%04x_%04x_v4.map" % (vid & 0xFFFF,
                                                    pid & 0xFFFF))


def _taste(wert):
    """Ein Eintrag als Tastencode - oder None (leer, Achse, Merker).
    Merker liegen ab 0x10000 und damit ohnehin ueber KEY_EMU."""
    if not wert or wert >= KEY_EMU:
        return None
    return wert


def auswerten(roh):
    """Die Bytes einer v4-Datei -> {"tasten": {Rolle: Code},
    "osd": frozenset(Codes), "osd_halten": bool} - oder None, wenn es
    keine v4-Datei mit genau 152 Bytes ist."""
    if not isinstance(roh, (bytes, bytearray)) or len(roh) != MAP_GROESSE:
        return None
    werte = [int.from_bytes(roh[i:i + 4], "little")
             for i in range(0, MAP_GROESSE, 4)]
    tasten = {}
    for rolle, stelle in STELLEN.items():
        code = _taste(werte[stelle])
        if code is not None:
            tasten[rolle] = code
    o1, o2 = werte[OSD_1], werte[OSD_2]
    halten = (o1 & 0xFFFF) == OSD_HALTEN_MERKER
    if halten:
        osd = {_taste(o2)}
    else:
        if not o2:
            o2 = o1
        osd = {_taste(o1), _taste(o2)}
    osd.discard(None)
    return {"tasten": tasten, "osd": frozenset(osd), "osd_halten": halten}


def lesen(vid, pid, ordner=None):
    """Die OSD-Belegung dieses Pads - oder None (keine/fremde Datei)."""
    if vid is None or pid is None:
        return None
    try:
        with open(datei_name(vid, pid, ordner), "rb") as f:
            roh = f.read(MAP_GROESSE + 1)
    except OSError:
        return None
    return auswerten(roh)


def hat_select_start(tasten_faehig):
    """Hat das Pad die ueblichen Select/Start-Codes? None = unbekannt
    (dann wird angenommen: ja - alles bleibt wie bisher)."""
    if tasten_faehig is None:
        return True
    return BTN_SELECT in tasten_faehig and BTN_START in tasten_faehig


def umbelegung(belegung, tasten_faehig):
    """{Code am Pad: Code fuer das Frontend} - nur fuer ein Pad OHNE die
    ueblichen Select/Start-Codes (wie das PlayStation-Classic-Pad).
    Pads, die sie haben (Xbox, Switch, 8BitDo ...), bleiben genau wie
    bisher: leeres Woerterbuch."""
    if not belegung or hat_select_start(tasten_faehig):
        return {}
    raus = {}
    for rolle in ("a", "b", "x", "y", "l", "r", "l2", "r2",
                  "select", "start"):
        code = belegung["tasten"].get(rolle)
        if code is None or code in raus:
            continue
        raus[code] = STANDARD[rolle]
    # Was gleich bleibt, braucht keinen Eintrag
    return {k: v for k, v in raus.items() if k != v}


def ausstieg(belegung, tasten_faehig, grund_satz):
    """(Codes, lang, osd_im_weg) der Kombination fuer dieses Pad - oder
    None (dann gelten die festen Belegungen in fe/input.py).

    grund_satz: die Codes, die ohne OSD-Datei gelten (fuer Pads mit den
    ueblichen Codes die Gamepad-Belegung).

    lang: True, wenn die Kombination eine Taste weniger hat, weil das
    OSD sonst mit aufginge - dann muss sie laenger gehalten werden."""
    codes = None
    if belegung:
        t = belegung["tasten"]
        if all(r in t for r in AUSSTIEG_ROLLEN):
            codes = [t[r] for r in AUSSTIEG_ROLLEN]
        elif hat_select_start(tasten_faehig):
            codes = list(grund_satz)
        if codes is not None and len(set(codes)) != len(codes):
            codes = None
    if codes is not None:
        osd = belegung["osd"]
        if osd and osd <= set(codes):
            # Die Taste, die das OSD voll machen wuerde, faellt weg -
            # bevorzugt Start (die zweite Haelfte von Select+Start)
            weg = t.get("start") if t.get("start") in osd else max(osd)
            codes = [c for c in codes if c != weg]
            return frozenset(codes), True, True
        return frozenset(codes), False, False
    if tasten_faehig is not None and not hat_select_start(tasten_faehig):
        # Ohne OSD-Datei: Pads ohne Select/Start (hid-generic, z. B.
        # PlayStation Classic) melden Taste 7-10 als 310-313 - dort
        # liegen L, R, Select, Start.
        satz = frozenset((310, 311, 312, 313))
        if satz <= tasten_faehig:
            return satz, False, False
    return None


def tasten_text(codes, belegung):
    """"L + R + Select" - die Namen der Rollen in fester Reihenfolge."""
    namen = {"l": "L", "r": "R", "select": "Select", "start": "Start"}
    t = (belegung or {}).get("tasten", {})
    raus = []
    for rolle in AUSSTIEG_ROLLEN:
        code = t.get(rolle, STANDARD[rolle])
        if code in codes:
            raus.append(namen[rolle])
    return " + ".join(raus) if len(raus) == len(codes) else \
        " + ".join(str(c) for c in sorted(codes))
