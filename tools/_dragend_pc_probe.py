#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc.py: die echte Oberflaeche von
Dragend PC unter einem virtuellen Bildschirm (xvfb-run) bedienen - mit
einem Python, das tkinter hat. Gibt am Ende eine JSON-Zeile aus.

Aufruf: python3.x _dragend_pc_probe.py <host:port> <arbeitsordner>
"""
import json
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))

import dragend_pc as PC                                  # noqa: E402



def main():
    # Rechenprozesse starten mit "spawn" und laden dieses Skript neu -
    # die Oberflaeche darf dabei nicht noch einmal entstehen.
    global root
    ziel, arbeit = sys.argv[1], sys.argv[2]
    erg = {"schritte": []}


    def warten(bed, sek=60):
        ende = time.time() + sek
        while time.time() < ende:
            root.update()
            if bed():
                return True
            time.sleep(0.02)
        return False


    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
        dnd = True
    except Exception:                                        # noqa: BLE001
        import tkinter
        root = tkinter.Tk()
        dnd = False
    einst_pfad = os.path.join(arbeit, "einst.json")
    app = PC.App(root, einst={"sprache": "de"}, einst_pfad=einst_pfad, dnd=dnd)
    app.still = True
    erg["dnd"] = dnd
    app.host.set(ziel)
    app.verbinden()
    erg["verbunden"] = warten(lambda: app.klient is not None, 20)
    erg["status"] = app.status.cget("text")
    erg["systeme"] = len(app.systeme)
    erg["einst"] = json.load(open(einst_pfad, encoding="utf-8"))
    # Miniaturen
    erg["mi_stand_da"] = warten(lambda: "Miniaturen" in app.mi_stand.cget(
        "text") and str(app.mi_k_start.cget("state")) == "normal", 20)
    erg["mi_stand"] = app.mi_stand.cget("text")
    app.mi_start()
    erg["mi_lief"] = warten(lambda: app.lauf is not None, 5)
    erg["mi_fertig"] = warten(lambda: app.lauf is None, 120)
    erg["mi_text"] = app.mi_text.cget("text")
    erg["mi_meld"] = app.mi_meld.cget("text")
    erg["mi_meldung"] = getattr(app, "letzte_meldung", "")
    erg["titel_danach"] = root.title()
    # Cover
    app.cv_sys.set("SNES")
    app.cv_system_neu()
    erg["cv_stand"] = warten(lambda: "Cover" in app.cv_stand.cget("text"), 20) \
        and app.cv_stand.cget("text")
    app.cv_pfade([os.path.join(arbeit, "cover_ordner")])
    erg["cv_vorschlag"] = warten(lambda: bool(app.cover_zeilen), 20)
    erg["cv_zeilen"] = [(z["name"], z.get("art"), z.get("an"))
                        for z in app.cover_zeilen]
    erg["cv_info"] = app.cv_info.cget("text")
    app.cv_hoch()
    warten(lambda: app.lauf is not None, 5)
    erg["cv_fertig"] = warten(lambda: app.lauf is None, 60)
    erg["cv_meldung"] = getattr(app, "letzte_meldung", "")
    erg["cv_danach_an"] = [z.get("an") for z in app.cover_zeilen]
    # ROMs
    app.rom_sys.set("SNES")
    app.rom_system_neu()
    erg["rom_ziele"] = list(app.rom_ziel.cget("values"))
    app.rom_unter.set("Neu")
    app.rom_pfade([os.path.join(arbeit, "rom_ordner")])
    erg["rom_info"] = app.rom_info.cget("text")
    app.rom_hoch()
    warten(lambda: app.lauf is not None, 5)
    erg["rom_fertig"] = warten(lambda: app.lauf is None, 60)
    erg["rom_meldung"] = getattr(app, "letzte_meldung", "")
    # Statistik
    app.nb.select(3)
    erg["stat"] = warten(lambda: bool(app.st_baeume["st_top_zeit"]
                                      .get_children()), 20)
    erg["stat_kopf"] = app.st_kopf.cget("text")
    # Fortschrittstext ohne Lauf
    erg["text_mini"] = PC.fortschritt_text("mini", {
        "cover": 10, "weg": 5, "cover_gesamt": 30, "neu": 20, "da": 1,
        "fehler": 0, "mini": 21, "t0": time.time() - 10}, PC.TEXTE["de"])[0]
    root.update()
    if len(sys.argv) > 3:
        # Bildschirmfoto fuer die Durchsicht
        try:
            app.nb.select(0)
            root.geometry("900x600+0+0")
            warten(lambda: False, 1)
            os.system("import -window root %s 2>/dev/null" % sys.argv[3])
        except Exception:                                    # noqa: BLE001
            pass
    root.destroy()
    print("ERGEBNIS " + json.dumps(erg, ensure_ascii=False))


if __name__ == "__main__":
    main()
