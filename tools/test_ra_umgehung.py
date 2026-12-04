#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NES und SNES ueber den RA-Core, solange MiSTer sie nicht laedt (Build 378).

NUTZER: "Solange das nicht behoben ist, kannst du nicht auch, wenn man im
Frontend den Standard-Core waehlt, dafuer einfach den RA-Core starten?
Mir ist aufgefallen, beim Netplay-Core ist das Problem auch bei NES und
SNES."

GEPRUEFT WIRD:
  1. system_zu(): NES/SNES in allen Schreibweisen (mit Datum, netplay),
     nie der SNES-Tracker, nie ein anderes System.
  2. main_version(): "$VER:261203" und "$VER:20261203"; nichts -> None;
     betroffen() ab 261202 und bei unbekannter Fassung.
  3. umleiten(): nur wenn AN, betroffen, RA-Core vorhanden, und nicht
     schon der RA-Core.
  4. write_mgl(): Standard- und Netplay-Core von NES/SNES werden zum
     RA-Core mit Setname (same_dir), das Log sagt es; Genesis bleibt;
     AUS bleibt beim Standard; alte Fassung des Hauptprogramms bleibt.
  5. Schalter im Menue (AUTOMATISCH/AUS), angebunden, mit Erklaerung.
  6. Erste Hilfe: Hinweis, wenn umgeleitet wird; Problem, wenn es keinen
     RA-Core gibt; nichts bei einem alten Hauptprogramm.

Ausfuehren:
    python3 tools/test_ra_umgehung.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.ra_umgehung as R                               # noqa: E402
import fe.ra_core as RC                                  # noqa: E402
import fe.launch as L                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="ra_umgehung_")
_alt = (R.MISTER_BIN, R.AUS_FLAG, R.AN_FLAG, RC.RA_CORES_DIR_ABS,
        L.MGL_TMP)
R.MISTER_BIN = os.path.join(TMP, "MiSTer")
R.AUS_FLAG = os.path.join(TMP, "ra_umgehung_aus")
R.AN_FLAG = os.path.join(TMP, "ra_umgehung_an")
RC.RA_CORES_DIR_ABS = os.path.join(TMP, "_RA_Cores", "Cores")
L.MGL_TMP = os.path.join(TMP, "frontend_launch.mgl")
os.makedirs(RC.RA_CORES_DIR_ABS)


def main_bauen(inhalt):
    with open(R.MISTER_BIN, "wb") as f:
        f.write(b"\x7fELF" + b"\0" * 64 + inhalt + b"\0" * 64)
    R._cache.clear()


def ra_cores(*namen):
    for n in os.listdir(RC.RA_CORES_DIR_ABS):
        os.remove(os.path.join(RC.RA_CORES_DIR_ABS, n))
    for n in namen:
        open(os.path.join(RC.RA_CORES_DIR_ABS, n + ".rbf"), "w").close()


try:
    # -----------------------------------------------------------------
    print("Test 1: welches System")
    # -----------------------------------------------------------------
    for rbf, soll in (("_Console/SNES", "SNES"),
                      ("_Console/SNES_20260823", "SNES"),
                      ("_Console/SNES_netplay_20261105", "SNES"),
                      ("_Console/NES", "NES"),
                      ("_Console/NES_netplay", "NES"),
                      ("_Console/SNES_Tracker", None),
                      ("_Console/Genesis", None),
                      ("_Console/NESX_2026", None),
                      ("", None)):
        check("%-32s -> %s" % (rbf, soll), R.system_zu(rbf) == soll,
              R.system_zu(rbf))

    # -----------------------------------------------------------------
    print()
    print("Test 2: die Fassung des Hauptprogramms")
    # -----------------------------------------------------------------
    main_bauen(b"MiSTer $VER:261203 build")
    check("$VER:261203", R.main_version() == 261203)
    main_bauen(b"$VER:20261203\0")
    check("$VER:20261203 (vierstelliges Jahr)", R.main_version() == 261203)
    main_bauen(b"keine Fassung")
    check("ohne Fassung: None", R.main_version() is None)
    check("unbekannt zaehlt als betroffen", R.betroffen())
    main_bauen(b"$VER:261201")
    check("261201 (vor der Aenderung): nicht betroffen", not R.betroffen())
    main_bauen(b"$VER:261202")
    check("261202: betroffen", R.betroffen())
    os.remove(R.MISTER_BIN)
    R._cache.clear()
    check("gar kein Hauptprogramm: betroffen (unbekannt)", R.betroffen())

    # -----------------------------------------------------------------
    print()
    print("Test 3: umleiten")
    # -----------------------------------------------------------------
    main_bauen(b"$VER:261203")
    ra_cores("NES", "SNES")
    # Build 385: die Ursache (index= in der MGL) ist behoben - Vorgabe AUS,
    # ein altes AUS_FLAG zaehlt nicht mehr.
    open(R.AUS_FLAG, "w").close()
    check("Build 385: Vorgabe AUS (ein altes AUS_FLAG egal)",
          not R.an() and R.umleiten("_Console/SNES") is None)
    os.remove(R.AUS_FLAG)
    R.toggle_an()
    check("AUTOMATISCH legt AN_FLAG an", R.an()
          and os.path.exists(R.AN_FLAG))
    check("Standard-SNES -> RA-Core mit Setname",
          R.umleiten("_Console/SNES") == ("_RA_Cores/Cores/SNES",
                                          "RA_SNES"),
          R.umleiten("_Console/SNES"))
    check("Netplay-NES -> RA-Core",
          R.umleiten("_Console/NES_netplay_20261101") == (
              "_RA_Cores/Cores/NES", "RA_NES"))
    check("schon der RA-Core: nichts",
          R.umleiten("_RA_Cores/Cores/SNES", "RA_SNES") is None)
    check("Genesis: nichts", R.umleiten("_Console/Genesis") is None)
    ra_cores("NES")
    check("kein RA-Core fuer SNES: nichts", R.umleiten("_Console/SNES")
          is None)
    ra_cores("NES", "SNES")
    R.toggle_an()
    check("Schalter AUS: nichts", not R.an()
          and R.umleiten("_Console/SNES") is None)
    R.toggle_an()
    check("wieder AUTOMATISCH", R.an() and R.umleiten("_Console/SNES"))
    main_bauen(b"$VER:261120")
    check("altes Hauptprogramm: nichts", R.umleiten("_Console/SNES")
          is None)
    check("ein Fehler beim Suchen: nichts",
          R.umleiten("_Console/SNES", finder=lambda sk: 1 / 0) is None)

    # -----------------------------------------------------------------
    print()
    print("Test 4: die Startdatei")
    # -----------------------------------------------------------------
    main_bauen(b"$VER:261203")
    log = []
    _log = L._log
    L._log = lambda text: log.append(text)
    try:
        inhalt = open(L.write_mgl(
            "_Console/SNES", "/media/usb0/games/SNES/F1 (USA).sfc", 2, "f",
            0)).read()
        check("SNES: <rbf>_RA_Cores/Cores/SNES</rbf> mit Setname",
              "<rbf>_RA_Cores/Cores/SNES</rbf>" in inhalt
              and '<setname same_dir="1">RA_SNES</setname>' in inhalt
              and 'path="../../../../../media/usb0/games/SNES/F1 (USA).sfc"'
              in inhalt, inhalt)
        check("das Log sagt UMGEHUNG",
              any("UMGEHUNG" in z and "_Console/SNES" in z for z in log), log)
        inhalt = open(L.write_mgl("_Console/NES_netplay",
                                  "/media/fat/games/NES/a.nes", 2, "f",
                                  1)).read()
        check("Netplay-NES: ebenfalls der RA-Core",
              "<rbf>_RA_Cores/Cores/NES</rbf>" in inhalt
              and "RA_NES" in inhalt)
        inhalt = open(L.write_mgl("_Console/Genesis",
                                  "/media/fat/games/Genesis/a.md", 1, "f",
                                  1)).read()
        check("Genesis: unveraendert", "<rbf>_Console/Genesis</rbf>"
              in inhalt and "setname" not in inhalt)
        R.toggle_an()
        inhalt = open(L.write_mgl("_Console/SNES",
                                  "/media/fat/games/SNES/a.sfc", 2, "f",
                                  0)).read()
        check("Schalter AUS: der Standard-Core",
              "<rbf>_Console/SNES</rbf>" in inhalt
              and "setname" not in inhalt)
        R.toggle_an()
        main_bauen(b"$VER:261120")
        inhalt = open(L.write_mgl("_Console/SNES",
                                  "/media/fat/games/SNES/a.sfc", 2, "f",
                                  0)).read()
        check("altes Hauptprogramm: der Standard-Core",
              "<rbf>_Console/SNES</rbf>" in inhalt)
    finally:
        L._log = _log

    # -----------------------------------------------------------------
    print()
    print("Test 5: der Schalter")
    # -----------------------------------------------------------------
    import fe.menu as M
    import fe.system_texte as ST
    mq = open(M.__file__, encoding="utf-8").read()
    check("im Menue bei den Cores",
          '"ra_umgehung"' in mq and mq.index('"ra_umgehung"')
          > mq.index('(t("sys_cores"), "cores", None)'))
    q = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("angebunden", 'kind == "ra_umgehung"' in q
          and "RAU.toggle_an()" in q)
    e = ST.erklaerung_zu("ra_umgehung")
    check("Erklaerung 40-420 Zeichen, Vorgabe AUS (seit Build 385)",
          e and 40 <= len(e[1]["text"]) <= 420
          and e[1]["vorgabe"] == "AUS")
    check("Beschriftung je Stand",
          fm.t("sys_ra_umgehung_an") != fm.t("sys_ra_umgehung_aus"))

    # -----------------------------------------------------------------
    print()
    print("Test 6: Erste Hilfe")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    fe._cover_stichprobe = lambda je=20: []
    main_bauen(b"$VER:261203")
    ra_cores("NES", "SNES")
    _fr = fm.find_ra_core
    fm.find_ra_core = RC.find_ra_core
    try:
        if not R.an():
            R.toggle_an()
        b = fe._erste_hilfe_befunde()
        check("Notloesung an, RA-Core da: Hinweis mit der Fassung (auf AUS "
              "stellen)", any(x[1] == fm.t("pl_ra_umgehung_t") and x[0] == 1
                              and "261203" in x[2] and "AUS" in x[2]
                              for x in b))
        R.toggle_an()
        b = fe._erste_hilfe_befunde()
        check("Build 385: Notloesung aus - kein Befund dazu",
              not any(x[1] == fm.t("pl_ra_umgehung_t") for x in b))
        R.toggle_an()
        ra_cores()
        b = fe._erste_hilfe_befunde()
        check("Build 385: kein RA-Core ist kein Problem mehr",
              not any(x[1] == fm.t("pl_ra_umgehung_t") for x in b))
        main_bauen(b"$VER:261120")
        b = fe._erste_hilfe_befunde()
        check("altes Hauptprogramm: kein Befund dazu",
              not any(x[1] == fm.t("pl_ra_umgehung_t") for x in b))
    finally:
        fm.find_ra_core = _fr
finally:
    (R.MISTER_BIN, R.AUS_FLAG, R.AN_FLAG, RC.RA_CORES_DIR_ABS,
     L.MGL_TMP) = _alt
    R._cache.clear()
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
