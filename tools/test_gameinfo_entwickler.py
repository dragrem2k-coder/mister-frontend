#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spieledaten nachladen: Entwickler, Publisher, Spielreihe (Build 414).

NUTZER: "SD Karte war voll und Spieledaten nicht geladen, haben wir noch
andere Quellen fuer die Metadaten von Spielen? Fehlen viele" - Vorschlag
1 ("nur 1"): Entwickler, Publisher und Spielreihe aus derselben
libretro-Datenbank, aus der bisher nur Gattung, Jahr und Spielerzahl
kamen.

GEPRUEFT WIRD (ohne Netz, mit einer Attrappe fuer http_get):
  1. Die sechs Datenbanken werden je System geholt und landen in
     meta/<System>.json als genre/year/players/developer/publisher/
     franchise; leere Felder fallen weg; "developer" nicht aus einem
     anderen Wort.
  2. Das Frontend liest den Entwickler daraus (fe/filter.entwickler_von)
     und zeigt ihn in der Info-Zeile, wenn kein Hersteller da ist.
  3. Volle Karte: die alte meta-Datei bleibt ganz, keine .tmp-Reste, eine
     Meldung; eine abgeschnittene Datenbank im Zwischenspeicher wird neu
     geholt, eine ganze wiederverwendet (ohne Netz).
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_ROOT, "frontend"))
import mister_gameinfo as G                              # noqa: E402
import fe.filter as FILTER                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


KOPF = ('clrmamepro (\n\tname "Nintendo - Super Nintendo Entertainment '
        'System"\n)\n\n')


def dat(feld, werte):
    raus = KOPF
    for name, wert in werte:
        raus += 'game (\n\tcomment "%s"\n\t%s "%s"\n\trom ( crc 0 )\n)\n\n' \
            % (name, feld, wert)
    return raus


DATS = {
    "genre": dat("genre", [("Super Mario World (USA)", "Platform"),
                           ("F-Zero (USA)", "Racing")]),
    "releaseyear": dat("releaseyear", [("Super Mario World (USA)", "1990"),
                                       ("F-Zero (USA)", "1990")]),
    "maxusers": KOPF + 'game (\n\tcomment "Super Mario World (USA)"\n'
                       '\tusers 2\n)\n',
    "developer": dat("developer", [("Super Mario World (USA)", "Nintendo EAD"),
                                   ("F-Zero (USA)", " "),
                                   ("Pilotwings (USA)", "Nintendo EAD")]),
    "publisher": dat("publisher", [("Super Mario World (USA)", "Nintendo")]),
    "franchise": dat("franchise", [("Super Mario World (USA)", "Mario")]),
}
geholt = []


def netz(url, timeout=60):
    geholt.append(url)
    for kind, text in DATS.items():
        if "/metadat/%s/" % kind in url and "Super%20Nintendo" in url:
            return text.encode("utf-8")
    raise OSError("404")


TMP = tempfile.mkdtemp(prefix="gameinfo_")
SPIELE = os.path.join(TMP, "games")
os.makedirs(os.path.join(SPIELE, "SNES"))
for n in ("Super Mario World (USA).sfc", "F-Zero (USA).sfc",
          "Pilotwings (USA).sfc"):
    open(os.path.join(SPIELE, "SNES", n), "wb").write(b"x")
G.GAMES_BASES = [SPIELE]
G.META_BASE = os.path.join(TMP, "meta")
G.CACHE_BASE = os.path.join(TMP, "cache")
G.http_get = netz
G.SYSTEMS = {"SNES": G.SYSTEMS["SNES"]}


def lauf(*args):
    alt = sys.argv
    sys.argv = ["x"] + list(args)
    puffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(puffer):
            G.main()
    finally:
        sys.argv = alt
    return puffer.getvalue()


print("Test 1: sechs Datenbanken")
check("DB_KINDS: die neuen drei dabei", all(
    k in G.DB_KINDS for k in ("developer", "publisher", "franchise"))
      and [k for k, _f in G.DB_FELDER] == G.DB_KINDS)
text = lauf()
meta = json.load(open(os.path.join(G.META_BASE, "SNES.json")))
smw = meta.get("Super Mario World (USA)", {})
check("Mario: alles da", smw == {"genre": "Platform", "year": "1990",
                                 "players": "1-2", "developer": "Nintendo EAD",
                                 "publisher": "Nintendo",
                                 "franchise": "Mario"}, smw)
check("leerer Entwickler faellt weg (F-Zero)",
      "developer" not in meta.get("F-Zero (USA)", {})
      and meta["F-Zero (USA)"].get("genre") == "Racing")
check("nur in der Entwickler-Datenbank: trotzdem drin (Pilotwings)",
      meta.get("Pilotwings (USA)") == {"developer": "Nintendo EAD"})
check("sechs Abrufe fuers System",
      len([u for u in geholt if "Super%20Nintendo" in u]) == 6, len(geholt))
check("Ausgabe nennt die Zahl mit Entwickler", "2 mit Entwickler" in text,
      text[-300:])
check("'developer' nur am Zeilenanfang",
      G.parse_dat(KOPF + 'game (\n\tcomment "X"\n\tcodeveloper "Y"\n)\n',
                  "developer") == {})

print("Test 2: das Frontend liest ihn")
check("entwickler_von", FILTER.entwickler_von(smw) == "Nintendo EAD")
quelle = open(os.path.join(_ROOT, "frontend", "frontend.py"),
              encoding="utf-8").read()
check("Info-Zeile: Hersteller, sonst Entwickler",
      "FILTER.entwickler_von(meta)" in quelle[quelle.index(
          'info_src.append(str(meta["genre"]))'):][:600])

print("Test 3: volle Karte, abgeschnittener Zwischenspeicher")
geholt[:] = []
lauf()
check("ganzer Zwischenspeicher: kein Netz", geholt == [], geholt)
cache = [f for f in os.listdir(G.CACHE_BASE) if f.endswith("developer.dat")]
pfad = os.path.join(G.CACHE_BASE, cache[0])
open(pfad, "w").write(DATS["developer"][:120])
lauf()
check("abgeschnittener: neu geholt und ganz gespeichert",
      len(geholt) == 1 and "/developer/" in geholt[0]
      and G.dat_vollstaendig(open(pfad).read()))
vorher = open(os.path.join(G.META_BASE, "SNES.json")).read()
_open = open


def voll(p, mode="r", *a, **k):
    if "w" in mode and str(p).endswith(".tmp"):
        f = _open(p, mode, *a, **k)
        f.write("{")
        f.close()
        raise OSError(28, "No space left on device")
    return _open(p, mode, *a, **k)


import builtins                                          # noqa: E402
builtins.open = voll
try:
    text = lauf("--refresh")
finally:
    builtins.open = _open
check("volle Karte: alte meta-Datei unveraendert, Meldung",
      open(os.path.join(G.META_BASE, "SNES.json")).read() == vorher
      and "SD-Karte voll" in text, text[-200:])
reste = [f for d in (G.META_BASE, G.CACHE_BASE) for f in os.listdir(d)
         if f.endswith(".tmp")]
check("keine .tmp-Reste", reste == [], reste)
check("dat_vollstaendig: leer/abgeschnitten nein, ganz ja",
      not G.dat_vollstaendig("") and not G.dat_vollstaendig(
          DATS["genre"][:-30]) and G.dat_vollstaendig(DATS["genre"]))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
