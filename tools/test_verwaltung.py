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
    # Port 0: der Server nimmt einen freien und sagt, welchen - laufen
    # viele Pruefungen gleichzeitig, kann ein vorher ermittelter "freier"
    # Port sonst schon einem anderen Server gehoeren.
    V2 = VW.Verwaltung(B, start_fn=lambda sk, p: gestartet.append((sk, p)),
                       port=0, host="127.0.0.1", pin_fn=lambda: None)
    check("startet", V2.start() and V2.laeuft() and V2.port > 0)
    port = V2.port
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
        V3 = VW.Verwaltung(B, start_fn=lambda sk, p: gestartet.append(
            (sk, p)), port=0, host="127.0.0.1", pin_fn=lambda: None)
        V3.start()
        port = V3.port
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
        _crt = fm.crt_menu_active
        try:
            fm.crt_menu_active = lambda: True
            _p1 = fe.verwaltung.profil_fn() if fe.verwaltung else None
            fm.crt_menu_active = lambda: False
            _p2 = fe.verwaltung.profil_fn() if fe.verwaltung else None
        finally:
            fm.crt_menu_active = _crt
        check("Boxart-Profil wie die Anzeige: CRT sd, sonst hd",
              (_p1, _p2) == ("sd", "hd"), (_p1, _p2))
        check("auf dem Port aus VW.PORT (zur Laufzeit gelesen)",
              fe.verwaltung is not None and fe.verwaltung.port == VW.PORT
              and VW.PORT != 8090, (VW.PORT, getattr(fe.verwaltung,
                                                     "port", None)))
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
        # Build 394: das Cover zu einem NAMEN (Bewertungen in Dragend PC)
        check("cover_nach_name: dasselbe Cover wie ueber den Pfad",
              B2.cover_nach_name("SNES", "Super Mario World (USA)")
              == B2.cover("SNES", mario)
              and B2.cover_nach_name("SNES", "Gibt Es Nicht") is None)
        schlecht = []
        for sk_, n_ in (("SNES", "../SNES/Super Mario World (USA)"),
                        ("SNES", "SNES/Super Mario World (USA)"),
                        ("SNES", "a\\b"), ("SNES", ".versteckt"),
                        ("SNES", ""), ("SNES", "   "), ("SNES", "x\x00"),
                        ("SNES", "x" * (VW.NAME_MAX + 1)),
                        ("GIBTSNICHT", "Super Mario World (USA)"),
                        ("SNES", None)):
            try:
                B2.cover_nach_name(sk_, n_)
                schlecht.append((sk_, n_))
            except ValueError:
                pass
        check("cover_nach_name: Pfade, Versteckte, Leeres, zu Langes, "
              "fremdes System abgelehnt", not schlecht, schlecht)
        st = V4.anfrage("GET", "/api/cover_bild?sys=SNES&name="
                        + urllib.request.quote("Super Mario World (USA)"),
                        K, "192.168.1.2")
        st_n = V4.anfrage("GET", "/api/cover_bild?sys=SNES&name=Nichts",
                          K, "192.168.1.2")
        st_b = V4.anfrage("GET", "/api/cover_bild?sys=SNES&name="
                          + urllib.request.quote("../x"), K, "192.168.1.2")
        check("GET /api/cover_bild: 200 mit Bild, 404 'kein Cover', "
              "400 bei Pfad", st[0] == 200 and st[1] == "image/jpeg"
              and st_n[0] == 404 and json.loads(st_n[2]) == {
                  "fehler": "kein Cover"} and st_b[0] == 400, (st[:2], st_n,
                                                               st_b))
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
            V5 = VW.Verwaltung(B2, port=0, host="127.0.0.1",
                               pin_fn=lambda: None, geaendert_fn=arten.append)
            V5.start()
            port = V5.port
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
        try:
            os.remove(NAM.EIGENE_NAMEN_FILE)
        except OSError:
            pass
        NAM.eigene_namen_neu()

    # -----------------------------------------------------------------
    print()
    print("Test 10: Stufe 3 - Cover-Abgleich, Statistik, Boxart (Build 389)")
    # -----------------------------------------------------------------
    import time as _time
    import fe.art as FA
    import fe.playtime as PT
    A_HD = os.path.join(TMP, "a3_hd")
    A_SD = os.path.join(TMP, "a3_sd")
    B3 = VW.Bestand(SYS, wurzeln, art_basen=(A_HD, A_SD))
    FA.docs_caches_leeren()
    _fremd = FA.fremdquellen_enabled
    FA.fremdquellen_enabled = lambda: False
    try:
        st = B3.cover_stand("SNES")
        alle = st["spiele"]
        check("ohne Cover: alle fehlen", st["mit"] == 0
              and len(st["fehlend"]) == alle and alle >= 4, st["mit"])
        os.makedirs(os.path.join(A_SD, "SNES"))
        open(os.path.join(A_SD, "SNES", "ActRaiser (USA).png"), "wb").write(
            b"\x89PNG\r\n\x1a\nx")
        FA.docs_caches_leeren()
        st = B3.cover_stand("SNES")
        check("ein Cover in art/: zaehlt, steht nicht bei den fehlenden",
              st["mit"] == 1 and "ActRaiser (USA)" not in
              [x["name"] for x in st["fehlend"]], (st["mit"], alle))
        check("Boxart-Download: SNES ja; SMW-Hacks, Tracker, Game & Watch "
              "nein (keine Datenbank)", st["boxart"] is True
              and B3.cover_stand("SMW_HACKS")["boxart"] is False
              and not B3.boxart_moeglich("SNES_ALTTP_TRACKER")
              and not B3.boxart_moeglich("GAMENWATCH")
              and not B3.boxart_moeglich("GIBTSNICHT"))
        hd_bild = os.path.join(A_HD, "SNES", "Super Mario World (USA).jpg")
        datei(hd_bild, b"\xff\xd8\xffx")
        FA.docs_caches_leeren()
        check("ein Cover nur in art_hd/: zaehlt auch",
              B3.cover_stand("SNES")["mit"] == 2)
        os.remove(hd_bild)
        FA.docs_caches_leeren()
        # Vorrang beim aehnlichen Namen: das Spiel OHNE Cover - auch wenn
        # das mit Cover in der Liste vorn steht. (Das Frontend selbst
        # zeigt einer anderen Region meist dasselbe Cover - cover_bekannt
        # saehe dann beide als versorgt; hier also _cover_da gestellt.)
        F4 = os.path.join(TMP, "f4")
        datei(os.path.join(F4, "games", "SNES", "Contra (Europe).sfc"))
        datei(os.path.join(F4, "games", "SNES", "Contra (USA).sfc"))
        B4 = VW.Bestand(SYS, lambda: [F4], art_basen=(
            os.path.join(TMP, "a4_hd"), os.path.join(TMP, "a4_sd")))
        B4._cover_da = lambda sk_, stamm_: stamm_ == "Contra (Europe)"
        check("aehnlich: das Spiel ohne Cover hat Vorrang",
              [os.path.basename(x["pfad"]) for x in B4.cover_zuordnen(
                  "SNES", ["Contra (Japan).png"])] == ["Contra (USA).sfc"]
              and [x["name"] for x in B4.spiele("SNES")][0]
              == "Contra (Europe)")
        try:
            B3.cover_stand("GIBTSNICHT")
            check("unbekanntes System: abgelehnt", False)
        except ValueError:
            check("unbekanntes System: abgelehnt", True)
        z = B3.cover_zuordnen("SNES", [
            "Super Mario World (USA).png", "super mario world (Europe).jpg",
            "ActRaiser (Japan).png", "Unbekannt.png", "liesmich.txt",
            "../../geheim.png", "Super Mario World (USA).txt"])
        kurz = [(x["datei"], x["art"],
                 os.path.basename(x["pfad"]) if x["pfad"] else None)
                for x in z]
        check("zuordnen: genau, aehnlich, keiner; nur Bilder; nur der Name",
              kurz == [
                  ("Super Mario World (USA).png", "genau",
                   "Super Mario World (USA).sfc"),
                  ("super mario world (Europe).jpg", "aehnlich",
                   "Super Mario World (USA).sfc"),
                  ("ActRaiser (Japan).png", "aehnlich",
                   "ActRaiser (USA).sfc"),
                  ("Unbekannt.png", None, None),
                  ("liesmich.txt", None, None),
                  ("geheim.png", None, None),
                  ("Super Mario World (USA).txt", None, None)], kurz)
        try:
            B3.cover_zuordnen("SNES", ["x.png"] * (VW.ZUORDNEN_MAX + 1))
            check("zu viele Namen: abgelehnt", False)
        except ValueError:
            check("zu viele Namen: abgelehnt", True)
    finally:
        FA.fremdquellen_enabled = _fremd
        FA.docs_caches_leeren()
    # Statistik
    _pt = (PT.PLAYTIME_FILE, PT.DIARY_FILE, PT.PLAYTIME_YEARLY_FILE,
           PT.FIRST_PLAYED_FILE)
    PT.PLAYTIME_FILE = os.path.join(TMP, "playtime.json")
    PT.DIARY_FILE = os.path.join(TMP, "diary.json")
    PT.PLAYTIME_YEARLY_FILE = os.path.join(TMP, "yearly.json")
    PT.FIRST_PLAYED_FILE = os.path.join(TMP, "first.json")
    try:
        leer = B3.statistik()
        check("ohne Daten: Nullen, 30 Tage, kein Jahr",
              leer["gesamt_sekunden"] == 0 and len(leer["tage"]) == 30
              and leer["jahr"] is None and leer["top_zeit"] == [])
        json.dump({"Super Mario World (USA)": {"seconds": 7200,
                                              "launches": 3,
                                              "syskey": "SNES"},
                   "Zelda": {"seconds": 600, "launches": 9,
                             "syskey": "NES"},
                   "Alt": 120}, open(PT.PLAYTIME_FILE, "w"))
        heute = _time.strftime("%Y-%m-%d")
        json.dump({heute: [{"name": "Zelda", "syskey": "NES",
                            "seconds": 300},
                           {"name": "Zelda", "syskey": "NES",
                            "seconds": 300}]}, open(PT.DIARY_FILE, "w"))
        jahr = _time.strftime("%Y")
        json.dump({jahr: {"seconds": 7800, "launches": 12,
                          "games": {"Super Mario World (USA)": 7200,
                                    "Zelda": 600},
                          "systems": {"SNES": 7200, "NES": 600}}},
                  open(PT.PLAYTIME_YEARLY_FILE, "w"))
        st = B3.statistik()
        check("Summen", st["gesamt_sekunden"] == 7920
              and st["gesamt_starts"] == 12 and st["spiele"] == 3
              and st["systeme"] == 2, (st["gesamt_sekunden"],
                                       st["gesamt_starts"], st["spiele"],
                                       st["systeme"]))
        check("Top Zeit: Anzeigename und System",
              [(x["name"], x["system"]) for x in st["top_zeit"]][:2]
              == [("Super Mario World", "SNES"), ("Zelda", "NES")],
              st["top_zeit"][:2])
        check("Top Starts: Zelda vorn", st["top_starts"][0]["name"]
              == "Zelda" and st["top_starts"][0]["starts"] == 9)
        check("je System", [(s_["system"], s_["sekunden"])
                            for s_ in st["je_system"]]
              == [("SNES", 7200), ("NES", 600), ("?", 120)],
              st["je_system"])
        check("die letzten 30 Tage: heute zuletzt, beide Sitzungen",
              st["tage"][-1] == {"tag": heute, "sekunden": 600,
                                 "spiele": ["Zelda"]}
              and all(t["sekunden"] == 0 for t in st["tage"][:-1]),
              st["tage"][-1])
        check("das Jahr: Anzeigename und Systemname",
              st["jahr"]["top_game"] == "Super Mario World"
              and st["jahr"]["favorite_system"] == "SNES"
              and st["jahr"]["total_seconds"] == 7800, st["jahr"])
        V6 = VW.Verwaltung(B3, pin_fn=lambda: None)
        st6 = V6.anfrage("GET", "/api/statistik", K, "192.168.1.2")
        check("GET /api/statistik", st6[0] == 200 and json.loads(
            st6[2])["gesamt_starts"] == 12)
        _zwoelf = {"Spiel %02d" % i: {"seconds": 100 + i, "launches": i + 1,
                                      "syskey": "NES"} for i in range(12)}
        # gestartet, aber keine Sekunde gespielt: zaehlt nicht als gespielt
        _zwoelf["Nie"] = {"seconds": 0, "launches": 1, "syskey": "NES"}
        json.dump(_zwoelf, open(PT.PLAYTIME_FILE, "w"))
        st = B3.statistik()
        check("Bestenlisten: je zehn, die groessten zuerst",
              len(st["top_zeit"]) == 10 and len(st["top_starts"]) == 10
              and st["top_zeit"][0]["name"] == "Spiel 11"
              and st["top_starts"][-1]["name"] == "Spiel 02"
              and st["spiele"] == 12)
    finally:
        (PT.PLAYTIME_FILE, PT.DIARY_FILE, PT.PLAYTIME_YEARLY_FILE,
         PT.FIRST_PLAYED_FILE) = _pt
    # Boxart-Lauf mit einem nachgebauten Skript
    skript = os.path.join(TMP, "boxart_test.py")
    with open(skript, "w") as f_:
        f_.write("import sys, time\n"
                 "print('Profil:', sys.argv[1], 'System:', sys.argv[2])\n"
                 "sys.stdout.write('Fortschritt 1/2\\rFortschritt 2/2\\n')\n"
                 "time.sleep(float(sys.argv[3]) if len(sys.argv) > 3 "
                 "else 0.5)\n"
                 "print('Fertig')\n")
    fertig = []
    lauf = VW.BoxartLauf(skript=skript, log=os.path.join(TMP, "bx.log"),
                         fertig_fn=lambda: fertig.append(1))
    for falsch in (("../x", "hd"), ("SNES", "xl")):
        try:
            lauf.starten(*falsch)
            check("ungueltig: abgelehnt", False)
        except ValueError:
            pass
    check("ungueltiges System/Profil: abgelehnt", lauf.proc is None)
    lauf.starten("SNES", "hd")
    try:
        lauf.starten("NES", "hd")
        check("ein zweiter Lauf: abgelehnt", False)
    except ValueError as e:
        check("ein zweiter Lauf, solange einer laeuft: abgelehnt",
              "SNES" in str(e))
    ende = _time.time() + 15
    while not fertig and _time.time() < ende:
        _time.sleep(0.05)
    sd = lauf.stand()
    check("fertig gemeldet; Ausgabe (Fortschritt: der letzte Stand)",
          fertig == [1] and not sd["laeuft"] and sd["code"] == 0
          and sd["zeilen"] == ["Profil: hd System: SNES",
                               "Fortschritt 2/2", "Fertig"], sd)
    try:
        VW.BoxartLauf(skript=os.path.join(TMP, "fehlt.py")).starten(
            "SNES", "hd")
        check("ohne Skript: abgelehnt", False)
    except ValueError:
        pass
    arten3 = []
    V7 = VW.Verwaltung(B3, pin_fn=lambda: None, profil_fn=lambda: "sd",
                       geaendert_fn=arten3.append,
                       boxart=VW.BoxartLauf(skript=skript,
                                            log=os.path.join(TMP, "b2.log"),
                                            fertig_fn=lambda: arten3.append(
                                                "cover")))
    check("boxart_laden: unbekanntes System 400", V7.anfrage(
        "POST", "/api/boxart_laden", KP, "192.168.1.2",
        {"sys": "GIBTSNICHT"})[0] == 400)
    st_smw = V7.anfrage("POST", "/api/boxart_laden", KP, "192.168.1.2",
                        {"sys": "SMW_HACKS"})
    check("boxart_laden: System ohne Datenbank 400, nichts gestartet",
          st_smw[0] == 400 and not V7.boxart.stand()["laeuft"]
          and V7.boxart.stand()["system"] is None, st_smw)
    st7 = V7.anfrage("POST", "/api/boxart_laden", KP, "192.168.1.2",
                     {"sys": "SNES"})
    ende = _time.time() + 15
    while "cover" not in arten3 and _time.time() < ende:
        _time.sleep(0.05)
    sd = json.loads(V7.anfrage("GET", "/api/boxart_stand", K,
                               "192.168.1.2")[2])
    check("ueber die Anfrage: mit dem Profil des Frontends, danach "
          "'cover' an das Frontend", st7[0] == 200 and "cover" in arten3
          and sd["zeilen"][0] == "Profil: sd System: SNES", (st7, sd))
    # im Browser
    if sync_playwright:
        V8 = VW.Verwaltung(B3, port=0, host="127.0.0.1",
                           pin_fn=lambda: None)
        V8.start()
        port = V8.port
        bild_a = os.path.join(TMP, "up", "Super Mario World (Europe).png")
        bild_b = os.path.join(TMP, "up", "Unbekannt.png")
        datei(bild_a, b"\x89PNG\r\n\x1a\nAAAA")
        datei(bild_b, b"\x89PNG\r\n\x1a\nBBBB")
        FA.fremdquellen_enabled = lambda: False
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
                # Schnell umgeschaltet, die Antwort fuer das erste System
                # kommt spaeter: sie darf die Liste nicht ueberschreiben.
                _sp = B3.spiele
                _cs = B3.cover_stand

                def _langsam(sk_, *a_, **k_):
                    if sk_ in ("NES", "SMW_HACKS"):
                        _time.sleep(1.5)
                    return _sp(sk_, *a_, **k_)

                def _langsam_cs(sk_):
                    if sk_ == "SMW_HACKS":
                        _time.sleep(1.5)
                    return _cs(sk_)
                B3.spiele = _langsam
                B3.cover_stand = _langsam_cs
                try:
                    seite.evaluate("""() => { const s = document
                        .getElementById('system');
                        s.value = 'NES'; s.dispatchEvent(new Event('change'));
                        s.value = 'SNES';
                        s.dispatchEvent(new Event('change')); }""")
                    seite.wait_for_timeout(2500)
                    check("schnell umgeschaltet: die Liste zeigt das "
                          "zuletzt gewaehlte System", "ActRaiser" in
                          seite.text_content("#liste"))
                    seite.click("#tab-cover")
                    seite.wait_for_selector("#cv-liste tr[data-sys=SNES]")
                    # erst die Zaehlung der Tabelle abwarten - sonst steht
                    # die Anfrage fuer SMW_HACKS hinter der der Tabelle an
                    seite.wait_for_function("""() => [...document
                        .querySelectorAll('#cv-liste tr')].every(
                        r => r.cells[2].textContent !== '…')""",
                                            timeout=60000)
                    seite.evaluate("""() => { cvWaehlen('SMW_HACKS');
                        cvWaehlen('SNES'); }""")
                    seite.wait_for_timeout(3500)
                    check("Cover: schnell umgeschaltet, SNES bleibt stehen",
                          seite.text_content("#cv-titel").startswith("SNES")
                          and seite.is_visible("#cv-laden"),
                          seite.text_content("#cv-titel"))
                finally:
                    B3.spiele = _sp
                    B3.cover_stand = _cs
                seite.wait_for_selector("#cv-liste tr[data-sys=SNES]")
                seite.wait_for_function(
                    "document.querySelector('#cv-liste tr[data-sys=SNES]')"
                    ".cells[2].textContent !== '…'")
                zeile = seite.locator("#cv-liste tr[data-sys=SNES]")
                check("Cover-Reiter: SNES mit Zahlen", zeile.locator(
                    "td").nth(2).text_content() == "1",
                    zeile.text_content())
                zeile.click()
                seite.wait_for_selector("#cv-fehlend tr")
                check("SNES: Boxart-Knopf sichtbar", seite.is_visible(
                    "#cv-laden"))
                seite.locator("#cv-liste tr[data-sys=SMW_HACKS]").click()
                seite.wait_for_function(
                    "document.getElementById('cv-titel').textContent"
                    ".indexOf('SMW') >= 0")
                check("SMW-Hacks: kein Boxart-Knopf, Hinweis statt dessen",
                      not seite.is_visible("#cv-laden") and "keinen" in
                      seite.text_content("#cv-boxinfo"),
                      seite.text_content("#cv-boxinfo"))
                zeile.click()
                seite.wait_for_function(
                    "document.getElementById('cv-titel').textContent"
                    ".indexOf('SNES') >= 0 && "
                    "!document.getElementById('cv-laden').classList"
                    ".contains('versteckt')")
                seite.set_input_files("#cv-dateien", [bild_a, bild_b])
                seite.wait_for_selector("#cv-vliste tr")
                treffer = seite.locator("#cv-vliste tr").all_text_contents()
                check("Vorschlag: Super Mario World ähnlich, Unbekannt keiner",
                      any("Super Mario World" in t and "ähnlich" in t
                          for t in treffer)
                      and any("Unbekannt.png" in t and "kein Treffer" in t
                              for t in treffer), treffer)
                seite.click("#cv-hoch")
                seite.wait_for_timeout(800)
                check("hochgeladen in beide Cover-Ordner",
                      open(os.path.join(A_HD, "SNES",
                                        "Super Mario World (USA).png"),
                           "rb").read().endswith(b"AAAA"))
                seite.click("#tab-stat")
                seite.wait_for_selector("#st-kacheln .kachel")
                check("Statistik-Reiter: vier Kacheln", seite.locator(
                    "#st-kacheln .kachel").count() == 4)
                check("keine Skriptfehler (Cover, Statistik)", not fehler,
                      fehler)
                br.close()
        finally:
            V8.stop()
            FA.fremdquellen_enabled = _fremd
            FA.docs_caches_leeren()

    # -----------------------------------------------------------------
    print()
    print("Test 11: Arcade und Bewertungen (Build 393)")
    # -----------------------------------------------------------------
    # Nutzer: "arcade fehlt komplett unter system auswahl" und "wäre es
    # noch ganz gut meine eignen bewertungen mir dort ansehen zu können"
    F5 = os.path.join(TMP, "f5")
    AR = os.path.join(F5, "_Arcade")
    datei(os.path.join(AR, "Pac-Man_20230101.mra"), b"<m/>")
    datei(os.path.join(AR, "Galaga.mra"), b"<m/>")
    datei(os.path.join(AR, "_alternatives", "Galaga_20200101.mra"), b"<m/>")
    datei(os.path.join(AR, "cores", "Galaga.rbf"), b"rbf")
    datei(os.path.join(AR, ".versteckt", "Geheim.mra"), b"<m/>")
    os.makedirs(os.path.join(AR, "_Organized", "_1 A-Z"))
    os.symlink(os.path.join(AR, "Pac-Man_20230101.mra"),
               os.path.join(AR, "_Organized", "_1 A-Z", "Pac-Man.mra"))
    # eine Verknuepfung auf eine .mra AUSSERHALB: zaehlt nicht
    datei(os.path.join(TMP, "fremd5", "Fremd.mra"), b"<m/>")
    os.symlink(os.path.join(TMP, "fremd5", "Fremd.mra"),
               os.path.join(AR, "Fremd.mra"))
    datei(os.path.join(F5, "_Console", "NES.rbf"), b"rbf")
    datei(os.path.join(F5, "games", "NES", "Zelda (USA).nes"))
    A5 = (os.path.join(TMP, "a5_hd"), os.path.join(TMP, "a5_sd"))
    B5 = VW.Bestand(SYS, lambda: [F5], art_basen=A5)
    check("die _*Arcade*-Ordner", B5.arcade_ordner() == [AR]
          and B5.bekannt("ARCADE") and not VW.Bestand(
              SYS, lambda: [os.path.join(TMP, "leer5")]).bekannt("ARCADE"))
    sp = B5.spiele("ARCADE")
    check("Arcade-Spiele: .mra ohne Datum, je Name einmal, keine "
          "Verknuepfungen, nichts Verstecktes, keine .rbf",
          [x["name"] for x in sp] == ["Galaga", "Pac-Man"]
          and os.path.basename(sp[0]["pfad"]) == "Galaga.mra",
          [(x["name"], x["pfad"]) for x in sp])
    ue = {e["key"]: e for e in B5.uebersicht()}
    check("Uebersicht: Arcade nur fuer Cover (keine Ziele)",
          ue["ARCADE"]["nur_cover"] is True and ue["ARCADE"]["ziele"] == []
          and ue["ARCADE"]["name"] == "Arcade" and "nur_cover" not in
          ue["NES"])
    FA.fremdquellen_enabled = lambda: False
    try:
        FA.docs_caches_leeren()
        st = B5.cover_stand("ARCADE")
        check("cover_stand: Arcade, Boxart-Download moeglich",
              st["name"] == "Arcade" and st["spiele"] == 2 and st["mit"] == 0
              and st["boxart"] is True)
        png = b"\x89PNG\r\n\x1a\n" + bytes(20)
        ziele = B5.cover_setzen("ARCADE", sp[1]["pfad"], png)
        check("Cover setzen: <art>/ARCADE/<Name ohne Datum>.png in beiden",
              sorted(ziele) == sorted(os.path.join(b, "ARCADE", "Pac-Man.png")
                                      for b in A5))
        st = B5.cover_stand("ARCADE")
        check("cover_nach_name: Arcade (Name ohne Datum)",
              B5.cover_nach_name("ARCADE", "Pac-Man") == ("image/png", png)
              and B5.cover_nach_name("ARCADE", "Galaga") is None)
        check("... und sofort mitgezaehlt (Cover-Index vergessen)",
              st["mit"] == 1 and [x["name"] for x in st["fehlend"]]
              == ["Galaga"], st)
        check("Zuordnen geht auch fuer Arcade",
              [z["art"] for z in B5.cover_zuordnen(
                  "ARCADE", ["Galaga (World).png", "Galaga.jpg"])]
              == ["aehnlich", "genau"])
    finally:
        FA.fremdquellen_enabled = _fremd
        FA.docs_caches_leeren()
    abgelehnt = []
    for name, fn in (
            ("Name", lambda: B5.name_setzen("ARCADE", sp[0]["pfad"], "X")),
            ("Favorit", lambda: B5.favorit("ARCADE", sp[0]["pfad"])),
            ("Papierkorb", lambda: B5.in_papierkorb("ARCADE",
                                                     sp[0]["pfad"])),
            ("fremde .mra", lambda: B5.cover_setzen(
                "ARCADE", os.path.join(TMP, "fremd5", "Fremd.mra"), png)),
            ("rbf", lambda: B5.cover_setzen(
                "ARCADE", os.path.join(AR, "cores", "Galaga.rbf"), png))):
        try:
            fn()
            abgelehnt.append(name + ": ging durch")
        except ValueError:
            pass
    check("Arcade: nur Cover - Name, Favorit, Loeschen abgelehnt; nur .mra "
          "aus den Arcade-Ordnern", not abgelehnt
          and os.path.exists(sp[0]["pfad"]), abgelehnt)
    gest = []
    V9 = VW.Verwaltung(B5, pin_fn=lambda: None,
                       start_fn=lambda *a: gest.append(a),
                       boxart=VW.BoxartLauf(skript=skript,
                                            log=os.path.join(TMP, "b9.log")))
    r9 = V9.anfrage("POST", "/api/start", KP, "192.168.1.2",
                    {"sys": "ARCADE", "pfad": sp[0]["pfad"]})
    rb = V9.anfrage("POST", "/api/boxart_laden", KP, "192.168.1.2",
                    {"sys": "ARCADE"})
    ende9 = _time.time() + 15
    while V9.boxart.laeuft() and _time.time() < ende9:
        _time.sleep(0.05)
    sy9 = json.loads(V9.anfrage("GET", "/api/systeme", K,
                                "192.168.1.2")[2])
    check("API: Arcade nicht am Fernseher starten, Boxart-Download fuer "
          "ARCADE startet, /api/systeme nennt Arcade",
          r9[0] == 400 and not gest and rb[0] == 200
          and V9.boxart.stand()["zeilen"][0] == "Profil: hd System: ARCADE"
          and any(e["key"] == "ARCADE" for e in sy9), (r9, rb))
    # Bewertungen
    import fe.wertungen as W
    _w = (W.DATEI, W.AN_FLAG)
    W.DATEI = os.path.join(TMP, "bewertungen.json")
    W.AN_FLAG = os.path.join(TMP, "wertungen_an")
    PT.PLAYTIME_FILE = os.path.join(TMP, "playtime11.json")
    json.dump({"Super Mario World (USA)": {"seconds": 40 * 3600,
                                          "launches": 30,
                                          "syskey": "SNES"}},
              open(PT.PLAYTIME_FILE, "w"))
    try:
        W.schalter_neu_lesen()
        W.vergessen()
        check("Wertungen aus: an False, leer (Datei nicht gelesen)",
              B5.bewertungen() == {"an": False, "liste": []})
        open(W.AN_FLAG, "w").close()
        W.schalter_neu_lesen()
        # absichtlich NICHT in der Reihenfolge der Wertung gespeichert
        W.speichern("NES", "Zelda (USA)", {"spass": 25})
        W.speichern("ARCADE", "Galaga", {"spass": 88, "credit": 90})
        W.speichern("SNES", "Super Mario World (USA)",
                    {"spass": 94, "grafik": 90, "sound": 92, "steuerung": 95,
                     "fazit": "pflicht", "zweit": 88})
        bw = B5.bewertungen()
        kurz = [(e["anzeige"], e["system"], e["spass"], e["stempel_art"])
                for e in bw["liste"]]
        check("Bewertungen: nach Wertung, mit Anzeige- und Systemnamen, "
              "Stempel (Klassiker ab 90 und 10 h, Hit, Gurke)", kurz == [
                  ("Super Mario World", "SNES", 94, "klassiker"),
                  ("Galaga", "Arcade", 88, "hit"),
                  ("Zelda", "NES", 25, "gurke")], kurz)
        smw = bw["liste"][0]
        check("Einzelwerte uebersetzt, Fazit, Zweitmeinung, Spielzeit",
              smw["werte"] == [["Grafik", 90], ["Sound", 92],
                               ["Steuerung", 95]]
              and smw["fazit"] == "Pflicht!" and smw["zweit"] == 88
              and smw["sekunden"] == 40 * 3600
              and bw["liste"][1]["werte"] == [["Nur noch ein Credit", 90]],
              smw)
        bid = json.load(open(os.path.join(os.path.dirname(VW.HTML),
                                          "LATEST_BUILD.json")))["build_id"]
        check("/api/info nennt den Build (fuer Dragend PC: Frontend zu alt?)",
              json.loads(V9.anfrage("GET", "/api/info", K, "192.168.1.2")[2])
              .get("build") == bid and VW.build_id() == bid and bid)
        r = V9.anfrage("GET", "/api/bewertungen", K, "192.168.1.2")
        check("GET /api/bewertungen", r[0] == 200 and len(json.loads(
            r[2])["liste"]) == 3)
    finally:
        W.DATEI, W.AN_FLAG = _w
        W.schalter_neu_lesen()
        W.vergessen()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
