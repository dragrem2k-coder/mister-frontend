#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 477: was Dragend PC uebers Netz liest und zurueckbringt
(fe/pc_zugriff.py) - ueber den echten Server, in einem Wegwerf-Ordner."""
import http.client
import io
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
import zlib
from urllib.parse import quote

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(WURZEL, "frontend"))
import fe.fehlerbericht as FB                             # noqa: E402
import fe.pc_zugriff as PCZ                               # noqa: E402
import fe.sicherung as SI                                 # noqa: E402
import fe.speicherplatz as SP                             # noqa: E402
import fe.verwaltung as VW                                # noqa: E402

rot = 0


def ok(was, gut, mehr=""):
    global rot
    print("%s %s%s" % ("OK  " if gut else "FEHL", was,
                       "" if gut else "  -> %r" % (mehr,)))
    rot += not gut


W = tempfile.mkdtemp(prefix="pcz_")
FAT = os.path.join(W, "fat")


def lege(name, inhalt=b"x"):
    p = os.path.join(FAT, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


gross = os.urandom(300000)
lege("saves/SNES/Zelda.sav", b"spielstand")
lege("saves/NES/Ü & Co #1.sav", gross)
lege("savestates/SNES/Zelda_1.ss", b"state")
lege("saves/SNES/halb.sav.tmp")
lege("config/SNES.cfg", b"cfg")
lege("config/inputs/SNES_input.map", b"map")
lege("config/inputs/NES_Netplay_input.map", b"map")
lege("config/netplay.ini", b"key=geheim")
lege("config/token.txt", b"geheim")
lege("MiSTer.ini", b"[MiSTer]\n")
lege("MiSTer_alt.ini", b"[MiSTer]\n")
lege("retroachievements.cfg", b"password=geheim")
lege("netplay.ini", b"key=geheim")
lege("linux/wpa_supplicant.conf", b"psk=geheim")
lege("frontend/town.json", b'{"schluessel":"geheim"}')
lege("frontend/favorites.json", b"[]")
lege("games/SNES/Zelda.sfc", b"rom")

PCZ.MISTER = SP.MISTER = FAT
SI.ORDNER = os.path.join(FAT, "frontend")
SI.ZIEL = os.path.join(FAT, "frontend", "sicherung")
FB.ZIEL = os.path.join(W, "bericht")
FREI = [8 << 30]
SP._statvfs = lambda p: (16 << 30, FREI[0])
SP.SPST._mounts = lambda pfad="": [(FAT, "exfat"), ("/media/usb0", "exfat")]

SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)})]
b = VW.Bestand(SYS, lambda: [os.path.join(FAT, "games")],
               art_basen=(os.path.join(W, "hd"), os.path.join(W, "sd")))
v = VW.Verwaltung(b, port=0, log=lambda *a: None)
v.pin_fn = lambda: None
v.bericht_fn = lambda: {"Spiele": 7}
v.port = 0
assert v.start()
PORT = v._httpd.server_address[1]


def frage(methode, pfad, roh=None, kopf=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=10)
    k = {"X-Dragend": "1"}
    k.update(kopf or {})
    try:
        c.request(methode, pfad, body=roh, headers=k)
        r = c.getresponse()
        return r.status, r.read()
    finally:
        c.close()


def js(pfad):
    st, d = frage("GET", pfad)
    return json.loads(d) if st == 200 else (st, d)


try:
    # ------------------------------------------------------ Laufwerke
    lw = js("/api/laufwerke")
    ok("Laufwerke: Karte und USB", [x["art"] for x in lw] == ["sd", "usb"]
       and lw[0]["frei"] == 8 << 30, lw)
    d = js("/api/bestand?sys=SNES&von=0&anzahl=50")
    ok("Bestand: ein Spiel, kein Cover", d["spiele"] == 1 and d["mit"] == 0
       and list(d["orte"].values()) == [[1, 3]], d)
    ok("Bestand: falscher Bereich abgelehnt",
       frage("GET", "/api/bestand?sys=SNES&von=-1&anzahl=5")[0] == 400
       and frage("GET", "/api/bestand?sys=SNES&von=x&anzahl=5")[0] == 400)

    # -------------------------------------------------------- Sicherung
    namen = {x[0]: x[1] for x in js("/api/sicherung_liste")}
    ok("Liste: Spielstaende, Einstellungen, ini", set(namen) == {
        "saves/SNES/Zelda.sav", "saves/NES/Ü & Co #1.sav",
        "savestates/SNES/Zelda_1.ss", "config/SNES.cfg",
        "config/inputs/SNES_input.map",
        "config/inputs/NES_Netplay_input.map", "MiSTer.ini",
        "MiSTer_alt.ini"}, sorted(namen))

    PCZ.TEIL_MAX = 100000
    roh, von = b"", 0
    n = quote("saves/NES/Ü & Co #1.sav")
    while True:
        st, t = frage("GET", "/api/sicherung_datei?name=%s&von=%d"
                      % (n, von))
        if st != 200 or not t:
            break
        roh += t
        von += len(t)
    ok("Datei kommt in Teilen heil an", st == 200 and roh == gross, st)
    ok("Pruefsumme", js("/api/sicherung_crc?name=" + n)["crc"]
       == zlib.crc32(gross))
    ok("Pruefsumme: fehlt = null",
       js("/api/sicherung_crc?name=saves/gibtsnicht")["crc"] is None)

    boese = ["retroachievements.cfg", "netplay.ini", "config/netplay.ini",
             "config/token.txt", "linux/wpa_supplicant.conf",
             "frontend/town.json", "saves/../retroachievements.cfg",
             "saves//x", "saves/./x", "../etc/passwd", "/etc/passwd",
             "saves\\..\\netplay.ini", "", "saves", "games/SNES/Zelda.sfc"]
    durch = [x for x in boese if frage(
        "GET", "/api/sicherung_datei?von=0&name=" + quote(x))[0] == 200]
    ok("Zugangsdaten und fremde Wege gesperrt", not durch, durch)

    st, z = frage("GET", "/api/sicherung_dragend")
    drin = zipfile.ZipFile(io.BytesIO(z)).namelist()
    ok("Dragends Sicherung ohne Town-Schluessel", "favorites.json" in drin
       and "town.json" not in drin and b"geheim" not in z, drin)
    ok("Dragends Sicherung hinterlaesst nichts auf der Karte",
       not os.path.exists(SI.ZIEL))

    # ---------------------------------------------------------- zurueck
    def rauf(name, daten, weg="/api/spielstand", zeit=1600000000, kopf=None):
        st, d = frage("POST", "%s?name=%s&zeit=%d" % (
            weg, quote(name), zeit), daten, kopf)
        return json.loads(d).get("neu") if st == 200 else (print(d), st)[1]

    ok("fehlender Spielstand kommt zurueck",
       rauf("saves/GBA/Neu.sav", b"neu") is True)
    p = os.path.join(FAT, "saves", "GBA", "Neu.sav")
    ok("  mit Inhalt und Zeit", open(p, "rb").read() == b"neu"
       and int(os.stat(p).st_mtime) == 1600000000)
    ok("vorhandener bleibt",
       rauf("saves/SNES/Zelda.sav", b"anders") is False
       and open(os.path.join(FAT, "saves", "SNES", "Zelda.sav"),
                "rb").read() == b"spielstand")
    halb = io.BytesIO(b"nur der Anfang")
    try:
        PCZ.spielstand_schreiben("saves/GBA/Halb.sav", halb.read, 5000)
        erg = "geschrieben"
    except ValueError:
        erg = "abgelehnt"
    ok("Verbindung reisst ab: kein halber Spielstand", erg == "abgelehnt"
       and not [f for f in os.listdir(os.path.join(FAT, "saves", "GBA"))
                if f.startswith("Halb")], erg)
    ok("config und ini nie zurueck", rauf("config/Neu.cfg", b"x") == 400
       and rauf("MiSTer_neu.ini", b"x") == 400
       and rauf("saves/../x.sav", b"x") == 400
       and not os.path.exists(os.path.join(FAT, "config", "Neu.cfg")))
    ok("ohne X-Dragend abgelehnt",
       rauf("saves/GBA/B.sav", b"x", kopf={"X-Dragend": "0"}) == 403)
    ok("Dragends Sicherung ablegen", rauf(
        "Dragend_Sicherung_2026-12-29_1000.zip", b"PK",
        "/api/sicherung_ablegen") is True)
    ok("  nur mit richtigem Namen", rauf(
        "../town.json", b"PK", "/api/sicherung_ablegen") == 400)
    FREI[0] = 1000
    ok("Karte voll: abgelehnt, nichts geschrieben",
       rauf("saves/GBA/Voll.sav", b"x") == 400 and not os.path.exists(
           os.path.join(FAT, "saves", "GBA", "Voll.sav")))
    FREI[0] = 8 << 30
    ok("nichts Halbes liegt herum", not [
        f for o, _d, fs in os.walk(FAT) for f in fs
        if f.endswith(".tmp") and f != "halb.sav.tmp"])

    # Verknuepfung hinaus aus saves/
    try:
        os.symlink(os.path.join(FAT, "linux"),
                   os.path.join(FAT, "saves", "raus"),
                   target_is_directory=True)
        ok("Verknuepfung nach draussen gesperrt", frage(
            "GET", "/api/sicherung_datei?von=0&name=saves/raus/"
            "wpa_supplicant.conf")[0] == 400)
    except OSError:
        print("--   Verknuepfung: hier nicht moeglich")

    # ---------------------------------------------------- Fehlerbericht
    st, z = frage("GET", "/api/fehlerbericht")
    ok("Fehlerbericht als ZIP", st == 200 and b"Spiele" in
       zipfile.ZipFile(io.BytesIO(z)).read("info.txt"), st)

    # -------------------------------------------------------------- PIN
    v.pin_fn = lambda: "1234"
    ok("mit PIN: ohne sie nichts", all(frage("GET", x)[0] == 401
                                       for x in VW.PC_WEGE))
    v.pin_fn = lambda: None

    # dieselbe Regel wie im PC-Programm
    def regel(pfad):
        q = open(os.path.join(WURZEL, *pfad.split("/")),
                 encoding="utf-8").read()
        return re.search(r'    n = name\.rsplit.*?is not None\n', q,
                         re.S).group(0)
    ok("geheim() wie in Dragend PC", regel("frontend/fe/pc_zugriff.py")
       == regel("pc_tools/dragend_pc_sicherung.py"))
finally:
    v.stop()
    shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not rot else "%d ROT" % rot))
sys.exit(1 if rot else 0)
