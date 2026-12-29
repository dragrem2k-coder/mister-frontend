#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.2: die Seite "Erfolge".

    python3 tools/test_dragend_pc_erfolge.py [Ordner fuer Bilder] [de|en]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_erfolge as D                           # noqa: E402

W = tempfile.mkdtemp(prefix="pcer_")
fehler = []


def check(label, cond, extra=""):
    print(("  ok   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


def quelle(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


print("Test 1: Regeln und Texte")
de, en = D.TEXTE["de"], D.TEXTE["en"]
check("beide Sprachen vollstaendig, gleiche Luecken", set(de) == set(en)
      and all([de[n].count(x) for x in ("%s", "%d")]
              == [en[n].count(x) for x in ("%s", "%d")] for n in de),
      set(de) ^ set(en))
check("100 % nur, wenn alles geschafft ist", [D.prozent(*x) for x in (
    (0, 5), (1, 300), (299, 300), (300, 300), (0, 0), (3, 0))]
    == [0, 1, 99, 100, 0, 0])
check("Zahlen", (D.zahl(48937, "de"), D.zahl(48937, "en"), D.zahl(
    None, "de")) == ("48.937", "48,937", "–"))
check("Datum", len(D.datum("2026-12-14 12:00:00", "de")) == 10
      and D.datum("2026-12-14 12:00:00", "en") == "2026-12-14"
      and D.datum(None, "de") == "" and D.datum("quatsch", "de") == "")
netz = quelle("frontend", "fe", "verwaltung.py")
check("die Wege gibt es am MiSTer", all('"%s"' % x in netz for x in (
    "/api/erfolge", "/api/erfolge_spiel", "/api/ra_symbol")))
q = quelle("pc_tools", "dragend_pc_erfolge.py")
check("kein RA-Zugang im PC-Programm", "api_key" not in q
      and "schluessel" not in q.lower() and "API_" not in q)
i = D.Icons(os.path.join(W, "icons"))
i._von_ra = lambda n: 1 / 0
check("nur harmlose Namen", [i.holen(x, None) for x in (
    "x../a", "x", "q12", "xa.b", "x" + "1" * 17)] == [None] * 5)
for n in (("pc_tools", "bauen_pc.bat"),
          (".github", "workflows", "dragend_pc.yml")):
    check("steckt in der EXE: " + n[-1],
          "--hidden-import dragend_pc_erfolge" in quelle(*n))

print("Test 2: die Seite")
py = os.environ.get("DRAGEND_PY_TK") or sys.executable
bilder = [a for a in sys.argv[1:] if os.path.isdir(a)]
umgebung = dict(os.environ)
if os.environ.get("DRAGEND_WINSTUB"):
    umgebung["PYTHONPATH"] = os.environ["DRAGEND_WINSTUB"]
for sprache in [a for a in sys.argv[1:] if a in ("de", "en")] or ["de"]:
    o = os.path.join(W, sprache)
    os.mkdir(o)
    an = os.path.join(o, "an.json")
    with open(an, "w", encoding="utf-8") as f:
        json.dump({"ordner": o, "sprache": sprache,
                   "bilder": bilder[0] if bilder else ""}, f)
    r = subprocess.run([py, os.path.join(
        HIER, "_dragend_pc_erfolge_probe.py"), an], capture_output=True,
        text=True, encoding="utf-8", timeout=100, env=umgebung)
    try:
        e = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        e = {}
        check("Oberflaeche laeuft", False, str(r.returncode) + r.stdout[-300:]
              + r.stderr[-1500:])
    for n, wert in e.items():
        check("%s: %s" % (sprache, n), wert is True, wert)
    check("%s: alle Schritte gelaufen, ohne Meldung im Hintergrund"
          % sprache, len(e) >= 38 and "Traceback" not in r.stderr,
          (len(e), r.stderr[-1200:]))
shutil.rmtree(W, ignore_errors=True)
print("\n" + ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
