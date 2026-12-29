#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Linux-Paket des Town-Bots bauen (Build 422).

    python3 tools/town_bot_linux_paket.py [ziel.tar.gz]

Legt Dragend_Town_Bot_Linux.tar.gz an (Vorgabe: im aktuellen Ordner) mit
einem Ordner dragend_town_bot_linux/: die Programmdateien aus
town_bot/ und alles aus town_bot/linux/ (installieren.sh,
dienst_einrichten.sh, usb_platte.sh, verwalten.sh, requirements.txt,
LIESMICH.md). Kein Token, keine
Daten - die entstehen erst auf dem Linux-Rechner.

Wie die EXE nur fuer den Server-Admin, deshalb kein Release.
"""
import os
import sys
import tarfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
BOT = os.path.join(os.path.dirname(HIER), "town_bot")
LINUX = os.path.join(BOT, "linux")
ORDNER = "dragend_town_bot_linux"
PROGRAMM = ("dragend_town_bot.py", "town_kern.py", "town_netplay.py",
            "town_server.py", "town_sicherung.py", "town_verwalten.py")
AUSFUEHRBAR = ("installieren.sh", "dienst_einrichten.sh", "usb_platte.sh",
               "verwalten.sh")
BEIGABEN = AUSFUEHRBAR + ("requirements.txt", "LIESMICH.md")


def dateien():
    """[(Quelle, Name im Paket, Rechte)]."""
    raus = []
    for n in PROGRAMM:
        raus.append((os.path.join(BOT, n), n, 0o644))
    for n in BEIGABEN:
        raus.append((os.path.join(LINUX, n), n,
                     0o755 if n in AUSFUEHRBAR else 0o644))
    return raus


def bauen(ziel):
    def rechte(modus):
        def setzen(info):
            info.mode = modus
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            return info
        return setzen

    with tarfile.open(ziel, "w:gz") as tar:
        ordner = tarfile.TarInfo(ORDNER)
        ordner.type = tarfile.DIRTYPE
        ordner.mode = 0o755
        ordner.mtime = int(time.time())
        tar.addfile(ordner)
        for quelle, name, modus in dateien():
            tar.add(quelle, arcname="%s/%s" % (ORDNER, name),
                    filter=rechte(modus))
    return ziel


if __name__ == "__main__":
    ziel = sys.argv[1] if len(sys.argv) > 1 else \
        "Dragend_Town_Bot_Linux.tar.gz"
    print("Geschrieben: %s" % bauen(ziel))
