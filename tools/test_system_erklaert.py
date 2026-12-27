#!/usr/bin/env python3
# -*- coding: utf-8 -*-
""""Das Systemmenue erklaert" ist vollstaendig und aktuell (Build 357).

NUTZERWUNSCH: eine PDF, in der alles unter System aufgelistet ist und
in einem Kasten steht, was es tut - gewaehlt: Variante C.

Dieselbe Haltung wie tools/test_doku_menue.py: eine Doku, die still
hinter dem Programm zurueckbleibt, behauptet Dinge, die nicht stimmen.
Deshalb haengt dieser Test am Menue selbst.

GEPRUEFT WIRD:
  1. Jede Aktion aus fe/menu.py steht genau einmal in
     tools/system_erklaert.py - und dort steht keine, die es nicht gibt.
  2. Die Gruppen in der Reihenfolge des Menues, jede Aktion in ihrer
     Gruppe, und innerhalb der Gruppe in der Reihenfolge des Menues
     (gegen das echte Menue im Pruefstand).
  3. Jeder Eintrag ist vollstaendig: Name, Text in sinnvoller Laenge,
     bekannte Marken, eine Bedingung genau dann, wenn "bedingt".
  4. Die HTML-Datei ist die, die das Werkzeug jetzt erzeugt.
  5. Die PDF liegt bei, ist eine PDF und enthaelt jeden Namen (mit
     pdftotext, wenn vorhanden).
  6. Handbuch und README nennen die Datei.

Ausfuehren:
    python3 tools/test_system_erklaert.py
"""
import os
import re
import shutil
import subprocess
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.menue_ordnung as ORDNUNG                        # noqa: E402
import system_erklaert as SE                             # noqa: E402
import system_pdf_erzeugen as SP                         # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


MQ = open(MENU.__file__, encoding="utf-8").read()

# ---------------------------------------------------------------------------
print("Test 1: jede Aktion genau einmal")
# ---------------------------------------------------------------------------
# Derselbe Bereich wie in tools/test_doku_menue.py, dazu die Eintraege
# der Hilfsfunktionen davor (Wertungen, Nachlesen, Core-Updates).
_i = MQ.index("    _nachscan_eintraege = ()")
_j = MQ.index("\n    ]\n", MQ.index("    eintraege = ra_items"))
menue = set(re.findall(r'"([a-z0-9_]+)",\s*None\)', MQ[_i:_j]))
_w = MQ.index("def _wertung_items")
menue |= set(re.findall(r'"([a-z0-9_]+)",\s*None\)',
                        MQ[_w:MQ.index("\n    ra_items", _w)]))
erklaert = [k for _s, _n, e in SE.alle_eintraege() for k in e["kinds"]]
check("im Menue gefunden: mehr als 90 Aktionen", len(menue) > 90, len(menue))
fehlt = sorted(menue - set(erklaert))
check("keine Aktion ohne Erklaerung", not fehlt, ", ".join(fehlt))
fremd = sorted(set(erklaert) - menue)
check("keine Erklaerung ohne Aktion", not fremd, ", ".join(fremd))
doppelt = sorted(set(k for k in erklaert if erklaert.count(k) > 1))
check("keine Aktion doppelt", not doppelt, ", ".join(doppelt))

# ---------------------------------------------------------------------------
print()
print("Test 2: Gruppen und Reihenfolge wie im Menue")
# ---------------------------------------------------------------------------
# Seit Build 468 steht die Ordnung in fe/menue_ordnung.py; ganz unten im
# Menue stehen drei Punkte ohne Ordner ("sys_direkt").
menue_gruppen = [g for g, _v, _m in ORDNUNG.GRUPPEN] + ["sys_direkt"]
check("die Gruppen in der Reihenfolge des Menues",
      [s for s, _n, _i2, _e in SE.GRUPPEN] == menue_gruppen,
      menue_gruppen)
check("die Gruppennamen sind die des Menues",
      all(fm.t(s) == n for s, n, _i2, _e in SE.GRUPPEN))
_wurzel = MENU.system_items()
baum = dict(_wurzel["folders"])
baum[fm.t("sys_direkt")] = _wurzel
for schluessel, name, _intro, eintraege in SE.GRUPPEN:
    stelle = {}
    for i, e in enumerate(eintraege):
        for k in e["kinds"]:
            stelle[k] = i
    _kn = baum[fm.t(schluessel)]
    sichtbar = [k for _l, k, _a in _kn["items"]]
    if schluessel != "sys_direkt":
        for _u in _kn["folders"].values():
            sichtbar += [k for _l, k, _a in _u["items"]]
    falsch = [k for k in sichtbar if k not in stelle]
    check("%-22s jede sichtbare Aktion in dieser Gruppe" % name, not falsch,
          ", ".join(falsch))
    folge = [stelle[k] for k in sichtbar if k in stelle]
    check("%-22s in der Reihenfolge des Menues" % name,
          folge == sorted(folge), sichtbar)

# ---------------------------------------------------------------------------
print()
print("Test 3: jeder Eintrag vollstaendig")
# ---------------------------------------------------------------------------
probleme = []
for _s, gname, e in SE.alle_eintraege():
    wer = "%s/%s" % (gname, e.get("titel"))
    if not e.get("titel") or len(e["titel"]) > 48:
        probleme.append(wer + ": Name")
    if not (40 <= len(e.get("text", "")) <= 420):
        probleme.append(wer + ": Textlaenge %d" % len(e.get("text", "")))
    if not set(e.get("marken", ())) <= set(SE.MARKEN):
        probleme.append(wer + ": unbekannte Marke")
    if ("bedingt" in e.get("marken", ())) != bool(e.get("bedingt")):
        probleme.append(wer + ": Bedingung passt nicht zur Marke")
    if e.get("vorgabe") is not None and not str(e["vorgabe"]).strip():
        probleme.append(wer + ": leere Vorgabe")
    if not e["text"].rstrip().endswith((".", "“", ")")):
        probleme.append(wer + ": Text endet nicht mit einem Satz")
check("alle %d Eintraege in Ordnung" % len(list(SE.alle_eintraege())),
      not probleme, "; ".join(probleme[:6]))
titel = [e["titel"] for _s, _n, e in SE.alle_eintraege()]
check("jeder Name nur einmal", len(titel) == len(set(titel)))

# ---------------------------------------------------------------------------
print()
print("Test 4: die HTML-Datei ist aktuell")
# ---------------------------------------------------------------------------
neu = SP.html_bauen()
alt = open(SP.HTML_DATEI, encoding="utf-8").read() \
    if os.path.exists(SP.HTML_DATEI) else ""
check("docs/Dragend_System_erklaert.html = was das Werkzeug erzeugt",
      neu == alt, "python3 tools/system_pdf_erzeugen.py --pdf ausfuehren")
check("jede Aktion hat eine Karte",
      all(('data-kinds="%s"' % " ".join(e["kinds"])) in neu
          for _s, _n, e in SE.alle_eintraege()))
check("ohne Datum und Build (sonst waere sie jeden Build anders)",
      not re.search(r"20\d\d-\d\d-\d\d-\d+", neu))

# ---------------------------------------------------------------------------
print()
print("Test 5: die PDF")
# ---------------------------------------------------------------------------
ok = os.path.exists(SP.PDF_DATEI)
check("docs/Dragend_System_erklaert.pdf liegt bei", ok)
if ok:
    roh = open(SP.PDF_DATEI, "rb").read()
    check("ist eine PDF, nicht leer", roh.startswith(b"%PDF") and len(roh) > 100000,
          len(roh))
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", SP.PDF_DATEI, "-"], capture_output=True,
                           text=True)
        text = " ".join(r.stdout.split())
        fehlen = [t for t in titel if " ".join(t.split()) not in text]
        check("jeder Name steht in der PDF (also neu erzeugt)", not fehlen,
              ", ".join(fehlen[:5]))
        check("Seitenzahlen stehen unten", re.search(r"Seite 1 / \d+", text))
    else:
        print("    (pdftotext fehlt - Inhalt der PDF nicht geprueft)")

# ---------------------------------------------------------------------------
print()
print("Test 6: wer davon erfaehrt")
# ---------------------------------------------------------------------------
for datei, pdf in (("docs/HANDBUCH.md", "Dragend_System_erklaert.pdf"),
                   ("README_DE.md", "Dragend_System_erklaert.pdf"),
                   ("docs/MANUAL_EN.md", "Dragend_System_explained_EN.pdf"),
                   ("README.md", "Dragend_System_explained_EN.pdf")):
    q = open(os.path.join(_REPO, datei), encoding="utf-8").read()
    check("%-18s nennt %s" % (datei, pdf), pdf in q)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f in fails:
        print("   - " + f)
    sys.exit(1)
print("ALLES GRUEN")
