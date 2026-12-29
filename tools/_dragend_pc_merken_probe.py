#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_merken.py: die drei Seiten mit
gemerkten Listen, gegen Dragends echte Verwaltung mit einem Wegwerf-Ordner.
Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
sys.path.insert(1, os.path.join(os.path.dirname(_HIER), "frontend"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_dateien as DA                          # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import fe.anleitung as ANL                               # noqa: E402
import fe.verwaltung as VW                               # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
W, erg = A["ordner"], {}
FAT = os.path.join(W, "fat")
EINST = os.path.join(W, "pc", "einst.json")


def lege(name, inhalt=b"x"):
    p = os.path.join(FAT, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


SPIELE = ["Blitzigel (USA)", "Kletterheld (Europe)", "Mondfahrt (Japan)"]
for n in SPIELE:
    lege("games/SNES/%s.sfc" % n)
lege("games/NES/Einsam.nes")
lege("docs/SNES/Kletterheld.pdf", b"%PDF klein")
ANL.DOCS_BASE = os.path.join(FAT, "docs")

SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)}),
       ("Nintendo", "NES", ("NES",), "NES", {".nes": (1, 2, 3)})]
if os.sep != "/":                     # der MiSTer rechnet nur mit "/"
    VW.Bestand._wurzel_zu = lambda self, _p: self.wurzeln_fn()[0]
    VW.Bestand._im_system = lambda self, _s, _p: True
v = VW.Verwaltung(VW.Bestand(SYS, lambda: [os.path.join(FAT, "games")]),
                  port=0, host="127.0.0.1", pin_fn=lambda: None)
v.start()
PORT = v._httpd.server_address[1]

# ------------------------------------ was den MiSTer wirklich erreicht
fragen, bremse, kaputt = [], [0.0], [False]
echt = NETZ.Klient.json


def mitschreiben(self, methode, pfad, *a, **kw):
    art = pfad.split("?")[0].rsplit("/", 1)[-1]
    if art in ("spiele", "cover_stand", "lesen"):
        fragen.append((art, pfad.split("sys=")[1].split("&")[0]))
        d = echt(self, methode, pfad, *a, **kw)
        time.sleep(bremse[0])
        if kaputt[0]:
            raise NETZ.Fehler("weg")
        return d
    return echt(self, methode, pfad, *a, **kw)


NETZ.Klient.json = mitschreiben
ordner_echt = NETZ.Klient.systeme


def systeme(self):
    """Wie am MiSTer: Ordner mit Schraegstrich, auch beim Test unter
    Windows."""
    d = ordner_echt(self)
    for s in d:
        s["ordner"] = [o.replace(os.sep, "/") for o in s["ordner"]]
    return d


NETZ.Klient.systeme = systeme
PC.NEU.fragen = lambda *_a: {"pc": "9.9", "build": 999}


def app_bauen():
    global app, root, T
    root, dnd = PC.fenster_bauen()
    app = PC.App(root, {"sprache": A["sprache"], "host": ""}, EINST, dnd)
    app.still = True
    T = app.t
    root.geometry("1180x760")


def warten(fn, sek=8.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if fn():
            return True
        time.sleep(0.01)
    return False


def ruhe():
    """Bis nichts mehr unterwegs ist."""
    warten(lambda: False, 0.15)
    return warten(lambda: not app.me_offen, 8) and not warten(
        lambda: False, 0.1)


def verbinden(port=PORT, build=480):
    app.klient = NETZ.Klient("127.0.0.1", port)
    app.systeme = app.klient.systeme()
    app.mister_build = build
    app._systeme_fuellen()
    app._seite_neu()
    ruhe()


def waehle(menue, name, neu):
    menue.set(name)
    neu()


def seite(name, system="Super Nintendo"):
    app.zeige(name)
    m, f = {"rom": (app.rom_sys, app.rom_system_neu),
            "cover": (app.cv_sys, app.cv_system_neu),
            "lesen": (app.le_sys, app._le_system_neu)}[name]
    if m.get() != system:
        waehle(m, system, f)
    ruhe()


def frisch():
    """Alle drei Seiten auf dem Super Nintendo, Zaehler auf null."""
    for n in ("rom", "cover", "lesen"):
        seite(n)
    del fragen[:]


def stand(n):
    return app.me_zeile[n][0].cget("text")


def knopf_an(n):
    return str(app.me_zeile[n][1].cget("state")) == "normal"


def roms():
    return [x["name"] for x in app.rom_spiele]


def fehlt():
    return [x["name"] for x in app.cv_fehlend]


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


def rahmen(w):
    return (w.winfo_rootx(), w.winfo_rooty(),
            w.winfo_rootx() + w.winfo_width(),
            w.winfo_rooty() + w.winfo_height())


# --------------------------------------------------- einmal lesen reicht
app_bauen()
erg["ohne MiSTer: Knopf aus"] = not any(
    knopf_an(n) for n in ("rom", "cover", "lesen"))
verbinden()
frisch()
erg["alles da"] = roms() == SPIELE and fehlt() == SPIELE \
    and len(app.le_alle) == 3 or (roms(), fehlt(), app.le_alle)
heute = T["me_stand"] % T["me_heute"] % ""
erg["der Stand steht da"] = all(stand(n).startswith(heute.strip())
                                and knopf_an(n) for n in (
                                    "rom", "cover", "lesen")) or stand("rom")
for _ in range(2):
    for s in ("Nintendo", "Super Nintendo"):
        for n in ("rom", "cover", "lesen"):
            seite(n, s)
erg["hin und her: keine Frage mehr"] = not fragen or list(fragen)
bild("cover")
app.zeige("rom")
bild("rom")
app.zeige("lesen")
bild("lesen")

# "Alle Spiele" auf der Cover-Seite nimmt die Liste der ROM-Seite
frisch()
app.zeige("cover")
app.cv_art.set(T["cv_alle"])
app.cv_filtern()
erg["Alle Spiele: ohne neue Frage"] = [
    x["name"] for x in app.cv_liste] == SPIELE and not fragen or list(fragen)
app.cv_art.set(T["cv_ohne"])
app.cv_filtern()

# --------------------------------------------------- nach einem Neustart
alt = app.me_gezeigt["rom"]["zeit"]
root.destroy()
del fragen[:]
app_bauen()
verbinden()
for n in ("rom", "cover", "lesen"):
    seite(n)
erg["nach einem Neustart ohne Frage da"] = not fragen and roms() == SPIELE \
    and app.me_gezeigt["rom"]["zeit"] == alt or list(fragen)
erg["ein anderer Build: neu gelesen"] = (verbinden(build=481), bool(
    fragen))[1]
verbinden()
frisch()

# --------------------------------------------------- Neu einlesen
lege("games/SNES/Zugabe (USA).sfc")
lege("docs/SNES/Zugabe.pdf", b"%PDF neu")
seite("rom")
erg["Fremdes erst nach dem Knopf"] = "Zugabe (USA)" not in roms()
bremse[0] = 0.4
app.me_zeile["rom"][1].invoke()
warten(lambda: False, 0.1)
erg["waehrenddessen: gesagt, Knopf aus"] = stand("rom") == T["me_liest"] \
    and not knopf_an("rom") and roms() == SPIELE or stand("rom")
app.me_zeile["rom"][1].invoke()
ruhe()
bremse[0] = 0.0
erg["Neu einlesen"] = "Zugabe (USA)" in roms() and fragen == [
    ("spiele", "SNES")] or list(fragen)
seite("cover")
seite("lesen")
erg["die anderen Seiten ziehen nach"] = "Zugabe (USA)" in fehlt() and len(
    app.le_alle) == 4 and ("lesen", "SNES") in fragen or list(fragen)
erg["auch die neue Anleitung, trotz der 2 Minuten am MiSTer"] = [
    x[2] for x in app.le_alle] == ["", "pdf", "", "pdf"] or app.le_alle

# ein anderes System: nicht die Spiele des vorigen
app.me_vergessen(None, "NES")
seite("rom")
bremse[0] = 0.4
waehle(app.rom_sys, "Nintendo", app.rom_system_neu)
warten(lambda: False, 0.05)
erg["anderes System: solange leer, mit Hinweis"] = not app.rom_spiele \
    and app.rom_baum.item("leer", "values")[0] == T["me_liest"]
waehle(app.rom_sys, "Super Nintendo", app.rom_system_neu)
ruhe()
erg["zurueck: die spaete Antwort stoert nicht"] = len(roms()) == 4
bremse[0] = 0.0
seite("rom", "Nintendo")
erg["sie ist trotzdem gemerkt"] = roms() == ["Einsam"] and fragen.count(
    ("spiele", "NES")) == 1 or list(fragen)

# geht es schief, bleibt die alte Liste stehen
frisch()
app.zeige("rom")
meldungen = []
app._fehler_zeigen = lambda e: meldungen.append(str(e))
kaputt[0] = True
app.me_zeile["rom"][1].invoke()
ruhe()
kaputt[0] = False
erg["Fehler: gesagt, Liste bleibt, Knopf an"] = meldungen == ["weg"] \
    and len(roms()) == 4 and knopf_an("rom") or meldungen

# --------------------------------------------------- eigene Aenderungen
frisch()
app.zeige("rom")
app._rom_zeigen()
i = [x["name"] for x in app.rom_gezeigt].index("Zugabe (USA)")
app.rom_baum.selection_set(str(i))
app.rom_loeschen(bestaetigt=True)
ruhe()
seite("cover")
seite("lesen")
erg["geloescht: ueberall weg, ohne neue Frage"] = roms() == SPIELE \
    and fehlt() == SPIELE and len(app.le_alle) == 3 and not fragen or (
        roms(), fehlt(), list(fragen))
neu = app.klient.cover_stand("SNES")
erg["und genau wie am MiSTer"] = neu == app.me_gezeigt["cover"]["daten"] \
    or (neu, app.me_gezeigt["cover"]["daten"])

frisch()
app.merker.cover_da(app.me_host(), "SNES", SPIELE[0])
seite("cover", "Nintendo")
seite("cover")
d = app.me_gezeigt["cover"]["daten"]
erg["Cover dazu: nachgetragen"] = fehlt() == SPIELE[1:] and d["mit"] == 1 \
    and d["spiele"] == 3 and ("cover_stand", "SNES") not in fragen or d

# eine Datei, die es nicht mehr gibt
app.me_vergessen()
frisch()
app.zeige("rom")
os.remove(os.path.join(FAT, "games", "SNES", SPIELE[2] + ".sfc"))
app.rom_baum.selection_set("2")
app.rom_loeschen(bestaetigt=True)
ruhe()
erg["schon weg: gesagt und neu gelesen"] = roms() == SPIELE[:2] and \
    app.letzte_meldung == T["me_weg"] or (roms(), app.letzte_meldung)


# --------------------------------------------------- Laeufe und Fenster
class Lauf(object):
    sk = "SNES"
    klient = None


def gilt():
    """Welche Listen noch gemerkt sind."""
    raus = set()
    for s in app.systeme:
        for a in ("spiele", "cover", "lesen"):
            if app.merker.holen(app.me_host(), a, s["key"], 480,
                                s["ordner"]):
                raus.add((s["key"], a))
    return raus


def nach(fn):
    """Alles merken, fn ausfuehren -> was danach fehlt."""
    for s in app.systeme:
        for a in ("spiele", "cover", "lesen"):
            x = (app.me_host(), a, s["key"])
            app.merker.setzen(*x, 480, s["ordner"], {} if a == "cover"
                              else [], app.merker.marke(*x))
    vorher = gilt()
    if len(vorher) != 6:
        return "nur %s" % sorted(vorher)
    fn()
    return sorted(vorher - gilt())


Lauf.klient = app.klient
SN = [("SNES", a) for a in ("cover", "lesen", "spiele")]
ALLE = [("NES", a) for a in ("cover", "lesen", "spiele")] + SN
for art, soll in (("rom", SN), ("cover", SN[:1]), ("mini", []),
                  ("komplett", [("NES", "cover"), ("SNES", "cover")]),
                  ("sd", [("NES", "cover"), ("SNES", "cover")]),
                  ("sich", []), ("karte", ALLE), ("fusion", ALLE)):
    ist = nach(lambda: app._me_lauf(art, Lauf))
    erg["Lauf %s" % art] = ist == soll or ist

for pfade, soll in (
        (["games/SNES/x.sfc"], SN), (["games/snes"], SN),
        (["games/SNES/hack/tief/x.sfc"], SN), (["games"], ALLE),
        ([""], ALLE), (["games/Neues"], ALLE), (["saves/SNES/x.sav"], []),
        (["Scripts/x.sh"], []),
        (["frontend/covers/x.png"], [("NES", "cover"), ("SNES", "cover")]),
        (["docs/SNES/x.pdf"], [x for x in ALLE if x[1] != "spiele"])):
    ist = nach(lambda: app.me_datei(app.klient, pfade))
    erg["Datei %s" % pfade[0]] = ist == soll or ist

# das Fenster "Dateien" selbst
app.da = {"w": root, "lw": "/x", "pfad": "games/SNES", "nr": 0,
          "frei": True, "lauf": None, "ort": None}
app.da_laden = lambda *a: None
app._da_fehler = lambda e: None


class Kl(object):
    host, port = app.klient.host, app.klient.port
    geht = True

    def datei_tun(self, *a, **kw):
        if not self.geht:
            raise NETZ.Fehler("weg")
        return {}

    def datei_hoch(self, *a, **kw):
        return {}


echter = app.klient


def mit(fn):
    app.klient = Kl()
    fn()
    warten(lambda: False, 0.4)
    app.klient = echter


app._da_gewaehlt = lambda: [("x.sfc", False, 1, 0, "")]
app._da_eingabe = lambda _t, _v, fertig: fertig("neu")
for name, fn, soll in (("umbenennen", app.da_umbenennen, SN),
                       ("anlegen", app.da_anlegen, SN),
                       ("weg", lambda: app.da_weg(True), SN)):
    ist = nach(lambda: mit(fn))
    erg["Fenster: %s" % name] = ist == soll or ist
Kl.geht = False
ist = nach(lambda: mit(lambda: app.da_weg(True)))
erg["Fenster: halb gegangen zaehlt auch"] = ist == SN or ist
Kl.geht = True

# update_all bringt Spiele mit
app.ua = {"w": root, "lief": True, "weg": False, "zustand": "laeuft",
          "nr": 0, "tasten": [], "start": app.rom_k_start,
          "letzter": app.rom_hinweis, "info": app.rom_hinweis}
ist = nach(lambda: app._ua_zeigen({"zustand": "fertig", "da": True,
                                   "code": "0"}))
erg["update_all fertig: alles neu"] = ist == ALLE or ist
app.ua.update(lief=True, weg=True)
ist = nach(lambda: app._ua_zeigen({"zustand": "", "da": True}))
erg["nach dem Neustart durch update_all: alles neu"] = ist == ALLE or ist
app.ua.update(lief=False, weg=False)
ist = nach(lambda: app._ua_zeigen({"zustand": "fertig", "da": True,
                                   "code": "0"}))
erg["ein alter Lauf zaehlt nicht"] = ist == [] or ist
app.da = app.ua = None

# waehrend des Lesens geaendert: die alte Antwort gilt nicht
app.me_vergessen()
app.zeige("rom")
ruhe()
del fragen[:]
bremse[0] = 0.4
app.rom_liste_laden(True)
warten(lambda: False, 0.2)
lege("games/SNES/Spaet (USA).sfc")
app.me_vergessen(None, "SNES")
ruhe()
warten(lambda: not app.me_offen, 5)
bremse[0] = 0.0
erg["waehrend des Lesens geaendert: noch einmal"] = "Spaet (USA)" in roms() \
    and len(fragen) == 2 or (roms(), list(fragen))

# ein zweiter MiSTer
v2 = VW.Verwaltung(VW.Bestand(SYS, lambda: [os.path.join(W, "zwei")]),
                   port=0, host="127.0.0.1", pin_fn=lambda: None)
os.makedirs(os.path.join(W, "zwei", "SNES"))
with open(os.path.join(W, "zwei", "SNES", "Anderes.sfc"), "wb") as f:
    f.write(b"x")
v2.start()
verbinden(v2._httpd.server_address[1])
seite("rom")
anderes = roms()
del fragen[:]
verbinden()
seite("rom")
erg["jeder MiSTer hat seine eigene Liste"] = anderes == ["Anderes"] \
    and "Spaet (USA)" in roms() and not fragen or (anderes, list(fragen))

# --------------------------------------------------- kleinstes Fenster
root.geometry("960x680")
warten(lambda: False, 0.4)
schlecht = []
for n in ("rom", "cover", "lesen"):
    app.zeige(n)
    warten(lambda: False, 0.3)
    fenster = rahmen(root)
    for w in app.me_zeile[n]:
        a = rahmen(w)
        if not (w.winfo_ismapped() and a[0] >= fenster[0]
                and a[2] <= fenster[2] and a[3] <= fenster[3]
                and w.winfo_width() >= w.winfo_reqwidth()):
            schlecht.append((n, w.cget("text"), a, fenster))
    bild("klein_" + n)
w = app.cv_fehlend_titel
if w.winfo_width() < w.winfo_reqwidth():
    schlecht.append(("Titel", w.winfo_width(), w.winfo_reqwidth()))
erg["kleinstes Fenster: alles passt"] = not schlecht or schlecht

app.klient = None
app._seite_neu()
app.rom_liste_laden()
app.cv_stand_laden()
app.zeige("lesen")
erg["getrennt: Knopf aus"] = not any(
    knopf_an(n) for n in ("rom", "cover"))
root.destroy()
print(json.dumps(erg, ensure_ascii=True))
sys.stdout.flush()
os._exit(0)
