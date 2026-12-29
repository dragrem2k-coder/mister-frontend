#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town ohne Discord (Build 477, Bot 2.4) - town_bot/.

NUTZER: "kann man denn so einrichten das man auch ohne discord chatten kann
nachrichten verschicken kann? ... quasi das man nicht unbedingt einen
discord account haben muss" - und: "einladungscode wuerde ich erstmal weg
lassen".

GEPRUEFT WIRD:
  1. Anmelden ohne Discord: Name, Schluessel, vergebene Namen, dieselbe
     Anfrage noch einmal, alte Datenbank.
  2. Bremsen: Versuche, neue Spieler je Adresse und insgesamt, Schalter.
  3. Danach geht alles: Chat, Post, Tafel - gemischt mit Discord-Spielern.
  4. Sperren, Abmelden, Netplay-Zugang nur nach einem Ja.
  5. Der Lauf ohne Discord: Netplay-Raeume, Meldungen stauen sich nicht.
  6. Die taegliche Sicherung, auch wenn die USB-Platte fehlt.
  7. Das Menue fuer den Betreiber.
  8. Ueber das Netz (localhost).
  9. Der Discord-Teil: Befehle, Start ohne Token (wenn discord.py da ist).

Ausfuehren:
    python3 tools/test_town_ohne_discord_477.py
"""
import asyncio
import contextlib
import io
import json
import os
import shutil
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import urllib.request

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "town_bot"))

import town_kern as K                                 # noqa: E402
import town_server as S                               # noqa: E402
import town_sicherung as TS                           # noqa: E402
import town_verwalten as V                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  %s" % (extra,)))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="town477_")
JETZT = [1000000.0]
KEY = "A" * 31


def schl(n):
    return KEY + "abcdefghijklmnopqrstuvwxyz"[n]


def neu(pfad=":memory:"):
    d = K.Daten(pfad)
    prot = []
    return d, K.Api(d, uhr=lambda: JETZT[0], protokoll=prot.append), prot


def anm(api, name, key, ip="1.1.1.1", roh=None):
    return api.anfrage("POST", "/api/anmelden", {}, roh if roh is not None
                       else json.dumps({"name": name, "schluessel": key})
                       .encode(), ip)


def ruf(api, pfad, key, daten=None, ip="1.1.1.1", sicher=True):
    return api.anfrage("GET" if daten is None else "POST", pfad,
                       {K.KOPF: key},
                       b"" if daten is None else json.dumps(daten).encode(),
                       ip, sicher=sicher)


try:
    print("\nTest 1: Anmelden ohne Discord")
    d, api, prot = neu()
    st, a = anm(api, "  Paul\n Pixel ", schl(0))
    check("geht, Name gesaeubert", st == 200 and a["ok"] is True
          and a["name"] == "Paul Pixel", (st, a))
    check("der Schluessel gilt, steht aber nicht in der Antwort",
          d.spieler(schl(0)) == (1, "Paul Pixel") and schl(0) not in str(a))
    check("gespeichert ist nur sein Hash", not any(
        schl(0) in str(z) for z in d._alle("SELECT * FROM spieler")))
    check("gemeldet: Protokoll und Kanal, ohne Schluessel und Adresse",
          prot == ["Neu in der Town, ohne Discord: Paul Pixel"]
          and "Paul Pixel" in api.ausgang.get_nowait()
          and api.ausgang.empty(), prot)
    check("dieselbe Anfrage noch einmal: ja, aber nichts Neues",
          anm(api, "Paul Pixel", schl(0))[0] == 200
          and d.anzahl_spieler() == 1 and len(prot) == 1
          and api.ausgang.empty())
    check("derselbe Schluessel mit anderem Namen: nein",
          anm(api, "Anders", schl(0))[0] == 409 and d.anzahl_spieler() == 1)
    check("vergebener Name: nein, auch anders geschrieben",
          anm(api, "PAUL pixel", schl(1))[0] == 409
          and d.spieler(schl(1)) is None)
    dk = d.anmelden("4711", "Ärger", JETZT[0])
    check("auch der eines Discord-Spielers, auch mit Umlaut",
          anm(api, "ärger", schl(1))[0] == 409
          and d.spieler(dk) is not None)
    for was, roh in (("kein JSON", b"{"), ("Liste", b"[1]"),
                     ("ohne Namen", json.dumps({"schluessel": schl(2)})
                      .encode()),
                     ("ein Zeichen", json.dumps(
                         {"name": "x", "schluessel": schl(2)}).encode()),
                     ("kurzer Schluessel", json.dumps(
                         {"name": "Kurz", "schluessel": "A" * 31}).encode()),
                     ("Name als Zahl", json.dumps(
                         {"name": 5, "schluessel": schl(2)}).encode())):
        st, a = anm(api, "", "", ip="2.2.2.2", roh=roh)
        check("abgelehnt: " + was, st == 400, (st, a))
    check("zu gross: abgelehnt", anm(api, "", "", ip="2.2.2.3",
          roh=b" " * (K.MAX_KOERPER + 1))[0] == 413)
    check("GET gibt es dafuer nicht",
          api.anfrage("GET", "/api/anmelden", {}, b"", "3.3.3.3")[0] == 404)

    alt = os.path.join(TMP, "alt.db")
    db = sqlite3.connect(alt)
    db.execute("CREATE TABLE spieler(id INTEGER PRIMARY KEY, discord_id TEXT "
               "UNIQUE, name TEXT, schluessel_hash TEXT UNIQUE, angelegt "
               "REAL, post INTEGER DEFAULT 0, dm INTEGER DEFAULT 0, "
               "wertungen INTEGER DEFAULT 0)")
    db.execute("INSERT INTO spieler(discord_id,name,schluessel_hash,angelegt)"
               " VALUES('1','Alt',?,1)", (K.schluessel_hash(schl(5)),))
    db.commit()
    db.close()
    d2, api2, _p = neu(alt)
    check("town.db von Bot 2.3: Spieler und Schluessel gelten weiter",
          ruf(api2, "/api/tafel", schl(5))[0] == 200
          and d2.netplay_erlaubt(1) and not d2.ist_gesperrt(1))
    check("mehrere ohne Discord nebeneinander",
          anm(api2, "Eins", schl(6))[0] == 200
          and anm(api2, "Zwei", schl(7))[0] == 200)
    d2.db.close()

    print("\nTest 2: Bremsen und Schalter")
    d, api, prot = neu()
    n = [anm(api, "Name%d" % i, schl(i), ip="5.5.5.5")[0]
         for i in range(K.ANMELDEN_JE_ADRESSE + 1)]
    check("je Adresse nur %d neue am Tag" % K.ANMELDEN_JE_ADRESSE,
          n == [200] * K.ANMELDEN_JE_ADRESSE + [429], n)
    check("wer schon da ist, darf trotzdem noch einmal fragen",
          anm(api, "Name0", schl(0), ip="5.5.5.5")[0] == 200)
    check("andere Adressen merken nichts",
          anm(api, "Woanders", schl(20), ip="5.5.5.6")[0] == 200)
    n = [anm(api, "Name0", schl(21), ip="6.6.6.6")[0]
         for _ in range(K.ANMELDEN_VERSUCHE + 1)]
    check("Namen durchprobieren wird gebremst",
          n == [409] * K.ANMELDEN_VERSUCHE + [429], n)
    d3, api3, _p = neu()
    n = [anm(api3, "N%d" % i, "%032d" % i, ip="7.7.0.%d" % i)[0]
         for i in range(K.ANMELDEN_JE_TAG + 1)]
    check("insgesamt nur %d am Tag" % K.ANMELDEN_JE_TAG,
          n[-1] == 429 and n[:-1] == [200] * K.ANMELDEN_JE_TAG)
    JETZT[0] += 86401
    check("am naechsten Tag geht es weiter",
          anm(api3, "Morgen", schl(9))[0] == 200)
    _max, K.SPIELER_MAX = K.SPIELER_MAX, d3.anzahl_spieler()
    check("voll", anm(api3, "Zuviel", schl(10))[0] == 507)
    K.SPIELER_MAX = _max
    check("Vorgabe: Anmelden ist offen", K.Daten(":memory:").anmelden_offen())
    d3.anmelden_offen_setzen(False)
    check("ausgeschaltet: niemand Neues, die anderen bleiben",
          anm(api3, "Zuspaet", schl(11))[0] == 403
          and ruf(api3, "/api/tafel", schl(9))[0] == 200)
    fd = [ruf(api3, "/api/tafel", "x" * 30, ip="8.8.8.8")[0]
          for _ in range(K.FEHLVERSUCHE_JE_MINUTE)]
    d3.anmelden_offen_setzen(True)
    check("wer Schluessel raet, kann sich auch nicht anmelden",
          anm(api3, "Rater", schl(12), ip="8.8.8.8")[0] == 429, fd)

    print("\nTest 3: danach geht alles, gemischt mit Discord")
    d, api, prot = neu()
    dk = d.anmelden("4711", "Dora", JETZT[0])
    anm(api, "Otto", schl(0))
    while not api.ausgang.empty():
        api.ausgang.get_nowait()
    ruf(api, "/api/nachricht", schl(0), {"text": "Hallo zusammen"})
    v = ruf(api, "/api/verlauf", dk)[1]["eintraege"]
    check("Dora liest im Chat, was Otto schreibt",
          [(e["name"], e["text"]) for e in v] == [("Otto", "Hallo zusammen")])
    check("und in Discord steht es auch",
          "Hallo zusammen" in api.ausgang.get_nowait())
    api.discord_nachricht("Fred", "aus Discord")
    check("Otto liest, was in Discord steht", ruf(
        api, "/api/verlauf", schl(0))[1]["eintraege"][-1]["text"]
        == "aus Discord")
    for k in (dk, schl(0)):
        ruf(api, "/api/einstellung", k, {"post": True, "dm": True})
    otto = d.spieler(schl(0))[0]
    dora = d.spieler(dk)[0]
    check("Post an Otto, ohne Direktnachricht in Discord",
          ruf(api, "/api/post_senden", dk, {"an": otto, "text": "Hi"})[0]
          == 200 and api.ausgang.empty()
          and ruf(api, "/api/tafel", schl(0))[1]["post_neu"] == 1)
    check("Post an Dora, mit Direktnachricht",
          ruf(api, "/api/post_senden", schl(0), {"an": dora, "text": "Ja"})[0]
          == 200 and api.ausgang.get_nowait()[:2] == ("dm", "4711"))
    ruf(api, "/api/status", schl(0), {"zustand": "spielt", "spiel": "Tetris",
                                      "system": "GB", "tafel": True})
    check("auf der Tafel", ruf(api, "/api/tafel", dk)[1]["online"][0]["name"]
          == "Otto")

    print("\nTest 4: Netplay, Sperren, Abmelden")
    api.netplay_zugang = lambda: ("x.net:7845", "geheim")
    a = ruf(api, "/api/netplay_zugang", schl(0), {})[1]
    check("Netplay-Schluessel ohne Discord erst nach einem Ja",
          a == {"ok": False, "grund": "nicht_erlaubt"}
          and "Otto" in prot[-1] and "geheim" not in str(prot), a)
    check("wer aus Discord kommt, wie bisher",
          ruf(api, "/api/netplay_zugang", dk, {})[1]["ok"] is True)
    d.netplay_erlauben(otto, True)
    check("nach dem Ja", ruf(api, "/api/netplay_zugang", schl(0), {})[1]
          == {"ok": True, "server": "x.net:7845", "key": "geheim"})
    check("auch dann nie unverschluesselt durchs Internet", ruf(
        api, "/api/netplay_zugang", schl(0), {}, sicher=False)[1]["grund"]
        == "unsicher")
    d.sperren(otto, True)
    check("gesperrt: nichts geht mehr", all(
        ruf(api, p, schl(0), k)[0] == 403 for p, k in (
            ("/api/tafel", None), ("/api/verlauf", None),
            ("/api/nachricht", {"text": "x"}), ("/api/netplay_zugang", {}))))
    check("und zaehlt nicht als Rateversuch", not api.fehlversuche.gesperrt(
        "1.1.1.1", JETZT[0]))
    check("weg von der Tafel und aus der Post-Liste",
          ruf(api, "/api/tafel", dk)[1]["online"] == []
          and ruf(api, "/api/spieler", dk)[1]["spieler"] == [])
    d.anmelden("99", "Zoff", JETZT[0])
    zoff = d.spieler_finden("Zoff")[0]["id"]
    d.sperren(zoff, True)
    d.abmelden("99")
    k2 = d.anmelden("99", "Zoff2", JETZT[0])
    check("Ab- und Anmelden in Discord hebt die Sperre nicht auf",
          ruf(api, "/api/tafel", k2)[0] == 403)
    d.sperren(otto, False)
    check("entsperrt", ruf(api, "/api/tafel", schl(0))[0] == 200)
    JETZT[0] += 10
    ruf(api, "/api/nachricht", schl(0), {"text": "noch eine"})
    check("Chat eines Spielers loeschen: nur seine",
          d.chat_loeschen(sid=otto) == 2
          and [e["name"] for e in d.verlauf()] == ["Fred"])
    eid = d.verlauf()[0]["id"]
    d.verlauf_dazu("erfolg", "Dora", "x", JETZT[0], dora)
    check("eine Nachricht loeschen, Erfolge nie", d.chat_loeschen(eid=eid)
          == 1 and d.chat_loeschen(eid=eid) == 0
          and d.chat_loeschen(eid=d.verlauf()[0]["id"]) == 0)
    check("selbst abmelden loescht alles", ruf(
        api, "/api/abmelden", schl(0), {})[0] == 200
        and d.spieler(schl(0)) is None and d.spieler_finden("Otto") == []
        and d._eins("SELECT COUNT(*) FROM post")[0] == 0)
    check("der Name ist wieder frei", anm(api, "Otto", schl(3))[0] == 200)

    print("\nTest 5: der Lauf ohne Discord")
    try:
        import discord
        import dragend_town_bot as B
    except ImportError:
        B = None
        print("  (discord.py fehlt: Test 5 und 9 uebersprungen)")
    if B:
        class Np(object):
            liste = []
            n = 0

            def abfragen(self):
                self.n += 1
                if self.n == 2:
                    raise OSError("weg")
                return [("wartet", {"host": "Ina", "spiel": "SF2.zip",
                                    "system": "Arcade"})] if self.n == 1 \
                    else []
        d, api, prot = neu()
        np, geschlafen = Np(), []
        for i in range(K.AUSGANG_MAX):
            api.ausgang.put_nowait("alt %d" % i)
        aus = io.StringIO()
        with contextlib.redirect_stdout(aus):
            B.ohne_discord(np, api, d, "de", 40, schlaf=geschlafen.append)
        check("bis zum naechsten Versuch genau so lange wie gesagt",
              geschlafen == [15.0, 15.0, 10.0] and np.n == 3, geschlafen)
        check("Netplay-Raum im Town-Fenster",
              [(e["art"], e["name"]) for e in d.verlauf()]
              == [("netplay", "Ina")])
        check("nichts staut sich fuer Discord auf", api.ausgang.empty())
        check("ein Fehler beendet den Lauf nicht",
              "Fehler im Takt: OSError" in aus.getvalue())

    print("\nTest 6: Sicherung")
    ordner = os.path.join(TMP, "bot")
    usb = os.path.join(TMP, "usb", "dragend-town")
    os.makedirs(ordner)
    d, api, prot = neu(os.path.join(ordner, "town.db"))
    anm(api, "Paul", schl(0))
    cfg, mel = {}, []
    tag = time.mktime((2026, 12, 29, 12, 0, 0, 0, 0, -1))
    uhr = [tag]
    si = TS.Sicherung(d, ordner, lambda: cfg, mel.append, lambda: uhr[0])
    lok = os.path.join(ordner, "sicherung")
    check("ohne USB: nur im Bot-Ordner", si.lauf() == (True, None)
          and os.listdir(lok) == ["town_2026-12-29.db"], mel)
    check("am selben Tag kein zweites Mal", si.lauf() == (None, None))
    k = K.Daten(os.path.join(lok, "town_2026-12-29.db"))
    check("die Kopie ist vollstaendig", k.spieler(schl(0)) is not None)
    k.db.close()
    cfg["sicherung_usb"] = usb
    mel[:] = []
    check("USB-Platte fehlt: gemeldet, Ordner nicht angelegt",
          si.lauf() == (None, False) and not os.path.exists(usb)
          and len(mel) == 1 and "nicht da" in mel[0], mel)
    si.lauf()
    check("und nur einmal am Tag gemeldet", len(mel) == 1)
    os.makedirs(usb)
    fremd = ["town_alt.db", "Urlaub.jpg", "town_2020-01-01.db.bak"]
    for f in fremd:
        open(os.path.join(usb, f), "w").close()
    check("Platte wieder da: nachgeholt", si.lauf() == (None, True)
          and os.path.isfile(os.path.join(usb, "town_2026-12-29.db")))
    for i in range(1, 36):
        uhr[0] = tag + i * 86400
        si.lauf()
    check("es bleiben %d und %d Tage" % (TS.LOKAL_BEHALTEN, TS.USB_BEHALTEN),
          len(TS.vorhandene(lok)) == TS.LOKAL_BEHALTEN
          and len(TS.vorhandene(usb)) == TS.USB_BEHALTEN
          and TS.vorhandene(usb)[-1] == TS.heute(uhr[0]))
    check("fremde Dateien auf der Platte bleiben unangetastet",
          all(os.path.exists(os.path.join(usb, f)) for f in fremd))
    check("keine halben Dateien uebrig", not [
        f for o in (lok, usb) for f in os.listdir(o) if f.endswith(".tmp")])
    uhr[0] += 86400
    _ganz, TS.ganz = TS.ganz, lambda p: False
    check("nicht lesbare Kopie zaehlt nicht", si.lauf() == (False, False)
          and TS.heute(uhr[0]) not in TS.vorhandene(lok))
    TS.ganz = lambda p: not p.startswith(usb)
    check("auf USB nicht lesbar: dort zaehlt sie auch nicht",
          si.lauf() == (True, False)
          and TS.heute(uhr[0]) not in TS.vorhandene(usb))
    TS.ganz = _ganz

    print("\nTest 7: Menue fuer den Betreiber")
    anm(api, "Mia", schl(1))
    mia = d.spieler(schl(1))[0]
    dk = d.anmelden("5", "Dora", 1)
    ruf(api, "/api/nachricht", schl(1), {"text": "Quatsch"})

    def menue(*eingaben):
        e, aus = list(eingaben), []

        def frage(text):
            if not e:
                raise EOFError
            return e.pop(0)
        V.Verwalten(d, ordner, lambda: cfg, frage, aus.append).lauf()
        return "\n".join(aus)
    t = menue("1", "0")
    check("Spieler anzeigen, ohne Schluessel und Discord-Nummern",
          "Mia" in t and "Dora" in t and schl(1) not in t and dk not in t)
    menue("2", "mia")
    check("sperren", d.ist_gesperrt(mia))
    check("loeschen erst nach dem Entsperren", "erst entsperren" in menue(
        "4", "Mia") and d.spieler_finden("Mia") != [])
    menue("3", "#%d" % mia)
    check("entsperren mit Nummer", not d.ist_gesperrt(mia))
    menue("6", "Mia")
    check("Netplay erlauben", d.netplay_erlaubt(mia))
    menue("6", "Mia")
    check("und wegnehmen", not d.netplay_erlaubt(mia))
    check("Discord-Spieler haben ihn ohnehin", "ohnehin" in menue(
        "6", "Dora") and d.netplay_erlaubt(d.spieler(dk)[0]))
    t = menue("7")
    nr = [z.split()[0] for z in t.split("\n") if "Quatsch" in z]
    menue("8", nr[0])
    check("Nachricht loeschen", "Quatsch" not in menue("7"))
    menue("8", "abc")
    t = menue("5", "Mia", "n")
    check("neuer Schluessel nur nach j", d.spieler(schl(1)) is not None)
    t = menue("5", "Mia", "j")
    ks = t.split("zu sehen): ")[1].split("\n")[0]
    check("neuer Schluessel gilt, der alte nicht mehr",
          d.spieler(ks) == (mia, "Mia") and d.spieler(schl(1)) is None)
    menue("10")
    check("Anmelden aus", not d.anmelden_offen())
    menue("10")
    menue("4", "Mia", "n")
    check("Loeschen nur nach j", d.spieler(ks) is not None)
    menue("4", "Mia", "j")
    check("geloescht", d.spieler(ks) is None)
    check("Sicherungen anzeigen", "USB-Platte: 20" in menue("11"))
    d.db.close()
    d.db = sqlite3.connect(":memory:")

    print("\nTest 8: ueber das Netz")
    d, api, prot = neu()
    srv = S.TownServer(api, 0, "127.0.0.1")
    port = srv.start()
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/" % port,
                                    timeout=5) as r:
            a = json.loads(r.read().decode())
        check("die Startseite sagt, ob Anmelden geht",
              a == {"dienst": "Dragend Town Bot", "version": K.VERSION,
                    "anmelden": True, "discord": "aus"}, a)
        erg = []

        def einer(i):
            rq = urllib.request.Request(
                "http://127.0.0.1:%d/api/anmelden" % port,
                json.dumps({"name": "Gleich", "schluessel": schl(i)})
                .encode())
            try:
                with urllib.request.urlopen(rq, timeout=5) as r_:
                    erg.append(r_.status)
            except urllib.error.HTTPError as f:
                erg.append(f.code)
        ths = [threading.Thread(target=einer, args=(i,)) for i in range(8)]
        for th in ths:
            th.start()
        for th in ths:
            th.join()
        check("acht zugleich mit demselben Namen: nur einer bekommt ihn",
              sorted(erg) == [200] + [409] * 7 and d.anzahl_spieler() == 1,
              erg)
    finally:
        srv.stop()

    if B:
        print("\nTest 9: der Discord-Teil")

        class Antwort(object):
            def __init__(self):
                self.t = []

            async def send_message(self, text, ephemeral=False):
                self.t.append((text, ephemeral))

        class Ia(object):
            def __init__(self):
                self.response = Antwort()

        async def ablauf():
            bot = B.TownBot(d, api, "http://x:1")

            async def b(befehl, **kw):
                ia = Ia()
                await bot.tree.get_command(befehl).callback(ia, **kw)
                return ia.response.t
            for n in ("town-spieler", "town-sperren", "town-entsperren",
                      "town-netplay", "town-anmeldung",
                      "town-chat-loeschen"):
                c = bot.tree.get_command(n)
                check("/%s nur fuer Admins, nur auf dem Server" % n,
                      c.default_permissions is not None
                      and c.default_permissions.manage_guild
                      and c.guild_only)
            t = await b("town-spieler")
            check("/town-spieler", "Gleich" in t[0][0] and "ohne Discord"
                  in t[0][0] and t[0][1] is True)
            await b("town-sperren", name="gleich")
            check("/town-sperren", d.ist_gesperrt(1))
            await b("town-entsperren", name="#1")
            check("/town-entsperren", not d.ist_gesperrt(1))
            await b("town-netplay", name="Gleich")
            check("/town-netplay", d.netplay_erlaubt(1))
            await b("town-netplay", name="Gleich", erlauben=False)
            check("/town-netplay erlauben:False", not d.netplay_erlaubt(1))
            t = await b("town-sperren", name="Niemand")
            check("unbekannter Name: Hinweis", "Niemand heißt so" in t[0][0]
                  and len(t) == 1)
            d.verlauf_dazu("nachricht", "Gleich", "weg", 1, 1)
            await b("town-chat-loeschen", name="Gleich")
            check("/town-chat-loeschen", d.verlauf() == [])
            await b("town-anmeldung", an=False)
            check("/town-anmeldung", not d.anmelden_offen())
            for i in range(200):
                d.anmelden(str(1000 + i), "Spieler mit langem Namen %d" % i,
                           1)
            t = await b("town-spieler")
            check("viele Spieler: passt in eine Nachricht",
                  len(t[0][0]) <= 2000)
            await bot.close()
        asyncio.run(ablauf())

        so = socket.socket()
        so.bind(("127.0.0.1", 0))
        port = so.getsockname()[1]
        so.close()
        o = os.path.join(TMP, "ohne")
        os.makedirs(o)
        B.config_speichern(os.path.join(o, B.CONFIG),
                           {"ohne_discord": True, "port": port})
        gesehen, _run, _od = [], B.TownBot.run, B.ohne_discord
        B.TownBot.run = lambda self, *a_, **k_: gesehen.append("discord")

        def od(np_, api_, *a_, **k_):
            with urllib.request.urlopen("http://127.0.0.1:%d/" % port,
                                        timeout=5) as r_:
                gesehen.append(json.loads(r_.read().decode())["discord"])
            raise KeyboardInterrupt
        B.ohne_discord = od
        try:
            with contextlib.redirect_stdout(io.StringIO()) as aus:
                rc = B.main(["--ordner", o])
        finally:
            B.TownBot.run, B.ohne_discord = _run, _od
        check("ohne Token mit \"ohne_discord\": laeuft, fragt nichts, "
              "verbindet sich nicht", rc == 0 and gesehen == ["aus"]
              and "Ohne Discord" in aus.getvalue(), (rc, gesehen))
        _gp, B.getpass.getpass = B.getpass.getpass, lambda p="": ""
        import builtins
        ant = ["j", "", ""]
        _in, builtins.input = builtins.input, lambda p="": ant.pop(0)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                c = B.ersteinrichtung(os.path.join(TMP, "e.json"), {})
        finally:
            B.getpass.getpass, builtins.input = _gp, _in
        check("erster Start: Enter und j heisst ohne Discord",
              c.get("ohne_discord") is True and "token" not in c
              and c["port"] == 8091, c)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("%d Pruefung(en) FEHLGESCHLAGEN:" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
