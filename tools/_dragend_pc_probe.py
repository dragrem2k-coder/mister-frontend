#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc.py: die echte Oberflaeche von
Dragend PC unter einem virtuellen Bildschirm (xvfb-run) bedienen - mit
einem Python, das tkinter, customtkinter und Pillow hat. Gibt am Ende
eine JSON-Zeile aus.

Aufruf: python3.x _dragend_pc_probe.py <host:port> <arbeitsordner> [bild]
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
    ziel, arbeit = sys.argv[1], sys.argv[2]
    erg = {}
    root, dnd = PC.fenster_bauen()

    def warten(bed, sek=60):
        ende = time.time() + sek
        while time.time() < ende:
            root.update()
            if bed():
                return True
            time.sleep(0.02)
        return False

    einst_pfad = os.path.join(arbeit, "einst.json")
    app = PC.App(root, einst={"sprache": "de"}, einst_pfad=einst_pfad,
                 dnd=dnd)
    app.still = True
    # seit 1.6 beginnt es ohne gemerkten MiSTer beim Einrichten
    app.zeige("mini")
    erg["dnd"] = dnd
    erg["symbol"] = app.symbol_bild is not None and app.logo_bild is not None
    erg["titel"] = root.title()
    app.host.set(ziel)
    app.verbinden()
    erg["verbunden"] = warten(lambda: app.klient is not None, 20)
    erg["status"] = app.status.cget("text")
    erg["systeme"] = len(app.systeme)
    erg["einst"] = json.load(open(einst_pfad, encoding="utf-8"))
    erg["cover_systeme"] = list(app.cv_sys.cget("values"))
    erg["rom_systeme"] = list(app.rom_sys.cget("values"))
    # Miniaturen
    erg["mi_stand_da"] = warten(lambda: "Miniaturen" in app.mi_stand.cget(
        "text") and str(app.mi_k_start.cget("state")) == "normal", 20)
    erg["mi_stand"] = app.mi_stand.cget("text")
    app.mi_start()
    erg["mi_lief"] = warten(lambda: app.lauf is not None, 5)
    erg["mi_gesperrt_waehrend"] = str(app.mi_k_start.cget("state"))
    erg["mi_fertig"] = warten(lambda: app.lauf is None, 120)
    erg["mi_text"] = app.mi_text.cget("text")
    erg["mi_meld"] = app.mi_meld.cget("text")
    erg["mi_meldung"] = app.letzte_meldung
    erg["titel_danach"] = root.title()
    # Cover: die fehlenden stehen da
    app.zeige("cover")
    app.cv_sys.set("SNES")
    app.cv_system_neu()
    erg["cv_stand"] = warten(lambda: app.cv_stand.cget("text") != "", 20) \
        and app.cv_stand.cget("text")
    erg["cv_fehlend"] = [x["name"] for x in app.cv_fehlend]
    erg["cv_fbaum"] = [app.cv_fbaum.item(i, "values")[0]
                       for i in app.cv_fbaum.get_children()]
    erg["cv_kacheln"] = [app.cv_k_spiele.cget("text"),
                         app.cv_k_mit.cget("text"),
                         app.cv_k_fehlen.cget("text")]
    # Namen kopieren (Build 394): nichts markiert, zwei, Dateinamen, alle
    b = app.cv_fbaum
    b.selection_set(())
    erg["k_nichts"] = app.kopieren(b)
    ids = [i for i in b.get_children() if i != "leer"]
    erg["k_selectmode"] = str(b.cget("selectmode"))
    b.selection_set(ids[-1], ids[0])
    erg["k_zwei"] = app.kopieren(b)
    erg["k_ablage"] = root.clipboard_get()
    erg["k_meldung"] = app.cv_hinweis.cget("text")
    erg["k_dateien"] = app.kopieren(b, "datei")
    b.selection_set(ids[0])
    erg["k_alle"] = app.kopieren(b, alle=True)
    b.focus_force()
    root.update()
    b.event_generate("<Control-a>")
    root.update()
    erg["k_strg_a"] = len(b.selection())
    b.selection_set(ids[1])
    root.clipboard_clear()
    b.event_generate("<Control-c>")
    root.update()
    erg["k_strg_c"] = root.clipboard_get()
    erg["k_zurueck"] = warten(lambda: app.cv_hinweis.cget("text")
                              == PC.TEXTE["de"]["cv_zeile_hinweis"], 10)
    # ein einzelnes Bild fuer das erste fehlende Spiel
    vorher = len(app.cv_fehlend)
    erstes = app.cv_fehlend[0]["name"] if app.cv_fehlend else None
    app.cv_einzeln(0, os.path.join(arbeit, "einzeln.png"))
    erg["cv_einzeln"] = warten(lambda: len(app.cv_fehlend) == vorher - 1,
                               20) and erstes
    erg["cv_einzeln_meldung"] = app.letzte_meldung
    # viele auf einmal
    app.cv_pfade([os.path.join(arbeit, "cover_ordner")])
    erg["cv_vorschlag"] = warten(lambda: bool(app.cover_zeilen), 20)
    erg["cv_zeilen"] = [(z["name"], z.get("art"), z.get("an"))
                        for z in app.cover_zeilen]
    erg["cv_info"] = app.cv_info.cget("text")
    app.cv_hoch()
    warten(lambda: app.lauf is not None, 5)
    erg["cv_fertig"] = warten(lambda: app.lauf is None, 60)
    erg["cv_meldung"] = app.letzte_meldung
    erg["cv_danach_an"] = [z.get("an") for z in app.cover_zeilen]
    erg["cv_fehlend_danach"] = warten(
        lambda: app.cv_stand.cget("text").startswith("3/"), 20) \
        and app.cv_stand.cget("text")
    # Arcade
    app.cv_sys.set("Arcade")
    app.cv_system_neu()
    erg["arcade"] = warten(lambda: [x["name"] for x in app.cv_fehlend]
                           == ["Donkey Kong", "Galaga", "Pac-Man"], 20)
    erg["arcade_boxart"] = str(app.cv_k_boxart.cget("state"))
    erg["mister_build"] = app.mister_build
    erg["alt_hinweis"] = app.alt_hinweis.cget("text")
    # ROMs: die Liste des Systems
    app.zeige("rom")
    app.rom_sys.set("SNES")
    app.rom_system_neu()
    erg["rom_ziele"] = list(app.rom_ziel.cget("values"))

    def namen():
        return [app.rom_baum.item(i, "values")[0]
                for i in app.rom_baum.get_children()]
    warten(lambda: len(app.rom_spiele) == 3, 20)
    erg["rom_liste_vorher"] = namen()
    erg["rom_liste_vorher_dateien"] = [x["datei"] for x in app.rom_gezeigt]
    app.rom_baum.selection_set("1")
    erg["rom_kopiert"] = app.kopieren(app.rom_baum, "datei")
    erg["rom_kopiert_meld"] = app.rom_hinweis.cget("text")
    erg["rom_titel"] = app.rom_titel.cget("text")
    app.rom_suche.set("zero")
    root.update()
    erg["rom_suche"] = namen()
    erg["rom_titel_suche"] = app.rom_titel.cget("text")
    app.rom_baum.selection_set("0")
    app.rom_starten()
    warten(lambda: "Startet" in app.rom_hinweis.cget("text"), 10)
    erg["rom_start"] = app.rom_hinweis.cget("text")
    app.rom_suche.set("")
    root.update()
    app.rom_unter.set("Neu")
    app.rom_pfade([os.path.join(arbeit, "rom_ordner")])
    erg["rom_info"] = app.rom_info.cget("text")
    app.rom_hoch()
    warten(lambda: app.lauf is not None, 5)
    erg["rom_fertig"] = warten(lambda: app.lauf is None, 60)
    erg["rom_meldung"] = app.letzte_meldung
    # vier neu (Alt liegt danach zweimal: direkt und unter "Neu")
    warten(lambda: len(app.rom_spiele) == 7, 20)
    erg["rom_liste_nachher"] = namen()
    # ZIP nicht am Fernseher
    zi = erg["rom_liste_nachher"].index("Axelay")
    app.rom_baum.selection_set(str(zi))
    app.rom_starten()
    erg["rom_zip"] = app.rom_hinweis.cget("text")
    # in den Papierkorb
    pi = erg["rom_liste_nachher"].index("Pilotwings")
    app.rom_baum.selection_set(str(pi))
    app.rom_loeschen(bestaetigt=True)
    warten(lambda: len(app.rom_spiele) == 6, 20)
    erg["rom_weg"] = app.rom_hinweis.cget("text")
    erg["rom_liste_geloescht"] = namen()
    # Statistik
    app.zeige("stat")
    erg["stat"] = warten(lambda: app.statistik is not None, 20)
    erg["stat_kopf"] = app.st_kopf.cget("text")
    erg["stat_balken"] = len(app.st_flaechen["st_top_zeit"].find_all())
    # Bewertungen
    app.zeige("wert")
    erg["wert"] = warten(lambda: bool(app.w_zeilen), 20)
    erg["wert_info"] = app.w_info.cget("text")
    erg["wert_namen"] = [e["anzeige"] for e in PC.wertungen_sortiert(
        app.wertungen["liste"], app._wert_art())]
    app.w_sort.set(PC.TEXTE["de"]["s_name"])
    app._wert_zeigen()
    erg["wert_nach_name"] = [e["anzeige"] for e in PC.wertungen_sortiert(
        app.wertungen["liste"], app._wert_art())]
    erg["wert_zeilen"] = len(app.w_zeilen)
    # Cover-Miniaturen (Build 394)
    erg["wert_cover"] = warten(lambda: len(app.w_cover) == 2
                               and not app.w_lader, 20)
    erg["wert_cover_groessen"] = sorted(
        [k_[1], (list(v.cget("size")) if v is not None else None)]
        for k_, v in app.w_cover.items())
    def im_feld():
        return sum(1 for felder in app.w_bildfelder.values() for f in felder
                   if f.cget("image") is not None)
    erg["wert_cover_im_feld"] = im_feld()
    # neu gezeichnet (z. B. anders sortiert): sofort aus dem Speicher,
    # ohne neue Anfrage
    app._wert_zeigen()
    erg["wert_cover_neu"] = [im_feld(), app.w_lader, len(app.w_offen)]
    # Fortschrittstext ohne Lauf
    erg["text_mini"] = PC.fortschritt_text("mini", {
        "cover": 10, "weg": 5, "cover_gesamt": 30, "neu": 20, "da": 1,
        "fehler": 0, "mini": 21, "t0": time.time() - 10}, PC.TEXTE["de"])[0]
    root.update()
    # Bildschirmfotos zum Ansehen: Argument oder DRAGEND_PROBE_BILD
    bild = sys.argv[3] if len(sys.argv) > 3 else \
        os.environ.get("DRAGEND_PROBE_BILD")
    if bild:
        warten(lambda: False, 1)
        os.system("import -window root %s 2>/dev/null"
                  % (bild.replace(".png", "_wert.png")))
        app.zeige("cover")
        warten(lambda: False, 1)
        os.system("import -window root %s 2>/dev/null" % bild)
    root.destroy()
    print("ERGEBNIS " + json.dumps(erg, ensure_ascii=False))


if __name__ == "__main__":
    main()
