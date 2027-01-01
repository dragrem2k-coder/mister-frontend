#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regionen und Versionen unter EINEM Titel (Build 360).

NUTZERWUNSCH, mit Foto: in der PSX-Liste stand "Soul Blade" zweimal,
"Soviet Strike" zweimal, "Squaresoft on PlayStation 1998" zweimal -
"wenn ich doppelte ROMs habe, bitte nur eine anzeigen, und falls es
moeglich sein sollte, zwischen den ROM-Versionen waehlen".

DIE GESCHICHTE DAZU steht bei _dedupe_items() in fe/scan.py: dort wurde
frueher beim Einlesen nur EINE Fassung behalten - und die anderen waren
nicht mehr zu erreichen ("mehrere Spielversionen muessen auch im Menue
zur Auswahl stehen, PAL/NTSC"). Seitdem stand jede Fassung als eigene
Zeile da. Beides zusammen geht so:

    * In der Liste steht EIN Eintrag je Titel - der "Vertreter".
    * Alle Fassungen bleiben erreichbar: Kontextmenue -> "Version
      waehlen". Die gewaehlte wird gestartet und gemerkt
      (WAHL_FILE) - beim naechsten Mal steht sie in der Liste.
    * Eingelesen wird weiter ALLES. Gebuendelt wird erst beim
      Aufbereiten der Liste (Frontend._display_items()), Zufalls-Zock,
      Suche ueber alles, Spielzeit und Favoriten sehen jede Fassung.

WAS ZUSAMMENGEHOERT: derselbe Anzeigename (display_name(): alle
Klammer-Zusaetze weg, Disc-Marker bleiben) im selben System. "Soul
Blade (USA)" und "Soul Blade (Europe) (En,Fr,De)" sind ein Titel,
"Final Fantasy VII (Disc 1)" und "(Disc 2)" nicht - die buendelt
schon Build 259 auf eigenem Weg. Hacks und Randomizer bleiben eigene
Eintraege: das sind andere Spiele, keine Fassungen.

WELCHE FASSUNG VORN STEHT: die zuletzt gewaehlte; sonst eine, die
Favorit ist; sonst nach der Region (REGION_PRIORITY in fe/naming.py,
dieselbe Reihenfolge wie beim Cover-Download); bei Gleichstand der
kuerzere, dann der alphabetisch erste Name.

DIE LISTE BLEIBT WO SIE WAR: der Vertreter steht an der Stelle der
ersten Fassung (die Liste ist nach dem vollen Namen sortiert, die
Fassungen eines Titels stehen dort ohnehin beieinander). Wer eine
andere Fassung waehlt, bleibt auf derselben Zeile.
"""
import json
import os
import re
from operator import is_ as _IST

from fe.game_state import kennung
from fe.naming import _region_rank, display_name, namen_stand

WAHL_FILE = "/media/fat/frontend/versionen.json"
# Build 385: die gezaehlten Titel je Kategorie, gemerkt (titelzahl_*()).
TITELZAHL_FILE = "/media/fat/frontend/titelzahl.json"
TITELZAHL_STAND = 1        # erhoehen, wenn sich schluessel() aendert

# Was einen eigenen Eintrag behaelt, auch wenn der Name gleich klingt.
EIGENSTAENDIG = ("hack", "randomizer")

# Mehr als das merkt sich die Datei nicht - sonst waechst sie mit jeder
# Wahl, die man je getroffen hat.
WAHL_MAX = 5000

_stand = [0]
_wahl_cache = [None]


def stand():
    """Ein Zaehler, der mit jeder gespeicherten Wahl steigt - das
    Frontend baut seine Liste neu, wenn er sich aendert."""
    return _stand[0]


# BUILD 379: AUCH DIE ARCADE-SPIELE.
#
# NUTZER: "bitte bei Arcade nur eine Version vom Spiel anzeigen und beim
# Start auch fragen, welche Version man starten will!" Ein Arcade-Spiel
# ist ein Eintrag der Art "core" mit dem Pfad seiner .mra als arg (kein
# Tupel wie bei "game"). Zusammen gehoert, was nach dem Anzeigenamen
# gleich heisst: "Street Fighter II (World 910522)" und "Street Fighter II
# (USA 910522)". Die Fassungen in _Arcade/_alternatives/ kommen bei den
# Spielen der obersten Ebene dazu (siehe buendeln(extra=...)).
ARCADE = "ARCADE"


def pfad(item):
    """Der Pfad eines Eintrags - bei "game" das erste Feld des Tupels,
    bei einem Arcade-Spiel ("core") das arg selbst."""
    arg = item[2]
    if isinstance(arg, (tuple, list)):
        return arg[0] if arg else None
    return arg


# BUILD 444: ARCADE OEFFNEN DAUERTE 1,8 SEKUNDEN (Bench 32, Abschnitt R;
# eine Liste mit 2139 C64-Spielen: 0,1 s). Zu den 1259 Spielen der Liste
# kommen seit Build 379 mehrere tausend Fassungen aus _alternatives, und
# fuer jede lief bei JEDEM Aufbau der Liste dasselbe noch einmal: der
# Anzeigename, zweimal der Rang (bis zu acht Textsuchen) und das Sortieren
# aller Gruppen, von denen man vielleicht eine je ansieht. Jetzt:
#   * Schluessel und Rang haengen nur am Namen - einmal gerechnet, gemerkt;
#   * das Frontend laesst im Leerlauf vorrechnen (gruppen_schritte());
#   * wer zu wem gehoert, gilt weiter, solange dieselben Eintraege kommen -
#     ein Favorit oder eine andere Fassung waehlt nur noch den Vertreter
#     neu (vorher: jedes Mal wieder 1,8 Sekunden).
_schl_arcade = {}
_schl_stand = [None]
_rang_merk = {}
_letzte = [None]


def ist_arcade(item):
    try:
        return (item[1] == "core" and isinstance(item[2], str)
                and item[2].lower().endswith(".mra"))
    except (IndexError, TypeError):
        return False


def schluessel(item):
    """(System, Titel) fuer einen Eintrag, der gebuendelt werden darf -
    sonst None. Spiele mit Pfad und System, und (Build 379)
    Arcade-Spiele."""
    try:
        if ist_arcade(item):
            return _schluessel_arcade(item[0])
        if item[1] != "game":
            return None
        arg = item[2]
        if not isinstance(arg, (tuple, list)) or len(arg) < 3 or not arg[0]:
            return None
        label = item[0]
    except (IndexError, TypeError):
        return None
    klein = str(label).lower()
    if any(w in klein for w in EIGENSTAENDIG):
        return None
    titel = display_name(label).strip().lower()
    if not titel:
        return None
    return (arg[2] or "", titel)


def _schluessel_arcade(label):
    if _schl_stand[0] != namen_stand():
        _schl_arcade.clear()
        _schl_stand[0] = namen_stand()
    try:
        return _schl_arcade[label]
    except KeyError:
        pass
    klein = str(label).lower()
    k = None
    if not any(w in klein for w in EIGENSTAENDIG):
        titel = display_name(label).strip().lower()
        if titel:
            k = (ARCADE, titel)
    _schl_arcade[label] = k
    return k


def wahl_schluessel(k):
    return "%s|%s" % (k[0], k[1])


_ARCADE_REGION = (("world", 0), ("usa", 1), ("us", 1), ("europe", 2),
                  ("euro", 2), ("japan", 3), ("jp", 3))
_KLAMMER = re.compile(r"\(([^)]*)\)")
_REGION_WORT = re.compile(r"\b(?:%s)\b" % "|".join(
    w for w, _r in _ARCADE_REGION))
_REGION_RANG = dict(_ARCADE_REGION)


def _arcade_rang(name):
    """Arcade-Namen tragen die Region IN der Klammer mit Datum
    ("(World 910522)") - REGION_PRIORITY sucht "(world)" und traefe nie.
    Ohne Klammer ist es meist die Hauptfassung aus _Arcade selbst: die
    zuerst."""
    m = _KLAMMER.search(name or "")
    if not m:
        return -1
    # Eine Suche statt sieben; der beste Rang gewinnt.
    return min((_REGION_RANG[w]
                for w in _REGION_WORT.findall(m.group(1).lower())),
               default=4)


def _rang(item):
    arcade = ist_arcade(item)
    k = (arcade, item[0])
    r = _rang_merk.get(k)
    if r is None:
        r = _rang_merk[k] = (
            _arcade_rang(item[0]) if arcade else _region_rank(item[0]),
            len(item[0]), item[0].lower())
    return r


def sortiert(fassungen):
    """Die Fassungen in der Reihenfolge der Auswahl: nach Region, dann
    Name."""
    return sorted(fassungen, key=_rang)


def vertreter(fassungen, gewaehlt=None, favoriten=()):
    """Die Fassung, die in der Liste steht - siehe Kopfkommentar."""
    if gewaehlt:
        for it in fassungen:
            if pfad(it) == gewaehlt:
                return it
    favs = [it for it in fassungen if kennung(it) in favoriten] if favoriten \
        else []
    return min(favs or fassungen, key=_rang)


def buendeln(items, wahl=None, favoriten=(), extra=()):
    """(Liste, Gruppen). Gruppen: {Pfad des Vertreters: [alle Fassungen
    in Auswahlreihenfolge]} - nur fuer Titel mit mehr als einer Fassung.
    Ohne Doppelte kommt `items` selbst zurueck (dasselbe Objekt).

    extra (Build 379): weitere Fassungen, die NICHT selbst in der Liste
    stehen, aber zu einem Titel der Liste gehoeren - die Arcade-Spiele
    aus _Arcade/_alternatives/. Ein extra-Titel ohne Gegenstueck in der
    Liste kommt nicht hinein.

    Build 444: mit extra wird die Gruppierung gemerkt (siehe oben)."""
    wahl = wahl or {}
    schl, gruppen, mehr = _gruppen(items, extra)
    if not mehr:
        return items, {}
    raus = []
    versionen = {}
    erledigt = set()
    for it, k in zip(items, schl):
        if k not in mehr:
            raus.append(it)
            continue
        if k in erledigt:
            continue
        erledigt.add(k)
        geordnet = mehr[k]
        gewaehlt = wahl.get(wahl_schluessel(k)) if wahl else None
        # geordnet[0] ist der mit dem besten Rang - ohne Wahl und ohne
        # Favoriten genau das, was vertreter() liefern wuerde.
        v = vertreter(gruppen[k], gewaehlt, favoriten) \
            if gewaehlt or favoriten else geordnet[0]
        raus.append(v)
        versionen[pfad(v)] = list(geordnet)
    return raus, versionen


def _gruppen(items, extra):
    """(Schluessel je Eintrag, {Schluessel: Fassungen}, {Schluessel:
    Fassungen in Auswahlreihenfolge} - nur Titel mit mehreren). Mit extra
    gemerkt: verglichen werden die Eintraege als Objekte."""
    if extra:
        m = _letzte[0]
        if (m is not None and m[0] == namen_stand()
                and len(m[1]) == len(items) and len(m[2]) == len(extra)
                and all(map(_IST, m[1], items))
                and all(map(_IST, m[2], extra))):
            return m[3]
    erg = None
    for erg in gruppen_schritte(items, extra):
        pass
    return erg


def gruppen_schritte(items, extra, happen=32):
    """Die Rechnung dazu, in Schritten: gibt nach je `happen` Eintraegen
    None her, am Ende das Ergebnis. _gruppen() laeuft in einem Zug
    durch, das Frontend im Leerlauf Stueck fuer Stueck - danach liegt
    das Ergebnis fertig da, und Arcade oeffnet sofort."""
    stand = namen_stand()
    gruppen = {}
    schl = []
    n = 0
    for it in items:
        k = schluessel(it)
        schl.append(k)
        if k is not None:
            gruppen.setdefault(k, []).append(it)
        n += 1
        if not n % happen:
            yield None
    for it in extra or ():
        k = schluessel(it)
        if k is not None and k in gruppen and it not in gruppen[k]:
            gruppen[k].append(it)
        n += 1
        if not n % happen:
            yield None
    mehr = {}
    for k, v in gruppen.items():
        if len(v) > 1:
            mehr[k] = sortiert(v)
            n += len(v)
            if n >= happen:
                n = 0
                yield None
    erg = (schl, gruppen, mehr)
    if extra:
        _letzte[0] = (stand, list(items), list(extra), erg)
    yield erg


def gruppen_ohne(weg):
    """Build 454: geloeschte Pfade aus der gemerkten Gruppierung nehmen,
    statt nach jedem Loeschen alle Arcade-Fassungen neu zu gruppieren.
    False, wenn nichts Passendes gemerkt ist - dann wird neu gerechnet."""
    m = _letzte[0]
    if m is None or m[0] != namen_stand():
        return False
    stand, items, extra, (schl, gruppen, mehr) = m
    try:
        # Bei Arcade ist das arg selbst der Pfad (siehe pfad()).
        paare = [(it, k) for it, k in zip(items, schl) if it[2] not in weg]
        rest_extra = [it for it in extra if it[2] not in weg]
        betroffen = set(schluessel(it) for it in items + extra
                        if it[2] in weg)
    except TypeError:
        return False
    gruppen, mehr = dict(gruppen), dict(mehr)
    for k in betroffen & set(gruppen):
        rest = [it for it in gruppen[k] if pfad(it) not in weg]
        gruppen[k] = rest
        if len(rest) > 1:
            mehr[k] = sortiert(rest)
        else:
            mehr.pop(k, None)
    _letzte[0] = (stand, [it for it, _k in paare], rest_extra,
                  ([k for _it, k in paare], gruppen, mehr))
    return True


def titel_zaehlen(node, luft=None, happen=256):
    """BUILD 381: wieviele TITEL stecken in einem Kategorie-Baum?

    NUTZER: "auf der Hauptseite bei Arcade stehen noch 22876 Eintraege -
    ich glaube, dort werden noch alle mitgezaehlt ... genauso beim C64
    (9212), da sind bestimmt mehrere Versionen von jeweils einem Spiel
    drin."

    Gezaehlt wird ueber den GANZEN Baum: jeder Titel einmal, egal in
    wievielen Fassungen und Ordnern er liegt (_alternatives,
    _Organized, Buchstabenordner). Was sich nicht buendeln laesst
    (Hacks, .rbf, Menuepunkte), zaehlt je Pfad einmal.

    luft (Build 423): wird alle `happen` Eintraege aufgerufen. Gezaehlt
    wird in einem Faden (frontend: _kat_titelzahlen), und bei 42.000
    Spielen hielt er sonst Sekunden lang die GIL - nach jedem Start, an
    dem sich eine Kategorie geaendert hatte, ruckelte das Frontend."""
    schl = set()
    stapel = [node]
    n = 0
    while stapel:
        nd = stapel.pop()
        if not isinstance(nd, dict):
            continue
        for it in nd.get("items", ()):
            n += 1
            if luft is not None and not n % happen:
                luft()
            k = schluessel(it)
            if k is None:
                try:
                    p = pfad(it)
                except (IndexError, TypeError):
                    p = None
                k = ("#", p if isinstance(p, str) and p else id(it))
            schl.add(k)
        stapel.extend(nd.get("folders", {}).values())
    return len(schl)


# ---------------------------------------------------------------------
# DIE TITELZAHL MERKEN (Build 385)
#
# NUTZER: "seit 2-3 Builds, wenn ich aus einem Spiel zurueck ins Frontend
# und auf die Hauptseite gehe, laggt es ganz schoen ... erst steht wieder
# die grosse Anzahl hinter der Kategorie und dann geht sie runter, als
# wenn er es immer wieder neu abfragt anstatt es zu speichern."
#
# Genau so war es: Build 381 merkte sich die Zahlen an den KNOTEN der
# Kategorien (ihre ids). Nach einem Spiel liest das Frontend die Listen
# neu ein - neue Knoten, also zaehlte der Faden alles noch einmal, gut
# eine Sekunde volle Arbeit auf dem MiSTer, und solange standen die
# Dateizahlen da. Jetzt gilt je Kategorie ein Schluessel aus Name,
# System und Zahl der Dateien: aendert sich daran nichts, steht die
# Titelzahl sofort da - auch nach einem Neustart (Datei TITELZAHL_FILE).
# ---------------------------------------------------------------------
def titelzahl_schluessel(name, syskey, dateien):
    return "%s|%s|%d" % (name, syskey, dateien)


def titelzahl_laden(pfad=None):
    """{Schluessel: Titel} - leer bei jedem Fehler oder anderem Stand."""
    try:
        with open(pfad or TITELZAHL_FILE, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("stand") != TITELZAHL_STAND:
            return {}
        return {str(k): int(v) for k, v in d.get("zahlen", {}).items()}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def titelzahl_speichern(merker, pfad=None):
    """Ueber .tmp und os.replace(). False bei einem Fehler."""
    pfad = pfad or TITELZAHL_FILE
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"stand": TITELZAHL_STAND, "zahlen": merker}, f,
                      ensure_ascii=False, sort_keys=True)
        os.replace(tmp, pfad)
        return True
    except (OSError, TypeError, ValueError):
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def wahl_laden(pfad=None):
    """{Schluessel: Pfad} - die gemerkten Fassungen. Leer bei jedem
    Fehler. Gelesen wird nur, wenn sich die Datei geaendert hat."""
    pfad = pfad or WAHL_FILE
    try:
        st = os.stat(pfad)
        merk = (pfad, st.st_mtime_ns, st.st_size)
    except OSError:
        return {}
    c = _wahl_cache[0]
    if c is not None and c[0] == merk:
        return c[1]
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
        if not isinstance(daten, dict):
            daten = {}
        daten = dict((str(k), str(v)) for k, v in daten.items()
                     if isinstance(v, str))
    except (OSError, ValueError):
        daten = {}
    _wahl_cache[0] = (merk, daten)
    return daten


def wahl_speichern(k, item_pfad, pfad=None):
    """Die gewaehlte Fassung merken - ueber eine Zwischendatei, damit nie
    eine halbe Datei liegt. True, wenn es geklappt hat."""
    pfad = pfad or WAHL_FILE
    daten = dict(wahl_laden(pfad))
    s = wahl_schluessel(k)
    daten.pop(s, None)
    daten[s] = item_pfad
    while len(daten) > WAHL_MAX:
        daten.pop(next(iter(daten)))
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(daten, f, ensure_ascii=False, indent=1)
        os.replace(tmp, pfad)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False
    _wahl_cache[0] = None
    _stand[0] += 1
    return True


def beschriftung(fassung, alle):
    """Der Name einer Fassung fuer die Auswahl - der volle Dateiname mit
    allen Zusaetzen. Heissen zwei gleich (dieselbe Datei auf Karte und
    USB), steht der Ordner dahinter."""
    name = fassung[0]
    if sum(1 for f in alle if f[0] == name) > 1:
        ordner = os.path.dirname(str(pfad(fassung)))
        teile = [p for p in ordner.replace("\\", "/").split("/") if p]
        ort = "/".join(teile[1:3]) if len(teile) >= 3 else ordner
        name = "%s  [%s]" % (name, ort)
    return name
