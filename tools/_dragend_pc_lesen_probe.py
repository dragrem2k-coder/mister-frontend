#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_lesen.py: die Seite "Anleitungen &
Tests" bedienen, gegen Dragends echte Verwaltung mit einem Wegwerf-Ordner.
Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
sys.path.insert(1, os.path.join(os.path.dirname(_HIER), "frontend"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_lesen as LE                            # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import fe.anleitung as ANL                               # noqa: E402
import fe.kultboy as KB                                  # noqa: E402
import fe.pc_lesen as PCL                                # noqa: E402
import fe.verwaltung as VW                               # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
W, erg = A["ordner"], {}
FAT = os.path.join(W, "fat")
EINST = os.path.join(W, "einst.json")


def lege(name, inhalt=b"x"):
    p = os.path.join(FAT, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


GROSS = os.urandom(PCL.TEIL_MAX * 2 + 12345)
for n in ("Kletterheld (Europe)", "Blitzigel (USA)", "Müll & Co #1 (Japan)",
          "Ohne alles", "Notiz"):
    lege("games/SNES/%s.sfc" % n)
lege("games/SNES/hack/Ohne alles.sfc")
lege("games/NES/Einsam.nes")
lege("docs/SNES/SNES Manuals/Kletterheld.pdf", GROSS)
lege("docs/SNES/Müll & Co #1.pdf", b"%PDF klein")
lege("docs/SNES/Notiz.md", b"# Notiz")
lege("docs/SNES/Artwork/Ohne alles.pdf", b"kein Handbuch")
geheim = lege("retroachievements.cfg", b"password=geheim")
ANL.DOCS_BASE = os.path.join(FAT, "docs")
KB.ZUORDNUNG_FILE = os.path.join(W, "kb.json")
with open(KB.ZUORDNUNG_FILE, "w") as f:
    json.dump({"SNES|Blitzigel (USA)": 338}, f)
KB.holen = lambda *a, **k: 1 / 0     # der MiSTer fragt Kultboy hier nie

SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)}),
       ("Nintendo", "NES", ("NES",), "NES", {".nes": (1, 2, 3)})]
v = VW.Verwaltung(VW.Bestand(SYS, lambda: [os.path.join(FAT, "games")]),
                  port=0, host="127.0.0.1", pin_fn=lambda: None)
v.start()
PORT = v._httpd.server_address[1]
k = NETZ.Klient("127.0.0.1", PORT)

# ------------------------------------------------------- die Wege
liste = k.lesen("SNES")
art = {x[0]: x[2] for x in liste}
erg["jedes Spiel einmal, mit seiner Anleitung"] = len(liste) == 5 \
    and art == {"Kletterheld (Europe)": "pdf", "Blitzigel (USA)": "",
                "Müll & Co #1 (Japan)": "pdf", "Ohne alles": "",
                "Notiz": "md"} or art
erg["ein System ohne Anleitungen"] = k.lesen("NES") == [
    ["Einsam", "Einsam", ""]]
d = k.spiel_lesen("SNES", "Kletterheld (Europe)")
erg["Groesse und Suche im passenden System"] = d["anleitung"] == {
    "groesse": len(GROSS), "art": "pdf"} and "q=Kletterheld&" in d[
        "kultboy"] and "system=18&" in d["kultboy"] or d
erg["bekannte Seite direkt"] = k.spiel_lesen("SNES", "Blitzigel (USA)") == {
    "anleitung": None,
    "kultboy": "https://www.kultboy.com/testbericht-uebersicht/338/"}


def abgelehnt(fn):
    try:
        fn()
    except NETZ.Fehler as e:
        return e.status == 400
    return False


erg["nur Anleitungen, kein Weg hinaus"] = all(abgelehnt(
    lambda a=a: k.anleitung_teil(*a)) for a in (
        ("SNES", "../../retroachievements", 0), ("SNES", geheim, 0),
        ("..", "retroachievements.cfg", 0), ("SNES", "Ohne alles", 0),
        ("", "", 0), ("SNES", "Kletterheld (Europe)", -1)))
erg["zu Ende: leer"] = k.anleitung_teil("SNES", "Kletterheld (Europe)",
                                        len(GROSS)) == b""
lege("docs/SNES/Ohne alles.txt", b"doch")
erg["neu dazugelegte Anleitung wird gefunden"] = {
    x[0]: x[2] for x in k.lesen("SNES")}["Ohne alles"] == "txt"
os.remove(os.path.join(FAT, "docs", "SNES", "Ohne alles.txt"))

# ------------------------------------------------------- die Seite
root, dnd = PC.fenster_bauen()
PC.NEU.fragen = lambda *_a: {"pc": "9.9", "build": 999}
app = PC.App(root, {"sprache": A["sprache"], "host": ""}, EINST, dnd)
app.still = True
T = app.t
offen, web = [], []
LE.oeffnen = offen.append
LE.webbrowser.open = web.append
app.le_ordner = os.path.join(W, "anleitungen")


def warten(fn, sek=8.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if fn():
            return True
        time.sleep(0.01)
    return False


def text(w):
    return w.cget("text")


def an(w):
    return str(w.cget("state")) == "normal"


def waehle(name):
    i = [x[0] for x in app.le_gezeigt].index(name)
    app.le_baum.selection_set(str(i))
    root.update()


def bild(name):
    if not A.get("bilder"):
        return
    from PIL import ImageGrab
    root.lift()
    root.attributes("-topmost", True)
    warten(lambda: False, 0.7)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    ImageGrab.grab((x, y, x + root.winfo_width(), y + root.winfo_height()),
                   all_screens=True).save(os.path.join(
                       A["bilder"], "%s_%s.png" % (name, A["sprache"])))


root.geometry("1180x760")
warten(lambda: False, 0.3)
app.zeige("lesen")
erg["ohne MiSTer: sagt es"] = text(app.le_info) == T["le_erst"] \
    and not an(app.le_k_auf) and not an(app.le_k_kb)
app.klient, app.mister_build = k, 479
app.systeme = k.systeme()
app.le_laden()
erg["zu alter Build: sagt es"] = text(app.le_info) == T["le_build"]
app.mister_build = 480
app.le_laden()
app.le_sys.set("Super Nintendo")
app._le_system_neu()
erg["Liste da"] = warten(lambda: len(app.le_baum.get_children()) == 5) \
    and text(app.le_info) == T["le_zahl"] % (5, 3)
waehle("Ohne alles")
erg["ohne Anleitung nur Kultboy"] = not an(app.le_k_auf) \
    and an(app.le_k_kb)
app.le_nur.set(True)
app._le_nur_neu()
erg["nur mit Anleitung"] = len(app.le_gezeigt) == 3
app.le_suche.insert(0, "klet")
app.le_zeigen()
erg["Suche"] = [x[0] for x in app.le_gezeigt] == ["Kletterheld (Europe)"]
waehle("Kletterheld (Europe)")
bild("lesen")
staende = []
echt = app.le_info.configure


def mit(**kw):
    staende.append(kw.get("text"))
    echt(**kw)


app.le_info.configure = mit
app.le_k_auf.invoke()
erg["waehrenddessen gesperrt"] = not an(app.le_k_auf)
erg["Anleitung geoeffnet"] = warten(lambda: offen) and text(
    app.le_info) == T["le_offen"] % app.le_gezeigt[0][1]
del app.le_info.configure
with open(offen[0], "rb") as f:
    erg["Byte fuer Byte, als PDF"] = f.read() == GROSS and offen[
        0].endswith("Dragend Kletterheld (Europe) (SNES).pdf")
erg["mit Fortschritt"] = T["le_holt"] % 100 in staende \
    and T["le_holt"] % 49 in staende or staende
anfragen = []
teil = k.anleitung_teil
k.anleitung_teil = lambda *a: (anfragen.append(a), teil(*a))[1]
app._le_doppelt()
erg["beim zweiten Mal ohne Herunterladen"] = warten(
    lambda: len(offen) == 2) and not anfragen
app.le_suche.delete(0, "end")
app.le_zeigen()
waehle("Notiz")
app.le_k_auf.invoke()
erg["Notizen als Textdatei"] = warten(lambda: len(offen) == 3) \
    and offen[2].endswith(".txt")
k.anleitung_teil = lambda *a: b""
waehle("Müll & Co #1 (Japan)")
app.le_k_auf.invoke()
erg["abgerissen: gesagt, nichts Halbes bleibt"] = warten(
    lambda: not app.le_holt) and len(offen) == 3 and text(
        app.le_info).startswith(T["le_ging_nicht"] % "0") \
    and not [x for x in os.listdir(app.le_ordner) if "ll & Co" in x]
k.anleitung_teil = teil


def keins(_p):
    raise OSError("kein Programm")


LE.oeffnen = keins
app.le_k_auf.invoke()
erg["kein PDF-Programm: sagt, wo die Datei liegt"] = warten(
    lambda: not app.le_holt) and "Dragend M" in text(app.le_info) \
    and os.path.exists(os.path.join(app.le_ordner,
                                    "Dragend Müll & Co #1 (Japan) (SNES)"
                                    ".pdf"))
app.le_k_kb.invoke()
erg["Kultboy im Browser"] = warten(lambda: web) and web[0].startswith(
    "https://www.kultboy.com/index.php?site=testb") and text(
        app.le_info).startswith(T["le_kb"][:10])
k.spiel_lesen = lambda *a: {"kultboy": "file:///c:/boese.exe"}
app.le_k_kb.invoke()
warten(lambda: False, 0.4)
erg["nur Adressen von Kultboy"] = len(web) == 1
del k.spiel_lesen
app.le_sys.set("Nintendo")
app._le_system_neu()
erg["System ohne Anleitungen: sagt, wohin sie gehoeren"] = warten(
    lambda: text(app.le_info) == T["le_keine_docs"])
with open(EINST, encoding="utf-8") as f:
    d = json.load(f)
erg["Auswahl gemerkt"] = (d["le_nur"], d["le_sys"]) == (True, "Nintendo")

alt = os.path.join(app.le_ordner, "Dragend alt.pdf")
fremd = os.path.join(app.le_ordner, "meins.pdf")
for p in (alt, fremd):
    with open(p, "w"):
        pass
    os.utime(p, (1, 1))
LE.aufraeumen(app.le_ordner)
erg["alte Anleitungen weg, Fremdes und Neues bleibt"] = not os.path.exists(
    alt) and os.path.exists(fremd) and os.path.exists(offen[0])

root.geometry("960x680")
app.neues_zeigen()
warten(lambda: False, 0.6)
eng = [n for n, w in (
    ("neu", app.k_neu), ("hinweis", app.alt_hinweis),
    ("town", app.nav["town"]), ("seite", app.nav["lesen"]),
    ("auf", app.le_k_auf), ("kultboy", app.le_k_kb), ("sys", app.le_sys))
    if not w.winfo_ismapped() or w.winfo_height() < w.winfo_reqheight()
    or w.winfo_width() < w.winfo_reqwidth()
    or w.winfo_rooty() + w.winfo_height()
    > root.winfo_rooty() + root.winfo_height()]
erg["kleinstes Fenster: alles passt %s" % (eng or "")] = not eng
bild("lesen_klein")
app.klient = None
app.le_laden()
erg["getrennt: leer"] = not app.le_baum.get_children() \
    and text(app.le_info) == T["le_erst"]
v.pin_fn = lambda: "1234"
try:
    k.lesen("SNES")
    erg["mit PIN: ohne sie nichts"] = False
except NETZ.PinNoetig:
    erg["mit PIN: ohne sie nichts"] = True
v.stop()
root.destroy()
print(json.dumps(erg))
