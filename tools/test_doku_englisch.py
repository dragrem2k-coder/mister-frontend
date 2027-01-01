#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Jede PDF-Anleitung gibt es auf Deutsch und auf Englisch, und beide
passen zusammen.

GEPRUEFT WIRD:
  1. Zu jeder PDF in docs/ gibt es das Gegenstueck; beide READMEs verlinken
     alle.
  2. Das erklaerte Systemmenue: jeder Eintrag uebersetzt, die HTML-Datei
     aktuell, jeder Name in der PDF.
  3. Die Funktionsliste: aktuell, jeder Eintrag des englischen Menues steht
     darin.
  4. Town- und Server-Anleitungen: gleicher Aufbau wie die deutsche, dieselben
     Befehle, alle Bilder da.
  5. Die Geheimcode-Hinweise nennen je Code die richtige Laenge.
     Seit Build 480 in beiden Sprachen.
  6. Nirgends deutsche Anfuehrungszeichen, ausser in Zitaten.
  7. Die Anleitung fuer den PC und die fuer OBS passen zu ihrer Quelle
     (tools/pc_anleitung_erzeugen.py), alle Bilder sind da (Build 480).

Ausfuehren:
    python3 tools/test_doku_englisch.py
"""
import os
import re
import shutil
import subprocess
import sys
from collections import Counter

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
_DOCS = os.path.join(_REPO, "docs")
sys.path.insert(0, _HIER)
import liste_erzeugen as L                               # noqa: E402
import liste_erzeugen_en as LE                           # noqa: E402
import pc_anleitung_erzeugen as PA                       # noqa: E402
import pdf_en_erzeugen as PE                             # noqa: E402
import system_erklaert as SE                             # noqa: E402
import system_erklaert_en as SEE                         # noqa: E402
import system_pdf_erzeugen as SP                         # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lies(*teile):
    with open(os.path.join(_REPO, *teile), encoding="utf-8") as f:
        return f.read()


def pdftext(name):
    if not shutil.which("pdftotext"):
        return None
    r = subprocess.run(["pdftotext", os.path.join(_DOCS, name), "-"],
                       capture_output=True, text=True)
    return " ".join(r.stdout.split())


PAARE = {
    "Dragend_Kurzanleitung": "Dragend_Quick_Guide_EN",
    "Dragend_mit_dem_PC": "Dragend_with_the_PC_EN",
    "Dragend_OBS_Einrichtung_DE": "Dragend_OBS_Setup_EN",
    "Dragend_System_erklaert": "Dragend_System_explained_EN",
    "Dragend_Funktionsliste": "Dragend_Feature_List_EN",
    "Dragend_Town_Mitspieler": "Dragend_Town_Players_EN",
    "Dragend_Town_Einrichtung": "Dragend_Town_Setup_EN",
    "Dragend_Netplay_Mitspieler": "Dragend_Netplay_Players_EN",
    "Dragend_Server_Linux": "Dragend_Server_Linux_EN",
    "Einrichtung_SNES_Tracker_SMW_Hacks": "SNES_Tracker_SMW_Hacks_Setup_EN",
    "Geheimcodes_Hinweise": "Secret_Codes_Hints_EN",
}

print("Test 1: alle Anleitungen in zwei Sprachen")
da = {n[:-4] for n in os.listdir(_DOCS) if n.endswith(".pdf")}
check("jede PDF hat ihr Gegenstueck", da == set(PAARE) | set(PAARE.values()),
      sorted(da ^ (set(PAARE) | set(PAARE.values()))))
for readme in ("README.md", "README_DE.md"):
    q = lies(readme)
    ohne = [n for n in sorted(da) if "(docs/%s.pdf)" % n not in q]
    check("%s verlinkt alle" % readme, not ohne, ohne)

print()
print("Test 2: das Systemmenue")
try:
    gruppen = SEE.gruppen()
    check("jeder Eintrag uebersetzt", True,
          sum(len(g[3]) for g in gruppen))
except (KeyError, ValueError) as e:
    gruppen = []
    check("jeder Eintrag uebersetzt", False, repr(e))
eintraege = [x for g in gruppen for x in g[3]]
lang = [x["titel"] for x in eintraege
        if len(x["titel"]) > 48 or not 30 <= len(x["text"]) <= 450
        or not x["text"].endswith((".", ")"))]
check("Namen und Texte in brauchbarer Laenge", eintraege and not lang, lang)
check("jeder Name nur einmal",
      len({x["titel"] for x in eintraege}) == len(eintraege))
gleich = [x["titel"] for x, d in zip(
    eintraege, (e for _s, _n, e in SE.alle_eintraege()))
    if x["text"] == d["text"]]
check("kein Text ist noch deutsch", not gleich, gleich)
if gruppen:
    check("docs/Dragend_System_explained_EN.html ist aktuell",
          SP.html_bauen(SP.En) == lies("docs",
                                       "Dragend_System_explained_EN.html"),
          "python3 tools/system_pdf_erzeugen.py --pdf")
t = pdftext("Dragend_System_explained_EN.pdf")
if t is not None:
    ohne = [x["titel"] for x in eintraege
            if " ".join(x["titel"].split()) not in t]
    check("jeder Name steht in der PDF", not ohne, ohne[:5])
    check("Seitenzahlen auf Englisch", re.search(r"Page 1 / \d+", t))

print()
print("Test 3: die Funktionsliste")
import fe.translations as TR                             # noqa: E402
vorher = TR.CURRENT_LANG
try:
    text, menue = LE.bauen(L)
    check("alles uebersetzt", True)
except ValueError as e:
    text, menue = "", []
    check("alles uebersetzt", False, e)
check("docs/FEATURE_LIST_EN.md ist aktuell",
      text == lies("docs", "FEATURE_LIST_EN.md"),
      "python3 tools/liste_erzeugen.py")
ohne = [e for _g, ee in menue for e in ee if "- `%s`" % e not in text]
check("jeder Eintrag des englischen Menues steht darin",
      menue and not ohne, ohne[:5])
check("das Menue ist wirklich das englische",
      any("Language: English" in e for _g, ee in menue for e in ee))
check("und die Sprache steht danach wieder wie vorher",
      TR.CURRENT_LANG == vorher, TR.CURRENT_LANG)
t = pdftext("Dragend_Feature_List_EN.pdf")
if t is not None:
    build = re.search(r"Dragend v[\d.]+ - Build \d+", text).group(0)
    check("die PDF hat denselben Build", build in t, build)

print()
print("Test 4: Town und Server")


def teile(h):
    return Counter(re.findall(r"<(section|h2|h3|li|img|pre|ol)\b", h))


def befehle(h):
    """Was man eintippt. Beispielnamen duerfen anders heissen."""
    h = h.split("<body>", 1)[1]
    raus = Counter()
    for c in re.findall(r"<pre>(.*?)</pre>", h, re.S) \
            + re.findall(r"<code>(/[a-z][a-z-]+)", h):
        for a, b in (("dein-pc", "your-pc"), ("/pfad/zu/daten",
                                              "/path/to/data")):
            c = c.replace(a, b)
        raus[c] += 1
    return raus


for de, en in (("town_mitspieler_source", "town_players_source_en"),
               ("town_einrichtung_source", "town_setup_source_en"),
               ("netplay_mitspieler_source", "netplay_players_source_en"),
               ("server_linux_source", "server_linux_source_en")):
    a, b = lies("docs", de + ".html"), lies("docs", en + ".html")
    check("%s: Aufbau wie die deutsche" % en, teile(a) == teile(b),
          dict((teile(a) - teile(b)) + (teile(b) - teile(a))))
    fehlt = set(befehle(a)) - set(befehle(b))
    check("%s: alle Befehle dabei" % en, not fehlt, sorted(fehlt)[:3])
for name, (quelle, _f) in PE.PDFS.items():
    h = lies("docs", quelle + ".html")
    ohne = [b for b in re.findall(r'src="([^"]+)"', h)
            if not os.path.isfile(os.path.join(_DOCS, b))]
    pfad = os.path.join(_DOCS, name + ".pdf")
    check("%s: Bilder und PDF da, als Englisch gekennzeichnet" % name,
          not ohne and os.path.getsize(pfad) > 20000
          and re.search(r'<html lang="?en', h), ohne)

print()
print("Test 5: die Geheimcodes")
import fe.achievements as ACH                            # noqa: E402
h = lies("docs", "secret_codes_source_en.html")
soll = []
for folge in list(ACH.SECRET_CODES.values()) + [ACH.DEV_ROOM_BONUS_CODE]:
    b = sum(1 for k in folge if k.startswith("letter:"))
    p = len(folge) - b
    if not p:
        soll.append("%d letters" % b)
    elif not b:
        soll.append("%d arrow keys (no letters)" % p)
    else:
        soll.append("%d keys (%d arrows + %d letter%s)" % (
            p + b, p, b, "" if b == 1 else "s"))
ist = re.findall(r'<span class="l">(.*?)</span>', h)
check("je Code eine Karte mit der richtigen Laenge",
      Counter(ist) == Counter(soll), Counter(ist) - Counter(soll))
hd = lies("docs", "secret_codes_source.html")


def zahlen(t):
    return re.findall(r"\d+", t)


ist_de = re.findall(r'<span class="l">(.*?)</span>', hd)
check("die deutsche hat dieselben Karten in derselben Reihenfolge",
      [zahlen(x) for x in ist_de] == [zahlen(x) for x in ist], ist_de)
klar = re.sub(r"<[^>]+>", " ", h + hd).upper()
verraten = [k for k, f in ACH.SECRET_CODES.items()
            if k.startswith("theme_") and " %s " % "".join(
                x[-1] for x in f if x.startswith("letter:")) in klar
            and sum(x.startswith("letter:") for x in f) > 2]
check("und keine Loesung steht da", not verraten, verraten)

print()
print("Test 6: keine deutschen Reste")
for quelle in [q for q, _f in PE.PDFS.values()] + [
        "Dragend_System_explained_EN"]:
    h = lies("docs", quelle + ".html")
    # Zitate aus dem Bot sind deutsch und stehen in <div class="discord">
    h = re.sub(r'<div class="discord">.*?</div>\s*<p', "<p", h, flags=re.S)
    funde = re.findall(r".{0,20}[„‚].{0,20}", h)
    funde += re.findall(r"\b(?:und|oder|nicht|wird|eine[mnrs]?)\b",
                        re.sub(r"<[^>]+>|<!--.*?-->", " ", re.sub(
                            r"<(pre|style|script|code|title)\b.*?</\1>", " ", h,
                            flags=re.S)))
    check(quelle, not funde, funde[:4])

print()
print("Test 7: die Anleitungen fuer PC und OBS")
for (art, sprache), (datei, pdf) in PA.DATEIEN.items():
    h = lies("docs", datei)
    check("%s passt zur Quelle" % datei, h == PA.bauen(sprache, art),
          "python3 tools/pc_anleitung_erzeugen.py")
    ohne = [b for b in re.findall(r'src="([^"]+)"', h)
            if not os.path.isfile(os.path.join(_DOCS, b))]
    check("%s: alle Bilder da" % datei, not ohne, ohne)
    check("%s da" % pdf,
          os.path.getsize(os.path.join(_DOCS, pdf)) > 20000)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f in fails:
        print("   - " + f)
    sys.exit(1)
print("ALLES GRUEN")
