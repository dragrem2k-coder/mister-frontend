#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.9: "Karte pruefen" - ist Dragend vollstaendig und aktuell,
ist Platz da, fehlen Cover? Gelesen wird nur, geschrieben nichts.

Ergebnis (befund): [(Stufe, Schluessel, Angaben)] - Stufe "gut", "achtung"
oder "schlecht", der Schluessel fuehrt zum Text "pr_<Schluessel>".
"""
import os
import shutil
import tempfile
import zipfile
import zlib

import dragend_pc_karte as KARTE
import dragend_pc_kartenmini as KMINI
from dragend_pc_arbeit import _Lauf
from dragend_pc_karte import KartenFehler

FREI_SCHLECHT = 300 * 1024 * 1024
FREI_KNAPP = 0.05
NAMEN_MAX = 4


def groesse(n):
    n = float(n)
    for e in ("B", "KB", "MB", "GB"):
        if n < 1024 or e == "GB":
            return "%.*f %s" % (0 if n >= 100 or e == "B" else 1, n, e)
        n /= 1024


def platz(frei, gesamt):
    s = "schlecht" if frei < FREI_SCHLECHT else \
        "achtung" if gesamt and frei < gesamt * FREI_KNAPP else "gut"
    return s, "platz" if s == "gut" else "platz_knapp", (
        groesse(frei), groesse(gesamt))


def build_befund(build, neuester):
    if neuester and build and neuester > build:
        return "achtung", "alt", (build, neuester)
    return "gut", "aktuell" if neuester else "build", (build or "?",)


def cover_befund(spiele, fehlend):
    if not spiele:
        return "achtung", "keine_spiele", ()
    if fehlend:
        return "achtung", "cover_fehlen", (fehlend, spiele)
    return "gut", "cover_da", (spiele,)


def _crc(pfad):
    c = 0
    with open(pfad, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            c = zlib.crc32(b, c)
    return c


# Nur fuer sehr alte Installer im Paket, Frontend_Update.sh loescht es selbst
VERALTET = "Scripts/update_frontend.sh"


def dateien_vergleichen(wurzel, z, stopp=lambda: False):
    """Jede Datei des Pakets gegen die Karte: -> (fehlen, anders).
    "vorhandene behalten" heisst: Der Nutzer darf sie getauscht haben."""
    fehlen, anders = [], []
    infos = {i.filename: i for i in z.infolist()}
    for quelle, rel, behalten in KARTE.paket_plan(infos):
        if stopp():
            break
        p = os.path.join(wurzel, *rel.split("/"))
        if rel.startswith("Scripts/") and not os.path.isfile(p):
            # Seit Build 493 raeumt Dragend selten gebrauchte Skripte nach
            # frontend/skripte (fe/skripte.py)
            if rel == VERALTET:
                continue
            p = os.path.join(wurzel, "frontend", "skripte",
                             rel.split("/")[1])
        if not os.path.isfile(p):
            fehlen.append(rel)
        elif not behalten and not (
                os.path.getsize(p) == infos[quelle].file_size
                and _crc(p) == infos[quelle].CRC):
            if rel.endswith((".sh", ".py", ".html", ".json")):
                # Zeilenenden zaehlen nicht
                with open(p, "rb") as f:
                    if f.read().replace(b"\r", b"") == z.read(
                            quelle).replace(b"\r", b""):
                        continue
            anders.append(rel)
    return fehlen, anders


class KartenPruefung(_Lauf):
    def __init__(self, wurzel, usb=None, neuester=0, paket=None,
                 url=KARTE.PAKET_URL, python=None):
        _Lauf.__init__(self)
        self.wurzel, self.usb, self.neuester = wurzel, usb, neuester
        self.paket, self.url, self.python = paket, url, python
        self.befund, self.systeme = [], {}
        self.klient = None
        self._setzen(abschnitt="pruefen", grund="", zusatz="", build=0,
                     bytes_fertig=0, bytes_gesamt=0)

    def anhalten(self):
        _Lauf.anhalten(self)
        if self.klient is not None:
            self.klient.stopp.set()

    def _dazu(self, stufe, schluessel, angaben=()):
        self.befund.append((stufe, schluessel, tuple(angaben)))

    def _lauf(self):
        try:
            if not KARTE.ist_mister(self.wurzel):
                raise KartenFehler("keine_karte")
            self._pruefen()
        except KartenFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise

    def _da(self, rel):
        return os.path.exists(os.path.join(self.wurzel, *rel.split("/")))

    def _pruefen(self):
        p = shutil.disk_usage(self.wurzel)
        self._dazu(*platz(p.free, p.total))
        stand, build = KARTE.stand(self.wurzel)
        self._setzen(build=build)
        if stand != "da":
            self._dazu("schlecht", "halb" if stand == "halb"
                       else "kein_dragend")
            return
        try:
            with open(os.path.join(self.wurzel, "linux", "user-startup.sh"),
                      "rb") as f:
                start = f.read()
        except OSError:
            start = b""
        an = any(m in zeile and not zeile.lstrip().startswith(b"#")
                 for zeile in start.splitlines()
                 for m in (b"frontend_boot.sh", b"dragend_osd"))
        if not an or self._da("frontend/disable"):
            self._dazu("achtung", "kein_start")
        if not self._da("frontend/verwaltung_an"):
            self._dazu("achtung", "verwaltung_aus")
        tmp = tempfile.mkdtemp(prefix="dragend_pc_pruefen_")
        try:
            self._mit_paket(build, tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def _mit_paket(self, build, tmp):
        try:
            pfad = self.paket or KARTE.paket_laden(self, self.url)
        except KartenFehler as e:
            if e.grund != "laden":
                raise
            self._dazu(*build_befund(build, self.neuester))
            self._dazu("achtung", "kein_netz")
            return
        if self._stopp.is_set():
            return
        self._setzen(abschnitt="vergleichen")
        try:
            with zipfile.ZipFile(pfad) as z:
                neu = KARTE.build_lesen(z.read(KARTE.paket_wurzel(
                    z.namelist()) + "frontend/LATEST_BUILD.json"))
                self._dazu(*build_befund(build, max(neu, self.neuester)))
                if neu != build:
                    fehlt = [q for q in KARTE.PFLICHT if not self._da(q)]
                    if fehlt:
                        self._dateien(fehlt, [])
                    else:
                        self._dazu("achtung", "grob")
                    return
                fehlen, anders = dateien_vergleichen(
                    self.wurzel, z, self._stopp.is_set)
        except zipfile.BadZipFile:
            raise KartenFehler("kaputt")
        if self._stopp.is_set():
            return
        self._dateien(fehlen, anders)
        self._cover(pfad, tmp)

    def _dateien(self, fehlen, anders):
        for art, liste in (("dateien_fehlen", fehlen),
                           ("dateien_anders", anders)):
            if liste:
                self._dazu("schlecht", art, (len(liste), ", ".join(
                    liste[:NAMEN_MAX]) + (" …" if len(liste) > NAMEN_MAX
                                          else "")))
        if not fehlen and not anders:
            self._dazu("gut", "dateien_gut")

    def _cover(self, paket, tmp):
        """Dragend selbst nach fehlenden Covern fragen (wie 1.7)."""
        lauf = KMINI.KartenMini(self.wurzel, True, self.usb, paket,
                                python=self.python)
        code = lauf._code(tmp)
        self.klient = KMINI.KartenKlient(
            self.wurzel, code, tmp, self.usb, True, self.python,
            lambda was: self._setzen(abschnitt="dragend_" + was))
        if self._stopp.is_set():
            return
        self.klient.vorbereiten()
        if self._stopp.is_set():
            return
        self.systeme = {k: (v["spiele"], len(v["fehlend"]))
                        for k, v in self.klient.fehlend.items()}
        self._dazu(*cover_befund(
            sum(a for a, _b in self.systeme.values()),
            sum(b for _a, b in self.systeme.values())))
