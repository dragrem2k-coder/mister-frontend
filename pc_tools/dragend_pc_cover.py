#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - fehlende Cover selbst holen (Build 416).

NUTZER: "das mit dem Covern find ich immer noch etwas langsam" -
Vorschlag 2 (Komplettlauf in Dragend PC): "machen, aber wer das nicht
nutzt, dann soll es auch weiterhin am MiSTer selbst gehen. Fehlerfrei".

DER PC TUT HIER, WAS mister_boxart.py AUF DEM MISTER TUT - nur schneller:
die Coverliste je libretro-Datenbank holen, jedem Spiel ohne Cover das
passende Bild zuordnen, laden. Dieselbe Quelle (thumbnails.libretro.com,
Rueckfall GitHub), dieselbe Zuordnung - die Funktionen unten von
IGNORE_ROM_BASENAMES bis dedupe_key() sind WORTGLEICHE KOPIEN aus
frontend/mister_boxart.py (tools/test_dragend_pc_cover.py vergleicht sie
Zeile fuer Zeile). So bekommt ein Spiel am PC dasselbe Cover wie mit
"Boxarts nachladen" am MiSTer.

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


def list_covers(db, holen=http_get):
    """(Namen der Cover-Dateien, Quelle) einer libretro-Datenbank - erst
    thumbnails.libretro.com, sonst GitHub. ([], None), wenn beides nicht
    geht."""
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
    for url in ("%s/%s/Named_Boxarts/%s" % (
                    LIBRETRO_BASE, urllib.parse.quote(db),
                    urllib.parse.quote(covername)),
                "%s/%s/master/Named_Boxarts/%s" % (
                    GITHUB_RAW, db.replace(" ", "_"),
                    urllib.parse.quote(covername))):
        try:
            daten = holen(url, timeout=90)
        except Exception:                                # noqa: BLE001
            continue
        if daten and (daten[:8] == b"\x89PNG\r\n\x1a\n"
                      or daten[:3] == b"\xff\xd8\xff"):
            return daten
    return None


# ------------------------------------------------------------- Bild
def als_jpeg(daten):
    """Ein PNG ohne Transparenz als JPEG (Guete 90) - sonst unveraendert.
    Ein JPEG bleibt, wie es ist. Groesser als das PNG wird es nie
    genommen. -> (Bytes, "jpeg"/"png")."""
    if daten[:3] == b"\xff\xd8\xff":
        return daten, "jpeg"
    try:
        from PIL import Image
        with Image.open(io.BytesIO(daten)) as bild:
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
