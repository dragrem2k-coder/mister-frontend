#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 496: Nintendo DS als eigenes System.

Der Core (MiSTer-devel/NDS_MiSTer) laedt Spiele ueber "FS1,NDS,Load
Game,22E00000;", also Index 1. Geprueft wird der ganze Weg: die Kategorie
mit Core und Spielen, die Startdatei, die Cover und alles, was je System
eingetragen sein muss.

Ausfuehren:
    python3 tools/test_nds_496.py
"""
import os
import shutil
import struct
import sys
import tempfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
_FE = os.path.dirname(os.environ.get(
    "FRONTEND_PY", os.path.join(_REPO, "frontend", "frontend.py")))
sys.path.insert(0, _FE)
sys.path.insert(0, _HIER)

import fe.paths                                          # noqa: E402
import fe.scan as SCAN                                   # noqa: E402
import fe.systems as SYS                                 # noqa: E402

fehler = []


def check(was, ok, extra=""):
    print(("  OK   " if ok else "  FEHL ") + was
          + ("" if ok else "  %s" % (extra,)))
    if not ok:
        fehler.append(was)


TMP = tempfile.mkdtemp(prefix="nds_")
GAMES, CORES = os.path.join(TMP, "games"), os.path.join(TMP, "_Console")
NDS = os.path.join(GAMES, "NDS")
os.makedirs(CORES)
os.makedirs(os.path.join(NDS, "Jump and Run"))


def leer(*teile):
    open(os.path.join(*teile), "w").close()


print("Test 1: die Kategorie")
eintrag = [e for e in SYS.OPTIONAL_GAME_SYSTEMS if e[1] == "NDS"]
check("steht genau einmal da, nur mit Core",
      len(eintrag) == 1 and not [e for e in SYS.GAME_SYSTEMS
                                 if e[1] == "NDS"])
disp, syskey, ordner, rbf, endungen, muster = eintrag[0]
check("Name, Ordner und Core", (disp, ordner, rbf) == (
    "Nintendo DS", ["NDS"], "_Console/NDS"), eintrag)
check("Muster passt auf den Ordner _Console",
      muster.startswith("/media/fat/_Console/NDS"), muster)
MUSTER = os.path.join(CORES, os.path.basename(muster))
for datei, soll in (("NDS_20261228.rbf", True), ("NDS_20270101.rbf", True),
                    ("NDS.rbf", True), ("NDSX_20270101.rbf", False),
                    ("NDSi_20270101.rbf", False), ("NDS_20270101.mgl", False)):
    leer(CORES, datei)
    check("%s: %s" % (datei, "erkannt" if soll else "ein anderer"),
          (SYS.optional_core_file(MUSTER) is not None) == soll)
    os.remove(os.path.join(CORES, datei))


def namen(baum):
    raus = []
    for it in baum["items"]:
        raus.append(it)
    for unter in baum.get("folders", {}).values():
        raus += namen(unter)
    return raus


def scan(mit_core):
    weg = (fe.paths.GAMES_BASES, SYS.OPTIONAL_GAME_SYSTEMS[:],
           SYS.GAME_SYSTEMS[:])
    core = os.path.join(CORES, "NDS_20270101.rbf")
    if mit_core:
        leer(core)
    elif os.path.exists(core):
        os.remove(core)
    try:
        fe.paths.GAMES_BASES = [GAMES]
        for m in (SYS, SCAN):
            m.OPTIONAL_GAME_SYSTEMS[:] = [
                (disp, syskey, ordner, rbf, endungen, MUSTER)]
            m.GAME_SYSTEMS[:] = []
        return dict((c[0], c[1]) for c in SCAN._scan_games_disk())
    finally:
        fe.paths.GAMES_BASES = weg[0]
        for m in (SYS, SCAN):
            m.OPTIONAL_GAME_SYSTEMS[:] = weg[1]
            m.GAME_SYSTEMS[:] = weg[2]


SPIEL = "New Super Mario Bros. (Europe) (En,Fr,De,Es,It).nds"
# So sieht der Ordner auf einer echten Karte aus: BIOS und Schrift dabei
for d in ("boot0.rom", "boot1.rom", "boot1.vhd", "boot2.rom", "boot3.rom"):
    leer(NDS, d)
check("nur BIOS-Dateien: keine Kategorie", disp not in scan(True),
      scan(True))
leer(NDS, SPIEL)
leer(NDS, "Jump and Run", "Zweites.NDS")
da = scan(True)
check("mit Core und Spielen ist sie da", disp in da, list(da))
alle = namen(da[disp]) if disp in da else []
check("beide Spiele, auch im Unterordner und gross geschrieben, kein BIOS",
      len(alle) == 2 and not [a for a in alle if "boot" in str(a).lower()],
      alle)
check("ohne Core ist sie weg", disp not in scan(False))

print("Test 2: die Startdatei")
import fe.launch as LA                                   # noqa: E402
rom = "/media/usb0/games/NDS/" + SPIEL
_, typ, index = endungen[".nds"]
check("Typ f, Index 1", (typ, index) == ("f", 1), endungen)
check("Index aus der Tabelle auch fuer alte Merker",
      LA.index_aus_system("_Console/NDS", rom, "f", 0) == ("f", 1),
      LA.index_aus_system("_Console/NDS", rom, "f", 0))

print("Test 3: was je System eingetragen sein muss")
import fe.ladebild as LB                                 # noqa: E402
import fe.ladeszene as LS                                # noqa: E402
import fe.problemloeser as PL                            # noqa: E402
import fe.rom_orte as RO                                 # noqa: E402
import fe.snac as SN                                     # noqa: E402
import fe.streamer as ST                                 # noqa: E402
import fe.attract_spiel as AS                            # noqa: E402
import fe.retroachievements as RA                        # noqa: E402
check("Libretro-Name fuer Cover und Spieldaten",
      SYS.download_systeme().get("NDS") == (
          ["NDS"], {".nds": "Nintendo - Nintendo DS"}),
      SYS.download_systeme().get("NDS"))
check("Anzeigename", SYS.system_display_name("NDS") == "Nintendo DS")
check("Ladebildschirm: Handheld in Farbe",
      LS.szene_fuer("NDS") == "hand" and "NDS" in LS.BUNT
      and "NDS" in LB.MODUL)
check("Ordner mit anderem Namen wird gefunden",
      "nintendods" in RO.ALIASE["NDS"] and PL.ALIAS["nintendods"] == "NDS"
      and PL.ALIAS["nds"] == "NDS")
check("Tasten-Anzeige: alle acht Tasten des DS", set(
    ST.SYSTEME["NDS"][1].split()) >= set("a b x y l r select start".split()))
check("kein SNAC", "NDS" in SN.OHNE_SNAC)
check("der Attract-Modus spielt es nicht von selbst an",
      "NDS" not in AS.ERLAUBT)
check("keine Erfolge, solange es keinen RA-Core gibt",
      "NDS" not in RA.RA_CONSOLE_MAP)
with open(os.path.join(_FE, "frontend.py"), encoding="utf-8") as f:
    quelle = f.read()
i = quelle.index("SYSTEM_ACCENT = {")
farben = {}
exec(quelle[i:quelle.index("\n}", i) + 2], {}, farben)   # noqa: S102
farben = farben["SYSTEM_ACCENT"]
check("eigene Farbe, die kein anderes System hat", "NDS" in farben
      and list(farben.values()).count(farben["NDS"]) == 1)

print("Test 4: die Bilder")
for wo, mass in (("sysart", (320, 420)), ("sysart_foto", (420, 320))):
    with open(os.path.join(_FE, wo, "NDS.art"), "rb") as f:
        roh = f.read()
    b, h = struct.unpack("<HH", roh[4:8])
    pix = zlib.decompress(roh[8:])
    ecken = {pix[k:k + 3] for k in (0, (b - 1) * 4, (h - 1) * b * 4,
                                    (b * h - 1) * 4)}
    check("%s: Groesse und Grund" % wo, roh[:4] == b"ART1"
          and (b, h) == mass and len(pix) == b * h * 4
          and ecken == {bytes((44, 32, 28))}, (b, h, ecken))
    check("%s: unter 250 KB" % wo, len(roh) < 250000, len(roh))

print("Test 5: waehrend eines Spiels bleibt der Bildspeicher in Ruhe")
# Der Core legt das Spiel ab 0x22E00000 ab. Dort liegt auch das Roehrenbild
# des Dragend-OSD. Es kommt nur, wenn Dragend eines schickt, und Dragend
# wartet waehrend des Spiels in run_core().
i = quelle.index("    def run_core(self")
block = quelle[i:quelle.index("\n    def ", i + 10)]
j = block.index("        launch_core(path)")
k = block.index("back_to_frontend", block.index("play_start ="))
import re                                                # noqa: E402
check("nach dem Start zeichnet run_core() nichts mehr bis zur Rueckkehr",
      not re.search(r"self\.(draw|fb\.(flip|clear|rect|text|blit))",
                    block[j:k]),
      re.findall(r"self\.(?:draw\w*|fb\.\w+)", block[j:k]))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    sys.exit(1)
print("Alle Tests bestanden.")
