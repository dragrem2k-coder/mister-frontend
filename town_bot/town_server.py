#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town Bot - der HTTP-Teil (Build 400). Nur Standardbibliothek.

Nimmt die Anfragen von Dragend an und reicht sie an town_kern.Api
weiter. Laeuft in eigenen Faeden neben Discord. Jede Verbindung hat
ein Zeitlimit; ein zu grosser Koerper wird gar nicht erst gelesen.
"""
import ipaddress
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import town_kern as K

PORT = 8091


def echte_ip(direkt, weitergeleitet):
    """Build 407 (Bot 1.6): von wem eine Anfrage wirklich kommt.

    Laeuft der Bot hinter Tailscale Funnel (oder spaeter hinter Caddy auf
    einem Server), kommt JEDE Verbindung von 127.0.0.1 - die Sperre nach
    zehn Fehlversuchen traefe dann alle Mitspieler zugleich, sobald einer
    (oder ein Fremder) falsch klopft. Ein solcher Vorschalter haengt die
    Adresse des Absenders hinten an "X-Forwarded-For" an. Geglaubt wird
    das NUR, wenn die Verbindung selbst vom eigenen Rechner kommt (sonst
    koennte sich jeder im Netz eine Adresse ausdenken), und nur der
    LETZTE Eintrag - die davor kann der Absender selbst mitschicken."""
    try:
        if not ipaddress.ip_address(direkt).is_loopback:
            return direkt
    except ValueError:
        return direkt
    letzter = (weitergeleitet or "").split(",")[-1].strip()
    try:
        return str(ipaddress.ip_address(letzter))
    except ValueError:
        return direkt


_TAILSCALE = ipaddress.ip_network("100.64.0.0/10")


def sicherer_weg(direkt):
    """Build 426 (Bot 2.1): kommt die Verbindung so, dass ein Geheimnis sie
    nicht im Klartext durchs Internet verlaesst? Ja vom eigenen Rechner
    (Tailscale Funnel, Caddy: HTTPS endet dort), aus dem Heimnetz und ueber
    Tailscale (verschluesselt). Nein bei einer Portfreigabe aus dem
    Internet (unverschluesseltes HTTP)."""
    try:
        a = ipaddress.ip_address(direkt)
    except ValueError:
        return False
    if getattr(a, "ipv4_mapped", None) is not None:
        a = a.ipv4_mapped
    if a.is_loopback or a.is_link_local:
        return True
    if a.version == 4 and a in _TAILSCALE:
        return True
    return a.is_private and not a.is_unspecified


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

        def _ip(self):
            return echte_ip(self.client_address[0],
                            self.headers.get("X-Forwarded-For"))

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                # Bot 2.4: "anmelden" - geht es ohne Discord? Danach
                # richten sich Dragend und Dragend PC.
                return self._antwort(200, {
                    "dienst": "Dragend Town Bot", "version": K.VERSION,
                    "anmelden": api.daten.anmelden_offen(),
                    "discord": api.discord})
            status, daten = api.anfrage("GET", self.path, self._kopf(), b"",
                                        self._ip())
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
            status, daten = api.anfrage(
                "POST", self.path, self._kopf(), koerper, self._ip(),
                sicher=sicherer_weg(self.client_address[0]))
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
