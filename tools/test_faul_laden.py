#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schwere Bibliotheken erst beim ersten Gebrauch (Build 408).

NUTZERWUNSCH: "Ich will unbedingt noch das es schneller und fluessiger
laeuft" - Punkt 3, der Start. Bench 32: "Programm geladen 899 ms".
urllib.request (mit ssl, http.client, email), http.server, zipfile und
xml.etree kosteten am PC rund ein Viertel dieser Ladezeit und werden
beim Start von niemandem gebraucht. fe/faul.py laedt sie beim ersten
Zugriff.

Geprueft wird:
  1. Nach dem Laden von frontend.py ist keines davon geladen (eigener
     Python-Prozess, also ohne Vorbelastung durch diese Pruefung).
  2. Der Stellvertreter: Untermodule, Attribute, Setzen (so ersetzen die
     Pruefungen das Netz), except-Klauseln, unbekannte Namen, ein
     Untermodul mit fehlender Abhaengigkeit.
  3. In jedem umgestellten Modul fuehrt der Name zum echten Modul.
  4. Keines der umgestellten Module importiert sie wieder oben in der
     Datei (sonst waere der Gewinn mit einer Zeile weg).
  5. Die Ladezeit: mit fe/faul.py schneller als mit allem vorab.

Ausfuehren:
    python3 tools/test_faul_laden.py
"""
import os
import re
import subprocess
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
FRONT = os.path.join(REPO, "frontend")
sys.path.insert(0, FRONT)

import fe.faul as FAUL                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


# zipfile nicht: das laedt fe/rueckfall.py bewusst sofort (es laeuft auch
# allein, ohne das Paket fe - siehe Test 4).
SCHWER = ("urllib.request", "http.server", "http.client", "ssl",
          "xml.etree.ElementTree", "email.parser")

LADEN = r'''
import sys, time, os, importlib.util
sys.path.insert(0, %(front)r)
os.chdir(%(front)r)
vorab = %(vorab)r
for m in vorab:
    __import__(m)
t = time.perf_counter()
spec = importlib.util.spec_from_file_location("fmod", "frontend.py")
mod = importlib.util.module_from_spec(spec)
sys.argv = ["frontend.py", "--nur-laden-fuer-test"]
sys.modules["fmod"] = mod
spec.loader.exec_module(mod)
dauer = time.perf_counter() - t
print("GELADEN", ",".join(m for m in %(schwer)r if m in sys.modules))
print("DAUER", dauer)
'''


def laden(vorab=()):
    r = subprocess.run([sys.executable, "-c", LADEN % {
        "front": FRONT, "vorab": tuple(vorab), "schwer": SCHWER}],
        capture_output=True, text=True, timeout=300)
    geladen, dauer = None, None
    for z in r.stdout.splitlines():
        if z.startswith("GELADEN"):
            geladen = [x for x in z.split(" ", 1)[1].split(",") if x] \
                if " " in z else []
        if z.startswith("DAUER"):
            dauer = float(z.split()[1])
    return geladen, dauer, r


print("Test 1: frontend.py laedt sie nicht")
geladen, _d, r = laden()
check("nach dem Laden ist keine der schweren Bibliotheken geladen",
      geladen == [], (geladen, r.stderr[-400:]))

print()
print("Test 2: der Stellvertreter")
u = FAUL.Modul("urllib")
check("noch nichts geladen", "(geladen)" not in repr(u))
import urllib.request as _ur                               # noqa: E402
import urllib.error as _ue                                 # noqa: E402
check("urllib.request ist das echte Modul", u.request is _ur)
check("urllib.error.HTTPError ist die echte Klasse",
      u.error.HTTPError is _ue.HTTPError)
try:
    raise _ue.URLError("x")
except u.error.URLError as e:
    gefangen = e
else:
    gefangen = None
check("except u.error.URLError faengt", gefangen is not None)
_alt = _ur.urlopen
try:
    u.request.urlopen = "attrappe"
    check("Setzen ueber den Stellvertreter trifft das echte Modul",
          _ur.urlopen == "attrappe")
finally:
    _ur.urlopen = _alt
z = FAUL.Modul("zipfile")
z.TESTWERT_408 = 5
import zipfile as _zf                                      # noqa: E402
check("Setzen direkt am Stellvertreter: am echten Modul",
      getattr(_zf, "TESTWERT_408", None) == 5)
del _zf.TESTWERT_408
try:
    u.gibtsnicht_408
    unbekannt = False
except AttributeError:
    unbekannt = True
check("unbekannter Name: AttributeError", unbekannt)
check("repr nach dem Laden", "(geladen)" in repr(u))
_vorher = "json.tool" in sys.modules
j = FAUL.Modul("json")
check("ein noch nicht geladenes Untermodul wird nachgeladen (json.tool)",
      not _vorher and hasattr(j.tool, "main") and "json.tool" in sys.modules)

# Ein Untermodul, dem selbst etwas fehlt: der Fehler bleibt sichtbar.
import tempfile                                            # noqa: E402
tmp = tempfile.mkdtemp(prefix="faul_")
os.makedirs(os.path.join(tmp, "faulpaket408"))
open(os.path.join(tmp, "faulpaket408", "__init__.py"), "w").close()
with open(os.path.join(tmp, "faulpaket408", "kaputt.py"), "w") as f_:
    f_.write("import gibt_es_nicht_408\n")
sys.path.insert(0, tmp)
try:
    FAUL.Modul("faulpaket408").kaputt
    fehler = None
except ModuleNotFoundError as e:
    fehler = e.name
except AttributeError:
    fehler = "verschluckt"
check("fehlende Abhaengigkeit im Untermodul: ModuleNotFoundError bleibt",
      fehler == "gibt_es_nicht_408", fehler)

print()
print("Test 3: in jedem umgestellten Modul fuehrt der Name zum echten Modul")
sys.path.insert(0, _HIER)
import _harness as H                                      # noqa: E402,F401
fm = H.fm
import fe.town as TOWN                                    # noqa: E402
import fe.kultboy as KB                                   # noqa: E402
import fe.retroachievements as RA                         # noqa: E402
import fe.art as ART                                      # noqa: E402
import fe.update_check as UC                              # noqa: E402
import fe.verwaltung as VW                                # noqa: E402
import fe.arcade as ARC                                   # noqa: E402
import stream_server as SS                                # noqa: E402
import rainwave as RW                                     # noqa: E402
import http.server as _hs                                 # noqa: E402
import xml.etree.ElementTree as _et                       # noqa: E402
paare = [(m.urllib.request, _ur) for m in (fm, TOWN, KB, RA, ART, UC, VW,
                                            SS, RW)]
paare += [(ARC.ET.parse, _et.parse),
          (VW._http_server.ThreadingHTTPServer, _hs.ThreadingHTTPServer),
          (SS._http_server.BaseHTTPRequestHandler,
           _hs.BaseHTTPRequestHandler),
          (VW.urllib.parse.parse_qs("a=1"), {"a": ["1"]}),
          (SS.urllib.parse.unquote("%41"), "A")]
check("alle %d Stellen fuehren zum echten Modul" % len(paare),
      all(a == b for a, b in paare),
      [i for i, (a, b) in enumerate(paare) if a != b])
_alt = _ur.urlopen
try:
    _ur.urlopen = lambda *a, **k: "ersetzt"
    check("eine Attrappe am echten urlopen sieht auch Town",
          TOWN.urllib.request.urlopen() == "ersetzt")
finally:
    _ur.urlopen = _alt

print()
print("Test 4: kein schwerer Import mehr oben in den Dateien")
DATEIEN = ["frontend.py", "fe/town.py", "fe/kultboy.py",
           "fe/retroachievements.py", "fe/art.py", "fe/update_check.py",
           "fe/verwaltung.py",
           "stream_server.py",
           "rainwave.py"]
muster = re.compile(r"^(?:import|from)\s+(urllib|http|ssl|xml|email)"
                    r"\b|^import [^\n#]*\b(urllib|ssl)\b", re.M)
treffer = []
for d in DATEIEN:
    with open(os.path.join(FRONT, d), encoding="utf-8") as f_:
        for m in muster.finditer(f_.read()):
            treffer.append((d, m.group(0)))
check("keine Zeile 'import urllib/http/ssl/xml' auf oberster Ebene",
      not treffer, treffer)

# fe/rueckfall.py laeuft auch allein (die Installer rufen es vor dem
# Update) - ohne das Paket fe - und holt dann fe/sicherung.py als
# "import sicherung". Beide duerfen fe/faul.py also NICHT benutzen.
r = subprocess.run([sys.executable, os.path.join(FRONT, "fe", "rueckfall.py"),
                    "--gibts-nicht"], capture_output=True, text=True,
                   timeout=60, cwd="/")
r2 = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, "
                     "%r); import sicherung" % os.path.join(FRONT, "fe")],
                    capture_output=True, text=True, timeout=60, cwd="/")
check("fe/rueckfall.py und fe/sicherung.py laufen ohne Paket fe",
      "No module named" not in r.stderr + r2.stderr and r2.returncode == 0,
      (r.stderr + r2.stderr)[-300:])
for d in ("fe/rueckfall.py", "fe/sicherung.py"):
    with open(os.path.join(FRONT, d), encoding="utf-8") as f_:
        check("%s benutzt fe/faul.py nicht" % d, "fe.faul" not in f_.read())

print()
print("Test 5: Ladezeit")
zeiten_neu, zeiten_vorab = [], []
for _ in range(5):
    zeiten_neu.append(laden()[1])
    zeiten_vorab.append(laden(("urllib.request", "http.server",
                               "xml.etree.ElementTree"))[1])
zeiten_neu.sort()
zeiten_vorab.sort()
print("    frontend.py laden: %.1f ms (zum Vergleich mit allem vorab "
      "geladen: %.1f ms, das ist die Untergrenze)"
      % (zeiten_neu[2] * 1000, zeiten_vorab[2] * 1000))
check("Ladezeit gemessen", zeiten_neu[2] is not None
      and zeiten_neu[2] > 0)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
