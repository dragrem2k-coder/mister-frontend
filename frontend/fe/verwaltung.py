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

STUFE 3 (Build 389): der Cover-Abgleich (je System: wie viele haben ein
Cover, welche fehlen; viele Bilder auf einmal ueber den Dateinamen
zuordnen; den vorhandenen Boxart-Download fuer ein System im Hintergrund
starten) und die Statistik (Spielzeiten, Starts, Systeme, die letzten 30
Tage, das Jahr) - alles nur gelesen aus den Dateien, die das Frontend
ohnehin fuehrt.

Nur Standardbibliothek; Python 3.9.
"""
import io
import ipaddress
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib

# Build 408: erst beim ersten Gebrauch geladen (fe/faul.py) - der Server
# startet nur, wenn er eingeschaltet ist.
from fe.faul import Modul as _Modul
urllib = _Modul("urllib")
_http_server = _Modul("http.server")

PORT = 8090
# Build 412: das eigene Farbschema im Browser. Dieselben sechs Farben wie
# THEME_FARBFELDER in frontend.py (tools/test_theme_browser.py prueft,
# dass beide Listen gleich sind) und dieselbe Datei.
THEME_FELDER = ("C_BG", "C_PANEL", "C_TEXT", "C_DIM", "C_TITLE", "C_ACCENT")
THEME_DATEI = "/media/fat/frontend/theme_eigen.json"
_HEX = re.compile(r"^#([0-9a-fA-F]{6})$")


def farbe_hex(rgb):
    """(16, 18, 24) -> "#101218"; Unsinn -> None."""
    try:
        r, g, b = (int(x) for x in rgb)
    except (TypeError, ValueError):
        return None
    if not all(0 <= x <= 255 for x in (r, g, b)):
        return None
    return "#%02x%02x%02x" % (r, g, b)


def farbe_rgb(text):
    """"#101218" -> [16, 18, 24]; Unsinn -> None."""
    m = _HEX.match(text) if isinstance(text, str) else None
    if not m:
        return None
    h = m.group(1)
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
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
ZUORDNEN_MAX = 2000             # so viele Bildnamen je Zuordnung
BOXART = os.path.join(os.path.dirname(HTML), "mister_boxart.py")
BOXART_LOG = "/tmp/dragend_boxart.log"
# Build 390: Miniaturen im Browser rechnen - der Auftrag, den das Frontend
# schreibt (dieselbe Datei wie fuer das PC-Werkzeug, Frontend.AUFTRAG_DATEI)
MINI_AUFTRAG = "/media/fat/frontend/miniatur_auftrag.json"
# Build 393: Arcade - nur fuer Cover (die Spiele sind .mra-Dateien in den
# _*Arcade*-Ordnern, wie fe/scan.py sie findet; das Cover heisst wie das
# Spiel ohne Datumsstempel, <art>/ARCADE/<Name>.*)
ARCADE = "ARCADE"
ARCADE_TIEFE = 10
_DATUMSSTEMPEL = re.compile(r"_\d{8}[a-zA-Z]?$")
MINI_ALGO = "3"                 # muss THUMB_ALGO_VERSION in fe/art.py sein
MINI_TEIL_MAX = 500             # so viele Cover je Abfrage
MINI_QUELLE_MAX = 40 * 1024 * 1024
MINI_MAX = 24 * 1024 * 1024     # eine fertige Miniatur (gepackt)
MINI_PIX_MAX = 4096 * 4096 * 4  # ... und entpackt
# Build 413: viele Miniaturen in EINER Anfrage ("Paket"). Je Anfrage
# kostet der MiSTer einen Faden-Wechsel, das Lesen des Auftrags und - je
# Miniatur - das Lesen der Bildmasse des Originals; im Paket faellt das
# einmal je Paket bzw. einmal je Cover an.
MINI_PAKET_MAGIC = b"DMP1"
MINI_PAKET_ANZAHL = 256         # Miniaturen je Paket hoechstens
MINI_PAKET_MAX = 32 * 1024 * 1024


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


def arcade_name(dateiname):
    """'Pac-Man_20230101.mra' -> 'Pac-Man' - wie fe/scan.py den Eintrag
    nennt (und unter diesem Namen das Cover sucht)."""
    return _DATUMSSTEMPEL.sub("", os.path.splitext(
        os.path.basename(dateiname))[0])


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

    def boxart_moeglich(self, sk):
        """Gibt es fuer das System einen Boxart-Download? Nur Systeme mit
        Datenbank (fe.systems.download_systeme(), dieselbe Liste, die
        mister_boxart.py abarbeitet) - SMW-Hacks, Tracker, Game & Watch
        und einige andere haben keine. Arcade bedient mister_boxart.py
        eigens ("ARCADE")."""
        if sk == ARCADE:
            return self.bekannt(sk)
        from fe.systems import download_systeme
        return sk in self.systeme and sk in download_systeme()

    # --------------------------------------------- Arcade (Build 393)
    def arcade_ordner(self):
        """Die _*Arcade*-Ordner (wie fe/scan.py: "arcade" im Namen)."""
        raus, echt = [], set()
        for w in self.wurzeln_fn():
            try:
                namen = sorted(os.listdir(w))
            except OSError:
                continue
            for n in namen:
                p = os.path.join(w, n)
                if n.startswith("_") and "arcade" in n.lstrip("_").lower() \
                        and os.path.isdir(p) \
                        and os.path.realpath(p) not in echt:
                    echt.add(os.path.realpath(p))
                    raus.append(p)
        return raus

    def bekannt(self, sk):
        return sk in self.systeme or (sk == ARCADE
                                      and bool(self.arcade_ordner()))

    def systemname(self, sk):
        if sk == ARCADE:
            return "Arcade"
        return self.systeme[sk][0]

    # Build 423: spiele() und _arcade_spiele() laufen im Faden der
    # Verwaltung (Browser, Dragend PC) und rechnen je Spiel in Python - bei
    # 9.000 PSX- oder 17.000 Arcade-Spielen Sekunden, in denen das Frontend
    # die GIL kaum bekam (dasselbe wie Build 417 bei den Covern). Alle
    # LISTE_HAPPEN Spiele kurz abgeben: 9.000 Spiele kosten so ~0,3 s mehr.
    LISTE_HAPPEN = 64
    LISTE_PAUSE = 0.002

    def _arcade_spiele(self):
        """Die .mra-Dateien - nur echte Dateien (die Verknuepfungen in
        _Organized zeigen auf dieselben), je Name einmal."""
        raus, gesehen = [], set()
        for start in self.arcade_ordner():
            stapel = [(start, 0)]
            funde = []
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
                            if t < ARCADE_TIEFE:
                                stapel.append((e.path, t + 1))
                            continue
                        if not e.is_file(follow_symlinks=False) or \
                                not e.name.lower().endswith(".mra"):
                            continue
                        gr = e.stat().st_size
                    except OSError:
                        continue
                    funde.append((e.path, ordner, gr))
            for _n, (pfad, ordner, gr) in enumerate(sorted(funde), 1):
                if not _n % self.LISTE_HAPPEN:
                    time.sleep(self.LISTE_PAUSE)       # Build 423
                name = arcade_name(pfad)
                if name in gesehen:
                    continue
                gesehen.add(name)
                raus.append({"name": name, "anzeige": name,
                             "favorit": False,
                             "datei": os.path.basename(pfad), "pfad": pfad,
                             "ordner": os.path.relpath(ordner, start)
                             if ordner != start else "",
                             "wurzel": start, "groesse": gr})
        raus.sort(key=lambda x: (x["name"].lower(), x["pfad"]))
        return raus

    def _arcade_mra(self, pfad):
        """Ist pfad eine echte .mra-Datei in einem Arcade-Ordner?"""
        if not isinstance(pfad, str) or not pfad.lower().endswith(".mra") \
                or not os.path.isfile(pfad):
            return False
        echt = os.path.realpath(pfad)
        return any(echt.startswith(os.path.realpath(o).rstrip("/") + "/")
                   for o in self.arcade_ordner())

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
        if sk == ARCADE:
            return self._arcade_spiele()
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
                            # Build 423: der Faden gibt die GIL ab (siehe
                            # LISTE_HAPPEN) - das Frontend zeichnet weiter
                            if not (len(raus) + 1) % self.LISTE_HAPPEN:
                                time.sleep(self.LISTE_PAUSE)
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
        # Build 393: Arcade - nur Cover (keine Ziele: hochladen, starten,
        # loeschen gehen dort nicht)
        arc = self.arcade_ordner()
        if arc:
            raus.append({"key": ARCADE, "name": "Arcade", "ordner": arc,
                         "ziele": [], "endungen": [".mra"],
                         "nur_cover": True})
            raus.sort(key=lambda e: e["name"].lower())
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
    def _spiel(self, sk, pfad, nur_cover=False):
        """(Dateiname ohne Endung, Endung) eines erlaubten Spiels - sonst
        ValueError. Arcade nur fuer das Cover (nur_cover) - mit dem Namen
        ohne Datumsstempel, unter dem das Frontend das Cover sucht."""
        if sk == ARCADE:
            if not nur_cover or not self._arcade_mra(pfad):
                raise ValueError("nicht erlaubt")
            return arcade_name(pfad), ".mra"
        if not self._im_system(sk, pfad) or not os.path.isfile(pfad or ""):
            raise ValueError("nicht erlaubt")
        stamm, end = os.path.splitext(os.path.basename(pfad))
        return stamm, end.lower()

    def cover(self, sk, pfad):
        """(Inhaltstyp, Bytes) des jetzigen Covers - oder None. JPEG und
        PNG unveraendert, unser .art als PNG."""
        stamm, _end = self._spiel(sk, pfad, nur_cover=True)
        return self._cover_lesen(sk, stamm)

    def cover_nach_name(self, sk, name):
        """Build 394: das Cover zu einem Spielnamen (so, wie Wertungen und
        Spielzeit ein Spiel nennen) - fuer die Bewertungen in Dragend PC.
        Nur ein Name, kein Pfad: gesucht wird mit derselben Suche wie im
        Frontend (cover_datei), gelesen wird nur, was die findet."""
        if not self.bekannt(sk) or not isinstance(name, str) \
                or not name.strip() or len(name) > NAME_MAX \
                or "/" in name or "\\" in name or name.startswith(".") \
                or "\x00" in name:
            raise ValueError("ungueltig")
        return self._cover_lesen(sk, name)

    def _cover_lesen(self, sk, stamm):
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

    def cover_setzen(self, sk, pfad, daten, nur=None):
        """Ein eigenes Cover (JPEG oder PNG) fuer dieses Spiel - in beide
        Cover-Ordner (art_hd und art), damit es bei jeder Aufloesung
        gewinnt. Ein bisheriges Cover gleichen Namens wird beiseitegelegt
        (<Name>.<Endung>.dragend_alt), nicht geloescht. Liefert die
        geschriebenen Pfade.

        Build 416, nur="hd"/"sd": nur in den Ordner dieser Betriebsart
        (art_hd bzw. art) - so legt auch mister_boxart.py ab. Der
        Komplettlauf von Dragend PC laedt fehlende Cover, und ein
        zweites Exemplar fuer die andere Betriebsart waere nur belegter
        Platz."""
        stamm, _end = self._spiel(sk, pfad, nur_cover=True)
        if nur not in (None, "hd", "sd"):
            raise ValueError("Ordner ungueltig")
        if not daten or len(daten) > COVER_MAX:
            raise ValueError("Cover zu gross oder leer")
        if daten[:3] == b"\xff\xd8\xff":
            endung = ".jpg"
        elif daten[:8] == b"\x89PNG\r\n\x1a\n":
            endung = ".png"
        else:
            raise ValueError("nur JPEG oder PNG")
        geschrieben = []
        basen_hd, basen_sd = self.art_basen()
        ziele = {None: (basen_hd, basen_sd), "hd": (basen_hd,),
                 "sd": (basen_sd,)}[nur]
        with self._lock:
            for base in ziele:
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
            # Build 393: den Cover-Index dieses Ordners vergessen - sonst
            # zaehlte cover_stand() das eben gesetzte Cover nicht mit
            # (der Index wird einmal je Ordner per listdir gebaut). Nur
            # dieser Eintrag; den Rest raeumt das Frontend auf ('cover').
            try:
                from fe import art as _art
                for base in self.art_basen():
                    _art._art_index_cache.pop((base, sk), None)
            except Exception:                            # noqa: BLE001
                pass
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

    # ---------------------------------------- Stufe 3: Cover-Abgleich
    def _cover_da(self, sk, stamm):
        from fe.art import cover_bekannt
        return any(b and cover_bekannt(b, sk, stamm)
                   for b in self.art_basen())

    def cover_stand(self, sk):
        """{key, name, spiele, mit, fehlend: [...]} fuer ein System. Ein
        Cover zaehlt, wenn das Frontend eines faende (eigene Ordner,
        gamelist, fremde Datenbank, Basis-Spiel - cover_bekannt())."""
        if not self.bekannt(sk):
            raise ValueError("unbekanntes System")
        spiele = self.spiele(sk)
        fehlend = self._fehlend(sk, spiele)
        return {"key": sk, "name": self.systemname(sk),
                "spiele": len(spiele), "mit": len(spiele) - len(fehlend),
                "fehlend": fehlend, "boxart": self.boxart_moeglich(sk)}

    # Build 417: NUTZER (Foto von Dragend PC: "Fehler: ... nicht
    # erreichbar: timed out" - "der MiSTer friert quasi bis zu diesem
    # Fehler ein"). Der Komplettlauf fragte je System cover_stand() ab;
    # bei einem grossen System rechnete der Server-Faden laenger als die
    # 30 Sekunden des Programms - und so lange bekam das Frontend kaum
    # noch Rechenzeit: ein rechnender Faden haelt die GIL, und der
    # Hauptfaden wartet nach jedem kurzen Systemaufruf erneut auf sie.
    # Deshalb jetzt: alle COVER_HAPPEN Spiele kurz abgeben, und fuer den
    # Komplettlauf cover_fehlend() - in Teilen, die je nur ein, zwei
    # Sekunden dauern.
    COVER_HAPPEN = 20
    COVER_PAUSE = 0.004
    FEHLEND_TEIL_MAX = 2000
    SPIELE_MERKEN = 120.0

    def _fehlend(self, sk, spiele):
        """Die Spiele ohne Cover - mit der libretro-Datenbank je Spiel
        (Build 416, nach der Endung wie mister_boxart.py)."""
        dbs = self._cover_datenbanken(sk)
        raus = []
        for n, x in enumerate(spiele, 1):
            if n % self.COVER_HAPPEN == 0:
                time.sleep(self.COVER_PAUSE)
            if not self._cover_da(sk, x["name"]):
                raus.append({"name": x["name"], "anzeige": x["anzeige"],
                             "pfad": x["pfad"], "ordner": x["ordner"],
                             "db": dbs.get(os.path.splitext(
                                 x["pfad"])[1].lower())})
        return raus

    def _spiele_gemerkt(self, sk):
        """spiele(sk), fuer SPIELE_MERKEN Sekunden gemerkt - die Teile
        von cover_fehlend() lesen die Ordner nicht jedes Mal neu."""
        merk = getattr(self, "_spiele_merk", None)
        if merk is None:
            merk = self._spiele_merk = {}
        jetzt = time.monotonic()
        alt = merk.get(sk)
        if alt is not None and jetzt - alt[0] < self.SPIELE_MERKEN:
            return alt[1]
        liste = self.spiele(sk)
        merk[sk] = (jetzt, liste)
        return liste

    def cover_fehlend(self, sk, von, anzahl):
        """Build 417: die Spiele ohne Cover in Teilen - {key, boxart,
        spiele, von, bis, fehlend}. Ohne Boxart-Download wird gar nicht
        erst gesucht."""
        if not self.bekannt(sk):
            raise ValueError("unbekanntes System")
        if isinstance(von, bool) or isinstance(anzahl, bool) \
                or not isinstance(von, int) or not isinstance(anzahl, int) \
                or von < 0 or not 0 < anzahl <= self.FEHLEND_TEIL_MAX:
            raise ValueError("Bereich ungueltig")
        if not self.boxart_moeglich(sk):
            return {"key": sk, "boxart": False, "spiele": 0, "von": von,
                    "bis": von, "fehlend": []}
        spiele = self._spiele_gemerkt(sk)
        bis = min(len(spiele), von + anzahl)
        return {"key": sk, "boxart": True, "spiele": len(spiele),
                "von": von, "bis": max(von, bis),
                "fehlend": self._fehlend(sk, spiele[von:bis])}

    def _cover_datenbanken(self, sk):
        """{Endung: libretro-Datenbank} - dieselbe Zuordnung wie
        mister_boxart.py (Arcade: MAME). Leer = kein Download."""
        if sk == ARCADE:
            return {".mra": "MAME"}
        try:
            from fe.systems import download_systeme
            return dict(download_systeme().get(sk, ((), {}))[1])
        except Exception:                                # noqa: BLE001
            return {}

    def cover_zuordnen(self, sk, dateinamen):
        """Bilddateien (nur die Namen) den Spielen des Systems zuordnen:
        [{datei, pfad, name, art}] mit art "genau" (gleicher Name),
        "aehnlich" (gleicher Vergleichsname wie im Frontend, ohne
        Klammern und Satzzeichen; bevorzugt ein Spiel ohne Cover) oder
        None (kein Treffer)."""
        if not self.bekannt(sk):
            raise ValueError("unbekanntes System")
        if not isinstance(dateinamen, list) or len(dateinamen) > \
                ZUORDNEN_MAX:
            raise ValueError("Liste ungueltig")
        from fe.art import vergleichsname_gemerkt
        spiele = self.spiele(sk)
        genau = {}
        aehnlich = {}
        for x in spiele:
            genau.setdefault(x["name"], x)
            aehnlich.setdefault(vergleichsname_gemerkt(x["name"]),
                                []).append(x)
        raus = []
        for d in dateinamen:
            d = os.path.basename(str(d or ""))
            stamm, end = os.path.splitext(d)
            if end.lower() not in (".png", ".jpg", ".jpeg"):
                raus.append({"datei": d, "pfad": None, "name": None,
                             "art": None})
                continue
            treffer, art = genau.get(stamm), "genau"
            if treffer is None:
                kand = aehnlich.get(vergleichsname_gemerkt(stamm)) or []
                ohne = [x for x in kand if not self._cover_da(sk, x["name"])]
                treffer = (ohne or kand or [None])[0]
                art = "aehnlich" if treffer else None
            raus.append({"datei": d,
                         "pfad": treffer["pfad"] if treffer else None,
                         "name": treffer["anzeige"] if treffer else None,
                         "art": art})
        return raus

    # ------------------------------------------- Stufe 3: Statistik
    def statistik(self, jetzt=None):
        """Alles fuer die Statistikseite - nur gelesen (fe/playtime.py)."""
        from fe import playtime as PT
        from fe.naming import display_name
        daten = PT.load_playtime()
        name_sys = {k: e[0] for k, e in self.sysdef.items()}

        def eintrag(label, e):
            return {"name": display_name(label), "datei": label,
                    "system": name_sys.get(e.get("syskey"),
                                           e.get("syskey") or ""),
                    "sekunden": int(e.get("seconds", 0) or 0),
                    "starts": int(e.get("launches", 0) or 0)}
        alle = [eintrag(k, v) for k, v in daten.items()]
        je_system = {}
        for x in alle:
            s = je_system.setdefault(x["system"] or "?",
                                     {"system": x["system"] or "?",
                                      "sekunden": 0, "starts": 0,
                                      "spiele": 0})
            s["sekunden"] += x["sekunden"]
            s["starts"] += x["starts"]
            s["spiele"] += 1
        tage = []
        tagebuch = PT.load_diary()
        heute = time.localtime(jetzt) if jetzt else time.localtime()
        basis = time.mktime((heute.tm_year, heute.tm_mon, heute.tm_mday,
                             12, 0, 0, 0, 0, -1))
        for i in range(29, -1, -1):
            tag = time.strftime("%Y-%m-%d", time.localtime(basis - i * 86400))
            eintraege = tagebuch.get(tag) or []
            tage.append({"tag": tag, "sekunden": int(sum(
                (e.get("seconds", 0) or 0) for e in eintraege
                if isinstance(e, dict))),
                "spiele": sorted({display_name(e.get("name", ""))
                                  for e in eintraege
                                  if isinstance(e, dict) and e.get("name")})})
        jahr = PT.compute_year_review_stats()
        if jahr:
            jahr = dict(jahr)
            if jahr.get("top_game"):
                jahr["top_game"] = display_name(jahr["top_game"])
            jahr["favorite_system"] = name_sys.get(
                jahr.get("favorite_system"), jahr.get("favorite_system"))
        return {
            "gesamt_sekunden": sum(x["sekunden"] for x in alle),
            "gesamt_starts": sum(x["starts"] for x in alle),
            "spiele": len([x for x in alle if x["sekunden"] > 0]),
            "systeme": len([s for s in je_system.values()
                            if s["system"] != "?"]),
            "top_zeit": sorted([x for x in alle if x["sekunden"] > 0],
                               key=lambda x: (-x["sekunden"], x["name"]))[:10],
            "top_starts": sorted([x for x in alle if x["starts"] > 0],
                                 key=lambda x: (-x["starts"],
                                                -x["sekunden"],
                                                x["name"]))[:10],
            "je_system": sorted(je_system.values(),
                                key=lambda s: (-s["sekunden"], s["system"])),
            "tage": tage,
            "jahr": jahr,
        }

    # ----------------------------------- Bewertungen (Build 393)
    def bewertungen(self):
        """Die eigenen Wertungen (fe/wertungen.py) - nur gelesen. Texte
        schon uebersetzt (Sprache des Frontends). {an, liste}."""
        from fe import wertungen as W
        from fe import playtime as PT
        from fe.translations import t
        from fe.naming import display_name
        if not W.an():
            return {"an": False, "liste": []}
        zeit = PT.load_playtime()
        name_sys = {k: e[0] for k, e in self.sysdef.items()}
        name_sys[ARCADE] = "Arcade"
        raus = []
        for e in W.alle().values():
            if not isinstance(e, dict):
                continue
            label = e.get("label")
            spass = W.runden(e.get("spass"))
            if not label or spass is None:
                continue
            sk = e.get("syskey") or ""
            z = zeit.get(label)
            sek = int(z.get("seconds", 0) or 0) if isinstance(z, dict) \
                else 0
            werte = []
            for kat in W.kategorien(sk, nur_spass=False):
                w = W.runden(e.get(kat))
                if w is not None:
                    werte.append([t("wertung_" + kat), w])
            st = W.stempel(e, sek)

            def text(praefix, wert):
                return t(praefix + wert) if wert else None
            raus.append({
                "label": label, "anzeige": display_name(label),
                "syskey": sk, "system": name_sys.get(sk, sk),
                "spass": spass, "werte": werte, "sekunden": sek,
                "stempel": text("wertung_stempel_", st),
                "stempel_art": st,
                "fazit": text("wertung_fazit_", e.get("fazit")),
                "schwierigkeit": text("wertung_", e.get("schwierigkeit")),
                "spieler": text("wertung_spieler_", e.get("spieler")),
                "zweit": W.runden(e.get("zweit")),
                "datum": e.get("datum") or ""})
        raus.sort(key=lambda x: (-x["spass"], x["anzeige"].lower()))
        return {"an": True, "liste": raus,
                "titel": {"spass": t("wertung_spass"),
                          "zweit": t("wertung_zweit"),
                          "fazit": t("wertung_fazit")}}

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
        # Build 488: nur Spiele - die Seite zeigt kein Arcade, und ein
        # gleichnamiges Konsolenspiel soll keinen Stern erben.
        return {label for label, k, _a in load_favorites() if k == "game"}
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


# ------------------------------------------------- Boxart-Download
class BoxartLauf(object):
    """Der vorhandene Boxart-Download (mister_boxart.py) fuer EIN
    System - im Hintergrund, ohne die Konsole des Fernsehers. Er laedt
    nur, was fehlt (das tut er von sich aus). Immer nur ein Lauf; was er
    schreibt, steht in BOXART_LOG. Ist er fertig, erfaehrt das Frontend
    es (fertig_fn) und leert seine Cover-Zwischenspeicher."""

    def __init__(self, skript=None, log=None, fertig_fn=None,
                 popen=subprocess.Popen):
        self.skript = skript or BOXART
        self.logdatei = log or BOXART_LOG
        self.fertig_fn = fertig_fn or (lambda: None)
        self.popen = popen
        self.proc = None
        self.system = None
        self._lock = threading.Lock()

    def laeuft(self):
        return self.proc is not None and self.proc.poll() is None

    def starten(self, sk, profil):
        with self._lock:
            if self.laeuft():
                raise ValueError("es laeuft schon ein Download (%s)"
                                 % self.system)
            if not os.path.isfile(self.skript):
                raise ValueError("mister_boxart.py fehlt")
            if profil not in ("sd", "hd") or not re.fullmatch(
                    r"[A-Za-z0-9_]+", str(sk or "")):
                raise ValueError("ungueltig")
            umg = dict(os.environ, PYTHONUNBUFFERED="1")
            ausgabe = open(self.logdatei, "wb")
            try:
                self.proc = self.popen(
                    [sys.executable, self.skript, profil, sk],
                    stdout=ausgabe, stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL, env=umg,
                    start_new_session=True)
            finally:
                ausgabe.close()
            self.system = sk
            proc = self.proc
        threading.Thread(target=self._warten, args=(proc,),
                         name="boxart", daemon=True).start()
        return True

    def _warten(self, proc):
        try:
            proc.wait()
        finally:
            self.fertig_fn()

    def stand(self, zeilen=15):
        try:
            with open(self.logdatei, "rb") as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 16384))
                text = f.read().decode("utf-8", "replace")
        except OSError:
            text = ""
        # \r-Fortschrittszeilen: nur der letzte Stand je Zeile
        letzte = [z.split("\r")[-1] for z in text.split("\n")]
        letzte = [z for z in letzte if z.strip()]
        return {"laeuft": self.laeuft(), "system": self.system,
                "code": None if self.proc is None else self.proc.poll(),
                "zeilen": letzte[-zeilen:]}


# ----------------------------------------------------------- Server
# ------------------------------------------- Stufe 4: Miniaturen (390)
def build_id():
    """Die build_id des Frontends (LATEST_BUILD.json neben frontend.py) -
    seit Build 394 in /api/info, damit Dragend PC ein zu altes Frontend
    erkennt und es sagen kann."""
    try:
        with open(os.path.join(os.path.dirname(HTML), "LATEST_BUILD.json"),
                  encoding="utf-8") as f:
            return str(json.load(f).get("build_id") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def bild_masse(pfad):
    """(breite, hoehe) eines Covers aus dem Dateikopf - ART1, PNG oder
    JPEG -, ohne zu dekodieren. None, wenn es keines davon ist.

    Damit prueft der Server, ob eine im Browser gerechnete Miniatur die
    Masse hat, die das Frontend selbst rechnen wuerde (zielmass() aus
    den ECHTEN Massen der Datei - wie original_lesen())."""
    try:
        with open(pfad, "rb") as f:
            return _masse_lesen(f)
    except (OSError, struct.error):
        return None


def _masse_lesen(f):
    """Der Kern von bild_masse(), fuer eine offene Datei am Anfang."""
    kopf = f.read(26)
    if kopf[:4] == b"ART1" and len(kopf) >= 8:
        w, h = struct.unpack("<HH", kopf[4:8])
        return (w, h) if w > 0 and h > 0 else None
    if kopf[:8] == b"\x89PNG\r\n\x1a\n" and kopf[12:16] == b"IHDR":
        w, h = struct.unpack(">II", kopf[16:24])
        return (w, h) if 0 < w <= 65535 and 0 < h <= 65535 else None
    if kopf[:2] != b"\xff\xd8":
        return None
    f.seek(2)
    for _ in range(2000):
        b = f.read(1)
        while b and b != b"\xff":
            b = f.read(1)
        while b == b"\xff":
            b = f.read(1)
        if not b:
            return None
        m = b[0]
        if m == 0x01 or 0xD0 <= m <= 0xD8:
            continue                    # ohne Laengenangabe
        if m in (0xD9, 0xDA):
            return None                 # Ende / Bilddaten: kein SOF
        laenge = f.read(2)
        if len(laenge) < 2:
            return None
        n = struct.unpack(">H", laenge)[0]
        if n < 2:
            return None
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            sof = f.read(5)
            if len(sof) < 5:
                return None
            h, w = struct.unpack(">HH", sof[1:5])
            return (w, h) if w > 0 and h > 0 else None
        f.seek(n - 2, 1)
    return None


def _jpeg_lesbar():
    try:
        from fe import bildlib
        return bool(bildlib.verfuegbar())
    except Exception:                                    # noqa: BLE001
        return False


def _jpeg_pruefen(daten, soll):
    """Eine Miniatur als JPEG (JPG1, Build 476): Erst die Masse aus dem
    Kopf, dann einmal ganz auspacken. ValueError, wenn etwas nicht stimmt.

    Ausgepackt wird mit derselben Bibliothek, mit der fe/art.py sie spaeter
    liest: Was hier durchgeht, kann das Frontend anzeigen."""
    if not _jpeg_lesbar():
        raise ValueError("JPEG geht auf diesem Geraet nicht")
    if daten[:2] != b"\xff\xd8" or daten[-2:] != b"\xff\xd9":
        raise ValueError("kein ganzes JPEG")
    if _masse_lesen(io.BytesIO(daten)) != tuple(soll):
        raise ValueError("Masse im JPEG falsch (erwartet %dx%d)" % soll)
    from fe import bildlib
    erg = bildlib.decode_jpeg(daten)
    if erg is None or tuple(erg[:2]) != tuple(soll):
        raise ValueError("JPEG kaputt")


def miniatur_mass(nw, nh, max_w, max_h):
    """Was das Frontend fuer ein Bild von nw x nh in diesem Kasten
    ablegt: None = die Acht-Byte-Marke ("das Original passt"), sonst
    (breite, hoehe) der Miniatur. Dieselbe Fallunterscheidung wie
    _prewarm_aus_gelesenem() in fe/art.py."""
    from fe.art import zielmass
    if nw <= max_w and nh <= max_h:
        scale = max(1, min(max_w // nw, max_h // nh, 10))
        if scale == 1:
            return None
        return nw * scale, nh * scale
    return zielmass(nw, nh, max_w, max_h)


def paket_zerlegen(roh):
    """Build 413: ein Paket aus dem Browser -> [(i, k, daten)].
    Aufbau (little endian): b"DMP1", Anzahl (u16), je Miniatur: i (u32),
    k (24 Zeichen), Laenge (u32), Bytes. Alles, was nicht genau passt -
    auch ein Rest am Ende -, ist ein Fehler (ValueError)."""
    roh = bytes(roh or b"")
    if len(roh) < 6 or roh[:4] != MINI_PAKET_MAGIC:
        raise ValueError("kein Miniaturen-Paket")
    anzahl = struct.unpack("<H", roh[4:6])[0]
    if not 0 < anzahl <= MINI_PAKET_ANZAHL:
        raise ValueError("Anzahl ungueltig")
    pos, teile = 6, []
    for _n in range(anzahl):
        if pos + 32 > len(roh):
            raise ValueError("Paket zu kurz")
        i, = struct.unpack("<I", roh[pos:pos + 4])
        try:
            k = roh[pos + 4:pos + 28].decode("ascii")
        except UnicodeDecodeError:
            raise ValueError("Schluessel ungueltig")
        laenge, = struct.unpack("<I", roh[pos + 28:pos + 32])
        pos += 32
        if laenge < 8 or laenge > MINI_MAX or pos + laenge > len(roh):
            raise ValueError("Laenge ungueltig")
        teile.append((i, k, roh[pos:pos + laenge]))
        pos += laenge
    if pos != len(roh):
        raise ValueError("Rest am Ende des Pakets")
    return teile


class MiniaturAuftrag(object):
    """Der Miniaturen-Auftrag des Frontends fuer den Browser: lesen,
    in Teilen ausgeben, Quellbilder liefern, fertige Miniaturen pruefen
    und ablegen.

    Geschrieben wird NUR in den Zwischenspeicher der Miniaturen
    (<THUMB_CACHE_BASE>/<hd|sd>/<2 Zeichen>/<Schluessel>.art), nur unter
    einem Schluessel, der im Auftrag steht, und nur, wenn Kennung und
    Masse genau dem entsprechen, was das Frontend selbst ablegen wuerde.
    Gelesen werden nur die Dateien, die im Auftrag stehen."""

    def __init__(self, datei=None, cache_basis=None):
        self.datei = datei or MINI_AUFTRAG
        self._cache_basis = cache_basis
        self._lock = threading.Lock()
        self._stand = None              # (mtime, groesse)
        self._daten = None

    def cache_basis(self):
        if self._cache_basis:
            return self._cache_basis
        from fe import art
        return art.THUMB_CACHE_BASE

    def laden(self):
        """Der Auftrag (dict) - oder None. Gemerkt, bis sich die Datei
        aendert."""
        try:
            st = os.stat(self.datei)
        except OSError:
            with self._lock:
                self._stand = self._daten = None
            return None
        kennung = (st.st_mtime, st.st_size)
        with self._lock:
            if self._stand == kennung:
                return self._daten
        try:
            with open(self.datei, encoding="utf-8") as f:
                daten = json.load(f)
            if not isinstance(daten, dict) or not isinstance(
                    daten.get("cover"), list):
                daten = None
        except (OSError, ValueError):
            daten = None
        with self._lock:
            self._stand, self._daten = kennung, daten
        return daten

    def stand(self):
        d = self.laden()
        if not d:
            return {"da": False}
        try:
            zeit = os.stat(self.datei).st_mtime
        except OSError:
            zeit = 0
        return {"da": True, "zeit": int(zeit),
                "cover": len(d["cover"]),
                "miniaturen": sum(len(e.get("k") or []) for e in d["cover"]
                                  if isinstance(e, dict)),
                "hd": bool(d.get("hd")), "scharf": bool(d.get("scharf")),
                "algo": d.get("algo"), "passt": d.get("algo") == MINI_ALGO,
                # Build 476: darf Dragend PC grosse Miniaturen als JPEG
                # schicken? Aeltere Builds sagen nichts, dann kommt ART1.
                "jpeg": _jpeg_lesbar()}

    def _pfad(self, d, k):
        return os.path.join(self.cache_basis(), "hd" if d.get("hd") else "sd",
                            k[:2], k + ".art")

    def _eintrag(self, i):
        d = self.laden()
        if not d:
            raise ValueError("kein Auftrag")
        if not isinstance(i, int) or not 0 <= i < len(d["cover"]):
            raise ValueError("Eintrag unbekannt")
        e = d["cover"][i]
        if not isinstance(e, dict) or not isinstance(e.get("p"), str):
            raise ValueError("Eintrag ungueltig")
        return d, e

    def teil(self, von, anzahl, pfade=False):
        """[{i, name, k: [{b, h, k}]}] ab Eintrag von - nur die Kaesten,
        deren Miniatur noch nicht auf der Karte liegt (ein Eintrag ganz
        ohne offene faellt weg). pfade=True (Build 416, nur auf
        ausdruecklichen Wunsch): dazu "p", der Pfad des Quellbilds."""
        d = self.laden()
        if not d:
            raise ValueError("kein Auftrag")
        if not isinstance(von, int) or not isinstance(anzahl, int) \
                or von < 0 or not 0 < anzahl <= MINI_TEIL_MAX:
            raise ValueError("Bereich ungueltig")
        raus = []
        for i in range(von, min(len(d["cover"]), von + anzahl)):
            e = d["cover"][i]
            if not isinstance(e, dict) or not isinstance(e.get("p"), str):
                continue
            offen = [{"b": k["b"], "h": k["h"], "k": k["k"]}
                     for k in (e.get("k") or []) if self._kasten_gut(k)
                     and not os.path.exists(self._pfad(d, k["k"]))]
            if offen:
                eintrag = {"i": i, "name": os.path.basename(e["p"]),
                           "k": offen}
                if pfade:
                    # Build 416: der Komplettlauf von Dragend PC hat das
                    # Bild eben selbst hochgeladen (die Antwort nannte den
                    # Pfad) und muss es nicht noch einmal holen
                    eintrag["p"] = e["p"]
                raus.append(eintrag)
        return raus

    @staticmethod
    def _kasten_gut(k):
        return (isinstance(k, dict) and isinstance(k.get("k"), str)
                and re.fullmatch(r"[0-9a-f]{24}", k["k"]) is not None
                and isinstance(k.get("b"), int) and isinstance(k.get("h"),
                                                               int)
                and 0 < k["b"] <= 8192 and 0 < k["h"] <= 8192)

    def quelle(self, i):
        """Die Bytes des Quellbilds von Eintrag i."""
        _d, e = self._eintrag(i)
        with open(e["p"], "rb") as f:
            daten = f.read(MINI_QUELLE_MAX + 1)
        if len(daten) > MINI_QUELLE_MAX:
            raise ValueError("Bild zu gross")
        return daten

    def ablegen(self, i, k, daten):
        """Eine fertige Miniatur pruefen und ablegen. Liefert "neu" oder
        "da" (lag schon); ValueError, wenn etwas nicht stimmt."""
        d, e = self._eintrag(i)
        return self._ablegen(d, e, k, daten, bild_masse(e["p"]))

    def ablegen_paket(self, teile):
        """Build 413: viele Miniaturen auf einmal - teile: [(i, k,
        daten)]. Jede wird geprueft wie mit ablegen(); eine falsche
        verwirft nur sich selbst. -> ["neu" | "da" | ValueError, ...]"""
        d = self.laden()
        masse = {}
        raus = []
        for i, k, daten in teile:
            try:
                if not d:
                    raise ValueError("kein Auftrag")
                if not isinstance(i, int) or not 0 <= i < len(d["cover"]):
                    raise ValueError("Eintrag unbekannt")
                e = d["cover"][i]
                if not isinstance(e, dict) or not isinstance(e.get("p"),
                                                             str):
                    raise ValueError("Eintrag ungueltig")
                if i not in masse:
                    masse[i] = bild_masse(e["p"])
                raus.append(self._ablegen(d, e, k, daten, masse[i]))
            except ValueError as fehler:
                raus.append(fehler)
            except OSError as fehler:
                raus.append(ValueError("Dateifehler: %s"
                                       % type(fehler).__name__))
        return raus

    @staticmethod
    def _zlib_pruefen(daten, n):
        try:
            z = zlib.decompressobj()
            pix = z.decompress(daten, n + 1)
            if len(pix) != n or not z.eof or z.unconsumed_tail:
                raise ValueError("Bildpunkte passen nicht")
        except zlib.error:
            raise ValueError("Bildpunkte kaputt")

    def _ablegen(self, d, e, k, daten, masse):
        kasten = [x for x in (e.get("k") or [])
                  if self._kasten_gut(x) and x["k"] == k]
        if not kasten:
            raise ValueError("Schluessel gehoert nicht zu diesem Eintrag")
        kasten = kasten[0]
        if not masse:
            raise ValueError("Masse des Originals unbekannt")
        soll = miniatur_mass(masse[0], masse[1], kasten["b"], kasten["h"])
        if not isinstance(daten, (bytes, bytearray)) or len(daten) < 8:
            raise ValueError("leer")
        if soll is None:
            if bytes(daten) != b"ARTO\x00\x00\x00\x00":
                raise ValueError("erwartet: die Marke (Original passt)")
        else:
            if daten[:4] not in (b"ART1", b"JPG1") or struct.unpack(
                    "<HH", bytes(daten[4:8])) != tuple(soll):
                raise ValueError("Masse falsch (erwartet %dx%d)" % soll)
            n = soll[0] * soll[1] * 4
            if n > MINI_PIX_MAX:
                raise ValueError("zu gross")
            if daten[:4] == b"JPG1":
                _jpeg_pruefen(bytes(daten[8:]), soll)
            else:
                self._zlib_pruefen(bytes(daten[8:]), n)
        ziel = self._pfad(d, k)
        if os.path.exists(ziel):
            return "da"
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        tmp = ziel + ".tmp_vw%06x" % random.randrange(1 << 24)
        try:
            with open(tmp, "wb") as f:
                f.write(daten)
            os.replace(tmp, ziel)
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        return "neu"


# Build 477: was Dragend PC zusaetzlich liest und zurueckbringt
PC_WEGE = ("/api/laufwerke", "/api/bestand", "/api/sicherung_liste",
           "/api/sicherung_datei", "/api/sicherung_crc",
           "/api/sicherung_dragend", "/api/fehlerbericht")
PC_ABLAGEN = ("/api/spielstand", "/api/sicherung_ablegen",
              "/api/datei_hoch", "/api/docs_hoch")
# Build 478: Dateien und update_all fuer Dragend PC
DATEI_WEGE = ("/api/dateien", "/api/datei", "/api/datei_korb",
              "/api/update_all")
# Build 480: RetroAchievements fuer Dragend PC
ERFOLG_WEGE = ("/api/erfolge", "/api/erfolge_spiel", "/api/ra_symbol")
# Build 480: Anleitungen und Heft-Tests fuer Dragend PC
LESE_WEGE = ("/api/lesen", "/api/spiel_lesen", "/api/anleitung")
# Build 498: Bilder und Anleitungen aus dem Netz (fe/pc_docs.py)
DOCS_WEGE = ("/api/docs_stand", "/api/docs_da")
DATEI_TUN = ("/api/datei_name", "/api/datei_ordner", "/api/datei_weg",
             "/api/datei_zurueck", "/api/update_all",
             "/api/update_all_taste")


class Verwaltung(object):
    """Der Webserver. start_fn(sk, pfad) gibt den Startauftrag an die
    Hauptschleife; sprache_fn() liefert "de" oder "en"."""

    def __init__(self, bestand, start_fn=None, sprache_fn=None, port=None,
                 host="0.0.0.0", pin_fn=None, log=lambda *_: None,
                 geaendert_fn=None, profil_fn=None, boxart=None,
                 auftrag_fn=None, auftrag_datei=None, town_datei=None,
                 town_senden=None, town_bot=None, theme_fn=None,
                 theme_datei=None):
        self.bestand = bestand
        # Build 412: das eigene Farbschema. theme_fn() liefert, was das
        # Frontend kennt (Vorlagen, eigenes, aktives); geschrieben wird
        # nur die Datei - uebernommen wird in der Hauptschleife.
        self.theme_fn = theme_fn
        self.theme_datei = theme_datei or THEME_DATEI
        # Build 399: Dragend Town - die Einstellungen (fe/town.py) und, fuer
        # Tests, wie die Testnachricht verschickt wird.
        self.town_datei = town_datei
        self.town_senden = town_senden
        self.town_bot = town_bot            # Build 400: fuer Tests
        self.town_oeffnen = None            # Build 477: ebenso
        self.bericht_fn = None              # Build 477: fuer Dragend PC
        self.update = None                  # Build 478: fe/fern_update.py
        self.handy = None                   # Build 490: fe/handy.py
        self.start_fn = start_fn
        self.geaendert_fn = geaendert_fn or (lambda art: None)
        self.profil_fn = profil_fn or (lambda: "hd")
        self.boxart = boxart or BoxartLauf(
            fertig_fn=lambda: self.geaendert_fn("cover"))
        self.sprache_fn = sprache_fn or (lambda: "de")
        # Build 390: Miniaturen im Browser. auftrag_fn() bittet das
        # Frontend, den Auftrag zu schreiben (in seiner Hauptschleife).
        self.auftrag_fn = auftrag_fn
        self.mini = MiniaturAuftrag(auftrag_datei)
        self._auftrag_offen = False
        self.mini_neu = None                # Build 499: fe/mini_neu.py
        # Build 389: PORT erst hier lesen, nicht als Vorgabewert - der
        # wird beim Laden des Moduls festgehalten, und die Adresse im
        # Menue (verwaltung_adresse()) liest PORT zur Laufzeit.
        self.port = PORT if port is None else port
        self.host = host
        self.pin_fn = pin_fn or pin
        self.log = log
        self.sperre = Sperre()
        self._httpd = None

    # ------------------------------------------------------ Build 399: Town
    def _town_stand(self):
        """Was die Seite sieht - die Webhook-Adresse NUR gekuerzt."""
        from fe import town as TOWN
        d = TOWN.laden(self.town_datei)
        raus = {k: d[k] for k in TOWN.SCHALTER}
        raus.update(eingerichtet=TOWN.eingerichtet(d), name=d["name"],
                    webhook=TOWN.maskiert(d["webhook"]),
                    # Build 400: der Town-Bot - der Schluessel nur gekuerzt
                    server=d["server"],
                    schluessel=TOWN.schluessel_maskiert(d["schluessel"]),
                    modus=TOWN.modus(d) or "")
        return raus

    def _town_setzen(self, k):
        """Name, Schalter, Webhook setzen. Ein leerer "webhook" laesst
        den alten stehen; "entfernen": true loescht ihn. Eine falsche
        Adresse wird abgelehnt (400), ohne etwas zu speichern."""
        from fe import town as TOWN
        d = TOWN.laden(self.town_datei)
        if k.get("entfernen") is True:
            d["webhook"] = ""
        elif isinstance(k.get("webhook"), str) and k["webhook"].strip():
            if not TOWN.webhook_gueltig(k["webhook"]):
                raise ValueError("keine Discord-Webhook-Adresse")
            d["webhook"] = k["webhook"].strip()
        # Build 400: der Town-Bot. Leere Felder lassen das Alte stehen,
        # "bot_entfernen" loescht beides.
        if k.get("bot_entfernen") is True:
            d["server"] = d["schluessel"] = ""
        else:
            if isinstance(k.get("server"), str) and k["server"].strip():
                server = TOWN.server_saeubern(k["server"])
                if not server:
                    raise ValueError("keine Town-Bot-Adresse")
                d["server"] = server
            if isinstance(k.get("schluessel"), str) \
                    and k["schluessel"].strip():
                if not TOWN.schluessel_gueltig(k["schluessel"].strip()):
                    raise ValueError("kein Town-Schluessel")
                d["schluessel"] = k["schluessel"].strip()
        if isinstance(k.get("name"), str):
            d["name"] = TOWN.name_saeubern(k["name"])
        for s in TOWN.SCHALTER:
            if isinstance(k.get(s), bool):
                d[s] = k[s]
        if not TOWN.speichern(d, self.town_datei):
            raise ValueError("nicht gespeichert")
        self.log("Verwaltung: Town gespeichert (%s)"
                 % (d["server"] if TOWN.modus(d) == "bot" else
                    TOWN.maskiert(d["webhook"]) or "ohne Webhook"))
        self.geaendert_fn("town")
        return self._town_stand()

    def auftrag_erledigt(self):
        """Das Frontend hat den angeforderten Miniaturen-Auftrag
        bearbeitet (geschrieben - oder es gab nichts, oder er wurde am
        Fernseher abgebrochen). Die Seite wartet dann nicht mehr."""
        self._auftrag_offen = False

    def start(self):
        try:
            self._httpd = _http_server.ThreadingHTTPServer(
                (self.host, self.port), self._handler())
        except OSError as e:
            self.log("Verwaltung: Port %d nicht verfuegbar: %s"
                     % (self.port, e))
            self._httpd = None
            return False
        self._httpd.daemon_threads = True
        # Port 0 heisst "irgendein freier" (die Pruefungen nutzen das, um
        # sich nicht gegenseitig einen Port wegzunehmen) - danach steht
        # hier der wirklich belegte.
        self.port = self._httpd.server_address[1]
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
        u = urllib.parse.urlparse(pfad)
        q = urllib.parse.parse_qs(u.query)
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
        if methode == "GET" and u.path.rstrip("/") == "/handy" \
                and self.handy is not None:              # Build 490
            from fe.handy import HTML as _handy_html
            try:
                with open(_handy_html, "rb") as f:
                    return 200, "text/html; charset=utf-8", f.read()
            except OSError:
                return 500, "text/plain", b"handy.html fehlt"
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

    # --------------------------------------- Build 412: Farbschema
    def _theme_stand(self):
        """Fuer die Seite: Vorlagen und eigenes Schema als #rrggbb."""
        roh = {}
        if self.theme_fn is not None:
            try:
                roh = self.theme_fn() or {}
            except Exception as e:                       # noqa: BLE001
                self.log("Verwaltung: Farbschema lesen: %s" % e)
                roh = {}

        def wandeln(th):
            if not isinstance(th, dict):
                return None
            f = {k: farbe_hex(th.get(k)) for k in THEME_FELDER}
            if not all(f.values()):
                return None
            return {"farben": f, "monochrome": bool(th.get("monochrome"))}
        vorlagen = []
        for name, th in (roh.get("vorlagen") or []):
            w = wandeln(th)
            if w:
                w["name"] = str(name)
                w["titel"] = str((roh.get("namen") or {}).get(name) or name)
                vorlagen.append(w)
        return {"vorlagen": vorlagen, "eigen": wandeln(roh.get("eigen")),
                "aktiv": str(roh.get("aktiv") or "")}

    def _theme_setzen(self, k):
        """Das eigene Schema schreiben - im Format von frontend.py
        (eigenes_theme_speichern): sechs Farben als [r, g, b] und
        "monochrome". Eine falsche Farbe: 400, nichts geschrieben."""
        farben = k.get("farben")
        if not isinstance(farben, dict):
            raise ValueError("keine Farben")
        daten = {}
        for feld in THEME_FELDER:
            rgb = farbe_rgb(farben.get(feld))
            if rgb is None:
                raise ValueError("Farbe %s ungueltig" % feld)
            daten[feld] = rgb
        daten["monochrome"] = k.get("monochrome") is True
        verwenden = k.get("verwenden") is True
        ziel = self.theme_datei
        tmp = ziel + ".tmp"
        ordner = os.path.dirname(ziel)
        if ordner:
            os.makedirs(ordner, exist_ok=True)
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(daten, fh, indent=1, sort_keys=True)
            os.replace(tmp, ziel)
        except OSError:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        self.log("Verwaltung: eigenes Farbschema gespeichert%s"
                 % (" und eingeschaltet" if verwenden else ""))
        self.geaendert_fn("theme_an" if verwenden else "theme")
        return {"ok": True, "verwenden": verwenden,
                "eigen": {"farben": {f: farbe_hex(daten[f])
                                     for f in THEME_FELDER},
                          "monochrome": daten["monochrome"]}}

    # ------------------------------ Build 477: Dragend PC (fe/pc_zugriff)
    def _pc_lesen(self, pfad, q):
        from fe import pc_zugriff as PCZ

        def eins(name):
            return (q.get(name) or [""])[0]

        def zahl(name):
            try:
                return int(eins(name))
            except ValueError:
                raise ValueError("Angaben ungueltig")
        if pfad == "/api/laufwerke":
            erg = PCZ.laufwerke()
        elif pfad == "/api/bestand":
            erg = PCZ.bestand(self.bestand, eins("sys"), zahl("von"),
                              zahl("anzahl"))
        elif pfad == "/api/sicherung_liste":
            erg = PCZ.liste()
        elif pfad == "/api/sicherung_crc":
            erg = {"crc": PCZ.pruefsumme(eins("name"))}
        elif pfad == "/api/sicherung_datei":
            return 200, "application/octet-stream", PCZ.datei_teil(
                eins("name"), zahl("von"))
        elif pfad == "/api/sicherung_dragend":
            return 200, "application/zip", PCZ.dragend_sicherung()
        else:
            info = None
            try:
                info = self.bericht_fn() if self.bericht_fn else None
            except Exception as e:                       # noqa: BLE001
                self.log("Verwaltung: Fehlerbericht: %s" % e)
            return 200, "application/zip", PCZ.fehlerbericht(info)[1]
        return 200, "application/json", _j(erg)

    # ------------------- Build 478: Dateien (fe/pc_dateien), update_all
    def _dateien_lesen(self, pfad, q):
        from fe import pc_dateien as PCD

        def eins(name):
            return (q.get(name) or [""])[0]
        try:
            von = int(eins("von") or 0)
        except ValueError:
            raise ValueError("Angaben ungueltig")
        if pfad == "/api/datei":
            return 200, "application/octet-stream", PCD.teil(
                eins("lw"), eins("pfad"), von)
        if pfad == "/api/dateien":
            erg = PCD.auflisten(eins("lw"), eins("pfad"), von) \
                if eins("lw") else {"laufwerke": PCD.laufwerke()
                                    if PCD.an() else [], "an": PCD.an()}
        elif pfad == "/api/datei_korb":
            erg = PCD.korb()
        else:
            from fe import fern_update as FU
            erg = dict(self.update.stand() if self.update else {},
                       da=bool(self.update) and FU.moeglich(),
                       letzter=FU.letzter())
        return 200, "application/json", _j(erg)

    def _erfolge_lesen(self, pfad, q):
        """Build 480: fe/pc_erfolge.py. Der RA-Zugang bleibt hier."""
        from fe import pc_erfolge as PCE

        def eins(name):
            return (q.get(name) or [""])[0]
        if pfad == "/api/ra_symbol":
            daten = PCE.symbol(eins("name"))
            if daten is None:
                return 404, "application/json", _j({"fehler": "kein Icon"})
            return 200, "image/png", daten
        neu = eins("neu") == "1"
        if pfad == "/api/erfolge":
            return 200, "application/json", _j(PCE.uebersicht(neu))
        try:
            nr = int(eins("nr"))
        except ValueError:
            raise ValueError("Angaben ungueltig")
        return 200, "application/json", _j(PCE.spiel(nr, neu))

    def _mini(self, neu):
        """Der grosse Miniaturen-Auftrag oder der fuer ein paar Spiele."""
        if not neu:
            return self.mini
        if self.mini_neu is None:
            raise ValueError("nicht moeglich")
        return self.mini_neu

    def _docs_lesen(self, pfad, q):
        """Build 498: fe/pc_docs.py."""
        from fe import pc_docs as PCDO

        def eins(name):
            return (q.get(name) or [""])[0]
        if pfad == "/api/docs_stand":
            erg = PCDO.stand(self.bestand, eins("sys"), ARCADE)
        else:
            erg = PCDO.vorhanden(eins("sys"), eins("art"), eins("ordner"))
        return 200, "application/json", _j(erg)

    def _anleitungen_lesen(self, pfad, q):
        """Build 480: fe/pc_lesen.py."""
        from fe import pc_lesen as PCL

        def eins(name):
            return (q.get(name) or [""])[0]
        sk = eins("sys")
        if pfad == "/api/lesen":
            return 200, "application/json", _j(PCL.liste(
                self.bestand._spiele_gemerkt(sk), sk))
        if pfad == "/api/spiel_lesen":
            return 200, "application/json", _j(PCL.spiel(sk, eins("name")))
        try:
            von = int(eins("von") or 0)
        except ValueError:
            raise ValueError("Angaben ungueltig")
        return 200, "application/octet-stream", PCL.teil(
            sk, eins("name"), von)

    def _dateien_tun(self, pfad, k):
        from fe import pc_dateien as PCD
        erg = {"ok": True}
        if pfad == "/api/update_all":
            from fe import fern_update as FU
            if not self.update or not FU.moeglich():
                raise ValueError("update_all nicht da")
            self.update.anfordern()
            self.log("Verwaltung: update_all angefordert")
        elif pfad == "/api/update_all_taste":
            if not self.update:
                raise ValueError("laeuft nicht")
            self.update.taste(k.get("taste"))
        elif pfad == "/api/datei_zurueck":
            PCD.zurueck(str(k.get("id", "")))
            self.log("Verwaltung: aus dem Papierkorb: %s" % k.get("id"))
        elif pfad == "/api/datei_weg":
            erg["id"] = PCD.loeschen(k.get("lw"), k.get("pfad"))
            self.log("Verwaltung: in den Papierkorb %s/%s"
                     % (k.get("lw"), k.get("pfad")))
        elif pfad == "/api/datei_name":
            PCD.umbenennen(k.get("lw"), k.get("pfad"), k.get("name"))
            self.log("Verwaltung: %s/%s heisst jetzt %s"
                     % (k.get("lw"), k.get("pfad"), k.get("name")))
        else:
            PCD.neuer_ordner(k.get("lw"), k.get("pfad"), k.get("name"))
        return 200, "application/json", _j(erg)

    def _api(self, methode, pfad, q, kopf, koerper, lesen):
        b = self.bestand
        if pfad.startswith("/api/handy/") and self.handy is not None:
            r = self.handy.api(methode, pfad, q, koerper)     # Build 490
            return r if len(r) == 3 else (r[0], "application/json", _j(r[1]))
        if methode == "GET":
            if pfad == "/api/theme":
                return 200, "application/json", _j(self._theme_stand())
            if pfad == "/api/town":
                return 200, "application/json", _j(self._town_stand())
            if pfad == "/api/info":
                return 200, "application/json", _j({
                    "pin": bool(self.pin_fn()), "sprache": self.sprache_fn(),
                    "build": build_id(),
                    # Build 416: CRT ("sd") oder HDMI ("hd") - wohin der
                    # Komplettlauf von Dragend PC die Cover legt
                    "profil": self.profil_fn()})
            if pfad == "/api/systeme":
                return 200, "application/json", _j(b.uebersicht())
            if pfad == "/api/spiele":
                sk = (q.get("sys") or [""])[0]
                return 200, "application/json", _j(b.spiele(sk))
            if pfad == "/api/papierkorb":
                return 200, "application/json", _j(b.papierkorb())
            if pfad == "/api/cover_stand":
                return 200, "application/json", _j(
                    b.cover_stand((q.get("sys") or [""])[0]))
            if pfad == "/api/cover_fehlend":
                try:
                    von = int((q.get("von") or [""])[0])
                    anzahl = int((q.get("anzahl") or [""])[0])
                except ValueError:
                    raise ValueError("Bereich ungueltig")
                return 200, "application/json", _j(b.cover_fehlend(
                    (q.get("sys") or [""])[0], von, anzahl))
            if pfad == "/api/statistik":
                return 200, "application/json", _j(b.statistik())
            if pfad == "/api/bewertungen":
                return 200, "application/json", _j(b.bewertungen())
            if pfad == "/api/boxart_stand":
                return 200, "application/json", _j(self.boxart.stand())
            if pfad == "/api/miniaturen" and (q.get("neu") or [""])[0]:
                return 200, "application/json", _j(self._mini(True).stand())
            if pfad == "/api/miniaturen":
                st = self.mini.stand()
                st["angefordert"] = self._auftrag_offen
                return 200, "application/json", _j(st)
            if pfad == "/api/miniatur_quelle":
                try:
                    i = int((q.get("i") or [""])[0])
                except ValueError:
                    raise ValueError("Eintrag unbekannt")
                return 200, "application/octet-stream", self._mini(
                    (q.get("neu") or [""])[0]).quelle(i)
            if pfad == "/api/cover_bild":
                c = b.cover_nach_name((q.get("sys") or [""])[0],
                                      (q.get("name") or [""])[0])
                if not c:
                    return 404, "application/json", _j({"fehler": "kein Cover"})
                return 200, c[0], c[1]
            if pfad == "/api/cover":
                c = b.cover((q.get("sys") or [""])[0],
                            (q.get("pfad") or [""])[0])
                if not c:
                    return 404, "application/json", _j({"fehler": "kein Cover"})
                return 200, c[0], c[1]
            if pfad in PC_WEGE:
                return self._pc_lesen(pfad, q)
            if pfad in DATEI_WEGE:
                return self._dateien_lesen(pfad, q)
            if pfad in ERFOLG_WEGE:
                return self._erfolge_lesen(pfad, q)
            if pfad in LESE_WEGE:
                return self._anleitungen_lesen(pfad, q)
            if pfad in DOCS_WEGE:
                return self._docs_lesen(pfad, q)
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
            nur = (q.get("nur") or [""])[0] or None
            if nur not in (None, "hd", "sd"):
                raise ValueError("Ordner ungueltig")
            b._spiel(sk, sp, nur_cover=True)  # erst pruefen, dann lesen
            daten = lesen(groesse)
            ziele = b.cover_setzen(sk, sp, daten, nur=nur)
            self.log("Verwaltung: Cover gesetzt %s" % ", ".join(ziele))
            self.geaendert_fn("cover")
            return 200, "application/json", _j({"pfade": ziele})
        if pfad == "/api/miniatur":
            try:
                groesse = int(kopf.get("Content-Length", "-1"))
                i = int((q.get("i") or [""])[0])
            except ValueError:
                raise ValueError("Angaben ungueltig")
            if groesse < 8 or groesse > MINI_MAX:
                raise ValueError("Miniatur zu gross oder leer")
            daten = lesen(groesse)
            erg = self._mini((q.get("neu") or [""])[0]).ablegen(
                i, (q.get("k") or [""])[0], daten)
            return 200, "application/json", _j({"ergebnis": erg})
        if pfad in PC_ABLAGEN:
            # Build 477: Sicherung von Dragend PC zurueck
            from fe import pc_zugriff as PCZ
            name = (q.get("name") or [""])[0]
            try:
                groesse = int(kopf.get("Content-Length", "-1"))
                zeit = int((q.get("zeit") or ["0"])[0])
            except ValueError:
                raise ValueError("Angaben ungueltig")
            if pfad == "/api/docs_hoch":
                from fe import pc_docs as PCDO
                wo = [(q.get(x) or [""])[0] for x in ("sys", "art",
                                                      "ordner")]
                neu = PCDO.ablegen(*wo, name, lesen, groesse)
                if neu:
                    self.log("Verwaltung: dazugelegt docs/%s/%s"
                             % (wo[2], name))
                return 200, "application/json", _j({"neu": neu})
            if pfad == "/api/datei_hoch":
                from fe import pc_dateien as PCD
                wo = [(q.get(x) or [""])[0] for x in ("lw", "pfad")]
                erg = PCD.hinauf(wo[0], wo[1], name, lesen, groesse, zeit,
                                 (q.get("ersetzen") or ["0"])[0] == "1")
                self.log("Verwaltung: %s nach %s/%s: %s"
                         % (name, wo[0], wo[1], erg))
                return 200, "application/json", _j({"ergebnis": erg})
            neu = PCZ.spielstand_schreiben(name, lesen, groesse, zeit) \
                if pfad == "/api/spielstand" else \
                PCZ.sicherung_ablegen(name, lesen, groesse)
            if neu:
                self.log("Verwaltung: zurueckgebracht: %s" % name)
            return 200, "application/json", _j({"neu": neu})
        if pfad == "/api/miniaturen_paket":
            # Build 413: viele Miniaturen in einer Anfrage
            try:
                groesse = int(kopf.get("Content-Length", "-1"))
            except ValueError:
                raise ValueError("Angaben ungueltig")
            if groesse < 6 or groesse > MINI_PAKET_MAX:
                raise ValueError("Paket zu gross oder leer")
            teile = paket_zerlegen(lesen(groesse))
            erg = self.mini.ablegen_paket(teile)
            neu = sum(1 for x in erg if x == "neu")
            return 200, "application/json", _j({"ergebnisse": [
                {"fehler": str(x)} if isinstance(x, Exception)
                else {"ergebnis": x} for x in erg], "neu": neu})
        k = koerper if isinstance(koerper, dict) else {}
        if pfad in DATEI_TUN:
            return self._dateien_tun(pfad, k)
        if pfad == "/api/miniaturen_teil":
            return 200, "application/json", _j(
                self._mini(k.get("auftrag") == "neu").teil(
                    k.get("von"), k.get("anzahl"),
                    pfade=k.get("pfade") is True))
        if pfad == "/api/mini_neu":
            # Build 499: nur fuer die genannten Spiele
            if not self.bestand.bekannt(k.get("sys")):
                raise ValueError("unbekanntes System")
            return 200, "application/json", _j({"nr": self._mini(
                True).wuenschen(k["sys"], k.get("namen"))})
        if pfad == "/api/miniaturen_auftrag":
            if not self.auftrag_fn:
                raise ValueError("Auftrag nicht moeglich")
            self._auftrag_offen = True
            self.auftrag_fn()
            self.log("Verwaltung: Miniaturen-Auftrag angefordert")
            return 200, "application/json", _j({"ok": True})
        if pfad == "/api/docs_ende":
            # einmal am Ende, nicht je Datei: Danach liest Dragend die
            # Bildordner neu
            from fe import pc_docs as PCDO
            PCDO.fertig()
            self.geaendert_fn("cover")
            return 200, "application/json", _j({"ok": True})
        if pfad == "/api/miniaturen_ende":
            n = k.get("neu")
            if k.get("auftrag") == "neu":
                self._mini(True).vergessen()
            self.log("Verwaltung: Miniaturen aus dem Browser: %s neu"
                     % (n if isinstance(n, int) else "?"))
            self.geaendert_fn("miniaturen")
            return 200, "application/json", _j({"ok": True})
        if pfad == "/api/cover_zuordnen":
            return 200, "application/json", _j(
                b.cover_zuordnen(k.get("sys"), k.get("dateien")))
        if pfad == "/api/boxart_laden":
            sk = k.get("sys")
            if not b.bekannt(sk):
                raise ValueError("unbekanntes System")
            if not b.boxart_moeglich(sk):
                raise ValueError("kein Boxart-Download fuer dieses System")
            self.boxart.starten(sk, self.profil_fn())
            self.log("Verwaltung: Boxart-Download fuer %s gestartet" % sk)
            return 200, "application/json", _j({"ok": True})
        if pfad == "/api/town":
            return 200, "application/json", _j(self._town_setzen(k))
        if pfad == "/api/town_anmelden":
            # Build 477: ohne Discord anmelden (Bot ab 2.4). Der Schluessel
            # bleibt auf dem MiSTer, die Seite sieht ihn nur gekuerzt.
            from fe import town_anmelden as TA
            ok, grund = TA.einrichten(
                k.get("server"), k.get("name"),
                sichtbar=str(k.get("sichtbar") or "online"),
                pfad=self.town_datei, oeffnen=self.town_oeffnen)
            if ok:
                self.log("Verwaltung: bei der Town angemeldet")
                self.geaendert_fn("town")
            return 200, "application/json", _j(
                dict(self._town_stand(), ok=ok, grund=grund or ""))
        if pfad == "/api/theme":
            return 200, "application/json", _j(self._theme_setzen(k))
        if pfad == "/api/town_test":
            from fe import town as TOWN
            d = TOWN.laden(self.town_datei)
            if not TOWN.eingerichtet(d):
                raise ValueError("Town nicht eingerichtet")
            if TOWN.modus(d) == "bot":
                # Build 400: beim Town-Bot "hallo" - er antwortet mit
                # dem Namen, unter dem er einen kennt
                ok, status, antwort = (self.town_bot or TOWN.bot_anfrage)(
                    d["server"], d["schluessel"], "/api/hallo", {})
                return 200, "application/json", _j({
                    "ok": bool(ok), "status": status, "bot": True,
                    "name": (antwort or {}).get("name", ""),
                    # Build 407: Bot beim Betreiber (https) - dann kein
                    # Firewall-Hinweis
                    "https": d["server"].lower().startswith("https://")})
            text = ("👋 Test aus Dragend - **%s** ist mit der Town verbunden."
                    if self.sprache_fn() == "de" else
                    "👋 Test from Dragend - **%s** is connected to the town.")
            ok, status = (self.town_senden or TOWN.senden_jetzt)(
                d["webhook"], text % TOWN.entschaerfen(TOWN.anzeigename(d)))
            return 200, "application/json", _j({"ok": bool(ok),
                                                "status": status})
        if pfad == "/api/name":
            neu = b.name_setzen(k.get("sys"), k.get("pfad"), k.get("name"))
            self.geaendert_fn("namen")
            return 200, "application/json", _j({"name": neu})
        if pfad == "/api/favorit":
            jetzt = b.favorit(k.get("sys"), k.get("pfad"))
            self.geaendert_fn("favoriten")
            return 200, "application/json", _j({"favorit": jetzt})
        if pfad == "/api/start":
            # (Arcade ist kein Eintrag in b.systeme - _im_system()
            # sagt dort immer nein: am Fernseher starten.)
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

        class H(_http_server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _antwort(self, status, typ, body, schliessen=False):
                self.send_response(status)
                if schliessen:
                    self.send_header("Connection", "close")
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
                u = urllib.parse.urlparse(self.path)
                koerper = None
                roh = u.path in ("/api/hochladen", "/api/cover",
                                 "/api/miniatur", "/api/miniaturen_paket") \
                    or u.path in PC_ABLAGEN
                if not roh:
                    try:
                        n = int(self.headers.get("Content-Length", 0))
                        if n > 65536:
                            raise ValueError
                        koerper = json.loads(self.rfile.read(n) or b"{}")
                    except (ValueError, TypeError):
                        self._antwort(400, "text/plain", b"bad json")
                        return
                erg = srv.anfrage("POST", self.path, self.headers,
                                  self.client_address[0], koerper,
                                  self.rfile.read)
                schliessen = roh and (u.path not in (
                    "/api/miniatur", "/api/miniaturen_paket")
                    or erg[0] != 200)
                self._antwort(*erg, schliessen=schliessen)
                if schliessen:
                    # Bei einem Fehler vor dem Lesen liegt der Inhalt noch
                    # in der Leitung - die Verbindung danach schliessen.
                    # (Eine angenommene Miniatur ist ganz gelesen: die
                    # Verbindung bleibt fuer die naechste offen.)
                    self.close_connection = True

        return H


def _j(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")
