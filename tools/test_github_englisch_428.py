#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub auf Englisch, Deutsch zum Umschalten, der Installer als eine
Datei (Build 428).

NUTZERWUNSCH: "auf GitHub, wenn man dort die Seite aufruft, alles in
English und man kann auf Deutsch wechseln - viele, die kein Deutsch
koennen, schreckt das im ersten Moment ab" und "das Frontend-Install
einzeln auf GitHub ziehen, so dass die Leute nur das Script haben, es auf
den MiSTer kopieren und sich das Frontend bei Ausfuehrung alles selbst
herunterlaedt und installiert".

GEPRUEFT WIRD:
  1. README.md ist englisch, README_DE.md deutsch; jede verweist oben
     deutlich auf die andere; README_EN.md gibt es nicht mehr und kein
     Verweis zeigt noch darauf.
  2. Ganz oben in beiden: "in drei Schritten installiert" mit dem festen
     Download-Link, und der Sprung zum Installationsabschnitt trifft eine
     echte Ueberschrift.
  3. Der Workflow legt den Download "installer" an bzw. ersetzt die Datei,
     nie als "Latest", nur mit Schreibrecht auf den Inhalt.
  4. Die Installer sind zweisprachig an den wichtigen Stellen und
     verweisen auf die richtige README.
  5. Relative Links auf die READMEs in den Dokumenten gibt es wirklich.

Ausfuehren:
    python3 tools/test_github_englisch_428.py
"""
import os
import re
import subprocess
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lies(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


def slugs(text):
    """Die Anker, die GitHub aus den Ueberschriften macht."""
    raus = set()
    for z in re.findall(r"^#{1,6} (.+)$", text, re.M):
        s = z.strip().lower()
        s = re.sub(r"[^\w\- ]", "", s)
        raus.add(s.replace(" ", "-"))
    return raus


DL = ("https://github.com/dragrem2k-coder/mister-frontend/releases/"
      "download/installer/Frontend_Install.sh")
RAW = ("https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/"
       "main/Scripts/Frontend_Install.sh")

# ---------------------------------------------------------------------
print("Test 1: Englisch zuerst, Deutsch zum Umschalten")
# ---------------------------------------------------------------------
en, de = lies("README.md"), lies("README_DE.md")
kopf_en, kopf_de = en[:1200], de[:1200]
check("README.md ist englisch", "**By Dragrem2K**" in kopf_en
      and "A game browser for the MiSTer FPGA" in kopf_en)
check("README_DE.md ist deutsch", "**Von Dragrem2K**" in kopf_de
      and "Ein Spiele-Browser" in kopf_de)
check("oben der Wechsel zur anderen Sprache",
      "[Deutsche Fassung](README_DE.md)" in kopf_en
      and "[English version](README.md)" in kopf_de)
check("README_EN.md gibt es nicht mehr",
      not os.path.exists(os.path.join(REPO, "README_EN.md")))
alt = []
for wurzel, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
    for n in files:
        if not n.endswith((".md", ".py", ".sh", ".html", ".yml")):
            continue
        rel = os.path.relpath(os.path.join(wurzel, n), REPO)
        # Verlaeufe und dieser Test duerfen den alten Namen nennen
        if rel.startswith(("CHANGELOG", "docs/CHANGELOG_ARCHIV",
                           "tools/README.md")) \
                or rel == "tools/test_github_englisch_428.py":
            continue
        if "README_EN.md" in open(os.path.join(wurzel, n),
                                  encoding="utf-8", errors="replace").read():
            alt.append(rel)
check("kein Verweis mehr auf README_EN.md", alt == [], alt)

# ---------------------------------------------------------------------
print()
print("Test 2: in drei Schritten installiert")
# ---------------------------------------------------------------------
check("EN: ganz oben, mit dem festen Download",
      "**Or in three steps on the MiSTer:**" in en[:2000]
      and DL in en[:2000])
# Seit Build 480 steht der Weg mit dem PC davor
check("EN: davor Dragend PC und seine Anleitung",
      -1 < en.find("releases/tag/pc-v") < en.find("in three steps")
      and "docs/Dragend_with_the_PC_EN.pdf" in en[:2000])
check("DE: ganz oben, mit dem festen Download",
      "**Oder in drei Schritten am MiSTer:**" in de[:2000]
      and DL in de[:2000])
check("DE: davor Dragend PC und seine Anleitung",
      -1 < de.find("releases/tag/pc-v") < de.find("in drei Schritten")
      and "docs/Dragend_mit_dem_PC.pdf" in de[:2000])
check("Sprung zum Abschnitt trifft eine Ueberschrift",
      "install-one-file-one-click" in slugs(en)
      and "(#install-one-file-one-click)" in en
      and "installieren-eine-datei-ein-klick" in slugs(de)
      and "(#installieren-eine-datei-ein-klick)" in de)
check("im Abschnitt: Download und als Ausweich das Repository",
      en.count(DL) >= 2 and RAW in en and de.count(DL) >= 2 and RAW in de)
check("kein Link auf releases/latest (der gehoert Dragend PC)",
      "mister-frontend/releases/latest" not in en + de)

# ---------------------------------------------------------------------
print()
print("Test 3: der Workflow")
# ---------------------------------------------------------------------
wf = lies(".github/workflows/installer.yml")
check("laeuft bei Aenderung des Installers auf main und von Hand",
      "branches: [main]" in wf and '"Scripts/Frontend_Install.sh"' in wf
      and "workflow_dispatch:" in wf)
check("nur Schreibrecht auf den Inhalt", "contents: write" in wf
      and wf.count("permissions:") == 1)
check("Release installer: anlegen oder Datei ersetzen, nie Latest",
      "gh release view installer" in wf
      and "gh release upload installer Scripts/Frontend_Install.sh "
          "--clobber" in wf
      and "gh release create installer Scripts/Frontend_Install.sh" in wf
      and "--latest=false" in wf)
check("prueft vorher Syntax und Zeilenenden", "bash -n Scripts/"
      "Frontend_Install.sh" in wf and "$'\\r'" in wf)
check("der Link passt zum Release-Namen und Dateinamen",
      DL.endswith("/download/installer/Frontend_Install.sh"))

# ---------------------------------------------------------------------
print()
print("Test 4: die Installer")
# ---------------------------------------------------------------------
for rel in ("Scripts/Frontend_Install.sh", "Scripts/Frontend_Install_Remote.sh"):
    q = lies(rel)
    check("%s: Syntax" % rel, subprocess.run(
        ["bash", "-n", os.path.join(REPO, rel)]).returncode == 0)
    check("%s: kein 'README.md, Abschnitt 3' mehr" % rel,
          "Abschnitt 3" not in q)
    check("%s: deutsch auf README_DE.md" % rel, "README_DE.md" in q)
q = lies("Scripts/Frontend_Install.sh")
check("Installer: die wichtigen Zeilen auch englisch", all(s in q for s in (
    "downloads and installs everything by itself",
    "Downloading the current build",
    "ERROR: download failed",
    "=== Installation complete ===",
    "the MiSTer restarts by")))

# ---------------------------------------------------------------------
print()
print("Test 5: Links auf die READMEs")
# ---------------------------------------------------------------------
kaputt = []
for rel in ("VORSCHAU.md", "docs/HANDBUCH.md", "docs/MANUAL_EN.md",
            "docs/MESSUNG.md", "docs/MEASUREMENTS.md", "README.md",
            "README_DE.md"):
    q = lies(rel)
    for ziel in re.findall(r"\]\(((?:\.\./)?README[^)#]*)", q):
        if not os.path.exists(os.path.normpath(os.path.join(
                REPO, os.path.dirname(rel), ziel))):
            kaputt.append((rel, ziel))
check("alle zeigen auf vorhandene Dateien", kaputt == [], kaputt)
check("Handbuch -> deutsche README, Manual -> englische",
      "](../README_DE.md)" in lies("docs/HANDBUCH.md")
      and "](../README.md)" in lies("docs/MANUAL_EN.md"))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
