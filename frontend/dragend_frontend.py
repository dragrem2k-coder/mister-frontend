#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend - der Schnellstart (Build 362).

Startet frontend.py, aber ueber den Zwischenspeicher fuer uebersetzten
Code (__pycache__/frontend.cpython-39.pyc) statt jedes Mal aus dem
Quelltext.

WARUM: frontend.py sind ueber 1,6 MB Quelltext. Wer es mit
"python3 frontend.py" startet, laesst Python die ganze Datei bei JEDEM
Start neu uebersetzen - fuer das Hauptprogramm legt Python keinen
Zwischenspeicher an, nur fuer importierte Module. Auf dem MiSTer kostet
das Uebersetzen einige Sekunden, und genau in diesen Sekunden steht beim
Einschalten noch MiSTers OSD auf dem Schirm. Aus dem Zwischenspeicher
geladen ist es ein Bruchteil davon.

WAS GLEICH BLEIBT: frontend.py laeuft als __main__, mit sys.argv[0] =
frontend.py und denselben Argumenten (--bench, --show, ...). Die
Befehlszeile des Prozesses enthaelt "frontend.py" (dieser Dateiname
endet darauf) - die Sperre gegen eine zweite Instanz
(fe/single_instance.py) erkennt ihn also wie bisher.

WAS SCHIEFGEHEN KANN, UND WAS DANN PASSIERT:
  * Kein Zwischenspeicher, oder er passt nicht zum Quelltext (nach einem
    Update): Python uebersetzt wie bisher und legt ihn neu an. Dieser
    eine Start ist so schnell wie frueher, die naechsten schneller.
  * Der Ordner ist nicht beschreibbar: es wird jedes Mal uebersetzt,
    wie bisher. Kein Fehler.
  * Der Zwischenspeicher ist kaputt (Stromausfall, Kartenfehler): er
    wird geloescht und neu angelegt. Python selbst wuerde hier mit
    "bad marshal data" abbrechen - das Frontend startete dann gar nicht.

Nur Standardbibliothek; laeuft auf dem MiSTer (Python 3.9).

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later, siehe LICENSE.
"""
import os
import sys
import time

# Der erste Messpunkt, so frueh wie moeglich: alles davor ist der Start
# des Python-Interpreters selbst. CLOCK_BOOTTIME zaehlt ab dem Einschalten
# - dieselbe Uhr wie /proc/uptime, in die frontend_boot.sh den Moment
# schreibt, in dem MiSTers Menue bereit war.
try:
    _T_PYTHON = time.clock_gettime(time.CLOCK_BOOTTIME)
except (AttributeError, OSError):
    _T_PYTHON = None

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HIER, "frontend.py")


def zwischenspeicher_pfad(quelle=QUELLE):
    import importlib.util
    try:
        return importlib.util.cache_from_source(quelle)
    except (NotImplementedError, ValueError):
        return None


def zwischenspeicher_passt(quelle=QUELLE, pyc=None):
    """Passt der Zwischenspeicher zum Quelltext? Nur zum Berichten -
    die Entscheidung trifft Python selbst. True/False, None wenn es
    nicht festzustellen ist."""
    import importlib.util
    pyc = pyc or zwischenspeicher_pfad(quelle)
    if not pyc:
        return None
    try:
        with open(pyc, "rb") as f:
            kopf = f.read(16)
        st = os.stat(quelle)
    except OSError:
        return False
    if len(kopf) < 16 or kopf[:4] != importlib.util.MAGIC_NUMBER:
        return False
    flags = int.from_bytes(kopf[4:8], "little")
    if flags != 0:
        # Hash-basierter Zwischenspeicher: nicht nachgerechnet, Python
        # prueft ihn selbst.
        return None
    zeit = int.from_bytes(kopf[8:12], "little")
    groesse = int.from_bytes(kopf[12:16], "little")
    return (zeit == (int(st.st_mtime) & 0xFFFFFFFF)
            and groesse == (st.st_size & 0xFFFFFFFF))


def code_holen(quelle=QUELLE):
    """Den uebersetzten Code von frontend.py - aus dem Zwischenspeicher,
    wenn er passt, sonst frisch (und dann neu gespeichert)."""
    import importlib.machinery
    lader = importlib.machinery.SourceFileLoader("__main__", quelle)
    try:
        return lader.get_code("__main__")
    except (ValueError, EOFError, TypeError, MemoryError):
        # Kaputter Zwischenspeicher ("bad marshal data"). Ein Fehler im
        # Quelltext waere ein SyntaxError und kaeme hier nicht vorbei.
        pyc = zwischenspeicher_pfad(quelle)
        if pyc:
            try:
                os.remove(pyc)
            except OSError:
                pass
        return lader.get_code("__main__")


def starten(quelle=QUELLE):
    """frontend.py als __main__ ausfuehren - so, als waere es direkt
    gestartet worden."""
    import types
    passt = zwischenspeicher_passt(quelle)
    code = code_holen(quelle)
    modul = types.ModuleType("__main__")
    modul.__file__ = quelle
    modul.__spec__ = None              # wie bei "python3 frontend.py"
    modul.__package__ = None
    # Fuer frontend.py: wann Python lief und ob der Zwischenspeicher
    # passte (die Startzeile im Log, Abschnitt A des Bench).
    sys._dragend_schnellstart = {"python": _T_PYTHON, "passte": passt}
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    sys.argv[0] = quelle
    # Bleibt danach so stehen - wie bei einem direkten Start. Faeden, die
    # beim Beenden noch laufen, finden ihr Modul dort, wo sie es kennen.
    sys.modules["__main__"] = modul
    exec(code, modul.__dict__)


if __name__ == "__main__":
    starten()
