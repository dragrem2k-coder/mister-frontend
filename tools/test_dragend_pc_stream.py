#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.1: die Seite "Streamer", gegen den echten Overlay-Server.

    python3 tools/test_dragend_pc_stream.py [Ordner fuer Bilder] [de|en]
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_stream as D                            # noqa: E402

W = tempfile.mkdtemp(prefix="pcst_")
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
check("beide Sprachen vollstaendig, gleich viele Luecken", set(de) == set(en)
      and all(de[n].count("%s") == en[n].count("%s") for n in de),
      set(de) ^ set(en))
srv, stq = quelle("frontend", "stream_server.py"), quelle(
    "frontend", "fe", "streamer.py")
check("jeden Schalter gibt es am MiSTer", all(
    re.search(r'^    "%s":' % n, srv, re.M) for n in D.WERTE))
check("die spaeteren Schalter sind bekannt", set(D.AB) < set(D.SCHALTER))
check("jeden Knopf gibt es am MiSTer", all('"%s"' % n in stq
                                           for n in D.AKTIONEN))
check("dieselbe Regel fuer den Kanal", D.KANAL.pattern in stq)
check("derselbe Port", "STREAM_PORT = %d" % D.PORT
      in quelle("frontend", "frontend.py"))
check("Kanalnamen", [D.kanal_name(x) for x in (
    " #Dragrem ", "https://twitch.tv/a_b/", "", None, "x", "a b")]
    == ["dragrem", "a_b", "", "", None, None])
check("Zeiten", [D.zeit_text(x) for x in (0, 59999, 61000, 3725000, -5)]
      == ["0:00", "0:59", "1:01", "1:02:05", "0:00"])
check("nie das OBS-Passwort", D.nur_unsere(
    {"obs_password": "x", "show_pad": True}) == {"show_pad": True}
    and D.nur_unsere([1]) == {})
for n in (("pc_tools", "bauen_pc.bat"),
          (".github", "workflows", "dragend_pc.yml")):
    check("steckt in der EXE: " + n[-1],
          "--hidden-import dragend_pc_stream" in quelle(*n))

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
    r = subprocess.run([py, os.path.join(HIER, "_dragend_pc_stream_probe.py"),
                        an], capture_output=True, text=True,
                       encoding="utf-8", timeout=100, env=umgebung)
    try:
        e = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        e = {}
        check("Oberflaeche laeuft", False, str(r.returncode) + r.stdout[-300:]
              + r.stderr[-1500:])
    for n, wert in e.items():
        check("%s: %s" % (sprache, n), bool(wert), wert)
    check("%s: alle Schritte gelaufen, ohne Meldung im Hintergrund"
          % sprache, len(e) >= 40 and "Traceback" not in r.stderr,
          (len(e), r.stderr[-1200:]))
shutil.rmtree(W, ignore_errors=True)
print("\n" + ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
