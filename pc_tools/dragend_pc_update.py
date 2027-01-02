#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - gibt es etwas Neueres? (Dragend PC 1.6)

Zwei Fragen an GitHub, einmal je Programmstart und nur lesend:
  * ein neueres Dragend PC (Release mit dem Tag pc-vX.Y und fertiger EXE),
  * ein neuerer Build von Dragend als der auf dem MiSTer - dieselbe Datei,
    die auch Dragend selbst dafuer fragt (fe/update_check.py).

Geladen oder installiert wird hier nichts. Ohne Internet kommt einfach kein
Hinweis. Abschalten: Haken unter "Einrichten".
"""
import json
import re
import sys
import urllib.request

_REPO = "dragrem2k-coder/mister-frontend"
RELEASES_URL = ("https://api.github.com/repos/%s/releases?per_page=30"
                % _REPO)
BUILD_URL = ("https://raw.githubusercontent.com/%s/main/frontend/"
             "LATEST_BUILD.json" % _REPO)
SEITE = "https://github.com/%s/releases/tag/pc-v%%s" % _REPO
UA = {"User-Agent": "Dragend-PC/1.0 (+https://github.com/%s)" % _REPO}
# 2.9: die Linux-Fassung ist ein eigenes Paket im selben Release
EXE = "Dragend-PC.exe" if sys.platform == "win32" else \
    "Dragend-PC-Linux.tar.gz"
MAX = 2 * 1024 * 1024


def version(text):
    """"1.10" -> (1, 10); alles andere -> None"""
    m = re.fullmatch(r"(\d{1,4})\.(\d{1,4})", str(text or ""))
    return (int(m.group(1)), int(m.group(2))) if m else None


def neueste_pc(releases):
    """Die hoechste Fassung mit fertiger EXE als Text - oder None. Direkt
    nach dem Tag gibt es das Release schon, die EXE aber noch nicht."""
    beste = None
    for r in releases if isinstance(releases, list) else ():
        if not isinstance(r, dict) or r.get("draft") or r.get("prerelease"):
            continue
        tag = str(r.get("tag_name") or "")
        v = version(tag[4:]) if tag.startswith("pc-v") else None
        if v and any(isinstance(a, dict) and a.get("name") == EXE
                     for a in r.get("assets") or ()):
            beste = max(beste or v, v)
    return "%d.%d" % beste if beste else None


def ist_neuer(neu, alt):
    a, b = version(neu), version(alt)
    return bool(a and b and a > b)


def _json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                timeout=10) as r:
        return json.loads(r.read(MAX).decode("utf-8"))


def fragen(eigene, holen=_json):
    """{"pc": "1.7" oder None, "build": Nummer oder 0} - nie ein Fehler."""
    pc, build = None, 0
    try:
        n = neueste_pc(holen(RELEASES_URL))
        pc = n if ist_neuer(n, eigene) else None
    except Exception:                                    # noqa: BLE001
        pass
    try:
        build = int(str(holen(BUILD_URL)["build_id"]).rsplit("-", 1)[-1])
    except Exception:                                    # noqa: BLE001
        pass
    return {"pc": pc, "build": build}
