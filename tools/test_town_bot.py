#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Dragend Town Bot (Build 400) - town_bot/.

NUTZER: "Also Stufe 2 auch mit bot das will ich ausprobieren!" -
Live-Tafel in Discord, Bestenlisten & Befehle, Tafel am Fernseher; zum
Testen als .exe auf dem Windows-PC.

GEPRUEFT WIRD:
  1. Texte: gesaeubert, entschaerft (keine Erwaehnung), Dauer.
  2. Spieler: /anmelden gibt einen Schluessel, gespeichert wird nur
     sein Hash; ein neuer macht den alten ungueltig, die Statistik
     bleibt; /abmelden loescht alles.
  3. Tafel: nur wer "tafel" an hat, nicht "weg" und ein frisches
     Lebenszeichen; wer spielt, zuerst; "seit" bleibt, solange sich
     nichts aendert.
  4. Bestenlisten und Spielsuche (auch mit % und _ im Suchtext).
  5. Die Schnittstelle fuer Dragend: Schluessel noetig, Sperre nach
     Fehlversuchen, Bremse je Schluessel, Groesse, kaputte Daten.
  6. Der HTTP-Server wirklich ueber das Netz (localhost).
  7. Der Discord-Teil (wenn discord.py da ist): Befehle, /anmelden,
     die Tafel wird angelegt, angepinnt und nur bei Aenderung neu
     geschrieben, Meldungen gehen in den Kanal.

Ausfuehren:
    python3 tools/test_town_bot.py
"""
import asyncio
import json
import os
import queue
import shutil
import sys
import tempfile
import urllib.error
import urllib.request

# Build 401: unter Windows (GitHub-Bau der EXE) schreibt Python in die
# Ausgabe mit cp1252 - Emoji und das Nullbreite-Leerzeichen aus
# entschaerfen() gibt es dort nicht, und schon das Ausgeben einer
# bestandenen Pruefung brach ab. Also UTF-8, und was trotzdem nicht
# geht, wird ersetzt statt abzubrechen.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

_HERE = os.path.dirname(os.path.abspath(__file__))
_BOT = os.path.join(os.path.dirname(_HERE), "town_bot")
sys.path.insert(0, _BOT)

import town_kern as K                                 # noqa: E402
import town_server as S                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="townbot_")
try:
    # -----------------------------------------------------------------
    print("Test 1: Texte")
    # -----------------------------------------------------------------
    check("gesaeubert: Steuerzeichen weg, Leerraum eins, gekuerzt",
          K.saeubern("  a\tb\n\x00c  " + "x" * 200) == ("a b c " + "x" * 200)
          [:K.MAX_TEXT] and K.saeubern(None) == "" and K.saeubern(5) == "")
    e = K.entschaerfen("@everyone *f* <@1>")
    check("entschaerft: keine Erwaehnung, keine Formatierung",
          "@everyone" not in e and "\\*f\\*" in e and "<@\u200b1\\>" in e, e)
    check("Dauer", K.dauer(59) == "0 Min" and K.dauer(3700) == "1 Std 1 Min"
          and K.dauer(3700, "en") == "1h 1m")

    # -----------------------------------------------------------------
    print()
    print("Test 2: Spieler und Schluessel")
    # -----------------------------------------------------------------
    DB = os.path.join(TMP, "town.db")
    d = K.Daten(DB)
    s1 = d.anmelden(111, "Drag\nrem", 1000.0)
    check("Schluessel: 32 Zeichen, gueltige Form", len(s1) == 32
          and K.schluessel_form(s1))
    check("der Schluessel fuehrt zum Spieler", d.spieler(s1)[1] == "Drag rem")
    d.ereignis(d.spieler(s1)[0], "gespielt", 1000.0, "SMW", "SNES",
               sekunden=600)
    with open(DB, "rb") as f:
        roh = f.read()
    check("in der Datenbank steht nur der Hash",
          s1.encode() not in roh and K.schluessel_hash(s1).encode() in roh)
    s2 = d.anmelden(111, "Dragrem", 2000.0)
    check("neuer Schluessel: der alte gilt nicht mehr, Statistik bleibt",
          d.spieler(s1) is None and d.spieler(s2)[1] == "Dragrem"
          and d.bestenliste("spielzeit") == [("Dragrem", 600, 1)])
    check("falsche Form: gar nicht erst gesucht",
          d.spieler("") is None and d.spieler("x' OR 1=1 --") is None
          and d.spieler(None) is None)
    s3 = d.anmelden(222, "", 2000.0)
    check("ohne Namen: 'Spieler'", d.spieler(s3)[1] == "Spieler")
    check("abmelden: weg mit allen Daten",
          d.abmelden(111) and d.spieler(s2) is None
          and d.bestenliste("spielzeit") == [] and not d.abmelden(111)
          and d._eins("SELECT COUNT(*) FROM ereignisse")[0] == 0
          and d._eins("SELECT COUNT(*) FROM spieler")[0] == 1)

    # -----------------------------------------------------------------
    print()
    print("Test 3: die Tafel")
    # -----------------------------------------------------------------
    d = K.Daten(":memory:")
    ids = {}
    for n in ("Zoe", "anna", "Bert", "Carl", "Dora"):
        ids[n] = d.spieler(d.anmelden(n, n, 0))[0]
    d.status(ids["Zoe"], "spielt", "SMW", "SNES", True, 1000.0)
    d.status(ids["anna"], "menue", "", "", True, 1000.0)
    d.status(ids["Bert"], "spielt", "Zelda", "SNES", False, 1000.0)
    d.status(ids["Carl"], "weg", "", "", True, 1000.0)
    d.status(ids["Dora"], "menue", "", "", True, 1000.0 - K.ONLINE_SEK - 1)
    on = d.online(1000.0)
    check("nur Tafel AN, nicht weg, frisch; wer spielt, zuerst",
          [e["name"] for e in on] == ["Zoe", "anna"], on)
    d.status(ids["Zoe"], "spielt", "SMW", "SNES", True, 1100.0)
    seit1 = d.online(1100.0)[0]["seit"]
    d.status(ids["Zoe"], "spielt", "Tetris", "GB", True, 1200.0)
    seit2 = d.online(1200.0)[0]["seit"]
    check("'seit' bleibt beim selben Spiel, neu beim anderen",
          seit1 == 1000.0 and seit2 == 1200.0)
    d.status(ids["anna"], "spielt", "", "", True, 1200.0)
    text = K.tafel_text(d, 1200.0)
    check("Tafel-Text: Spiel mit Dauer, ohne Spiel 'am MiSTer'",
          "**Zoe** – Tetris (GB), seit 0 Min" in text
          and "**anna** – am MiSTer" in text and len(text) <= 2000, text)
    for i in range(60):
        sid = d.spieler(d.anmelden("x%d" % i, "N" * 32, 0))[0]
        d.status(sid, "spielt", "S" * 120, "Y" * 120, True, 1200.0)
    check("viele Spieler: hoechstens 2000 Zeichen",
          len(K.tafel_text(d, 1200.0)) <= 2000)

    # -----------------------------------------------------------------
    print()
    print("Test 4: Bestenlisten und Spielsuche")
    # -----------------------------------------------------------------
    d = K.Daten(":memory:")
    a = d.spieler(d.anmelden(1, "Anna", 0))[0]
    b = d.spieler(d.anmelden(2, "Bert", 0))[0]
    jetzt = 10 * K.WOCHE
    d.ereignis(a, "gespielt", jetzt - 100, "Super Mario World", "SNES",
               sekunden=3600)
    d.ereignis(b, "gespielt", jetzt - 100, "100% Mario_Hack", "SNES",
               sekunden=600)
    d.ereignis(b, "gespielt", jetzt - K.WOCHE - 5, "Zelda", "SNES",
               sekunden=9000)
    d.ereignis(a, "erfolg", jetzt - 50, "SMW", "", "Top", punkte=10)
    d.ereignis(a, "erfolg", jetzt - 40, "SMW", "", "Top2", punkte=5)
    d.ereignis(b, "erfolg", jetzt - 30, "SMW", "", "X", punkte=25)
    check("Spielzeit Woche: Anna vor Bert",
          d.bestenliste("spielzeit", jetzt - K.WOCHE)
          == [("Anna", 3600, 1), ("Bert", 600, 1)])
    check("Spielzeit gesamt: Bert (mit Zelda) vorn",
          d.bestenliste("spielzeit")[0] == ("Bert", 9600, 2))
    check("Erfolge: Punkte und Anzahl",
          d.bestenliste("erfolge") == [("Bert", 25, 1), ("Anna", 15, 2)])
    check("unbekannte Liste: leer", d.bestenliste("quatsch") == [])
    check("Suche gross/klein egal", [t[0] for t in d.spiel_suche("mario")]
          == ["Anna", "Bert"])
    check("% und _ im Suchtext sind Zeichen, kein Muster",
          [t[2] for t in d.spiel_suche("100%")] == ["100% Mario_Hack"]
          and [t[2] for t in d.spiel_suche("o_H")] == ["100% Mario_Hack"]
          and d.spiel_suche("%") == [t for t in d.spiel_suche("%")
                                     if "%" in t[2]]
          and d.spiel_suche("") == [])
    b_text = K.bestenliste_text(d, "erfolge", "woche", jetzt)
    check("Bestenliste als Text", "1. Bert – 25 Punkte (1 Erfolge)" in b_text
          and "diese Woche" in b_text, b_text)
    check("Spielsuche als Text, entschaerft",
          "\\_Hack" in K.spiel_text(d, "hack"))

    # -----------------------------------------------------------------
    print()
    print("Test 5: die Schnittstelle fuer Dragend")
    # -----------------------------------------------------------------
    uhr = [5000.0]
    d = K.Daten(":memory:")
    zeilen_fenster = []
    api = K.Api(d, uhr=lambda: uhr[0], ausgang=queue.Queue(maxsize=3),
                protokoll=zeilen_fenster.append)
    key = d.anmelden(1, "@Dragrem", 0)
    KO = {K.KOPF: key}

    def an(m, pfad, daten=None, kopf=KO, ip="1.2.3.4", roh=None):
        if roh is None:
            roh = json.dumps(daten).encode() if daten is not None else b""
        return api.anfrage(m, pfad, kopf, roh, ip)
    check("unbekannter Weg: 404", an("GET", "/api/geheim")[0] == 404
          and an("GET", "/api/hallo")[0] == 404)
    check("ohne Schluessel: 401", an("POST", "/api/hallo", {}, kopf={})[0]
          == 401)
    check("hallo: Name", an("POST", "/api/hallo", {})
          == (200, {"ok": True, "name": "@Dragrem", "version": K.VERSION}))
    for _ in range(K.FEHLVERSUCHE_JE_MINUTE):
        an("POST", "/api/hallo", {}, kopf={K.KOPF: "falsch" * 5}, ip="6.6.6.6")
    check("nach 10 Fehlversuchen: diese Adresse gesperrt, auch mit "
          "richtigem Schluessel", an("POST", "/api/hallo", {}, ip="6.6.6.6")[0]
          == 429)
    check("andere Adressen nicht", an("POST", "/api/hallo", {})[0] == 200)
    uhr[0] += 61
    check("nach einer Minute wieder frei",
          an("POST", "/api/hallo", {}, ip="6.6.6.6")[0] == 200)
    uhr[0] += 61
    stati = [an("POST", "/api/hallo", {})[0]
             for _ in range(K.ANFRAGEN_JE_MINUTE + 1)]
    check("Bremse je Schluessel: 60 je Minute",
          stati.count(200) == K.ANFRAGEN_JE_MINUTE and stati[-1] == 429)
    # Build 404: die Testnachricht steht im Kanal - aber trotz ~70 hallo
    # nur alle zwei Minuten einmal; das Fenster zeigt Verbindungen und
    # Abweisungen (je Adresse hoechstens einmal je Minute).
    hallos = [api.ausgang.get_nowait() for _ in range(api.ausgang.qsize())]
    check("hallo: Testnachricht im Kanal, entschaerft, nicht gespammt",
          hallos == ["👋 **@\u200bDragrem** ist mit der Dragend Town "
                     "verbunden."] * 2, hallos)
    check("Fenster: Verbindungen mit Absender",
          "Verbunden: @Dragrem (von 1.2.3.4)" in zeilen_fenster)
    abgew = [z for z in zeilen_fenster if z.startswith("Abgewiesen")]
    check("Fenster: Abweisung je Adresse hoechstens einmal je Minute",
          len(abgew) == 2 and "6.6.6.6" in abgew[1]
          and "/anmelden" in abgew[0], abgew)
    uhr[0] += 61
    check("zu gross: 413", an("POST", "/api/status",
                              roh=b"{" + b" " * K.MAX_KOERPER + b"}")[0] == 413)
    check("kein JSON / kein Objekt / falscher Zustand: 400",
          an("POST", "/api/status", roh=b"{kaputt")[0] == 400
          and an("POST", "/api/status", [1, 2])[0] == 400
          and an("POST", "/api/status", {"zustand": "fliegt"})[0] == 400
          and an("POST", "/api/status", roh=b"\xff\xfe")[0] == 400)
    an("POST", "/api/status", {"zustand": "menue", "spiel": "Geheim",
                               "tafel": True})
    check("Zustand 'menue': kein Spiel gespeichert",
          d.online(uhr[0])[0]["spiel"] == "")
    an("POST", "/api/status", {"zustand": "spielt", "spiel": "SMW",
                               "system": "SNES", "tafel": "ja"})
    check("tafel nur bei true", d.online(uhr[0]) == [])
    for falsch in ({"art": "quatsch", "spiel": "x"},
                   {"art": "spielt"},
                   {"art": "gespielt", "spiel": "x", "sekunden": 0},
                   {"art": "gespielt", "spiel": "x", "sekunden": True},
                   {"art": "gespielt", "spiel": "x", "sekunden": "60"},
                   {"art": "gespielt", "spiel": "x",
                    "sekunden": K.SEKUNDEN_MAX + 1},
                   {"art": "erfolg", "spiel": "x", "punkte": 5},
                   {"art": "erfolg", "spiel": "x", "titel": "t",
                    "punkte": K.PUNKTE_MAX + 1},
                   {"art": "erfolg", "spiel": "x", "titel": "t",
                    "punkte": False}):
        st = an("POST", "/api/ereignis", falsch)[0]
        if st != 400:
            break
    check("falsche Ereignisse: 400", st == 400, falsch)
    check("gespielt: gezaehlt, aber keine Meldung",
          an("POST", "/api/ereignis", {"art": "gespielt", "spiel": "SMW",
                                       "sekunden": 1800})[0] == 200
          and api.ausgang.empty()
          and d.bestenliste("spielzeit")[0][1] == 1800)
    an("POST", "/api/ereignis", {"art": "erfolg", "spiel": "@here",
                                 "titel": "*Top*", "punkte": 10})
    an("POST", "/api/ereignis", {"art": "netplay", "spiel": "SF2",
                                 "system": ""})
    an("POST", "/api/ereignis", {"art": "spielt", "spiel": "SMW",
                                 "system": "SNES"})
    an("POST", "/api/ereignis", {"art": "spielt", "spiel": "voll",
                                 "system": "x"})
    texte = [api.ausgang.get_nowait() for _ in range(api.ausgang.qsize())]
    check("Meldungen fuer Discord, entschaerft; volle Schlange verwirft",
          texte == ["🏆 **@​Dragrem**: \\*Top\\* (+10) – @​here",
                    "🤝 **@​Dragrem** sucht Mitspieler fürs Netplay: "
                    "SF2 (?)",
                    "🎮 **@​Dragrem** spielt SMW (SNES)"], texte)
    an("POST", "/api/status", {"zustand": "spielt", "spiel": "SMW",
                               "system": "SNES", "tafel": True})
    st, tafel = an("GET", "/api/tafel")
    check("Tafel fuer Dragend", st == 200
          and tafel["online"][0]["spiel"] == "SMW"
          and tafel["woche"] == [{"name": "@Dragrem", "sekunden": 1800}]
          and tafel["erfolge"] == [{"name": "@Dragrem", "punkte": 10,
                                    "anzahl": 1}], tafel)
    andere_key = d.anmelden(77, "Cirdan", 0)
    d.status(d.spieler(andere_key)[0], "menue", "", "", True, uhr[0])
    _st1, t_ich = an("GET", "/api/tafel")
    _st2, t_cirdan = an("GET", "/api/tafel", kopf={K.KOPF: andere_key})
    check("'andere': man selbst zaehlt nicht (Build 403)",
          t_ich["andere"] == 1 and t_cirdan["andere"] == 1
          and len(t_ich["online"]) == 2)

    # -----------------------------------------------------------------
    print()
    print("Test 6: der HTTP-Server")
    # -----------------------------------------------------------------
    srv = S.TownServer(api, port=0, host="127.0.0.1")
    port = srv.start()
    basis = "http://127.0.0.1:%d" % port

    def http(m, pfad, daten=None, kopf=None, roh=None):
        if roh is None and daten is not None:
            roh = json.dumps(daten).encode()
        r = urllib.request.Request(basis + pfad, data=roh, method=m,
                                   headers=kopf or {})
        try:
            with urllib.request.urlopen(r, timeout=5) as a:
                return a.status, json.loads(a.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
    try:
        check("Startseite ohne Schluessel: nur der Name",
              http("GET", "/")[1].get("dienst") == "Dragend Town Bot")
        check("Schluessel in der Kopfzeile (Gross/klein egal)",
              http("POST", "/api/hallo", {},
                   {"X-Town-Schluessel": key})[0] == 200
              and http("POST", "/api/hallo", {},
                       {"x-town-SCHLUESSEL": key})[0] == 200)
        check("ohne: 401", http("GET", "/api/tafel")[0] == 401)
        check("zu grosser Koerper: 413, ohne ihn zu lesen",
              http("POST", "/api/status", roh=b"x" * (K.MAX_KOERPER + 1),
                   kopf={"X-Town-Schluessel": key})[0] == 413)
        import socket
        import time as _time
        roh_s = socket.create_connection(("127.0.0.1", port), timeout=3)
        t0 = _time.monotonic()
        try:
            roh_s.sendall(b"POST /api/status HTTP/1.1\r\nHost: x\r\n"
                          b"X-Town-Schluessel: " + key.encode()
                          + b"\r\nContent-Length: 100000000\r\n\r\n")
            antwort = roh_s.recv(200)
        except socket.timeout:
            antwort = b""
        finally:
            roh_s.close()
        check("riesige Laenge angekuendigt: sofort 413, nichts gelesen",
              antwort.startswith(b"HTTP/1.0 413")
              and _time.monotonic() - t0 < 2.5, antwort[:40])
        check("Tafel ueber das Netz", http(
            "GET", "/api/tafel", kopf={"X-Town-Schluessel": key})[1]
            ["online"][0]["name"] == "@Dragrem")
    finally:
        srv.stop()
    check("Adresse im Heimnetz: eine IPv4-Adresse",
          S.lan_adresse().count(".") == 3)

    # -----------------------------------------------------------------
    print()
    print("Test 7: der Discord-Teil")
    # -----------------------------------------------------------------
    try:
        import discord
        import dragend_town_bot as B
    except ImportError:
        B = None
        print("  (discord.py fehlt hier - geprueft wird es beim Bau der EXE)")
    if B is not None:
        import subprocess
        # Build 401: Ausgabe nach cp1252 (wie unter Windows ohne
        # Konsolenfenster) - ein Servername mit Emoji darf den Bot nicht
        # beenden.
        probe = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r); import dragend_town_bot "
             "as B; B.ausgabe_sicher(); print('Server \U0001F3AE \u200b ok')"
             % _BOT], capture_output=True,
            env=dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0"))
        check("Ausgabe in cp1252: Emoji ersetzt statt Absturz",
              probe.returncode == 0 and b"ok" in probe.stdout,
              probe.stderr[-200:])
        d = K.Daten(":memory:")
        api = K.Api(d)

        class Antwort(object):
            def __init__(self):
                self.gesendet = []

            async def send_message(self, text, ephemeral=False):
                self.gesendet.append((text, ephemeral))

        class Nutzer(object):
            id = 4711
            display_name = "Dragrem"

        class Ia(object):
            def __init__(self):
                self.user = Nutzer()
                self.response = Antwort()
                self.channel_id = 999

        class Nachricht(object):
            zaehler = 100

            def __init__(self, text):
                Nachricht.zaehler += 1
                self.id = Nachricht.zaehler
                self.content = text
                self.gepinnt = False
                self.bearbeitet = 0

            async def edit(self, content):
                self.content = content
                self.bearbeitet += 1

            async def pin(self):
                self.gepinnt = True

        class Kanal(object):
            def __init__(self):
                self.nachrichten = {}
                self.gesendet = []

            async def send(self, text):
                n = Nachricht(text)
                self.nachrichten[n.id] = n
                self.gesendet.append(text)
                return n

            async def fetch_message(self, mid):
                if mid not in self.nachrichten:
                    raise discord.NotFound.__new__(discord.NotFound)
                return self.nachrichten[mid]

        async def ablauf():
            bot = B.TownBot(d, api, "http://192.168.1.5:8091")
            namen = sorted(c.name for c in bot.tree.get_commands())
            check("Befehle", namen == ["abmelden", "anmelden", "bestenliste",
                                       "spiel", "town-einrichten", "wer"],
                  namen)
            ein = bot.tree.get_command("town-einrichten")
            check("/town-einrichten nur fuer Admins",
                  ein.default_permissions is not None
                  and ein.default_permissions.manage_guild)
            check("keine Erwaehnungen", bot.allowed_mentions.everyone is False
                  and bot.allowed_mentions.users is False
                  and bot.allowed_mentions.roles is False)
            ia = Ia()
            await bot.tree.get_command("anmelden").callback(ia, name="")
            text, privat = ia.response.gesendet[0]
            schl = text.split("Schlüssel: `")[1].split("`")[0]
            check("/anmelden: nur fuer ihn, mit Adresse und Schluessel",
                  privat and "http://192.168.1.5:8091" in text
                  and d.spieler(schl) == (1, "Dragrem"))
            kanal = Kanal()

            async def k():
                return kanal
            bot._kanal = k
            ia = Ia()
            await bot.tree.get_command("town-einrichten").callback(ia)
            tafel = [n for n in kanal.nachrichten.values()]
            check("/town-einrichten: Kanal gemerkt, Tafel angelegt und "
                  "angepinnt", d.einstellung("kanal") == "999"
                  and len(tafel) == 1 and tafel[0].gepinnt
                  and d.einstellung("tafel") == str(tafel[0].id)
                  and ia.response.gesendet[0][1] is True)
            await bot._tafel_zeigen()
            check("nichts geaendert: nicht neu geschrieben",
                  tafel[0].bearbeitet == 0)
            d.status(1, "spielt", "SMW", "SNES", True, B.time.time())
            await bot._tafel_zeigen()
            check("geaendert: dieselbe Nachricht bearbeitet",
                  tafel[0].bearbeitet == 1 and "SMW" in tafel[0].content
                  and len(kanal.nachrichten) == 1)
            del kanal.nachrichten[tafel[0].id]
            await bot._tafel_zeigen(sofort=True)
            neu = list(kanal.nachrichten.values())
            check("Tafel geloescht: neu angelegt und gemerkt",
                  len(neu) == 1 and d.einstellung("tafel") == str(neu[0].id))
            api.ausgang.put("eins")
            api.ausgang.put("zwei")
            _schlaf = B.asyncio.sleep

            async def kein_schlaf(_s):
                return None
            B.asyncio.sleep = kein_schlaf
            try:
                await bot._ausgang_leeren()
            finally:
                B.asyncio.sleep = _schlaf
            check("Meldungen in den Kanal", kanal.gesendet[-2:]
                  == ["eins", "zwei"] and api.ausgang.empty())
            ia = Ia()
            await bot.tree.get_command("abmelden").callback(ia)
            check("/abmelden", d.spieler(schl) is None
                  and ia.response.gesendet[0][1] is True)
            await bot.close()
        asyncio.run(ablauf())

        cfgp = os.path.join(TMP, "cfg", B.CONFIG)
        os.makedirs(os.path.dirname(cfgp))
        B.config_speichern(cfgp, {"token": "t" * 60, "port": 8091})
        check("Einstellungen: speichern/laden, kaputt = leer",
              B.config_laden(cfgp)["port"] == 8091
              and B.config_laden(os.path.join(TMP, "fehlt")) == {}
              and not os.path.exists(cfgp + ".tmp"))
        _stdin = sys.stdin
        sys.stdin = None
        _env = os.environ.pop("DRAGEND_TOWN_TOKEN", None)
        try:
            rc = B.main(["--ordner", os.path.join(TMP, "leer")])
        finally:
            sys.stdin = _stdin
            if _env is not None:
                os.environ["DRAGEND_TOWN_TOKEN"] = _env
        check("ohne Token und ohne Fenster: Hinweis statt Warten", rc == 2)

        # Build 402: Foto vom ersten Start - "Forbidden control character
        # detected in headers": beim Einfuegen war ein Steuerzeichen in
        # den Token geraten.
        import contextlib
        import io
        import socket
        TOK = "M" * 24 + ".Gx1a2b." + "z_-9" * 8
        check("Token-Form: drei Teile mit Punkten",
              B.token_gueltig(TOK) and not B.token_gueltig("x" * 60)
              and not B.token_gueltig("\x16" + TOK)
              and not B.token_gueltig(None))
        check("Steuerzeichen, Leerraum, Anfuehrungszeichen raus",
              B.token_saeubern("\x16" + TOK + "\r\n") == TOK
              and B.token_saeubern(' "%s" ' % TOK) == TOK
              and B.token_saeubern(TOK[:10] + "\x00" + TOK[10:]) == TOK)

        def freier_port():
            so = socket.socket()
            so.bind(("127.0.0.1", 0))
            pt = so.getsockname()[1]
            so.close()
            return pt

        gestartet = []
        _run = B.TownBot.run

        def start(argv, fehler=None):
            def run(self, token, **kw):
                gestartet.append(token)
                if fehler:
                    raise fehler
            B.TownBot.run = run
            aus = io.StringIO()
            _env2 = os.environ.pop("DRAGEND_TOWN_TOKEN", None)
            try:
                with contextlib.redirect_stdout(aus):
                    rc_ = B.main(argv)
            finally:
                B.TownBot.run = _run
                if _env2 is not None:
                    os.environ["DRAGEND_TOWN_TOKEN"] = _env2
            return rc_, aus.getvalue()

        ordner = os.path.join(TMP, "schmutzig")
        os.makedirs(ordner)
        cfgp2 = os.path.join(ordner, B.CONFIG)
        B.config_speichern(cfgp2, {"token": "\x16" + TOK, "port": 8091})
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port()),
                         "--adresse", "http://x:1"])
        check("gespeicherter Token mit Steuerzeichen: gereinigt benutzt und "
              "zurueckgeschrieben", rc == 0 and gestartet[-1] == TOK
              and B.config_laden(cfgp2)["token"] == TOK
              and "bereinigt" in aus and TOK not in aus, aus)
        B.config_speichern(cfgp2, {"token": "kaputt", "port": 8091})
        _stdin = sys.stdin
        sys.stdin = None
        try:
            n = len(gestartet)
            rc, aus = start(["--ordner", ordner, "--port",
                             str(freier_port())])
        finally:
            sys.stdin = _stdin
        check("ungueltiger Token ohne Fenster: Hinweis, kein Start",
              rc == 2 and len(gestartet) == n and "neu eingeben" in aus, aus)
        B.config_speichern(cfgp2, {"token": TOK, "port": 8091})
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port()),
                         "--adresse", "http://x:1"],
                        fehler=ValueError("kaputt: %s" % TOK))
        check("anderer Fehler beim Start: Meldung statt Absturz, ohne Token",
              rc == 1 and "Fehler: ValueError" in aus and TOK not in aus, aus)
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port()),
                         "--adresse", "http://x:1"],
                        fehler=ConnectionError("weg"))
        check("kein Internet: Hinweis", rc == 1 and "Internet" in aus, aus)
        eingaben = ["\x16falsch", "\x16" + TOK + "\r"]
        _gp = B.getpass.getpass
        B.getpass.getpass = lambda prompt="": eingaben.pop(0)
        import builtins
        _binput = builtins.input
        builtins.input = lambda prompt="": ""
        aus = io.StringIO()
        try:
            with contextlib.redirect_stdout(aus):
                neu_cfg = B.ersteinrichtung(os.path.join(ordner, "e.json"), {})
        finally:
            B.getpass.getpass = _gp
            builtins.input = _binput
        check("Ersteinrichtung: falscher Token abgewiesen, gereinigter "
              "gespeichert, Vorgaben fuer Port/Adresse",
              neu_cfg["token"] == TOK and eingaben == []
              and "kein Bot-Token" in aus.getvalue()
              and neu_cfg["port"] == 8091 and neu_cfg["adresse"] == ""
              and B.config_laden(os.path.join(ordner, "e.json"))["token"]
              == TOK and TOK not in aus.getvalue())
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# Kein Token und keine Webhook-Adresse im Bot-Ordner
for n in os.listdir(_BOT):
    if n.endswith(".py"):
        with open(os.path.join(_BOT, n), encoding="utf-8") as f:
            q = f.read()
        if "discord.com/api/webhooks/1" in q or ".json\"" in q and "token\": \"" in q:
            fails.append("Geheimnis in " + n)

print()
if fails:
    print("FEHLGESCHLAGEN (%d):" % len(fails))
    for f_ in fails:
        print("  -", f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
