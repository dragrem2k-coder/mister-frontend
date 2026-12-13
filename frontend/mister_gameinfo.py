#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mister_gameinfo.py - Spiele-Metadaten-Downloader, laeuft AUF DEM MISTER
========================================================================
v1.3
Keine Abhaengigkeiten - nur Python-Standardbibliothek.

Versionshistorie:
  v1.3 - (Build 415) Abrufe ueber fe/netzabruf.py: nur IPv4 (der MiSTer
         kann kein IPv6 - daher "Errno 97 Address family not supported",
         das den echten Fehler verdeckte), der echte Grund in Worten
         (DNS, Werbeblocker, abgewiesen, Zertifikat), Rueckfall auf curl.
         Ist GitHub nicht erreichbar, steht das EINMAL da, und der Rest
         kommt aus dem Zwischenspeicher. "Gibt es nicht" (HTTP 404, etwa
         keine Entwickler-Daten fuer ein System) ist kein Fehler mehr.
  v1.2 - (Build 414) Dazu Entwickler, Publisher und Spielreihe aus
         derselben libretro-Datenbank (metadat/developer, publisher,
         franchise). Bisher kam der Entwickler nur aus einer gamelist.xml
         oder der fremden gameinfo.tsv - Filter, "Aehnliche Spiele" und
         das Retro-Quiz hatten deshalb oft keinen. Ausserdem: alles wird
         ueber eine .tmp-Datei geschrieben (eine volle SD-Karte hinterliess
         sonst halbe Dateien), und eine abgeschnittene Datenbank im
         Zwischenspeicher wird neu geholt statt fuer immer benutzt.
  v1.1 - collect_roms() ohne Tiefenbegrenzung (vorher max. 2 Ordner-
         ebenen "wie im Frontend") - beliebig tief sortierte ROM-
         Ordner werden jetzt vollstaendig durchsucht. Neu:
         IGNORE_ROM_BASENAMES ueberspringt bekannte Boot-/Test-/Demo-
         Dateien (boot.rom, boot1.rom, boot2.rom, mister-boot.*,
         mister-demo.*), die manche MiSTer-Verteilungen direkt in die
         ROM-Ordner legen und die sonst faelschlich gegen die
         libretro-Datenbank gematcht wuerden.
  v1.0 - Erste Version.

Holt Genre, Erscheinungsjahr, Spieleranzahl, Entwickler, Publisher und
Spielreihe aus der libretro-Datenbank
(github.com/libretro/libretro-database), gleicht sie mit deinen ROMs ab
und schreibt die meta/<System>.json-Dateien, die das Frontend im
Info-Panel anzeigt.

Aufruf (SSH oder ueber die Scripts-Kategorie des Frontends):
  python3 /media/fat/frontend/mister_gameinfo.py            # alle Systeme
  python3 /media/fat/frontend/mister_gameinfo.py SNES NES   # nur bestimmte
  python3 /media/fat/frontend/mister_gameinfo.py --refresh  # DB neu laden

Die Datenbank-Dateien werden unter /media/fat/frontend/cache/
zwischengespeichert; ohne --refresh werden sie wiederverwendet.
Der Lauf ist schnell (reine Textverarbeitung, keine Bilder).
"""

import re, difflib, json, os, ssl, sys, time
import urllib.request, urllib.parse, urllib.error

GAMES_BASES = (["/media/fat/games"]
               + ["/media/usb%d/games" % i for i in range(6)]
               + ["/media/usb%d" % i for i in range(6)])
META_BASE  = "/media/fat/frontend/meta"
CACHE_BASE = "/media/fat/frontend/cache"

# Bekannte Boot-/Test-/Demo-Dateien, die manche MiSTer-Verteilungen
# direkt in die ROM-Ordner legen (fuer den Hardware-Selbsttest). Haben
# zufaellig die richtige Endung und wuerden sonst versucht werden, wie
# ein echtes Spiel gegen die libretro-Datenbank zu matchen. Identisch
# zur gleichnamigen Konstante im Frontend (frontend.py).
IGNORE_ROM_BASENAMES = {"boot", "boot1", "boot2", "mister-boot", "mister-demo"}

# Tags, die ein ROM als Beta/Prototyp/Demo/Hack/defekten Dump o.ae.
# kennzeichnen - werden beim Einsammeln uebersprungen, spart Zeit fuer
# Dateien, die im Frontend ohnehin ausgefiltert werden (identisch zur
# gleichnamigen Konstante in frontend.py).
JUNK_TAGS = ("(beta", "(proto", "(demo", "(sample", "(unl)", "[b]",
            "(pirate", "(program", "(test", "(kiosk", "(hack")

# Rein japanische ROMs ausblenden (identisch zur gleichnamigen Logik
# in frontend.py) - Mehrfach-Region-Tags wie "(Japan, USA)" bleiben
# erhalten, da diese Version auch USA/Europa abdeckt.
_JAPAN_ONLY = re.compile(r"[\(\[]\s*(?:japan|j)\s*[\)\]]", re.I)

def _is_japan_only(name):
    return bool(_JAPAN_ONLY.search(name))

# syskey: (ROM-Ordner, ROM-Endungen, libretro-DB-Name)
# GAMEBOY und GBC teilen sich den Ordner "GAMEBOY", werden aber ueber die
# Endung getrennt (.gb vs .gbc). syskeys identisch zu Frontend/boxart.
# ---------------------------------------------------------------------------
# SYSTEMTABELLE - kommt seit Build 79 aus fe/systems.py
# ---------------------------------------------------------------------------
# Hier stand bis Build 78 eine EIGENE, von Hand gepflegte Liste - eine
# von dreien mit demselben Inhalt. Genau daran ist Virtual Boy
# gescheitert: das System kam ins Frontend, die Tabellen wurden
# uebersehen, und der Download lief brav durch, ohne es zu
# beruecksichtigen. Kein Fehler, nur keine Daten.
#
# Format hier: {syskey: (Ordnerliste, {Endung: Datenbankname})} - die
# Endung entscheidet ueber die Datenbank, weil ein Core mehrere Systeme
# spielen kann (Master System / Game Gear).
try:
    _hier = os.path.dirname(os.path.abspath(__file__))
    if _hier not in sys.path:
        sys.path.insert(0, _hier)
    from fe.systems import download_systeme as _download_systeme
    SYSTEMS = _download_systeme()
except Exception as _e:                              # noqa: BLE001
    print("FEHLER: Systemliste (fe/systems.py) nicht lesbar: %s" % _e)
    print("Dieses Skript gehoert in denselben Ordner wie frontend.py "
          "und der Unterordner fe/.")
    SYSTEMS = {}

DB_RAW = ("https://raw.githubusercontent.com/libretro/"
          "libretro-database/master/metadat")
DB_KINDS = ["genre", "releaseyear", "maxusers",
            # v1.2 (Build 414)
            "developer", "publisher", "franchise"]
# Welche Datenbank in welches Feld von meta/<System>.json geht.
# "developer" liest das Frontend ueber fe/filter.entwickler_von().
DB_FELDER = (("genre", "genre"), ("releaseyear", "year"),
             ("maxusers", "players"), ("developer", "developer"),
             ("publisher", "publisher"), ("franchise", "franchise"))
UA = {"User-Agent": "MiSTer-Frontend-Gameinfo/1.0"}

# ---------------------------------------------------------------------------
# HTTP - seit v1.3 ueber fe/netzabruf.py (IPv4, Grund, curl)
# ---------------------------------------------------------------------------
try:
    import fe.netzabruf as NA
except Exception:                                    # noqa: BLE001
    NA = None

_ssl_ctx = None
# v1.3: kommt GitHub gar nicht durch, steht hier der Grund - danach wird
# nur noch der Zwischenspeicher benutzt (statt hunderter gleicher Zeilen)
NETZ_WEG = [None]


def http_get(url, timeout=60):
    if NA is not None:
        return NA.holen(url, timeout=timeout, kopf=UA)
    global _ssl_ctx
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout,
                                    context=_ssl_ctx) as r:
            return r.read()
    except ssl.SSLError:
        if _ssl_ctx is None:
            print("  (SSL-Pruefung nicht moeglich - fahre unverifiziert fort)")
            _ssl_ctx = ssl._create_unverified_context()
            return http_get(url, timeout)
        raise

# ---------------------------------------------------------------------------
# DAT-Dateien holen und parsen
# ---------------------------------------------------------------------------

def dat_vollstaendig(text):
    """Sieht eine DAT-Datei ganz aus? Kopf da, letzter Block zu. Eine
    abgeschnittene (volle SD-Karte, abgebrochener Download) faellt
    durch - sie wuerde sonst ohne --refresh fuer immer benutzt."""
    t = (text or "").rstrip()
    return "clrmamepro" in t[:400] and t.endswith(")")


def schreiben(pfad, text):
    """Ueber eine .tmp-Datei: entweder die ganze neue Datei oder die alte
    bleibt. -> True/False (False z. B. bei voller Karte)."""
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, pfad)
        return True
    except OSError as e:
        try:
            os.remove(tmp)
        except OSError:
            pass
        print("  NICHT GESCHRIEBEN: %s (%s) - ist die SD-Karte voll?"
              % (pfad, e.strerror or e))
        return False


def fetch_dat(sysname, kind, refresh):
    try:
        os.makedirs(CACHE_BASE, exist_ok=True)
    except OSError:
        pass
    cache = os.path.join(CACHE_BASE, "%s_%s.dat"
                         % (re.sub(r"\W+", "_", sysname), kind))
    if os.path.exists(cache) and not refresh:
        try:
            alt = open(cache, "r", errors="replace").read()
        except OSError:
            alt = ""
        if dat_vollstaendig(alt):
            return alt
        print("  %s: Zwischenspeicher unvollstaendig - neu holen" % kind)
    if NETZ_WEG[0]:
        return ""
    url = "%s/%s/%s.dat" % (DB_RAW, kind, urllib.parse.quote(sysname))
    try:
        data = http_get(url).decode("utf-8", "replace")
    except Exception as e:
        if getattr(e, "http", None) == 404 or (
                isinstance(e, urllib.error.HTTPError) and e.code == 404):
            return ""                 # gibt es fuer dieses System nicht
        if getattr(e, "http", None) is None and not isinstance(
                e, urllib.error.HTTPError):
            NETZ_WEG[0] = str(e)
            print("  GitHub nicht erreichbar: %s" % e)
            print("  -> ab hier nur noch der Zwischenspeicher. Netz pruefen "
                  "und spaeter noch einmal starten.")
            return ""
        print("  %s: nicht abrufbar (%s)" % (kind, e))
        return ""
    if dat_vollstaendig(data):
        schreiben(cache, data)
    return data

_FIELD_RE = {
    "genre":       re.compile(r'genre\s+"([^"]*)"'),
    "releaseyear": re.compile(r'releaseyear\s+"([^"]*)"'),
    "maxusers":    re.compile(r'users\s+(\d+)'),
    # v1.2: am Zeilenanfang, damit "developer" nicht in einem anderen
    # Wort gefunden wird
    "developer":   re.compile(r'(?m)^\s*developer\s+"([^"]*)"'),
    "publisher":   re.compile(r'(?m)^\s*publisher\s+"([^"]*)"'),
    "franchise":   re.compile(r'(?m)^\s*franchise\s+"([^"]*)"'),
}
_COMMENT_RE = re.compile(r'comment\s+"([^"]*)"')

def parse_dat(text, kind):
    """DAT -> {Spielname: Wert}"""
    out = {}
    field_re = _FIELD_RE[kind]
    for block in text.split("game ("):
        cm = _COMMENT_RE.search(block)
        fm = field_re.search(block)
        if cm and fm and fm.group(1).strip():
            out.setdefault(cm.group(1), fm.group(1).strip())
    return out

# ---------------------------------------------------------------------------
# Namens-Matching (identisch zum Boxart-Skript)
# ---------------------------------------------------------------------------

def norm(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())

def strip_tags(name):
    return re.sub(r"[\(\[][^\)\]]*[\)\]]", "", name).strip()

_ARTICLE_RE = re.compile(r"^(.*),\s+(the|a|an)$", re.I)
def _canon_article(name):
    """No-Intro-Artikel am Ende ('Zelda, The') nach vorne ziehen, damit es
    zur DB-Schreibweise passt - und umgekehrt (beide Seiten gleich)."""
    m = _ARTICLE_RE.match(name.strip())
    return "%s %s" % (m.group(2), m.group(1)) if m else name

def norm2(name):
    """BUGFIX (uebernommen aus separat vorbereitetem Vorschlag, siehe
    CHANGES_v4.2_FIXES.md - Nutzerwunsch: kuratierte Liste blendete
    katalogisierte Spiele faelschlich aus): staerkere Normalisierung
    als norm()/strip_tags() - Region-Tags weg, Artikel kanonisiert
    ('Zelda, The' <-> 'The Zelda'), '&' -> 'and'. Faengt Namens-
    konventions-Unterschiede zwischen ROM-Satz und libretro-DB ab
    (v.a. Artikel-Stellung und '&' vs 'and'), OHNE Fuzzy-Falschtreffer -
    bleibt eine EXAKTE Match-Stufe, nur auf staerker normalisierten
    Namen."""
    t = _canon_article(strip_tags(name)).replace("&", " and ")
    return re.sub(r"[^a-z0-9]", "", t.lower())

# BUGFIX (siehe fe/naming.py bzw. mister_boxart.py fuer die
# ausfuehrliche Begruendung - dieselbe Korrektur, damit alle drei
# Stellen weiterhin konsistent dieselbe Region bevorzugen).
REGION_PRIORITY = ["(usa)", "(world)", "(europe)", "(japan)", "(germany)"]

def region_rank(name):
    low = name.lower()
    for i, tag in enumerate(REGION_PRIORITY):
        if tag in low:
            return i
    return len(REGION_PRIORITY)

def build_index(names):
    idx_exact = {}
    idx_strip = {}
    idx_norm2 = {}
    buckets = {}
    for n in names:
        idx_exact.setdefault(norm(n), []).append(n)
        ns = norm(strip_tags(n))
        idx_strip.setdefault(ns, []).append(n)
        idx_norm2.setdefault(norm2(n), []).append(n)
        if ns:
            buckets.setdefault(ns[0], []).append(ns)
    return idx_exact, idx_strip, idx_norm2, buckets

def match_name(rom_base, idx_exact, idx_strip, idx_norm2, buckets):
    n = norm(rom_base)
    if n in idx_exact:
        return sorted(idx_exact[n], key=region_rank)[0]
    ns = norm(strip_tags(rom_base))
    if ns in idx_strip:
        return sorted(idx_strip[ns], key=region_rank)[0]
    n2 = norm2(rom_base)
    if n2 in idx_norm2:
        return sorted(idx_norm2[n2], key=region_rank)[0]
    if not ns:
        return None
    # Aehnlichkeitssuche nur im kleinen Kandidatenkreis:
    # gleicher Anfangsbuchstabe, Laenge +/- 3 Zeichen
    cands = [c for c in buckets.get(ns[0], ())
             if abs(len(c) - len(ns)) <= 3]
    close = difflib.get_close_matches(ns, cands, n=1, cutoff=0.92)
    if close:
        return sorted(idx_strip[close[0]], key=region_rank)[0]
    return None

# ---------------------------------------------------------------------------

# Datentraeger-Marker (Disc 1/2, CD 2, Side B ...) duerfen beim Dedupe
# NICHT wie ein Regions-Tag behandelt werden - sonst bekaeme nur Disc 1
# ein Cover/Metadaten und Disc 2+ ginge leer aus.
_DISC = re.compile(r"[\(\[]\s*(?:disc|disk|cd|side|part|tape|track)\s*"
                   r"[0-9a-z]+\s*[\)\]]", re.I)

def dedupe_key(name):
    """Kanonischer Schluessel: ohne Klammer-Zusaetze, aber MIT
    Disc-/CD-Marker, damit mehrteilige Spiele getrennt bleiben."""
    key = norm(strip_tags(name))
    m = _DISC.search(name)
    if m:
        key += " " + re.sub(r"\s+", "", m.group(0).lower())
    return key

def collect_roms(folders, exts):
    """Seit v1.1: OHNE Tiefenbegrenzung (vorher max. 2 Ordnerebenen,
    "wie im Frontend") - eigene Ordnerstruktur/Sortierung (beliebig
    tief) bleibt so erhalten. Bekannte Boot-/Testdateien (siehe
    IGNORE_ROM_BASENAMES) werden anhand des Dateinamens uebersprungen,
    damit sie nicht versehentlich gegen die libretro-Datenbank
    gematcht werden.

    Seit v1.2 zusaetzlich: bekannte Beta/Proto/Demo/Hack/Bad-Dump-Tags
    (JUNK_TAGS) werden uebersprungen, und Mehrfach-Regionen desselben
    Spiels werden zu EINER Kopie zusammengefasst (beste Region gewinnt,
    region_rank) - identisch zur Dedupe-Logik im Frontend
    (frontend.py)."""
    raw = []
    seen_roots = set()
    for base in GAMES_BASES:
        if not os.path.isdir(base):
            continue
        for folder in folders:
            root = os.path.join(base, folder)
            real = os.path.realpath(root)
            if not os.path.isdir(root) or real in seen_roots:
                continue
            seen_roots.add(real)
            for dirpath, dirnames, files in os.walk(root):
                dirnames[:] = [d for d in dirnames
                               if not d.startswith(".")]
                for fn in files:
                    b, ext = os.path.splitext(fn)
                    if b.lower() in IGNORE_ROM_BASENAMES:
                        continue
                    low = b.lower()
                    if any(tag in low for tag in JUNK_TAGS):
                        continue
                    if _is_japan_only(b):
                        continue
                    if ext.lower() in exts:
                        raw.append(b)
    best = {}
    for name in raw:
        key = dedupe_key(name)
        rank = region_rank(name)
        cur = best.get(key)
        if cur is None or rank < cur[0]:
            best[key] = (rank, name)
    return sorted(name for _rank, name in best.values())

def main():
    if NA is not None:
        NA.nur_ipv4()
    args = sys.argv[1:]
    refresh = "--refresh" in args
    only = set(a for a in args if not a.startswith("--")) or None

    os.makedirs(META_BASE, exist_ok=True)
    total = with_meta = 0
    fehlgeschlagen = []
    t0 = time.time()
    for syskey, (folders, ext_db_map) in SYSTEMS.items():
        if only and syskey not in only:
            continue
        roms = collect_roms(folders, set(ext_db_map))
        if not roms:
            continue
        print("== %s: %d ROMs" % (syskey, len(roms)), flush=True)

        db = {}       # Spielname -> {genre, year, players, developer, ...}
        # Ein Core kann Spiele MEHRERER Systeme abspielen, und die
        # liegen bei libretro in getrennten Datenbanken - beim
        # Master-System-Core zum Beispiel zusaetzlich Game Gear (.gg).
        # Deshalb alle Datenbanken dieses Systems einlesen und
        # zusammenfuehren, statt nur einer.
        for datenbank in sorted(set(ext_db_map.values())):
            for kind, out_key in DB_FELDER:
                text = fetch_dat(datenbank, kind, refresh)
                parsed = parse_dat(text, kind)
                for name, val in parsed.items():
                    db.setdefault(name, {})[out_key] = val
        if not db:
            print("  keine Datenbank verfuegbar")
            continue
        print("  Datenbank: %d Spiele" % len(db), flush=True)

        idx_exact, idx_strip, idx_norm2, buckets = build_index(db.keys())

        meta = {}
        for nr, rom in enumerate(roms, 1):
            total += 1
            if nr % 200 == 0:
                print("  ... %d/%d verarbeitet (%d Treffer)"
                      % (nr, len(roms), len(meta)), flush=True)
            hit = match_name(rom, idx_exact, idx_strip, idx_norm2, buckets)
            if hit:
                m = dict(db[hit])
                # "2 Spieler" lesbarer machen: users=1 -> "1", users=2 -> "1-2"
                if m.get("players") and m["players"].isdigit():
                    p = int(m["players"])
                    m["players"] = "1" if p <= 1 else "1-%d" % p
                meta[rom] = m
                with_meta += 1
        out = os.path.join(META_BASE, syskey + ".json")
        if schreiben(out, json.dumps(meta)):
            mit_entw = sum(1 for m in meta.values() if m.get("developer"))
            print("  %d/%d mit Infos (%d mit Entwickler) -> %s"
                  % (len(meta), len(roms), mit_entw, out))
        else:
            fehlgeschlagen.append(syskey)

    print("\nFertig nach %.1f min: %d ROMs, %d mit Infos"
          % ((time.time() - t0) / 60, total, with_meta))
    if NETZ_WEG[0]:
        print("ACHTUNG: GitHub war nicht erreichbar (%s) - neue Daten "
              "fehlen, vorhandene sind geblieben." % NETZ_WEG[0])
    if fehlgeschlagen:
        print("ACHTUNG: nicht gespeichert (SD-Karte voll?): %s - die alten "
              "Daten bleiben. Platz schaffen und noch einmal starten."
              % ", ".join(fehlgeschlagen))
    print("Hinweis: Frontend neu starten bzw. Kategorie wechseln,")
    print("damit die neuen Infos geladen werden.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAbgebrochen.")
