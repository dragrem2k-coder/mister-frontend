# -*- coding: utf-8 -*-
"""Für Streamer: Tasten-Anzeige, Timer, Todeszähler und Chat-Abstimmung.

Build 473. Haengt am Stream-Overlay (stream_server.py) und tut ohne es
nichts. Alles ist ab Werk aus, geschaltet wird auf der Einstellseite des
Overlays (/admin), bedient im Browser oder am Handy (/steuern).

TASTEN-ANZEIGE. MiSTer nimmt die Pads im Spiel fuer sich (EVIOCGRAB), ein
anderes Programm bekommt dann keine Ereignisse mehr. Den STAND der Tasten
gibt der Kernel trotzdem heraus (EVIOCGKEY, EVIOCGABS). Gelesen wird nur
das, 60-mal je Sekunde, in einem eigenen Faden mit eigenen Dateigriffen -
und nur, solange ein Spiel laeuft, die Anzeige eingeschaltet ist und
jemand zusieht. Gemessen am Geraet: 3,2 % eines Kerns, 1 bis 18 ms bis zur Meldung.

Welche Taste welche ist, steht in MiSTers eigenen Dateien
(config/inputs/<Core>_input_<vid>_<pid>_v4.map, sonst input_..._v4.map
und die Vorgaben des Cores). NUR LESEN, sie gehoeren MiSTer.

SNAC: die Tasten gehen dort direkt ins FPGA, Linux sieht sie nie. Das Pad
erscheint deshalb erst, wenn wirklich eine Taste kommt. Seit Build 481 kann
fe/snac.py sie bei einigen Cores aus dem Speicher des Spiels lesen (Beta,
eigener Schalter, ab Werk aus).

EINE TASTATUR wird nur angezeigt, wenn sie in MiSTer als Pad belegt ist,
und dann nur die belegten Tasten. Was jemand tippt, geht niemanden an.

CHAT. Twitch laesst jeden ohne Anmeldung mitlesen (Name justinfan...). Es
gibt also keinen Zugang, der auf der Karte liegen muesste. Verbunden ist
Dragend nur, solange abgestimmt wird. Wer wie gestimmt hat, steht nur im
Arbeitsspeicher und ist danach weg.
"""
import fcntl
import html
import json
import os
import random
import re
import socket
import struct
import threading
import time

from fe import input as EINGABE

MAP_ORDNER = "/media/fat/config/inputs"
MISTER_INI = "/media/fat/MiSTer.ini"
KERN_DATEI = "/tmp/CORENAME"
GERAETE = "/proc/bus/input/devices"
KEY_EMU = 0x300
EVIOCGKEY_96 = 0x80604518
EVIOCGABS = 0x80184540
RICHTUNGEN = ("rechts", "links", "runter", "hoch")

# Stelle in input_<vid>_<pid>_v4.map (SYS_BTN_* in Main_MiSTer/input.h)
STELLE = {"A": 4, "B": 5, "X": 6, "Y": 7, "L": 8, "R": 9, "Select": 10,
          "Start": 11, "L2": 32, "R2": 33, "L3": 34, "R3": 35}
# und was ein Pad ohne eigene Datei meldet (Linux-Codes)
OHNE_DATEI = {"A": 305, "B": 304, "X": 308, "Y": 307, "L": 310, "R": 311,
              "Select": 314, "Start": 315, "L2": 312, "R2": 313,
              "L3": 317, "R3": 318}
# Diese Hersteller melden oben und links andersherum
OBEN_307 = (0x057e, 0x054c)

_SNES = "A B X Y L R Select Start"
_MD = ("md", "a b c start mode x y z", "A B R Start Select X Y L",
       "Y B A Start Select L X R")
_NES = ("nes", "a b select start", "A B Select Start", "B Y Select Start")
_SN = ("snes", "a b x y l r select start", _SNES, _SNES)
_SMS = ("sms", "b1 b2 pause", "A B Start", "Y A Start")
_GB = ("gb", "a b select start", "A B Select Start", "A B Select Start")
_NEO = ("neogeo", "a b c d start select coin a+b+c a+b c+d",
        "A B X Y Start Select L R L2 R2", "B A D C Start Select L R L2 R2")
# System -> (Aussehen, Tasten in der Reihenfolge des Cores, ihre Vorgaben
# nach Namen und nach Lage). Quelle: die Zeilen "J1", "jn" und "jp" im
# Quelltext der Cores.
SYSTEME = {
    "NES": _NES, "FDS": _NES, "SNES": _SN, "SMW_HACKS": _SN,
    "SNES_ALTTP_TRACKER": _SN, "Genesis": _MD, "MegaCD": _MD, "S32X": _MD,
    "SMS": _SMS, "GAMEGEAR": _SMS, "GAMEBOY": _GB, "GBC": _GB,
    "MEGADUCK": _GB, "NEOGEO": _NEO, "NEOGEOCD": _NEO,
    "GBA": ("gba", "a b l r select start", "A B L R Select Start",
            "A B L R Select Start"),
    # Build 496: Tasten wie am SNES-Pad. Der Zeiger liegt am rechten Stick,
    # die Taste zum Tippen (Touch) ist dort nicht zu sehen.
    "NDS": _SN,
    "PSX": ("psx", "dreieck kreis kreuz quadrat select start l1 r1 l2 r2 "
                   "l3 r3", "X A B Y Select Start L R L2 R2 L3 R3",
            "X A B Y Select Start L R L2 R2 L3 R3"),
    "TGFX16": ("tg16", "i ii select run iii iv v vi",
               "A B Select Start X Y L R", "A B Select Start L R Y X"),
    "N64": ("n64", "a b start l r z c_hoch c_rechts c_runter c_links",
            "A B Start L R - - - - -", "A B Start L R - - - - -"),
    "Saturn": ("saturn", "a b c start r x y z l",
               "A B R Start R2 X Y L L2", "A B R Start R2 X Y L L2"),
}
MIT_STICK = ("n64", "psx")
ALLGEMEIN = ("pad", "a b x y l r select start", _SNES, _SNES)
# Tasten eines Automaten, die nicht zum Spielen da sind
ARCADE_NEBEN = re.compile(
    r"(?i)^(-|coin.*|start.*|select|service.*|test.*|pause.*|reset.*|tilt"
    r"|.*savestate.*)$")
MRA_KNOEPFE = re.compile(r"<buttons\b([^>]*)>", re.I | re.S)


def mra_tasten(pfad):
    """[(Name, Vorgabe)] aus einer Arcade-Datei - oder []."""
    try:
        with open(pfad, "r", encoding="utf-8", errors="replace") as f:
            m = MRA_KNOEPFE.search(f.read(4 << 20))
    except OSError:
        return []
    if not m:
        return []
    werte = dict((k.lower(), html.unescape(v)) for k, _q, v in
                 re.findall(r"(\w+)\s*=\s*([\"'])(.*?)\2", m.group(1), re.S))
    namen = [n.strip() for n in werte.get("names", "").split(",")]
    vorgaben = iter([v.split("|")[0].strip()
                     for v in werte.get("default", "").split(",")])
    # "-" belegt eine Stelle, hat aber keine Vorgabe (wie in MiSTer)
    return [(n, "" if n in ("-", "") else next(vorgaben, ""))
            for n in namen] if any(namen) else []


def aussehen(syskey, pfad):
    """Welches Pad, welche Tasten: {"look", "tasten": [Rolle ...],
    "namen", "lagen", "titel": {Rolle: Name}, "kern": eigene Datei?}"""
    if str(pfad or "").lower().endswith(".mra"):
        liste = mra_tasten(pfad)
        rollen, titel = [], {}
        for name, _v in liste:
            klein = name.lower()
            if klein.startswith("start"):
                rollen.append("start" if "start" not in rollen else "")
            elif klein.startswith("coin"):
                rollen.append("coin" if "coin" not in rollen else "")
            elif not name or ARCADE_NEBEN.match(name) or len(titel) >= 8:
                rollen.append("")
            else:
                rollen.append("t%d" % len(titel))
                titel[rollen[-1]] = name[:14]
        if titel:
            vorgabe = [v for _n, v in liste]
            return {"look": "arcade", "tasten": rollen, "namen": vorgabe,
                    "lagen": vorgabe, "titel": titel, "kern": True}
    eintrag = SYSTEME.get(syskey)
    look, tasten, namen, lagen = eintrag or ALLGEMEIN
    return {"look": look, "tasten": tasten.split(), "namen": namen.split(),
            "lagen": lagen.split(), "titel": {}, "kern": bool(eintrag)}


# -- Belegung -----------------------------------------------------------------
def _quellen(wert):
    """Ein Eintrag aus einer Datei -> [("t", Code) oder ("a", Achse,
    Seite)]. Er kann zwei Tasten tragen, je 16 Bit."""
    raus = []
    for w in (wert & 0xFFFF, (wert >> 16) & 0xFFFF):
        if not w:
            continue
        q = None
        if w < KEY_EMU:
            q = ("t", w)
        elif w < KEY_EMU + 0x80:
            q = ("a", (w - KEY_EMU) >> 1, w & 1)
        if q and q not in raus:
            raus.append(q)
    return raus


def _map_lesen(name):
    """Die Werte einer Tastendatei - v4 (38 Eintraege) vor v3 (32)."""
    for fassung, groesse in (("v4", 152), ("v3", 128)):
        try:
            with open(os.path.join(MAP_ORDNER, "%s_%s.map"
                                   % (name, fassung)), "rb") as f:
                roh = f.read(groesse + 1)
        except OSError:
            continue
        if len(roh) == groesse:
            return list(struct.unpack("<%dI" % (groesse // 4), roh)) \
                + [0] * (38 - groesse // 4)
    return None


def nach_lage():
    """gamepad_defaults=1 in der MiSTer.ini? Nur gelesen."""
    try:
        with open(MISTER_INI, "r", encoding="latin-1") as f:
            m = re.findall(r"(?mi)^\s*gamepad_defaults\s*=\s*(\d+)",
                           f.read())
    except OSError:
        return False
    return bool(m) and m[0] == "1"


def _achse(haupt, stelle, sonst):
    """(Achse, umgekehrt) eines Sticks aus der Haupt-Datei."""
    w = haupt[stelle] if haupt else 0
    if w != 0xFFFFFFFF and w & 0x20000:     # MAP_FLAG_ANALOG
        return w & 0xFFFF, bool(w & 0x10000)
    return sonst, False


def belegung(vid, pid, kern, art, lage=False):
    """{Rolle: [Quellen]}, dazu "stick": (Achse x, Achse y) und "hand":
    die Tasten fuer die Kuerzel am Pad."""
    kennung = "input_%04x_%04x" % (vid or 0, pid or 0)
    haupt = _map_lesen(kennung)
    eigen = _map_lesen("%s_%s" % (kern, kennung)) \
        if kern and art["kern"] and "/" not in kern else None

    def taste(name):
        if haupt:
            return _quellen(haupt[STELLE[name]]) if name in STELLE else []
        code = OHNE_DATEI.get(name)
        if name in ("X", "Y") and vid in OBEN_307:
            code = OHNE_DATEI["Y" if name == "X" else "X"]
        return [("t", code)] if code else []

    kreuz = {}
    for i, rolle in enumerate(RICHTUNGEN):
        if haupt:
            kreuz[rolle] = _quellen(haupt[i])
        else:
            kreuz[rolle] = [("t", (0x223, 0x222, 0x221, 0x220)[i]),
                            ("a", 16 + i // 2, 1 - i % 2)]
    hand = {r: list(q) for r, q in kreuz.items()}
    hand["select"] = taste("Select")

    raus = {}
    if eigen:
        for i, rolle in enumerate(RICHTUNGEN):
            raus[rolle] = _quellen(eigen[i])
        for i, rolle in enumerate(art["tasten"][:28]):
            for r in rolle.split("+"):
                if r:
                    raus.setdefault(r, []).extend(_quellen(eigen[4 + i]))
    else:
        raus.update(kreuz)
        if art["look"] != "psx":
            for stelle, plus, minus, sonst in ((28, "rechts", "links", 0),
                                               (29, "runter", "hoch", 1)):
                achse, um = _achse(haupt, stelle, sonst)
                raus[plus] = raus[plus] + [("a", achse, 0 if um else 1)]
                raus[minus] = raus[minus] + [("a", achse, 1 if um else 0)]
        for rolle, name in zip(art["tasten"],
                               art["lagen" if lage else "namen"]):
            for r in rolle.split("+"):
                if r:
                    raus.setdefault(r, []).extend(taste(name))
        if art["look"] == "n64":
            for stelle, plus, minus, sonst in (
                    (26, "c_rechts", "c_links", 3),
                    (27, "c_runter", "c_hoch", 4)):
                achse, um = _achse(haupt, stelle, sonst)
                raus[plus] = [("a", achse, 0 if um else 1)]
                raus[minus] = [("a", achse, 1 if um else 0)]
    stick = None
    if art["look"] in MIT_STICK:
        stick = (_achse(haupt, 24, 0)[0], _achse(haupt, 25, 1)[0])
        if art["look"] == "n64":
            # der Stick steht als Stick da, nicht noch einmal als Kreuz
            for rolle in RICHTUNGEN:
                raus[rolle] = [q for q in raus[rolle]
                               if q[0] == "t" or q[1] not in stick]
    return {"rollen": raus, "stick": stick, "hand": hand}


class Pad(object):
    """Ein Geraet, nur zum Nachsehen geoeffnet."""

    def __init__(self, pfad, bel):
        self.pfad = pfad
        self.bel = bel
        self.fd = os.open(pfad, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        self.puffer = bytearray(96)
        self.achsen = []        # (Abfrage, Puffer, Achse, Mitte, Haelfte)
        self.alt = self.ergebnis = None
        noetig = set(bel["stick"] or ())
        for teil in (bel["rollen"], bel["hand"]):
            for quellen in teil.values():
                noetig.update(q[1] for q in quellen if q[0] == "a")
        for a in noetig:
            if 0 <= a < 0x40:
                try:
                    b = bytearray(24)
                    fcntl.ioctl(self.fd, EVIOCGABS + a, b)
                    _w, lo, hi = struct.unpack("6i", b)[:3]
                    if hi > lo:
                        self.achsen.append((EVIOCGABS + a, b, a,
                                            (lo + hi) / 2.0,
                                            (hi - lo) / 2.0))
                except OSError:
                    pass

    def schliessen(self):
        try:
            os.close(self.fd)
        except OSError:
            pass

    def lesen(self):
        """(gedrueckte Rollen, Stick, gedrueckt fuer die Kuerzel)"""
        fcntl.ioctl(self.fd, EVIOCGKEY_96, self.puffer)
        for frage, b, _a, _m, _h in self.achsen:
            fcntl.ioctl(self.fd, frage, b)
        # Meistens hat sich seit dem letzten Mal nichts geruehrt
        neu = b"".join([self.puffer] + [a[1][:4] for a in self.achsen])
        if neu != self.alt:
            self.alt = neu
            self.ergebnis = auswerten(self.bel, self.puffer, {
                a: (struct.unpack_from("i", b)[0] - mitte) / halb
                for _f, b, a, mitte, halb in self.achsen})
        return self.ergebnis


def auswerten(bel, tasten, lage):
    def an(q):
        if q[0] == "t":
            return bool(tasten[q[1] >> 3] & (1 << (q[1] & 7)))
        w = lage.get(q[1], 0.0)
        return w > 0.5 if q[2] else w < -0.5

    rollen = sorted(r for r, qs in bel["rollen"].items()
                    if any(an(q) for q in qs))
    stick = None
    if bel["stick"]:
        # in Zehnteln: ein ruhender Stick zittert, und jede Aenderung
        # geht ueber die Leitung
        stick = [int(round(max(-1.0, min(1.0, lage.get(a, 0.0))) * 10))
                 for a in bel["stick"]]
        stick = [0 if abs(w) < 2 else w for w in stick]
    hand = set(r for r, qs in bel["hand"].items() if any(an(q) for q in qs))
    return rollen, stick, hand


def pads_suchen():
    """[(Pfad, vid, pid)] - was ein Pad ist oder in MiSTer als Pad belegt
    wurde. Eigene Suche: scan_devices() schreibt in Listen, die der
    Eingabe gehoeren."""
    raus = []
    try:
        with open(GERAETE) as f:
            bloecke = f.read().split("\n\n")
    except OSError:
        return raus
    for b in bloecke:
        m = re.search(r"event(\d+)", b)
        if not m or "MiSTer virtual" in b \
                or EINGABE._EIGENES_VIRTUELLES in b \
                or EINGABE.geraet_grund_zum_ueberspringen(b):
            continue
        vid, pid = EINGABE.kennung_aus_block(b)
        tasten = EINGABE.tasten_aus_block(b) or ()
        if any(0x120 <= c < 0x140 for c in tasten) \
                or _map_lesen("input_%04x_%04x" % (vid or 0, pid or 0)):
            raus.append(("/dev/input/event" + m.group(1), vid, pid))
    return raus


class Kuerzel(object):
    """Select halten und eine Richtung dazu: Tod dazu, Tod weg, Timer.

    Gilt erst nach HALTEN Sekunden, damit ein Druck im Spiel nichts
    ausloest, und je Halten nur einmal."""
    HALTEN = 0.6
    WAS = {"hoch": "tod_plus", "runter": "tod_minus",
           "rechts": "timer", "links": "timer_null"}

    def __init__(self):
        self.was, self.seit, self.fertig = None, 0.0, False

    def pruefen(self, hand, t):
        richtung = [r for r in RICHTUNGEN if r in hand]
        was = self.WAS[richtung[0]] \
            if "select" in hand and len(richtung) == 1 else None
        if was != self.was:
            self.was, self.seit, self.fertig = was, t, False
        elif was and not self.fertig and t - self.seit >= self.HALTEN:
            self.fertig = True
            return was
        return None


class Leser(threading.Thread):
    """Sieht waehrend eines Spiels nach, was gedrueckt ist."""
    TAKT = 1.0 / 60
    SUCHEN = 2.0
    HERZ = 1.0          # so oft geht der Stand auch ohne Aenderung hinaus
    PLAETZE = 2

    def __init__(self, chef, art):
        threading.Thread.__init__(self, name="Tasten-Anzeige", daemon=True)
        self.chef, self.art = chef, art
        self.halt = threading.Event()
        self.pads, self.plaetze, self.kurz = {}, [], {}
        self.gesucht, self.marke = 0.0, None
        self.kern = None
        self.snac = self.herkunft = None    # Build 481, setzt Streamer
        self.zuletzt, self.vorher = None, {}    # Build 482, nur_eins()
        self.sticks = {}

    def suchen(self, t):
        self.gesucht = t
        try:
            marke = os.stat("/dev/input").st_mtime_ns
        except OSError:
            marke = None
        try:
            with open(KERN_DATEI) as f:
                kern = f.read().strip()
        except OSError:
            kern = ""
        if marke == self.marke and kern == self.kern and self.pads:
            return
        self.marke, self.kern = marke, kern
        da = {p: (v, i) for p, v, i in pads_suchen()}
        for p in list(self.pads):
            self.pads.pop(p).schliessen()
        lage = nach_lage()
        for p, (v, i) in da.items():
            try:
                self.pads[p] = Pad(p, belegung(v, i, kern, self.art, lage))
            except OSError:
                pass

    def runde(self, t):
        """Einmal nachsehen -> der Stand der Plaetze."""
        stand = {}
        for p, pad in list(self.pads.items()):
            try:
                rollen, stick, hand = pad.lesen()
            except OSError:             # abgezogen
                self.pads.pop(p).schliessen()
                self.marke = None
                continue
            stand[p] = (rollen, stick)
            if (rollen or (stick and any(stick))) and p not in self.plaetze:
                weg = [q for q in self.plaetze if q not in self.pads]
                if weg:                 # dasselbe Pad, neu angemeldet
                    self.plaetze[self.plaetze.index(weg[0])] = p
                elif len(self.plaetze) < self.PLAETZE:
                    self.plaetze.append(p)
            if self.chef.will("pad_kuerzel"):
                was = self.kurz.setdefault(p, Kuerzel()).pruefen(hand, t)
                if was:
                    self.chef.aktion(was)
        raus = []
        for p in self.plaetze:
            rollen, stick = stand.get(p, ([], None))
            raus.append({"t": rollen, "s": stick} if stick
                        else {"t": rollen})
        if self.snac is not None:
            raus = self._mit_snac(raus, stand, t)
        return self.nur_eins(raus, stand)

    def nur_eins(self, raus, stand):
        """Build 482: mit "pad_eins" nur das Pad, auf dem zuletzt etwas Neues
        gedrueckt wurde. Neu, weil sonst ein Stick, der nie ganz in die Mitte
        kommt, das andere Pad verdraengt. Mitgezaehlt wird immer, damit der
        Schalter sofort stimmt."""
        for p, (rollen, stick) in stand.items():
            jetzt = frozenset(rollen) | (
                {"stick"} if stick and any(stick) else frozenset())
            if jetzt - self.vorher.get(p, frozenset()):
                self.zuletzt = p
            self.vorher[p] = jetzt
        if not self.chef.will("pad_eins") or len(raus) < 2:
            return raus
        if self.zuletzt not in stand:
            return raus[:1]
        rollen, stick = stand[self.zuletzt]
        return [{"t": rollen, "s": stick} if stick else {"t": rollen}]

    def _mit_snac(self, raus, stand, t):
        """Build 481: das SNAC-Pad als erstes dazu - aber nur, wenn es nicht
        dasselbe Pad ist, das hier schon steht."""
        if not self.chef.will("snac_pad"):
            return raus
        rollen, stick = self.snac.jetzt or ([], None)
        # Ein Stick zaehlt nur, solange er sich bewegt: Mancher kommt nie
        # ganz in die Mitte (482).
        aktiv = any(r for r, _s in stand.values())
        for p, (_r, s) in stand.items():
            alt = self.sticks.get(p)
            if s and (alt is None or max(abs(a - b) for a, b in
                                         zip(s, alt)) > 1):
                aktiv = aktiv or alt is not None or any(s)
                self.sticks[p] = s
        if not self.herkunft.pruefen(rollen, aktiv, t):
            return raus
        if self.chef.will("pad_kuerzel"):
            was = self.kurz.setdefault("snac", Kuerzel()).pruefen(
                set(rollen), t)
            if was:
                self.chef.aktion(was)
        stand["snac"] = (rollen, stick)
        neu = {"t": rollen, "s": stick} if stick is not None \
            else {"t": rollen}
        return ([neu] + raus)[:self.PLAETZE]

    def run(self):
        letzter, gesendet = None, 0.0
        try:
            while not self.halt.is_set():
                zeigen = self.chef.will("show_pad") and self.chef.zuschauer()
                if not zeigen and not self.chef.will("pad_kuerzel"):
                    self.halt.wait(0.5)
                    continue
                t = time.monotonic()
                if t - self.gesucht >= self.SUCHEN:
                    self.suchen(t)
                stand = self.runde(t)
                # Ein leerer Stand geht nur hinaus, wenn vorher ein Pad da
                # war: Sonst bliebe es mit gedrueckten Tasten stehen (481).
                if zeigen and (stand or letzter) and (
                        stand != letzter or t - gesendet >= self.HERZ):
                    letzter, gesendet = stand, t
                    self.chef.pad_zeigen(self.art, stand)
                self.halt.wait(self.TAKT)
        except Exception as e:                           # noqa: BLE001
            self.chef.log("Tasten-Anzeige: beendet (%s: %s)"
                          % (type(e).__name__, e))
        finally:
            for pad in self.pads.values():
                pad.schliessen()
            self.pads = {}


# -- Chat ---------------------------------------------------------------------
KANAL = re.compile(r"^[a-z0-9_]{2,25}$")
STIMME = re.compile(r"^\s*!?([1-9])[^\w]*$")
ZEILE = re.compile(r"^(?:@\S+ )?:([^!\s]+)!\S+ PRIVMSG #\S+ :(.*)$")


def kanal_name(text):
    """Aus einer Eingabe der Kanalname - auch aus einer ganzen Adresse.
    "" wenn es keiner ist. So kommt nie etwas anderes in den Chat-Befehl."""
    name = str(text or "").strip().lower().rstrip("/").split("/")[-1]
    name = name.lstrip("#@")
    return name if KANAL.match(name) else ""


class Chat(threading.Thread):
    HOST, PORT = "irc.chat.twitch.tv", 6697

    def __init__(self, kanal, stimme, log=lambda *_: None):
        threading.Thread.__init__(self, name="Twitch-Chat", daemon=True)
        self.kanal, self.stimme, self.log = kanal, stimme, log
        self.halt = threading.Event()
        self.verbunden = False
        self.fehler = ""

    def _verbinden(self):
        from fe import netzabruf
        s = socket.create_connection((self.HOST, self.PORT), 8)
        try:
            return netzabruf._ctx().wrap_socket(s, server_hostname=self.HOST)
        except Exception:
            s.close()
            raise

    def zeile(self, text):
        """Eine Zeile vom Server; Rueckgabe: was zu antworten ist."""
        if text.startswith("PING"):
            return "PONG" + text[4:] + "\r\n"
        if " 366 " in text or " JOIN #" in text:
            self.verbunden = True
        m = ZEILE.match(text)
        if m:
            s = STIMME.match(m.group(2))
            if s:
                self.stimme(m.group(1), int(s.group(1)))
        return None

    def run(self):
        while not self.halt.is_set():
            s = None
            try:
                s = self._verbinden()
                s.sendall(("NICK justinfan%d\r\nJOIN #%s\r\n" % (
                    random.randint(10000, 99999), self.kanal)).encode())
                s.settimeout(0.5)
                rest = b""
                while not self.halt.is_set():
                    try:
                        stueck = s.recv(4096)
                    except socket.timeout:
                        continue
                    if not stueck:
                        break
                    zeilen = (rest + stueck).split(b"\r\n")
                    rest = zeilen.pop()[-8192:]
                    for z in zeilen:
                        antwort = self.zeile(z.decode("utf-8", "replace"))
                        if antwort:
                            s.sendall(antwort.encode())
            except Exception as e:                       # noqa: BLE001
                self.fehler = type(e).__name__
                self.log("Chat-Abstimmung: keine Verbindung (%s)"
                         % self.fehler)
            finally:
                if s is not None:
                    try:
                        s.close()
                    except OSError:
                        pass
            self.halt.wait(2.0)


class Abstimmung(object):
    """Eine Abstimmung ueber ein paar Spiele. Jeder hat eine Stimme, die
    letzte zaehlt. Bei Gleichstand wird gelost."""
    FRIST = 12.0            # so lange darf das Verbinden dauern
    ZEIGEN = 4.0            # so lange steht der Sieger

    def __init__(self, chef, spiele, sekunden, chat=Chat,
                 uhr=time.monotonic):
        self.chef, self.spiele, self.uhr = chef, spiele, uhr
        self.dauer = float(sekunden)
        self.sperre = threading.Lock()
        self.wahl = {}
        self.phase, self.sieger = "verbindet", None
        self.seit = uhr()
        self.pid = os.getpid()
        self.gemeldet = None
        self.chat = chat(chef.kanal(), self.stimme, chef.log)
        self.chat.start()

    def stimme(self, wer, nummer):
        if self.phase == "laeuft" and 1 <= nummer <= len(self.spiele):
            with self.sperre:
                self.wahl[wer] = nummer - 1

    def stimmen(self):
        with self.sperre:
            werte = list(self.wahl.values())
        return [werte.count(i) for i in range(len(self.spiele))]

    def rest(self):
        if self.phase != "laeuft":
            return 0
        return max(0, int(self.dauer - (self.uhr() - self.seit) + 0.999))

    def stand(self):
        z = self.stimmen()
        return {"phase": self.phase, "rest": self.rest(), "stimmen": z,
                "anzahl": sum(z), "sieger": self.sieger}

    def weiter(self):
        """Ein Schritt. True, sobald der Bildschirm fertig ist."""
        t = self.uhr()
        if self.phase == "verbindet":
            if self.chat.verbunden:
                self.phase, self.seit = "laeuft", t
            elif t - self.seit > self.FRIST:
                self.phase, self.seit = "fehler", t
        elif self.phase == "laeuft" and t - self.seit >= self.dauer:
            self.chat.halt.set()
            z = self.stimmen()
            if any(z):
                self.sieger = random.choice(
                    [i for i, n in enumerate(z) if n == max(z)])
            self.phase, self.seit = "ende", t
            self.chef.log("Chat-Abstimmung: %s Stimmen, Platz %s"
                          % (z, "-" if self.sieger is None
                             else self.sieger + 1))
        self.melden()
        return self.phase in ("ende", "fehler") \
            and t - self.seit >= self.ZEIGEN

    def melden(self):
        s = self.stand()
        if s != self.gemeldet:
            self.gemeldet = s
            self.chef.senden("wahl", dict(
                s, spiele=self.spiele, text=self.chef.t("wahl_overlay")))

    def beenden(self):
        self.chat.halt.set()
        self.chef.senden("wahl", None)


# -- alles zusammen -----------------------------------------------------------
class Streamer(object):
    """Zwischen Dragend und dem Overlay."""
    MERKEN = 500            # so viele Spiele behaelt der Todeszaehler

    def __init__(self, server, datei, log=lambda *_: None,
                 t=lambda s, *a: s, uhr=time.monotonic):
        self.server, self.datei, self.log = server, datei, log
        self.t, self.uhr = t, uhr
        self.sperre = threading.RLock()
        self.tode, self.spiel, self.titel = {}, "", ""
        self.ms, self.seit = 0.0, None
        self.leser = self.snac = None
        self._laden()
        server.bediener = self.aktion
        server.frisch["zaehler"] = self.stand
        self.zaehler_zeigen()

    # Einstellungen und Leitung
    def will(self, was):
        return self.server.einstellung(was) is True

    def zuschauer(self):
        return self.server.zuschauer()

    def senden(self, was, daten):
        self.server.senden(was, daten)

    def kanal(self):
        return kanal_name(self.server.einstellung("twitch_kanal"))

    def pad_zeigen(self, art, stand):
        self.senden("pad", {"look": art["look"], "titel": art["titel"],
                            "p": stand})

    # Datei
    def _laden(self):
        try:
            with open(self.datei, encoding="utf-8") as f:
                d = json.load(f)
            self.tode = {str(k): int(v) for k, v in d["tode"].items()}
            self.spiel = str(d.get("spiel") or "")
            self.titel = str(d.get("titel") or "")
            self.ms = max(0.0, float(d.get("ms") or 0))
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            pass

    def _sichern(self):
        try:
            neben = self.datei + ".tmp"
            with open(neben, "w", encoding="utf-8") as f:
                json.dump({"tode": self.tode, "spiel": self.spiel,
                           "titel": self.titel,
                           "ms": int(self.zeit())}, f, ensure_ascii=False)
            os.replace(neben, self.datei)
        except OSError as e:
            self.log("Zaehler: nicht gesichert (%s)" % e)

    # Timer und Todeszaehler
    def zeit(self):
        return self.ms + ((self.uhr() - self.seit) * 1000
                          if self.seit is not None else 0)

    def _timer(self, an):
        if an and self.seit is None:
            self.seit = self.uhr()
        elif not an and self.seit is not None:
            self.ms, self.seit = self.zeit(), None

    def stand(self):
        with self.sperre:
            return {"tode": self.tode.get(self.spiel, 0),
                    "laeuft": self.seit is not None,
                    "ms": int(self.zeit()), "titel": self.titel,
                    "wort": self.t("zaehler_tode")}

    def zaehler_zeigen(self):
        self.senden("zaehler", self.stand())

    def aktion(self, was):
        """Aus dem Browser oder vom Pad. False: gibt es nicht."""
        if was.startswith("snac_"):         # Build 481
            return self.snac is not None and self.snac.aktion(was)
        with self.sperre:
            n = self.tode.get(self.spiel, 0)
            if was in ("tod_plus", "tod_minus", "tod_null"):
                neu = {"tod_plus": min(n + 1, 99999),
                       "tod_minus": max(n - 1, 0), "tod_null": 0}[was]
                self.tode.pop(self.spiel, None)
                if neu:
                    self.tode[self.spiel] = neu
                while len(self.tode) > self.MERKEN:
                    del self.tode[next(iter(self.tode))]
            elif was == "timer":
                self._timer(self.seit is None)
            elif was == "timer_null":
                self.ms = 0.0
                if self.seit is not None:
                    self.seit = self.uhr()
            else:
                return False
            self._sichern()
            self.zaehler_zeigen()
            return True

    # Spiel
    def spiel_beginnt(self, titel, syskey, pfad):
        with self.sperre:
            neu = "%s|%s" % (syskey or "", titel or "")
            if self.server.einstellung("timer_art") == "spiel":
                if neu != self.spiel:
                    self._timer(False)
                    self.ms = 0.0
                self._timer(True)
            self.spiel, self.titel = neu, titel or ""
            self._sichern()
            self.zaehler_zeigen()
        self._leser_weg()
        art = aussehen(syskey, pfad)
        self.leser = Leser(self, art)
        self._snac_dazu(art, syskey, neu)
        self.leser.start()

    def _snac_dazu(self, art, syskey, spiel):
        """Build 481 (Beta): fe/snac.py laeuft neben dem Leser her. Geht
        dort etwas schief, bleibt die uebrige Anzeige, wie sie ist."""
        try:
            from fe import snac
            self.snac = snac.Snac(self, art, syskey, spiel, snac.Ablage(
                os.path.join(os.path.dirname(self.datei),
                             "stream_snac.json")))
            self.leser.herkunft = snac.Herkunft()
            self.leser.snac = self.snac
            self.snac.start()
        except Exception as e:                           # noqa: BLE001
            self.snac = self.leser.snac = None
            self.log("SNAC-Anzeige: nicht da (%s: %s)"
                     % (type(e).__name__, e))

    def spiel_endet(self):
        self._leser_weg()
        self.senden("pad", None)
        self.senden("snac", None)
        with self.sperre:
            if self.server.einstellung("timer_art") == "spiel":
                self._timer(False)
            self._sichern()
            self.zaehler_zeigen()

    def _leser_weg(self):
        if self.leser is not None:
            self.leser.halt.set()
            if self.snac is not None:
                self.snac.halt.set()
            self.leser.join(1.0)
            self.leser = None
        if self.snac is not None:
            self.snac.halt.set()
            self.snac.join(1.0)
            self.snac = None

    def abstimmen(self, spiele):
        try:
            sek = int(self.server.einstellung("wahl_sekunden"))
        except (TypeError, ValueError):
            sek = 60
        return Abstimmung(self, spiele, max(10, min(300, sek)))
