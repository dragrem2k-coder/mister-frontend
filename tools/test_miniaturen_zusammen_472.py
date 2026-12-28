#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen fuer HDMI und Roehre in einem Durchgang (Build 472).

Unter dem Dragend-OSD braucht jedes Cover zwei Groessen. Bis Build 471 rechnete
ein zweiter Prozess die fuer die Roehre aus dem grossen Original, waehrend
Dragend daneben die fuer HDMI rechnete. Jetzt arbeiten beide an einer Liste
(dragend_osd/miniaturen_zwei.py). Geprueft wird:

  1. Der zweite Prozess kommt auf genau dieselbe Liste wie Dragend.
  2. Je Cover erst HDMI, dann die Roehre daraus; hinten angefangen.
  3. Die Miniaturen fuer HDMI sind Byte fuer Byte die, die Dragend anlegt.
  4. Nach dem Ausschalten geht es an derselben Stelle weiter.
  5. Eine Taste oder ein Spiel haelt den zweiten Prozess an.
  6. Ohne grossen Bildschirm und bei Fehlern gibt es wie bisher die Roehre.

Laeuft auch unter Windows: abgespalten wird nicht.

Ausfuehren:
    python3 tools/test_miniaturen_zusammen_472.py
"""
import os
import random
import shutil
import signal
import struct
import sys
import tempfile
import types
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
for _n in ("fcntl", "termios"):
    try:
        __import__(_n)
    except ImportError:
        sys.modules[_n] = types.ModuleType(_n)

import _harness as H                                     # noqa: E402
sys.path.insert(0, os.path.join(_REPO, "frontend"))
sys.path.insert(0, os.environ.get("DRAGEND_OSD")
                or os.path.join(_REPO, "dragend_osd"))
import fe.art as A                                       # noqa: E402
import miniaturen_zwei as MZ                             # noqa: E402
import roehre_fein as RF                                 # noqa: E402
import zweitbild as ZB                                   # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


W = tempfile.mkdtemp(prefix="mini472_")
MZ.OFFEN = os.path.join(W, "roehre_vorrat")
MZ.GETRENNT = os.path.join(W, "miniaturen_getrennt")
if not hasattr(os, "nice"):
    os.nice = lambda n: 0
for _n, _w in (("SIGSTOP", 19), ("SIGCONT", 18), ("SIGKILL", 9)):
    if not hasattr(signal, _n):
        setattr(signal, _n, _w)
MZ.time = types.SimpleNamespace(monotonic=MZ.time.monotonic,
                                sleep=lambda s: None)


def vorrat(fe, quelle=None):
    """Ein RoehrenVorrat ohne Prozess: gerechnet wird gleich hier."""
    z = types.SimpleNamespace(status=bytearray(64), quelle=quelle, fe=fe,
                              fbk=type(fe.fb) if fe else None, in_kopie=False,
                              menue=lambda: True)
    v = MZ.RoehrenVorrat(z, lambda s: gesagt.append(s))
    v.innehalten = lambda: pausen.append(1)
    return v


gesagt, pausen = [], []

print("Test 1: dieselbe Liste wie Dragend")
SPIELE = [("Spiel %02d mit einem ziemlich langen Namen (Europe)" % i, "game",
           ("/f/%d.sfc" % i, ".sfc", "SNES", None, (1, "f", 0)))
          for i in range(12)] + [("Ordner", "folder", "Ordner")]


def frontend(b, h):
    H.set_screen(b, h)
    f = H.make_frontend(page=0)
    f.cats = [("Spiele", {"items": list(SPIELE), "folders": {}}, "SNES")]
    f.page = f.cat_i = 0
    f.cover_da = lambda p: True
    f.cover_quelle = lambda sk, name: (
        "/art_hd/" if f.fb.height >= 720 else "/art/") + str(name) + ".jpg"
    return f


def liste(f):
    raus = {}
    geos = f.vorbereitungs_kaesten(f._vorbereitung_geo())
    for item, sk in f._alle_spiel_eintraege():
        for g in geos:
            z = f.cover_pfad_und_kasten(item, sk, g)
            if z and tuple(z[1:]) not in raus.setdefault(z[0], []):
                raus[z[0]].append(tuple(z[1:]))
    return raus


gross_fe = frontend(1920, 1080)
soll_hd = liste(gross_fe)
soll_sd = liste(frontend(320, 240))
f = frontend(1920, 1080)
v = vorrat(f)
v.gross = v.grosser_schirm()
check("der Stellvertreter hat dieselben Masse",
      (v.gross.width, v.gross.height, v.gross.stride) == (1920, 1080, 7680))
check("und keinen Bildpuffer, in den man malen koennte",
      v.gross.buf is None and v.gross.mm is None)
klein = ZB.schirm_bauen(type(f.fb), f.fb)
f.fb = klein
hd = v.fuer_hdmi(f, A)
check("HDMI: dieselben Cover, Groessen und Reihenfolge",
      hd == soll_hd and list(hd) == list(soll_hd), (hd, soll_hd))
check("HDMI: mehrere Groessen je Cover",
      min(map(len, hd.values())) >= 3)
check("danach gilt wieder der kleine Bildschirm", f.fb is klein)
check("Roehre: dieselbe Liste wie Dragend mit 240 Zeilen",
      v.sammeln(f) == soll_sd)
check("waehrend des Sammelns wird innegehalten", len(pausen) >= 2)
open(MZ.GETRENNT, "w").close()
v = vorrat(gross_fe)
check("mit der Datei miniaturen_getrennt auch nicht",
      v.grosser_schirm() is None)
os.remove(MZ.GETRENNT)
check("ohne sie wieder", v.grosser_schirm() is not None)
f = frontend(320, 240)
v = vorrat(f)
check("ohne grossen Bildschirm kein HDMI",
      v.grosser_schirm() is None and v.fuer_hdmi(f, A) == {})
check("und kein Fehler im Protokoll", gesagt == [], gesagt)

print()
print("Test 2: die Reihenfolge")


class Karte(object):
    """fe.art, soweit es hier zaehlt: was liegt schon da, was kommt dazu"""
    THUMB_CACHE_BASE = "/t"

    def __init__(self, da=(), kaputt=()):
        self.THUMB_CACHE_DIR = "/t/sd"
        self._thumb_cache_anzahl = 7
        self._thumb_cache_seit_zaehlung = 3
        self.original_lesen = "aus der Miniatur"
        self.da, self.kaputt, self.lauf = set(da), kaputt, []
        self.bedarf = []
        self.vor = None

    def thumb_cache_bedarf_setzen(self, n):
        self.bedarf.append((self.THUMB_CACHE_DIR, n))

    def prewarm_thumb_mehrfach(self, pfad, kaesten):
        art = os.path.basename(self.THUMB_CACHE_DIR)
        self.lauf.append((art, pfad))
        self.woher = getattr(self, "woher", set()) | {
            (art, self.original_lesen)}
        self._thumb_cache_anzahl += 1
        if self.vor is not None:
            self.vor(len(self.lauf))
        if pfad in self.kaputt:
            raise ValueError(pfad)
        raus = []
        for k in kaesten:
            raus.append("treffer" if (art, pfad, k) in self.da else "fertig")
            self.da.add((art, pfad, k))
        return raus


nachgesehen = []
_quelle = gross_fe.cover_quelle
gross_fe.cover_quelle = lambda sk, name: (nachgesehen.append(name),
                                          _quelle(sk, name))[1]
geos = gross_fe.vorbereitungs_kaesten(gross_fe._vorbereitung_geo())
fest = [g for g in geos if len(g) == 4]
ziele = [gross_fe.cover_ziele(i, s, geos)
         for i, s in gross_fe._alle_spiel_eintraege()]
zahl = len(nachgesehen)
check("cover_ziele(): dieselben Ziele wie einzeln gefragt, jede Datei aber "
      "nur einmal gesucht statt je Kasten",
      ziele == [[z for z in (gross_fe.cover_pfad_und_kasten(i, s, g)
                             for g in geos) if z]
                for i, s in gross_fe._alle_spiel_eintraege()]
      and len(fest) >= 2
      and zahl <= len(ziele) * (len(geos) - len(fest) + 1), (zahl, len(geos)))
_cd = os.path.join(W, "art_hd", "SNES")
os.makedirs(_cd, exist_ok=True)
open(os.path.join(_cd, "Da.art"), "wb").close()
_hd, _ex, gefragt = A.ART_HD, os.path.exists, []
A.ART_HD = os.path.dirname(_cd)
A._art_index_cache.clear()
os.path.exists = lambda p: (gefragt.append(p), _ex(p))[1]
try:
    da = [H.fm.Frontend.cover_da(os.path.join(_cd, n)) for n in ("Da.art",
                                                             "Weg.art")]
finally:
    os.path.exists = _ex
    A.ART_HD = _hd
    A._art_index_cache.clear()
check("cover_da(): richtig, und ohne die Karte je Spiel zu fragen",
      da == [True, False] and not gefragt, (da, gefragt))
alle_ = gross_fe._alle_spiel_eintraege()
gross_fe.cover_da = lambda p: "Spiel 0" in p
check("cover_da: nur, was es gibt; ohne Rueckfrage bleibt alles",
      [bool(gross_fe.cover_ziele(i, s, geos, True)) for i, s in alle_]
      == [i[0].startswith("Spiel 0") for i, s in alle_]
      and all(gross_fe.cover_ziele(i, s, geos) for i, s in alle_))
_mh, bekommen = gross_fe.miniaturen_hg, []
gross_fe.miniaturen_hg = types.SimpleNamespace(
    aktiv=lambda: False, starten=lambda liste, ziele_, **_k: bekommen.append(
        [i[0][0] for i in liste if ziele_(i)]))
gross_fe.miniaturen_hg_starten()
gross_fe.miniaturen_hg = _mh
check("im Hintergrund am HDMI: nur Spiele, deren Cover es gibt",
      bekommen == [[i[0] for i, _s in alle_ if i[0].startswith("Spiel 0")]],
      bekommen)
klein_ = vorrat(gross_fe)
check("Roehre ebenso", klein_.sammeln(gross_fe)
      and all("Spiel 0" in p for p in klein_.sammeln(gross_fe)),
      list(klein_.sammeln(gross_fe)))
gross_fe.cover_da = lambda p: True
check("... und dann dieselben Ziele",
      [gross_fe.cover_ziele(i, s, geos, True) for i, s in alle_] == ziele)
gross_fe.cover_quelle = lambda sk, name: None
check("... ohne Pfad: nichts", gross_fe.cover_ziele(
    gross_fe._alle_spiel_eintraege()[0][0], "SNES", geos) == [])

gross_fe.cats = [("A", {"items": [("X", "mra", "/x.mra"), ("Y", "u", {})],
                        "folders": {"B": {"items": [
                            ("X", "mra", "/o/x.mra"), ("X", "mra", "/z.mra"),
                            ("Y", "u", {})]}}}, "ARCADE"),
                 ("C", {"items": [("X", "mra", "/x.mra")]}, "NES")]
check("_cover_eintraege(): Doppelte nur einmal, Reihenfolge bleibt, "
      "Unvergleichbares bleibt stehen",
      [(i[0], i[2], s) for i, s in gross_fe._cover_eintraege()] == [
          ("X", "/x.mra", "ARCADE"), ("Y", {}, "ARCADE"),
          ("B/", "B", "ARCADE"), ("X", "/z.mra", "ARCADE"),
          ("Y", {}, "ARCADE"), ("X", "/x.mra", "NES")],
      gross_fe._cover_eintraege())

QUELLE = types.SimpleNamespace(echt="aus dem Original", treffer=5)


def klein_fe(hd, sd, logos=()):
    """hd, sd: {Pfad: Groessen}"""
    fe = types.SimpleNamespace(fb=types.SimpleNamespace(height=240))

    def jetzt():
        return hd if fe.fb.height >= 720 else sd
    fe._vorbereitung_geo = lambda: 1
    fe.vorbereitungs_kaesten = lambda g: [0, 1]
    fe._alle_spiel_eintraege = lambda: [(p, "S") for p in sorted(
        set(hd) | set(sd))]
    fe.cover_pfad_und_kasten = lambda e, s, g: (
        (e,) + jetzt()[e][g] if e in jetzt() and g < len(jetzt()[e])
        else None)
    fe.kategorie_logo_auftraege = lambda: list(logos)
    return fe


def lauf(hd, sd, am=None, logos=(), gross=True):
    fe = klein_fe(hd, sd, logos)
    v = vorrat(fe, QUELLE)
    v.gross = types.SimpleNamespace(height=1080) if gross else None
    am = am or Karte()
    v.alles_rechnen(fe, am)
    return am, v


HD = {p: [(400, 600), (100, 140)] for p in "abc"}
SD = {p: [(80, 100), (40, 50)] for p in "abcd"}
am, v = lauf(HD, SD, logos=[("logo", 9, 9)])
check("Bild der Hauptseite, dann hinten angefangen, je Cover erst HDMI",
      am.lauf == [("sd", "logo"), ("hd", "c"), ("sd", "c"), ("hd", "b"),
                  ("sd", "b"), ("hd", "a"), ("sd", "a"), ("sd", "d")],
      am.lauf)
check("HDMI aus dem Original, die Roehre aus der Miniatur",
      am.woher == {("hd", "aus dem Original"), ("sd", "aus der Miniatur")},
      am.woher)
check("danach steht alles wieder auf Roehre",
      (am.THUMB_CACHE_DIR, am.original_lesen) == ("/t/sd",
                                                  "aus der Miniatur"))
check("gezaehlt wird je Ordner getrennt",
      am._thumb_cache_anzahl == 7 + 5 and v.hd_zahl[0] == 3,
      (am._thumb_cache_anzahl, v.hd_zahl))
check("jeder Ordner bekommt seinen Bedarf",
      [(os.path.basename(d), n) for d, n in am.bedarf]
      == [("sd", 8), ("hd", 6)], am.bedarf)
check("der Stand zaehlt beides",
      struct.unpack_from("<II", v.z.status, MZ.STAND) == (14, 14))
check("Schlusszeile", "6 fuer HDMI und 9 fuer die Roehre gerechnet, 5 davon"
      in gesagt[-1] and gesagt[-1].endswith(", 0 gingen nicht"), gesagt[-1])
check("am Ende ist nichts mehr offen", not os.path.exists(MZ.OFFEN))

fe = klein_fe(HD, SD)
fe.vorbereitungs_kaesten = lambda g: [0, 1, 0]
check("zwei Ansichten mit derselben Groesse zaehlen einmal",
      vorrat(fe).sammeln(fe) == SD)

schon = Karte(da=[("hd", p, k) for p in "ab" for k in HD[p]])
lauf(HD, SD, schon)
check("was Dragend schon hat, wird nicht noch einmal gerechnet",
      "2 fuer HDMI und 8 fuer die Roehre" in gesagt[-1], gesagt[-1])

print()
print("Test 3: Byte fuer Byte dieselben Miniaturen")
A.THUMB_CACHE_BASE = os.path.join(W, "thumbs")


def bild(name, b, h):
    zufall = random.Random(name)
    zeilen = [bytes(zufall.randrange(256) for _ in range(b * 4))
              for _ in range(8)]
    p = os.path.join(W, name + ".art")
    with open(p, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", b, h)
                + zlib.compress(b"".join(zeilen[y // 7 % 8]
                                         for y in range(h)), 1))
    return p


BILDER = [bild("gross", 300, 420), bild("breit", 420, 200),
          bild("winzig", 30, 40)]
KASTEN_HD = [(150, 210), (90, 120)]
KASTEN_SD = [(40, 50)]


def ordner(wo):
    raus = {}
    for d, _u, dateien in os.walk(wo):
        for n in dateien:
            if n.endswith(".art"):
                with open(os.path.join(d, n), "rb") as f:
                    raus[n] = f.read()
    return raus


A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")
for p in BILDER:
    A.prewarm_thumb_mehrfach(p, KASTEN_HD)
dragend = ordner(A.THUMB_CACHE_DIR)
shutil.rmtree(A.THUMB_CACHE_BASE)
A._thumb_fehlt.clear()

A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "sd")
quelle = RF.HdmiQuelle(A, sorted(KASTEN_HD, key=lambda k: k[0] * k[1]))
echt = A.original_lesen
quelle.einbauen()
gelesen = []
quelle.echt = lambda p, b=0, h=0: gelesen.append(
    (os.path.basename(p), b, h)) or echt(p, b, h)
fe = klein_fe({p: KASTEN_HD for p in BILDER}, {p: KASTEN_SD for p in BILDER})
v = vorrat(fe, quelle)
v.gross = types.SimpleNamespace(height=1080)
v.alles_rechnen(fe, A)
hier = ordner(os.path.join(A.THUMB_CACHE_BASE, "hd"))
check("HDMI: genau Dragends Dateien (%d)" % len(dragend),
      len(dragend) == 6 and hier == dragend, (sorted(hier), sorted(dragend)))
check("Roehre: drei Miniaturen im eigenen Ordner",
      len(ordner(os.path.join(A.THUMB_CACHE_BASE, "sd"))) == 3)
check("die grossen Cover fuer die Roehre kamen aus denen fuer HDMI",
      quelle.treffer == 2 and [g for g in gelesen if g[1:] == (40, 50)]
      == [("winzig.art", 40, 50)], (quelle.treffer, gelesen))
check("eine kleine Kachel fuer HDMI trotzdem aus dem Original",
      all(any(g[0] == os.path.basename(p) for g in gelesen)
          for p in BILDER))
A.original_lesen = echt

print()
print("Test 4: weiter nach dem Ausschalten")


class Aus(BaseException):
    pass


VIELE = {"c%04d" % i: [(400, 600), (100, 140)] for i in range(120)}
VIELE_SD = {p: [(80, 100)] for p in VIELE}
am = Karte()


def strom_weg(n):
    if n == 151:                        # mitten im 76. Cover
        raise Aus()


am.vor = strom_weg
try:
    lauf(VIELE, VIELE_SD, am)
    check("der Strom faellt aus", False)
except Aus:
    pass
with open(MZ.OFFEN) as f:
    check("nach 50 Covern gemerkt", f.read() == "150 360")
am.vor, am.lauf = None, []
lauf(VIELE, VIELE_SD, am, logos=[("logo", 9, 9)])
check("weiter mit dem 51. von hinten", am.lauf[:3] == [
    ("sd", "logo"), ("hd", "c0069"), ("sd", "c0069")], am.lauf[:3])
check("danach ist nichts mehr offen", not os.path.exists(MZ.OFFEN))
check("bis zum ersten", am.lauf[-1] == ("sd", "c0000")
      and len(am.lauf) == 1 + 2 * 70, len(am.lauf))
check("und steht so im Protokoll",
      any("weiter bei 150 von 360" in s for s in gesagt))
with open(MZ.OFFEN, "w") as f:
    f.write("150 999")
am.lauf = []
lauf(VIELE, VIELE_SD, am)
check("andere Sammlung: von vorn", len(am.lauf) == 240)

print()
print("Test 5: anhalten und weiter")


class Hg(object):
    """fe/miniaturen_hg.py, soweit es hier zaehlt"""
    def __init__(self):
        self.rufe, self.laeuft = [], False

    def anhalten(self):
        self.rufe.append("halt")
        return self.laeuft

    def weiter(self):
        self.rufe.append("los")
        return self.laeuft

    def abbrechen(self):
        self.rufe.append("ab")
        return True


signale, lebt = [], [True]
MZ.os = types.SimpleNamespace(**{k: getattr(os, k) for k in dir(os)})
MZ.os.kill = lambda pid, s: signale.append((pid, s))
MZ.os.WNOHANG = 1
MZ.os.waitpid = lambda pid, o: (0 if lebt[0] else pid, 0)
fe = klein_fe({}, {})
fe.miniaturen_hg = mh = Hg()
v = vorrat(fe)
v.pid = 77
v.starten(fe)
check("laeuft er schon, startet kein zweiter", v.pid == 77)
check("eine Taste haelt ihn an, auch wenn HDMI fertig ist",
      mh.anhalten() is True and signale == [(77, signal.SIGSTOP)], signale)
check("die naechste Taste nicht noch einmal",
      mh.anhalten() is False and len(signale) == 1)
check("dann geht es weiter", mh.weiter() is True
      and signale[1:] == [(77, signal.SIGCONT)], signale)
check("einmal reicht", mh.weiter() is False and len(signale) == 2)
check("Dragends eigener Prozess bekommt alles weiter mit",
      mh.rufe == ["halt", "halt", "los", "los"], mh.rufe)
erst = mh.anhalten
v.mithoeren(fe)
check("nur einmal eingehaengt", mh.anhalten is erst)
v.z.in_kopie = True
check("in der Kopie wird niemand angehalten",
      mh.anhalten() is False and len(signale) == 2)
v.z.in_kopie = False
mh.anhalten()
mh.abbrechen()
check("abbrechen beendet auch einen angehaltenen",
      signale[-1] == (77, signal.SIGKILL) and v.pid is None
      and mh.rufe[-1] == "ab", signale)
v.pid, v.steht, lebt[0] = 78, False, False
del signale[:]
check("ist er schon zu Ende, bleibt alles still",
      mh.anhalten() is False and signale == [] and v.steht is False)
MZ.os = os

print()
print("Test 6: ohne HDMI und bei Fehlern")
del gesagt[:]
am, v = lauf(HD, SD, gross=False)
check("das ist kein Fehler im Protokoll",
      not any("Cover fuer HDMI" in s for s in gesagt), gesagt)
check("ohne grossen Bildschirm: nur die Roehre, von vorn",
      am.lauf == [("sd", p) for p in "abcd"], am.lauf)
check("und der Bedarf fuer HDMI bleibt, wie er war",
      am.bedarf == [("/t/sd", 8)], am.bedarf)
fe = klein_fe(HD, SD)
v = vorrat(fe, QUELLE)
v.gross = types.SimpleNamespace(height=1080)
echt_kaesten = fe.vorbereitungs_kaesten


def geht_nicht(g):
    if fe.fb.height >= 720:
        raise KeyError("Pok\u00e9mon")
    return echt_kaesten(g)


fe.vorbereitungs_kaesten = geht_nicht
am = Karte()
v.alles_rechnen(fe, am)
check("scheitert die Liste fuer HDMI, gibt es die Roehre trotzdem",
      am.lauf == [("sd", p) for p in "abcd"] and fe.fb.height == 240
      and am.THUMB_CACHE_DIR == "/t/sd", am.lauf)
del gesagt[:]
am, v = lauf(HD, SD, Karte(kaputt=("b",)))
check("ein kaputtes Cover haelt nichts auf",
      len(am.lauf) == 7 and am.THUMB_CACHE_DIR == "/t/sd"
      and gesagt[-1].endswith(", 4 gingen nicht"), gesagt[-1])
check("und steht mit Bildschirm im Protokoll",
      [s for s in gesagt if "geht nicht" in s] == [
          "Cover vorbereiten: geht nicht (HDMI): 'b'",
          "Cover vorbereiten: geht nicht (Roehre): 'b'"], gesagt)
lauf({}, {"\u00e4%d" % i: [(8, 8)] for i in range(30)},
     Karte(kaputt=["\u00e4%d" % i for i in range(30)]))
check("hoechstens zehn mit Namen, Umlaute stoeren nicht",
      len([s for s in gesagt if "geht nicht" in s]) == 12
      and all(s.isascii() for s in gesagt))

shutil.rmtree(W, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alles in Ordnung.")
