#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Programmsymbol von Dragend PC aus dem Dragend-Logo (Build 393).

Nimmt frontend/boot_logo/dragend_logo.art (das eigene Logo des
Projekts), schneidet das runde Drachen-Emblem ohne Schriftzug aus
(klein waere die Schrift ohnehin nicht lesbar) und schreibt:

  pc_tools/dragend.png  256x256, rund freigestellt (Fenstersymbol)
  pc_tools/dragend.ico  16, 24, 32, 48, 64, 128, 256 (EXE und Taskleiste)

Ausfuehren (Pillow noetig):
    python3 tools/pc_icon_erzeugen.py
"""
import os
import struct
import sys
import zlib

from PIL import Image, ImageDraw

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(WURZEL, "frontend", "boot_logo", "dragend_logo.art")
ZIEL = os.path.join(WURZEL, "pc_tools")
GROESSEN = (16, 24, 32, 48, 64, 128, 256)
# Das Emblem im 600x550-Logo: Kreismitte und Halbmesser; ab dieser
# Zeile beginnt der Schriftzug "DRAGEND" (wird schwarz uebermalt).
MITTE_X, MITTE_Y, HALB = 300, 222, 226
SCHRIFT_AB = 392


def emblem():
    with open(LOGO, "rb") as f:
        roh = f.read()
    if roh[:4] != b"ART1":
        raise SystemExit("dragend_logo.art: keine ART1-Datei")
    w, h = struct.unpack("<HH", roh[4:8])
    im = Image.frombytes("RGBA", (w, h), zlib.decompress(roh[8:]), "raw",
                         "BGRA")
    ImageDraw.Draw(im).rectangle((0, SCHRIFT_AB, w, h), fill=(0, 0, 0, 255))
    q = im.crop((MITTE_X - HALB, MITTE_Y - HALB, MITTE_X + HALB,
                 MITTE_Y + HALB)).resize((1024, 1024), Image.LANCZOS)
    maske = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(maske).ellipse((0, 0, 1023, 1023), fill=255)
    q.putalpha(maske)
    return q.resize((256, 256), Image.LANCZOS)


def main():
    q = emblem()
    q.save(os.path.join(ZIEL, "dragend.png"), optimize=True)
    q.save(os.path.join(ZIEL, "dragend.ico"),
           sizes=[(g, g) for g in GROESSEN])
    print("geschrieben: pc_tools/dragend.png, pc_tools/dragend.ico")
    return 0


if __name__ == "__main__":
    sys.exit(main())
