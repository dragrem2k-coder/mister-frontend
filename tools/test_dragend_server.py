#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Server, das Programm fuer den Betreiber: Verbindung und alles,
was auf dem Server geschieht. Der Server ist nachgebaut
(_dragend_server_ssh.py), die Spielerdatei und der Bot-Code sind echt.

    python3 tools/test_dragend_server.py            ohne Oberflaeche
    python3 tools/test_dragend_server.py --fenster  dazu die Oberflaeche
                                                    (braucht customtkinter)
"""
import base64
import io
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import dragend_server_netz as N                                # noqa: E402
import town_kern as K                                          # noqa: E402

fehler = []


def check(was, ok, info=""):
    print(("  OK   " if ok else "  FEHL ") + was
          + ("" if ok else "  %s" % (info,)))
    if not ok:
        fehler.append(was)


W = tempfile.mkdtemp(prefix="dserver_")
HEIM, PLATTE = os.path.join(W, "heim"), os.path.join(W, "platte")
TOWN, PC = os.path.join(HEIM, "dragend-town"), os.path.join(W, "pc")
LOK = os.path.join(TOWN, "sicherung")
BOT = ("dragend_town_bot.py", "town_kern.py", "town_netplay.py",
       "town_server.py", "town_sicherung.py", "town_verwalten.py")
os.environ["DS_WELT"] = W


def welt(**neu):
    p = os.path.join(W, "stand.json")
    d = {"bot": True, "netplay": True, "rechte": True, "platte": True,
         "kaputte_fassungen": [], "installiert_nicht": [],
         "ssh_fehler": "", "haengt": False}
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
    d.update(neu)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f)
    return d


def schreib(pfad, roh=b"x"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(roh)
    return pfad


def lies(*teile):
    with open(os.path.join(*teile), "rb") as f:
        return f.read()


def aufbauen():
    os.makedirs(TOWN)
    os.makedirs(PC)
    os.makedirs(os.path.join(PLATTE, "dragend-town"))
    for n in BOT:
        shutil.copyfile(os.path.join(REPO, "town_bot", n),
                        os.path.join(TOWN, n))
    schreib(os.path.join(TOWN, "town_bot.json"), json.dumps(
        {"token": "GEHEIMTOKEN", "port": 8091, "netplay_adresse":
         "http://127.0.0.1:7845", "sicherung_usb": "/mnt/dragend-usb/"
         "dragend-town"}).encode())
    d = K.Daten(os.path.join(TOWN, "town.db"))
    d.selbst_anmelden("Mia", "m" * 40, 1000.0)
    d.selbst_anmelden("Tom", "t" * 40, 2000.0)
    d.anmelden("77", "Dora", 3000.0)
    sid = d.spieler("m" * 40)[0]
    d.status(sid, "spielt", "Zelda", "SNES", True, time.time())
    for i in range(3):
        d.verlauf_dazu("nachricht", "Mia", "Hallo %d" % i, 1000.0 + i, sid)
    d.verlauf_dazu("spielt", "Mia", "Zelda", 1010.0, sid)
    d.db.close()
    schreib(os.path.join(HEIM, "dragend-sicherung",
                         "dragend-server-2026-12-01_101010.tar.gz"), b"voll")
    schreib(os.path.join(PLATTE, "Bilder", "Urlaub", "a?.jpg"
                         if os.name != "nt" else "a.jpg"), b"A" * 700000)
    schreib(os.path.join(PLATTE, "Bilder", "leer.txt"), b"")
    schreib(os.path.join(PLATTE, "Notiz ä.txt"), b"notiz")
    schreib(os.path.join(PLATTE, "System Volume Information", "x"))
    schreib(os.path.join(W, "ausserhalb.txt"), b"geheim")
    welt()


def server():
    return N.Server("anna", "192.0.2.5",
                    ssh=[sys.executable,
                         os.path.join(HIER, "_dragend_server_ssh.py")],
                    schluessel=os.path.join(W, "schluessel"))


def grund(fn, *a, **kw):
    try:
        fn(*a, **kw)
    except N.ServerFehler as e:
        return e.grund
    return "ging"


def paket(version, **dazu):
    d = {n: lies(REPO, "town_bot", n) for n in BOT}
    d["town_kern.py"] = re.sub(rb'(?m)^VERSION = ".*"', b'VERSION = "%s"'
                               % version.encode(), d["town_kern.py"])
    d["installieren.sh"] = b"#!/bin/bash\n"
    d.update({k.replace("__", "."): v for k, v in dazu.items()})
    return N.packen({k: v for k, v in d.items() if v is not None})


def bot_dateien():
    return {n: lies(TOWN, n) for n in sorted(os.listdir(TOWN))
            if n.endswith((".py", ".sh"))}


def spieler():
    db = sqlite3.connect(os.path.join(TOWN, "town.db"))
    try:
        return sorted(z[0] for z in db.execute("SELECT name FROM spieler"))
    finally:
        db.close()


def test_verbindung(s):
    print("Test 1: Verbindung")
    check("Adressen: nur, was in einer Befehlszeile harmlos ist",
          N.ziel_gut("anna", "192.168.1.5") and N.ziel_gut("a-b", "srv.lan")
          and not any(N.ziel_gut(*x) for x in (
              ("anna", "-oProxyCommand=x"), ("an na", "x"), ("a;b", "x"),
              ("anna", "x y"), ("anna", "x&y"), ("anna", ""), ("", "x"),
              ("anna", 'x"'), ("-l", "x"), ("anna", "x\n"))))
    st = s.ruf("stand")
    arg = json.loads(lies(W, "aufrufe.txt").decode().splitlines()[-1])
    check("ssh: eigener Schluessel, fragt nie nach", "BatchMode=yes" in arg
          and "IdentitiesOnly=yes" in arg and arg[-2] == "anna@192.0.2.5"
          and s.schluessel in arg, arg)
    for text, soll in (
            ("anna@x: Permission denied (publickey).", "zugang"),
            ("ssh: connect to host x port 22: Connection timed out", "weg"),
            ("Host key verification failed.", "ausweis"),
            ("@ WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED! @\nHost "
             "key verification failed.", "ausweis_neu"),
            ("bash: python3: command not found", "kein_python")):
        welt(ssh_fehler=text)
        check("  %s" % soll, grund(s.ruf, "stand") == soll)
    welt(ssh_fehler="", haengt=True)
    t0 = time.monotonic()
    check("antwortet nicht: nach der Frist Schluss",
          grund(s.ruf, "stand", zeit=1) == "zeit"
          and time.monotonic() - t0 < 8)
    ev = threading.Event()
    threading.Timer(0.5, ev.set).start()
    check("anhalten", grund(s.ruf, "stand", stopp=ev) == "angehalten")
    welt(haengt=False)
    check("Unbekanntes wird abgelehnt", grund(s.ruf, "gibtsnicht")
          == "unbekannt" and grund(s.ruf, "zurueck", ort="lokal",
                                   name="../town.db") == "unbekannt")

    print("Test 2: Stand")
    check("Bot, Netplay, Discord", st["bot"]["an"] and st["bot"]["antwortet"]
          and st["version"] == K.VERSION and st["discord"] == "an"
          and st["netplay"]["antwortet"] and st["rechte"])
    check("wer ist da", [x["name"] for x in st["online"]] == ["Mia"]
          and st["spieler"] == 3 and st["anmelden"])
    r = st["rechner"]
    check("der Rechner", r["system"] == "Ubuntu 26.04 LTS"
          and r["laeuft"] == 200000 and r["updates"] == 7
          and r["ram"]["frei"] == 6000000 * 1024
          and st["bot"]["seit"] == 199995, r)
    check("Platte und Adresse von aussen", st["platte"]["da"]
          and st["platte"]["frei"] > 0
          and st["aussen"] == "https://probe.example.net")
    check("kein Token, kein Schluessel", "GEHEIM" not in json.dumps(st)
          and "hash" not in json.dumps(st))
    shutil.move(os.path.join(TOWN, "town_verwalten.py"), W)
    check("Bot vor 2.4: gesagt, der Rest geht",
          s.ruf("stand").get("town") == "alter_bot"
          and grund(s.ruf, "spieler") == "alter_bot")
    shutil.move(os.path.join(W, "town_verwalten.py"), TOWN)

    print("Test 3: Dienste")
    s.ruf("dienst", dienst="bot", tat="stop")
    check("anhalten", welt()["bot"] is False)
    s.ruf("dienst", dienst="bot", tat="start")
    s.ruf("dienst", dienst="netplay", tat="restart")
    check("starten", welt()["bot"] and welt()["netplay"])
    check("nur diese Dienste und Befehle", grund(
        s.ruf, "dienst", dienst="ssh", tat="stop") == "unbekannt"
        and grund(s.ruf, "dienst", dienst="bot", tat="mask") == "unbekannt")
    welt(kaputte_fassungen=[K.VERSION])
    check("startet nicht: gesagt", grund(s.ruf, "dienst", dienst="bot",
                                         tat="restart") == "startet_nicht")
    welt(kaputte_fassungen=[], bot=True, rechte=False)
    check("ohne Freigabe: gesagt", grund(s.ruf, "dienst", dienst="bot",
                                         tat="restart") == "rechte"
          and grund(s.ruf, "neustart") == "rechte"
          and s.ruf("stand")["rechte"] is False)
    welt(rechte=True)
    s.ruf("neustart")
    check("Rechner neu starten", "/systemctl reboot"
          in lies(W, "befehle.txt").decode())
    t = s.ruf("protokoll", dienst="bot", n=50)["text"]
    check("Protokoll", "FEHLER: Probe" in t and "wrong key" in t)
    check("Schluessel und Token sind darin verdeckt", "abc123DEF" not in t
          and "GEHEIMTOKEN" not in t and "key=(verdeckt) name=<player>" in t
          and "server=x:7845" in t, t)


def test_spieler(s):
    print("Test 4: Spieler und Chat")

    def einer(name):
        return [x for x in s.ruf("spieler")["liste"] if x["name"] == name][0]

    def tat(name, was):
        e = einer(name)
        return s.ruf("spieler_tat", id=e["id"], name=name, tat=was)
    check("Liste", [x["name"] for x in s.ruf("spieler")["liste"]]
          == ["Dora", "Mia", "Tom"])
    tat("Mia", "sperren")
    check("sperren und entsperren", einer("Mia")["gesperrt"]
          and grund(tat, "Mia", "loeschen") == "gesperrt"
          and tat("Mia", "entsperren") and not einer("Mia")["gesperrt"])
    tat("Tom", "netplay_an")
    check("Netplay erlauben und nehmen", einer("Tom")["netplay"]
          and tat("Tom", "netplay_aus") and not einer("Tom")["netplay"]
          and grund(tat, "Dora", "netplay_aus") == "discord")
    neu = tat("Tom", "schluessel")["schluessel"]
    d = K.Daten(os.path.join(TOWN, "town.db"))
    check("neuer Schluessel gilt, der alte nicht mehr",
          d.spieler(neu)[1] == "Tom" and d.spieler("t" * 40) is None)
    d.db.close()
    check("falscher Name zur Nummer: nichts", grund(
        s.ruf, "spieler_tat", id=einer("Mia")["id"], name="Tom",
        tat="loeschen") == "weg" and "Mia" in spieler())
    chat = s.ruf("chat")["liste"]
    check("Chat: nur Nachrichten", [x["text"] for x in chat]
          == ["Hallo 0", "Hallo 1", "Hallo 2"])
    check("eine loeschen, dann alle", s.ruf(
        "chat_weg", id=chat[1]["id"])["anzahl"] == 1
        and len(s.ruf("chat")["liste"]) == 2
        and tat("Mia", "chat")["anzahl"] == 2)
    s.ruf("anmelden", an=False)
    check("Anmelden ohne Discord aus und an",
          s.ruf("spieler")["anmelden"] is False
          and s.ruf("anmelden", an=True)
          and s.ruf("spieler")["anmelden"] is True)
    tat("Tom", "loeschen")
    check("loeschen", spieler() == ["Dora", "Mia"])


def test_sicherung(s):
    print("Test 5: Sicherungen")
    # allein gestartet ist Tom noch da
    for e in s.ruf("spieler")["liste"]:
        if e["name"] == "Tom":
            s.ruf("spieler_tat", id=e["id"], name="Tom", tat="loeschen")
    erg = s.ruf("sichern")
    heute = "town_%s.db" % time.strftime("%Y-%m-%d")
    check("jetzt sichern, auch auf USB", erg["name"] == heute
          and erg["usb"] is True and os.path.isfile(os.path.join(
              PLATTE, "dragend-town", heute)))
    li = s.ruf("sicherungen")
    check("Liste", [x["name"] for x in li["lokal"]] == [heute]
          and [x["name"] for x in li["usb"]] == [heute]
          and len(li["voll"]) == 1 and li["usb_da"])
    neu, n, kaputt = s.holen(PC, ort="lokal", name=heute)
    check("auf den PC holen", n == 1 and not kaputt
          and lies(neu[0]) == lies(LOK, heute))
    neu2, _n, _k = s.holen(PC, ort="lokal", name=heute)
    check("  vorhandene bleibt, die neue heisst anders",
          neu2[0].endswith(" (2).db") and os.path.isfile(neu[0]), neu2)
    check("volle Sicherung", s.holen(PC, ort="voll", name=li["voll"][0][
        "name"])[1] == 1 and grund(s.holen, PC, ort="voll",
                                   name="town.db") == "unbekannt")
    d = K.Daten(os.path.join(TOWN, "town.db"))
    d.selbst_anmelden("Neu", "n" * 40, 5000.0)
    d.db.close()
    an = s.ruf("ansehen", ort="usb", name=heute)
    check("vorher ansehen", an["spieler"] == 2 and an["jetzt"] == 3, an)
    erg = s.ruf("zurueck", ort="usb", name=heute)
    check("zurueckspielen", spieler() == ["Dora", "Mia"] and welt()["bot"])
    check("der Stand davor ist aufgehoben",
          s.ruf("ansehen", ort="lokal", name=erg["vorher"])["spieler"] == 3)
    s.mit_datei("zurueck", lies(LOK, erg["vorher"]), ort="pc")
    check("vom PC zurueckspielen", spieler() == ["Dora", "Mia", "Neu"])
    vor = lies(TOWN, "town.db")
    check("kaputte Datei: nichts angefasst", grund(
        s.mit_datei, "zurueck", b"SQLite format 3\0" + b"z" * 5000,
        ort="pc") == "kaputt" and lies(TOWN, "town.db") == vor
        and welt()["bot"])
    p = os.path.join(W, "schlecht.db")
    d = K.Daten(p)
    d.selbst_anmelden("KAPUTT", "k" * 40, 1.0)
    d.db.close()
    check("startet der Bot damit nicht: der alte Stand kommt zurueck",
          grund(s.mit_datei, "zurueck", lies(p), ort="pc")
          == "zurueckgenommen" and spieler() == ["Dora", "Mia", "Neu"]
          and welt()["bot"])
    welt(rechte=False)
    check("ohne Freigabe: gar nicht erst anfangen", grund(
        s.ruf, "zurueck", ort="usb", name=heute) == "rechte"
        and len(spieler()) == 3)
    welt(rechte=True)
    check("nichts Halbes bleibt liegen", not [
        x for o in (TOWN, LOK, os.path.join(PLATTE, "dragend-town"))
        for x in os.listdir(o) if x.endswith((".tmp", ".teil"))
        or x.startswith(".zurueck")])
    for _ in range(7):
        schreib(os.path.join(LOK, "vor_zurueck_2020-01-0%d_000000.db" % _))
    s.ruf("zurueck", ort="usb", name=heute)
    li = [x["name"] for x in s.ruf("sicherungen")["lokal"]
          if x["name"].startswith("vor_")]
    check("von den Zwischenstaenden bleiben fuenf", len(li) == 5, li)


def test_update(s):
    print("Test 6: Bot-Update")
    alt, leute = bot_dateien(), spieler()
    zeilen = []
    erg = s.mit_datei("update", paket("2.5"), ort="",
                      zeile=lambda d: zeilen.append(d["zeile"]))
    check("neue Fassung laeuft", erg["version"] == "2.5"
          and s.ruf("stand")["bot"]["version"] == "2.5" and welt()["bot"])
    check("man sieht, was geschieht", any("Installiere nach" in z
                                          for z in zeilen), zeilen)
    check("vorher gesichert", [x for x in os.listdir(LOK)
                               if x.startswith("vor_update_")])
    check("Token und Spieler bleiben", b"GEHEIMTOKEN" in lies(
        TOWN, "town_bot.json") and spieler() == leute)
    gut = bot_dateien()
    check("die alten Dateien waren andere", gut != alt)
    for was, wann, dazu in (
            ("startet nicht", {"kaputte_fassungen": ["3.0"]}, {}),
            ("Installation scheitert", {"installiert_nicht": ["3.0"]},
             {"town_neu__py": b"x = 1\n"})):
        welt(**wann)
        check("%s: der alte Bot laeuft wieder" % was,
              grund(s.mit_datei, "update", paket("3.0", **dazu))
              == "alter_laeuft" and bot_dateien() == gut and welt()["bot"])
        welt(kaputte_fassungen=[], installiert_nicht=[])

    def boese(name, art=None, ziel=""):
        p = io.BytesIO()
        with tarfile.open(fileobj=p, mode="w:gz") as t:
            i = tarfile.TarInfo(name)
            if art:
                i.type, i.linkname = art, ziel
                t.addfile(i)
            else:
                i.size = 1
                t.addfile(i, io.BytesIO(b"x"))
        return p.getvalue()
    schlecht = [b"kein tar", paket("2.6", town_kern__py=None),
                paket("2.6", dragend_town_bot__py=b"def ("),
                boese("../../x.py"), boese("a/b/c.py"), boese("/x/.bashrc"),
                boese("a/x.py", tarfile.SYMTYPE, "/etc/passwd"),
                paket("2.6", town_bot__json=b"{}")]
    check("kein Paket: nichts angefasst", [grund(
        s.mit_datei, "update", p) for p in schlecht]
        == ["kein_paket"] * len(schlecht) and bot_dateien() == gut)
    welt(rechte=False)
    check("ohne Freigabe: nichts angefasst", grund(
        s.mit_datei, "update", paket("2.6")) == "rechte"
        and bot_dateien() == gut)
    welt(rechte=True)

    def neustarts():
        return lies(W, "befehle.txt").decode().count(
            "systemctl restart dragend-town-bot")
    vorher = neustarts()
    welt(abriss=True)
    check("Verbindung reisst mittendrin ab: der Server macht zu Ende",
          grund(s.mit_datei, "update", paket("2.7")) == "abgerissen")
    for _ in range(40):
        if neustarts() > vorher:
            break
        time.sleep(0.1)
    welt(abriss=False)
    check("  und der neue Bot laeuft", neustarts() > vorher
          and s.ruf("stand")["bot"]["version"] == "2.7")

    print("Test 7: Paket von GitHub")
    import hashlib
    inhalt = {"town_bot/" + n: lies(REPO, "town_bot", n) for n in BOT}
    for n in ("installieren.sh", "usb_platte.sh", "requirements.txt"):
        inhalt["town_bot/linux/" + n] = lies(REPO, "town_bot", "linux", n)
    inhalt["town_bot/linux/server/status.sh"] = b"nicht dabei"
    inhalt["town_bot/bauen.bat"] = b"nicht dabei"

    def web(url, falsch=None):
        if "/commits/main" in url:
            return b'{"sha": "abc"}'
        if "/git/trees/" in url:
            return json.dumps({"tree": [
                {"path": p, "type": "blob", "sha": hashlib.sha1(
                    b"blob %d\0" % len(r) + r).hexdigest()}
                for p, r in inhalt.items()]}).encode()
        p = url.split("mister-frontend/", 1)[1].split("/", 1)[1]
        return inhalt[p] + (b"#" if p == falsch else b"")
    roh, v = N.github_paket(web)
    with tarfile.open(fileobj=io.BytesIO(roh)) as t:
        namen = sorted(os.path.basename(x) for x in t.getnames())
    check("nur, was zum Bot gehoert", v == K.VERSION and namen == sorted(
        BOT + ("installieren.sh", "usb_platte.sh", "requirements.txt")),
        namen)
    check("falsche Pruefsumme: abgelehnt", grund(
        N.github_paket, lambda u: web(u, "town_bot/town_kern.py"))
        == "internet")
    s.mit_datei("update", roh)
    check("dieses Paket laesst sich einspielen",
          s.ruf("stand")["version"] == K.VERSION)
    p = schreib(os.path.join(W, "p.tar.gz"), roh)
    check("Paket von der Festplatte", N.paket_lesen(p)[1] == K.VERSION
          and grund(N.paket_lesen, schreib(os.path.join(W, "q"), b"q"))
          == "kein_paket")
    sys.path.insert(0, HIER)
    import town_bot_linux_paket as TP
    TP.bauen(p)
    check("auch das Paket aus dem Projektordner",
          N.paket_lesen(p)[1] == K.VERSION)
    check("neuer als", N.neuer("2.10", "2.4") and not N.neuer("2.4", "2.4")
          and not N.neuer("", "2.4") and N.neuer("2.4.1", "2.4"))


def test_platte(s):
    print("Test 8: USB-Platte")
    li = s.ruf("ordner", pfad="")
    check("Liste: Ordner zuerst, Windows-Ordner ausgeblendet",
          [x["name"] for x in li["liste"]] == ["Bilder", "dragend-town",
                                               "Notiz ä.txt"]
          and li["frei"] > 0, li["liste"])
    stufen = []
    neu, n, kaputt = s.holen(PC, lambda b, g, z: stufen.append((b, g)),
                             pfade=["Bilder", "Notiz ä.txt"])
    check("Ordner und Datei holen", n == 3 and not kaputt and lies(
        PC, "Bilder", "Urlaub", os.listdir(os.path.join(
            PC, "Bilder", "Urlaub"))[0]) == b"A" * 700000
        and lies(PC, "Notiz ä.txt") == b"notiz", (neu, n, kaputt))
    check("mit Fortschritt", stufen and stufen[-1] == (700005, 700005),
          stufen[-1:])
    neu, n, _k = s.holen(PC, pfade=["Bilder"])
    check("noch einmal: ein zweiter Ordner, nichts ersetzt",
          neu == [os.path.join(PC, "Bilder (2)")] and n == 2, neu)
    check("auch kein Umweg innerhalb: a/../b", grund(
        s.ruf, "ordner", pfad="Bilder/../Bilder") == "unbekannt")
    for weg in ("..", "../ausserhalb.txt", "Bilder/../../ausserhalb.txt",
                "a\\b", "x\0y"):
        check("kein Weg hinaus: %r" % weg, grund(
            s.holen, PC, pfade=[weg]) == "unbekannt"
            and grund(s.ruf, "ordner", pfad=weg) == "unbekannt"
            and grund(s.ruf, "loeschen", pfade=[weg]) == "unbekannt")
    if hasattr(os, "symlink") and os.name != "nt":
        os.symlink(W, os.path.join(PLATTE, "hinaus"))
        check("auch nicht ueber eine Verknuepfung", grund(
            s.ruf, "ordner", pfad="hinaus/heim") == "unbekannt")
        os.remove(os.path.join(PLATTE, "hinaus"))

    q = os.path.join(W, "quelle")
    schreib(os.path.join(q, "Film", "eins.bin"), bytes(range(256)) * 3000)
    schreib(os.path.join(q, "Film", "tief", "zwei.txt"), b"zwei")
    os.makedirs(os.path.join(q, "Film", "leer"))
    einzeln = schreib(os.path.join(q, "Brief ü.txt"), b"brief")
    n = s.hoch([os.path.join(q, "Film"), einzeln], "Bilder")
    ziel = os.path.join(PLATTE, "Bilder")
    check("Ordner und Datei hinauf", n == 3
          and lies(ziel, "Film", "eins.bin") == bytes(range(256)) * 3000
          and lies(ziel, "Film", "tief", "zwei.txt") == b"zwei"
          and os.path.isdir(os.path.join(ziel, "Film", "leer"))
          and lies(ziel, "Brief ü.txt") == b"brief")
    check("vorher fragen, was es schon gibt", s.ruf(
        "gibt_es", ziel="Bilder", namen=["Film", "neu.txt", "../x"])["da"]
        == ["Film"])
    check("der Ordner des Bots ist geschuetzt", [grund(f, *a, **k) for
          f, a, k in ((s.hoch, ([einzeln], "dragend-town"), {}),
                      (s.ruf, ("loeschen",), {"pfade": ["dragend-town"]}),
                      (s.ruf, ("loeschen",), {"pfade": ["Dragend-Town/x"]}),
                      (s.ruf, ("neuer_ordner",), {"pfad": "dragend-town",
                                                  "name": "x"}))]
          == ["geschuetzt"] * 4)
    s.ruf("neuer_ordner", pfad="", name="Neu")
    check("neuer Ordner", os.path.isdir(os.path.join(PLATTE, "Neu"))
          and grund(s.ruf, "neuer_ordner", pfad="", name="Neu") == "gibt_es"
          and grund(s.ruf, "neuer_ordner", pfad="", name="a/b")
          == "unbekannt")
    s.ruf("loeschen", pfade=["Notiz ä.txt", "Neu"])
    schreib(os.path.join(PLATTE, "Notiz ä.txt"), b"zweite")
    s.ruf("loeschen", pfade=["Notiz ä.txt"])
    korb = os.path.join(PLATTE, "Papierkorb")
    check("loeschen heisst Papierkorb, nichts ueberschreibt sich dort",
          sorted(os.listdir(korb)) == ["Neu", "Notiz ä (2).txt",
                                       "Notiz ä.txt"]
          and lies(korb, "Notiz ä.txt") == b"notiz", os.listdir(korb))
    check("endgueltig nur auf ausdruecklichen Wunsch", grund(
        s.ruf, "loeschen", pfade=["Papierkorb"]) == "unbekannt"
        and len(os.listdir(korb)) == 3)
    s.ruf("loeschen", pfade=["Papierkorb/Neu"], endgueltig=True)
    s.ruf("loeschen", pfade=["Papierkorb"], endgueltig=True)
    check("Papierkorb leeren", os.listdir(korb) == [])
    check("die Wurzel selbst laesst sich nicht loeschen",
          grund(s.ruf, "loeschen", pfade=[""], endgueltig=True) == "weg"
          and os.path.isdir(ziel))
    ev = threading.Event()
    gross = schreib(os.path.join(q, "gross.bin"), b"G" * (30 << 20))

    def bremse(b, _g, _n):
        if b > 5 << 20:
            ev.set()
            time.sleep(0.5)
    check("anhalten mittendrin: nichts Halbes", grund(
        s.hoch, [gross], "", bremse, ev) == "angehalten")
    time.sleep(0.5)
    check("  auch nicht unter anderem Namen", not [
        x for x in os.listdir(PLATTE) if x.startswith("gross.bin")
        and not x.endswith(".teil")], os.listdir(PLATTE))
    welt(platte=False)
    check("Platte ab: nichts landet auf dem Server selbst", grund(
        s.hoch, [einzeln], "") == "keine_platte"
        and grund(s.ruf, "ordner", pfad="") == "keine_platte"
        and s.ruf("stand")["platte"]["da"] is False)
    welt(platte=True)
    check("Namen fuer Windows", [N.name_fuer_windows(x) for x in (
        'a?b:c.txt', "con.txt", "punkt.", "..", "ok.txt")]
        == ["a_b_c.txt", "_con.txt", "punkt", "_", "ok.txt"])


def test_konsole(s):
    print("Test 9: Konsolenfenster und Schluessel")
    if shutil.which("ssh-keygen") or os.name == "nt":
        p = os.path.join(W, "ssh dir", "dragend_server")
        z = N.schluessel_anlegen(p)
        check("Schluessel anlegen, ein vorhandener bleibt",
              z.startswith("ssh-ed25519 ") and N.schluessel_anlegen(p) == z)
        os.remove(p + ".pub")
        check("fehlende oeffentliche Haelfte wird ergaenzt",
              N.schluessel_anlegen(p).split()[:2] == z.split()[:2])
    pub = "ssh-ed25519 " + "A" * 68 + " Dragend-Server"
    for name, text in (("einrichten", N.EINRICHTEN),
                       ("entfernen", N.ENTFERNEN)):
        t = s.konsole_zeile(text.replace("@SCHLUESSEL@", pub))
        roh = re.search(r"echo (\S+) \| base64", t).group(1)
        check("%s: kommt vollstaendig an" % name, base64.b64decode(roh)
              .decode() == text.replace("@SCHLUESSEL@", pub)
              and len(t) < 8000)
    r = re.findall(r"\$S (\S+)", N.EINRICHTEN)
    check("freigegeben sind nur systemctl-Befehle", set(r)
          == {"reboot,", "is-active", "$t"} and "NOPASSWD: ALL"
          not in N.EINRICHTEN, r)
    bash = shutil.which("bash")
    if bash:
        test_einrichten(bash, pub)


def test_einrichten(bash, pub):
    """Das Skript wirklich laufen lassen, mit einem Ersatz fuer sudo."""
    h = os.path.join(W, "h").replace("\\", "/")
    st = h + "/stub"
    os.makedirs(st)
    schreib(h + "/.ssh/authorized_keys", b"ssh-rsa ALT alt@pc")
    sud = h + "/dragend-server"
    ersatz = ('#!/bin/bash\n[ ! -e "%s/nein" ] || exit 1\n'
              '[ "$1" = "-k" ] && exit 0\n'
              '[ "$1" = "-n" ] && exit 3\n'
              'a=(); for x in "$@"; do a+=("${x//\\/etc\\/sudoers.d/%s}"); '
              'done\n[ "${a[0]}" = install ] && '
              '{ cp "${a[7]}" "${a[8]}"; exit; }\n'
              '[ "${a[0]}" = visudo ] && { [ ! -e "%s/falsch" ]; exit; }\n'
              'exec "${a[@]}"\n' % (h, h.replace("/", "\\/"), h))
    schreib(st + "/sudo", ersatz.encode())
    if os.name != "nt":
        os.chmod(st + "/sudo", 0o755)

    def lauf(text):
        p = schreib(h + "/s.sh", text.replace("@SCHLUESSEL@", pub).encode())
        r = subprocess.run([bash, "-c", 'cd "$H/stub" && PATH="$PWD:$PATH" '
                            '&& HOME="$H" exec bash "$0"',
                            p.replace("\\", "/")],
                           env=dict(os.environ, H=h), capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=60)
        return (r.stdout + r.stderr).decode("utf-8", "replace")
    aus = lauf(N.EINRICHTEN)
    lauf(N.EINRICHTEN)
    ak = lies(h, ".ssh", "authorized_keys").decode()
    check("Schluessel genau einmal, der alte bleibt",
          ak == "ssh-rsa ALT alt@pc\n" + pub + "\n", ak)
    regel = lies(sud).decode() if os.path.exists(sud) else ""
    check("Freigabe geschrieben", "FERTIG" in aus and regel.count("\n") == 1
          and "NOPASSWD: /" in regel and regel.count("systemctl") == 8
          and not os.path.exists(sud + ".neu"), aus + regel)
    os.remove(sud) if os.path.exists(sud) else None
    schreib(h + "/falsch")
    aus = lauf(N.EINRICHTEN)
    check("findet visudo einen Fehler: keine Freigabe",
          "Ohne Freigabe" in aus and not os.path.exists(sud)
          and not os.path.exists(sud + ".neu"), aus)
    schreib(sud)
    schreib(h + "/nein")
    aus = lauf(N.ENTFERNEN)
    check("entfernen ohne Passwort: alles bleibt", "Nicht entfernt" in aus
          and pub in lies(h, ".ssh", "authorized_keys").decode())
    os.remove(h + "/nein")
    aus = lauf(N.ENTFERNEN)
    check("entfernen: nur der eigene Schluessel geht",
          lies(h, ".ssh", "authorized_keys") == b"ssh-rsa ALT alt@pc\n"
          and not os.path.exists(sud), aus)


def test_gruende():
    """Jeder Grund aus Serverteil und Verbindung hat einen Satz."""
    import dragend_server_pc as P
    alle = set()
    for n in ("dragend_server_fern.py", "dragend_server_netz.py"):
        alle |= set(re.findall(r'(?:Server)?Fehler\(\s*"(\w+)"', lies(
            REPO, "pc_tools", n).decode("utf-8")))
    check("jeder Fehlergrund hat einen Satz", not alle - set(P.GRUND)
          - {"zu_lang"} and len(alle) > 25, alle - set(P.GRUND))


def fenster(bilder):
    schreib(os.path.join(W, "neu.tar.gz"), paket("9.9"))
    r = subprocess.run([sys.executable, os.path.join(
        HIER, "_dragend_server_probe.py"), W, bilder], timeout=170)
    check("Oberflaeche", r.returncode == 0)


def main():
    aufbauen()
    s = server()
    nur = [a[6:] for a in sys.argv if a.startswith("--nur=")]
    alle = [test_verbindung, test_spieler, test_sicherung, test_update,
            test_platte, test_konsole]
    test_gruende()
    for a in sys.argv:
        if a.startswith("--fenster"):
            return fenster(a.partition("=")[2])
    for t in alle:
        if not nur or t.__name__[5:] in nur[0].split(","):
            t(s)


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(W, ignore_errors=True)
    print()
    if fehler:
        print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
        sys.exit(1)
    print("ALLES GRUEN")
