#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_19.py: die Oberflaeche von Dragend
PC 1.9 bedienen. Aufruf: <angaben.json>, gibt am Ende eine JSON-Zeile aus."""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
erg = {}
PC.KARTE.laufwerke = lambda: [(A["karte"], "MiSTer_Data")]
PC.NEU.fragen = lambda v: {"pc": None, "build": 477}
root, dnd = PC.fenster_bauen()


def warten(bed, sek=25):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if bed():
            return True
        time.sleep(0.02)
    return False


def bild(name):
    if not A.get("bilder"):
        return
    from PIL import ImageGrab
    root.lift()
    for w in root.winfo_children():
        if w.winfo_class() == "Toplevel" and w.winfo_viewable():
            w.lift()
    warten(lambda: False, 0.6)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    ImageGrab.grab((x, y, x + root.winfo_width(), y + root.winfo_height()),
                   all_screens=True).save(os.path.join(A["bilder"],
                                                       name + ".png"))


app = PC.App(root, einst={"sprache": A.get("sprache", "de"),
                          "sicherung_ordner": A["sicherung"]},
             einst_pfad=os.path.join(A["ablage"], "einst.json"), dnd=dnd)
app.still, app.town_pfad = True, A["town_pfad"]
T = app.t
if A.get("bilder"):
    root.attributes("-topmost", True)

# ------------------------------------ vor dem Verbinden: die Karte
app.zeige("karte")
warten(lambda: app.ka_liste and app.ka_info.cget("text") != T["ka_sucht"])
gefragt = []
app.ka_fragen = lambda k, n: gefragt.append(n)
app.ka_starten(A["paket"])
erg["vs_gefragt"] = warten(lambda: gefragt) and gefragt[0]
warten(lambda: str(app.ka_k_start.cget("state")) == "normal", 5)
erg["vs_abbruch"] = app.lauf is None and not os.path.exists(
    os.path.join(A["karte"], "frontend"))
if A.get("bilder"):
    fragen = PC.App.ka_fragen
    root.after(900, lambda: (bild("vorher"), [
        w.destroy() for w in root.winfo_children()
        if w.winfo_class() == "Toplevel"]))
    fragen(app, app.ka_karte(), 214)

# Sicherung scheitert: nichts wird eingerichtet
app.ka_fragen = lambda k, n: "ja"
ordner = app.einst["sicherung_ordner"]
app.einst["sicherung_ordner"] = os.path.join(A["karte"], "saves")
app.ka_starten(A["paket"])
warten(lambda: app.lauf is not None, 10)
warten(lambda: app.lauf is None)
erg["vs_scheitert"] = app.letzte_meldung == T["vs_kein"] and \
    not os.path.exists(os.path.join(A["karte"], "frontend"))
app.einst["sicherung_ordner"] = ordner
# jetzt richtig: sichern, dann einrichten
arten = []
start = app._lauf_starten
app._lauf_starten = lambda art, lauf: (arten.append(art), start(art, lauf))
app.ka_starten(A["paket"])
warten(lambda: "karte" in arten)
erg["vs_dann_karte"] = warten(lambda: app.lauf is None and os.path.exists(
    os.path.join(A["karte"], "frontend", "frontend.py")), 60) and list(arten)
erg["vs_meldung"] = app.letzte_meldung
erg["vs_zip"] = [n for n in os.listdir(A["sicherung"]) if n.endswith(".zip")]

# ------------------------------------------------ Karte pruefen
app.zeige("sd")
warten(lambda: str(app.sd_k_pruefen.cget("state")) == "normal")
app.pr_starten(A["paket"])
warten(lambda: app.lauf is not None, 5)
warten(lambda: app.lauf is None, 90)
erg["pruefen"] = app.befund
if A.get("bilder"):
    app.befund = [("gut", "platz", ("41,3 GB", "119 GB")),
                  ("achtung", "alt", (475, 477)),
                  ("schlecht", "dateien_fehlen", (2, "frontend/fe/a.py")),
                  ("achtung", "cover_fehlen", (31, 1204))]
    app.still = False
    w = app.pr_zeigen()
    app.still = True
    bild("pruefen")
    w.destroy()

# -------------------------------------------------- Town auf die Karte
app.zeige("town")
warten(lambda: app.tn_ziele)
erg["tn_ziele"] = list(app.tn_ziele)
app.tn_adresse.set(A["town"])
app.tn_name.set("K")
app.tn_anmelden()
warten(lambda: app.letzte_meldung == T["tn_f_name"], 10)
erg["tn_kurz"] = app.tn_info.cget("text")
app.tn_name.set("Karte")
app.tn_anmelden()
erg["tn_karte"] = warten(lambda: app.letzte_meldung
                         == T["tn_fertig"] % "Karte")
app.tn_name.set("Karte2")
app.tn_anmelden()
erg["tn_nochmal"] = warten(lambda: app.letzte_meldung
                           == T["tn_f_schon_karte"])

# -------------------------------------------------------- im Netz
app.host.set(A["mister"])
app.verbinden()
erg["verbunden"] = warten(lambda: app.klient is not None)
app.zeige("lw")
erg["lw_da"] = warten(lambda: str(app.lw_k_zaehlen.cget("state"))
                      == "normal" and len(app.lw_feld.winfo_children()) == 2)
app.lw_zaehlen()
erg["lw_fertig"] = warten(lambda: "ohne Cover" in app.lw_info.cget("text")
                          or "without" in app.lw_info.cget("text"))
erg["lw_zeilen"] = [app.lw_baum.item(i, "values")
                    for i in app.lw_baum.get_children()]
bild("mister")
app.fb_holen(os.path.join(A["ablage"], "bericht.zip"))
erg["bericht"] = warten(lambda: "bericht.zip" in app.letzte_meldung)

# Cover: alle Spiele, Suche, Fenster, tauschen, zurueck
app.lw_oeffnen("SNES")
warten(lambda: app.cv_liste and app.cv_stand.cget("text"))
erg["cv_ohne"] = [x["name"] for x in app.cv_liste]
app.cv_art.set(T["cv_alle"])
app.cv_filtern()
erg["cv_alle"] = warten(lambda: len(app.cv_liste) == 3) and [
    app.cv_fbaum.item(i, "values")[2] for i in app.cv_fbaum.get_children()]
app.cv_such.set("zel")
app.cv_filtern()
erg["cv_such"] = [x["name"] for x in app.cv_liste]
cf = app.cv_fenster(0)
erg["cf_alt"] = warten(lambda: cf["alt"] is not None) \
    and cf.get("bild_jetzt") is not None
erg["cf_kein_bild"] = app.cf_neu(sys.argv[1]) is False
app.cf_neu(A["neues_bild"])
bild("cover")
app.cf_tauschen()
erg["cf_neu"] = warten(lambda: app.letzte_meldung == T["cf_fertig"]
                       and cf["alt"] == open(A["neues_bild"], "rb").read())
frei = warten(lambda: str(cf["zurueck"].cget("state")) == "normal", 5)
app.cf_zurueck()
erg["cf_wieder"] = warten(lambda: cf["alt"] == cf["erstes"]
                          and app.letzte_meldung == T["cf_wieder"]) and frei
app.cf_zu()
app.cv_art.set(T["cv_ohne"])
app.cv_such.set("")
app.cv_filtern()
erg["cv_wieder"] = [x["name"] for x in app.cv_liste]

# Sicherung uebers Netz
app.zeige("sd")
warten(lambda: len(app.sd_wahl.cget("values")) == 2)
app.sd_wahl.set(app.netz_karte()["name"])
app.sd_zeigen()
erg["netz_knoepfe"] = [str(b.cget("state")) for b in (
    app.si_k_start, app.si_k_zurueck, app.sd_k_start, app.sd_k_pruefen)]
bild("sd")
vorher = set(os.listdir(A["sicherung"]))
app.si_sichern()
warten(lambda: app.lauf is not None, 5)
warten(lambda: app.lauf is None)
neu = sorted(set(os.listdir(A["sicherung"])) - vorher)
erg["netz_zip"] = neu
erg["netz_meldung"] = app.letzte_meldung
os.remove(A["weg"])
app.si_zurueck(os.path.join(A["sicherung"], neu[0]), True)
warten(lambda: app.lauf is not None, 5)
warten(lambda: app.lauf is None)
erg["zurueck_meldung"] = app.letzte_meldung

# Town uebers Netz: vorhandener Zugang bleibt ohne Ja
app.zeige("town")
warten(lambda: len(app.tn_ziele) == 2)
app.tn_ziel.set(app.netz_karte()["name"])
app.tn_name.set("Netz")
bild("town")
app.tn_anmelden()
erg["tn_netz"] = warten(lambda: app.letzte_meldung
                        == T["tn_fertig"] % "Netz")
app.tn_name.set("Netz2")
app.tn_anmelden()
erg["tn_frage"] = warten(lambda: app.letzte_meldung
                         == T["tn_ersetzen"] % "Netz")
app.ja_nein = lambda f: True
app.tn_anmelden()
erg["tn_ersetzt"] = warten(lambda: app.letzte_meldung
                           == T["tn_fertig"] % "Netz2")
gestartet = []
PC.TOWN.fenster_oeffnen = lambda s: gestartet.append(s)
app.tn_fenster()
erg["tn_fenster"] = gestartet

# kleinstes Fenster: die Leiste passt
root.geometry("960x640")
warten(lambda: False, 0.5)
unten = max(b.winfo_rooty() + b.winfo_height() for b in app.nav.values())
erg["leiste_passt"] = unten <= app.k_suchen.winfo_rooty() - 40
bild("klein")
for s in app.SEITEN:
    app.zeige(s)
    warten(lambda: False, 0.2)
    bild("klein_" + s)
print("\n" + json.dumps(erg, ensure_ascii=False, default=str))
root.destroy()
