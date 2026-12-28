#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_kartenmini.py: die echte
Oberflaeche der Seite "SD-Karte".

Aufruf: python3 _dragend_pc_kartenmini_probe.py <karte> <paket> <ordner>"""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402


def haupt():
    karte, paket, ordner = sys.argv[1:4]
    erg = []

    def check(name, gut):
        erg.append((name, bool(gut)))
    platte = os.path.join(ordner, "usb9")
    os.makedirs(os.path.join(platte, "games"))
    liste = [[(karte, "MiSTer_Data"), (platte, "Spiele")]]
    PC.KARTE.laufwerke = lambda: liste[0]
    PC.NEU.fragen = lambda v: {}
    root, dnd = PC.fenster_bauen()

    def warten(bed, sek=60):
        ende = time.time() + sek
        while time.time() < ende:
            root.update()
            if bed():
                return True
            time.sleep(0.01)
        return False
    pfad = os.path.join(ordner, "einst_kmini.json")
    sich = os.path.join(ordner, "sich9")
    app = PC.App(root, einst={"sprache": "de", "neues": False,
                              "sicherung_ordner": sich},
                 einst_pfad=pfad, dnd=dnd)
    app.still = True

    def zu(k):
        return str(k.cget("state"))
    app.zeige("sd")
    check("Karte gefunden, alles frei", warten(
        lambda: zu(app.sd_k_start) == "normal", 10)
        and zu(app.si_k_start) == zu(app.si_k_zurueck) == "normal"
        and zu(app.sd_k_stopp) == zu(app.si_k_stopp) == "disabled"
        and "Dragend Build" in app.sd_info.cget("text"))
    check("USB-Platte waehlbar, ab Werk keine",
          app.sd_usb.get() == app.t["sd_usb_keine"]
          and list(app.sd_platten.values()) == [platte])
    # die Angaben kommen im Lauf an
    echt, gemerkt = PC.KMINI.KartenMini, []

    class Halt(Exception):
        pass

    def nur_merken(*a, **k):
        gemerkt.append(a)
        raise Halt
    PC.KMINI.KartenMini = nur_merken
    app.sd_usb.set(list(app.sd_platten)[0])
    app.sd_cover.set(False)
    try:
        app.sd_starten(paket)
    except Halt:
        pass
    PC.KMINI.KartenMini = echt
    check("Cover, Platte und Paket kommen an",
          gemerkt == [(karte, False, platte, paket)])
    app.sd_usb.set(app.t["sd_usb_keine"])
    texte = set()
    app.sd_starten(paket)
    check("Lauf: Starts gesperrt, Anhalten frei", app.lauf is not None
          and all(zu(k) == "disabled" for k in (
              app.sd_k_start, app.sd_k_paket, app.si_k_start,
              app.si_k_zurueck, app.ka_k_start))
          and zu(app.sd_k_stopp) == "normal")
    app.sd_zeigen()
    check("... auch wenn die Seite sich neu zeichnet",
          zu(app.sd_k_start) == zu(app.si_k_start) == "disabled")

    def fertig():
        texte.add(app.sd_text.cget("text"))
        return app.lauf is None
    check("fertig gemeldet mit Zahlen", warten(fertig, 90)
          and "Fertig" in app.letzte_meldung
          and "6 Spiele" in app.letzte_meldung
          and "Auswerfen" in app.letzte_meldung)
    check("unterwegs steht da, was passiert", {
        app.t["sd_l_start"], app.t["sd_l_lesen"]} <= texte)
    check("danach wieder frei", warten(
        lambda: zu(app.sd_k_start) == "normal", 10)
        and zu(app.sd_k_stopp) == "disabled"
        and zu(app.mi_k_auftrag) == zu(app.mi_k_komplett) == "normal")
    app.si_sichern()
    check("Sicherung", warten(lambda: app.lauf is None, 60)
          and "Gesichert und" in app.letzte_meldung
          and len(os.listdir(sich)) == 1
          and app.si_text.cget("text") == sich)
    datei = os.path.join(sich, os.listdir(sich)[0])
    warten(lambda: zu(app.si_k_zurueck) == "normal", 10)
    os.remove(os.path.join(karte, "saves", "SNES", "Zelda.sav"))
    app.si_zurueck(datei, False)
    check("Nein bei der Rueckfrage: nichts passiert", app.lauf is None)
    app.si_zurueck(datei, True)
    check("Zurueckbringen", warten(lambda: app.lauf is None, 60)
          and "gebracht: 1" in app.letzte_meldung
          and os.path.exists(os.path.join(karte, "saves", "SNES",
                                          "Zelda.sav")))
    warten(lambda: zu(app.sd_k_start) == "normal", 10)
    app.si_zurueck(paket, True)
    warten(lambda: app.lauf is None, 60)
    check("fremde ZIP: der passende Text",
          app.letzte_meldung == app.t["ka_f_keine_sicherung"])
    liste[0] = []
    app.ka_suchen()
    check("Karte gezogen: alles gesperrt", warten(
        lambda: app.sd_info.cget("text") == app.t["ka_keine"], 10)
        and all(zu(k) == "disabled" for k in (
            app.sd_k_start, app.sd_k_paket, app.si_k_start,
            app.si_k_zurueck)))
    root.destroy()
    print("ERGEBNIS " + json.dumps(erg))


# die Miniaturen rechnet ein Prozess-Pool, der diese Datei noch einmal laedt
if __name__ == "__main__":
    haupt()
