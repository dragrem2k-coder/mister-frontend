#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.7: Miniaturen direkt auf der SD-Karte, Sicherung auf den PC.

NUTZER: "Schoen waere auch wenn dann gleich am PC mit der Karte die
Miniaturen erstellt werden von den Roms die drauf sind".

  1 Zeiten: Eintraege ohne Zeitzone, Dateisysteme, Verdecktes.
  2 Ein ganzer Lauf mit dem echten Dragend: Namen, Masse, zweiter Lauf,
    nichts sonst auf der Karte angefasst.
  3 Zeitversatz und Eichung an vorhandenen Miniaturen.
  4 USB-Platte.
  5 Was schiefgehen kann.
  6 Sicherung.  7 Zurueckbringen.
  8 Bau und Texte.  9 Die echte Oberflaeche (braucht customtkinter).
"""
import ast
import glob
import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

import zipfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))
import dragend_pc_karte as K                             # noqa: E402
import dragend_pc_kartenmini as KM                       # noqa: E402
import dragend_pc_mister as M                            # noqa: E402
import dragend_pc_sicherung as S                         # noqa: E402

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = None
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:500]) if extra and not cond else ""),
          flush=True)
    if not cond:
        fails.append(label)


def datei(w, p, inhalt=b"x"):
    p = os.path.join(w, *p.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


def lesen(w, p):
    try:
        with open(os.path.join(w, *p.split("/")), "rb") as f:
            return f.read()
    except OSError:
        return None


def bild(b=300, h=420, art="PNG"):
    """Wie ein Foto: weiche Verlaeufe mit feinem Korn."""
    a = io.BytesIO()
    v = Image.linear_gradient("L")
    Image.merge("RGB", [ImageChops.add(
        x.resize((b, h)), Image.effect_noise((b, h), 2), 1, -128)
        for x in (v, v.rotate(90), Image.radial_gradient("L"))]).save(a, art)
    return a.getvalue()


def baum(w):
    """{Pfad: (Groesse, Zeit, Pruefsumme)}"""
    raus = {}
    for o, _ds, fs in os.walk(w):
        for f in fs:
            p = os.path.join(o, f)
            st = os.stat(p)
            with open(p, "rb") as d:
                raus[os.path.relpath(p, w).replace(os.sep, "/")] = (
                    st.st_size, st.st_mtime,
                    hashlib.sha1(d.read()).hexdigest())
    return raus


SPIELE = {"SNES": (".sfc", ("Super Mario World (USA)", "F-Zero (USA)",
                            "Ohne Cover (USA)", "Grüße (Europe)")),
          "NES": (".nes", ("Tetris (USA)", "Contra (USA)"))}


def neue_karte(name, bilder=True):
    w = os.path.join(TMP, name)
    for p in ("MiSTer", "menu.rbf", "linux/linux.img"):
        datei(w, p)
    datei(w, "frontend/frontend.py", b"raise SystemExit('nie ausfuehren')")
    datei(w, "frontend/LATEST_BUILD.json", BUILD)
    shutil.copytree(os.path.join(_WURZEL, "frontend", "sysart"),
                    os.path.join(w, "frontend", "sysart"))
    for s, (e, liste) in SPIELE.items():
        for n in liste:
            datei(w, "games/%s/%s%s" % (s, n, e), os.urandom(3000))
    if bilder:
        datei(w, "frontend/art_hd/SNES/Super Mario World (USA).jpg",
              bild(art="JPEG"))
        datei(w, "frontend/art_hd/SNES/Grüße (Europe).png", bild())
        datei(w, "docs/SNES/Named_Boxarts/F-Zero (USA).png", bild())
        datei(w, "frontend/art_hd/NES/Contra (USA).png", bild())
        datei(w, "frontend/art_hd/NES/Tetris (USA).png", bild(40, 50))
    return w


def paket_bauen(ziel):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_STORED) as z:
        for basis in ("frontend", "Scripts", "music"):
            for o, ds, fs in os.walk(os.path.join(_WURZEL, basis)):
                ds[:] = [d for d in ds if d != "__pycache__"]
                for f in fs:
                    p = os.path.join(o, f)
                    z.write(p, "x-main/" + os.path.relpath(
                        p, _WURZEL).replace("\\", "/"))


GEHOLT = []


def holen(url, timeout=45):
    GEHOLT.append(url)
    if url.endswith("/"):
        return b'<a href="Ohne%20Cover%20%28USA%29.png">x</a>'
    return NETZBILD


def lauf(w, bis=None, **kw):
    kw.setdefault("paket", PAKET)
    kw.setdefault("holen", holen)
    kw.setdefault("prozesse", 2)
    l_ = KM.KartenMini(w, **kw)
    if bis:
        l_ = bis(l_) or l_
    l_.starten()
    l_.warten(150)
    return l_.stand()


def schluessel(ms, st, b, h, scharf, versatz=0):
    """Der Name einer Miniatur, hier noch einmal unabhaengig gerechnet."""
    ms = re.sub("^/media/usb[0-9]/", "/media/usb*/", ms)
    t = "%s|%d|%d|%d|%.6f|3" % (ms, b, h, st.st_size, st.st_mtime + versatz)
    return hashlib.sha1((t + ("s" if scharf else "f")).encode(
        "utf-8")).hexdigest()[:24]


def miniaturen(w, art="hd"):
    raus = {}
    for p in glob.glob(os.path.join(w, "frontend", "thumb_cache", art, "*",
                                    "*.art")):
        with open(p, "rb") as f:
            kopf = f.read(8)
        raus[os.path.basename(p)[:-4]] = (
            kopf[:4], struct.unpack("<HH", kopf[4:8]))
    return raus


def test_zeiten():
    print("Test 1: Zeiten und Pfade")
    check("glatte gerade Sekunden: ohne Zone", M.ohne_zone(1700000000.0,
                                                           1700000002.0))
    check("ungerade, Bruchteil oder nur eine glatt: mit Zone",
          not M.ohne_zone(1700000001.0, 1700000002.0)
          and not M.ohne_zone(1700000000.37, 1700000002.0)
          and not M.ohne_zone(1700000000.0, 1700000002.5)
          and not M.ohne_zone(1700000000.0, 1700000003.0))
    alt = time.localtime().tm_isdst > 0
    check("Versatz von heute", M.versatz_jetzt() == -(
        time.altzone if alt else time.timezone))


    def st(m, c):
        return os.stat_result((33188, 0, 0, 1, 0, 0, 9, int(c), int(m),
                               int(c)),
                              {"st_atime": c, "st_mtime": m, "st_ctime": c,
                               "st_mtime_ns": int(m * 1e9)})
    ab = os.path.join(TMP, "ab1")
    k = os.path.join(TMP, "k1")
    os.makedirs(k, exist_ok=True)
    os.sep_echt = os.sep
    glatt, krumm = st(1e9, 1e9 + 2), st(1e9 + .37, 1e9 + 2)

    def gibt(art, p, s, v=3600):
        return M.Welt(k, ab, k, v, art, "ntfs")._richten(p, s).st_mtime
    f, u = "/media/fat/a.png", "/media/usb0/a.png"
    check("exFAT: nur ohne Zone", gibt("exfat", f, glatt) == 1e9 + 3600
          and gibt("exfat", f, krumm) == 1e9 + .37)
    check("FAT32: jede Datei", abs(
              gibt("fat", f, krumm) - (1e9 + 3600.37)) < 1e-4)
    check("NTFS, unbekannt und USB-Platte mit NTFS: nie",
          gibt("ntfs", f, glatt) == gibt("", f, glatt)
          == gibt("exfat", u, glatt) == 1e9)
    check("Versatz 0: nie", gibt("exfat", f, glatt, 0) == 1e9)
    v = M.verdeckt
    check("Gemerktes der Karte ist verdeckt", v(
        "/media/fat/frontend/games_cache.pkl")
        and v("/media/fat/frontend/Neu.PKL")
        and v("/media/fat/frontend/index_cache/x")
        and v("/media/fat/frontend/art_leer.json")
        and v("/media/fat/frontend/games_cache.json")
        and not v("/media/fat/frontend/favorites.json")
        and not v("/media/fat/games/SNES/a.sfc"))
    datei(k, "frontend/games_cache.pkl", b"boese")
    datei(k, "frontend/favorites.json", b"[]")
    w = M.Welt(k, ab)
    p = "/media/fat/frontend"
    check("... beim Oeffnen und beim Auflisten",
          w.lesen(p + "/games_cache.pkl") != os.path.join(
              k, "frontend", "games_cache.pkl")
          and w.listdir(p) == ["favorites.json"]
          and [e.name for e in w.scandir(p)] == ["favorites.json"])
    with w.open(p + "/games_cache.pkl", "wb") as d:
        d.write(b"eigen")
    check("... die eigene Liste sieht Dragend", sorted(w.listdir(p)) == [
        "favorites.json", "games_cache.pkl"]
        and w.open(p + "/games_cache.pkl", "rb").read() == b"eigen"
        and lesen(k, "frontend/games_cache.pkl") == b"boese")
    # im Prozess ist os.path schon die Fassung mit "/"
    echt, os.path = os.path, posixpath
    try:
        neu = M.Welt(k, ab + "b")
        with neu.open("/media/fat/frontend/x.json", "w") as d:
            d.write("1")
    except OSError:
        pass
    finally:
        os.path = echt
    check("Schreiben klappt auch als allererstes",
          lesen(ab + "b", "media/fat/frontend/x.json") == b"1"
          and lesen(k, "frontend/x.json") is None)
    w.weg(p + "/games_cache.pkl")
    try:
        w.weg(p + "/favorites.json")
        weg = True
    except OSError:
        weg = False
    check("Loeschen erreicht die Karte nie", not weg
          and lesen(k, "frontend/favorites.json") == b"[]")
    q = KM.pfad_auf([("/media/fat", "K:")], "/media/fat/a/b.jpg")
    check("Pfade: hinaus geht nicht", q == os.path.join("K:", "a", "b.jpg")
          and KM.pfad_auf([("/media/fat", "K:")], "/media/fat/../x") is None
          and KM.pfad_auf([("/media/fat", "K:")], "/etc/passwd") is None
          and KM.pfad_auf([("/media/fat", "K:")],
                          "/media/fat/C:\\x") is None)
    z = datei(k, "zeit")
    KM.zeit_setzen(z)
    t = os.stat(z).st_mtime
    check("Zeit neuer Cover: volle Hundertstel, nie glatt",
          abs(t % 1 - .37) < 1e-4 and abs(t - time.time()) < 3
          and not M.ohne_zone(t, t), t)


def test_lauf():
    print("\nTest 2: ein ganzer Lauf")
    M.linux_ersatz()
    sys.path.append(os.path.join(_WURZEL, "frontend"))
    import fe.verwaltung as VW
    w = neue_karte("k2")
    # eine praeparierte Liste: beim Lesen legte sie eine Datei an
    marke = os.path.join(TMP, "AUSGEFUEHRT")
    datei(w, "frontend/games_cache.pkl",
          b"cos\nmkdir\n(V" + marke.replace("\\", "\\u005c").encode()
          + b"\ntR.")
    datei(w, "frontend/fe/scan.py", b"import os; os.mkdir(%r)"
          % marke)
    vorher = baum(w)
    ab = {}

    def merken(l_):
        alt = KM.KartenKlient._auftrag_nehmen

        def nehmen(s, a):
            ab.update(a)
            alt(s, a)
        KM.KartenKlient._auftrag_nehmen = nehmen
    alt = KM.KartenKlient._auftrag_nehmen
    st = lauf(w, merken)
    KM.KartenKlient._auftrag_nehmen = alt
    check("fertig, ein Cover geladen", st["phase"] == "fertig"
          and st["geladen"] == 1 and st["fehler"] == 0, st)
    check("6 Spiele, 6 Cover", (st["spiele"], st["mit_cover"]) == (6, 6), st)
    check("nichts von der Karte ausgefuehrt", not os.path.exists(marke))
    nach = baum(w)
    check("Vorhandenes unberuehrt", all(
        nach.get(p) == v for p, v in vorher.items()),
        [p for p, v in vorher.items() if nach.get(p) != v])
    neu = sorted(set(nach) - set(vorher))
    rest = [p for p in neu if not p.startswith("frontend/thumb_cache/hd/")]
    check("neu sind nur Cover und Miniaturen", rest == [
        "frontend/art_hd/SNES/Ohne Cover (USA).jpg"], rest)
    t = os.stat(os.path.join(w, *rest[0].split("/"))).st_mtime if rest else 0
    check("das neue Cover hat eine Zeit, die beide Seiten gleich lesen",
          abs(t % 1 - .37) < 1e-4, t)
    mini = miniaturen(w)
    check("bedarf.txt nennt alle", int(lesen(
        w, "frontend/thumb_cache/hd/bedarf.txt")) == ab["bedarf"]
        == len(mini), (ab.get("bedarf"), len(mini)))
    # Namen und Masse unabhaengig nachgerechnet
    falsch, geprueft = [], 0
    cover = {}
    for e in ab["cover"]:
        cover[e["p"]] = e["k"]
    for ms in ("frontend/art_hd/SNES/Super Mario World (USA).jpg",
               "frontend/art_hd/SNES/Grüße (Europe).png",
               "frontend/art_hd/SNES/Ohne Cover (USA).jpg",
               "docs/SNES/Named_Boxarts/F-Zero (USA).png",
               "frontend/art_hd/NES/Contra (USA).png",
               "frontend/art_hd/NES/Tetris (USA).png"):
        p = os.path.join(w, *ms.split("/"))
        ks = cover.get("/media/fat/" + ms) or []
        if len(ks) < 3:
            falsch.append((ms, ks))
        with Image.open(p) as q:
            bb, bh = q.size
        for k in ks:
            geprueft += 1
            name = schluessel("/media/fat/" + ms, os.stat(p), k["b"], k["h"],
                              ab["scharf"])
            kopf, mass = mini.get(name, (None, None))
            soll = VW.miniatur_mass(bb, bh, k["b"], k["h"])
            if name != k["k"] or mass != (tuple(soll) if soll else (0, 0)) \
                    or kopf not in ((b"ART1", b"JPG1") if soll
                                    else (b"ARTO",)):
                falsch.append((ms, k, kopf, mass))
        # 1.8: grosse Miniaturen als JPEG, wie der MiSTer sie schreibt
        with open(p, "rb") as d:
            for name, inhalt in KM.KERN.eintrag_rechnen(
                    (d.read(), ks, ab["scharf"], True)):
                if lesen(w, "frontend/thumb_cache/hd/%s/%s.art" % (
                        name[:2], name)) != inhalt:
                    falsch.append((ms, name, "Inhalt"))
    check("Name, Masse und Inhalt jeder Miniatur (%d)" % geprueft,
          not falsch and geprueft >= 18, falsch[:4])
    arten = [v[0] for v in mini.values()]
    check("grosse Miniaturen liegen als JPEG auf der Karte",
          arten.count(b"JPG1") >= 6, {a: arten.count(a) for a in arten})
    GEHOLT[:] = []
    st = lauf(w)
    check("zweiter Lauf: nichts zu tun, kein Netz", st["phase"] == "fertig"
          and st["geladen"] == 0 and st["mini"]["neu"] == 0
          and not GEHOLT and baum(w) == nach, st)


def test_versatz():
    print("\nTest 3: Zeitversatz")
    w = neue_karte("k3")
    alle = [os.path.join(w, *p.split("/")) for p in baum(w)
            if p.endswith((".png", ".jpg"))]
    for p in alle:
        os.utime(p, (1.7e9, 1.7e9))
    ort = [os.path.join(w, "frontend", "art_hd", "NES", "Contra (USA).png"),
           "/media/fat/frontend/art_hd/NES/Contra (USA).png"]
    alt = K.dateisystem, M.versatz_jetzt
    K.dateisystem = lambda p: "fat"
    M.versatz_jetzt = lambda: 3600
    try:
        st = lauf(w, cover=False)
        m = miniaturen(w)

        def da(v):
            return any(schluessel(ort[1], os.stat(ort[0]), b, h, s, v) in m
                       for b, h in ((697, 771), (270, 361), (342, 456))
                       for s in (0, 1))
        check("FAT32: Namen mit der Zeit des MiSTer", st["phase"] == "fertig"
              and len(m) > 10 and da(3600) and not da(0), st)
        # dieselbe Karte, der MiSTer sah aber die unveraenderte Zeit: Seine
        # Miniaturen verraten es
        c = os.path.join(w, "frontend", "thumb_cache")
        shutil.rmtree(c)
        M.versatz_jetzt = lambda: 0
        lauf(w, cover=False)
        richtig = miniaturen(w)
        opfer = sorted(glob.glob(os.path.join(c, "hd", "*", "*.art")))[::3]
        for p in opfer:
            os.remove(p)
        M.versatz_jetzt = lambda: 3600
        st = lauf(w, cover=False)
        check("vorhandene Miniaturen gehen vor: geeicht",
              miniaturen(w) == richtig
              and st["mini"]["neu"] == len(opfer), st)
    finally:
        K.dateisystem, M.versatz_jetzt = alt


def test_usb():
    print("\nTest 4: USB-Platte")
    w = neue_karte("k4", False)
    u = os.path.join(TMP, "platte")
    datei(u, "games/Genesis/Sonic (USA).md", os.urandom(3000))
    datei(u, "games/SNES/Zelda (USA).sfc", os.urandom(3000))
    datei(u, "games/SNES/Named_Boxarts/Zelda (USA).png", bild())
    datei(w, "frontend/art_hd/Genesis/Sonic (USA).jpg", bild())
    platte = baum(u)
    st = lauf(w, usb=u, cover=False)
    p = os.path.join(u, "games", "SNES", "Named_Boxarts",
                     "Zelda (USA).png")
    m = miniaturen(w)
    check("Spiele und Cover der Platte zaehlen mit", st["spiele"] == 8
          and st["mit_cover"] == 2 and any(schluessel(
              "/media/usb0/games/SNES/Named_Boxarts/Zelda (USA).png",
              os.stat(p), 697, 771, s) in m for s in (0, 1)), st)
    check("auf die Platte wird nichts geschrieben", baum(u) == platte)
    check("immer 1080p", (KM.BREITE, KM.HOEHE) == (1920, 1080)
          and not miniaturen(w, "sd"))


def test_fehler():
    print("\nTest 5: was schiefgehen kann")
    w = neue_karte("k5")
    vorher = baum(w)

    def grund(erwartet, **kw):
        st = lauf(kw.pop("karte", w), **kw)
        return st["phase"] == "fehler" and st["grund"] == erwartet or st
    leer = os.path.join(TMP, "leer5")
    datei(leer, "games/a")
    check("keine MiSTer-Karte", grund("keine_karte", karte=leer) is True)
    ohne = neue_karte("k5b")
    os.remove(os.path.join(ohne, "frontend", "LATEST_BUILD.json"))
    os.remove(os.path.join(ohne, "frontend", "frontend.py"))
    check("kein Dragend darauf", grund("kein_dragend", karte=ohne) is True)
    datei(w, "frontend/LATEST_BUILD.json", b'{"build_id": "2026-11-28-1"}')
    check("anderer Build", grund("andere_fassung") is True)
    datei(w, "frontend/LATEST_BUILD.json", BUILD)
    kaputt = datei(TMP, "kaputt.zip", b"keine zip")
    check("kaputtes Paket", grund("kaputt", paket=kaputt) is True)
    alt = KM.KERN.THUMB_ALGO_VERSION
    KM.KERN.THUMB_ALGO_VERSION = "2"
    check("anderes Rechenverfahren", grund("andere_fassung",
                                           cover=False) is True)
    KM.KERN.THUMB_ALGO_VERSION = alt
    alt = KM.FREI_LASSEN
    KM.FREI_LASSEN = 1 << 60
    st = lauf(w, cover=False)
    KM.FREI_LASSEN = alt
    check("Karte voll: Schluss, nicht jede Miniatur einzeln",
          st["phase"] == "fehler" and st["grund"] == "platz", st)
    check("... und nichts geschrieben", {
        p: v[2] for p, v in baum(w).items()} == {
        p: v[2] for p, v in vorher.items()})

    def python_weg(l_):
        l_.python = os.path.join(TMP, "gibtsnicht.exe")
    st = lauf(w, python_weg)
    check("Prozess startet nicht: Fehler statt Haenger",
          st["phase"] == "fehler", st)

    def anhalten(l_):
        alt_ = l_._setzen

        def setzen(**kw):
            alt_(**kw)
            if kw.get("abschnitt") == "dragend_einlesen":
                l_.anhalten()
        l_._setzen = setzen
    # ein Dragend, das ewig liest: Anhalten muss den Prozess beenden
    lange = datei(TMP, "lange.py", b"""import json, sys, time
e = json.load(open(sys.argv[1], encoding="utf-8"))["ergebnis"]
json.dump({"was": "einlesen"}, open(e + ".stand", "w"))
time.sleep(60)
""")
    t = time.time()
    M.__file__, alt = lange, M.__file__
    st = lauf(w, anhalten)
    M.__file__ = alt
    check("Anhalten, waehrend Dragend liest", st["phase"] == "angehalten"
          and time.time() - t < 20, st)

    def ziehen(l_):
        alt_ = KM.KartenKlient._schreiben

        def schreiben(s, ziel, daten):
            KM.KartenKlient._schreiben = alt_
            os.remove(os.path.join(w, "menu.rbf"))
            datei(w, "sperre")
            alt_(s, os.path.join(w, "sperre", "x"), daten)
        KM.KartenKlient._schreiben = schreiben
    st = lauf(w, ziehen, cover=False)
    check("Karte gezogen: klare Meldung", st["phase"] == "fehler"
          and st["grund"] == "keine_karte", st)
    datei(w, "menu.rbf")
    check("keine halben Dateien", not [
        p for p in baum(w) if ".tmp" in p])
    check("keine Reste in Temp", not [
        n for n in os.listdir(tempfile.gettempdir())
        if n.startswith("dragend_pc_mini_")])


GEHEIMNIS = b"GEHEIM-4711"


def sicherungskarte(name):
    w = neue_karte(name, False)
    datei(w, "saves/SNES/Zelda.sav", b"stand")
    datei(w, "saves/SNES/Secret of Mana.sav", b"mana")
    datei(w, "savestates/SNES/Grüße_1.ss", b"platz1")
    datei(w, "config/SNES.CFG", b"cfg")
    datei(w, "config/Secret of Mana.CFG", b"eigene")
    datei(w, "config/NES_Netplay.CFG", b"np")
    datei(w, "config/inputs/SNES_input_1234_v3.map", b"tasten")
    datei(w, "config/gross.bin", b"0" * (S.CONFIG_MAX + 1))
    datei(w, "MiSTer.ini", b"[MiSTer]\n")
    datei(w, "MiSTer_alt.ini", b"[MiSTer]\n;alt\n")
    datei(w, "frontend/favorites.json", b"[]")
    datei(w, "frontend/language", b"de")
    datei(w, "frontend/neuer_zugang.json", GEHEIMNIS)
    datei(w, "frontend/fe/sicherung.py",
          b"DRAUSSEN = frozenset(('neuer_zugang.json',))\nraise SystemExit")
    for p in ("retroachievements.cfg", "netplay.ini", "config/netplay.ini",
              "config/retroachievements.cfg", "config/wpa_supplicant.conf",
              "linux/wpa_supplicant.conf", "config/api_token.txt",
              "frontend/retroachievements.cfg", "frontend/town.json",
              "frontend/stream_config.json", "config/passwort.json"):
        datei(w, p, GEHEIMNIS)
    return w


def slauf(l_):
    l_.starten()
    l_.warten(60)
    return l_.stand()


def test_sicherung():
    print("\nTest 6: Sicherung")
    w = sicherungskarte("k6")
    vorher = baum(w)
    ziel = os.path.join(TMP, "sich")
    st = slauf(S.SicherungLauf(w, ziel, 1.79e9))
    check("fertig", st["phase"] == "fertig" and os.path.exists(st["datei"])
          and st["spielstaende"] == 3, st)
    check("die Karte bleibt unveraendert", baum(w) == vorher)
    with zipfile.ZipFile(st["datei"]) as z:
        namen = sorted(z.namelist())
        eigene = [n for n in namen if n.startswith("dragend/")]
        alles = b"".join(z.read(n) for n in namen)
        check("Zeit der Spielstaende bleibt", z.getinfo(
            "saves/SNES/Zelda.sav").date_time[0] >= 2024)
        with open(os.path.join(TMP, "innen.zip"), "wb") as f:
            f.write(z.read(eigene[0]))
    check("Inhalt", [n for n in namen if n not in eigene] == sorted([
        S.MANIFEST, "MiSTer.ini", "MiSTer_alt.ini", "config/SNES.CFG",
        "config/Secret of Mana.CFG", "config/NES_Netplay.CFG",
        "config/inputs/SNES_input_1234_v3.map", "saves/SNES/Zelda.sav",
        "saves/SNES/Secret of Mana.sav", "savestates/SNES/Grüße_1.ss"]),
        namen)
    with zipfile.ZipFile(os.path.join(TMP, "innen.zip")) as z:
        innen = z.namelist()
        alles += b"".join(z.read(n) for n in innen)
    check("keine Zugangsdaten, auch keine, die erst ein neueres Dragend "
          "kennt", GEHEIMNIS not in alles, innen)
    check("Dragends Sicherung besteht Dragends eigene Pruefung",
          "favorites.json" in innen and "language" in innen
          and S.DRAGEND.pruefen(os.path.join(TMP, "innen.zip")), innen)
    st2 = slauf(S.SicherungLauf(w, ziel, 1.79e9))
    check("gleiche Minute: eine zweite Datei",
          st2["datei"] != st["datei"] and len(os.listdir(ziel)) == 2)
    st = slauf(S.SicherungLauf(w, os.path.join(w, "sicherung")))
    check("Ordner auf der Karte: nein", st["grund"] == "ziel_karte"
          and not [n for n in os.listdir(ziel) if n.endswith(".tmp")], st)
    alt = S.RESERVE
    S.RESERVE = 1 << 60
    st = slauf(S.SicherungLauf(w, ziel))
    S.RESERVE = alt
    check("kein Platz am PC", st["grund"] == "platz_pc", st)
    l_ = S.SicherungLauf(w, os.path.join(TMP, "sich2"))
    plus = l_._plus

    def halt(feld, n=1):
        plus(feld, n)
        l_.anhalten()
    l_._plus = halt
    st = slauf(l_)
    check("Anhalten: keine halbe Sicherung", st["phase"] == "angehalten"
          and os.listdir(os.path.join(TMP, "sich2")) == [], st)
    datei(w, "MiSTer.ini", b"[MiSTer]\n")
    os.remove(os.path.join(w, "frontend", "frontend.py"))
    os.remove(os.path.join(w, "frontend", "LATEST_BUILD.json"))
    st = slauf(S.SicherungLauf(w, os.path.join(TMP, "sich3")))
    with zipfile.ZipFile(st["datei"]) as z:
        check("Karte ohne Dragend: Spielstaende trotzdem",
              "saves/SNES/Zelda.sav" in z.namelist()
              and not [n for n in z.namelist() if n.startswith("dragend/")])


def test_zurueck():
    print("\nTest 7: Zurueckbringen")
    w = sicherungskarte("k7")
    os.utime(os.path.join(w, "savestates", "SNES", "Grüße_1.ss"),
             (1.6e9, 1.6e9))
    st = slauf(S.SicherungLauf(w, os.path.join(TMP, "sich7")))
    zip_ = st["datei"]
    n = neue_karte("k7neu", False)
    datei(n, "saves/SNES/Zelda.sav", b"STAND")       # gleich lang
    datei(n, "saves/SNES/Secret of Mana.sav", b"mana")
    datei(n, "MiSTer.ini", b"diese Karte")
    vorher = baum(n)
    st = slauf(S.ZurueckLauf(n, zip_))
    check("fertig: 1 neu, 1 gleich, 1 anders", st["phase"] == "fertig"
          and (st["neu"], st["gleich"], st["anders"]) == (1, 1, 1)
          and st["dragend"], st)
    nach = baum(n)
    neu = sorted(set(nach) - set(vorher))
    check("neu sind nur der fehlende Spielstand und Dragends Sicherung",
          len(neu) == 2 and "savestates/SNES/Grüße_1.ss" in neu
          and any(re.fullmatch(r"frontend/sicherung/Dragend_Sicherung_"
                               r"[\w\-]+\.zip", x) for x in neu), neu)
    check("Vorhandenes und MiSTer.ini unberuehrt", all(
        nach[p] == v for p, v in vorher.items()))
    check("Zeit des Spielstands (auf 2 s)", abs(os.stat(os.path.join(
        n, "savestates", "SNES", "Grüße_1.ss")).st_mtime - os.stat(
            os.path.join(w, "savestates", "SNES", "Grüße_1.ss")).st_mtime)
        <= 2)
    st = slauf(S.ZurueckLauf(n, zip_))
    check("noch einmal: nichts Neues", st["neu"] == 0 and baum(n) == nach)
    boese = os.path.join(TMP, "boese.zip")
    with zipfile.ZipFile(boese, "w") as z:
        z.writestr(S.MANIFEST, json.dumps({"art": S.ART, "fassung": 1}))
        for x in ("saves/../../raus.txt", "saves/C:/x", "../saves/x",
                  "MiSTer.ini", "config/a.cfg", "linux/user-startup.sh",
                  "dragend/../x.zip", "dragend/anders.zip",
                  "savesneu/x"):
            z.writestr(x, b"boese")
    st = slauf(S.ZurueckLauf(n, boese))
    check("praeparierte Datei: nichts landet auf der Karte",
          baum(n) == nach and st["neu"] == 0
          and not os.path.exists(os.path.join(TMP, "raus.txt")), st)
    for name, inhalt in (("text", b"hallo"),):
        p = datei(TMP, "f_%s.zip" % name, inhalt)
        check("keine ZIP", slauf(S.ZurueckLauf(n, p))["grund"]
              == "keine_sicherung")
    fremd = os.path.join(TMP, "fremd.zip")
    with zipfile.ZipFile(fremd, "w") as z:
        z.writestr("saves/x.sav", b"x")
    check("fremde ZIP", slauf(S.ZurueckLauf(n, fremd))["grund"]
          == "keine_sicherung" and baum(n) == nach)
    with zipfile.ZipFile(fremd, "w") as z:
        z.writestr(S.MANIFEST, json.dumps({"art": "anders", "fassung": 1}))
        z.writestr("saves/x.sav", b"x")
    check("... auch mit einem fremden Zettel darin", slauf(S.ZurueckLauf(
        n, fremd))["grund"] == "keine_sicherung" and baum(n) == nach)
    with open(zip_, "rb") as f:
        roh = bytearray(f.read())
    with zipfile.ZipFile(zip_) as z:
        i = z.getinfo("savestates/SNES/Grüße_1.ss")
    leer = neue_karte("k7leer", False)
    v = baum(leer)
    a = i.header_offset + 30 + len(i.filename.encode()) + 1
    roh[a:a + 3] = b"\xff\xff\xff"
    p = datei(TMP, "defekt.zip", bytes(roh))
    st = slauf(S.ZurueckLauf(leer, p))
    check("beschaedigt: nichts geschrieben", st["phase"] == "fehler"
          and st["grund"] == "keine_sicherung" and baum(leer) == v, st)


def test_bau():
    print("\nTest 8: Bau und Texte")
    with open(os.path.join(_WURZEL, "pc_tools", "dragend_pc.py"),
              encoding="utf-8") as f:
        q = f.read()
    wf = lesen(_WURZEL, ".github/workflows/dragend_pc.yml").decode()
    bat = lesen(_WURZEL, "pc_tools/bauen_pc.bat").decode()
    check("alle Module kommen in die EXE", all(
        "--hidden-import " + m in x for x in (wf, bat) for m in (
            "dragend_pc_kartenmini", "dragend_pc_mister",
            "dragend_pc_sicherung")) and all(
                "fe%ssicherung.py;." % x in t
                for t, x in ((wf, "/"), (bat, "\\"))))
    check("Version 1.8", 'VERSION = "1.8"' in q)
    texte = None
    for k in ast.parse(q).body:
        if isinstance(k, ast.Assign) and getattr(
                k.targets[0], "id", "") == "TEXTE":
            texte = ast.literal_eval(k.value)
    gruende = {"kaputt"}
    for n in ("karte", "kartenmini", "sicherung"):
        t = lesen(_WURZEL, "pc_tools/dragend_pc_%s.py" % n).decode()
        gruende |= set(re.findall(
            r'(?:KartenFehler|_abbrechen)\("(\w+)"', t))
    check("jeder Grund hat einen Text", all(
        "ka_f_" + g in texte["de"] and "ka_f_" + g in texte["en"]
        for g in gruende), [g for g in gruende
                            if "ka_f_" + g not in texte["de"]])
    # Was die EXE nicht dabei hat, kann Dragend darin nicht laden
    braucht = set()
    for p in glob.glob(os.path.join(_WURZEL, "frontend", "*.py")) \
            + glob.glob(os.path.join(_WURZEL, "frontend", "fe", "*.py")):
        with open(p, encoding="utf-8") as f:
            for k in ast.walk(ast.parse(f.read())):
                if isinstance(k, ast.Import):
                    braucht |= {a.name for a in k.names}
                elif isinstance(k, ast.ImportFrom) and k.module \
                        and not k.level:
                    braucht.add(k.module)
    t = lesen(_WURZEL, "pc_tools/dragend_pc_mister.py").decode()
    hat = set()
    for k in ast.walk(ast.parse(t)):
        if isinstance(k, ast.Import):
            for a in k.names:
                teile = a.name.split(".")
                hat |= {".".join(teile[:i + 1]) for i in range(len(teile))}
    # Linux-Module ersetzt linux_ersatz(), audioop gibt es ab 3.13 nicht
    ersetzt = {"fcntl", "termios", "tty", "audioop"}
    fehlt = sorted(m for m in braucht if m.split(".")[0]
                   in getattr(sys, "stdlib_module_names", ())
                   and m not in hat and m not in ersetzt)
    check("jedes Modul, das Dragend braucht, ist genannt", not fehlt, fehlt)


def test_oberflaeche():
    print("\nTest 9: Oberflaeche")
    py = None
    for k in (os.environ.get("DRAGEND_PY_TK"), sys.executable,
              "/usr/bin/python3"):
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
    w = neue_karte("k9")
    datei(w, "saves/SNES/Zelda.sav", b"stand")
    r = subprocess.run(([x, "-a"] if sys.platform != "win32" else [])
                       + [py, os.path.join(
                           _HIER, "_dragend_pc_kartenmini_probe.py"),
                          w, PAKET, TMP], capture_output=True, timeout=200)
    aus = r.stdout.decode("utf-8", "replace")
    z = [z for z in aus.splitlines() if z.startswith("ERGEBNIS ")]
    if not z:
        check("Oberflaeche lief", False, aus[-300:]
              + r.stderr.decode("utf-8", "replace")[-900:])
        return
    for name, gut in json.loads(z[0][9:]):
        check("Oberflaeche: " + name, gut)
    check("Oberflaeche: keine Fehlerausgabe", b"Traceback" not in r.stderr,
          r.stderr[-500:])


if __name__ == "__main__":
    TMP = tempfile.mkdtemp(prefix="dragend_test_kmini_")
    # ein eigener Temp-Ordner: So stoeren sich zwei Laeufe zugleich nicht
    tempfile.tempdir = os.path.join(TMP, "temp")
    os.makedirs(tempfile.tempdir)
    os.environ["TEMP"] = os.environ["TMP"] = os.environ["TMPDIR"] = \
        tempfile.tempdir
    try:
        with open(os.path.join(_WURZEL, "frontend", "LATEST_BUILD.json"),
                  "rb") as f_:
            BUILD = f_.read()
        PAKET = os.path.join(TMP, "paket.zip")
        nr_ = sys.argv[1:] or [str(n) for n in range(1, 10)]
        if set(nr_) & set("23459"):
            paket_bauen(PAKET)
        NETZBILD = bild(512, 700) if Image else b""
        # ohne Angabe alle, sonst nur die genannten: ... 2 8
        for nr, teil in enumerate((
                test_zeiten, test_lauf, test_versatz, test_usb,
                test_fehler, test_sicherung, test_zurueck, test_bau,
                test_oberflaeche), 1):
            if str(nr) not in nr_:
                continue
            if Image is None and nr in (2, 3, 4, 5, 9):
                print("Test %d: uebersprungen (ohne Pillow)" % nr)
                continue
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
