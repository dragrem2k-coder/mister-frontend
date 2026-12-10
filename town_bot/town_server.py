#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town Bot - der HTTP-Teil (Build 400). Nur Standardbibliothek.

Nimmt die Anfragen von Dragend an und reicht sie an town_kern.Api
weiter. Laeuft in eigenen Faeden neben Discord. Jede Verbindung hat
ein Zeitlimit; ein zu grosser Koerper wird gar nicht erst gelesen.
"""
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import town_kern as K

PORT = 8091


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _handler(api):
    class H(BaseHTTPRequestHandler):
        timeout = 10
        server_version = "DragendTownBot/" + K.VERSION
        sys_version = ""

        def log_message(self, *a):          # nichts ins Fenster
            pass

        def _antwort(self, status, daten):
            roh = json.dumps(daten, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type",
                             "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(roh)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(roh)

        def _kopf(self):
            return {k.lower(): v for k, v in self.headers.items()}

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                return self._antwort(200, {"dienst": "Dragend Town Bot",
                                           "version": K.VERSION})
            status, daten = api.anfrage("GET", self.path, self._kopf(), b"",
                                        self.client_address[0])
            self._antwort(status, daten)

        def do_POST(self):
            try:
                laenge = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                laenge = -1
            if laenge < 0 or laenge > K.MAX_KOERPER:
                self.close_connection = True
                return self._antwort(413, {"fehler": "zu gross"})
            koerper = self.rfile.read(laenge) if laenge else b""
            status, daten = api.anfrage("POST", self.path, self._kopf(),
                                        koerper, self.client_address[0])
            self._antwort(status, daten)

    return H


class TownServer(object):
    def __init__(self, api, port=PORT, host="0.0.0.0"):
        self.api = api
        self.port = port
        self.host = host
        self._httpd = None

    def start(self):
        self._httpd = _Server((self.host, self.port), _handler(self.api))
        self.port = self._httpd.server_address[1]
        threading.Thread(target=self._httpd.serve_forever,
                         daemon=True).start()
        return self.port

    def stop(self):
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None


def lan_adresse():
    """Die Adresse dieses PCs im Heimnetz (ohne etwas zu senden)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))          # TEST-NET, nichts geht raus
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()
