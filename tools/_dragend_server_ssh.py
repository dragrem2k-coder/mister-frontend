#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Steht im Test an der Stelle von ssh: nimmt dasselbe entgegen wie der
echte Server und laesst dragend_server_fern.py hier laufen, in einem
Wegwerf-Ordner (Umgebungsvariable DS_WELT). Nur was es am PC nicht gibt -
systemctl, journalctl, sudo, die eingehaengte Platte - ist nachgebaut."""
import json
import os
import shutil
import sys

WELT = os.environ["DS_WELT"]
STAND = os.path.join(WELT, "stand.json")


def stand(**neu):
    with open(STAND, encoding="utf-8") as f:
        d = json.load(f)
    if neu:
        d.update(neu)
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump(d, f)
    return d


w = stand()
with open(os.path.join(WELT, "aufrufe.txt"), "a", encoding="utf-8") as _f:
    _f.write(json.dumps(sys.argv[1:]) + "\n")
if w.get("ssh_fehler"):
    sys.stderr.write(w["ssh_fehler"])
    sys.exit(255)
print("Willkommen! (aus der .bashrc)", flush=True)
ein = sys.stdin.buffer
quelle = ein.read(int(ein.readline()))
if w.get("haengt"):
    import time
    time.sleep(30)
ns = {"__name__": "fern"}
exec(compile(quelle, "fern", "exec"), ns)
HEIM, MNT = os.path.join(WELT, "heim"), os.path.join(WELT, "platte")
TOWN = os.path.join(HEIM, "dragend-town")


def version():
    return ns["bot_version"]()


def bot_startet():
    if version() in stand()["kaputte_fassungen"]:
        return False
    import sqlite3
    db = sqlite3.connect(os.path.join(TOWN, "town.db"))
    try:
        return not db.execute("SELECT COUNT(*) FROM spieler WHERE "
                              "name='KAPUTT'").fetchone()[0]
    finally:
        db.close()


def lauf(befehl, zeit=20, zeile=None):
    s = stand()
    with open(os.path.join(WELT, "befehle.txt"), "a",
              encoding="utf-8") as f:
        f.write(" ".join(befehl) + "\n")
    if befehl[0] == "sudo":
        assert befehl[1] == "-n" and befehl[2].endswith("/systemctl")
        if not s["rechte"]:
            return 1, "sudo: a password is required"
        tat = befehl[3]
        if tat == "reboot":
            return 0, ""
        name = {"dragend-town-bot.service": "bot",
                "netplay-server.service": "netplay"}[befehl[4]]
        if tat == "is-active":
            return (0 if s[name] else 3), ""
        stand(**{name: tat != "stop" and (name != "bot" or bot_startet())})
        return 0, ""
    if befehl[:2] == ["systemctl", "show"]:
        an = s["bot" if "town" in befehl[2] else "netplay"]
        return 0, ("LoadState=loaded\nActiveState=%s\nSubState=x\n"
                   "ActiveEnterTimestampMonotonic=5000000\n"
                   % ("active" if an else "failed"))
    if befehl[0] == "journalctl":
        return 0, "2026-12-29T10:00:00 srv bot[1]: Town laeuft (%s)\n" \
            "2026-12-29T10:00:05 srv bot[1]: FEHLER: Probe\n" \
            "netplay.ini: server=x:7845  key=abc123DEF name=<player>\n" \
            "Anmeldung mit GEHEIMTOKEN\n" \
            "http 1.2.3.4: wrong key" % befehl[2]
    if befehl[0] == "bash":
        paket = os.path.dirname(befehl[1])
        assert os.path.basename(befehl[1]) == "installieren.sh"
        for n in os.listdir(paket):
            shutil.copyfile(os.path.join(paket, n),
                            os.path.join(befehl[2], n))
        zeile("Installiere nach " + befehl[2])
        if s.get("abriss"):
            sys.stdout.flush()
            os.close(1)               # die Verbindung ist weg
        if version() in s["installiert_nicht"]:
            zeile("FEHLER: pip")
            return 1, "FEHLER: pip"
        zeile("Fertig.")
        return 0, "Fertig."
    if befehl[0] == "hostname":
        return 0, "dragend-server\n"
    if befehl[0] == "tailscale":
        return 0, "https://probe.example.net (Funnel on)\n"
    return 127, ""


def antwort(url):
    s = stand()
    if url.endswith("/version"):
        return {} if s["netplay"] else None
    return {"dienst": "Dragend Town Bot", "version": version(),
            "discord": "an", "anmelden": True} if s["bot"] else None


_lesen = ns["lesen"]
SYSTEM = {"/proc/uptime": "200000.5 1", "/proc/loadavg": "0.12 0 0 1/2 3",
          "/proc/meminfo": "MemTotal:  8000000 kB\nMemAvailable: 6000000 kB",
          "/etc/os-release": 'NAME=x\nPRETTY_NAME="Ubuntu 26.04 LTS"\n',
          "/var/lib/update-notifier/updates-available": "\n7 Updates\n"}
ns.update(HEIM=HEIM, MNT=MNT, lauf=lauf, antwort=antwort, WARTEN=1.5,
          platte_da=lambda: stand()["platte"],
          lesen=lambda p: SYSTEM[p] if p in SYSTEM else _lesen(p),
          usb=lambda: os.path.join(MNT, "dragend-town")
          if ns["config"]().get("sicherung_usb") else "")
ns["haupt"]()
