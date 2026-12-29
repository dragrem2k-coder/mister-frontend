#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_dateien.py: die Fenster "Dateien
auf dem MiSTer" und "update_all" bedienen, gegen einen nachgebauten MiSTer.
Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import shutil
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_dateien as DA                          # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
F = DA.NETZ.Fehler
erg = {}


class Klient(object):
    """Antwortet wie frontend/fe/pc_dateien.py, auf einem Ordner am PC."""
    host, port, pin = "10.0.0.9", 8090, ""

    def __init__(self):
        self.w, self.korb, self.ua = A["mister"], [], {
            "zustand": "aus", "da": True, "letzter": 1766415810, "code": "",
            "zeilen": []}
        self.voll = False
        self.tasten, self.weg, self.stueck, self.bremse = [], False, 3, 0

    def _p(self, lw, pfad):
        p = os.path.join(self.w, os.path.basename(lw), *pfad.split("/")) \
            if pfad else os.path.join(self.w, os.path.basename(lw))
        if not os.path.exists(p):
            raise F("nicht da")
        return p

    def dateien_laufwerke(self):
        return {"an": True, "laufwerke": [
            {"name": n, "pfad": "/media/" + p, "art": a} for n, p, a in (
                ("SD", "fat", "sd"), ("usb0", "usb0", "usb"))]}

    def dateien(self, lw, pfad, von=0):
        o = self._p(lw, pfad)
        alle = sorted(os.listdir(o), key=lambda n: (
            os.path.isfile(os.path.join(o, n)), n.lower()))
        raus = []
        for n in alle[von:von + self.stueck]:
            p = os.path.join(o, n)
            raus.append([n, os.path.isdir(p), 0 if os.path.isdir(p)
                         else os.path.getsize(p), 1766415810,
                         "zu" if "geheim" in n else "lesen"
                         if n == "MiSTer.ini" else ""])
        return {"von": von, "bis": von + len(raus), "gesamt": len(alle),
                "eintraege": raus, "frei": bool(pfad) or "usb" in lw}

    def datei_teil(self, lw, pfad, von):
        time.sleep(self.bremse)
        with open(self._p(lw, pfad), "rb") as f:
            f.seek(von)
            return f.read(100000)

    def datei_hoch(self, lw, pfad, name, datei, zeit=0, ersetzen=False,
                   fortschritt=None):
        ziel = os.path.join(self._p(lw, pfad), name)
        if self.voll:
            raise F("kein Platz")
        if os.path.exists(ziel) and not ersetzen:
            raise F("gibt es schon")
        shutil.copy(datei, ziel)
        return "neu"

    def datei_tun(self, was, lw="", pfad="", name="", id=""):
        if was == "zurueck":
            e = next(x for x in self.korb if x["id"] == id)
            os.rename(e["p"] + ".korb", e["p"])
            self.korb.remove(e)
            return
        p = self._p(lw, pfad)
        if was == "ordner":
            if os.path.exists(os.path.join(p, name)):
                raise F("gibt es schon")
            os.mkdir(os.path.join(p, name))
        elif was == "name":
            z = os.path.join(os.path.dirname(p), name)
            if os.path.exists(z):
                raise F("gibt es schon")
            os.rename(p, z)
        else:
            os.rename(p, p + ".korb")
            self.korb.append({"id": "k%d" % len(self.korb), "p": p, "von": p,
                              "titel": os.path.basename(p), "groesse": 1,
                              "dateien": 1})

    def datei_korb(self):
        return self.korb

    def update_all(self):
        if self.weg:
            raise F("nicht erreichbar")
        return dict(self.ua)

    def update_all_starten(self):
        self.ua["zustand"] = "wartet"

    def update_all_taste(self, taste):
        self.tasten.append(taste)

    def laufwerke(self):
        return [{"name": "SD", "pfad": "/media/fat", "art": "sd",
                 "gesamt": 120 << 30, "frei": 34 << 30},
                {"name": "usb0", "pfad": "/media/usb0", "art": "usb",
                 "gesamt": 1900 << 30, "frei": 1400 << 30}]


PC.KARTE.laufwerke = lambda: []
PC.NEU.fragen = lambda v: {"pc": None, "build": 478}
DA.TAKT = 60
root, dnd = PC.fenster_bauen()


def warten(bed, sek=15):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if bed():
            return True
        time.sleep(0.02)
    return False


def bild(name, w=None):
    if not A.get("bilder"):
        return
    from PIL import ImageGrab
    w = w or root
    w.lift()
    w.attributes("-topmost", True)
    warten(lambda: False, 0.7)
    x, y = w.winfo_rootx(), w.winfo_rooty()
    ImageGrab.grab((x, y, x + w.winfo_width(), y + w.winfo_height()),
                   all_screens=True).save(os.path.join(
                       A["bilder"], "%s_%s.png" % (name, A["sprache"])))


def ging(k):
    return str(k.cget("state")) == "normal"


app = PC.App(root, einst={"sprache": A["sprache"]},
             einst_pfad=os.path.join(A["pc"], "einst.json"), dnd=dnd)
app.still = True
T, K = app.t, Klient()
app.klient, app.mister_build = K, 477
app.zeige("lw")
warten(lambda: False, 0.3)
erg["Build 477: beide Knoepfe aus, mit Hinweis"] = not ging(
    app.lw_k_dateien) and not ging(app.lw_k_update) \
    and app.lw_info.cget("text") == T["da_alt"]
app.da_fenster()
erg["und kein Fenster"] = app.da is None
app.mister_build = 478
app.lw_laden()
warten(lambda: False, 0.3)
erg["Build 478: beide an"] = ging(app.lw_k_dateien) and ging(app.lw_k_update)
root.geometry("960x640")
bild("lw")

# ------------------------------------------------------------ Dateien
app.da_fenster()
d = app.da


def da(*namen):
    """Diese Eintraege waehlen."""
    d["baum"].selection_set([i for i, x in d["liste"].items()
                             if x[0] in namen])
    warten(lambda: False, 0.1)


def namen():
    return [x[0] for x in d["liste"].values()]


def geladen(n):
    return warten(lambda: len(d["liste"]) == n) \
        and not warten(lambda: False, 0.2)


def an():
    return {k[2:] for k in d if k.startswith("k_") and ging(d[k])}


geladen(4)
erg["die Karte, in Stuecken geladen"] = namen() == [
    "games", "geheim", "MiSTer.ini", "retro_geheim.cfg"] or namen()
bild("dateien", d["w"])
da("MiSTer.ini")
erg["nur ansehen: holen ja, aendern nein"] = an() == {"holen"} or sorted(an())
da("retro_geheim.cfg", "MiSTer.ini")
erg["Gesperrtes dabei: gar nichts"] = an() == set() or sorted(an())
da("geheim")
app.da_oeffnen(d["baum"].selection()[0])
erg["gesperrter Ordner geht nicht auf"] = d["pfad"] == ""
da("games")
app.da_oeffnen(d["baum"].selection()[0])
geladen(5)
erg["Ordner geht auf"] = d["pfad"] == "games" and "Zelda.sfc" in namen()
da("Zelda.sfc")
erg["freie Datei: alles"] = an() == {"holen", "dateien", "ordner",
                                     "umbenennen", "anlegen", "weg"} \
    or sorted(an())
bild("dateien2", d["w"])

ziel = os.path.join(A["pc"], "ziel")
os.mkdir(ziel)
open(os.path.join(ziel, "Zelda.sfc"), "w").close()
os.mkdir(os.path.join(ziel, "Sammlung"))
da("Zelda.sfc", "Sammlung")
app.da_holen(ziel)
erg["waehrend des Holens nur Anhalten"] = an() == {"anhalten"} or sorted(an())
warten(lambda: d["lauf"] is None)


def lies(*p):
    with open(os.path.join(*p), "rb") as f:
        return f.read()


erg["geholt, am PC nichts ersetzt, Gesperrtes ausgelassen"] = (
    lies(ziel, "Zelda.sfc") == b"" and len(lies(ziel, "Zelda (2).sfc"))
    == 250000 and lies(ziel, "Sammlung (2)", "a", "1.bin") == b"1"
    and os.listdir(os.path.join(ziel, "Sammlung")) == []
    and sorted(os.listdir(os.path.join(ziel, "Sammlung (2)")))
    == ["a", "x1.bin", "x2.bin", "x3.bin"]
    and T["da_ausgelassen"] % 1 in d["text"].cget("text")) \
    or d["text"].cget("text")
K.bremse = 0.3
da("Zelda.sfc")
app.da_holen(ziel)
warten(lambda: app.da["lauf"].stand()["bytes_fertig"] > 0)
app.da_anhalten()
warten(lambda: d["lauf"] is None)
K.bremse = 0
erg["angehalten: keine halbe Datei"] = len(os.listdir(ziel)) == 4 \
    and d["text"].cget("text").startswith(T["da_angehalten"]) \
    or os.listdir(ziel)

hin = os.path.join(A["pc"], "hin")
os.makedirs(os.path.join(hin, "neu", "tief"))
for n, x in (("Zelda.sfc", b"neu"), ("Extra.sfc", b"e"),
             ("neu/tief/t.bin", b"t"), ("neu/o.bin", b"o")):
    with open(os.path.join(hin, *n.split("/")), "wb") as f:
        f.write(x)
spiele = os.path.join(A["mister"], "fat", "games")
app.da_hinauf([os.path.join(hin, n) for n in (
    "Zelda.sfc", "Extra.sfc", "neu")], ersetzen=False)
warten(lambda: d["lauf"] is None and "Extra.sfc" in namen())
erg["hinauf, mit Ordnern, Vorhandenes bleibt"] = (
    lies(spiele, "neu", "tief", "t.bin") == b"t" and lies(
        spiele, "neu", "o.bin") == b"o" and len(lies(spiele, "Zelda.sfc"))
    == 250000 and app.letzte_meldung == T["da_hinauf"] % 3) \
    or app.letzte_meldung
geladen(7)
app.da_hinauf([os.path.join(hin, "Zelda.sfc")], ersetzen=True)
warten(lambda: app.letzte_meldung == T["da_hinauf"] % 1)
erg["ersetzen auf Wunsch"] = lies(spiele, "Zelda.sfc") == b"neu" \
    or [app.letzte_meldung, d["frei"], len(lies(spiele, "Zelda.sfc")), namen()]
geladen(7)

K.voll = True
app.da_hinauf([os.path.join(hin, "Extra.sfc")], ersetzen=True)
erg["kein Platz: gesagt"] = warten(
    lambda: app.letzte_meldung == T["da_f_kein Platz"])
K.voll = False
geladen(7)

da("Zelda.sfc")
app.da_umbenennen()
bild("umbenennen", d["w"])
d["e_wert"].set("Extra.sfc")
app._da_eingabe_ende(True)
warten(lambda: app.letzte_meldung == T["da_f_gibt es schon"])
erg["Name vergeben: erklaert"] = app.letzte_meldung \
    == T["da_f_gibt es schon"]
geladen(7)
da("Zelda.sfc")
app.da_umbenennen()
d["e_wert"].set("Zelda (De).sfc")
app._da_eingabe_ende(True)
erg["umbenannt, mit Hinweis auf das Cover"] = warten(
    lambda: "Zelda (De).sfc" in namen()) and warten(
    lambda: d["text"].cget("text") == T["da_cover"])
app.da_anlegen()
d["e_wert"].set("Frisch")
app._da_eingabe_ende(True)
erg["neuer Ordner"] = warten(lambda: "Frisch" in namen())
geladen(8)
app.da_anlegen()
d["e_wert"].set("Nicht")
app._da_eingabe_ende(False)
warten(lambda: False, 0.3)
erg["abgebrochen: nichts angelegt"] = "Nicht" not in os.listdir(spiele) \
    and not d["e_zeile"].winfo_ismapped()
da("Extra.sfc")
app.da_weg(False)
erg["Nein: bleibt"] = os.path.exists(os.path.join(spiele, "Extra.sfc"))
app.da_weg(True)
erg["in den Papierkorb"] = warten(
    lambda: "Extra.sfc" not in namen() and len(namen()) >= 7) \
    and not os.path.exists(os.path.join(spiele, "Extra.sfc"))
d["wahl"].set(T["da_korb"])
app.da_laufwerk()
warten(lambda: len(namen()) == 1)
warten(lambda: False, 0.2)
d["baum"].selection_set(list(d["liste"]))
warten(lambda: False, 0.1)
erg["Papierkorb: nur Zurueckholen"] = an() == {"zurueck"} or sorted(an())
bild("korb", d["w"])
app.da_zurueck()
erg["zurueckgeholt"] = warten(lambda: not namen()) and os.path.exists(
    os.path.join(spiele, "Extra.sfc"))
d["w"].geometry("760x460")
d["wahl"].set(T["lw_usb"] % "usb0")
app.da_laufwerk()
geladen(1)
bild("dateien_klein", d["w"])
d["w"].destroy()
warten(lambda: False, 0.2)

# --------------------------------------------------------- update_all
app.ua_fenster()
u = app.ua
warten(lambda: ging(u["start"]))
erg["update_all: bereit, Tasten aus"] = ging(u["start"]) and not any(
    ging(k) for k in u["tasten"])
app.ua_starten()
erg["angefordert"] = warten(lambda: app.letzte_meldung == T["ua_wartet"]) \
    and not ging(u["start"])
K.ua.update(zustand="laeuft", zeilen=["Update All 2.11 (ece) by theypsilon.",
                                      "", "Running MiSTer Downloader", "",
                                      "10 files. ✓ ################"])
erg["der Text vom Fernseher"] = warten(
    lambda: "Downloader" in u["text"].get("1.0", "end")) \
    and app.letzte_meldung == T["ua_laeuft"]
bild("update", u["w"])
app.ua_taste("enter")
erg["Tasten gehen hinueber"] = warten(lambda: K.tasten == ["enter"])
K.ua["code"] = "0"
erg["fertig, noch eine Taste"] = warten(
    lambda: app.letzte_meldung == T["ua_code"])
K.ua.update(zustand="fertig", zeilen=[])
erg["wieder da, der Text bleibt stehen"] = warten(
    lambda: app.letzte_meldung == T["ua_fertig"]) \
    and "Downloader" in u["text"].get("1.0", "end")
K.ua.update(zustand="laeuft", code="", zeilen=["x"])
warten(lambda: app.letzte_meldung == T["ua_laeuft"])
K.weg = True
erg["Neustart: erklaert, kein Fehlerfenster"] = warten(
    lambda: app.letzte_meldung == T["ua_weg"])
K.weg = False
K.ua.update(zustand="aus", zeilen=[])
erg["und wieder da"] = warten(lambda: app.letzte_meldung == T["ua_da"])
K.ua["zustand"] = "verfallen"
erg["Spiel laeuft: erklaert, noch einmal moeglich"] = warten(
    lambda: app.letzte_meldung == T["ua_verfallen"]) and ging(u["start"])
u["w"].destroy()
warten(lambda: False, 0.3)
print("\n" + json.dumps(erg, ensure_ascii=False, default=str))
root.destroy()
