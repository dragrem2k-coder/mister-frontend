#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aehnliche Spiele - ohne Netz (Build 412).

NUTZER (zu den Vorschlaegen aus dem Vergleich mit Degauss 1.3.0, das
dafuer eine KI fragt): "1,2 und 5 machen wir" - Nummer 2 war
"Aehnliche Spiele ohne Netz aus Genre, Jahr und Entwickler".

WOHER DIE AEHNLICHKEIT KOMMT. Aus denselben Spieledaten wie der
Listenfilter (fe/filter.py): Genre, Erscheinungsjahr, Entwickler und
Spielerzahl. Nichts davon kostet einen Kartenzugriff, alles liegt nach
dem ersten Blick in ein System im Speicher. Punkte:

    gleiche Gattung (Genre hinter dem letzten "/")   3
      ... und dasselbe volle Genre                   +1
    derselbe Entwickler                              2
    hoechstens 2 Jahre auseinander                   2
    hoechstens 5 Jahre auseinander                   1
    beide fuer mehrere Spieler                       0,5

Gezeigt wird ab PUNKTE_MIN - also mindestens dieselbe Gattung, oder
Entwickler und Jahr zusammen. Bei Gleichstand zuerst, was man selbst
gut bewertet hat, dann nach Namen.

DASSELBE SPIEL ist nicht "aehnlich": andere Regionen und Fassungen des
Ausgangsspiels fallen weg, und von mehreren Fassungen eines Treffers
bleibt die erste (gleicher bereinigter Titel wie bei den gemeinsamen
Wertungen, fe/town_wertung.titel_norm).

Reine Rechnerei: kein Zeichnen, keine Datei.
"""
from fe import filter as FILTER
from fe.town_wertung import titel_norm

PUNKTE_MIN = 3.0
ANZAHL = 20


def merkmale(meta):
    """Das, was verglichen wird - aus einem Metadaten-Dict."""
    meta = meta or {}
    roh = str(meta.get("genre") or "").strip()
    return {"gattung": FILTER.genre_kurz(roh) or "",
            "genre": roh.lower(),
            "jahr": FILTER.jahr_zahl(meta.get("year")) or 0,
            "entwickler": (FILTER.entwickler_von(meta) or "").lower(),
            "spieler": FILTER.spieler_max(meta.get("players")) or 0}


def brauchbar(m):
    """Taugt ein Spiel als Ausgangspunkt? Ohne Gattung und ohne
    Entwickler gibt es nichts, woran man Aehnlichkeit festmachen kann."""
    return bool(m["gattung"] or m["entwickler"])


def punkte(a, b):
    """Wie aehnlich sind zwei Spiele (Merkmale aus merkmale())?"""
    p = 0.0
    if a["gattung"] and a["gattung"] == b["gattung"]:
        p += 3
        if a["genre"] and a["genre"] == b["genre"]:
            p += 1
    if a["entwickler"] and a["entwickler"] == b["entwickler"]:
        p += 2
    if a["jahr"] and b["jahr"]:
        d = abs(a["jahr"] - b["jahr"])
        if d <= 2:
            p += 2
        elif d <= 5:
            p += 1
    if a["spieler"] >= 2 and b["spieler"] >= 2:
        p += 0.5
    return p


def aehnliche(ziel_label, ziel_meta, kandidaten, meta_fn, wertung_fn=None,
              anzahl=ANZAHL):
    """Die aehnlichsten Eintraege, bester zuerst.

    kandidaten: (label, kind, arg)-Eintraege (nur kind "game" zaehlt);
    meta_fn(label) -> Metadaten; wertung_fn(label) -> eigene Wertung
    in Prozent oder None. -> [Eintrag, ...]"""
    ziel = merkmale(ziel_meta)
    if not brauchbar(ziel):
        return []
    ziel_titel = titel_norm(ziel_label)
    beste = {}
    for e in kandidaten:
        try:
            label, kind = e[0], e[1]
        except (IndexError, TypeError):
            continue
        if kind != "game" or not label:
            continue
        titel = titel_norm(label)
        if titel == ziel_titel:
            continue                      # dasselbe Spiel (andere Fassung)
        p = punkte(ziel, merkmale(meta_fn(label)))
        if p < PUNKTE_MIN:
            continue
        w = (wertung_fn(label) if wertung_fn else None) or 0
        rang = (-p, -w, str(label).lower())
        alt = beste.get(titel)
        if alt is None or rang < alt[0]:
            beste[titel] = (rang, e)
    return [e for _r, e in sorted(beste.values(),
                                  key=lambda z: z[0])][:anzahl]
