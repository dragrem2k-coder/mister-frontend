#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 454: ein geloeschtes Spiel verschwindet, ohne neu einzulesen.

NUTZER: "das loeschen der spiele dauert immer etwas kann man das
beschleunigen ?"

Der Massstab ist ueberall derselbe: nach dem schnellen Weg muss Dragend
genau das wissen, was ein vollstaendiges Neu-Einlesen ergaebe - Liste,
Cache-Datei, Fingerabdruck, Arcade-Baum, Fassungen.

  1  Konsole: schneller Weg, Ergebnis wie neu eingelesen
  2  wann doch neu gelesen wird (Ordnerstruktur, fremde Aenderung)
  3  Arcade: Baum, Fassungen, Merker der ZIPs
  4  der ROM-Waechter liest danach nicht noch einmal
  5  Favoriten, Zuletzt gespielt, Sammlungen
  6  der Merker der .mra: neue Sitzung, Update All, Abbruch, Leerlauf
"""
import os
import pickle
import random
import shutil
import sys
import tempfile
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.arcade as AR                                          # noqa: E402
import fe.game_state as GS                                      # noqa: E402
import fe.rom_loeschen as RL                                    # noqa: E402
import fe.scan as SCAN                                          # noqa: E402
import fe.versionen as VER                                      # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (str(info)[:600],)))
    if not ok:
        fehler.append(was)


TMP = os.path.realpath(tempfile.mkdtemp())
M = os.path.join(TMP, "media")
SD, U0 = os.path.join(M, "fat"), os.path.join(M, "usb0")
RL.MEDIEN, RL.SD = M, SD
RL._da = lambda p: p in (SD, U0)
RL.KORB_DATEI = SD + "/frontend/rom_papierkorb.json"
RL.SCHALTER = SD + "/frontend/rom_loeschen_an"
RL.MRA_MERKER = SD + "/frontend/mra_zips.pkl"
SNES, NES, ARC = U0 + "/games/SNES", SD + "/games/NES", SD + "/_Arcade"
MAME = U0 + "/games/mame"


def leg(pfad, inhalt="x"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w") as f:
        f.write(inhalt)
    return pfad


def mra(pfad, zips):
    return leg(pfad, '<misterromdescription><rbf>x</rbf><rom index="0" '
               'zip="%s"><part name="a"/></rom></misterromdescription>'
               % zips)


def alt_machen(ordner=None):
    """Die Zeiten der Ordner zurueckdrehen - der Fingerabdruck kennt nur
    ganze Sekunden, und der Test ist schneller."""
    for o in ordner or [d for d, _o, _f in os.walk(M)]:
        st = os.stat(o)
        os.utime(o, (st.st_atime, st.st_mtime - 100))


def flach(node):
    """Ein Baum ohne die "_"-Merker, zum Vergleichen."""
    return ([tuple(it) for it in node["items"]],
            dict((n, flach(s)) for n, s in node["folders"].items()))


try:
    os.makedirs(SD + "/frontend")
    open(RL.SCHALTER, "w").close()
    for i in range(40):
        leg(SNES + "/Spiel %02d (%s).sfc" % (i // 2, ("USA", "Europe")[i % 2]))
        leg(NES + "/Nes %02d.nes" % i)
    for i in range(6):
        leg(SNES + "/Hacks/Hack %d.sfc" % i)
    for i in range(3):
        leg(SNES + "/Drei/Dreier %d.sfc" % i)
    leg(SNES + "/Eigener/Allein.sfc")
    for i in (1, 2):                 # derselbe Ordner auf der Karte
        leg(SD + "/games/SNES/Hacks/Karte %d.sfc" % i)
    for i in range(12):
        mra(ARC + "/Automat %02d.mra" % i, "a%d.zip|qsound.zip" % i)
        leg(MAME + "/a%d.zip" % i)
        for v in range(3):
            mra(ARC + "/_alternatives/_A%02d/Automat %02d (v%d).mra"
                % (i, i, v), "a%d.zip|b%d%d.zip" % (i, i, v))
            leg(MAME + "/b%d%d.zip" % (i, v))
    mra(ARC + "/_alternatives/_Nur/Ohne Haupt.mra", "a0.zip")
    for n in ("World", "USA"):
        mra(ARC + "/Zwilling (%s).mra" % n, "zw.zip")
    sys.modules["fe.paths"].GAMES_BASES = [SD + "/games", U0 + "/games"]
    SCAN.GAMES_CACHE = SD + "/frontend/games_cache.pkl"
    SCAN.ARCADE_TREE_CACHE = SD + "/frontend/arcade.pkl"
    SCAN.BASE = SD
    GS.RECENT_FILE = SD + "/frontend/recent.json"
    GS.FAVORITES_FILE = SD + "/frontend/favoriten.json"
    AR.ALTE_ROM_ORDNER = ()
    alt_machen()
    fe = H.make_frontend(page=0)
    fe.build_categories(force_rescan=True)
    antw = []
    fe._wizard_choice = lambda *a, **k: antw.pop(0)
    fe._textseite = lambda *a, **k: None
    fe._ne_warten = lambda: "ok"
    _fortschritt = fe._aufr_fortschritt
    fe._aufr_fortschritt = lambda k, **_kw: (lambda *a: False)
    gebaut = []
    _bauen = fe.build_categories
    fe.build_categories = lambda *a, **k: (gebaut.append(1),
                                           _bauen(*a, **k))[1]

    def geh(sk, *weg):
        fe.cat_i = [c[2] for c in fe.cats].index(sk)
        fe.page, fe.nav_path = 1, list(weg)
        fe.item_i = fe.scroll = 0

    def liste():
        return [it[0] for it in fe._display_items()]

    def loesche(name, *a):
        """-> (Meldung, schneller Weg?)"""
        fe.item_i = next(i for i, n in enumerate(liste())
                         if n.startswith(name))
        antw[:] = list(a) or [1]
        gebaut[:] = []
        r = fe.rom_loeschen_dialog()
        return r, not gebaut

    def knoten(sk, cats=None):
        return next(c[1] for c in cats or fe.cats if c[2] == sk)

    def stimmt():
        """Was Dragend jetzt weiss, gegen das, was wirklich da ist."""
        raus = []
        sig, per = SCAN._games_signature()
        wahr = SCAN._scan_games_disk()
        csig, cper, handle = SCAN._cache_kopf_lesen()
        if [tuple(e) for e in csig] != [tuple(e) for e in sig]:
            raus.append(("Fingerabdruck", set(csig) ^ set(sig)))
        if cper != per:
            raus.append(("je System", cper, per))
        for was, cats in (("Datei", SCAN._cache_systeme_lesen(handle)),
                          ("Speicher", SCAN._SPEICHER["cats"] or ())):
            if [(c[0], c[2]) for c in cats] != [(c[0], c[2]) for c in wahr]:
                raus.append((was, "Systeme", [c[2] for c in cats]))
        for _d, node, sk in wahr:
            for was, n in (("Datei", knoten(sk, SCAN._cache_systeme_lesen(
                    handle))), ("Menue", knoten(sk)),
                    ("Speicher", knoten(sk, SCAN._SPEICHER["cats"]))):
                if flach(n) != flach(node):
                    raus.append((was, sk))
        if fe._romwacht.stand != per:
            raus.append(("ROM-Waechter",))
        return raus

    print("Test 1: Konsole")
    geh("SNES")
    fe.item_i = 9
    r, flott = loesche("Spiel 04", 0, 1)
    check("eine Fassung: ohne neu einzulesen", flott and r is not None)
    check("  alles wie neu eingelesen", stimmt() == [], stimmt())
    check("  die andere Fassung steht an ihrer Stelle",
          liste()[fe.item_i].startswith("Spiel 04"), liste()[fe.item_i])
    r, flott = loesche("Spiel 07", 1, 1)
    check("alle Fassungen: weg", flott and stimmt() == []
          and not any(n.startswith("Spiel 07") for n in liste()), stimmt())
    r, flott = loesche("Allein")
    check("Spiel im eigenen Ordner: samt Ordner", flott and stimmt() == []
          and not os.path.exists(SNES + "/Eigener"), stimmt())
    geh("SNES", "Hacks")
    alt_machen()
    fe.build_categories()
    geh("SNES")
    vorher = fe._ordner_zahlen()["Hacks"]
    geh("SNES", "Hacks")
    r, flott = loesche("Hack 3")
    check("im Unterordner", flott and stimmt() == [] and fe.nav_path
          == ["Hacks"] and "Hack 3" not in liste() and "Karte 1" in liste(),
          (flott, stimmt(), liste()))
    geh("SNES")
    check("  der Ordner darueber zaehlt eins weniger",
          fe._ordner_zahlen()["Hacks"] == vorher - 1)
    geh("SNES", "Hacks")
    r, flott = loesche("Karte 2")
    check("  auf der Karte bleibt dort eines: neu gelesen, es rueckt hoch",
          not flott and stimmt() == [] and "Karte 1" not in liste(),
          (flott, stimmt(), liste()))
    check("  und so liest es auch die naechste Sitzung",
          "Hack 3" not in str(flach(knoten("SNES", SCAN._cache_systeme_lesen(
              SCAN._cache_kopf_lesen()[2])))))
    v = os.stat(SCAN.GAMES_CACHE).st_mtime_ns
    fe.build_categories()
    check("der naechste Neuaufbau liest nichts neu",
          os.stat(SCAN.GAMES_CACHE).st_mtime_ns == v and stimmt() == [])
    geh("NES")
    zufall = random.Random(454)
    gut = []
    for _ in range(12):
        fe.item_i = zufall.randrange(len(liste()))
        r, flott = loesche(liste()[fe.item_i])
        gut.append(flott and stimmt() == [])
    check("zwoelf nacheinander", all(gut), gut)
    fe.item_i, fe.scroll = len(liste()) - 1, len(liste()) - 5
    r, flott = loesche(liste()[-1])
    check("das letzte in der Liste: die Markierung bleibt darin",
          flott and fe.item_i == len(liste()) - 1
          and 0 <= fe.scroll <= fe.item_i, (fe.item_i, fe.scroll))

    print("Test 2: wann doch neu gelesen wird")
    geh("SNES", "Drei")
    loesche("Dreier 0")
    alt_machen()
    fe.build_categories()
    geh("SNES", "Drei")
    r, flott = loesche("Dreier 1")
    check("Ordner mit nur noch einem Spiel: neu gelesen, richtig",
          not flott and stimmt() == [] and "Dreier 2" in liste(),
          (flott, stimmt(), liste()))
    alt_machen()
    fe.build_categories()
    geh("SNES")
    leg(SNES + "/Neu dazu.sfc")
    r, flott = loesche("Spiel 10", 1, 1)
    check("inzwischen kam ein Spiel dazu: es fehlt nicht", not flott
          and "Neu dazu" in liste() and stimmt() == [], (flott, stimmt()))
    alt_machen()
    fe.build_categories()
    geh("SNES")
    leg(NES + "/Fremd.nes")
    r, flott = loesche("Spiel 11", 1, 1)
    csig = SCAN._cache_kopf_lesen()[0]
    check("... in einem anderen System: das faellt weiterhin auf",
          flott and csig != SCAN._games_signature()[0])
    fe.build_categories()
    check("    und wird nachgelesen", stimmt() == [], stimmt())
    datei = [SNES + "/Spiel 12 (USA).sfc"]
    check("vorbereiten: ja, wenn alles passt",
          SCAN.weg_vorbereiten(datei) is not None)
    st = os.stat(SNES)
    os.utime(SNES, (1, 1))
    check("  nein, wenn der Ordner eine andere Zeit hat",
          SCAN.weg_vorbereiten(datei) is None)
    os.utime(SNES, ns=(st.st_atime_ns, st.st_mtime_ns))
    st = os.stat(SCAN.GAMES_CACHE)
    os.utime(SCAN.GAMES_CACHE, (1, 1))
    check("  nein, wenn die Cache-Datei eine andere ist",
          SCAN.weg_vorbereiten(datei) is None)
    os.utime(SCAN.GAMES_CACHE, ns=(st.st_atime_ns, st.st_mtime_ns))
    check("  nein, wenn die Datei zu keinem System gehoert",
          SCAN.weg_vorbereiten([U0 + "/privat/x.sfc"]) is None)
    with open(SCAN.GAMES_CACHE, "ab") as f:
        f.write(b"kaputt")
    geh("SNES")
    r, flott = loesche("Spiel 12", 1, 1)
    check("Cache-Datei beschaedigt: neu gelesen", not flott
          and stimmt() == [], (flott, stimmt()))
    _schreib = SCAN._cache_teil_schreiben
    SCAN._cache_teil_schreiben = lambda *a: (_ for _ in ()).throw(
        OSError("voll"))
    r, flott = loesche("Spiel 13", 1, 1)
    SCAN._cache_teil_schreiben = _schreib
    check("Schreiben geht nicht: neu gelesen", not flott
          and "Spiel 13 (USA)" not in str(flach(knoten("SNES"))),
          (flott, stimmt()))
    _replace, n = os.replace, RL.stand()[0]
    os.replace = lambda a, b: (_ for _ in ()).throw(OSError("ro")) \
        if str(b).endswith(".sfc") and KORB in str(b) else _replace(a, b)
    KORB = RL.KORB_NAME
    r, flott = loesche("Spiel 14", 1, 1)
    os.replace = _replace
    check("Verschieben geht nicht: alles bleibt", r == fm.t(
        "rl_grund_schreibschutz") and any(x.startswith("Spiel 14")
                                          for x in liste())
          and RL.stand()[0] == n and stimmt() == [], (r, stimmt()))

    print("Test 3: Arcade")

    def arcade_stimmt():
        raus = []
        wahr = SCAN._arcade_folder_tree(ARC)
        with open(SCAN.ARCADE_TREE_CACHE, "rb") as f:
            m = pickle.load(f)
        if flach(m["node"]) != flach(wahr) \
                or m["sig"] != int(os.path.getmtime(ARC)):
            raus.append("Datei")
        node = knoten("ARCADE")
        if flach(node) != flach(wahr):
            raus.append("Menue")
        # die Fassungen: nachgezogen gegen frisch gerechnet
        fa = fe._alternativen_von(node)
        if fa != fe._alternativen_von(wahr):
            raus.append("Fassungen")
        ist = VER.buendeln(node["items"], extra=fa)
        merk, VER._letzte[0] = VER._letzte[0], None
        if ist != VER.buendeln(wahr["items"],
                               extra=fe._alternativen_von(wahr)):
            raus.append("Gruppen")
        VER._letzte[0] = merk
        return raus
    geh("ARCADE")
    liste()
    gerechnet = []
    _schritte = VER.gruppen_schritte
    VER.gruppen_schritte = lambda *a, **k: (gerechnet.append(1),
                                            _schritte(*a, **k))[1]
    r, flott = loesche("Automat 03", 0, 1)
    check("nur diese Fassung: ohne neu zu bauen", flott
          and arcade_stimmt() == [], (flott, arcade_stimmt()))
    n = len(gerechnet)
    r, flott = loesche("Automat 05", 1, 1)
    n = len(gerechnet) - n
    check("alle Fassungen", flott and arcade_stimmt() == []
          and not any(x.startswith("Automat 05") for x in liste())
          and not os.path.exists(MAME + "/a5.zip")
          and not os.path.exists(MAME + "/b51.zip"), arcade_stimmt())
    check("  ohne alle Fassungen neu zu gruppieren",
          VER._letzte[0] is not None and n == 0, n)
    check("  gelesen wurde dafuer keine einzige .mra",
          fe._rl_nutzung.gelesen == 0)
    r, flott = loesche("Automat 06", 1, 1)
    check("  ein leerer Ordner in _alternatives geht aus der Liste",
          "_A06" not in knoten("ARCADE")["folders"]["_alternatives"][
              "folders"] and arcade_stimmt() == [], arcade_stimmt())
    r, flott = loesche("Zwilling", 0, 1)
    check("  von zweien bleibt eines: keine Auswahl mehr", flott
          and arcade_stimmt() == [] and sum(
              x.startswith("Zwilling") for x in liste()) == 1,
          arcade_stimmt())
    VER.gruppen_schritte = _schritte
    mra(ARC + "/Neuer.mra", "neu.zip")
    os.utime(ARC, (5000, 5000))
    r, flott = loesche("Automat 07", 1, 1)
    check("inzwischen kam eins dazu: neu gelesen, es fehlt nicht",
          not flott and "Neuer" in liste() and arcade_stimmt() == [],
          (flott, arcade_stimmt()))
    check("keine gemerkten Gruppen: kein Absturz, neu gerechnet",
          (VER._letzte.__setitem__(0, None), VER.gruppen_ohne({"x"}))[1]
          is False)
    r, flott = loesche("Automat 08", 1, 1)
    check("  und das Ergebnis stimmt", flott and arcade_stimmt() == [],
          arcade_stimmt())

    print("Test 4: der ROM-Waechter")
    wache = fe._rom_melder
    fe._rom_melder_starten()
    fe._rom_auto_offen = None
    fe._rom_sk_offen = set()
    if wache.aktiv:
        alt_machen()
        fe.build_categories()
        wache.abholen()
        geh("SNES")
        loesche("Spiel 15", 1, 1)
        check("unser eigenes Loeschen meldet er nicht",
              wache.abholen() == set() and not fe._rom_auto_offen
              and not fe._rom_sk_offen, (fe._rom_auto_offen,
                                         fe._rom_sk_offen))
        leg(NES + "/Kopiert.nes")
        loesche("Spiel 16", 1, 1)
        check("eine fremde Aenderung zur selben Zeit schon",
              fe._rom_sk_offen == {"NES"} and fe._rom_auto_offen == "NES",
              (fe._rom_auto_offen, fe._rom_sk_offen))
        fe._rom_auto_offen, fe._rom_sk_offen = None, set()
    else:
        print("  (kein inotify auf diesem Rechner)")
    fe._romwacht.naechster_blick = 0
    fe.build_categories()
    geh("SNES")
    loesche("Spiel 17", 1, 1)
    check("auch der Blick auf die Ordner sieht nichts Neues",
          fe._romwacht.auswerten(fe._romwacht.messen(), 1.0) is None
          and not fe._romwacht.geaendert_sk, fe._romwacht.geaendert_sk)

    print("Test 5: Favoriten, Zuletzt gespielt, Sammlungen")
    alt_machen()
    fe.build_categories()
    geh("NES")
    a, b = fe._display_items()[:2]
    for it in (a, b):
        GS.toggle_favorite(it[0], it[2])
        GS.record_recent(it[0], it[2])
    fe._favorites_set = {a[0], b[0]}
    fe.build_categories()
    knoten_s = {"folders": {}, "items": [a, b]}
    fe.cats.append(("Sammlung (2)", knoten_s, None))
    fe._ra_categories_dirty = False
    geh("NES")
    r, flott = loesche(a[0])

    def kat(schl):
        return [it[0] for c in fe.cats if c[0] == fm.t(schl)
                for it in c[1]["items"]]
    check("aus allen Listen, ohne neu zu bauen", flott
          and kat("favorites_cat") == [b[0]] and kat("recent_cat") == [b[0]]
          and [it[0] for it in knoten_s["items"]] == [b[0]]
          and a[0] not in fe._favorites_set and b[0] in fe._favorites_set,
          (flott, kat("favorites_cat"), kat("recent_cat")))
    check("  die Zahl der Sammlung kommt im naechsten ruhigen Moment",
          fe._ra_categories_dirty)
    check("  und man steht noch in derselben Kategorie",
          fe.cats[fe.cat_i][2] == "NES")
    fe.cats = [c for c in fe.cats if c[1] is not knoten_s]
    fe._ra_categories_dirty = False
    r, flott = loesche(b[0])
    check("das letzte: Favoriten und Zuletzt gespielt verschwinden",
          flott and not [c for c in fe.cats if c[0] in (
              fm.t("favorites_cat"), fm.t("recent_cat"),
              fm.t("continue_cat"))] and fe.cats[fe.cat_i][2] == "NES",
          [c[0] for c in fe.cats])
    c = fe._display_items()[0]
    GS.toggle_favorite(c[0], c[2])
    fe.build_categories()
    fe.cat_i = [x[0] for x in fe.cats].index(fm.t("favorites_cat"))
    fe.page, fe.nav_path = 1, []
    r, flott = loesche(c[0])
    check("in den Favoriten geloescht: auch im System weg, Seite stimmt",
          c[0] not in str(flach(knoten("NES"))) and fe.page == 0
          and stimmt() == [], (fe.page, stimmt()))

    print("Test 6: der Merker der .mra")
    A2 = ARC + "/Automat 09.mra"
    nz = RL.ZipNutzung(merker=RL.MRA_MERKER)
    nz.lesen()
    nz.speichern()
    check("neue Sitzung: nichts wird noch einmal gelesen", nz.gelesen == 0
          and nz.nennen({"a9.zip"})["a9.zip"], nz.gelesen)
    DL = leg(SD + "/Scripts/.config/downloader/downloader.log", "1")
    zeit = os.stat(ARC).st_mtime_ns
    with open(A2, "a") as f:
        f.write('<!-- zip="a10.zip" -->')
    check("  (Ausgangslage: der Ordner verraet das Ueberschreiben nicht)",
          os.stat(ARC).st_mtime_ns == zeit)
    nz = RL.ZipNutzung(merker=RL.MRA_MERKER).lesen()
    check("Update All hat gearbeitet: die ueberschriebene faellt auf",
          nz.gelesen == 1 and A2 in nz.nennen({"a10.zip"})["a10.zip"],
          nz.gelesen)
    check("  danach wieder nichts", RL.ZipNutzung(
        merker=RL.MRA_MERKER).lesen().gelesen == 0)
    os.remove(RL.MRA_MERKER)
    nz = RL.ZipNutzung(merker=RL.MRA_MERKER)
    try:
        nz.lesen(lambda nr, alle: nr >= 20)
        check("Abbruch", False)
    except RL.Abgebrochen:
        erst = nz.gelesen
        nz = RL.ZipNutzung(merker=RL.MRA_MERKER).lesen()
        alle = sum(f.endswith(".mra") for _d, _o, fs in os.walk(ARC)
                   for f in fs)
        check("Abbruch: das Gelesene gilt, nur der Rest kommt dazu",
              0 < erst < alle and nz.gelesen == alle - erst,
              (erst, nz.gelesen, alle))
    with open(RL.MRA_MERKER, "wb") as f:
        f.write(b"kaputt")
    nz = RL.ZipNutzung(merker=RL.MRA_MERKER).lesen()
    check("kaputter Merker: neu gelesen", nz.gelesen == alle, nz.gelesen)
    _sd = os.scandir
    RL.os.scandir = lambda p=".": (_ for _ in ()).throw(OSError("x")) \
        if str(p).endswith("_A10") else _sd(p)
    nz = RL.ZipNutzung().lesen()
    RL.os.scandir = _sd
    check("ein Ordner unlesbar: zaehlt als unbekannt, ZIPs bleiben",
          nz.unlesbar == 1, nz.unlesbar)

    bilder = []
    fe._draw_prewarm_progress = lambda *a, **k: bilder.append(1)
    fe.inp.read_action = lambda *a, **k: None
    melden = _fortschritt("rl_prueft", erst_nach=0.4)
    melden(0, 1)
    kurz = len(bilder)
    H.NOW[0] += 0.5
    melden(1, 2)
    check("ein kurzes Pruefen blitzt nicht auf, ein langes zeigt sich",
          (kurz, len(bilder)) == (0, 1), (kurz, len(bilder)))

    os.remove(RL.MRA_MERKER)
    fe._rl_nutzung, fe._rl_vorab = None, False
    fe._last_input_time = H.NOW[0]
    check("Leerlauf: nicht, solange bedient wird", not fe._rl_vorab_tick())
    fe._last_input_time = H.NOW[0] - 60
    os.remove(RL.SCHALTER)
    check("  und nicht, wenn Loeschen aus ist", not fe._rl_vorab_tick()
          and fe._rl_nutzung is None)
    open(RL.SCHALTER, "w").close()
    fe.RL_VORAB_S = 0.0
    n = 0
    while fe._rl_vorab_tick() and n < 5000:
        n += 1
    check("  sonst in kleinen Schritten, bis alles gelesen ist",
          n > alle and fe._rl_nutzung.gelesen == alle
          and os.path.exists(RL.MRA_MERKER), (n, fe._rl_nutzung.gelesen))
    check("  einmal je Sitzung", not fe._rl_vorab_tick())
    fe._rl_nutzung, fe._rl_vorab = None, False
    os.remove(RL.MRA_MERKER)
    for _ in range(12):
        fe._rl_vorab_tick()
    geh("ARCADE")
    r, flott = loesche("Automat 11", 1, 1)
    check("mittendrin geloescht: der Rest wird sofort gelesen",
          fe._rl_nutzung.fertig and not os.path.exists(MAME + "/a11.zip")
          and arcade_stimmt() == [] and not fe._rl_vorab_tick())
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
