#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 447: Kultboy hat zugestimmt - Dragend meldet sich mit Namen.

Mail des Betreibers vom 23.12.2026: die Scans unter /gfx/ sind in Ordnung,
die robots.txt gilt den Crawlern, und er fragt nach dem User-Agent, um ihn
freizugeben.

  1  was wirklich beim Server ankommt (eigener HTTP-Server)
  2  Absagen: gesperrt, gerade nicht, Seite weg - mit Ray-ID
  3  eine Sperre loescht die gemerkte Seite des Spiels nicht mehr
"""
import http.server
import os
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.kultboy as KB                                         # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


TMP = tempfile.mkdtemp(prefix="kb447_")
KB.ORDNER = TMP
KB.AN_FLAG = os.path.join(TMP, "kultboy_an")
KB.ZUORDNUNG_FILE = os.path.join(TMP, "zuordnung.json")

GESEHEN = []
ANTWORT = [200, {}]


class Seite(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        GESEHEN.append((self.path, self.headers.get_all("User-Agent")))
        self.send_response(ANTWORT[0])
        for k, v in ANTWORT[1].items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b"hallo")

    def log_message(self, *_a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 0), Seite)
threading.Thread(target=srv.serve_forever, daemon=True).start()
KB.BASIS = "http://127.0.0.1:%d" % srv.server_port
for k in ("http_proxy", "HTTP_PROXY"):
    os.environ.pop(k, None)

print("Test 1: der Name beim Server")
check("die Seite kommt an", KB.holen(KB.uebersicht_url(338)) == b"hallo")
check("genau der abgesprochene Name, einmal", GESEHEN[-1][1] == [
    "Dragend/5 (+https://github.com/dragrem2k-coder/mister-frontend)"],
    GESEHEN[-1])

print("Test 2: Absagen")


def absage(code, kopf=None):
    ANTWORT[:] = [code, kopf or {}]
    try:
        KB.holen(KB.uebersicht_url(338))
    except KB.KultboyFehler as e:
        return e.art, str(e)
    return None


check("403 heisst gesperrt, mit Ray-ID", absage(403, {"cf-ray": "8abc-FRA"})
      == ("gesperrt", "HTTP 403, Cloudflare-Ray-ID 8abc-FRA"))
check("ohne Cloudflare ohne Ray-ID", absage(403) == ("gesperrt", "HTTP 403"))
check("429 und 503: gerade nicht", absage(429)[0] == "zeit"
      and absage(503)[0] == "zeit")
check("404: die Seite gibt es nicht", absage(404)[0] == "seite")

print("Test 3: am Fernseher")
fe = H.make_frontend(page=1, titles=["Turrican II"])
fe._kultboy_netz = lambda: True


class KeineTaste(object):
    """Der Pruefstand friert die Uhr ein - das echte read_action() kaeme
    dort nie zurueck, wenn der Abruf laenger dauert als ein Wimpernschlag."""
    def __init__(self, echt):
        self._echt = echt

    def read_action(self, timeout=None, **_k):
        time.sleep(0.01)
        return None

    def __getattr__(self, name):
        return getattr(self._echt, name)


fe.inp = KeineTaste(fe.inp)
texte, log = [], []
fe._kultboy_hinweis = texte.append
g = type(fe)._kultboy_fehlertext.__globals__
log_alt, g["LOG"] = g["LOG"], log.append


def ablauf(code, kopf=None):
    ANTWORT[:] = [code, kopf or {}]
    KB.zuordnung_merken("AMIGA", "Turrican II", 338)
    del texte[:], log[:]
    fe._kultboy_ablauf("AMIGA", "Turrican II")
    return texte[-1], KB.zuordnung("AMIGA", "Turrican II")


text, nr = ablauf(403, {"cf-ray": "8abc-FRA"})
check("gesperrt: eigene Meldung", text == fm.t("kb_fehler_gesperrt"), text)
check("die gemerkte Seite bleibt", nr == 338, nr)
check("der Grund mit Ray-ID im Protokoll",
      any("gesperrt" in z and "8abc-FRA" in z for z in log), log)
check("gerade nicht erreichbar: sie bleibt auch", ablauf(503)[1] == 338)
check("Seite wirklich weg: dann wird neu gesucht", ablauf(404)[1] is None)
g["LOG"] = log_alt
srv.shutdown()

print()
if fehler:
    print("ROT: %d" % len(fehler))
    for x in fehler:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
