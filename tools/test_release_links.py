#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Links und Bilder fuer ein Release stimmen (Build 410, Version 5.3).

WAS SCHIEFGEGANGEN WAERE. Bis Build 409 zeigten alle Links auf
Dragend PC nach ".../releases/latest". Solange das neueste Release das
von Dragend PC (Tag pc-v1.x) war, ging das gut. Mit dem Release von
Dragend 5.3 waere "latest" aber Dragend selbst - und dort haengt keine
Dragend-PC.exe. Wer im README auf "herunterladen" klickt, haette eine
Seite ohne die Datei gesehen. Deshalb zeigen die Links jetzt auf den
festen Tag (releases/tag/pc-v...), und dieser Test prueft:

  1. Kein Link auf ".../mister-frontend/releases/latest" in den
     Dokumenten (README, Handbuch, Manual, pc_tools/README).
  2. Jeder Dragend-PC-Download-Link zeigt auf releases/tag/pc-v<Zahl>,
     und zwar ueberall auf DENSELBEN Tag (sonst ist einer veraltet).
  3. Jedes Bild, das ein Dokument einbindet, gibt es auch - relativ zum
     Dokument. Das Handbuch liegt in docs/ und band "screenshots/..."
     ein; auf GitHub war das ein leeres Bild (auch das seit Build 410
     behoben, "../screenshots/...").
  4. Im screenshots/-Ordner liegen nur Bilder, die tools/
     screenshots_bauen.py erzeugt (preview_*), keine Reste aus alten
     Versionen.
  5. Der Changelog beginnt mit "Nach v<VERSION>" und darunter dem Block
     "v<VERSION>" - sonst landen neue Eintraege im falschen Abschnitt.
"""
import glob
import os
import re
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)

fails = []


def check(name, ok, extra=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         ("  (%s)" % extra) if extra else ""))
    if not ok:
        fails.append(name + ((" - " + extra) if extra else ""))


def lies(rel):
    with open(os.path.join(_REPO, rel), encoding="utf-8") as f:
        return f.read()


DOKS = ["README_DE.md", "README.md", "docs/HANDBUCH.md",
        "docs/MANUAL_EN.md", "pc_tools/README.md", "docs/RELEASE_v5.5.md"]

print("1. Kein Link auf releases/latest")
for d in DOKS:
    s = lies(d)
    n = len(re.findall(r"mister-frontend/releases/latest", s))
    check("%s ohne releases/latest" % d, n == 0, "%d Stellen" % n)

print("2. Dragend-PC-Links auf einen festen Tag")
tags = set()
for d in DOKS:
    s = lies(d)
    links = []
    for m in re.finditer(r"\[([^\]]*)\]\((https://github\.com/[^)]+)\)", s):
        text, url = m.group(1), m.group(2)
        if "Dragend-PC" in text or "Dragend PC" in text or "/tag/pc-v" in url:
            links.append(url)
    check("%s hat einen Dragend-PC-Link" % d, bool(links))
    for url in links:
        m = re.search(r"/releases/tag/(pc-v\d+(?:\.\d+)*)$", url)
        check("%s: %s" % (d, url), bool(m), "kein fester pc-v-Tag")
        # ein veroeffentlichter Release-Text behaelt den Tag von damals
        if m and "RELEASE_" not in d:
            tags.add(m.group(1))
check("alle Dragend-PC-Links auf demselben Tag", len(tags) == 1,
      ", ".join(sorted(tags)))

print("3. Eingebundene Bilder gibt es")
fehlend = []
for d in (DOKS + ["VORSCHAU.md", "docs/notizen/VORSCHAU.md"]):
    if not os.path.exists(os.path.join(_REPO, d)):
        continue
    s = lies(d)
    basis = os.path.dirname(os.path.join(_REPO, d))
    for m in re.findall(r'(?:src="|!\[[^\]]*\]\()([^")\s]+)', s):
        if m.startswith(("http", "data:")):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(basis, m))):
            fehlend.append("%s -> %s" % (d, m))
check("keine fehlenden Bilder", not fehlend, "; ".join(fehlend[:5]))

print("4. screenshots/ nur mit erzeugten Bildern")
fremd = [os.path.basename(p)
         for p in glob.glob(os.path.join(_REPO, "screenshots", "*"))
         if not re.match(r"preview_[a-z0-9_]+\.png$",
                         os.path.basename(p))]
check("keine alten Bilder in screenshots/", not fremd, ", ".join(fremd))
readme = lies("README.md")
for n in ("preview_16_town_tafel.png", "preview_17_town_fenster.png",
          "preview_18_weihnachten.png"):
    check("README zeigt %s" % n, "screenshots/" + n in readme)
    check("%s liegt in screenshots/" % n,
          os.path.exists(os.path.join(_REPO, "screenshots", n)))

print("5. Changelog-Abschnitte passen zur Version")
ver = lies("VERSION").strip()
for d, nach in (("CHANGELOG.md", "Nach v"), ("CHANGELOG_EN.md", "After v")):
    koepfe = re.findall(r"^## (.+)$", lies(d), re.M)
    check("%s: erster Abschnitt %s%s" % (d, nach, ver),
          bool(koepfe) and koepfe[0].startswith(nach + ver + " "),
          koepfe[0] if koepfe else "")
    check("%s: zweiter Abschnitt v%s" % (d, ver),
          len(koepfe) > 1 and koepfe[1].startswith("v" + ver + " "),
          koepfe[1] if len(koepfe) > 1 else "")

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden")
