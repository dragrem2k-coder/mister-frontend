#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 481 (Beta): Tasten eines SNAC-Pads aus dem Speicher des Spiels.

Ein nachgebauter RA-Core liest die Wunschliste wie das Original: jedes Bild,
mit gemerkter kurzer Liste (PSX) oder nur bei neuer Nummer (NES). Die Zeit
ist nachgestellt, schlafen treibt den Core voran.

  1  leere Liste: richtig gelesen, sofort weg, wenn RA etwas eintraegt
  2  RA aendert seine Liste an jeder Stelle: Er sieht nie etwas Falsches
  3  dauernde Aenderungen, Spielwechsel mittendrin
  4  PlayStation: finden, mitlesen, merken, mit und ohne Erfolge
  5  wann nichts eingetragen wird: Hardcore, normaler Core, voll, NES
  6  Anlernen: SNES, Mega Drive hinter RA, NES, Saturn, Atari 7800
  7  N64 von selbst
  8  Anzeige: SNAC-Pad oder dasselbe Pad ueber USB?
  9  Ablage, Hardcore-Zeilen, Knoepfe
 10  Seiten: jede Meldung hat einen Text in beiden Sprachen
"""
import json
import os
import random
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import _harness as H                                        # noqa: E402
fm = H.fm
from fe import snac as M                                    # noqa: E402
from fe import streamer as ST                               # noqa: E402
import stream_server as SRV                                 # noqa: E402

fails = []
NUR = {int(x) for x in sys.argv[1:]}        # "4 5": nur diese Abschnitte


def dran(n):
    return not NUR or n in NUR


TMP = tempfile.mkdtemp()
M.REST = os.path.join(TMP, "rest")
RAM = 0x200000


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def lies(*t):
    with open(os.path.join(REPO, *t), encoding="utf-8") as f:
        return f.read()


class Uhr(object):
    """Nachgestellte Zeit. spiel(t, ram) laeuft einmal je Bild."""

    def __init__(self, ram, spiel=None):
        self.ram, self.spiel = ram, spiel
        self.t, self.naechst, self.ende = 0.0, 0.0167, 1e9
        self.halt = lambda: None

    def uhr(self):
        return self.t

    def schlaf(self, d):
        while d > 0.0012:
            self.schritt(0.001)
            d -= 0.001
        self.schritt(d)
        if self.t > self.ende:
            self.halt()             # das Spiel ist zu Ende
            raise M.Schluss()

    def schritt(self, d):
        self.t += d
        if self.t >= self.naechst:
            self.naechst = max(self.naechst + 0.0167, self.t)
            self.bild()

    def bild(self):
        if self.spiel:
            self.spiel(self.t, self.ram)


class Core(Uhr):
    """RA-Core mit Wunschliste."""

    def __init__(self, ram, spiel=None, art="psx"):
        Uhr.__init__(self, ram, spiel)
        self.mem = bytearray(M.LAENGE)
        self.w = memoryview(self.mem).cast("I")
        self.w[0], self.w[1], self.w[2] = M.MAGIE, 0x02000000, 5
        self.art, self.n, self.lauf = art, 5, None
        self.cache, self.tot = (None, 0, ()), False
        self.ra_bei = None

    def ra_traegt_ein(self, n=300):
        for i in range(n):
            self.w[M.LISTE + 2 + i] = 1000 + i
        self.w[M.LISTE], self.w[M.LISTE + 1] = n, 1

    def schritt(self, d):
        if self.ra_bei and self.t >= self.ra_bei:
            self.ra_bei = None
            self.ra_traegt_ein()
        if self.lauf and self.t >= self.lauf[0]:
            self.fertig()
        Uhr.schritt(self, d)

    def bild(self):
        Uhr.bild(self)
        if self.lauf or self.tot:
            return
        self.w[1] = 0x02000100
        n, nr = self.w[M.LISTE], self.w[M.LISTE + 1]
        if self.art == "nes" and nr == self.cache[0] \
                or self.art == "psx" and (nr, n) == self.cache[:2]:
            a = self.cache[2]
        else:
            n = min(n, 4096)
            a = tuple(self.w[M.LISTE + 2:M.LISTE + 2 + n])
            self.cache = (nr, n, a) if self.art == "nes" or n <= 1024 \
                else (None, 0, ())
        self.lauf = (self.t + 0.001 + len(a) * 1e-6, a, nr)

    def fertig(self):
        _t, a, nr = self.lauf
        self.lauf = None
        g = len(self.ram)
        self.mem[M.WERTE_B:M.WERTE_B + len(a)] = bytes(
            self.ram[x] if x < g else 0 for x in a)
        self.n += 1
        self.w[M.WERTE], self.w[M.WERTE + 1] = nr, self.n
        self.w[1], self.w[2] = 0x02000000, self.n


class Worte(object):
    """Speicherworte; vor jedem Zugriff darf RA einen Teilschritt machen."""

    def __init__(self, c):
        self.c = c

    def __getitem__(self, i):
        self.c.zugriff()
        return self.c.w[i]

    def __setitem__(self, i, v):
        self.c.zugriff()
        self.c.w[i] = v


class RA(Core):
    """Dazu das RA-Programm. Es schreibt erst die Adressen, dann die Anzahl,
    dann die Nummer - und merkt, wenn der Core seine Liste falsch las."""

    def __init__(self, ram, n=91, plan=None, spiel=None, umladen=None,
                 wachs=5, art="psx"):
        Core.__init__(self, ram, spiel, art)
        self.r = random.Random(7)
        self.nr, self.listen, self.teile = 4, {}, []
        self.z = self.gelesen = self.zahl = 0
        self.plan = plan or (lambda z, t: False)
        self.fehler, self.umladen, self.wachs = [], umladen, wachs
        self.zuletzt = self.spaet = 0
        self.liste = sorted(self.r.sample(range(len(ram)), n))
        self.neu()
        self.rest()

    def neu(self):
        self.nr += 1
        self.zahl += 1
        liste, nr = list(self.liste), self.nr
        self.listen[nr] = liste

        def a():
            for i, x in enumerate(liste):
                self.w[M.LISTE + 2 + i] = x

        def b():
            self.w[M.LISTE] = len(liste)

        def c():
            self.w[M.LISTE + 1] = nr
        self.teile = [a, b, c]

    def rest(self):
        while self.teile:
            self.teile.pop(0)()

    def laden(self):
        self.spaet = 0
        self.liste = sorted(self.r.sample(range(len(self.ram)), 1500))
        self.neu()

    def zugriff(self):
        self.z += 1
        if self.teile:
            self.teile.pop(0)()
        elif self.spaet and self.t >= self.spaet:
            self.abz -= 1
            if self.abz < 0:
                self.laden()
                self.teile.pop(0)()
        elif self.umladen and self.z == self.umladen:
            for i in range(M.LISTE, M.LAENGE // 4):
                self.w[i] = 0
            self.spaet, self.abz = self.t + 0.02, self.r.randrange(12)
        elif self.plan(self.z, self.t) and not self.lauf and self.n > 5 \
                and self.w[M.WERTE] == self.nr \
                and self.t - self.zuletzt < 0.007:
            if len(self.liste) > 100 and self.r.random() < .3:
                self.liste = sorted(set(self.liste[::2]
                                        + self.liste[1:80:2]))
            else:
                self.liste = sorted(set(self.liste + [
                    self.r.randrange(len(self.ram))
                    for _ in range(self.wachs)]))
            self.neu()
            self.teile.pop(0)()

    def schritt(self, d):
        self.rest()
        Core.schritt(self, d)

    def fertig(self):
        _t, a, nr = self.lauf
        Core.fertig(self)
        self.zuletzt = self.t
        if nr in self.listen:
            self.gelesen += 1
            soll = self.listen[nr]
            if list(a[:len(soll)]) != soll:
                self.fehler.append((nr, len(a), len(soll), self.z))


LISTE_ECHT = M.Liste


def liste(c, hart=True):
    q = LISTE_ECHT(c.mem, c.uhr, c.schlaf)
    if hart and isinstance(c, RA):
        q.w = Worte(c)
    return q


def zufall(saat, n=RAM):
    return bytearray(random.Random(saat).randbytes(n))


R = zufall(1)
r = random.Random(5)
schlecht = falsch = zahl = ab = 0


# -- ganzer Ablauf ------------------------------------------------------------
class Chef(object):
    """Steht fuer Streamer. Der Spieler haelt beim Anlernen, was gesagt
    wird."""

    def __init__(self):
        self.an = {"show_pad": True, "snac_pad": True, "pad_kuerzel": False}
        self.phasen, self.halten, self.zeilen = [], "", []
        self.wer = 1

    def will(self, was):
        return self.an.get(was, False)

    def zuschauer(self):
        return self.wer

    def senden(self, was, d):
        assert was == "snac"
        self.phasen.append(d)
        self.halten = d.get("taste", "") if d["phase"] == "lernt" else ""

    def log(self, z):
        self.zeilen.append(z)

    def namen(self):
        raus = []
        for d in self.phasen:
            if not raus or raus[-1] != d["phase"]:
                raus.append(d["phase"])
        return raus


def lauf(syskey, c, dauer, chef=None, hart=False, kern=None, ablage=None,
         start=None, spiel="spiel", waehrend=None):
    chef = chef or Chef()
    geschrieben = []

    def oeffnen(basis, laenge, schreiben=False):
        if basis == M.BASIS:
            geschrieben.append(schreiben)
            return c.mem
        return memoryview(c.ram)
    s = M.Snac(chef, ST.aussehen(syskey, ""), syskey, spiel,
               ablage or M.Ablage(tempfile.mktemp(dir=TMP)), uhr=c.uhr,
               schlaf=c.schlaf, oeffnen=oeffnen, hardcore=lambda: hart,
               kern=lambda: kern or "RA_" + syskey)
    if start is not None:
        s.anfang = start
    c.ende, c.halt = c.t + dauer, s.halt.set
    s.verlauf = []
    alt = c.schritt

    def schritt(d):
        alt(d)
        if s.jetzt is not None and (not s.verlauf
                                    or s.verlauf[-1][1] != s.jetzt):
            s.verlauf.append((c.t, s.jetzt))
        if waehrend:
            waehrend(s, c)
    c.schritt = schritt
    s.run()
    c.schritt = alt
    s.chef, s.geschrieben = chef, geschrieben
    s.gesehen = [tuple(j[0]) for _t, j in s.verlauf]
    return s


PAD = 0x054304
FOLGE = [(0.0, ()), (.5, ("kreuz",)), (.8, ()), (1.2, ("hoch",)),
         (1.6, ("hoch", "kreuz")), (2.0, ())]


def psx(pad, kopf=b"\0\x41", immer=True):
    """Das Spiel legt den Puffer jedes Bild neu ab."""
    def f(t, ram):
        tt = t % 2.5
        an = [w for z, w in FOLGE if tt >= z][-1]
        bits = 0xFFFF
        for k in an:
            bits &= ~(1 << M.PSX_TASTEN.index(k))
        ram[pad:pad + 8] = kopf + bytes((bits & 255, bits >> 8, 0x80, 0x80,
                                         0x80, int(t * 60) % 3 + 0x7F))
    return f


def psx_ram(saat):
    b = zufall(saat)
    b[0x100000:0x180000] = bytes(0x80000)
    return b


if dran(1):
    print("Test 1: leere Liste")
    for art in ("psx", "nes", "snes"):
        c = Core(R, art=art)
        q = liste(c)
        q.allein()
        gut = True
        for n in (8, 8, 8, 31, 2048, 5000, 2, 2):
            a = [r.randrange(RAM) for _ in range(n)]
            gut = gut and q.frage(a) == bytes(R[x] for x in a)
        check("%s: jede Frage richtig beantwortet" % art, gut)
        check("... mit eigener Nummer", c.w[M.LISTE + 1] >= M.EIGEN
              and q.frei())
    c.ra_traegt_ein()
    vorher = bytes(c.mem[0x40000:0x41000])
    for was in (lambda: q.frage([1, 2]), q.stand, q.allein):
        try:
            was()
            check("RA traegt ein: aufhoeren", False)
        except M.Belegt:
            pass
    check("... und seine Liste bleibt heil",
          bytes(c.mem[0x40000:0x41000]) == vorher)
    c = Core(R)
    c.tot = True
    q = liste(c)
    q.allein()
    try:
        q.frage([1, 2])
        check("stummer Core", False)
    except M.Stumm:
        check("ein stummer Core haengt nichts auf", c.t < 5, c.t)

if dran(2):
    print("Test 2: RA aendert an jeder Zugriffsstelle")
    for z in range(1, 260):
        c = RA(R, plan=lambda q, t, z=z: q == z or q == z + 37)
        q = liste(c)
        try:
            q.dahinter()
            for _ in range(6):
                a = [r.randrange(RAM) for _ in range(
                    r.choice((8, 8, 8, 31, 100, q.hoechstens())))]
                if q.frage(a) != bytes(R[x] for x in a):
                    falsch += 1
            for _ in range(12):
                w = q.stand()
                if w is not None and w != bytes(R[x] for x in a):
                    falsch += 1
                c.schlaf(0.007)
        except M.Belegt:
            ab += 1
        c.schlaf(.1)
        schlecht += bool(c.fehler)
        zahl += c.zahl - 1
    check("RA liest nie etwas Falsches", schlecht == 0, schlecht)
    check("Dragend liest richtig", falsch == 0, falsch)
    check("RA hat dabei wirklich geaendert", zahl > 200, zahl)
    check("kein Abbruch", ab == 0, ab)

if dran(3):
    print("Test 3: Dauer und Spielwechsel")
    aus = []
    for saat in range(8):
        zz = random.Random(saat)
        c = RA(R, plan=lambda z, t: zz.random() < .02,
               wachs=zz.choice((1, 4, 20)))
        q = liste(c)
        q.dahinter()
        try:
            for _ in range(250):
                a = [r.randrange(RAM) for _ in range(r.choice((3, 8, 64)))]
                if q.frage(a) != bytes(R[x] for x in a):
                    falsch += 1
            aus.append("lief")
        except M.Belegt:
            aus.append("gewachsen")
        c.schlaf(.1)
        schlecht += bool(c.fehler)
    check("dauernde Aenderungen: beide lesen richtig",
          not schlecht and not falsch, (schlecht, falsch))
    check("... auch wenn die Liste zu lang wird", len(set(aus)) == 2, aus)
    for z in range(1, 160):
        c = RA(R, umladen=z)
        q = liste(c)
        try:
            q.dahinter()
            for _ in range(12):
                q.frage([1, 2, 3])
        except M.Belegt:
            pass
        if c.spaet:
            c.laden()
        c.schlaf(.2)
        schlecht += bool(c.fehler) or c.w[M.LISTE] < 1500
    check("Spielwechsel mittendrin: die neue Liste bleibt heil",
          schlecht == 0, schlecht)

if dran(4):
    print("Test 4: PlayStation")
    # Fest hingeschrieben, wie es am echten Pad gemessen ist (29.12.2026)
    for b2, b3, name in ((0xFF, 0xBF, "kreuz"), (0xFF, 0xDF, "kreis"),
                         (0xFF, 0x7F, "quadrat"), (0xFF, 0xEF, "dreieck"),
                         (0xEF, 0xFF, "hoch"), (0xDF, 0xFF, "rechts"),
                         (0xBF, 0xFF, "runter"), (0x7F, 0xFF, "links"),
                         (0xFE, 0xFF, "select"), (0xF7, 0xFF, "start"),
                         (0xFF, 0xFB, "l1"), (0xFF, 0xF7, "r1"),
                         (0xFF, 0xFE, "l2"), (0xFF, 0xFD, "r2")):
        w = M.MusterPSX.lesen(bytes((0, 0x41, b2, b3, 0, 0, 0, 0)))
        if w != ([name], [0, 0]):
            check("Taste " + name, False, w)
    for pad, kopf, name in ((PAD, b"\0\x41", "digital"),
                            (0x069920, b"\xff\x73", "analog, mit FF davor"),
                            (RAM - 8, b"\0\x41", "ganz am Ende")):
        c = Core(psx_ram(pad), psx(pad, kopf))
        s = lauf("PSX", c, 90)
        check("%s: gefunden und richtig gelesen" % name,
              {("kreuz",), ("hoch",), ("hoch", "kreuz"), ()} == set(s.gesehen)
              and s.chef.namen()[-3:] == ["sucht", "drueck", "da"],
              (set(s.gesehen), s.chef.namen()))
        check("... die Stelle ist gemerkt",
              s.ablage.holen("spiel") == {"stelle": pad}, s.ablage.holen("spiel"))
    check("ohne Erfolge erst nach der Wartezeit",
          s.chef.namen()[0] == "wartet")
    wann = s.verlauf[0][0]
    c = Core(psx_ram(RAM - 8), psx(RAM - 8))
    s2 = lauf("PSX", c, 60, ablage=s.ablage, start=-50)
    check("beim naechsten Mal ohne Suche", "sucht" not in s2.chef.namen()
          and s2.verlauf and s2.verlauf[0][0] < 5 < wann,
          (s2.chef.namen(), wann, s2.verlauf[:1]))
    a = M.Ablage(os.path.join(TMP, "falsch.json"))
    a.setzen("spiel", {"stelle": 0x150000})
    c = Core(psx_ram(3), psx(PAD))
    s = lauf("PSX", c, 80, ablage=a, start=-50)
    check("eine falsch gemerkte Stelle heilt sich",
          a.holen("spiel") == {"stelle": PAD}, (s.chef.namen(), a.holen("spiel")))
    wuerfel = random.Random(3)
    c = RA(psx_ram(9), spiel=psx(PAD), wachs=2,
           plan=lambda z, t: wuerfel.random() < .0004)
    M.Liste = lambda mem, u, sch: liste(c)
    s = lauf("PSX", c, 170)
    M.Liste = LISTE_ECHT
    check("mit Erfolgen: gefunden, waehrend RA nebenbei aendert",
          ("hoch", "kreuz") in s.gesehen and c.zahl > 2, (
              s.chef.namen(), c.zahl))
    check("... und RA liest nie etwas Falsches",
          not c.fehler and c.gelesen > 1000, (c.fehler[:2], c.gelesen))
    check("... der Rest ist vermerkt",
          (M.rest_lesen() or (0,))[0] > 91, M.rest_lesen())
    c.ra_bei = None
    s2 = lauf("PSX", c, 40, ablage=s.ablage, start=-99)
    check("zweiter Lauf im selben Spiel geht auch",
          ("kreuz",) in s2.gesehen and not c.fehler, s2.chef.namen())

if dran(5):
    print("Test 5: wann nichts eingetragen wird")

    def unberuehrt(name, phase, syskey="PSX", c=None, **k):
        c = c or RA(R)
        vor = bytes(c.mem[0x40000:0x48000])
        s = lauf(syskey, c, 25, **k)
        check(name, s.chef.namen()[-1:] == [phase]
              and bytes(c.mem[0x40000:0x48000]) == vor
              and not s.verlauf, s.chef.namen())
        return s

    unberuehrt("Hardcore mit Erfolgen", "hardcore", hart=True)
    s = unberuehrt("normaler Core", "kein_ra", kern="PSX")
    check("... der Speicher wird gar nicht geoeffnet", not s.geschrieben)
    unberuehrt("kein Platz mehr", "voll", c=RA(R, n=800))
    unberuehrt("NES neben RA", "nur_leer", "NES",
               RA(zufall(2, 0x800), n=60, art="nes"))
    unberuehrt("Game Boy", "kein_snac", "GAMEBOY")
    unberuehrt("Neo Geo", "kein_snac", "NEOGEO")
    unberuehrt("Automat", "kein_system", "ARCADE")
    unberuehrt("N64 im RA-Core mit Hardcore", "hardcore_direkt", "N64", hart=True)
    unberuehrt("Atari 7800 mit Hardcore", "hardcore", "ATARI7800", hart=True)
    c = Core(R)
    c.w[0] = 0
    s = lauf("PSX", c, 40)
    check("Core ohne Antwort: Meldung statt Eintrag",
          s.chef.namen()[-1:] == ["stumm"] and c.w[M.LISTE] == 0,
          s.chef.namen())
    for aus_ in ("snac_pad", "show_pad"):
        ch = Chef()
        ch.an[aus_] = False
        s = unberuehrt("Schalter %s aus" % aus_, "aus", chef=ch)
    ch = Chef()
    ch.wer = 0
    unberuehrt("niemand sieht zu", "aus", chef=ch)
    c = Core(psx_ram(4), psx(PAD))
    c.ra_bei = 20
    s = lauf("PSX", c, 30, hart=True)
    check("Hardcore: Erfolge, die spaeter laden, bleiben unberuehrt",
          s.chef.namen()[-1] == "hardcore"
          and list(c.w[M.LISTE:M.LISTE + 5]) == [300, 1, 1000, 1001, 1002],
          s.chef.namen())
    c = Core(psx_ram(4), psx(PAD))
    c.w[M.LISTE], c.w[M.LISTE + 1], c.ra_bei = 8, M.EIGEN + 77, 20
    s = lauf("PSX", c, 21)
    check("eigene Reste kuerzen das Warten auf RA nicht ab",
          s.chef.namen() == ["wartet"], s.chef.namen())
    c = Core(psx_ram(4), psx(PAD))
    c.ra_bei = 60
    s = lauf("PSX", c, 75, hart=True)
    check("Erfolge mitten im Suchen: aufhoeren",
          s.chef.namen()[-1] == "hardcore" and c.w[M.LISTE] == 300,
          s.chef.namen())

if dran(6):
    print("Test 6: Anlernen")
    bei = lambda b, m, an=1: [(b, m, an)]                   # noqa: E731
    check("buendeln: die dichte Gruppe gewinnt, Einzelne nur in der Naehe",
          M.buendeln({"a": bei(9, 1) + bei(500, 1), "b": bei(501, 2),
                      "x": bei(502, 4) + bei(12, 1), "l": bei(512, 1),
                      "r": bei(900, 1)})
          == {"a": (500, 1, 1), "b": (501, 2, 1), "x": (502, 4, 1),
              "l": (512, 1, 1)})
    check("... zwei Tasten nie auf demselben Bit",
          len({v[:2] for v in M.buendeln({
              "a": bei(5, 1), "b": bei(5, 1), "x": bei(6, 1)}).values()})
          == 2)
    SNES_BITS = dict(b=(1, 128), y=(1, 64), select=(1, 32), start=(1, 16),
                     hoch=(1, 8), runter=(1, 4), links=(1, 2), rechts=(1, 1),
                     a=(0, 128), x=(0, 64), l=(0, 32), r=(0, 16))
    MD_BITS = dict(hoch=(0, 1), runter=(0, 2), links=(0, 4), rechts=(0, 8),
                   b=(0, 16), c=(0, 32), a=(0, 64), start=(0, 128))
    SATURN_BITS = dict(rechts=(0, 128), links=(0, 64), runter=(0, 32),
                       hoch=(0, 16), start=(0, 8), a=(0, 4), c=(0, 2),
                       b=(0, 1), r=(1, 128), x=(1, 64), y=(1, 32), z=(1, 16),
                       l=(1, 8))
    A78_BITS = dict(rechts=(0, 128), links=(0, 64), runter=(0, 32),
                    hoch=(0, 16), a=(1, 1), b=(1, 2))

    def lernspiel(chef, ort, bits, tief=False, reaktion=0.4, unruhe=400,
                  danach=None):
        """Zaehler, Zufall und eine Figur, die auf die Tasten reagiert. Start
        macht ein Pausenbild: Dann aendern sich tausende Bytes."""
        z = random.Random(8)
        wirr = None
        stand = {"will": "", "seit": 0.0, "ist": ""}

        def f(t, ram):
            nonlocal wirr
            if wirr is None:
                wirr = [i for i in z.sample(range(len(ram)), unruhe)
                        if not ort - 8 <= i < ort + 8]
            if chef.halten != stand["will"]:
                stand["will"], stand["seit"] = chef.halten, t
            if t - stand["seit"] > reaktion:
                stand["ist"] = stand["will"]
            an = [stand["ist"]] if stand["ist"] else []
            if danach:
                an = danach(t, chef) or an
            for i in wirr[::3]:
                ram[i] = z.randrange(256)
            for i in wirr[1::3]:
                ram[i] = (ram[i] + 1) & 255
            if "links" in an or "rechts" in an:
                for i in wirr[2::3]:
                    ram[i] = (ram[i] + 3) & 255
            n = len(ram) // 4
            ram[n:n + n // 2] = (b"\x5a" if "start" in an else b"\0") * (n // 2)
            w = [0, 0]
            for k in an:
                if k in bits:
                    w[bits[k][0]] |= bits[k][1]
            neu = [v & ~a for v, a in zip(w, f.alt)]
            f.alt = w
            roh = bytes(v ^ 255 for v in w) if tief else bytes(w)
            ram[ort:ort + 2] = roh
            ram[ort + 4:ort + 6] = bytes(neu)       # nur im ersten Bild
        f.alt = [0, 0]
        return f

    def lernlauf(syskey, ort, bits, groesse, cls=Core, dauer=260, tief=False,
                 ablage=None, spiel=None, druecken=("snac_lernen",), **k):
        ch = Chef()
        f = lernspiel(ch, ort, bits, tief, danach=spiel)
        ram = zufall(6, groesse)
        c = cls(ram, spiel=f, **k) if cls is not Uhr else Uhr(ram, f)
        offen = list(druecken)

        def waehrend(s, c):
            # erst wieder druecken, wenn der letzte Versuch vorbei ist
            p = s.phase["phase"] if s.phase else ""
            if offen and p == ("anlernen" if len(offen) == len(druecken)
                               else "lernen_nichts"):
                s.aktion(offen.pop(0))
        return lauf(syskey, c, dauer, chef=ch, ablage=ablage,
                    waehrend=waehrend), c

    def nachher(t, chef):
        """Wenn alles gelernt ist: zeigen, ob die Anzeige stimmt."""
        if chef.phasen and chef.phasen[-1]["phase"] == "da":
            return [(), ("a",), ("a", "rechts"), ("start",)][int(t * 3) % 4]
        return None

    def gelernt(name, s, soll, sehen=True, dazu=True):
        e = (s.ablage.holen("spiel") or {}).get("tasten") or {}
        check("%s: alle Tasten richtig zugeordnet" % name, e == soll and dazu, (
            {k: (e.get(k), soll.get(k)) for k in set(e) | set(soll)
             if e.get(k) != soll.get(k)}, s.chef.namen(), s.chef.zeilen))
        if sehen:
            check("... und danach angezeigt", {(), ("a",), ("a", "rechts"),
                                               ("start",)} == set(s.gesehen),
                  set(s.gesehen))

    def soll(ort, bits, an=1):
        return {k: (ort + b, m, an) for k, (b, m) in bits.items()}

    s, c = lernlauf("SNES", 0x18B, SNES_BITS, 0x20000, art="snes", spiel=nachher)
    gelernt("SNES", s, soll(0x18B, SNES_BITS))
    dauer_kurz = [p for p in s.chef.phasen if p["phase"] == "lernt"]
    check("... mit Ansage, Fortschritt und Rechnen",
          s.chef.namen()[1:] == ["anlernen", "lernt", "rechnet", "da"]
          and s.chef.phasen[-1].get("fehlen") == []
          and max(p["nr"] for p in dauer_kurz) == dauer_kurz[0]["von"] == 14,
          s.chef.namen())
    s2, c = lernlauf("SNES", 0x18B, SNES_BITS, 0x20000, art="snes",
                     ablage=s.ablage, dauer=60, spiel=nachher, druecken=())
    check("beim naechsten Start gleich da",
          s2.chef.namen() == ["wartet", "da"] and ("a", "rechts") in s2.gesehen,
          s2.chef.namen())
    s, c = lernlauf("SNES", 0x1F18B, SNES_BITS, 0x20000, art="snes", dauer=460,
                    druecken=("snac_lernen", "snac_lernen"))
    gelernt("SNES weit hinten, erst beim zweiten Versuch", s,
            soll(0x1F18B, SNES_BITS), False,
            "lernen_nichts" in s.chef.namen())
    ch_md = {k: v for k, v in MD_BITS.items()}
    s, c = lernlauf("Genesis", 0xF604, MD_BITS, 0x10000, RA, art="snes",
                    dauer=330, spiel=nachher)
    gelernt("Mega Drive hinter einer Liste von RA", s, soll(0xF604, MD_BITS),
            True, not c.fehler and c.gelesen > 500)
    check("... Tasten, die es am Pad nicht gibt, sind genannt",
          set(s.chef.phasen[-1].get("fehlen", ())) == {"mode", "x", "y", "z"},
          s.chef.phasen[-1])
    NES_BITS = {k: v for k, v in zip(
        ("rechts", "links", "runter", "hoch", "start", "select", "b", "a"),
        [(0, 1 << i) for i in range(8)])}
    s, c = lernlauf("NES", 0xF7, NES_BITS, 0x800, art="nes", spiel=nachher)
    gelernt("NES", s, soll(0xF7, NES_BITS))
    s, c = lernlauf("Saturn", 0x1604A2, SATURN_BITS, 0x200000, Uhr, tief=True,
                    spiel=nachher, dauer=120)
    gelernt("Saturn, gedrueckt ist 0", s, soll(0x1604A2, SATURN_BITS, 0))
    check("... dort wird nur gelesen", True not in s.geschrieben)

    class A78(Uhr):
        """Legt jedes Bild eine Kopie des Speichers hin."""

        def __init__(self, ram, spiel=None):
            Uhr.__init__(self, ram, spiel)
            self.mem = bytearray(0x2000)
            self.mem[:5] = b"HCAR\x02"

        def bild(self):
            Uhr.bild(self)
            self.mem[0x100:0x1100] = self.ram

    s, c = lernlauf("ATARI7800", 0x8C0, A78_BITS, 0x1000, A78, tief=True,
                    dauer=100)
    gelernt("Atari 7800", s, soll(0x8C0, A78_BITS, 0), False)

    class Faul(Chef):
        """Haelt nur zwei Tasten: Das darf nichts ergeben."""

        def senden(self, was, d):
            Chef.senden(self, was, d)
            if self.halten not in ("a", "b"):
                self.halten = ""

    ch = Faul()
    c = Core(zufall(6, 0x20000), lernspiel(ch, 0x18B, SNES_BITS), "snes")
    gedrueckt = []

    def einmal(s, c):
        if not gedrueckt and s.phase and s.phase["phase"] == "anlernen":
            gedrueckt.append(s.aktion("snac_lernen"))

    s = lauf("SNES", c, 150, chef=ch, waehrend=einmal)
    check("wer nicht mitmacht, bekommt keine Zufallstreffer",
          s.ablage.holen("spiel") is None
          and s.chef.namen()[-1] == "lernen_nichts", (s.chef.namen(),
                                                      s.ablage.holen("spiel")))

    for knopf, erwartet in (("snac_weiter", "da"), ("snac_stopp", "anlernen")):
        ch = Chef()
        c = Core(zufall(6, 0x20000), lernspiel(ch, 0x18B, SNES_BITS), "snes")
        lage = {"start": False, "nr": None}

        def drueck(s, c, knopf=knopf, lage=lage):
            p = s.phase or {}
            if p.get("phase") == "anlernen" and not lage["start"]:
                lage["start"] = s.aktion("snac_lernen")
            if p.get("phase") == "lernt" and p["taste"] in ("l", "r") \
                    and p["nr"] != lage["nr"]:
                lage["nr"] = p["nr"]
                s.aktion(knopf)
        s = lauf("SNES", c, 150, chef=ch, waehrend=drueck)
        e = (s.ablage.holen("spiel") or {}).get("tasten", {})
        if knopf == "snac_weiter":
            check("eine Taste ueberspringen", s.chef.namen()[-1] == "da"
                  and sorted(s.chef.phasen[-1]["fehlen"]) == ["l", "r"]
                  and len(e) == 10, (s.chef.phasen[-1], len(e)))
        else:
            check("abbrechen: nichts gelernt, neu anbieten",
                  s.chef.namen()[-1] == "anlernen" and not e, s.chef.namen())

if dran(7):
    print("Test 7: N64")
    c = Uhr(bytearray(0x200000))
    r64 = random.Random(2)
    c.ram[0x1000:0x9000] = r64.randbytes(0x8000)

    def n64(t, ram, pad=0x0A5F20):
        tt = t % 2
        tasten = 0x8000 if tt > 1.5 else 0x0008 if 1 > tt > .5 else 0
        ram[pad:pad + 4] = M.N64_KOPF
        ram[pad + 4:pad + 8] = b"\xff" * 4 if int(t * 60) % 4 == 0 else bytes(
            (0x40 if tt > 1 else 0, 0, tasten & 255, tasten >> 8))

    c.spiel = n64
    s = lauf("N64", c, 20, kern="N64")
    check("im normalen Core von selbst gefunden",
          {("a",), ("c_hoch",), ()} == set(s.gesehen), set(s.gesehen))
    check("... mit Stick, nach oben ist minus",
          (["a"], [0, -8]) in [j for _t, j in s.verlauf], s.verlauf[:4])
    check("... nur gelesen", not s.geschrieben)

if dran(8):
    print("Test 8: SNAC-Pad oder USB-Pad?")
    h = M.Herkunft()
    t = [0.0]

    def druecke(rollen, linux, dt=.2):
        t[0] += dt
        return h.pruefen(rollen, linux, t[0])

    check("erster Druck: noch nicht sicher", not druecke(["a"], False))
    druecke([], False)
    check("zweiter Druck ohne Linux-Pad: SNAC", druecke(["b"], False))
    h = M.Herkunft()
    an = False
    for i in range(20):
        an = druecke(["a"] if i % 2 else [], bool(i % 2)) or an
    check("dasselbe Pad ueber USB: kein zweites Bild", not an)
    h = M.Herkunft()
    for i in range(12):
        druecke(["a"] if i % 2 else [], False)
    an = True
    for i in range(40):
        an = druecke(["a"] if i % 2 else [], True) and an
    check("steht das SNAC-Pad fest, stoert ein zweiter Spieler nicht", an)

    class Leise(Chef):
        def __init__(self):
            Chef.__init__(self)
            self.pads, self.aktionen = [], []

        def pad_zeigen(self, art, stand):
            self.pads.append(stand)

        def aktion(self, was):
            self.aktionen.append(was)

    class Attrappe(object):
        jetzt = None

    ch = Leise()
    le = ST.Leser(ch, ST.aussehen("PSX", ""))
    le.snac, le.herkunft = Attrappe(), M.Herkunft()
    check("nichts gefunden: kein Pad", le.runde(1.0) == [])
    for i, w in enumerate((["kreuz"], [], ["hoch"])):
        le.snac.jetzt = (w, [0, 0])
        stand = le.runde(2.0 + i)
    check("SNAC-Pad steht in der Anzeige",
          stand == [{"t": ["hoch"], "s": [0, 0]}], stand)
    le.snac.jetzt = (["hoch"], None)
    check("ohne Stick kein Stick", le.runde(6.0) == [{"t": ["hoch"]}])
    le.snac.jetzt = None
    check("Pad verloren: es steht ohne gedrueckte Tasten da",
          le.runde(6.1) == [{"t": []}])
    ch.an["pad_kuerzel"] = True
    le.snac.jetzt = (["hoch", "select"], None)
    for i in range(60):
        le.runde(7 + i / 60.0)
    check("Kuerzel gehen auch mit dem SNAC-Pad", ch.aktionen == ["tod_plus"],
          ch.aktionen)
    ch.an["snac_pad"] = False
    check("Schalter aus: weg", le.runde(9.0) == [])

    # Build 482: nur ein Pad
    class Pad(object):
        def __init__(self):
            self.jetzt = ([], [0, 0], set())

        def lesen(self):
            return self.jetzt

        def schliessen(self):
            pass

    ch = Leise()
    ch.an["pad_eins"] = False
    le = ST.Leser(ch, ST.aussehen("PSX", ""))
    le.snac, le.herkunft = Attrappe(), M.Herkunft()
    le.pads = {"x": Pad(), "y": Pad(), "z": Pad()}
    zeit = [100.0]

    def zug(snac=(), **pads):
        zeit[0] += 1
        le.snac.jetzt = (list(snac), None)
        for n, p in le.pads.items():
            w = pads.get(n, ())
            p.jetzt = ([w] if isinstance(w, str) and w != "stick" else [],
                       [0, 9] if w == "stick" else [0, 0], set())
        return [("s" in p, p["t"]) for p in le.runde(zeit[0])]

    zug(x="kreuz")
    for w in (("kreis",), (), ("kreis",), ()):
        zug(w)
    check("ohne Schalter stehen beide da", len(zug(("kreuz",))) == 2)
    ch.an["pad_eins"] = True
    check("eingeschaltet: sofort nur das SNAC-Pad",
          zug(("kreuz",)) == [(False, ["kreuz"])], zug(("kreuz",)))
    check("losgelassen bleibt es stehen", zug() == [(False, [])])
    check("das andere Pad gedrueckt: es uebernimmt",
          zug(x="kreis") == [(True, ["kreis"])])
    check("wer nur weiter haelt, holt sich das Bild nicht zurueck",
          zug(("dreieck",), x="kreis") == [(False, ["dreieck"])]
          and zug(("dreieck",), x="kreis") == [(False, ["dreieck"])])
    check("Stick bewegt: uebernimmt", zug(x="stick")[0][0])
    check("ein Stick, der haengt, verdraengt niemanden",
          zug(("l1",), x="stick") == [(False, ["l1"])]
          and zug(x="stick") == [(False, [])])
    le.herkunft = M.Herkunft()
    for w in (("a",), (), ("a",), ()):
        da = zug(w, x="stick")
    check("haengender Stick: das SNAC-Pad wird trotzdem erkannt",
          le.herkunft.zahl == 2 and da == [(False, [])], (da, le.herkunft.zahl))
    le.herkunft = M.Herkunft()
    for i in range(12):
        w = 9 if i % 2 else 0
        zeit[0] += 1
        le.snac.jetzt = (["links"] if w else [], None)
        le.pads["x"].jetzt = ([], [w, 0], set())
        le.runde(zeit[0])
    check("dasselbe Pad, mit dem Stick gespielt: kein zweites Bild",
          le.herkunft.zahl == 0, le.herkunft.zahl)
    le.herkunft.zahl = 6
    zug(y="r1")
    check("auch das dritte Pad kommt dran",
          zug(z="r2") == [(True, ["r2"])])
    del le.pads["z"]
    check("abgezogen: ein anderes, nicht keins", len(zug()) == 1)
    ch.an["snac_pad"] = False
    check("ohne SNAC geht es genauso", zug(y="kreis")
          == [(True, ["kreis"])] and zug(x="kreuz") == [(True, ["kreuz"])])
    ch.an["pad_eins"] = False
    check("wieder aus: beide", len(zug()) == 2)

    ch = Leise()
    le = ST.Leser(ch, ST.aussehen("PSX", ""))
    folge = iter([[{"t": ["a"]}], [], [], []])
    le.suchen = lambda t: None

    def runde(_t):
        try:
            return next(folge)
        except StopIteration:
            le.halt.set()
            return []

    le.runde = runde
    le.run()
    check("verschwindet das Pad, geht einmal ein leerer Stand hinaus",
          ch.pads == [[{"t": ["a"]}], []], ch.pads)

if dran(9):
    print("Test 9: Ablage, Hardcore, Knoepfe")
    d = os.path.join(TMP, "cfg")
    for text, erwartet in (("hardcore=1\n", True), ("user=x\n", False),
                           ("hardcore=0\nforce_hardcore=0\n", False),
                           ("hardcore=0\nforce_hardcore = 1\n", True)):
        with open(d, "w") as f:
            f.write(text)
        check("cfg %r" % text, M.hardcore_an(d) is erwartet)
    check("ohne Datei: lieber Hardcore annehmen", M.hardcore_an(d + "x"))
    a = M.Ablage(os.path.join(TMP, "a.json"))
    check("leere Ablage", a.holen("x") is None)
    a.MERKEN = 3
    for i in range(5):
        a.setzen("s%d" % i, {"stelle": i})
    check("die aeltesten fallen heraus",
          a.holen("s1") is None and a.holen("s4") == {"stelle": 4})
    a.setzen("s4", None)
    check("vergessen", a.holen("s4") is None and a.holen("s3"))
    for kaputt in ('[]', '{"s": 5}', '{"s": {"tasten": {"a": [1]}}}',
                   '{"s": {"tasten": {}}}', '{"s": {"stelle": "x"}}', '{'):
        with open(a.datei, "w") as f:
            f.write(kaputt)
        check("kaputte Datei %s stoert nicht" % kaputt, a.holen("s") is None)

    class Server(object):
        def __init__(self):
            self.cfg = dict(SRV.DEFAULT_CONFIG)
            self.frisch, self.raus = {}, []

        def einstellung(self, n):
            return self.cfg.get(n)

        def zuschauer(self):
            return 0

        def senden(self, was, d):
            self.raus.append((was, d))

    check("ab Werk aus", SRV.DEFAULT_CONFIG["snac_pad"] is False
          and SRV.DEFAULT_CONFIG["pad_eins"] is False)
    sv = Server()
    log = []
    st = ST.Streamer(sv, os.path.join(TMP, "z.json"), log.append)
    check("ohne Spiel tun die Knoepfe nichts", st.aktion("snac_lernen") is False)
    ST.pads_suchen = lambda: []
    st.spiel_beginnt("Spiel", "SNES", "/x.sfc")
    eins = st.snac
    check("laeuft mit dem Spiel an, bereit zum Anlernen",
          eins.is_alive() and st.aktion("snac_lernen") and st.leser.snac is eins
          and eins.spiel == "SNES|Spiel")
    check("unbekannter Knopf", st.aktion("snac_quatsch") is False)
    st.spiel_beginnt("Anderes", "PSX", "/x.cue")
    check("naechstes Spiel: neuer Faden, der alte ist zu Ende",
          not eins.is_alive() and st.snac is not eins)
    check("Anlernen gibt es bei der PlayStation nicht",
          st.aktion("snac_lernen") is False)
    zwei = st.snac
    st.spiel_endet()
    check("mit dem Spiel ist es vorbei", not zwei.is_alive()
          and st.snac is None and ("snac", None) in sv.raus)
    echt_snac = M.Snac

    def geht_nicht(*_a, **_k):
        raise RuntimeError("probe")

    M.Snac = geht_nicht
    st.spiel_beginnt("Drittes", "PSX", "/x.cue")
    check("Fehler dort: die uebrige Anzeige laeuft trotzdem",
          st.leser.is_alive() and st.snac is None and st.leser.snac is None
          and "probe" in str(log), log)
    st.spiel_endet()
    M.Snac = echt_snac
    c = Core(R)
    ch = Chef()
    s = M.Snac(ch, ST.aussehen("PSX", ""), "PSX", "x", a, uhr=c.uhr,
               schlaf=c.schlaf, oeffnen=geht_nicht, hardcore=lambda: False,
               kern=lambda: "RA_PSX")
    s.run()
    check("kein Zugriff auf den Speicher: Meldung statt Absturz",
          ch.namen() == ["fehler"] and "probe" in str(ch.zeilen), ch.namen())

if dran(10):
    print("Test 10: Seiten und Tabellen")
    bekannt = {x[1] for x in fm.GAME_SYSTEMS} | {
        x[1] for x in __import__("fe.systems", fromlist=["x"])
        .OPTIONAL_GAME_SYSTEMS}
    check("jeder Bereich zum Anlernen beginnt bei 0", all(
        b[0][0] == 0 for z, b, _w in M.KERNE.values() if z == "liste"))
    check("die Systeme heissen wie in Dragend",
          set(M.KERNE) <= bekannt, set(M.KERNE) - bekannt)
    check("kein System steht doppelt",
          not set(M.KERNE) & set(M.OHNE_SNAC))
    quelle = lies("frontend", "fe", "snac.py")
    phasen = set(re.findall(r'melden\(\s*"(\w+)"', quelle)) \
        | set(re.findall(r'_anteil\("(\w+)"', quelle)) \
        | {"kein_snac", "kein_system"}
    seite = lies("frontend", "stream_steuern.html")
    en, de = re.search(r"const S=EN\?\{(.*?)\}\n :\{(.*?)\};", seite,
                       re.S).groups()
    for name, teil in (("englisch", en), ("deutsch", de)):
        da = set(re.findall(r"(?:^|[,\n])\s*(\w+):\"", teil))
        check("jede Meldung hat einen Text, " + name, phasen - {"aus"} == da,
              (phasen - {"aus"}) ^ da)
    knoepfe = set(re.findall(r'data-a="(snac_\w+)"', seite))
    check("jeder Knopf der Seite wirkt", knoepfe == set(
        re.findall(r'"(snac_(?:lernen|vergessen|weiter|stopp))"', quelle)),
        knoepfe)
    check("die Seite nimmt nichts als HTML an", "innerHTML" not in seite)
    gross = json.dumps({"taste": "a", "nr": 1})
    check("Schalter auf der Einstellseite",
          gross and all(lies("frontend", "stream_admin.html").count(n) == 5
                        for n in ("snac_pad", "pad_eins")),
          lies("frontend", "stream_admin.html").count("pad_eins"))
    # Build 482: Die Einstellseite schickt nur den geaenderten Wert, unter
    # dem Namen ihres Feldes.
    admin = lies("frontend", "stream_admin.html")
    felder = set(re.findall(r'"(\w+)"', re.search(
        r"const F = \[(.*?)\]", admin, re.S).group(1)))
    werte = set(re.findall(r"(\w+):", re.search(
        r"function collect\(\)\{(.*?)\n\}", admin, re.S).group(1)))
    check("jedes Feld der Einstellseite hat seinen Wert, und keins zu viel",
          felder == werte and "body:JSON.stringify(d)" in admin
          and "save(id)" in admin, felder ^ werte)
    kopie = {}
    for sk in M.KERNE:
        if M.KERNE[sk][2] == "lernen":
            kopie[sk] = M.lern_tasten(ST.aussehen(sk, ""), sk)
    check("zu jedem System gibt es Tasten zum Anlernen",
          all(len(v) >= 6 and len(set(v)) == len(v) for v in kopie.values())
          and kopie["SNES"][-2:] == ["select", "start"]
          and kopie["ATARI7800"][:2] == ["a", "b"], kopie)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("ALLES GRUEN")
