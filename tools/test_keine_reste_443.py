#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keine Code-Reste (Build 443).

NUTZER: "sollten wir mal schauen ob es noch alte code reste gibt die
ueber sind und nicht mehr genutzt werden".

  1. Jede Funktion, Methode und Klasse ist vom Programm aus erreichbar:
     verfolgt wird von dem, was beim Laden laeuft, von Aufruf zu Aufruf -
     auch ueber "import x as y" und ueber getattr(..., "_vorsilbe_" + k).
     Eine Gruppe, die sich nur gegenseitig ruft, faellt damit auf. Was
     nur Tests brauchen, steht mit Grund in NUR_TESTS.
  2. Jeder Text im Katalog kommt irgendwo vor.
  3. Aufgeraeumtes bleibt aufgeraeumt (Dateien, Bau-Reste).
  4. Der alte Katalog-Cache des Zufalls-Zock verschwindet, die
     gespielt-Liste nicht.

Ausfuehren:
    python3 tools/test_keine_reste_443.py
"""
import ast
import io
import json
import os
import re
import shutil
import sys
import tempfile
import tokenize

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


# Bewusst da, obwohl das Programm sie nicht ruft.
NUR_TESTS = {
    # Haltepunkte: ein Test muss warten oder zuruecksetzen koennen
    "marken_offen", "thumb_schreib_abwarten", "thumb_cache_bilanz",
    "dazu_fertig_abwarten", "schalter_neu_lesen", "merker_vergessen",
    "betriebsart",
    # Massstab: die schnelle Fassung wird gegen diese geprueft
    "auftraege_bauen",
    # kurze Auskuenfte, an denen Tests das Modul pruefen
    "hat_anleitung", "wahl_setzen", "reihenfolge_aus", "heute_gespielt",
    "system_versteckt", "jahr_von",
}


def woerter(quelle):
    """Namen im Code und in kurzen Zeichenketten (Handler, getattr) -
    ohne Kommentare und Docstrings."""
    aus = set()
    for tk in tokenize.generate_tokens(io.StringIO(quelle).readline):
        if tk.type == tokenize.NAME:
            aus.add(tk.string)
        elif tk.type != tokenize.COMMENT and tk.type != tokenize.OP \
                and len(tk.string) < 200:
            aus.update(re.findall(r"\w+", tk.string))
    return aus


def dateien(ordner, endungen):
    for o, unter, namen in os.walk(os.path.join(_REPO, ordner)):
        unter[:] = [u for u in unter if u not in ("__pycache__", "build",
                                                  "dist", "node_modules")]
        for n in namen:
            if n.endswith(endungen):
                yield os.path.join(o, n)


def lesen(pfad):
    with open(pfad, encoding="utf-8", errors="replace") as f:
        return f.read()


def einruecken_weg(zeilen):
    ab = min([len(z) - len(z.lstrip()) for z in zeilen if z.strip()] or [0])
    return "".join(z[ab:] if z.strip() else z for z in zeilen)


def untersuchen(quellen, skripte=""):
    """[(datei, name)] der nicht erreichbaren. quellen: {datei: text}"""
    defs, erreicht, vorsilben = [], set(re.findall(r"\w+", skripte)), set()
    umbenannt = {}                       # lokaler Name -> echter
    for datei, text in quellen.items():
        vorsilben |= set(re.findall(
            r"(?:getattr|globals\(\)\.get)\([^)\n]*[\"'](_?[a-z]\w*_)[\"']\s*[+%]", text))
        baum = ast.parse(text)
        zeilen = text.splitlines(True)
        belegt = set()
        for k in ast.walk(baum):
            if isinstance(k, (ast.Import, ast.ImportFrom)):
                belegt |= set(range(k.lineno, k.end_lineno + 1))
                for a in k.names:
                    if a.asname and a.asname != a.name:
                        umbenannt.setdefault(a.asname, set()).add(
                            a.name.split(".")[-1])

        def sammeln(knoten, tiefe):
            for c in knoten.body:
                if not isinstance(c, (ast.FunctionDef, ast.ClassDef)):
                    # auch in "if"/"try" auf oberster Ebene
                    continue
                ab = min([c.lineno] + [d.lineno for d in c.decorator_list])
                innen = set()
                if isinstance(c, ast.ClassDef):
                    sammeln(c, tiefe + 1)
                    for m in c.body:
                        if isinstance(m, (ast.FunctionDef, ast.ClassDef)):
                            innen |= set(range(m.lineno, m.end_lineno + 1))
                teil = einruecken_weg([
                    zeilen[i - 1] for i in range(ab, c.end_lineno + 1)
                    if i not in innen])
                try:
                    w = woerter(teil)
                except (tokenize.TokenError, IndentationError):
                    w = set(re.findall(r"\w+", teil))
                w.discard(c.name)
                defs.append((datei, c.name, w))
                belegt.update(range(ab, c.end_lineno + 1))
        sammeln(baum, 0)
        erreicht |= woerter("".join(
            "\n" if i in belegt else z for i, z in enumerate(zeilen, 1)))

    def lebt(name):
        return (name in erreicht or name.startswith("__")
                or name.startswith(("do_", "log_message",
                                    "redirect_request"))
                or any(name.startswith(v) for v in vorsilben))
    offen, weiter = defs, True
    while weiter:
        weiter = False
        for lokal, echte in umbenannt.items():
            if lokal in erreicht and not echte <= erreicht:
                erreicht |= echte
                weiter = True
        rest = []
        for d in offen:
            if lebt(d[1]):
                if not d[2] <= erreicht:
                    erreicht |= d[2]
                weiter = True
            else:
                rest.append(d)
        offen = rest
    return [(d, n) for d, n, _w in offen]


# ---------------------------------------------------------------------------
print("Test 1: jede Funktion wird gebraucht")
# ---------------------------------------------------------------------------
probe = {"a.py": '''
from b import echt as _anders
def lebt():
    _anders()
def kreis_a():
    kreis_b()
def kreis_b():
    kreis_a()
def nur_im_text():
    """nichts"""
class K:
    def _seite_x(self):
        pass
    def tot(self):
        pass
    def los(self, k):
        getattr(self, "_seite_" + k)()
def ruf_y():
    pass
# nur_im_text steht hier im Kommentar
K().los("x")
globals().get("ruf_" + "y")()
lebt()
''', "b.py": "def echt():\n    pass\n"}
check("Gegenprobe: findet Tote und Kreise, aber nicht Umbenanntes "
      "und getattr, globals", sorted(n for _d, n in untersuchen(probe))
      == ["kreis_a", "kreis_b", "nur_im_text", "tot"],
      sorted(untersuchen(probe)))
quellen = {}
for ordner in ("frontend", "pc_tools", "town_bot"):
    for p in dateien(ordner, (".py",)):
        quellen[os.path.relpath(p, _REPO)] = lesen(p)
skripte = "\n".join(lesen(p) for o in ("Scripts", ".github", "frontend",
                                       "town_bot")
                    for p in dateien(o, (".sh", ".yml", ".html")))
tot = untersuchen(quellen, skripte)
check("%d Dateien durchsucht" % len(quellen), len(quellen) > 90)
check("kein ungenutzter Code", not [x for x in tot
                                    if x[1] not in NUR_TESTS],
      [x for x in tot if x[1] not in NUR_TESTS])
tests = "\n".join(lesen(p) for p in dateien("tools", (".py",))
                  if not p.endswith("test_keine_reste_443.py"))
check("jede Ausnahme wird noch von einem Test gebraucht",
      not [n for n in NUR_TESTS
           if not re.search(r"\b%s\b" % n, tests)],
      [n for n in NUR_TESTS if not re.search(r"\b%s\b" % n, tests)])

# ---------------------------------------------------------------------------
print()
print("Test 2: jeder Text wird gebraucht")
# ---------------------------------------------------------------------------
from fe.translations import TRANSLATIONS as TT             # noqa: E402
katalog = lesen(os.path.join(_REPO, "frontend", "fe", "translations.py"))
code = "\n".join(t for d, t in quellen.items()
                 if not d.endswith("translations.py"))
teile = set(re.findall(r"[\"']([a-zA-Z]\w*_)(?:%s\w*)*[\"']", code))
enden = set(re.findall(r"[\"'](_\w+)[\"']", code))


def benutzt(k):
    if re.search(r"\b%s\b" % re.escape(k), code):
        return True
    # im Katalog selbst als Wert (weihnachtliche Fassungen)
    if len(re.findall(r"\"%s\"" % re.escape(k), katalog)) > 1:
        return True
    if any(k.startswith(v) for v in teile if len(v) > 3):
        return True                      # zusammengesetzt: "ra_award_" + x
    return any(k.endswith(e) and re.search(
        r"\b%s\b" % re.escape(k[:-len(e)]), code) for e in enden)


uebrig = [k for k in TT if not benutzt(k)]
check("%d Texte, keiner uebrig" % len(TT), not uebrig, uebrig)

# ---------------------------------------------------------------------------
print()
print("Test 3: Dateien")
# ---------------------------------------------------------------------------
ignoriert = lesen(os.path.join(_REPO, ".gitignore")).split()
check("PyInstaller-Zwischendateien bleiben draussen",
      "pc_tools/build/" in ignoriert)
doppelt = [n for n in os.listdir(os.path.join(_REPO, "docs", "notizen"))
           if n not in ("README.md", "VORSCHAU.md")
           and os.path.exists(os.path.join(_REPO, n))]
check("keine Notiz liegt doppelt", not doppelt, doppelt)

# ---------------------------------------------------------------------------
print()
print("Test 4: Zufalls-Zock")
# ---------------------------------------------------------------------------
import mister_zufallszock as Z                             # noqa: E402
D = tempfile.mkdtemp(prefix="reste443_")
_alt = (Z.ZUFALLSZOCK_PLAYED_FILE, Z.LOG)
try:
    Z.ZUFALLSZOCK_PLAYED_FILE = os.path.join(D, "zufallszock_played.json")
    meldungen = []
    for n, inhalt in (("zufallszock_catalog_cache.json", "{}"),
                      ("zufallszock_games.csv", "a;b"),
                      ("zufallszock_played.json", json.dumps(
                          {"played": [{"system": "NES", "title": "X"}]})),
                      ("games_cache.json", "{}")):
        with open(os.path.join(D, n), "w") as f:
            f.write(inhalt)
    Z.configure(meldungen.append)
    check("nur der Katalog-Cache ist weg", sorted(os.listdir(D))
          == ["games_cache.json", "zufallszock_games.csv",
              "zufallszock_played.json"], sorted(os.listdir(D)))
    check("LOG kommt vom Frontend", Z.LOG == meldungen.append)
    Z.zufallszock_mark_played("SNES", "Zelda, The (USA)")
    gespielt, roh = Z.zufallszock_load_played()
    check("die gespielt-Liste geht weiter: gleiche Titel, gleicher "
          "Schluessel", ("SNES", Z.zufallszock_normalize_title("The Zelda"))
          in gespielt and len(roh) == 2, gespielt)
finally:
    Z.ZUFALLSZOCK_PLAYED_FILE, Z.LOG = _alt
    shutil.rmtree(D, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
