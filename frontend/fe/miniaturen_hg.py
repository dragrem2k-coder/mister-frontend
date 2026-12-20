# -*- coding: utf-8 -*-
"""Miniaturen im Hintergrund vorbereiten (Build 436).

NUTZER, zur Frage, was neue Leute abschreckt: "das lange miniaturen
vorbereiten". "Miniaturen vorbereiten" lief bisher nur im Vordergrund -
mit Fortschrittsbalken, auf beiden Kernen, und solange es lief, ging
sonst nichts. Bei zehntausenden Spielen sind das Stunden (Build 128:
"laeuft im HDMI-Modus jetzt schon 6 Stunden").

JETZT, wahlweise: im Hintergrund, waehrend man das Frontend benutzt.

  SAMMELN  Welche Cover in welchen Kastengroessen gebraucht werden, kann
           nur das Frontend sagen (Ansichten, Aufloesung, Cover-Quelle).
           Das passiert hier in kleinen Happen im Leerlauf: hoechstens
           SAMMELN_JE_TAKT Eintraege und hoechstens `budget` Sekunden je
           Aufruf - der Hauptfaden ist nie laenger als ein paar
           Millisekunden beschaeftigt.
  RECHNEN  Der vorhandene Arbeitsprozess (fe/prewarm_worker.py, dasselbe
           Protokoll wie Doppelkern: "M <ordner> <bxh,...> <pfad>",
           Antwort je Kasten f/t/u/e) - mit niedrigster Prioritaet.
           Es stehen bis zu IM_ROHR Auftraege in der Leitung, damit er
           auch zwischen zwei Leerlauf-Aufrufen weiterrechnet. Ein
           Abbruch verwirft sie; was fertig ist, liegt auf der Karte,
           der naechste Lauf ueberspringt es ("t").
  SPIEL    Der Arbeitsprozess steht (SIGSTOP), danach geht es weiter.

Reine Ablaufsteuerung - was ein Cover ist und welche Kaesten es braucht,
gibt das Frontend als Funktion herein.
"""
import os
import select
import shutil
import signal
import subprocess
import sys
import time

WORKER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "prewarm_worker.py")
SAMMELN_JE_TAKT = 400
IM_ROHR = 3


class MiniaturenHintergrund(object):

    def __init__(self, worker=WORKER, cachedir_fn=None,
                 popen=subprocess.Popen, kill=os.kill, uhr=time.monotonic,
                 python=None):
        self.worker = worker
        self._cachedir_fn = cachedir_fn
        self._popen = popen
        self._kill = kill
        self._uhr = uhr
        self.python = python or sys.executable or "/usr/bin/python3"
        self._leeren()

    def _leeren(self):
        self.phase = None               # None, "sammeln", "rechnen"
        self.proc = None
        self.angehalten = False
        self._quellen = []
        self._ziel_fn = None
        self._i = 0
        self._nach_pfad = {}
        self.cover = []                 # [(pfad, [(b, h), ...])]
        self._naechstes = 0
        self._rohr = []                 # gesendet, Antwort ausstehend
        self._rest = b""
        self.gerechnet = self.lagen_da = self.uebersprungen = 0
        self.kaesten_gesamt = 0
        self.fertig_kaesten = 0
        self.abgebrochen = False
        self.t_start = None

    # -- Steuerung -----------------------------------------------------

    def aktiv(self):
        return self.phase is not None

    def starten(self, quellen, ziel_fn, vorne=()):
        """quellen: Liste beliebiger Eintraege; ziel_fn(eintrag) ->
        [(pfad, breite, hoehe), ...]; vorne: (pfad, b, h), die zuerst
        gerechnet werden (die Kategoriebilder). False, wenn schon aktiv."""
        if self.aktiv():
            return False
        self._leeren()
        self._quellen = list(quellen)
        self._ziel_fn = ziel_fn
        for pfad, b, h in vorne:
            self._merken(pfad, b, h)
        self.phase = "sammeln"
        self.t_start = self._uhr()
        return True

    def befehl(self):
        teile = []
        if shutil.which("ionice"):
            teile += ["ionice", "-c3"]
        if shutil.which("nice"):
            teile += ["nice", "-n", "19"]
        return teile + [self.python, self.worker]

    def _merken(self, pfad, b, h):
        liste = self._nach_pfad.get(pfad)
        if liste is None:
            liste = self._nach_pfad[pfad] = []
            self.cover.append((pfad, liste))
        if (b, h) not in liste:
            liste.append((b, h))
            self.kaesten_gesamt += 1

    def _signal(self, sig):
        if self.proc is None:
            return False
        try:
            self._kill(self.proc.pid, sig)
            return True
        except (OSError, ProcessLookupError):
            return False

    def anhalten(self):
        if self.proc is not None and not self.angehalten \
                and self.proc.poll() is None:
            if self._signal(signal.SIGSTOP):
                self.angehalten = True
                return True
        return False

    def weiter(self):
        if self.angehalten:
            self._signal(signal.SIGCONT)
            self.angehalten = False
            return True
        return False

    def abbrechen(self):
        """Sofort aufhoeren. Was schon gerechnet ist, bleibt."""
        if not self.aktiv():
            return False
        self.abgebrochen = True
        self._prozess_weg()
        self.phase = None
        return True

    def _prozess_weg(self):
        p, self.proc = self.proc, None
        if p is None:
            return
        if self.angehalten:
            try:
                self._kill(p.pid, signal.SIGCONT)
            except (OSError, ProcessLookupError):
                pass
            self.angehalten = False
        try:
            if p.stdin:
                p.stdin.close()
        except OSError:
            pass
        try:
            p.terminate()
            p.wait(timeout=2)
        except Exception:                                # noqa: BLE001
            pass

    # -- Arbeit im Leerlauf --------------------------------------------

    def tick(self, budget=0.02):
        """Einmal im Leerlauf. Rueckgabe: "fertig", wenn der Lauf gerade
        zu Ende ging, sonst None."""
        if self.phase == "sammeln":
            self._sammeln(budget)
            return None
        if self.phase == "rechnen":
            return self._rechnen()
        return None

    def _sammeln(self, budget):
        t0 = self._uhr()
        n = 0
        while self._i < len(self._quellen) and n < SAMMELN_JE_TAKT:
            eintrag = self._quellen[self._i]
            self._i += 1
            n += 1
            try:
                ziele = self._ziel_fn(eintrag) or ()
            except Exception:                            # noqa: BLE001
                ziele = ()
            for pfad, b, h in ziele:
                self._merken(pfad, b, h)
            if self._uhr() - t0 > budget:
                break
        if self._i >= len(self._quellen):
            self._quellen = []
            self._ziel_fn = None
            if not self.cover:
                self.phase = None
                return
            self.phase = "rechnen"

    def _starten_worker(self):
        try:
            self.proc = self._popen(self.befehl(), stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL,
                                    close_fds=True)
        except OSError:
            self.proc = None
            return False
        return True

    def _rechnen(self):
        if self.proc is None and not self._starten_worker():
            self.abgebrochen = True
            self.phase = None
            return "fertig"
        if self.proc.poll() is not None:
            # Arbeitsprozess weg: was in der Leitung stand, gilt als
            # uebersprungen; ein neuer uebernimmt den Rest.
            for _pfad, kaesten in self._rohr:
                self.uebersprungen += len(kaesten)
                self.fertig_kaesten += len(kaesten)
            self._rohr = []
            self._rest = b""
            self.proc = None
            if not self._starten_worker():
                self.abgebrochen = True
                self.phase = None
                return "fertig"
        if self.angehalten:
            return None
        self._antworten_lesen()
        while len(self._rohr) < IM_ROHR and self._naechstes < len(self.cover):
            pfad, kaesten = self.cover[self._naechstes]
            ordner = self._cachedir_fn() if self._cachedir_fn else ""
            zeile = "M\t%s\t%s\t%s\n" % (
                ordner, ",".join("%dx%d" % k for k in kaesten), pfad)
            try:
                self.proc.stdin.write(zeile.encode("utf-8",
                                                   "surrogateescape"))
                self.proc.stdin.flush()
            except (OSError, ValueError, AttributeError):
                break
            self._rohr.append(self.cover[self._naechstes])
            self._naechstes += 1
        if not self._rohr and self._naechstes >= len(self.cover):
            self._prozess_weg()
            self.phase = None
            return "fertig"
        return None

    def _antworten_lesen(self):
        aus = getattr(self.proc, "stdout", None)
        if aus is None:
            return
        try:
            fd = aus.fileno()
            while self._rohr:
                bereit, _, _ = select.select([fd], [], [], 0)
                if not bereit:
                    break
                stueck = os.read(fd, 4096)
                if not stueck:
                    break
                self._rest += stueck
                while b"\n" in self._rest and self._rohr:
                    zeile, self._rest = self._rest.split(b"\n", 1)
                    _pfad, kaesten = self._rohr.pop(0)
                    text = zeile.decode("ascii", "replace").strip()
                    f, t_ = text.count("f"), text.count("t")
                    self.gerechnet += f
                    self.lagen_da += t_
                    self.uebersprungen += max(0, len(kaesten) - f - t_)
                    self.fertig_kaesten += len(kaesten)
        except (OSError, ValueError):
            return

    # -- Anzeige -------------------------------------------------------

    def text(self):
        """"sammle 1200/41410" / "312/5678" / ""."""
        if self.phase == "sammeln":
            return "%d/%d" % (self._i, len(self._quellen))
        if self.phase == "rechnen":
            return "%d/%d" % (self.fertig_kaesten, self.kaesten_gesamt)
        return ""
