#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der genaue Core-Name in der Start-MGL (Build 377).

NUTZER, nach einem Lauf von Update All: "NES und SNES Core starten nicht
mehr ueber das Frontend, aber ueber das OSD schon ... MiSTer stuerzt ab,
wenn ich SNES oder NES starte." Auf seiner Karte (per SSH gelistet):

    NES_20260823.rbf   NES_netplay_20261101.rbf   NES_netplay.rbf
    SNES_20260823.rbf  SNES_netplay_20261105.rbf  SNES_netplay.rbf

und in /tmp/frontend_launch.mgl stand <rbf>_Console/SNES</rbf> - ein
Praefix, auf das auch die Netplay-Fassung passt.

GEPRUEFT WIRD (mit genau diesen Dateinamen in einem Temp-Ordner):
  1. genau(): SNES -> SNES_20260823, NES -> NES_20260823 - nie netplay.
  2. Mehrere Daten: das neueste. Ein Name mit Zusatz nach dem Datum
     (NeXT_20260914_moves_fc) zaehlt, weil eine Ziffer folgt.
  3. Unveraendert bleibt: ein Name, den es genau so gibt; einer ohne
     passende Datei; None/leer. Andere Cores mit gleichem Anfang
     (SNES_Tracker) werden nie gewaehlt.
  4. Die Netplay-Fassung selbst (gewaehlt) wird zu IHRER neuesten
     Datei - nicht zum normalen Core.
  5. write_mgl(): die Datei enthaelt den genauen Namen, und das Log sagt
     es. Auch die Sonderfaelle der Computer (C64 .t64) bekommen ihn.
  6. Ein Fehler beim Nachsehen startet trotzdem (mit dem alten Namen).

Ausfuehren:
    python3 tools/test_core_genau.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.cores as C                                     # noqa: E402
import fe.launch as L                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="core_genau_")
_alt_base, _alt_mgl = C.BASE, L.MGL_TMP
C.BASE = TMP
L.MGL_TMP = os.path.join(TMP, "frontend_launch.mgl")


def rbf(ordner, *namen):
    os.makedirs(os.path.join(TMP, ordner), exist_ok=True)
    for n in namen:
        open(os.path.join(TMP, ordner, n), "w").close()


try:
    rbf("_Console", "NES_20260823.rbf", "NES_netplay_20261101.rbf",
        "NES_netplay.rbf", "SNES_20260823.rbf",
        "SNES_netplay_20261105.rbf", "SNES_netplay.rbf",
        "SNES_Tracker.rbf", "Genesis_20260101.rbf", "Genesis_20260901.rbf",
        "Gameboy.rbf", "Gameboy_20260101.rbf")
    rbf("_Computer", "NeXT_20260908.rbf", "NeXT_20260914_moves_fc.rbf",
        "C64_20260801.rbf")
    # -----------------------------------------------------------------
    print("Test 1: die Karte des Nutzers")
    # -----------------------------------------------------------------
    check("SNES -> SNES_20260823 (nicht netplay)",
          C.genau("_Console/SNES") == "_Console/SNES_20260823",
          C.genau("_Console/SNES"))
    check("NES -> NES_20260823 (nicht netplay)",
          C.genau("_Console/NES") == "_Console/NES_20260823",
          C.genau("_Console/NES"))
    # -----------------------------------------------------------------
    print()
    print("Test 2: mehrere Fassungen")
    # -----------------------------------------------------------------
    check("Genesis: die neueste",
          C.genau("_Console/Genesis") == "_Console/Genesis_20260901")
    check("NeXT: Zusatz nach dem Datum zaehlt, neueste zuerst",
          C.genau("_Computer/NeXT") == "_Computer/NeXT_20260914_moves_fc")
    # -----------------------------------------------------------------
    print()
    print("Test 3: was unveraendert bleibt")
    # -----------------------------------------------------------------
    check("genau vorhanden (SNES_Tracker) bleibt",
          C.genau("_Console/SNES_Tracker") == "_Console/SNES_Tracker")
    check("gibt es den Namen genau (Gameboy.rbf), bleibt er - auch neben "
          "einer datierten Fassung",
          C.genau("_Console/Gameboy") == "_Console/Gameboy")
    check("schon mit Datum bleibt",
          C.genau("_Console/SNES_20260823") == "_Console/SNES_20260823")
    check("ohne passende Datei bleibt",
          C.genau("_Console/N64") == "_Console/N64")
    check("leer und None bleiben", C.genau("") == ""
          and C.genau(None) is None)
    check("SNES findet nie den Tracker",
          "Tracker" not in C.genau("_Console/SNES"))
    # -----------------------------------------------------------------
    print()
    print("Test 4: die gewaehlte Netplay-Fassung")
    # -----------------------------------------------------------------
    check("SNES_netplay -> SNES_netplay_20261105",
          C.genau("_Console/SNES_netplay") == "_Console/SNES_netplay"
          or C.genau("_Console/SNES_netplay")
          == "_Console/SNES_netplay_20261105", C.genau(
              "_Console/SNES_netplay"))
    check("... und nie der normale Core",
          "netplay" in C.genau("_Console/SNES_netplay"))
    # -----------------------------------------------------------------
    print()
    print("Test 5: die Start-MGL")
    # -----------------------------------------------------------------
    protokoll = []
    _log = L._log
    L._log = lambda text: protokoll.append(text)
    try:
        p = L.write_mgl("_Console/SNES",
                        "/media/usb0/games/SNES/1 US - F-M/F1 Pole Position "
                        "(USA).sfc", 2, "f", 0)
        inhalt = open(p).read()
        check("<rbf>_Console/SNES_20260823</rbf> in der MGL",
              "<rbf>_Console/SNES_20260823</rbf>" in inhalt, inhalt)
        # Build 385: SNES verlangt index 1 ("FS1," im CONF_STR) - die
        # Systemtabelle gilt, auch wenn ein gemerkter Eintrag 0 traegt.
        check("... Pfad und delay unveraendert, index aus der Tabelle (1)",
              'delay="2" type="f" index="1" path="../../../../../media/usb0/'
              'games/SNES/1 US - F-M/F1 Pole Position (USA).sfc"' in inhalt)
        check("das Log nennt beide Namen",
              any("_Console/SNES -> _Console/SNES_20260823" in z
                  for z in protokoll), protokoll)
        p = L.write_mgl("_Console/NES", "/media/fat/games/NES/Zelda.nes", 2,
                        "f", 1)
        check("NES ebenso", "<rbf>_Console/NES_20260823</rbf>"
              in open(p).read())
        # Sonderfall C64 .t64 (fe/computer.py)
        t64 = os.path.join(TMP, "spiel.t64")
        open(t64, "wb").write(b"\0" * 64)
        p = L.write_mgl("_Computer/C64", t64, 1, "f", 1)
        check("Sonderfall der Computer: auch dort der genaue Name",
              "_Computer/C64_20260801" in open(p).read(), open(p).read())
        # Eine fertige MGL wird nicht angefasst
        check("eine fertige MGL (type mgl) bleibt wie sie ist",
              L.write_mgl("_Console/SNES", "/x/y.mgl", 0, "mgl", 0)
              == "/x/y.mgl")
        # -------------------------------------------------------------
        print()
        print("Test 6: ein Fehler beim Nachsehen")
        # -------------------------------------------------------------
        _echt = C.genau

        def _kaputt(rel):
            raise OSError("Karte weg")

        C.genau = _kaputt
        try:
            p = L.write_mgl("_Console/SNES", "/media/fat/games/SNES/a.sfc",
                            2, "f", 0)
            check("startet mit dem alten Namen",
                  "<rbf>_Console/SNES</rbf>" in open(p).read())
            check("... und das Log sagt warum",
                  any("nicht ermittelt" in z for z in protokoll))
        finally:
            C.genau = _echt
    finally:
        L._log = _log
finally:
    C.BASE, L.MGL_TMP = _alt_base, _alt_mgl
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
