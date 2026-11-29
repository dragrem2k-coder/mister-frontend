# -*- coding: utf-8 -*-
"""Die Wache nach der Rueckkehr ins Frontend (Build 363).

DER BEFUND, beim Nutzer: "manchmal bleibe ich, wenn ich aus dem Spiel
zurueck ins Frontend gehe, im OSD haengen - nicht immer, aber ab und zu."

WARUM: zurueck geht es mit EINEM eingespeisten F9 (back_to_frontend()).
Wenn ein Core beendet wird, startet MiSTers Hauptprogramm neu und laedt
sein Menue. /tmp/CORENAME steht dabei frueh auf MENU (user_io_init()),
eingerichtet ist es erst danach - Bildspeicher, Hintergrundbild, Eingaben.
Kommt das F9 in diese Einrichtung, geht es verloren oder wird wieder
zunichte gemacht. Seit Build 344 kommt es eine Sekunde nach MENU (vorher
spaeter) - das macht die Rueckkehr schnell, und meistens sitzt es. Beim
Start ist genau das seit Build 148 bekannt und abgesichert
(_konsole_sichern(), F9 nach 2, 5, 9 ... s), bei der Rueckkehr nicht.

Und haengt man im OSD, kommt man von selbst nicht heraus: das Frontend
hat die Eingabegeraete gegriffen, MiSTer sieht weder Pad noch Tastatur.

WIE ES ERKANNT WIRD: am selben Signal wie beim Start (Build 152) und beim
Beenden (Build 169) - MiSTers CPU-Last. Zeichnet er sein OSD, laeuft er
auf Anschlag (gemessen 100 %); liegt unser Bild oben, schlaeft er
(1,4 %). Erst ZWEI Messfenster hintereinander ueber der Schwelle loesen
ein F9 aus: ein F9 SCHALTET UM (MiSTer, menu.cpp:
video_fb_enable(!video_fb_state())) - eines zu viel naehme ein
sichtbares Bild wieder weg. Eine kurze Lastspitze beim Einrichten
reicht dafuer nicht, ein stehendes OSD schon.

LAEUFT IN EINEM EIGENEN FADEN: nach der Rueckkehr kommen Dialoge mit
eigener Warteschleife ("Wie war's?", die RA-Bilanz) - die Hauptschleife
saehe das haengende OSD erst danach. Der Faden misst nur, er zeichnet
nicht; er endet, sobald das Bild zweimal ruhig oben lag, ein Core
startet, das Frontend selbst das OSD oeffnet (stop) oder DAUER um ist.

Nur Standardbibliothek; Python 3.9.
"""
import os
import time

MISTER_PFAD = "/media/fat/MiSTer"


class MisterCPU(object):
    """Die verbrauchte CPU-Zeit von MiSTers Hauptprogramm, in Sekunden.

    Die Prozessnummer bleibt ueber MiSTers Neustart beim Corewechsel
    gleich (er startet sich mit exec neu); fehlt der Prozess, wird neu
    gesucht."""

    def __init__(self, pfad=MISTER_PFAD, clk_tck=None, proc="/proc"):
        self.pfad = pfad
        self.proc = proc
        if clk_tck is None:
            try:
                clk_tck = os.sysconf("SC_CLK_TCK") or 100
            except (ValueError, OSError, AttributeError):
                clk_tck = 100
        self.clk_tck = float(clk_tck)
        self.pid = None

    def _suchen(self):
        try:
            eintraege = os.listdir(self.proc)
        except OSError:
            return None
        for d in eintraege:
            if not d.isdigit():
                continue
            try:
                with open(os.path.join(self.proc, d, "cmdline"), "rb") as f:
                    roh = f.read().decode("utf-8", "replace")
            except OSError:
                continue
            if roh.split("\0")[0] == self.pfad:
                return d
        return None

    def sekunden(self):
        if self.pid is None:
            self.pid = self._suchen()
            if self.pid is None:
                return None
        try:
            with open(os.path.join(self.proc, self.pid, "stat")) as f:
                felder = f.read().rsplit(")", 1)[1].split()
            return (float(felder[11]) + float(felder[12])) / self.clk_tck
        except (OSError, IndexError, ValueError):
            self.pid = None
            return None


class RueckkehrWache(object):
    FENSTER = 1.0          # Sekunden je Messung
    SCHWELLE = 25.0        # ab hier zeichnet MiSTer sein OSD
    HOCH_NOETIG = 2        # so viele Fenster hintereinander -> F9
    RUHIG_NOETIG = 2       # so viele Fenster hintereinander -> fertig
    MAX_F9 = 3
    NACH_F9 = 0.6          # MiSTer Zeit geben, bevor neu gemessen wird
    DAUER = 15.0

    def __init__(self, cpu_fn, core_fn, inject_fn, log_fn=None,
                 uhr=time.monotonic, schlaf=time.sleep, stop=None):
        self.cpu_fn = cpu_fn
        self.core_fn = core_fn
        self.inject_fn = inject_fn
        self.log_fn = log_fn or (lambda _t: None)
        self.uhr = uhr
        self.schlaf = schlaf
        self.stop = stop
        self.messungen = []
        self.f9 = 0

    def _gestoppt(self):
        return self.stop is not None and self.stop.is_set()

    def _log(self, text):
        try:
            self.log_fn(text)
        except Exception:                                # noqa: BLE001
            pass

    def lauf(self):
        """Liefert, wie es ausging: "ok", "nachgefasst" (ok nach F9),
        "aufgegeben", "core", "gestoppt", "ohne_messung" oder "zeit"."""
        try:
            return self._lauf()
        except Exception as e:                           # noqa: BLE001
            self._log("Rueckkehr-Wache: Fehler (%s) - beendet" % e)
            return "fehler"

    def _lauf(self):
        ende = self.uhr() + self.DAUER
        hoch = ruhig = 0
        t0, c0 = self.uhr(), self.cpu_fn()
        gemessen = False
        while self.uhr() < ende:
            if self._gestoppt():
                return "gestoppt"
            self.schlaf(self.FENSTER)
            if self._gestoppt():
                return "gestoppt"
            try:
                core = self.core_fn()
            except Exception:                            # noqa: BLE001
                core = "MENU"
            if core and core != "MENU":
                return "core"
            t1, c1 = self.uhr(), self.cpu_fn()
            if c0 is None or c1 is None or t1 <= t0:
                t0, c0 = t1, c1
                continue
            last = (c1 - c0) / (t1 - t0) * 100.0
            t0, c0 = t1, c1
            gemessen = True
            self.messungen.append(last)
            if last < self.SCHWELLE:
                ruhig += 1
                hoch = 0
                if ruhig >= self.RUHIG_NOETIG:
                    if self.f9:
                        self._log("Rueckkehr-Wache: nach %d F9 liegt unser "
                                  "Bild oben (MiSTer bei %.0f%%)"
                                  % (self.f9, last))
                        return "nachgefasst"
                    return "ok"
                continue
            hoch += 1
            ruhig = 0
            if hoch < self.HOCH_NOETIG:
                continue
            if self.f9 >= self.MAX_F9:
                self._log("Rueckkehr-Wache: MiSTer weiter bei %.0f%% - nach "
                          "%d F9 aufgegeben" % (last, self.f9))
                return "aufgegeben"
            self.f9 += 1
            hoch = 0
            self._log("Rueckkehr-Wache: MiSTer bei %.0f%% - das OSD steht "
                      "noch, F9 nachgefasst (%d/%d)"
                      % (last, self.f9, self.MAX_F9))
            self.inject_fn()
            self.schlaf(self.NACH_F9)
            t0, c0 = self.uhr(), self.cpu_fn()
        return "zeit" if gemessen else "ohne_messung"
