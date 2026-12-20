#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ROM-Ordner mit anderem Namen oder an anderer Stelle (Build 437).

NUTZER: "falls jemand seine roms woanders liegen hat muesste das frontend
diese selbststaendig finden und richtig zuordnen koennen" - "wenn zum
beispiel die standard ordner anders hiessen oder woanders lagen".

GEPRUEFT WIRD:
  1. Namen: "Super Nintendo" = SNES, "Game Boy Advance" = GBA, egal wie
     geschrieben; Endungen nur, wenn eindeutig und nicht "unsicher".
  2. suchen() an einem echten Verzeichnisbaum: Alias auf der Wurzel, in
     der Tiefe (2 und 3), an den Dateien; NICHT: was schon gescannt wird
     (auch darunter), zu wenige Dateien, unsichere Endungen, Papierkorb,
     Kern-Ordner, docs, schon bekannte. Auf einem Dateisystem mit
     Gross-/Kleinschreibung wird "snes" gefunden (der Scan liest "SNES").
  3. speichern/laden (.tmp, kaputte Datei -> leer), anwenden (alle
     Systeme mit dem Standardordner, kein Doppel), vergessen,
     wirklicher_pfad (USB mit anderer Nummer).
  4. Der Scan sieht angehaengte Ordner (rom_wurzeln/system_zu_pfad).
  5. Frontend: Einzelbestaetigung (uebernehmen, ueberspringen, alle,
     aufhoeren), gespeicherte vergessen, Einrichtung fragt nur bei
     Funden; Menuepunkt, Import-Anwendung.

Ausfuehren:
    python3 tools/test_rom_orte_437.py
"""
import copy
import json
import os
import shutil
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.rom_orte as R                                  # noqa: E402
import fe.systems as SY                                  # noqa: E402
import fe.scan as SC                                     # noqa: E402
import fe.paths                                          # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


SYSTEME = copy.deepcopy(list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS))
TMP = tempfile.mkdtemp(prefix="ro437_")


def datei(*teile):
    p = os.path.join(TMP, *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").close()
    return p


def ordner(*teile):
    p = os.path.join(TMP, *teile)
    os.makedirs(p, exist_ok=True)
    return p


try:
    # -----------------------------------------------------------------
    print("Test 1: Namen und Endungen")
    # -----------------------------------------------------------------
    tab = R.alias_tabelle(SYSTEME)
    check("Super Nintendo / super-nintendo / SFC -> SNES",
          tab[R.norm("Super Nintendo")] == tab[R.norm("super-nintendo")]
          == tab[R.norm("SFC")] == "SNES")
    check("Game Boy Advance -> GBA, Sega Genesis -> MegaDrive",
          tab[R.norm("Game Boy Advance")] == "GBA"
          and tab[R.norm("Sega Genesis")] == "MegaDrive")
    check("Standardnamen selbst, in jeder Schreibweise",
          tab[R.norm("psx")] == "PSX" and tab[R.norm("Atari2600")]
          == "Atari2600")
    check("unbekannter Name: nichts", R.norm("Urlaubsfotos") not in tab)
    check("Hersteller sind kein System", not any(
        R.norm(n) in tab for n in ("Nintendo", "Sega", "Atari", "Sony")))
    end = R.endungen_eindeutig(SYSTEME)
    check("eindeutige Endungen", end[".sfc"] == "SNES" and end[".gba"]
          == "GBA" and end[".md"] == "MegaDrive")
    check("mehrdeutig (.bin, .chd, .gb, .gg) und unsicher (.img, .dsk) "
          "nicht", not any(e in end for e in
                           (".bin", ".chd", ".gb", ".gg", ".img", ".dsk")))

    # -----------------------------------------------------------------
    print("Test 2: suchen()")
    # -----------------------------------------------------------------
    usb = ordner("usb0")
    games = ordner("usb0", "games")
    fat = ordner("fat")
    datei("usb0", "games", "SNES", "a.sfc")
    datei("usb0", "games", "SNES", "Super Nintendo", "b.sfc")
    datei("usb0", "games", "Super Nintendo", "c.sfc")
    datei("usb0", "ROMs", "snes", "d.sfc")
    datei("usb0", "Retro", "Nintendo", "Game Boy Advance", "e.gba")
    # ein Sammelordner, der selbst wie ein System heisst
    datei("usb0", "Sammlung", "SNES", "Super Famicom", "j.sfc")
    datei("usb0", "Sammlung", "SNES", "GBA", "k.gba")
    for i in range(3):
        datei("usb0", "Meine Spiele", "spiel%d.sfc" % i)
    datei("usb0", "Meine Spiele", "liesmich.txt")
    for i in range(2):
        datei("usb0", "Wenige", "spiel%d.sfc" % i)
    for i in range(5):
        datei("usb0", "Disks", "d%d.img" % i)
    datei("usb0", "$RECYCLE.BIN", "SNES", "x.sfc")
    datei("usb0", "Dragend_Spielstaende", "SNES", "x.sfc")
    datei("fat", "_Console", "SNES", "x.sfc")
    datei("fat", "docs", "SNES", "x.png")
    datei("fat", "MiSTer_RA", "NES", "x.nes")
    datei("fat", "ROMs", "MegaDrive", "f.md")
    datei("fat", "ROMs", "Bekannt", "Sega Genesis", "g.md")
    funde = R.suchen([games, usb], SYSTEME, extra=(fat,),
                     bekannt=[os.path.join(fat, "ROMs", "Bekannt",
                                           "Sega Genesis")])
    gefunden = {os.path.relpath(p, TMP): (o, g) for p, o, g in funde}
    soll = {
        "usb0/games/Super Nintendo": ("SNES", "name"),
        "usb0/ROMs/snes": ("SNES", "name"),
        "usb0/Retro/Nintendo/Game Boy Advance": ("GBA", "name"),
        "usb0/Meine Spiele": ("SNES", "dateien"),
        "fat/ROMs/MegaDrive": ("MegaDrive", "name"),
        "usb0/Sammlung/SNES/GBA": ("GBA", "name"),
        "usb0/Sammlung/SNES/Super Famicom": ("SNES", "name"),
    }
    check("genau die erwarteten Funde", gefunden == soll,
          sorted(gefunden.items()))
    # Gross-/Kleinschreibung: tmpfs/ext4 unterscheidet - "snes" auf der
    # Wurzel liest der Scan (der "SNES" oeffnet) NICHT
    w2 = ordner("usb1", "games")
    datei("usb1", "games", "snes", "h.sfc")
    f2 = R.suchen([w2], SYSTEME, extra=())
    check("'snes' neben dem fehlenden 'SNES' wird gefunden",
          [(os.path.relpath(p, TMP), o) for p, o, _g in f2]
          == [("usb1/games/snes", "SNES")], f2)
    datei("usb2", "games", "SNES", "i.sfc")
    f3 = R.suchen([os.path.join(TMP, "usb2", "games")], SYSTEME, extra=())
    check("Standardordner selbst: kein Fund", f3 == [], f3)
    _alt = R.ORDNER_HOECHSTENS
    R.ORDNER_HOECHSTENS = 1
    f4 = R.suchen([games, usb], SYSTEME, extra=(fat,))
    R.ORDNER_HOECHSTENS = _alt
    check("Obergrenze der durchsuchten Ordner greift", len(f4) < len(funde),
          len(f4))

    # -----------------------------------------------------------------
    print("Test 3: speichern, laden, anwenden, vergessen")
    # -----------------------------------------------------------------
    datei_json = os.path.join(TMP, "frontend", "rom_orte.json")
    orte = [(os.path.join(usb, "ROMs", "snes"), "SNES"),
            (os.path.join(usb, "GB Spiele"), "GAMEBOY")]
    check("speichern", R.speichern(orte, datei_json)
          and not os.path.exists(datei_json + ".tmp"))
    check("laden = gespeichert", R.laden(datei_json) == orte)
    with open(datei_json, "w") as f:
        f.write("{kaputt")
    check("kaputte Datei: leer", R.laden(datei_json) == [])
    check("fehlende Datei: leer", R.laden(os.path.join(TMP, "nix")) == [])
    sys2 = copy.deepcopy(SYSTEME)
    n = R.anwenden(sys2, orte)
    snes = next(e for e in sys2 if e[1] == "SNES")
    gb = next(e for e in sys2 if e[1] == "GAMEBOY")
    gbc = next(e for e in sys2 if e[1] == "GBC")
    check("SNES bekommt den Ordner, Game Boy UND Game Boy Color den GB-Ordner",
          orte[0][0] in snes[2] and orte[1][0] in gb[2]
          and orte[1][0] in gbc[2], n)
    check("zweimal anwenden: kein Doppel", R.anwenden(sys2, orte) == 0
          and snes[2].count(orte[0][0]) == 1)
    R.speichern(orte, datei_json)
    weg = R.vergessen(sys2, datei_json)
    check("vergessen: alle angehaengten weg, Datei weg",
          weg == n and orte[0][0] not in snes[2]
          and not os.path.exists(datei_json) and snes[2] == ["SNES"])
    media = ordner("media")
    ordner("media", "usb3", "ROMs", "snes")
    check("USB mit anderer Nummer: derselbe Ordner wird gefunden",
          R.wirklicher_pfad(os.path.join(media, "usb0", "ROMs", "snes"),
                            media=media)
          == os.path.join(media, "usb3", "ROMs", "snes"))
    check("anderes nicht verbogen",
          R.wirklicher_pfad("/irgendwo/x", media=media) == "/irgendwo/x")

    # -----------------------------------------------------------------
    print("Test 4: der Scan sieht den Ordner")
    # -----------------------------------------------------------------
    sys3 = copy.deepcopy(SYSTEME)
    R.anwenden(sys3, [(os.path.join(usb, "ROMs", "snes"), "SNES")])
    _alt_basen, _alt_gs, _alt_ogs = (fe.paths.GAMES_BASES, SC.GAME_SYSTEMS,
                                     SC.OPTIONAL_GAME_SYSTEMS)
    fe.paths.GAMES_BASES = [games, usb]
    SC.GAME_SYSTEMS = [e for e in sys3 if len(e) == 5]
    SC.OPTIONAL_GAME_SYSTEMS = [e for e in sys3 if len(e) == 6]
    try:
        wurzeln = SC.rom_wurzeln()
        check("rom_wurzeln enthaelt den Ordner",
              (os.path.join(usb, "ROMs", "snes"), "SNES") in wurzeln)
        check("ein Spiel darin gehoert zu SNES",
              SC.system_zu_pfad(os.path.join(usb, "ROMs", "snes", "d.sfc"),
                                wurzeln) == "SNES")
    finally:
        fe.paths.GAMES_BASES = _alt_basen
        SC.GAME_SYSTEMS, SC.OPTIONAL_GAME_SYSTEMS = _alt_gs, _alt_ogs
    SCQ = open(SC.__file__, encoding="utf-8").read()
    check("der Scan liest jeden Ordner nur einmal (realpath)",
          "if not os.path.isdir(root) or real in seen_roots:" in SCQ)
    SYQ = open(SY.__file__, encoding="utf-8").read()
    check("fe/systems.py wendet beim Import an",
          SYQ.rstrip().endswith("_rom_orte_anwenden()"))

    # -----------------------------------------------------------------
    print("Test 5: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    _alt_datei = R.ORTE_DATEI
    R.ORTE_DATEI = os.path.join(TMP, "fe_orte.json")
    gesamt_vorher = {e[1]: list(e[2]) for e in
                     list(fm.GAME_SYSTEMS) + list(fm.OPTIONAL_GAME_SYSTEMS)}
    funde_fe = [(os.path.join(usb, "ROMs", "snes"), "SNES", "name"),
                (os.path.join(usb, "Wenige"), "NES", "dateien"),
                (os.path.join(usb, "Meine Spiele"), "SNES", "dateien"),
                (os.path.join(usb, "GB"), "GAMEBOY", "name")]
    _alt_suchen = R.suchen
    R.suchen = lambda *a, **k: list(funde_fe)
    eingelesen = []
    fe._rom_neu_einlesen = lambda: eingelesen.append(1)
    gezeigt = []
    fe.draw = lambda *a, **k: gezeigt.append(a)
    try:
        antworten = [0, 2, 0, 3]          # uebernehmen, ueber., uebern., aufh.
        gefragt = []

        def wahl(titel, opts, initial=0, hint_key=None, lines=None):
            gefragt.append((titel, list(lines or [])))
            return antworten.pop(0)
        fe._wizard_choice = wahl
        n = fe.rom_ordner_suchen()
        check("zwei uebernommen, einer uebersprungen, dann aufgehoert",
              n == 2 and R.laden() == [funde_fe[0][:2], funde_fe[2][:2]],
              R.laden())
        check("gefragt mit Pfad und System",
              gefragt[0][1][0] == funde_fe[0][0]
              and fm.t("rs_als", "SNES") in gefragt[0][1]
              and fm.t("rs_grund_name") in gefragt[0][1], gefragt[0])
        check("eingelesen und gemeldet", eingelesen == [1]
              and gezeigt and gezeigt[-1] == (fm.t("rs_fertig", 2),))
        snes_fe = next(e for e in fm.GAME_SYSTEMS if e[1] == "SNES")
        check("angewendet auf die echten Systeme",
              funde_fe[0][0] in snes_fe[2])
        # gespeichert -> vergessen
        fe._wizard_choice = lambda *a, **k: 1
        eingelesen[:] = []
        fe.rom_ordner_suchen()
        check("gespeicherte vergessen: Datei weg, Ordner raus, eingelesen",
              R.laden() == [] and funde_fe[0][0] not in snes_fe[2]
              and eingelesen == [1])
        # "alle"
        antworten[:] = [1]
        fe._wizard_choice = wahl
        check("'alle uebernehmen' nimmt den Rest ohne zu fragen",
              fe.rom_ordner_suchen() == 4 and not antworten
              and len(R.laden()) == 4)
        R.vergessen(list(fm.GAME_SYSTEMS) + list(fm.OPTIONAL_GAME_SYSTEMS))
        # Einrichtung: nichts gefunden -> keine Meldung
        R.suchen = lambda *a, **k: []
        gezeigt[:] = []
        check("Einrichtung ohne Funde: still",
              fe.rom_ordner_suchen(aus_einrichtung=True) == 0
              and gezeigt == [(fm.t("rs_sucht"),)], gezeigt)
        gezeigt[:] = []
        fe.rom_ordner_suchen()
        check("Menue ohne Funde: Meldung",
              gezeigt[-1] == (fm.t("rs_nichts"),), gezeigt)
    finally:
        R.suchen = _alt_suchen
        R.vergessen(list(fm.GAME_SYSTEMS) + list(fm.OPTIONAL_GAME_SYSTEMS))
        R.ORTE_DATEI = _alt_datei
    gesamt_nachher = {e[1]: list(e[2]) for e in
                      list(fm.GAME_SYSTEMS) + list(fm.OPTIONAL_GAME_SYSTEMS)}
    check("Systeme danach wie vorher", gesamt_nachher == gesamt_vorher)
    Q = open(H.FRONTEND_PY, encoding="utf-8").read()
    wz = Q[Q.index("    def run_setup_wizard("):Q.index("    def _active_vt(")]
    check("Einrichtung sucht nach dem Einlesen",
          "self.rom_ordner_suchen(aus_einrichtung=True)" in wz
          and wz.index("wizard_step_scan") < wz.index("rom_ordner_suchen"))
    MQ = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "fe", "menu.py"),
              encoding="utf-8").read()
    check("Menuepunkt", '(t("sys_rom_suche"), "rom_suche", None)' in MQ
          and 'elif kind == "rom_suche":' in Q)
    RQ = open(R.__file__, encoding="utf-8").read()
    check("verschoben/umbenannt wird nichts (kein rename/move/rmtree)",
          "os.rename" not in RQ and "shutil" not in RQ
          and RQ.count("os.remove(") == 1)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
