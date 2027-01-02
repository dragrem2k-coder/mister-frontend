#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 487: der ROM-Waechter sieht ZELDA_MSU und SMW_HACKS bis in den
letzten Unterordner, ein neuer Ordner wird sofort mit beobachtet, und die
Erfolgs-Icons haben wieder die richtigen Farben.

NUTZER: "wenn er neue Zelda msu Roms und den Zelda Randomizer in Ordner packt,
werden diese nicht vom ROM-Waechter erkannt" und "die Icons haben komische
Farben".

Ausfuehren:  python3 tools/test_romwacht_487.py
Teil 3 nimmt das echte inotify und laeuft nur unter Linux.
"""
import os
import shutil
import struct
import sys
import tempfile
import time
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as ART                                     # noqa: E402
import fe.paths as P                                     # noqa: E402
import fe.romwacht as RW                                 # noqa: E402
import fe.scan as SC                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="rw487_")
BASIS = os.path.join(TMP, "games")
SNES = os.path.join(BASIS, "SNES")
MSU = os.path.join(SNES, "ZELDA_MSU")
SMW = os.path.join(SNES, "SMW_HACKS")
TR = "SNES_ALTTP_TRACKER"


def datei(*teile):
    pfad = os.path.join(*teile)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(b"x")
    return pfad


class Uhr(object):
    """Statt zu warten: die Uhr des Fingerabdrucks vorstellen."""
    dazu = 0.0

    def __enter__(self):
        self.echt = SC.time.monotonic
        SC.time = type("Zeit", (), {
            n: getattr(time, n) for n in dir(time) if n[0] != "_"})
        SC.time.monotonic = lambda: self.echt() + self.dazu
        return self

    def __exit__(self, *_a):
        SC.time = time


def sig():
    return SC._games_signature()[1]


def anders(alt):
    neu = sig()
    return sorted(k for k in set(neu) | set(alt) if neu.get(k) != alt.get(k))


_alt = (P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON,
        SC.optional_core_file, fm.romwacht_an, fm.romwacht_auto_an)
try:
    P.GAMES_BASES = [BASIS]
    SC.GAMES_CACHE = os.path.join(TMP, "cache.pkl")
    SC.GAMES_CACHE_OLD_JSON = os.path.join(TMP, "cache.json")
    KERN = datei(TMP, "SNES_Tracker.rbf")
    SC.optional_core_file = lambda p: KERN if "Tracker" in p else None
    datei(SNES, "Alpha (USA).sfc")
    datei(SNES, "Hacks", "Hack Eins.sfc")
    datei(MSU, "Lose.sfc")
    datei(MSU, "Seeds", "Seed 1.sfc")
    datei(MSU, "Seeds", "Alt", "Seed 0.sfc")
    datei(SMW, "Kaizo", "Kaizo 1.smc")

    # -----------------------------------------------------------------------
    print("Test 1: der Fingerabdruck")
    # -----------------------------------------------------------------------
    with Uhr() as uhr:
        a = sig()
        check("ohne Aenderung gleich", anders(a) == [])
        unter = set(os.path.relpath(o, BASIS).replace(os.sep, "/")
                    for o in SC.tief_ordner())
        check("alle Unterordner der beiden sind bekannt, sonst keiner",
              unter == {"SNES/ZELDA_MSU/Seeds", "SNES/ZELDA_MSU/Seeds/Alt",
                        "SNES/SMW_HACKS/Kaizo"}, unter)
        check("neuer Seed in einem vorhandenen Ordner",
              (datei(MSU, "Seeds", "Seed 2.sfc"), anders(a))[1] == [TR])
        a = sig()
        check("... auch zwei Ebenen tief",
              (datei(MSU, "Seeds", "Alt", "Seed 00.sfc"),
               anders(a))[1] == [TR])
        a = sig()
        os.makedirs(os.path.join(MSU, "MSU 2"))
        check("neuer leerer Ordner", anders(a) == [TR])
        a = sig()
        datei(MSU, "MSU 2", "track-1.pcm")
        datei(MSU, "MSU 2", "spiel.msu")
        check("Musikdateien allein zaehlen nicht", anders(a) == [])
        datei(MSU, "MSU 2", "Spiel.sfc")
        check("das ROM darin schon", anders(a) == [TR])
        a = sig()
        datei(MSU, "MSU 2", "Paket.zip")
        check("ein Archiv auch", anders(a) == [TR])
        a = sig()
        os.remove(os.path.join(MSU, "MSU 2", "Paket.zip"))
        check("geloescht wird auch gesehen", anders(a) == [TR])
        a = sig()
        datei(SMW, "Kaizo", "Kaizo 2.smc")
        check("SMW_HACKS genauso", anders(a) == ["SMW_HACKS"])
        a = sig()
        datei(SNES, "Hacks", "Hack Zwei.sfc")
        check("andere Unterordner bleiben aussen vor", anders(a) == [])

        # Lesen nur, was sich geaendert hat
        uhr.dazu += 10
        sig()
        gelesen = []
        echt = SC._ordner_eintraege
        SC._ordner_eintraege = lambda o: gelesen.append(o) or echt(o)
        try:
            sig()
            check("nichts geaendert: kein Ordner wird gelesen",
                  gelesen == [], gelesen)
            datei(MSU, "Seeds", "Seed 3.sfc")
            os.utime(os.path.join(MSU, "Seeds"), (5000, 5000))
            sig()
            check("sonst nur der eine", [os.path.normpath(o) for o in
                                         gelesen] == [
                os.path.join(MSU, "Seeds")], gelesen)
            # exFAT misst grob: gleich danach dieselbe Zeit
            a = sig()
            datei(MSU, "Seeds", "Seed 4.sfc")
            os.utime(os.path.join(MSU, "Seeds"), (5000, 5000))
            check("zweite Datei mit derselben Ordnerzeit",
                  anders(a) == [TR])
        finally:
            SC._ordner_eintraege = echt

        # Karte am PC: Windows laesst die Zeit des Ordners stehen
        uhr.dazu += 10
        sig()
        uhr.dazu += 10
        a = sig()
        z = os.stat(os.path.join(MSU, "Seeds"))
        datei(MSU, "Seeds", "Am PC.sfc")
        os.utime(os.path.join(MSU, "Seeds"), ns=(z.st_atime_ns,
                                                 z.st_mtime_ns))
        SC._TIEF_STAND.clear()           # Dragend startet neu
        check("am PC kopiert, Ordnerzeit unveraendert: beim Start gesehen",
              anders(a) == [TR])

    s, per = SC._games_signature()
    check("fuer Aufraeumen und Laufwerke kein eigener Ordner",
          not any("tief" in k for k in SC._ordner_kennungen(s))
          and "fat:SNES/ZELDA_MSU" in SC._ordner_kennungen(s))
    check("und fuer die Schalterpruefung beim Start auch nicht",
          not any(e[0].startswith("__") for e in s
                  if SC.TIEF_KENNUNG in e[0]))
    _h = SC.TIEF_HOECHSTENS
    SC.TIEF_HOECHSTENS = 2
    try:
        check("mit Obergrenze", len(SC.tief_lesen(
            MSU, {".sfc": 1})[0]) == 2)
    finally:
        SC.TIEF_HOECHSTENS = _h
    try:
        os.symlink(MSU, os.path.join(MSU, "Seeds", "Kreis"),
                   target_is_directory=True)
    except (OSError, NotImplementedError):
        print("  ---  Link-Schleife: hier nicht moeglich")
    else:
        check("ein Link nach oben ist keine Schleife",
              len(SC.tief_lesen(MSU, {".sfc": 1})[0]) == 3)
        os.remove(os.path.join(MSU, "Seeds", "Kreis"))

    # -----------------------------------------------------------------------
    print("Test 2: die Spieleliste")
    # -----------------------------------------------------------------------
    def namen(cats, sk):
        raus = []

        def geh(n):
            raus.extend(i[0] for i in n["items"])
            for k in n["folders"].values():
                geh(k)
        for _d, n, k in cats:
            if k == sk:
                geh(n)
        return raus
    SC.scan_games(force=True)
    datei(MSU, "Seeds", "Seed 9.sfc")
    gelesen = []
    echt = SC._scan_games_disk
    SC._scan_games_disk = lambda *a, **k: (
        gelesen.append(k.get("only_syskeys")), echt(*a, **k))[1]
    try:
        cats = SC.scan_games()
    finally:
        SC._scan_games_disk = echt
    check("der neue Seed steht drin, ohne alles neu einzulesen",
          "Seed 9" in namen(cats, TR), namen(cats, TR))
    check("gelesen wurde nur dieses System", gelesen == [{TR}], gelesen)
    check("SNES ist noch da", "Alpha (USA)" in namen(cats, "SNES"))

    # -----------------------------------------------------------------------
    print("Test 3: neue Ordner sofort mit beobachten")
    # -----------------------------------------------------------------------
    class Fn(object):
        def __init__(self, f):
            self.f = f

        def __call__(self, *a):
            return self.f(*a)

    class Libc(object):
        """inotify nachgebaut: je Ordner eine Nummer, sie haengt am Ordner
        und nicht am Namen."""
        def __init__(self):
            self.wd, self.weg, self.n = {}, [], 0
            self.inotify_init1 = Fn(lambda _f: 99)
            self.inotify_add_watch = Fn(self.dazu)
            self.inotify_rm_watch = Fn(lambda _fd, w: self.weg.append(w) or 0)

        def dazu(self, _fd, ordner, _maske):
            ordner = os.fsdecode(ordner)
            if not os.path.isdir(ordner):
                return -1
            k = os.stat(ordner).st_ino
            if k not in self.wd or self.wd[k] in self.weg:
                self.n += 1
                self.wd[k] = self.n
            return self.wd[k]

    def melden(m, ordner, name, maske):
        roh = os.fsencode(name) + b"\0"
        g = set()
        m._zerlegen(struct.pack("iIII", m._ordner[ordner], maske, 0,
                                len(roh)) + roh, 1.0, g)
        return g
    PSX = os.path.join(BASIS, "PSX")
    os.makedirs(PSX)
    m = RW.Melder(libc=Libc(), limit=8192)
    m.starten([PSX])
    neu = os.path.join(PSX, "Spiel")
    os.makedirs(os.path.join(neu, "CD1"))
    g = melden(m, PSX, "Spiel", RW.IN_CREATE | RW.IN_ISDIR)
    check("neuer Ordner: gemeldet und samt Unterordner beobachtet",
          g == {PSX} and set(m._ordner) == {
              PSX, neu, os.path.join(neu, "CD1")}, m._ordner)
    g = melden(m, neu, "disc.bin", RW.IN_CREATE)
    check("eine Datei darin haelt das Nachlesen auf, bis sie fertig ist",
          g == {neu} and m.schreibt_noch(1.5)
          and melden(m, neu, "disc.bin", RW.IN_CLOSE_WRITE) == {neu}
          and not m.schreibt_noch(1.5))
    check("und gehoert zum richtigen System",
          SC.system_zu_pfad(neu, [(BASIS, "?"), (PSX, "PSX")]) == "PSX")
    um = os.path.join(PSX, "Umbenannt")
    os.rename(neu, um)
    melden(m, PSX, "Spiel", RW.IN_MOVED_FROM | RW.IN_ISDIR)
    melden(m, PSX, "Umbenannt", RW.IN_MOVED_TO | RW.IN_ISDIR)
    check("umbenannt: der neue Name gilt, der alte ist weg",
          um in m._ordner and neu not in m._ordner
          and neu not in m._dazu, m._ordner)
    os.makedirs(neu)
    melden(m, PSX, "Spiel", RW.IN_CREATE | RW.IN_ISDIR)
    wd = m._ordner[neu]
    os.rename(neu, os.path.join(TMP, "weg"))
    os.makedirs(neu)
    melden(m, PSX, "Spiel", RW.IN_CREATE | RW.IN_ISDIR)
    check("gleicher Name, anderer Ordner: neu angemeldet",
          m._ordner[neu] != wd and m._wd[m._ordner[neu]] == neu)
    melden(m, PSX, ".versteckt", RW.IN_CREATE | RW.IN_ISDIR)
    check("versteckte Ordner nicht",
          os.path.join(PSX, ".versteckt") not in m._ordner)
    gross = os.path.join(PSX, "Gross")
    for i in range(RW.NEUE_ORDNER + 20):
        os.makedirs(os.path.join(gross, "%03d" % i))
    vorher = m.anzahl
    melden(m, PSX, "Gross", RW.IN_MOVED_TO | RW.IN_ISDIR)
    check("ein grosser Baum hat eine Grenze",
          m.anzahl - vorher == RW.NEUE_ORDNER, m.anzahl - vorher)
    fest = os.path.join(MSU, "Seeds")
    m.ordner_dazu(fest)
    m.fest_beobachten(fest)
    _max, RW.MAX_ORDNER_DAZU = RW.MAX_ORDNER_DAZU, 3
    try:
        for i in range(70, 75):
            m.ordner_dazu(os.path.join(gross, "%03d" % i))
        check("fest beobachtet faellt nicht heraus, andere schon",
              fest in m._ordner and len(m._dazu) == 3, m._dazu)
        # Ein Ordner, in den gerade kopiert wird, soll bleiben
        m.ordner_dazu(gross)
        for i in range(5):
            o = os.path.join(gross, "neu%d" % i)
            os.makedirs(o)
            melden(m, gross, "neu%d" % i, RW.IN_CREATE | RW.IN_ISDIR)
        check("der Ordner mit Zuwachs bleibt im Blick", gross in m._ordner)
    finally:
        RW.MAX_ORDNER_DAZU = _max

    if sys.platform.startswith("linux"):
        m = RW.Melder()
        m.starten([PSX])
        os.makedirs(os.path.join(PSX, "Echt"))
        m.abholen(1.0)
        datei(PSX, "Echt", "a.bin")
        check("echtes inotify: Datei im neuen Ordner",
              m.abholen(2.0) == {os.path.join(PSX, "Echt")})
        m.beenden()
    else:
        print("  ---  echtes inotify: nur unter Linux")

    # -----------------------------------------------------------------------
    print("Test 4: im Frontend")
    # -----------------------------------------------------------------------
    fm.romwacht_an = lambda: True
    fm.romwacht_auto_an = lambda: True
    H._zwischenspeicher_leeren()
    f = H.make_frontend(page=0)
    f._rom_melder = RW.Melder(libc=Libc(), limit=8192)
    f._rom_melder.abholen = lambda jetzt=None: set()
    f.build_categories(force_rescan=True)
    f._rom_beobachten(H.NOW[0])
    da = f._rom_melder
    check("alle Unterordner der beiden sind bei Linux angemeldet",
          SC.tief_ordner() and all(o in da._ordner and o not in da._dazu
                                   for o in SC.tief_ordner()))
    check("... und die Hacks von SNES nicht",
          os.path.join(SNES, "Hacks") not in da._ordner)
    rufe = []
    da.fest_beobachten = rufe.append
    f._rom_beobachten(H.NOW[0] + 1)
    check("ohne Neues wird nicht noch einmal angemeldet", rufe == [], rufe)
    f._rom_melder_starten()
    rufe[:] = []
    f._rom_beobachten(H.NOW[0] + 2)
    check("nach dem Nachlesen schon", set(rufe) == set(SC.tief_ordner()))
    with open(os.path.join(os.path.dirname(_HIER), "frontend",
                           "frontend.py"), encoding="utf-8") as fh:
        quelle = fh.read()
    teil = quelle.split('elif kind == "nachscan":', 1)[1][:1400]
    check("'Nur Geaendertes nachlesen' nimmt die Unterordner mit",
          "_sks, self._rom_sk_offen = self._rom_sk_offen" in teil
          and "build_categories(nachlesen=_sks or None)" in teil)

    # -----------------------------------------------------------------------
    print("Test 5: die Farben der Erfolgs-Icons")
    # -----------------------------------------------------------------------
    def png(r, g, b, n=8):
        def stueck(art, d):
            return (struct.pack(">I", len(d)) + art + d
                    + struct.pack(">I", zlib.crc32(art + d)))
        zeile = b"\0" + bytes((r, g, b)) * n
        return (b"\x89PNG\r\n\x1a\n"
                + stueck(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0))
                + stueck(b"IDAT", zlib.compress(zeile * n))
                + stueck(b"IEND", b""))
    ICON = {"frei": ART.decode_png(png(200, 100, 50)),
            "zu": ART._decode_png_python(png(200, 100, 50))}
    gemalt = []
    _b = (fm.BADGES, fm.fetch_ra_game_achievements_cached)
    fm.BADGES = type("B", (), {"get": staticmethod(ICON.get),
                                "fehlend": staticmethod(lambda n: [])})
    fm.fetch_ra_game_achievements_cached = lambda *_a, **_k: [
        ("Erster", "x", 5, "frei", True, "", False),
        ("Zweiter", "x", 5, "zu", False, "", False)]
    f.blit = lambda x, y, w, h, d: gemalt.append(tuple(d[:3]))
    f.inp = type("I", (), {"read_action": lambda s: "back"})()
    try:
        f.draw_ra_showcase_screen("Spiel", 1)
    finally:
        fm.BADGES, fm.fetch_ra_game_achievements_cached = _b
    check("Rot bleibt Rot (Bildspeicher: Blau, Gruen, Rot)",
          gemalt[:1] == [(50, 100, 200)], gemalt)
    check("nicht freigeschaltet: dieselbe Farbe, dunkler",
          gemalt[1:2] == [(20, 40, 80)], gemalt)
finally:
    (P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON,
     SC.optional_core_file, fm.romwacht_an, fm.romwacht_auto_an) = _alt
    shutil.rmtree(TMP, True)
    check("unten steht das markierte Icon noch einmal, Farbe wie oben",
          gemalt[2:] == gemalt[:1], gemalt)

print()
print("FEHLGESCHLAGEN: %d" % len(fails) if fails else "Alles in Ordnung.")
sys.exit(1 if fails else 0)
