#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Layout-Pakete: fertige Zusammenstellungen zum Aussuchen (Build 491).

Ein Paket setzt vier Dinge, die es auch einzeln im Systemmenue gibt:
Farbschema, Ansicht der Hauptseite, Ansicht der Spielelisten, Feinheiten.
Hintergrundbild, Schrift, Reihenfolge und Musik gehoeren dem Nutzer und
bleiben.

Wer sich selbst etwas eingestellt hat, verliert es nicht: Vor dem ersten
Paket wird es gemerkt und steht danach als "Mein bisheriges" in der Liste.
Angewendet wird in frontend.py (pakete_bildschirm()).
"""
import json
import os

import fe.atomar as ATOMAR
from fe.settings import (ANSICHTEN, ANSICHTEN_HAUPT, ANSICHTEN_HAUPT_NUR_HD,
                         ANSICHTEN_NUR_HD)

EIGENES_FILE = "/media/fat/frontend/aussehen_bisher.json"
EIGENES = "bisher"

# Name -> Farbschema, Hauptseite, Spielelisten, Feinheiten. Die Texte
# stehen als paket_<Name> in fe/translations.py.
PAKETE = (
    ("klassisch", ("dark", "liste", "liste", True)),
    ("kacheln", ("nacht", "kachelwand", "raster", True)),
    ("kino", ("kino", "karussell", "coverflow", True)),
    ("spielhalle", ("neon", "kachelwand", "galerie", True)),
    ("papier", ("papier", "dashboard", "galerie", True)),
    ("handheld", ("green", "raster", "raster", True)),
    ("terminal", ("bernstein", "liste", "liste", False)),
)
# Was eine Roehre stattdessen bekommt
ERSATZ = {"kachelwand": "raster", "dashboard": "galerie",
          "karussell": "galerie", "coverflow": "galerie"}


def fuer_schirm(stand, hd):
    """Derselbe Stand mit Ansichten, die es auf diesem Schirm gibt."""
    if hd:
        return stand
    thema, haupt, liste, fein = stand
    return (thema,
            ERSATZ[haupt] if haupt in ANSICHTEN_HAUPT_NUR_HD else haupt,
            ERSATZ[liste] if liste in ANSICHTEN_NUR_HD else liste, fein)


def welches(stand):
    """Der Name des Pakets, das genau so aussieht - auf HDMI oder auf der
    Roehre. Sonst None."""
    for name, p in PAKETE:
        if stand in (p, fuer_schirm(p, False)):
            return name
    return None


def eigenes_lesen(themen):
    """Das gemerkte Aussehen oder None. themen: was es an Farben gibt."""
    try:
        with open(EIGENES_FILE, encoding="utf-8") as f:
            d = json.load(f)
        stand = (d["thema"], d["haupt"], d["liste"], d["fein"] is True)
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if stand[0] not in themen or stand[1] not in ANSICHTEN_HAUPT \
            or stand[2] not in ANSICHTEN:
        return None
    return stand


def eigenes_merken(stand):
    """Vor einem Paket: das Aussehen merken, wenn es selbst eingestellt
    ist. True, wenn es auf der Karte steht oder nicht noetig war."""
    if welches(stand):
        return True
    try:
        with ATOMAR.datei(EIGENES_FILE) as f:
            json.dump(dict(zip(("thema", "haupt", "liste", "fein"), stand)),
                      f)
        return True
    except OSError:
        return False


def auswahl(stand, themen):
    """[(Name, Stand)] fuer die Anprobe: erst das eigene Aussehen (das von
    jetzt oder das gemerkte), dann die Pakete."""
    eigen = None if welches(stand) else stand
    eigen = eigen or eigenes_lesen(themen)
    return ([(EIGENES, eigen)] if eigen else []) + list(PAKETE)
