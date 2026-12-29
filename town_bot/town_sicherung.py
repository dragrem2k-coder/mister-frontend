#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town Bot - taegliche Sicherung der Town (Bot 2.4). Nur
Standardbibliothek.

Einmal am Tag eine saubere Kopie von town.db (Spieler, Chat, Bestenlisten,
Wertungen):

  <Bot-Ordner>/sicherung/town_JJJJ-MM-TT.db     die letzten 7 Tage
  <USB-Ordner>/town_JJJJ-MM-TT.db               die letzten 30 Tage

Der USB-Ordner steht als "sicherung_usb" in town_bot.json; eintragen tut ihn
server/usb_platte.sh. Er wird hier NIE angelegt: Ist die Platte nicht
eingehaengt, gibt es den Ordner nicht - sonst liefe die Sicherung unbemerkt
auf die kleine eingebaute SSD.

Der Bot-Token und der Netplay-Schluessel sind nicht dabei (dafuer gibt es
sicherung.sh). Von den Schluesseln der Spieler enthaelt town.db nur Hashes.

ZURUECKSPIELEN: Bot anhalten, die Datei als town.db in den Bot-Ordner
kopieren, Bot starten.
"""
import os
import re
import shutil
import sqlite3
import threading
import time

LOKAL_BEHALTEN = 7
USB_BEHALTEN = 30
START_PAUSE = 60.0              # nach dem Start erst einmal Ruhe
TAKT = 1800.0                   # so oft nachsehen, ob heute schon gesichert
_NAME = re.compile(r"^town_\d{4}-\d{2}-\d{2}\.db$")


def heute(jetzt=None):
    return "town_%s.db" % time.strftime("%Y-%m-%d", time.localtime(jetzt))


def vorhandene(ordner):
    """Die Sicherungen in einem Ordner, aelteste zuerst."""
    try:
        return sorted(n for n in os.listdir(ordner) if _NAME.match(n))
    except OSError:
        return []


def _aufraeumen(ordner, behalten):
    """Nur eigene Dateien (_NAME), nie etwas anderes auf der Platte."""
    for n in vorhandene(ordner)[:-behalten]:
        try:
            os.remove(os.path.join(ordner, n))
        except OSError:
            pass


def ganz(pfad):
    """Laesst sich die Kopie lesen?"""
    try:
        db = sqlite3.connect(pfad)
        try:
            return db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        finally:
            db.close()
    except sqlite3.Error:
        return False


class Sicherung(object):
    def __init__(self, daten, ordner, config, protokoll=None, uhr=time.time):
        """config: () -> dict, jedes Mal frisch (town_bot.json)."""
        self.daten = daten
        self.lokal = os.path.join(ordner, "sicherung")
        self.config = config
        self.protokoll = protokoll or (lambda text: None)
        self.uhr = uhr
        self._usb_gemeldet = None
        self._usb_fertig = None      # nicht alle 30 min die Platte wecken
        self._ende = threading.Event()

    def usb_ordner(self):
        o = self.config().get("sicherung_usb")
        return o if isinstance(o, str) and o.strip() else ""

    def lauf(self):
        """Sichern, was heute noch fehlt. -> (lokal, usb): True geschrieben,
        None nichts zu tun, False fehlgeschlagen."""
        name = heute(self.uhr())
        lokal = usb = None
        ziel = os.path.join(self.lokal, name)
        if not os.path.isfile(ziel):
            lokal = self._lokal(ziel)
        ordner = self.usb_ordner()
        if ordner and self._usb_fertig != (ordner, name):
            if not os.path.isfile(os.path.join(ordner, name)):
                usb = os.path.isfile(ziel) and self._usb(ziel, ordner, name)
            if usb is not False:
                self._usb_fertig = (ordner, name)
        return lokal, usb

    def _lokal(self, ziel):
        tmp = ziel + ".tmp"
        try:
            os.makedirs(self.lokal, mode=0o700, exist_ok=True)
            if os.path.exists(tmp):
                os.remove(tmp)
            self.daten.sichern(tmp)
            if not ganz(tmp):
                raise OSError("Kopie nicht lesbar")
            os.replace(tmp, ziel)
        except (OSError, sqlite3.Error) as e:
            self.protokoll("Sicherung fehlgeschlagen: %s" % e)
            return False
        _aufraeumen(self.lokal, LOKAL_BEHALTEN)
        self.protokoll("Gesichert: %s" % os.path.basename(ziel))
        return True

    def _usb(self, quelle, ordner, name):
        tmp = os.path.join(ordner, name + ".tmp")
        try:
            if not os.path.isdir(ordner):
                raise OSError("USB-Platte nicht da")
            shutil.copyfile(quelle, tmp)
            if not ganz(tmp):
                raise OSError("Kopie auf der USB-Platte nicht lesbar")
            os.replace(tmp, os.path.join(ordner, name))
        except OSError as e:
            if self._usb_gemeldet != name:       # einmal am Tag reicht
                self._usb_gemeldet = name
                self.protokoll("Sicherung auf USB fehlgeschlagen: %s" % e)
            return False
        _aufraeumen(ordner, USB_BEHALTEN)
        self.protokoll("Gesichert auf USB: %s" % name)
        return True

    def starten(self):
        def lauf():
            warten = START_PAUSE
            while not self._ende.wait(warten):
                warten = TAKT
                try:
                    self.lauf()
                except Exception as e:                   # noqa: BLE001
                    self.protokoll("Sicherung: %s" % type(e).__name__)
        threading.Thread(target=lauf, daemon=True).start()

    def stoppen(self):
        self._ende.set()
