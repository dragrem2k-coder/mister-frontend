#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Komplettpaket Town-Bot + Netplay-Server fuer einen Linux-Rechner.

NUTZER: "ich habe jetzt diesen Fujitsu FUTRO S740 [...] mit Ubuntu Server
LTS, darauf sollen jetzt der bot und netplay server laufen" und "alles per
powershell ueber win 11 einrichten".

  1  umzug.py: ini, Token, Datenbank, Zertifikat vom alten PC - nichts
     ueberschreiben, nichts ausgeben, nur fuer den Besitzer lesbar
  2  das Paket: nur geprueftes misternetplay, keine Geheimnisse
  3  Skripte: Syntax, Reihenfolge, nie der Schluessel in der Ausgabe
  4  der Bot: falscher Token endet mit 2 (der Dienst haelt dann an)
"""
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SERVER = os.path.join(REPO, "town_bot", "linux", "server")
sys.path.insert(0, HIER)
sys.path.insert(0, SERVER)
import server_linux_paket as P                                  # noqa: E402
import umzug as U                                               # noqa: E402

fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


TMP = tempfile.mkdtemp(prefix="server446_")
AUSGABE = []


def ruf(*a, eingabe=""):
    p = subprocess.run([sys.executable, os.path.join(SERVER, "umzug.py")]
                       + list(a), input=eingabe.encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    AUSGABE.append(p.stdout.decode("utf-8", "replace"))
    return p.returncode


def lies(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def schreib(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return p


print("Test 1: der Umzug")
um, ziel = os.path.join(TMP, "umzug"), os.path.join(TMP, "ziel")
os.makedirs(um)
os.makedirs(ziel)
check("leerer Ordner: nichts zum Uebernehmen", ruf("vorhanden", um) == 1)
GEHEIM, TOKEN = "supergeheim123", "T" * 24 + ".xxxxxx." + "y" * 30
schreib(um + "/netplay-server.ini",
        "\ufeffport=7900 ; c\r\nkey=%s ; k\r\nroms=C:\\Spiele\r\n"
        "data_dir=daten\r\ngames=on\r\n" % GEHEIM)
check("da liegt etwas", ruf("vorhanden", um) == 0)
check("ohne Zertifikat: Warnung", ruf("ausweis", um) == 1
      and "ACHTUNG" in AUSGABE[-1])
schreib(um + "/data/tls-cert.pem", "c")
check("halbes Zertifikat zaehlt nicht", ruf("ausweis", um) == 1)
schreib(um + "/data/tls-key.pem", "k")
check("mit Zertifikat gut", ruf("ausweis", um) == 0)
ini = os.path.join(TMP, "neu.ini")
ruf("ini", um + "/netplay-server.ini", ini)
w = U.ini_werte(lies(ini))
check("ini: Schluessel, Port und eigener Ordner bleiben, Windows-Pfad weg",
      w == {"port": "7900", "key": GEHEIM, "data_dir": "daten",
            "games": "on"}, w)
check("ini nur fuer den Besitzer",
      stat.S_IMODE(os.stat(ini).st_mode) == 0o600)
check("derselbe Schluessel wird erkannt", ruf(
    "gleich", um + "/netplay-server.ini", eingabe=lies(ini)) == 0)
check("ein anderer auch", ruf("gleich", um + "/netplay-server.ini",
                              eingabe="key=x") == 1)
ini2 = os.path.join(TMP, "frisch.ini")
ruf("ini", TMP + "/gibtsnicht", ini2)
w = U.ini_werte(lies(ini2))
check("ohne alte ini: neuer Schluessel, keine Spiele, Liste nicht offen",
      re.match(r"^[0-9a-f]{24}$", w.get("key", "")) and w["games"] == "off"
      and w["public_page"] == "no" and w["port"] == "7845", w)
check("zweimal neu ist zweimal ein anderer",
      U.ini_werte(U.ini_neu())["key"] != U.ini_werte(U.ini_neu())["key"])

alt = {"token": TOKEN, "port": 8099, "sprache": "de",
       "adresse": "http://192.168.178.20:8099",
       "netplay_adresse": "http://192.168.178.20:7845",
       "netplay_ini": "C:\\Netplay", "netplay_schluessel": "veraltet",
       "netplay_adresse_extern": "beispiel.myfritz.net:7845"}
schreib(um + "/town_bot.json", json.dumps(alt))
db = sqlite3.connect(um + "/town.db")
db.execute("CREATE TABLE spieler (name TEXT)")
db.execute("INSERT INTO spieler VALUES ('A')")
db.commit()
db.close()
check("alles ganz", ruf("pruefen", um) == 0)
schreib(um + "/town.db-journal", "x")
check("Bot lief beim Kopieren noch: gemeldet", ruf("pruefen", um) == 1)
os.remove(um + "/town.db-journal")
check("noch kein Token am Ziel", ruf("token", ziel) == 1)
ruf("bot", um, ziel)
d = json.loads(lies(ziel + "/town_bot.json"))
check("Token und Einstellungen da, Heimnetz-Angaben des alten PCs weg",
      d == {"token": TOKEN, "port": 8099, "sprache": "de",
            "netplay_adresse_extern": "beispiel.myfritz.net:7845"}, d)
check("Dateien nur fuer den Besitzer", all(
    stat.S_IMODE(os.stat(os.path.join(ziel, n)).st_mode) == 0o600
    for n in ("town_bot.json", "town.db")))
check("Token da", ruf("token", ziel) == 0)
ohne = os.path.join(TMP, "ohne")
schreib(ohne + "/town_bot.json", json.dumps({"ohne_discord": True}))
check("ohne Discord zaehlt auch als eingerichtet (Bot 2.4)",
      ruf("token", ohne) == 0)
check("eine Adresse aus dem Internet bleibt",
      U.bot_uebernehmen({"adresse": "https://a.b.ts.net"})[0]["adresse"]
      == "https://a.b.ts.net")
ruf("schluessel", ziel, eingabe=lies(ini))
d = json.loads(lies(ziel + "/town_bot.json"))
check("der Bot kennt Schluessel und abweichenden Port",
      d["netplay_schluessel"] == GEHEIM
      and d["netplay_adresse"] == "http://127.0.0.1:7900")
ruf("schluessel", ziel, eingabe="key=" + GEHEIM)
check("mit dem ueblichen Port braucht er keine Adresse", "netplay_adresse"
      not in json.loads(lies(ziel + "/town_bot.json")))
check("ohne Schluessel: Fehler statt leer eintragen",
      ruf("schluessel", ziel, eingabe="port=1") == 1)
vorher = [open(os.path.join(ziel, n), "rb").read()
          for n in ("town_bot.json", "town.db")]
schreib(um + "/town_bot.json", json.dumps({"token": "anderer"}))
open(um + "/town.db", "ab").write(b"x")
ruf("bot", um, ziel)
check("ein zweiter Lauf ueberschreibt nichts",
      vorher == [open(os.path.join(ziel, n), "rb").read()
                 for n in ("town_bot.json", "town.db")])
ruf("botport", ziel)
check("Port des Bots", AUSGABE[-1].strip() == "8099")
ruf("port", eingabe=lies(ini))
check("Port des Netplay-Servers", AUSGABE[-1].strip() == "7900")
for kaputt, inhalt in (("town_bot.json", "{kaputt"),
                       ("netplay-server.ini", "port=1")):
    k = os.path.join(TMP, "k_" + kaputt)
    schreib(os.path.join(k, kaputt), inhalt)
    check("beschaedigt gemeldet: " + kaputt, ruf("pruefen", k) == 1)
k = os.path.join(TMP, "k_db")
schreib(k + "/town.db", "keine Datenbank, nur Text " * 50)
check("beschaedigt gemeldet: town.db", ruf("pruefen", k) == 1)
check("nie Schluessel oder Token in der Ausgabe",
      not any(x in t for t in AUSGABE for x in (GEHEIM, TOKEN, "veraltet",
                                                w["key"])))

print("Test 2: das Paket")
zipf = os.path.join(TMP, "np.zip")
echt = dict(P.NETPLAY)
inhalt = {n: ("Inhalt von " + n).encode() for n in echt}


def zip_bauen(weglassen=None, aendern=None):
    with zipfile.ZipFile(zipf, "w") as z:
        for n, roh in inhalt.items():
            if n != weglassen:
                z.writestr(P.WURZEL_ZIP + n, roh + (b"!" if n == aendern
                                                    else b""))


zip_bauen()
try:
    P.bauen(zipf, TMP + "/x.tar.gz")
    ok = False
except ValueError:
    ok = not os.path.exists(TMP + "/x.tar.gz")
check("fremder Netplay-Server: nichts gebaut", ok)
P.NETPLAY = {n: (v[0], hashlib.sha256(inhalt[n]).hexdigest())
             for n, v in echt.items()}
for was, kw in (("fehlt", {"weglassen": "Server/install-linux.sh"}),
                ("geaendert", {"aendern": "SOURCE.txt"})):
    zip_bauen(**kw)
    try:
        P.netplay_dateien(zipf)
        ok = False
    except ValueError:
        ok = True
    check("eine Datei " + was + ": abgelehnt", ok)
zip_bauen()
paket = P.bauen(zipf, os.path.join(TMP, P.NAME))
P.NETPLAY = echt
with tarfile.open(paket) as tar:
    ein = {m.name[len(P.ORDNER) + 1:]: m for m in tar.getmembers()}
check("genau die erwarteten Dateien", set(ein) == {
    "", "einrichten.sh", "status.sh", "sicherung.sh", "umzug.py", "umzug",
    "umzug/HIER_HINEIN.txt", "bot", "netplay", "netplay/LICENSE",
    "netplay/SOURCE.txt", "netplay/README.md", "netplay/THIRD-PARTY.txt",
    "netplay/install-linux.sh", "netplay/netplay-server-linux-amd64"}
    | {"bot/" + n for _q, n, _m in P.BOT.dateien()}, sorted(ein))
check("umzug/ nur fuer den Besitzer", ein["umzug"].mode == 0o700)
check("ausfuehrbar, was laufen muss", all(
    ein[n].mode & 0o111 for n in ein
    if n.endswith((".sh", "linux-amd64"))))

print("Test 3: die Skripte")
E = lies(SERVER + "/einrichten.sh")
S = lies(SERVER + "/sicherung.sh")
T = lies(SERVER + "/status.sh")
for n in P.SKRIPTE:
    check("Syntax und Ausfuehrrecht: " + n, subprocess.run(
        ["bash", "-n", os.path.join(SERVER, n)]).returncode == 0
        and os.access(os.path.join(SERVER, n), os.X_OK))
check("dieselbe Pruefsumme wie beim Paketbau",
      echt["Server/netplay-server-linux-amd64"][1] in E)
code = "\n".join(z for z in E.splitlines() if not z.strip().startswith("#"))
folge = ['-ne 0 ] || fehler "bitte ohne sudo', "sha256sum -c", "PLATZ_MB\" ]",
         "umzug.py\" pruefen", "umzug.py\" ausweis", "sudo -v",
         "umzug.py\" gleich", "install-linux.sh\" >", "installieren.sh\"",
         "umzug.py\" bot", "umzug.py\" token", "umzug.py\" schluessel",
         "dienst_einrichten.sh\" >", 'mv "$UMZUG"']
orte = [code.find(x) for x in folge]
check("die Reihenfolge stimmt", -1 not in orte and orte == sorted(orte),
      list(zip(folge, orte)))
check("die Ausgabe des Netplay-Installers (mit Schluessel) bleibt verdeckt",
      "s/key=[^ ]+/key=****/g" in E and 'cat "$ARBEIT/ausgabe.txt"' not in E)
check("sudo bekommt den Schluessel nie als Argument",
      not re.search(r"schluessel \"\$ZIEL\" ", E))
check("Sicherung: nur fuer den Besitzer, Datenbank sauber kopiert",
      "umask 077" in S and "a.backup(b)" in S)
check("Zustand: aendert nichts", not re.search(
    r"\b(sudo|rm|mv|systemctl (start|stop|restart))\b",
    "\n".join(z for z in T.splitlines() if not z.startswith("#"))))
roh = open(SERVER + "/Server-Einrichten.ps1", "rb").read()
PS = roh.decode("utf-8-sig")
check("PowerShell: BOM und reines ASCII (Windows PowerShell 5.1)",
      roh.startswith(b"\xef\xbb\xbf") and PS.isascii())
check("PowerShell: umzug/ frisch, Kopien werden weggeraeumt",
      "rm -rf dragend_server_linux/umzug && mkdir -m 700" in PS
      and "Remove-Item -LiteralPath $Arbeit" in PS
      and "rm -f umzug.tar" in PS)
check("PowerShell: beendet am alten PC nichts von selbst",
      "Stop-Process" not in PS)
check("keine echte Adresse im Repo", not re.search(
    r"[a-z0-9]{16}\.myfritz\.net", E + S + T + PS + lies(
        os.path.join(REPO, "docs", "server_linux_source.html"))))

print("Test 4: der Bot")
B = lies(os.path.join(REPO, "town_bot", "dragend_town_bot.py"))
i = B.index("except discord.LoginFailure")
# Bot 2.4: bis dahin beendete sich der Bot mit 2 - und mit ihm der Chat.
check("falscher Token: die Town laeuft ohne Discord weiter",
      "ohne_discord(" in B[i:i + 700] and "return" not in B[i:i + 700])

shutil.rmtree(TMP, ignore_errors=True)
print()
if fehler:
    print("ROT: %d" % len(fehler))
    for x in fehler:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
