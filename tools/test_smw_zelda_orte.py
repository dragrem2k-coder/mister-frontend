#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erste Hilfe: SMW-Hacks und Zelda-Randomizer am richtigen Platz (Build 382).

NUTZER: "Nochmal zu der Sache, was wo hingehoert - haben wir da auch
SMW-Hacks und Zelda-Randomizer-ROMs bedacht?" - Antwort damals: am
richtigen Ort ja, am falschen Ort nein. "Ja bitte."

GEPRUEFT WIRD (mit einem nachgebauten /media in einem Temp-Ordner):
  1. ist_randomizer(): alttpr.com-Namen, "ALttP - VT_...", z3r, freie
     Namen mit "Randomizer"; das normale Zelda, Zelda-Hacks und andere
     Endungen nicht.
  2. unterordner_orte():
     - games/SNES/SMW_HACKS und games/SNES/ZELDA_MSU melden nichts,
     - games/SMW_HACKS (neben SNES) und ZELDA_MSU ganz oben auf dem
       USB-Stick: PROBLEM mit dem richtigen Pfad,
     - games/SNES/"SMW Hacks", games/SNES/"Zelda Randomizer": HINWEIS
       (die Spiele stehen dann in der normalen SNES-Liste),
     - ein Ordner "Zelda" mit den normalen Spielen und leere Ordner
       melden nichts.
  3. randomizer_lose(): Seeds lose in games/SNES und in dessen
     Unterordnern - nicht in ZELDA_MSU, nicht in SMW_HACKS, nicht in
     einem falsch geschriebenen ZELDA_MSU (das meldet schon 2.).
  4. befunde(): die Randomizer-Meldung nur mit SNES_Tracker-Core;
     tracker_da() sieht im sechsten Feld des Systems nach.
  5. Nichts wird geaendert; beide Sprachen, gleiche Platzhalter; die
     anderen Pruefungen (falsche_namen, fremde_orte) melden die Ordner
     nicht zusaetzlich.

Ausfuehren:
    python3 tools/test_smw_zelda_orte.py
"""
import hashlib
import os
import re
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.problemloeser as PL                            # noqa: E402
import fe.systems as SY                                  # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


SYS = list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS)
T = TR.t
TMP = tempfile.mkdtemp(prefix="smw_zelda_")
MEDIA = os.path.join(TMP, "media")
FAT = os.path.join(MEDIA, "fat")


def datei(*teile):
    p = os.path.join(MEDIA, *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b"x")


def rel(p):
    return os.path.relpath(p, MEDIA)


def baum_hash():
    h = hashlib.sha1()
    for wurzel, dirs, files in sorted(os.walk(MEDIA)):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(wurzel, f)
            h.update(p.encode() + open(p, "rb").read())
        h.update(wurzel.encode())
    return h.hexdigest()


try:
    # -----------------------------------------------------------------
    print("Test 1: Randomizer-Namen")
    # -----------------------------------------------------------------
    ja = ["ALttPR - V31_aB3xY9.sfc", "alttpr - NoGlitches-standard.sfc",
          "ALttP - VT_no-glitches-31_standard-ganon_xyz.sfc",
          "Z3R_seed_12345.smc", "z3r.sfc",
          "Zelda Randomizer 4.1 Seed 777.sfc",
          "Link to the Past Randomizer.sfc", "ALTTP Rando Turnier.sfc",
          "ALttP Seed 991.SFC"]
    nein = ["Legend of Zelda, The - A Link to the Past (USA).sfc",
            "Zelda Parallel Worlds (Hack).sfc", "ALttPR - V31.zip",
            "Super Mario World.sfc", "Z3RO Racer.sfc", "Randomizer.txt",
            "Super Metroid Randomizer.sfc", ""]
    falsch = [n for n in ja if not PL.ist_randomizer(n)] + \
        [n for n in nein if PL.ist_randomizer(n)]
    check("erkannt: alttpr, VT_, z3r, Zelda/Link-to-the-Past-Rando; "
          "nicht: das Original, Hacks, .zip, Super Metroid", not falsch,
          falsch)

    # -----------------------------------------------------------------
    print()
    print("Test 2: Ordner am falschen Platz")
    # -----------------------------------------------------------------
    os.makedirs(os.path.join(MEDIA, "usb0"))
    datei("fat", "games", "SNES", "Super Mario World.sfc")
    datei("fat", "games", "SNES", "SMW_HACKS", "Kaizo Mario World.sfc")
    datei("fat", "games", "SNES", "ZELDA_MSU", "ALttPR - V31_aaa.sfc")
    datei("fat", "games", "SNES", "Zelda",
          "Legend of Zelda, The - A Link to the Past (USA).sfc")
    os.makedirs(os.path.join(FAT, "games", "SMW-Hacks", "leer"))
    os.makedirs(os.path.join(FAT, "games", "SNES", "ALTTPR"))
    w = PL.wurzeln(MEDIA)
    check("am richtigen Platz, ein normaler Zelda-Ordner, leere "
          "Ordner: nichts", PL.unterordner_orte(w, SYS) == [],
          PL.unterordner_orte(w, SYS))
    datei("fat", "games", "SMW_HACKS", "Brutal Mario.sfc")
    datei("fat", "games", "SMW_HACKS", "Item Abuse.smc")
    datei("usb0", "zelda_msu", "ALttPR - V31_bbb.sfc")
    datei("fat", "games", "SNES", "SMW Hacks", "Grand Poo World.sfc")
    datei("fat", "games", "SNES", "Zelda Randomizer",
          "ALttPR - V31_ccc.sfc")
    uo = sorted((rel(p), rel(r), n, o)
                for p, r, n, o in PL.unterordner_orte(PL.wurzeln(MEDIA),
                                                      SYS))
    soll = sorted([
        ("fat/games/SMW_HACKS", "fat/games/SNES/SMW_HACKS", 2, True),
        ("fat/games/SNES/SMW Hacks", "fat/games/SNES/SMW_HACKS", 1, False),
        ("fat/games/SNES/Zelda Randomizer", "fat/games/SNES/ZELDA_MSU", 1,
         False),
        ("usb0/zelda_msu", "usb0/SNES/ZELDA_MSU", 1, True)])
    check("neben SNES (Karte, USB ganz oben) und falsch geschrieben in "
          "SNES - mit Anzahl und richtigem Pfad", uo == soll, uo)

    # -----------------------------------------------------------------
    print()
    print("Test 3: Randomizer lose in games/SNES")
    # -----------------------------------------------------------------
    check("noch keiner lose: nichts",
          PL.randomizer_lose(PL.wurzeln(MEDIA), SYS) == [],
          PL.randomizer_lose(PL.wurzeln(MEDIA), SYS))
    datei("fat", "games", "SNES", "ALttP - VT_no-glitches_xyz.sfc")
    datei("fat", "games", "SNES", "Seeds", "z3r_123.sfc")
    datei("fat", "games", "SNES", "SMW_HACKS", "alttpr im Hack-Ordner.sfc")
    rl = [(rel(p), rel(r), n, b)
          for p, r, n, b in PL.randomizer_lose(PL.wurzeln(MEDIA), SYS)]
    check("zwei: oben und im Unterordner - nicht ZELDA_MSU, SMW_HACKS, "
          "'Zelda Randomizer', ALTTPR",
          rl == [("fat/games/SNES", "fat/games/SNES/ZELDA_MSU", 2,
                  "ALttP - VT_no-glitches_xyz.sfc")], rl)

    # -----------------------------------------------------------------
    print()
    print("Test 4: die Befunde")
    # -----------------------------------------------------------------
    def befunde(**kw):
        return PL.befunde(SYS, T, wurzel_liste=PL.wurzeln(MEDIA), fat=FAT,
                          **kw)

    h1 = baum_hash()
    b = befunde(tracker=True)
    unter = [x for x in b if x[1].startswith(T("pl_unter_t", "")[:-1])
             or x[1] in (T("pl_unter_t", "SMW_HACKS"),)]
    probleme = [x for x in b if x[0] == PL.PROBLEM
                and x[1] == T("pl_unter_t", "SMW_HACKS")]
    check("games/SMW_HACKS: PROBLEM, nennt den richtigen Pfad und Namen",
          len(probleme) == 1 and os.path.join(
              FAT, "games", "SNES", "SMW_HACKS") in probleme[0][2]
          and "„SMW_HACKS“" in probleme[0][2], probleme)
    hinw = [x for x in b if x[1] == T("pl_unter_t", "SMW Hacks")]
    check("'SMW Hacks' in SNES: HINWEIS mit 'normale SNES-Liste'",
          len(hinw) == 1 and hinw[0][0] == PL.HINWEIS
          and "SNES-Liste" in hinw[0][2], hinw)
    check("vier Ordner-Befunde", len(unter) == 4, [x[1] for x in unter])
    r = [x for x in b if x[1] == T("pl_rando_t")]
    check("Randomizer: HINWEIS mit Anzahl, Beispiel und ZELDA_MSU",
          len(r) == 1 and r[0][0] == PL.HINWEIS and "(2, " in r[0][2]
          and "ALttP - VT_no-glitches_xyz.sfc" in r[0][2]
          and "ZELDA_MSU" in r[0][2], r)
    check("ohne SNES_Tracker-Core: keine Randomizer-Meldung",
          not any(x[1] == T("pl_rando_t") for x in befunde(tracker=False)))
    check("die anderen Pruefungen melden die Ordner nicht zusaetzlich",
          not any(x[1].startswith(T("pl_name_t", "")[:-1])
                  or x[1].startswith(T("pl_fremd_t", "")[:-1]) for x in b),
          [x[1] for x in b])
    check("es wird nichts geaendert", baum_hash() == h1)

    kern = os.path.join(TMP, "SNES_Tracker.rbf")
    eigen = [("SNES ALTTP Tracker", "SNES_ALTTP_TRACKER", ["SNES/ZELDA_MSU"],
              "_Console/SNES_Tracker", {".sfc": (2, "f", 0)}, kern)]
    vorher = PL.tracker_da(eigen)
    open(kern, "wb").close()
    check("tracker_da(): sieht nach der Core-Datei",
          vorher is False and PL.tracker_da(eigen) is True)
    check("tracker_da(): ohne das System nein",
          PL.tracker_da(list(SY.GAME_SYSTEMS)) is False)
    check("das echte System ist dabei (SNES/ZELDA_MSU, Core-Pfad)",
          any(len(e) > 5 and "SNES/ZELDA_MSU" in e[2]
              for e in SY.OPTIONAL_GAME_SYSTEMS))

    # -----------------------------------------------------------------
    print()
    print("Test 5: die Texte")
    # -----------------------------------------------------------------
    for k in ("pl_unter_t", "pl_unter", "pl_unter_name", "pl_rando_t",
              "pl_rando"):
        e = TR.TRANSLATIONS.get(k) or {}
        check("%s: de und en, gleiche Platzhalter" % k,
              e.get("de") and e.get("en")
              and re.findall(r"%[ds]", e["de"])
              == re.findall(r"%[ds]", e["en"]))
    q = open(PL.__file__, encoding="utf-8").read()
    code = q.split("# SMW-HACKS UND ZELDA-RANDOMIZER")[1].split(
        "def arcade_ohne_roms")[0]
    check("der neue Teil schreibt nichts",
          not re.search(r"open\(|os\.(rename|replace|remove|unlink|makedirs"
                        r"|mkdir|rmdir)|shutil\.", code))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
