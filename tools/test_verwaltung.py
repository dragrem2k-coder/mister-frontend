#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Verwaltung im Browser (Build 387).

NUTZER: "Verwaltung am PC im Browser ... das Hinzufuegen und Loeschen von
ROMs sollte beides moeglich sein." Entschieden: Papierkorb, PIN optional,
Standard AUS.

GEPRUEFT WIRD (nachgebautes /media in einem Temp-Ordner):
  1. Lesen: je System die ROMs (games/<System>, USB-Wurzel, Unterordner),
     nur passende Endungen und .zip, nichts Verstecktes; Unterordner, die
     ein anderes System beansprucht (SNES/SMW_HACKS), gehoeren dorthin.
     Ziele: vorhandene Ordner, sonst games/<System> auf der Karte.
  2. Grenzen: _im_system() nur innerhalb der Systemordner, mit Endung des
     Systems; "..", Verknuepfungen nach draussen, fremde Unterordner: nein.
  3. Papierkorb: hinein (auf demselben Laufwerk), Liste, wiederherstellen
     (nicht, wenn dort schon etwas liegt), endgueltig einzeln, leeren.
  4. Hochladen: Pruefen vor dem Lesen (Endung, Ziel, Name, Unterordner,
     Groesse); ueber .tmp; vorhandene Datei nur mit "ersetzen" - die alte
     kommt in den Papierkorb; abgebrochene Uebertragung hinterlaesst nichts.
  5. Zugriff: nur private Adressen, nur Hosts des Heimnetzes, aendernde
     Anfragen nur mit X-Dragend, PIN (falsch -> 401, fuenfmal -> 429).
  6. Der echte Server ueber HTTP: Seite, Systeme, Spiele, Hochladen,
     Loeschen, Papierkorb, Start-Auftrag.
  7. Die Seite im Browser (Chromium): Liste, Loeschen, Papierkorb,
     Wiederherstellen, Hochladen.
  8. Im Frontend: Auftrag -> next_action() "fern_start" -> Start auf dem
     normalen Weg (MGL mit der Ladenummer der Tabelle); alter Auftrag
     verfaellt; Menue (Wartung nach Netzwerk), Schalter, Texte.

Ausfuehren:
    python3 tools/test_verwaltung.py
"""
import io
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import urllib.request
import urllib.error

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


SYS = list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS)
TMP = tempfile.mkdtemp(prefix="verwaltung_")
MEDIA = os.path.join(TMP, "media")
FAT = os.path.join(MEDIA, "fat")
USB = os.path.join(MEDIA, "usb0")


def datei(pfad, inhalt=b"rom"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(inhalt)
    return pfad


def wurzeln():
    return [FAT, USB]


def frei_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


try:
    G = os.path.join(FAT, "games")
    smw = datei(os.path.join(G, "SNES", "Super Mario World (USA).sfc"))
    datei(os.path.join(G, "SNES", "1 US - A-E", "ActRaiser (USA).sfc"))
    datei(os.path.join(G, "SNES", "Zelda.zip"))
    datei(os.path.join(G, "SNES", "liesmich.txt"))
    datei(os.path.join(G, "SNES", ".versteckt.sfc"))
    hack = datei(os.path.join(G, "SNES", "SMW_HACKS", "Kaizo.sfc"))
    usb_rom = datei(os.path.join(USB, "SNES", "F-Zero (USA).sfc"))
    datei(os.path.join(G, "NES", "Zelda.nes"))
    os.makedirs(os.path.join(USB, "games"))
    draussen = datei(os.path.join(TMP, "geheim.sfc"))
    os.symlink(draussen, os.path.join(G, "SNES", "link.sfc"))
    B = VW.Bestand(SYS, wurzeln)

    # -----------------------------------------------------------------
    print("Test 1: lesen")
    # -----------------------------------------------------------------
    sn = B.spiele("SNES")
    check("SNES: Karte, Unterordner, USB-Wurzel, .zip - ohne .txt, "
          "Verstecktes, Verknuepfung und SMW_HACKS",
          [(x["datei"], x["ordner"]) for x in sn] == [
              ("ActRaiser (USA).sfc", "1 US - A-E"),
              ("F-Zero (USA).sfc", ""),
              ("Super Mario World (USA).sfc", ""), ("Zelda.zip", "")],
          [(x["datei"], x["ordner"]) for x in sn])
    check("SMW_HACKS: der Hack", [x["datei"] for x in B.spiele("SMW_HACKS")]
          == ["Kaizo.sfc"])
    check("unbekanntes System: leer", B.spiele("GIBTSNICHT") == [])
    ue = {s["key"]: s for s in B.uebersicht()}
    check("Ziele: vorhandene Ordner", ue["SNES"]["ziele"] == [
        os.path.join(G, "SNES"), os.path.join(USB, "SNES")])
    check("ohne Ordner: games/<System> auf der Karte",
          ue["GBA"]["ordner"] == [] and ue["GBA"]["ziele"]
          == [os.path.join(G, "GBA")], ue["GBA"]["ziele"])

    # -----------------------------------------------------------------
    print()
    print("Test 2: Grenzen")
    # -----------------------------------------------------------------
    check("im System", B._im_system("SNES", smw))
    check("falsches System", not B._im_system("NES", smw))
    check("falsche Endung", not B._im_system("SNES", os.path.join(
        G, "SNES", "liesmich.txt")))
    check("'..' nach draussen", not B._im_system("SNES", os.path.join(
        G, "SNES", "..", "..", "..", "..", "geheim.sfc")))
    check("Verknuepfung nach draussen", not B._im_system(
        "SNES", os.path.join(G, "SNES", "link.sfc")))
    check("Unterordner eines anderen Systems", not B._im_system("SNES", hack)
          and B._im_system("SMW_HACKS", hack))
    check("kein Text: nein", not B._im_system("SNES", None))

    # -----------------------------------------------------------------
    print()
    print("Test 3: Papierkorb")
    # -----------------------------------------------------------------
    k1 = B.in_papierkorb("SNES", smw)
    pk_fat = os.path.join(FAT, VW.PAPIERKORB)
    check("hinein: weg vom Platz, im Papierkorb der Karte",
          not os.path.exists(smw) and any(
              n.endswith("Super Mario World (USA).sfc")
              for n in os.listdir(pk_fat)))
    k2 = B.in_papierkorb("SNES", usb_rom)
    check("USB-ROM: Papierkorb auf dem USB-Stick",
          os.path.isdir(os.path.join(USB, VW.PAPIERKORB))
          and not os.path.exists(usb_rom))
    liste = B.papierkorb()
    check("die Liste: beide, mit Pfad, System und Groesse",
          sorted(x["pfad"] for x in liste) == sorted([smw, usb_rom])
          and all(x["system"] == "SNES" and x["groesse"] == 3
                  for x in liste))
    for fehl in (lambda: B.in_papierkorb("SNES", smw),
                 lambda: B.in_papierkorb("SNES", draussen),
                 lambda: B.in_papierkorb("NES", hack)):
        try:
            fehl()
            check("unerlaubtes Loeschen abgelehnt", False)
        except ValueError:
            pass
    check("Fehlendes, Draussen, fremdes System: abgelehnt",
          os.path.exists(draussen) and os.path.exists(hack))
    check("wiederherstellen", B.wiederherstellen(k1) == smw
          and os.path.isfile(smw))
    k1 = B.in_papierkorb("SNES", smw)
    datei(smw, b"neu")
    try:
        B.wiederherstellen(k1)
        check("belegt: nicht wiederhergestellt", False)
    except ValueError:
        check("belegt: nicht wiederhergestellt (die neue bleibt)",
              open(smw, "rb").read() == b"neu")
    check("endgueltig: eine", B.endgueltig(k2) == 1
          and len(B.papierkorb()) == 1)
    try:
        B.endgueltig("gibtsnicht")
        check("unbekannte Kennung abgelehnt", False)
    except ValueError:
        check("unbekannte Kennung abgelehnt", True)
    # Der Index laesst sich nicht schreiben (Karte voll, schreibgeschuetzt):
    # dann darf die ROM nicht im Papierkorb verschwinden, ohne dass sie
    # dort verzeichnet ist - sie muss zurueck an ihren Platz.
    _ps = B._pk_schreiben

    def _kaputt(w, i):
        raise OSError("voll")
    B._pk_schreiben = _kaputt
    try:
        B.in_papierkorb("SNES", smw)
        check("Index nicht schreibbar: Fehler", False)
    except ValueError:
        check("Index nicht schreibbar: die ROM bleibt an ihrem Platz",
              os.path.isfile(smw) and open(smw, "rb").read() == b"neu")
    finally:
        B._pk_schreiben = _ps
    check("leeren", B.endgueltig() == 1 and B.papierkorb() == []
          and [n for n in os.listdir(pk_fat) if n != VW.PK_INDEX] == [])

    # -----------------------------------------------------------------
    print()
    print("Test 4: hochladen")
    # -----------------------------------------------------------------
    ziel = os.path.join(G, "SNES")

    def abgelehnt(*a):
        try:
            B.hochladen_vorbereiten(*a)
            return False
        except ValueError:
            return True
    check("falsche Endung, unbekanntes Ziel, kein Name, zu gross: abgelehnt",
          abgelehnt("SNES", ziel, "", "x.exe", 3)
          and abgelehnt("SNES", os.path.join(G, "NES"), "", "x.sfc", 3)
          and abgelehnt("SNES", ziel, "", "", 3)
          and abgelehnt("SNES", ziel, "", "x.sfc", VW.MAX_UPLOAD + 1)
          and abgelehnt("SNES", ziel, "", "x.sfc", -1))
    zp = B.hochladen_vorbereiten("SNES", ziel, "../../Neu/./", "../../y.sfc",
                                 3)
    check("Name und Unterordner gesaeubert: kein Weg nach draussen",
          zp == os.path.join(ziel, "Neu", "y.sfc"), zp)
    q = io.BytesIO(b"abc")
    B.hochladen("SNES", zp, q.read, 3)
    check("geschrieben, keine .tmp", open(zp, "rb").read() == b"abc"
          and not [n for n in os.listdir(os.path.dirname(zp))
                   if n.endswith(".tmp")])
    try:
        B.hochladen("SNES", zp, io.BytesIO(b"xyz").read, 3)
        check("gibt es schon: abgelehnt", False)
    except ValueError as e:
        check("gibt es schon: abgelehnt", "schon" in str(e))
    B.hochladen("SNES", zp, io.BytesIO(b"xyz").read, 3, ersetzen=True)
    check("ersetzen: neu da, die alte im Papierkorb",
          open(zp, "rb").read() == b"xyz"
          and [x["pfad"] for x in B.papierkorb()] == [zp])
    halb = os.path.join(ziel, "halb.sfc")
    try:
        B.hochladen("SNES", halb, io.BytesIO(b"ab").read, 10)
        check("abgebrochen: Fehler", False)
    except ValueError:
        check("abgebrochen: keine Datei, keine .tmp",
              not os.path.exists(halb) and not [
                  n for n in os.listdir(ziel) if n.endswith(".tmp")])
    gba = B.hochladen_vorbereiten("GBA", os.path.join(G, "GBA"), "",
                                  "Metroid.gba", 3)
    B.hochladen("GBA", gba, io.BytesIO(b"gba").read, 3)
    check("Systemordner fehlte: wird angelegt", os.path.isfile(gba))
    B.endgueltig()

    # -----------------------------------------------------------------
    print()
    print("Test 5: Zugriff")
    # -----------------------------------------------------------------
    check("private Adressen", all(VW.adresse_privat(a) for a in (
        "192.168.178.20", "10.1.2.3", "172.20.0.1", "127.0.0.1", "::1",
        "fe80::1", "fd00::5", "::ffff:192.168.1.2")))
    check("oeffentliche nicht", not any(VW.adresse_privat(a) for a in (
        "8.8.8.8", "172.32.0.1", "2001:db8::1", "::ffff:8.8.8.8", "quatsch")))
    check("Hosts des Heimnetzes", all(VW.host_erlaubt(h) for h in (
        "192.168.178.160:8090", "mister:8090", "mister", "[fe80::1]:8090",
        "mister.local", "mister.fritz.box:8090")))
    check("fremde Namen nicht", not any(VW.host_erlaubt(h) for h in (
        "evil.example.com", "mister.example.org:8090", "")))
    uhr = [100.0]
    sp = VW.Sperre(jetzt=lambda: uhr[0])
    for _ in range(VW.FEHLVERSUCHE - 1):
        sp.falsch("a")
    erst = sp.gesperrt("a")
    sp.falsch("a")
    gesperrt = sp.gesperrt("a")
    uhr[0] += VW.SPERRE_SEK + 1
    check("Sperre: erst nach fuenf, nach einer Minute wieder frei",
          not erst and gesperrt and not sp.gesperrt("a"))

    gestartet = []
    pin_wert = [None]
    V = VW.Verwaltung(B, start_fn=lambda sk, p: gestartet.append((sk, p)),
                      pin_fn=lambda: pin_wert[0])
    K = {"Host": "192.168.178.160:8090"}
    KP = dict(K, **{"X-Dragend": "1"})
    check("oeffentliche Adresse: 403",
          V.anfrage("GET", "/api/systeme", K, "8.8.8.8")[0] == 403)
    check("fremder Host: 403", V.anfrage("GET", "/api/systeme",
                                          {"Host": "evil.com"},
                                          "192.168.1.2")[0] == 403)
    check("POST ohne X-Dragend: 403", V.anfrage(
        "POST", "/api/loeschen", K, "192.168.1.2",
        {"sys": "SNES", "pfad": smw})[0] == 403 and os.path.exists(smw))
    st = V.anfrage("POST", "/api/start", KP, "192.168.1.2",
                   {"sys": "SNES", "pfad": smw})
    check("Start: Auftrag an die Hauptschleife",
          st[0] == 200 and gestartet == [("SNES", smw)], st)
    check("Start einer ZIP: abgelehnt", V.anfrage(
        "POST", "/api/start", KP, "192.168.1.2",
        {"sys": "SNES", "pfad": os.path.join(G, "SNES", "Zelda.zip")})[0]
        == 400)
    check("Start ausserhalb: abgelehnt", V.anfrage(
        "POST", "/api/start", KP, "192.168.1.2",
        {"sys": "SNES", "pfad": draussen})[0] == 400 and len(gestartet) == 1)
    pin_wert[0] = "4711"
    check("mit PIN: ohne 401, info geht",
          V.anfrage("GET", "/api/systeme", K, "192.168.1.3")[0] == 401
          and json.loads(V.anfrage("GET", "/api/info", K,
                                   "192.168.1.3")[2])["pin"] is True)
    check("richtige PIN: 200", V.anfrage(
        "GET", "/api/systeme", dict(K, **{"X-Dragend-PIN": "4711"}),
        "192.168.1.3")[0] == 200)
    for _ in range(VW.FEHLVERSUCHE):
        V.anfrage("GET", "/api/systeme", dict(K, **{"X-Dragend-PIN": "0000"}),
                  "192.168.1.4")
    check("fuenfmal falsch: gesperrt (429), auch mit der richtigen",
          V.anfrage("GET", "/api/systeme",
                    dict(K, **{"X-Dragend-PIN": "4711"}),
                    "192.168.1.4")[0] == 429)
    pin_wert[0] = None

    # -----------------------------------------------------------------
    print()
    print("Test 6: der echte Server")
    # -----------------------------------------------------------------
    port = frei_port()
    V2 = VW.Verwaltung(B, start_fn=lambda sk, p: gestartet.append((sk, p)),
                       port=port, host="127.0.0.1", pin_fn=lambda: None)
    check("startet", V2.start() and V2.laeuft())
    basis = "http://127.0.0.1:%d" % port

    def holen(pfad, daten=None, kopf=None, methode=None):
        k = {"X-Dragend": "1"}
        k.update(kopf or {})
        r = urllib.request.Request(basis + pfad, data=daten, headers=k,
                                   method=methode)
        try:
            with urllib.request.urlopen(r, timeout=10) as a:
                return a.status, a.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    s, b = holen("/")
    check("die Seite", s == 200 and b"<title>Dragend" in b)
    s, b = holen("/api/spiele?sys=SNES")
    check("Spiele als JSON", s == 200 and any(
        x["datei"] == "Super Mario World (USA).sfc" for x in json.loads(b)))
    s, b = holen("/api/hochladen?sys=SNES&ziel=" + urllib.request.quote(
        ziel) + "&name=Neu.sfc", daten=b"12345", methode="POST")
    check("hochladen ueber HTTP", s == 200
          and open(os.path.join(ziel, "Neu.sfc"), "rb").read() == b"12345",
          b)
    s, b = holen("/api/hochladen?sys=SNES&ziel=" + urllib.request.quote(
        ziel) + "&name=Neu.exe", daten=b"12345", methode="POST")
    check("falsche Endung ueber HTTP: 400, nichts geschrieben", s == 400
          and not os.path.exists(os.path.join(ziel, "Neu.exe")))
    s, b = holen("/api/loeschen", json.dumps(
        {"sys": "SNES", "pfad": os.path.join(ziel, "Neu.sfc")}).encode(),
        {"Content-Type": "application/json"})
    kennung = json.loads(b).get("id")
    s2, b2 = holen("/api/papierkorb")
    check("loeschen und Papierkorb ueber HTTP", s == 200 and kennung
          and [x["id"] for x in json.loads(b2)] == [kennung])
    s, b = holen("/api/wiederherstellen", json.dumps(
        {"id": kennung}).encode())
    check("wiederherstellen ueber HTTP", s == 200
          and os.path.isfile(os.path.join(ziel, "Neu.sfc")))
    V2.stop()
    check("stoppt", not V2.laeuft())

    # -----------------------------------------------------------------
    print()
    print("Test 7: die Seite im Browser")
    # -----------------------------------------------------------------
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None
        print("  --   ohne Playwright nicht geprueft")
    if sync_playwright:
        port = frei_port()
        V3 = VW.Verwaltung(B, start_fn=lambda sk, p: gestartet.append(
            (sk, p)), port=port, host="127.0.0.1", pin_fn=lambda: None)
        V3.start()
        hochlade = os.path.join(TMP, "Pilotwings (USA).sfc")
        datei(hochlade, b"pw")
        try:
            with sync_playwright() as pw:
                br = pw.chromium.launch()
                seite = br.new_page()
                fehler = []
                seite.on("pageerror", lambda e: fehler.append(str(e)))
                seite.on("dialog", lambda d: d.accept())
                seite.goto("http://127.0.0.1:%d/" % port)
                seite.wait_for_selector("#system option[value=SNES]",
                                        state="attached")
                seite.select_option("#system", "SNES")
                seite.wait_for_function(
                    "document.querySelectorAll('#liste .namelink').length >= 4")
                namen = seite.locator("#liste .namelink").all_text_contents()
                # Build 388: die Liste zeigt den Anzeigenamen (ohne
                # Klammern), den Dateinamen als zweite Zeile
                check("Liste im Browser", "Super Mario World" in namen
                      and "Neu" in namen, namen)
                import re as _re
                zeile = seite.locator("#liste tr").filter(
                    has=seite.locator(".namelink", has_text=_re.compile(
                        "^Neu$")))
                zeile.locator("button", has_text="Am Fernseher").click()
                seite.wait_for_timeout(300)
                check("Am Fernseher: Auftrag", gestartet[-1] == (
                    "SNES", os.path.join(ziel, "Neu.sfc")), gestartet[-1:])
                zeile.locator("button", has_text="Löschen").click()
                seite.wait_for_timeout(400)
                check("Loeschen im Browser (mit Rueckfrage)",
                      not os.path.exists(os.path.join(ziel, "Neu.sfc")))
                seite.click("#tab-pk")
                seite.wait_for_selector("#pk-liste tr")
                seite.locator("#pk-liste button",
                              has_text="Wiederherstellen").click()
                seite.wait_for_timeout(400)
                check("Wiederherstellen im Browser",
                      os.path.isfile(os.path.join(ziel, "Neu.sfc")))
                seite.click("#tab-spiele")
                seite.wait_for_function(
                    "document.querySelectorAll('#liste .namelink').length >= 4")
                seite.set_input_files("#dateien", hochlade)
                seite.wait_for_selector("text=Pilotwings (USA)",
                                        timeout=5000)
                check("Hochladen im Browser",
                      open(os.path.join(ziel, "Pilotwings (USA).sfc"),
                           "rb").read() == b"pw")
                check("keine Skriptfehler", not fehler, fehler)
                br.close()
        finally:
            V3.stop()

    # -----------------------------------------------------------------
    print()
    print("Test 8: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    check("Standard AUS: kein Server", fe.verwaltung is None
          and not VW.an())
    gelaufen = []
    fe.run_core = lambda mgl, label=None, syskey=None, ra=False, \
        vorfuehrung=None: gelaufen.append((open(mgl).read(), label, syskey))
    fe._computer_hinweis = lambda sk, ext, rom: True
    import fe.launch as LA
    _tmp = LA.MGL_TMP
    LA.MGL_TMP = os.path.join(TMP, "start.mgl")
    _cg = fm.CORES.aufloesen_spiel
    fm.CORES.aufloesen_spiel = lambda rom, sk, rbf: rbf
    # "Zuletzt gespielt" nicht auf die Karte des Pruefstands schreiben -
    # sonst stehen in den folgenden Tests "Weiterspielen"/"Zuletzt
    # gespielt" auf der Hauptseite (so beim Bauen passiert).
    _rr = fm.record_recent
    gemerkt = []
    fm.record_recent = lambda label, arg: gemerkt.append(label)
    try:
        fe._fern_auftrag_setzen("SNES", smw)
        fe.inp.read_action = lambda timeout=None: None
        act = fe.next_action()
        check("next_action(): 'fern_start'", act == "fern_start", act)
        check("gestartet auf dem normalen Weg (SNES index 1)",
              fe._fern_starten() and gelaufen
              and 'index="1"' in gelaufen[0][0]
              and gelaufen[0][1:] == ("Super Mario World (USA)", "SNES"),
              gelaufen)
        check("der Auftrag ist danach weg", fe._fern_auftrag is None)
        fe._fern_auftrag = ("SNES", smw, fm.time.monotonic()
                            - fe.FERN_HOECHSTENS_SEK - 1)
        check("alter Auftrag (waehrend eines Spiels): verfaellt",
              not fe._fern_starten() and len(gelaufen) == 1)
        fe._fern_auftrag_setzen("SNES", os.path.join(G, "SNES", "Zelda.zip"))
        check("ZIP: nicht gestartet", not fe._fern_starten()
              and len(gelaufen) == 1)
        check("Zuletzt gespielt vermerkt", gemerkt
              == ["Super Mario World (USA)"], gemerkt)
    finally:
        LA.MGL_TMP = _tmp
        fm.CORES.aufloesen_spiel = _cg
        fm.record_recent = _rr
    _port = VW.PORT
    VW.PORT = frei_port()
    try:
        fe._refresh_system_category = lambda: None
        # Laufen viele Pruefungen gleichzeitig, kann ein eben freier Port
        # schon wieder vergeben sein - dann mit einem anderen.
        for _ in range(5):
            if fe._verwaltung_starten():
                break
            VW.PORT = frei_port()
        check("einschalten startet den Server", fe.verwaltung is not None
              and fe.verwaltung.laeuft())
        fe._verwaltung_stoppen()
        check("ausschalten stoppt ihn", fe.verwaltung is None)
    finally:
        VW.PORT = _port
    base = os.path.dirname(H.FRONTEND_PY)
    mq = open(os.path.join(base, "fe", "menu.py"), encoding="utf-8").read()
    teil = mq.split('(t("sys_netzwerk"), "netzwerk", None),')[1]
    zeilen = [z.strip() for z in teil.split("\n")
              if z.strip() and not z.strip().startswith("#")][:2]
    check("Menue: nach Netzwerk, Schalter und PIN", zeilen == [
        '(_verwaltung_label(), "verwaltung", None),',
        '(_verwaltung_pin_label(), "verwaltung_pin", None),'], zeilen)
    import fe.menu as M
    VW.umschalten()
    lab = M._verwaltung_label()
    VW.umschalten()
    check("Beschriftung: AUS / AN mit Adresse",
          M._verwaltung_label() == TR.t("sys_verwaltung_aus")
          and ":%d" % VW.PORT in lab, lab)
    p = VW.pin_umschalten()
    check("PIN: vier Ziffern, in der Beschriftung, wieder aus",
          p and len(p) == 4 and p.isdigit() and p in M._verwaltung_pin_label()
          and VW.pin_umschalten() is None and VW.pin() is None)
    fq = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("Schalter angebunden", 'elif kind == "verwaltung":' in fq
          and 'elif kind == "verwaltung_pin":' in fq)
    import fe.system_texte as ST
    check("Systemtexte (40-420 Zeichen, Vorgabe AUS)", all(
        ST.erklaerung_zu(k) and 40 <= len(ST.erklaerung_zu(k)[1]["text"])
        <= 420 and ST.erklaerung_zu(k)[1]["vorgabe"] == "AUS"
        for k in ("verwaltung", "verwaltung_pin")))
    import fe.vorfuehrung as VF
    check("Vorfuehrung", all(sum(k in g[3] for g in VF.GRUPPEN) == 1
                             for k in ("verwaltung", "verwaltung_pin")))
    fehlt = [k for k in TR.TRANSLATIONS if (k.startswith("vw_") or
             k.startswith("sys_verwaltung")) and not (
                 TR.TRANSLATIONS[k].get("de") and TR.TRANSLATIONS[k].get(
                     "en"))]
    check("Texte de/en", not fehlt, fehlt)
    # -----------------------------------------------------------------
    print()
    print("Test 9: Stufe 2 - Cover, Name, Favorit (Build 388)")
    # -----------------------------------------------------------------
    import struct as _st
    import zlib as _zl
    import fe.naming as NAM
    import fe.game_state as GS
    _fav = GS.FAVORITES_FILE
    GS.FAVORITES_FILE = os.path.join(TMP, "favorites.json")
    ART_HD = os.path.join(TMP, "art_hd")
    ART = os.path.join(TMP, "art")
    B2 = VW.Bestand(SYS, wurzeln, art_basen=(ART_HD, ART))
    mario = os.path.join(G, "SNES", "Super Mario World (USA).sfc")
    try:
        check("ohne Cover: None", B2.cover("SNES", mario) is None)
        os.makedirs(os.path.join(ART, "SNES"))
        pix = bytes([10, 20, 30, 0]) * 4                 # 2x2, BGRA
        with open(os.path.join(ART, "SNES",
                               "Super Mario World (USA).art"), "wb") as f_:
            f_.write(b"ART1" + _st.pack("<HH", 2, 2) + _zl.compress(pix))
        import fe.art as FA
        FA.docs_caches_leeren()
        c = B2.cover("SNES", mario)
        check("unser .art kommt als PNG", c and c[0] == "image/png"
              and c[1][:8] == b"\x89PNG\r\n\x1a\n", c and c[0])
        # BGRA (10, 20, 30) -> RGBA (30, 20, 10, 255), Alpha deckend
        _i = c[1].index(b"IDAT")
        _laenge = _st.unpack(">I", c[1][_i - 4:_i])[0]
        _roh = _zl.decompress(c[1][_i + 4:_i + 4 + _laenge])
        check("... mit den richtigen Farben (BGRA -> RGBA, deckend)",
              _roh[:9] == bytes([0, 30, 20, 10, 255, 30, 20, 10, 255]),
              list(_roh[:9]))
        for unsinn in (b"", b"GIF89a....", b"x" * (VW.COVER_MAX + 1)):
            try:
                B2.cover_setzen("SNES", mario, unsinn)
                check("kein JPEG/PNG: abgelehnt", False)
            except ValueError:
                pass
        check("leer, GIF, zu gross: abgelehnt", not os.path.exists(
            os.path.join(ART_HD, "SNES")))
        try:
            B2.cover_setzen("SNES", draussen, b"\x89PNG\r\n\x1a\nxx")
            check("Cover fuer eine Datei ausserhalb: abgelehnt", False)
        except ValueError:
            check("Cover fuer eine Datei ausserhalb: abgelehnt", True)
        png = c[1]
        ziele = B2.cover_setzen("SNES", mario, png)
        check("in beide Cover-Ordner, das alte .art beiseite",
              sorted(ziele) == sorted([
                  os.path.join(ART_HD, "SNES", "Super Mario World (USA).png"),
                  os.path.join(ART, "SNES", "Super Mario World (USA).png")])
              and os.path.isfile(os.path.join(
                  ART, "SNES", "Super Mario World (USA).art" + VW.COVER_ALT))
              and not os.path.exists(os.path.join(
                  ART, "SNES", "Super Mario World (USA).art")), ziele)
        FA.docs_caches_leeren()
        c2 = B2.cover("SNES", mario)
        check("danach: das neue (PNG unveraendert)", c2 == ("image/png", png))
        jpg = b"\xff\xd8\xff\xe0" + b"0" * 20
        B2.cover_setzen("SNES", mario, jpg)
        check("JPEG ersetzt PNG, das PNG liegt beiseite", os.path.isfile(
            os.path.join(ART_HD, "SNES", "Super Mario World (USA).jpg"))
            and os.path.isfile(os.path.join(
                ART_HD, "SNES", "Super Mario World (USA).png" + VW.COVER_ALT)))
        # Name
        check("Name setzen", B2.name_setzen("SNES", mario,
                                            "  Super Mario World\x07 ")
              == "Super Mario World" and NAM.eigene_namen()
              == {"Super Mario World (USA)": "Super Mario World"})
        B2.name_setzen("SNES", mario, "SMW - Das Original")
        NAM.eigene_namen_neu()
        check("display_name nimmt den eigenen Namen",
              NAM.display_name("Super Mario World (USA)")
              == "SMW - Das Original")
        sp = {x["pfad"]: x for x in B2.spiele("SNES")}
        check("die Liste nennt ihn", sp[mario]["anzeige"]
              == "SMW - Das Original")
        check("leer: wieder der Dateiname", B2.name_setzen(
            "SNES", mario, "") is None and NAM.eigene_namen() == {})
        NAM.eigene_namen_neu()
        check("... und display_name wie vorher",
              NAM.display_name("Super Mario World (USA)")
              == "Super Mario World")
        # Favorit
        check("Favorit an", B2.favorit("SNES", mario) is True
              and [x[0] for x in GS.load_favorites()]
              == ["Super Mario World (USA)"])
        fav_arg = GS.load_favorites()[0][2]
        check("... mit den Startdaten der Liste (SNES index 1)",
              list(fav_arg) == [mario, ".sfc", "SNES", "_Console/SNES",
                                [2, "f", 1]], fav_arg)
        check("die Liste nennt ihn als Favorit", {
            x["pfad"]: x for x in B2.spiele("SNES")}[mario]["favorit"])
        check("Favorit aus", B2.favorit("SNES", mario) is False
              and GS.load_favorites() == [])
        # ueber die Anfrage
        arten = []
        V4 = VW.Verwaltung(B2, pin_fn=lambda: None,
                           geaendert_fn=arten.append)
        st = V4.anfrage("GET", "/api/cover?sys=SNES&pfad="
                        + urllib.request.quote(mario), K, "192.168.1.2")
        check("GET /api/cover", st[0] == 200 and st[1] == "image/jpeg")
        gelesen = []

        def lese(n):
            gelesen.append(n)
            return png[:n]
        st = V4.anfrage("POST", "/api/cover?sys=SNES&pfad="
                        + urllib.request.quote(draussen),
                        dict(KP, **{"Content-Length": str(len(png))}),
                        "192.168.1.2", None, lese)
        check("Cover fuer Unerlaubtes: 400, ohne den Inhalt zu lesen",
              st[0] == 400 and gelesen == [])
        st = V4.anfrage("POST", "/api/cover?sys=SNES&pfad="
                        + urllib.request.quote(mario),
                        dict(KP, **{"Content-Length": str(len(png))}),
                        "192.168.1.2", None, lese)
        V4.anfrage("POST", "/api/name", KP, "192.168.1.2",
                   {"sys": "SNES", "pfad": mario, "name": "X"})
        V4.anfrage("POST", "/api/favorit", KP, "192.168.1.2",
                   {"sys": "SNES", "pfad": mario})
        check("Cover, Name, Favorit ueber die Anfrage - das Frontend "
              "erfaehrt es", st[0] == 200 and arten
              == ["cover", "namen", "favoriten"], (st[0], arten))
        # im Frontend
        fe2 = H.make_frontend(page=1)
        fe2._verwaltung_geaendert("namen")
        fe2._verwaltung_geaendert("favoriten")
        fe2._verwaltung_geaendert("cover")
        fe2.inp.read_action = lambda timeout=None: None
        check("next_action(): 'verwaltung_neu'",
              fe2.next_action() == "verwaltung_neu")
        fe2._favorites_set = set()          # als waere es vorher gewesen
        fm.ART.scaled = {("x", "box", 1, 1): (1, 1, b"1234")}
        fm.ART.scaled_order = [("x", "box", 1, 1)]
        FA._art_index_cache[("a", "b")] = {"x": "y"}
        arten2 = fe2._verwaltung_uebernehmen()
        check("uebernommen: Name, Favorit, Cover-Zwischenspeicher leer",
              arten2 == {"namen", "favoriten", "cover"}
              and NAM.display_name("Super Mario World (USA)") == "X"
              and "Super Mario World (USA)" in fe2._favorites_set
              and fm.ART.scaled == {} and FA._art_index_cache == {}
              and fe2._vw_geaendert == set(), arten2)
        check("danach nichts mehr zu tun", not fe2._vw_geaendert)
        # im Browser
        if sync_playwright:
            port = frei_port()
            V5 = VW.Verwaltung(B2, port=port, host="127.0.0.1",
                               pin_fn=lambda: None, geaendert_fn=arten.append)
            V5.start()
            bild = os.path.join(TMP, "cover.png")
            with open(bild, "wb") as f_:
                f_.write(png)
            try:
                with sync_playwright() as pw:
                    br = pw.chromium.launch()
                    seite = br.new_page()
                    fehler = []
                    seite.on("pageerror", lambda e: fehler.append(str(e)))
                    seite.on("dialog", lambda d: d.accept())
                    seite.goto("http://127.0.0.1:%d/" % port)
                    seite.wait_for_selector("#system option[value=SNES]",
                                            state="attached")
                    seite.select_option("#system", "SNES")
                    seite.wait_for_selector(".namelink >> text=X")
                    zeile = seite.locator("#liste tr", has=seite.locator(
                        ".namelink", has_text="X"))
                    zeile.locator(".stern").click()
                    seite.wait_for_timeout(400)
                    check("Stern im Browser: Favorit umgeschaltet",
                          [x[0] for x in GS.load_favorites()] == [])
                    zeile.locator(".namelink").click()
                    seite.wait_for_selector("#details", state="visible")
                    seite.fill("#d-name", "Mario Welt")
                    seite.click("#d-name-ok")
                    seite.wait_for_timeout(400)
                    check("Name im Browser", NAM.eigene_namen()
                          == {"Super Mario World (USA)": "Mario Welt"})
                    seite.set_input_files("#d-coverdatei", bild)
                    seite.wait_for_selector("#d-bild img", timeout=5000)
                    check("Cover im Browser hochgeladen und gezeigt",
                          open(os.path.join(ART_HD, "SNES",
                                            "Super Mario World (USA).png"),
                               "rb").read() == png)
                    check("keine Skriptfehler (Details)", not fehler, fehler)
                    br.close()
            finally:
                V5.stop()
    finally:
        GS.FAVORITES_FILE = _fav
        NAM.eigene_namen_neu()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
