#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Empfehlung fuer Update All steht ueberall, wo ein Nutzer liest
(Build 375).

NUTZERWUNSCH: "Ich haette gerne noch in der Anleitung oder Beschreibung
drin stehen, dass bevorzugt die Anleitungen, Boxarts und Screenshots
ueber Update All am besten geeignet sind fuers Frontend."

GEPRUEFT WIRD: README (de/en), Handbuch und Manual (Abschnitt 6 und bei
der Anleitung), die Quellen der Installations-, Einsteiger- und
Kurzanleitung (de/en) und der Text im Systemmenue nennen Update All als
beste Quelle fuer Boxarts, Screenshots UND Anleitungen - und die
Einstellung dort (Extra Content).

Ausfuehren:
    python3 tools/test_update_all_empfehlung.py
"""
import io
import os
import re
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lies(*t):
    return io.open(os.path.join(_REPO, *t), encoding="utf-8").read()


def flach(text):
    text = re.sub(r"<[^>]+>", " ", text)
    for a, b in (("&ndash;", "-"), ("&rarr;", "->"), ("&auml;", "ä"),
                 ("&ouml;", "ö"), ("&uuml;", "ü"), ("&Uuml;", "Ü")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text)


DE = ("Boxarts", "Screenshots", "Anleitungen", "Update All", "Extra Content")
EN = ("box art", "screenshots", "manuals", "Update All", "Extra Content")

for datei, woerter, kern in (
        (("README.md",), DE, "Empfohlen"),
        (("README_EN.md",), EN, "Recommended"),
        (("docs", "HANDBUCH.md"), DE, "Empfohlen"),
        (("docs", "MANUAL_EN.md"), EN, "Recommended"),
        (("docs", "installation_source.html"), DE, "Am besten geeignet"),
        (("docs", "installation_source_en.html"), EN, "suit it best"),
        (("docs", "einsteiger_source.html"), DE, "Am besten geeignet"),
        (("docs", "einsteiger_source_en.html"), EN, "Box art, screenshots and manuals"),
        (("docs", "anleitung_source.html"), DE[:4], "Am besten geeignet"),
        (("docs", "manual_source_en.html"), EN[:4], "Best suited")):
    t = flach(lies(*datei))
    i = t.find(kern)
    stueck = t[i:i + 1500] if i >= 0 else ""
    fehlt = [w for w in woerter if w.lower() not in stueck.lower()]
    check("%s: Empfehlung mit %s" % ("/".join(datei), ", ".join(woerter)),
          i >= 0 and not fehlt, fehlt or kern)
    if "Extra Content" in woerter:
        # Und zwar die Anleitungen als Auswahl IN Update All - nicht nur
        # irgendwo in der Naehe erwaehnt.
        anl = "anleitungen" if woerter is DE else "manuals"
        check("%s: Extra Content nennt die %s" % ("/".join(datei), anl),
              re.search(r"Extra Content.{0,150}%s|%s.{0,150}Extra Content"
                        % (anl, anl), stueck, re.I | re.S) is not None)

h = lies("docs", "HANDBUCH.md")
i = h.index("## 8s-3. Die Anleitung zum Spiel")
check("Handbuch: auch bei der Anleitung zum Spiel",
      "Am besten über Update All" in h[i:i + 4000])
m = lies("docs", "MANUAL_EN.md")
i = m.index("## 8s-3. The game's manual")
check("Manual: also with the game's manual",
      "Best via Update All" in m[i:i + 4000])

import fe.system_texte as ST                             # noqa: E402
e = ST.erklaerung_zu("boxart_download")
check("Systemmenue 'Boxarts nachladen': die Empfehlung steht im Text",
      e and "Am besten geeignet" in e[1]["text"]
      and "Update All" in e[1]["text"] and "Anleitungen" in e[1]["text"])

# Die PDFs werden aus den Quellen gebaut (docs/PDF_ERZEUGEN.md); ihr
# Zeitstempel sagt nach einem git clone nichts, darum wird er hier nicht
# geprueft - angesehen wurden sie beim Bauen.

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
