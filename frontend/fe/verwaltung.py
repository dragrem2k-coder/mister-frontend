#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Die Verwaltung im Browser (Build 387).

NUTZER: "Verwaltung am PC im Browser ... das Hinzufuegen und Loeschen von
ROMs sollte beides moeglich sein." Entschieden (Rueckfragen): geloeschte
ROMs in einen Papierkorb, PIN optional, Standard AUS.

WAS ES IST: ein kleiner Webserver IM Frontend (wie der des
Stream-Overlays, nur Python-Standardbibliothek). Im Heimnetz oeffnet man
http://<IP des MiSTer>:8090 - am PC, Tablet oder Handy, ohne etwas zu
installieren. Erste Stufe:

  * je System die ROMs (direkt von der Karte gelesen, wie MiSTer sie
    sucht: <Laufwerk>/games/<System>, auf USB/Netz auch <Laufwerk>/<System>),
  * ein Spiel AM FERNSEHER starten (der Auftrag geht an die Hauptschleife,
    gestartet wird auf dem normalen Weg),
  * ROMs hochladen (in den Systemordner oder einen Unterordner),
  * ROMs loeschen - in den Papierkorb <Laufwerk>/dragend_papierkorb/,
    wiederherstellen, endgueltig loeschen, Papierkorb leeren.

SICHERHEIT - und warum so:
  * Standard AUS (Schalter im Menue, Datei AN_DATEI).
  * Nur aus dem Heimnetz: die Adresse des Anfragenden muss privat sein
    (10/8, 172.16/12, 192.168/16, 127/8, 169.254/16, fc00::/7, fe80::/10).
  * Gegen fremde Webseiten, die ueber den Browser des Nutzers Anfragen
    an den MiSTer schicken: jede aendernde Anfrage braucht den Kopf
    "X-Dragend: 1" - den darf eine fremde Seite ohne Erlaubnis (CORS)
    nicht setzen, und erlaubt wird hier nichts. Gegen DNS-Rebinding:
    der Host-Kopf muss eine IP-Adresse oder ein Name des Heimnetzes sein.
  * PIN optional (PIN_DATEI, vier Ziffern, im Menue am Fernseher zu
    sehen); fuenf falsche Versuche sperren die Adresse eine Minute.
  * Nur Dateien in den Systemordnern, nur mit den Endungen des Systems
    (und .zip); kein "..", keine Verknuepfung nach draussen; nichts
    ausserhalb wird gelesen oder geschrieben. Die Zugangsdaten
    (RetroAchievements, ScreenScraper, WLAN) liegen nicht in diesen
    Ordnern und werden nie beruehrt.
  * Geloescht wird erst in den Papierkorb; endgueltig nur aus dem
    Papierkorb und nur mit Rueckfrage im Browser. Ersetzen beim Hochladen
    legt die alte Datei ebenfalls in den Papierkorb.

STUFE 2 (Build 388): je Spiel ein eigenes Cover hochladen (JPEG/PNG; das
bisherige wird beiseitegelegt, nicht geloescht), den Anzeigenamen
berichtigen (fe/naming.py, die Datei bleibt, wie sie ist) und Favoriten
setzen. Das Frontend erfaehrt davon ueber geaendert_fn() und zeichnet in
seiner Hauptschleife neu - der Webserver fasst dessen Zwischenspeicher
nie selbst an.

Nur Standardbibliothek; Python 3.9.
"""
import ipaddress
import json
import os
import random
import re
import shutil
import struct
import threading
import time
import zlib

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = 8090
AN_DATEI = "/media/fat/frontend/verwaltung_an"
PIN_DATEI = "/media/fat/frontend/verwaltung_pin"
PAPIERKORB = "dragend_papierkorb"
PK_INDEX = "papierkorb.json"
HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))), "verwaltung.html")
TIEFE = 6                       # so tief wird in einem Systemordner gesucht
MAX_UPLOAD = 4 * 1024 ** 3      # 4 GB je Datei
PLATZ_RESERVE = 50 * 1024 ** 2  # so viel bleibt mindestens frei
FEHLVERSUCHE = 5
SPERRE_SEK = 60
NAME_MAX = 200
COVER_MAX = 10 * 1024 * 1024    # ein Cover ist ein paar hundert KB
COVER_ALT = ".dragend_alt"      # so wird ein ersetztes Cover beiseitegelegt


# ------------------------------------------------------------- Schalter
def an(pfad=None):
    return os.path.exists(pfad or AN_DATEI)


def umschalten(pfad=None):
    pfad = pfad or AN_DATEI
    if os.path.exists(pfad):
        try:
            os.remove(pfad)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            open(pfad, "w").close()
        except OSError:
            pass
    return an(pfad)


def pin(pfad=None):
    """Die PIN (vier Ziffern) - oder None (keine PIN)."""
    try:
        with open(pfad or PIN_DATEI, encoding="ascii") as f:
            p = f.read().strip()
    except (OSError, UnicodeDecodeError):
        return None
    return p if re.fullmatch(r"\d{4}", p) else None


def pin_umschalten(pfad=None, zufall=None):
    """Aus -> neue zufaellige PIN; an -> aus. Liefert die PIN oder None."""
    pfad = pfad or PIN_DATEI
    if pin(pfad):
        try:
            os.remove(pfad)
        except OSError:
            pass
        return None
    neu = "%04d" % (zufall or random.SystemRandom()).randrange(10000)
    tmp = pfad + ".tmp"
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(tmp, "w", encoding="ascii") as f:
            f.write(neu + "\n")
        os.replace(tmp, pfad)
    except OSError:
        return None
    return neu


# ------------------------------------------------------- Systemordner
def _schluessel_ordner(systeme):
    """{syskey: (Anzeigename, [Ordner relativ], {endungen})} und die
    beanspruchten Unterordner je oberstem Ordner (wie fe/scan.py)."""
    raus = {}
    belegt = {}
    for e in systeme:
        endungen = {k.lower() for k in e[4]} | {".zip"}
        raus[e[1]] = (e[0], list(e[2]), endungen)
        for f in e[2]:
            if "/" in f:
                top, sub = f.split("/", 1)
                belegt.setdefault(top.lower(), set()).add(
                    sub.split("/", 1)[0].lower())
    return raus, belegt


def basen(wurzel_liste):
    """Wo MiSTer Systemordner sucht: <Wurzel>/games, auf USB und im Netz
    auch die Wurzel selbst."""
    raus = []
    for w in wurzel_liste:
        for b in (os.path.join(w, "games"),
                  w if not w.rstrip("/").endswith("/fat") else None):
            if b and os.path.isdir(b) and b not in raus:
                raus.append(b)
    return raus


class Bestand(object):
    """Liest und aendert die ROM-Ordner. Ohne Server testbar."""

    def __init__(self, systeme, wurzeln_fn, jetzt=time.time, art_basen=None):
        self.systeme, self.belegt = _schluessel_ordner(systeme)
        self.sysdef = {e[1]: e for e in systeme}
        self.wurzeln_fn = wurzeln_fn
        self.jetzt = jetzt
        self._art_basen = art_basen
        self._lock = threading.Lock()

    def art_basen(self):
        """(art_hd, art) - wie das Frontend: HD zuerst."""
        if self._art_basen is None:
            from fe.art import ART_HD, ART_BASE
            self._art_basen = (ART_HD, ART_BASE)
        return self._art_basen

    # ------------------------------------------------------- lesen
    def system_ordner(self, sk):
        """Die vorhandenen Ordner dieses Systems (absolut)."""
        if sk not in self.systeme:
            return []
        raus = []
        for b in basen(self.wurzeln_fn()):
            for f in self.systeme[sk][1]:
                p = os.path.join(b, f)
                if os.path.isdir(p) and p not in raus:
                    raus.append(p)
        return raus

    def ziel_ordner(self, sk):
        """Wohin hochgeladen werden kann: die vorhandenen Ordner, sonst
        der Ordner auf der Karte (wird beim Hochladen angelegt)."""
        vorhanden = self.system_ordner(sk)
        if vorhanden or sk not in self.systeme:
            return vorhanden
        wurzeln = self.wurzeln_fn()
        if not wurzeln:
            return []
        return [os.path.join(wurzeln[0], "games", self.systeme[sk][1][0])]

    def _ausgeschlossen(self, ordner_rel):
        """Unterordner, die ein anderes System fuer sich beansprucht."""
        top = ordner_rel.split("/", 1)[0].lower()
        if "/" in ordner_rel:
            return set()
        return self.belegt.get(top, set())

    def spiele(self, sk):
        """[{name, pfad, ordner, groesse}] - sortiert nach Name."""
        if sk not in self.systeme:
            return []
        endungen = self.systeme[sk][2]
        raus = []
        from fe.naming import display_name
        favoriten = _favoriten()
        for b in basen(self.wurzeln_fn()):
            for f in self.systeme[sk][1]:
                start = os.path.join(b, f)
                if not os.path.isdir(start):
                    continue
                aus = self._ausgeschlossen(f)
                stapel = [(start, 0)]
                while stapel:
                    ordner, t = stapel.pop()
                    try:
                        eintraege = list(os.scandir(ordner))
                    except OSError:
                        continue
                    for e in eintraege:
                        if e.name.startswith("."):
                            continue
                        try:
                            if e.is_dir(follow_symlinks=False):
                                if t < TIEFE and not (
                                        t == 0 and e.name.lower() in aus):
                                    stapel.append((e.path, t + 1))
                                continue
                            if not e.is_file(follow_symlinks=False):
                                continue
                            gr = e.stat().st_size
                        except OSError:
                            continue
                        if os.path.splitext(e.name)[1].lower() in endungen:
                            stamm = os.path.splitext(e.name)[0]
                            raus.append({
                                "name": stamm,
                                "anzeige": display_name(stamm),
                                "favorit": stamm in favoriten,
                                "datei": e.name,
                                "pfad": e.path,
                                "ordner": os.path.relpath(ordner, start)
                                if ordner != start else "",
                                "wurzel": start,
                                "groesse": gr})
        raus.sort(key=lambda x: (x["name"].lower(), x["pfad"]))
        return raus

    def uebersicht(self):
        """[{key, name, ordner, anzahl}] fuer alle Systeme mit Ordner."""
        raus = []
        for sk, (anz, _f, _e) in sorted(self.systeme.items(),
                                        key=lambda kv: kv[1][0].lower()):
            ordner = self.system_ordner(sk)
            raus.append({"key": sk, "name": anz, "ordner": ordner,
                         "ziele": self.ziel_ordner(sk),
                         "endungen": sorted(self.systeme[sk][2])})
        return raus

    # --------------------------------------------------- pruefen
    def _im_system(self, sk, pfad):
        """Liegt pfad (echt, ohne Verknuepfung nach draussen) in einem
        Ordner dieses Systems, mit einer Endung des Systems?"""
        if sk not in self.systeme or not isinstance(pfad, str):
            return False
        if os.path.splitext(pfad)[1].lower() not in self.systeme[sk][2]:
            return False
        echt = os.path.realpath(pfad)
        for o in self.system_ordner(sk):
            o_echt = os.path.realpath(o)
            if echt.startswith(o_echt.rstrip("/") + "/"):
                # nicht in einem Unterordner eines anderen Systems
                rel = os.path.relpath(echt, o_echt)
                for f in self.systeme[sk][1]:
                    if o.endswith("/" + f) and rel.split("/", 1)[0].lower() \
                            in self._ausgeschlossen(f) and "/" in rel:
                        return False
                return True
        return False

    def _wurzel_zu(self, pfad):
        echt = os.path.realpath(pfad)
        beste = None
        for w in self.wurzeln_fn():
            we = os.path.realpath(w).rstrip("/") + "/"
            if echt.startswith(we) and (beste is None
                                        or len(we) > len(beste[1])):
                beste = (w, we)
        return beste[0] if beste else None

    # ------------------------------------------------- Papierkorb
    def _pk_ordner(self, wurzel):
        return os.path.join(wurzel, PAPIERKORB)

    def _pk_lesen(self, wurzel):
        try:
            with open(os.path.join(self._pk_ordner(wurzel), PK_INDEX),
                      encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _pk_schreiben(self, wurzel, index):
        ordner = self._pk_ordner(wurzel)
        os.makedirs(ordner, exist_ok=True)
        ziel = os.path.join(ordner, PK_INDEX)
        tmp = ziel + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(tmp, ziel)

    def in_papierkorb(self, sk, pfad):
        """Eine ROM in den Papierkorb ihres Laufwerks. Liefert die Kennung
        oder wirft ValueError (mit einem Grund fuer den Browser)."""
        if not self._im_system(sk, pfad) or not os.path.isfile(pfad):
            raise ValueError("nicht erlaubt")
        wurzel = self._wurzel_zu(pfad)
        if not wurzel:
            raise ValueError("kein Laufwerk")
        with self._lock:
            index = self._pk_lesen(wurzel)
            kennung = "%d_%06x" % (int(self.jetzt()),
                                   random.SystemRandom().randrange(1 << 24))
            ordner = self._pk_ordner(wurzel)
            os.makedirs(ordner, exist_ok=True)
            ablage = os.path.join(ordner, kennung + "__"
                                  + os.path.basename(pfad))
            groesse = os.path.getsize(pfad)
            os.replace(pfad, ablage)
            index[kennung] = {"pfad": pfad, "system": sk,
                              "zeit": int(self.jetzt()), "groesse": groesse,
                              "ablage": os.path.basename(ablage)}
            try:
                self._pk_schreiben(wurzel, index)
            except OSError:
                os.replace(ablage, pfad)          # zurueck, nichts verloren
                raise ValueError("Papierkorb nicht schreibbar")
        return kennung

    def papierkorb(self):
        """[{id, pfad, system, zeit, groesse, wurzel}] - alle Laufwerke."""
        raus = []
        for w in self.wurzeln_fn():
            for k, v in self._pk_lesen(w).items():
                if os.path.isfile(os.path.join(self._pk_ordner(w),
                                               v.get("ablage", ""))):
                    raus.append(dict(v, id=k, wurzel=w))
        raus.sort(key=lambda x: -x.get("zeit", 0))
        return raus

    def _pk_finden(self, kennung):
        for w in self.wurzeln_fn():
            index = self._pk_lesen(w)
            if kennung in index:
                return w, index
        raise ValueError("nicht im Papierkorb")

    def wiederherstellen(self, kennung):
        with self._lock:
            w, index = self._pk_finden(kennung)
            e = index[kennung]
            ablage = os.path.join(self._pk_ordner(w), e["ablage"])
            ziel = e["pfad"]
            if os.path.exists(ziel):
                raise ValueError("am alten Platz liegt schon eine Datei")
            if not self._im_system(e.get("system"), ziel) and not \
                    self._ordner_erlaubt(e.get("system"),
                                         os.path.dirname(ziel)):
                raise ValueError("nicht erlaubt")
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            os.replace(ablage, ziel)
            del index[kennung]
            self._pk_schreiben(w, index)
        return ziel

    def endgueltig(self, kennung=None):
        """Eine Datei aus dem Papierkorb loeschen - oder alle (None).
        Liefert die Anzahl."""
        n = 0
        with self._lock:
            for w in self.wurzeln_fn():
                index = self._pk_lesen(w)
                weg = [k for k in index if kennung is None or k == kennung]
                if not weg:
                    continue
                for k in weg:
                    ablage = os.path.join(self._pk_ordner(w),
                                          index[k].get("ablage", ""))
                    if os.path.basename(ablage) and os.path.isfile(ablage):
                        os.remove(ablage)
                    del index[k]
                    n += 1
                self._pk_schreiben(w, index)
        if kennung is not None and not n:
            raise ValueError("nicht im Papierkorb")
        return n

    # ------------------------------------- Stufe 2: Cover, Name, Favorit
    def _spiel(self, sk, pfad):
        """(Dateiname ohne Endung, Endung) eines erlaubten Spiels - sonst
        ValueError."""
        if not self._im_system(sk, pfad) or not os.path.isfile(pfad or ""):
            raise ValueError("nicht erlaubt")
        stamm, end = os.path.splitext(os.path.basename(pfad))
        return stamm, end.lower()

    def cover(self, sk, pfad):
        """(Inhaltstyp, Bytes) des jetzigen Covers - oder None. JPEG und
        PNG unveraendert, unser .art als PNG."""
        stamm, _end = self._spiel(sk, pfad)
        try:
            from fe.art import cover_datei
            datei = cover_datei(sk, stamm, self.art_basen())
        except Exception:                                # noqa: BLE001
            datei = None
        if not datei:
            return None
        end = datei.rsplit(".", 1)[-1].lower()
        try:
            if os.path.getsize(datei) > COVER_MAX * 2:
                return None
            with open(datei, "rb") as f:
                roh = f.read()
        except OSError:
            return None
        if end in ("jpg", "jpeg"):
            return "image/jpeg", roh
        if end == "png":
            return "image/png", roh
        png = art_als_png(roh)
        return ("image/png", png) if png else None

    def cover_setzen(self, sk, pfad, daten):
        """Ein eigenes Cover (JPEG oder PNG) fuer dieses Spiel - in beide
        Cover-Ordner (art_hd und art), damit es bei jeder Aufloesung
        gewinnt. Ein bisheriges Cover gleichen Namens wird beiseitegelegt
        (<Name>.<Endung>.dragend_alt), nicht geloescht. Liefert die
        geschriebenen Pfade."""
        stamm, _end = self._spiel(sk, pfad)
        if not daten or len(daten) > COVER_MAX:
            raise ValueError("Cover zu gross oder leer")
        if daten[:3] == b"\xff\xd8\xff":
            endung = ".jpg"
        elif daten[:8] == b"\x89PNG\r\n\x1a\n":
            endung = ".png"
        else:
            raise ValueError("nur JPEG oder PNG")
        geschrieben = []
        with self._lock:
            for base in self.art_basen():
                if not base:
                    continue
                ordner = os.path.join(base, sk)
                os.makedirs(ordner, exist_ok=True)
                for alt_end in (".art", ".jpg", ".jpeg", ".png", ".JPG",
                                ".PNG"):
                    alt = os.path.join(ordner, stamm + alt_end)
                    if os.path.isfile(alt):
                        os.replace(alt, alt + COVER_ALT)
                ziel = os.path.join(ordner, stamm + endung)
                tmp = ziel + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(daten)
                os.replace(tmp, ziel)
                geschrieben.append(ziel)
        return geschrieben

    def name_setzen(self, sk, pfad, name):
        """Den Anzeigenamen berichtigen (leer = wieder der Dateiname)."""
        stamm, _end = self._spiel(sk, pfad)
        from fe.naming import eigenen_namen_setzen
        with self._lock:
            return eigenen_namen_setzen(stamm, name)

    def favorit(self, sk, pfad):
        """Favorit umschalten - mit denselben Startdaten wie die Liste im
        Frontend. Liefert True, wenn es jetzt ein Favorit ist."""
        stamm, end = self._spiel(sk, pfad)
        e = self.sysdef.get(sk)
        if e is None or end not in e[4]:
            raise ValueError("als Favorit nicht moeglich")
        from fe.game_state import toggle_favorite
        with self._lock:
            return toggle_favorite(stamm, (pfad, end, sk, e[3], e[4][end]))

    # ---------------------------------------------------- Hochladen
    def _ordner_erlaubt(self, sk, ordner):
        if sk not in self.systeme:
            return False
        echt = os.path.realpath(ordner)
        for o in self.ziel_ordner(sk):
            oe = os.path.realpath(o)
            if echt == oe or echt.startswith(oe.rstrip("/") + "/"):
                return True
        return False

    @staticmethod
    def sauberer_name(name):
        name = os.path.basename(str(name or "").replace("\\", "/"))
        name = "".join(c for c in name if c >= " " and c not in '<>:"|?*')
        name = name.strip().lstrip(".")
        if len(name) > NAME_MAX:
            stamm, end = os.path.splitext(name)
            name = stamm[:NAME_MAX - len(end)] + end
        return name

    def hochladen_vorbereiten(self, sk, ziel, unterordner, name, groesse):
        """Prueft alles VOR dem Lesen des Inhalts. Liefert den Zielpfad
        oder wirft ValueError."""
        name = self.sauberer_name(name)
        if not name or sk not in self.systeme:
            raise ValueError("Name oder System fehlt")
        if os.path.splitext(name)[1].lower() not in self.systeme[sk][2]:
            raise ValueError("Endung passt nicht zu diesem System")
        if ziel not in self.ziel_ordner(sk):
            raise ValueError("Zielordner unbekannt")
        teile = [p for p in str(unterordner or "").replace("\\", "/")
                 .split("/") if p and p not in (".", "..")]
        teile = [self.sauberer_name(p) for p in teile]
        if any(not p for p in teile):
            raise ValueError("Unterordner ungueltig")
        ordner = os.path.join(ziel, *teile)
        if not self._ordner_erlaubt(sk, ordner):
            raise ValueError("nicht erlaubt")
        if groesse is None or groesse < 0 or groesse > MAX_UPLOAD:
            raise ValueError("Groesse ungueltig")
        frei_ab = ordner
        while not os.path.isdir(frei_ab):
            frei_ab = os.path.dirname(frei_ab)
        if shutil.disk_usage(frei_ab).free < groesse + PLATZ_RESERVE:
            raise ValueError("zu wenig Platz")
        return os.path.join(ordner, name)

    def hochladen(self, sk, ziel_pfad, lesen, groesse, ersetzen=False):
        """Inhalt (lesen(n) -> bytes, insgesamt groesse) nach ziel_pfad -
        ueber eine versteckte .tmp und os.replace(). Liegt dort schon
        eine Datei: ohne ersetzen ValueError, mit ersetzen kommt die alte
        in den Papierkorb."""
        if os.path.exists(ziel_pfad) and not ersetzen:
            raise ValueError("Datei gibt es schon")
        ordner = os.path.dirname(ziel_pfad)
        os.makedirs(ordner, exist_ok=True)
        tmp = os.path.join(ordner, ".dragend_upload_%06x.tmp"
                           % random.SystemRandom().randrange(1 << 24))
        rest = groesse
        try:
            with open(tmp, "wb") as f:
                while rest > 0:
                    stueck = lesen(min(rest, 1 << 20))
                    if not stueck:
                        raise ValueError("Uebertragung abgebrochen")
                    f.write(stueck)
                    rest -= len(stueck)
            if os.path.exists(ziel_pfad):
                self.in_papierkorb(sk, ziel_pfad)
            os.replace(tmp, ziel_pfad)
        except Exception:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        return ziel_pfad


def _favoriten():
    """Die Namen der Favoriten (fe/game_state.py)."""
    try:
        from fe.game_state import load_favorites
        return {label for label, _k, _a in load_favorites()}
    except Exception:                                    # noqa: BLE001
        return set()


def art_als_png(roh):
    """Unser .art-Format (ART1: Breite, Hoehe, zlib-BGRA) als PNG - oder
    None. Alpha wird deckend gesetzt (siehe stream_server.py)."""
    if roh[:4] != b"ART1" or len(roh) < 8:
        return None
    w, h = struct.unpack("<HH", roh[4:8])
    try:
        pix = zlib.decompress(roh[8:])
    except zlib.error:
        return None
    if len(pix) != w * h * 4 or not w or not h:
        return None
    b = bytearray(pix)
    b[0::4], b[2::4] = b[2::4], b[0::4]
    b[3::4] = b"\xff" * (len(b) // 4)

    def stueck(typ, d):
        return (struct.pack(">I", len(d)) + typ + d
                + struct.pack(">I", zlib.crc32(typ + d) & 0xffffffff))
    zeilen = bytearray()
    for y in range(h):
        zeilen.append(0)
        zeilen += b[y * w * 4:(y + 1) * w * 4]
    return (b"\x89PNG\r\n\x1a\n"
            + stueck(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + stueck(b"IDAT", zlib.compress(bytes(zeilen), 6))
            + stueck(b"IEND", b""))


# ---------------------------------------------------------- Zugriff
_PRIVAT = [ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8",
    "169.254.0.0/16", "::1/128", "fc00::/7", "fe80::/10")]


def adresse_privat(adresse):
    try:
        ip = ipaddress.ip_address(str(adresse).split("%")[0])
    except ValueError:
        return False
    if getattr(ip, "ipv4_mapped", None):
        ip = ip.ipv4_mapped
    return any(ip in n for n in _PRIVAT)


_HEIMNAMEN = (".local", ".lan", ".home", ".box", ".fritz.box", ".home.arpa",
              ".localdomain", ".internal")


def host_erlaubt(host):
    """Host-Kopf: eine IP-Adresse, ein Name ohne Punkt ("mister") oder
    ein Name des Heimnetzes - sonst koennte eine fremde Webseite ueber
    einen eigenen Namen (DNS-Rebinding) den MiSTer ansprechen."""
    h = str(host or "").strip().lower()
    if h.startswith("["):
        h = h[1:].split("]", 1)[0]
    elif h.count(":") == 1:
        h = h.split(":", 1)[0]
    if not h:
        return False
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        pass
    return "." not in h or h.endswith(_HEIMNAMEN)


class Sperre(object):
    """Falsche PIN: nach FEHLVERSUCHE Versuchen SPERRE_SEK gesperrt."""

    def __init__(self, jetzt=time.monotonic):
        self.jetzt = jetzt
        self._d = {}
        self._lock = threading.Lock()

    def gesperrt(self, adresse):
        with self._lock:
            n, bis = self._d.get(adresse, (0, 0.0))
            return n >= FEHLVERSUCHE and self.jetzt() < bis

    def falsch(self, adresse):
        with self._lock:
            n, _bis = self._d.get(adresse, (0, 0.0))
            n += 1
            self._d[adresse] = (n, self.jetzt() + SPERRE_SEK)
            if n > FEHLVERSUCHE:
                self._d[adresse] = (FEHLVERSUCHE, self.jetzt() + SPERRE_SEK)

    def richtig(self, adresse):
        with self._lock:
            self._d.pop(adresse, None)


# ----------------------------------------------------------- Server
class Verwaltung(object):
    """Der Webserver. start_fn(sk, pfad) gibt den Startauftrag an die
    Hauptschleife; sprache_fn() liefert "de" oder "en"."""

    def __init__(self, bestand, start_fn=None, sprache_fn=None, port=PORT,
                 host="0.0.0.0", pin_fn=None, log=lambda *_: None,
                 geaendert_fn=None):
        self.bestand = bestand
        self.start_fn = start_fn
        self.geaendert_fn = geaendert_fn or (lambda art: None)
        self.sprache_fn = sprache_fn or (lambda: "de")
        self.port = port
        self.host = host
        self.pin_fn = pin_fn or pin
        self.log = log
        self.sperre = Sperre()
        self._httpd = None

    def start(self):
        try:
            self._httpd = ThreadingHTTPServer((self.host, self.port),
                                              self._handler())
        except OSError as e:
            self.log("Verwaltung: Port %d nicht verfuegbar: %s"
                     % (self.port, e))
            self._httpd = None
            return False
        self._httpd.daemon_threads = True
        threading.Thread(target=self._httpd.serve_forever, name="verwaltung",
                         daemon=True).start()
        self.log("Verwaltung laeuft auf Port %d" % self.port)
        return True

    def stop(self):
        if self._httpd:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:                            # noqa: BLE001
                pass
            self._httpd = None

    def laeuft(self):
        return self._httpd is not None

    # Die Antworten - ohne HTTP pruefbar.
    def anfrage(self, methode, pfad, kopf, adresse, koerper=None,
                lesen=None):
        """(Status, Inhaltstyp, Bytes). koerper: JSON-Objekt (POST),
        lesen: zum Hochladen (Inhalt wird gestreamt)."""
        u = urlparse(pfad)
        q = parse_qs(u.query)
        if not adresse_privat(adresse):
            return 403, "text/plain", b"nur im Heimnetz"
        if not host_erlaubt(kopf.get("Host", "")):
            return 403, "text/plain", b"Host nicht erlaubt"
        if methode == "GET" and u.path in ("/", "/index.html"):
            try:
                with open(HTML, "rb") as f:
                    return 200, "text/html; charset=utf-8", f.read()
            except OSError:
                return 500, "text/plain", b"verwaltung.html fehlt"
        if not u.path.startswith("/api/"):
            return 404, "text/plain", b"nicht gefunden"
        if methode == "POST" and kopf.get("X-Dragend") != "1":
            return 403, "text/plain", b"X-Dragend fehlt"
        p = self.pin_fn()
        if u.path != "/api/info" and p:
            if self.sperre.gesperrt(adresse):
                return 429, "application/json", _j({"fehler": "gesperrt"})
            if kopf.get("X-Dragend-PIN") != p:
                if kopf.get("X-Dragend-PIN"):
                    self.sperre.falsch(adresse)
                return 401, "application/json", _j({"fehler": "pin"})
            self.sperre.richtig(adresse)
        try:
            return self._api(methode, u.path, q, kopf, koerper, lesen)
        except ValueError as e:
            return 400, "application/json", _j({"fehler": str(e)})
        except OSError as e:
            self.log("Verwaltung: %s %s: %s" % (methode, u.path, e))
            return 500, "application/json", _j({"fehler": "Dateifehler"})

    def _api(self, methode, pfad, q, kopf, koerper, lesen):
        b = self.bestand
        if methode == "GET":
            if pfad == "/api/info":
                return 200, "application/json", _j({
                    "pin": bool(self.pin_fn()), "sprache": self.sprache_fn()})
            if pfad == "/api/systeme":
                return 200, "application/json", _j(b.uebersicht())
            if pfad == "/api/spiele":
                sk = (q.get("sys") or [""])[0]
                return 200, "application/json", _j(b.spiele(sk))
            if pfad == "/api/papierkorb":
                return 200, "application/json", _j(b.papierkorb())
            if pfad == "/api/cover":
                c = b.cover((q.get("sys") or [""])[0],
                            (q.get("pfad") or [""])[0])
                if not c:
                    return 404, "application/json", _j({"fehler": "kein Cover"})
                return 200, c[0], c[1]
            return 404, "application/json", _j({"fehler": "unbekannt"})
        if methode != "POST":
            return 405, "text/plain", b"nur GET/POST"
        if pfad == "/api/hochladen":
            sk = (q.get("sys") or [""])[0]
            ziel = (q.get("ziel") or [""])[0]
            try:
                groesse = int(kopf.get("Content-Length", "-1"))
            except ValueError:
                groesse = -1
            zp = b.hochladen_vorbereiten(sk, ziel, (q.get("ordner") or [""])[0],
                                         (q.get("name") or [""])[0], groesse)
            ersetzen = (q.get("ersetzen") or ["0"])[0] == "1"
            b.hochladen(sk, zp, lesen, groesse, ersetzen=ersetzen)
            self.log("Verwaltung: hochgeladen %s (%d Byte)" % (zp, groesse))
            return 200, "application/json", _j({"pfad": zp})
        if pfad == "/api/cover":
            try:
                groesse = int(kopf.get("Content-Length", "-1"))
            except ValueError:
                groesse = -1
            if groesse <= 0 or groesse > COVER_MAX:
                raise ValueError("Cover zu gross oder leer")
            sk = (q.get("sys") or [""])[0]
            sp = (q.get("pfad") or [""])[0]
            b._spiel(sk, sp)                 # erst pruefen, dann lesen
            daten = lesen(groesse)
            ziele = b.cover_setzen(sk, sp, daten)
            self.log("Verwaltung: Cover gesetzt %s" % ", ".join(ziele))
            self.geaendert_fn("cover")
            return 200, "application/json", _j({"pfade": ziele})
        k = koerper if isinstance(koerper, dict) else {}
        if pfad == "/api/name":
            neu = b.name_setzen(k.get("sys"), k.get("pfad"), k.get("name"))
            self.geaendert_fn("namen")
            return 200, "application/json", _j({"name": neu})
        if pfad == "/api/favorit":
            jetzt = b.favorit(k.get("sys"), k.get("pfad"))
            self.geaendert_fn("favoriten")
            return 200, "application/json", _j({"favorit": jetzt})
        if pfad == "/api/start":
            if not b._im_system(k.get("sys"), k.get("pfad")) \
                    or not os.path.isfile(k.get("pfad") or ""):
                raise ValueError("nicht erlaubt")
            if os.path.splitext(k["pfad"])[1].lower() == ".zip":
                raise ValueError("ZIP am Fernseher aus der Liste starten")
            if not self.start_fn:
                raise ValueError("Start nicht moeglich")
            self.start_fn(k["sys"], k["pfad"])
            return 200, "application/json", _j({"ok": True})
        if pfad == "/api/loeschen":
            kennung = b.in_papierkorb(k.get("sys"), k.get("pfad"))
            self.log("Verwaltung: in den Papierkorb %s" % k.get("pfad"))
            return 200, "application/json", _j({"id": kennung})
        if pfad == "/api/wiederherstellen":
            ziel = b.wiederherstellen(str(k.get("id", "")))
            self.log("Verwaltung: wiederhergestellt %s" % ziel)
            return 200, "application/json", _j({"pfad": ziel})
        if pfad == "/api/endgueltig":
            alle = k.get("alle") is True
            n = b.endgueltig(None if alle else str(k.get("id", "")))
            self.log("Verwaltung: endgueltig geloescht: %d" % n)
            return 200, "application/json", _j({"anzahl": n})
        return 404, "application/json", _j({"fehler": "unbekannt"})

    def _handler(self):
        srv = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _antwort(self, status, typ, body):
                self.send_response(status)
                self.send_header("Content-Type", typ)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("X-Frame-Options", "DENY")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self._antwort(*srv.anfrage("GET", self.path, self.headers,
                                           self.client_address[0]))

            def do_POST(self):
                u = urlparse(self.path)
                koerper = None
                if u.path not in ("/api/hochladen", "/api/cover"):
                    try:
                        n = int(self.headers.get("Content-Length", 0))
                        if n > 65536:
                            raise ValueError
                        koerper = json.loads(self.rfile.read(n) or b"{}")
                    except (ValueError, TypeError):
                        self._antwort(400, "text/plain", b"bad json")
                        return
                self._antwort(*srv.anfrage("POST", self.path, self.headers,
                                           self.client_address[0], koerper,
                                           self.rfile.read))
                if u.path in ("/api/hochladen", "/api/cover"):
                    # Bei einem Fehler vor dem Lesen liegt der Inhalt noch
                    # in der Leitung - die Verbindung danach schliessen.
                    self.close_connection = True

        return H


def _j(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")
