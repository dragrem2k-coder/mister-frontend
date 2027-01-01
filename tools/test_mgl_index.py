#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der index= in der MGL - so, wie das neue MiSTer-Hauptprogramm ihn will
(Build 385).

NUTZER: "32X stuerzt ab, GBA laeuft auch nicht, Super Game Boy auch nicht
- der RA-Core beim GBA startet, also das gleiche wie bei NES und SNES ...
schau nochmal im Netz nach, ob mittlerweile eine Loesung vorhanden ist!"

GEFUNDEN: mrext Issue #257 (4.12.2026) - NES/SNES-Favoriten laden nach
dem MiSTer-Update nicht mehr, behoben durch die richtige Ziffer im
index= der MGL. Main_MiSTer menu.cpp: der Ladeeintrag passt nur, wenn
seine Ziffer im CONF_STR (keine Ziffer = 0) gleich index ist; passt
keiner, wird nichts geladen (frueher: der erste Eintrag).

GEPRUEFT WIRD:
  1. Die Systemtabelle traegt die Ziffern aus den CONF_STR der Cores
     (MiSTer-devel, Dezember 2026) - fuer jedes nachgelesene System.
  2. index_aus_system(): gemerkte Startwerte mit alten Ziffern (Zuletzt
     gespielt, Zufalls-Zock, Sammlungen) werden beim Schreiben
     berichtigt - auch fuer den genauen Core-Namen mit Datum und den
     RA-Core; Unbekanntes und Sonderarten (mgl, ags) bleiben, wie sie
     sind; zwei Systeme mit verschiedenen Werten fuer dasselbe Paar:
     keine Berichtigung.
  3. write_mgl() schreibt die berichtigte Ziffer und sagt es im Log.

Ausfuehren:
    python3 tools/test_mgl_index.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.launch as L                                    # noqa: E402
import fe.systems as SY                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


# Aus den CONF_STR nachgelesen (Ladeeintrag -> type/index):
SOLL = {
    ("NES", ".nes"): ("f", 0),            # "FS,NESFDSNSF;"
    ("FDS", ".fds"): ("f", 0),
    ("SNES", ".sfc"): ("f", 1),           # "FS1,SFCSMCBINBS ;"
    ("SNES", ".smc"): ("f", 1),
    ("SMW_HACKS", ".sfc"): ("f", 1),
    ("GBA", ".gba"): ("f", 0),            # "FS,GBA,Load,300C0000;"
    ("S32X", ".32x"): ("f", 0),           # "FS,32X;"
    ("SUPERGAMEBOY", ".gb"): ("f", 1),    # SGB.sv "FS1,GBCGB ;"
    ("GAMEBOY", ".gb"): ("f", 1),         # "FS1,GBCGB BIN,Load ROM;"
    ("Genesis", ".md"): ("f", 1),         # MegaDrive.sv "FS1,BINGENMD ;"
    ("N64", ".z64"): ("f", 1),            # "FS1,N64z64n64v64,..."
    ("SMS", ".sms"): ("f", 1),            # "H8FS1,SMSSG SC ;"
    ("SMS", ".gg"): ("f", 2),             # "H8FS2,GG;"
    ("TGFX16", ".pce"): ("f", 0),         # "FS0,PCEBIN,..."
    ("TGFX16", ".sgx"): ("f", 1),         # "FS1,SGX,..."
    ("TGFX16CD", ".chd"): ("s", 0),       # "S0,CUECHD,Insert CD;"
    ("PSX", ".chd"): ("s", 1),            # "H7S1,CUECHD,Load CD;"
    ("MegaCD", ".chd"): ("s", 0),         # "S0,CUECHD,Insert Disk;"
    ("Saturn", ".chd"): ("s", 0),         # "S0,CUECHD,Insert Disc;"
    ("NEOGEO", ".neo"): ("f", 1),         # "FS1,*,Load ROM set;"
    ("NEOGEOCD", ".chd"): ("s", 1),       # "S1,CUECHD,Load CD Image;"
    ("ATARI7800", ".a78"): ("f", 1),      # "FS1,A78A26BIN;"
    ("ATARI2600", ".a26"): ("f", 1),
    ("ATARILYNX", ".lnx"): ("f", 0),      # "FS,LNXLYX;"
    ("COLECOVISION", ".col"): ("f", 0),   # "F,COLBINROM;"
    ("JAGUAR", ".jag"): ("f", 1),         # "FS1,JAGJ64ROMBIN;"
    ("VECTREX", ".vec"): ("f", 1),        # "FS1,VECBINROM;"
    ("WONDERSWAN", ".ws"): ("f", 1),      # "FS1,WSCWS PC2,Load ROM;"
    ("NDS", ".nds"): ("f", 1),            # "FS1,NDS,Load Game,22E00000;"
    ("VIRTUALBOY", ".vb"): ("f", 1),      # "FS1,VB ,Load ROM;"
    ("ODYSSEY2", ".bin"): ("f", 1),       # "F1,BIN,Load catridge;"
    ("GAMATE", ".bin"): ("f", 1),         # "F1,bin,Load Cartridge;"
    ("CREATIVISION", ".rom"): ("f", 1),   # "F1,rombin,Load Cartridge;"
    ("CREATIVISION", ".bas"): ("f", 3),   # "F3,bas,Load BASIC;"
    ("GAMENWATCH", ".bin"): ("f", 0),     # "F,BIN,Load File;"
    ("CASIOPV1000", ".bin"): ("f", 1),    # "FC1,BIN,Load Cartridge;"
    ("ASTROCADE", ".bin"): ("f", 0),      # "F,BIN;"
    ("ADVENTUREVISION", ".bin"): ("f", 1),  # "F1,BIN,Load Game;"
    ("3DO", ".chd"): ("s", 0),            # "S0,CUEISO,Insert Disk;"
    ("CDI", ".chd"): ("s", 0),            # "S0,CUECHD,Load CD;"
    ("AMSTRAD", ".dsk"): ("s", 0),        # "S0,DSK,Mount A:;"
    ("AMSTRAD", ".cdt"): ("f", 4),        # "F4,CDT,Load tape;"
    ("AMSTRAD", ".sna"): ("f", 6),        # "F6,SNA,Load snapshot;"
    ("AO486", ".vhd"): ("s", 2),          # "S2,VHD,IDE 0-0;"
    ("AO486", ".img"): ("s", 0),          # "S0,IMGIMAVFD,Floppy A:;"
    ("C64", ".prg"): ("f", 1),            # "F1,PRGCRTREUTAP;"
    ("C64", ".d64"): ("s", 0),            # "H7S0,D64G64T64D81,Mount #8;"
}

TMP = tempfile.mkdtemp(prefix="mgl_index_")
try:
    # -----------------------------------------------------------------
    print("Test 1: die Systemtabelle")
    # -----------------------------------------------------------------
    tab = {}
    for e in list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS):
        for end, (_dl, ft, ix) in e[4].items():
            tab[(e[1], end)] = (ft, ix)
    falsch = {k: (tab.get(k), v) for k, v in SOLL.items() if tab.get(k) != v}
    check("jede nachgelesene Ziffer steht so in der Tabelle (%d Paare)"
          % len(SOLL), not falsch, falsch)

    # -----------------------------------------------------------------
    print()
    print("Test 2: gemerkte Startwerte berichtigen")
    # -----------------------------------------------------------------
    f = L.index_aus_system
    faelle = [
        (("_Console/NES", "/g/a.nes", "f", 1), ("f", 0)),
        (("_Console/SNES", "/g/a.sfc", "f", 0), ("f", 1)),
        (("_Console/SNES_20260823", "/g/A.SMC", "f", 0), ("f", 1)),
        (("_RA_Cores/Cores/SNES", "/g/a.sfc", "f", 0), ("f", 1)),
        (("_Console/GBA", "/g/a.gba", "f", 1), ("f", 0)),
        (("_Console/S32X_20250101", "/g/a.32x", "f", 1), ("f", 0)),
        (("_Console/Jaguar", "/g/a.jag", "s", 1), ("f", 1)),
        (("_Console/Gameboy", "/g/a.gb", "f", 1), ("f", 1)),
        (("_Console/Unbekannt", "/g/a.xyz", "f", 7), ("f", 7)),
        (("_Console/SNES", "/g/a.zip", "f", 0), ("f", 0)),
        (("_Computer/Minimig", "/g/x.mgl", "mgl", 0), ("mgl", 0)),
        (("_Computer/Minimig", "/g/x", "ags", 0), ("ags", 0)),
        # .adf kennt die Tabelle (f, 0) - eine ags-Startart bleibt trotzdem
        (("_Computer/Minimig", "/g/a.adf", "ags", 3), ("ags", 3)),
    ]
    ist = [(a, f(*a)) for a, _s in faelle]
    daneben = [(a, i, s) for (a, s), (_a, i) in zip(faelle, ist) if i != s]
    check("alte Ziffern berichtigt, Datum und RA-Core erkannt, Unbekanntes "
          "und Sonderarten bleiben", not daneben, daneben)
    _tab = list(L._TABELLE)
    _sy = (SY.GAME_SYSTEMS, SY.OPTIONAL_GAME_SYSTEMS)
    try:
        del L._TABELLE[:]
        SY.GAME_SYSTEMS = [("A", "A", ["A"], "_Console/Doppel",
                            {".bin": (1, "f", 0)}),
                           ("B", "B", ["B"], "_Console/Doppel",
                            {".bin": (1, "f", 1)})]
        SY.OPTIONAL_GAME_SYSTEMS = []
        check("zwei Systeme, zwei Werte fuer dasselbe Paar: nichts "
              "berichtigt", f("_Console/Doppel", "/g/a.bin", "f", 5)
              == ("f", 5))
    finally:
        SY.GAME_SYSTEMS, SY.OPTIONAL_GAME_SYSTEMS = _sy
        L._TABELLE[:] = _tab
    werte = {}
    doppelt = []
    for e in list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS):
        for end, (_dl, ft, ix) in e[4].items():
            k = (L._core_kopf(e[3]), end)
            if k in werte and werte[k] != (ft, ix):
                doppelt.append((k, werte[k], (ft, ix)))
            werte[k] = (ft, ix)
    check("in der echten Tabelle widerspricht sich kein Paar", not doppelt,
          doppelt)

    # -----------------------------------------------------------------
    print()
    print("Test 3: die Startdatei")
    # -----------------------------------------------------------------
    _tmp, _log = L.MGL_TMP, L._log
    L.MGL_TMP = os.path.join(TMP, "start.mgl")
    log = []
    L._log = lambda text: log.append(text)
    import fe.ra_umgehung as RAU
    _an = RAU.AN_FLAG
    RAU.AN_FLAG = os.path.join(TMP, "ra_aus_bleibt")
    import fe.cores as CO
    _genau = CO.genau
    CO.genau = lambda rbf: rbf
    try:
        inhalt = open(L.write_mgl("_Console/GBA", "/media/fat/games/GBA/a.gba",
                                  2, "f", 1)).read()
        check("GBA mit gemerkter 1: index=\"0\" in der MGL",
              'type="f" index="0"' in inhalt, inhalt)
        check("... und das Log nennt es",
              any("type/index f/1 -> f/0 (gba)" in z for z in log), log)
        del log[:]
        inhalt = open(L.write_mgl("_Console/Genesis",
                                  "/media/fat/games/Genesis/a.md", 1, "f",
                                  1)).read()
        check("Genesis (stimmt schon): unveraendert, kein Log dazu",
              'type="f" index="1"' in inhalt
              and not any("type/index" in z for z in log), log)
    finally:
        L.MGL_TMP, L._log = _tmp, _log
        RAU.AN_FLAG = _an
        CO.genau = _genau
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
