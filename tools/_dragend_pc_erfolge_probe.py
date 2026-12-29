#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_erfolge.py: die Seite "Erfolge"
bedienen, gegen Dragends echte Verwaltung mit einem nachgebauten
RetroAchievements. Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import sys
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
sys.path.insert(2, os.path.join(os.path.dirname(_HIER), "frontend"))
import _ra_nachbau as NB                                 # noqa: E402
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_erfolge as ER                          # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import fe.pc_erfolge as PCE                              # noqa: E402
import fe.retroachievements as RA                        # noqa: E402
import fe.verwaltung as VW                               # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
W, erg = A["ordner"], {}
EINST = os.path.join(W, "einst.json")
ra = NB.einrichten(RA, PCE, W)
FARBEN = {"101": (90, 170, 90), "102": (200, 120, 60), "103": (220, 190, 60),
          "104": (90, 110, 210), "105": (200, 70, 90), "106": (150, 90, 200)}
for n in ("101", "102"):             # zwei hat der MiSTer schon
    with open(os.path.join(PCE.BADGE_DIR, n + ".png"), "wb") as f:
        f.write(NB.png(FARBEN[n]))
von_ra = []


def netz(self, name):                # der Rest kommt von RA
    von_ra.append(name)
    if name == "x106":
        return b"<html>kaputt"
    return NB.png(FARBEN.get(name[1:], (120, 120, 200)))


ER.Icons._von_ra = netz
v = VW.Verwaltung(VW.Bestand([], lambda: []), port=0, host="127.0.0.1",
                  pin_fn=lambda: None)
v.start()
PORT = v._httpd.server_address[1]

root, dnd = PC.fenster_bauen()
PC.NEU.fragen = lambda *_a: {"pc": "9.9", "build": 999}
app = PC.App(root, {"sprache": A["sprache"], "host": ""}, EINST, dnd)
app.still = True
T = app.t
geoeffnet = []
ER.webbrowser.open = geoeffnet.append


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


def texte(liste):
    c = liste.c
    return [c.itemcget(i, "text") for i in c.find_all()
            if c.type(i) == "text"]


def farben(liste, art="rectangle"):
    c = liste.c
    return [c.itemcget(i, "fill") for i in c.find_all() if c.type(i) == art]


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


def titel():
    alle = {z[0] for z in NB.ERFOLGE}
    return [x for x in texte(app.er_rechts) if x in alle]


root.geometry("1180x760")
warten(lambda: False, 0.3)
app.zeige("erfolge")
erg["ohne MiSTer: sagt es"] = text(app.er_info) == T["er_erst"] \
    and str(app.er_k_neu.cget("state")) == "disabled"
app.klient, app.mister_build = NETZ.Klient("127.0.0.1", PORT), 479
app.er_laden()
erg["zu alter Build: sagt es, fragt nichts"] = text(app.er_info) \
    == T["er_build"] and not ra.fragen
app.mister_build = 480
os.rename(RA.RA_CONFIG_FILE, RA.RA_CONFIG_FILE + "x")
app.er_laden()
erg["kein RA-Zugang"] = warten(lambda: text(app.er_info) == T["er_zugang"])
os.rename(RA.RA_CONFIG_FILE + "x", RA.RA_CONFIG_FILE)
open(RA.RA_DISABLED_FLAG, "w").close()
app.er_laden(True)
erg["RA ausgeschaltet"] = warten(lambda: text(app.er_info) == T["er_aus"])
os.remove(RA.RA_DISABLED_FLAG)
ra.weg = True
app.er_laden(True)
erg["RA antwortet nicht"] = warten(lambda: text(app.er_info)
                                   == T["er_nichts"])
ra.weg = False
app.er_laden(True)
erg["Profil"] = warten(lambda: text(app.er_info) == T["er_profil"] % (
    ER.zahl(2717, A["sprache"]), ER.zahl(3941, A["sprache"]),
    ER.zahl(48937, A["sprache"]), 5))
erg["das zuletzt gespielte ist gewaehlt"] = app.er_nr == 724 \
    and text(app.er_titel) == "Steinregen"
app.er_waehlen(228)
erg["Erfolge da"] = warten(lambda: len(titel()) == 6)
kopf = T["er_kopf"] % ("SNES", 4, 6, 45, 95)
erg["Softcore: vier von sechs, mit Punkten"] = text(app.er_unter) == kopf \
    and app.er_filter.cget("values") == [T["er_z_alle"] % 6, T["er_z_da"] % 4,
                                         T["er_z_offen"] % 2]
erg["Icons: erst vom MiSTer, der Rest von RA"] = warten(
    lambda: app.er_bild.get("x105") and app.er_auftraege.empty()) \
    and "x101" not in von_ra and "x102" not in von_ra \
    and {"x103", "x104", "x105"} <= set(von_ra)
warten(lambda: False, 0.4)
erg["ein kaputtes Icon laesst nur seinen Platz leer"] = app.er_bild[
    "x106"] is None and len([i for i in app.er_rechts.c.find_all()
                             if app.er_rechts.c.type(i) == "image"]) == 5
o = os.path.join(W, "ra_icons")
erg["Icons am PC gemerkt, das kaputte nicht"] = {
    "x101.png", "x105.png"} <= set(os.listdir(o)) \
    and "x106.png" not in os.listdir(o)
c = app.er_rechts.c
bilder = [c.itemcget(i, "image") for i in sorted(
    c.find_all(), key=lambda i: c.coords(i)[1]) if c.type(i) == "image"]
erg["geschafft farbig, offen grau"] = bilder == [str(app.er_bild[
    "x%d" % n][0 if n < 105 else 1]) for n in range(101, 106)]
erg["Hardcore mit goldenem Rahmen"] = farben(app.er_rechts).count(
    ER.GOLD) == 2
bild("erfolge")

app.er_filter._command(T["er_z_offen"] % 2)
app.er_filter.set(T["er_z_offen"] % 2)
c = app.er_rechts.c
erg["neu gezeichnet sind offene auch grau"] = [c.itemcget(i, "image")
    for i in c.find_all() if c.type(i) == "image"] == [str(
        app.er_bild["x105"][1])]
erg["nur offene"] = titel() == ["Ohne Kratzer", "Alles gesehen"]
app.er_modus.set(T["er_hc"])
app.er_modus._command(T["er_hc"])
erg["Hardcore: in Softcore geschaffte gelten als offen"] = titel() == [
    "Höhenflug", "Münzsammler", "Ohne Kratzer", "Alles gesehen"] \
    and texte(app.er_rechts).count(T["er_nur_sc"]) == 2 \
    and text(app.er_unter) == T["er_kopf"] % ("SNES", 2, 6, 25, 95)
erg["Balken in Hardcore golden"] = ER.GOLD in farben(app.er_links) \
    and app.F["tuerkis"] not in farben(app.er_links)
bild("erfolge_hc")
app.er_filter._command(T["er_z_da"] % 2)
erg["nur geschaffte"] = titel() == ["Erster Schritt", "Geheimgang"]
with open(EINST, encoding="utf-8") as f:
    d = json.load(f)
erg["die Auswahl ist gemerkt"] = (d["er_modus"], d["er_zeigen"]) \
    == ("hc", "da")
app.erfolge_anfang()
erg["und gilt beim naechsten Start"] = app.er_hc and app.er_zeigen == "da"
app.er_laden()
warten(lambda: app.er_nr and app.er_spiele.get(app.er_nr))
app.er_waehlen(10)
warten(lambda: len(titel()) == 18)
app.er_filter._command(T["er_z_offen"] % 0)
erg["nichts offen: gesagt"] = texte(app.er_rechts) == [T["er_nix_offen"]]
app.er_waehlen(900)
warten(lambda: 900 in app.er_spiele)
app.er_filter._command(T["er_z_da"] % 0)
erg["nichts geschafft: gesagt"] = texte(app.er_rechts) == [T["er_nix_da"]]
app.er_filter._command(T["er_z_alle"] % 12)
app.er_modus._command(T["er_sc"])
app.er_modus.set(T["er_sc"])


def namen():
    return [s["nr"] for s in app.er_sichtbar()]


for s, soll in (("titel", [10, 228, 900, 33, 724]),
                ("prozent", [10, 724, 228, 33, 900]),
                ("system", [724, 10, 900, 33, 228]),
                ("zeit", [724, 900, 228, 33, 10])):
    app.er_sortung.set(T["er_s_" + s])
    app._er_sorte_neu()
    erg["Reihenfolge: " + s] = namen() == soll or namen()
app.er_suche.insert(0, "nes robo")
app.er_links.neu(oben=True)
erg["Suche in Name und System"] = namen() == [33] and any(
    x.endswith("…") for x in texte(app.er_links))
app.er_suche.delete(0, "end")
app.er_links.neu()
app.er_waehlen(724)
app.er_links.c.focus_force()
app._er_schritt(1)
erg["Pfeiltaste: das naechste Spiel"] = app.er_nr == 900
app._er_schritt(99)
erg["am Ende ist Schluss"] = app.er_nr == 10
i = app.er_links.c.find_withtag("s33")[0]
x1, y1, _x, _y = app.er_links.c.coords(i)
app.er_links.c.event_generate("<Motion>", x=int(x1) + 20, y=int(y1) + 10)
app.er_links.c.event_generate("<Button-1>", x=int(x1) + 20, y=int(y1) + 10)
erg["ein Klick waehlt"] = warten(lambda: app.er_nr == 33, 2)
app.er_browser()
erg["Seite im Browser"] = geoeffnet == [
    "https://retroachievements.org/game/33"]

warten(lambda: app.er_spiele.get(33))
app.er_waehlen(228)
ra.ganz_neu = True
app.er_laden(True)
erg["Neu laden holt neue Erfolge"] = warten(lambda: text(app.er_unter)
                                            == T["er_kopf"] % (
                                                "SNES", 6, 6, 95, 95))
erg["und links steht dasselbe"] = app._er_spiel()["sc"] == 6 \
    and T["er_von"] % (6, 6) in " ".join(texte(app.er_links))
ra.weg = True
app.er_laden(True)
erg["RA weg: der letzte Stand bleibt und wird so genannt"] = warten(
    lambda: text(app.er_info) == T["er_alt"]) and len(titel()) == 6
ra.weg = False
app.er_laden(True)
warten(lambda: text(app.er_info) != T["er_alt"] and not app.er_laedt)

# der MiSTer kennt ein Spiel schon: erst der alte Stand, dann frisch
app.er_spiele.pop(228), PCE._spiele.clear()
with open(RA.RA_ACHIEVEMENTS_CACHE_FILE, "w") as f:
    json.dump({"228": {"ts": 1, "data": [
        ["Erster Schritt", "", 5, "101", False, None, False]]}}, f)
app.er_nr = 724
gesehen = []
echt = app.er_malen


def spion(links=True):
    echt(links)
    gesehen.append(len(titel()))


app.er_malen = spion
app.er_waehlen(228)
erg["erst der bekannte Stand, dann der frische"] = warten(
    lambda: len(titel()) == 6) and 1 in gesehen
app.er_malen = echt

root.geometry("960x680")
app.neues_zeigen()
warten(lambda: False, 0.6)
eng = [n for n, w in (
    ("neu", app.k_neu), ("hinweis", app.alt_hinweis),
    ("town", app.nav["town"]), ("filter", app.er_filter),
    ("modus", app.er_modus), ("laden", app.er_k_neu),
    ("seite", app.er_k_seite), ("sorte", app.er_sortung))
    if not w.winfo_ismapped() or w.winfo_height() < w.winfo_reqheight()
    or w.winfo_width() < w.winfo_reqwidth()
    or w.winfo_rooty() + w.winfo_height()
    > root.winfo_rooty() + root.winfo_height()]
erg["kleinstes Fenster: alles passt %s" % (eng or "")] = not eng
for l in (app.er_links, app.er_rechts):
    b = l.c.bbox("all")
    erg["nichts laeuft rechts hinaus"] = erg.get(
        "nichts laeuft rechts hinaus", True) and b[2] <= l.breite + 1
bild("erfolge_klein")

NB.ERFOLGE = NB.ERFOLGE * 6          # 144 Zeilen
app._er_holen(33, True)
warten(lambda: len(app.er_spiele[33]["erfolge"]) == 144)
app.er_nr = 33
zeiten = []
for fn in (app.er_malen, app.er_rechts.neu, app.er_malen, app.er_rechts.neu):
    t0 = time.time()
    fn()
    root.update()
    zeiten.append(time.time() - t0)
erg["144 Erfolge zeichnen: %s ms" % " ".join(
    "%d" % (x * 1000) for x in zeiten)] = min(zeiten[::2]) < 0.6

fragen = len(ra.fragen)
app.klient = None
app.er_laden()
erg["getrennt: leer"] = text(app.er_info) == T["er_erst"] \
    and not texte(app.er_links) and text(app.er_titel) == ""
erg["ein Faden fuer die Icons"] = len([x for x in threading.enumerate()
                                       if x is app.er_faden]) <= 1
v.stop()
root.destroy()
print(json.dumps(erg))
