#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 478: Dateien auf Karte und USB-Platte fuer Dragend PC
(fe/pc_dateien.py) und update_all vom PC (fe/fern_update.py), ueber den
echten Server in einem Wegwerf-Ordner.

Der Teil mit den Dateien braucht Linux (Pfade, Verknuepfungen). Unter Windows
laufen nur die Regeln und update_all."""
import http.client
import json
import os
import shutil
import sys
import tempfile
import threading
import time
from urllib.parse import quote

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(WURZEL, "frontend"))
import fe.fern_update as FU                               # noqa: E402
import fe.pc_dateien as PCD                               # noqa: E402
import fe.pc_zugriff as PCZ                               # noqa: E402
import fe.rom_loeschen as RL                              # noqa: E402
import fe.verwaltung as VW                                # noqa: E402

rot = 0


def ok(was, gut, mehr=""):
    global rot
    print("%s %s%s" % ("OK  " if gut else "FEHL", was,
                       "" if gut else "  -> %r" % (mehr,)))
    rot += not gut


print("Teil 1: das Schloss")
S = PCD.schloss
zu = ["linux", "Linux/u-boot.txt", "Scripts/cifs_mount.sh", ".config",
      "games/.versteckt", "frontend/town.json", "frontend/x.log",
      "retroachievements.cfg", "games/RetroAchievements.cfg", "netplay.ini",
      "saves/town.JSON", "config/token.txt", "games/a.patreonkey",
      "dragend_papierkorb/x/0/a.sfc", "System Volume Information",
      "MiSTer_Frontend/frontend/stream_config.json"]
lesen = ["MiSTer", "MiSTer.ini", "menu.rbf", "frontend/fe/art.py",
         "frontend/fe", "Frontend", "dragend_osd/MiSTer", "config/SNES.cfg",
         "config/inputs/SNES_input.map", "docs/a.pdf", "zaparoo/x",
         "_Arcade/x.mra", "_Console"]
frei = ["games", "games/SNES/a.sfc", "saves/SNES/a.sav", "music/a.mp3",
        "wallpapers", "savestates/x", "screenshots/a.png"]
ORDNER = ("linux", ".config", "frontend/fe", "Frontend", "_Console", "games",
          "wallpapers", "System Volume Information")
for soll, liste in (("zu", zu), ("lesen", lesen), ("", frei)):
    schlecht = [p for p in liste if S(True, p.split("/"), p in ORDNER)
                != soll]
    ok("Karte, %s" % (soll or "frei"), not schlecht, schlecht)
ok("USB: frei bis auf Zugangsdaten und Papierkorb", [
    S(False, p.split("/")) for p in (
        "a.txt", "linux/x", "_Arcade/a.mra", "games/a", "x/town.json",
        "dragend_papierkorb", "$RECYCLE.BIN/x")]
    == ["", "", "", "", "zu", "zu", "zu"])

print("Teil 2: update_all")
W = os.path.realpath(tempfile.mkdtemp(prefix="pcd_"))
uhr = [100.0]
fertig = os.path.join(W, "fertig")
u = FU.FernUpdate(fertig, lambda: uhr[0])
ok("am Anfang nichts", u.stand()["zustand"] == "aus" and not u.faellig())
u.anfordern()
ok("angefordert", u.stand()["zustand"] == "wartet" and u.faellig())


def grund(fn, *a, **k):
    try:
        fn(*a, **k)
    except ValueError as e:
        return str(e)
    except OSError as e:
        return "OSError %s" % e
    return None


ok("nicht zweimal", grund(u.anfordern) == "laeuft schon")
uhr[0] += FU.VERFAELLT + 1
ok("ein alter Auftrag verfaellt", u.stand()["zustand"] == "verfallen"
   and not u.faellig())
u.anfordern()
u.beginnt()
ok("laeuft", u.stand()["zustand"] == "laeuft" and u.fern
   and grund(u.anfordern) == "laeuft schon" and not u.faellig())
FU.VCS = os.path.join(W, "vcs")
FU.AKTIV = os.path.join(W, "aktiv")
with open(FU.AKTIV, "w") as f:
    f.write("tty3\n")
bild = ["Update All 2.11", "", "Lade Ü ✓", ""]
with open(FU.VCS + "a3", "wb") as f:
    f.write(bytes([4, 20, 0, 0]) + b"x" * 160)
with open(FU.VCS + "u3", "wb") as f:
    f.write("".join(z.ljust(20) for z in bild).replace(" ", "\0", 1)
            .encode("utf-32-le"))
ok("der Text der Konsole", u.stand()["zeilen"] == [
    "Update All 2.11", "", "Lade Ü ✓"], u.stand())
with open(fertig, "w") as f:
    f.write("0\n")
ok("fertig, wartet noch auf eine Taste", u.stand()["code"] == "0"
   and u.stand()["zustand"] == "laeuft")
u.endet()
ok("zu Ende", u.stand()["zustand"] == "fertig" and u.stand()["code"] == "0"
   and not u.fern and u.stand()["zeilen"] == [])
if sys.platform != "win32":
    ok("fremde Taste, und keine ohne update_all", [
        grund(u.taste, x) for x in ("rm", None, "enter")]
        == ["nicht erlaubt", "nicht erlaubt", "laeuft nicht"])
u.beginnt()
ok("aus dem Menue am Fernseher: nicht fern", not u.fern)

# Build 479: die Tasten kommen von der virtuellen Tastatur
getippt, senden_echt = [], FU.VTAST.senden
FU.VTAST.senden = lambda code, *a, **k: getippt.append(code) or True
for x in ("hoch", "runter", "links", "rechts", "enter", "esc"):
    u.taste(x)
ok("jede Taste einmal, als Taste und nicht als Zeichen", getippt
   == [103, 108, 105, 106, 28, 1], getippt)
ok("auch dann nichts Fremdes", grund(u.taste, "rm") == "nicht erlaubt"
   and len(getippt) == 6, getippt)
ok("jede Taste hat beide Wege", set(FU.CODES) == set(FU.TASTEN))
FU.VTAST.senden = senden_echt
u.endet()

print("Teil 3: im Frontend")
with open(os.path.join(WURZEL, "frontend", "frontend.py"),
          encoding="utf-8") as f:
    q = f.read()
ok("Menue und PC nehmen denselben Weg", q.count("self.update_all_lauf(")
   == 2 and "self.update_all_lauf(fern=True)" in q)
ok("nur vom PC gestartet endet es ohne Taste",
   "warten=UAFERN.WARTEN_AM_ENDE" in q and '" -t %d" % warten' in q)
ok("der Auftrag kommt in der Hauptschleife an",
   'return "fern_update"' in q and 'act == "fern_update"' in q)

if sys.platform == "win32":
    shutil.rmtree(W, ignore_errors=True)
    print("\n(der Teil mit den Dateien braucht Linux)")
    print("%s" % ("ALLES GRUEN" if not rot else "FEHLER: %d" % rot))
    sys.exit(bool(rot))

print("Teil 4: Dateien, ueber den Server")
FAT, USB = os.path.join(W, "fat"), os.path.join(W, "usb0")
NAS = os.path.join(FAT, "cifs")


def lege(p, inhalt=b"x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


def lies(*p):
    with open(os.path.join(*p), "rb") as f:
        return f.read()


gross = os.urandom(5 * 1024 * 1024)
lege(FAT + "/games/SNES/Zelda.sfc", b"rom")
lege(FAT + "/games/SNES/Ü & Co #1.sfc", gross)
lege(FAT + "/games/Sammlung/a/1.bin", b"1")
lege(FAT + "/games/Sammlung/b/2.bin", b"22")
os.makedirs(FAT + "/games/Sammlung/leer")
os.makedirs(FAT + "/games/leer")
lege(FAT + "/games/Heikel/town.json", b"geheim")
lege(FAT + "/games/Heikel/a.sfc", b"a")
lege(FAT + "/MiSTer.ini", b"[MiSTer]")
lege(FAT + "/retroachievements.cfg", b"geheim")
lege(FAT + "/frontend/town.json", b"geheim")
lege(FAT + "/frontend/fe/art.py", b"py")
lege(FAT + "/frontend/frontend.log", b"log")
lege(FAT + "/linux/linux.img", b"img")
lege(FAT + "/saves/SNES/Zelda.sav", b"stand")
lege(USB + "/games/PSX/Spiel.cue", b"cue")
lege(USB + "/notiz.txt", b"n")
lege(NAS + "/games/x.sfc", b"nas")
lege(W + "/draussen/geheim.txt", b"draussen")
os.symlink(USB + "/games/PSX", FAT + "/games/PSX")
os.symlink(FAT + "/frontend", USB + "/umweg")
os.symlink(W + "/draussen", USB + "/raus")
for i in range(PCD.SEITE + 5):
    lege(USB + "/viele/%04d.txt" % i)

ORTE = [("SD", FAT, "sd"), ("usb0", USB, "usb"), ("cifs", NAS, "netz")]
PCZ.laufwerke = lambda: [{"name": n, "pfad": p, "art": a, "gesamt": 9 << 30,
                          "frei": 5 << 30} for n, p, a in ORTE]
RL.MEDIEN = W
RL.KORB_DATEI = os.path.join(FAT, "frontend", "rom_papierkorb.json")
RL._da = lambda p: p in (FAT, USB, NAS)
PCD.AUS = os.path.join(FAT, "frontend", "pc_dateien_aus")
FREI = [5 << 30]
PCZ.SPEICHER._statvfs = lambda p: (9 << 30, FREI[0])

v = VW.Verwaltung(VW.Bestand([], lambda: []), port=0, log=lambda *a: None,
                  host="127.0.0.1")
v.pin_fn = lambda: None
v.update = u
v.start()


def ruf(methode, weg, k=None, roh=None, kopf=None):
    c = http.client.HTTPConnection("127.0.0.1", v.port, timeout=20)
    h = {"X-Dragend": "1"}
    h.update(kopf or {})
    c.request(methode, weg, roh if roh is not None else
              json.dumps(k).encode() if k is not None else None, h)
    r = c.getresponse()
    d = r.read()
    c.close()
    return r.status, (json.loads(d.decode("utf-8")) if "json" in (
        r.getheader("Content-Type") or "") else d)


def liste(lw, pfad="", von=0):
    return ruf("GET", "/api/dateien?lw=%s&pfad=%s&von=%d" % (
        quote(lw), quote(pfad), von))


def datei(lw, pfad, von=0):
    return ruf("GET", "/api/datei?lw=%s&pfad=%s&von=%d" % (
        quote(lw), quote(pfad), von))


def hoch(lw, pfad, name, roh, ersetzen=0):
    return ruf("POST", "/api/datei_hoch?lw=%s&pfad=%s&name=%s&zeit=1700000000"
               "&ersetzen=%d" % (quote(lw), quote(pfad), quote(name),
                                 ersetzen), roh=roh)


def tun(was, **k):
    return ruf("POST", "/api/datei_" + was, k)


try:
    s, d = ruf("GET", "/api/dateien")
    ok("Karte, USB und Netz", [w["name"] for w in d["laufwerke"]]
       == ["SD", "usb0", "cifs"], d)
    s, d = liste(FAT)
    e = {x[0]: x[4] for x in d["eintraege"]}
    ok("die Karte mit ihren Schloessern", [e.get(n) for n in (
        "games", "saves", "frontend", "MiSTer.ini", "linux",
        "retroachievements.cfg", "cifs")]
        == ["", "", "lesen", "lesen", "zu", "zu", ""] and not d["frei"], e)
    s, d = liste(FAT, "games/SNES")
    ok("Ordner mit Groesse und Zeit", d["eintraege"][0][:3]
       == ["Zelda.sfc", False, 3] and d["frei"], d)
    s, d = liste(USB, "viele")
    s2, d2 = liste(USB, "viele", d["bis"])
    ok("ein grosser Ordner kommt in Stuecken", (len(d["eintraege"]), len(
        d2["eintraege"]), d["gesamt"]) == (PCD.SEITE, 5, PCD.SEITE + 5))
    ok("Verknuepfung auf die USB-Platte geht auf", liste(
        FAT, "games/PSX")[1]["eintraege"][0][0] == "Spiel.cue")
    teile = b""
    while True:
        s, x = datei(FAT, "games/SNES/Ü & Co #1.sfc", len(teile))
        if s != 200 or not x:
            break
        teile += x
    ok("holen, in Teilen", teile == gross)
    ok("Lesbares ja, Zugangsdaten nein", [datei(FAT, p)[0] for p in (
        "MiSTer.ini", "frontend/fe/art.py", "retroachievements.cfg",
        "frontend/town.json", "linux/linux.img", "games/Heikel/town.json")]
        == [200, 200, 400, 400, 400, 400])
    ok("Umwege: hinaus, ueber Verknuepfungen, falsch geschrieben", {
        datei(*x)[0] for x in (
            (USB, "raus/geheim.txt"), (USB, "umweg/town.json"),
            (USB, "umweg/frontend.log"),
            (FAT, "../draussen/geheim.txt"), (FAT, "games/../frontend/"
                                              "town.json"),
            (FAT, "/etc/passwd"), (W, "draussen/geheim.txt"), ("/", "etc"),
            (FAT, "games/SNES/zelda.sfc"), (FAT, "games//SNES/Zelda.sfc"),
            (FAT, "games\\SNES"), (FAT, "games/SNES"))} == {400})
    lege(FAT + "/games/ZELDA~1.SFC")
    echt, os.listdir = os.listdir, lambda o: ["Zelda.sfc"]
    try:
        # wie auf FAT: auch unter dem kurzen Namen zu finden
        w = grund(PCD._steht_da, FAT + "/games", "ZELDA~1.SFC")
    finally:
        os.listdir = echt
    ok("nur der Name, der im Ordner steht", w == "nicht da", w)
    ok("ohne den Kopf X-Dragend: nein", ruf(
        "POST", "/api/datei_weg", {"lw": USB, "pfad": "notiz.txt"},
        kopf={"X-Dragend": "0"})[0] == 403
       and os.path.exists(USB + "/notiz.txt"))

    s, d = hoch(USB, "games/PSX", "Neu (De).bin", gross)
    ok("hinauf: gleich, mit Zeit, ohne Rest", (s, d.get("ergebnis"))
       == (200, "neu") and lies(USB, "games/PSX/Neu (De).bin") == gross
       and os.path.getmtime(USB + "/games/PSX/Neu (De).bin") == 1700000000
       and sorted(os.listdir(USB + "/games/PSX")) == ["Neu (De).bin",
                                                      "Spiel.cue"], d)
    ok("gibt es schon: bleibt", hoch(USB, "", "notiz.txt", b"neu")[1]
       == {"fehler": "gibt es schon"} and lies(USB, "notiz.txt") == b"n"
       and "notiz.txt.dragend_neu" not in os.listdir(USB))
    ok("ersetzen: die alte liegt im Papierkorb", hoch(
        USB, "", "notiz.txt", b"neu", 1)[1] == {"ergebnis": "ersetzt"}
        and lies(USB, "notiz.txt") == b"neu"
        and lies(RL.laden()[0]["teile"][0]["nach"]) == b"n")
    ok("ein Ordner wird nie ersetzt", hoch(USB, "", "games", b"x", 1)[1]
       == {"fehler": "gibt es schon"} and os.path.isdir(USB + "/games"))
    ok("wohin nicht: Karte oben, frontend, linux, ueber eine Verknuepfung", {
        hoch(*x)[0] for x in (
            (FAT, "", "a.txt", b"x"), (FAT, "frontend", "a.py", b"x"),
            (FAT, "frontend/fe", "art.py", b"x", 1),
            (FAT, "linux", "a", b"x"), (USB, "umweg/fe", "a.py", b"x"),
            (USB, "raus", "a", b"x"), (USB, "gibtsnicht", "a", b"x"))}
        == {400} and lies(FAT, "frontend/fe/art.py") == b"py")
    ok("Namen, die nicht gehen", {hoch(USB, "", n, b"x")[0] for n in (
        "", "..", "a/b", "a:b", "a.", " a", ".versteckt", "town.json",
        "x" * 300)} == {400})
    FREI[0] = 1000
    ok("kein Platz: nichts bleibt liegen", hoch(USB, "", "p.bin", b"x" * 99)[1]
       == {"fehler": "kein Platz"} and "p.bin" not in "".join(
           os.listdir(USB)))
    FREI[0] = 5 << 30

    ok("umbenennen", tun("name", lw=FAT, pfad="games/SNES/Zelda.sfc",
                         name="Zelda (De).sfc")[0] == 200
       and lies(FAT, "games/SNES/Zelda (De).sfc") == b"rom")
    lege(FAT + "/games/SNES/B.sfc", b"b")
    ok("umbenennen auf etwas Vorhandenes: nein", tun(
        "name", lw=FAT, pfad="games/SNES/B.sfc", name="Zelda (De).sfc")[0]
        == 400 and lies(FAT, "games/SNES/B.sfc") == b"b")
    ok("nur gross und klein", tun("name", lw=FAT, pfad="games/SNES/B.sfc",
                                  name="b.sfc")[0] == 200)
    ok("neuer Ordner", tun("ordner", lw=USB, pfad="games", name="Neu")[0]
       == 200 and os.path.isdir(USB + "/games/Neu") and tun(
           "ordner", lw=USB, pfad="games", name="Neu")[0] == 400)
    ok("gesperrt bleibt gesperrt", {tun(*x[:1], lw=x[1], pfad=x[2],
                                        name="neu")[0] for x in (
        ("name", FAT, "MiSTer.ini"), ("weg", FAT, "MiSTer.ini"),
        ("weg", FAT, "frontend"), ("weg", FAT, "linux"), ("weg", FAT, ""),
        ("weg", USB, ""), ("weg", FAT, "cifs"), ("weg", FAT, "games/PSX"),
        ("name", FAT, "retroachievements.cfg"), ("ordner", FAT, ""),
        ("weg", FAT, "saves"), ("name", FAT, "games"),
        ("name", USB, "games"), ("weg", USB, "umweg/fe"), ("weg", FAT, "games/Heikel"))} == {400}
        and os.path.exists(FAT + "/games/Heikel/a.sfc"))

    s, d = tun("weg", lw=FAT, pfad="saves/SNES/Zelda.sav")
    ok("loeschen: in den Papierkorb derselben Platte", s == 200
       and not os.path.exists(FAT + "/saves/SNES/Zelda.sav")
       and os.path.isdir(FAT + "/dragend_papierkorb/" + d["id"]))
    korb = ruf("GET", "/api/datei_korb")[1]
    ok("im Papierkorb zu sehen", korb[0]["titel"] == "Zelda.sav"
       and korb[0]["von"] == FAT + "/saves/SNES/Zelda.sav", korb[:1])
    plan = RL.Plan("am Fernseher")
    plan.dazu(lege(FAT + "/games/SNES/TV.sfc"))
    RL.verschieben(plan, "SNES")
    ok("was am Fernseher geloescht wurde, steht nicht dabei",
       len(RL.laden()) > len(ruf("GET", "/api/datei_korb")[1])
       and "am Fernseher" not in str(ruf("GET", "/api/datei_korb")[1]))
    ok("und zurueck", tun("zurueck", id=d["id"])[0] == 200
       and lies(FAT, "saves/SNES/Zelda.sav") == b"stand")
    ok("Fremdes nicht zurueck", tun("zurueck", id="20200101-000000")[0]
       == 400)
    s, d = tun("weg", lw=FAT, pfad="games/Sammlung")
    ok("ein ganzer Ordner", s == 200 and not os.path.exists(
        FAT + "/games/Sammlung") and tun("zurueck", id=d["id"])[0] == 200
        and lies(FAT, "games/Sammlung/b/2.bin") == b"22", d)
    n = len(RL.laden())
    ok("ein leerer Ordner geht einfach weg", tun(
        "weg", lw=FAT, pfad="games/leer") == (200, {"ok": True, "id": ""})
        and len(RL.laden()) == n)
    alt, PCD.ORDNER_MAX = PCD.ORDNER_MAX, 100
    ok("zu viele auf einmal: nein", tun("weg", lw=USB, pfad="viele")[1]
       == {"fehler": "zu viele"} and len(os.listdir(USB + "/viele"))
       == PCD.SEITE + 5)
    PCD.ORDNER_MAX = alt
    ok("USB und Netzlaufwerk", tun("weg", lw=USB, pfad="notiz.txt")[0] == 200
       and tun("weg", lw=NAS, pfad="games/x.sfc")[0] == 200
       and os.path.isdir(NAS + "/dragend_papierkorb"))

    from fe import mister_system as MS
    MS.SCRIPTS_DIR = os.path.join(W, "Scripts")
    ok("update_all fehlt", ruf("POST", "/api/update_all", {})[0] == 400
       and ruf("GET", "/api/update_all")[1]["da"] is False)
    lege(W + "/Scripts/update_all.sh")
    uhr[0] += 100
    ok("update_all angefordert", ruf("POST", "/api/update_all", {})[0] == 200
       and u.faellig() and ruf("GET", "/api/update_all")[1]["zustand"]
       == "wartet")
    ok("Taste, bevor es laeuft: nein", ruf(
        "POST", "/api/update_all_taste", {"taste": "enter"})[0] == 400)

    lege(PCD.AUS, b"")
    PCD._geprueft.clear()
    ok("ausgeschaltet", ruf("GET", "/api/dateien")[1]
       == {"laufwerke": [], "an": False} and {
           liste(USB)[0], datei(USB, "viele/0001.txt")[0],
           hoch(USB, "", "z", b"x")[0],
           tun("weg", lw=USB, pfad="viele/0001.txt")[0]} == {400})
finally:
    v.stop()
    shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not rot else "FEHLER: %d" % rot))
sys.exit(bool(rot))
