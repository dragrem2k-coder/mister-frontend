#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""update_all vom PC aus starten und dabei zusehen (Build 478).

NUTZER: "auch update all mit einbinden".

Es laeuft genau wie aus dem Menue: auf der Konsole am Fernseher, gestartet
von der Hauptschleife. Der PC bekommt denselben Text zu sehen, gelesen aus
dem Bildschirmspeicher der Konsole (/dev/vcsu<n>), und kann die wenigen
Tasten schicken, die update_all kennt. Etwas anderes als update_all laesst
sich von hier nicht starten.

Dieses Modul merkt sich nur den Stand; gerufen wird es aus dem Faden des
Webservers und aus der Hauptschleife.
"""
import array
import os
import threading
import time

from fe import virtuelle_tastatur as VTAST

VCS = "/dev/vcs"
AKTIV = "/sys/class/tty/tty0/active"
VERFAELLT = 30                       # so lange darf der Auftrag liegen
WARTEN_AM_ENDE = 120                 # dann geht es auch ohne Taste zurueck
# Name -> (Code der Tastatur, Zeichen fuer den Notweg)
CODES = {"hoch": 103, "runter": 108, "links": 105, "rechts": 106,
         "enter": 28, "esc": 1}
TASTEN = {"hoch": b"\x1b[A", "runter": b"\x1b[B", "links": b"\x1b[D",
          "rechts": b"\x1b[C", "enter": b"\n", "esc": b"\x1b"}


def konsole():
    """Die Nummer der sichtbaren Konsole - 0, wenn unbekannt."""
    try:
        with open(AKTIV) as f:
            n = f.read().strip()
        return int(n[3:]) if n.startswith("tty") else 0
    except (OSError, ValueError):
        return 0


def schirm(nr):
    """Der Text der Konsole, Zeile fuer Zeile."""
    try:
        with open("%sa%d" % (VCS, nr), "rb") as f:
            hoch, breit = f.read(2)
        with open("%su%d" % (VCS, nr), "rb") as f:
            roh = f.read(hoch * breit * 4)
        z = array.array("I")
        z.frombytes(roh[:len(roh) // 4 * 4])
        text = "".join(chr(c) if 32 <= c < 0x110000
                       and not 0xD800 <= c < 0xE000 else " " for c in z)
    except (OSError, ValueError):
        return []
    zeilen = [text[i:i + breit].rstrip()
              for i in range(0, len(text), breit)] if breit else []
    while zeilen and not zeilen[-1]:
        zeilen.pop()
    return zeilen


class FernUpdate(object):
    def __init__(self, fertig_datei, uhr=time.monotonic):
        self.fertig_datei, self.uhr = fertig_datei, uhr
        self._sperre = threading.Lock()
        self._tippen = threading.Lock()      # eine Taste nach der anderen
        self.zustand, self.t, self.code = "aus", 0.0, ""
        self.fern = False

    # ------------------------------------------- Faden des Webservers
    def anfordern(self):
        with self._sperre:
            if self.zustand == "laeuft" or self._offen():
                raise ValueError("laeuft schon")
            self.zustand, self.t, self.code = "wartet", self.uhr(), ""

    def _offen(self):
        return self.zustand == "wartet" \
            and self.uhr() - self.t <= VERFAELLT

    def stand(self):
        with self._sperre:
            z, code = self.zustand, self.code
            if z == "wartet" and not self._offen():
                z = "verfallen"
        raus = {"zustand": z, "code": code, "zeilen": []}
        if z == "laeuft":
            raus["zeilen"] = schirm(konsole())
            try:
                with open(self.fertig_datei) as f:
                    raus["code"] = f.read().strip()[:8]
            except OSError:
                pass
        return raus

    def taste(self, name):
        """Nur waehrend update_all laeuft, und nur diese paar.

        Build 479: ueber die virtuelle Tastatur. Eine Pfeiltaste ist auf
        der Konsole drei Zeichen lang. update_all liest beim Countdown
        eines und verwirft, was danach kommt (tty.setraw). Einzeln
        eingespeist blieb vom Pfeil nur das erste uebrig, von einer
        Tastatur kommen alle drei auf einmal."""
        if name not in TASTEN:
            raise ValueError("nicht erlaubt")
        nr = konsole()
        with self._sperre:
            if self.zustand != "laeuft" or not nr:
                raise ValueError("laeuft nicht")
        with self._tippen:
            if VTAST.senden(CODES[name]):
                return
        # kein /dev/uinput: der alte Weg, fuer Enter und Esc reicht er
        import fcntl
        import termios
        with open("/dev/tty%d" % nr, "r+b", buffering=0) as tty:
            for b in TASTEN[name]:
                fcntl.ioctl(tty.fileno(), termios.TIOCSTI, bytes([b]))

    # --------------------------------------------------- Hauptschleife
    def faellig(self):
        """Liegt ein Auftrag? Ein alter (es lief ein Spiel) verfaellt."""
        with self._sperre:
            return self._offen()

    def beginnt(self):
        with self._sperre:
            self.fern = self._offen()
            self.zustand, self.code = "laeuft", ""

    def endet(self):
        code = ""
        try:
            with open(self.fertig_datei) as f:
                code = f.read().strip()[:8]
        except OSError:
            pass
        with self._sperre:
            self.zustand, self.code, self.fern = "fertig", code, False


def moeglich():
    from fe import mister_system as MSYS
    return MSYS.update_all_pfad() is not None


def letzter():
    from fe import mister_system as MSYS
    return int(MSYS.update_all_letzter_lauf() or 0)
