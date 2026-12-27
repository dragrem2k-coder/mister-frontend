# -*- coding: utf-8 -*-
"""Eigene Tasten und Einstellungen fuer ein einzelnes Spiel (Build 469).

NUTZERWUNSCH, und seit Jahren einer der ganzen MiSTer-Gemeinde: ein Spiel
soll andere Tasten, einen anderen Filter oder andere Core-Optionen haben
als alle uebrigen desselben Cores.

WIE ES GEHT: MiSTer merkt sich Tasten und Einstellungen unter dem Namen
des Cores. In der Startdatei (MGL) darf ein anderer Name stehen,
<setname same_dir="1">. Dann gelten eigene Einstellungen und eigene
Tasten, waehrend Spieleordner, Spielstaende, Savestates und Cheats beim
Core bleiben. Am Geraet geprueft (27.12.2026, Super Mario World): mit
eigenem Namen wird derselbe Spielstand geoeffnet, und RetroAchievements
laedt denselben Erfolgssatz - dafuer muss der Name mit "RA_" beginnen,
sonst startet MiSTer das RA-Programm nicht ([RA_*] in der MiSTer.ini).

BEIM ERSTEN START uebernimmt Dragend die Einstellungen, die der Core
gerade hat (uebernehmen()): kopiert werden Dateien aus config/, und nur
auf Namen, die es noch nicht gibt. DIE TASTEN NICHT: config/inputs/*.map
gehoert MiSTer und wird von Dragend nie geschrieben. Wer fuer den Core
eigene Tasten festgelegt hat, legt sie fuer dieses Spiel einmal neu fest.

WAS NICHT GEHT: Arcade (dort trennt MiSTer die Spiele schon selbst),
Amiga und ao486 (eigene Startwege und eigene Einstellungsdateien) und
Netplay-Cores (beide Seiten sollen dieselben Einstellungen haben).

DER SCHLUESSEL ist der Pfad ab "games/", ohne "(Disc 2)": Ein Umzug von
der Karte auf USB aendert nichts, und mehrere Discs sind ein Spiel.

AUSSCHALTEN loescht nichts. Wer wieder einschaltet, findet alles vor.
"""
import hashlib
import json
import os
import re

from fe.naming import disc_basis

DATEI = "/media/fat/frontend/eigene_einstellungen.json"
CONFIG = "/media/fat/config"
MAX_NAME = 31                  # core_name[32] in MiSTers user_io.cpp
NICHT = ("minimig", "ao486", "atarist")
# rbf-Name -> Name, den der Core sich selbst gibt; nur, wo beide mehr als
# Gross/Klein und Sonderzeichen trennt (MiSTer-Doku, "Core Names").
ANDERS = {"turbografx16": "tgfx16", "adventurevision": "avision",
          "colecovision": "coleco", "gnw": "gamewatch"}
_ENDE = re.compile(
    r"^(.+?)((?:_v\d+)?\.cfg|_(?:scaler\w*|gamma|shmask|afilter|volume)\.cfg"
    r"|_gun_cal_\w+\.cfg|\.[fs]\w)$", re.I)
_RECENT = re.compile(r"_recent_\w+\.cfg$", re.I)
_DATUM = re.compile(r"_\d{8}.*$")


def _log(text):
    try:
        from fe.log import LOG
        LOG(text)
    except Exception:                                    # noqa: BLE001
        pass


def _norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


def _core(rbf):
    """"_Console/SNES_20260823" -> "SNES"."""
    return _DATUM.sub("", os.path.basename(str(rbf or "")))


# --- die Liste ---------------------------------------------------------

def laden(pfad=None):
    """{Schluessel: {"titel": ..., "system": ...}} - eine kaputte Datei
    heisst "keine", nicht "Absturz"."""
    try:
        with open(pfad or DATEI, "r", encoding="utf-8") as fh:
            daten = json.load(fh)
    except (OSError, ValueError):
        return {}
    if not isinstance(daten, dict):
        return {}
    return {str(k): v for k, v in daten.items() if isinstance(v, dict)}


def _speichern(daten, pfad=None):
    ziel = pfad or DATEI
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    tmp = ziel + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(daten, fh, indent=1, sort_keys=True, ensure_ascii=False)
    os.replace(tmp, ziel)


def schluessel(rom):
    p = str(rom or "").replace("\\", "/")
    i = p.lower().rfind("/games/")
    if i >= 0:
        p = p[i + 7:]
    ordner, datei = os.path.split(p)
    stamm, endung = os.path.splitext(datei)
    return (ordner + "/" + disc_basis(stamm) + endung).lower()


def an(rom, pfad=None):
    return bool(rom) and schluessel(rom) in laden(pfad)


def setzen(rom, ein, titel="", system="", pfad=None):
    daten = laden(pfad)
    if ein:
        daten[schluessel(rom)] = {"titel": str(titel or ""),
                                  "system": str(system or "")}
    else:
        daten.pop(schluessel(rom), None)
    _speichern(daten, pfad)


def beenden(schl, pfad=None):
    """Fuer die Uebersicht: dort gibt es nur den Schluessel, das Spiel
    selbst ist vielleicht laengst weg."""
    daten = laden(pfad)
    if daten.pop(schl, None) is not None:
        _speichern(daten, pfad)


def liste(pfad=None):
    """[(Schluessel, System, Titel)], nach System und Titel."""
    return sorted(((k, str(v.get("system") or ""),
                    str(v.get("titel") or "") or os.path.basename(k))
                   for k, v in laden(pfad).items()),
                  key=lambda e: (e[1].lower(), e[2].lower()))


# --- der Start ---------------------------------------------------------

def moeglich(rom, rbf, ftype):
    """Kann dieses Spiel eigene Einstellungen haben?"""
    if not rom or ftype not in ("f", "s"):
        return False
    kopf = _core(rbf).lower()
    if not kopf or kopf in NICHT or "netplay" in str(rbf).lower():
        return False
    # ein Band startet ueber ein umgewandeltes Programm (fe/computer.py)
    return not (kopf == "c64" and str(rom).lower().endswith(".t64"))


def name_fuer(rom, basis):
    """Der eigene Name: "SNES" -> "SNES_SuperMarioWorldUSA_1a2b".

    Er haengt nur am Spiel und am Core, nicht an der Liste. Geht die
    verloren, findet das Spiel seine Einstellungen nach dem Einschalten
    trotzdem wieder. Nur Buchstaben und Ziffern: MiSTer reicht den Namen
    als Formatvorlage weiter, ein "%" darin waere gefaehrlich."""
    schl = schluessel(rom)
    titel = re.sub(r"[^A-Za-z0-9]", "", disc_basis(
        os.path.splitext(os.path.basename(str(rom).replace("\\", "/")))[0]))
    kurz = hashlib.md5(schl.encode("utf-8")).hexdigest()[:4]
    kopf = re.sub(r"[^A-Za-z0-9_-]", "", basis)[:18]
    platz = MAX_NAME - len(kopf) - 2 - len(kurz)
    return "%s_%s_%s" % (kopf, titel[:platz] or "x", kurz)


def _dateien(name, config=None):
    """Die Einstellungsdateien eines Namens: [(Datei, Endstueck)]. Keine
    "zuletzt geladen"-Listen und nichts aus inputs/."""
    ziel = _norm(name)
    try:
        alle = os.listdir(config or CONFIG)
    except OSError:
        return []
    treffer = []
    for f in sorted(alle):
        if _RECENT.search(f):
            continue
        m = _ENDE.match(f)
        if m and _norm(m.group(1)) == ziel:
            treffer.append((f, m.group(2)))
    return treffer


def uebernehmen(quelle, neu, config=None):
    """Die Einstellungen des Cores unter dem neuen Namen ablegen - nur,
    wenn es dort noch gar nichts gibt. Liefert die Zahl der Dateien."""
    ordner = config or CONFIG
    if _dateien(neu, ordner):
        return 0
    n = 0
    for datei, ende in _dateien(quelle, ordner):
        ziel = os.path.join(ordner, neu + ende)
        if os.path.exists(ziel):
            continue
        with open(os.path.join(ordner, datei), "rb") as fh:
            inhalt = fh.read()
        with open(ziel + ".tmp", "wb") as fh:
            fh.write(inhalt)
        os.replace(ziel + ".tmp", ziel)
        n += 1
    return n


def setname_fuer(rom, rbf, ftype, setname=None, merken=True, pfad=None,
                 config=None):
    """Der Setname fuer die Startdatei - der uebergebene, wenn fuer dieses
    Spiel nichts eingestellt ist.

    merken=False (Vorfuehrung, Attract-Modus): Dort wird versprochen,
    nichts zu schreiben. Sind die Einstellungen noch nicht uebernommen,
    startet das Spiel deshalb wie jedes andere."""
    if not moeglich(rom, rbf, ftype) or not an(rom, pfad):
        return setname
    kopf = _core(rbf)
    basis = setname or kopf
    quelle = setname or ANDERS.get(_norm(kopf), kopf)
    neu = name_fuer(rom, basis)
    if merken:
        n = uebernehmen(quelle, neu, config)
        _log("Eigene Einstellungen: %s als %s%s" % (
            os.path.basename(str(rom)), neu,
            " (%d Dateien von %s uebernommen)" % (n, quelle) if n else ""))
    elif _dateien(quelle, config) and not _dateien(neu, config):
        return setname
    return neu
