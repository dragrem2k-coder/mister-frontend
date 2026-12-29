#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_19.py: ein nachgebauter MiSTer
(die echte Verwaltung ueber einem Ordner) und ein echter Town-Bot-Server.
Aufruf: <Ordner>. Schreibt eine JSON-Zeile mit den Adressen und laeuft, bis
die Eingabe endet."""
import json
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))
sys.path.insert(0, os.path.join(_REPO, "town_bot"))
import fe.fehlerbericht as FB                             # noqa: E402
import fe.pc_zugriff as PCZ                               # noqa: E402
import fe.sicherung as SI                                 # noqa: E402
import fe.speicherplatz as SP                             # noqa: E402
import fe.verwaltung as VW                                # noqa: E402
import town_kern as K                                     # noqa: E402
import town_server as S                                   # noqa: E402

W = sys.argv[1]
FAT = os.path.join(W, "fat")
PCZ.MISTER = SP.MISTER = FAT
SI.ORDNER = os.path.join(FAT, "frontend")
SI.ZIEL = os.path.join(SI.ORDNER, "sicherung")
FB.ZIEL = os.path.join(W, "bericht")
SP._statvfs = lambda p: (64 << 30, 20 << 30)
SP.SPST._mounts = lambda pfad="": [(FAT, "exfat"), ("/media/usb0", "exfat")]
if os.name == "nt":
    # die Pfadpruefung rechnet mit "/"; geprueft wird sie woanders
    VW.Bestand._im_system = lambda self, sk, pfad: sk in self.systeme
SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)}),
       ("Nintendo", "NES", ("NES",), "NES", {".nes": (1, 2, 3)})]
b = VW.Bestand(SYS, lambda: [os.path.join(FAT, "games")],
               art_basen=(os.path.join(FAT, "frontend", "art_hd"),
                          os.path.join(FAT, "frontend", "art")))
v = VW.Verwaltung(b, port=0, town_datei=os.path.join(FAT, "frontend",
                                                     "town.json"))
v.pin_fn = lambda: None
v.start()
daten = K.Daten(os.path.join(W, "town.db"))
t = S.TownServer(K.Api(daten, protokoll=lambda *a: None), 0, "127.0.0.1")
tp = t.start()
print(json.dumps({"mister": "127.0.0.1:%d" % v._httpd.server_address[1],
                  "town": "127.0.0.1:%d" % tp}), flush=True)
sys.stdin.read()
v.stop()
t.stop()
os._exit(0)
