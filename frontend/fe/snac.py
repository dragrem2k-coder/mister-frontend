# -*- coding: utf-8 -*-
"""Beta: die Tasten eines SNAC-Pads fuer die Tasten-Anzeige.

Build 481. SNAC-Pads haengen am User-Port des FPGA, Linux sieht sie nie.
Jedes Spiel legt die Tasten aber in seinem Arbeitsspeicher ab, und bei
einigen Cores kommt Linux dort heran. Gelesen wird also, was das Spiel
gelesen hat. Ab Werk aus ("snac_pad" im Stream-Overlay).

WOHER
  Liste    Die RA-Cores lesen auf Wunsch einzelne Bytes. Die Wunschliste
           und die Antworten stehen im gemeinsamen Speicher (0x3D000000).
  Direkt   N64 und Saturn haben ihren Arbeitsspeicher dort, wo Linux ihn
           lesen kann - auch im normalen Core. Es wird nur gelesen.
  Spiegel  Atari 7800: der RA-Core legt eine Kopie hin. Nur gelesen.

DIE LISTE GEHOERT DEM RA-PROGRAMM. Zwei Faelle:
  leer     Keine Erfolge geladen. Dragend benutzt sie allein, mit Nummern
           ab 0x80000000. Die von RA fangen bei 1 an, verwechseln kann er
           sie also nicht. Traegt RA etwas ein, hoert Dragend auf.
  belegt   Dragend haengt seine Adressen mit Abstand dahinter und stellt nur
           die Anzahl hoeher. Adressen und Nummer von RA bleiben, wie sie
           sind, und RA liest nur seine eigenen Plaetze. Zusammen hoechstens
           1024: Bis dahin merkt sich der PSX-Core die Liste.
Mit Hardcore und geladenen Erfolgen bleibt die Anzeige aus.

WO DIE TASTEN STEHEN
  PlayStation und N64: am Muster zu erkennen, das die ueblichen
  Pad-Routinen ablegen. Alle anderen: einmal je Spiel anlernen - Dragend
  sagt, welche Taste zu halten ist, und vergleicht den Speicher.
"""
import array
import json
import mmap
import os
import re
import struct
import threading
import time

BASIS = 0x3D000000
LAENGE = 0x60000
MAGIE = 0x52414348
LISTE = 0x40000 // 4        # Anzahl, Nummer, dann die Adressen
WERTE = 0x48000 // 4        # Nummer, Bild, dann die Werte
WERTE_B = 0x48008
PLATZ = 4096                # mehr nimmt kein Core
KURZ = 1024                 # so viele merkt sich der PSX-Core
ABSTAND = 256               # Luft hinter der Liste von RA, sie waechst
EIGEN = 0x80000000          # ab hier sind es unsere Nummern
RA_CFG = "/media/fat/retroachievements.cfg"
KERN_DATEI = "/tmp/CORENAME"
REST = "/tmp/dragend_snac_rest"

RICHTUNGEN = ("hoch", "runter", "links", "rechts")

# System -> (Zugang, Bereiche, wie gefunden wird). Die Bereiche sind bei
# "liste" die Adressen, unter denen RA den Arbeitsspeicher kennt. Sie
# beginnen immer bei 0, darauf verlaesst sich das Anlernen.
_BIS = lambda ende: ((0, ende),)                            # noqa: E731
KERNE = {
    "PSX": ("liste", _BIS(0x200000), "psx"),
    "SNES": ("liste", _BIS(0x20000), "lernen"),     # zuerst siehe SCHNELL
    "SMW_HACKS": ("liste", _BIS(0x20000), "lernen"),
    "SNES_ALTTP_TRACKER": ("liste", _BIS(0x20000), "lernen"),
    "NES": ("liste", _BIS(0x800), "lernen"),
    "FDS": ("liste", _BIS(0x800), "lernen"),
    "Genesis": ("liste", _BIS(0x10000), "lernen"),
    "MegaCD": ("liste", _BIS(0x10000), "lernen"),
    "S32X": ("liste", _BIS(0x10000), "lernen"),
    "SMS": ("liste", _BIS(0x2000), "lernen"),
    "TGFX16": ("liste", _BIS(0x2000), "lernen"),
    "TGFX16CD": ("liste", _BIS(0x2000), "lernen"),
    "N64": ("direkt", ((0x30000000, 0x800000),), "n64"),
    "Saturn": ("direkt", ((0x30200000, 0x200000),), "lernen"),
    "ATARI7800": ("spiegel", ((0x100, 0x1000),), "lernen"),
}
# Beim ersten Anlernen reicht meist dieser Teil: Dort liegen beim SNES die
# schnell erreichbaren Speicherstellen. Hilft das nicht, kommt alles dran.
SCHNELL = {s: _BIS(0x2000) for s in ("SNES", "SMW_HACKS",
                                     "SNES_ALTTP_TRACKER")}
# Hier gibt es keinen SNAC-Anschluss
OHNE_SNAC = ("NEOGEO", "NEOGEOCD", "GAMEBOY", "GBC", "GBA", "NDS", "GAMEGEAR",
             "MEGADUCK", "VIRTUALBOY", "VirtualBoy")
# Uebernimmt eine neue Liste nur mit neuer Nummer, geht also nicht neben RA
NUR_LEER = ("NES", "FDS")
# Was beim Anlernen gefragt wird, wenn das Aussehen nichts Passendes nennt
TASTEN_7800 = ("a", "b")


class Belegt(Exception):
    """RA hat die Liste uebernommen oder geleert."""


class Verschoben(Exception):
    """RA hat seine Liste geaendert, unsere Anzahl muss neu hinein."""


class Stumm(Exception):
    """Der Core antwortet nicht."""


class Schluss(Exception):
    """Das Spiel ist zu Ende oder jemand hat abgebrochen."""


def kern_name():
    try:
        with open(KERN_DATEI) as f:
            return f.read().strip()
    except OSError:
        return ""


def hardcore_an(datei=None):
    """Liest nur die beiden Hardcore-Zeilen, sonst nichts."""
    try:
        with open(datei or RA_CFG, encoding="latin-1") as f:
            for z in f:
                k, _, v = z.partition("=")
                if k.strip().lower() in ("hardcore", "force_hardcore") \
                        and v.strip()[:1] not in ("", "0"):
                    return True
    except OSError:
        return True             # nicht lesbar: lieber annehmen
    return False


def oeffnen(basis, laenge, schreiben=False):
    fd = os.open("/dev/mem", (os.O_RDWR if schreiben else os.O_RDONLY)
                 | getattr(os, "O_SYNC", 0))
    try:
        return mmap.mmap(fd, laenge, mmap.MAP_SHARED, mmap.PROT_READ | (
            mmap.PROT_WRITE if schreiben else 0), offset=basis)
    finally:
        os.close(fd)


# -- Zugaenge -----------------------------------------------------------------
class Liste(object):
    """Die Wunschliste eines RA-Cores."""
    JE_BILD = 2048          # allein: so viele auf einmal, schont den Core

    def __init__(self, mem, uhr=time.monotonic, schlaf=time.sleep):
        self.b = memoryview(mem).cast("B")
        self.w = self.b.cast("I")
        self.uhr, self.schlaf = uhr, schlaf
        self.anzahl, self.nr = 0, 0     # was im Kopf der Liste stehen muss
        self.adr = ()
        self.start = 0                  # erster Platz von uns, 0 = allein
        self.ab = 0                     # ab dieser Antwort gelten die Werte
        self.neu_gesetzt = 0

    # Kopf
    def da(self):
        return self.w[0] == MAGIE

    def bild(self):
        return self.w[2]

    def antwort(self):
        return self.w[WERTE + 1]

    def beschaeftigt(self):
        return bool((self.w[1] >> 8) & 1)

    def kopf(self):
        return self.w[LISTE], self.w[LISTE + 1]

    def frei(self):
        n, nr = self.kopf()
        return nr >= EIGEN or (n, nr) == (0, 0)

    # allein oder hinter RA
    def allein(self):
        if not self.frei():
            raise Belegt()
        self.start = 0
        self.anzahl, self.nr = self.kopf()

    def dahinter(self, rest=None):
        """Hinter der Liste von RA anfangen. False: kein Platz.
        rest: (Anzahl, Nummer, Anfang), was wir frueher stehen liessen."""
        n, nr = self.kopf()
        if n == 0 or nr == 0 or nr >= EIGEN:
            raise Belegt()
        if rest and tuple(rest[:2]) == (n, nr) and rest[2]:
            self.start = rest[2]
        else:
            self.start = (n + ABSTAND + 7) // 8 * 8
        self.nr, self.anzahl = nr, n
        return self.start <= KURZ - 128

    def hoechstens(self):
        return (KURZ - 4 - self.start) if self.start else self.JE_BILD

    def _pruefen(self):
        n, nr = self.kopf()
        if (n, nr) == (self.anzahl, self.nr):
            return
        # Nach einem Wechsel des Cores steht hier irgendetwas. Nur was wie
        # die naechste Fassung derselben Liste aussieht, wird angefasst.
        if self.start and self.da() and n and 0 <= nr - self.nr <= 600:
            raise Verschoben()
        raise Belegt()

    def _anzahl_setzen(self, n):
        """Nur ueber dem, was RA selbst hat."""
        for _ in range(20):
            ra, nr = self.kopf()
            if not self.da() or not ra or not 0 <= nr - self.nr <= 600:
                raise Belegt()
            if ra != self.anzahl and ra > self.start - 16:
                raise Belegt()          # zu nah herangewachsen: neu anfangen
            self.w[LISTE] = n
            nach = self.w[LISTE + 1]
            self.anzahl, self.nr = n, nach
            if nach == nr:
                return
            if nach != nr + 1:          # anderes Spiel: nie zu wenig lesen
                self.w[LISTE] = PLATZ
                raise Belegt()
        raise Belegt()

    def setzen(self, adressen):
        adressen = list(adressen)
        n = len(adressen)
        if not 0 < n <= self.hoechstens():
            raise ValueError("Anzahl")
        voll = adressen + [adressen[-1]] * (n % 2)
        # Der PSX-Core merkt sich eine Liste an Nummer und Laenge
        if self.start and self.start + len(voll) == self.anzahl:
            voll += [adressen[-1]] * 2
        feld = array.array("I", voll)
        ende = self.uhr() + 0.1
        while self.beschaeftigt() and self.uhr() < ende:
            self.schlaf(0.0003)
        platz = LISTE + 2 + self.start
        if not self.start:
            self._pruefen()
            nr = self.nr + 1 if self.nr >= EIGEN else \
                EIGEN | int(self.uhr() * 1000) & 0x3FFFFFFF
            self.w[platz:platz + len(feld)] = memoryview(feld)
            self._pruefen()
            self.w[LISTE] = len(feld)
            self.w[LISTE + 1] = nr
            self.anzahl, self.nr = len(feld), nr
        else:
            try:
                self._pruefen()
            except Verschoben:
                if self.w[LISTE] > self.start - 16:
                    raise Belegt()
            vorher = self.antwort()
            self.w[platz:platz + len(feld)] = memoryview(feld)
            self._anzahl_setzen(self.start + len(feld))
            sauber = not self.beschaeftigt() and self.antwort() == vorher
            self.ab = (vorher + (1 if sauber else 2)) & 0xFFFFFFFF
        self.adr = tuple(adressen)

    def gilt(self):
        """Gehoeren die Werte, die jetzt da stehen, zu unserer Liste?"""
        self._pruefen()
        if not self.start:
            return self.w[WERTE] == self.nr
        return (self.antwort() - self.ab) & 0xFFFFFFFF < 0x80000000

    def _werte(self):
        n = (len(self.adr) + 7) // 8 * 8
        a = WERTE_B + self.start
        return bytes(self.b[a:a + n])[:len(self.adr)]

    def frage(self, adressen, halt=None, melden=None):
        """Einmal lesen, fuer beliebig viele Adressen."""
        adressen = list(adressen)
        aus, je = bytearray(), self.hoechstens()
        for i in range(0, len(adressen), je):
            for _ in range(20):
                try:
                    self.setzen(adressen[i:i + je])
                    ende = self.uhr() + 2.0
                    while not self.gilt():
                        if halt and halt():
                            raise Schluss()
                        if self.uhr() > ende:
                            raise Stumm()
                        self.schlaf(0.002)
                    w = self._werte()
                    self._pruefen()
                    break
                except Verschoben:
                    self.neu_gesetzt += 1
            else:
                raise Belegt()
            aus += w
            if melden:
                melden(len(aus) / float(len(adressen)))
        return bytes(aus)

    def alles(self, bereiche, halt=None, melden=None):
        return self.frage([a for von, bis in bereiche
                           for a in range(von, bis)], halt, melden)

    # stehende Liste
    def folgen(self, adressen):
        self.setzen(adressen)

    def stand(self):
        """Die Werte der stehenden Liste oder None, wenn gerade keine da
        sind."""
        try:
            if not self.gilt():
                return None
            return self._werte()
        except Verschoben:
            self.neu_gesetzt += 1
            n = self.start + len(self.adr) + len(self.adr) % 2
            self._anzahl_setzen(n)
            self.ab = (self.antwort() + 2) & 0xFFFFFFFF
            return None


class Direkt(object):
    """Arbeitsspeicher, den Linux selbst lesen kann. Adressen zaehlen ab
    dem Anfang des Bereichs, so wie die Bytes dort stehen."""
    HAPPEN = 0x8000

    def __init__(self, mem, uhr=time.monotonic, schlaf=time.sleep):
        self.b = memoryview(mem).cast("B")
        self.uhr, self.schlaf = uhr, schlaf
        self.adr = ()

    def alles(self, bereiche=None, halt=None, melden=None):
        aus, n = bytearray(), len(self.b)
        for i in range(0, n, self.HAPPEN):
            if halt and halt():
                raise Schluss()
            aus += self.b[i:i + self.HAPPEN]
            self.schlaf(0.002)          # die anderen Faeden auch lassen
            if melden:
                melden(min(1.0, (i + self.HAPPEN) / float(n)))
        return bytes(aus)

    def frage(self, adressen, halt=None, melden=None):
        return self._holen(adressen)

    def _holen(self, adressen):
        """In ganzen Worten: Einzelne Bytes sind hier genauso teuer."""
        worte = {}
        aus = bytearray()
        for a in adressen:
            w = a & ~7
            if w not in worte:
                worte[w] = bytes(self.b[w:w + 8])
            aus.append(worte[w][a & 7])
        return bytes(aus)

    def folgen(self, adressen):
        self.adr = tuple(adressen)

    def stand(self):
        return self._holen(self.adr)


# -- Muster -------------------------------------------------------------------
# PlayStation: Bit 0 bis 15 der beiden Tasten-Bytes, gedrueckt = 0
PSX_TASTEN = ("select", "l3", "r3", "start", "hoch", "rechts", "runter",
              "links", "l2", "r2", "l1", "r1", "dreieck", "kreis", "kreuz",
              "quadrat")
PSX_KENNUNG = {0x41: False, 0x73: True, 0x53: True}     # mit Sticks?
# N64: Bit 0 bis 15, gedrueckt = 1
N64_TASTEN = ("c_rechts", "c_links", "c_runter", "c_hoch", "r", "l", "", "",
              "rechts", "links", "runter", "hoch", "start", "z", "b", "a")
N64_KOPF = b"\x01\x04\x01\xff"      # FF 01 04 01, je vier Bytes gedreht


def _zehntel(w):
    w = max(-10, min(10, int(round(w))))
    return 0 if abs(w) < 2 else w


class MusterPSX(object):
    """Status, Kennung, zwei Bytes Tasten, vier Bytes Sticks."""
    BREIT = 8
    WECHSEL = 3             # so viele Bits kippen hoechstens auf einmal

    @staticmethod
    def passt(v):
        # Status 0 ist ueblich. Andere Spiele legen die rohe Antwort ab,
        # dort steht 0xFF.
        if v[0] not in (0, 0xFF) or v[1] not in PSX_KENNUNG:
            return False
        t = ~(v[2] | v[3] << 8) & 0xFFFF
        if bin(t).count("1") > 6:
            return False
        return not (t & 0x50 == 0x50 or t & 0xA0 == 0xA0)

    @staticmethod
    def tasten(v):
        return ~(v[2] | v[3] << 8) & 0xFFFF

    @classmethod
    def lesen(cls, v):
        t = cls.tasten(v)
        stick = [0, 0]
        if PSX_KENNUNG[v[1]]:
            stick = [_zehntel((v[6] - 128) / 12.7),
                     _zehntel((v[7] - 128) / 12.7)]
        return sorted(PSX_TASTEN[i] for i in range(16) if t >> i & 1), stick

    @classmethod
    def suchen(cls, quelle, bereiche, halt, melden):
        """Alle Stellen, die so aussehen. Puffer liegen an geraden Adressen,
        die Kennung also an ungeraden."""
        ende = bereiche[0][1]
        adr = range(1, ende, 2)
        treffer, je = [], quelle.hoechstens()
        for i in range(0, len(adr), je):
            teil = adr[i:i + je]
            w = quelle.frage(teil, halt)
            for m in re.finditer(b"[\x41\x73\x53]", w):
                a = teil[m.start()] - 1
                if a <= ende - cls.BREIT:
                    treffer.append(a)
            melden(min(1.0, (i + je) / float(len(adr))))
        los = {}
        for _ in range(2):      # zweimal: Zufallstreffer fallen heraus
            if not treffer:
                return []
            w = quelle.frage([a + o for a in treffer for o in range(4)], halt)
            vier = {a: w[i * 4:i * 4 + 4] for i, a in enumerate(treffer)}
            treffer = [a for a in treffer if cls.passt(vier[a])]
            los = {a: bin(cls.tasten(vier[a])).count("1") for a in treffer}
        # Vorn, was nach einem Pad ohne gedrueckte Taste aussieht
        return sorted(treffer, key=lambda a: (los[a], a))


class MusterN64(object):
    """Der Auftrag an die Pads, so wie ihn die ueblichen Bibliotheken im
    Speicher halten: FF 01 04 01, dann Tasten und Stick."""
    BREIT = 8
    WECHSEL = 3

    @staticmethod
    def passt(v):
        if bytes(v[:4]) != N64_KOPF:
            return False
        # Vor jeder Abfrage steht dort kurz FF FF FF FF
        return bytes(v[4:8]) == b"\xff\xff\xff\xff" or not v[6] & 0xC0

    @staticmethod
    def tasten(v):
        return v[7] << 8 | v[6]

    @classmethod
    def lesen(cls, v):
        if bytes(v[4:8]) == b"\xff\xff\xff\xff":
            return None
        t = cls.tasten(v)
        x, y = struct.unpack("bb", bytes((v[5], v[4])))
        return (sorted(N64_TASTEN[i] for i in range(16)
                       if t >> i & 1 and N64_TASTEN[i]),
                [_zehntel(x / 8.0), _zehntel(-y / 8.0)])

    @classmethod
    def suchen(cls, quelle, bereiche, halt, melden):
        w = quelle.alles(bereiche, halt, melden)
        return [m.start() for m in re.finditer(re.escape(N64_KOPF), w)
                if m.start() % 4 == 0 and m.start() + 8 <= len(w)
                and cls.passt(w[m.start():m.start() + 8])]


MUSTER = {"psx": MusterPSX, "n64": MusterN64}


class Auswahl(object):
    """Verfolgt die Fundstellen und findet heraus, welche das Pad ist."""

    def __init__(self, muster, stellen, hoechstens):
        self.m = muster
        self.stellen = list(stellen)[:max(1, hoechstens // muster.BREIT)]
        self.alt = {}
        self.gut = dict.fromkeys(self.stellen, 0)
        self.schlecht = dict.fromkeys(self.stellen, 0)
        self.beste = None

    def adressen(self):
        return [a + o for a in self.stellen for o in range(self.m.BREIT)]

    def nimm(self, w):
        """Ein Bild. Gibt die Stelle des Pads zurueck, sobald sie klar
        ist."""
        b = self.m.BREIT
        for i, a in enumerate(self.stellen):
            v = w[i * b:i * b + b]
            alt = self.alt.get(a)
            if v == alt:
                continue
            if not self.m.passt(v):
                self.schlecht[a] += 1
                continue
            self.alt[a] = v
            if alt is None or self.m.lesen(v) is None \
                    or self.m.lesen(alt) is None:
                continue
            n = bin(self.m.tasten(v) ^ self.m.tasten(alt)).count("1")
            if n > self.m.WECHSEL:
                self.schlecht[a] += 3
            elif n:
                self.gut[a] += 1
        g = [a for a in self.stellen
             if self.gut[a] >= 2 and self.gut[a] > self.schlecht[a]]
        self.beste = max(g, key=lambda a: (self.gut[a] - self.schlecht[a],
                                           -a), default=None)
        return self.beste


# -- Anlernen -----------------------------------------------------------------
def _stellen(zahl, laenge):
    """Die gesetzten Bits einer grossen Zahl als [(Byte, Maske)]."""
    roh = zahl.to_bytes(laenge, "little")
    aus = []
    for m in re.finditer(b"[^\0]", roh):
        w = roh[m.start()]
        aus.extend((m.start(), 1 << i) for i in range(8) if w >> i & 1)
        if len(aus) > 200000:
            break
    return aus


def und_oder(bilder):
    """Was in allen Bildern 1 ist und was in wenigstens einem."""
    u = o = None
    for b in bilder:
        z = int.from_bytes(b, "little")
        u, o = (z, z) if u is None else (u & z, o | z)
    return u, o


def vergleichen(ruhe, halten, laenge):
    """ruhe: und_oder() ohne Taste, halten: {Taste: und_oder(), solange sie
    gehalten wird} -> {Taste: [(Byte, Maske, an)]}. Gesucht sind die Bits,
    die genau bei dieser einen Taste anders stehen. In ganzen Zahlen
    gerechnet: Byte fuer Byte dauerte es am MiSTer Minuten."""
    alle = (1 << laenge * 8) - 1
    # Welche Bits stehen in genau einer Gruppe auf 1, welche in genau einer
    # auf 0? Zaehlen bis zwei reicht, jede Gruppe kommt nur einmal dran.
    eins = eins_mehr = null = null_mehr = 0
    for u, o in [ruhe] + list(halten.values()):
        eins_mehr |= eins & o
        eins |= o
        u ^= alle
        null_mehr |= null & u
        null |= u
    eins &= ~eins_mehr
    null &= ~null_mehr
    return {r: [(b, m, 1) for b, m in _stellen(u & eins, laenge)]
            + [(b, m, 0) for b, m in _stellen((o ^ alle) & null, laenge)]
            for r, (u, o) in halten.items()}


def buendeln(funde, fenster=4, nah=16, viele=4000):
    """Die Tasten stehen fast immer dicht beisammen, Zufallstreffer nicht.
    Gibt {Taste: (Byte, Maske, an)} fuer die dichteste Gruppe zurueck."""
    je_ort = {}
    for r, liste in funde.items():
        if len(liste) > viele:
            continue        # Pausenbild: hilft beim Suchen nicht weiter
        for b, m, an in liste:
            je_ort.setdefault((an, b), []).append((r, m))

    def zuteilen(orte):
        zu, weg = {}, set()
        for an, b in orte:
            for r, m in je_ort.get((an, b), ()):
                if r not in zu and (b, m) not in weg:
                    zu[r] = (b, m, an)
                    weg.add((b, m))
        return zu

    beste, wert = {}, None
    for an, b in sorted(je_ort):
        zu = zuteilen([(an, b + i) for i in range(fenster)])
        orte = [v[0] for v in zu.values()]
        w = (len(zu), -(max(orte) - min(orte)))
        if wert is None or w > wert:
            beste, wert = zu, w
    if not beste:
        return {}
    mitte = min(v[0] for v in beste.values())
    belegt = {(b, m) for b, m, _an in beste.values()}
    for r, liste in funde.items():
        if r not in beste:
            g = [v for v in liste if abs(v[0] - mitte) <= nah
                 and v[:2] not in belegt]
            if g:
                beste[r] = min(g, key=lambda v: (abs(v[0] - mitte), v))
                belegt.add(beste[r][:2])
    return beste


def lern_tasten(art, syskey):
    """Welche Tasten gefragt werden: erst die zum Spielen, Start und Select
    zuletzt, denn die halten das Spiel an."""
    rollen = []
    for r in (TASTEN_7800 if syskey == "ATARI7800" else art["tasten"]):
        if r and "+" not in r and r != "coin" and r not in rollen:
            rollen.append(r)
    spaet = [r for r in rollen if r in ("select", "mode", "start", "run",
                                        "pause")]
    return [r for r in rollen if r not in spaet] + list(RICHTUNGEN) + spaet


# -- Ablage -------------------------------------------------------------------
class Ablage(object):
    """Wo die Tasten je Spiel stehen."""
    MERKEN = 1000

    def __init__(self, datei):
        self.datei = datei
        self.sperre = threading.Lock()

    def _alles(self):
        try:
            with open(self.datei, encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def holen(self, spiel):
        e = self._alles().get(spiel)
        try:
            if "stelle" in e:
                return {"stelle": int(e["stelle"])}
            t = {str(r): (int(b), int(m), int(an))
                 for r, (b, m, an) in e["tasten"].items()}
            return {"tasten": t} if t else None
        except (TypeError, ValueError, KeyError, AttributeError):
            return None

    def setzen(self, spiel, eintrag):
        with self.sperre:
            d = self._alles()
            alt = d.pop(spiel, None)
            if eintrag is not None:
                d[spiel] = eintrag
            elif alt is None:
                return
            while len(d) > self.MERKEN:
                del d[next(iter(d))]
            neben = self.datei + ".tmp"
            with open(neben, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
            os.replace(neben, self.datei)


def rest_lesen(datei=None):
    try:
        with open(datei or REST) as f:
            r = tuple(int(x) for x in f.read().split()[:3])
        return r if len(r) == 3 else None
    except (OSError, ValueError):
        return None


def rest_merken(q, datei=None):
    """Was wir hinter RA stehen lassen. Zurueckstellen waere ein Wettlauf
    mit RA, und die paar Adressen stoeren nicht."""
    try:
        with open(datei or REST, "w") as f:
            f.write("%d %d %d" % (q.anzahl, q.nr, q.start))
    except OSError:
        pass


# -- der Faden ----------------------------------------------------------------
class Snac(threading.Thread):
    """Sucht das Pad im Speicher des laufenden Spiels und liest es mit."""
    RUHE = 45.0             # so lange darf RA zum Laden der Erfolge brauchen
    SETZEN = 5.0            # so lange nach dem Laden noch warten
    TAKT = 1.0 / 60
    NOCHMAL = 15.0          # Pause, wenn das Muster nicht zu finden war
    VORLAUF = 1.6           # Zeit zum Umgreifen beim Anlernen
    WEG = 8.0               # so lange unpassend: die Stelle stimmt nicht mehr
    PROBE = 120.0           # so lange auf die ersten Tasten warten

    def __init__(self, chef, art, syskey, spiel, ablage,
                 uhr=time.monotonic, schlaf=None, oeffnen=oeffnen,
                 hardcore=hardcore_an, kern=kern_name):
        threading.Thread.__init__(self, name="SNAC-Anzeige", daemon=True)
        self.chef, self.art, self.syskey = chef, art, syskey
        self.spiel, self.ablage = spiel, ablage
        self.halt = threading.Event()
        self.uhr = uhr
        self.schlaf = schlaf or self._warten
        self._oeffnen, self._hardcore, self._kern = oeffnen, hardcore, kern
        self.zugang, self.bereiche, self.wie = KERNE.get(
            syskey, (None, (), None))
        self.q = None
        self.kern = ""
        self.jetzt = None               # (Rollen, Stick) oder None
        self.phase = None
        self.auftrag = None             # "lernen" oder "vergessen"
        self.abbruch = self.weiter = self.gruendlich = False
        self.anfang = self.uhr()

    # Kleinkram
    def _warten(self, s):
        if self.halt.wait(s):
            raise Schluss()

    def _soll_enden(self):
        return self.halt.is_set() or self.abbruch or not self.gewollt()

    def gewollt(self):
        return self.chef.will("snac_pad") and self.chef.will("show_pad") \
            and bool(self.chef.zuschauer())

    def melden(self, phase, **dazu):
        neu = dict(dazu, phase=phase)
        if neu != self.phase:
            self.phase = neu
            self.chef.senden("snac", neu)

    def _anteil(self, phase, **dazu):
        def m(a):
            self.melden(phase, prozent=int(a * 20) * 5, **dazu)
        return m

    # Knoepfe aus /steuern
    def aktion(self, was):
        if was == "snac_lernen" and self.wie == "lernen":
            self.auftrag = "lernen"
        elif was == "snac_vergessen":
            self.auftrag = "vergessen"
        elif was == "snac_weiter":
            self.weiter = True
        elif was == "snac_stopp":
            self.abbruch = True
        else:
            return False
        return True

    # Zugang
    def _bereit(self):
        """Oeffnet den Speicher. False: hier geht es nicht, die Meldung
        steht schon da."""
        if self.zugang is None:
            self.melden("kein_snac" if self.syskey in OHNE_SNAC
                        else "kein_system")
            return False
        self.kern = self._kern()
        ra = self.kern.upper().startswith("RA_")
        if not ra and self.zugang != "direkt":
            self.melden("kein_ra")
            return False
        if self.zugang == "direkt":
            if ra and self._hardcore():
                self.melden("hardcore_direkt")
                return False
            if self.q is None:
                self.q = Direkt(self._oeffnen(*self.bereiche[0]), self.uhr,
                                self.schlaf)
            return True
        if self.zugang == "spiegel":
            if self._hardcore():
                self.melden("hardcore")
                return False
            mem = self._oeffnen(BASIS, 0x2000)
            if struct.unpack_from("<I", mem, 0)[0] != MAGIE or mem[4] != 2:
                self.melden("stumm")
                return False
            von, laenge = self.bereiche[0]
            self.q = Direkt(memoryview(mem)[von:von + laenge], self.uhr,
                            self.schlaf)
            return True
        return self._liste_bereit()

    def _liste_bereit(self):
        if self.q is None:
            self.q = Liste(self._oeffnen(BASIS, LAENGE, True), self.uhr,
                           self.schlaf)
        q = self.q
        ende = self.uhr() + 30
        while True:             # der Core braucht nach dem Start etwas
            a = q.bild()
            self.schlaf(0.5)
            if q.da() and q.bild() != a:
                break
            if self.uhr() > ende:
                self.melden("stumm")
                return False
        # Auch eigene Reste vom letzten Spiel zaehlen als leer: RA soll erst
        # seine Erfolge laden koennen, bevor hier etwas eingetragen wird.
        ende = self.anfang + self.RUHE
        while q.frei() and self.uhr() < ende:
            self.melden("wartet", rest=int(ende - self.uhr()) // 5 * 5 + 5)
            self.schlaf(0.25)
        if q.frei():
            q.allein()
            return True
        self.melden("wartet", rest=5)
        self.schlaf(self.SETZEN)
        if self._hardcore():
            self.melden("hardcore")
            return False
        if self.syskey in NUR_LEER:
            self.melden("nur_leer")
            return False
        if not q.dahinter(rest_lesen()):
            self.melden("voll")
            return False
        return True

    # Muster
    def _muster(self):
        m = MUSTER[self.wie]
        gemerkt = self.ablage.holen(self.spiel) or {}
        stellen = [gemerkt["stelle"]] if "stelle" in gemerkt else []
        while not self._soll_enden():
            if not stellen:
                stellen = m.suchen(self.q, self.bereiche, self._soll_enden,
                                   self._anteil("sucht"))
            if stellen:
                self._muster_folgen(m, stellen)
                if self.auftrag:
                    return
                self.jetzt = None
            else:
                self.melden("nichts")
                self._pause(self.NOCHMAL)
            stellen = []

    def _pause(self, s):
        ende = self.uhr() + s
        while self.uhr() < ende and not self._soll_enden() \
                and not self.auftrag:
            self.schlaf(0.25)

    def _muster_folgen(self, m, stellen):
        """Kehrt zurueck, wenn die Stelle nicht (mehr) stimmt."""
        hoechstens = self.q.hoechstens() if self.zugang == "liste" else 4000
        w = Auswahl(m, stellen, min(4000, hoechstens))
        self.q.folgen(w.adressen())
        self.melden("drueck")
        ich, seit = None, self.uhr()
        passte = seit
        while not self._soll_enden() and not self.auftrag:
            roh = self.q.stand()
            t = self.uhr()
            if roh is not None:
                b = w.nimm(roh)
                if b is not None and b != ich:
                    ich = b
                    self.ablage.setzen(self.spiel, {"stelle": b})
                    self.melden("da")
                    # nur noch diese eine Stelle, das spart Rechenzeit
                    w = Auswahl(m, [b], m.BREIT)
                    w.gut[b] = 1000
                    self.q.folgen(w.adressen())
                    seit = t
                elif ich is not None:
                    if m.passt(roh[:m.BREIT]):
                        seit = t
                        neu = m.lesen(roh[:m.BREIT])
                        if neu is not None:
                            self.jetzt = neu
                    elif t - seit > self.WEG:
                        return
                elif len(stellen) == 1 and m.passt(roh[:m.BREIT]):
                    passte = t
            if ich is None and (t - seit > self.PROBE or (
                    len(stellen) == 1 and t - passte > 2 * self.WEG)):
                return
            self._kern_pruefen(t)
            self.schlaf(self.TAKT)

    def _kern_pruefen(self, t):
        if t - getattr(self, "_kern_t", 0) >= 1.0:
            self._kern_t = t
            if self._kern() != self.kern:
                raise Belegt()

    # Anlernen
    def _halten(self, rolle, i, n, bereiche, ruhe):
        """Der Speicher, solange eine Taste gehalten wird. None: die Taste
        gibt es an diesem Pad nicht (uebersprungen)."""
        self.weiter = False
        ende = self.uhr() + self.VORLAUF
        self.melden("lernt", taste=rolle, nr=i, von=n, prozent=0)

        def halt():
            return self.weiter or self._soll_enden()
        try:
            while self.uhr() < ende:
                if halt():
                    raise Schluss()
                self.schlaf(0.05)
            m = self._anteil("lernt", taste=rolle, nr=i, von=n)
            erst = self.q.alles(bereiche, halt, lambda a: m(a * 0.9))
            if ruhe is None:
                return [erst, self.q.alles(bereiche, halt)]
            # Nur nachsehen, wo sich etwas getan hat. Noch einmal alles zu
            # lesen dauerte hinter einer Liste von RA viel zu lange.
            wo = [m2.start() for m2 in re.finditer(b"[^\0]", (
                int.from_bytes(erst, "little")
                ^ int.from_bytes(ruhe, "little")).to_bytes(
                    len(erst), "little"))]
            bilder = [erst]
            for _ in range((3 if len(wo) <= 4096 else 1) if wo else 0):
                self.schlaf(0.1)
                w = self.q.frage(wo, halt)
                b = bytearray(erst)
                for j, v in zip(wo, w):
                    b[j] = v
                bilder.append(b)
            m(1.0)
            return bilder
        except Schluss:
            if self._soll_enden() or rolle == "":
                raise
            return None
        finally:
            self.weiter = False

    def _lernen(self):
        """True, wenn die Tasten gefunden sind."""
        rollen = lern_tasten(self.art, self.syskey)
        bereiche = self.bereiche
        if not self.gruendlich:
            bereiche = SCHNELL.get(self.syskey, bereiche)
        n = len(rollen) + 2
        bilder = self._halten("", 1, n, bereiche, None)
        vorn, laenge = bilder[1], len(bilder[0])
        ruhe = und_oder(bilder)
        halten = {}
        for i, r in enumerate(rollen):
            b = self._halten(r, i + 2, n, bereiche, vorn)
            if b is not None:
                halten[r] = und_oder(b)
        u, o = und_oder(self._halten("", n, n, bereiche, vorn))
        self.melden("rechnet")
        zu = buendeln(vergleichen((ruhe[0] & u, ruhe[1] | o), halten, laenge))
        self.chef.log("SNAC: angelernt, %d von %d Tasten"
                      % (len(zu), len(halten)))
        # Zu wenige: Dann ist es Zufall, oder das Spiel macht es anders
        if len(zu) < max(3, (len(halten) + 1) // 3):
            self.gruendlich = True
            return False
        self.ablage.setzen(self.spiel, {
            "tasten": {r: list(v) for r, v in zu.items()}})
        return True

    def _gelernt(self):
        """Mitlesen, was angelernt wurde - oder darauf warten."""
        e = self.ablage.holen(self.spiel) or {}
        zu = e.get("tasten")
        if not zu:
            self.melden("anlernen")
            self._pause(3600.0)
            return
        orte = sorted({b for b, _m, _an in zu.values()})
        platz = {b: i for i, b in enumerate(orte)}
        plan = [(r, platz[b], m, an) for r, (b, m, an) in zu.items()]
        self.q.folgen(orte)
        fehlen = [r for r in lern_tasten(self.art, self.syskey)
                  if r not in zu]
        self.melden("da", fehlen=fehlen)
        while not self._soll_enden() and not self.auftrag:
            roh = self.q.stand()
            if roh is not None:
                self.jetzt = (sorted(r for r, i, m, an in plan
                                     if bool(roh[i] & m) == bool(an)), None)
            self._kern_pruefen(self.uhr())
            self.schlaf(self.TAKT)

    def _runde(self):
        if self.auftrag == "vergessen":
            self.auftrag = None
            self.ablage.setzen(self.spiel, None)
        if not self._bereit():
            self._pause(10.0)
            return
        if self.auftrag == "lernen":
            self.auftrag, self.jetzt = None, None
            if not self._lernen():
                self.melden("lernen_nichts")
                self._pause(3600.0)
                return
        if self.wie == "lernen":
            self._gelernt()
        else:
            self._muster()

    def run(self):
        try:
            while not self.halt.is_set():
                self.abbruch = False
                if not self.gewollt():
                    self.jetzt = None
                    self.melden("aus")
                    self.schlaf(0.5)
                    continue
                try:
                    self._runde()
                except Belegt:
                    # Erfolge geladen oder Spiel gewechselt: von vorn
                    self.jetzt = None
                    self.melden("wartet", rest=5)
                    self.schlaf(3.0)
                except Stumm:
                    self.jetzt = None
                    self.melden("stumm")
                    self.schlaf(3.0)
                except Schluss:
                    self.jetzt = None
                finally:
                    if self.zugang == "liste" and self.q is not None \
                            and self.q.start and self.q.adr:
                        rest_merken(self.q)
                        self.q.start = 0
        except Schluss:
            pass
        except Exception as e:                           # noqa: BLE001
            self.chef.log("SNAC-Anzeige: beendet (%s: %s)"
                          % (type(e).__name__, e))
            self.melden("fehler")
        finally:
            self.jetzt = None


class Herkunft(object):
    """Ist das im Speicher ein SNAC-Pad oder dasselbe Pad, das Linux schon
    zeigt? Ein SNAC-Pad ist es, wenn im Spiel eine Taste kommt und an keinem
    Linux-Pad kurz vorher eine gedrueckt war. Steht das einmal fest, bleibt
    es dabei: Sonst verschwaende das Pad, sobald ein zweiter Spieler am
    Linux-Pad mitdrueckt (Build 482)."""
    NACH = 0.35
    GENUG = 2
    FEST = 6

    def __init__(self):
        self.linux, self.vorher, self.zahl = -9.0, frozenset(), 0

    def pruefen(self, rollen, linux_aktiv, t):
        if linux_aktiv:
            self.linux = t
        neu = frozenset(rollen) - self.vorher
        self.vorher = frozenset(rollen)
        if neu:
            if t - self.linux > self.NACH:
                self.zahl = min(self.zahl + 1, self.FEST)
            elif 0 < self.zahl < self.FEST:
                self.zahl -= 1
        return self.zahl >= self.GENUG
