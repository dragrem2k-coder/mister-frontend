#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Town am PC - pc_tools/dragend_town_pc.py.

NUTZER: "kannst du mir zu dragend town ein kleines pc tool erstellen das
ich am pc sehe wer gerade online ist und was macht ?"

GEPRUEFT WIRD:
  1. Einstellungen: Adresse, Schluessel, eine kopierte town.json; fremde
     Geheimnisse daraus bleiben nicht liegen.
  2. Gegen den ECHTEN Town-Bot (town_kern, town_server auf localhost): wer
     da ist, was er macht, seit wann, Raeume, Verlauf. Das Programm liest
     nur: Der Bot bekommt keine Meldung und schreibt nichts in den Kanal.
  3. Fehler: falscher Schluessel, Bremse, kein Netz, kein Town-Bot,
     Unsinn, Umleitung (der Schluessel geht nicht mit).
  4. Der Abfrager: Takt, Schluss nach einem abgelehnten Schluessel, eine
     alte Antwort gilt nach dem Wechsel nicht mehr.
  5. Texte: Dauer, Uhrzeit, wer neu dazukommt, die gemerkte Lage.
  6. Das Fenster (mit tkinter und Bildschirm).

Ausfuehren:
    python3 tools/test_town_pc.py
"""
import json
import os
import queue
import re
import shutil
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

_WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _o in ("town_bot", "pc_tools"):
    sys.path.insert(0, os.path.join(_WURZEL, _o))

import dragend_town_pc as P                           # noqa: E402
import town_kern as K                                 # noqa: E402
import town_server as S                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def fehler_von(*a):
    try:
        P.abfragen(*a)
    except P.Fehler as e:
        return e.art
    return None


GEHEIM = "abcdefghijklmnopqrstuvwxyz012345"
TMP = tempfile.mkdtemp(prefix="townpc_")
try:
    print("Test 1: Einstellungen")
    check("Adresse wie in Dragend",
          P.server_saeubern(" 192.168.178.30:8091 ")
          == "http://192.168.178.30:8091"
          and P.server_saeubern("https://a.b.ts.net/") == "https://a.b.ts.net"
          and not any(P.server_saeubern(x) for x in (
              "", None, 5, "ftp://a", "http://a/pfad", "a:0", "a:99999",
              "http://a@b", "a b")))
    sys.path.insert(0, os.path.join(_WURZEL, "frontend"))
    from fe import town as T                          # noqa: E402
    check("dieselben Regeln wie fe/town.py",
          P._SERVER.pattern == T._SERVER.pattern
          and P._SCHLUESSEL.pattern == T._SCHLUESSEL.pattern
          and P.KOPF == T.BOT_KOPF and P.KOPF.lower() == K.KOPF)
    pfad = os.path.join(TMP, "neu", "town.json")
    leer = P.einstellungen_lesen(pfad)
    check("ohne Datei: leer und nicht fertig", not P.fertig(leer)
          and leer == {"server": "", "schluessel": "", "vorn": False,
                       "melden": False, "lage": ""})
    kopie = os.path.join(TMP, "town.json")
    d = T.vorgaben()
    d.update(server="http://10.0.0.5:8091", schluessel=GEHEIM,
             name="Drag", post=True,
             webhook="https://discord.com/api/%s/12345/" % "webhooks"
             + "w" * 40)
    T.speichern(d, kopie)
    k = P.einstellungen_lesen(kopie)
    check("die town.json des MiSTer geht direkt", P.fertig(k)
          and k["server"] == d["server"] and k["schluessel"] == GEHEIM)
    check("geschrieben wird nur das Eigene, der Webhook ist weg",
          P.einstellungen_schreiben(k, kopie)
          and "webhook" not in open(kopie, encoding="utf-8").read()
          and P.einstellungen_lesen(kopie) == k
          and not os.path.exists(kopie + ".tmp"))
    for unsinn in ("[]", "{", '{"server": 5, "schluessel": ["x"], '
                              '"vorn": 1, "lage": "quer"}'):
        with open(kopie, "w", encoding="utf-8") as f:
            f.write(unsinn)
        check("kaputte Datei: Vorgaben %s" % unsinn[:12],
              P.einstellungen_lesen(kopie) == leer)
    with open(os.path.join(TMP, "datei"), "w") as f:
        f.write("x")
    check("nicht schreibbar: False statt Absturz",
          P.einstellungen_schreiben(k, os.path.join(TMP, "datei", "x.json"))
          is False)

    print()
    print("Test 2: gegen den echten Town-Bot")
    uhr = [time.time()]
    db = K.Daten(os.path.join(TMP, "town.db"))
    s1 = db.anmelden(1, "Anna", uhr[0])
    s2 = db.anmelden(2, "Bert", uhr[0])
    s3 = db.anmelden(3, "Cleo", uhr[0])
    api = K.Api(db, uhr=lambda: uhr[0], ausgang=queue.Queue())
    api.netplay_raeume = lambda: [
        {"host": "Anna", "spiel": "Contra", "system": "NES",
         "zustand": "waiting"},
        {"host": "X", "spiel": "Voll", "system": "NES", "zustand": "playing"}]
    server = S.TownServer(api, port=0, host="127.0.0.1")
    url = "http://127.0.0.1:%d" % server.start()

    def vom_mister(s, pfad_, daten):
        ok, _st, _a = T.bot_anfrage(url, s, pfad_, daten, timeout=5)
        return ok
    ok = vom_mister(s1, "/api/status", {
        "zustand": "spielt", "tafel": True, "spiel": "Super Metroid",
        "system": "SNES"})
    ok &= vom_mister(s2, "/api/status", {"zustand": "menue", "tafel": True})
    ok &= vom_mister(s3, "/api/status", {"zustand": "spielt", "tafel": True})
    ok &= vom_mister(s1, "/api/ereignis", {
        "art": "erfolg", "spiel": "Super Metroid", "titel": "Landing",
        "punkte": 5})
    ok &= vom_mister(s2, "/api/ereignis", {
        "art": "netplay", "spiel": "Contra", "system": "NES"})
    check("Vorbereitung: der MiSTer meldet", ok)
    uhr[0] += 125
    vor = [db._alle("SELECT * FROM %s" % t) for t in
           ("status", "verlauf", "ereignisse", "post", "spieler")]
    n = api.ausgang.qsize()
    st = P.abfragen(url, s2)
    check("wer da ist und was er macht, Spielende zuerst",
          [(e["name"], e["spielt"], e["spiel"], e["system"], e["sekunden"])
           for e in st["online"]]
          == [("Anna", True, "Super Metroid", "SNES", 125),
              ("Cleo", True, "", "", 125), ("Bert", False, "", "", 125)],
          st["online"])
    check("nur der wartende Raum", st["raeume"] == [
        {"host": "Anna", "spiel": "Contra", "system": "NES"}])
    check("Verlauf: das Neueste zuerst",
          [(e["art"], e["name"]) for e in st["verlauf"]]
          == [("netplay", "Bert"), ("erfolg", "Anna")])
    check("das Programm liest nur: Datenbank und Kanal unveraendert",
          vor == [db._alle("SELECT * FROM %s" % t) for t in
                  ("status", "verlauf", "ereignisse", "post", "spieler")]
          and api.ausgang.qsize() == n)
    quelle = open(os.path.join(_WURZEL, "pc_tools", "dragend_town_pc.py"),
                  encoding="utf-8").read()
    check("es fragt nur Tafel und Verlauf, dazu die Nachricht (1.1)",
          set(re.findall(r'"(/api/\w+)"', quelle))
          == {"/api/tafel", "/api/verlauf", "/api/nachricht"}
          and quelle.count("data=") == 1)
    # gesendet wird nur auf Knopfdruck oder Eingabetaste
    check("Nachrichten nie von allein", quelle.count("self.sender(") == 1
          and quelle.count("self.schicken") == 2
          and quelle.count("senden(") == 1)
    check("im Takt bleibt es weit unter der Bremse des Bots",
          2 * 60 / P.TAKT <= K.ANFRAGEN_JE_MINUTE / 4
          and P.VERALTET == K.ONLINE_SEK)
    uhr[0] += 100
    check("nach drei Minuten ohne Lebenszeichen: niemand mehr",
          P.abfragen(url, s2)["online"] == [])

    print()
    print("Test 3: Fehler")
    check("falscher Schluessel", fehler_von(url, GEHEIM) == "schluessel")
    api.je_schluessel = K.Ratenbremse(1)
    P.holen(url, s1, "/api/tafel")
    check("Bremse", fehler_von(url, s1) == "bremse")
    server.stop()
    check("niemand antwortet", fehler_von(url, s1) == "netz")

    gesehen = []
    antwort = [200, b"{}", {}]

    class Falsch(BaseHTTPRequestHandler):
        def do_GET(self):
            gesehen.append((self.path, self.headers.get(P.KOPF)))
            self.send_response(antwort[0])
            for kk, v in antwort[2].items():
                self.send_header(kk, v)
            self.send_header("Content-Length", str(len(antwort[1])))
            self.end_headers()
            try:
                self.wfile.write(antwort[1])
            except OSError:
                pass

        def log_message(self, *a):
            pass
    falsch = HTTPServer(("127.0.0.1", 0), Falsch)
    threading.Thread(target=falsch.serve_forever, daemon=True).start()
    furl = "http://127.0.0.1:%d" % falsch.server_address[1]
    for name, a, soll in (
            ("leeres JSON", [200, b"{}", {}], "antwort"),
            ("eine Webseite", [200, b"<html>", {}], "antwort"),
            ("eine Liste", [200, b"[]", {}], "antwort"),
            ("zu gross", [200, b'{"online": []}'
                          + b" " * P.ANTWORT_MAX, {}], "antwort"),
            ("tief verschachtelt", [200, b"[" * 200000, {}], "antwort"),
            ("404", [404, b"{}", {}], "antwort"),
            ("502 vom Vorschalter", [502, b"", {}], "netz")):
        antwort[:] = a
        check("%s: %s" % (name, soll), fehler_von(furl, GEHEIM) == soll)
    del gesehen[:]
    antwort[:] = [302, b"", {"Location": furl + "/woanders"}]
    check("Umleitung: nicht gefolgt, der Schluessel geht nicht mit",
          fehler_von(furl, GEHEIM) == "antwort"
          and [g[0] for g in gesehen] == ["/api/tafel"], len(gesehen))
    falsch.shutdown()
    st = P.stand_bauen(
        {"online": [5, {"name": ""}, {"name": "A\nB\x07" + "x" * 99,
                                      "zustand": "spielt", "spiel": 7,
                                      "sekunden": "viel"}]
         + [{"name": "N%d" % i} for i in range(99)],
         "netplay": None}, {"eintraege": [
             {"name": "Z", "zeit": 1e30, "text": None}, None]})
    check("Unsinn in den Feldern: gesaeubert und gekuerzt",
          st["online"][0]["name"] == ("A B" + "x" * 99)[:32]
          and st["online"][0]["spiel"] == ""
          and st["online"][0]["sekunden"] == 0
          and len(st["online"]) == P.ONLINE_MAX and st["raeume"] == []
          and st["verlauf"] == [{"zeit": 0, "art": "", "name": "Z",
                                 "text": ""}], st["verlauf"])

    print()
    print("Test 4: der Abfrager")

    def warten(bis, sek=5.0):
        ende = time.monotonic() + sek
        while time.monotonic() < ende:
            if bis():
                return True
            time.sleep(0.01)
        return False
    alt = P.TAKT, P.TAKT_FEHLER, P.TAKT_BREMSE
    rufe = []
    was = [{"a": 1}]

    def hol(*ziel):
        rufe.append(ziel)
        if isinstance(was[0], Exception):
            raise was[0]
        return was[0]
    P.TAKT, P.TAKT_FEHLER, P.TAKT_BREMSE = 0.03, 0.03, 30.0
    a = P.Abfrager(hol)
    time.sleep(0.1)
    check("ohne Zugang fragt er nicht", rufe == [])
    nr = a.verbinden("s", "k")
    check("sofort und dann im Takt", warten(lambda: len(rufe) >= 3)
          and rufe[0] == ("s", "k") and a.raus.get() == (nr, "stand",
                                                         {"a": 1}))
    was[0] = P.Fehler("netz")
    n = len(rufe)
    check("kein Netz: er versucht es weiter",
          warten(lambda: len(rufe) >= n + 3))
    was[0] = RuntimeError("x")
    n = len(rufe)
    check("ein unerwarteter Fehler beendet den Faden nicht",
          warten(lambda: len(rufe) >= n + 3))
    was[0] = P.Fehler("schluessel")
    warten(lambda: a._ziel is None)
    n = len(rufe)
    time.sleep(0.3)
    check("Schluessel abgelehnt: keine weitere Anfrage", len(rufe) == n
          and a._ziel is None)
    was[0] = P.Fehler("bremse")
    a.verbinden("s2", "k")
    warten(lambda: len(rufe) > n)
    n = len(rufe)
    time.sleep(0.3)
    check("Bremse: er wartet lange", len(rufe) == n)
    was[0] = {"b": 2}
    nr2 = a.verbinden("s3", "k")
    check("neue Adresse: sofort, auch aus der Pause heraus",
          warten(lambda: rufe[-1][0] == "s3") and nr2 > nr)
    # eine langsame Antwort der alten Adresse traegt die alte Nummer
    halt = threading.Event()

    def langsam(s, _k):
        if s == "alt":
            halt.wait(5)
        return {"von": s}
    b = P.Abfrager(langsam)
    n1 = b.verbinden("alt", "k")
    time.sleep(0.1)
    n2 = b.verbinden("neu", "k")
    halt.set()
    check("die alte Antwort ist an der Nummer zu erkennen",
          b.raus.get(timeout=5) == (n1, "stand", {"von": "alt"})
          and b.raus.get(timeout=5) == (n2, "stand", {"von": "neu"}))
    P.TAKT, P.TAKT_FEHLER, P.TAKT_BREMSE = alt
    a.verbinden("ruhe", "k")
    b.verbinden("ruhe", "k")

    print()
    print("Test 5: Texte")
    de, en = P.TEXTE["de"], P.TEXTE["en"]
    check("beide Sprachen haben dieselben Texte und Platzhalter",
          set(de) == set(en) and all(
              re.findall("%.", de[x]) == re.findall("%.", en[x]) for x in de))
    check("Dauer", [P.seit(x, de) for x in (0, 59, 60, 3599, 3600, 7500)]
          == ["gerade eben", "gerade eben", "seit 1 Min.", "seit 59 Min.",
              "seit 1 Std. 0 Min.", "seit 2 Std. 5 Min."])
    j = time.mktime((2026, 12, 27, 14, 32, 0, 0, 0, -1))
    check("Uhrzeit, an anderen Tagen mit Datum",
          P.uhrzeit(j, j) == "14:32"
          and P.uhrzeit(j - 86400, j) == "26.12. 14:32"
          and P.uhrzeit(1e30, j) == "")
    check("alle Arten des Bots haben einen Text",
          all("e_" + x in de for x in ("spielt", "erfolg", "netplay",
                                       "wertung", "quiz"))
          and P.ereignis_text({"art": "discord", "text": "50 % %s"}, de)
          == "50 % %s"
          and P.ereignis_text({"art": "erfolg", "text": "100 %"}, de)
          == "Erfolg: 100 %")
    an = P.Ankunft()
    check("neu dazu: der erste Stand meldet niemanden, kurz weg auch nicht",
          an.neu(["A"], 0) == [] and an.neu(["A", "B"], 15) == ["B"]
          and an.neu(["A"], 30) == [] and an.neu(["A", "B"], 300) == []
          and an.neu(["A"], 310) == []
          and an.neu(["A", "B"], 300 + P.WIEDER_DA + 1) == ["B"])
    an = P.Ankunft()
    check("war anfangs niemand da, wird der erste gemeldet",
          an.neu([], 0) == [] and an.neu(["A"], 15) == ["A"])
    g = (0, 0, 1920, 1080)
    check("die Lage gilt nur auf dem Schirm",
          P.lage_pruefen("400x600+100+50", g) == "400x600+100+50"
          and P.lage_pruefen("400x600+-1900+50", (-1920, 0, 1920, 1080))
          and not any(P.lage_pruefen(x, g) for x in (
              "", None, "400x600+2500+50", "400x600+100+1070",
              "400x600+-390+50", "400x600+100+-600", "20x20+5+5")))
    bat = open(os.path.join(_WURZEL, "pc_tools", "bauen_town.bat"),
               encoding="utf-8").read()
    check("bauen_town.bat baut dieses Programm mit Symbol",
          all(x in bat for x in ("dragend_town_pc.py", "--windowed",
                                 "--name Dragend-Town ", "dragend.png;.",
                                 "dragend.ico;.")))
    start = open(os.path.join(_WURZEL, "pc_tools", "starten_town.bat"),
                 encoding="utf-8").read()
    check("beide Dateien gehen mit py und mit python",
          "py --version" in start and "pythonw dragend_town_pc.py" in start
          and 'set "PY=py"' in bat and 'set "PY=python"' in bat
          and "\npython " not in bat)

    print()
    print("Test 6: das Fenster")
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:                               # noqa: BLE001
        root = None
        print("  (uebersprungen: %s)" % e)
    if root:
        class Attrappe(object):
            def __init__(self):
                self.raus, self.nummer, self.ziele = queue.Queue(), 0, []

            def verbinden(self, *z):
                self.nummer += 1
                self.ziele.append(z)
                return self.nummer

        def texte(w):
            raus = [w.cget("text")] if w.winfo_class() in (
                "Label", "Button", "Checkbutton") else []
            for kind in w.winfo_children():
                raus += texte(kind)
            return raus
        pfad = os.path.join(TMP, "fenster", "town.json")
        ab = Attrappe()
        app = P.App(root, "de", pfad, ab)
        root.update()
        check("erster Start: die Einstellungen, keine Anfrage, keine Datei",
              app.einst and ab.ziele == [] and not os.path.exists(pfad)
              and de["abbrechen"] not in texte(root))
        root.geometry("%dx%d" % root.minsize())
        root.update()
        k = [w for w in app.einst.winfo_children()[0].winfo_children()][0]
        haken = [w for w in app.einst.winfo_children()
                 if w.winfo_class() == "Checkbutton"]
        check("Speichern und Haken sind auch im kleinsten Fenster zu sehen",
              k.cget("text") == de["speichern"] and len(haken) == 2
              and haken[-1].winfo_height() > 10
              and haken[-1].winfo_rooty() + haken[-1].winfo_height()
              <= k.winfo_rooty()
              and k.winfo_rooty() + k.winfo_height()
              <= root.winfo_rooty() + root.winfo_height())
        app.f_server.insert(0, "http://x/y")
        check("falsche Adresse wird erklaert", not app.speichern()
              and app.ein_fehler.cget("text") == de["x_adresse"])
        app.f_server.delete(0, "end")
        app.f_server.insert(0, "10.0.0.5:8091")
        check("fehlender Schluessel wird erklaert", not app.speichern()
              and app.ein_fehler.cget("text") == de["x_schluessel"])
        check("eine Datei ohne Zugang wird erklaert",
              not app.datei_uebernehmen(kopie)
              and app.ein_fehler.cget("text") == de["x_datei"])
        T.speichern(d, kopie)
        check("town.json uebernehmen: gespeichert und verbunden",
              app.datei_uebernehmen(kopie) and app.einst is None
              and ab.ziele == [("http://10.0.0.5:8091", GEHEIM)]
              and "webhook" not in open(pfad, encoding="utf-8").read())
        st = {"online": [
            {"name": "Anna", "spielt": True, "spiel": "Super Metroid",
             "system": "SNES", "sekunden": 125},
            {"name": "Cleo", "spielt": True, "spiel": "", "system": "",
             "sekunden": 5},
            {"name": "Bert", "spielt": False, "spiel": "", "system": "",
             "sekunden": 4000}],
            "raeume": [{"host": "Anna", "spiel": "Contra", "system": "NES"}],
            "verlauf": [{"zeit": time.time(), "art": "erfolg",
                         "name": "Anna", "text": "Landing (+5)"}]}
        ab.raus.put((ab.nummer - 1, "fehler", "netz"))
        root.after_cancel(app.uhr)
        app.takt()
        check("eine Antwort der alten Verbindung zaehlt nicht",
              app.fehler is None and app.lage.cget("text") == de["verbinde"])

        def takt():
            root.after_cancel(app.uhr)
            app.takt()
            root.update()
            return texte(root)
        ab.raus.put((ab.nummer, "stand", st))
        x = takt()
        check("wer, was, seit wann, Raum und Verlauf stehen da",
              all(y in x for y in (
                  "Anna", "Super Metroid · SNES", "seit 2 Min.", "Cleo",
                  de["spielt_still"], "gerade eben", "Bert", de["menue"],
                  "seit 1 Std. 6 Min.", "Contra · NES",
                  "Erfolg: Landing (+5)")), x)
        check("Anzahl oben und im Titel",
              app.lage.cget("text") == "● 3 online"
              and root.title() == "(3) Dragend-Town")
        vorher = app.innen.winfo_children()[0]
        ab.raus.put((ab.nummer, "stand", st))
        takt()
        check("nichts Neues: nichts neu gezeichnet",
              app.innen.winfo_children()[0] is vorher)
        app.stand_um -= 60
        check("die Dauer laeuft weiter", "seit 3 Min." in takt())
        ab.raus.put((ab.nummer, "fehler", "netz"))
        x = takt()
        check("kein Netz: Hinweis mit Uhrzeit, die Liste bleibt vorerst",
              de["f_netz"] in app.lage.cget("text")
              and app.stand_uhr in app.lage.cget("text") and "Anna" in x)
        app.stand_um -= P.VERALTET
        x = takt()
        check("nach drei Minuten: keine alte Liste mehr", "Anna" not in x
              and root.title() == "Dragend-Town"
              and app.lage.cget("text") == de["f_netz"])
        ab.raus.put((ab.nummer, "stand", dict(st, online=[], raeume=[],
                                              verlauf=[])))
        x = takt()
        check("niemand da", de["niemand"] in x and de["nichts"] in x
              and de["raeume"].upper() not in x)
        ab.raus.put((ab.nummer, "stand", dict(st, online=st["online"] + [
            dict(st["online"][0], name="Emil")])))
        check("ab Werk kein Hinweis, auch wenn jemand kommt",
              "Emil" in takt() and app.zettel is None)
        app.einstellungen()
        root.update()
        check("der Schluessel steht nirgends",
              app.f_schluessel.get() == "" and GEHEIM not in "".join(
                  texte(root)) and app.f_schluessel.cget("show") == "•")
        app.v_melden.set(True)
        app.v_vorn.set(True)
        check("nur Haken geaendert: gemerkt, keine neue Verbindung",
              app.speichern() and len(ab.ziele) == 1
              and P.einstellungen_lesen(pfad)["melden"]
              and P.einstellungen_lesen(pfad)["schluessel"] == GEHEIM
              and root.attributes("-topmost"))
        ab.raus.put((ab.nummer, "stand", dict(st, online=st["online"] + [
            dict(st["online"][0], name="Dora")])))
        takt()
        x = texte(app.zettel) if app.zettel else []
        check("jemand kommt: der Zettel nennt nur ihn",
              x == ["Dora ist da", "Super Metroid · SNES"], x)
        app._zettel_weg()
        ab.raus.put((ab.nummer, "fehler", "schluessel"))
        x = takt()
        check("Schluessel abgelehnt: keine Liste, klare Meldung",
              app.lage.cget("text") == de["f_schluessel"]
              and "Anna" not in x)
        app.einstellungen()
        check("noch einmal speichern verbindet neu", app.speichern()
              and len(ab.ziele) == 2 and app.fehler is None)
        post = []
        app.sender = lambda server, schl, text: (
            post.append(text), "bremse" if len(post) == 1 else "ok")[1]

        def senden(text):
            app.s_text.set(text)
            app.schicken()
            app._geschickt(app.gesendet.get(timeout=5))
            return app.s_text.get()
        check("nicht angekommen: der Text bleibt stehen",
              senden("Hallo  Town") == "Hallo  Town"
              and app.s_info.cget("text") == de["s_bremse"])
        check("angekommen: die Zeile ist wieder leer",
              senden("Hallo  Town") == "" and post == ["Hallo Town"] * 2
              and app.s_info.cget("text") == de["s_ok"])
        root.geometry("620x900+60+40")
        root.update()
        app.ende()
        check("beim Schliessen wird die Lage gemerkt",
              P.einstellungen_lesen(pfad)["lage"].startswith("620x900+"))
finally:
    try:
        db.db.close()
    except Exception:                                    # noqa: BLE001
        pass
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("%d FEHLER: %s" % (len(fails), "; ".join(fails)))
    sys.exit(1)
print("Alles in Ordnung.")
