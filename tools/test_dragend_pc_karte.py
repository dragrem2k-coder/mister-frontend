#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.6: SD-Karte vorbereiten und Hinweis auf neue Fassungen.

NUTZER: "was koennen wir noch am pc program verbessern? ersteinrichtung?
sd karte am pc vorbereiten?" -> "ja so machen wir das".

  1 Karte erkennen: nur ein fertiger MiSTer zaehlt.
  2 Das Ergebnis ist Datei fuer Datei das des echten Offline-Installers.
  3 Einstellungen und Startzeile, Vorhandenes bleibt.
  4 Abbruch, kaputte und unvollstaendige ZIP, zu wenig Platz, schon da.
  5 Laden ueber das Netz (eigener Server).
  6 Hinweis auf neue Fassungen.
  7 Bau und Texte.  8 Die echte Oberflaeche (braucht customtkinter).
"""
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))
import dragend_pc_karte as K                             # noqa: E402
import dragend_pc_update as U                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if extra and not cond else ""))
    if not cond:
        fails.append(label)


def datei(p, inhalt=b"x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)


def lesen(p):
    try:
        with open(p, "rb") as f:
            return f.read()
    except OSError:
        return None


def neue_karte(name, startdatei=None):
    w = os.path.join(TMP, name)
    for p in ("MiSTer", "menu.rbf", "linux/linux.img", "MiSTer.ini",
              "games/SNES/Spiel.sfc", "saves/SNES/Spiel.sav",
              "Scripts/update_all.sh"):
        datei(os.path.join(w, *p.split("/")), p.encode())
    if startdatei is not None:
        datei(os.path.join(w, "linux", "user-startup.sh"), startdatei)
    return w


def baum(w):
    raus = {}
    for o, ds, fs in os.walk(w):
        if "__pycache__" in ds:
            ds.remove("__pycache__")
        rel = os.path.relpath(o, w).replace("\\", "/")
        if not fs and not ds:
            raus[rel + "/"] = None
        for f in fs:
            raus[(rel + "/" + f).lstrip("./") if rel == "." else
                 rel + "/" + f] = lesen(os.path.join(o, f))
    return raus


def paket_bauen(ziel, ohne=(), prefix="mister-frontend-main/"):
    """Wie die ZIP von GitHub: alles, was im Repo liegt, in einem Ordner."""
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_STORED) as z:
        for basis in ("frontend", "Scripts", "music", "pc_tools"):
            for o, ds, fs in os.walk(os.path.join(_WURZEL, basis)):
                ds[:] = [d for d in ds if d not in ("__pycache__", "dist",
                                                    "build")]
                for f in fs:
                    p = os.path.join(o, f)
                    rel = os.path.relpath(p, _WURZEL).replace("\\", "/")
                    if rel not in ohne:
                        z.write(p, prefix + rel)


def lauf(w, einst=None, stopp_nach=None, **kw):
    l_ = K.KartenLauf(w, K.einstellungen() if einst is None else einst, **kw)
    if stopp_nach is not None:
        alt = l_._plus

        def plus(feld, n=1):
            alt(feld, n)
            if feld == "fertig" and l_._s["fertig"] >= stopp_nach:
                l_.anhalten()
        l_._plus = plus
    l_.starten()
    l_.warten(120)
    return l_.stand()


def test_erkennen():
    print("Test 1: die Karte erkennen")
    gut = neue_karte("k1")
    spiele = os.path.join(TMP, "nur_spiele")
    datei(os.path.join(spiele, "games", "SNES", "a.sfc"))
    halb = neue_karte("k1b")
    os.remove(os.path.join(halb, "linux", "linux.img"))
    check("MiSTer-Karte ja, Spieleplatte nein, ohne Linux nein",
          K.ist_mister(gut) and not K.ist_mister(spiele)
          and not K.ist_mister(halb))
    erg = K.karten([(gut, "MiSTer_Data"), (spiele, "USB"), (halb, ""),
                    (os.path.join(TMP, "gibtsnicht"), "")])
    check("karten(): nur die eine, leer, mit Platz", len(erg) == 1
          and erg[0]["stand"] == "leer" and erg[0]["frei"] > 0
          and erg[0]["name"] == "MiSTer_Data", erg)
    datei(os.path.join(gut, "frontend", "LATEST_BUILD.json"),
          b'{"build_id": "2026-11-28-473"}')
    datei(os.path.join(gut, "frontend", "frontend.py"))
    check("Dragend schon da, mit Build", K.stand(gut) == ("da", 473))
    datei(os.path.join(gut, "frontend", K.MARKE))
    check("mit Marke: halb", K.stand(gut)[0] == "halb")
    if sys.platform == "win32":
        lw = K.laufwerke_windows()
        eigen = os.environ.get("SystemDrive", "C:").upper()
        check("Windows: Laufwerke lesbar, das von Windows ist nie dabei",
              isinstance(lw, list)
              and not any(w.upper().startswith(eigen) for w, _n in lw), lw)


def test_wie_installer(paket):
    print("\nTest 2: dasselbe wie der echte Installer")
    ref = neue_karte("installer")
    src = os.path.join(TMP, "quelle")
    with zipfile.ZipFile(paket) as z:
        z.extractall(src)
    src = os.path.join(src, "mister-frontend-main")
    bash = shutil.which("bash")
    if sys.platform == "win32":
        for b in (r"C:\Program Files\Git\bin\bash.exe",):
            bash = b if os.path.exists(b) else bash
    if not bash:
        check("bash da", False)
        return
    umg = dict(os.environ, MISTER_ROOT=ref.replace("\\", "/"))
    r = subprocess.run([bash, src.replace("\\", "/")
                        + "/Scripts/Frontend_Install_Offline.sh", "--yes"],
                       env=umg, capture_output=True, timeout=300)
    check("Installer lief durch", r.returncode == 0,
          r.stdout[-300:] + r.stderr[-300:])
    pc = neue_karte("pc")
    st = lauf(pc, {}, paket=paket)
    check("Lauf am PC fertig", st["phase"] == "fertig", st)
    a, b = baum(ref), baum(pc)
    # der Installer traegt den Pfad seiner Zielwurzel ein, hier also TMP
    sa = a.pop("linux/user-startup.sh", b"")
    sb = b.pop("linux/user-startup.sh", b"")
    check("gleiche Dateien (%d)" % len(b), sorted(a) == sorted(b),
          sorted(set(a) ^ set(b))[:12])
    anders = [n for n in a if n in b and a[n] != b[n]]
    check("gleicher Inhalt", not anders, anders[:12])
    check("gleiche Startzeile", sa.replace(
        ref.replace("\\", "/").encode(), b"/media/fat") == sb, (sa, sb))
    check("es sind wirklich alle Teile", len(b) > 300
          and "frontend/fe/scan.py" in b and "frontend/libdragend.so" in b
          and "frontend/art_hd/" in b
          and "Scripts/Frontend_Start.sh" in b)
    return pc


def test_einstellungen(paket):
    print("\nTest 3: Einstellungen, Startzeile, Vorhandenes")
    fremd = b"#!/bin/bash\n/media/fat/Scripts/anderes.sh &"
    w = neue_karte("k3", fremd)
    vorher = baum(w)
    datei(os.path.join(w, "frontend", "disable"))
    datei(os.path.join(w, "frontend", "sysart_foto", "SNES.art"), b"eigen")
    e = K.einstellungen("en", 1.0, True, "0042", True, True)
    st = lauf(w, e, paket=paket)
    f = os.path.join(w, "frontend")
    check("Sprache, Uhrzeit, Verwaltung, PIN, Wertungen, Assistent",
          st["phase"] == "fertig"
          and lesen(os.path.join(f, "language")) == b"en"
          and lesen(os.path.join(f, "timezone_offset")) == b"1.0"
          and lesen(os.path.join(f, "verwaltung_an")) == b""
          and lesen(os.path.join(f, "verwaltung_pin")) == b"0042\n"
          and lesen(os.path.join(f, "wertungen_an")) == b""
          and lesen(os.path.join(f, "setup_wizard_done")) == b"", st)
    start = lesen(os.path.join(w, "linux", "user-startup.sh"))
    check("Startzeile angehaengt, die fremde Zeile bleibt heil",
          start == fremd + b"\n" + K.STARTZEILE, start)
    check("Sicherung der alten Startdatei", lesen(os.path.join(
        w, "linux", "user-startup.sh.dragend_backup")) == fremd)
    n = baum(w)
    check("alles Fremde ist unveraendert", all(
        n.get(p) == i for p, i in vorher.items()
        if p != "linux/user-startup.sh"))
    check("eigenes Bild bleibt, Not-Aus ist weg",
          lesen(os.path.join(f, "sysart_foto", "SNES.art")) == b"eigen"
          and not os.path.exists(os.path.join(f, "disable")))
    check("keine Reste (.tmp, Marke)", not [
        p for p in n if p.endswith(".tmp") or p.endswith(K.MARKE)])
    w2 = neue_karte("k3b", fremd)
    st = lauf(w2, autostart=False, paket=paket)
    check("ohne Autostart: Startdatei unberuehrt", st["phase"] == "fertig"
          and K.stand(w2)[0] == "da" and lesen(os.path.join(
              w2, "linux", "user-startup.sh")) == fremd, st)
    check("startdatei(): neu, schon drin, leer",
          K.startdatei(None) == b"#!/bin/bash\n" + K.STARTZEILE
          and K.startdatei(start) is None
          and K.startdatei(b"") == K.STARTZEILE)
    e = K.einstellungen("de", None, False, "1234", False, False)
    check("nichts gewaehlt: keine Datei, PIN nur mit Verwaltung",
          e == {"language": b"de", "verwaltung_an": None,
                "verwaltung_pin": None, "wertungen_an": None,
                "setup_wizard_done": None}, e)
    for falsch in ("123", "12345", "12a4", "\u0661\u0662\u0663\u0664"):
        try:
            K.einstellungen(pin=falsch)
            check("PIN %r abgelehnt" % falsch, False)
        except K.KartenFehler as x:
            check("PIN mit %d Zeichen abgelehnt" % len(falsch),
                  x.grund == "pin_falsch")
    check("Versatz in halben Stunden", (K.versatz_pc() * 2) % 1 == 0
          and -12 <= K.versatz_pc() <= 14)
    # Dragend liest genau diese Dateien
    def quelle(n):
        return lesen(os.path.join(_WURZEL, "frontend", "fe", n)).decode()
    check("die Dateinamen stimmen mit Dragend ueberein",
          '"/media/fat/frontend/language"' in quelle("translations.py")
          and '"/media/fat/frontend/timezone_offset"' in quelle(
              "timekeeping.py")
          and '"/media/fat/frontend/verwaltung_an"' in quelle("verwaltung.py")
          and '"/media/fat/frontend/verwaltung_pin"' in quelle(
              "verwaltung.py")
          and '"wertungen_an"' in quelle("wertungen.py")
          and '"/media/fat/frontend/setup_wizard_done"' in quelle(
              "settings.py"))


def test_fehler(paket):
    print("\nTest 4: Abbruch und Fehler")
    w = neue_karte("k4", b"#!/bin/bash\n")
    st = lauf(w, paket=paket, stopp_nach=40)
    start = lesen(os.path.join(w, "linux", "user-startup.sh"))
    check("angehalten: halb, und der MiSTer startet wie bisher",
          st["phase"] == "angehalten" and st["fertig"] == 40
          and K.stand(w)[0] == "halb" and start == b"#!/bin/bash\n", st)
    # der erste Lauf hatte mehr eingeschaltet: Abgewaehltes ist danach weg
    datei(os.path.join(w, "frontend", "verwaltung_pin"), b"1111\n")
    datei(os.path.join(w, "frontend", "wertungen_an"), b"")
    st = lauf(w, K.einstellungen(), paket=paket)
    check("zweiter Lauf: gilt, was jetzt gewaehlt ist", not any(
        os.path.exists(os.path.join(w, "frontend", n))
        for n in ("verwaltung_pin", "wertungen_an")))
    check("noch einmal: fertig", st["phase"] == "fertig"
          and K.stand(w)[0] == "da" and K.STARTZEILE in lesen(
              os.path.join(w, "linux", "user-startup.sh")), st)
    vorher = baum(w)
    st = lauf(w, paket=paket)
    check("schon da: nichts angefasst", st["phase"] == "fehler"
          and st["grund"] == "schon_da" and baum(w) == vorher, st)
    w = neue_karte("k4b")
    vorher = baum(w)
    os.remove(os.path.join(w, "menu.rbf"))
    st = lauf(w, paket=paket)
    check("keine MiSTer-Karte: nichts geschrieben",
          st["grund"] == "keine_karte"
          and not os.path.exists(os.path.join(w, "frontend")), st)
    datei(os.path.join(w, "menu.rbf"), b"menu.rbf")
    teil = os.path.join(TMP, "teil.zip")
    paket_bauen(teil, ohne=("frontend/libdragend.so",))
    st = lauf(w, paket=teil)
    check("ZIP eines einzelnen Builds: abgelehnt, nichts geschrieben",
          st["grund"] == "unvollstaendig"
          and st["zusatz"] == "frontend/libdragend.so"
          and baum(w) == vorher, st)
    fremd = os.path.join(TMP, "fremd.zip")
    with zipfile.ZipFile(fremd, "w") as z:
        z.writestr("bilder/a.png", b"x")
    check("fremde ZIP", lauf(w, paket=fremd)["grund"] == "kein_paket")
    kaputt = os.path.join(TMP, "kaputt.zip")
    datei(kaputt, lesen(paket)[:2000000])
    check("abgeschnittene ZIP", lauf(w, paket=kaputt)["grund"] == "kaputt"
          and baum(w) == vorher)
    # ein gekipptes Byte mitten in einer Datei: die Pruefsumme merkt es
    roh = bytearray(lesen(paket))
    with zipfile.ZipFile(paket) as z:
        i = z.getinfo("mister-frontend-main/frontend/frontend.py")
    roh[i.header_offset + 5000] ^= 0xFF
    datei(kaputt, bytes(roh))
    st = lauf(w, paket=kaputt)
    check("gekipptes Byte: Fehler, keine Startzeile",
          st["phase"] == "fehler" and st["grund"] == "kaputt"
          and K.stand(w)[0] == "halb"
          and not os.path.exists(os.path.join(w, "linux",
                                              "user-startup.sh")), st)
    alt = K.shutil.disk_usage
    K.shutil.disk_usage = lambda p: alt(p)._replace(free=1000)
    try:
        w = neue_karte("k4c")
        st = lauf(w, paket=paket)
    finally:
        K.shutil.disk_usage = alt
    check("zu wenig Platz: nichts geschrieben", st["grund"] == "platz"
          and not os.path.exists(os.path.join(w, "frontend")), st)
    namen = ["a/" + p for p in K.PFLICHT] + [
        "a/frontend/fe/..\\..\\boese.py", "a/frontend/fe/C:boese.py",
        "a/frontend/fe/tief/x.py", "a/frontend/.x.py", "b/frontend/y.py"]
    ziele = [z for _q, z, _b in K.paket_plan(namen)]
    check("Namen aus dem Archiv fuehren nie aus den Ordnern heraus",
          sorted(ziele) == sorted(K.PFLICHT), ziele)


def test_netz(paket):
    print("\nTest 5: Laden")
    inhalt = lesen(paket)

    class H(http.server.BaseHTTPRequestHandler):
        gefragt = []

        def do_GET(self):
            self.gefragt.append(self.path)
            if self.path == "/weg":
                self.send_error(404)
                return
            self.send_response(200)
            if self.path == "/kurz":
                self.send_header("Content-Length", str(len(inhalt)))
                self.end_headers()
                self.wfile.write(inhalt[:100000])
                return
            self.end_headers()             # wie GitHub: ohne Laenge
            self.wfile.write(inhalt)

        def log_message(self, *a):
            pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    u = "http://127.0.0.1:%d" % s.server_port
    w = neue_karte("k5")
    st = lauf(w, url=u + "/main.zip")
    build = json.load(open(os.path.join(_WURZEL, "frontend",
                                        "LATEST_BUILD.json"),
                           encoding="utf-8"))["build_id"].rsplit("-", 1)[1]
    check("geladen und fertig, Build gemeldet", st["phase"] == "fertig"
          and st["build"] == int(build) and K.stand(w) == (
              "da", int(build)), st)
    w = neue_karte("k5b")
    for weg in ("/weg", "/kurz"):
        st = lauf(w, url=u + weg)
        check("Fehler beim Laden (%s): Karte unberuehrt" % weg,
              st["grund"] == "laden" and not os.path.exists(
                  os.path.join(w, "frontend")), st)
    # seit 1.7 bleibt das Paket, bis das Programm endet: Die Miniaturen
    # brauchen dasselbe gleich noch einmal
    abrufe = len(H.gefragt)
    st = lauf(neue_karte("k5c"), url=u + "/main.zip")
    check("zweite Karte: kein zweiter Abruf", st["phase"] == "fertig"
          and len(H.gefragt) == abrufe, st)
    alt, K.PAKET_GILT = K.PAKET_GILT, -1
    lauf(neue_karte("k5d"), url=u + "/main.zip")
    K.PAKET_GILT = alt
    check("... nur eine Zeit lang", len(H.gefragt) == abrufe + 1)
    ordner = K._PAKETE["ordner"]
    check("Abgebrochenes bleibt nicht liegen", len(os.listdir(ordner)) == 2,
          os.listdir(ordner))
    aus = subprocess.run([sys.executable, "-c", (
        "import sys; sys.path.insert(0, %r)\n"
        "import dragend_pc_karte as K, dragend_pc_arbeit as A\n"
        "print(K.paket_laden(A._Lauf(), %r))") % (
            os.path.join(_WURZEL, "pc_tools"), u + "/main.zip")],
        capture_output=True, timeout=60).stdout.decode().strip()
    check("am Ende des Programms ist das Paket weg", aus.endswith(".zip")
          and not os.path.exists(os.path.dirname(aus)), aus)
    s.shutdown()


def test_neues():
    print("\nTest 6: neue Fassungen")
    exe = [{"name": "Dragend-PC.exe"}]
    rel = [{"tag_name": "pc-v1.9", "assets": exe},
           {"tag_name": "pc-v1.10", "assets": exe},
           {"tag_name": "pc-v1.11", "assets": []},
           {"tag_name": "pc-v2.0", "assets": exe, "draft": True},
           {"tag_name": "pc-v2.1", "assets": exe, "prerelease": True},
           {"tag_name": "Dragend_v5.5", "assets": exe}, None, {}]
    check("hoechste mit fertiger EXE, 1.10 ist neuer als 1.9",
          U.neueste_pc(rel) == "1.10")
    check("nichts Brauchbares: None", U.neueste_pc({"message": "x"}) is None
          and U.neueste_pc([]) is None)

    def holen(url):
        return rel if url == U.RELEASES_URL else {
            "build_id": "2026-11-28-480"}
    check("fragen(): neuer", U.fragen("1.6", holen) == {
        "pc": "1.10", "build": 480})
    check("fragen(): gleich oder aelter: kein Hinweis",
          U.fragen("1.10", holen)["pc"] is None
          and U.fragen("2.0", holen)["pc"] is None)

    def kaputt(url):
        raise OSError("kein Netz")
    check("ohne Internet: kein Fehler", U.fragen("1.6", kaputt) == {
        "pc": None, "build": 0})


def test_bau():
    print("\nTest 7: Bau und Texte")
    q = lesen(os.path.join(_WURZEL, "pc_tools", "dragend_pc.py")).decode()
    wf = lesen(os.path.join(_WURZEL, ".github", "workflows",
                            "dragend_pc.yml")).decode()
    bat = lesen(os.path.join(_WURZEL, "pc_tools", "bauen_pc.bat")).decode()
    check("beide Module kommen in die EXE", all(
        "--hidden-import " + m in x for x in (wf, bat)
        for m in ("dragend_pc_karte", "dragend_pc_update")))
    check("Version", re.search(r'VERSION = "1\.[7-9]"', q))
    import ast
    texte = None
    for k in ast.parse(q).body:
        if isinstance(k, ast.Assign) and getattr(
                k.targets[0], "id", "") == "TEXTE":
            texte = ast.literal_eval(k.value)
    check("Texte: deutsch und englisch gleich viele", texte
          and set(texte["de"]) == set(texte["en"]),
          set(texte["de"]) ^ set(texte["en"]))
    check("Platzhalter gleich", all(
        re.findall("%[sd]", texte["de"][k]) == re.findall(
            "%[sd]", texte["en"][k]) for k in texte["de"]))
    gruende = set(re.findall(r'KartenFehler\("(\w+)"', lesen(os.path.join(
        _WURZEL, "pc_tools", "dragend_pc_karte.py")).decode())) | {"kaputt"}
    check("jeder Grund hat einen Text", all(
        "ka_f_" + g in texte["de"] for g in gruende), gruende)


def test_oberflaeche(paket):
    print("\nTest 8: Oberflaeche")
    kandidaten = [os.environ.get("DRAGEND_PY_TK"), sys.executable,
                  "/usr/bin/python3"]
    py = None
    for k in kandidaten:
        if k and os.path.exists(k) and subprocess.run(
                [k, "-c", "import customtkinter, tkinter, PIL"],
                capture_output=True).returncode == 0:
            py = k
            break
    x = shutil.which("xvfb-run")
    if py is None or (sys.platform != "win32" and not x):
        print("  --   Oberflaeche: uebersprungen (kein Python mit "
              "customtkinter, Pfad in DRAGEND_PY_TK angeben)")
        return
    w = neue_karte("k7")
    r = subprocess.run(([x, "-a"] if sys.platform != "win32" else [])
                       + [py, os.path.join(_HIER,
                                           "_dragend_pc_karte_probe.py"),
                          w, paket, TMP], capture_output=True, timeout=200)
    aus = r.stdout.decode("utf-8", "replace")
    z = [z for z in aus.splitlines() if z.startswith("ERGEBNIS ")]
    if not z:
        check("Oberflaeche lief", False, aus[-300:]
              + r.stderr.decode("utf-8", "replace")[-900:])
        return
    for name, gut in json.loads(z[0][9:]):
        check("Oberflaeche: " + name, gut)
    f = os.path.join(w, "frontend")
    check("Oberflaeche: auf der Karte steht, was gewaehlt war",
          K.stand(w)[0] == "da" and lesen(os.path.join(
              f, "language")) == b"en"
          and lesen(os.path.join(f, "verwaltung_pin")) == b"4711\n"
          and not os.path.exists(os.path.join(f, "wertungen_an")))
    check("Oberflaeche: keine Fehlerausgabe", b"Traceback" not in r.stderr,
          r.stderr[-500:])


if __name__ == "__main__":
    TMP = tempfile.mkdtemp(prefix="dragend_test_karte_")
    try:
        PAKET = os.path.join(TMP, "paket.zip")
        paket_bauen(PAKET)
        # ohne Angabe alle, sonst nur die genannten: ... 2 8
        teile = (test_erkennen, lambda: test_wie_installer(PAKET),
                 lambda: test_einstellungen(PAKET),
                 lambda: test_fehler(PAKET), lambda: test_netz(PAKET),
                 test_neues, test_bau, lambda: test_oberflaeche(PAKET))
        for nr, teil in enumerate(teile, 1):
            if len(sys.argv) < 2 or str(nr) in sys.argv[1:]:
                teil()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print()
    if fails:
        print("FEHLGESCHLAGEN: %d" % len(fails))
        for f_ in fails:
            print("  - " + f_)
        sys.exit(1)
    print("Alle Pruefungen bestanden.")
