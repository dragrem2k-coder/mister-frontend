# -*- coding: utf-8 -*-
"""Cover im Hintergrund laden (Build 435).

NUTZER, zur Frage, was neue Leute an der Einrichtung abschreckt: "das
lange miniaturen vorbereiten bzw boxarts herunterladen". Der Download
(mister_boxart.py, sechs Verbindungen, ueberspringt Vorhandenes) lief
bisher nur im Vordergrund: Dragend gab den Bildschirm an die Konsole ab,
und man sah zu, bis tausende Cover da waren.

JETZT laeuft dasselbe Programm als eigener Prozess im Hintergrund, mit
niedrigster Prioritaet (nice 19, wo vorhanden ionice -c3). Das Frontend
bleibt bedienbar; was fertig ist, erscheint beim Blaettern.

  - Ausgabe in eine Datei im RAM (/tmp), das Frontend liest sie im
    Leerlauf stueckweise und kennt so System und Fortschritt
    ("== SNES: ...", "[ 12/345] ...", "Fertig: ...").
  - Waehrend ein Spiel laeuft, steht der Prozess (SIGSTOP) - CD-Cores
    und MSU-1 lesen dann fortlaufend von der Karte, und genau dabei hat
    Dragend nichts verloren (siehe Build 103). Danach geht es weiter
    (SIGCONT). Ein Cover, dessen Verbindung in der Pause abriss, holt
    der naechste Lauf (Vorhandenes wird uebersprungen).
  - Abbrechen mit SIGINT: das Programm faengt es ab, laufende Downloads
    schreiben ueber .tmp zu Ende (mister_boxart.py, Build 423) - es
    bleibt keine halbe Datei liegen.

Nur der Prozess wird hier verwaltet. Was das Frontend nach einem
fertigen System tut (Cover-Index vergessen), steht in frontend.py.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import time

LOG_DATEI = "/tmp/dragend_cover_laden.log"
# Die Nummer des laufenden Prozesses - damit ein neu gestartetes Dragend
# (Update, Absturz) keinen zweiten Download neben den alten stellt.
PID_DATEI = "/tmp/dragend_cover_laden.pid"
PROGRAMM = "/media/fat/frontend/mister_boxart.py"
# So lange darf das Programm nach SIGINT zu Ende schreiben, dann SIGTERM
ABBRUCH_FRIST = 8.0

_SYSTEM = re.compile(r"^== (\S+?):")
_SCHRITT = re.compile(r"^\s+\[\s*(\d+)/\s*(\d+)\]")
_FERTIG = re.compile(r"^Fertig: (\d+) ROMs, (\d+) neu, (\d+) vorhanden"
                     r".*?(\d+) ohne Cover")


class CoverLaden(object):
    """Ein Download-Prozess, sein Stand und seine Pausen."""

    def __init__(self, programm=PROGRAMM, log_datei=LOG_DATEI,
                 popen=subprocess.Popen, kill=os.kill, uhr=time.monotonic,
                 python=None, pid_datei=None, proc_wurzel="/proc"):
        self.programm = programm
        self.log_datei = log_datei
        self.pid_datei = pid_datei or (log_datei[:-4] + ".pid"
                                       if log_datei.endswith(".log")
                                       else log_datei + ".pid")
        self.proc_wurzel = proc_wurzel
        self._popen = popen
        self._kill = kill
        self._uhr = uhr
        self.python = python or sys.executable or "/usr/bin/python3"
        self.proc = None
        self.angehalten = False
        self._abbruch_seit = None
        self._gelesen = 0
        self._rest = b""
        self.profil = None
        self.system = None
        self.systeme_fertig = []        # in der Reihenfolge des Programms
        self.schritt = (0, 0)
        self.ergebnis = None            # (roms, neu, vorhanden, fehlend)
        self.rc = None
        self.abgebrochen = False

    # -- Steuerung -----------------------------------------------------

    def befehl(self, profil):
        """Die Kommandozeile - mit nice/ionice, wenn es sie gibt."""
        teile = []
        if shutil.which("ionice"):
            teile += ["ionice", "-c3"]
        if shutil.which("nice"):
            teile += ["nice", "-n", "19"]
        return teile + [self.python, "-u", self.programm, profil]

    def fremd_laeuft(self):
        """Laeuft noch ein Download aus einer frueheren Sitzung? (Seine
        Nummer steht in der PID-Datei, und /proc/<pid>/cmdline nennt
        das Programm.)"""
        try:
            with open(self.pid_datei) as f:
                pid = int(f.read().strip())
            with open(os.path.join(self.proc_wurzel, str(pid), "cmdline"),
                      "rb") as f:
                zeile = f.read()
        except (OSError, ValueError):
            return False
        if self.proc is not None and pid == self.proc.pid:
            return False
        return os.path.basename(self.programm).encode() in zeile

    def starten(self, profil):
        """Starten (profil "sd" oder "hd"). False, wenn schon einer
        laeuft (auch aus einer frueheren Sitzung) oder der Start
        scheitert."""
        if self.laeuft():
            return False
        if profil not in ("sd", "hd"):
            raise ValueError("Profil %r" % (profil,))
        if self.fremd_laeuft():
            return False
        try:
            ausgabe = open(self.log_datei, "wb")
        except OSError:
            return False
        umgebung = dict(os.environ)
        umgebung["PYTHONUNBUFFERED"] = "1"
        try:
            self.proc = self._popen(
                self.befehl(profil), stdin=subprocess.DEVNULL,
                stdout=ausgabe, stderr=subprocess.STDOUT,
                cwd=os.path.dirname(self.programm) or None,
                env=umgebung, start_new_session=True)
        except OSError:
            self.proc = None
            return False
        finally:
            ausgabe.close()
        try:
            with open(self.pid_datei, "w") as f:
                f.write(str(self.proc.pid))
        except OSError:
            pass
        self.profil = profil
        self.angehalten = False
        self._abbruch_seit = None
        self._gelesen = 0
        self._rest = b""
        self.system = None
        self.systeme_fertig = []
        self.schritt = (0, 0)
        self.ergebnis = None
        self.rc = None
        self.abgebrochen = False
        return True

    def laeuft(self):
        return self.proc is not None and self.proc.poll() is None

    def _signal(self, sig):
        if self.proc is None:
            return False
        try:
            self._kill(self.proc.pid, sig)
            return True
        except (OSError, ProcessLookupError):
            return False

    def anhalten(self):
        """Fuer ein Spiel: stehenbleiben. True, wenn angehalten wurde."""
        if self.laeuft() and not self.angehalten:
            if self._signal(signal.SIGSTOP):
                self.angehalten = True
                return True
        return False

    def weiter(self):
        """Nach dem Spiel (oder vor dem Abbrechen): weiterlaufen."""
        if self.angehalten:
            self._signal(signal.SIGCONT)
            self.angehalten = False
            return True
        return False

    def abbrechen(self):
        """Sauber beenden lassen (SIGINT, siehe Modulkommentar)."""
        if not self.laeuft():
            return False
        self.weiter()
        self.abgebrochen = True
        self._abbruch_seit = self._uhr()
        return self._signal(signal.SIGINT)

    # -- Stand ---------------------------------------------------------

    def pruefen(self):
        """Im Leerlauf zu rufen: neue Ausgabe lesen, Abbruchfrist
        ueberwachen. Liefert die Liste der Systeme, die SEIT DEM LETZTEN
        AUFRUF fertig wurden, und True am Ende, wenn der Prozess dabei
        geendet hat: (fertige_systeme, gerade_beendet)."""
        vorher = len(self.systeme_fertig)
        war_aktiv = self.proc is not None and self.rc is None
        self._lesen()
        beendet = False
        if war_aktiv and self.proc.poll() is not None:
            self.rc = self.proc.returncode
            self._lesen()
            if self.system and self.system not in self.systeme_fertig:
                self.systeme_fertig.append(self.system)
            self.system = None
            beendet = True
        elif (self._abbruch_seit is not None and self.laeuft()
              and self._uhr() - self._abbruch_seit > ABBRUCH_FRIST):
            self._signal(signal.SIGTERM)
            self._abbruch_seit = None
        return self.systeme_fertig[vorher:], beendet

    def _lesen(self):
        try:
            with open(self.log_datei, "rb") as f:
                f.seek(self._gelesen)
                neu = f.read(256 * 1024)
        except OSError:
            return
        if not neu:
            return
        self._gelesen += len(neu)
        daten = self._rest + neu
        zeilen = daten.split(b"\n")
        self._rest = zeilen.pop()
        for roh in zeilen:
            self._zeile(roh.decode("utf-8", "replace").rstrip("\r"))

    def _zeile(self, zeile):
        m = _SYSTEM.match(zeile)
        if m:
            if self.system and self.system not in self.systeme_fertig:
                self.systeme_fertig.append(self.system)
            self.system = m.group(1)
            self.schritt = (0, 0)
            return
        m = _SCHRITT.match(zeile)
        if m:
            self.schritt = (int(m.group(1)), int(m.group(2)))
            return
        m = _FERTIG.match(zeile)
        if m:
            self.ergebnis = tuple(int(g) for g in m.groups())

    def text(self):
        """Kurz fuer die Menuezeile: "SNES 12/345" / "SNES" / ""."""
        if not self.laeuft():
            return ""
        if not self.system:
            return "..."
        teil = self.system
        if self.schritt[1]:
            teil += " %d/%d" % self.schritt
        return teil
