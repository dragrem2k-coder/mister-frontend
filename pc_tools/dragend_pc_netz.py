#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - die Verbindung zum MiSTer (Build 391).

Spricht mit der "Verwaltung im Browser" des Frontends (fe/verwaltung.py,
Port 8090) - genau die Schnittstelle, die auch die Webseite benutzt.
Kein SSH, kein Root-Passwort: was die Seite darf, darf dieses Programm,
und nicht mehr (nur Heimnetz, PIN auf Wunsch, jede Aenderung mit dem
Kopf "X-Dragend").

Nur Standardbibliothek.
"""
import http.client
import ipaddress
import json
import os
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

PORT = 8090


class Fehler(Exception):
    """Der MiSTer hat abgelehnt oder ist nicht erreichbar."""

    def __init__(self, text, status=0):
        Exception.__init__(self, text)
        self.status = status


class PinNoetig(Fehler):
    pass


class Gesperrt(Fehler):
    pass


class Veraltet(Fehler):
    """Der MiSTer kennt diese Anfrage nicht - sein Frontend ist aelter
    als dieses Programm (Build 394)."""


# So lange darf eine Spieleliste dauern. Direkt nach dem Einschalten liest
# der MiSTer die Ordner von der kalten Platte, am Geraet bis 43 s gemessen.
# Mit den ueblichen 30 s fragte das Programm mittendrin noch einmal.
WARTEN_LISTE = 150
# Fuer diese beiden Fragen merkt sich der MiSTer die Spiele 120 s lang
# (SPIELE_MERKEN in fe/verwaltung.py): (Host, Port, System) -> zuletzt
# gefragt. Wer bald darauf fragt, bekommt vielleicht alte Namen.
GEFRAGT = {}


class Klient(object):
    """Eine Verbindung je Faden (Keep-Alive), bei Fehlern neu."""

    def __init__(self, host, port=PORT, pin="", timeout=30):
        self.host = str(host or "").strip()
        self.port = int(port)
        self.pin = str(pin or "")
        self.timeout = timeout
        self._lokal = threading.local()

    # ----------------------------------------------------------- roh
    def _verbindung(self, neu=False):
        c = getattr(self._lokal, "c", None)
        if c is None or neu:
            if c is not None:
                try:
                    c.close()
                except Exception:                        # noqa: BLE001
                    pass
            c = http.client.HTTPConnection(self.host, self.port,
                                           timeout=self.timeout)
            self._lokal.c = c
        return c

    def schliessen(self):
        c = getattr(self._lokal, "c", None)
        if c is not None:
            c.close()
            self._lokal.c = None

    def anfrage(self, methode, pfad, body=None, kopf=None, groesse=None,
                warten=None):
        """(status, bytes). body: bytes, eine Datei (dann groesse) oder
        None. Netzfehler -> Fehler; 401 -> PinNoetig; 429 -> Gesperrt;
        sonst nicht 200 -> Fehler mit dem Text des MiSTer.
        warten: Sekunden bis zur Antwort, wenn es laenger dauern darf."""
        k = {"X-Dragend": "1"}
        if self.pin:
            k["X-Dragend-PIN"] = self.pin
        if kopf:
            k.update(kopf)
        if groesse is not None:
            k["Content-Length"] = str(groesse)
        wiederholbar = body is None or isinstance(body, (bytes, bytearray))
        for versuch in (0, 1):
            # eine Datei laesst sich nicht noch einmal senden - dafuer
            # gleich eine frische Verbindung
            c = self._verbindung(neu=versuch > 0 or not wiederholbar)
            try:
                if c.sock is None:
                    c.connect()
                c.sock.settimeout(warten or self.timeout)
                c.request(methode, pfad, body=body, headers=k)
                r = c.getresponse()
                daten = r.read()
                if r.getheader("Connection", "").lower() == "close":
                    self._verbindung(neu=True)
                break
            except (OSError, http.client.HTTPException) as e:
                self._verbindung(neu=True)
                # eine liegengebliebene Keep-Alive-Verbindung: einmal neu
                if versuch or not wiederholbar:
                    raise Fehler("%s nicht erreichbar: %s" % (self.host, e))
        if r.status == 401:
            raise PinNoetig("PIN noetig", 401)
        if r.status == 429:
            raise Gesperrt("zu viele falsche PINs", 429)
        if r.status != 200:
            text = ""
            try:
                text = json.loads(daten.decode("utf-8")).get("fehler", "")
            except (ValueError, AttributeError):
                text = daten[:200].decode("utf-8", "replace")
            # "unbekannt" sagt die Verwaltung zu einer Anfrage, die sie
            # nicht kennt - ein Frontend, das aelter ist als das Programm
            if r.status == 404 and text == "unbekannt" \
                    and pfad.startswith("/api/"):
                raise Veraltet("Frontend auf dem MiSTer zu alt fuer %s"
                               % pfad.split("?", 1)[0], 404)
            raise Fehler(text or ("HTTP %d" % r.status), r.status)
        return r.status, daten

    def json(self, methode, pfad, daten=None, warten=None):
        body = None
        kopf = None
        if daten is not None:
            body = json.dumps(daten).encode("utf-8")
            kopf = {"Content-Type": "application/json"}
        return json.loads(self.anfrage(methode, pfad, body, kopf,
                                       warten=warten)[1].decode("utf-8"))

    # ------------------------------------------------------- Anfragen
    def info(self):
        return self.json("GET", "/api/info")

    def systeme(self):
        return self.json("GET", "/api/systeme")

    def spiele(self, sk):
        return self.json("GET", "/api/spiele?sys=" + quote(sk),
                         warten=WARTEN_LISTE)

    def starten(self, sk, pfad):
        return self.json("POST", "/api/start", {"sys": sk, "pfad": pfad})

    def loeschen(self, sk, pfad):
        return self.json("POST", "/api/loeschen", {"sys": sk, "pfad": pfad})

    def statistik(self):
        return self.json("GET", "/api/statistik")

    def bewertungen(self):
        return self.json("GET", "/api/bewertungen")

    def cover_bild(self, sk, name):
        """Die Bytes des Covers zu einem Spielnamen - oder None (keins)."""
        try:
            return self.anfrage("GET", "/api/cover_bild?sys=%s&name=%s" % (
                quote(sk), quote(name)))[1]
        except Veraltet:
            raise
        except Fehler as e:
            if e.status == 404:
                return None
            raise

    # Miniaturen
    def miniaturen(self):
        return self.json("GET", "/api/miniaturen")

    def auftrag_anfordern(self):
        return self.json("POST", "/api/miniaturen_auftrag", {})

    def teil(self, von, anzahl, pfade=False):
        """pfade=True (Build 416): je Eintrag auch der Pfad ("p")."""
        d = {"von": von, "anzahl": anzahl}
        if pfade:
            d["pfade"] = True
        return self.json("POST", "/api/miniaturen_teil", d)

    def quelle(self, i):
        return self.anfrage("GET", "/api/miniatur_quelle?i=%d" % i)[1]

    def miniatur_ablegen(self, i, k, daten):
        r = self.anfrage("POST", "/api/miniatur?i=%d&k=%s" % (i, quote(k)),
                         bytes(daten))[1]
        return json.loads(r.decode("utf-8"))["ergebnis"]

    def miniaturen_ende(self, neu):
        return self.json("POST", "/api/miniaturen_ende", {"neu": int(neu)})

    def mini_neu(self, sk, namen):
        """Build 499: einen Auftrag nur fuer diese Spiele."""
        return self.json("POST", "/api/mini_neu", {"sys": sk, "namen":
                                                   list(namen)})["nr"]

    # Cover
    def cover_stand(self, sk):
        return self.json("GET", "/api/cover_stand?sys=" + quote(sk),
                         warten=WARTEN_LISTE)

    def cover_fehlend(self, sk, von, anzahl):
        """Build 417: die Spiele ohne Cover in Teilen (kurze Anfragen)."""
        GEFRAGT[self.host, self.port, sk] = time.monotonic()
        return self.json("GET", "/api/cover_fehlend?sys=%s&von=%d&anzahl=%d"
                         % (quote(sk), int(von), int(anzahl)))

    def cover_zuordnen(self, sk, namen):
        return self.json("POST", "/api/cover_zuordnen",
                         {"sys": sk, "dateien": list(namen)})

    def cover_hochladen(self, sk, pfad, daten, nur=None):
        """nur="hd"/"sd" (Build 416): nur in den Cover-Ordner dieser
        Betriebsart - sonst in beide."""
        zusatz = "&nur=%s" % quote(nur) if nur else ""
        return json.loads(self.anfrage(
            "POST", "/api/cover?sys=%s&pfad=%s%s" % (quote(sk), quote(pfad),
                                                     zusatz),
            bytes(daten))[1].decode("utf-8"))

    def boxart_laden(self, sk):
        return self.json("POST", "/api/boxart_laden", {"sys": sk})

    def boxart_stand(self):
        return self.json("GET", "/api/boxart_stand")

    def cover_lesen(self, sk, pfad):
        """Das Cover, das Dragend zu diesem Spiel zeigt - oder None."""
        try:
            return self.anfrage("GET", "/api/cover?sys=%s&pfad=%s" % (
                quote(sk), quote(pfad)))[1]
        except Veraltet:
            raise
        except Fehler as e:
            if e.status == 404:
                return None
            raise

    # Town (1.9)
    def town(self):
        return self.json("GET", "/api/town")

    def town_setzen(self, d):
        return self.json("POST", "/api/town", d)

    # Laufwerke, Sicherung, Fehlerbericht (1.9, MiSTer ab Build 477)
    def laufwerke(self):
        return self.json("GET", "/api/laufwerke")

    def bestand(self, sk, von, anzahl):
        return self.json("GET", "/api/bestand?sys=%s&von=%d&anzahl=%d" % (
            quote(sk), int(von), int(anzahl)))

    def sicherung_liste(self):
        return self.json("GET", "/api/sicherung_liste")

    def sicherung_teil(self, name, von):
        return self.anfrage("GET", "/api/sicherung_datei?name=%s&von=%d" % (
            quote(name), int(von)))[1]

    def sicherung_crc(self, name):
        return self.json("GET", "/api/sicherung_crc?name="
                         + quote(name))["crc"]

    def sicherung_dragend(self):
        return self.anfrage("GET", "/api/sicherung_dragend")[1]

    def _ablegen(self, weg, daten):
        return json.loads(self.anfrage("POST", weg, bytes(daten))[1]
                          .decode("utf-8"))["neu"]

    def spielstand(self, name, daten, zeit=0):
        """True: abgelegt. False: Es gab schon einen, der bleibt."""
        return self._ablegen("/api/spielstand?name=%s&zeit=%d" % (
            quote(name), int(zeit)), daten)

    def sicherung_ablegen(self, name, daten):
        return self._ablegen("/api/sicherung_ablegen?name=" + quote(name),
                             daten)

    # Build 478: Dateien und update_all
    def dateien_laufwerke(self):
        return self.json("GET", "/api/dateien")

    def dateien(self, lw, pfad, von=0):
        return self.json("GET", "/api/dateien?lw=%s&pfad=%s&von=%d" % (
            quote(lw), quote(pfad), int(von)))

    def datei_teil(self, lw, pfad, von):
        return self.anfrage("GET", "/api/datei?lw=%s&pfad=%s&von=%d" % (
            quote(lw), quote(pfad), int(von)))[1]

    def datei_hoch(self, lw, pfad, name, datei, zeit=0, ersetzen=False,
                   fortschritt=None):
        """Eine Datei hinaufschicken. -> "neu" oder "ersetzt"."""
        groesse = os.path.getsize(datei)
        with open(datei, "rb") as f:
            quelle = _Zaehler(f, fortschritt) if fortschritt else f
            roh = self.anfrage(
                "POST", "/api/datei_hoch?lw=%s&pfad=%s&name=%s&zeit=%d"
                "&ersetzen=%d" % (quote(lw), quote(pfad), quote(name),
                                  int(zeit), bool(ersetzen)),
                quelle, groesse=groesse)[1]
        return json.loads(roh.decode("utf-8"))["ergebnis"]

    def datei_tun(self, was, **angaben):
        """was: name, ordner, weg, zurueck"""
        return self.json("POST", "/api/datei_" + was, angaben)

    def datei_korb(self):
        return self.json("GET", "/api/datei_korb")

    def update_all(self):
        return self.json("GET", "/api/update_all")

    def update_all_starten(self):
        return self.json("POST", "/api/update_all", {})

    def update_all_taste(self, taste):
        return self.json("POST", "/api/update_all_taste", {"taste": taste})

    # Build 480: RetroAchievements
    def erfolge(self, neu=False):
        return self.json("GET", "/api/erfolge?neu=%d" % bool(neu))

    def erfolge_spiel(self, nr, neu=False):
        return self.json("GET", "/api/erfolge_spiel?nr=%d&neu=%d" % (
            int(nr), bool(neu)))

    def ra_symbol(self, name):
        """Das Icon vom MiSTer, oder None (hat er nicht)."""
        try:
            return self.anfrage("GET", "/api/ra_symbol?name="
                                + quote(name))[1]
        except Veraltet:
            raise
        except Fehler as e:
            if e.status == 404:
                return None
            raise

    # Build 480: Anleitungen und Heft-Tests
    def lesen(self, sk):
        GEFRAGT[self.host, self.port, sk] = time.monotonic()
        return self.json("GET", "/api/lesen?sys=" + quote(sk),
                         warten=WARTEN_LISTE)

    def spiel_lesen(self, sk, name):
        return self.json("GET", "/api/spiel_lesen?sys=%s&name=%s" % (
            quote(sk), quote(name)))

    def anleitung_teil(self, sk, name, von):
        return self.anfrage("GET", "/api/anleitung?sys=%s&name=%s&von=%d" % (
            quote(sk), quote(name), int(von)))[1]

    # Build 498: Bilder und Anleitungen aus dem Netz
    def docs_stand(self, sk):
        GEFRAGT[self.host, self.port, sk] = time.monotonic()
        return self.json("GET", "/api/docs_stand?sys=" + quote(sk),
                         warten=WARTEN_LISTE)

    def docs_da(self, sk, art, ordner):
        return self.json("GET", "/api/docs_da?sys=%s&art=%s&ordner=%s" % (
            quote(sk), quote(art), quote(ordner)), warten=WARTEN_LISTE)

    def docs_hoch(self, sk, art, ordner, name, daten):
        """True: abgelegt. False: Dort lag schon etwas, das bleibt."""
        return json.loads(self.anfrage(
            "POST", "/api/docs_hoch?sys=%s&art=%s&ordner=%s&name=%s" % (
                quote(sk), quote(art), quote(ordner), quote(name)),
            bytes(daten), warten=120)[1].decode("utf-8"))["neu"]

    def docs_ende(self, sk):
        return self.json("POST", "/api/docs_ende", {"sys": sk})

    def fehlerbericht(self):
        return self.anfrage("GET", "/api/fehlerbericht")[1]

    # ROMs
    def hochladen(self, sk, ziel, ordner, name, datei, ersetzen=False,
                  fortschritt=None):
        """Eine Datei hochladen (gestreamt). fortschritt(gesendet)."""
        groesse = os.path.getsize(datei)
        pfad = "/api/hochladen?sys=%s&ziel=%s&ordner=%s&name=%s%s" % (
            quote(sk), quote(ziel), quote(ordner or ""), quote(name),
            "&ersetzen=1" if ersetzen else "")
        with open(datei, "rb") as f:
            body = _Zaehler(f, fortschritt) if fortschritt else f
            r = self.anfrage("POST", pfad, body, groesse=groesse)[1]
        return json.loads(r.decode("utf-8"))


class _Zaehler(object):
    """Datei-Huelle, die beim Lesen mitzaehlt (Fortschritt)."""

    def __init__(self, f, melden):
        self.f = f
        self.melden = melden
        self.n = 0

    def read(self, n=-1):
        b = self.f.read(n)
        self.n += len(b)
        self.melden(self.n)
        return b


def host_und_port(text):
    """"192.168.178.160" -> (..., 8090); "mister:8091" -> ("mister",
    8091). Leer -> ("MiSTer", 8090)."""
    text = str(text or "").strip() or "MiSTer"
    if text.count(":") == 1:
        h, p = text.split(":")
        if p.isdigit() and 0 < int(p) < 65536 and h:
            return h, int(p)
    return text, PORT


# --------------------------------------------------------------- Suche
def eigene_adressen():
    """Die IPv4-Adressen dieses Rechners (ohne 127.x)."""
    raus = set()
    try:
        for a in socket.gethostbyname_ex(socket.gethostname())[2]:
            raus.add(a)
    except OSError:
        pass
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # verbindet nur "auf dem Papier" - es geht kein Paket hinaus
        s.connect(("192.0.2.1", 9))
        raus.add(s.getsockname()[0])
    except OSError:
        pass
    finally:
        s.close()
    return sorted(a for a in raus if not a.startswith("127."))


def netz_kandidaten(eigene):
    """Alle Adressen der /24-Netze der eigenen privaten Adressen - ohne
    die eigenen. Oeffentliche Netze werden nie abgesucht."""
    raus = []
    for a in eigene:
        try:
            ip = ipaddress.ip_address(a)
        except ValueError:
            continue
        if ip.version != 4 or not ip.is_private or ip.is_loopback \
                or ip.is_link_local:
            continue
        netz = ipaddress.ip_network(a + "/24", strict=False)
        for h in netz.hosts():
            s = str(h)
            if s not in eigene and s not in raus:
                raus.append(s)
    return raus


def pruefen(adresse, port=PORT, timeout=0.6):
    """Antwortet dort eine Dragend-Verwaltung? Dann ihr /api/info."""
    try:
        with socket.create_connection((adresse, port), timeout=timeout):
            pass
    except OSError:
        return None
    try:
        info = Klient(adresse, port, timeout=max(2.0, timeout * 3)).info()
    except (Fehler, ValueError):
        return None
    if isinstance(info, dict) and "pin" in info and "sprache" in info:
        return info
    return None


def suchen(adressen=None, port=PORT, timeout=0.6, faeden=64,
           fortschritt=None, abbruch=None):
    """[(adresse, info)] aller gefundenen MiSTer. Ohne Angabe: zuerst
    der Name "MiSTer", dann die /24-Netze dieses Rechners."""
    if adressen is None:
        adressen = []
        try:
            adressen.append(socket.gethostbyname("MiSTer"))
        except OSError:
            pass
        adressen += netz_kandidaten(eigene_adressen())
    adressen = list(dict.fromkeys(adressen))
    gefunden = []
    fertig = [0]
    sperre = threading.Lock()

    def eins(a):
        if abbruch is not None and abbruch.is_set():
            return
        info = pruefen(a, port, timeout)
        with sperre:
            fertig[0] += 1
            if info is not None:
                gefunden.append((a, info))
            if fortschritt:
                fortschritt(fertig[0], len(adressen))
    if adressen:
        with ThreadPoolExecutor(max_workers=max(1, min(faeden,
                                                       len(adressen)))) as ex:
            list(ex.map(eins, adressen))

    def schluessel(e):
        try:
            return (0, ipaddress.ip_address(e[0]))
        except ValueError:
            return (1, e[0])
    return sorted(gefunden, key=schluessel)
