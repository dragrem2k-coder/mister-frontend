#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gemeinsame Attrappe fuer die Zeichen-Tests in tools/.

Laedt frontend/frontend.py als Modul und ersetzt NUR den hardwarenahen
Teil des Framebuffers (Geraet oeffnen, mmap, Geometrie aus /sys lesen)
durch einen einfachen bytearray-Puffer. Alle echten Zeichenroutinen
(clear/rect/text/flip ...) bleiben unveraendert - genau darum geht es:
die Tests vergleichen tatsaechlich erzeugte Pixel.

Der Pfad zu frontend.py wird in dieser Reihenfolge bestimmt:
  1. Umgebungsvariable FRONTEND_PY (falls gesetzt)
  2. ../frontend/frontend.py relativ zu DIESER Datei

Damit laufen die Tests aus jedem Arbeitsverzeichnis und aus jeder
Kopie des Projektordners - frueher stand hier ein fester Pfad aus der
Entwicklungsumgebung, wodurch die Skripte nur auf genau einem Rechner
startbar waren.
"""
import os
import sys
import threading
import time
import importlib.util

_HERE = os.path.dirname(os.path.abspath(__file__))
FRONTEND_PY = os.environ.get(
    "FRONTEND_PY",
    os.path.join(os.path.dirname(_HERE), "frontend", "frontend.py"))

if not os.path.exists(FRONTEND_PY):
    sys.stderr.write(
        "frontend.py nicht gefunden: %s\n"
        "Pfad per Umgebungsvariable setzen, z.B.:\n"
        "  FRONTEND_PY=/pfad/zu/frontend.py python3 %s\n"
        % (FRONTEND_PY, sys.argv[0]))
    sys.exit(2)

# Arbeitsverzeichnis auf den Projektordner setzen: einige Pfade im
# Frontend werden relativ aufgeloest, ausserdem findet der Modul-Loader
# so die Unterordner (art/, meta/ ...) genauso wie auf dem MiSTer.
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(FRONTEND_PY))))

# DIE PASSENDE C-BIBLIOTHEK FUER DIESEN RECHNER (Build 239).
#
# MUSS VOR DEM LADEN DES FRONTENDS STEHEN: fe/art.py laedt die
# Bibliothek beim Import, ein spaeter gesetztes DRAGEND_LIB kommt zu
# spaet.
#
# WARUM DAS HIER STEHT UND NICHT IN EINZELNEN TESTS: frontend/
# libdragend.so ist die ARM-Fassung fuer das Geraet und laedt auf einem
# PC gar nicht ("wrong ELF class: ELFCLASS32"). Ohne diesen Griff lief
# die GANZE Suite ohne C - also auf einem Weg, den das Geraet nie geht.
# Vier Tests sind daran gescheitert, ohne dass am Frontend etwas falsch
# war (test_masken, test_text_in_c, test_zeilen_in_c,
# test_beschreibung), und sie haben es sogar gesagt: "libdragend geladen
# - ohne sie prueft dieser Test nichts". Gefunden beim Bau von Build
# 239; rot waren sie schon vorher, und Build 238 ist damit rausgegangen.
#
# EINIGE TESTS SETZEN DIE VARIABLE SELBST (test_c_modul.py und
# Geschwister) - genau deshalb wird ein vorhandener Wert hier NIE
# ueberschrieben. Wer die Python-Fassung pruefen will, setzt
# DRAGEND_LIB auf einen Pfad, der nicht existiert.
if not os.environ.get("DRAGEND_LIB"):
    import platform as _plat
    _m = _plat.machine().lower()
    _kandidaten = []
    if _m in ("x86_64", "amd64", "i386", "i686"):
        _kandidaten = ["libdragend_x86.so"]
    elif _m.startswith("arm") or _m.startswith("aarch"):
        _kandidaten = ["libdragend_neon.so", "libdragend.so"]
    _wurzel = os.path.dirname(_HERE)
    for _name in _kandidaten:
        for _ort in (os.path.join(_wurzel, "frontend", "c", _name),
                     os.path.join(_wurzel, "frontend", _name)):
            if os.path.exists(_ort):
                os.environ["DRAGEND_LIB"] = _ort
                break
        if os.environ.get("DRAGEND_LIB"):
            break

_spec = importlib.util.spec_from_file_location("frontend_mod", FRONTEND_PY)
fm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fm)

# BUILD 439: die JPG-Umstellung der Miniaturen (fe/miniaturen_jpg.py)
# startet im Leerlauf einen echten Prozess, der den Zwischenspeicher
# umschreibt. In einem Test, der die Uhr weiterdreht, darf das nie von
# selbst passieren - wer sie pruefen will, ruft _jpg_umstellung_tick()
# mit eigener Zeit und eigenem Prozess.
fm.Frontend.JPG_UMSTELLUNG_NACH = 1e12

# BUILD 338: die Merkdatei der je benutzten HD-Ansichten NICHT auf die
# echte Stelle schreiben. Sonst schaltet ein Test, der den Coverflow
# einschaltet, fuer jeden spaeteren Test dessen drei Kastengroessen in
# "Miniaturen vorbereiten" frei - ein Test haengt dann an der
# Reihenfolge, in der die Suite laeuft.
import tempfile as _tempfile                             # noqa: E402
import fe.settings as _SE                                # noqa: E402
_SE.ANSICHTEN_BENUTZT_FILE = os.path.join(
    _tempfile.mkdtemp(prefix="harness_ansichten_"), "ansichten_benutzt")

# BUILD 492: Wer das Frontend hier ganz startet, spielt womoeglich eine neue
# Karte durch, und die schaltet die einfache Ansicht ein. Kein spaeterer Test
# soll deshalb ein kuerzeres Systemmenue sehen.
_SE.MENUE_EINFACH_FLAG = os.path.join(
    os.path.dirname(_SE.ANSICHTEN_BENUTZT_FILE), "menue_einfach")

# BUILD 346: die eigenen Wertungen in einen eigenen Ordner - die
# Pruefstaende sollen weder eine echte Wertungsdatei lesen noch einen
# Schalter, der auf diesem Rechner zufaellig gesetzt ist. Vorgabe wie
# auf der Karte nach einem Update: AUS.
import fe.wertungen as _WT                              # noqa: E402
_WT_ORDNER = _tempfile.mkdtemp(prefix="harness_wertungen_")
_WT.DATEI = os.path.join(_WT_ORDNER, "bewertungen.json")
for _n in ("AN_FLAG", "FRAGEN_AUS_FLAG", "FRAGEN_AB_FILE", "LISTE_AUS_FLAG",
           "NUR_SPASS_FLAG", "STEMPEL_AUS_FLAG",
           # Build 347
           "ZWEIT_AN_FLAG", "HEFT_AUS_FLAG", "CSV_DATEI"):
    setattr(_WT, _n, os.path.join(_WT_ORDNER,
                                  os.path.basename(getattr(_WT, _n))))
_WT.schalter_neu_lesen()
_WT.vergessen()

# BUILD 411: die Kopie der gemeinsamen Wertungen (fe/town_wertung.py)
# ebenfalls dorthin - kein Test soll /media/fat/frontend beschreiben.
import fe.town_wertung as _TW                            # noqa: E402
_TW.DATEI = os.path.join(_WT_ORDNER, "town_wertungen.json")

# BUILD 347: die gemerkten leeren Bildordner (fe/art.py) in eine eigene
# Datei - gemerkt wird ohnehin nur unter /media/.
import fe.art as _ART_LEER                               # noqa: E402
_ART_LEER.LEER_MERKER_FILE = os.path.join(_WT_ORDNER, "art_leer.json")
_ART_LEER._leer[0] = None

# BUILD 442: der Stand des Aufraeumens und der Papierkorb - kein Test
# soll Spiele der echten Karte zaehlen oder Cover verschieben.
import fe.aufraeumen as _AUFR                            # noqa: E402
_AUFR.STAND_DATEI = os.path.join(_WT_ORDNER, "aufraeumen.json")
_AUFR.PAPIERKORB = os.path.join(_WT_ORDNER, "papierkorb")

# BUILD 350: die Kultboy-Schalter und -Zuordnung in denselben Ordner.
import fe.kultboy as _KB                                 # noqa: E402
_KB.AN_FLAG = os.path.join(_WT_ORDNER, "kultboy_an")
_KB.ZUORDNUNG_FILE = os.path.join(_WT_ORDNER, "kultboy_zuordnung.json")
_KB._an[0] = None
import fe.zeitmaschine as _ZM                           # noqa: E402
_ZM.AUS_FLAG = os.path.join(_WT_ORDNER, "zeitmaschine_aus")
_ZM._aus[0] = None
_ZM.MERKER_DATEI = os.path.join(_WT_ORDNER, "zeitmaschine_jahre.json")
import fe.zufallsauswahl as _ZA                         # noqa: E402
_ZA.DATEI = os.path.join(_WT_ORDNER, "zufallszock_systeme.json")
_ZA.vergessen()
# Build 421: die Systeme des Attract-Modus ebenso
import fe.attract_spiel as _ATS                         # noqa: E402
_ATS.AUSWAHL.datei = os.path.join(_WT_ORDNER, "attract_systeme.json")
_ATS.AUSWAHL.vergessen()
import fe.reiseeffekt as _RE                            # noqa: E402
_RE.AUS_FLAG = os.path.join(_WT_ORDNER, "zeitreise_effekt_aus")
_RE._aus[0] = None
# Build 383: der Ladebildschirm steht im Pruefstand auf AUS - er liefe
# sonst vor jedem run_core() der anderen Tests (mit stehender Uhr). Den
# Ladebildschirm selbst prueft tools/test_ladebild.py, mit eigener Uhr.
import fe.ladebild as _LB                                # noqa: E402
_LB.MODUS_DATEI = os.path.join(_WT_ORDNER, "ladebild")
with open(_LB.MODUS_DATEI, "w") as _f:
    _f.write("aus\n")
# Build 385: die gemerkten Titelzahlen nie auf die echte Karte.
import fe.versionen as _VER                              # noqa: E402
_VER.TITELZAHL_FILE = os.path.join(_WT_ORDNER, "titelzahl.json")
# Build 387: die Verwaltung im Browser - Schalter und PIN nie auf der
# echten Karte; im Pruefstand aus (kein Server je Testfrontend).
import fe.verwaltung as _VW                              # noqa: E402
_VW.AN_DATEI = os.path.join(_WT_ORDNER, "verwaltung_an")
_VW.PIN_DATEI = os.path.join(_WT_ORDNER, "verwaltung_pin")
# Build 388: eigene Anzeigenamen nie auf der echten Karte.
import fe.naming as _NAM                                 # noqa: E402
_NAM.EIGENE_NAMEN_FILE = os.path.join(_WT_ORDNER, "eigene_namen.json")
_NAM._EIGENE[0] = None
# Build 356: Sicherung und Fehlerbericht schreiben nie auf die echte
# Karte und lesen nie die echten Protokolle dieses Rechners.
import fe.sicherung as _SICH                             # noqa: E402
_SICH_ORDNER = _tempfile.mkdtemp(prefix="harness_sicherung_")
_SICH.ORDNER = _SICH_ORDNER
_SICH.ZIEL = os.path.join(_SICH_ORDNER, "sicherung")
import fe.fehlerbericht as _FB                           # noqa: E402
_FB.ORDNER = _SICH_ORDNER
_FB.ZIEL = os.path.join(_SICH_ORDNER, "fehlerbericht")
_FB.LOG = os.path.join(_SICH_ORDNER, "frontend.log")
_FB.CRASHLOG = os.path.join(_SICH_ORDNER, "frontend_crash.log")
_FB.BENCH = os.path.join(_SICH_ORDNER, "dragend_bench.txt")
_FB.RA_CFG = os.path.join(_SICH_ORDNER, "retroachievements.cfg")
_FB.STREAM_CFG = os.path.join(_SICH_ORDNER, "stream_config.json")
# Build 357: die Programmsicherung (Update mit Rueckfall) ebenso.
import fe.rueckfall as _RF                               # noqa: E402
_RF.ORDNER = _SICH_ORDNER
_RF.SCRIPTS = os.path.join(_SICH_ORDNER, "Scripts")
_RF.ZIEL = os.path.join(_SICH_ORDNER, "rueckfall")

# BUILD 342: die Weihnachts-Deko AUS - sonst sehen im Dezember alle
# Bild-Vergleiche Schnee, Muetze und Lichterkette. Wer sie pruefen will,
# setzt WEIHNACHT.ERZWUNGEN = True (tools/test_weihnachten.py).
import fe.weihnachten as _WEIHNACHT                      # noqa: E402
_WEIHNACHT.ERZWUNGEN = False

# Aufloesung, die die naechste Framebuffer-Instanz melden soll.
SCREEN = [1920, 1080]

# Kuenstliche Uhr: alle Zeitvergleiche im Frontend (Puls, Laufschrift,
# Ruhe-Erkennung) laufen damit reproduzierbar statt in Echtzeit.
NOW = [1000.0]


def _fake_fb_init(self, bpp=32):
    w, h = SCREEN
    self.width, self.height, self.bpp = w, h, bpp
    self.stride = w * 4
    self.size = self.stride * h
    self.fd = -1
    self.mm = bytearray(self.size)
    self.buf = bytearray(self.size)
    self._rowcache = {}
    # Build 271: die gemerkten FORMEN. Muss hier stehen, weil diese
    # Attrappe die Feldliste des echten __init__ nachbildet - fehlt
    # das Feld, laeuft die ganze Suite mit abgeschaltetem Formcache
    # und prueft den Weg nie, der auf dem Geraet laeuft.
    # tools/test_form_cache.py schlaegt in genau diesem Fall an.
    self._formcache = {}
    self._rectcache = {}
    self._glyphcache = {}
    self._textcache = {}
    self._textcache_order = []
    # Build 227: das gemerkte "schon einmal da" des Textzeichners.
    self._text_einmal = set()
    self._TEXTCACHE_LIMIT = 2000
    self._vsync_supported = False
    self.full_redraw_gen = 0
    self.flip_gen = 0
    self._textcache_hits = 0
    self._textcache_misses = 0
    self._textcache_evictions = 0


_echt_strftime = fm.time.strftime      # fuer alle anderen Formate, siehe unten

fm.Framebuffer.__init__ = _fake_fb_init
fm.Framebuffer.refresh_geometry = lambda s: None
fm.Framebuffer.close = lambda s: None
fm.time.monotonic = lambda: NOW[0]

# BUGFIX (Build 94, beim Pruefen des Flacker-Fixes aufgefallen): die
# kuenstliche Uhr oben ersetzte nur monotonic(), NICHT strftime(). Die
# Statuszeile im Hauptmenue zeigt aber die Uhrzeit (%H:%M, siehe
# _draw_status_bar()) - und die kommt weiterhin von der echten Uhr.
#
# Folge: faellt in einem Test oder in diag_lightpath.py ein
# Minutenwechsel zwischen den Referenz-Aufbau und den Vergleichs-Aufbau,
# unterscheiden sich die beiden Bilder in den Ziffern der Uhrzeit - und
# der Vergleich meldet eine Abweichung, die es gar nicht gibt. Genau das
# ist einmal passiert (diag_lightpath.py sprang von 22 auf 23 Faelle und
# war beim naechsten Lauf wieder bei 22) und hat eine Viertelstunde
# Fehlersuche an der voellig falschen Stelle gekostet.
#
# Feste Uhrzeit fuer ALLE Vergleiche. Dass die Statuszeile damit immer
# dieselbe Zeit zeigt, ist fuer Pixelvergleiche genau richtig.
fm.time.strftime = lambda fmt, *a: (
    "13:37" if fmt == "%H:%M" else _echt_strftime(fmt, *a))


def set_screen(w, h):
    """Aufloesung fuer die NAECHSTE Frontend()-Instanz festlegen."""
    SCREEN[0], SCREEN[1] = w, h


# Beispiel-Titel mit Umlauten/scharfem s - deckt den erweiterten
# Zeichensatz (FONT_EXTRA) und lange, laufschrift-pflichtige Titel ab.
TITLES = [
    "Super Mario World",
    "The Legend of Zelda - A Link to the Past",
    "König der Löwen",
    "F-Zero",
    "Chrono Trigger",
    "Secret of Mana",
    "Super Metroid",
    "Grüße aus Straßburg",
    "Mega Man X",
    "Donkey Kong Country 2 - Diddy's Kong Quest",
    "Star Fox",
    "Earthbound",
    "Terranigma",
    "Pilotwings",
    "Actraiser",
    "Tetris Attack",
    "Yoshi's Island",
    "Final Fantasy VI",
    "Illusion of Time",
    "Soul Blazer",
]


# QUELLTEXT LESEN (Build 298): die beiden Funktionen wohnen in
# tools/_quelle.py, damit Tests, die NUR Quelltext lesen, nicht das
# ganze Frontend laden muessen. Hier weitergereicht fuer die Tests, die
# das Geruest ohnehin importieren. Die Vorgeschichte - fuenf Fehler
# derselben Sorte - steht dort im Modul-Docstring.
from _quelle import koerper, nur_code                     # noqa: E402,F401


def _zwischenspeicher_leeren():
    """Den Einstellungs-Zwischenspeicher (Build 135) verwerfen.

    WICHTIG fuer jeden Test: dieser Pruefstand friert time.monotonic()
    ein (siehe NOW oben). Der Zwischenspeicher wird aber ueber genau
    diese Uhr ungueltig - bei stehender Uhr also NIE. Wer in einem Test
    eine Einstellungsdatei direkt anlegt oder loescht, statt die
    zugehoerige toggle-Funktion zu benutzen, muss deshalb hier
    aufraeumen. Genau darueber ist tools/test_cover_prewarm.py beim Bau
    von Build 135 gestolpert."""
    try:
        import fe.zwischenspeicher as _zs
        _zs.vergessen()
    except Exception:                                    # noqa: BLE001
        pass


# Wieviel echte Wartezeit beim Bauen uebersprungen wurde - gezaehlt,
# damit es nachpruefbar ist und nicht nur behauptet.
SCHLAF_UEBERSPRUNGEN = [0.0, 0]


def _nicht_schlafen(dauer=0.0):
    SCHLAF_UEBERSPRUNGEN[0] += float(dauer or 0.0)
    SCHLAF_UEBERSPRUNGEN[1] += 1


def make_frontend(page=1, titles=None):
    """Echte Frontend()-Instanz mit einer festen, kuenstlichen
    Spieleliste - damit die Tests unabhaengig davon laufen, welche ROMs
    auf dem Testrechner liegen.

    BEIM BAUEN WIRD NICHT WIRKLICH GEWARTET. Frontend() schaltet die
    Konsole um und laesst dem Kernel dafuer Zeit (time.sleep); gemessen
    waren das 2,50 von 2,57 Sekunden je Instanz - 97 Prozent reines
    Warten, die eigentliche Arbeit sind 0,07 Sekunden. Vor einer
    Attrappe von Framebuffer gibt es aber keine Konsole, auf die man
    warten muesste.

    Das war kein Schoenheitsfehler: tools/test_hauptseite_spuren.py
    baut Dutzende Instanzen und lief damit ueber die 600-Sekunden-Grenze
    der Suite - rot mit RC=124, ohne dass an einer Zusage etwas falsch
    war. GEGENGEPRUEFT, bevor die Ursache festgeschrieben wurde: auf dem
    ausgelieferten Baum von v4.8 kostet eine Instanz genau dieselben
    2,55 Sekunden, der Bau 259 hat daran also nichts geaendert.

    Uebersprungen wird NUR waehrend des Bauens. Was ein Test selbst
    wartet - etwa auf einen Hintergrundfaden - bleibt echtes Warten;
    daraus eine Leerschleife zu machen waere ein neuer Fehler."""
    _zwischenspeicher_leeren()
    _echt = time.sleep
    time.sleep = _nicht_schlafen
    try:
        fe = fm.Frontend()
    finally:
        time.sleep = _echt
    fe._last_input_time = NOW[0] - 10.0
    if page == 1:
        fe.page = 1
        fe.cat_i = 0
        fe.nav_path = []
        _, node, _ = fe.cats[0]
        node["folders"] = {}
        node["items"] = [
            (t, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
            for i, t in enumerate(titles or TITLES)]
        node.pop("_display_items_cache", None)
        fe.item_i = 0
        fe.scroll = 0
    else:
        fe.page = 0
        fe.cat_i = 0
        fe.cat_scroll = 0
    return fe
