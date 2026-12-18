# -*- coding: utf-8 -*-
"""Eine Datei ganz oder gar nicht schreiben (Build 423).

ANLASS: die volle SD-Karte (Build 414/418). Ein schlichtes
open(pfad, "w") leert die Datei SOFORT - scheitert danach das Schreiben
(Karte voll, Strom weg, Absturz), bleibt eine leere oder halbe Datei.
Beim Nutzer stand danach "Ziehung Spannung" wieder auf 2 s; bei
Spielzeit, Favoriten, Tagebuch oder Erfolgen waeren es Daten gewesen.

Hier wird in "<pfad>.tmp" geschrieben, auf die Karte gebracht (fsync)
und erst dann mit os.replace() an die Stelle gesetzt. Geht etwas schief,
bleibt die alte Datei unangetastet, die .tmp wird entfernt und der Fehler
geht weiter wie bisher (die Aufrufer fangen OSError).

    with ATOMAR.datei(PFAD) as f:
        json.dump(daten, f)

Nur fuer Dateien auf der Karte. NICHT fuer /dev/MiSTer_cmd (ein
Geraet) und nicht fuer Startdateien in /tmp, die MiSTer sofort liest.
"""
import os


def _weg(pfad):
    try:
        os.remove(pfad)
    except OSError:
        pass


class datei(object):
    """Kontext: liefert die offene .tmp-Datei; beim Verlassen ohne Fehler
    fsync und os.replace(), sonst .tmp weg und der Fehler geht weiter."""

    def __init__(self, pfad, modus="w", encoding=None, sync=True):
        if "w" not in modus:
            raise ValueError("nur zum Schreiben")
        self.pfad = pfad
        self.tmp = pfad + ".tmp"
        self.modus = modus
        self.encoding = encoding
        self.sync = sync
        self.f = None

    def __enter__(self):
        d = os.path.dirname(self.pfad)
        if d:
            os.makedirs(d, exist_ok=True)
        if "b" in self.modus:
            self.f = open(self.tmp, self.modus)
        else:
            self.f = open(self.tmp, self.modus, encoding=self.encoding)
        return self.f

    def __exit__(self, typ, wert, tb):
        try:
            if typ is None:
                self.f.flush()
                if self.sync:
                    try:
                        os.fsync(self.f.fileno())
                    except OSError:
                        pass
            self.f.close()
        except BaseException:
            _weg(self.tmp)
            raise
        if typ is not None:
            _weg(self.tmp)
            return False
        try:
            os.replace(self.tmp, self.pfad)
        except BaseException:
            _weg(self.tmp)
            raise
        return False


def text(pfad, inhalt, encoding=None):
    """Einen Text ganz oder gar nicht schreiben."""
    with datei(pfad, encoding=encoding) as f:
        f.write(inhalt)
