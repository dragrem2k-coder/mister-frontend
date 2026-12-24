#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 451: Spiele am MiSTer loeschen, auch Arcade.

NUTZER: "ausserdem waere es ganz nett Roms die man nicht braucht am Mister
selbst loeschen zu koennen" - "Arcade auch mit loeschen Funktion".

Gearbeitet wird auf einem nachgebauten /media mit Karte und zwei
USB-Laufwerken; was NICHT angefasst werden darf, wird vorher und nachher
Datei fuer Datei verglichen.

  1  was zu einem Spiel gehoert (Teile, .cue, Begleiter)
  2  wann es nicht geht
  3  Arcade: geteilte ZIPs, Klone, Verknuepfungen, unlesbare .mra
  4  verschieben und zurueckholen, alles oder nichts
  5  Laufwerk weg, andere Nummer, besetzt, Strom weg, kaputte Datei
  6  endgueltig loeschen - und nie ausserhalb des Papierkorbs
  7  Schalter, Menue, Kontextmenue
  8  der ganze Weg im Frontend: Konsole und Arcade, hin und zurueck
"""
import json
import os
import shutil
import sys
import tempfile
import zipfile

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.arcade as AR                                          # noqa: E402
import fe.game_state as GS                                      # noqa: E402
import fe.menu as MENU                                          # noqa: E402
import fe.paths                                                 # noqa: E402,F401
import fe.rom_loeschen as RL                                    # noqa: E402
import fe.scan as SCAN                                          # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


TMP = os.path.realpath(tempfile.mkdtemp())
M = os.path.join(TMP, "media")
SD, U0, U1 = (os.path.join(M, n) for n in ("fat", "usb0", "usb1"))
da = {SD, U0}
RL.MEDIEN, RL.SD = M, SD
RL._da = lambda p: p in da
RL.KORB_DATEI = os.path.join(SD, "frontend", "rom_papierkorb.json")
RL.MRA_MERKER = os.path.join(SD, "frontend", "mra_zips.pkl")
RL.SCHALTER = os.path.join(SD, "frontend", "rom_loeschen_an")
SNES, PSX, MAME = U0 + "/games/SNES", U0 + "/games/PSX", U0 + "/games/mame"


def leg(pfad, inhalt=b"x" * 10):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(inhalt if isinstance(inhalt, bytes) else inhalt.encode())
    return pfad


def baum(*wurzeln):
    raus = {}
    for w in wurzeln or (M,):
        for d, _o, dateien in os.walk(w):
            for n in dateien:
                p = os.path.join(d, n)
                if os.path.islink(p):
                    raus[p] = "-> " + os.readlink(p)
                else:
                    with open(p, "rb") as f:
                        raus[p] = f.read()
    raus.pop(RL.KORB_DATEI, None)
    return raus


def namen(plan):
    return sorted(os.path.basename(p) for p, _g in plan.teile)


try:
    os.makedirs(SD + "/frontend")
    os.makedirs(U1)
    print("Test 1: was zu einem Spiel gehoert")
    mario = leg(SNES + "/Mario.sfc", b"M" * 100)
    leg(SNES + "/Mario 2.sfc")
    leg(SD + "/saves/SNES/Mario.sav", b"stand")
    E = {".sfc", ".smc"}
    W = [SNES, PSX]
    p = RL.plan_spiel(mario, E, W, "SNES")
    check("eine Datei", namen(p) == ["Mario.sfc"] and p.groesse == 100
          and p.hindernis is None)
    zelda = leg(SNES + "/Zelda/Zelda.sfc")
    for n in ("Zelda.msu", "Zelda-1.pcm", "Zelda-22.pcm", "Zelda Karte.png",
              "Zelda-x.pcm"):
        leg(SNES + "/Zelda/" + n)
    p = RL.plan_spiel(zelda, E, W, "SNES")
    check("MSU-1: Musik gehoert dazu, fremde Dateien nicht", namen(p)
          == ["Zelda-1.pcm", "Zelda-22.pcm", "Zelda.msu", "Zelda.sfc"],
          namen(p))
    leg(SNES + "/Zelda/zelda.smc")
    p = RL.plan_spiel(zelda, E, W, "SNES")
    check("zweites Spiel mit demselben Namen: Musik bleibt",
          namen(p) == ["Zelda.sfc"], namen(p))
    os.remove(SNES + "/Zelda/zelda.smc")
    for i in (1, 2):
        leg(PSX + "/FF7/FF7 (Disc %d).cue" % i,
            'FILE "FF7 (Disc %d) (Track 1).bin" BINARY\r\n  TRACK 01\r\n'
            'FILE "FF7 (Disc %d) (track 2).BIN" BINARY\n'
            'FILE "../../SNES/Mario.sfc" BINARY\nFILE "gemeinsam.bin" B\n'
            % (i, i))
        leg(PSX + "/FF7/FF7 (Disc %d) (Track 1).bin" % i)
        leg(PSX + "/FF7/FF7 (Disc %d) (Track 2).bin" % i)
    leg(PSX + "/FF7/gemeinsam.bin")
    leg(PSX + "/FF7/FF7 (Disc 1).sbi")
    D = [PSX + "/FF7/FF7 (Disc %d).cue" % i for i in (1, 2)]
    C = {".cue", ".chd"}
    p = RL.plan_spiel(D[0], C, W, "PSX", D)
    check("beide Discs mit allen Spuren, nichts von ausserhalb",
          len(p.teile) == 8 and "Mario.sfc" not in namen(p)
          and "gemeinsam.bin" in namen(p) and "FF7 (Disc 1).sbi" in namen(p),
          namen(p))
    p = RL.plan_spiel(D[0], C, W, "PSX")
    check("nur Disc 1: was Disc 2 auch braucht, bleibt",
          "gemeinsam.bin" not in namen(p) and len(p.teile) == 4, namen(p))

    print("Test 2: wann es nicht geht")

    def grund(pfad, **k):
        p = RL.plan_spiel(pfad, k.pop("e", E), k.pop("w", W),
                          k.pop("sk", "SNES"), **k)
        return p.hindernis and p.hindernis[0]
    arch = SNES + "/Sammlung.zip"
    with zipfile.ZipFile(arch, "w") as z:
        for n in ("a/Eins.sfc", "Zwei.sfc", "Lies mich.txt"):
            z.writestr(n, "x")
    allein = SNES + "/Allein.zip"
    with zipfile.ZipFile(allein, "w") as z:
        z.writestr("Allein.sfc", "x")
        z.writestr("Lies mich.txt", "x")
    zn = SCAN._zip_namen
    p = RL.plan_spiel(arch + "/a/Eins.sfc", E, W, "SNES", zip_namen=zn)
    check("Archiv mit weiteren Spielen: nein, mit Zahl", p.hindernis
          == ("rl_im_archiv", "Sammlung.zip", 1) and not p.teile, p.hindernis)
    p = RL.plan_spiel(allein + "/Allein.sfc", E, W, "SNES", zip_namen=zn)
    check("Archiv nur mit diesem Spiel: das ganze Archiv",
          namen(p) == ["Allein.zip"], (p.hindernis, namen(p)))
    kaputt = leg(SNES + "/Kaputt.zip", "kein zip")
    check("unlesbares Archiv", grund(kaputt + "/x.sfc", zip_namen=zn)
          == "rl_weg")
    check("Festplatten-Abbild", grund(leg(U0 + "/games/AO486/C.vhd"),
                                      sk="AO486") == "rl_abbild")
    check("Datei fehlt", grund(SNES + "/nix.sfc") == "rl_weg")
    check("ausserhalb der Spieleordner", grund(leg(U0 + "/privat/x.sfc"))
          == "rl_ausserhalb")
    check("Pfad mit .. hinaus", grund(SNES + "/../../privat/x.sfc")
          == "rl_ausserhalb")
    check("Ordner mit gleichem Anfang", grund(leg(SNES + "2/x.sfc"))
          == "rl_ausserhalb")
    os.symlink(mario, SNES + "/Link.sfc")
    check("Verknuepfung", grund(SNES + "/Link.sfc") == "rl_verknuepfung")
    check("ein Ordner ist kein Spiel", grund(SNES + "/Zelda") == "rl_weg")
    check("eine Disc fehlt: gar nicht", RL.plan_spiel(
        D[0], C, W, "PSX", D + [PSX + "/FF7/FF7 (Disc 3).cue"]).hindernis
        == ("rl_weg",))
    a, b = RL.Plan("a"), RL.plan_spiel(SNES + "/nix.sfc", E, W)
    a.aufnehmen(b)
    check("eine Fassung geht nicht: alle zusammen nicht",
          a.hindernis == ("rl_weg",))

    print("Test 3: Arcade")
    ARC = SD + "/_Arcade"
    ALT = ARC + "/_alternatives/_Street Fighter II"

    def mra(pfad, zips, mehr=""):
        return leg(pfad, '<misterromdescription><name>%s</name><rbf>x</rbf>'
                   '<rom index="0" zip="%s"><part name="a"/></rom>%s'
                   '</misterromdescription>'
                   % (os.path.basename(pfad)[:-4], zips, mehr))
    sf_w = mra(ARC + "/Street Fighter II (World).mra", "sf2.zip|qsound.zip")
    sf_u = mra(ALT + "/Street Fighter II (USA).mra", "sf2.zip|sf2ub.zip")
    pac = mra(ARC + "/Pac-Man.mra", "pacman.zip")
    mra(ARC + "/Ms. Pac-Man.mra", "mspacman.zip",
        "<!-- zip='PACMAN.ZIP' -->")
    tom = mra(ARC + "/Tom &amp; Co.mra", "a&amp;b.zip")
    dig = mra(ARC + "/Dig Dug.mra", "digdug.zip")
    mra(SD + "/_Netplay/_Arcade/Dig Dug.mra", "digdug.zip")
    mra(ARC + "/cores/kein Spiel.mra", "sf2ub.zip")
    for z in ("sf2", "sf2ub", "qsound", "pacman", "mspacman", "a&b",
              "digdug"):
        leg(MAME + "/%s.zip" % z, z)
    leg(SD + "/games/mame/sf2ub.zip", "zweite Kopie")
    leg(SD + "/config/nvram/sf2.nvm")
    os.makedirs(ARC + "/_Organized")
    os.symlink(sf_w, ARC + "/_Organized/SF2.mra")
    ORTE = [MAME, U0 + "/games/hbmame", SD + "/games/mame"]

    def zips(m):
        d = AR.mra_lesen(m)
        return [z for r in d["roms"] for z in r["zips"]]
    nutz = RL.ZipNutzung().lesen()

    def pa(*m):
        return RL.plan_arcade(m, nutz, zips, ORTE)
    p = pa(sf_w)
    check("eine Fassung: ihre ZIP braucht die andere noch",
          namen(p) == ["SF2.mra", "Street Fighter II (World).mra"]
          and ("sf2.zip", 1) in p.bleibt, (namen(p), p.bleibt))
    p = pa(sf_w, sf_u)
    check("alle Fassungen: ZIPs mit, auf beiden Laufwerken",
          namen(p) == ["SF2.mra", "Street Fighter II (USA).mra",
                       "Street Fighter II (World).mra", "sf2.zip",
                       "sf2ub.zip", "sf2ub.zip"], namen(p))
    check("  QSound gehoert zum System und bleibt",
          p.bleibt == [("qsound.zip", 0)], p.bleibt)
    check("auskommentiert zaehlt als gebraucht (GROSS geschrieben)",
          pa(pac).bleibt == [("pacman.zip", 1)])
    check("& im Namen", namen(pa(tom)) == ["Tom &amp; Co.mra", "a&b.zip"],
          namen(pa(tom)))
    jerry = mra(ARC + "/Jerry.mra", "a&amp;b.zip")
    nutz.lesen()
    check("  und ein anderes Spiel braucht sie", pa(tom).bleibt
          == [("a&b.zip", 1)], pa(tom).bleibt)
    os.remove(jerry)
    nutz.lesen()
    check("auch andere _-Ordner zaehlen", pa(dig).bleibt
          == [("digdug.zip", 1)])
    p = pa(ARC + "/_Organized/SF2.mra")
    check("ueber die Verknuepfung gewaehlt: das Spiel samt Verknuepfung",
          namen(p) == ["SF2.mra", "Street Fighter II (World).mra"])
    schlecht = mra(ARC + "/Boese.mra", "../../privat/x.zip")
    leg(U0 + "/privat/x.zip")
    nutz.lesen()
    check("ZIP-Name mit .. zeigt nicht hinaus", namen(pa(schlecht))
          == ["Boese.mra"])
    os.remove(schlecht)
    _open = open
    RL.open = lambda f, *a, **k: (_ for _ in ()).throw(OSError("x")) \
        if str(f).endswith("Ms. Pac-Man.mra") else _open(f, *a, **k)
    n2 = RL.ZipNutzung().lesen()
    del RL.open
    check("eine .mra unlesbar: keine einzige ZIP", n2.unlesbar == 1
          and namen(RL.plan_arcade([tom], n2, zips, ORTE))
          == ["Tom &amp; Co.mra"])
    gel = []
    nutz.lesen(lambda i, n: gel.append(i))
    erst = len(gel)
    nutz.lesen(lambda i, n: gel.append(i))
    check("zweites Mal: nichts neu gelesen", nutz.gelesen == 0 and erst, gel)
    neu = mra(ALT + "/Neu.mra", "sf2.zip")
    nutz.lesen()
    check("eine neue .mra wird bemerkt", ("sf2.zip", 1)
          in pa(sf_w, sf_u).bleibt)
    os.remove(neu)
    nutz.lesen()
    try:
        RL.ZipNutzung().lesen(lambda i, n: True)
        check("Abbrechen", False)
    except RL.Abgebrochen:
        check("Abbrechen", True)

    print("Test 4: hin und zurueck")
    vorher = baum()
    e, g = RL.verschieben(RL.plan_spiel(D[0], C, W, "PSX", D), "PSX",
                          wurzeln=W)
    nachher = baum()
    korb = U0 + "/dragend_papierkorb/"
    check("verschoben, auf demselben Laufwerk", g is None
          and not os.path.exists(PSX + "/FF7")
          and sum(1 for x in nachher if x.startswith(korb)) == 8)
    check("sonst wurde nichts angefasst",
          {k: v for k, v in nachher.items() if not k.startswith(korb)}
          == {k: v for k, v in vorher.items() if "/FF7/" not in k})
    check("der Systemordner bleibt, auch leer", os.path.isdir(PSX))
    check("steht im Papierkorb", RL.stand() == (1, sum(
        len(v) for k, v in vorher.items() if "/FF7/" in k)), RL.stand())
    e2, wie = RL.zurueck(e["id"])
    check("zurueck: alles genau wie vorher", wie == "ok"
          and baum() == vorher and RL.laden() == [])
    check("  und keine leeren Ordner", not os.path.exists(korb))
    e, g = RL.verschieben(pa(sf_w, sf_u), "ARCADE")
    check("Arcade ueber zwei Laufwerke", g is None
          and os.path.isdir(SD + "/dragend_papierkorb")
          and os.path.isdir(korb) and not os.path.lexists(sf_w)
          and os.path.exists(MAME + "/qsound.zip"))
    check("  zurueck, samt Verknuepfung", RL.zurueck(e["id"])[1] == "ok"
          and baum() == vorher)
    pl = RL.plan_spiel(D[0], C, W, "PSX", D)
    _re, zahl = os.replace, [0]

    def klemmt(a, b):
        if "/FF7/" in a:
            zahl[0] += 1
            if zahl[0] == 5:
                raise OSError(30, "Read-only file system")
        return _re(a, b)
    RL.os.replace = klemmt
    try:
        e, g = RL.verschieben(pl, "PSX", wurzeln=W)
    finally:
        RL.os.replace = _re
    check("mittendrin schreibgeschuetzt: alles wieder da",
          e is None and g == "schreibschutz" and baum() == vorher
          and RL.laden() == [] and not os.path.exists(korb), g)
    _sp = RL._speichern
    RL._speichern = lambda *a: (_ for _ in ()).throw(OSError("voll"))
    e, g = RL.verschieben(pl, "PSX")
    RL._speichern = _sp
    check("Karte voll: nichts bewegt", g == "karte" and baum() == vorher)
    da.discard(U0), da.discard(SD)
    check("kein Laufwerk unter /media", RL.verschieben(pl)[1] == "laufwerk"
          and baum() == vorher)
    da.update((U0, SD))
    e1, _g = RL.verschieben(RL.plan_spiel(mario, E, W), jetzt=1e9)
    leg(mario, b"neu")
    e2, _g = RL.verschieben(RL.plan_spiel(mario, E, W), jetzt=1e9)
    check("zweimal in derselben Sekunde: zwei Eintraege",
          e1["id"] != e2["id"] and len(RL.laden()) == 2)
    check("der neueste zuerst", RL.laden()[0]["id"] == e2["id"])
    RL.zurueck(e2["id"])

    print("Test 5: wenn etwas dazwischenkommt")
    check("dort liegt inzwischen etwas: bleibt im Papierkorb",
          RL.zurueck(e1["id"])[1] == "besetzt"
          and open(mario, "rb").read() == b"neu" and len(RL.laden()) == 1)
    os.remove(mario)
    da.discard(U0)
    os.rename(U0, TMP + "/weg")
    os.makedirs(U0)
    check("Laufwerk abgezogen: sagt es, vergisst nichts",
          RL.zurueck(e1["id"])[1] == "laufwerk" and len(RL.laden()) == 1)
    check("  auch beim Leeren", RL.leeren() == (0, 0)
          and len(RL.laden()) == 1)
    os.rmdir(U1)
    os.rename(TMP + "/weg", U1)
    da.add(U1)
    check("dasselbe Laufwerk mit anderer Nummer", RL.zurueck(e1["id"])[1]
          == "ok" and open(U1 + "/games/SNES/Mario.sfc", "rb").read()
          == b"M" * 100 and not os.path.exists(mario))
    os.rmdir(U0)
    os.rename(U1, U0)
    os.makedirs(U1)
    da.discard(U1), da.add(U0)
    check("alles wieder wie am Anfang", baum() == vorher)
    pl = RL.plan_spiel(D[0], C, W, "PSX", D)
    zahl[0] = 0

    class Strom(BaseException):
        pass

    def strom(a, b):
        if "/FF7/" in a:
            zahl[0] += 1
            if zahl[0] == 4:
                raise Strom()
        return _re(a, b)
    RL.os.replace = strom
    try:
        RL.verschieben(pl, "PSX")
    except Strom:
        pass
    finally:
        RL.os.replace = _re
    check("Strom weg nach drei von acht: der Papierkorb weiss es",
          len(RL.laden()) == 1 and baum() != vorher)
    check("  Zurueckholen macht es wieder ganz",
          RL.zurueck(RL.laden()[0]["id"])[1] == "ok" and baum() == vorher)
    leg(RL.KORB_DATEI, "{kaputt")
    check("kaputte Liste: leer, kein Absturz", RL.laden() == [])
    e, g = RL.verschieben(RL.plan_spiel(mario, E, W))
    check("  und sie wird aufgehoben, nicht ueberschrieben",
          open(RL.KORB_DATEI + ".kaputt").read() == "{kaputt")
    os.remove(RL.KORB_DATEI + ".kaputt")
    RL.zurueck(e["id"])

    print("Test 6: endgueltig")
    e1, _g = RL.verschieben(RL.plan_spiel(mario, E, W), jetzt=1e9)
    e2, _g = RL.verschieben(RL.plan_spiel(zelda, E, W), jetzt=2e9)
    check("einen loeschen", RL.leeren(e1["id"]) == (1, 100)
          and [x["id"] for x in RL.laden()] == [e2["id"]])
    r = RL.leeren()
    check("alle loeschen", r == (1, 40) and RL.laden() == []
          and not os.path.exists(korb), (r, os.path.exists(korb)))
    soll = {k: v for k, v in vorher.items() if k != mario
            and os.path.basename(k) not in ("Zelda.sfc", "Zelda.msu",
                                            "Zelda-1.pcm", "Zelda-22.pcm")}
    check("nur genau diese Dateien sind weg (Spielstand bleibt)",
          baum() == soll and SD + "/saves/SNES/Mario.sav" in soll)
    boese = []
    for nach, kennung in (
            (SNES + "/Mario 2.sfc", "20260101-000000"),
            (korb + "20260101-000000/../../games/SNES/Mario 2.sfc",
             "20260101-000000"),
            (korb + "../games/SNES/Mario 2.sfc", ".."),
            (SNES + "/Mario 2.sfc", "../games/SNES")):
        boese.append({"id": kennung, "titel": "x", "teile": [
            {"von": "/x", "nach": nach, "lw": U0, "g": 1}]})
    boese += [{"id": 5}, 7, {"id": "20260101-000000", "teile": []}]
    leg(RL.KORB_DATEI, json.dumps(boese))
    check("eine verdrehte Liste loescht nie ausserhalb",
          RL.laden() == [] and RL.leeren() == (0, 0) and baum() == soll)
    os.remove(RL.KORB_DATEI)
    e, _g = RL.verschieben(RL.plan_spiel(SNES + "/Mario 2.sfc", E, W))
    os.remove(e["teile"][0]["nach"])
    check("im Papierkorb von Hand geloescht: Eintrag laesst sich leeren",
          RL.leeren() == (1, 0) and RL.laden() == [])

    print("Test 7: Schalter und Menue")

    def menue():
        node = MENU.system_items()
        return [it for sub in node["folders"].values()
                for it in sub["items"] if it[1].startswith("rom_loe")
                or it[1] == "rom_papierkorb"]
    check("Vorgabe AUS, kein Papierkorb im Menue", not RL.an()
          and [i[1] for i in menue()] == ["rom_loeschen_an"])
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    spiel = ("Mario", "game", (mario, ".sfc", "SNES", None, None))
    auto = ("Pac-Man", "core", pac)
    check("AUS: nichts zu loeschen", not fe._rom_loeschbar(spiel)
          and not fe._rom_loeschbar(auto))
    antw = []
    texte = []

    def wahl(titel, optionen, *a, **k):
        texte.append((titel, list(optionen)))
        return antw.pop(0)
    fe._wizard_choice = wahl
    fe._textseite = lambda *a, **k: None
    fe._ne_warten = lambda: "back"
    check("Einschalten: B heisst nein", not fe._rom_loeschen_schalten()
          and not RL.an())
    fe._ne_warten = lambda: "ok"
    fe._rom_loeschen_schalten()
    check("Ja: an", RL.an() and [i[1] for i in menue()]
          == ["rom_loeschen_an", "rom_papierkorb"])
    check("AN: Spiel und Automat, sonst nichts", fe._rom_loeschbar(spiel)
          and fe._rom_loeschbar(auto) and not fe._rom_loeschbar(None)
          and not fe._rom_loeschbar(("O/", "folder", "O"))
          and not fe._rom_loeschbar(("C", "core", "/x.rbf"))
          and not fe._rom_loeschbar(("A", "game", ("ags", "", "AMIGA"))))
    antw[:] = [None]
    fe.kontextmenue()
    check("im Kontextmenue", fm.t("ctx_rom_loeschen") in texte[-1][1])
    fe._rom_loeschen_schalten()
    antw[:] = [None]
    fe.kontextmenue()
    check("AUS (ohne Rueckfrage): nicht mehr", not RL.an()
          and fm.t("ctx_rom_loeschen") not in texte[-1][1])
    RL.schalten()

    print("Test 8: der ganze Weg")
    leg(mario, b"M" * 100)
    leg(SNES + "/Mario 2.sfc")
    leg(SNES + "/Yoshi (Europe).sfc")
    leg(SNES + "/Yoshi (USA).sfc")
    leg(SNES + "/Hacks/Solo/Einer.sfc")
    leg(SNES + "/Hacks/Solo/Zweiter.sfc")
    sys.modules["fe.paths"].GAMES_BASES = [SD + "/games", U0 + "/games"]
    SCAN.GAMES_CACHE = SD + "/frontend/games_cache.pkl"
    SCAN.ARCADE_TREE_CACHE = SD + "/frontend/arcade.pkl"
    SCAN.BASE = SD
    GS.RECENT_FILE = SD + "/frontend/recent.json"
    GS.FAVORITES_FILE = SD + "/frontend/favoriten.json"
    AR.ALTE_ROM_ORDNER = ()
    fe = H.make_frontend(page=0)
    fe.build_categories(force_rescan=True)
    fe._wizard_choice = wahl
    seiten = []
    fe._textseite = lambda ti, z, hint=None: seiten.append(z)
    fe._aufr_fortschritt = lambda k, **_kw: (lambda *a: False)
    tasten = []
    fe._ne_warten = lambda: tasten.pop(0) if tasten else "back"

    def geh(name, *pfad):
        fe.cat_i = [c[2] for c in fe.cats].index(name)
        fe.page, fe.nav_path = 1, list(pfad)
        fe.item_i = fe.scroll = 0

    def waehle(anfang):
        for i, it in enumerate(fe._display_items()):
            if it[0].startswith(anfang):
                fe.item_i = i
                return it
        raise AssertionError((anfang, fe._display_items()))

    def liste():
        return [it[0] for it in fe._display_items()]
    geh("SNES")
    it = waehle("Mario")
    GS.toggle_favorite(it[0], it[2])
    leg(GS.RECENT_FILE, json.dumps([{"label": it[0], "arg": list(it[2])}]))
    stand0 = baum(SNES)
    for was, a_, t_ in (("B auf der Uebersicht", [], ["back"]),
                        ("Nein", [0], ["ok"]), ("ESC", [None], ["ok"])):
        antw[:], tasten[:] = a_, t_
        r = fe.rom_loeschen_dialog()
        check("%s: nichts passiert" % was, r == fm.t("rl_abgebrochen")
              and baum(SNES) == stand0 and not RL.laden())
    antw[:], tasten[:] = [1], ["ok"]
    r = fe.rom_loeschen_dialog()
    check("Ja: weg, aus Liste, Favoriten und Zuletzt gespielt",
          r == fm.t("rl_fertig", "Mario") and not os.path.exists(mario)
          and "Mario" not in liste() and "Mario 2" in liste()
          and not GS.is_favorite("Mario") and GS.load_recent() == []
          and "Mario" not in fe._favorites_set, (r, liste()))
    check("  die Uebersicht nennt Zahl, Groesse und den Papierkorb",
          fm.t("rl_dateien", 1, "100 B") in [z[0] for z in seiten[-1]]
          and fm.t("rl_korb_erklaerung") in [z[0] for z in seiten[-1]])
    antw[:] = [0, 0, None]
    fe.rom_papierkorb_bildschirm()
    check("Zurueckholen: Datei, Liste und Favorit", os.path.exists(mario)
          and "Mario" in liste() and GS.is_favorite("Mario")
          and "Mario" in fe._favorites_set and not RL.laden(), liste())
    waehle("Yoshi")
    antw[:], tasten[:] = [1, 1], ["ok"]
    fe.rom_loeschen_dialog()
    check("alle Fassungen", not any("Yoshi" in n for n in
                                    os.listdir(SNES)) and not any(
        "Yoshi" in n for n in liste()), liste())
    RL.zurueck(RL.laden()[0]["id"])
    fe._rl_neu_aufbauen([SNES + "/x"], False, False)
    waehle("Yoshi")
    antw[:], tasten[:] = [0, 1], ["ok"]
    fe.rom_loeschen_dialog()
    check("nur diese Fassung", sum("Yoshi" in n for n in
                                   os.listdir(SNES)) == 1)
    geh("SNES", "Hacks")
    waehle("Einer") if "Solo/" not in liste() else geh("SNES", "Hacks",
                                                       "Solo")
    waehle("Einer")
    antw[:], tasten[:] = [1], ["ok"]
    fe.rom_loeschen_dialog()
    check("vorletztes im Ordner: Dragend zeigt das letzte eine Ebene hoeher",
          fe.nav_path == [] and "Zweiter" in liste() and fe.page == 1,
          (fe.nav_path, liste()))
    waehle("Zweiter")
    antw[:], tasten[:] = [1], ["ok"]
    fe.rom_loeschen_dialog()
    check("letztes Spiel im Ordner: der leere Ordner geht mit",
          "Zweiter" not in liste() and not os.path.exists(SNES + "/Hacks")
          and os.path.isdir(SNES), liste())
    for n in ("USA", "Europe"):
        leg(SNES + "/Paar/Duo (%s).sfc" % n)
    fe._rl_neu_aufbauen([SNES + "/x"], False, False)
    geh("SNES", "Paar")
    waehle("Duo")
    antw[:], tasten[:] = [1, 1], ["ok"]
    fe.rom_loeschen_dialog()
    check("alle Fassungen, und der Ordner war sonst leer: eine Ebene hoch",
          fe.nav_path == [] and "Mario" in liste()
          and not os.path.exists(SNES + "/Paar"), (fe.nav_path, liste()))
    geh("PSX")
    waehle("FF7")
    antw[:], tasten[:] = [1], ["ok"]
    fe.rom_loeschen_dialog()
    check("mehrteiliges Spiel: alle Discs auf einmal",
          not os.path.exists(PSX + "/FF7") and os.path.isdir(PSX),
          os.listdir(PSX))
    check("  das war das letzte des Systems: zurueck zur Hauptseite",
          fe.page == 0 and "PSX" not in [c[2] for c in fe.cats])
    geh("SNES")
    fe.item_i = len(liste()) - 1
    antw[:], tasten[:] = [1], ["ok"]
    fe.rom_loeschen_dialog()
    check("letztes in der Liste: die Markierung bleibt in der Liste",
          0 <= fe.item_i < len(liste()))
    # Arcade
    geh("ARCADE")
    waehle("Street Fighter II")
    antw[:], tasten[:] = [0, 1], ["ok"]
    sf0 = baum(ARC, MAME, SD + "/games")
    r = fe.rom_loeschen_dialog()
    check("Arcade, nur diese Fassung: ZIP bleibt, die andere rueckt nach",
          os.path.exists(MAME + "/sf2.zip") and any(
              "Street Fighter II" in n for n in liste())
          or not os.path.exists(sf_w), (r, liste()))
    check("  die Uebersicht sagt, was bleibt und warnt vor Update All",
          any("sf2.zip" in z[0] for z in seiten[-1])
          and fm.t("rl_update_all") in [z[0] for z in seiten[-1]])
    antw[:] = [0, 0, None]
    fe.rom_papierkorb_bildschirm()
    check("  zurueck", baum(ARC, MAME, SD + "/games") == sf0
          and any("Street Fighter II" in n for n in liste()), liste())
    waehle("Street Fighter II")
    antw[:], tasten[:] = [1, 1], ["ok"]
    fe.rom_loeschen_dialog()
    check("Arcade, alle Fassungen: auch die ZIPs, Liste stimmt",
          not os.path.exists(MAME + "/sf2.zip")
          and not os.path.exists(sf_u)
          and not any("Street Fighter" in n for n in liste())
          and any("Pac-Man" in n for n in liste()), liste())
    fe._aufr_fortschritt = lambda k, **_kw: (lambda *a: True)
    fe._rl_nutzung = None
    waehle("Pac-Man")
    v = baum()
    check("Pruefen abgebrochen: nichts passiert",
          fe.rom_loeschen_dialog() == fm.t("rl_abgebrochen")
          and baum() == v)
    n, _b = RL.stand()
    antw[:] = [n, 0, n, 1]
    fe.rom_papierkorb_bildschirm()
    check("Papierkorb leeren: erst nach Ja", n > 1 and RL.stand() == (0, 0)
          and seiten[-1][0][0] == fm.t("rl_korb_leer"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
