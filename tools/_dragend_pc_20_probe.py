#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_20.py: die Fenster "Neue Karte
vorbereiten" und "ROM patchen" bedienen. Geschrieben wird auf keine Karte.
Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_fenster as FE                          # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
erg = {}
PC.KARTE.laufwerke = lambda: [(A["karte"], "MiSTer_Data")]
PC.NEU.fragen = lambda v: {"pc": None, "build": 477}


def platte(nr, wege, **kw):
    return dict({"nr": nr, "bus": 7, "wechsel": True, "name": "SD Reader",
                 "serie": "", "sektor": 512, "groesse": 63864569856,
                 "laufwerke": [{
                     "guid": "x", "wege": wege, "name": "MiSTer_Data",
                     "fs": "exFAT", "kennung": "aa", "gesamt": 63 * 10 ** 9,
                     "frei": 21 * 10 ** 9, "verteilt": False,
                     "windows": False, "platten": [nr]}]}, **kw)


KARTEN = [platte(2, [A["karte"]]), platte(3, ["F:\\"], name="Stick",
                                           laufwerke=[])]
FE.FUSION.karten = lambda pfade=(): list(KARTEN)
laeufe = []


class Lauf(PC.ARB._Lauf):
    """Statt FusionLauf."""
    ende = ("fertig", "")

    def __init__(self, d, pfade=()):
        PC.ARB._Lauf.__init__(self)
        self.weiter = False
        self._setzen(abschnitt="laden", bytes_fertig=0, bytes_gesamt=100,
                     grund="", zusatz="")
        laeufe.append((d["nr"], self))

    def _lauf(self):
        for ab, n in (("laden", 40), ("schreiben", 60)):
            self._setzen(abschnitt=ab, bytes_fertig=n)
            self.weiter = False
            while not self.weiter:
                time.sleep(0.01)
        if self.ende[0] == "fehler":
            self._setzen(grund=self.ende[1], zusatz="Windows 5")
            raise RuntimeError("x")


FE.FUSION.FusionLauf = Lauf
root, dnd = PC.fenster_bauen()


def warten(bed, sek=20):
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


def passt(w):
    """Nichts ragt unten oder rechts aus dem Fenster."""
    root.update()
    def alle(x):
        for k in x.winfo_children():
            if k.winfo_ismapped():
                yield k
                yield from alle(k)
    r, u = w.winfo_rootx() + w.winfo_width(), w.winfo_rooty() \
        + w.winfo_height()
    schlecht = [str(k) for k in alle(w) if k.winfo_rootx() + k.winfo_width()
                > r + 1 or k.winfo_rooty() + k.winfo_height() > u + 1]
    return schlecht[:3] or True


def ging(k):
    return str(k.cget("state")) == "normal"


app = PC.App(root, einst={"sprache": A["sprache"],
                          "sicherung_ordner": A["sicherung"]},
             einst_pfad=os.path.join(A["ordner"], "einst.json"), dnd=dnd)
app.still = True
T = app.t
app.zeige("karte")
warten(lambda: app.ka_liste)
bild("seite")

# ---------------------------------------------------- Neue Karte
app.mf_fenster()
m = app.mf
warten(lambda: m["karten"])
warten(lambda: False, 0.5)
erg["Spielstaende gezaehlt, Sicherung angehakt"] = m["staende"] == 1 \
    and bool(m["sichern"].get()) and m["feld"].winfo_ismapped() == 1
erg["ohne das Wort geht nichts"] = not ging(m["start"])
bild("karte", m["w"])
erg["Kartenfenster passt"] = passt(m["w"])
m["wort"].set("falsch")
erg["falsches Wort"] = not ging(m["start"])
m["wort"].set(T["mf_wort"].lower())
erg["mit dem Wort frei"] = ging(m["start"])
m["wahl"].set(app._mf_name(KARTEN[1]))
app.mf_zeigen()
erg["andere Karte: Wort wieder weg, keine Sicherung noetig"] = \
    not ging(m["start"]) and m["wort"].get() == "" \
    and m["wurzel"] is None and not m["feld"].winfo_ismapped()
m["wahl"].set(app._mf_name(KARTEN[0]))
app.mf_zeigen()
m["wort"].set(T["mf_wort"])
m["sichern"].deselect()
app.mf_los(bestaetigt=False)
erg["ohne Sicherung und Nein: nichts laeuft"] = app.lauf is None \
    and not laeufe and app._offen(m)

# Sicherung scheitert: es wird nicht geschrieben
m["sichern"].select()
app.einst["sicherung_ordner"] = os.path.join(A["karte"], "saves")
app.mf_los()
warten(lambda: app.lauf is None)
erg["Sicherung scheitert: nicht geschrieben"] = not laeufe \
    and app.letzte_meldung == T["mf_kein"]

# mit Sicherung bis zum Ende
app.einst["sicherung_ordner"] = A["sicherung"]


def anfang():
    app.mf_fenster()
    warten(lambda: app.mf["karten"])
    app.mf["wort"].set(T["mf_wort"])
    app.mf_los(bestaetigt=True)


anfang()
warten(lambda: laeufe)
erg["erst gesichert, dann die richtige Karte"] = bool(laeufe) \
    and laeufe[0][0] == 2 and any(n.endswith(".zip")
                                  for n in os.listdir(A["sicherung"]))
warten(lambda: T["mf_laden"][:12] in app.ka_text.cget("text"))
erg["beim Laden laesst es sich anhalten"] = ging(app.ka_k_stopp)
laeufe[0][1].weiter = True
erg["beim Schreiben nicht mehr"] = warten(
    lambda: app.ka_text.cget("text") == T["mf_schreiben"]
    and not ging(app.ka_k_stopp))
bild("schreiben")
app.schliessen()
erg["Schliessen wartet auf die Karte"] = app.letzte_meldung == T["mf_zu"] \
    and bool(root.winfo_exists())
laeufe[0][1].weiter = True
warten(lambda: app.lauf is None)
erg["fertig, mit den naechsten Schritten und der Sicherung"] = \
    app.letzte_meldung.startswith(T["mf_fertig"]) \
    and ".zip" in app.letzte_meldung
warten(lambda: ging(app.ka_k_neu))
erg["danach ist alles wieder frei"] = not ging(app.ka_k_stopp) \
    and ging(app.mi_k_auftrag)

# Fehler beim Schreiben
Lauf.ende = ("fehler", "benutzt")
KARTEN.pop(0)
anfang()
warten(lambda: len(laeufe) == 2)
for _i in range(2):
    warten(lambda: False, 0.3)
    laeufe[-1][1].weiter = True
warten(lambda: app.lauf is None)
erg["Fehler wird erklaert"] = app.letzte_meldung == T["mf_f_benutzt"] \
    % "Windows 5"
del KARTEN[:]
app.mf_fenster()
warten(lambda: app.mf["info"].cget("text") == T["mf_keine"])
bild("keine", app.mf["w"])
app.mf["wort"].set(T["mf_wort"])
erg["ohne Karte geht nichts"] = not ging(app.mf["start"])
app.mf["w"].destroy()

# ------------------------------- SD-Karte: verbunden oder im PC
app.zeige("sd")
echt = app.ka_karte
app.sd_zeigen()
warten(lambda: False, 0.3)
karte = bool(app.sd_innen.winfo_ismapped()) \
    and not app.sd_statt.winfo_ismapped()
app.ka_karte = lambda w=None: {"netz": True, "stand": "", "build": 477}
app.sd_zeigen()
warten(lambda: False, 0.3)
erg["MiSTer im Netz: Hinweis statt USB-Auswahl"] = karte \
    and not app.sd_innen.winfo_ismapped() \
    and bool(app.sd_statt.winfo_ismapped())
bild("sd_netz")
app.ka_karte = echt
app.sd_zeigen()
warten(lambda: False, 0.3)
erg["und wieder zurueck"] = bool(app.sd_innen.winfo_ismapped()) \
    and not app.sd_statt.winfo_ismapped()

# ---------------------------------------------------- ROM patchen
app.zeige("rom")
bild("roms")
root.geometry("960x640")
bild("roms_klein")
app.pa_fenster()
p = app.pa


def d(n):
    return os.path.join(A["ordner"], n)


app.pa_dateien([d("de.ups"), d("Spiel (Japan).sfc")])
erg["hineingezogen: beide erkannt, Name vorgeschlagen"] = \
    p["name"].get() == "Spiel (Japan) (de).sfc" and ging(p["start"])
app.pa_los()
warten(lambda: p["fertig"])
neu = d("Spiel (Japan) (de).sfc")
erg["gepatcht und geprueft"] = os.path.exists(neu) \
    and app.letzte_meldung == T["pa_gut"] % neu and ging(p["hoch"])
warten(lambda: False, 0.3)
bild("patch", p["w"])
app.pa_dateien([d("Kopf.sfc"), d("alt.ips")])
warten(lambda: False, 0.3)
erg["IPS: Hinweis und die Frage nach dem Kopf"] = \
    app.letzte_meldung == T["pa_ips"] and p["kopf"].winfo_ismapped() == 1
bild("patch_ips", p["w"])
erg["Patchfenster passt"] = passt(p["w"])
app.pa_setzen("patch", d("Kopf.sfc"))
erg["kein Patch: erklaert, der alte bleibt"] = \
    app.letzte_meldung == T["pa_f_kein_patch"] and p["patch"][1] == "alt.ips"
app.pa_setzen("rom", d("alt.ips"))
app.pa_setzen("patch", d("de.ups"))
app.pa_los()
warten(lambda: app.letzte_meldung == T["pa_f_falsches_rom"])
erg["falsches ROM: erklaert"] = app.letzte_meldung == T["pa_f_falsches_rom"]
p["fertig"] = neu
app.pa_hoch()
erg["weiter zum Hochladen"] = app.seite == "rom" and not app._offen(p)
print("\n" + json.dumps(erg, ensure_ascii=False, default=str))
root.destroy()
