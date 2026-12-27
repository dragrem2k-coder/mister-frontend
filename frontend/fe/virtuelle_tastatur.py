#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eine eigene virtuelle Tastatur fuer das F9 - Build 395.

WOFUER: das Frontend schaltet das Bild mit einem eingespeisten F9 von
MiSTers Menue auf seine eigene Anzeige. Eingespeist wird in ein
vorhandenes Geraet (fe/input.py, ziel_waehlen()). Kann KEINES F9
senden - keine Tastatur angeschlossen, nur ein Pad, dessen
Nebenschnittstelle ein paar Medientasten hat -, verwirft der Kernel
die Taste still, und man bleibt im OSD haengen, waehrend dahinter
schon die Musik des Frontends laeuft (Nutzer, MiSTer Pi ohne
Tastatur).

MiSTers eigenes virtuelles Geraet ("MiSTer virtual input") hilft
nicht: MiSTer liest es selbst nie (input.cpp: "skip our virtual
device"). Deshalb hier ein eigenes ueber /dev/uinput - derselbe
Linux-Weg wie fe/reset_trigger.py. MiSTer sieht es wie eine
gewoehnliche Tastatur, sobald es angelegt ist.

Angelegt wird es nur, wenn es gebraucht wird, und dann einmal: es
bleibt bestehen, bis das Frontend endet. fe/input.py oeffnet es nie
als Eingabe (scan_devices() ueberspringt den NAMEN).
"""
import fcntl
import os
import struct
import time

from fe.log import LOG

NAME = "Dragend virtuelle Tastatur"

UI_SET_EVBIT = 0x40045564
UI_SET_KEYBIT = 0x40045565
UI_DEV_CREATE = 0x5501
UI_DEV_DESTROY = 0x5502
EV_SYN, EV_KEY = 0, 1
EVENT_FMT = "llHHi"
UINPUT = "/dev/uinput"

# Wie lange nach dem Anlegen gewartet wird, bis MiSTer das neue Geraet
# geoeffnet haben kann (fe/reset_trigger.py: 0,2 s).
ANLEGEN_PAUSE = 0.2

_fd = None
_fehler_gemeldet = False


def vorhanden():
    return _fd is not None


def holen(pfad=None, schlaf=time.sleep):
    """Das Geraet - beim ersten Aufruf anlegen. Rueckgabe: fd oder None
    (kein /dev/uinput, keine Rechte - dann bleibt alles wie bisher)."""
    global _fd, _fehler_gemeldet
    if _fd is not None:
        return _fd
    try:
        fd = os.open(pfad or UINPUT, os.O_WRONLY | os.O_NONBLOCK)
    except OSError as e:
        if not _fehler_gemeldet:
            _fehler_gemeldet = True
            LOG("Virtuelle Tastatur: %s nicht nutzbar: %s"
                % (pfad or UINPUT, e))
        return None
    try:
        fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
        # Alle gewoehnlichen Tasten (1-255), wie MiSTers eigenes Geraet
        for k in range(1, 256):
            fcntl.ioctl(fd, UI_SET_KEYBIT, k)
        name = NAME.encode("ascii")
        uidev = (name + b"\x00" * (80 - len(name))
                 + struct.pack("HHHH", 0x06, 0x1d6b, 0x0395, 1)
                 + struct.pack("i", 0)
                 + b"\x00" * (4 * 64 * 4))
        os.write(fd, uidev)
        fcntl.ioctl(fd, UI_DEV_CREATE)
    except Exception as e:                               # noqa: BLE001
        LOG("Virtuelle Tastatur: anlegen fehlgeschlagen (%s): %s"
            % (type(e).__name__, e))
        try:
            os.close(fd)
        except OSError:
            pass
        return None
    _fd = fd
    LOG("Virtuelle Tastatur: angelegt ('%s')" % NAME)
    if ANLEGEN_PAUSE > 0:
        schlaf(ANLEGEN_PAUSE)
    return fd


def senden(code, halt=0.05, schlaf=time.sleep):
    """Eine Taste druecken und loslassen. True, wenn geschrieben."""
    fd = holen(schlaf=schlaf)
    if fd is None:
        return False
    try:
        for wert in (1, 0):
            os.write(fd, struct.pack(EVENT_FMT, 0, 0, EV_KEY, code, wert)
                     + struct.pack(EVENT_FMT, 0, 0, EV_SYN, 0, 0))
            if halt > 0:
                schlaf(halt)
        return True
    except OSError as e:
        LOG("Virtuelle Tastatur: senden fehlgeschlagen: %s" % e)
        schliessen()
        return False


def akkord(codes, abstand=0.05, halt=0.08, schlaf=time.sleep):
    """Mehrere Tasten zusammen (Build 470: Alt+F4 im laufenden Spiel) -
    nacheinander gedrueckt, in umgekehrter Folge losgelassen."""
    fd = holen(schlaf=schlaf)
    if fd is None:
        return False
    folge = [(c, 1) for c in codes] + [(c, 0) for c in reversed(codes)]
    try:
        for i, (code, wert) in enumerate(folge):
            os.write(fd, struct.pack(EVENT_FMT, 0, 0, EV_KEY, code, wert)
                     + struct.pack(EVENT_FMT, 0, 0, EV_SYN, 0, 0))
            schlaf(halt if i == len(codes) - 1 else abstand)
        return True
    except OSError as e:
        LOG("Virtuelle Tastatur: senden fehlgeschlagen: %s" % e)
        schliessen()
        return False


def schliessen():
    global _fd
    if _fd is None:
        return
    try:
        fcntl.ioctl(_fd, UI_DEV_DESTROY)
    except OSError:
        pass
    try:
        os.close(_fd)
    except OSError:
        pass
    _fd = None
