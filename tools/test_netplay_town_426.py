#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Netplay-Zugang von der Town (Build 426, Town-Bot 2.1).

NUTZERWUNSCH: "Koennen wir das noch einfacher zum Einrichten machen? Key
schon hinterlegt? Adresse auch?" - nach der Einschaetzung: nicht im
oeffentlichen Repo, sondern vom eigenen Town-Bot; "andere Option bleibt
auch, fuer diejenigen, die die Town nicht nutzen".

GEPRUEFT WIRD:
  1. town_netplay: adresse_extern_saeubern, Zugang.holen (keine Adresse,
     keine Ini, Schluessel frisch aus der Ini - auch nach einer Aenderung,
     die Anbindung bekommt ihn mit; "netplay_melden": false stoppt nur
     Meldungen).
  2. town_server.sicherer_weg; Api /api/netplay_zugang: nur angemeldet, nur
     sicher, Gruende, Schluessel nie im Fenster; echter HTTP-Weg ueber
     localhost.
  3. Der Bot: /netplay-adresse, Verdrahtung in main(), Version 2.1.
  4. Dragend: town_zugang (jede Antwort des Bots), name_vorschlag.
  5. Das Script: Town zuerst, sonst wie bisher von Hand.
  6. Der Bildschirm mit dem Pad: einrichten, Fehler, abbrechen, netplay_on;
     der Schluessel wird nie gezeichnet.
  7. Menue (nur mit Bot), Handler, Erklaerung, Vorfuehrung, Texte, Doku.

Ausfuehren:
    python3 tools/test_netplay_town_426.py
"""
import hashlib
import io
import json
import os
import queue
import shutil
import sys
import tempfile
import urllib.request
import zipfile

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
import fe.netplay_einrichten as NE                       # noqa: E402
import fe.town as TOWN                                   # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import town_netplay as TN                                # noqa: E402
import town_kern as K                                    # noqa: E402
import town_server as S                                  # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="np_town_")
NE._sprache[0] = "de"
NE.sprache_laden = lambda pfad=None: "de"
NP_KEY = "f00dfeed1234abcd"

# ---------------------------------------------------------------------
print("Test 1: der Zugang im Bot")
# ---------------------------------------------------------------------
check("Adresse saeubern", TN.adresse_extern_saeubern(
    "https://Name.MyFritz.net/") == "name.myfritz.net:7845"
    and TN.adresse_extern_saeubern("1.2.3.4:7900") == "1.2.3.4:7900"
    and all(TN.adresse_extern_saeubern(x) == "" for x in (
        "", "a b", "x.net:0", "x.net/rooms", None)))
BOT = os.path.join(TMP, "bot")
os.makedirs(os.path.join(BOT, "Server"))
INI = os.path.join(BOT, "Server", TN.INI_NAME)
CFG = {}
_linux = TN.LINUX_ORDNER
TN.LINUX_ORDNER = os.path.join(TMP, "opt_fehlt")


class Anb(object):
    schluessel = "alt"
    _pause_bis = 99.0


anb = Anb()
z = TN.Zugang(lambda: CFG, BOT, anb)
check("ohne Adresse: keine_adresse", z.holen() == (None, "keine_adresse")
      and z.adresse_extern() == "")
CFG["netplay_adresse_extern"] = "e.example:7845"
check("ohne Ini: keine_ini", z.holen() == (None, "keine_ini"))
open(INI, "w").write("port=7845\nkey=%s ; Kommentar\n" % NP_KEY)
check("mit Ini: Adresse und Schluessel; die Anbindung bekommt ihn",
      z.holen() == ("e.example:7845", NP_KEY) and anb.schluessel == NP_KEY
      and anb._pause_bis == 0.0)
open(INI, "w").write("port=7845\nkey=neu123\n")
check("Schluessel in der Ini geaendert: der neue", z.holen()
      == ("e.example:7845", "neu123") and anb.schluessel == "neu123")
CFG["netplay_melden"] = False
check("netplay_melden false: Zugang geht trotzdem",
      z.holen() == ("e.example:7845", "neu123"))
open(INI, "w").write("port=7845\nkey=\n")
check("Ini ohne key=: kein_schluessel", z.holen() == (None,
                                                      "kein_schluessel"))
open(INI, "w").write("port=7845\nkey=%s\n" % NP_KEY)
check("kaputte Konfiguration: keine_adresse", TN.Zugang(
    lambda: 1 / 0, BOT).holen() == (None, "keine_adresse"))

# ---------------------------------------------------------------------
print()
print("Test 2: die Schnittstelle fuer Dragend")
# ---------------------------------------------------------------------
check("sicherer Weg: Heimnetz, Tailscale, eigener Rechner - nicht Internet",
      all(S.sicherer_weg(a) for a in ("127.0.0.1", "192.168.178.20",
                                      "10.1.2.3", "172.16.0.9",
                                      "100.100.1.2", "::1",
                                      "::ffff:192.168.1.2", "fe80::1"))
      and not any(S.sicherer_weg(a) for a in ("8.8.8.8", "93.1.2.3",
                                              "0.0.0.0", "unsinn", "")))
daten = K.Daten(os.path.join(TMP, "town.db"))
FENSTER = []
api = K.Api(daten, "de", protokoll=FENSTER.append)
TKEY = daten.anmelden(4711, "Anna", 1000.0)
kopf = {K.KOPF: TKEY}
st, a = api.anfrage("POST", "/api/netplay_zugang", kopf, b"{}", "1.2.3.4",
                    sicher=True)
check("Bot ohne Netplay: kein_netplay", (st, a) == (200, {
    "ok": False, "grund": "kein_netplay"}))
api.netplay_zugang = z.holen
st, a = api.anfrage("POST", "/api/netplay_zugang", kopf, b"{}", "1.2.3.4",
                    sicher=True)
check("angemeldet, sicher: Adresse und Schluessel", (st, a) == (200, {
    "ok": True, "server": "e.example:7845", "key": NP_KEY}), a)
check("Fenster: wer, nicht der Schluessel",
      any("Netplay-Zugang an Anna" in f for f in FENSTER)
      and not any(NP_KEY in f for f in FENSTER), FENSTER)
st, a = api.anfrage("POST", "/api/netplay_zugang", kopf, b"{}", "93.1.2.3")
check("ohne sicheren Weg: unsicher, mit Hinweis im Fenster",
      a == {"ok": False, "grund": "unsicher"}
      and "ohne Verschluesselung" in FENSTER[-1]
      and not any(NP_KEY in f for f in FENSTER))
st, a = api.anfrage("POST", "/api/netplay_zugang", {K.KOPF: "x" * 30},
                    b"{}", "5.6.7.8", sicher=True)
check("falscher Town-Schluessel: 401, nichts verraten", st == 401
      and "key" not in a)
CFG.pop("netplay_adresse_extern")
st, a = api.anfrage("POST", "/api/netplay_zugang", kopf, b"{}", "1.2.3.4",
                    sicher=True)
check("keine Adresse hinterlegt: keine_adresse",
      a == {"ok": False, "grund": "keine_adresse"})
CFG["netplay_adresse_extern"] = "e.example:7845"
api.netplay_zugang = lambda: 1 / 0
check("Fehler im Zugang: kein_netplay, kein Absturz", api.anfrage(
    "POST", "/api/netplay_zugang", kopf, b"{}", "1.2.3.4", sicher=True)[1]
    == {"ok": False, "grund": "kein_netplay"})
api.netplay_zugang = z.holen
srv = S.TownServer(api, 0, "127.0.0.1")
srv.start()
port = srv.httpd.server_address[1] if hasattr(srv, "httpd") else None
if port is None:
    for v in vars(srv).values():
        if hasattr(v, "server_address"):
            port = v.server_address[1]
ok, status, antwort = TOWN.bot_anfrage("http://127.0.0.1:%d" % port, TKEY,
                                       "/api/netplay_zugang", {})
check("echt ueber HTTP von localhost: Zugang", ok and antwort == {
    "ok": True, "server": "e.example:7845", "key": NP_KEY}, antwort)
srv.stop()
TN.LINUX_ORDNER = _linux

# ---------------------------------------------------------------------
print()
print("Test 3: der Bot")
# ---------------------------------------------------------------------
check("Version ab 2.1", K.VERSION >= "2.1")
qb = open(os.path.join(REPO, "town_bot", "dragend_town_bot.py"),
          encoding="utf-8").read()
check("/netplay-adresse nur fuer Admins, speichert in town_bot.json",
      'name="netplay-adresse"' in qb
      and qb.count("@app_commands.default_permissions(manage_guild=True)")
      >= 3 and 'stand["netplay_adresse_extern"] = neu' in qb)
check("main: Zugang an die Schnittstelle und an den Bot",
      "api.netplay_zugang = zugang.holen" in qb
      # Bot 2.4: gestartet wird nur noch an einer Stelle
      and qb.count("zugang_speichern=zugang_speichern") == 1
      and qb.count("zugang=zugang,") == 1)
try:
    import discord                                       # noqa: F401
    import dragend_town_bot as B
    namen = []

    async def _bau():
        b = B.TownBot(daten, api, "http://x:1", zugang=z)
        namen.extend(c.name for c in b.tree.get_commands())
    import asyncio
    asyncio.run(_bau())
    check("Befehl angemeldet", "netplay-adresse" in namen, namen)
except ImportError:
    print("  --   discord.py fehlt: Befehlsliste uebersprungen")

# ---------------------------------------------------------------------
print()
print("Test 4: Dragend holt den Zugang")
# ---------------------------------------------------------------------
BOTD = {"server": "http://192.168.178.5:8091", "schluessel": "k" * 24}
ANTW = []


def anfrage(server, schluessel, pfad, daten=None, timeout=6.0):
    ANTW.append((server, pfad))
    return ANTWORT[0]


ANTWORT = [(True, 200, {"ok": True, "server": "e.example:7845",
                        "key": NP_KEY})]
check("ok", NE.town_zugang(lambda: BOTD, anfrage) == (
    {"server": "e.example:7845", "key": NP_KEY}, None)
    and ANTW[-1] == (BOTD["server"], "/api/netplay_zugang"))
for antwort, grund in (
        ((False, 404, None), "bot_zu_alt"), ((False, 401, None), "schluessel"),
        ((False, 429, None), "gesperrt"), ((False, 0, None),
                                           "nicht_erreichbar"),
        ((True, 200, {"ok": False, "grund": "unsicher"}), "unsicher"),
        ((True, 200, {"ok": False, "grund": "boese"}), "antwort_ungueltig"),
        ((True, 200, {"ok": True, "server": "a b", "key": "k"}),
         "antwort_ungueltig"),
        ((True, 200, {"ok": True, "server": "a.b", "key": "x;y"}),
         "antwort_ungueltig"), ((True, 200, None), "antwort_ungueltig")):
    ANTWORT[0] = antwort
    check("%s -> %s" % (antwort[1] or antwort[2], grund),
          NE.town_zugang(lambda: BOTD, anfrage) == (None, grund))
check("ohne Bot: kein_bot", NE.town_zugang(lambda: {"webhook": "x"},
                                           anfrage) == (None, "kein_bot"))
check("jeder Grund hat einen Text (de/en)", all(
    NE.TEXTE[s].get("grund_" + g) for s in ("de", "en") for g in NE.GRUENDE))
check("Name aus der Town", NE.name_vorschlag("Jürgen Müller") ==
      "Juergen Muel" and NE.name_vorschlag("🎮 Anna!") == "Anna"
      and NE.name_vorschlag("") == "" and NE.name_vorschlag("ä;#") == "ae")

# ---------------------------------------------------------------------
print()
print("Test 5: das Script")
# ---------------------------------------------------------------------
INHALT = {"Scripts/netplay_on.sh": b"#!/bin/bash\n",
          "netplay.ini.example": b"[netplay]\nserver=\nkey=\nname=\n"}
ECHT = dict(NE.DATEIEN)
NE.DATEIEN = {p: (len(d), hashlib.sha256(d).hexdigest())
              for p, d in INHALT.items()}
b = io.BytesIO()
with zipfile.ZipFile(b, "w") as zf:
    for p, d in INHALT.items():
        zf.writestr("mister-netplay-v0.8/SD card/" + p, d)
PAKET = b.getvalue()


def lauf(wurzel, tasten, town):
    aus, gefragt = [], []
    tasten = list(tasten)

    def eingabe(f):
        gefragt.append(f)
        if not tasten:
            raise EOFError
        return tasten.pop(0)
    rc = NE.main(eingabe=eingabe, sagen=aus.append, wurzel=wurzel,
                 holen=lambda *a, **k: PAKET, netplay_on=lambda s: 0,
                 server_frage=lambda a: "netplay-server v0.8", town=town)
    return rc, "\n".join(map(str, aus)), gefragt


_tn = NE.town_name
NE.town_name = lambda laden=None: "Anna"
W = os.path.join(TMP, "fat")
os.makedirs(W)
rc, aus, gefragt = lauf(W, ["", "", "n"], lambda: (
    {"server": "e.example:7845", "key": NP_KEY}, None))
ini = open(os.path.join(W, "netplay.ini"), "rb").read()
check("Town: weder Adresse noch Schluessel gefragt, Name aus der Town",
      rc == 0 and b"server=e.example:7845\n" in ini
      and ("key=%s\n" % NP_KEY).encode() in ini and b"name=Anna\n" in ini
      and not any(NE.t("adresse") == f or NE.t("schluessel") == f
                  for f in gefragt), (aus[-300:], gefragt))
check("Script: der Schluessel steht nie in der Ausgabe", NP_KEY not in aus)
rc, aus, gefragt = lauf(W, ["1", "", "x.example", "k9", "", "n"],
                        lambda: (None, "unsicher"))
ini = open(os.path.join(W, "netplay.ini"), "rb").read()
check("Town geht nicht: Grund, dann von Hand",
      rc == 0 and NE.grund_text("unsicher") in aus
      and b"server=x.example:7845\n" in ini and b"key=k9\n" in ini, aus)
rc, aus, gefragt = lauf(W, ["1", "n", "y.example", "k8", "", "n"],
                        lambda: 1 / 0)
check("Town abgelehnt (n): gleich von Hand",
      rc == 0 and b"server=y.example:7845\n" in open(os.path.join(
          W, "netplay.ini"), "rb").read())
NE.town_da = lambda laden=None: False
rc, aus, gefragt = lauf(W, ["1", "z.example", "k7", "", "n"], None)
check("ohne Town: keine Town-Frage (wie Build 425)",
      rc == 0 and NE.t("town_frage") not in gefragt)
NE.town_name = _tn

# ---------------------------------------------------------------------
print()
print("Test 6: der Bildschirm mit dem Pad")
# ---------------------------------------------------------------------
f = H.make_frontend(page=0)
echt = f.inp
gezeichnet = []
_text = f.fb.text
f.fb.text = lambda x, y, txt, *a, **k: (gezeichnet.append(str(txt)),
                                        _text(x, y, txt, *a, **k))
skripte = []
f.run_script = lambda pfad, args=None: skripte.append(pfad)
W2 = os.path.join(TMP, "fat2")
os.makedirs(W2)
_alt = (NE.WURZEL, NE.town_zugang, NE.server_antwortet, NE.paket_holen,
        NE.town_name)
NE.WURZEL = W2
ZUG = [({"server": "e.example:7845", "key": NP_KEY}, None)]
NE.town_zugang = lambda *a, **k: ZUG[0]
NE.server_antwortet = lambda *a, **k: "netplay-server v0.8 release"
GEHOLT = []


def _paket(wurzel, holen=None, sagen=print):
    GEHOLT.append(wurzel)
    return NE.paket_lesen(PAKET)


NE.paket_holen = _paket
NE.town_name = lambda laden=None: "Bert"


class Skript(object):
    def __init__(self, tasten):
        self.tasten = list(tasten)

    def __getattr__(self, n):
        return getattr(echt, n)

    def read_action(self, timeout=None):
        # waehrend der Arbeit drueckt niemand (sonst schluckt die
        # Fortschrittsanzeige die Taste - das ist gewollt)
        import threading
        if any(th.name == "netplay_einrichten" and th.is_alive()
               for th in threading.enumerate()):
            return None
        if self.tasten:
            return self.tasten.pop(0)
        return None


def bildschirm(tasten):
    del gezeichnet[:]
    del skripte[:]
    f.inp = Skript(tasten)
    try:
        return f.netplay_einrichten_bildschirm()
    finally:
        f.inp = echt


try:
    erg = bildschirm(["back"])
    check("B vor dem Einrichten: nichts geschrieben",
          erg is False and os.listdir(W2) == [] and skripte == [])
    check("Seite zeigt Server und Namen, nie den Schluessel",
          any("e.example:7845" in g for g in gezeichnet)
          and any("Bert" in g for g in gezeichnet)
          and not any(NP_KEY in g for g in gezeichnet), gezeichnet[:8])
    erg = bildschirm(["ok", "ok"])
    ini = open(os.path.join(W2, "netplay.ini"), "rb").read()
    check("A, A: aufgespielt, Ini, netplay_on gestartet",
          erg is True and NE.ist_installiert(W2)
          and b"server=e.example:7845\n" in ini
          and ("key=%s\n" % NP_KEY).encode() in ini and b"name=Bert\n" in ini
          and skripte == [os.path.join(W2, NE.NETPLAY_ON)], skripte)
    check("auch dabei nie den Schluessel gezeichnet",
          not any(NP_KEY in g for g in gezeichnet))
    open(os.path.join(W2, "netplay.ini"), "ab").write(b"; eigene Zeile\n")
    NE.town_name = lambda laden=None: "Carla"
    GEHOLT[:] = []
    erg = bildschirm(["ok", "back"])
    ini = open(os.path.join(W2, "netplay.ini"), "rb").read()
    check("schon da: nur Zugangsdaten, Name bleibt, B = spaeter",
          erg is False and skripte == [] and b"; eigene Zeile\n" in ini
          and b"name=Bert\n" in ini and GEHOLT == []
          and fm.t("ne_schon_da") in " ".join(gezeichnet))
    ZUG[0] = (None, "unsicher")
    erg = bildschirm(["back"])
    check("Town gibt nichts: Grund und Weg von Hand",
          erg is False and NE.grund_text("unsicher")[:14] in " ".join(
              gezeichnet) and "Scripts" in " ".join(gezeichnet),
          gezeichnet)
    ZUG[0] = ({"server": "e.example:7845", "key": NP_KEY}, None)
    shutil.rmtree(W2)
    os.makedirs(W2)
    NE.paket_holen = lambda *a, **k: (_ for _ in ()).throw(
        NE.PaketFehler("kaputt-test"))
    erg = bildschirm(["ok", "back"])
    check("Laden geht nicht: Fehler gezeigt, nichts geschrieben",
          erg is False and "kaputt-test" in " ".join(gezeichnet)
          and os.listdir(W2) == [])
    check("klemmende Eingabe: endet", bildschirm([]) is False)
finally:
    (NE.WURZEL, NE.town_zugang, NE.server_antwortet, NE.paket_holen,
     NE.town_name) = _alt
    NE.DATEIEN = ECHT
fq = open(H.FRONTEND_PY, encoding="utf-8").read()
i = fq.index("def netplay_einrichten_bildschirm")
teil = fq[i:fq.index("def _systeme_waehlen", i)]
check("Protokoll ohne Schluessel", "zugang[\"key\"]" not in "".join(
    z for z in teil.splitlines() if "LOG(" in z))

# ---------------------------------------------------------------------
print()
print("Test 7: Menue, Handler, Erklaerung, Vorfuehrung, Texte, Doku")
# ---------------------------------------------------------------------
_laden = TOWN.laden


def town_kinds():
    g = MENU.system_items()["folders"][fm.t("sys_group_town")]["items"]
    return [e[1] for e in g]


try:
    TOWN.laden = lambda pfad=None: dict(TOWN.vorgaben(), webhook=(
        "https://discord.com/api/webhooks/" + "1/x"))
    check("Webhook: kein Punkt", "netplay_einrichten" not in town_kinds())
    TOWN.laden = lambda pfad=None: dict(TOWN.vorgaben(), **BOTD)
    check("mit Bot: der Punkt", "netplay_einrichten" in town_kinds())
finally:
    TOWN.laden = _laden
check("verdrahtet", 'elif kind == "netplay_einrichten":' in fq
      and "self.netplay_einrichten_bildschirm()" in fq)
import fe.vorfuehrung as VF                              # noqa: E402
import fe.system_texte as ST                             # noqa: E402
check("Vorfuehrung und Erklaerung kennen den Punkt",
      any("netplay_einrichten" in g[3] for g in VF.GRUPPEN)
      and any("netplay_einrichten" in e["kinds"] for g in ST.GRUPPEN
              for e in g[3]))
import fe.translations as TR                             # noqa: E402
q = open(TR.__file__, encoding="utf-8").read()
check("Texte de/en", all('"%s":' % k in q for k in (
    "sys_netplay_einrichten", "ne_titel", "ne_frage_town", "ne_geht_nicht",
    "ne_ohne_town", "ne_server", "ne_server_ok", "ne_server_still",
    "ne_name", "ne_schon_da", "ne_wird_geladen", "ne_hinweis_ok",
    "ne_laeuft", "ne_fehler", "ne_fertig", "ne_einschalten",
    "ne_hinweis_an")))
for name in ("HANDBUCH.md", "MANUAL_EN.md"):
    d = open(os.path.join(REPO, "docs", name), encoding="utf-8").read()
    check("%s: /netplay-adresse und netplay_einrichten" % name,
          "/netplay-adresse" in d and "`netplay_einrichten`" in d
          and "netplay_adresse_extern" in d)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
