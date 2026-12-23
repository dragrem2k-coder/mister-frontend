# -*- coding: utf-8 -*-
"""Namensverzeichnisse auf dem zweiten Kern - die Seite des Frontends
(Build 446). Was der Prozess tut, steht in fe/index_worker.py, warum es ihn
gibt, in fe/namensindex.py.

fragen() WARTET auf die Antwort. Gerufen wird es deshalb nur aus den
Faeden der Vorarbeit, nie im Zeichenweg (siehe _ordner_index() in
fe/art.py). Das Warten haelt die GIL nicht."""
import json
import os
import select
import subprocess
import sys
import threading
import time

import fe.namensindex as NIDX
from fe.log import LOG

WORKER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "index_worker.py")


class IndexHelfer(object):
    # Laenger als das groesste Verzeichnis auf dem Geraet je gebraucht hat
    # (ARCADE: 3,5 s) - danach baut das Frontend wieder selbst.
    FRIST_S = 60.0
    # So oft darf der Prozess hintereinander versagen.
    VERSUCHE = 3

    def __init__(self, speicher=NIDX.SPEICHER, worker=WORKER,
                 popen=subprocess.Popen):
        self.speicher = speicher
        self._worker = worker
        self._popen = popen
        self._proc = None
        self._sperre = threading.Lock()
        self._nr = 0
        self._fehler = 0
        self._zu = False
        self._frei = threading.Event()     # nicht gesetzt: es laeuft ein Spiel
        self._frei.set()
        self.gebaut = 0            # Zaehler fuer Log und Bench
        self.gemerkt = 0

    def fragen(self, art, ordner):
        """Die Antwort des Helfers als dict - oder None: dann muss der
        Aufrufer selbst bauen. Laeuft ein Spiel, wartet sie bis danach."""
        with self._sperre:
            for _versuch in (1, 2):
                self._frei.wait()
                if self._zu or self._fehler >= self.VERSUCHE:
                    return None
                # Er beendet sich nach einer Pause selbst; faellt das genau
                # in diese Frage, klappt es beim zweiten Versuch.
                if self._proc is None and not self._starten():
                    return None
                antwort = self._eine_frage(art, ordner)
                if antwort is not None:
                    self._fehler = 0
                    if antwort.get("status") == "ok":
                        if antwort.get("neu"):
                            self.gebaut += 1
                        else:
                            self.gemerkt += 1
                    return antwort
                self._weg()
            self._fehler += 1
            LOG("Vorarbeit: der zweite Kern antwortet nicht (%s)" % ordner)
            return None

    def _starten(self):
        if not os.path.isfile(self._worker):
            self._fehler = self.VERSUCHE
            LOG("Vorarbeit: %s fehlt - das Frontend baut selbst"
                % self._worker)
            return False
        try:
            # close_fds=False: dann nimmt Python posix_spawn() statt fork()
            # (siehe fe/audio.py) - vererbt wird trotzdem nichts, Python
            # legt alle Dateien als "nicht vererben" an.
            self._proc = self._popen(
                [sys.executable or "/usr/bin/python3", self._worker],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                close_fds=False)
        except Exception as e:                           # noqa: BLE001
            self._fehler += 1
            LOG("Vorarbeit: zweiter Kern nicht startbar (%s)" % e)
            return False
        return True

    def _eine_frage(self, art, ordner):
        p = self._proc
        self._nr += 1
        zeile = json.dumps({"nr": self._nr, "art": art, "ordner": ordner,
                            "speicher": self.speicher}) + "\n"
        try:
            p.stdin.write(zeile.encode("ascii"))
            p.stdin.flush()
            fd = p.stdout.fileno()
            rest = b""
            ende = time.perf_counter() + self.FRIST_S
            while self._frei.is_set() and not self._zu:
                uebrig = ende - time.perf_counter()
                if uebrig <= 0:
                    return None
                if not select.select([fd], [], [], min(0.5, uebrig))[0]:
                    continue
                stueck = os.read(fd, 65536)
                if not stueck:
                    return None
                rest += stueck
                if rest.endswith(b"\n"):
                    antwort = json.loads(rest.decode("ascii"))
                    return antwort if antwort.get("nr") == self._nr else None
        except (OSError, ValueError, AttributeError):
            pass
        return None

    def _weg(self):
        p, self._proc = self._proc, None
        if p is None:
            return
        for rohr in (p.stdin, p.stdout):
            try:
                rohr.close()
            except (OSError, ValueError, AttributeError):
                pass
        try:
            p.kill()
            p.wait(timeout=2)
        except Exception:                                # noqa: BLE001
            pass

    def _toeten(self):
        p = self._proc
        if p is not None:
            try:
                p.kill()
            except OSError:
                pass

    def anhalten(self):
        """Vor einem Spiel: der Prozess geht, und bis weiter() startet ihn
        niemand. Wer gerade fragt, wartet solange. Kehrt sofort zurueck."""
        self._frei.clear()
        self._toeten()

    def weiter(self):
        """Nach dem Spiel: die naechste Frage startet ihn wieder."""
        self._frei.set()

    def beenden(self):
        """Fuer immer - das Frontend geht."""
        self._zu = True
        self._frei.set()
        self._toeten()
