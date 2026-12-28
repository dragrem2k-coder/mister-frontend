#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_karte.py: die echte Oberflaeche.

Aufruf: python3 _dragend_pc_karte_probe.py <karte> <paket> <ordner> [warten]
Mit "warten" bleibt das Fenster offen (zum Ansehen)."""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402

karte, paket, ordner = sys.argv[1:4]
erg = []


def check(name, gut):
    erg.append((name, bool(gut)))


_karten = PC.KARTE.karten
liste = [[(karte, "MiSTer_Data")]]
PC.KARTE.karten = lambda: _karten(liste[0])
gefragt = []


def fragen(eigene):
    gefragt.append(eigene)
    return {"pc": "9.9", "build": 9999}


PC.NEU.fragen = fragen
geoeffnet = []
PC.webbrowser.open = geoeffnet.append
root, dnd = PC.fenster_bauen()


def warten(bed, sek=60):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if bed():
            return True
        time.sleep(0.01)
    return False


pfad = os.path.join(ordner, "einst_karte.json")
app = PC.App(root, einst={"sprache": "de"}, einst_pfad=pfad, dnd=dnd)
app.still = True


def zustand(k):
    return str(k.cget("state"))


check("ohne gemerkten MiSTer beginnt es beim Einrichten",
      app.seite == "karte")
check("Karte gefunden, Start frei", warten(
    lambda: zustand(app.ka_k_start) == "normal", 10)
    and "erkannt" in app.ka_info.cget("text")
    and "MiSTer_Data" in app.ka_wahl.get())
check("Hinweis auf neue Fassung, Klick oeffnet das Release", warten(
    lambda: "9.9" in app.k_neu.cget("text"), 10) and gefragt == [PC.VERSION])
app.neues_ansehen()
check("... die richtige Seite", geoeffnet == [
    "https://github.com/dragrem2k-coder/mister-frontend/releases/tag/"
    "pc-v9.9"])
if "warten" in sys.argv:
    warten(lambda: False, 600)
app.neu_an.set(False)
app.neues_schalten()
root.update()
check("Hinweis abschaltbar und gemerkt", not app.k_neu.winfo_manager()
      and json.load(open(pfad, encoding="utf-8"))["neues"] is False
      and gefragt == [PC.VERSION])
app.neu_an.set(True)
app.neues_schalten()
check("... und wieder an", warten(lambda: app.k_neu.winfo_manager(), 10))
app.klient = object()
app.mister_build = 473
app.neues_zeigen()
check("neuer Build fuer den MiSTer", "9999" in app.alt_hinweis.cget("text"))
app.mister_build = 9999
app.neues_zeigen()
check("... gleicher Build: nichts", app.alt_hinweis.cget("text") == "")
app.klient = None

app.ka_pin.set("47")
app.ka_starten(paket, True)
check("falsche PIN: Meldung, kein Lauf", app.lauf is None
      and "vier Ziffern" in app.letzte_meldung)
app.ka_pin.set("4711")
app.ka_sprache.set("English")
app.ka_starten(paket, False)
check("Nein bei der Rueckfrage: kein Lauf", app.lauf is None)
app.ka_starten(paket, True)
check("Lauf: Start gesperrt, Anhalten frei", app.lauf is not None
      and zustand(app.ka_k_start) == "disabled"
      and zustand(app.ka_k_paket) == "disabled"
      and zustand(app.ka_k_stopp) == "normal")
app.ka_zeigen()
check("... auch wenn die Seite sich neu zeichnet",
      zustand(app.ka_k_start) == "disabled"
      and zustand(app.ka_k_paket) == "disabled")
check("fertig gemeldet, Balken voll", warten(
    lambda: app.lauf is None, 90)
    and "Fertig" in app.letzte_meldung and "auswerfen" in app.letzte_meldung
    and app.ka_balken.get() == 1.0)
check("PIN fuer das Verbinden gemerkt", app.einst.get("pin") == "4711")
check("danach: schon drauf, Start gesperrt", warten(
    lambda: "schon drauf" in app.ka_info.cget("text"), 10)
    and zustand(app.ka_k_start) == "disabled"
    and zustand(app.mi_k_auftrag) == "normal")
liste[0] = []
app.ka_suchen()
check("Karte gezogen", warten(
    lambda: "Keine MiSTer-Karte" in app.ka_info.cget("text"), 10)
    and app.ka_wahl.get() == "" and zustand(app.ka_k_start) == "disabled")
app.einst["host"] = "MiSTer"
root.destroy()
root2, dnd2 = PC.fenster_bauen()
app2 = PC.App(root2, einst={"host": "MiSTer", "sprache": "en",
                            "neues": False}, einst_pfad=pfad, dnd=dnd2)
root2.update()
check("mit gemerktem MiSTer beginnt es wie bisher; abgeschaltet: keine "
      "Frage", app2.seite == "mini" and len(gefragt) == 2)
root2.destroy()
print("ERGEBNIS " + json.dumps(erg))
