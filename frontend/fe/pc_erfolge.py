#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RetroAchievements fuer Dragend PC (Build 480).

NUTZER: "eigener Reiter im PC-Programm, wo man die komplette Ansicht hat:
Spiele, die man mit RA gespielt hat, welche Erfolge, welche nicht, mit
Icons, die wir ja sowieso schon haben".

  uebersicht()   Profil und alle Spiele, je Softcore und Hardcore
  spiel()        die Erfolge eines Spiels, geschafft und offen
  symbol()       ein Icon aus dem Ordner, den Dragend ohnehin fuellt

Der Zugang bleibt hier: Der PC bekommt nie Schluessel, nur die Ergebnisse.
Gemerkt wird nur im Speicher. Die Dateien von fe/retroachievements.py liest
dieses Modul und schreibt sie nie, denn an ihnen erkennt Dragend, was in
einer Sitzung dazugekommen ist.
"""
import os
import re
import threading
import time

from fe import retroachievements as RA
from fe.art import BADGE_DIR

RA_ZULETZT_URL = ("https://retroachievements.org/API/"
                  "API_GetUserRecentlyPlayedGames.php")
FRISCH = 300                     # so lange (s) gilt ein Stand als neu
SYMBOL = re.compile(r"[A-Za-z0-9]{1,16}")
SYMBOL_MAX = 512 * 1024

_sperre = threading.Lock()
_alle = {}                       # {"uhr", "daten"}
_spiele = {}                     # Nummer -> (uhr, zeilen)


def _zahl(wert):
    try:
        return int(wert or 0)
    except (TypeError, ValueError):
        return 0


def _zeit(wert):
    """'2026-12-27T22:43:46+00:00' -> '2026-12-27 22:43:46' (UTC)."""
    return str(wert or "")[:19].replace("T", " ")


def _eintrag(e, sc, hc, hoechstens, zeit):
    nr = _zahl(e.get("GameID"))
    titel = str(e.get("Title") or "")
    if not nr or not titel or hoechstens <= 0:
        return None
    return {"nr": nr, "titel": titel, "system": str(
        e.get("ConsoleName") or ""), "sc": min(sc, hoechstens),
        "hc": min(hc, hoechstens), "max": hoechstens, "zeit": zeit,
        "bild": str(e.get("ImageIcon") or ""),
        "art": RA.ra_auszeichnung_art(e.get("HighestAwardKind"),
                                      hoechstens, sc, hc) or ""}


def zusammen(fortschritt, zuletzt):
    """Aus beiden Listen von RA eine: alles mit Erfolgen, dazu die zuletzt
    gespielten Spiele ohne einen. Neueste zuerst."""
    raus = {}
    for e in fortschritt or ():
        if isinstance(e, dict):
            x = _eintrag(e, _zahl(e.get("NumAwarded")),
                         _zahl(e.get("NumAwardedHardcore")),
                         _zahl(e.get("MaxPossible")),
                         _zeit(e.get("MostRecentAwardedDate")))
            if x:
                raus[x["nr"]] = x
    for e in zuletzt or ():
        if not isinstance(e, dict):
            continue
        zeit = _zeit(e.get("LastPlayed"))
        da = raus.get(_zahl(e.get("GameID")))
        if da:
            da["zeit"] = max(da["zeit"], zeit)
            continue
        x = _eintrag(e, _zahl(e.get("NumAchieved")),
                     _zahl(e.get("NumAchievedHardcore")),
                     _zahl(e.get("NumPossibleAchievements")), zeit)
        if x:
            raus[x["nr"]] = x
    return sorted(raus.values(), key=lambda x: x["zeit"], reverse=True)


def _zugang():
    name, schluessel = RA.load_ra_config()
    if name is None:
        return None, None, "zugang"
    if not RA.ra_toggle_enabled():
        return None, None, "aus"
    return name, schluessel, ""


def uebersicht(neu=False):
    name, schluessel, grund = _zugang()
    if grund:
        return {"an": False, "grund": grund}
    with _sperre:
        da = _alle.get("daten")
        if da and not neu and time.monotonic() - _alle["uhr"] < FRISCH:
            return da
        roh = RA.ra_fortschritt_roh(name, schluessel, 8.0)
        if roh is None:
            if da:
                return dict(da, alt=True)
            raise ValueError("RA antwortet nicht")
        zuletzt = RA._ra_json(RA_ZULETZT_URL, {
            "u": name, "y": schluessel, "c": 50, "o": 0}, 8.0)
        profil = RA.fetch_ra_profil(name, schluessel) or {}
        daten = {"an": True, "spiele": zusammen(
            roh, zuletzt if isinstance(zuletzt, list) else ()),
            "profil": {k: profil.get(k) for k in (
                "punkte", "softcore", "rang", "seit")}}
        _alle.update(uhr=time.monotonic(), daten=daten)
        return daten


def _zeilen(liste):
    return [list(z) for z in RA._normalize_achievements_list(liste) or ()]


def spiel(nr, neu=False):
    """{"erfolge": [[Titel, Text, Punkte, Icon, frei, Datum, Hardcore]],
    "alt": ...}. Ohne "neu" kommt sofort, was Dragend schon weiss."""
    if _zugang()[2]:
        raise ValueError("RA ist aus")
    if nr <= 0:
        raise ValueError("Angaben ungueltig")
    with _sperre:
        uhr, da = _spiele.get(nr, (None, None))
    if da is not None and not neu:
        return {"erfolge": da, "alt": time.monotonic() - uhr > FRISCH}
    if not neu:
        e = RA._load_ra_achievements_cache().get(str(nr))
        if isinstance(e, dict) and e.get("data"):
            return {"erfolge": _zeilen(e["data"]), "alt": True}
    roh = RA.fetch_ra_game_achievements(nr, timeout=8.0)
    if roh is None:
        raise ValueError("RA antwortet nicht")
    da = _zeilen(roh)
    with _sperre:
        _spiele[nr] = (time.monotonic(), da)
    return {"erfolge": da, "alt": False}


def symbol(name):
    """Die PNG-Bytes, wenn der MiSTer das Icon schon hat, sonst None. Was
    fehlt, holt der PC selbst: Der Ordner hier waechst dadurch nicht."""
    if not SYMBOL.fullmatch(name or ""):
        raise ValueError("Angaben ungueltig")
    try:
        with open(os.path.join(BADGE_DIR, name + ".png"), "rb") as f:
            daten = f.read(SYMBOL_MAX)
    except OSError:
        return None
    return daten if daten.startswith(b"\x89PNG") else None
