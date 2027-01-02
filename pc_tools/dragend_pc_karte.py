#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - Dragend auf die SD-Karte bringen (Dragend PC 1.6).

NUTZER: "was koennen wir noch am pc program verbessern? ersteinrichtung?
sd karte am pc vorbereiten?" - die Karte eines fertig eingerichteten MiSTer
steckt im PC, das Programm legt Dragend darauf ab. Beim naechsten
Einschalten startet es.

WARUM DAS OHNE INSTALLER AUF DEM MISTER GEHT: Der Bereich der Karte, den
Windows sieht, ist auf dem MiSTer /media/fat. Dort liegt auch
linux/user-startup.sh, das beim Einschalten laeuft (/etc/init.d/S99user).
Eine NEUinstallation ist nur Kopieren plus eine Zeile in dieser Datei.
Die Regeln unten sind die von Scripts/Frontend_Install_Offline.sh;
tools/test_dragend_pc_karte.py laesst den echten Installer laufen und
vergleicht das Ergebnis Datei fuer Datei.

WAS DIESES PROGRAMM NIE TUT:
  * formatieren oder ein Linux aufspielen,
  * auf etwas schreiben, das keine MiSTer-Karte ist (ist_mister()),
  * ein vorhandenes Dragend anfassen - Updates sichern vorher die alte
    Fassung, und das macht der Installer am MiSTer,
  * MiSTer.ini, WLAN-Zugang oder andere fremde Dateien aendern. Einzige
    Ausnahme ist die eine Zeile in user-startup.sh, mit Sicherung.

BRICHT ES AB, startet nichts Halbes: Die Startzeile kommt zuletzt, jede
Datei entsteht unter .tmp und wird dann umbenannt, und solange MARKE liegt,
macht ein neuer Lauf weiter.

Nur Standardbibliothek, ohne Oberflaeche.
"""
import http.client
import json
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile

from dragend_pc_arbeit import _Lauf

PAKET_URL = ("https://github.com/dragrem2k-coder/mister-frontend/archive/"
             "refs/heads/main.zip")
UA = {"User-Agent": "Dragend-PC/1.0 "
                    "(+https://github.com/dragrem2k-coder/mister-frontend)"}
# GitHub nennt die Groesse des Pakets nicht - nur fuer den Balken
PAKET_GESCHAETZT = 72 * 1024 * 1024
RESERVE = 50 * 1024 * 1024
MARKE = "pc_einrichtung_laeuft"
PAKET_GILT = 3600                    # Sekunden
_PAKETE = {}                         # {Adresse: (ZIP, Zeit), "ordner": ...}
STARTZEILE = b"/media/fat/frontend/frontend_boot.sh &\n"

# (Ordner im Paket, Endungen, Ziel, vorhandene behalten) - Reihenfolge und
# Muster wie im Offline-Installer
REGELN = (
    ("frontend", (".py", ".sh", ".html"), "frontend", False),
    ("frontend/sysart", (".art", ".jpg"), "frontend/sysart", False),
    ("frontend/sysart/_weitere_systeme_noch_nicht_unterstuetzt", (".art",),
     "frontend/sysart/_weitere_systeme_noch_nicht_unterstuetzt", False),
    ("frontend/sysart_foto", (".art",), "frontend/sysart_foto", True),
    ("frontend/sysart/eckig", (".art", ".bin", ".json"),
     "frontend/sysart/eckig", False),
    ("frontend/ladeszenen", (".bin",), "frontend/ladeszenen", False),
    ("frontend/sfx_source", (".wav",), "frontend/sfx_source", True),
    ("frontend/sfx", (".mp3",), "frontend/sfx", True),
    ("frontend/boot_logo", (".art",), "frontend/boot_logo", True),
    ("frontend/fe", (".py",), "frontend/fe", False),
    ("Scripts", (".sh",), "Scripts", False),
)
EINZELN = (("frontend/LATEST_BUILD.json", "frontend/LATEST_BUILD.json"),
           ("frontend/libdragend.so", "frontend/libdragend.so"),
           ("music/LIESMICH.txt", "frontend/music/LIESMICH.txt"))
ORDNER = ("art", "art_hd", "meta", "music", "bootanim")
# Fehlt davon etwas, ist es kein vollstaendiges Paket (die ZIP eines
# einzelnen Builds enthaelt nur die geaenderten Dateien)
PFLICHT = ("frontend/frontend.py", "frontend/dragend_frontend.py",
           "frontend/frontend_boot.sh", "frontend/LATEST_BUILD.json",
           "frontend/libdragend.so", "frontend/fe/scan.py",
           "frontend/fe/art.py", "frontend/sysart/SNES.art",
           "Scripts/Frontend_Install.sh", "Scripts/Frontend_Uninstall.sh")


class KartenFehler(Exception):
    """grund: Schluessel fuer den Text der Oberflaeche"""

    def __init__(self, grund, zusatz=""):
        Exception.__init__(self, "%s %s" % (grund, zusatz))
        self.grund, self.zusatz = grund, zusatz


# ------------------------------------------------------------ Laufwerke
def ist_mister(wurzel):
    """Eine fertig eingerichtete MiSTer-Karte? Hauptprogramm, Menue-Core
    und das Linux des MiSTer muessen da sein. Eine Platte nur mit Spielen
    hat das nicht."""
    return all(os.path.isfile(os.path.join(wurzel, *p.split("/")))
               for p in ("MiSTer", "menu.rbf", "linux/linux.img"))


def laufwerke_windows():
    """[(Wurzel, Name)] - alle Wechsel- und Festplatten ausser der, von der
    Windows laeuft. Manche Kartenleser melden sich als Festplatte."""
    import ctypes
    k = ctypes.windll.kernel32
    k.GetDriveTypeW.argtypes = [ctypes.c_wchar_p]
    eigen = (os.environ.get("SystemDrive") or "C:").upper()
    # ein leerer Kartenleser soll kein "Kein Datentraeger" aufmachen
    alt = k.SetErrorMode(1)
    raus = []
    try:
        maske = k.GetLogicalDrives()
        for i in range(26):
            lw = "%s:" % chr(65 + i)
            if not maske >> i & 1 or lw == eigen:
                continue
            wurzel = lw + "\\"
            if k.GetDriveTypeW(wurzel) not in (2, 3):
                continue
            name = ctypes.create_unicode_buffer(261)
            if not k.GetVolumeInformationW(ctypes.c_wchar_p(wurzel), name,
                                           261, None, None, None, None, 0):
                continue
            raus.append((wurzel, name.value))
    finally:
        k.SetErrorMode(alt)
    return raus


def dateisystem(wurzel):
    """"exfat", "fat" (FAT32), "ntfs" oder "" (unbekannt)"""
    if sys.platform != "win32":
        return ""
    import ctypes
    name = ctypes.create_unicode_buffer(64)
    if not ctypes.windll.kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p(os.path.splitdrive(wurzel)[0] + "\\"), None, 0,
            None, None, None, name, 64):
        return ""
    n = name.value.lower()
    return "fat" if n.startswith("fat") else n


def usb_platten(liste=None):
    """[(Wurzel, Name)] - andere Laufwerke mit einem Ordner games."""
    return [(w, n) for w, n in (laufwerke() if liste is None else liste)
            if not ist_mister(w) and os.path.isdir(os.path.join(w, "games"))]


def laufwerke():
    if sys.platform == "win32":
        return laufwerke_windows()
    raus = []
    for basis in ("/media/%s" % os.environ.get("USER", ""), "/media", "/mnt",
                  "/run/media/%s" % os.environ.get("USER", ""), "/Volumes"):
        try:
            raus += [(os.path.join(basis, n), n)
                     for n in sorted(os.listdir(basis))]
        except OSError:
            pass
    return raus


def karten(liste=None):
    """Die MiSTer-Karten: [{wurzel, name, frei, gesamt, stand, build}]"""
    raus = []
    for wurzel, name in (laufwerke() if liste is None else liste):
        try:
            if not ist_mister(wurzel):
                continue
            platz = shutil.disk_usage(wurzel)
        except OSError:
            continue
        s, build = stand(wurzel)
        raus.append({"wurzel": wurzel, "name": name, "frei": platz.free,
                     "gesamt": platz.total, "stand": s, "build": build})
    return raus


def build_lesen(roh):
    try:
        return int(str(json.loads(roh)["build_id"]).rsplit("-", 1)[-1])
    except (KeyError, TypeError, ValueError):
        return 0


def stand(wurzel):
    """("leer" | "halb" | "da", Build) - "halb": ein Lauf dieses Programms
    ist nicht fertig geworden."""
    f = os.path.join(wurzel, "frontend")
    build = 0
    try:
        with open(os.path.join(f, "LATEST_BUILD.json"), "rb") as d:
            build = build_lesen(d.read())
    except OSError:
        pass
    if os.path.exists(os.path.join(f, MARKE)):
        return "halb", build
    if os.path.exists(os.path.join(f, "frontend.py")):
        return "da", build
    return "leer", 0


# ---------------------------------------------------------------- Paket
def paket_wurzel(namen):
    """Der Ordner im Archiv, in dem frontend/ liegt ("" oder "xyz/")."""
    k = [n[:-len("frontend/frontend.py")] for n in namen
         if n == "frontend/frontend.py" or n.endswith("/frontend/frontend.py")]
    if not k:
        raise KartenFehler("kein_paket")
    return min(k, key=len)


def paket_plan(namen):
    """[(Name im Archiv, Ziel auf der Karte, vorhandene behalten)]"""
    namen = set(namen)
    w = paket_wurzel(namen)
    fehlt = [p for p in PFLICHT if w + p not in namen]
    if fehlt:
        raise KartenFehler("unvollstaendig", fehlt[0])
    je = {}
    for n in namen:
        if n.startswith(w) and not n.endswith("/"):
            ordner, _, datei = n[len(w):].rpartition("/")
            je.setdefault(ordner, []).append(datei)
    raus = []
    for quelle, endungen, ziel, behalten in REGELN:
        for datei in sorted(je.get(quelle, ())):
            # der Name landet auf der Karte: nichts, was aus dem Ordner fuehrt
            if datei.startswith(".") or "\\" in datei or ":" in datei:
                continue
            if datei.endswith(endungen):
                raus.append(("%s%s/%s" % (w, quelle, datei),
                             "%s/%s" % (ziel, datei), behalten))
    raus += [(w + q, z, False) for q, z in EINZELN if w + q in namen]
    return raus


# ---------------------------------------------------------- Einstellungen
def versatz_pc():
    """Der Versatz dieses PCs zur Weltzeit in halben Stunden - so, wie ihn
    die Einrichtung am MiSTer auch speichert."""
    return round((time.localtime().tm_gmtoff or 0) / 1800.0) / 2.0


def einstellungen(sprache="de", versatz=None, verwaltung=True, pin="",
                  wertungen=False, assistent_aus=True):
    """{Datei in frontend/: Inhalt oder None (soll nicht da sein)}"""
    if sprache not in ("de", "en"):
        raise ValueError("Sprache")
    pin = str(pin or "").strip()
    if pin and not re.fullmatch(r"[0-9]{4}", pin):
        raise KartenFehler("pin_falsch")
    d = {"language": sprache.encode("ascii"),
         "verwaltung_an": b"" if verwaltung else None,
         "verwaltung_pin": (pin + "\n").encode("ascii")
         if verwaltung and pin else None,
         "wertungen_an": b"" if wertungen else None,
         "setup_wizard_done": b"" if assistent_aus else None}
    if versatz is not None:
        d["timezone_offset"] = str(float(versatz)).encode("ascii")
    return d


def startdatei(alt):
    """Neuer Inhalt von user-startup.sh - oder None, wenn die Zeile schon
    drinsteht. alt: bisheriger Inhalt oder None (gibt es nicht)."""
    if alt is None:
        return b"#!/bin/bash\n" + STARTZEILE
    if b"frontend_boot.sh" in alt:
        return None
    # ohne Zeilenende davor hinge unsere Zeile an der letzten fremden
    return alt + (b"" if not alt or alt.endswith(b"\n") else b"\n") \
        + STARTZEILE


# ------------------------------------------------------------------ Lauf
def _schreiben(pfad, roh, sofort=False):
    tmp = pfad + ".tmp"
    with open(tmp, "wb") as f:
        f.write(roh)
        if sofort:
            f.flush()
            os.fsync(f.fileno())
    os.replace(tmp, pfad)


def paket_laden(lauf, url):
    """Das Paket von GitHub holen und den Pfad der ZIP zurueckgeben. Sie
    bleibt liegen, bis das Programm endet: Nach dem Einrichten einer Karte
    kommen oft gleich die Miniaturen, die brauchen dasselbe Paket."""
    alt = _PAKETE.get(url)
    if alt and time.time() - alt[1] < PAKET_GILT and os.path.exists(alt[0]):
        return alt[0]
    if not _PAKETE:
        import atexit
        o = _PAKETE["ordner"] = tempfile.mkdtemp(prefix="dragend_pc_karte_")
        atexit.register(shutil.rmtree, o, ignore_errors=True)
    pfad = os.path.join(_PAKETE["ordner"], "paket%d.zip" % time.time_ns())
    lauf._setzen(abschnitt="laden", bytes_gesamt=PAKET_GESCHAETZT)
    fertig = False
    try:
        with urllib.request.urlopen(urllib.request.Request(
                url, headers=UA), timeout=30) as r, open(pfad, "wb") as f:
            soll = int(r.headers.get("Content-Length") or 0)
            n = 0
            while not lauf._stopp.is_set():
                b = r.read(256 * 1024)
                if not b:
                    fertig = not soll or n == soll
                    break
                f.write(b)
                n += len(b)
                lauf._setzen(bytes_fertig=n, bytes_gesamt=max(
                    soll or PAKET_GESCHAETZT, n))
        if not fertig and not lauf._stopp.is_set():
            raise KartenFehler("laden", "%d/%d" % (n, soll))
    # OSError: auch URLError und Zeitablauf
    except (OSError, http.client.HTTPException) as e:
        raise KartenFehler("laden", str(e))
    finally:
        if not fertig and os.path.exists(pfad):
            os.remove(pfad)
    if fertig:
        _PAKETE[url] = (pfad, time.time())
    return pfad


class KartenLauf(_Lauf):
    """Paket holen (oder von der Platte nehmen) und auf die Karte legen.

    einst: Ergebnis von einstellungen(); paket: Pfad einer ZIP oder None
    (von GitHub laden)."""

    def __init__(self, wurzel, einst, autostart=True, paket=None,
                 url=PAKET_URL):
        _Lauf.__init__(self)
        self.wurzel, self.einst = wurzel, einst
        self.autostart, self.paket, self.url = autostart, paket, url
        self._s.update(abschnitt="laden", bytes_fertig=0, bytes_gesamt=0,
                       fertig=0, gesamt=0, build=0, grund="", zusatz="")

    def _ziel(self, rel):
        return os.path.join(self.wurzel, *rel.split("/"))

    def _lauf(self):
        try:
            self._karte_pruefen()
            pfad = self.paket or paket_laden(self, self.url)
            if not self._stopp.is_set():
                self._kopieren(pfad)
        except KartenFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise
        except zipfile.BadZipFile:
            self._setzen(grund="kaputt")
            raise

    def _karte_pruefen(self):
        if not ist_mister(self.wurzel):
            raise KartenFehler("keine_karte")
        if stand(self.wurzel)[0] == "da":
            raise KartenFehler("schon_da")

    def _kopieren(self, pfad):
        with zipfile.ZipFile(pfad) as z:
            infos = {i.filename: i for i in z.infolist()}
            plan = paket_plan(infos)
            gesamt = sum(infos[q].file_size for q, _z, _b in plan)
            if shutil.disk_usage(self.wurzel).free < gesamt + RESERVE:
                raise KartenFehler("platz", "%d MB" % (
                    (gesamt + RESERVE) // 1048576))
            w = paket_wurzel(infos)
            self._setzen(abschnitt="kopieren", bytes_fertig=0,
                         bytes_gesamt=gesamt, gesamt=len(plan),
                         build=build_lesen(z.read(
                             w + "frontend/LATEST_BUILD.json")))
            os.makedirs(self._ziel("frontend"), exist_ok=True)
            _schreiben(self._ziel("frontend/" + MARKE), b"", True)
            for quelle, rel, behalten in plan:
                if self._stopp.is_set():
                    return
                ziel = self._ziel(rel)
                if not (behalten and os.path.exists(ziel)):
                    # z.read() prueft die Pruefsumme
                    roh = z.read(quelle)
                    if rel.endswith(".sh"):
                        roh = roh.replace(b"\r", b"")
                    os.makedirs(os.path.dirname(ziel), exist_ok=True)
                    _schreiben(ziel, roh)
                    if os.path.getsize(ziel) != len(roh):
                        raise KartenFehler("schreiben", rel)
                self._plus("fertig")
                self._plus("bytes_fertig", infos[quelle].file_size)
        self._abschluss()

    def _abschluss(self):
        """Ordner, Einstellungen und ganz zuletzt die Startzeile."""
        self._setzen(abschnitt="einrichten")
        for o in ORDNER:
            os.makedirs(self._ziel("frontend/" + o), exist_ok=True)
        _schreiben(self._ziel("frontend/sysart/.abzeichen_v1"), b"")
        for name, inhalt in self.einst.items():
            ziel = self._ziel("frontend/" + name)
            if inhalt is not None:
                _schreiben(ziel, inhalt)
            elif os.path.exists(ziel):
                os.remove(ziel)
        if self.autostart:
            aus = self._ziel("frontend/disable")
            if os.path.exists(aus):
                os.remove(aus)
            self._startzeile()
        os.remove(self._ziel("frontend/" + MARKE))

    def _startzeile(self):
        ziel = self._ziel("linux/user-startup.sh")
        alt = None
        if os.path.exists(ziel):
            with open(ziel, "rb") as f:
                alt = f.read()
        neu = startdatei(alt)
        if neu is None:
            return
        if alt is not None and not os.path.exists(ziel + ".dragend_backup"):
            _schreiben(ziel + ".dragend_backup", alt, True)
        _schreiben(ziel, neu, True)
