#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Bildschirmspiegel ist weg (Build 472), das Stream-Overlay bleibt.

  1. Kein Rest im Programm, im Menue und in den Erklaerungen.
  2. Der Server kennt /mirror und /screen.png nicht mehr, alles andere schon.
  3. Beim Start laeuft kein Faden mehr, der Bilder packt - auch dann nicht,
     wenn die alte Freigabedatei noch auf der Karte liegt.
  4. Die Anleitungen schicken niemanden mehr dorthin.

Ausfuehren:
    python3 tools/test_spiegel_weg_472.py
"""
import os
import re
import sys
import tempfile
import threading
import urllib.error
import urllib.request

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
sys.path.insert(0, os.path.join(_REPO, "frontend"))
import stream_server as S                                # noqa: E402
import fe.menue_ordnung as MO                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def text(*teile):
    with open(os.path.join(_REPO, *teile), encoding="utf-8") as f:
        return f.read()


print("Test 1: kein Rest")
WEG = re.compile(r"screen_mirror|spiegel_hinweis|stream_mirror|publish_screen"
                 r"|_screen_png|flip_event|/mirror\b|/screen\.png|"
                 r"[Bb]ildschirm-?[Ss]piegel|[Ss]creen mirror")
reste = []
for d, unter, dateien in os.walk(os.path.join(_REPO, "frontend")):
    unter[:] = [u for u in unter if u != "__pycache__"]
    for n in dateien:
        if n.endswith((".py", ".html", ".json", ".sh")) \
                and n != "LATEST_BUILD.json":   # nennt, was entfallen ist
            for nr, z in enumerate(text(os.path.relpath(
                    os.path.join(d, n), _REPO)).splitlines(), 1):
                if WEG.search(z):
                    reste.append("%s:%d" % (n, nr))
check("im Programm", not reste, reste)
check("die Seite selbst", not os.path.exists(
    os.path.join(_REPO, "frontend", "stream_mirror.html")))
check("Netzwerk & Stream: das Overlay ist noch da", any(
    "stream_overlay" in repr(o) and "verwaltung_pin" in repr(o)
    for o in MO.ORDNUNG) if hasattr(MO, "ORDNUNG") else "stream_overlay"
    in text("frontend", "fe", "menue_ordnung.py"))

print()
print("Test 2: der Server")
w = tempfile.mkdtemp(prefix="spiegel472_")
srv = S.StreamServer(w, port=0, host="127.0.0.1",
                     config_path=os.path.join(w, "c.json"))
gestartet = srv.start()
check("er startet", bool(gestartet))
port = srv._httpd.server_address[1]


def holen(pfad):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d%s" % (port, pfad),
                                    timeout=5) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


for p in ("/", "/overlay", "/admin", "/state", "/config"):
    check(p + " geht", holen(p)[0] == 200)
for p in ("/mirror", "/screen.png"):
    check(p + " gibt es nicht mehr", holen(p)[0] == 404)
check("Cover kommen weiter als PNG",
      S._encode_png(1, 1, b"\1\2\3\xff")[:4] == b"\x89PNG")
srv.stop()

print()
print("Test 3: beim Start")
fm = H.fm


class Server(object):
    geht = True

    def __init__(self, *a, **k):
        pass

    def start(self):
        return self.geht


echt_server, echt_da = fm.StreamServer, os.path.exists
fm.StreamServer = Server
H.set_screen(320, 240)
f = H.make_frontend(page=0)
f.stream = None
faeden = []
echt_faden = threading.Thread.start
threading.Thread.start = lambda self: faeden.append(self)
os.path.exists = lambda p: True if "mirror" in str(p) else echt_da(p)
try:
    f._stream_beim_start()
    check("der Server haengt am Frontend", isinstance(f.stream, Server))
    check("kein Faden daneben", faeden == [], faeden)
    f.stream, Server.geht = None, False
    f._stream_beim_start()
    check("startet er nicht, bleibt es leer", f.stream is None)
finally:
    fm.StreamServer, os.path.exists = echt_server, echt_da
    threading.Thread.start = echt_faden
gen = f.fb.flip_gen
f.fb.flip()
check("die Bilder werden weiter gezaehlt", f.fb.flip_gen == gen + 1)

print()
print("Test 4: die Anleitungen")
ohne = []
for n in ("README.md", "README_DE.md", "docs/HANDBUCH.md", "docs/MANUAL_EN.md",
          "docs/dragend_mit_dem_pc_source.html",
          "docs/dragend_with_the_pc_source_en.html",
          "docs/obs_source.html", "docs/obs_source_en.html",
          "docs/FUNKTIONSLISTE.md", "docs/FEATURE_LIST_EN.md",
          "docs/Dragend_System_erklaert.html",
          "docs/Dragend_System_explained_EN.html"):
    q = text(*n.split("/"))
    if "/mirror" in q or "screen_mirror" in q:
        ohne.append(n)
check("niemand wird mehr hingeschickt", not ohne, ohne)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alles in Ordnung.")
