#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Weniger Leerlauf in Python (Build 464), aus Stichproben am Geraet.

  1. Arcade wird vorgewaermt (bis Build 463 stattdessen ein System "e").
  2. Der Vorauslader laeuft nicht zwischen den Schritten einer gehaltenen
     Taste.
  3. Voller Bildspeicher: die Summe der geschuetzten Bilder laeuft mit und
     kommt immer auf dasselbe Ergebnis wie frueher das Durchzaehlen.
  4. Protokollzeilen gehen in Bytes hinaus, Umlaute bleiben heil.
  5. Zwei Schalter gehen ueber den Zwischenspeicher und wirken sofort.
  6. Ein Umschalter im Systemmenue liest die Core-Ordner nur neu, wenn
     sich dort etwas geaendert hat.

Der Blick nach MiSTer-Skripten steht in test_rasterseite_464.py.

Ausfuehren:
    python3 tools/test_python_tempo_464.py
"""
import os
import random
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as A                                       # noqa: E402
import fe.log as L                                       # noqa: E402
import fe.settings as SE                                 # noqa: E402
import fe.zwischenspeicher as Z                          # noqa: E402

fails = []
TMP = tempfile.mkdtemp()


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


print("Test 1: Arcade wird vorgewaermt")
H.set_screen(1920, 1080)
fe = H.make_frontend(page=1)
alles = fm.index_warm_offen
fm.index_warm_offen = lambda systeme: list(systeme)
try:
    alt = fe.cats[0]

    def kategorie(syskey, eintraege):
        fe.cats[0] = (alt[0], {"folders": {}, "items": eintraege}, syskey) \
            + tuple(alt[3:])
        fe.page = fe.cat_i = 0
        return fe._warmlauf_systeme()
    mra = [("1942", "core", "/media/fat/_Arcade/1942.mra"),
           ("Pac-Man", "core", "/media/fat/_Arcade/Pac-Man.mra")]
    snes = [("F-Zero", "game", ("/f/SNES/F.sfc", ".sfc", "SNES", None, None))]
    check("die Arcade-Kategorie", kategorie("ARCADE", mra) == ["ARCADE"],
          kategorie("ARCADE", mra))
    check("gemischte Liste ohne eigenes System",
          kategorie(None, mra + snes) == ["ARCADE", "SNES"],
          kategorie(None, mra + snes))
    check("ein System wie bisher", kategorie("SNES", snes) == ["SNES"])
    check("    auch wenn es nur an der Kategorie steht",
          kategorie("SNES", [("X", "core", "/media/fat/_Console/X.rbf")])
          == ["SNES"])
    check("kaputter Eintrag stoert nicht",
          kategorie(None, [("x",), snes[0]]) == ["SNES"])
finally:
    fm.index_warm_offen = alles

print("Test 2: Vorauslader und gehaltene Taste")


class Ende(Exception):
    pass


class Eingabe(object):
    """Drei leere Durchlaeufe, dann Schluss"""
    held = None

    def __init__(self, echt):
        self.n, self.echt = 0, echt

    def read_action(self, *a, **k):
        self.n += 1
        if self.n > 3:
            raise Ende()
        return None

    def __getattr__(self, name):
        return getattr(self.echt, name)


def laeufe(held):
    fe = H.make_frontend(page=1)
    rufe = []
    fe._prewarm_anstossen = lambda: rufe.append(1)
    fe._prefetched_done = False
    echt, fe.inp = fe.inp, Eingabe(fe.inp)
    fe.inp.held = held
    fe._last_input_time = fm.time.monotonic() - 5.0
    try:
        fe.next_action()
    except Ende:
        pass
    finally:
        fe.inp = echt
    return len(rufe), fe._prefetched_done


los, fertig = laeufe(None)
check("nichts gehalten: er laeuft", los >= 1 and fertig, (los, fertig))
los, fertig = laeufe(["down", 0.0, 0.0])
check("Taste gehalten: er wartet", los == 0, los)
check("    und holt es nach dem Loslassen nach", fertig is False)

print("Test 3: die laufende Summe")


class Frueher(A.ArtCache):
    """Wie bis Build 463: bei jedem neuen Bild alles durchzaehlen"""

    def _scaled_cache_put(self, key, result):
        self.scaled[key] = result
        self.scaled_order.append(key)
        self.scaled_bytes += len(result[2])
        g = None
        while (len(self.scaled_order) > self.SCALED_MIN
               and self.scaled_bytes > self.SCALED_BUDGET):
            if g is None:
                g = sum(len(self.scaled[k][2]) for k in self.scaled_order
                        if k in self.scaled and self._logo_geschuetzt(k))
            zuerst = g > self.LOGO_SCHUTZ_MAX
            old = next((k for k in self.scaled_order
                        if self._logo_geschuetzt(k) == zuerst), None)
            if old is None:
                break
            self.scaled_order.remove(old)
            e = self.scaled.get(old)
            if e is not None and zuerst:
                g -= len(e[2])
            e = self.scaled.pop(old, None)
            if e is not None:
                self.scaled_bytes -= len(e[2])


def leer(x):
    x.scaled, x.scaled_order, x.scaled_bytes = {}, [], 0


z = random.Random(464)
a, b = Frueher(), A.ArtCache()
for x in (a, b):
    leer(x)
    x.SCALED_BUDGET, x.LOGO_SCHUTZ_MAX = 300000, 150000
echt = A.SYSART_BASE
schief, raus = None, 0
try:
    for n in range(5000):
        w = z.random()
        if w < 0.01:
            s = z.choice([None, frozenset(((600, 400),)),
                          frozenset(((300, 400),))])
            for x in (a, b):
                x.logo_schutz = s
        elif w < 0.012:
            for x in (a, b):
                leer(x)
        elif w < 0.016:                 # jemand anders raeumt darin auf
            for x in (a, b):
                for k in x.scaled_order[:3]:
                    e = x.scaled.pop(k, None)
                    x.scaled_bytes -= len(e[2]) if e else 0
                x.scaled_order = x.scaled_order[3:]
        elif w < 0.018:
            A.SYSART_BASE = z.choice([echt, "/woanders"])
        nr = z.randrange(max(0, n - 6), n + 1) if z.random() < 0.05 else n
        k = ((echt if nr % 3 == 0 else "/m/art") + "/%d" % nr, "box",
             (300, 600)[nr % 2], 400)
        r = (1, 1, bytes(z.randint(100, 9000)))
        vor = len(b.scaled_order)
        for x in (a, b):
            x._scaled_cache_put(k, r)
        raus += len(b.scaled_order) <= vor
        if (a.scaled_order, a.scaled_bytes) != (b.scaled_order,
                                                b.scaled_bytes):
            schief = n
            break
finally:
    A.SYSART_BASE = echt
check("5000 Zufallsschritte: dieselben Bilder bleiben, dieselbe Groesse",
      schief is None, schief)
check("    und es wurde wirklich verdraengt", raus > 2000, raus)

c = A.ArtCache()
leer(c)
c.SCALED_BUDGET, c.LOGO_SCHUTZ_MAX = 100000, 50000
for n in range(300):
    c._scaled_cache_put(("/m/%d" % n, "box", 9, 9), (1, 1, bytes(1000)))
fragen, echt_g = [], c._logo_geschuetzt
c._logo_geschuetzt = lambda k: fragen.append(k) or echt_g(k)
c._scaled_cache_put(("/m/neu", "box", 9, 9), (1, 1, bytes(1000)))
check("voller Speicher: nicht mehr alle Bilder durchgehen", len(fragen) <= 3,
      len(fragen))


# Der Merker gilt nur fuer DIESE Liste und nur, wenn genau eins dazukam
def geschuetzt(n):
    return (A.SYSART_BASE + "/%d" % n, "box", 300, 400)


def stimmt(x):
    return x._schutz_bytes == sum(
        len(x.scaled[k][2]) for k in x.scaled_order if x._logo_geschuetzt(k))


c = A.ArtCache()
leer(c)
for n in range(5):
    c._scaled_cache_put(geschuetzt(n), (1, 1, bytes(100 + n)))
check("GEGENPROBE: hier zaehlen geschuetzte Bilder",
      stimmt(c) and c._schutz_bytes > 0, c._schutz_bytes)
c.scaled = {geschuetzt(n): (1, 1, bytes(700)) for n in range(20, 25)}
c.scaled_order = list(c.scaled)
c._scaled_cache_put(geschuetzt(30), (1, 1, bytes(10)))
check("eine andere, gleich lange Liste: neu gezaehlt", stimmt(c),
      c._schutz_bytes)
for k in c.scaled_order[:2]:
    del c.scaled[k]
del c.scaled_order[:2]
c._scaled_cache_put(geschuetzt(31), (1, 1, bytes(10)))
check("aus derselben Liste fiel etwas heraus: neu gezaehlt", stimmt(c),
      c._schutz_bytes)

print("Test 4: das Protokoll")
alt_datei, L.LOGFILE = L.LOGFILE, os.path.join(TMP, "l.txt")
try:
    L.LOG("Röhre: äöüß")
    L.LOG("kaputt \udcff Ende")
    L.LOG(12)
    with open(L.LOGFILE, "rb") as h:
        zeilen = h.read().split(b"\n")
    check("Umlaute heil, je Meldung eine Zeile",
          len(zeilen) == 4 and zeilen[3] == b""
          and zeilen[0].decode("utf-8")[8:] == "  Röhre: äöüß", zeilen)
    check("ein unmoegliches Zeichen wirft nicht",
          zeilen[1].endswith(b"kaputt ? Ende"))
    check("Zeit vorn", zeilen[2][2:3] == b":" and zeilen[2][8:] == b"  12")
    L.LOGFILE = os.path.join(TMP, "gibt", "es", "nicht.txt")
    L.LOG("x")
    check("nicht schreibbar: still weiter", True)
finally:
    L.LOGFILE = alt_datei

print("Test 5: zwei Schalter")
namen = ("TRACK_MARQUEE_DISABLED_FLAG", "CRT_PENDING_CONFIRM_FILE")
alt_n = [getattr(SE, n) for n in namen]
for n in namen:
    setattr(SE, n, os.path.join(TMP, n))
fragen, echt_e = [], os.path.exists
os.path.exists = lambda p: fragen.append(p) or echt_e(p)
try:
    Z.vergessen()
    check("Laufschrift ab Werk an", SE.track_marquee_enabled() is True)
    del fragen[:]
    for _ in range(50):
        SE.track_marquee_enabled()
        SE.crt_pending_confirm()
    check("50 Runden, hoechstens ein Blick auf die Karte",
          len(fragen) <= 1, len(fragen))
    SE.toggle_track_marquee()
    check("umgeschaltet: sofort aus", SE.track_marquee_enabled() is False)
    check("    der andere Schalter merkt davon nichts",
          SE.crt_pending_confirm() is False)
    SE.toggle_track_marquee()
    check("    und wieder an", SE.track_marquee_enabled() is True)
    check("Roehrenwechsel: nichts offen", SE.crt_pending_confirm() is False)
    SE.mark_crt_pending_confirm()
    check("    vorgemerkt: sofort offen", SE.crt_pending_confirm() is True)
    SE.clear_crt_pending_confirm()
    check("    bestaetigt: sofort erledigt",
          SE.crt_pending_confirm() is False)
finally:
    os.path.exists = echt_e
    for n, w in zip(namen, alt_n):
        setattr(SE, n, w)
    Z.vergessen()

print("Test 6: das Systemmenue liest die Core-Ordner nicht jedes Mal neu")
import fe.game_state as G                                # noqa: E402
import fe.scan as SC                                     # noqa: E402


def lege(*teile):
    p = os.path.join(TMP, "fat", *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").close()
    return p


def zeit(ordner, ns):
    os.utime(os.path.join(TMP, "fat", ordner), ns=(ns, ns))


lege("_Console", "NES_20260101.rbf")
lege("_RA_Cores", "Neu_20260101.rbf")
lege("_Arcade", "1942.mra")
lege("games", "x")
for o in ("_Console", "_RA_Cores", "_Arcade"):
    zeit(o, 10 ** 18)
alt_b = SC.BASE, G.BASE
SC.BASE = G.BASE = os.path.join(TMP, "fat")
gelesen, echt_s = [], fm.scan_cores
fm.scan_cores = lambda *a, **k: gelesen.append(1) or echt_s(*a, **k)
try:
    f = fm.Frontend.__new__(fm.Frontend)
    f._draw_arcade_einlesen = lambda *a, **k: None
    wahr = f._partition_core_cats(None)[1]
    check("es gibt Unterordner im Systemmenue", len(wahr) == 2, wahr)
    del gelesen[:]
    check("nichts geaendert: dasselbe ohne Lesen",
          f._cores_fuers_systemmenue() == wahr and gelesen == [])
    lege("_RA_Cores", "Dazu_20260101.rbf")
    zeit("_RA_Cores", 10 ** 18 + 10 ** 9)
    neu = f._cores_fuers_systemmenue()
    check("ein neuer Core: er erscheint", gelesen == [1]
          and any("Dazu" == e[0] for _n, its in neu for e in its), neu)
    f._cores_fuers_systemmenue()
    check("    danach wieder ohne Lesen", gelesen == [1])
    lege("_Dazu", "SNES_20260101.rbf")
    zeit("_Dazu", 10 ** 18)
    f._cores_fuers_systemmenue()
    check("ein neuer Ordner: neu lesen", gelesen == [1, 1])
    lege("spiel.txt")
    f._cores_fuers_systemmenue()
    check("andere Dateien stoeren nicht", gelesen == [1, 1])
    # waehrend des Lesens kommt etwas dazu
    fm.scan_cores = lambda *a, **k: (zeit("_Console", 10 ** 18 + 5 * 10 ** 9),
                                     gelesen.append(1), echt_s(*a, **k))[2]
    zeit("_Console", 10 ** 18 + 3 * 10 ** 9)
    f._cores_fuers_systemmenue()
    f._cores_fuers_systemmenue()
    check("Aenderung waehrend des Lesens geht nicht verloren",
          len(gelesen) == 4, len(gelesen))
    SC.BASE = os.path.join(TMP, "gibtsnicht")
    n = len(gelesen)
    f._cores_fuers_systemmenue()
    f._cores_fuers_systemmenue()
    check("Karte nicht lesbar: wie frueher", len(gelesen) == n + 2)
    f = fm.Frontend.__new__(fm.Frontend)
    f._draw_arcade_einlesen = lambda *a, **k: None
    f._cores_fuers_systemmenue()
    check("noch nichts gemerkt: lesen", len(gelesen) == n + 3)
finally:
    SC.BASE, G.BASE = alt_b
    fm.scan_cores = echt_s

print()
if fails:
    print("FEHLER (%d): %s" % (len(fails), "; ".join(fails)))
    sys.exit(1)
print("ALLES GRUEN")
