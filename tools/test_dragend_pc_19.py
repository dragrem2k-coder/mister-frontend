#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.9: Sicherung uebers Netz, Laufwerke, Karte pruefen,
Spielstaende vor dem Einrichten, Cover tauschen, Town anmelden.

Geprueft wird gegen die echte Verwaltung (fe/verwaltung.py) ueber einem
Wegwerf-Ordner und gegen einen echten Town-Bot-Server.

    python3 tools/test_dragend_pc_19.py [--teil=1|2] [Ordner fuer Bilder]
                                        [Sprache]
Teil 1 sind die Module, Teil 2 die Oberflaeche (gehen nebeneinander).
Die Oberflaeche braucht ein Python mit customtkinter: DRAGEND_PY_TK.
Unter Windows braucht der nachgebaute MiSTer Ersatz fuer fcntl und so
weiter: Pfad in DRAGEND_WINSTUB.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_karte as KARTE                          # noqa: E402
import dragend_pc_netz as NETZ                            # noqa: E402
import dragend_pc_pruefen as P                            # noqa: E402
import dragend_pc_sicherung as SICH                       # noqa: E402
import dragend_pc_town as TOWN                            # noqa: E402

TEIL = [a[-1] for a in sys.argv if a.startswith("--teil=")] or ["1", "2"]
ARGV = [a for a in sys.argv[1:] if not a.startswith("--")]
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:600]) if not cond and extra != "" else ""))
    if not cond:
        fails.append(label)


W = tempfile.mkdtemp(prefix="pc19_")


def lege(basis, name, inhalt=b"x"):
    p = os.path.join(W, basis, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


def lesen(*p):
    with open(os.path.join(*p), "rb") as f:
        return f.read()


def bild(farbe):
    from PIL import Image
    p = os.path.join(W, "bild_%s.png" % farbe)
    Image.new("RGB", (300, 420), farbe).save(p)
    return p


def paket(ziel):
    with zipfile.ZipFile(ziel, "w") as z:
        for basis in ("frontend", "Scripts", "music"):
            for o, ds, fs in os.walk(os.path.join(REPO, basis)):
                ds[:] = [d for d in ds if d != "__pycache__"]
                for f in fs:
                    p = os.path.join(o, f)
                    z.write(p, "main/" + os.path.relpath(p, REPO)
                            .replace("\\", "/"))
    return ziel


def karte(name, staende=True):
    for n in ("MiSTer", "menu.rbf", "linux/linux.img"):
        lege(name, n)
    if staende:
        lege(name, "saves/SNES/Zelda.sav", b"zelda")
        lege(name, "savestates/SNES/Zelda_1.ss", b"stand")
    return os.path.join(W, name)


server = None
try:
    paket_zip = paket(os.path.join(W, "paket.zip"))

    k = os.path.join(W, "k1")
    if "1" in TEIL:
        print("Test 1: Karte pruefen")
        k = karte("k1", False)
        lauf = P.KartenPruefung(k, paket=paket_zip)
        lauf.starten()
        lauf.warten(60)
        check("ohne Dragend: Platz und der Hinweis", [
            x[1] for x in lauf.befund][1:] == ["kein_dragend"], lauf.befund)
        e = KARTE.KartenLauf(k, KARTE.einstellungen(), True, paket_zip)
        e.starten()
        e.warten(120)
        with zipfile.ZipFile(paket_zip) as z:
            check("frisch eingerichtet: alle Dateien gleich",
                  P.dateien_vergleichen(k, z) == ([], []),
                  P.dateien_vergleichen(k, z))
            os.remove(os.path.join(k, "frontend", "fe", "scan.py"))
            lege("k1", "frontend/fe/art.py", b"kaputt")
            lege("k1", "frontend/sfx/x.mp3", b"eigen")
            q = os.path.join(k, "frontend", "fe", "log.py")
            crlf = lesen(q).replace(b"\r", b"").replace(b"\n", b"\r\n")
            lege("k1", "frontend/fe/log.py", crlf)
            eigen = [r for _q, r, b in KARTE.paket_plan(z.namelist()) if b][0]
            lege("k1", eigen, b"vom Nutzer getauscht")
            check("fehlende und beschaedigte gefunden, getauschte Bilder und "
                  "Zeilenenden nicht", P.dateien_vergleichen(k, z) == (
                      ["frontend/fe/scan.py"], ["frontend/fe/art.py"]),
                  P.dateien_vergleichen(k, z))
        os.remove(os.path.join(k, "frontend", "verwaltung_an"))
        lege("k1", "linux/user-startup.sh", b"#!/bin/bash\n# frontend_boot.sh\n")
        lauf = P.KartenPruefung(k, paket=paket_zip, neuester=9999)
        lauf._cover = lambda *a: None
        vorher = sorted((o, f, os.path.getsize(os.path.join(o, f)))
                        for o, _d, fs in os.walk(k) for f in fs)
        lauf.starten()
        lauf.warten(60)
        arten = {x[1]: x[0] for x in lauf.befund}
        check("kein Start, Verwaltung aus, neuer Build, kaputte Dateien",
              arten == {"platz": arten.get("platz"), "kein_start": "achtung",
                        "verwaltung_aus": "achtung", "alt": "achtung",
                        "dateien_fehlen": "schlecht",
                        "dateien_anders": "schlecht"} or
              arten.get("platz_knapp"), lauf.befund)
        check("geschrieben hat das Pruefen nichts", vorher == sorted(
            (o, f, os.path.getsize(os.path.join(o, f)))
            for o, _d, fs in os.walk(k) for f in fs))
        lauf = P.KartenPruefung(k, url="http://127.0.0.1:9/x.zip")
        lauf.starten()
        lauf.warten(60)
        check("ohne Internet: gesagt statt Fehler", lauf.stand()["phase"]
              == "fertig" and lauf.befund[-1][1] == "kein_netz", lauf.befund)
        check("Stufen beim Platz", [P.platz(f, 100 << 30)[0] for f in (
            1 << 20, 2 << 30, 50 << 30)] == ["schlecht", "achtung", "gut"])

    gross = os.urandom(5 * 1024 * 1024)
    for n, i in (("saves/SNES/Zelda.sav", b"zelda"),
                 ("saves/NES/Mario ä.sav", gross),
                 ("savestates/SNES/Zelda_1.ss", b"stand"),
                 ("config/SNES.cfg", b"cfg"), ("MiSTer.ini", b"[MiSTer]"),
                 ("config/netplay.ini", b"key=geheim"),
                 ("retroachievements.cfg", b"password=geheim"),
                 ("frontend/favorites.json", b"[]"),
                 ("games/SNES/Zelda.sfc", b"r" * 2000),
                 ("games/SNES/Alttp.sfc", b"r" * 1000),
                 ("games/SNES/Mario.sfc", b"r" * 1000),
                 ("games/NES/Metroid.nes", b"r")):
        lege("fat", n, i)
    lege("fat", "frontend/art_hd/SNES/Zelda.png", lesen(bild("red")))
    server = subprocess.Popen(
        [sys.executable, os.path.join(HIER, "_dragend_pc_19_server.py"), W],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=dict(
            os.environ, PYTHONPATH=os.environ.get("DRAGEND_WINSTUB", "")))
    orte = json.loads(server.stdout.readline().decode())
    kl = NETZ.Klient(*NETZ.host_und_port(orte["mister"]))
    if "1" in TEIL:
        print("\nTest 2: der nachgebaute MiSTer")
        ziel = os.path.join(W, "sicherung")

        def laufen(lauf_):
            lauf_.starten()
            lauf_.warten(90)
            return lauf_.stand()
        st = laufen(SICH.NetzSicherung(kl, ziel))
        check("Sicherung uebers Netz fertig", st["phase"] == "fertig"
              and st["spielstaende"] == 3, st)
        zip1 = st["datei"]
        with zipfile.ZipFile(zip1) as z:
            n = [x for x in z.namelist() if not x.startswith("dragend/")]
            check("  Inhalt", sorted(n) == sorted([
                "mister_sicherung.json", "saves/SNES/Zelda.sav",
                "saves/NES/Mario ä.sav", "savestates/SNES/Zelda_1.ss",
                "config/SNES.cfg", "MiSTer.ini"])
                and z.read("saves/NES/Mario ä.sav") == gross, n)
            check("  ohne Zugangsdaten, mit Dragends eigener Sicherung",
                  not any(b"geheim" in z.read(x) for x in z.namelist())
                  and any(x.startswith("dragend/Dragend_Sicherung_")
                          for x in z.namelist()))
        fat = os.path.join(W, "fat")
        os.remove(os.path.join(fat, "saves", "NES", "Mario ä.sav"))
        lege("fat", "saves/SNES/Zelda.sav", b"weitergespielt")
        st = laufen(SICH.NetzZurueck(kl, zip1))
        check("zurueck: nur der fehlende", (st["neu"], st["gleich"],
                                            st["anders"]) == (1, 1, 1)
              and lesen(fat, "saves", "NES", "Mario ä.sav") == gross
              and lesen(fat, "saves", "SNES", "Zelda.sav")
              == b"weitergespielt", st)
        check("  Dragends Sicherung liegt bereit", st["dragend"]
              and len(os.listdir(os.path.join(fat, "frontend", "sicherung")))
              == 1)
        st = laufen(SICH.ZurueckLauf(k, zip1))
        check("dieselbe ZIP geht auch auf eine Karte", st["phase"] == "fertig"
              and st["neu"] == 3
              and lesen(k, "saves", "NES", "Mario ä.sav") == gross, st)

        class Boese(object):
            def sicherung_liste(self):
                return [["../../x", 1, 0], ["C:/x", 1, 0], ["config/token.txt",
                        1, 0], ["saves/gut.sav", 1, 0]]
        boese = SICH.NetzSicherung(Boese(), ziel)
        check("boese Namen vom Server fallen weg",
              [d[1] for d in boese._quelle()] == ["saves/gut.sav"])
        check("Spielstaende zaehlen", SICH.staende_zahl(karte("k3")) == 2
              and SICH.staende_zahl(karte("k4", False)) == 0)

        print("\nTest 3: Town")
        tp = os.path.join(W, "fenster.json")

        def grund(fn, *a, **kw):
            try:
                return fn(*a, **kw)
            except TOWN.TownFehler as e:
                return e.grund
        check("alter Build: gleich gesagt", grund(
            TOWN.anmelden_netz, kl, 399, orte["town"], "Mia") == "alt_mister")
        check("niemand da", grund(TOWN.anmelden_netz, kl, 477, "127.0.0.1:9",
                                  "Mia", pfad=tp) == "weg")
        check("angemeldet", grund(TOWN.anmelden_netz, kl, 477, orte["town"],
                                  "Mia", "alles", pfad=tp) == "Mia")
        auf = json.loads(lesen(fat, "frontend", "town.json").decode())
        fen = TOWN.FENSTER.einstellungen_lesen(tp)
        check("MiSTer und Town-Fenster haben denselben Zugang",
              auf["schluessel"] == fen["schluessel"]
              and auf["server"] == fen["server"] and auf["spielt"]
              and auf["name"] == "Mia")
        check("vorhandener Zugang bleibt", grund(
            TOWN.anmelden_netz, kl, 477, orte["town"], "Tom", pfad=tp)
            == "schon")
        k3 = os.path.join(W, "k3")
        check("Karte ohne Dragend", grund(TOWN.anmelden_karte, k3, orte["town"],
                                          "Tom", pfad=tp) == "kein_dragend")
        check("Name vergeben", grund(TOWN.anmelden_karte, k, orte["town"],
                                     "Mia", pfad=tp) == "vergeben"
              and not os.path.exists(os.path.join(k, "frontend", "town.json")))
        check("Karte", grund(TOWN.anmelden_karte, k, orte["town"], "Tom",
                             "nichts", tp) == "Tom" and TOWN.TOWN.modus(
            TOWN.TOWN.laden(os.path.join(k, "frontend", "town.json"))) == "bot")
        check("nie ueberschreiben", grund(TOWN.anmelden_karte, k, orte["town"],
                                          "Udo", pfad=tp) == "schon_karte")
        fen = TOWN.FENSTER.einstellungen_lesen(tp)
        check("Nachricht aus dem Town-Fenster", TOWN.FENSTER.senden(
            fen["server"], fen["schluessel"], "Hallo vom PC") == "ok"
            and any(x["text"] == "Hallo vom PC" for x in TOWN.FENSTER.abfragen(
                fen["server"], fen["schluessel"])["verlauf"]))
        check("  zu schnell und falscher Schluessel", TOWN.FENSTER.senden(
            fen["server"], fen["schluessel"], "noch eine") == "bremse"
            and TOWN.FENSTER.senden(fen["server"], "x" * 40, "a")
            == "schluessel")
        check("fe bleibt nicht im Programm haengen", "fe" not in sys.modules)
        ruf = []
        TOWN.fenster_oeffnen("en", lambda b, **kw: ruf.append((b, kw)))
        check("Town-Fenster als eigenes Programm", ruf[0][0][-2:] == [
            os.path.abspath(TOWN.FENSTER.__file__), "en"] and ruf[0][1]["env"][
                "PYINSTALLER_RESET_ENVIRONMENT"] == "1", ruf)

        print("\nTest 4: Bau und Texte")
        bat = lesen(REPO, "pc_tools", "bauen_pc.bat").decode()
        yml = lesen(REPO, ".github", "workflows", "dragend_pc.yml").decode()
        for n in ("dragend_pc_town", "dragend_pc_pruefen", "dragend_pc_seiten",
                  "dragend_town_pc"):
            check("in der EXE: " + n, "--hidden-import " + n in bat
                  and "--hidden-import " + n in yml)
        for n in ("faul", "town_wertung", "town", "town_anmelden"):
            check("in der EXE: fe/%s.py" % n, "\\fe\\%s.py;fe_town" % n in bat
                  and "/fe/%s.py;fe_town" % n in yml)

    fat = os.path.join(W, "fat")
    if "2" in TEIL:
        print("\nTest 5: Oberflaeche")
        py = None
        for x in (os.environ.get("DRAGEND_PY_TK"), sys.executable):
            if x and os.path.exists(x) and subprocess.run(
                    [x, "-c", "import customtkinter, tkinter, PIL"],
                    capture_output=True, env={
                        n: w for n, w in os.environ.items()
                        if n != "PYTHONPATH"}).returncode == 0:
                py = x
                break
        xv = shutil.which("xvfb-run")
        if py is None or (sys.platform != "win32" and not xv):
            print("  --   uebersprungen (DRAGEND_PY_TK angeben)")
        else:
            if "1" in TEIL:
                os.remove(os.path.join(fat, "frontend", "town.json"))
            lege("fat", "saves/SNES/Zelda.sav", b"zelda")
            a = {"karte": karte("k5"), "ablage": W, "sicherung": os.path.join(
                W, "gui_sicherung"), "paket": paket_zip, "town": orte["town"],
                "mister": orte["mister"], "town_pfad": os.path.join(
                    W, "gui_town.json"), "neues_bild": bild("blue"),
                "weg": os.path.join(fat, "saves", "SNES", "Zelda.sav"),
                "bilder": ARGV[0] if ARGV else "",
                "sprache": ARGV[1] if len(ARGV) > 1 else "de"}
            os.makedirs(a["sicherung"], exist_ok=True)
            lege("k5", "games/SNES/Zelda.sfc", b"r")
            an = lege(".", "angaben.json", json.dumps(a).encode())
            r = subprocess.run(
                ([xv, "-a"] if sys.platform != "win32" else [])
                + [py, os.path.join(HIER, "_dragend_pc_19_probe.py"), an],
                capture_output=True, timeout=400, env={
                    n: w for n, w in os.environ.items() if n != "PYTHONPATH"})
            aus = r.stdout.decode("utf-8", "replace").strip().splitlines()
            fehl = r.stderr.decode("utf-8", "replace")
            g = json.loads(aus[-1]) if aus and aus[-1].startswith("{") else {}
            check("lief ohne Fehler", g and "Traceback" not in fehl,
                  fehl[-1500:])
            for n, soll in (
                    ("vs_gefragt", 2), ("vs_abbruch", True),
                    ("vs_scheitert", True), ("vs_dann_karte",
                                             ["vorher", "karte"]),
                    ("tn_kurz", None), ("tn_karte", True), ("tn_nochmal", True),
                    ("verbunden", True), ("lw_da", True), ("lw_fertig", True),
                    ("bericht", True), ("cv_ohne", ["Alttp", "Mario"]),
                    ("cv_such", ["Zelda"]), ("cf_alt", True),
                    ("cf_kein_bild", True), ("cf_neu", True),
                    ("cf_wieder", True), ("cv_wieder", ["Alttp", "Mario"]),
                    ("netz_knoepfe", ["normal", "normal", "disabled",
                                      "disabled"]),
                    ("tn_netz", True), ("tn_frage", True), ("tn_ersetzt", True),
                    ("tn_fenster", [a["sprache"]]), ("leiste_passt", True)):
                w = g.get(n)
                check("%s" % n, w == soll if soll is not None else bool(w), w)
            check("Sicherung vor dem Einrichten genannt", len(g.get(
                "vs_zip", [])) == 1 and g["vs_zip"][0] in g["vs_meldung"], g.get(
                    "vs_meldung"))
            check("Karte geprueft, ein Spiel gesehen", any(
                x[1] in ("cover_fehlen", "cover_da")
                for x in g.get("pruefen", [])) and any(
                    x[1] == "dateien_gut" for x in g["pruefen"]),
                g.get("pruefen"))
            check("Zaehlung je System", [[str(y) for y in x[:3]] for x in g.get(
                "lw_zeilen", [])] == [["Nintendo", "1", "1"],
                                      ["Super Nintendo", "3", "2"]],
                  g.get("lw_zeilen"))
            check("nur wer ein Cover hat, bekommt „ansehen“", len(set(g.get(
                "cv_alle") or [])) == 2, g.get("cv_alle"))
            check("Sicherung uebers Netz und zurueck", len(g.get(
                "netz_zip", [])) == 1 and "1" in g.get("zurueck_meldung", "")
                and os.path.exists(a["weg"]), g.get("zurueck_meldung"))
            alt = [f for f in os.listdir(os.path.join(
                fat, "frontend", "art_hd", "SNES")) if f.endswith(
                    ".dragend_alt")]
            check("das alte Cover liegt noch da", alt, alt)
finally:
    if server is not None:
        server.stdin.close()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()
    shutil.rmtree(W, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN (%d):" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
