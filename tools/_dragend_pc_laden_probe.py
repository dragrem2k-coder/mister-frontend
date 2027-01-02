#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_laden.py: das Fenster "Bilder &
Anleitungen laden" bedienen, gegen Dragends echte Verwaltung mit einem
Wegwerf-Ordner und nachgebauten Sammlungen. Ins Netz geht hier nichts.
Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import zipfile
from urllib.parse import quote

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
sys.path.insert(1, os.path.join(os.path.dirname(_HIER), "frontend"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_laden as L                             # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import fe.anleitung as ANL                               # noqa: E402
import fe.art as ART                                     # noqa: E402
import fe.pc_dateien as PCD                              # noqa: E402
import fe.pc_docs as PCDO                                # noqa: E402
import fe.pc_zugriff as PCZ                              # noqa: E402
import fe.verwaltung as VW                               # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
W, erg = A["ordner"], {}
FAT = os.path.join(W, "fat")
DOCS = os.path.join(FAT, "docs")


def lege(name, inhalt=b"x"):
    p = os.path.join(FAT, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


def lies(name):
    with open(os.path.join(DOCS, *name.split("/")), "rb") as f:
        return f.read()


def bytes_bild(farbe, art="JPEG", mass=(220, 300)):
    from PIL import Image, ImageDraw
    b = Image.new("RGB", mass, farbe)
    ImageDraw.Draw(b).ellipse((30, 40, mass[0] - 30, mass[1] - 40),
                              fill=(240, 240, 240))
    r = io.BytesIO()
    b.save(r, art)
    return r.getvalue()


# ------------------------------------------- die nachgebauten Sammlungen
NETZ_DA, GEFRAGT = {}, []


def sammlung(gruppe, name, art, ordner, dateien, index=None):
    basis = "%sartworkdb-%s/media-%s/" % (L.BILDER_URL, gruppe, art)
    f = {}
    for n, daten in dateien.items():
        weg = "docs/%s/%s" % (ordner, n)
        NETZ_DA[basis + quote(weg)] = daten
        f[weg] = {"size": len(daten), "hash": hashlib.md5(
            daten).hexdigest()}
    if index:
        weg = "docs/%s/index.tsv" % ordner
        NETZ_DA[basis + quote(weg)] = index.encode("utf-8")
        f[weg] = {"size": len(index), "hash": "0"}
    liste("%sartworkdb-%s/db/%s_%s.json.zip" % (
        L.BILDER_URL, gruppe, name, art), {"base_files_url": basis,
                                           "files": f})


def liste(url, d):
    r = io.BytesIO()
    with zipfile.ZipFile(r, "w") as z:
        z.writestr("db.json", json.dumps(d))
    NETZ_DA[url] = r.getvalue()


def anleitungen(name, ordner, dateien):
    f = {}
    for n, daten in dateien.items():
        url = L.PDF_URL + "mister-manuals/" + quote(n)
        NETZ_DA[url] = daten
        f["|docs/%s/%s" % (ordner, n)] = {
            "size": len(daten), "hash": hashlib.md5(daten).hexdigest(),
            "url": url}
    # was nie angenommen werden darf
    f["|docs/%s/boese.pdf" % ordner] = {"size": 3, "hash": "0",
                                        "url": "https://example.org/x.pdf"}
    f["|linux/x/y/z.pdf"] = {"size": 3, "hash": "0", "url": L.PDF_URL + "z"}
    liste("%smanualsdb-%s/db/db.json.zip" % (L.LISTEN_URL, name),
          {"files": f})


class Antwort(io.BytesIO):
    headers = {}


def urlopen(req, timeout=0):
    url = req.full_url
    GEFRAGT.append(url)
    if url not in NETZ_DA:
        raise urllib.error.HTTPError(url, 404, "weg", {}, None)
    return Antwort(NETZ_DA[url])


L.urllib.request.urlopen = urlopen
ROT, BLAU, GELB = [bytes_bild(x) for x in (
    (190, 40, 50), (40, 70, 190), (220, 180, 40))]
SCHIRM = bytes_bild((20, 90, 60), "PNG", (256, 224))
TITEL = bytes_bild((70, 30, 110), "PNG", (256, 224))
PDF = b"%PDF-1.4 " + os.urandom(300000)
sammlung("nintendo-consoles", "snes", "box2d", "SNES/Artwork", {
    "Kletterheld (USA).jpg": ROT, "Blitzigel (USA).jpg": BLAU,
    "Sternenpilot (USA).jpg": GELB, "Anderes Spiel (USA).jpg": ROT,
    "Kaputt (USA).jpg": GELB, "Mondfahrer (USA).jpg": BLAU},
    "#name\tcrc\tsize\tkey\n"
    "Hoshi no Pilot (Japan)\t1\t2\tSternenpilot (USA)\n"
    "Sternenpilot (USA)\t3\t2\tSternenpilot (USA)\n")
sammlung("nintendo-consoles", "snes", "snap", "SNES/Screenshots", {
    "Kletterheld (USA).png": SCHIRM, "Sternenpilot (USA).png": SCHIRM})
sammlung("nintendo-consoles", "snes", "title", "SNES/Titles", {
    "Kletterheld (USA).png": TITEL})
anleitungen("snes", "SNES/Manuals", {"Kletterheld.pdf": PDF,
                                     "Sternenpilot.pdf": PDF[:-5]})
sammlung("arcade", "arcade", "box2d", "Arcade/Artwork", {
    "knobo.jpg": ROT, "zwurm.jpg": BLAU}, "#n\tc\ts\tk\nknobo\t\t\tknobo\n"
    "knoboj\t\t\tknobo\n")
# die Datei im Netz ist nicht die aus der Liste
NETZ_DA[L.BILDER_URL + "artworkdb-nintendo-consoles/media-box2d/" + quote(
    "docs/SNES/Artwork/Kaputt (USA).jpg")] = GELB[:-3] + b"abc"

# ------------------------------------------- der nachgebaute MiSTer
for n in ("Kletterheld (Europe)", "Blitzigel (USA)", "Hoshi no Pilot (Japan)",
          "Hoshi no Pilot (Japan) (Rev 1)", "Eigenbau", "Kaputt (USA)",
          "Mondfahrer (USA)"):
    lege("games/SNES/%s.sfc" % n)
lege("games/NDS/Schiffe.nds")
lege("_Arcade/Der grosse Knobo (Japan).mra",
     b"<misterromdescription>\n<setname>knoboj</setname></m>")
ALT = b"\xff\xd8\xff mein eigenes"
lege("docs/SNES/Artwork/Mondfahrer (USA).jpg", ALT)
ART.DOCS_BASE = ANL.DOCS_BASE = DOCS
ART.FREMD_ZUSATZ_WURZELN = ()
ART.LEER_MERKER_FILE = os.path.join(W, "leer.json")
PCD.AUS = os.path.join(W, "aus")
import fe.paths                                          # noqa: E402
fe.paths.GAMES_BASES = []
frei = [5 * 1024 ** 3]
PCZ.SPEICHER._statvfs = lambda _p: (32 * 1024 ** 3, frei[0])
PCDO.platz = lambda: (frei[0], 131072)
ausgaben = []
SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)}),
       ("Nintendo DS", "NDS", ("NDS",), "NDS", {".nds": (1, 2, 3)})]
v = VW.Verwaltung(VW.Bestand(
    SYS, lambda: [os.path.join(FAT, "games"), FAT],
    art_basen=(os.path.join(W, "art_hd"), os.path.join(W, "art"))), port=0,
    host="127.0.0.1", pin_fn=lambda: None, geaendert_fn=ausgaben.append)
v.start()
k = NETZ.Klient("127.0.0.1", v._httpd.server_address[1])

# ------------------------------------------------------- die Wege
st = k.docs_stand("SNES")
hat = {x[0]: x[2] for x in st["spiele"]}
erg["der MiSTer nennt, was er hat"] = hat["Mondfahrer (USA)"] == "c" \
    and hat["Kletterheld (Europe)"] == "" and st["an"] and st["gezeigt"] \
    and st["frei"] == frei[0] or st
erg["Arcade mit dem Namen des ROM-Satzes"] = k.docs_stand("ARCADE")[
    "spiele"] == [["Der grosse Knobo (Japan)"] * 2 + ["", "knoboj"]]
erg["was im Ordner liegt"] = k.docs_da("SNES", "cover", "SNES/Artwork") == [
    "Mondfahrer (USA).jpg"] and k.docs_da("SNES", "bild",
                                          "SNES/Screenshots") == []


def abgelehnt(*a, daten=ROT):
    try:
        k.docs_hoch(*a, daten)
    except NETZ.Fehler as e:
        return e.status == 400
    return False


def alles():
    return sorted((os.path.relpath(os.path.join(o, n), FAT), os.stat(
        os.path.join(o, n)).st_mtime_ns)
        for o, _u, d in os.walk(FAT) for n in d)


vorher = alles()
faelle = [("SNES", "cover", o, n) for o, n in (
    ("SNES/../..", "x.jpg"), ("../SNES", "x.jpg"), ("NES/Artwork", "x.jpg"),
    ("SNES/Titles", "x.jpg"), ("SNES", "x.jpg"), ("", "x.jpg"),
    ("SNES/Artwork/x", "x.jpg"), ("SNES/Artwork", "../x.jpg"),
    ("SNES/Artwork", "x.sh"), ("SNES/Artwork", ".jpg"),
    ("SNES/Artwork", ".x.jpg"), ("SNES/Artwork", "a\\b.jpg"),
    ("SNES/Artwork", "x" * 300 + ".jpg"), ("SNES/Artwork", "gameinfo.tsv"),
    ("SNES/Artwork", "x.pdf"), ("SNES/Artwork", "x.png"))] + [
    ("", "cover", "/Artwork", "x.jpg"), ("SNES", "quatsch", "SNES/Artwork",
                                         "x.jpg"),
    ("SNES", "anleitung", "SNES/Artwork", "x.pdf"),
    ("SNES", "anleitung", "NES/Manuals", "x.pdf"),
    ("SNES", "anleitung", "SNES/Manuals", "x.pdf")]
schlecht = [f for f in faelle if not abgelehnt(*f)]
erg["nur die Ordner und Arten, die Dragend dort sucht"] = not schlecht \
    or schlecht
erg["davon bleibt keine Spur"] = alles() == vorher
erg["Vorhandenes bleibt"] = k.docs_hoch(
    "SNES", "cover", "SNES/Artwork", "Mondfahrer (USA).jpg", BLAU) is False \
    and lies("SNES/Artwork/Mondfahrer (USA).jpg") == ALT
frei[0] = 1000
erg["ohne Platz nichts"] = abgelehnt("SNES", "cover", "SNES/Artwork",
                                     "a.jpg") and alles() == vorher
frei[0] = 5 * 1024 ** 3
open(PCD.AUS, "w").close()
erg["abschaltbar"] = abgelehnt("SNES", "cover", "SNES/Artwork", "a.jpg") \
    and k.docs_stand("SNES")["an"] is False
os.remove(PCD.AUS)

# ------------------------------------------------------- das Fenster
root, dnd = PC.fenster_bauen()
PC.NEU.fragen = lambda *_a: {"pc": "9.9", "build": 999}
app = PC.App(root, {"sprache": A["sprache"], "host": ""},
             os.path.join(W, "einst.json"), dnd)
app.still = True
T = app.t
app.klient, app.mister_build = k, 497
app.systeme = k.systeme()


def warten(fn, sek=8.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if fn():
            return True
        time.sleep(0.01)
    return False


def an(w):
    return str(w.cget("state")) == "normal"


def text(w):
    return w.cget("text")


def zeichen(name):
    d = app.ld
    i = [x[0] for x in d["gezeigt"]].index(name)
    return "".join(str(z) for z in d["baum"].item(str(i), "values")[1:])


def waehle(name):
    i = [x[0] for x in app.ld["gezeigt"]].index(name)
    app.ld["baum"].selection_set(str(i))
    root.update()


def fertig():
    return warten(lambda: app.ld["lauf"] is None and app.ld["plan"]
                  and app.ld["spiele"])


def art(a):
    app.ld["k_art"].set(T[L.ART_TEXT[a]])
    app._ld_art()
    root.update()


def bild(name):
    if not A.get("bilder"):
        return
    from PIL import ImageGrab
    w = app.ld["w"]
    w.lift()
    w.attributes("-topmost", True)
    warten(lambda: False, 1.0)
    x, y = w.winfo_rootx(), w.winfo_rooty()
    ImageGrab.grab((x, y, x + w.winfo_width(), y + w.winfo_height()),
                   all_screens=True).save(os.path.join(
                       A["bilder"], "%s_%s.png" % (name, A["sprache"])))


root.geometry("1180x760")
warten(lambda: False, 0.3)
app.ld_fenster()
erg["zu alter Build: sagt es"] = app.ld is None \
    and app.letzte_meldung == T["ld_build"]
app.mister_build = 498
app.zeige("rom")
app.rom_sys.set("Super Nintendo")
app.rom_system_neu()
warten(lambda: app.rom_gezeigt)
i = [x["name"] for x in app.rom_gezeigt].index("Kletterheld (Europe)")
app.rom_baum.selection_set(str(i))
app.ld_fenster(app.rom_sys, app._ld_von_liste(app.rom_baum))
erg["Liste da"] = fertig() and app.ld["sys"].get() == "Super Nintendo"
d = app.ld
erg["das markierte Spiel ist gleich gewaehlt"] = app._ld_spiel()[
    0] == "Kletterheld (Europe)"
erg["zeigt, was es gibt"] = zeichen("Kletterheld (Europe)") == "↓↓↓↓" \
    and zeichen("Hoshi no Pilot (Japan)") == "↓↓–↓"
erg["nur, wo es etwas zu holen gibt"] = "Eigenbau" not in [
    x[0] for x in d["gezeigt"]] and "Mondfahrer (USA)" not in [
        x[0] for x in d["gezeigt"]]
erg["Vorschau"] = warten(lambda: d["foto"].cget("size")[1] > 100)
erg["der Vorschlag steht da"] = text(d["info"]).startswith(
    "Kletterheld (USA)\n")
bild("laden")
erg["Umfang je Art"] = [len(d["plan"][a]) for a in L.ARTEN] == [
    4, 2, 1, 2] or [len(d["plan"][a]) for a in L.ARTEN]
erg["fremde Adressen stehen nicht in den Listen"] = {
    e.stamm for e in d["angebot"].listen["anleitung"]} == {
        "Kletterheld", "Sternenpilot"}
erg["zwei Fassungen, ein Bild"] = sorted(
    n for _e, n in d["plan"]["cover"]) == [
        "Blitzigel (USA).jpg", "Hoshi no Pilot (Japan).jpg",
        "Kaputt (USA).jpg", "Kletterheld (USA).jpg"] or [
            n for _e, n in d["plan"]["cover"]]
# nur dieses Spiel
vergessen, echt_v = [], app.me_vergessen
app.me_vergessen = lambda art=None, sk=None, k_=None, docs=True: (
    vergessen.append((art, sk)), echt_v(art, sk, k_, docs))
d["k_spiel"].invoke()
erg["waehrenddessen gesperrt"] = not an(d["k_start"]) and an(d["k_stopp"]) \
    and not an(d["sys"])
erg["alles fuer ein Spiel"] = fertig() and lies(
    "SNES/Artwork/Kletterheld (USA).jpg") == ROT and lies(
    "SNES/Screenshots/Kletterheld (USA).png") == SCHIRM and lies(
    "SNES/Titles/Kletterheld (USA).png") == TITEL and lies(
    "SNES/Manuals/Kletterheld.pdf") == PDF
erg["und sonst nichts"] = sum(len(f) for _o, _u, f in os.walk(
    DOCS)) == 5
erg["sagt, wie viel"] = text(d["text"]).startswith(
    T["ld_fertig"] % 4 + ". " + T["ld_mini"]) or text(d["text"])
erg["die gemerkten Listen werden neu gelesen"] = vergessen == [
    ("cover", "SNES"), ("lesen", "SNES")] or vergessen
erg["Dragend erfaehrt es einmal"] = ausgaben == ["cover"] or ausgaben
erg["und findet es sofort"] = {
    x[0]: x[2] for x in k.docs_stand("SNES")["spiele"]}[
        "Kletterheld (Europe)"] == "cbta"
d["nur"].deselect()
app.ld_zeigen()
erg["danach steht es als da"] = zeichen("Kletterheld (Europe)") == "✓✓✓✓"
waehle("Kletterheld (Europe)")
erg["kein zweites Mal"] = not an(d["k_eins"]) and not an(d["k_spiel"]) \
    and text(d["info"]) == T["ld_da"]
# selbst aussuchen
waehle("Eigenbau")
erg["nichts gefunden: sagt es"] = text(d["info"]) == T["ld_keins"] \
    and not an(d["k_eins"]) and not an(d["k_spiel"])
d["esuche"].insert(0, "anderes")
app._ld_eintraege()
d["ebaum"].selection_set("0")
root.update()
erg["selbst gewaehlt"] = text(d["info"]).startswith("Anderes Spiel (USA)") \
    and an(d["k_eins"])
d["k_eins"].invoke()
erg["heisst dann wie das Spiel"] = fertig() and lies(
    "SNES/Artwork/Eigenbau.jpg") == ROT
# der Rest des Systems, eine Datei stimmt nicht
waehle("Hoshi no Pilot (Japan)")
art("anleitung")
erg["Anleitung ohne Vorschaubild"] = text(d["bild"]) == "PDF"
for a in ("bild", "anleitung"):
    d["arten"][a].select()
app._ld_knoepfe()
erg["warnt bei Anleitungen"] = T["ld_langsam"] in text(d["summe"])
d["k_start"].invoke()
erg["alles Fehlende"] = fertig() and lies(
    "SNES/Artwork/Hoshi no Pilot (Japan).jpg") == GELB and lies(
    "SNES/Artwork/Blitzigel (USA).jpg") == BLAU and lies(
    "SNES/Manuals/Hoshi no Pilot (Japan).pdf") == PDF[:-5]
erg["eine falsche Datei kommt nicht an"] = not os.path.exists(os.path.join(
    DOCS, "SNES", "Artwork", "Kaputt (USA).jpg")) and (
        T["ld_schief"] % 1) in text(d["text"])
erg["auch die zweite Fassung hat es jetzt"] = zeichen(
    "Hoshi no Pilot (Japan) (Rev 1)") == "✓✓–✓"
# die ganze Sammlung
d["was"].set(T["ld_paket"])
app.ld_rechnen()
erg["ganze Sammlung"] = fertig() and sorted(
    n for _e, n in d["plan"]["cover"]) == [
        "Anderes Spiel (USA).jpg", "Kaputt (USA).jpg",
        "Sternenpilot (USA).jpg"] or [n for _e, n in d["plan"]["cover"]]
bild("sammlung")
d["stand"]["frei"] = L.RESERVE
app._ld_knoepfe()
erg["zu wenig Platz: gar nicht erst"] = not an(d["k_start"]) \
    and "MB" in text(d["summe"])
d["stand"]["frei"] = frei[0]
frei[0] = 1000
app._ld_knoepfe()
d["k_start"].invoke()
erg["voll mittendrin: sagt es"] = fertig() and T["ld_f_kein Platz"] in text(
    d["text"])
frei[0] = 5 * 1024 ** 3
erg["das Alte ist noch das Alte"] = lies(
    "SNES/Artwork/Mondfahrer (USA).jpg") == ALT
# Was das Fenster selbst nachgetragen hat, sieht auch der MiSTer so
erg["nachgetragen wie am MiSTer"] = {x[0]: set(x[2]) for x in d["spiele"]} \
    == {x[0]: set(x[2]) for x in k.docs_stand("SNES")["spiele"]}
# andere Systeme
d["was"].set(T["ld_meine"])
d["sys"].set("Arcade")
app.ld_laden()
d["arten"]["cover"].select()
erg["Arcade ueber den ROM-Satz"] = fertig() and [
    n for _e, n in d["plan"]["cover"]] == ["Der grosse Knobo (Japan).jpg"]
app._ld_los(d["plan"]["cover"])
fertig()
d["nur"].deselect()
app.ld_zeigen()
erg["und Dragend findet es"] = zeichen("Der grosse Knobo (Japan)")[0] == "✓"
d["sys"].set("Nintendo DS")
app.ld_laden()
erg["nichts im Angebot: sagt es"] = fertig() and T["ld_nichts"] in text(
    d["text"]) and not an(d["k_start"])
# Netz weg
url = [u for u in NETZ_DA if u.endswith("snes_snap.json.zip")][0]
weg = NETZ_DA.pop(url)
app.ld_angebote.clear()
d["sys"].set("Super Nintendo")
app.ld_laden()
erg["eine Liste fehlt: der Rest geht"] = fertig() and "HTTP 404" in text(
    d["text"]) and len(d["angebot"].listen["cover"]) == 6
# anhalten und Fenster zu
langsam = L.urllib.request.urlopen


def warte_kurz(req, timeout=0):
    time.sleep(0.3)
    return langsam(req, timeout)


d["was"].set(T["ld_paket"])
app.ld_rechnen()
fertig()
L.urllib.request.urlopen = warte_kurz
d["bytes"].clear()
app._ld_los(d["plan"]["cover"])
d["k_stopp"].invoke()
erg["anhalten"] = fertig() and text(d["text"]).startswith(
    T["ld_stopp"] % 0) or text(d["text"])
app._ld_los(d["plan"]["cover"])
lauf = d["lauf"]
d["w"].destroy()
erg["Fenster zu haelt an"] = warten(lambda: not lauf.laeuft()) \
    and lauf.stand()["phase"] == "angehalten"
erg["nie eine Zwischendatei uebrig"] = not [
    n for _o, _u, f in os.walk(FAT) for n in f
    if n.endswith((".dragend_neu", ".tmp"))]
erg["nur bekannte Adressen gefragt"] = all(u.startswith(L.ERLAUBT)
                                           for u in GEFRAGT)

# ------------------------------------------- 2.8: alle Systeme auf einmal
L.urllib.request.urlopen = urlopen
NETZ_DA[url] = weg
app.ld_angebote.clear()
MINI = []


class MiniNeu(object):
    """Steht fuer fe/mini_neu.py, das hat seinen eigenen Test."""
    def wuenschen(self, sk, namen):
        MINI.append((sk, sorted(namen)))
        return len(MINI)

    def stand(self):
        return {"da": True, "cover": 0, "nr": len(MINI),
                "angefordert": False}


v.mini_neu = MiniNeu()
app.mister_build = 499
for n in ("SNES/Artwork/Blitzigel (USA).jpg",
          "SNES/Artwork/Hoshi no Pilot (Japan).jpg",
          "SNES/Screenshots/Kletterheld (USA).png"):
    os.remove(os.path.join(DOCS, *n.split("/")))
GELESEN, echt_stand = [], k.docs_stand
k.docs_stand = lambda sk: (GELESEN.append(sk), echt_stand(sk))[1]
app.merker.vergessen()
app.ld_fenster(app.rom_sys)
d = app.ld
u = d["ue"]
erg["ohne Spiel kommt die Uebersicht"] = d["ansicht"] == "alle"


def werte(sk):
    return [str(x) for x in u["baum"].item(sk, "values")]


def geprueft():
    a = app._ue_art()
    return warten(lambda: app.ld["lauf"] is None and not u["liest"] and all(
        a in z["erg"] or z["fehler"] for z in u["zeilen"]))


erg["geprueft, was eine Sammlung hat"] = geprueft() and sorted(
    z["sk"] for z in u["zeilen"]) == ["ARCADE", "SNES"]
erg["Zeile: was da ist und was dazukommt"] = werte("SNES") == [
    "Super Nintendo", "7", "☐ 3 (+4)", "☐ 2 (+1)", "✓ 1", "✓ 3", ""] \
    or werte("SNES")
erg["eine Liste kam nicht: kein falscher Strich"] = werte("ARCADE")[
    3:6] == ["?", "?", "–"] or werte("ARCADE")
erg["nichts vorausgewaehlt"] = not u["kreuz"] and not an(u["k_start"]) \
    and text(u["summe"]) == T["ue_leer"]
bild("uebersicht_leer")


class Klick(object):
    """Ein Mausklick in die Mitte eines Felds."""
    def __init__(self, sk, spalte):
        u["baum"].see(sk)
        root.update()
        x, y, b, h = u["baum"].bbox(sk, spalte)
        self.x, self.y = x + b // 2, y + h // 2


app._ue_klick(Klick("SNES", "cover"))
erg["ein Feld ankreuzen"] = u["kreuz"] == {("SNES", "cover")} \
    and werte("SNES")[2] == "☑ 3 → 7" and an(u["k_start"]) or werte("SNES")
vor, nach = [int(text(u["felder"]["cover", w])) for w in ("vor", "nach")]
erg["unten vorher und nachher"] = (vor, nach) == (3 + 1, 7 + 1) or (vor, nach)
erg["und der Platz"] = text(u["felder"]["frei", "vor"]) == PC.groesse(
    frei[0]) and text(u["felder"]["frei", "nach"]) == PC.groesse(
        frei[0] - 3 * 131072)
app._ue_klick(Klick("SNES", "cover"))
erg["noch ein Klick nimmt es weg"] = not u["kreuz"]
app._ue_klick(Klick("SNES", "sys"))
erg["Klick auf den Namen: die Zeile"] = u["kreuz"] == {
    ("SNES", "cover"), ("SNES", "bild")} or u["kreuz"]
app._ue_keins()
app._ue_spalte("bild")
erg["Ueberschrift: diese Art ueberall"] = u["kreuz"] == {("SNES", "bild")}
app._ue_klick(Klick("SNES", "sys"))
bild("uebersicht")
d["bytes"].clear()
gelesen = len(GELESEN)
u["k_start"].invoke()
erg["beim Laden gesperrt"] = not an(u["k_start"]) and an(u["k_stopp"]) \
    and not an(u["k_neu"])
erg["alles geladen"] = geprueft() and lies(
    "SNES/Artwork/Blitzigel (USA).jpg") == BLAU and lies(
    "SNES/Screenshots/Kletterheld (USA).png") == SCHIRM and lies(
    "SNES/Artwork/Hoshi no Pilot (Japan).jpg") == GELB
erg["nur die neuen Cover bekommen Miniaturen"] = MINI == [
    ("SNES", ["Blitzigel (USA)", "Hoshi no Pilot (Japan)",
              "Hoshi no Pilot (Japan) (Rev 1)"])] or MINI
erg["danach stimmen die Zahlen"] = werte("SNES")[2:4] == [
    "☑ 6 → 7", "✓ 3"] or werte("SNES")
erg["wie am MiSTer"] = {x[0]: set(x[2]) for z in u["zeilen"]
                        if z["sk"] == "SNES" for x in z["spiele"]} == {
    x[0]: set(x[2]) for x in echt_stand("SNES")["spiele"]}
weniger = frei[0] - u["frei"]
erg["der Platz auf der Karte ist mitgerechnet"] = weniger == 3 * 131072 \
    or weniger / 131072
erg["dafuer liest er nicht neu"] = len(GELESEN) == gelesen or GELESEN
app._ue_ansehen()
erg["die Zeile einzeln ansehen"] = fertig() and d["ansicht"] == "ein" \
    and d["sys"].get() == "Super Nintendo" and zeichen(
        "Kaputt (USA)")[0] == "↓" and len(GELESEN) == gelesen
# die ganze Sammlung
app.ld_ansicht(T["ue_alle"])
u["was"].set(T["ld_paket"])
app._ue_umfang()
erg["die ganze Sammlung"] = geprueft() and werte("ARCADE")[2].startswith(
    "☐ 1 (+") and "→" in werte("SNES")[2] or (werte("ARCADE"), werte("SNES"))
u["frei"] = L.RESERVE
app._ue_knoepfe()
erg["zu wenig Platz: gesperrt"] = not an(u["k_start"]) and "MB" in text(
    u["summe"])
# ein System geht schief, der Rest kommt trotzdem
k.docs_stand = lambda sk: (_ for _ in ()).throw(NETZ.Fehler("kaputt", 500)) \
    if sk == "SNES" else echt_stand(sk)
u["was"].set(T["ld_meine"])
app._ue_neu()
erg["neu pruefen, eines geht schief"] = geprueft() and werte("SNES")[2] == T[
    "ue_schief"] and werte("ARCADE")[2] != "" or (werte("SNES"),
                                                  werte("ARCADE"))
k.docs_stand = echt_stand
d["w"].destroy()
warten(lambda: False, 0.2)

# ------------------------------------------- 2.8: das Menue mit Mausrad
app.zeige("rom")
m = app.rom_sys
NAMEN = ["System %02d" % i for i in range(60)]
GEWAEHLT = []
m.configure(values=NAMEN, command=GEWAEHLT.append)
m.set("System 30")
root.update()


class Rad(object):
    y, char = 5, ""

    def __init__(self, delta=0, char=""):
        self.delta, self.char = delta, char


m._open_dropdown_menu()
root.update()
b = m._liste
erg["Menue: offen, Gewaehltes zu sehen"] = b.winfo_ismapped() == 1 \
    and b.yview()[0] < 30.5 / 60 < b.yview()[1] and b.curselection() == (30,)
erg["Menue: bleibt im Fenster"] = m._kasten.winfo_rooty() + m._kasten.\
    winfo_height() <= root.winfo_rooty() + root.winfo_height() \
    and m._kasten.winfo_rooty() >= root.winfo_rooty()
if A.get("bilder"):
    from PIL import ImageGrab
    root.lift()
    warten(lambda: False, 0.5)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    ImageGrab.grab((x, y, x + root.winfo_width(), y + root.winfo_height()),
                   all_screens=True).save(os.path.join(
                       A["bilder"], "menue_%s.png" % A["sprache"]))
vorher = b.yview()[0]
m._rad(Rad(-120))
root.update()
runter = b.yview()[0]
erg["Menue: nach dem Rad ist gewaehlt, was unter der Maus steht"] = \
    b.curselection() == (b.nearest(5),) != (30,) or b.curselection()
m._rad(Rad(120))
root.update()
erg["Menue: Mausrad"] = runter > vorher and abs(
    b.yview()[0] - vorher) < 0.001
m._weiter(1)
for z in "system 5":
    m._tippen(Rad(char=z))
erg["Menue: tippen springt hin"] = b.curselection() == (50,)
m._nimm()
root.update()
erg["Menue: gewaehlt und zu"] = GEWAEHLT == ["System 50"] \
    and m.get() == "System 50" and m._kasten is None \
    and not b.winfo_exists()
m._open_dropdown_menu()
app.cv_sys._open_dropdown_menu()
erg["Menue: nur eines offen"] = m._kasten is None \
    and app.cv_sys._kasten is not None
app.cv_sys._open_dropdown_menu()
m._open_dropdown_menu()
m.configure(state="disabled")
erg["Menue: gesperrt geht zu"] = m._kasten is None
m.configure(state="normal")
m._open_dropdown_menu()
root.update()
root.event_generate("<Button-1>", x=3, y=3)
root.update()
erg["Menue: Klick daneben"] = m._kasten is None and len(GEWAEHLT) == 1
m.configure(values=["eins"])
m._open_dropdown_menu()
root.update()
erg["Menue: ein einziger Eintrag"] = m._liste.size() == 1
m.zu()
m.configure(command=lambda _w: app.rom_system_neu())
warten(lambda: False, 0.4)
for s in ("cover", "lesen", "rom"):
    app.zeige(s)
    bild_s = A.get("bilder")
    if bild_s:
        from PIL import ImageGrab
        root.geometry("960x680")
        root.lift()
        warten(lambda: False, 1.0)
        x, y = root.winfo_rootx(), root.winfo_rooty()
        ImageGrab.grab((x, y, x + root.winfo_width(),
                        y + root.winfo_height()), all_screens=True).save(
            os.path.join(bild_s, "seite_%s_%s.png" % (s, A["sprache"])))
root.destroy()
v.stop()
print(json.dumps(erg, ensure_ascii=True))
sys.stdout.flush()
os._exit(0)
