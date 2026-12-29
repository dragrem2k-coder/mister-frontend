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

    # Build 407 (Bot 1.6): hinter Tailscale Funnel kommt alles von
    # 127.0.0.1 - gesperrt wird trotzdem nur, wer falsch klopft.
    check("echte_ip: direkt aus dem Netz - X-Forwarded-For egal",
          S.echte_ip("192.168.1.9", "1.2.3.4") == "192.168.1.9")
    check("echte_ip: vom eigenen Rechner - der letzte Eintrag zaehlt",
          S.echte_ip("127.0.0.1", "6.6.6.6, 5.6.7.8") == "5.6.7.8"
          and S.echte_ip("::1", " 2001:db8::1 ") == "2001:db8::1")
    check("echte_ip: ohne oder mit Unsinn - die Verbindung selbst",
          S.echte_ip("127.0.0.1", None) == "127.0.0.1"
          and S.echte_ip("127.0.0.1", "x, kaputt") == "127.0.0.1"
          and S.echte_ip("127.0.0.1", "") == "127.0.0.1"
          and S.echte_ip("kein-ip", "1.2.3.4") == "kein-ip")
    api_f = K.Api(K.Daten(os.path.join(TMP, "funnel.db")), "de")
    srv = S.TownServer(api_f, port=0, host="127.0.0.1")
    port = srv.start()
    basis = "http://127.0.0.1:%d" % port
    try:
        for _ in range(K.FEHLVERSUCHE_JE_MINUTE + 1):
            st_a = http("GET", "/api/tafel",
                        kopf={"X-Town-Schluessel": "f" * 30,
                              "X-Forwarded-For": "203.0.113.7"})[0]
        st_b = http("GET", "/api/tafel",
                    kopf={"X-Town-Schluessel": "f" * 30,
                          "X-Forwarded-For": "203.0.113.8"})[0]
        st_c = http("GET", "/api/tafel",
                    kopf={"X-Town-Schluessel": "f" * 30,
                          "X-Forwarded-For": "203.0.113.8, 203.0.113.7"})[0]
        check("hinter dem Funnel: der Falschklopfer gesperrt (429), ein "
              "anderer nicht (401)", st_a == 429 and st_b == 401, (st_a, st_b))
        check("vorangestellte Adresse hilft dem Gesperrten nicht",
              st_c == 429, st_c)
    finally:
        srv.stop()

    # -----------------------------------------------------------------
    print()
    print("Test 8: Town-Fenster, Kanal-Nachrichten, Freundesnachrichten "
          "(Build 405)")
    # -----------------------------------------------------------------
    import sqlite3
    altdb = os.path.join(TMP, "alt.db")
    roh_db = sqlite3.connect(altdb)
    roh_db.executescript("""CREATE TABLE spieler(id INTEGER PRIMARY KEY,
        discord_id TEXT UNIQUE, name TEXT, schluessel_hash TEXT UNIQUE,
        angelegt REAL); INSERT INTO spieler VALUES(1,'9','Alt','h',0);""")
    roh_db.commit()
    roh_db.close()
    d_alt = K.Daten(altdb)
    check("alte town.db (Bot 1.4): Spalten post/dm dazu, Vorgabe AUS, "
          "Spieler bleibt", d_alt.schalter(1) == (False, False)
          and d_alt.name_von(1) == "Alt")
    d_alt.db.close()
    uhr8 = [100000.0]
    d = K.Daten(":memory:")
    aus8 = queue.Queue(maxsize=50)
    api = K.Api(d, uhr=lambda: uhr8[0], ausgang=aus8)
    kA = d.anmelden(1, "Anna", 0)
    kB = d.anmelden(2, "@Bert", 0)
    kC = d.anmelden(3, "Carl", 0)
    iA, iB, iC = (d.spieler(k)[0] for k in (kA, kB, kC))

    def an8(m, pfad, daten=None, key=kA):
        return api.anfrage(m, pfad, {K.KOPF: key},
                           json.dumps(daten).encode() if daten is not None
                           else b"", "10.0.0.1")

    def leeren():
        return [aus8.get_nowait() for _ in range(aus8.qsize())]
    an8("POST", "/api/ereignis", {"art": "spielt", "spiel": "SMW",
                                  "system": "SNES"})
    an8("POST", "/api/ereignis", {"art": "erfolg", "spiel": "SMW",
                                  "titel": "Top", "punkte": 10})
    st, ant = an8("POST", "/api/nachricht", {"text": "  Hallo\n@everyone  "})
    leeren_1 = leeren()
    uhr8[0] += 1
    zu_schnell = an8("POST", "/api/nachricht", {"text": "noch mal"})[0]
    check("Kanal-Nachricht: in den Kanal (entschaerft), 3 s Abstand",
          st == 200 and leeren_1[-1] == "💬 **Anna**: Hallo @​everyone"
          and zu_schnell == 429, leeren_1)
    for i in range(12):
        uhr8[0] += 3.1
        st = an8("POST", "/api/nachricht", {"text": "n%d" % i})[0]
    check("hoechstens 10 Kanal-Nachrichten je Minute", st == 429)
    check("leer / nur Leerraum / zu lang", an8("POST", "/api/nachricht",
                                               {"text": "   "})[0] == 400
          and an8("POST", "/api/nachricht", {})[0] == 400)
    api.discord_nachricht("Dora", "aus <Discord>")
    api.discord_nachricht("Dora", "   ")
    v = an8("GET", "/api/verlauf")[1]["eintraege"]
    arten = [e["art"] for e in v]
    check("Verlauf: gespielt, Erfolg, Nachricht, Discord - aelteste zuerst, "
          "ohne Discord-Formatierung",
          arten[:3] == ["spielt", "erfolg", "nachricht"]
          and v[0]["text"] == "SMW (SNES)"
          and v[1]["text"] == "Top (+10) - SMW"
          and v[2]["text"] == "Hallo @everyone"
          and v[-1] == dict(v[-1], art="discord", name="Dora",
                            text="aus <Discord>")
          and arten.count("discord") == 1, v[:3])
    for i in range(K.VERLAUF_MAX + 20):
        d.verlauf_dazu("nachricht", "x", "t%d" % i, 1.0)
    check("Verlauf: hoechstens 300 gemerkt, 50 abgerufen",
          d._eins("SELECT COUNT(*) FROM verlauf")[0] == K.VERLAUF_MAX
          and len(d.verlauf()) == K.VERLAUF_ABRUF
          and d.verlauf()[-1]["text"] == "t%d" % (K.VERLAUF_MAX + 19))
    leeren()

    # Freundesnachrichten
    st = an8("POST", "/api/post_senden", {"an": iB, "text": "hi"})[0]
    check("Post mit Schalter AUS: 403", st == 403)
    for k in (kA, kB):
        an8("POST", "/api/einstellung", {"post": True}, key=k)
    check("Einstellung: dm nur mit post", an8(
        "POST", "/api/einstellung", {"post": False, "dm": True},
        key=kC)[1] == {"ok": True, "post": False, "dm": False})
    fr = an8("GET", "/api/spieler")[1]
    check("Spielerliste: nur wer Post AN hat, ohne mich",
          [f["name"] for f in fr["spieler"]] == ["@Bert"] and fr["post"])
    check("an Unbekannte / an mich / an Carl (Post AUS): 404",
          an8("POST", "/api/post_senden", {"an": 999, "text": "x"})[0] == 404
          and an8("POST", "/api/post_senden", {"an": iA, "text": "x"})[0]
          == 404
          and an8("POST", "/api/post_senden", {"an": iC, "text": "x"})[0]
          == 404
          and an8("POST", "/api/post_senden", {"an": "2", "text": "x"})[0]
          == 400
          and an8("POST", "/api/post_senden", {"an": True, "text": "x"})[0]
          == 400)
    st = an8("POST", "/api/post_senden", {"an": iB, "text": "Hallo *Bert*"})[0]
    pb = an8("GET", "/api/post", key=kB)[1]
    check("zugestellt, ungelesen, keine DM ohne Schalter",
          st == 200 and pb["neu"] == 1
          and pb["nachrichten"][0] == dict(pb["nachrichten"][0], von="Anna",
                                           von_id=iA, text="Hallo *Bert*",
                                           gelesen=False)
          and aus8.empty())
    check("Tafel zaehlt ungelesene Post", an8("GET", "/api/tafel",
                                              key=kB)[1]["post_neu"] == 1)
    an8("POST", "/api/einstellung", {"post": True, "dm": True}, key=kB)
    an8("POST", "/api/post_senden", {"an": iB, "text": "zwei"})
    dm = leeren()
    check("mit DM-Schalter: Direktnachricht an Berts Discord-Konto, "
          "entschaerft", len(dm) == 1 and dm[0][0] == "dm"
          and dm[0][1] == "2" and "**Anna** schreibt dir" in dm[0][2]
          and "zwei" in dm[0][2], dm)
    an8("POST", "/api/post_gelesen", {}, key=kB)
    check("gelesen", an8("GET", "/api/post", key=kB)[1]["neu"] == 0)
    mid = an8("GET", "/api/post", key=kB)[1]["nachrichten"][0]["id"]
    check("fremde Post loeschen geht nicht",
          an8("POST", "/api/post_loeschen", {"id": mid})[0] == 200
          and len(an8("GET", "/api/post", key=kB)[1]["nachrichten"]) == 2)
    an8("POST", "/api/post_loeschen", {"id": mid}, key=kB)
    check("eigene loeschen", len(an8("GET", "/api/post",
                                     key=kB)[1]["nachrichten"]) == 1)
    an8("POST", "/api/blockieren", {"id": iA}, key=kB)
    st = an8("POST", "/api/post_senden", {"an": iB, "text": "geblockt?"})[0]
    pb = an8("GET", "/api/post", key=kB)[1]
    check("blockiert: Absender sieht ok, nichts kommt an, alte Post weg",
          st == 200 and pb["nachrichten"] == [] and aus8.empty())
    fb_ = an8("GET", "/api/spieler", key=kB)[1]["spieler"]
    check("Blockierte stehen zum Freigeben in der Liste",
          [(f["name"], f["blockiert"]) for f in fb_] == [("Anna", True)])
    an8("POST", "/api/blockieren", {"id": iA, "blockiert": False}, key=kB)
    an8("POST", "/api/post_senden", {"an": iB, "text": "wieder da"})
    check("freigegeben: kommt wieder an",
          an8("GET", "/api/post", key=kB)[1]["neu"] == 1)
    check("sich selbst / Unbekannte blockieren: 404",
          an8("POST", "/api/blockieren", {"id": iA})[0] == 404
          and an8("POST", "/api/blockieren", {"id": 999})[0] == 404)
    for i in range(K.POST_JE_MINUTE + 1):
        st = an8("POST", "/api/post_senden", {"an": iB, "text": "s%d" % i})[0]
    check("hoechstens 10 Freundesnachrichten je Minute", st == 429)
    uhr8[0] += K.POST_TAGE * 86400 + 1
    check("nach 30 Tagen weg", an8("GET", "/api/post",
                                   key=kB)[1]["nachrichten"] == [])
    an8("POST", "/api/post_senden", {"an": iB, "text": "x"})
    an8("POST", "/api/post_loeschen", {"alle": True}, key=kB)
    check("alle loeschen", an8("GET", "/api/post", key=kB)[1]["neu"] == 0)
    an8("POST", "/api/post_senden", {"an": iB, "text": "x"})
    an8("POST", "/api/blockieren", {"id": iB}, key=kA)
    d.abmelden(1)
    check("abmelden: Post, Sperren und Verlauf der Person weg",
          d._eins("SELECT COUNT(*) FROM post")[0] == 0
          and d._eins("SELECT COUNT(*) FROM block")[0] == 0
          and not any(e["name"] == "Anna" for e in d.verlauf(500)))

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
                                       "netplay",       # Build 424 (2.0)
                                       "netplay-adresse",  # Build 426
                                       "quiz",          # Build 413 (1.8)
                                       "spiel", "town-adresse",
                                       # Build 477 (Bot 2.4)
                                       "town-anmeldung",
                                       "town-chat-loeschen",
                                       "town-einrichten",
                                       "town-entsperren",
                                       # Build 411 (Bot 1.7)
                                       "town-hits",
                                       # Build 477 (Bot 2.4)
                                       "town-netplay", "town-sperren",
                                       "town-spieler", "wer", "wertung"],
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
            # Build 407 (Bot 1.6): /town-adresse
            gespeichert = []
            bot.adresse_speichern = gespeichert.append
            ta = bot.tree.get_command("town-adresse")
            check("/town-adresse nur fuer Admins",
                  ta.default_permissions is not None
                  and ta.default_permissions.manage_guild)
            ia = Ia()
            await ta.callback(ia, adresse="")
            check("/town-adresse leer: zeigt die jetzige, aendert nichts",
                  "http://192.168.1.5:8091" in ia.response.gesendet[0][0]
                  and ia.response.gesendet[0][1] is True and not gespeichert)
            for falsch in ("https://x.ts.net/api", "ftp://x", "a b",
                           "https://x:70000"):
                ia = Ia()
                await ta.callback(ia, adresse=falsch)
                if "keine gültige" not in ia.response.gesendet[0][0]:
                    break
            check("/town-adresse ungueltig: abgewiesen, nichts gespeichert",
                  "keine gültige" in ia.response.gesendet[0][0]
                  and not gespeichert
                  and bot.adresse == "http://192.168.1.5:8091", falsch)
            ia = Ia()
            await ta.callback(ia, adresse=" https://mein-pc.xyz.ts.net/ ")
            check("/town-adresse gueltig: gesaeubert, gespeichert, privat",
                  gespeichert == ["https://mein-pc.xyz.ts.net"]
                  and bot.adresse == "https://mein-pc.xyz.ts.net"
                  and ia.response.gesendet[0][1] is True
                  and "Schlüssel bleibt" in ia.response.gesendet[0][0])
            ia = Ia()
            await bot.tree.get_command("anmelden").callback(ia, name="")
            schl2 = ia.response.gesendet[0][0].split("Schlüssel: `")[1] \
                .split("`")[0]
            check("/anmelden verschickt danach die neue Adresse",
                  "`https://mein-pc.xyz.ts.net`" in ia.response.gesendet[0][0]
                  and d.spieler(schl2) == (1, "Dragrem"))
            schl = schl2
            bot.adresse_auto = "http://192.168.1.5:8091"
            ia = Ia()
            await ta.callback(ia, adresse="AUTO")
            check("/town-adresse auto: zurueck aufs Heimnetz, Eintrag weg",
                  gespeichert[-1] == ""
                  and bot.adresse == "http://192.168.1.5:8091")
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
            # Build 405: Discord-Nachrichten ins Town-Fenster, DMs
            class Autor(object):
                def __init__(self, bot_=False, name="Sute"):
                    self.bot = bot_
                    self.display_name = name

            class Msg(object):
                def __init__(self, kanal_id, text, bot_=False, webhook=None,
                             anhang=()):
                    self.author = Autor(bot_)
                    self.webhook_id = webhook
                    self.channel = type("K", (), {"id": kanal_id})()
                    self.clean_content = text
                    self.attachments = list(anhang)
            vorher = len(d.verlauf(500))
            await bot.on_message(Msg(999, "Bin dabei!"))
            await bot.on_message(Msg(999, "vom Bot", bot_=True))
            await bot.on_message(Msg(999, "vom Webhook", webhook=5))
            await bot.on_message(Msg(123, "anderer Kanal"))
            await bot.on_message(Msg(999, "", anhang=[1]))
            neu_v = d.verlauf(500)[vorher:]
            check("Discord-Kanal ins Town-Fenster: nur Menschen, nur der "
                  "Town-Kanal", [(e["name"], e["text"]) for e in neu_v]
                  == [("Sute", "Bin dabei!"), ("Sute", "[Bild/Datei]")],
                  neu_v)
            bot.lesen = False
            await bot.on_message(Msg(999, "ohne Lesen"))
            check("ohne Message Content Intent: nichts",
                  len(d.verlauf(500)) == vorher + 2)
            gesendet_dm = []

            class Nutzer2(object):
                async def send(self, text):
                    gesendet_dm.append(text)

            async def hol(uid):
                gesendet_dm.append(uid)
                return Nutzer2()
            bot.fetch_user = hol
            api.ausgang.put(("dm", "4711", "geheim"))
            api.ausgang.put("kanal")
            B.asyncio.sleep = kein_schlaf
            try:
                await bot._ausgang_leeren()
            finally:
                B.asyncio.sleep = _schlaf
            check("Direktnachricht an den Empfaenger, Kanal-Meldung in den "
                  "Kanal", gesendet_dm == [4711, "geheim"]
                  and kanal.gesendet[-1] == "kanal")
            b2 = B.TownBot(d, api, "x", lesen=True)
            b3 = B.TownBot(d, api, "x", lesen=False)
            check("Message Content Intent nur, wenn gelesen wird",
                  b2.intents.message_content and not b3.intents.message_content
                  and b2.intents.guild_messages)
            await b2.close()
            await b3.close()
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

        # Build 477 (Bot 2.4): ohne Discord laeuft die Town weiter. Hier
        # wird das nur vermerkt und dann "Strg+C" gedrueckt.
        ohne = []

        def ohne_discord(np, api_, daten_, sprache, sekunden=None):
            ohne.append(sekunden)
            raise KeyboardInterrupt

        def start(argv, fehler=None):
            def run(self, token, **kw):
                gestartet.append(token)
                if fehler:
                    raise fehler
            B.TownBot.run = run
            _ohne, B.ohne_discord = B.ohne_discord, ohne_discord
            aus = io.StringIO()
            _env2 = os.environ.pop("DRAGEND_TOWN_TOKEN", None)
            try:
                with contextlib.redirect_stdout(aus):
                    rc_ = B.main(argv)
            finally:
                B.TownBot.run = _run
                B.ohne_discord = _ohne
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
        check("anderer Fehler beim Start: Meldung statt Absturz, ohne Token, "
              "die Town laeuft weiter und versucht es wieder",
              rc == 0 and "Fehler: ValueError" in aus and TOK not in aus
              and ohne == [B.DISCORD_PAUSE], (aus, ohne))
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port()),
                         "--adresse", "http://x:1"],
                        fehler=ConnectionError("weg"))
        check("kein Internet: Hinweis, neuer Versuch", rc == 0
              and "Internet" in aus and ohne[1:] == [B.DISCORD_PAUSE], aus)
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port()),
                         "--adresse", "http://x:1"],
                        fehler=discord.LoginFailure("nein"))
        check("falscher Token: Hinweis, ohne Discord weiter, kein zweiter "
              "Versuch", rc == 0 and "lehnt den Token ab" in aus
              and ohne[2:] == [None], (aus, ohne))
        # Build 407 (Bot 1.6)
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port())])
        check("ohne Adresse: Heimnetz, mit Hinweis auf Funnel und "
              "/town-adresse", rc == 0 and "nur MiSTer in deinem Heimnetz"
              in aus and "/town-adresse" in aus, aus)
        B.config_speichern(cfgp2, {"token": TOK, "port": 8091,
                                   "adresse": "https://x.ts.net/pfad"})
        rc, aus = start(["--ordner", ordner, "--port", str(freier_port())])
        check("ungueltige Adresse in town_bot.json: Hinweis, es gilt die "
              "automatische", rc == 0 and "ungueltig" in aus
              and "Town-Server fuer Dragend: http://" in aus, aus)
        B.config_speichern(cfgp2, {"token": TOK, "port": 8091,
                                   "adresse": "https://mein-pc.xyz.ts.net/"})
        gebaut = []
        _init = B.TownBot.__init__

        def init(self, *a_, **kw):
            gebaut.append(kw)
            _init(self, *a_, **kw)
        B.TownBot.__init__ = init
        try:
            rc, aus = start(["--ordner", ordner, "--port",
                             str(freier_port())])
        finally:
            B.TownBot.__init__ = _init
        check("gueltige Adresse: gesaeubert benutzt, kein Heimnetz-Hinweis",
              rc == 0 and "Town-Server fuer Dragend: "
              "https://mein-pc.xyz.ts.net\n" in aus
              and "Heimnetz" not in aus.split("Town-Server")[1]
              .split("Fenster offen")[0], aus)
        kw0 = gebaut[-1] if gebaut else {}
        kw0.get("adresse_speichern", lambda n: None)("https://neu.ts.net")
        nach = B.config_laden(cfgp2)
        kw0.get("adresse_speichern", lambda n: None)("")
        nach2 = B.config_laden(cfgp2)
        check("/town-adresse speichert in town_bot.json, Token bleibt",
              nach.get("adresse") == "https://neu.ts.net"
              and nach.get("token") == TOK and "adresse" not in nach2
              and nach2.get("token") == TOK, (nach, nach2))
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

# Build 407: die beiden Town-Anleitungen (docs/PDF_ERZEUGEN.md)
_DOCS = os.path.join(os.path.dirname(_BOT), "docs")
import re as _re
for _q, _pdf, _muss in (
        ("town_einrichtung_source.html", "Dragend_Town_Einrichtung.pdf",
         ("tailscale funnel --bg 8091", "/town-adresse", "Run workflow",
          "Message Content Intent", "Dragend_Town_Mitspieler.pdf")),
        ("town_mitspieler_source.html", "Dragend_Town_Mitspieler.pdf",
         ("/anmelden", "Verwaltung im Browser: AUS", "Town-Bot entfernen",
          "Nachrichten empfangen", "/abmelden",
          "kein verschlüsselter Messenger"))):
    with open(os.path.join(_DOCS, _q), encoding="utf-8") as _f:
        _h = _f.read()
    _fehlt = [m for m in _muss if m not in _h]
    _bilder = _re.findall(r'src="([^"]+)"', _h)
    _ohne = [b for b in _bilder if b.startswith("http")
             or not os.path.isfile(os.path.join(_DOCS, b))]
    _pdf_p = os.path.join(_DOCS, _pdf)
    # (Kein Vergleich der Dateizeiten: nach einem git clone sagen sie
    # nichts ueber die Reihenfolge.)
    _ok = (not _fehlt and _bilder and not _ohne and os.path.isfile(_pdf_p)
           and os.path.getsize(_pdf_p) > 50000)
    print(("  OK   " if _ok else "  FEHL ") + "Anleitung %s: Inhalt, Bilder "
          "vorhanden und lokal, PDF da" % _q,
          _fehlt, _ohne)
    if not _ok:
        fails.append("Anleitung " + _q)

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
