#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - fehlende Cover selbst holen (Build 416).

NUTZER: "das mit dem Covern find ich immer noch etwas langsam" -
Vorschlag 2 (Komplettlauf in Dragend PC): "machen, aber wer das nicht
nutzt, dann soll es auch weiterhin am MiSTer selbst gehen. Fehlerfrei".

DER PC TUT HIER, WAS mister_boxart.py AUF DEM MISTER TUT - nur schneller:
die Coverliste je libretro-Datenbank holen, jedem Spiel ohne Cover das
passende Bild zuordnen, laden. Dieselben Quellen (Webhost, Libretro,
GitHub), dieselbe Zuordnung - die Funktionen unten von
IGNORE_ROM_BASENAMES bis dedupe_key() und CoverQuellen sind WORTGLEICHE
KOPIEN aus
frontend/mister_boxart.py (tools/test_dragend_pc_cover.py vergleicht sie
Zeile fuer Zeile). So bekommt ein Spiel am PC dasselbe Cover wie mit
"Cover nachladen" am MiSTer.

Was der PC ANDERS macht: ein PNG ohne Transparenz geht als JPEG (Guete
90) auf den MiSTer. Der MiSTer legt beim eigenen Download das PNG UND eine
JPEG-Arbeitskopie ab (mister_boxart.arbeitskopie_schreiben) - und rechnet
ohnehin aus dem JPEG. Hier landet nur das JPEG: weniger Platz auf der
SD-Karte, dasselbe Bild in denselben Massen.

Nur Standardbibliothek plus Pillow (fuer das JPEG) - ohne Oberflaeche.
"""
import difflib
import html
import io
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from collections import Counter

LIBRETRO_BASE = "https://thumbnails.libretro.com"
GITHUB_RAW = "https://raw.githubusercontent.com/libretro-thumbnails"
GITHUB_API = "https://api.github.com/repos/libretro-thumbnails"
UA = {"User-Agent": "Dragend-PC/1.0 "
                    "(+https://github.com/dragrem2k-coder/mister-frontend)"}
JPEG_GUETE = 90
COVER_MAX = 10 * 1024 * 1024

# ---- WORTGLEICH AUS frontend/mister_boxart.py (Anfang) ----
IGNORE_ROM_BASENAMES = {"boot", "boot1", "boot2", "mister-boot", "mister-demo"}

JUNK_TAGS = ("(beta", "(proto", "(demo", "(sample", "(unl)", "[b]",
            "(pirate", "(program", "(test", "(kiosk", "(hack")

_JAPAN_ONLY = re.compile(r"[\(\[]\s*(?:japan|j)\s*[\)\]]", re.I)

def _is_japan_only(name):
    return bool(_JAPAN_ONLY.search(name))

REGION_PRIORITY = ["(usa)", "(world)", "(europe)", "(japan)", "(germany)"]

def region_rank(name):
    low = name.lower()
    for i, tag in enumerate(REGION_PRIORITY):
        if tag in low:
            return i
    return len(REGION_PRIORITY)

BADCHARS = re.compile(r"[&*/:`<>?\\|]")
def sanitize(name): return BADCHARS.sub("_", name)
def norm(name):     return re.sub(r"[^a-z0-9]", "", name.lower())
def strip_tags(name): return re.sub(r"[\(\[][^\)\]]*[\)\]]", "", name).strip()

def build_index(cover_names):
    idx_exact, idx_strip = {}, {}
    for cn in cover_names:
        base = os.path.splitext(cn)[0]
        idx_exact.setdefault(norm(base), []).append(cn)
        idx_strip.setdefault(norm(strip_tags(base)), []).append(cn)
    return idx_exact, idx_strip

def _trigrams(s):
    if len(s) < 3:
        return {s} if s else set()
    return {s[i:i+3] for i in range(len(s) - 2)}

def build_trigram_index(idx_strip):
    tri = {}
    for key in idx_strip:
        for t in _trigrams(key):
            tri.setdefault(t, []).append(key)
    return tri

MATCH_TOPK = 60   # max. Trigramm-Kandidaten, die an difflib weitergereicht werden

def match_rom(rom_base, idx_exact, idx_strip, tri, cutoff=0.90):
    n = norm(sanitize(rom_base))
    hit = idx_exact.get(n)
    if hit:
        return sorted(hit, key=region_rank)[0], "exakt"
    ns = norm(strip_tags(sanitize(rom_base)))
    hit = idx_strip.get(ns)
    if hit:
        return sorted(hit, key=region_rank)[0], "ohne-tags"
    if len(ns) < 3:
        return None, None
    cnt = Counter()
    for t in _trigrams(ns):
        post = tri.get(t)
        if post:
            for key in post:
                cnt[key] += 1
    if not cnt:
        return None, None
    cand = [k for k, _ in cnt.most_common(MATCH_TOPK)]
    close = difflib.get_close_matches(ns, cand, n=1, cutoff=cutoff)
    if close:
        return sorted(idx_strip[close[0]], key=region_rank)[0], "aehnlich"
    return None, None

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
# ---- WORTGLEICH AUS frontend/mister_boxart.py (Ende) ----


def auswahl(fehlend):
    """Aus den Spielen ohne Cover (cover_stand "fehlend") die, fuer die
    der MiSTer selbst laden wuerde - wie mister_boxart.collect_roms():
    ohne Boot-Dateien, Beta/Proto/Hacks und rein japanische Fassungen,
    und je Spiel nur die Fassung mit der besten Region (die anderen
    findet das Frontend ueber den Vergleichsnamen). Ohne Datenbank
    ("db") geht es nicht. -> [eintrag] sortiert nach Name."""
    best = {}
    for e in fehlend or ():
        if not isinstance(e, dict):
            continue
        name, db = e.get("name"), e.get("db")
        if not isinstance(name, str) or not name or not isinstance(db, str) \
                or not db or not isinstance(e.get("pfad"), str):
            continue
        low = name.lower()
        if low in IGNORE_ROM_BASENAMES or any(t in low for t in JUNK_TAGS) \
                or _is_japan_only(name):
            continue
        key = (db, dedupe_key(name))
        rank = region_rank(name)
        alt = best.get(key)
        if alt is None or rank < alt[0]:
            best[key] = (rank, e)
    return sorted((e for _r, e in best.values()),
                  key=lambda e: (e["name"], e["db"]))


# ------------------------------------------------------------- Netz
def http_get(url, timeout=45, oeffnen=None):
    req = urllib.request.Request(url, headers=UA)
    with (oeffnen or urllib.request.urlopen)(req, timeout=timeout) as r:
        return r.read()


# ---- Webhost (Anfang) ----
# Build 484: Libretro fuehrt viele Cover in seiner Liste, liefert sie dann
# aber nicht aus (HTTP 404, gemessen am 30.12.2026: jedes vierte). Deshalb
# gibt es den Webhost von Dragend, seit Build 500 fragt er ihn zuerst, dann
# Libretro, dann GitHub. Dort liegen nur PNG/JPG, je Datenbank ein Ordner. Fuer Arcade und DOS gibt es dort nichts.
COVER_HOST = "http://dennsen86clips.de/boxarts/png/"
COVER_HOST_ORDNER = {
    "Amstrad - CPC": "Amstrad",
    "Atari - 2600": "ATARI2600",
    "Atari - 5200": "ATARI5200",
    "Atari - 7800": "ATARI7800",
    "Atari - Jaguar": "JAGUAR",
    "Atari - Lynx": "Lynx48",
    "Bandai - WonderSwan": "WonderSwan",
    "Bandai - WonderSwan Color": "WonderSwanColor",
    "Coleco - ColecoVision": "Coleco",
    "Commodore - 64": "C64",
    "Commodore - Amiga": "Amiga",
    "Mattel - Intellivision": "Intellivision",
    "NEC - PC Engine - TurboGrafx 16": "TGFX16",
    "NEC - PC Engine CD - TurboGrafx-CD": "TGFX16-CD",
    "Nintendo - Family Computer Disk System": "FDS",
    "Nintendo - Game Boy": "GAMEBOY",
    "Nintendo - Game Boy Advance": "GBA",
    "Nintendo - Game Boy Color": "GBC",
    "Nintendo - Nintendo 64": "N64",
    "Nintendo - Nintendo Entertainment System": "NES",
    "Nintendo - Super Nintendo Entertainment System": "SNES",
    "Nintendo - Virtual Boy": "VB",
    "SNK - Neo Geo": "NEOGEO",
    "SNK - Neo Geo CD": "NEOGEOCD",
    "Sega - 32X": "S32X",
    "Sega - Game Gear": "GameGear",
    "Sega - Master System - Mark III": "SMS",
    "Sega - Mega Drive - Genesis": "GENESIS",
    "Sega - Mega-CD - Sega CD": "MegaCD",
    "Sega - SG-1000": "SG1000",
    "Sega - Saturn": "Saturn",
    "Sony - PlayStation": "PSX",
}


def ist_bild(daten):
    return bool(daten) and (daten[:4] == b"\x89PNG"
                            or daten[:3] == b"\xff\xd8\xff")


class CoverQuellen(object):
    """Ein Cover holen: Webhost (seit Build 500 zuerst), dann Libretro,
    dann GitHub. Es zaehlt nur ein echtes Bild, sonst ist die naechste
    Quelle dran.

    Antwortet der Webhost zweimal hintereinander gar nicht, bleibt er eine
    Minute aussen vor, beim naechsten Mal zwei, dann vier. Sonst wartete
    jedes einzelne Cover auf ihn."""

    HOST_FRIST = 20
    HOST_FEHLER = 2
    HOST_PAUSE = 60.0

    def __init__(self, holen, host_an=True, uhr=time.monotonic):
        self.holen, self.host_an, self.uhr = holen, host_an, uhr
        self.sperre = threading.Lock()          # Zaehler und Pause
        self.listen_sperre = threading.Lock()   # eine Liste nur einmal laden
        self.listen = {}
        self.fehler, self.pause_bis = 0, None
        self.pause = self.HOST_PAUSE
        self.zahl = {"Libretro": 0, "Webhost": 0, "GitHub": 0}

    def _vom_host(self, url):
        """Bytes oder None."""
        with self.sperre:
            if not self.host_an or (self.pause_bis is not None
                                    and self.uhr() < self.pause_bis):
                return None
        try:
            daten = self.holen(url, timeout=self.HOST_FRIST)
        except Exception as e:                           # noqa: BLE001
            # Ein 404 ist eine Antwort, der Webhost lebt
            lebt = bool(getattr(e, "http", None) or getattr(e, "code", None))
            daten = None
        else:
            lebt = True
        with self.sperre:
            if lebt:
                self.fehler, self.pause = 0, self.HOST_PAUSE
            else:
                self.fehler += 1
            if self.fehler >= self.HOST_FEHLER:
                self.fehler = 0
                self.pause_bis = self.uhr() + self.pause
                self.pause *= 2
        return daten

    def host_liste(self, db):
        """{Dateiname: Adresse} einer Datenbank auf dem Webhost, dazu der
        Index fuer match_rom(). Eine Liste, die nicht kam, wird beim
        naechsten Cover noch einmal versucht."""
        ordner = COVER_HOST_ORDNER.get(db)
        if ordner is None:
            return {}, {}, {}
        with self.listen_sperre:
            if db in self.listen:
                return self.listen[db]
            basis = COVER_HOST + urllib.parse.quote(ordner) + "/"
            daten = self._vom_host(basis)
            if daten is None:
                return {}, {}, {}
            dateien = {}
            for h in re.findall(r'href="([^"?/]+\.(?:png|jpe?g))"',
                                daten.decode("utf-8", "replace"), re.I):
                name = html.unescape(urllib.parse.unquote(h))
                if "/" not in name:
                    dateien[name] = basis + urllib.parse.quote(name)
            self.listen[db] = (dateien,) + build_index(dateien)
            return self.listen[db]

    def host_name(self, db, rom):
        """Das passende Cover auf dem Webhost fuer ein Spiel, das Libretro
        nicht kennt, oder None. Nur gleiche Namen, nichts Aehnliches."""
        _dateien, genau, ohne = self.host_liste(db)
        return match_rom(rom, genau, ohne, {})[0]

    def _host(self, db, name):
        dateien, genau, _ohne = self.host_liste(db)
        if name not in dateien:
            name = (genau.get(norm(os.path.splitext(name)[0])) or [None])[0]
        return self._vom_host(dateien[name]) if name else None

    def _libretro(self, db, name):
        return self.holen("%s/%s/Named_Boxarts/%s" % (
            LIBRETRO_BASE, urllib.parse.quote(db),
            urllib.parse.quote(name)), timeout=90)

    def _github(self, db, name):
        """GitHub liefert fuer einen Verweis auf ein anderes Cover nur
        dessen Namen als Text. Dem wird gefolgt."""
        for _ in range(4):
            daten = self.holen("%s/%s/master/Named_Boxarts/%s" % (
                GITHUB_RAW, db.replace(" ", "_"),
                urllib.parse.quote(name)), timeout=90)
            if ist_bild(daten) or not daten or len(daten) > 300:
                return daten
            ziel = daten.decode("utf-8", "replace").strip()
            if ziel.startswith("./"):
                ziel = ziel[2:]
            if "/" in ziel or not ziel.lower().endswith(
                    (".png", ".jpg", ".jpeg")):
                return None
            name = ziel
        return None

    def cover(self, db, name):
        """Die Bytes des Covers oder None."""
        for quelle, hole in (("Webhost", self._host),
                             ("Libretro", self._libretro),
                             ("GitHub", self._github)):
            try:
                daten = hole(db, name)
            except Exception:                            # noqa: BLE001
                continue
            if ist_bild(daten):
                with self.sperre:
                    self.zahl[quelle] += 1
                return daten
        return None
# ---- Webhost (Ende) ----


def list_covers(db, holen=http_get, quellen=None):
    """(Namen der Cover-Dateien, Quelle) einer libretro-Datenbank - erst
    thumbnails.libretro.com, sonst Webhost, sonst GitHub. ([], None), wenn
    nichts davon geht."""
    try:
        data = holen("%s/%s/Named_Boxarts/" % (
            LIBRETRO_BASE, urllib.parse.quote(db))).decode("utf-8",
                                                          "replace")
        names = re.findall(r'href="([^"]+\.png)"', data)
        names = [html.unescape(urllib.parse.unquote(n)) for n in names
                 if not n.startswith("http")]
        if names:
            return names, "thumbnails.libretro.com"
    except Exception:                                    # noqa: BLE001
        pass
    names = list((quellen or CoverQuellen(holen)).host_liste(db)[0])
    if names:
        return names, "Webhost"
    try:
        tree = json.loads(holen("%s/%s/git/trees/master?recursive=1" % (
            GITHUB_API, db.replace(" ", "_"))))
        names = [os.path.basename(e["path"]) for e in tree.get("tree", [])
                 if e["path"].startswith("Named_Boxarts/")
                 and e["path"].endswith(".png")]
        if names:
            return names, "GitHub"
    except Exception:                                    # noqa: BLE001
        pass
    return [], None


def download_cover(db, covername, holen=http_get):
    """Die Bytes des Covers - oder None."""
    return CoverQuellen(holen).cover(db, covername)


# ------------------------------------------------------------- Bild
def als_jpeg(daten):
    """Ein PNG ohne Transparenz als JPEG (Guete 90) - sonst unveraendert.
    Ein JPEG bleibt, wie es ist. Groesser als das PNG wird es nie
    genommen. -> (Bytes, "jpeg"/"png")."""
    if daten[:3] == b"\xff\xd8\xff":
        return daten, "jpeg"
    try:
        import dragend_kern
        with dragend_kern.bild_oeffnen(daten) as bild:
            bild.load()
            if bild.mode in ("RGBA", "LA") or (
                    bild.mode == "P" and "transparency" in bild.info):
                rgba = bild.convert("RGBA")
                if rgba.getextrema()[3][0] < 255:
                    return daten, "png"          # wirklich durchsichtig
                rgb = rgba.convert("RGB")
            else:
                rgb = bild.convert("RGB")
            aus = io.BytesIO()
            rgb.save(aus, "JPEG", quality=JPEG_GUETE, optimize=True)
            jpg = aus.getvalue()
    except Exception:                                    # noqa: BLE001
        return daten, "png"
    if len(jpg) >= len(daten):
        return daten, "png"
    return jpg, "jpeg"
