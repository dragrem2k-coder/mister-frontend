#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.7: Spielstaende und Einstellungen der SD-Karte auf den PC
sichern und Spielstaende auf eine Karte zurueckbringen. Seit 1.9 auch
uebers Netz, ohne die Karte herauszunehmen (NetzSicherung, NetzZurueck).

EINE ZIP je Sicherung, darin:
  saves/ savestates/   die Spielstaende
  config/ MiSTer*.ini  Einstellungen und Tasten des MiSTer
  dragend/Dragend_Sicherung_....zip
                       Dragends eigene Sicherung, mit Dragends eigenem Modul
                       geschrieben (frontend/fe/sicherung.py) - die laesst
                       sich am MiSTer zurueckspielen
  mister_sicherung.json  woran das Programm die Datei erkennt

NIE DABEI sind Zugangsdaten: retroachievements.cfg, WLAN, Netplay-Schluessel
und was Dragends Regel draussen laesst (OBS-Passwort, Discord).

ZURUECK auf die Karte kommen nur Spielstaende, die dort FEHLEN. Was anders
ist, bleibt, wie es auf der Karte ist - es koennte der neuere Stand sein.
Dragends Sicherung landet in frontend/sicherung, zurueckgespielt wird sie am
MiSTer. MiSTer.ini und config/ schreibt dieses Programm nicht zurueck.

Gelesen wird die Karte nur, solange gesichert wird. Nur Standardbibliothek.
"""
import ast
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
import zlib

import dragend_pc_karte as KARTE
from dragend_pc_arbeit import _Lauf
from dragend_pc_karte import KartenFehler



def _dragends_modul():
    """frontend/fe/sicherung.py - in der EXE liegt es daneben."""
    hier = getattr(sys, "_MEIPASS", None)
    p = os.path.join(hier, "sicherung.py") if hier else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "frontend", "fe", "sicherung.py")
    spec = importlib.util.spec_from_file_location("dragend_sicherung", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


DRAGEND = _dragends_modul()

MANIFEST = "mister_sicherung.json"
ART = "dragend-pc-sicherung"
FASSUNG = 1
SPIELSTAENDE = ("saves", "savestates")
RESERVE = 100 * 1024 * 1024
CONFIG_MAX = 8 * 1024 * 1024


def geheim(name):
    """Zugangsdaten - egal, in welchem Ordner sie liegen. Ausgenommen sind
    die Einstellungen und Tasten der Cores (.cfg, .map): Dort steckt der
    Name eines Spiels ("Secret of Mana") oder Cores ("NES_Netplay") im
    Dateinamen, aber nie ein Zugang."""
    n = name.rsplit("/", 1)[-1].lower()
    if "retroachiev" in n:
        return True
    return not n.endswith((".cfg", ".map")) and re.search(
        r"netplay.*\.(ini|json|txt|conf)|wpa_|passw|token|webhook|secret", n
    ) is not None


def standardordner():
    return os.path.join(os.path.expanduser("~"), "Documents",
                        "Dragend-Sicherung")


def _dateien(basis, unter):
    """[(voller Pfad, Name mit /, Groesse, Zeit)]"""
    raus = []
    for o, ds, fs in os.walk(os.path.join(basis, unter)):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(o, f)
            if f.endswith(".tmp"):
                continue
            st = os.stat(p)
            raus.append((p, os.path.relpath(p, basis).replace(os.sep, "/"),
                         st.st_size, st.st_mtime))
    return raus


def geheime_der_karte(wurzel):
    """Was das Dragend AUF DER KARTE draussen laesst. Es kann neuer sein als
    dieses Programm und Dateien kennen, von denen es nichts weiss. Gelesen
    wird nur die Liste, ausgefuehrt wird nichts."""
    raus = set()
    try:
        with open(os.path.join(wurzel, "frontend", "fe", "sicherung.py"),
                  encoding="utf-8") as f:
            baum = ast.parse(f.read())
        for k in baum.body:
            if isinstance(k, ast.Assign) and getattr(
                    k.targets[0], "id", "") == "DRAUSSEN":
                raus = {x.value for x in ast.walk(k.value)
                        if isinstance(x, ast.Constant)
                        and isinstance(x.value, str)}
    except (OSError, SyntaxError, ValueError):
        pass
    return raus


def plan(wurzel):
    """Was gesichert wird: [(Pfad, Name in der ZIP, Groesse, Zeit)]"""
    raus = []
    for o in SPIELSTAENDE:
        raus += _dateien(wurzel, o)
    raus += [d for d in _dateien(wurzel, "config") if d[2] <= CONFIG_MAX]
    for n in sorted(os.listdir(wurzel)):
        p = os.path.join(wurzel, n)
        if re.fullmatch(r"MiSTer(_.*)?\.ini", n, re.I) and os.path.isfile(p):
            st = os.stat(p)
            raus.append((p, n, st.st_size, st.st_mtime))
    return [d for d in raus if d[1].split("/")[0] in SPIELSTAENDE
            or not geheim(d[1])]


def _zeit(t):
    z = time.localtime(max(t, 315619200))        # ZIP beginnt 1980
    return z[:6]


class SicherungLauf(_Lauf):
    def __init__(self, wurzel, ordner, jetzt=None):
        _Lauf.__init__(self)
        self.wurzel, self.ordner = wurzel, ordner
        self.jetzt = time.time() if jetzt is None else jetzt
        self._setzen(abschnitt="sammeln", fertig=0, gesamt=0,
                     bytes_fertig=0, bytes_gesamt=0, grund="", zusatz="",
                     datei="", spielstaende=0)

    def _lauf(self):
        try:
            self._sichern()
        except KartenFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise

    def _dragend(self, tmp):
        """Dragends eigene Sicherung - None, wenn keins auf der Karte ist."""
        da, build = KARTE.stand(self.wurzel)
        if da != "da":
            return None
        alt = DRAGEND.gehoert_hinein, DRAGEND._build
        draussen = geheime_der_karte(self.wurzel)
        DRAGEND.gehoert_hinein = lambda n: (
            alt[0](n) and n not in draussen and not geheim(n))
        DRAGEND._build = lambda: str(build or "?")
        try:
            pfad, _n = DRAGEND.sichern(os.path.join(self.wurzel, "frontend"),
                                       tmp, jetzt=self.jetzt)
        finally:
            DRAGEND.gehoert_hinein, DRAGEND._build = alt
        return pfad

    def _quelle(self):
        """-> [(Pfad, Name in der ZIP, Groesse, Zeit)]"""
        if not KARTE.ist_mister(self.wurzel):
            raise KartenFehler("keine_karte")
        if os.path.splitdrive(os.path.abspath(self.ordner))[0].upper() == \
                os.path.splitdrive(os.path.abspath(self.wurzel))[0].upper() \
                and os.path.commonpath([
                    os.path.abspath(self.ordner),
                    os.path.abspath(self.wurzel)]) == \
                os.path.abspath(self.wurzel):
            raise KartenFehler("ziel_karte")
        return plan(self.wurzel)

    def _stuecke(self, d):
        """Der Inhalt einer Datei in Teilen."""
        with open(d[0], "rb") as q:
            for b in iter(lambda: q.read(1024 * 1024), b""):
                yield b

    def _sichern(self):
        dateien = self._quelle()
        os.makedirs(self.ordner, exist_ok=True)
        gesamt = sum(d[2] for d in dateien)
        if shutil.disk_usage(self.ordner).free < gesamt + RESERVE:
            raise KartenFehler("platz_pc", "%d MB" % (
                (gesamt + RESERVE) // 1048576))
        stempel = time.strftime("%Y-%m-%d_%H%M", time.localtime(self.jetzt))
        ziel, n = None, 1
        while ziel is None or os.path.exists(ziel):
            ziel = os.path.join(self.ordner, "MiSTer_Sicherung_%s%s.zip" % (
                stempel, "" if n == 1 else "_%d" % n))
            n += 1
        self._setzen(abschnitt="sichern", gesamt=len(dateien),
                     bytes_gesamt=gesamt, spielstaende=sum(
                         1 for d in dateien
                         if d[1].split("/")[0] in SPIELSTAENDE))
        tmp = tempfile.mkdtemp(prefix="dragend_pc_sicherung_")
        halb = ziel + ".tmp"
        try:
            eigene = self._dragend(tmp)
            with zipfile.ZipFile(halb, "w", zipfile.ZIP_DEFLATED,
                                 compresslevel=4) as z:
                z.writestr(MANIFEST, json.dumps({
                    "art": ART, "fassung": FASSUNG, "zeit": int(self.jetzt),
                    "dateien": len(dateien)}))
                if eigene:
                    z.write(eigene, "dragend/" + os.path.basename(eigene))
                for p, name, gr, zeit in dateien:
                    i = zipfile.ZipInfo(name, _zeit(zeit))
                    i.compress_type = zipfile.ZIP_DEFLATED
                    i.file_size = gr
                    with z.open(i, "w") as f:
                        for b in self._stuecke((p, name, gr, zeit)):
                            if self._stopp.is_set():
                                return
                            f.write(b)
                            self._plus("bytes_fertig", len(b))
                    self._plus("fertig")
            # noch einmal lesen: Eine Sicherung, die man erst im Ernstfall
            # prueft, ist keine
            self._setzen(abschnitt="pruefen")
            with zipfile.ZipFile(halb) as z:
                if z.testzip() is not None:
                    raise KartenFehler("zip_falsch")
            os.replace(halb, ziel)
            self._setzen(datei=ziel)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            if os.path.exists(halb):
                os.remove(halb)


class NetzSicherung(SicherungLauf):
    """Dieselbe ZIP, geholt vom MiSTer im Netz (ab Build 477)."""

    def __init__(self, klient, ordner, jetzt=None):
        SicherungLauf.__init__(self, "", ordner, jetzt)
        self.klient = klient

    def _quelle(self):
        raus = []
        for name, gr, zeit in self.klient.sicherung_liste():
            # Der MiSTer laesst Zugangsdaten schon weg, hier noch einmal
            if name_gut(name) and (name.split("/")[0] in SPIELSTAENDE
                                   or not geheim(name)):
                raus.append((name, name, int(gr), zeit))
        return raus

    def _stuecke(self, d):
        n = 0
        while True:
            b = self.klient.sicherung_teil(d[1], n)
            if not b:
                return
            n += len(b)
            yield b
            if n >= d[2]:
                return

    def _dragend(self, tmp):
        p = os.path.join(tmp, "Dragend_Sicherung_%s.zip" % time.strftime(
            "%Y-%m-%d_%H%M", time.localtime(self.jetzt)))
        with open(p, "wb") as f:
            f.write(self.klient.sicherung_dragend())
        return p


def name_gut(name):
    """Namen aus einer Datei oder aus dem Netz landen auf einer Platte."""
    t = name.split("/")
    return not (".." in t or "." in t or "" in t or "\\" in name
                or ":" in name)


def staende_zahl(wurzel):
    """Wie viele Spielstaende auf der Karte liegen - die Frage vor dem
    Einrichten."""
    return sum(len(_dateien(wurzel, o)) for o in SPIELSTAENDE)


def oeffnen(pfad):
    """Die Sicherung pruefen: -> (ZipFile, [Eintraege der Spielstaende],
    Dragends Sicherung oder None)"""
    try:
        z = zipfile.ZipFile(pfad)
    except (OSError, zipfile.BadZipFile):
        raise KartenFehler("keine_sicherung")
    try:
        m = json.loads(z.read(MANIFEST).decode("utf-8"))
        if m.get("art") != ART or m.get("fassung") != FASSUNG:
            raise ValueError("fremd")
    except (KeyError, ValueError, AttributeError, zipfile.BadZipFile,
            zlib.error):
        z.close()
        raise KartenFehler("keine_sicherung")
    staende, eigene = [], None
    for i in z.infolist():
        t = i.filename.split("/")
        if i.is_dir() or not name_gut(i.filename):
            continue
        if t[0] in SPIELSTAENDE and len(t) > 1:
            staende.append(i)
        elif t[0] == "dragend" and len(t) == 2 and re.fullmatch(
                r"Dragend_Sicherung_[\w\-]+\.zip", t[1]):
            eigene = i
    return z, staende, eigene


class ZurueckLauf(_Lauf):
    def __init__(self, wurzel, datei):
        _Lauf.__init__(self)
        self.wurzel, self.datei = wurzel, datei
        self._setzen(abschnitt="zurueck", fertig=0, gesamt=0, neu=0,
                     gleich=0, anders=0, dragend=False, bytes_fertig=0,
                     bytes_gesamt=0, grund="", zusatz="")

    def _lauf(self):
        try:
            self._zurueck()
        except KartenFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise

    def _ziel(self, name):
        return os.path.join(self.wurzel, *name.split("/"))

    # ---- was bei der Karte und im Netz verschieden ist
    def _bereit(self):
        if not KARTE.ist_mister(self.wurzel):
            raise KartenFehler("keine_karte")

    def _stand(self, i):
        """None: fehlt dort, True: derselbe, False: ein anderer."""
        ziel = self._ziel(i.filename)
        return self._gleich(ziel, i) if os.path.exists(ziel) else None

    def _frei(self):
        return shutil.disk_usage(self.wurzel).free

    def _ablegen(self, z, i):
        self._schreiben(z, i, self._ziel(i.filename))
        return True

    def _eigene(self, z, eigene):
        if KARTE.stand(self.wurzel)[0] != "da":
            return False
        ziel = self._ziel("frontend/sicherung/"
                          + eigene.filename.split("/")[1])
        if not os.path.exists(ziel):
            self._schreiben(z, eigene, ziel)
        return True

    def _zurueck(self):
        self._bereit()
        z, staende, eigene = oeffnen(self.datei)
        with z:
            # erst alles pruefen, dann schreiben
            if z.testzip() is not None:
                raise KartenFehler("keine_sicherung")
            neu = []
            for i in staende:
                if self._stopp.is_set():
                    return
                da = self._stand(i)
                if da is None:
                    neu.append(i)
                else:
                    self._plus("gleich" if da else "anders")
            gesamt = sum(i.file_size for i in neu)
            if self._frei() < gesamt + RESERVE:
                raise KartenFehler("platz", "%d MB" % (
                    (gesamt + RESERVE) // 1048576))
            self._setzen(gesamt=len(neu), bytes_gesamt=gesamt)
            for i in neu:
                if self._stopp.is_set():
                    return
                self._plus("neu" if self._ablegen(z, i) else "anders")
                self._plus("fertig")
                self._plus("bytes_fertig", i.file_size)
            if eigene is not None and self._eigene(z, eigene):
                self._setzen(dragend=True)

    @staticmethod
    def _gleich(pfad, i):
        if os.path.getsize(pfad) != i.file_size:
            return False
        c = 0
        with open(pfad, "rb") as f:
            for b in iter(lambda: f.read(1024 * 1024), b""):
                c = zlib.crc32(b, c)
        return c == i.CRC

    @staticmethod
    def _schreiben(z, i, ziel):
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        tmp = ziel + ".tmp"
        try:
            with z.open(i) as q, open(tmp, "wb") as f:
                shutil.copyfileobj(q, f, 1024 * 1024)
            t = time.mktime(i.date_time + (0, 0, -1))
            os.utime(tmp, (t, t))
            os.replace(tmp, ziel)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)


class NetzZurueck(ZurueckLauf):
    """Spielstaende uebers Netz zurueck, auch hier nur fehlende."""

    def __init__(self, klient, datei):
        ZurueckLauf.__init__(self, "", datei)
        self.klient = klient

    def _bereit(self):
        self.klient.info()

    def _stand(self, i):
        c = self.klient.sicherung_crc(i.filename)
        return None if c is None else c == i.CRC

    def _frei(self):
        for d in self.klient.laufwerke():
            if d["art"] == "sd":
                return d["frei"]
        return 0

    def _ablegen(self, z, i):
        return self.klient.spielstand(
            i.filename, z.read(i), time.mktime(i.date_time + (0, 0, -1)))

    def _eigene(self, z, eigene):
        self.klient.sicherung_ablegen(eigene.filename.split("/")[1],
                                      z.read(eigene))
        return True
