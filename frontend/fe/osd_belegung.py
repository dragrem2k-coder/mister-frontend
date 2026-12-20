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

# Build 434: die Richtungen (Stelle 0-3) und ihr Code im Frontend
RICHTUNG_STELLEN = {"rechts": 0, "links": 1, "runter": 2, "hoch": 3}
DPAD = {"hoch": 0x220, "runter": 0x221, "links": 0x222, "rechts": 0x223}
# Pseudo-Codes der Analog-Trigger im Frontend (fe/input.py AXIS_L2/R2)
AXIS_L2, AXIS_R2 = -2, -5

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


def _achse(wert):
    """Ein Eintrag als (Achse, Seite) - oder None. Seite 1 = positive
    Seite (MiSTer: KEY_EMU + (Achse << 1) + 1 fuer das Maximum, input.cpp).
    Nur ohne Merker in den oberen 16 Bit."""
    if not wert or wert < KEY_EMU or wert >= KEY_EMU + 0x100:
        return None
    rest = wert - KEY_EMU
    return rest >> 1, rest & 1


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
    # Build 434: Richtungen und L2/R2 - als Taste oder als Achse
    richtung_tasten, richtung_achsen, trigger_achsen = {}, {}, {}
    for rolle, stelle in RICHTUNG_STELLEN.items():
        code = _taste(werte[stelle])
        if code is not None:
            richtung_tasten[rolle] = code
        else:
            achse = _achse(werte[stelle])
            if achse is not None:
                richtung_achsen[rolle] = achse
    for rolle in ("l2", "r2"):
        achse = _achse(werte[STELLEN[rolle]])
        if achse is not None:
            trigger_achsen[rolle] = achse
    o1, o2 = werte[OSD_1], werte[OSD_2]
    halten = (o1 & 0xFFFF) == OSD_HALTEN_MERKER
    if halten:
        osd = {_taste(o2)}
    else:
        if not o2:
            o2 = o1
        osd = {_taste(o1), _taste(o2)}
    osd.discard(None)
    return {"tasten": tasten, "osd": frozenset(osd), "osd_halten": halten,
            "richtung_tasten": richtung_tasten,
            "richtung_achsen": richtung_achsen,
            "trigger_achsen": trigger_achsen}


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


def umbelegung(belegung, tasten_faehig, voll=False):
    """{Code am Pad: Code fuer das Frontend}.

    voll=False (bis Build 433 immer): nur fuer ein Pad OHNE die
    ueblichen Select/Start-Codes (wie das PlayStation-Classic-Pad);
    Pads, die sie haben (Xbox, Switch, 8BitDo ...), bekommen nichts.

    voll=True (Build 434, "Pad-Tasten wie im OSD"): fuer JEDES Pad mit
    OSD-Datei - jede Rolle auf die Taste, die im OSD dafuer steht. Dazu
    Richtungen, die im OSD auf einer TASTE liegen (Arcade-Encoder, Pads
    mit Steuerkreuz als Tasten): auf BTN_DPAD_*."""
    if not belegung:
        return {}
    if not voll and hat_select_start(tasten_faehig):
        return {}
    raus = {}
    for rolle in ("a", "b", "x", "y", "l", "r", "l2", "r2",
                  "select", "start"):
        code = belegung["tasten"].get(rolle)
        if code is None or code in raus:
            continue
        raus[code] = STANDARD[rolle]
    if voll:
        for rolle, code in belegung.get("richtung_tasten", {}).items():
            if code not in raus:
                raus[code] = DPAD[rolle]
    # Was gleich bleibt, braucht keinen Eintrag
    return {k: v for k, v in raus.items() if k != v}


def achsen(belegung):
    """Build 434: ({Achse: (waagerecht, umgekehrt)}, {Achse: (Pseudo-
    Code, Seite)}) - die Achsen, auf denen im OSD die Richtungen und
    L2/R2 liegen. Leer ohne Datei.

    Waagerecht: rechts/links liegen darauf. Umgekehrt: "rechts" (bzw.
    "runter") ist die NEGATIVE Seite. Seite beim Trigger: 1 = gedrueckt
    zur positiven Seite hin (der Normalfall), 0 = zur negativen."""
    if not belegung:
        return {}, {}
    richt = {}
    for rolle, (achse, seite) in belegung.get("richtung_achsen", {}).items():
        waagerecht = rolle in ("rechts", "links")
        positiv = rolle in ("rechts", "runter")
        umgekehrt = (seite == 1) != positiv
        richt.setdefault(achse, (waagerecht, umgekehrt))
    trig = {}
    for rolle, (achse, seite) in belegung.get("trigger_achsen", {}).items():
        if achse in richt or achse in trig:
            continue
        trig[achse] = (AXIS_L2 if rolle == "l2" else AXIS_R2, seite)
    return richt, trig


# BUILD 396: WELCHE KOMBINATION.
#
# NUTZER (MiSTer Pi, 8BitDo-Empfaenger im PlayStation-Classic-Modus):
# mit L + R + Select und mit L + R + Select + Start meldet sich der
# EMPFAENGER selbst ab und neu an - im Pruefskript verschwand das Pad
# nach gut einer Sekunde ("No such device"), im Log tauchte es waehrend
# des Haltens alle paar Sekunden neu auf. In dem Moment gibt es das Pad
# fuer Linux nicht; keine Kombination mit Select kann dort ankommen.
# L1 + R1 + L2 + R2 dagegen: "[308, 309, 310, 311]" vier Abfragen lang,
# das Pad blieb verbunden.
#
#   "lrss"       L + R + Select + Start (wie bisher)
#   "schultern"  L + R + L2 + R2
#   "auto"       schultern fuer Pads der PlayStation-Classic-Art (kein
#                Select/Start-Code, aber die Tasten 308-313 - so meldet
#                hid-generic diese Empfaenger), sonst lrss. Fuer jedes
#                andere Pad also genau wie bisher.
ARTEN = ("auto", "lrss", "schultern")
ROLLEN_JE_ART = {"lrss": ("l", "r", "select", "start"),
                 "schultern": ("l", "r", "l2", "r2")}
PS_ART = frozenset((308, 309, 310, 311, 312, 313))
# Ohne OSD-Datei, PlayStation-Classic-Art: Taste 5-8 = L2, R2, L, R
PS_SCHULTERN = (310, 311, 308, 309)
PS_LRSS = (310, 311, 312, 313)


def ps_artig(tasten_faehig):
    """Ein Pad wie das PlayStation-Classic-Pad: kein Select/Start-Code,
    aber die Tasten 308-313."""
    return (tasten_faehig is not None
            and not hat_select_start(tasten_faehig)
            and PS_ART <= tasten_faehig)


def art_fuer(art, tasten_faehig):
    """Die Art, die fuer dieses Pad gilt ("auto" aufgeloest)."""
    if art in ROLLEN_JE_ART:
        return art
    return "schultern" if ps_artig(tasten_faehig) else "lrss"


def ausstieg(belegung, tasten_faehig, grund_satz, art="lrss"):
    """(Codes, lang, osd_im_weg) der Kombination fuer dieses Pad - oder
    None (dann gelten die festen Belegungen in fe/input.py).

    grund_satz: die Codes, die ohne OSD-Datei gelten (fuer Pads mit den
    ueblichen Codes die Gamepad-Belegung).
    art: "lrss", "schultern" oder "auto" (Build 396, siehe ARTEN).

    lang: True, wenn die Kombination eine Taste weniger hat, weil das
    OSD sonst mit aufginge - dann muss sie laenger gehalten werden."""
    art = art_fuer(art, tasten_faehig)
    rollen = ROLLEN_JE_ART[art]
    t = belegung["tasten"] if belegung else {}
    codes = None
    if belegung and all(r in t for r in rollen):
        codes = [t[r] for r in rollen]
    elif art == "lrss":
        if belegung and hat_select_start(tasten_faehig):
            codes = list(grund_satz)
    elif ps_artig(tasten_faehig):
        codes = list(PS_SCHULTERN)
    elif hat_select_start(tasten_faehig):
        # Ein gewoehnliches Pad: L2/R2 als Taste (312/313) - fehlen sie,
        # setzt fe/input.py die Analog-Trigger ein
        codes = [STANDARD[r] for r in rollen]
    if codes is not None and len(set(codes)) != len(codes):
        codes = None
    if codes is not None:
        osd = belegung["osd"] if belegung else frozenset()
        if osd and osd <= set(codes):
            # Die Taste, die das OSD voll machen wuerde, faellt weg -
            # bevorzugt die letzte der Kombination (Start bzw. R2)
            letzte = t.get(rollen[-1])
            weg = letzte if letzte in osd else max(osd)
            codes = [c for c in codes if c != weg]
            return frozenset(codes), True, True
        return frozenset(codes), False, False
    if art == "lrss" and tasten_faehig is not None \
            and not hat_select_start(tasten_faehig):
        # Ohne OSD-Datei: Pads ohne Select/Start (hid-generic, z. B.
        # PlayStation Classic) melden Taste 7-10 als 310-313 - dort
        # liegen L, R, Select, Start.
        satz = frozenset(PS_LRSS)
        if satz <= tasten_faehig:
            return satz, False, False
    return None


def tasten_text(codes, belegung, tasten_faehig=None):
    """"L + R + Select" - die Namen der Rollen in fester Reihenfolge."""
    namen = {"l": "L", "r": "R", "select": "Select", "start": "Start",
             "l2": "L2", "r2": "R2"}
    rollen_codes = dict(STANDARD)
    if belegung:
        rollen_codes.update(belegung.get("tasten", {}))
    elif ps_artig(tasten_faehig):
        rollen_codes.update(l2=308, r2=309, select=312, start=313)
    raus = []
    for rolle in ("l", "r", "select", "start", "l2", "r2"):
        code = rollen_codes[rolle]
        if code in codes and namen[rolle] not in raus:
            raus.append(namen[rolle])
    return " + ".join(raus) if len(raus) == len(codes) else \
        " + ".join(str(c) for c in sorted(codes))
