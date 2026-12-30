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
import hashlib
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


# Das Abzeichen bis Build 482 traegt noch "Custom Cores" auf dem Schild.
# Die Installer lassen vorhandene Abzeichen liegen, damit eigene Bilder
# bleiben. Das neue kaeme deshalb bei keinem Update an (Build 485).
# HYBRID_PORTS.art ist dasselbe Bild unter neuem Namen: Was fehlt, kopiert
# jeder Installer, auch der alte, der beim Update noch laeuft.
ABZEICHEN = "CUSTOM_CORES.art"
ABZEICHEN_NEU = "HYBRID_PORTS.art"
ABZEICHEN_ALT = (110367, "bf48a3cbe7f39afdac6ac2822b097b1dd8b25ec7")


def abzeichen_erneuern(ordner):
    """Das alte Abzeichen gegen das neue tauschen, nur wenn dort noch genau
    das mitgelieferte alte liegt. Kostet sonst eine Groessenabfrage.
    True, wenn getauscht wurde."""
    ziel = os.path.join(ordner, ABZEICHEN)
    tmp = ziel + ".tmp"
    try:
        if os.stat(ziel).st_size != ABZEICHEN_ALT[0]:
            return False
        with open(ziel, "rb") as f:
            if hashlib.sha1(f.read()).hexdigest() != ABZEICHEN_ALT[1]:
                return False
        neu = os.path.join(ordner, ABZEICHEN_NEU)
        with open(neu, "rb") as f:
            daten = f.read()
        if daten[:4] != b"ART1":
            return False
        with open(tmp, "wb") as f:
            f.write(daten)
            f.flush()
            os.fsync(f.fileno())
        # Die Uhr des MiSTer steht so frueh noch nicht
        zeit = os.stat(neu).st_mtime
        os.utime(tmp, (zeit, zeit))
        os.replace(tmp, ziel)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def kategorie_name(name):
    """Der heutige Name zu einem gespeicherten Kategorienamen."""
    return ANZEIGE if name == ALTER_NAME else name
