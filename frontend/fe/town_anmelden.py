#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bei der Dragend Town anmelden, ohne Discord (Build 477, Bot ab 2.4).

NUTZER: "kann man das so einrichten, dass man auch ohne Discord chatten
kann, Nachrichten verschicken kann?"

Gebraucht werden zwei Dinge: die Adresse der Town (vom Betreiber) und ein
Spitzname. Den Schluessel denkt sich Dragend selbst aus und schickt ihn dem
Bot einmal mit. Geht die Antwort unterwegs verloren, gilt derselbe
Schluessel beim naechsten Versuch noch: Der Bot nimmt denselben Namen mit
demselben Schluessel wieder an. Deshalb merkt sich dieses Modul einen
Schluessel, bis er gespeichert ist.

Der Schluessel steht nie im Protokoll, die Adresse auch nicht.
Benutzt vom Bildschirm am Fernseher (frontend.py) und von der Verwaltung im
Browser (fe/verwaltung.py). Nur Standardbibliothek.
"""
import json
import secrets
import urllib.error
import urllib.request

from fe import town as TOWN
from fe.log import LOG

NAME_MIN = 2
PORT = 8091
# Warum es nicht ging. Dazu gehoert je ein Text "town_an_<grund>".
GRUENDE = ("adresse", "name", "vergeben", "zu", "alt", "fremd", "weg",
           "oft", "voll", "speichern", "fehler")
# Was andere sehen duerfen: Schalter, die beim Anmelden gesetzt werden
SICHTBAR = {"alles": {"tafel": True, "spielt": True},
            "online": {"tafel": True, "spielt": False},
            "nichts": {"tafel": False, "spielt": False}}

_offen = {}                     # (Server, Name) -> noch nicht gespeichert


def kandidaten(text):
    """Die Adressen, die gemeint sein koennen, die wahrscheinlichste zuerst.
    Wer "http://" oder den Port weglaesst, kommt trotzdem an."""
    text = (text or "").strip().rstrip("/") if isinstance(text, str) else ""
    if not text:
        return []
    if "://" in text:
        roh = [text]
    else:
        rechner, punkt, port = text.rpartition(":")
        hat_port = bool(punkt) and port.isdigit() and not rechner.endswith(":")
        if hat_port:
            roh = ["http://" + text]
            if port == "443":
                roh.insert(0, "https://" + rechner)
        elif any(c.isalpha() for c in text) and "." in text \
                and not text.startswith("["):
            roh = ["https://" + text, "http://%s:%d" % (text, PORT)]
        else:
            roh = ["http://%s:%d" % (text, PORT)]
    raus = []
    for r in roh:
        s = TOWN.server_saeubern(r)
        if s and s not in raus:
            raus.append(s)
    return raus


def _anfrage(url, daten=None, timeout=6.0, oeffnen=None):
    """-> (Status, dict). Status 0: niemand da."""
    kopf = {"User-Agent": TOWN.USER_AGENT}
    roh = None
    if daten is not None:
        roh = json.dumps(daten).encode("utf-8")
        kopf["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=roh, headers=kopf,
                                 method="GET" if daten is None else "POST")
    try:
        with (oeffnen or urllib.request.urlopen)(req, timeout=timeout) as r:
            status, text = getattr(r, "status", 200), r.read(65536)
    except urllib.error.HTTPError as e:
        try:
            status, text = e.code, e.read(65536)
        except (OSError, ValueError, AttributeError):
            status, text = e.code, b""
    except (urllib.error.URLError, OSError, ValueError):
        return 0, {}
    try:
        antwort = json.loads(text.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        antwort = {}
    return status, antwort if isinstance(antwort, dict) else {}


def suchen(text, timeout=6.0, oeffnen=None):
    """Steht unter dieser Adresse eine Town, bei der man sich anmelden kann?
    -> (Server, None) oder (None, Grund)."""
    liste = kandidaten(text)
    if not liste:
        return None, "adresse"
    grund = "weg"
    for server in liste:
        status, a = _anfrage(server + "/", timeout=timeout, oeffnen=oeffnen)
        if status == 0:
            continue
        if status != 200 or "Town" not in str(a.get("dienst") or ""):
            grund = "fremd"
            continue
        if "anmelden" not in a:
            return None, "alt"
        return (server, None) if a["anmelden"] else (None, "zu")
    return None, grund


def anmelden(server, name, timeout=8.0, oeffnen=None):
    """-> (Schluessel, None) oder (None, Grund). server kommt aus suchen()."""
    name = TOWN.name_saeubern(name)
    server = TOWN.server_saeubern(server)
    if not server:
        return None, "adresse"
    if len(name) < NAME_MIN:
        return None, "name"
    schluessel = _offen.setdefault((server, name), secrets.token_urlsafe(32))
    status, a = _anfrage(server + "/api/anmelden",
                         {"name": name, "schluessel": schluessel},
                         timeout=timeout, oeffnen=oeffnen)
    if status == 200 and a.get("ok"):
        return schluessel, None
    LOG("Town: Anmelden ging nicht (%s)" % status)
    if status == 400:
        return None, "name" if a.get("fehler") == "name" else "fehler"
    return None, {0: "weg", 403: "zu", 404: "alt", 409: "vergeben",
                  429: "oft", 507: "voll"}.get(status, "fehler")


def einrichten(adresse, name, sichtbar="online", post=True, pfad=None,
               timeout=8.0, oeffnen=None):
    """Alles in einem: Town finden, anmelden, in town.json eintragen.
    -> (True, None) oder (False, Grund). Bei einem Fehler bleibt die
    bisherige Einrichtung, wie sie ist."""
    server, grund = suchen(adresse, timeout=timeout, oeffnen=oeffnen)
    if not server:
        return False, grund
    schluessel, grund = anmelden(server, name, timeout=timeout,
                                 oeffnen=oeffnen)
    if not schluessel:
        return False, grund
    d = TOWN.laden(pfad)
    d.update(server=server, schluessel=schluessel,
             name=TOWN.name_saeubern(name), post=bool(post), dm=False)
    d.update(SICHTBAR.get(sichtbar, SICHTBAR["online"]))
    if not TOWN.speichern(d, pfad):
        return False, "speichern"
    _offen.pop((server, TOWN.name_saeubern(name)), None)
    LOG("Town: angemeldet")
    return True, None


def abmelden(pfad=None, oeffnen=None):
    """Sich beim Bot mit allen Daten loeschen und die Verbindung aus
    town.json nehmen. -> (True, None) oder (False, Status). Kennt der Bot
    den Schluessel ohnehin nicht (401), faellt nur die Verbindung weg."""
    d = TOWN.laden(pfad)
    if TOWN.modus(d) != "bot":
        return False, 0
    ok, status, _a = TOWN.bot_anfrage(d["server"], d["schluessel"],
                                      "/api/abmelden", {}, oeffnen=oeffnen)
    if not ok and status != 401:
        return False, status
    d["server"] = d["schluessel"] = ""
    return (True, None) if TOWN.speichern(d, pfad) else (False, "speichern")
