#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 472: Textseiten unter dem Dragend-OSD auch auf der Roehre.

Das OSD liest die Angaben einer Seite ab, wenn sie fertig gemalt ist, und
laesst den Roehrenprozess dieselbe Methode damit noch einmal rufen.
_textseite() hatte ihre Zeilen da schon durch umbrochene ersetzt; die zweite
Runde brach ab ("list" hat kein split), und die Roehre blieb stehen.
"""
import ast
import os
import re
import sys

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = []


def pruefe(ok, text):
    print(("OK   " if ok else "FEHLT") + " " + text)
    if not ok:
        FEHLER.append(text)


def lies(*teile):
    with open(os.path.join(WURZEL, *teile), encoding="utf-8") as f:
        return f.read()


quelle = lies("frontend", "frontend.py")
zweit = lies("dragend_osd", "zweitbild.py")
ab = zweit.index("BLATT = (")
BLATT = re.findall(r'"(\w+)"', zweit[ab:zweit.index(")", ab)])
pruefe("_textseite" in BLATT and len(BLATT) > 10, "Liste der Blaetter gelesen")

# Diese duerfen: eine Zahl bzw. ein Text in derselben Form, oder das OSD
# behandelt sie eigens (ra_profil_bildschirm)
DARF = {("_textseite", "hint"), ("_town_seite", "zurueck"),
        ("_town_fenster_zeichnen", "zurueck"),
        ("ra_profil_bildschirm", "profil"),
        ("computer_check_bildschirm", "titel"),
        ("computer_check_bildschirm", "ergebnis")}
gefunden, methode = set(), None
for n in ast.walk(ast.parse(quelle)):
    if not isinstance(n, ast.FunctionDef) or n.name not in BLATT:
        continue
    if n.name == "_textseite":
        methode = n
    namen = {a.arg for a in n.args.args + n.args.kwonlyargs}
    for m in ast.walk(n):
        if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store) \
                and m.id in namen:
            gefunden.add((n.name, m.id))
pruefe(not gefunden - DARF, "keine Seite ueberschreibt ihre Angaben %s"
       % sorted(gefunden - DARF))


class Schirm:
    width, height = 1920, 1080

    def __init__(self):
        self.texte, self.beim_flip = [], None

    def clear(self, *_a):
        pass

    def text(self, _x, _y, z, *_a):
        self.texte.append(z)

    def flip(self):
        # wie das OSD: die Angaben des Aufrufers ablesen
        self.beim_flip = dict(sys._getframe(1).f_locals)


class Dragend:
    def __init__(self):
        self.fb = Schirm()

    def _fit_scale(self, _t, _b, s):
        return s

    def _hinweis_hoehe(self, *_a):
        return 20

    def _hinweis_unten(self, *_a):
        pass

    def _wrap_text(self, text, n):
        worte, zeilen = text.split(" "), [""]
        for w in worte:
            if zeilen[-1] and len(zeilen[-1]) + 1 + len(w) > n:
                zeilen.append(w)
            else:
                zeilen[-1] = (zeilen[-1] + " " + w).strip()
        return zeilen


welt = {"_skala": lambda w, h: 3 if w > 700 else 1, "OVERSCAN_X": 5,
        "OVERSCAN_Y": 5, "C_BG": (0, 0, 0), "C_TITLE": (255,) * 3,
        "t": lambda k, *a: k}
exec(compile(ast.Module([methode], []), "textseite", "exec"), welt)
Dragend._textseite = welt["_textseite"]

lang = "Ein langer Satz, der auf der Roehre mehrere Zeilen braucht. " * 2
zeilen = [(lang.strip(), (1, 2, 3)), ("", None), ("Schluss", (4, 5, 6))]
gross = Dragend()
gross._textseite("Titel", zeilen, "Hinweis")
an = gross.fb.beim_flip
pruefe(an["zeilen"] == zeilen, "am Ende stehen die Zeilen noch wie gegeben da")
klein = Dragend()
klein.fb.width, klein.fb.height = 320, 240
try:
    klein._textseite(an["titel"], an["zeilen"], an["hint"])
    ging = True
except Exception as e:                                   # noqa: BLE001
    ging = False
    print("     ", type(e).__name__, e)
pruefe(ging, "die Roehre malt dieselbe Seite")
pruefe("Schluss" in klein.fb.texte and len(klein.fb.texte)
       > len(gross.fb.texte), "und bricht sie fuer sich selbst um")

print("\n%s" % ("ALLES OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
sys.exit(1 if FEHLER else 0)
