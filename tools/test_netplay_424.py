#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Netplay mit misternetplay (Build 424, Town-Bot 2.0).

NUTZERWUNSCH: misternetplay "mit einbauen in Dragend Town ... dass es ueber
unseren eigenen Server / Bot laeuft" - "ich werde wohl die Windows-Variante
nehmen und erstmal testen, spaeter eventuell Linux - bitte bauen und
fehlerfrei!"

GEPRUEFT WIRD:
  1. town_netplay: netplay-server.ini (Kommentare, BOM, unlesbar), wo sie
     gesucht wird, einstellungen() mit allen Gruenden, Adressen.
  2. Ein echter kleiner HTTP-Server wie der Netplay-Server: /rooms mit
     Schluessel (Tabulator-Zeilen), 403 bei falschem Schluessel, /version.
  3. Beobachter: die erste Liste meldet nichts, neue Raeume "wartet",
     Beitritt "spielt", hoechstens drei Meldungen je Gastgeber in 10 Min.
  4. Anbindung: nach 403 zehn Minuten Pause, Netzfehler nur einmal im
     Protokoll, der Schluessel nie im Protokoll.
  5. Der Bot: _netplay_takt stellt Meldungen in den Ausgang und schreibt
     den Verlauf; die Tafel bekommt den Abschnitt; /netplay; Version 2.0;
     EXE-Bau, Linux-Installer und -Paket kennen town_netplay.py.
  6. Dragend (fe/netplay_raeume): Zustaende, Raum-Dateien aus _Netplay/_Join
     ("+ Notices" und fremde MGL fallen weg), der eingehaengte Ordner geht
     vor, das Netplay-Hauptprogramm wird am Text "netplay.ini" erkannt,
     aus netplay.ini wird nur server= gelesen.
  7. Der Bildschirm: Liste, A tritt bei (run_core mit der Raum-Datei),
     verschwundener Raum, leere Liste, Hinweise je Zustand.
  8. Menue, Handler, Erklaerung, Vorfuehrung, Texte, Doku.

Ausfuehren:
    python3 tools/test_netplay_424.py
"""
import asyncio
import http.server
import os
import queue
import shutil
import sys
import tempfile
import threading
import types
import urllib.parse

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import _harness as H                                     # noqa: E402
import fe.netplay_raeume as NP                           # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import town_netplay as TN                                # noqa: E402
import town_kern as K                                    # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="netplay424_")


def schreiben(pfad, inhalt, modus="w"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, modus, **({} if "b" in modus
                               else {"encoding": "utf-8"})) as f:
        f.write(inhalt)
    return pfad


# ---------------------------------------------------------------------
print("Test 1: netplay-server.ini und Einstellungen")
# ---------------------------------------------------------------------
ini = schreiben(os.path.join(TMP, "bot", "Server", TN.INI_NAME),
                "\ufeffport=7900   ; anderer Port\n; Kommentar\n[server]\n"
                "key=Geheim1 ; das ist der Schluessel\ngames=off\n",
                "w")
check("Kommentare und BOM: Port und Schluessel",
      TN.ini_lesen(ini) == (7900, "Geheim1"), TN.ini_lesen(ini))
# Build 425: wie der Netplay-Server (main.go) - ab ; oder # ist Kommentar,
# auch ohne Leerzeichen davor
check("Kommentar ohne Leerzeichen: wie der Server", TN.ini_lesen(schreiben(
    os.path.join(TMP, "k.ini"), "key=ab;cd\nport=7000#x\n")) == (7000, "ab"))
check("ohne port=: 7845", TN.ini_lesen(schreiben(
    os.path.join(TMP, "x.ini"), "key=abc\n")) == (7845, "abc"))
check("unlesbar: None", TN.ini_lesen(os.path.join(TMP, "bot")) is None
      and TN.ini_lesen(os.path.join(TMP, "fehlt.ini")) is None)
check("gefunden im Unterordner Server", TN.ini_finden(
    os.path.join(TMP, "bot")) == ini)
check("eigener Pfad (auch als Ordner) geht vor", TN.ini_finden(
    "/nirgends", os.path.join(TMP, "bot", "Server")) == ini
    and TN.ini_finden(os.path.join(TMP, "bot"), "/gibt/es/nicht") is None)
bot = os.path.join(TMP, "bot")
check("aus der Ini: localhost mit ihrem Port",
      TN.einstellungen({}, bot) == ("http://127.0.0.1:7900", "Geheim1",
                                    ini))
check("netplay_melden false: aus",
      TN.einstellungen({"netplay_melden": False}, bot)[2] == "aus")
check("ungueltige Adresse",
      TN.einstellungen({"netplay_adresse": "ftp://x/y"}, bot)
      == (None, None, "adresse_ungueltig"))
check("Adresse und Schluessel aus town_bot.json",
      TN.einstellungen({"netplay_adresse": "192.168.178.5",
                        "netplay_schluessel": "k"}, "/nirgends")
      == ("http://192.168.178.5:7845", "k", "town_bot.json"))
leer = os.path.join(TMP, "leer")
os.makedirs(leer)
_linux = TN.LINUX_ORDNER
TN.LINUX_ORDNER = os.path.join(TMP, "opt_fehlt")
check("keine Ini", TN.einstellungen({}, leer)[2] == "keine_ini")
gesperrt = os.path.join(TMP, "gesperrt")
os.makedirs(os.path.join(gesperrt, TN.INI_NAME))   # ein Ordner: unlesbar
_isfile = TN.os.path.isfile
TN.os.path.isfile = lambda p: p.endswith(TN.INI_NAME) or _isfile(p)
try:
    check("Ini gesperrt (Linux, Dienst netplay)",
          TN.einstellungen({}, gesperrt)[2] == "ini_gesperrt")
    check("gesperrt, aber Schluessel in town_bot.json: localhost",
          TN.einstellungen({"netplay_schluessel": "k"}, gesperrt)
          == ("http://127.0.0.1:7845", "k", "town_bot.json"))
finally:
    TN.os.path.isfile = _isfile
schreiben(os.path.join(TMP, "ohne", TN.INI_NAME), "port=7845\nkey=\n")
check("Ini ohne key=",
      TN.einstellungen({}, os.path.join(TMP, "ohne"))[2]
      == "kein_schluessel")
TN.LINUX_ORDNER = _linux
check("Adressen saeubern", TN.adresse_saeubern("1.2.3.4:99/") ==
      "http://1.2.3.4:99" and TN.adresse_saeubern("https://a.b") ==
      "https://a.b:7845" and TN.adresse_saeubern("http://a/rooms") == ""
      and TN.adresse_saeubern("") == "")

# ---------------------------------------------------------------------
print()
print("Test 2: ein Netplay-Server zum Anfassen")
# ---------------------------------------------------------------------
SCHLUESSEL = "s3cr3t-key"
RAEUME = []
ANFRAGEN = []


class Netplay(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = urllib.parse.parse_qs(u.query)
        ANFRAGEN.append(u.path)
        if u.path == "/version":
            body = b"netplay-server v0.8 release\n"
        elif u.path == "/rooms":
            if q.get("key") != [SCHLUESSEL]:
                self.send_response(403)
                self.end_headers()
                return
            body = "".join("\t".join(r) + "\n" for r in RAEUME).encode()
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Netplay)
threading.Thread(target=srv.serve_forever, daemon=True).start()
ADR = "http://127.0.0.1:%d" % srv.server_address[1]

RAEUME[:] = [
    ["a1b2c3d4", "waiting", "SNES", "0" * 32, "Anna",
     "Super Mario World.sfc", ""],
    ["0badf00d", "playing", "NES", "1" * 32, "Bert", "Tetris.nes", "Carl"],
    ["kaputt", "waiting", "NES", "", "x", "y", ""],
    ["deadbeef", "wartet?", "NES", "", "x", "y", ""],
    ["zu", "kurz"],
]
liste = TN.raeume(ADR, SCHLUESSEL)
check("/rooms: zwei gueltige Raeume, kaputte Zeilen fallen weg",
      [(r["id"], r["zustand"], r["system"], r["host"]) for r in liste]
      == [("a1b2c3d4", "waiting", "SNES", "Anna"),
          ("0badf00d", "playing", "NES", "Bert")], liste)
try:
    TN.raeume(ADR, "falsch")
    check("falscher Schluessel: Abweisung", False)
except TN.Abweisung as e:
    check("falscher Schluessel: Abweisung 403", e.status == 403)
check("/version", TN.version(ADR) == "netplay-server v0.8 release")
check("nie die Spiele des Servers", not any(
    p.startswith(("/rom", "/roms")) for p in ANFRAGEN), ANFRAGEN)
check("Steuerzeichen und Laengen", TN.zeilen_lesen(
    "abcd\twaiting\tGB2P\t\tA\x07nna\t" + "G" * 300 + "\t\n")[0]
    == dict(id="abcd", zustand="waiting", core="GB2P",
            system="Game Boy 2P", host="Anna", spiel="G" * 80, mit=""))
check("Spiel ohne Endung", TN.spiel_ohne_endung("Tetris.nes") == "Tetris"
      and TN.spiel_ohne_endung("Dr. Mario") == "Dr. Mario")

# ---------------------------------------------------------------------
print()
print("Test 3: Beobachter")
# ---------------------------------------------------------------------
UHR = [1000.0]


def raum(rid, zustand="waiting", host="Anna", spiel="Zelda.nes", mit=""):
    return dict(id=rid, zustand=zustand, core="NES", system="NES",
                host=host, spiel=spiel, mit=mit)


b = TN.Beobachter(lambda: UHR[0])
check("erste Liste: nichts (die Raeume waren schon da)",
      b.ereignisse([raum("aaaa")]) == [])
e = b.ereignisse([raum("aaaa"), raum("bbbb", host="Bert")])
check("neuer Raum: wartet", [(a, r["id"]) for a, r in e] == [
    ("wartet", "bbbb")])
e = b.ereignisse([raum("aaaa", "playing", mit="Carl"),
                  raum("bbbb", host="Bert")])
check("Beitritt: spielt", [(a, r["id"]) for a, r in e] == [
    ("spielt", "aaaa")])
check("nichts Neues: nichts", b.ereignisse(
    [raum("aaaa", "playing"), raum("bbbb", host="Bert")]) == [])
for i in range(5):
    b.ereignisse([])
    e = b.ereignisse([raum("c%03d" % i, host="Dora")])
    if i == 2:
        check("dritte Meldung von Dora geht noch", len(e) == 1)
    if i == 3:
        check("vierte in 10 Minuten nicht", e == [])
UHR[0] += TN.MELDUNG_FENSTER + 1
b.ereignisse([])
check("nach 10 Minuten wieder", len(b.ereignisse([raum("d000",
                                                      host="Dora")])) == 1)

# ---------------------------------------------------------------------
print()
print("Test 4: Anbindung")
# ---------------------------------------------------------------------
PROT = []
RAEUME[:] = [["a1b2c3d4", "waiting", "SNES", "", "Anna", "SMW.sfc", ""]]
an = TN.Anbindung(ADR, SCHLUESSEL, uhr=lambda: UHR[0],
                  protokoll=PROT.append)
check("erste Abfrage: Liste, keine Meldung, Version",
      an.abfragen() == [] and len(an.liste) == 1
      and an.version == "netplay-server v0.8 release")
RAEUME.append(["0badf00d", "waiting", "NES", "", "Bert", "Tetris.nes", ""])
e = an.abfragen()
check("neuer Raum gemeldet", [(a, r["host"]) for a, r in e] == [
    ("wartet", "Bert")])
falsch = TN.Anbindung(ADR, "falsch", uhr=lambda: UHR[0],
                      protokoll=PROT.append)
ANFRAGEN[:] = []
falsch.abfragen()
n = len(ANFRAGEN)
falsch.abfragen()
check("403: Liste weg, zehn Minuten keine Anfrage",
      falsch.liste is None and len(ANFRAGEN) == n
      and "lehnt ab (403)" in PROT[-1], (n, len(ANFRAGEN)))
UHR[0] += TN.PAUSE_NACH_ABWEISUNG + 1
falsch.abfragen()
check("danach wieder", len(ANFRAGEN) > n)
weg = TN.Anbindung("http://127.0.0.1:9", SCHLUESSEL, uhr=lambda: UHR[0],
                   protokoll=PROT.append)
PROT[:] = []
weg.abfragen()
weg.abfragen()
check("nicht erreichbar: einmal im Protokoll, Liste None",
      len(PROT) == 1 and "nicht erreichbar" in PROT[0]
      and weg.liste is None, PROT)
weg.adresse = ADR
weg.abfragen()
check("wieder erreichbar: gesagt", PROT[-1] == "Netplay-Server wieder "
      "erreichbar." and weg.liste is not None)
check("der Schluessel steht nie im Protokoll",
      not any(SCHLUESSEL in p or "falsch" in p for p in PROT))

# ---------------------------------------------------------------------
print()
print("Test 5: der Bot")
# ---------------------------------------------------------------------
check("Bot-Version ab 2.0", tuple(map(int, K.VERSION.split("."))) >= (2, 0))
daten = K.Daten(os.path.join(TMP, "town.db"))
zeilen = TN.liste_zeilen(an.liste, "de")
tafel = K.tafel_text(daten, 2000.0, "de", netplay=[TN.t("de", "titel")]
                     + zeilen)
check("Tafel: Abschnitt Netplay mit beiden Raeumen",
      "**Netplay**" in tafel and "Anna" in tafel and "Bert" in tafel
      and "SMW" in tafel, tafel[-300:])
check("Tafel ohne Netplay: kein Abschnitt",
      "Netplay" not in K.tafel_text(daten, 2000.0, "de"))
check("Liste: aus / leer", TN.liste_zeilen(None)[0] == TN.t("de", "aus")
      and TN.liste_zeilen([], "en")[0] == TN.t("en", "leer"))
check("Meldung entschaerft (kein @everyone)", "@everyone" not in TN.meldung(
    "wartet", raum("x", host="@everyone"), "de", K.entschaerfen))
try:
    import discord                                       # noqa: F401
    import dragend_town_bot as B
except ImportError:
    B = None
    print("  --   discord.py fehlt: Bot-Teil uebersprungen")
if B is not None:
    class Schleife(object):
        async def run_in_executor(self, _ex, fn):
            return fn()

    class Ereignisse(object):
        liste = []

        def __init__(self, e):
            self.e = e

        def abfragen(self):
            return self.e

    attrappe = types.SimpleNamespace(
        netplay=Ereignisse([("wartet", raum("e1", host="Eva",
                                            spiel="Contra.nes")),
                            ("spielt", raum("e2", "playing", host="Fritz",
                                            mit="Gina"))]),
        loop=Schleife(), sprache="de", daten=daten,
        api=types.SimpleNamespace(ausgang=queue.Queue(maxsize=10)))
    _fz = B.fenster_zeile
    B.fenster_zeile = lambda text: None
    try:
        asyncio.run(B.TownBot._netplay_takt(attrappe))
    finally:
        B.fenster_zeile = _fz
    raus = []
    while not attrappe.api.ausgang.empty():
        raus.append(attrappe.api.ausgang.get_nowait())
    check("zwei Meldungen in den Kanal",
          len(raus) == 2 and "Eva" in raus[0] and "Contra (NES)" in raus[0]
          and "Fritz" in raus[1] and "Gina" in raus[1], raus)
    v = daten.verlauf()
    check("Verlauf: nur der wartende Raum, art netplay",
          [(x["art"], x["name"], x["text"]) for x in v]
          == [("netplay", "Eva", "Contra (NES)")], v)
    attrappe.netplay = None
    asyncio.run(B.TownBot._netplay_takt(attrappe))
    check("ohne Netplay-Server: nichts",
          attrappe.api.ausgang.empty()
          and B.TownBot._netplay_tafel(attrappe) is None)
    nicht = B.netplay_einrichten({"netplay_melden": False}, leer)
    check("netplay_einrichten: aus -> None", nicht is None)
qb = open(os.path.join(REPO, "town_bot", "dragend_town_bot.py"),
          encoding="utf-8").read()
check("/netplay und Takt verdrahtet",
      'name="netplay"' in qb and "await self._netplay_takt()" in qb
      and "netplay=self._netplay_tafel()" in qb)
qn = open(TN.__file__, encoding="utf-8").read()
check("nie /roms oder /rom des Servers", '"/roms' not in qn
      and '"/rom"' not in qn and "/rom?" not in qn)
wf = open(os.path.join(REPO, ".github", "workflows", "town_bot.yml"),
          encoding="utf-8").read()
check("EXE-Bau: town_netplay als hidden-import",
      "--hidden-import town_netplay" in wf)
inst = open(os.path.join(REPO, "town_bot", "linux", "installieren.sh"),
            encoding="utf-8").read()
check("Linux-Installer kopiert und prueft town_netplay",
      # Bot 2.4: die Dateien stehen einmal in DATEIEN
      "town_netplay.py" in inst.split('DATEIEN="')[1].split('"')[0]
      and inst.count("for f in $DATEIEN") == 2
      and "import discord, town_kern, town_netplay" in inst)
import town_bot_linux_paket as P                         # noqa: E402
check("Linux-Paket enthaelt town_netplay.py", "town_netplay.py" in
      P.PROGRAMM)

# ---------------------------------------------------------------------
print()
print("Test 6: Dragend liest die Raeume des MiSTer")
# ---------------------------------------------------------------------
KARTE = os.path.join(TMP, "fat")
USB = os.path.join(TMP, "usb0")
MISTER = os.path.join(TMP, "MiSTer")
MOUNTS = os.path.join(TMP, "mounts")
schreiben(MISTER, b"\x7fELF" + b"x" * (1 << 20) + b"netplay.i", "wb")
schreiben(MOUNTS, "tmpfs /tmp tmpfs rw 0 0\n")
WL = [KARTE, USB]
check("keine Netplay-Cores: kein_netplay",
      NP.zustand(WL, MISTER, MOUNTS) == (NP.KEIN_NETPLAY, None)
      and not NP.kerne_da(WL))
schreiben(os.path.join(KARTE, "_Netplay", "_Cores",
                       "SNES_netplay_20260101.rbf"), "x")
check("Cores da, normales Hauptprogramm: aus",
      NP.zustand(WL, MISTER, MOUNTS)[0] == NP.AUS)
# "netplay.ini" genau ueber die 1-MB-Grenze verteilt
schreiben(MISTER, b"\x7fELF" + b"x" * ((1 << 20) - 8) + b"netplay.ini"
          + b"y" * 100, "wb")
check("Netplay-Hauptprogramm erkannt (auch ueber die Lesegrenze)",
      NP.netplay_an(MISTER))
check("kein server=: kein_server",
      NP.zustand(WL, MISTER, MOUNTS)[0] == NP.KEIN_SERVER)
schreiben(os.path.join(KARTE, "netplay.ini"),
          "name=Dragrem\nserver=   ; noch leer\nkey=GEHEIM\n")
check("server= leer: kein_server",
      NP.zustand(WL, MISTER, MOUNTS)[0] == NP.KEIN_SERVER)
schreiben(os.path.join(KARTE, "netplay.ini"),
          "name=Dragrem\nserver=1.2.3.4:7845\nkey=GEHEIM\n")
check("server da, kein _Join: nicht_bereit",
      NP.zustand(WL, MISTER, MOUNTS)[0] == NP.NICHT_BEREIT)
JOIN = os.path.join(KARTE, "_Netplay", "_Join")
JOIN_USB = os.path.join(USB, "_Netplay", "_Join")
os.makedirs(JOIN)
os.makedirs(JOIN_USB)
check("ohne Einhaengen: der erste vorhandene",
      NP.zustand(WL, MISTER, MOUNTS) == (NP.BEREIT, JOIN))
schreiben(MOUNTS, "tmpfs %s tmpfs rw 0 0\n" % JOIN_USB.replace(" ",
                                                               "\\040"))
check("der eingehaengte (RAM) geht vor",
      NP.zustand(WL, MISTER, MOUNTS) == (NP.BEREIT, JOIN_USB))
MGL = ('<mistergamedescription>\n<rbf>_Netplay/_Cores/%s_netplay</rbf>\n'
       '<netplay kind="room" id="%s"/>\n</mistergamedescription>\n')
p1 = schreiben(os.path.join(JOIN, "Anna - Super Mario World (SNES).mgl"),
               MGL % ("SNES", "A1B2C3D4"))
p2 = schreiben(os.path.join(JOIN, "Bert - Tetris - Ultra (NES) (2).mgl"),
               MGL % ("NES", "0badf00d"))
schreiben(os.path.join(JOIN, "+ Notices on.mgl"), MGL % ("NES", "11111111"))
schreiben(os.path.join(JOIN, "Fremd (NES).mgl"),
          "<mistergamedescription><rbf>x</rbf></mistergamedescription>")
schreiben(os.path.join(JOIN, "liesmich.txt"), "x")
os.utime(p1, (100, 100))
os.utime(p2, (200, 200))
r = NP.raeume(JOIN)
check("zwei Raeume, neuester zuerst, '+ Notices' und fremde MGL nicht",
      [(x["host"], x["spiel"], x["system"], x["syskey"], x["id"])
       for x in r] == [("Bert", "Tetris - Ultra", "NES", "NES", "0badf00d"),
                       ("Anna", "Super Mario World", "SNES", "SNES",
                        "a1b2c3d4")], r)
check("Klammern im Spielnamen", NP._NAME.match(
    "Cy - Zelda (Rev 1) (NES)").group("spiel", "system", "nr")
    == ("Zelda (Rev 1)", "NES", None) and NP._NAME.match(
    "Cy - Zelda (2) (NES) (3)").group("spiel", "system", "nr")
    == ("Zelda (2)", "NES", "3"))
check("Game Boy 2P -> GAMEBOY", NP.SYSKEY["Game Boy 2P"] == "GAMEBOY")
check("leerer oder fehlender Ordner: []", NP.raeume(None) == []
      and NP.raeume(os.path.join(TMP, "gibtsnicht")) == [])
qp = open(NP.__file__, encoding="utf-8").read()
check("aus netplay.ini nur server= (nie key=), nichts geschrieben",
      '"key' not in qp and "'key" not in qp and '[:4]' not in qp
      and 'NETPLAY_INI), "w' not in qp and "atomar" not in qp)

# ---------------------------------------------------------------------
print()
print("Test 7: der Bildschirm")
# ---------------------------------------------------------------------
f = H.make_frontend(page=0)
echt = f.inp
gezeichnet = []
_text = f.fb.text
f.fb.text = lambda x, y, txt, *a, **k: (gezeichnet.append(str(txt)),
                                        _text(x, y, txt, *a, **k))
gestartet = []
f.run_core = lambda pfad, label=None, syskey=None, **k: gestartet.append(
    (pfad, label, syskey))
ZUSTAND = [(NP.BEREIT, JOIN)]
_zustand = NP.zustand
NP.zustand = lambda *a, **k: ZUSTAND[0]


class Skript(object):
    def __init__(self, tasten):
        self.tasten = list(tasten)

    def __getattr__(self, n):
        return getattr(echt, n)

    def read_action(self, timeout=None):
        if self.tasten:
            return self.tasten.pop(0)
        return None


def bildschirm(tasten):
    del gezeichnet[:]
    f.inp = Skript(tasten)
    try:
        return f.netplay_raeume_bildschirm()
    finally:
        f.inp = echt


try:
    erg = bildschirm(["down", "ok"])
    check("A auf dem zweiten Raum: run_core mit dessen Datei",
          erg is True and gestartet == [(p1, "Super Mario World", "SNES")],
          gestartet)
    check("Titel und Zeilen gezeichnet",
          fm.t("np_titel") in gezeichnet and any(
              "Bert" in g and "Tetris - Ultra" in g for g in gezeichnet),
          gezeichnet[:6])
    del gestartet[:]
    _exists = os.path.exists
    os.path.exists = lambda p: False if p == p2 else _exists(p)
    try:
        erg = bildschirm(["ok", "back"])
    finally:
        os.path.exists = _exists
    check("Raum inzwischen weg: Hinweis, kein Start",
          erg is False and gestartet == []
          and fm.t("np_raum_weg") in " ".join(gezeichnet))
    ZUSTAND[0] = (NP.BEREIT, os.path.join(TMP, "leer"))
    erg = bildschirm(["ok", "down", "back"])
    check("leere Liste: Hinweis, A tut nichts",
          erg is False and gestartet == []
          and any(fm.t("np_leer")[:20] in g for g in gezeichnet))
    for z in (NP.KEIN_NETPLAY, NP.AUS, NP.KEIN_SERVER, NP.NICHT_BEREIT):
        ZUSTAND[0] = (z, None)
        bildschirm(["back"])
        check("Hinweis fuer %s" % z, any(
            fm.t("np_zustand_" + z)[:18] in g for g in gezeichnet))
    ZUSTAND[0] = (NP.BEREIT, JOIN)
    erg = bildschirm([])
    check("klemmende Eingabe: endet von selbst", erg is False)
finally:
    NP.zustand = _zustand

# ---------------------------------------------------------------------
print()
print("Test 8: Menue, Handler, Erklaerung, Vorfuehrung, Texte, Doku")
# ---------------------------------------------------------------------
_kd, _z, _r = NP.kerne_da, NP.zustand, NP.raeume


def town_kinds():
    g = MENU.system_items()["folders"][fm.t("sys_group_town")]["items"]
    return [(e[0], e[1]) for e in g]


try:
    NP.kerne_da = lambda *a, **k: False
    check("ohne Netplay-Cores: kein Menuepunkt",
          "netplay_raeume" not in [k for _l, k in town_kinds()])
    NP.kerne_da = lambda *a, **k: True
    NP.zustand = lambda *a, **k: (NP.BEREIT, JOIN)
    NP.raeume = lambda o: [1, 2, 3]
    tk = town_kinds()
    check("mit Cores: nach dem Quiz, mit der Zahl",
          [k for _l, k in tk][:4] == ["town_anmelden", "town_test",
                                      "town_quiz", "netplay_raeume"]
          and tk[3][0] == fm.t("sys_netplay_raeume", 3), tk)
    NP.zustand = lambda *a, **k: (NP.AUS, None)
    check("nicht bereit: ohne Zahl",
          (fm.t("sys_netplay_raeume_aus"), "netplay_raeume") in town_kinds())
finally:
    NP.kerne_da, NP.zustand, NP.raeume = _kd, _z, _r
fq = open(H.FRONTEND_PY, encoding="utf-8").read()
check("verdrahtet", 'elif kind == "netplay_raeume":' in fq
      and "self.netplay_raeume_bildschirm()" in fq)
import fe.vorfuehrung as VF                              # noqa: E402
import fe.system_texte as ST                             # noqa: E402
check("Vorfuehrung und Erklaerung kennen den Punkt",
      any("netplay_raeume" in g[3] for g in VF.GRUPPEN)
      and any("netplay_raeume" in e["kinds"] for g in ST.GRUPPEN
              for e in g[3]))
import fe.translations as TR                             # noqa: E402
q = open(TR.__file__, encoding="utf-8").read()
check("Texte de/en", all('"%s":' % k in q for k in (
    "sys_netplay_raeume", "sys_netplay_raeume_aus", "np_titel",
    "np_raum_zeile", "np_hinweis", "np_leer", "np_raum_weg",
    "np_zustand_kein_netplay", "np_zustand_aus", "np_zustand_kein_server",
    "np_zustand_nicht_bereit")))
for name in ("HANDBUCH.md", "MANUAL_EN.md"):
    d = open(os.path.join(REPO, "docs", name), encoding="utf-8").read()
    check("%s: Abschnitt 8l-6 und Menuezeile" % name,
          "## 8l-6." in d and "`netplay_raeume`" in d
          and "games=off" in d and "7845" in d)

srv.shutdown()
shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
