#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 494: die Erfolge eines Spiels stehen im Kontextmenue auf X, auch fuer
Spiele ohne eigenen Erfolg, und Titel mit anderer Schreibweise werden gefunden.

NUTZER: "Wenn ich bei Spielen Select und X druecke, sagt der mir keine
RetroAchievements-Daten vorhanden, obwohl ich RA dort habe" und "wir sollten
es mit aufnehmen, wenn man X drueckt".

Ausfuehren:  python3 tools/test_erfolge_494.py
"""
import http.client
import json
import os
import shutil
import sys
import tempfile
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as ART                                     # noqa: E402
import fe.input as INP                                   # noqa: E402
import fe.retroachievements as RA                        # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="erf494_")
PFAD = os.path.join(TMP, "nummern.json")
KONSOLEN = [{"ID": 3, "Name": "SNES/Super Famicom"},
            {"ID": 6, "Name": "Game Boy Color"},
            {"ID": 14, "Name": "Neo Geo Pocket"},
            {"ID": 27, "Name": "Arcade"}]
SPIELE = {3: [("The Simpsons: Bart's Nightmare", 11), ("Terranigma", 12),
              ("King of Dragons", 13), ("Streets of Rage", 14),
              ("Kings Quest V", 15)],
          6: [("Tetris DX", 61)],
          14: [("Metal Slug: 1st Mission", 141)],
          27: [("Metal Slug", 271), ("Double Dragon", 272),
               ("Double Dragon (Neo-Geo)", 273)]}
abfragen = []
netz = [True]
ra_da = [True]


def _json(url, params, timeout):
    abfragen.append((url, params.get("i")))
    if not ra_da[0]:
        return None
    if url == RA.RA_CONSOLES_URL:
        return list(KONSOLEN)
    return [{"Title": a, "ID": b} for a, b in SPIELE.get(params["i"], ())]


_alt = (RA._ra_json, RA.load_ra_config, RA._has_network,
        RA.RA_SPIELNUMMERN_FILE, ART.BADGE_DIR, http.client.HTTPSConnection,
        fm.ra_enabled, fm.fetch_ra_game_achievements_cached, fm.BADGES)
RA._ra_json = _json
RA.load_ra_config = lambda: ("ich", "schluessel")
RA._has_network = lambda: netz[0]
RA.RA_SPIELNUMMERN_FILE = PFAD
fm.ra_enabled = lambda: True

try:
    print("Test 1: andere Schreibweise, derselbe Titel")
    LK = RA.build_ra_lookup([
        ("The Legend of Zelda: A Link to the Past", "SNES/Super Famicom",
         59, 109, 1),
        ("Streets of Rage", "Genesis/Mega Drive", 23, 53, 2),
        ("Neo Turf Masters", "Arcade", 1, 25, 3),
        ("Tetris", "NES/Famicom", 1, 9, 4)])
    for name, sk, nr in (
            ("Legend of Zelda, The - A Link to the Past (USA)", "SNES", 1),
            ("Bare Knuckle - Ikari no Tetsuken ~ Streets of Rage (World)",
             "Genesis", 2),
            ("Neo Turf Masters (turfmast)", "NEOGEO", 3),
            ("Legend of Zelda, The - A Link to the Past (USA)", "NES", None),
            ("Tetris", "SNES", None),
            ("Zelda", "SNES", None), ("The", "SNES", None),
            ("", "SNES", None)):
        ist = RA.lookup_ra_game_id(LK, name, sk)
        check("%s [%s] -> %s" % (name[:44], sk, nr), ist == nr, ist)
    check("der Fortschritt kommt auf demselben Weg",
          RA.lookup_ra_progress(
              LK, "Legend of Zelda, The - A Link to the Past (USA)",
              "SNES") == (59, 109))
    RA.ra_lookup_fortschritt_setzen(LK, 1, 60)
    check("und zieht nach einer Sitzung mit",
          RA.lookup_ra_progress(
              LK, "Legend of Zelda, The - A Link to the Past (USA)",
              "SNES") == (60, 109))
    LK2 = RA.build_ra_lookup([("The King of Dragons", "SNES", 1, 2, 7),
                              ("King of Dragons", "SNES", 1, 2, 8)])
    check("der genaue Titel geht vor",
          RA.lookup_ra_game_id(LK2, "King of Dragons (USA)", "SNES") == 8
          and RA.lookup_ra_game_id(LK2, "The King of Dragons", "SNES") == 7)

    LK3 = RA.build_ra_lookup([("King of Dragons", "Arcade", 1, 2, 9),
                              ("The King of Dragons", "SNES", 1, 2, 7),
                              ("X-Men", "SNES", 1, 2, 10),
                              ("Another World", "SNES", 1, 2, 11)])
    check("genau, aber auf der falschen Konsole: weitersuchen",
          RA.lookup_ra_game_id(LK3, "King of Dragons (USA)", "SNES") == 7)
    check("kurze Anfaenge: 'X Men', 'A ...' und 'An ...'",
          RA.lookup_ra_game_id(LK3, "XMen", "SNES") == 10
          and RA.lookup_ra_game_id(LK3, "A XMen", "SNES") == 10
          and RA.lookup_ra_game_id(LK3, "An X-Men", "SNES") == 10
          and RA.lookup_ra_game_id(LK3, "Another World, The", "SNES") == 11)

    print("Test 2: der Katalog auf der Karte")
    check("noch kein Katalog: unbekannt, nicht 'nein'",
          RA.ra_im_katalog("Terranigma", "SNES") is None)
    check("System ohne RA: nein",
          RA.ra_im_katalog("Irgendwas", "C64") is False)
    check("und ohne eine Abfrage", not abfragen, abfragen)
    check("Spiel ohne eigenen Erfolg: Nummer aus dem Katalog",
          RA.ra_nummer_holen({}, "Terranigma (Europe)", "SNES") == (12, ""))
    n = len(abfragen)
    check("'Simpsons, The' findet 'The Simpsons'",
          RA.ra_nummer_holen({}, "Simpsons, The - Bart's Nightmare (USA)",
                             "SNES") == (11, ""))
    check("fehlender Apostroph",
          RA.ra_nummer_holen({}, "King's Quest V (USA)", "SNES") == (15, ""))
    check("unbekanntes Spiel: RA hat nichts",
          RA.ra_nummer_holen({}, "Mein Eigenbau", "SNES") == (None, "keine")
          and RA.ra_im_katalog("Mein Eigenbau", "SNES") is False)
    check("dafuer keine weitere Abfrage", len(abfragen) == n)
    netz[0] = False
    check("ohne Netz genuegt der Katalog auf der Karte",
          RA.ra_nummer_holen({}, "Terranigma", "SNES") == (12, ""))
    check("ohne Netz und ohne Katalog: das Netz ist der Grund",
          RA.ra_nummer_holen({}, "Tetris DX", "GBC") == (None, "netz"))
    netz[0], ra_da[0] = True, False
    check("RA antwortet nicht: ebenso",
          RA.ra_nummer_holen({}, "Tetris DX", "GBC") == (None, "netz"))
    ra_da[0] = True
    check("und beim naechsten Mal klappt es",
          RA.ra_nummer_holen({}, "Tetris DX", "GBC") == (61, ""))

    print("Test 3: Neo Geo steht bei RA unter Arcade")
    d = json.load(open(PFAD, encoding="utf-8"))
    d["spiele"]["NEOGEO"] = {"metal slug": 141}
    d["geholt"]["NEOGEO"] = time.time()
    json.dump(d, open(PFAD, "w", encoding="utf-8"))
    check("der alte Katalog vom Neo Geo Pocket zaehlt nicht mehr",
          RA.ra_im_katalog("Metal Slug", "NEOGEO") is None)
    check("Metal Slug kommt aus dem Arcade-Katalog",
          RA.ra_nummer_holen({}, "Metal Slug (mslug)", "NEOGEO") == (271, ""))
    check("und die Fassung fuer Neo Geo geht vor",
          RA.ra_nummer_holen({}, "Double Dragon (doubledr)",
                             "NEOGEO") == (273, ""))

    print("Test 4: ein alter Katalog")
    d = json.load(open(PFAD, encoding="utf-8"))
    d["geholt"]["SNES"] = time.time() - RA.RA_SPIELNUMMERN_TTL - 5
    json.dump(d, open(PFAD, "w", encoding="utf-8"))
    SPIELE[3].append(("Ganz Neu", 99))
    n = len(abfragen)
    check("ein Treffer gilt weiter, ohne Abfrage",
          RA.ra_nummer_holen({}, "Terranigma", "SNES") == (12, "")
          and len(abfragen) == n)
    check("fehlt das Spiel, wird neu geholt",
          RA.ra_im_katalog("Ganz Neu", "SNES") is None
          and RA.ra_nummer_holen({}, "Ganz Neu", "SNES") == (99, ""))
    liest = []
    _l = RA._spielnummern_laden
    RA._spielnummern_laden = lambda p=None: liest.append(p) or _l(p)
    RA.ra_im_katalog("Terranigma", "SNES")
    liest[:] = []
    for _i in range(20):
        RA.ra_im_katalog("Terranigma", "SNES")
    RA._spielnummern_laden = _l
    check("20-mal gefragt, die Datei dabei nicht neu gelesen", not liest,
          len(liest))

    print("Test 5: im Kontextmenue und auf der Taste")
    f = H.make_frontend(page=1)
    f._ra_lookup = {}
    f.cats = [("SNES", {"folders": {}, "items": []}, "SNES")]
    f.cat_i = f.item_i = 0
    DA = ("Terranigma", "game", ("/r/t.sfc", "SNES", "SNES", "x"))
    WEG = ("Mein Eigenbau", "game", ("/r/m.sfc", "SNES", "SNES", "x"))
    GBA = ("Irgendein GBA-Spiel", "game", ("/r/g.gba", "GBA", "GBA", "x"))
    check("bekanntes Spiel ja, unbekanntes nein",
          f._erfolge_moeglich(DA) and not f._erfolge_moeglich(WEG))
    check("Katalog fehlt noch: der Punkt steht da", f._erfolge_moeglich(GBA))
    check("Ordner, Arcade, nichts: nein", not any(
        f._erfolge_moeglich(x) for x in (
            ("Hacks/", "folder", "Hacks"), ("X", "core", "/a/x.mra"), None)))
    fm.ra_enabled = lambda: False
    check("RA nicht eingerichtet: kein Punkt, und die Taste sagt es",
          not f._erfolge_moeglich(DA)
          and f.erfolge_zeigen(DA) == TR.t("ra_showcase_not_setup"))
    fm.ra_enabled = lambda: True
    gezeigt, gesagt = [], []
    f.draw_ra_showcase_screen = lambda n, g: gezeigt.append((n, g))
    f.draw = lambda message=None, **_k: gesagt.append(message)
    check("zeigt die Liste auch ohne eigenen Erfolg",
          f.erfolge_zeigen(DA) is None and gezeigt == [("Terranigma", 12)])
    check("und sagt sonst, dass es nichts gibt",
          f.erfolge_zeigen(WEG) == TR.t("ra_showcase_none"))
    gesagt[:] = []
    ra_da[0] = False
    check("ohne Katalog: erst 'laedt', dann der wahre Grund",
          f.erfolge_zeigen(GBA) == TR.t("ra_showcase_netz")
          and gesagt == [TR.t("ra_showcase_loading")], gesagt)
    ra_da[0] = True
    q = open(os.path.join(_HIER, "..", "frontend", "frontend.py"),
             encoding="utf-8").read()
    zweig = q.split('elif act == "ra_showcase":')[1].split(
        'elif act == "ok":')[0]
    check("Menue und Taste nehmen denselben Weg",
          q.count('t("ctx_erfolge"), "ra_showcase"') == 1
          and zweig.count("self.erfolge_zeigen(") == 1
          and INP.KEYMAP.get(INP.KEY_F6) == "ra_showcase")
    del f.draw_ra_showcase_screen, f.draw

    print("Test 6: die Liste steht sofort, die Icons kommen nach")
    ART.BADGE_DIR = os.path.join(TMP, "badges")
    frei = threading.Event()
    faeden, leitungen = set(), []

    class Antwort(object):
        status = 200

        def __init__(self, pfad):
            self.pfad = pfad

        def read(self):
            return b"\x89PNG" + self.pfad.encode()

    class Leitung(object):
        def __init__(self, netloc, timeout=None):
            leitungen.append(netloc)

        def request(self, _m, pfad, headers=None):
            faeden.add(threading.current_thread().name)
            if "b7" in pfad:
                raise ConnectionResetError("zu")
            self.pfad = pfad

        def getresponse(self):
            frei.wait(10)
            return Antwort(self.pfad)

        def close(self):
            pass
    http.client.HTTPSConnection = Leitung
    ERF = [("Erfolg %d" % i, "x", 5, "b%d" % i, False, None, False)
           for i in range(40)]
    fm.fetch_ra_game_achievements_cached = lambda *_a, **_k: list(ERF)

    class Badges(ART.BadgeCache):
        def get(self, name):
            geholt.append((name, frei.is_set()))
            return None
    geholt = []
    fm.BADGES = Badges()
    bilder = []
    _flip = f.fb.flip
    f.fb.flip = lambda *a, **k: bilder.append(frei.is_set())
    runden = []

    class Pad(object):
        def read_action(self, timeout=None):
            runden.append(timeout)
            if len(runden) == 2:
                frei.set()
            if timeout is None or len(runden) > 60:
                return "back"
            time.sleep(0.02)
            return None
    f.inp = Pad()
    t0 = time.monotonic()
    f.draw_ra_showcase_screen("Spiel", 1)
    check("die Liste ist da, bevor ein Icon da ist",
          bilder[:2] == [False, False], bilder[:4])
    check("danach wird neu gezeichnet", True in bilder, bilder)
    check("am Ende wartet es wieder ohne Takt auf eine Taste",
          runden[-1] is None and len(runden) < 50, runden[-3:])
    check("das Laden laeuft nie im Hauptfaden",
          faeden and all(n == "ra-icons" for n in faeden), faeden)
    check("fehlt ein Icon noch, wartet das Bild nicht darauf",
          geholt and all(fertig for _n, fertig in geholt), geholt[:3])
    da = set(os.listdir(ART.BADGE_DIR))
    check("39 Icons liegen auf der Karte, das kaputte nicht",
          len(da) == 39 and "b7.png" not in da, len(da))
    check("wenige Verbindungen statt einer je Icon", len(leitungen) <= 6,
          len(leitungen))
    n = len(leitungen)
    ERF[:] = [x for x in ERF if x[3] != "b7"]
    runden[:] = []
    f.draw_ra_showcase_screen("Spiel", 1)
    check("beim zweiten Mal wird nichts mehr geladen",
          len(leitungen) == n and runden == [None], runden)
    f.fb.flip = _flip
    b = ART.BadgeCache()
    check("fremde Zeichen im Namen werden nie geladen",
          b.fehlend(["../x", "a/b", "", None, "neu", "neu"]) == ["neu"])
    stop = threading.Event()
    stop.set()
    b.holen(["neu"], stop)
    check("ein Stopp wirkt sofort", b.fehlend(["neu"]) == ["neu"])
finally:
    (RA._ra_json, RA.load_ra_config, RA._has_network,
     RA.RA_SPIELNUMMERN_FILE, ART.BADGE_DIR, http.client.HTTPSConnection,
     fm.ra_enabled, fm.fetch_ra_game_achievements_cached, fm.BADGES) = _alt
    shutil.rmtree(TMP, True)

print()
print("FEHLGESCHLAGEN: %d" % len(fails) if fails else "ALLES OK")
sys.exit(1 if fails else 0)
