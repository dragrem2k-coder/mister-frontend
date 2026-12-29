#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Town-Bot unter Linux (Build 422, Bot 1.9).

NUTZER: "Braeuchte den Dragend Town Bot, um ihn auf einem Linux-Server zu
testen, die EXE bringt mir da nichts - kannst du mir einmal eine Linux-
Variante erstellen?" (ein Raspberry Pi 2B).

GEPRUEFT WIRD:
  1. Das Paket (tools/town_bot_linux_paket.py): genau die drei
     Programmdateien und die vier Beigaben in dragend_town_bot_linux/,
     Skripte ausfuehrbar, kein Token, keine Daten.
  2. installieren.sh: Syntax; verweigert root und Leerzeichen; ein echter
     Lauf (mit Ersatz fuer pip, ohne Netz) legt Programm, start.sh
     (umask 077) und dienst_einrichten.sh an und laesst bei einem zweiten
     Lauf town_bot.json und town.db unberuehrt.
  3. dienst_einrichten.sh: Syntax; nur mit sudo, nie als root, nur mit
     Token; der Dienst laeuft als Besitzer des Ordners, UMask 0077,
     Neustart bei Fehlern mit Grenze; --entfernen.
  4. Der Bot: town_bot.json auf Linux nur fuer den Besitzer (0600), die
     Hinweise nennen unter Linux keine Windows-Firewall, Version 1.9,
     discord.py wie im Windows-Bau.

Ausfuehren:
    python3 tools/test_town_bot_linux.py
"""
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
BOT = os.path.join(REPO, "town_bot")
LINUX = os.path.join(BOT, "linux")
sys.path.insert(0, HIER)
sys.path.insert(0, BOT)

import town_bot_linux_paket as P                         # noqa: E402

fails = []
_VERSION = re.search(r'^VERSION = "([0-9.]+)"', open(os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "town_bot",
    "town_kern.py"), encoding="utf-8").read(), re.M).group(1)


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="townlinux_")
os.chmod(TMP, 0o777)
INST = os.path.join(LINUX, "installieren.sh")
DIENST = os.path.join(LINUX, "dienst_einrichten.sh")
QI = open(INST, encoding="utf-8").read()
QD = open(DIENST, encoding="utf-8").read()

# ---------------------------------------------------------------------
print("Test 1: das Paket")
# ---------------------------------------------------------------------
paket = P.bauen(os.path.join(TMP, "Dragend_Town_Bot_Linux.tar.gz"))
with tarfile.open(paket) as tar:
    eintraege = {m.name: m for m in tar.getmembers()}
erwartet = {"dragend_town_bot_linux"} | {
    "dragend_town_bot_linux/" + n for n in (
        "dragend_town_bot.py", "town_kern.py", "town_server.py",
        "town_netplay.py", "town_sicherung.py", "town_verwalten.py",
        "installieren.sh", "dienst_einrichten.sh", "usb_platte.sh",
        "verwalten.sh", "requirements.txt",
        "LIESMICH.md")}
check("genau Programm und Beigaben in einem Ordner",
      set(eintraege) == erwartet, sorted(eintraege))
check("Skripte ausfuehrbar, der Rest nicht",
      all((eintraege[n].mode & 0o111) == (0o111 if n.endswith(".sh")
                                          else 0)
          for n in eintraege if n != "dragend_town_bot_linux"))
check("kein Token, keine Daten",
      not any(n.endswith((".json", ".db")) for n in eintraege))
check("im Repo ausfuehrbar (git merkt sich das Recht)",
      os.access(INST, os.X_OK) and os.access(DIENST, os.X_OK))

# ---------------------------------------------------------------------
print()
print("Test 2: installieren.sh")
# ---------------------------------------------------------------------
check("Syntax", subprocess.run(["bash", "-n", INST]).returncode == 0)
check("verweigert root, Leerzeichen, alte Python-Fassungen",
      '[ "$(id -u)" -ne 0 ] || fehler' in QI and '*" "*) fehler' in QI
      and "sys.version_info >= (3, 8)" in QI)
check("kopiert nie town_bot.json oder town.db",
      not re.search(r"cp [^\n]*(town_bot\.json|town\.db)", QI))
check("start.sh mit umask 077 und dem Ordner als --ordner",
      "umask 077" in QI and '--ordner "$ZIEL"' in QI)


def als_anderer(befehl, env):
    """Als normaler Benutzer ausfuehren: unter root ueber 'nobody'."""
    if os.geteuid() != 0:
        return subprocess.run(["bash", "-c", befehl], env=env,
                              capture_output=True, text=True)
    if shutil.which("su") is None:
        return None
    zeile = " ".join("%s=%s" % (k, v) for k, v in env.items()
                     if k in ("PATH", "HOME"))
    return subprocess.run(["su", "nobody", "-s", "/bin/bash", "-c",
                           "export %s; %s" % (zeile, befehl)],
                          capture_output=True, text=True)


# Ein Paket auspacken und mit einem Ersatz fuer venv/pip installieren
# (kein Netz): die vorhandene .venv/bin/python leitet "-m pip" ins Leere
# und alles andere an das echte python3 weiter, mit einem Ersatz-discord.
with tarfile.open(paket) as tar:
    if hasattr(tarfile, "data_filter"):
        tar.extractall(TMP, filter="data")
    else:
        tar.extractall(TMP)
ZIEL = os.path.join(TMP, "ziel")
os.makedirs(os.path.join(ZIEL, ".venv", "bin"))
stub = os.path.join(TMP, "stub")
os.makedirs(os.path.join(stub, "discord"))
open(os.path.join(stub, "discord", "__init__.py"), "w").write(
    "__version__ = 'test'\n")
py = os.path.join(ZIEL, ".venv", "bin", "python")
open(py, "w").write('#!/bin/sh\nif [ "$1" = "-m" ] && [ "$2" = "pip" ]; '
                    'then exit 0; fi\nPYTHONPATH="%s" exec %s "$@"\n'
                    % (stub, sys.executable))
open(os.path.join(ZIEL, "town_bot.json"), "w").write('{"token": "geheim"}')
open(os.path.join(ZIEL, "town.db"), "w").write("daten")
for wurzel, dirs, files in os.walk(TMP):
    for n in dirs + files:
        os.chmod(os.path.join(wurzel, n),
                 0o777 if n in dirs or n.endswith((".sh", "python"))
                 else 0o666)
if os.geteuid() == 0:
    # Wie auf dem Pi: alles gehoert dem Benutzer, der installiert.
    import pwd
    _nb = pwd.getpwnam("nobody")
    for wurzel, dirs, files in os.walk(TMP):
        for n in dirs + files:
            os.chown(os.path.join(wurzel, n), _nb.pw_uid, _nb.pw_gid)
env = {"PATH": "/usr/bin:/bin", "HOME": TMP}
befehl = "cd %s/dragend_town_bot_linux && ./installieren.sh %s" % (TMP, ZIEL)
erg = als_anderer(befehl, env)
if erg is None:
    print("  --   echter Lauf uebersprungen (kein su)")
else:
    check("echter Lauf: fertig, Pruefung bestanden",
          erg.returncode == 0 and ("Bot %s" % _VERSION) in erg.stdout
          and "Fertig." in erg.stdout, (erg.returncode, erg.stdout[-400:],
                                        erg.stderr[-400:]))
    check("Programm, start.sh und dienst_einrichten.sh liegen da",
          all(os.path.exists(os.path.join(ZIEL, n)) for n in (
              "dragend_town_bot.py", "town_kern.py", "town_server.py",
              "town_netplay.py", "start.sh", "dienst_einrichten.sh", "LIESMICH.md"))
          and os.access(os.path.join(ZIEL, "start.sh"), os.X_OK))
    check("town_bot.json und town.db unberuehrt, jetzt nur fuer den "
          "Besitzer", open(os.path.join(ZIEL, "town_bot.json")).read()
          == '{"token": "geheim"}'
          and open(os.path.join(ZIEL, "town.db")).read() == "daten"
          and stat.S_IMODE(os.stat(os.path.join(ZIEL, "town_bot.json"))
                           .st_mode) == 0o600)
    start = open(os.path.join(ZIEL, "start.sh")).read()
    check("start.sh startet genau diesen Ordner",
          "umask 077" in start and "%s/.venv/bin/python" % ZIEL in start
          and "--ordner \"%s\"" % ZIEL in start and '"$@"' in start, start)
if os.geteuid() == 0:
    erg = subprocess.run(["bash", INST, os.path.join(TMP, "x")],
                         capture_output=True, text=True)
    check("als root: abgelehnt", erg.returncode != 0
          and "ohne sudo" in erg.stderr and not os.path.exists(
              os.path.join(TMP, "x")))
erg = als_anderer("cd %s/dragend_town_bot_linux && ./installieren.sh "
                  "'%s/mit leer'" % (TMP, TMP), env)
if erg is not None:
    check("Leerzeichen im Ordner: abgelehnt", erg.returncode != 0
          and "Leerzeichen" in erg.stderr)

# ---------------------------------------------------------------------
print()
print("Test 3: dienst_einrichten.sh")
# ---------------------------------------------------------------------
check("Syntax", subprocess.run(["bash", "-n", DIENST]).returncode == 0)
check("nur mit sudo, nie als root, nur mit Token",
      '[ "$(id -u)" -eq 0 ] || fehler' in QD
      and '[ "$BENUTZER" != "root" ] || fehler' in QD
      and "noch kein Token" in QD)
# Seit dem Server-Paket: nach einem Stromausfall ist das Internet spaeter da
# als der Rechner - keine Obergrenze mehr, aber Halt bei falschem Token (2).
check("Dienst: Besitzer des Ordners, UMask 0077, Neustart ohne Grenze",
      "User=$BENUTZER" in QD and "UMask=0077" in QD
      and "Restart=on-failure" in QD and "StartLimitIntervalSec=0" in QD
      and "RestartPreventExitStatus=2" in QD and "RestartSec=90" in QD
      and "NoNewPrivileges=true" in QD
      and "--ordner $ORDNER" in QD and "After=network-online.target" in QD)
check("--entfernen stoppt und loescht nur die Dienstdatei",
      'systemctl disable --now "$NAME"' in QD and 'rm -f "$DIENST"' in QD
      and "rm -rf" not in QD)

# ---------------------------------------------------------------------
print()
print("Test 4: der Bot")
# ---------------------------------------------------------------------
import dragend_town_bot as B                             # noqa: E402
import town_kern as K                                    # noqa: E402
p = os.path.join(TMP, "town_bot.json")
B.config_speichern(p, {"token": "x"})
check("town_bot.json nur fuer den Besitzer (0600)",
      stat.S_IMODE(os.stat(p).st_mode) == 0o600)
qb = open(B.__file__, encoding="utf-8").read()
check("Linux-Hinweise statt Windows-Firewall",
      'if os.name == "nt":' in qb and "eine Firewall (etwa ufw)" in qb
      and "dienst_einrichten.sh" in qb)
check("Bot-Version ab 1.9 (Build 424: 2.0)", K.VERSION == _VERSION
      and tuple(int(x) for x in K.VERSION.split(".")) >= (1, 9))
wf = open(os.path.join(REPO, ".github", "workflows", "town_bot.yml"),
          encoding="utf-8").read()
req = open(os.path.join(LINUX, "requirements.txt"), encoding="utf-8").read()
pin = re.search(r"discord\.py==([0-9.]+)", wf)
check("discord.py wie im Windows-Bau", pin and
      ("discord.py==%s" % pin.group(1)) in req, pin and pin.group(1))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
