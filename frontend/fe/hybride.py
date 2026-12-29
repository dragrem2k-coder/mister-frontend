#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Kategorie "Hybrid & Ports" (Build 483).

Hybride sind Spiele, deren Programm auf dem ARM laeuft, waehrend ein Core
im FPGA Bild und Ton ausgibt: Quake, Duke Nukem 3D, Sonic Mania, die
Titel von Pinedra. Die Kategorie zeigt nur, was auf der Karte liegt.
Einrichten und aktualisieren bleibt Sache von update_all und Pinedra.

Sie ist aus "Custom Cores" entstanden (Wunsch des Nutzers) und sammelt
aus drei Quellen:

  _Custom Cores          alles, wie bisher
  _Pinedra Collection    alles, je Spiel eine Verknuepfung
  _Other                 nur die Hybride aus HYBRIDE. Der Ordner selbst
                         bleibt wie bisher ausgeblendet, dort liegen auch
                         Schach, Testbilder und MIDI-Hilfen

An den Ordnern auf der Karte aendert sich nichts, sie heissen weiter so.
"""
import os
import re

from fe.game_state import _folder_items

ANZEIGE = "Hybrid & Ports"

# So hiess die Kategorie bis Build 482. Unter diesem Namen stehen
# Reihenfolge, Ausblenden und gemerkte Filter in den Dateien des Nutzers.
ALTER_NAME = "Custom Cores"

ORDNER = ("CUSTOMCORES", "PINEDRACOLLECTION")
SAMMELORDNER = "OTHER"

# Dateiname ohne Datum, nur Buchstaben und Ziffern -> Name in der Liste.
# Kein Doppelpunkt und kein Schraegstrich: Der Name wird auch zum Dateinamen.
HYBRIDE = {
    "3SARM": "Street Fighter III 3rd Strike",
    "DIABLO": "Diablo",
    "DUKE3D": "Duke Nukem 3D",
    "HELLFIRE": "Diablo - Hellfire",
    "MALDITACASTILLA": "Maldita Castilla",
    "NBLOOD": "Blood",
    "OPENBOR": "OpenBOR",
    "OPENBOR4086": "OpenBOR 4086",
    "OPENBOR7533": "OpenBOR 7533",
    "PICO8": "PICO-8",
    "QUAKE": "Quake",
    "SOLARUS": "Solarus",
    "SONICMANIA": "Sonic Mania",
    "SONICMANIA43": "Sonic Mania 4-3",
}


def _schlank(name):
    return "".join(c for c in name.upper() if c.isalnum())


def ist_ordner(pfad):
    """Gehoert der ganze Ordner in die Kategorie?"""
    return _schlank(os.path.basename(pfad)) in ORDNER


def ist_sammelordner(pfad):
    return _schlank(os.path.basename(pfad)) == SAMMELORDNER


def aus_sammelordner(pfad):
    """Die Hybride aus _Other. Von zwei Dateien zu einem Spiel zaehlt die
    .mgl, sonst die neueste."""
    beste = {}
    for name, art, datei in _folder_items(pfad):
        schl = _schlank(re.sub(r"_\d{8}[a-zA-Z]?$", "", name))
        if schl not in HYBRIDE:
            continue
        rang = (datei.endswith(".mgl"), os.path.basename(datei))
        if schl not in beste or rang > beste[schl][0]:
            beste[schl] = (rang, (HYBRIDE[schl], art, datei))
    return [e for _rang, e in beste.values()]


def sammeln(ordner):
    """Die Eintraege der Kategorie aus diesen Ordnern, nach Namen sortiert.
    Gibt es ein Spiel in zwei Fassungen (Quake einzeln und von Pinedra),
    traegt die von Pinedra es im Namen."""
    raus, namen = [], set()
    # Pinedra zuletzt: Nur seine Eintraege bekommen einen Zusatz
    for d in sorted(ordner, key=lambda p: _schlank(
            os.path.basename(p)) == ORDNER[1]):
        pinedra = _schlank(os.path.basename(d)) == ORDNER[1]
        eintraege = aus_sammelordner(d) if ist_sammelordner(d) \
            else _folder_items(d)
        for name, art, datei in eintraege:
            if pinedra and name.lower() in namen:
                name += " - Pinedra"
            namen.add(name.lower())
            raus.append((name, art, datei))
    return sorted(raus, key=lambda e: e[0].lower())


def kategorie_name(name):
    """Der heutige Name zu einem gespeicherten Kategorienamen."""
    return ANZEIGE if name == ALTER_NAME else name
