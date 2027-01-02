#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 500: Cover, die ein Skript nachlaedt, sind gleich da. Und der
Webhost ist vor Libretro dran."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402
import fe.art as A                                       # noqa: E402
import mister_boxart as MB                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  " + str(extra)[:300]))
    if not cond:
        fails.append(label)


A.ART_HD = tempfile.mkdtemp()
H.set_screen(1920, 1080)
f = H.make_frontend(page=1, titles=["Spiel 1"])
SPIEL = "Chrono Trigger (USA) (En,Fr)"


def ablegen(name):
    os.makedirs(os.path.join(A.ART_HD, "NDS"), exist_ok=True)
    with open(os.path.join(A.ART_HD, "NDS", name + ".jpg"), "wb") as d:
        d.write(b"\xff\xd8\xff")


check("vorher kein Cover", not A.cover_bekannt(A.ART_HD, "NDS", SPIEL))
f._auf_konsole = lambda *a, **k: ablegen(SPIEL)
f.run_script("/media/fat/Scripts/Frontend_Boxart_Download.sh")
check("nach dem Nachladen gefunden", A.cover_bekannt(A.ART_HD, "NDS", SPIEL))
f._auf_konsole = lambda *a, **k: None
merk = A._art_index_cache.get((A.ART_HD, "NDS"))
f.run_script("/media/fat/Scripts/irgendwas.sh")
check("ein Skript ohne neue Cover laesst die Merker stehen",
      merk is not None and A._art_index_cache.get((A.ART_HD, "NDS")) is merk)



class ImHintergrund(object):
    """fe/cover_laden.py, ein System eben fertig, dann ganz zu Ende."""
    proc, rc, abgebrochen, ergebnis = 1, 0, False, (1, 0, 0, 0)
    fertig = ["SMS"], False

    def pruefen(self):
        return self.fertig


def sms():
    return A.cover_bekannt(A.ART_HD, "SMS", SPIEL)


f.cover_laden = ImHintergrund()
check("im Hintergrund: vorher nichts", not sms())
os.makedirs(os.path.join(A.ART_HD, "SMS"))
with open(os.path.join(A.ART_HD, "SMS", SPIEL + ".png"), "wb") as d:
    d.write(b"x")
f._cover_laden_tick(1e6)
check("im Hintergrund: gefunden, sobald das System fertig ist", sms())

BILD, gefragt = b"\x89PNG....", []


def holen(url, timeout=0):
    gefragt.append(url)
    if url.endswith("/"):
        return b'<a href="Tetris.png">'
    return BILD


q = MB.CoverQuellen(holen)
check("geladen", q.cover("Nintendo - Game Boy", "Tetris.png") == BILD)
check("vom Webhost, Libretro wird nicht gefragt",
      q.zahl["Webhost"] == 1 and all(u.startswith(MB.COVER_HOST)
                                     for u in gefragt), gefragt)
check("System, das der Webhost nicht hat: Libretro",
      q.cover("Nintendo - Nintendo DS", "X.png") == BILD
      and q.zahl["Libretro"] == 1, q.zahl)
print("FEHLER: %s" % fails if fails else "Alles in Ordnung.")
sys.exit(1 if fails else 0)
