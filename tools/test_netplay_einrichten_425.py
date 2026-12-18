#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Netplay in einem Rutsch einrichten (Build 425).

NUTZERWUNSCH: "Koennen wir ein Script mit reinnehmen, so dass man eventuell
nur das Script starten muss und die Netplay-Sachen installieren sich dann
darueber, wenn jemand es einfach haben will?" - Adresse nur in der PDF
(nicht im oeffentlichen Repo), Schluessel ueber die Tastatur am MiSTer.

GEPRUEFT WIRD:
  1. Eingaben: Adresse (Port 7845 als Vorgabe, http:// und / weg), Schluessel
     (kein ; # = und keine Leerzeichen - misternetplay liest ab ; oder # als
     Kommentar), Name (hoechstens 12 Zeichen).
  2. Der Server antwortet: /version ueber HTTP, ohne Schluessel.
  3. Das Paket: nur die fest hinterlegten Dateien, jede mit Groesse und
     SHA-256; fehlt eine oder passt eine nicht, wird nichts geschrieben;
     fremde Dateien und Pfade mit .. in der ZIP werden nie geschrieben.
  4. Aufspielen: ganz oder gar nicht je Datei, .sh ausfuehrbar, Gleiches
     wird uebersprungen, zu wenig Platz = nichts geschrieben.
  5. netplay.ini: nur server=, key=, name= - der Rest Byte fuer Byte (auch
     CRLF und Umlaute), aus netplay.ini.example, wenn es keine gibt.
  6. Der Ablauf mit Tastatur-Eingaben: frisch, schon da (nur Zugangsdaten),
     Abbruch, Server still, Laden geht nicht, ZIP auf der Karte; der
     Schluessel erscheint nie in der Ausgabe.
  7. Script, Starter, Deinstallation; keine echte MyFRITZ-Adresse im Repo;
     town_netplay liest Kommentare wie der Netplay-Server.

Ausfuehren:
    python3 tools/test_netplay_einrichten_425.py
"""
import hashlib
import http.server
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import fe.netplay_einrichten as NE                       # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="np_einrichten_")
NE._sprache[0] = "de"

# ---------------------------------------------------------------------
print("Test 1: Eingaben")
# ---------------------------------------------------------------------
check("Adresse mit Port", NE.adresse_pruefen(" Name.MyFritz.net:7845 ")
      == "name.myfritz.net:7845")
check("ohne Port: 7845", NE.adresse_pruefen("server.example") ==
      "server.example:7845")
check("http:// und / am Ende weg", NE.adresse_pruefen(
    "http://192.168.178.50:7900/") == "192.168.178.50:7900")
check("Unsinn abgelehnt", all(NE.adresse_pruefen(x) is None for x in (
    "", "   ", "a b.net", "x.net:0", "x.net:99999", "x.net:abc", ":7845",
    "-x.net", "x..net", "x.net/rooms", "ä.net")))
check("Schluessel", NE.schluessel_pruefen(" 3f9cA1b2 ") == "3f9cA1b2"
      and all(NE.schluessel_pruefen(x) is None for x in (
          "", "ab cd", "ab;cd", "ab#cd", "a=b", "x" * 129, "schlüssel")))
check("Name", NE.name_pruefen(" Dragrem ") == "Dragrem"
      and NE.name_pruefen("Anna Bert") == "Anna Bert"
      and all(NE.name_pruefen(x) is None for x in (
          "", "x" * 13, "a;b", "a#b", "a=b", "Jürgen")))

# ---------------------------------------------------------------------
print()
print("Test 2: antwortet der Server?")
# ---------------------------------------------------------------------
ANTWORT = [b"netplay-server v0.8 release\n"]
PFADE = []


class Server(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        PFADE.append(self.path)
        if self.path == "/version":
            body = ANTWORT[0]
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=srv.serve_forever, daemon=True).start()
ADR = "127.0.0.1:%d" % srv.server_address[1]
check("Netplay-Server: Version", NE.server_antwortet(ADR)
      == "netplay-server v0.8 release")
check("nur /version, ohne Schluessel", PFADE == ["/version"], PFADE)
ANTWORT[0] = b"<html>Fritzbox</html>"
check("etwas anderes antwortet: None", NE.server_antwortet(ADR) is None)
check("niemand da: None", NE.server_antwortet("127.0.0.1:9",
                                              zeitlimit=2) is None)
ANTWORT[0] = b"netplay-server v0.8 release\n"

# ---------------------------------------------------------------------
print()
print("Test 3: das Paket")
# ---------------------------------------------------------------------
check("echte Liste: 20 Dateien mit Groesse und SHA-256, URL v0.8",
      len(NE.DATEIEN) == 20 and all(
          isinstance(g, int) and re.fullmatch(r"[0-9a-f]{64}", h)
          for g, h in NE.DATEIEN.values())
      and NE.NETPLAY_ON in NE.DATEIEN and NE.BEISPIEL in NE.DATEIEN
      and "MiSTer_online" in NE.DATEIEN and "MiSTer" not in NE.DATEIEN
      and NE.INI not in NE.DATEIEN
      and NE.URL == "https://github.com/vivitheblackmage/misternetplay/"
      "releases/download/v0.8/mister-netplay-v0.8.zip")
ECHT = dict(NE.DATEIEN)

BEISPIEL = (b"; Kommentar \xe4\n\n[netplay]\nmode=off            ; x\n"
            b"server=          ; host\nkey=          ; key\n"
            b"name=          ; name\nmember=on\n")
INHALT = {
    "MiSTer_online": b"\x7fELF netplay.ini binary",
    "Scripts/netplay_on.sh": b"#!/bin/bash\necho on\n",
    "Scripts/.config/netplay/normal_main.py": b"print(1)\n",
    "_Netplay/_Cores/SNES_netplay_20261122.rbf": b"rbf" * 100,
    "netplay.ini.example": BEISPIEL,
}
NE.DATEIEN = {p: (len(d), hashlib.sha256(d).hexdigest())
              for p, d in INHALT.items()}


def paket(inhalt=None, extra=(), ordner="mister-netplay-v0.8/SD card/"):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mister-netplay-v0.8/README.txt", "x")
        for p, d in (inhalt or INHALT).items():
            z.writestr(ordner + p, d)
        for p, d in extra:
            z.writestr(p, d)
    return b.getvalue()


GUT = paket(extra=[("mister-netplay-v0.8/SD card/evil.sh", b"rm -rf /"),
                   ("mister-netplay-v0.8/SD card/../../x.sh", b"x"),
                   ("mister-netplay-v0.8/Server/netplay-server.exe", b"exe")])
d = NE.paket_lesen(GUT)
check("gutes Paket: genau die hinterlegten Dateien",
      d == INHALT, sorted(d))
try:
    NE.paket_lesen(paket({k: v for k, v in INHALT.items()
                          if k != "MiSTer_online"}))
    check("fehlende Datei: Fehler", False)
except NE.PaketFehler as e:
    check("fehlende Datei: Fehler mit Namen", "MiSTer_online" in str(e))
for name, inh in (("anderer Inhalt, gleiche Groesse", dict(
        INHALT, **{"Scripts/netplay_on.sh": b"#!/bin/bash\nrm -rf x\n"})),
                  ("andere Groesse", dict(
        INHALT, **{"MiSTer_online": b"boese"}))):
    try:
        NE.paket_lesen(paket(inh))
        check(name + ": abgelehnt", False)
    except NE.PaketFehler as e:
        check(name + ": abgelehnt (Pruefsumme)", "Pruefsumme" in str(e))
try:
    NE.paket_lesen(b"kein zip")
    check("kaputte ZIP: Fehler", False)
except NE.PaketFehler as e:
    check("kaputte ZIP: Fehler", "kaputt" in str(e))
check("auch ohne Oberordner (anders gepackt)", NE.paket_lesen(
    paket(ordner="SD card/")) == INHALT)

# ---------------------------------------------------------------------
print()
print("Test 4: aufspielen")
# ---------------------------------------------------------------------
W = os.path.join(TMP, "fat")
os.makedirs(os.path.join(W, "Scripts"))
open(os.path.join(W, "Scripts", "eigenes.sh"), "w").write("meins")
neu, gleich = NE.installieren(W, d, sagen=lambda *a: None)
check("alle neu geschrieben", (neu, gleich) == (5, 0)
      and all(open(os.path.join(W, p), "rb").read() == x
              for p, x in INHALT.items()))
check(".sh und MiSTer_online ausfuehrbar",
      os.access(os.path.join(W, "Scripts", "netplay_on.sh"), os.X_OK)
      and os.access(os.path.join(W, "MiSTer_online"), os.X_OK))
check("eigene Dateien unberuehrt, keine fremden, keine Reste",
      open(os.path.join(W, "Scripts", "eigenes.sh")).read() == "meins"
      and not os.path.exists(os.path.join(W, "evil.sh"))
      and not os.path.exists(os.path.join(TMP, "x.sh"))
      and not any(".tmp" in n for _w, _d, fs in os.walk(W) for n in fs)
      and not os.path.exists(os.path.join(W, NE.INI)))
check("ist_installiert", NE.ist_installiert(W)
      and not NE.ist_installiert(os.path.join(TMP, "leer")))
open(os.path.join(W, "MiSTer_online"), "wb").write(
    b"\x7fELF netplay.ini binarY")
check("zweiter Lauf: nur die geaenderte Datei",
      NE.installieren(W, d, sagen=lambda *a: None) == (1, 4)
      and open(os.path.join(W, "MiSTer_online"), "rb").read()
      == INHALT["MiSTer_online"])
W2 = os.path.join(TMP, "voll")
os.makedirs(W2)
_du = NE.shutil.disk_usage
NE.shutil.disk_usage = lambda p: type("D", (), {"free": 1024 * 1024})()
try:
    NE.installieren(W2, d, sagen=lambda *a: None)
    check("Karte voll: Fehler", False)
except OSError as e:
    check("Karte voll: Fehler, nichts geschrieben",
          "Platz" in str(e) and os.listdir(W2) == [], os.listdir(W2))
finally:
    NE.shutil.disk_usage = _du

# ---------------------------------------------------------------------
print()
print("Test 5: netplay.ini")
# ---------------------------------------------------------------------
WERTE = {"server": "x.example:7845", "key": "GEHEIM123", "name": "Anna"}
W3 = os.path.join(TMP, "ini")
os.makedirs(W3)
NE.ini_setzen(W3, WERTE, BEISPIEL)
roh = open(os.path.join(W3, NE.INI), "rb").read()
erwartet = BEISPIEL.replace(b"server=          ; host",
                            b"server=x.example:7845").replace(
    b"key=          ; key", b"key=GEHEIM123").replace(
    b"name=          ; name", b"name=Anna")
check("aus dem Beispiel: nur die drei Zeilen, Rest Byte fuer Byte",
      roh == erwartet, roh)
alt = (b"[netplay]\r\nserver=alt:1 ; x\r\ndelay=6\r\nbsx_keep=off\r\n"
       b"name=\xc4lter\r\n[anders]\r\nkey=nicht hier\r\n")
open(os.path.join(W3, NE.INI), "wb").write(alt)
NE.ini_setzen(W3, WERTE, BEISPIEL)
roh = open(os.path.join(W3, NE.INI), "rb").read()
check("vorhandene Datei: CRLF bleibt, key= im [netplay] ergaenzt, "
      "fremder Abschnitt unberuehrt",
      roh == (b"[netplay]\r\nserver=x.example:7845\r\ndelay=6\r\n"
              b"bsx_keep=off\r\nname=Anna\r\nkey=GEHEIM123\r\n[anders]\r\n"
              b"key=nicht hier\r\n"), roh)
check("Text ohne Abschnitt: Zeilen angehaengt", NE.ini_text_setzen(
    "delay=4", {"server": "a:1"}) == "delay=4\nserver=a:1\n")
check("leere Datei: [netplay] angelegt", NE.ini_text_setzen(
    "", {"key": "k"}) == "[netplay]\nkey=k\n")
check("Name-Vorschlag aus der Ini (nie key=)",
      NE.ini_wert(os.path.join(W3, NE.INI), "name") == "Anna")
try:
    NE.ini_wert(os.path.join(W3, NE.INI), "key")
    check("ini_wert(key) verweigert", False)
except AssertionError:
    check("ini_wert(key) verweigert", True)

# ---------------------------------------------------------------------
print()
print("Test 6: der Ablauf am MiSTer")
# ---------------------------------------------------------------------
GEHEIM = "s3cr3tKEY42"


def lauf(wurzel, tasten, holen=None, server=lambda a: "netplay-server v0.8"):
    aus, gefragt, an = [], [], []
    tasten = list(tasten)

    def eingabe(frage):
        gefragt.append(frage)
        if not tasten:
            raise EOFError
        return tasten.pop(0)
    rc = NE.main(eingabe=eingabe, sagen=aus.append, wurzel=wurzel,
                 holen=holen, netplay_on=lambda s: an.append(s) or 0,
                 server_frage=server)
    return rc, "\n".join(map(str, aus)), gefragt, an


GELADEN = []


def holen_ok(url, timeout=60, sagen=print):
    GELADEN.append(url)
    return GUT


NE.sprache_laden = lambda pfad=None: "de"
W4 = os.path.join(TMP, "frisch")
os.makedirs(W4)
rc, aus, gefragt, an = lauf(W4, ["e.example", GEHEIM, "Dragrem", "n"],
                            holen_ok)
ini = open(os.path.join(W4, NE.INI), "rb").read()
check("frisch: geladen, aufgespielt, Ini, netplay_on nicht gewollt",
      rc == 0 and GELADEN == [NE.URL] and NE.ist_installiert(W4)
      and b"server=e.example:7845\n" in ini
      and ("key=%s\n" % GEHEIM).encode() in ini and b"name=Dragrem\n" in ini
      and an == [] and "Scripts -> netplay_on" in aus, aus[-300:])
check("der Schluessel steht nie in der Ausgabe", GEHEIM not in aus
      and not any(GEHEIM in f for f in gefragt))
GELADEN[:] = []
rc, aus, gefragt, an = lauf(W4, ["", "e.example:7845", "neuKEY", "", ""],
                            holen_ok)
ini = open(os.path.join(W4, NE.INI), "rb").read()
check("schon da, Wahl 1: nichts geladen, Name als Vorschlag, netplay_on",
      rc == 0 and GELADEN == [] and b"key=neuKEY\n" in ini
      and b"name=Dragrem\n" in ini and "[Dragrem]" in "".join(gefragt)
      and an == [os.path.join(W4, NE.NETPLAY_ON)], (aus[-300:], an))
rc, aus, _g, _a = lauf(W4, ["2", "e.example", "k2", "Bert", "n"], holen_ok)
check("schon da, Wahl 2: neu aufgespielt", rc == 0 and GELADEN == [NE.URL])
GELADEN[:] = []
vorher = open(os.path.join(W4, NE.INI), "rb").read()
rc, aus, _g, _a = lauf(W4, ["1", "e.example", "n", "k3", "Bert", "n"],
                       server=lambda a: None)
check("Server still, keine Antwort: abgebrochen, nichts geaendert",
      rc == 1 and "antwortet nicht" in aus and "Abgebrochen" in aus
      and open(os.path.join(W4, NE.INI), "rb").read() == vorher)
rc, aus, _g, _a = lauf(W4, ["1", "e.example", "j", "k3", "Bert", "n"],
                       server=lambda a: None)
check("Server still, trotzdem: weiter", rc == 0
      and b"key=k3\n" in open(os.path.join(W4, NE.INI), "rb").read())
rc, aus, _g, _a = lauf(W4, ["1", "a b", "", ""])
check("falsche Adresse: noch einmal gefragt, leer bricht ab",
      rc == 1 and "keine Adresse" in aus and "Abgebrochen" in aus)
W5 = os.path.join(TMP, "offline")
os.makedirs(W5)


def holen_weg(url, timeout=60, sagen=print):
    raise OSError("kein Netz")


rc, aus, _g, _a = lauf(W5, ["e.example", "k", "Anna"], holen_weg)
check("Laden geht nicht: Hinweis auf die ZIP, nichts geschrieben",
      rc == 1 and NE.ZIP_NAME in aus and os.listdir(W5) == [], aus)
open(os.path.join(W5, NE.ZIP_NAME), "wb").write(GUT)
rc, aus, _g, _a = lauf(W5, ["e.example", "k", "Anna", "n"], holen_weg)
check("ZIP auf der Karte: ohne Laden aufgespielt",
      rc == 0 and NE.ist_installiert(W5) and "von der Karte" in aus)
W6 = os.path.join(TMP, "boese")
os.makedirs(W6)
rc, aus, _g, _a = lauf(W6, ["e.example", "k", "Anna"],
                       lambda u, timeout=60, sagen=print: paket(dict(
                           INHALT, **{"MiSTer_online": b"x" * 23})))
check("geladenes Paket passt nicht: nichts geschrieben",
      rc == 1 and "Pruefsumme" in aus and os.listdir(W6) == [], aus)
check("keine Karte: Fehler", lauf(os.path.join(TMP, "gibtsnicht"), [])[0]
      == 1)

# ---------------------------------------------------------------------
print()
print("Test 7: Script, Starter, Repo")
# ---------------------------------------------------------------------
SH = os.path.join(REPO, "Scripts", "Frontend_Netplay_Einrichten.sh")
q = open(SH, encoding="utf-8").read()
check("Script: Syntax, ruft den Starter",
      subprocess.run(["bash", "-n", SH]).returncode == 0
      and "/media/fat/frontend/mister_netplay_einrichten.py" in q
      and "\r" not in q and os.access(SH, os.X_OK))
st = open(os.path.join(REPO, "frontend", "mister_netplay_einrichten.py"),
          encoding="utf-8").read()
check("Starter: fe.netplay_einrichten.main", "NE.main()" in st)
un = open(os.path.join(REPO, "Scripts", "Frontend_Uninstall.sh"),
          encoding="utf-8").read()
check("Deinstallation entfernt das Script",
      "Frontend_Netplay_Einrichten.sh" in un)
qn = open(NE.__file__, encoding="utf-8").read()
check("Modul: gibt den Schluessel nie aus, laedt nie Server-Spiele",
      "/roms" not in qn and "/rom?" not in qn
      and not re.search(r"sagen\([^)]*schluessel\)", qn))
fund = []
for wurzel, dirs, files in os.walk(REPO):
    dirs[:] = [x for x in dirs if x not in (".git", "__pycache__")]
    for n in files:
        if not n.endswith((".py", ".md", ".html", ".sh", ".json", ".txt",
                           ".yml", ".ini")):
            continue
        try:
            text = open(os.path.join(wurzel, n), encoding="utf-8",
                        errors="replace").read()
        except OSError:
            continue
        for m in re.findall(r"\b([a-z0-9]{10,})\.myfritz\.net", text):
            fund.append((n, m[:3] + "..."))
check("keine echte MyFRITZ-Adresse im Repo", fund == [], fund)
import town_netplay as TN                                # noqa: E402
p = os.path.join(TMP, "server.ini")
open(p, "w").write("port=7845\nkey=abc;def\n")
check("town_netplay liest key= wie der Netplay-Server (bis ;)",
      TN.ini_lesen(p) == (7845, "abc"))

NE.DATEIEN = ECHT
srv.shutdown()
shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
