#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.2: die Seite "Anleitungen & Tests", mit fe/pc_lesen.py
(Build 480).

    python3 tools/test_dragend_pc_lesen.py [Ordner fuer Bilder] [de|en]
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
import dragend_pc_lesen as D                             # noqa: E402

W = tempfile.mkdtemp(prefix="pcle_")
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
check("Dateinamen, die Windows annimmt", [D.dateiname(*x) for x in (
    ("A: B/C?", "pdf"), ("..", "md"), ("x" * 300, "txt"))] == [
        "Dragend A_ B_C_.pdf", "Dragend Anleitung.txt",
        "Dragend " + "x" * 120 + ".txt"])
for art in ("exe", "", "PDF ", "bat"):
    try:
        D.dateiname("x", art)
        check("Art %r abgelehnt" % art, False)
    except ValueError:
        pass
q = quelle("frontend", "fe", "pc_lesen.py")
check("der MiSTer laedt hier nichts von Kultboy", "holen(" not in q
      and "finden(" not in q.replace("anleitung_finden(", ""))
for n in (("pc_tools", "bauen_pc.bat"),
          (".github", "workflows", "dragend_pc.yml")):
    check("steckt in der EXE: " + n[-1],
          "--hidden-import dragend_pc_lesen" in quelle(*n))

print("Test 1b: eine Liste darf dauern, gefragt wird nur einmal")
import http.server                                       # noqa: E402
import threading                                         # noqa: E402
import time                                              # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402

wege = []


class Langsam(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):                                    # noqa: N802
        wege.append(self.path.split("?")[0])
        time.sleep(1.5)
        try:
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"[]")
        except OSError:
            pass

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Langsam)
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
k = NETZ.Klient("127.0.0.1", srv.server_address[1], timeout=0.5)
check("Anleitungen und Spiele warten die Antwort ab",
      k.lesen("SNES") == [] and k.spiele("SNES") == [])
check("und fragen je genau einmal", wege == ["/api/lesen", "/api/spiele"],
      wege)
try:
    k.info()
    check("alles andere behaelt das kurze Zeitlimit", False)
except NETZ.Fehler:
    check("alles andere behaelt das kurze Zeitlimit",
          wege[2:] == ["/api/info"] * 2, wege)
srv.shutdown()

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
        HIER, "_dragend_pc_lesen_probe.py"), an], capture_output=True,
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
          % sprache, len(e) >= 28 and "Traceback" not in r.stderr,
          (len(e), r.stderr[-1200:]))
shutil.rmtree(W, ignore_errors=True)
print("\n" + ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
