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

# ---------------------------------------------------------------------------
# BUILD 364/365: DAS FRUEHE F9
#
# Beim Nutzer stand nach Build 362 im Log:
#     STARTWEG: Menue bereit -> Python 1.41 s, Programm geladen 0.68 s
#     (Zwischenspeicher: ja), bis F9 1.63 s, ... OSD zu sehen ca. 3.73 s
# Das OSD steht, bis F9 ankommt - und F9 kam erst, nachdem das ganze
# Programm geladen und der Konstruktor halb durch war. Das F9 braucht
# davon nichts: es ist ein Tastendruck auf die Tastatur, die MiSTer liest.
# Deshalb schickt es der Schnellstart jetzt SOFORT, bevor frontend.py
# geladen wird. Danach steht bis zum ersten Bild die (geleerte) Konsole.
#
# F9 SCHALTET UM (MiSTer, menu.cpp: video_fb_enable(!video_fb_state())).
# Ein zweites F9 aus dem Konstruktor naehme das Bild also wieder weg.
# Deshalb merkt sich der Schnellstart, wann er gedrueckt hat und wie viel
# CPU-Zeit MiSTer bis dahin verbraucht hatte. Der Konstruktor misst
# daraus die Last seither (Frontend._start_f9()): schlaeft MiSTer, sass
# es, und es gibt kein zweites F9; zeichnet er sein OSD (Anschlag), wird
# wie bisher gedrueckt. Im schlechtesten Fall ist es also wie vorher.
#
# NUR BEIM EINSCHALTEN (frontend_boot.sh setzt DRAGEND_FRUEH_F9=1), nur
# wenn MiSTer im Menue ist, nur wenn sein Prozess fuer die Messung zu
# finden ist, und nur auf ein Geraet, das wirklich eine Tastatur ist.
# ---------------------------------------------------------------------------
FRUEH_ENV = "DRAGEND_FRUEH_F9"
MISTER_PFAD = "/media/fat/MiSTer"
KEY_F9 = 67
EV_SYN, EV_KEY = 0, 1
EVENT_FMT = "llHHi"
F9_HALTEN = 0.05          # wie fe/input.py INJECT_PAUSE


def tastatur_geraet(geraete_text):
    """Aus /proc/bus/input/devices: das Geraet, auf das F9 geht - zuerst
    eines mit "keyboard" im Namen, sonst eines mit dem kbd-Handler. Nie
    MiSTers virtuelles Geraet. None, wenn es keines gibt."""
    erst, dann = None, None
    for block in geraete_text.split("\n\n"):
        if "MiSTer virtual" in block:
            continue
        name, ereignis, kbd = "", None, False
        for zeile in block.splitlines():
            if zeile.startswith("N: Name="):
                name = zeile.split("=", 1)[1].strip().strip('"')
            elif zeile.startswith("H: Handlers="):
                teile = zeile.split("=", 1)[1].split()
                kbd = "kbd" in teile
                for t in teile:
                    if t.startswith("event") and t[5:].isdigit():
                        ereignis = "/dev/input/" + t
        if not ereignis:
            continue
        if erst is None and "keyboard" in name.lower():
            erst = ereignis
        if dann is None and kbd:
            dann = ereignis
    return erst or dann


def mister_pid(proc="/proc", pfad=MISTER_PFAD):
    try:
        eintraege = os.listdir(proc)
    except OSError:
        return None
    for d in eintraege:
        if not d.isdigit():
            continue
        try:
            with open(os.path.join(proc, d, "cmdline"), "rb") as f:
                roh = f.read().decode("utf-8", "replace")
        except OSError:
            continue
        if roh.split("\0")[0] == pfad:
            return d
    return None


def mister_cpu(pid, proc="/proc"):
    """Verbrauchte CPU-Zeit von MiSTer in Sekunden, oder None."""
    try:
        with open(os.path.join(proc, str(pid), "stat")) as f:
            felder = f.read().rsplit(")", 1)[1].split()
        tck = float(os.sysconf("SC_CLK_TCK") or 100)
        return (float(felder[11]) + float(felder[12])) / tck
    except (OSError, IndexError, ValueError, AttributeError):
        return None


def geraet_wie_frontend(geraete="/proc/bus/input/devices", scan=None):
    """(Pfad, Name) des Geraets, auf das auch das Frontend F9 schreibt
    (Build 366): dieselbe Liste (fe.input.scan_devices() - ohne MiSTers
    virtuelles Geraet und ohne die uebersprungenen) und dieselbe Wahl wie
    InputManager.inject_ziel(). Ohne fe.input: tastatur_geraet()."""
    try:
        if scan is None:
            from fe.input import scan_devices as scan
        geraete_liste = list(scan())
        from fe.input import ziel_waehlen
    except Exception:                                    # noqa: BLE001
        geraete_liste = None
    if geraete_liste is not None:
        # Build 395: dieselbe Wahl wie das Frontend, aus EINER Stelle -
        # samt "kann dieses Geraet F9 ueberhaupt senden?". Kann es
        # keins, kein fruehes F9 (das Frontend nimmt dann seine
        # virtuelle Tastatur, fe/virtuelle_tastatur.py).
        pfad = ziel_waehlen(geraete_liste)
        for p_, name, _kbd in geraete_liste:
            if p_ == pfad:
                return p_, name
        return None, None
    try:
        with open(geraete, "r") as f:
            return tastatur_geraet(f.read()), "?"
    except OSError:
        return None, None


def main_hat_offen(pid, ziel, proc="/proc"):
    """Hat MiSTers Hauptprogramm das Geraet `ziel` geoeffnet? (Build 365)

    Erst dann liest es von dort - und erst dann ist es so weit, dass
    seine Hauptschleife laeuft: die Eingabegeraete oeffnet es in
    input_poll(), und das wird erst in der Hauptschleife gerufen, NACH
    user_io_init() (wo /tmp/CORENAME schon auf MENU gesetzt wird)."""
    ordner = os.path.join(proc, str(pid), "fd")
    try:
        namen = os.listdir(ordner)
    except OSError:
        return False
    for n in namen:
        try:
            if os.readlink(os.path.join(ordner, n)) == ziel:
                return True
        except OSError:
            continue
    return False


def f9_schreiben(ziel, schlaf=time.sleep):
    """F9 auf das evdev-Geraet schreiben - wie fe/input.py inject()."""
    import struct
    fd = os.open(ziel, os.O_WRONLY)
    try:
        for wert in (1, 0):
            os.write(fd, struct.pack(EVENT_FMT, 0, 0, EV_KEY, KEY_F9, wert)
                     + struct.pack(EVENT_FMT, 0, 0, EV_SYN, 0, 0))
            schlaf(F9_HALTEN)
    finally:
        os.close(fd)


def _boot_uhr():
    """Sekunden seit dem Einschalten, oder None."""
    try:
        return time.clock_gettime(time.CLOCK_BOOTTIME)
    except (AttributeError, OSError):
        return None


# BUILD 450: DIE HALBE SEKUNDE PAUSE NUTZEN STATT ABSITZEN.
#
# frontend_boot.sh schlief nach "Menue bereit" 0,5 s, erst dann startete
# Python. Gebraucht wird der Abstand nur vor dem F9 - gedrueckt wurde beim
# Nutzer deshalb fruehestens 1,0 s nach "Menue bereit". Genau das gilt
# weiter, nur laedt das Programm jetzt schon in dieser Zeit.
MENU_DATEI = "/tmp/dragend_menu_bereit"
MENU_RUHE = 1.0


def ruhe_rest(pfad=None, jetzt=None):
    """So viele Sekunden darf noch kein F9 kommen (0.0 bis MENU_RUHE).
    Ist der Menue-Moment nicht bekannt: eine halbe, wie die alte Pause."""
    jetzt = _boot_uhr() if jetzt is None else jetzt
    try:
        with open(pfad or MENU_DATEI) as f:
            menu = float(f.read().split()[0])
    except (OSError, ValueError, IndexError):
        return 0.5
    if jetzt is None:
        return 0.5
    return min(MENU_RUHE, max(0.0, menu + MENU_RUHE - jetzt))


class FruehF9(object):
    """Das fruehe F9, in einem eigenen Faden (Build 365).

    BUILD 364 HAT ES ZU FRUEH GESCHICKT: beim Nutzer stand
        Start: F9 vom Schnellstart sitzt nicht (MiSTer bei 103%)
    Gedrueckt wurde 0,9 s nach "Menue bereit" - MiSTer setzt
    /tmp/CORENAME aber schon in user_io_init(), und die Eingabegeraete
    oeffnet er erst danach, in seiner Hauptschleife. Wer vorher drueckt,
    drueckt auf eine Tastatur, die noch niemand liest.

    Jetzt wartet der Faden, bis MiSTer das Geraet wirklich geoeffnet hat
    (/proc/<pid>/fd), und drueckt dann. Der Hauptfaden laedt derweil das
    Programm weiter; der Konstruktor holt das Ergebnis ab
    (Frontend._start_f9()) und misst, ob es sass."""

    FRIST = 4.0            # so lange wird hoechstens gewartet
    TAKT = 0.05
    NACH_OEFFNEN = 0.1     # MiSTer einen Moment, das Geraet einzurichten
    # Build 366: das Nachfassen (wie fe/rueckkehr_wache.py, nur schneller:
    # der Konstruktor holt das Ergebnis nach rund 2 s ab).
    # Build 367: Fenster 0,2 statt 0,4 s und bis zu 6 Drucke. Beim Nutzer
    # (Build 366): F9 bei 0,23 s - nicht angenommen; bei 1,18 s - sass.
    # MiSTer wird irgendwo dazwischen bereit; mit dem kuerzeren Takt
    # trifft der Faden diesen Moment bis zu 0,4 s frueher. 20 Ticks je
    # Fenster reichen, um 100 % von 2 % zu unterscheiden.
    FENSTER = 0.2
    SCHWELLE = 25.0
    HOCH_NOETIG = 2        # zwei Fenster auf Anschlag -> noch einmal F9
    MAX_F9 = 6

    def __init__(self, pid, ziel, proc="/proc", schreiben=None,
                 uhr=time.monotonic, schlaf=time.sleep, name="?",
                 ruhe=0.0, bild=None):
        import threading
        self.pid = pid
        self.ziel = ziel
        self.name = name
        self.versuche = []
        self.lasten = []
        self.sitzt = False
        self.proc = proc
        self.schreiben = schreiben or f9_schreiben
        self.uhr = uhr
        self.schlaf = schlaf
        self.beginn = uhr()
        self.frist_ende = self.beginn + self.FRIST
        # Build 450: vorher wird nicht gedrueckt (siehe ruhe_rest()), und
        # wer das Bootlogo in den Bildspeicher malt (fe/startbild.py).
        self.nicht_vor = self.beginn + ruhe
        self.bild = bild
        self.bild_seit = None      # (monotonic, Sekunden seit Einschalten)
        self.abbrechen = threading.Event()
        self.fertig = threading.Event()
        self.ergebnis = None
        self.grund = "laeuft"
        self.gewartet = None
        self._faden = None

    def starten(self):
        import threading
        self._faden = threading.Thread(target=self.lauf, name="frueh-f9",
                                       daemon=True)
        self._faden.start()
        return self

    def lauf(self):
        try:
            self._lauf()
        except Exception as e:                           # noqa: BLE001
            self.grund = "Fehler: %s" % e
        finally:
            self.fertig.set()

    def _malen(self, schwarz=False):
        """Das Bootlogo in den Bildspeicher - schadet nie. Einmal VOR dem
        F9 (dann ist es beim Umschalten schon da) und einmal danach
        (falls die Konsole beim Umschalten darueber gewischt hat)."""
        if self.bild is None:
            return
        try:
            da = self.bild(schwarz)
        except Exception:                                # noqa: BLE001
            da = False
        if not da:
            self.bild = None

    def _lauf(self):
        self._malen(schwarz=True)
        while (self.uhr() < self.nicht_vor
               or not main_hat_offen(self.pid, self.ziel, self.proc)):
            if self.abbrechen.is_set():
                self.grund = "abgebrochen (MiSTer hatte %s noch nicht offen)" \
                    % self.ziel
                return
            if self.uhr() >= self.frist_ende:
                self.grund = ("MiSTer hat %s in %.1f s nicht geoeffnet"
                              % (self.ziel, self.FRIST))
                return
            self.schlaf(self.TAKT)
        self.gewartet = self.uhr() - self.beginn
        self.schlaf(self.NACH_OEFFNEN)
        # BUILD 366: nachsehen, ob es sitzt, und sonst nachfassen - mit
        # derselben Lastmessung wie ueberall (OSD = Anschlag). Beim
        # Nutzer mit Build 365: "MiSTer hatte das Geraet nach 0.01 s
        # offen", gedrueckt, und trotzdem 106 % - das F9 kam an, sass
        # aber nicht. Wann es zu sitzen beginnt, steht danach in
        # self.lasten (je Messfenster) und self.versuche.
        while True:
            if self.abbrechen.is_set():
                self.grund = "abgebrochen" if not self.versuche else \
                    "abgebrochen nach %d F9" % len(self.versuche)
                return
            if not self._druecken():
                return
            hoch = 0
            while hoch < self.HOCH_NOETIG:
                t0, c0 = self.uhr(), mister_cpu(self.pid, self.proc)
                self.schlaf(self.FENSTER)
                if self.abbrechen.is_set():
                    self.grund = "abgebrochen nach %d F9" % len(self.versuche)
                    return
                t1, c1 = self.uhr(), mister_cpu(self.pid, self.proc)
                if c0 is None or c1 is None or t1 <= t0:
                    self.grund = "keine Messung moeglich"
                    return
                last = (c1 - c0) / (t1 - t0) * 100.0
                self.lasten.append(round(last))
                if last < self.SCHWELLE:
                    self.grund = "sitzt nach %d F9" % len(self.versuche)
                    self.sitzt = True
                    self._malen()
                    if self.bild is not None:
                        self.bild_seit = (self.uhr(), _boot_uhr())
                    return
                hoch += 1
            if len(self.versuche) >= self.MAX_F9:
                self.grund = "sitzt nach %d F9 nicht" % len(self.versuche)
                return

    def _druecken(self):
        cpu = mister_cpu(self.pid, self.proc)
        if cpu is None:
            self.grund = "keine Messung moeglich"
            return False
        self.schreiben(self.ziel)
        jetzt = self.uhr()
        self.versuche.append(round(jetzt - self.beginn, 2))
        try:
            with open("/sys/class/graphics/fbcon/cursor_blink", "w") as f:
                f.write("0")
        except OSError:
            pass
        try:
            boot = time.clock_gettime(time.CLOCK_BOOTTIME)
        except (AttributeError, OSError):
            boot = None
        # Der Konstruktor misst ab dem LETZTEN Druck.
        self.ergebnis = {"t": jetzt, "cpu": cpu, "pid": self.pid,
                         "boot": boot, "geraet": self.ziel,
                         "name": self.name, "gewartet": self.gewartet,
                         "versuche": self.versuche, "lasten": self.lasten}
        self.grund = "gedrueckt"
        return True

    def abwarten(self, hoechstens):
        """Fuer den Konstruktor: auf das Ergebnis warten, hoechstens bis
        zur eigenen Frist und hoechstens `hoechstens` Sekunden. Was dann
        noch nicht gedrueckt ist, wird abgebrochen - der Konstruktor
        drueckt dann selbst."""
        rest = min(hoechstens, max(0.0, self.frist_ende - self.uhr()))
        self.fertig.wait(rest)
        if not self.fertig.is_set():
            self.abbrechen.set()
            # Steckt er gerade im Druecken, das noch zu Ende kommen lassen.
            self.fertig.wait(0.5)
        return self.ergebnis


def frueh_f9(umgebung=None, proc="/proc",
             geraete="/proc/bus/input/devices", corename="/tmp/CORENAME",
             schreiben=None, faden=True, scan=None, ruhe=0.0, bild=None):
    """Das fruehe F9 vorbereiten und den Faden starten (siehe oben und
    FruehF9). Liefert das FruehF9-Objekt, oder None, wenn es nicht in
    Frage kommt."""
    umgebung = os.environ if umgebung is None else umgebung
    if umgebung.get(FRUEH_ENV) != "1":
        return None
    # Nur einmal: ein Skript, das das Frontend startet, erbt sonst
    # die Erlaubnis.
    try:
        del umgebung[FRUEH_ENV]
    except (KeyError, TypeError):
        pass
    try:
        with open(corename, "rb") as f:
            core = f.read().decode("latin-1").strip("\x00 \n\r\t")
    except OSError:
        return None
    if core != "MENU":
        return None
    pid = mister_pid(proc)
    if pid is None:
        return None
    if mister_cpu(pid, proc) is None:
        return None
    ziel, name = geraet_wie_frontend(geraete, scan)
    if not ziel:
        return None
    ff = FruehF9(pid, ziel, proc=proc, schreiben=schreiben, name=name,
                 ruhe=ruhe, bild=bild)
    if faden:
        ff.starten()
    else:
        ff.lauf()
    return ff


def _bild_maler():
    """fe/startbild.py - oder None (dann kein fruehes Logo)."""
    if os.environ.get(FRUEH_ENV) != "1":
        return None
    try:
        from fe.startbild import Maler
        return Maler()
    except Exception:                                    # noqa: BLE001
        return None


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
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    if len(sys.argv) == 1:
        # BUILD 452: beim Start entstehen Hunderttausende Objekte, die alle
        # bleiben (Programm, Spieleliste) - die Speicherbereinigung laeuft
        # sie dabei immer wieder ab und findet nichts. Gemessen am PC: 30 %
        # beim Laden der Liste. Frontend.run() schaltet sie nach dem ersten
        # Menuebild wieder ein (_start_fertig()).
        import gc
        gc.disable()
    try:
        frueh = frueh_f9(ruhe=ruhe_rest(), bild=_bild_maler())
    except Exception:                                    # noqa: BLE001
        frueh = None                  # darf den Start nie verhindern
    passt = zwischenspeicher_passt(quelle)
    code = code_holen(quelle)
    modul = types.ModuleType("__main__")
    modul.__file__ = quelle
    modul.__spec__ = None              # wie bei "python3 frontend.py"
    modul.__package__ = None
    # Fuer frontend.py: wann Python lief und ob der Zwischenspeicher
    # passte (die Startzeile im Log, Abschnitt A des Bench).
    sys._dragend_schnellstart = {"python": _T_PYTHON, "passte": passt,
                                 "frueh_f9": frueh}
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    sys.argv[0] = quelle
    # Bleibt danach so stehen - wie bei einem direkten Start. Faeden, die
    # beim Beenden noch laufen, finden ihr Modul dort, wo sie es kennen.
    sys.modules["__main__"] = modul
    exec(code, modul.__dict__)


if __name__ == "__main__":
    starten()
