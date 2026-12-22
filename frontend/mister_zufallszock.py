"""mister_zufallszock.py - die gespielt-Liste des "Zufalls-Zock".

Was gezogen werden kann, kommt aus der Spieleliste des Frontends
(_attract_games_pool() in frontend.py). Hier steht nur, was schon dran
war: eine JSON-Datei (ZUFALLSZOCK_PLAYED_FILE), und der Vergleich der
Titel - "Zelda, The (USA)" und "The Zelda" sind dasselbe Spiel.

BUILD 443: bis dahin stand hier zusaetzlich ein eigener Katalog aller
ROMs (mit CSV-Anreicherung, Alias-Tabelle und Platten-Cache) samt
Ziehung. Seit das Roulette aus der Spieleliste zieht, hat ihn niemand
mehr gerufen."""

import json
import os
import re
import time
import unicodedata

def _default_log(msg):
    try:
        print(msg)
    except Exception:
        pass

LOG = _default_log

def configure(log=None):
    """EINMAL vom Frontend beim Start aufrufen. log: seine LOG-Funktion."""
    global LOG
    if log is not None:
        LOG = log
    alte_dateien_umziehen()


# BUILD 340: die Dateien hiessen bis Build 339 anders (Nutzerwunsch: der
# alte Name soll nirgends mehr auftauchen). Bewusst zusammengesetzt -
# gebraucht wird der alte Name nur noch, um vorhandene Dateien einmal
# umzubenennen. Die gespielt-Liste ist Nutzerdaten und darf dabei nicht
# verloren gehen.
_ALTER_PRAEFIX = "".join(("w", "o", "t", "_"))


def alte_dateien_umziehen(ordner=None):
    """Alte Dateien einmal auf die neuen Namen umbenennen. Liefert die
    Liste der umgezogenen (alt, neu). Gibt es die neue Datei schon,
    bleibt die alte unberuehrt liegen - nichts wird ueberschrieben."""
    ordner = ordner or os.path.dirname(ZUFALLSZOCK_PLAYED_FILE)
    # Build 443: den Katalog-Cache liest niemand mehr - er lag noch auf
    # der Karte. Dragend hat ihn selbst angelegt.
    for rest in (KATALOG_REST, KATALOG_REST.replace(
            "zufallszock_", _ALTER_PRAEFIX, 1)):
        try:
            os.remove(os.path.join(ordner, rest))
        except OSError:
            pass
    paare = []
    for neu in (ZUFALLSZOCK_PLAYED_FILE, ZUFALLSZOCK_CSV_FILE,
                ZUFALLSZOCK_ALIASES_FILE):
        name = os.path.basename(neu).replace("zufallszock_", _ALTER_PRAEFIX, 1)
        alt = os.path.join(ordner, name)
        ziel = os.path.join(ordner, os.path.basename(neu))
        if not os.path.exists(alt) or os.path.exists(ziel):
            continue
        try:
            os.rename(alt, ziel)
            paare.append((alt, ziel))
            LOG("Zufalls-Zock: %s -> %s umbenannt" % (alt, ziel))
        except OSError as e:
            LOG("Zufalls-Zock: Umbenennen von %s fehlgeschlagen: %s" % (alt, e))
    return paare


# ============================================================================
# Dateipfade + Konfiguration
# ============================================================================
ZUFALLSZOCK_PLAYED_FILE = "/media/fat/frontend/zufallszock_played.json"          # gespielt-DB (Wahrheit)
KATALOG_REST = "zufallszock_catalog_cache.json"
# Nur noch zum Umbenennen (siehe oben) - gelesen werden beide nicht mehr
ZUFALLSZOCK_CSV_FILE = "/media/fat/frontend/zufallszock_games.csv"
ZUFALLSZOCK_ALIASES_FILE = "/media/fat/frontend/zufallszock_aliases.json"

ZUFALLSZOCK_TAG_PATTERN = re.compile(r"[\(\[][^\)\]]*[\)\]]")
ZUFALLSZOCK_ALL_ARTICLES = ["Das", "Die", "Der", "The"]


# ============================================================================
# Titel-Normalisierung (fuer den Vergleich)
# ============================================================================
def _zufallszock_strip_accents(s):
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))

def zufallszock_normalize_title(raw):
    """Bringt CSV-Anzeigename oder ROM-Dateiname auf eine vergleichbare
    Form (fuer Dedup + gespielt-Abgleich): Klammer-Tags weg, Artikel-
    Inversion aufgeloest ("X, The" -> "The X"), Satzzeichen/Mehrfach-
    Leerzeichen normalisiert, Kleinschreibung, keine Akzente, fuehrender
    Artikel entfernt. NUR fuer den Vergleich - nicht fuer die Anzeige."""
    s = raw.strip()
    s = ZUFALLSZOCK_TAG_PATTERN.sub("", s)
    s = s.strip()
    m = re.match(r"^(.*),\s*(Das|Die|Der|The)$", s, flags=re.IGNORECASE)
    if m:
        s = "%s %s" % (m.group(2), m.group(1))
    s = _zufallszock_strip_accents(s)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    for art in ZUFALLSZOCK_ALL_ARTICLES:
        prefix = art.lower() + " "
        if s.startswith(prefix):
            s = s[len(prefix):]
            break
    return s


# ============================================================================
# gespielt-Datenbank (JSON) - die einzige Wahrheit ueber "schon gespielt"
# ============================================================================
def zufallszock_load_played():
    """Laedt die gespielt-DB. Liefert (played_set, raw_list):
      played_set = Menge {(system, norm_title)} zum schnellen Ausschluss,
      raw_list   = Original-Eintraege (Dicts) zum Zurueckschreiben.
    Fehlt/defekt die Datei, sind beide leer -> Roulette bietet alles an."""
    try:
        with open(ZUFALLSZOCK_PLAYED_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return set(), []
    raw = data.get("played", []) if isinstance(data, dict) else []
    if not isinstance(raw, list):
        return set(), []
    played = set()
    clean = []
    for e in raw:
        if not isinstance(e, dict):
            continue
        system = (e.get("system") or "").strip()
        title = (e.get("title") or "").strip()
        norm = (e.get("norm") or "").strip() or zufallszock_normalize_title(title)
        if not system or not norm:
            continue
        played.add((system, norm))
        clean.append(e)
    return played, clean

def zufallszock_save_played(raw_list):
    """Schreibt die gespielt-DB atomar (indent=2, damit sie von Hand lesbar/
    editierbar bleibt). Fehler werden nur geloggt, nie geworfen."""
    data = {"version": 1, "played": raw_list}
    try:
        tmp = ZUFALLSZOCK_PLAYED_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ZUFALLSZOCK_PLAYED_FILE)
        return True
    except OSError as e:
        LOG("Zufalls-Zock: gespielt-DB schreiben fehlgeschlagen: %s" % e)
        return False

def zufallszock_mark_played(system, title, rom=None, ra_id=None):
    """Traegt ein Spiel in die gespielt-DB ein, damit es nicht mehr im
    Roulette auftaucht. Idempotent (kein Doppel-Eintrag), atomarer Write,
    Fehler werden nur geloggt - ein DB-Problem darf den Spielstart nicht
    stoeren. rom/ra_id sind optional (nur zur Dokumentation im Eintrag)."""
    system = (system or "").strip()
    title = (title or "").strip()
    if not system or not title:
        return
    norm = zufallszock_normalize_title(title)
    played, raw = zufallszock_load_played()
    if (system, norm) in played:
        return
    entry = {"system": system, "title": title, "norm": norm,
             "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if rom:
        entry["rom"] = rom
    if ra_id:
        entry["ra_id"] = ra_id
    raw.append(entry)
    if zufallszock_save_played(raw):
        LOG("Zufalls-Zock: '%s' (%s) als gespielt markiert" % (title, system))
