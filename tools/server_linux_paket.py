#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Komplettpaket fuer einen kleinen Linux-Server: Town-Bot und
Netplay-Server zusammen (Ubuntu/Debian, Intel/AMD 64 Bit).

    python3 tools/server_linux_paket.py mister-netplay-v0.8.zip [ziel.tar.gz]

Der Netplay-Server ist misternetplay (GPL-3.0) und liegt NICHT in diesem
Repo: er kommt aus dem Release-ZIP, das man selbst laedt
(github.com/vivitheblackmage/misternetplay, Release v0.8). Jede Datei daraus
muss genau der bekannten Pruefsumme entsprechen, sonst wird nichts gebaut.
Er wird unveraendert mitgegeben, mit Lizenz und Quellenangabe.

Kein Token, kein Schluessel, keine Daten im Paket."""
import hashlib
import io
import os
import sys
import tarfile
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import town_bot_linux_paket as BOT                              # noqa: E402

REPO = os.path.dirname(HIER)
SERVER = os.path.join(BOT.LINUX, "server")
ORDNER = "dragend_server_linux"
NAME = "Dragend_Server_Linux.tar.gz"
SKRIPTE = ("einrichten.sh", "status.sh", "sicherung.sh")
WURZEL_ZIP = "mister-netplay-v0.8/"
# Name im ZIP -> (Name im Paket, SHA-256)
NETPLAY = {
    "Server/netplay-server-linux-amd64": (
        "netplay-server-linux-amd64",
        "0eff77a25ef43c1e9cdbb4f8ebc8372474106aa05b8e8ee5b1dba5e9d0a7344c"),
    "Server/install-linux.sh": (
        "install-linux.sh",
        "eb236b501616b2aa75d8254bb41c529de356195670e3c9d5cba434327f70c611"),
    "Server/README.md": (
        "README.md",
        "b885754180812520f0618e419d7e1bc1dc698a96bc954d7383be8505f4cde15a"),
    "Server/THIRD-PARTY.txt": (
        "THIRD-PARTY.txt",
        "177c444258a54b7dde001e317323defb127acc7aab34e03213d86d3412395388"),
    "SOURCE.txt": (
        "SOURCE.txt",
        "2b92de6a19150ab98ae7da8c0a3546a2a30c68757d177bac01ca1a5fe86592cc"),
}


def netplay_dateien(zip_pfad):
    """[(Name, Inhalt)] - ValueError, wenn eine Datei nicht die bekannte
    ist."""
    raus = []
    with zipfile.ZipFile(zip_pfad) as z:
        for im_zip, (name, soll) in sorted(NETPLAY.items()):
            try:
                roh = z.read(WURZEL_ZIP + im_zip)
            except KeyError:
                raise ValueError("%s fehlt im ZIP" % im_zip)
            if hashlib.sha256(roh).hexdigest() != soll:
                raise ValueError("%s ist nicht die Datei aus v0.8" % im_zip)
            raus.append((name, roh))
    return raus


def bauen(zip_pfad, ziel):
    netplay = netplay_dateien(zip_pfad)
    jetzt = int(time.time())

    def ordner(tar, name, modus=0o755):
        o = tarfile.TarInfo(name)
        o.type, o.mode, o.mtime = tarfile.DIRTYPE, modus, jetzt
        tar.addfile(o)

    def datei(tar, name, roh, modus):
        i = tarfile.TarInfo(name)
        i.size, i.mode, i.mtime = len(roh), modus, jetzt
        tar.addfile(i, io.BytesIO(roh))

    def lies(pfad):
        with open(pfad, "rb") as f:
            return f.read()

    with tarfile.open(ziel, "w:gz") as tar:
        ordner(tar, ORDNER)
        for n in SKRIPTE:
            datei(tar, "%s/%s" % (ORDNER, n), lies(os.path.join(SERVER, n)),
                  0o755)
        datei(tar, ORDNER + "/umzug.py",
              lies(os.path.join(SERVER, "umzug.py")), 0o644)
        # nur fuer den Besitzer: hier landen Token und Schluessel
        ordner(tar, ORDNER + "/umzug", 0o700)
        datei(tar, ORDNER + "/umzug/HIER_HINEIN.txt",
              lies(os.path.join(SERVER, "HIER_HINEIN.txt")), 0o644)
        ordner(tar, ORDNER + "/bot")
        for quelle, name, modus in BOT.dateien():
            datei(tar, "%s/bot/%s" % (ORDNER, name), lies(quelle), modus)
        ordner(tar, ORDNER + "/netplay")
        for name, roh in netplay:
            datei(tar, "%s/netplay/%s" % (ORDNER, name), roh,
                  0o755 if name in ("install-linux.sh",
                                    "netplay-server-linux-amd64") else 0o644)
        datei(tar, ORDNER + "/netplay/LICENSE",
              lies(os.path.join(REPO, "LICENSE")), 0o644)
    return ziel


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print("Geschrieben: %s" % bauen(
        sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else NAME))
