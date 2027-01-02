# -*- coding: utf-8 -*-
"""Zweites Bild fuer die Roehre - Teil des Testprojekts, nicht von Dragend.

IDEE: Dragend zeichnet wie immer sein Bild fuer HDMI. Daneben laeuft eine
abgespaltene Kopie des Programms, der Zwilling, auf dem zweiten Prozessorkern.
Er hat einen kleinen Bildschirm (320x240) und bekommt nach jedem Schritt den
Stand geschickt. Damit zeichnet er DIESELBE Seite im Roehren-Layout und legt
sie in den Speicher, den die eigene menu.rbf auf den analogen Ausgang gibt.
Was er veraendert, sieht das Original nie.

WAS ER ZEICHNET, je nachdem, was Dragend gerade tut:
  haupt    Haupt- und Spieleseite (samt eigenem Schnee)
  blatt    eine Seite, die nur aus einer Methode und ihren Angaben besteht
           (Town, Meldungen, Fortschritt): dieselbe Methode, dieselben Angaben
  seite    andere Seiten: dieselbe Methode von vorn, danach bekommt sie bei
           jedem Schritt Auswahl und Rollstand des Originals eingesetzt
  lauf     Bewegtes (Zeitreise, Ziehung): die Kopie fuehrt es selbst auf
  vorlage  eine Seite der Vorfuehrung: sie kann sich selbst zeichnen
  spiegel  ein fremdes Programm hat HDMI (Anleitung, Skript): verkleinert
  grob     geht nichts davon: das HDMI-Bild verkleinert

Hat sich mehr geaendert als die Auswahl (Einstellung umgelegt, Favorit
gesetzt, Liste neu eingelesen), wird er durch einen frischen ersetzt.

An Dragend selbst wird nichts geaendert: dieses Modul haengt sich nur beim
Start in die Ausgabe, in das Warten auf eine Taste und in das Warten auf
fremde Programme.

DIE KOPIE DARF NICHTS ANRICHTEN: keine Dateien schreiben (ausser Miniaturen),
keine Programme starten, kein Netz, keine Tasten.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import array
import ctypes
import fcntl
import gc
import marshal
import mmap
import os
import select
import signal
import struct
import sys
import threading
import time
import zlib

ADRESSE = 0x23800000        # steht so in der eigenen menu.rbf
BREITE, HOEHE = 640, 240    # was sie dort liest
CRT_B, CRT_H = 320, 240     # worin Dragend zeichnet
GROESSE = BREITE * HOEHE * 4

FLAGGE = "/tmp/dragend_crt"         # sagt dem Hauptprogramm: Bild ist da
LOG = "/tmp/dragend_zwei.log"
AN = "/media/fat/dragend_osd/crt_an"     # nur wer es will
LIB = os.environ.get("DRAGEND_ZWEI_LIB") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "libzwei.so")
THUMBS = "/media/fat/frontend/thumb_cache"
STARTBILD = THUMBS + "/roehre_start.bin"

RUHE = 0.02         # so lange muss es still sein (nur Kopien, nicht Zwilling)
SPAETESTENS = 0.25  # beim Blaettern trotzdem ab und zu
TAKT_ANIM = 1.0     # nur Laufschrift, Uhr oder Equalizer: selten
RICHTUNGEN = ("up", "down", "left", "right")
SEITE_JETZT = ("page", "nav_path", "cat_i", "attract_mode")
MINDESTENS_FREI = 60    # MB Arbeitsspeicher, sonst faellt ein Bild aus
FRIST = 8           # Sekunden, dann beendet sich eine Kopie von selbst

_echt = {}
ERLAUBT = set()     # einzelne Dateien, die eine Kopie doch schreiben darf


class Gesperrt(BaseException):
    """Die Kopie wollte etwas tun, das sie nicht darf."""


def protokoll(text):
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            return
        with _echt.get("open", open)(LOG, "a") as f:
            f.write("%s %s\n" % (time.strftime("%H:%M:%S"), text))
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Der kleine Bildschirm
# ---------------------------------------------------------------------------
def schirm_bauen(klasse, vorlage=None, b=CRT_B, h=CRT_H):
    """Ein Framebuffer-Objekt ohne Geraet, nur Arbeitsspeicher."""
    fb = klasse.__new__(klasse)
    fb.width, fb.height, fb.bpp = b, h, 32
    fb.stride = b * 4
    fb.size = fb.stride * h
    fb.fd = -1
    fb._mem_fd = None
    fb.mm = bytearray(fb.size)
    fb.buf = bytearray(fb.size)
    fb._rowcache = {}
    fb._formcache = {}
    fb._kartenvorlagen = {}
    fb._kartenvorlagen_bytes = 0
    fb._rectcache = {}
    fb._glyphcache = {}
    fb._textcache = {}
    fb._textcache_order = []
    fb._text_einmal = set()
    fb._TEXTCACHE_LIMIT = 2000
    fb._textcache_hits = fb._textcache_misses = fb._textcache_evictions = 0
    fb._vsync_supported = False
    fb.full_redraw_gen = 0
    fb.flip_gen = 0
    fb.flip_event = threading.Event()
    fb.fbdev = "crt"
    fb.fbname = "crt"
    # was spaetere Fassungen im Konstruktor dazulegen, von der Vorlage
    if vorlage is not None:
        for k, v in vorlage.__dict__.items():
            if k not in fb.__dict__ and isinstance(
                    v, (int, float, str, bool, type(None))):
                fb.__dict__[k] = v
    return fb


def verdoppeln(roh):
    """320 Punkte je Zeile auf 640: jeder Punkt zweimal nebeneinander."""
    p = array.array("I", bytes(roh))
    z = array.array("I", bytes(len(roh) * 2))
    z[0::2] = p
    z[1::2] = p
    return z.tobytes()


def verkleinern(pix, w, h, art=None):
    """Das HDMI-Bild auf 640x240, gemittelt - fuer Seiten ohne eigenes
    Roehrenbild."""
    if art is not None:
        try:
            z = art._verkleinern_flaechenmittel(pix, w, h, BREITE, HOEHE)
            if z is not None and len(z) == GROESSE:
                return bytes(z)
        except Exception:                                # noqa: BLE001
            pass
    p = array.array("I", bytes(pix))
    z = array.array("I", bytes(GROESSE))
    for y in range(HOEHE):
        ab = (y * h // HOEHE) * w
        z[y * BREITE:(y + 1) * BREITE] = array.array(
            "I", [p[ab + x * w // BREITE] for x in range(BREITE)])
    return z.tobytes()


# ---------------------------------------------------------------------------
# In der Kopie: alles sperren, was nach aussen wirkt
# ---------------------------------------------------------------------------
def _pfad_frei(pfad):
    try:
        p = os.path.abspath(os.fspath(pfad))
    except TypeError:
        return False
    if isinstance(p, bytes):
        p = os.fsdecode(p)
    return p.startswith(THUMBS + "/") or p.startswith("/tmp/dragend_zwei") \
        or p == "/dev/null" or p in ERLAUBT


def freier_speicher(pfad="/proc/meminfo"):
    """Verfuegbarer Arbeitsspeicher in MB, oder None."""
    try:
        with open(pfad) as f:
            for z in f:
                if z.startswith("MemAvailable:"):
                    return int(z.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def im_menue(pfad="/tmp/CORENAME"):
    """Laeuft gerade der Menuekern? Nur dann gehoert der Speicher uns."""
    try:
        with open(pfad, "rb") as f:
            return f.read().strip(b"\x00 \r\n\t") == b"MENU"
    except OSError:
        return False


def _sperren(streng):
    """streng: ein Versuch bricht ab. Sonst wird er still uebergangen."""
    import builtins
    import io
    import socket
    import subprocess

    def nein(*a, **k):
        raise Gesperrt("gesperrt")

    def nichts(*a, **k):
        return None

    echt_open = builtins.open

    def offen(datei, mode="r", *a, **k):
        if isinstance(datei, int) or not set(mode) & set("wax+") \
                or _pfad_frei(datei):
            return echt_open(datei, mode, *a, **k)
        # das eigene Protokoll von Dragend stoert nicht, hilft hier aber nicht
        if not streng or str(datei).endswith(".log"):
            return io.BytesIO() if "b" in mode else io.StringIO()
        raise Gesperrt("schreiben: %s" % datei)

    builtins.open = offen
    for name in ("replace", "rename", "remove", "unlink", "rmdir", "mkdir",
                 "makedirs", "link", "symlink", "utime", "chmod", "truncate"):
        echt = getattr(os, name, None)
        if echt is None:
            continue

        def huelle(*a, _echt_f=echt, _n=name, **k):
            if a and _pfad_frei(a[0]):
                return _echt_f(*a, **k)
            if streng:
                raise Gesperrt(_n)
            return None
        setattr(os, name, huelle)

    _echt.setdefault("kill", os.kill)
    _echt.setdefault("fork", os.fork)
    os.system = nein if streng else (lambda *a: 1)
    os.kill = nichts
    os.fork = nein

    class KeinProzess(object):
        def __init__(self, *a, **k):
            if streng:
                raise Gesperrt("Programm starten")
            raise OSError("in der Kopie gesperrt")
    subprocess.Popen = KeinProzess

    def kein_netz(*a, **k):
        if streng:
            raise Gesperrt("Netz")
        raise OSError("in der Kopie gesperrt")
    socket.socket = kein_netz
    socket.create_connection = kein_netz
    socket.getaddrinfo = kein_netz
    # Faeden gibt es in der Kopie nicht, neue sollen auch keine entstehen
    threading.Thread.start = nichts
    threading.Thread.join = nichts


def _rohre_kappen(behalten=None):
    """Rohre, Sockets und Eingabegeraete zeigen in der Kopie ins Leere. Sie
    gehoeren dem Original, ein einziges Byte daraus waere zu viel."""
    try:
        null = os.open("/dev/null", os.O_RDWR)
    except OSError:
        return
    try:
        nummern = [int(n) for n in os.listdir("/proc/self/fd") if n.isdigit()]
    except OSError:
        nummern = range(3, 256)
    for fd in nummern:
        if fd == null or fd < 0 or fd == behalten:
            continue
        try:
            ziel = os.readlink("/proc/self/fd/%d" % fd)
        except OSError:
            continue
        if ziel.startswith(("pipe:", "socket:", "anon_inode:", "/dev/input",
                            "/dev/uinput", "/dev/hidraw", "/dev/tty",
                            "/dev/MiSTer_cmd")) or fd <= 2:
            try:
                os.dup2(null, fd)
            except OSError:
                pass


_SPERREN = (type(threading.Lock()), type(threading.RLock()),
            threading.Condition)


def _frische_sperren(dinge):
    """Hielt ein Faden beim Abspalten gerade eine Sperre, gaebe sie in der
    Kopie nie jemand frei. Also neue."""
    for d in dinge:
        try:
            inhalt = vars(d)
        except TypeError:
            continue
        for k, v in list(inhalt.items()):
            if not isinstance(v, _SPERREN):
                continue
            try:
                if isinstance(v, threading.Condition):
                    neu = threading.Condition()
                elif isinstance(v, _SPERREN[1]):
                    neu = threading.RLock()
                else:
                    neu = threading.Lock()
                setattr(d, k, neu)
            except (AttributeError, TypeError):
                pass


# ---------------------------------------------------------------------------
class Fertig(BaseException):
    pass


KLEIN = (int, float, str, bool, type(None), tuple)
EINFACH = (int, float, str, bool, bytes, type(None), tuple, frozenset)
KISTEN = (list, dict, set)

# Zeichnet nur ein Stueck der Haupt- oder Spieleseite nach: sagt nichts
# darueber, welche Seite zu sehen ist
TEIL = ("marquee_tick", "_schnee_tick", "_schnee_weg", "_schnee_vor_flip",
        "_schnee_offen_aufloesen", "_draw_dynamic_cats", "_draw_dynamic_items",
        "_draw_dynamic_track_marquee", "_kopfzeilen_auffrischen",
        "_position_auffrischen", "_vorzeichnen")
# Methoden, die mit ihren Angaben eine ganze Seite malen und sonst nichts
# tun. Der Zwilling ruft sie mit denselben Angaben fuer die Roehre.
BLATT = ("_textseite", "_town_seite", "_town_tafel_zeichnen",
         "_town_fenster_zeichnen", "_town_reiter_zeichnen",
         "_town_meinungen_zeichnen",
         "_quiz_zeichnen", "_zm_schirm", "_zm_rad_zeichnen",
         "_menue_kacheln_zeichnen", "_erfolge_raster_zeichnen",
         "_kultboy_schirm", "_draw_laufwerk_warten", "_draw_arcade_einlesen",
         "_draw_scan_progress", "_draw_prewarm_progress",
         "_wertung_leiste_zeichnen", "_monatsheft_zeichnen",
         "_wertungskasten_zeichnen", "computer_check_bildschirm",
         "ra_profil_bildschirm")
# Davon brauchen diese Dinge, die erst kurz davor geladen wurden
BLATT_FRISCH = ("_zm_rad_zeichnen", "_quiz_zeichnen", "_monatsheft_zeichnen",
                "_wertungskasten_zeichnen", "_wertung_leiste_zeichnen")
# Bewegte Bilder: die Kopie fuehrt sie selbst noch einmal auf
LAUF = ("_zm_effekt", "_zufallszock_ziehung_zeigen",
        "_show_max_level_boot_effect", "_show_theme_unlock_flourish",
        "ladebild_zeigen", "_draw_default_boot_icon", "play_boot_animation")
# Bringen das Bild der Haupt- oder Spieleseite, ohne draw() zu heissen
WIE_HAUPT = ("draw", "back_to_frontend")
ZOCK = "draw_zufallszock_screen"
# Die Vorfuehrung (Test 23): ihre Seiten malt nicht Dragends Frontend, sondern
# fe/vorfuehrung.py, und statt der Hand drueckt ein Drehbuch die Tasten
VORF = "_vorfuehrung_zeigen"
VORF_DAUER = 8.0        # so lange steht eine Seite, wenn es niemand sagt
# Nur diese Werte bekommt die Seite eingesetzt, der Rest haengt am Bildschirm
NUR_WERTE = {ZOCK: ("sel",)}

GROB_NACH = 3.0         # Arbeitet Dragend so lange an einer Seite, die wir
                        # nicht kennen: lieber das kleine HDMI-Bild als nichts
BLATT_TAKT = 0.12
BLITZ_WEG = 0.30        # vom weissen Blitz der Zeitreise ins Dunkle
TICK = 1.0 / 30         # Schnee, Laufschrift, Schimmer auf der Roehre
RUHE_NACH = 0.2         # so lange nach dem letzten Schritt: alles abgleichen
COVER_NACH = 0.12       # und so lange, bis er sich fehlende Cover selbst holt
TIPPEN = 0.16                   # so lange Ruhe, bevor abgespalten wird
VORRAT_NACH = 0.8       # danach rechnet ein Helfer die naechsten Cover vor
VORRAT_VOR, VORRAT_ZURUECK = 120, 40
ROHR = 1 << 20

# Der Stand, an dem man sieht, dass nur geblaettert wurde
NUR_BLAETTERN = ("page", "nav_path", "attract_mode", "confirm_quit",
                 "confirm_update", "_prominent_message", "_popup_message")
# Was am Bildschirm haengt oder was der Zwilling selbst weiterzaehlt, behaelt
# er. Der Rest dieser Liste findet sich beim Zeichnen (eigene_merken).
EIGEN = ("scroll", "cat_scroll", "items_visible", "cats_visible", "view",
         "mq_off", "mq_pause", "track_mq_off", "track_mq_pause",
         "_mq_tick_next", "_track_tick_next", "_pulse_tick_next",
         "_eq_tick_next", "_force_full_redraw", "_kopfzeilen_letzte")
EIGEN_ANFANG = ("_schnee", "_perf", "_pg", "_vl_", "_zeilen_spur",
                "_haus", "_panel_stand", "_artbox", "_flip", "_wander",
                "_status_links", "_kat_spur", "_latenz", "_leerlauf")
# und das gehoert nie ihm allein, auch wenn draw() es anfasst
GEMEINSAM = ("page", "item_i", "cat_i", "nav_path", "attract_mode",
             "confirm_quit", "confirm_update", "_prominent_message",
             "_prominent_message_until", "_popup_message",
             "_popup_message_until", "_track_mq_name", "_weihnacht_an",
             "_last_input_time")

# Hier merkt sich Dragend ganze Spielelisten (Test 17). Beim Abspalten hat der
# Zwilling sie schon, danach rechnet er sie sich selbst aus. Geschickt wurden
# sie trotzdem: im Attract-Modus ueber 2 und 5 MB, und solange wartete HDMI.
MERKER = ("_filter_cache", "_anzeige_cache", "_attract_filter_merk",
          "_attract_spielpool_merk")

# Zeichen im gemeinsamen Speicher (status)
Z_BILDER, Z_SCHLUSS, Z_BLATT = 0, 8, 9        # Blatt: 1 da, 2 ging nicht
Z_EILIG = 10                    # so viele eilige Cover hat der Helfer fertig
Z_GEZAEHLT = 11                 # einer hat den Ordner schon durchgezaehlt
Z_BEREIT = 12                   # 4 Byte: Nummer des Helfers, der von selbst
                                # endet, wenn der Zwilling endet
ERST_ZEIT = 0.12                # so lange darf der erste Aufbau Bilder lesen


class NichtMitnehmen(object):
    """Grosse Bildpuffer des Originals beim Abspalten auslassen.

    Eine Abspaltung teilt sich allen Speicher mit dem Original. Beschreibt
    das Original danach eine Seite, muss der Kernel sie erst kopieren - bei
    einem HDMI-Puffer von 8 MB sind das 2000 Seiten, und genau die ersten
    Tastendruecke danach zahlen dafuer. Die Kopie braucht die HDMI-Bilder
    nie, also bekommt sie sie nicht (MADV_DONTFORK).

    Gleich nach dem Abspalten wird alles wieder freigegeben. In der Zeit
    dazwischen haelt self.dinge jedes Stueck fest, damit niemand den Speicher
    neu vergibt; die Kopie haelt sie fuer immer fest und fasst sie nie an."""
    SEITE = 4096
    MIN = 128 * 1024
    NICHT, DOCH = 10, 11            # MADV_DONTFORK, MADV_DOFORK

    def __init__(self):
        self.dinge, self.stuecke = [], []
        try:
            f = ctypes.PyDLL(None, use_errno=True).madvise
            f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
            f.restype = ctypes.c_int
            self.madvise = f
        except (OSError, AttributeError):
            self.madvise = None

    def _lage(self, d):
        if isinstance(d, bytearray):
            return ctypes.addressof(ctypes.c_char.from_buffer(d))
        return id(d) + sys.getsizeof(b"") - 1

    def sammeln(self, fb, art):
        gesehen, raus = set(), []

        def dazu(d):
            if isinstance(d, (bytes, bytearray)) and len(d) >= self.MIN \
                    and id(d) not in gesehen:
                gesehen.add(id(d))
                raus.append(d)
        for d in list(fb.__dict__.values()):
            dazu(d)
        if art is not None:
            # Unverkleinerte Originale braucht die Kopie vielleicht selbst
            for o in list(getattr(art, "cache", {}).values()):
                if o:
                    gesehen.add(id(o[2]))
            for o in list(getattr(art, "scaled", {}).values()):
                if o:
                    dazu(o[2])
        return raus

    def davor(self, fb, art):
        if self.madvise is None:
            return
        self.dinge = self.sammeln(fb, art)
        for d in self.dinge:
            a = self._lage(d)
            ab = (a + self.SEITE - 1) // self.SEITE * self.SEITE
            n = (a + len(d)) // self.SEITE * self.SEITE - ab
            if n >= self.MIN // 2 and self.madvise(ab, n, self.NICHT) == 0:
                self.stuecke.append((ab, n))

    def danach(self):
        """Im Original."""
        for ab, n in self.stuecke:
            self.madvise(ab, n, self.DOCH)
        self.stuecke, self.dinge = [], []

    def in_der_kopie(self, art):
        """Die fertigen HDMI-Cover aus der Reichweite nehmen."""
        if self.stuecke and art is not None:
            art.scaled = {}
            art.scaled_order = []
            art.scaled_bytes = 0


class Zweitbild(object):
    blende = None                   # Test 22: weich ins naechste Bild
    gleiten = None                  # Test 24: der Rahmen gleitet (Zwilling)

    def __init__(self, klasse_fb, klasse_eingabe, speicher=None,
                 uhr=time.monotonic):
        self.fbk = klasse_fb
        self.ink = klasse_eingabe
        self.uhr = uhr
        self.speicher = speicher        # mmap auf die Adresse oben
        self.fe = None
        self.welt = {}
        # id(Code) -> (Name der Dragend-Methode, Code). Test 21: der Code
        # selbst war der Schluessel, und Python rechnet dafuer jedes Mal eine
        # Pruefsumme ueber die ganze Methode. Bei run() waren das am MiSTer
        # 6,3 ms, in jedem Schritt.
        self.namen = {}
        self.crt = None
        self.haupt = threading.get_ident()
        self.pid = os.getpid()
        self.kind = None                # eine Kopie fuer ein einzelnes Bild
        self.kind_seit = 0.0
        self.kind_name = ("", "")
        self.kind_frist = FRIST + 4     # so lange darf sie hoechstens leben
        self.vf = None                  # Seite der Vorfuehrung, die gerade steht
        self.vf_malt = False            # und sie wird gerade gezeichnet
        self.dirty = None               # seit wann es etwas Neues gibt
        self.letzter_flip = 0.0
        self.letzter_start = -100.0
        self.letztes_warten = uhr()
        self.letzte_runde = 0.0
        self.tasten = (-9.0, -9.0)      # die letzten beiden, mit Uhrzeit
        self.wartet_seit = None
        self.vorgelassen = 0
        self.schon_bedient = False      # vorher steht das Startbild da
        self.sig = None
        self.sig_neu = False
        self.grob_namen = set()         # (Name, Stelle): Kopie kann es nicht
        self.einzeln = set()            # (Name, Stelle): nur Bild fuer Bild
        self.status = mmap.mmap(-1, 4096)
        self.bilder = 0
        self.zeiten = []
        self.in_kopie = False
        self.aus = False
        self.menue = im_menue
        # was zuletzt gezeichnet wurde: "haupt", "blatt" oder "seite"
        self.gemalt = None
        self.blatt = None               # (Name, Angaben) dazu
        self.blatt_roh = None
        self.blatt_neu = False
        self.blatt_offen = False        # er hat noch nicht geantwortet
        self.blatt_aus = set()
        self.profil_rahmen = None
        self.laeuft = None              # gerade laufende Bewegung (Rahmen-Id)
        self.spiegelt = False           # ein fremdes Programm hat HDMI
        self.zw_pid = None              # der Zwilling
        self.zw_art = None              # haupt (auch Blaetter), seite, lauf,
        self.zw_marke = None            # spiegel - und wozu genau er gehoert
        self.zw_rohr = None
        self.zw_seit = 0.0
        self.zw_kenn = None             # Stand, zu dem er passt
        self.zw_stand = {}              # was er zuletzt geschickt bekam
        self.zw_werte = {}
        self.zw_tot = 0
        self.zw_neu = True              # beim naechsten Mal einen frischen
        self.zw_zahl = 0
        self.gesendet = 0.0
        self.aktion = None              # letzte Taste und der Stand davor
        self.gedrueckt = True           # seit dem letzten Bild
        self.kosten = []                # was uns das je Schritt kostet
        self.zu_gross = 0               # so oft war etwas zu gross
        self.bewegt = False             # in der Kopie: jedes Bild zeigen
        self.k_code = None
        self.auslassen = NichtMitnehmen()
        self.kurz_hdmi = None
        self.m_hdmi, self.m_roehre = [], []
        self.richtung = False           # die letzte Taste war eine Richtung
        self.kurz_seit = None           # nur geblaettert, Abgleich steht aus
        self.alt = None                 # in der Kopie: was die Roehre zeigt
        self.eigen = set()
        self.flocken = None             # Schnee: x, y, b, h, Farbe ...
        self.schnee = None
        self.lib = None
        try:
            lib = ctypes.CDLL(LIB)
            lib.zwei_zeigen.argtypes = [ctypes.c_void_p] * 3 + [
                ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
            lib.zwei_zeigen.restype = ctypes.c_int
            self.lib = lib
        except (OSError, AttributeError) as e:
            protokoll("libzwei.so fehlt (%s), es geht langsamer" % e)
        # Test 16: 640 echte Punkte und Cover im Voraus (roehre_fein.py)
        self.halb = self.kann_halb = False      # zwei_fein() benutzen
        self.fein = self.voraus = None  # nur im Zwilling
        self.quelle = None
        self.cover = None               # Miniaturen fuer die Roehre
        self.hd_kaesten, self.hd_fuer = [], None
        try:
            import roehre_fein
            self.rf = roehre_fein
            if self.lib is not None:
                f = self.lib.zwei_fein
                f.argtypes = self.lib.zwei_zeigen.argtypes + [
                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
                f.restype = ctypes.c_int
                self.kann_halb = True
                self.halb = not os.path.exists(roehre_fein.AUS)
        except Exception as e:                           # noqa: BLE001
            self.rf = getattr(self, "rf", None)
            protokoll("Feines Bild geht nicht: %r" % e)

    # -- Haken -------------------------------------------------------------
    def einhaengen(self):
        z = self

        def huelle(name):
            echt = getattr(z.fbk, name)

            def neu(fb, *a, **k):
                r = echt(fb, *a, **k)
                if z.in_kopie:
                    if z.bewegt:
                        z.bewegtes_bild()
                else:
                    z.gemeldet(fb, name == "flip")
                return r
            neu.__name__ = name
            neu.__doc__ = echt.__doc__
            setattr(z.fbk, name, neu)
        for n in ("flip", "flip_rows", "flip_rechtecke"):
            if hasattr(self.fbk, n):
                huelle(n)

        echt_lesen = self.ink.read_action
        self.echt_lesen = echt_lesen

        def read_action(inp, timeout=None):
            if z.in_kopie:
                return z.kopie_wartet(sys._getframe(1), timeout)
            if threading.get_ident() != z.haupt or z.aus or z.spiegelt:
                return echt_lesen(inp, timeout=timeout)
            ende = None if timeout is None else z.uhr() + timeout
            while True:
                # Wartet schon ein Tastendruck, geht der vor - die Roehre
                # bekommt ihr Bild beim naechsten Mal, spaetestens nach
                # einer halben Sekunde
                if z.fe is not None and z.uhr() - z.letzte_runde < 0.5:
                    a = echt_lesen(inp, timeout=0)
                    if a is not None:
                        z.letztes_warten = z.uhr()
                        z.vorgelassen += 1
                        return z.taste(a)
                z.letzte_runde = z.uhr()
                warte = z.runde(sys._getframe(1))
                if warte is None:
                    rest = None if ende is None else max(0.0, ende - z.uhr())
                    return z.taste(echt_lesen(inp, timeout=rest))
                if ende is not None:
                    rest = max(0.0, ende - z.uhr())
                    if rest <= warte:
                        return z.taste(echt_lesen(inp, timeout=rest))
                a = echt_lesen(inp, timeout=warte)
                if a is not None:
                    return z.taste(a)
        self.ink.read_action = read_action

        # Laeuft ein Spiel, soll der Zwilling keinen Speicher halten
        if hasattr(self.ink, "wait_game_exit"):
            echt_spiel = self.ink.wait_game_exit

            def wait_game_exit(inp, *a, **k):
                if z.in_kopie:
                    return echt_spiel(inp, *a, **k)
                z.zwilling_weg()
                try:
                    return echt_spiel(inp, *a, **k)
                finally:
                    # Das Spiel zaehlt nicht als "arbeitet schon lange":
                    # sonst kaeme danach kurz das verkleinerte HDMI-Bild
                    z.letztes_warten = z.uhr()
                    z.gemalt = z.laeuft = None
            self.ink.wait_game_exit = wait_game_exit

        # Texteingabe und Tasten-Assistent lesen die Tastatur direkt
        def direkt(name):
            echt = getattr(z.ink, name)

            def neu(inp, *a, **k):
                if z.in_kopie:
                    raise RuntimeError("wartet auf %s" % name)
                if threading.get_ident() == z.haupt and not z.aus \
                        and not z.spiegelt:
                    z.vor_direkt()
                return echt(inp, *a, **k)
            setattr(z.ink, name, neu)
        for n in ("read_text_key", "read_raw_key"):
            if hasattr(self.ink, n):
                direkt(n)

    def fe_gefunden(self, fe):
        """Dragends Frontend zeichnet zum ersten Mal."""
        self.fe = fe
        # Dragends eigene Namen (Texte, Farben)
        self.welt = type(fe).draw.__globals__
        for klasse in reversed(type(fe).__mro__):
            for name, f in vars(klasse).items():
                code = getattr(f, "__code__", None)
                if code is not None:
                    self.namen[id(code)] = name, code
        try:
            import miniaturen_zwei
            self.cover = miniaturen_zwei.RoehrenVorrat(self, protokoll)
            self.cover.einhaengen(type(fe))
        except Exception as e:                           # noqa: BLE001
            protokoll("Miniaturen fuer die Roehre: %r" % e)
        # Beim Blaettern bekommt der Zwilling den Schritt, BEVOR Dragend
        # HDMI zeichnet: dann laufen beide nebeneinander
        for name in ("_draw_navigate_items", "_draw_navigate_cats", "draw"):
            if hasattr(type(fe), name):
                self.vorher_kurz(type(fe), name)
        # Anleitung, Skripte: ein fremdes Programm malt auf HDMI
        echt = getattr(type(fe), "_warten_auf", None)
        if echt is not None:
            z = self

            def _warten_auf(selbst, *a, **k):
                if z.in_kopie or z.aus or threading.get_ident() != z.haupt:
                    return echt(selbst, *a, **k)
                z.spiegel_an()
                try:
                    return echt(selbst, *a, **k)
                finally:
                    z.spiegel_aus()
            type(fe)._warten_auf = _warten_auf

        # Test 23: die Vorfuehrung zeichnet ihre Seiten selbst
        vorf = getattr(type(fe), VORF, None)
        if vorf is not None:
            def _vorfuehrung_zeigen(selbst, *a, **k):
                try:
                    self.vorfuehrung_einhaengen()
                except Exception as e:                   # noqa: BLE001
                    protokoll("Vorfuehrung auf der Roehre: %r" % e)
                try:
                    return vorf(selbst, *a, **k)
                finally:
                    self.vf = None
            _vorfuehrung_zeigen.__doc__ = vorf.__doc__
            setattr(type(fe), VORF, _vorfuehrung_zeigen)

    def vorfuehrung_einhaengen(self):
        """Mitlesen, welche Seite sie zeichnet und welche Tasten sie sich
        selbst drueckt. Einmal je Start genuegt."""
        import fe.demo as D
        import fe.vorfuehrung as V
        z = self
        if getattr(V.Seite, "_dosd", False):
            return
        echt = V.Seite.zeichnen

        def zeichnen(seite, fe, fm, scroll=0, auto=True, hinweis=None):
            if z.in_kopie or z.aus:
                return echt(seite, fe, fm, scroll, auto, hinweis)
            st = sys._getframe(1).f_locals.get("st")
            z.vf = vf = {"seite": seite, "fm": fm, "scroll": scroll,
                         "auto": auto, "hinweis": hinweis, "rest": 0,
                         "dauer": getattr(st, "dauer", None) or VORF_DAUER}
            z.gedrueckt = z.vf_malt = True
            try:
                vf["rest"] = echt(seite, fe, fm, scroll, auto, hinweis)
            finally:
                z.vf_malt = False
            return vf["rest"]
        V.Seite.zeichnen = zeichnen
        V.Seite._dosd = True

        def hand(klasse):
            lesen = klasse.read_action

            def read_action(h, timeout=None):
                a = lesen(h, timeout=timeout)
                return a if z.in_kopie or a is None else z.taste(a)
            klasse.read_action = read_action
        for klasse in (D._Hand, V.Ablauf):
            if "read_action" in vars(klasse):
                hand(klasse)

    def vorfuehrung_malen(self):
        """In der Kopie: dieselbe Seite im Aufbau der Roehre. Dort passt
        weniger darauf. Rollt HDMI, dann rollt sie im Verhaeltnis mit, steht
        HDMI still, rollt sie allein."""
        vf, fe = self.vf, self.fe
        seite, fm = vf["seite"], vf["fm"]

        def malen(scroll):
            n = seite.zeichnen(fe, fm, scroll, vf["auto"], vf["hinweis"])
            self.zeigen()
            return n
        rest = vf["rest"]
        if rest:
            # erst nachsehen, wie weit sie hier rollen kann
            n = seite.zeichnen(fe, fm, 0, vf["auto"], vf["hinweis"])
            malen((min(vf["scroll"], rest) * n + rest // 2) // rest)
            return
        n = malen(0)
        if not n:
            return
        signal.alarm(int(vf["dauer"]) + FRIST)
        time.sleep(vf["dauer"] / 3.0)
        for i in range(1, n + 1):
            malen(i)
            time.sleep(vf["dauer"] / 2.0 / n)

    def vorher_kurz(self, klasse, name):
        z, echt = self, getattr(klasse, name)

        def neu(selbst, *a, **k):
            if z.richtung and not z.in_kopie:
                z.kurz()
            return echt(selbst, *a, **k)
        neu.__name__, neu.__doc__ = name, echt.__doc__
        setattr(klasse, name, neu)

    def kurz(self):
        """Nur ein Schritt in der Liste: zwei Zahlen genuegen."""
        if self.zw_art != "haupt" or self.zw_neu or self.aktion is not None \
                or self.gemalt == "blatt" or self.aus or self.spiegelt \
                or threading.get_ident() != self.haupt:
            return
        d, alt = self.fe.__dict__, self.zw_stand
        i, c = d.get("item_i"), d.get("cat_i")
        if i == alt.get("item_i") and c == alt.get("cat_i"):
            return
        for k in NUR_BLAETTERN:
            if d.get(k) != alt.get(k):
                return
        if self.zw_kennung() != self.zw_kenn:
            return
        t = self.uhr()
        if self.schicken(("k", True, {"item_i": i, "cat_i": c}, t)):
            self.kurz_seit = self.gesendet = self.kurz_hdmi = t
            self.kosten_merken(t)

    @staticmethod
    def messen(liste, text, dauer):
        """Mittelwert aus je 100 Schritten ins Protokoll."""
        liste.append(dauer * 1000)
        if len(liste) >= 100:
            liste.sort()
            protokoll("%s: Mitte %.0f ms, 90 von 100 unter %.0f, laengstes %.0f"
                      % (text, liste[50], liste[90], liste[-1]))
            del liste[:]

    def name_von(self, f):
        """Welche Methode von Dragend laeuft in diesem Rahmen?"""
        return self.namen.get(id(f.f_code), (None,))[0]

    def wer(self, f):
        """Welche Methode von Dragend hat das gezeichnet?
        (art, Name, Rahmen) - art None: nur ein Stueck."""
        innen, vorf = None, None
        while f is not None:
            name = self.name_von(f)
            if name == VORF:
                vorf = f
            if name is not None:
                if name in TEIL:
                    return None, name, f
                if name in WIE_HAUPT:
                    return "haupt", name, f
                if name in LAUF:
                    return "lauf", name, f
                if innen is None:
                    innen = (name, f)
                if name == "run":
                    break
            f = f.f_back
        if innen is None:
            return None, "", None
        if vorf is not None and not self.vf_malt and (
                innen[0] == VORF or innen[0].startswith("_draw_navigate_")):
            # Sie blaettert mit den Messfunktionen des Bench durch die echte
            # Haupt- und Spieleseite. Niemand drueckt dabei eine Taste.
            self.gedrueckt = True
            return "haupt", "draw", vorf
        return ("blatt" if innen[0] in BLATT else "seite",) + innen

    def gemeldet(self, fb, voll):
        """Nach jeder Ausgabe auf HDMI."""
        if fb is self.crt or self.aus or threading.get_ident() != self.haupt \
                or os.getpid() != self.pid or self.spiegelt:
            return
        rahmen = sys._getframe(2)
        if self.fe is None:
            f = rahmen
            while f is not None:
                s = f.f_locals.get("self")
                if s is not None and getattr(s, "fb", None) is fb:
                    self.fe_gefunden(s)
                    break
                f = f.f_back
            if self.fe is None:
                return
        art, name, f = self.wer(rahmen)
        if self.vf is not None and name != VORF:
            # die Vorfuehrung zeigt wieder das echte Dragend
            self.vf = None
            if self.kind is not None:
                self.abbrechen()
        if art is None and f is not None and self.fe.__dict__.get(
                "_track_mq_name") == self.zw_stand.get("_track_mq_name"):
            return                      # so etwas bewegt der Zwilling selbst
        t = self.uhr()
        self.letzter_flip = t
        if self.kurz_hdmi is not None:
            self.messen(self.m_hdmi, "Blaettern: HDMI fertig nach",
                        t - self.kurz_hdmi)
            self.kurz_hdmi = None
        if self.dirty is None:
            self.dirty = t
        if voll:
            self.sig_neu = True
        if art == "lauf":
            if self.laeuft != id(f) or f.f_trace is not nichts_verfolgen:
                # Zeichen an diesem Aufruf: die Nummer allein vergibt Python
                # nach dem Ende gleich wieder. Wirkt sonst nirgends, verfolgt
                # wird nur nach sys.settrace().
                f.f_trace = nichts_verfolgen
                self.lauf_start(t, name, f)
            return
        self.laeuft = None
        if art is None:
            return
        self.gemalt = art
        if art == "blatt":
            self.blatt_merken(name, f)
            if self.gemalt == "blatt" and self.blatt_neu \
                    and t - self.gesendet >= BLATT_TAKT:
                self.blatt_senden(t)
            return
        self.blatt_offen = False
        # Dragend arbeitet, ohne auf eine Taste zu warten (Meldung "wird
        # eingelesen", Laden)
        if t - self.letztes_warten < 0.4 and name != "back_to_frontend":
            return
        if art == "haupt":
            if self.zw_pid is not None and self.zw_art == "haupt":
                if t - self.gesendet > 0.3:
                    self.schicken(("s", True, self.stand(), None))
                    self.gesendet = t
            elif self.zw_tot < 3 and t - self.gesendet > 0.3 \
                    and getattr(self.fe, "cats", None):
                self.zwilling_start(t, "haupt")     # nach einem Spiel
        elif self.schon_bedient and self.vf is None \
                and t - self.letztes_warten > GROB_NACH \
                and t - self.letzter_start > 1.0:
            self.ernten()
            if self.kind is None:
                self.zwilling_weg()
                self.abspalten("grob", None, "")

    def vor_direkt(self):
        t = self.uhr()
        self.letztes_warten = t
        self.ernten()
        if self.fe is None or self.dirty is None:
            return
        if self.gemalt == "blatt":
            if self.blatt_neu:
                self.blatt_senden(t)
        elif self.gemalt == "haupt":
            self.zwilling_runde(t)
        else:
            if self.kind is not None:
                self.abbrechen()
            self.zwilling_weg()
            self.abspalten("grob", None, "")

    # -- Entscheiden ---------------------------------------------------------
    def taste(self, a):
        """Merkt sich die Taste. Was sie bewirkt hat, sieht runde()."""
        if self.laeuft is not None:
            return a                    # ueberspringt nur die Bewegung
        if a is not None:
            self.tasten = (self.tasten[1], self.uhr())
            self.gedrueckt = True
            self.richtung = a in RICHTUNGEN
        if a is not None and a not in RICHTUNGEN and self.aktion is None \
                and self.fe is not None:
            self.aktion = self.wo()
        return a

    def tippt(self, t):
        """Wird gerade schnell getippt? Dann wartet das Abspalten auf die
        erste Luecke: es haelt Dragend am Geraet 30 bis 140 ms an, und so
        lange kaeme keine Taste durch. Rueckgabe: noch zu warten."""
        davor, letzte = self.tasten
        if letzte - davor > 0.35 or t - letzte >= TIPPEN:
            self.wartet_seit = None
            return 0.0
        if self.wartet_seit is None:
            self.wartet_seit = t
        elif t - self.wartet_seit > 1.0:
            self.wartet_seit = None     # ewig soll die Roehre nicht stehen
            return 0.0
        return max(0.01, TIPPEN - (t - letzte))

    def wo(self):
        d = self.fe.__dict__
        return tuple(repr(d.get(k)) for k in SEITE_JETZT)

    def signatur(self):
        fe = self.fe
        if fe is None:
            return None
        d = fe.__dict__
        return tuple(repr(d.get(k)) for k in (
            "page", "cat_i", "item_i", "nav_path", "confirm_quit",
            "confirm_update", "attract_mode", "_prominent_message",
            "confirm_choice", "_confirm_choice", "_attract_i"))

    def ernten(self):
        if self.kind is None:
            return
        try:
            pid, st = os.waitpid(self.kind, os.WNOHANG)
        except OSError:
            pid, st = self.kind, 0
        if pid == 0:
            if self.uhr() - self.kind_seit > self.kind_frist:
                self.abbrechen()
            return
        code = os.WEXITSTATUS(st) if os.WIFEXITED(st) else 100 + (st & 127)
        art, stelle = self.kind_name
        dauer = (self.uhr() - self.kind_seit) * 1000
        if code == 0:
            self.bilder += 1
            self.zeiten.append(dauer)
            if self.bilder in (1, 5, 20, 50) or self.bilder % 100 == 0:
                z = sorted(self.zeiten[-100:])
                protokoll("Einzelbild %d (%s %s): %.0f ms, Mitte %.0f ms"
                          % (self.bilder, art, stelle, dauer, z[len(z) // 2]))
                del self.zeiten[:-100]
        else:
            protokoll("Kopie fuer %s %s endete mit %d nach %.0f ms"
                      % (art, stelle, code, dauer))
            if art == "vorlage" and not self.status[Z_BILDER]:
                stelle = (art, stelle[0])       # geht nicht: verkleinert
            if (art == "seite" or stelle[0] == art) \
                    and stelle not in self.grob_namen:
                self.grob_namen.add(stelle)
                self.dirty = self.dirty or self.uhr()
                self.sig_neu = True
        self.kind = None

    def abbrechen(self):
        try:
            os.kill(self.kind, signal.SIGKILL)
            os.waitpid(self.kind, 0)
        except OSError:
            pass
        self.kind = None

    def runde(self, rahmen):
        """Vor jedem Warten auf eine Taste. Rueckgabe: Sekunden bis zum
        naechsten Blick oder None, wenn nichts ansteht."""
        t = self.uhr()
        self.letztes_warten = t
        self.schon_bedient = self.schon_bedient or self.gemalt is not None
        if self.in_bewegung(rahmen):
            return None                 # fragt nur nach "ueberspringen"
        if self.laeuft is not None:
            self.laeuft = None
        self.ernten()
        if self.fe is None:
            return None
        if self.dirty is None and not self.offen() and not self.blatt_offen:
            return None if self.kind is None else 0.1

        sig = self.signatur()
        if sig != self.sig:
            self.sig = sig
            self.sig_neu = True
        if self.gemalt == "blatt" and self.blatt is not None \
                and self.blatt[0] not in self.blatt_aus:
            return self.blatt_runde(t)
        if self.gemalt == "haupt" and self.zw_tot < 3:
            # Haupt- oder Spieleseite steht da, egal wer gerade wartet
            return self.zwilling_runde(t)
        art, r, name = self.welcher_weg(rahmen)
        if art == "haupt":
            if self.gemalt == "blatt":
                art = "grob"            # dieses Blatt kann er nicht
            elif self.zw_tot < 3:
                return self.zwilling_runde(t)
        stelle = (name, r.f_lasti if r is not None else 0)
        if name == VORF:
            art = "vorlage" if self.vf is not None \
                and ("vorlage", name) not in self.grob_namen else "grob"
        if art == "seite" and stelle in self.grob_namen:
            art = "grob"
        if art == "seite" and stelle not in self.einzeln:
            return self.seiten_runde(t, r, name, stelle)
        return self.einzel_runde(t, art, r, stelle)

    def in_bewegung(self, f):
        """Wartet da gerade eine Bewegung (auch ueber eine kleine
        Hilfsfunktion wie beim Ladebildschirm)?"""
        for _ in range(6):
            if f is None:
                return False
            if self.name_von(f) in LAUF:
                return True
            f = f.f_back
        return False

    def offen(self):
        """Steht vom Zwilling noch eine Antwort aus?"""
        return (self.zw_pid is not None and self.zw_art == "seite"
                and self.status[Z_BILDER] == 0)

    def einzel_runde(self, t, art, r, stelle):
        """Der alte Weg: fuer jedes Bild eine Kopie."""
        self.zwilling_weg()
        seit = t - self.letzter_start
        if not self.gedrueckt:
            # die Seite zeichnet von allein neu (Uhr, Fortschritt): das hat
            # Zeit, jede Kopie bremst HDMI ein wenig
            self.sig_neu = False
        if self.kind is not None:
            # hat sie ihr erstes Bild schon gezeigt und gibt es Neues, muss
            # sie nicht noch Cover nachladen
            if self.sig_neu and self.status[Z_BILDER] >= 1 \
                    and seit >= SPAETESTENS:
                self.abbrechen()
            else:
                return 0.03
        if self.sig_neu:
            if t - self.letzter_flip < RUHE and seit < SPAETESTENS:
                return max(0.01, RUHE - (t - self.letzter_flip))
        elif seit < TAKT_ANIM:
            return TAKT_ANIM - seit
        self.abspalten(art, r, stelle)
        return 0.02

    def welcher_weg(self, rahmen):
        f = rahmen
        if f is not None and f.f_code.co_name == "next_action":
            f = f.f_back
        if f is None or f.f_code.co_name == "run":
            return "haupt", None, ""
        # die Seite, die gerade wartet: eine Methode von Frontend
        while f is not None and f.f_locals.get("self") is not self.fe:
            f = f.f_back
        if f is None or f.f_code.co_name == "run":
            return "haupt", None, ""
        name = f.f_code.co_name
        if not hasattr(self.fe, name):
            return "grob", f, name
        return "seite", f, name

    # -- Der Zwilling, vom Original aus ----------------------------------------
    def zw_kennung(self):
        """Dinge, die er nicht geschickt bekommt. Aendern sie sich, ist er
        veraltet."""
        fe, haupt = self.fe, sys.modules.get("__main__")
        return (id(getattr(fe, "cats", None)),
                getattr(fe.fb, "hintergrund_kennung", None),
                getattr(haupt, "C_BG", None), getattr(haupt, "C_ACCENT", None),
                getattr(haupt, "OVERSCAN_X", None),
                getattr(haupt, "OVERSCAN_Y", None))

    def stand(self):
        """Alle einfachen Werte des Frontends, die sich seit dem letzten
        Schicken geaendert haben."""
        alt, neu = self.zw_stand, {}
        fehlt = alt
        for k, v in self.fe.__dict__.items():
            if type(v) in KLEIN and k not in EIGEN \
                    and not k.startswith(EIGEN_ANFANG):
                if k in MERKER and v is not None:
                    alt.pop(k, None)    # ein "verworfen" danach geht hin
                    continue
                a = alt.get(k, fehlt)
                if a is not v and (a is fehlt or type(a) is not type(v)
                                   or a != v):
                    neu[k] = v
        # der Pfad in die Ordner ist eine Liste
        pfad = getattr(self.fe, "nav_path", None)
        if isinstance(pfad, list) and alt.get("nav_path", fehlt) != pfad:
            neu["nav_path"] = list(pfad)
        # "2 online" und die Post holt ein Faden des Originals
        town = getattr(self.fe, "town", None)
        zahlen = (getattr(town, "online_andere", None),
                  getattr(town, "post_neu", None))
        if alt.get("_zwei_town") != zahlen:
            neu["_zwei_town"] = zahlen
        return neu

    def lebt(self, t):
        """Ist der Zwilling noch da? Sonst aufraeumen und den Grund merken."""
        if self.zw_pid is None:
            return False
        try:
            pid, st = os.waitpid(self.zw_pid, os.WNOHANG)
        except OSError:
            pid, st = self.zw_pid, -1
        if not pid:
            return True
        art, marke = self.zw_art, self.zw_marke
        if art == "haupt":
            self.zw_tot += 1
        protokoll("Zwilling (%s) endete (%s) nach %.1f s"
                  % (art, st, t - self.zw_seit))
        if art == "seite":
            # nie ein Bild: das kann er nicht. Sonst: kein Mitlaufen moeglich
            (self.einzeln if self.status[Z_BILDER] else
             self.grob_namen).add(marke[1])
            self.sig_neu = self.gedrueckt = True
            self.dirty = self.dirty or t
        self.zwilling_zu()
        return False

    def aktion_auswerten(self):
        if self.aktion is not None:
            # Eine andere Taste als eine Richtung. Hat sie nur geblaettert,
            # reicht der Stand - sonst hat sie etwas umgestellt.
            if self.aktion == self.wo():
                self.zw_neu = True
            self.aktion = None
            self.sig_neu = True

    def zwilling_runde(self, t):
        """Haupt- und Spieleseite."""
        if self.cover is not None and t - self.tasten[1] > 5.0:
            self.cover.fortsetzen(self.fe)
        if self.kind is not None:
            # eine Kopie von der Seite davor: ihr Bild kaeme zu spaet
            self.abbrechen()
        self.lebt(t)
        self.aktion_auswerten()
        if self.zw_art != "haupt" or self.zw_kennung() != self.zw_kenn:
            self.zw_neu = True
        if self.zw_pid is None or self.zw_neu:
            rest = self.tippt(t)
            if rest:
                return rest
            self.zwilling_start(t, "haupt")
            return TAKT_ANIM
        if self.kurz_seit is not None:
            # es wird geblaettert: abgleichen, wenn Ruhe ist
            if t - self.kurz_seit < RUHE_NACH:
                return RUHE_NACH - (t - self.kurz_seit)
            self.kurz_seit = None
            self.sig_neu = self.gedrueckt = True
        eilig = self.sig_neu and self.gedrueckt
        takt = 0.0 if eilig else 0.25 if self.sig_neu else TAKT_ANIM
        if eilig and self.richtung and all(
                self.fe.__dict__.get(k) == self.zw_stand.get(k)
                for k in NUR_BLAETTERN):
            takt = RUHE_NACH            # am Ende der Liste weitergedrueckt
        if t - self.gesendet < takt:
            return takt - (t - self.gesendet)
        neu = self.stand()
        self.erledigt(t)
        if neu or eilig:
            self.schicken(("s", eilig, neu, None))
        return None

    def erledigt(self, t):
        self.gedrueckt = False
        self.dirty = None
        self.sig_neu = False
        self.gesendet = t

    def kosten_merken(self, t):
        k = self.kosten
        k.append((self.uhr() - t) * 1000)
        if len(k) == 200:
            k.sort()
            protokoll("Schritt schicken kostet HDMI: Mitte %.1f ms, laengstes "
                      "%.1f, Tasten vorgelassen %d"
                      % (k[100], k[-1], self.vorgelassen))
            del k[:]

    def groesstes(self, nachricht):
        """Fuers Protokoll: welcher Wert ist so gross? Nachsehen dauert
        selbst, deshalb nur die ersten Male."""
        self.zu_gross += 1
        if self.zu_gross > 3:
            return ""
        namen = []
        for teil in nachricht[1:]:
            if not isinstance(teil, dict):
                continue
            for k, v in teil.items():
                try:
                    namen.append((len(marshal.dumps(v)), str(k)))
                except ValueError:
                    pass
        return ", davon %s %d" % max(namen)[::-1] if namen else ""

    def schicken(self, nachricht):
        """-> True, wenn er es bekommen hat."""
        if self.zw_rohr is None:
            return False
        if self.richtung:               # siehe miniaturen_zwei.innehalten()
            struct.pack_into("<d", self.status, 24, time.monotonic())
        try:
            roh = marshal.dumps(nachricht)
        except ValueError:
            art, a, neu, b = nachricht
            gut = {}
            for k, v in neu.items():
                try:
                    marshal.dumps(v)
                    gut[k] = v
                except ValueError:
                    pass
            try:
                roh = marshal.dumps((art, a, gut, b))
            except ValueError as e:
                protokoll("Schicken ging nicht (%s)" % e)
                self.zw_neu = True
                return False
        try:
            if len(roh) > ROHR // 2:
                raise OSError("zu gross: %d%s" % (
                    len(roh), self.groesstes(nachricht)))
            paket = struct.pack("<I", len(roh)) + roh
            if os.write(self.zw_rohr, paket) != len(paket):
                # halbe Nachricht: der Zwilling ist damit verloren
                self.zwilling_weg()
                raise OSError("Rohr voll")
        except OSError as e:
            # beim naechsten Mal ein frischer
            protokoll("Schicken ging nicht (%s)" % e)
            self.zw_neu = True
            self.dirty = self.uhr()
            return False
        self.zw_stand.update(nachricht[2])
        return True

    # -- Ein Blatt: Methode und Angaben genuegen --------------------------------
    def blatt_merken(self, name, f):
        code, loc = f.f_code, f.f_locals
        args = [loc.get(n) for n in code.co_varnames[
            1:code.co_argcount + code.co_kwonlyargcount]]
        if name == "ra_profil_bildschirm" and args[0] is None \
                and self.profil_rahmen != id(f):
            # er holt es gerade noch
            self.profil_rahmen = id(f)
            name, args = "_textseite", [
                loc.get("titel") or "",
                [(self.welt["t"]("ra_showcase_loading"),
                  self.welt["C_DIM"])], ""]
        elif name == "ra_profil_bildschirm":
            args = [args[0], False]
        try:
            roh = marshal.dumps((name, args))
        except ValueError:
            if name not in self.blatt_aus:
                protokoll("Blatt %s laesst sich nicht schicken" % name)
                self.blatt_aus.add(name)
        if name in self.blatt_aus:
            self.gemalt = "seite"
            return
        if roh != self.blatt_roh or self.blatt is None:
            self.blatt_roh = roh
            self.blatt = (name, args)
            self.blatt_neu = True

    def blatt_senden(self, t):
        name, args = self.blatt
        if self.kind is not None:
            self.abbrechen()
        self.lebt(t)
        if self.zw_art != "haupt" or self.zw_kennung() != self.zw_kenn or (
                name in BLATT_FRISCH and self.zw_marke != name):
            self.zw_neu = True
        self.blatt_neu = False
        self.status[Z_BLATT] = 0
        self.sig = None                 # die Seite danach ist sicher neu
        if self.zw_pid is None or self.zw_neu:
            self.zwilling_start(t, "haupt", name, blatt=(name, args))
        else:
            self.schicken(("b", (name, args), self.stand(), None))
        # danach wieder die Hauptseite: dort kann sich alles geaendert haben
        self.erledigt(t)
        self.blatt_offen = self.zw_pid is not None

    def blatt_runde(self, t):
        if self.blatt_offen and not self.status[Z_BLATT] and self.lebt(t) \
                and t - self.gesendet < FRIST:
            if not self.blatt_neu:
                return 0.1              # noch keine Antwort
        elif self.blatt_offen and self.status[Z_BLATT] != 1 \
                and self.menue():
            # Ihm fehlt dafuer etwas: ab jetzt das kleine HDMI-Bild
            self.blatt_offen = False
            self.blatt_aus.add(self.blatt[0])
            self.gemalt = "seite"
            self.dirty = t
            self.sig_neu = self.gedrueckt = True
            return 0.0
        else:
            self.blatt_offen = False
        if self.blatt_neu:
            if t - self.gesendet < BLATT_TAKT:
                return BLATT_TAKT - (t - self.gesendet)
            self.blatt_senden(t)
            return 0.1
        self.dirty = None
        self.sig_neu = self.gedrueckt = False
        return None

    # -- Andere Seiten: der Zwilling laeuft im Gleichschritt mit ----------------
    def werte_von(self, f, namen):
        """Der Stand der wartenden Seite. -> {Name: (Wert, Vergleich)}"""
        loc, raus = f.f_locals, {}
        for n in namen:
            if n not in loc:
                continue
            v = loc[n]
            if isinstance(v, EINFACH):
                raus[n] = (v, v)
            elif isinstance(v, KISTEN):
                if len(v) > 3000:
                    raus[n] = (v, (id(v), len(v)))
                    continue
                try:
                    raus[n] = (v, marshal.dumps(v))
                except ValueError:
                    raus[n] = (v, (id(v), len(v)))
            else:
                raus[n] = (None, id(v))
        return raus

    def seiten_runde(self, t, f, name, stelle):
        if self.kind is not None:
            self.abbrechen()
        marke = (id(f), stelle)
        war = self.zw_marke
        self.lebt(t)
        if stelle in self.grob_namen or stelle in self.einzeln:
            return 0.0                  # eben gemerkt: anders weiter
        if self.zw_art == "lauf_seite" and war is not None \
                and war[0] == id(f):
            # die Bewegung ist vorbei, ab jetzt laeuft er mit
            self.zw_art, self.zw_marke = "seite", marke
            self.status[Z_SCHLUSS] = 1
            self.zw_neu, self.aktion = False, None
            self.gedrueckt = self.sig_neu = True
        self.aktion_auswerten()
        if self.zw_pid is None or self.zw_art != "seite" \
                or self.zw_marke != marke or self.zw_neu:
            rest = self.tippt(t)
            if rest:
                return rest
            self.zwilling_start(t, "seite", marke, rahmen=f)
            return 0.1
        if self.dirty is None:
            return 0.1 if self.offen() else None
        eilig = self.gedrueckt
        if not eilig and t - self.gesendet < TAKT_ANIM:
            return TAKT_ANIM - (t - self.gesendet)
        alt, jetzt = self.zw_werte, self.werte_von(f, self.zw_namen)
        werte = {}
        for n, (v, vgl) in jetzt.items():
            if n in alt and type(alt[n]) is type(vgl) and alt[n] == vgl:
                continue
            if isinstance(v, KISTEN) and not isinstance(vgl, bytes) \
                    or v is None and vgl is not None:
                self.zw_neu = True      # nicht zu schicken: frisch abspalten
                return 0.0
            werte[n] = v
        neu = self.stand()
        self.erledigt(t)
        if (neu or werte or eilig) and self.schicken(("s", eilig, neu, werte)):
            self.zw_werte = {n: x[1] for n, x in jetzt.items()}
        self.kosten_merken(t)
        return 0.1 if self.offen() else None

    # -- Bewegung: die Kopie fuehrt sie selbst auf ------------------------------
    def lauf_start(self, t, name, f):
        self.laeuft = id(f)
        self.aktion = None
        if self.kind is not None:
            self.abbrechen()
        if name == "_zufallszock_ziehung_zeigen":
            # Hier haengt alles an der Seite darum herum
            g = f.f_back
            if g is None or self.name_von(g) != ZOCK:
                return
            self.zwilling_start(t, "lauf_seite", (id(g), None), rahmen=g)
        else:
            self.zwilling_start(t, "lauf", (id(f), None), rahmen=f)
        self.zw_neu = self.zw_art != "lauf_seite"

    # -- Ein fremdes Programm malt auf HDMI --------------------------------------
    def spiegel_an(self):
        if self.fe is None or self.spiegelt:
            return
        if self.kind is not None:
            self.abbrechen()
        self.zwilling_start(self.uhr(), "spiegel")
        self.spiegelt = True

    def spiegel_aus(self):
        if self.spiegelt:
            self.spiegelt = False
            self.zwilling_weg()
            self.zw_neu = True
            self.dirty = self.uhr()
            self.sig_neu = self.gedrueckt = True

    # -- Abspalten des Zwillings ------------------------------------------------
    def zwilling_start(self, t, art, marke=None, rahmen=None, blatt=None):
        self.zwilling_weg()
        self.erledigt(t)
        self.kurz_seit = None
        self.blatt_offen = False
        if not self.menue():
            return
        frei = freier_speicher()
        if frei is not None and frei < MINDESTENS_FREI:
            protokoll("nur %d MB frei, kein Zwilling" % frei)
            return
        self.zw_neu = False
        self.zw_kenn = self.zw_kennung()
        self.zw_stand = {}
        self.zw_stand = self.stand()
        self.zw_werte, self.zw_namen = {}, ()
        if rahmen is not None and art in ("seite", "lauf_seite"):
            code = rahmen.f_code
            fest = code.co_varnames[:code.co_argcount + code.co_kwonlyargcount]
            stelle = rahmen.f_lasti
            namen = NUR_WERTE.get(code.co_name) or schleifen_namen(code, stelle)
            self.zw_namen = [n for n in namen if n not in fest]
            self.zw_werte = {n: x[1] for n, x in self.werte_von(
                rahmen, self.zw_namen).items()}
        self.schirm_pflegen()
        self.status[Z_BILDER] = self.status[Z_SCHLUSS] = 0
        self.status[Z_BLATT] = 0
        try:
            lesen, schreiben = os.pipe()
            fcntl.fcntl(schreiben, fcntl.F_SETFL, os.O_NONBLOCK)
            try:
                fcntl.fcntl(schreiben, 1031, ROHR)      # F_SETPIPE_SZ
            except OSError:
                pass
            if art != "spiegel":
                self.auslassen.davor(self.fe.fb, self.art_objekt())
            pid = os.fork()
        except (OSError, MemoryError) as e:
            self.auslassen.danach()
            protokoll("Zwilling ging nicht: %s" % e)
            self.aus = True
            return
        if pid == 0:
            code = 1
            try:
                os.close(schreiben)
                self.auslassen.in_der_kopie(self.art_objekt())
                self.rohr = lesen
                self.zwilling_kind(art, rahmen, blatt)
                code = 0
            except BaseException as e:                   # noqa: BLE001
                import traceback
                protokoll("Zwilling (%s %s): %s" % (
                    art, rahmen.f_code.co_name if rahmen is not None else "",
                    "braucht %s" % e if isinstance(e, Gesperrt)
                    else traceback.format_exc()))
                code = 3
            finally:
                os._exit(code)
        self.auslassen.danach()
        os.close(lesen)
        self.zw_pid, self.zw_rohr, self.zw_seit = pid, schreiben, t
        self.zw_art, self.zw_marke = art, marke
        self.zw_zahl += 1
        if self.zw_zahl <= 5 or self.zw_zahl % 20 == 0:
            protokoll("Zwilling %d (%s): Abspalten %.1f ms, %s MB frei"
                      % (self.zw_zahl, art, (self.uhr() - t) * 1000, frei))

    @staticmethod
    def art_objekt():
        return getattr(sys.modules.get("fe.art"), "ART", None)

    def zwilling_zu(self):
        if self.zw_rohr is not None:
            try:
                os.close(self.zw_rohr)
            except OSError:
                pass
        self.zw_pid = self.zw_rohr = self.zw_art = self.zw_marke = None

    def zwilling_weg(self):
        if self.zw_pid is None:
            return
        try:
            os.kill(self.zw_pid, signal.SIGKILL)
            os.waitpid(self.zw_pid, 0)
        except OSError:
            pass
        self.zwilling_zu()

    # -- Der Zwilling selbst -----------------------------------------------------
    def zwilling_kind(self, art, rahmen, blatt):
        self.in_kopie = True
        if art == "spiegel":
            return self.spiegel_leben()
        art_modul = self.einrichten(art in ("seite", "lauf_seite"),
                                    behalten=self.rohr)
        gc.freeze()
        gc.enable()
        if art == "haupt":
            return self.zwilling_leben(art_modul, blatt)
        self.fe._play_ducked_sfx = lambda *a, **k: None
        if art == "lauf":
            return self.lauf_leben(rahmen)
        self.seite_leben(rahmen, art == "lauf_seite")

    def zwilling_leben(self, art_modul, blatt):
        fe, rohr = self.fe, self.rohr
        self.art = getattr(art_modul, "ART", None)
        zeiten, gemeldet, bilder = [], 0, 0
        offen = len(getattr(art_modul, "_schreib_queue", ()) or ())
        self.tick_kosten = 0.0
        self.tick_alle = 1          # nur jeden wievielten Takt
        self.tick_nr = 0
        # den Musiktitel kennt nur das Original
        fe._sync_track_marquee = lambda *a, **k: None
        # und ob ein Netz da ist
        fe._network_connected = lambda: fe.__dict__.get("_net_status")
        self.abgeben_einbauen(art_modul)
        if self.rf is not None and self.art is not None \
                and self.quelle is not None:
            self.voraus = self.rf.Voraus(self, art_modul)
            self.quellen = self.rf.Quellen(fe, self.uhr)
            if self.halb:
                self.fein = self.rf.Fein(self, art_modul, self.quelle,
                                         CRT_B, CRT_H)
                self.fein.einbauen(fe, self.art)
        gl = None
        try:
            import gleiten
            gl = self.gleiten = gleiten.Gleiten(self, fe, self.uhr)
        except Exception as e:                           # noqa: BLE001
            protokoll("Gleiten geht nicht: %r" % e)
        auftrag = ("b", blatt, {}) if blatt is not None else ("s", True, {})
        seit = self.uhr()
        cover_ab = None             # wann der Durchgang mit Covern faellig ist
        geblaettert = False         # die Seite steht schon, nur ohne Cover
        vorrat_ab = None
        naechster = 0.0
        minute = -1
        bl = self.blende
        while True:
            if auftrag is not None:
                signal.alarm(FRIST)
                if self.helfer_fuer is not None:
                    # "fehlt auf der Karte" stimmt vielleicht nicht mehr
                    getattr(art_modul, "_thumb_fehlt", set()).clear()
                art, blatt, werte = auftrag
                auftrag = None
                if gl is not None:
                    gl.fertig()
                if bl is not None:
                    bl.auftrag()
                    if art == "b" or art != "k" and not geblaettert:
                        # das Malen dauert, solange nichts halb stehen lassen
                        bl.fertig(self.menue())
                if art != "k" and self.quellen is not None:
                    self.quellen.leeren()
                if art == "b":
                    geblaettert, cover_ab = False, None
                    try:
                        self.blatt_malen(fe, *blatt)
                        self.status[Z_BLATT] = 1
                        self.zeigen(weich=True)
                    except Exception:                    # noqa: BLE001
                        import traceback
                        protokoll("Blatt %s: %s" % (blatt[0],
                                                    traceback.format_exc()))
                        self.status[Z_BLATT] = 2
                elif art == "k" and not self.nach_blatt:
                    if gl is not None:
                        gl.vor()
                    self.schritt(fe, werte)
                    if gl is not None:
                        gl.nach()
                    self.zeigen(weich=True)
                    if self.schritt_seit is not None:
                        self.messen(self.m_roehre,
                                    "Blaettern: Roehre fertig nach",
                                    self.uhr() - self.schritt_seit)
                    geblaettert = True
                    cover_ab = self.uhr() + COVER_NACH
                else:
                    if art == "k":
                        fe.__dict__.update(werte)
                    # Nach dem Blaettern steht die Seite schon da, sonst erst
                    # schnell ohne die Cover, die noch zu laden waeren
                    if not geblaettert:
                        self.voll(fe, 0.0)
                    geblaettert, cover_ab = False, 0.0
                self.nach_blatt = art == "b"
                self.stand_nr += 1
                minute = time.localtime().tm_min
                zeiten.append((self.uhr() - seit) * 1000)
                bilder += 1
                if bilder in (10, 50, 200) or bilder % 1000 == 0:
                    z = sorted(zeiten[-100:])
                    protokoll("Zwilling: Bild %d, zuletzt %.0f ms, Mitte %.0f, "
                              "laengstes %.0f" % (bilder, zeiten[-1],
                                                  z[len(z) // 2], z[-1]))
                del zeiten[:-100]
                signal.alarm(0)
            t = self.uhr()
            bewegt = not self.nach_blatt and self.bewegt_gemerkt(fe)
            q = self.schlange(art_modul, offen)
            if q:
                # eine neue kleine Miniatur fuers naechste Mal ablegen,
                # am besten bevor der Schnee wieder einsetzt
                warten = 0.1
            elif bewegt and cover_ab is None:
                warten = max(0.0, naechster - t)
            else:
                # Test 15: solange die Cover anstehen, bewegt sich unten
                # nichts. Bis dahin stand hier trotzdem der Takt der
                # Bewegung, laengst abgelaufen: der Zwilling drehte sich
                # beim Blaettern ohne Pause im Kreis und nahm HDMI Zeit weg.
                warten = 5.0
            if cover_ab is not None:
                warten = min(warten, max(0.0, cover_ab - t))
            elif vorrat_ab is not None:     # kommt erst nach den Covern dran
                warten = min(warten, max(0.0, vorrat_ab - t))
            if self.eilig and not self.nach_blatt:
                warten = min(warten, 0.05)
            # In jeder Pause ein Cover von der Karte holen, erst die
            # naechsten, dann die sichtbaren feiner
            nebenher = None
            if warten > 0 and not self.nach_blatt and not q:
                if self.voraus is not None and self.voraus.offen(fe):
                    nebenher = self.voraus
                elif self.fein is not None and cover_ab is None \
                        and self.fein.offen():
                    nebenher = self.fein
                if nebenher is not None:
                    warten = 0
            # Solange die Roehre blendet, nichts anfangen, was lange dauern
            # kann: danach muss das Bild rechtzeitig an seinen Platz
            blendet = bl.rest() if bl is not None else None
            gleitet = gl.rest() if gl is not None else None
            if gleitet is not None:
                warten = gleitet
            elif blendet is not None:
                warten = blendet
                if bewegt and cover_ab is None:
                    warten = min(warten, max(0.0, naechster - t))
            if select.select([rohr], [], [], warten)[0]:
                seit = self.uhr()
                self.helfer_ruhe(True)
                auftrag = self.empfangen(rohr, fe)
                if auftrag is None:
                    self.helfer_weg()
                    return
                continue
            if gleitet is not None:
                signal.alarm(FRIST)
                feld = gl.weiter()
                if feld is not None:
                    self.zeigen()
                    if blendet is not None:
                        bl.mitnehmen(feld)
                if blendet is not None:
                    bl.weiter(self.menue())
                signal.alarm(0)
                continue
            if blendet is not None:
                if not bl.weiter(self.menue()) and bewegt \
                        and cover_ab is None and self.uhr() >= naechster:
                    naechster = self.takt(fe, naechster)
                continue
            if nebenher is not None:
                signal.alarm(FRIST)
                if nebenher is self.voraus:
                    nebenher.weiter()
                elif nebenher.weiter(self.alt):
                    self.zeigen()
                signal.alarm(0)
                continue
            t = self.uhr()
            if cover_ab is None and self.eilig and not self.nach_blatt \
                    and self.eilig_weiter():
                cover_ab = 0.0
            if cover_ab is not None:
                if t >= cover_ab:
                    geblaettert, cover_ab = False, None
                    signal.alarm(FRIST * 3)
                    getattr(art_modul, "_thumb_fehlt", set()).clear()
                    ganz = self.voll(fe, 100.0)
                    self.stand_nr += 1
                    d = (self.uhr() - t) * 1000
                    if d > 400 and gemeldet < 20:
                        gemeldet += 1
                        protokoll("Zwilling: Cover brauchte %.0f ms" % d)
                    signal.alarm(0)
                    naechster = self.uhr()
                    vorrat_ab = naechster + VORRAT_NACH
                    if ganz and self.fehlende_holen(fe, art_modul):
                        cover_ab = 0.0          # er muss doch selbst ran
                continue
            if vorrat_ab is not None and t >= vorrat_ab:
                vorrat_ab = None
                self.vorrat(fe, art_modul)
                continue
            if q:
                self.ablegen(art_modul, q.pop())
                continue
            if self.nach_blatt:
                continue
            if time.localtime().tm_min != minute:
                minute = time.localtime().tm_min    # die Uhr oben
                cover_ab = 0.0
                continue
            if bewegt and t >= naechster:
                naechster = self.takt(fe, naechster)

    def takt(self, fe, naechster):
        signal.alarm(FRIST)
        self.ticken(fe)
        signal.alarm(0)
        # im festen Takt bleiben, nach einer Pause nicht aufholen
        return max(naechster + TICK * self.tick_alle, self.uhr())

    nach_blatt = False              # es steht gerade ein Blatt da
    stand_nr = 0                    # zaehlt mit jedem Auftrag und jeder Seite
    quellen = None
    bewegt_m = None                 # (stand_nr, wann, Antwort)

    def bewegt_gemerkt(self, fe):
        """bewegt_sich(), aber nicht in jeder Runde neu (Test 21). Was sich
        ohne Auftrag aendern kann, steht spaetestens nach einer Sekunde da."""
        t, m = self.uhr(), self.bewegt_m
        if m is None or m[0] != self.stand_nr or not 0 <= t - m[1] < 1.0:
            m = self.bewegt_m = self.stand_nr, t, self.bewegt_sich(fe)
        return m[2]

    # -- Der Helfer des Zwillings: Cover fuer die Roehre im Voraus ------------
    # Fuer HDMI gibt es das in Dragend schon lange, fuer 320x240 fehlten die
    # kleinen Bilder auf der Karte. Der Helfer ist eine Abspaltung mit der
    # niedrigsten Prioritaet, rechnet reihum um die Auswahl herum und legt sie
    # in Dragends Miniaturen-Ordner. Danach ist auch das Blaettern sofort da.
    helfer = None
    helfer_fuer = None
    helfer_ruht = False

    # FEHLENDE COVER (Test 11). Ein Cover, das noch nie auf der Roehre war,
    # muss aus dem grossen Original gerechnet werden: rund eine halbe Sekunde
    # je Bild, im Raster fuer jede Kachel. Das tat der Zwilling selbst, und
    # solange ein Bild gerechnet wird, hoert er nichts. Wer danach die
    # Kategorie wechselte, sah die Roehre um Sekunden nachziehen.
    #
    # Jetzt rechnet auch diese der Helfer, und zwar zuerst. Der Zwilling
    # zeigt die Seite ohne sie, bleibt ansprechbar und setzt jedes ein,
    # sobald es da ist. Kommt vorher eine Taste, steht der Helfer still.
    eilig = ()                  # Auftraege (Pfad, Breite, Hoehe), der Reihe
    eilig_gesehen = 0           # so viele davon stehen schon im Bild
    eilig_wo = None
    fehlt = ()                  # beim letzten Aufbau nicht gezeigt
    selbst = frozenset()        # die schafft der Helfer nicht
    abgeben = False             # nur waehrend voll() mit Covern

    def abgeben_einbauen(self, art_modul):
        art = self.art
        if art is None or not hasattr(art, "get_scaled") \
                or not hasattr(art_modul, "thumb_cache_groesse"):
            return
        self.selbst = set()
        z, passend, holen = self, art.get_scaled, art.get
        kasten = [None]

        def get_scaled(pfad, b, h, *a, **k):
            kasten[0] = (pfad, b, h)
            try:
                return passend(pfad, b, h, *a, **k)
            finally:
                kasten[0] = None

        def get(pfad, *a, **k):
            """Hier kommt nur an, was nicht fertig auf der Karte liegt. Eine
            winzige Datei dort ist Dragends Vermerk "das Original passt so":
            dann gibt es nichts zu rechnen."""
            auftrag = kasten[0]
            if z.abgeben and auftrag is not None and auftrag[0] == pfad \
                    and pfad not in art.cache and auftrag not in z.selbst \
                    and os.path.isfile(pfad) \
                    and not 0 <= art_modul.thumb_cache_groesse(
                        *auftrag) <= 64:
                if auftrag not in z.fehlt:
                    z.fehlt.append(auftrag)
                art._deferred_something = True
                return None
            return holen(pfad, *a, **k)
        art.get_scaled, art.get = get_scaled, get

    def eilig_weiter(self):
        """Hat der Helfer seit dem letzten Bild etwas geliefert?"""
        if self.helfer is None or self.helfer_ruht:
            return False
        try:
            if os.waitpid(self.helfer, os.WNOHANG)[0]:
                self.helfer = None
                return True
        except OSError:
            self.helfer = None
            return True
        n = self.status[Z_EILIG]
        if n == self.eilig_gesehen:
            return False
        self.eilig_gesehen = n
        return True

    def fehlende_holen(self, fe, art_modul):
        """Nach einem Aufbau. True: gleich noch einmal, was fehlt, kann nur
        der Zwilling selbst."""
        fehlt = self.fehlt
        if not fehlt:
            self.eilig = ()
            return False
        wo = self.wo_im_menue(fe)
        if self.eilig_wo == wo:
            # Was er schon hatte und trotzdem fehlt, wird auch nichts mehr
            n = len(self.eilig) if self.helfer is None else self.eilig_gesehen
            verloren = set(self.eilig[:n]).intersection(fehlt)
            if verloren:
                self.selbst.update(verloren)
                return True
            if self.helfer is not None and set(fehlt) <= set(self.eilig[n:]):
                self.helfer_ruhe(False)
                return False
        self.eilig, self.eilig_wo = tuple(fehlt[:250]), wo
        if not self.helfer_start(fe, art_modul, wo):
            self.selbst.update(fehlt)
            self.eilig = ()
            return True
        return False

    def helfer_ruhe(self, an):
        """Anhalten, solange jemand blaettert: er liest grosse Bilder von der
        Karte, und die will HDMI in dem Moment selbst lesen."""
        if self.helfer is None or self.helfer_ruht == an:
            return
        # Test 18: ist er noch nicht soweit, laeuft er bis zum naechsten
        # Schritt weiter. Zu frueh angehalten blieb er fuer immer liegen,
        # wenn der Zwilling inzwischen endete, samt seinem Speicher.
        if an and struct.unpack_from("<I", self.status, Z_BEREIT)[0] \
                != self.helfer:
            return
        self.helfer_ruht = an
        try:
            _echt["kill"](self.helfer, signal.SIGSTOP if an else signal.SIGCONT)
        except OSError:
            pass

    def helfer_weg(self):
        if self.helfer is None:
            return
        try:
            _echt["kill"](self.helfer, signal.SIGKILL)
            os.waitpid(self.helfer, 0)
        except OSError:
            pass
        self.helfer = None

    def vorrat(self, fe, art_modul):
        if self.helfer is not None:
            try:
                if os.waitpid(self.helfer, os.WNOHANG)[0]:
                    self.helfer = None
            except OSError:
                self.helfer = None
        if fe.attract_mode or fe.page not in (0, 1):
            return
        # Steht man noch da, wo er schon arbeitet (oder fertig ist)?
        wo = self.wo_im_menue(fe)
        i = fe.item_i if fe.page == 1 else 0
        if self.helfer_fuer is not None and self.helfer_fuer[0] == wo \
                and abs(self.helfer_fuer[1] - i) < 15:
            self.helfer_ruhe(False)
            return
        self.eilig = ()
        self.helfer_start(fe, art_modul, wo)

    @staticmethod
    def wo_im_menue(fe):
        return (fe.page, fe.cat_i, repr(fe.nav_path),
                repr(getattr(fe, "_anzeige_stand", None)),
                fe.aktuelle_ansicht() if fe.page == 1
                else fe.aktuelle_ansicht_haupt())

    def helfer_start(self, fe, art_modul, wo):
        i = fe.item_i if fe.page == 1 else 0
        self.helfer_weg()
        frei = freier_speicher()
        if frei is not None and frei < MINDESTENS_FREI + 40:
            return False
        self.status[Z_EILIG] = self.eilig_gesehen = 0
        self.helfer_fuer = (wo, i)
        eltern = os.getpid()
        try:
            pid = _echt["fork"]()
        except (OSError, MemoryError):
            self.helfer_fuer = None
            return False
        if pid:
            self.helfer, self.helfer_ruht = pid, False
            return True
        code = 0
        try:
            self.helfer_arbeit(fe, art_modul, eltern)
        except BaseException as e:                       # noqa: BLE001
            protokoll("Cover-Helfer: %r" % e)
            code = 3
        finally:
            os._exit(code)

    def helfer_arbeit(self, fe, art_modul, eltern):
        signal.alarm(0)
        try:
            # Endet der Zwilling, dann auch er - selbst wenn er gerade ruht
            bereit = ctypes.CDLL(None).prctl(1, signal.SIGKILL, 0, 0, 0) == 0
        except (OSError, AttributeError):
            bereit = False
        if os.getppid() != eltern:
            return                      # er war schneller weg
        if bereit:                      # erst jetzt darf man ihn anhalten
            struct.pack_into("<I", self.status, Z_BEREIT, os.getpid())
        art, w = self.art, self.welt
        self.abgeben = False
        art._defer_uncached = False
        if hasattr(art, "abbruch_setzen"):
            art.abbruch_setzen(None)
        q = getattr(art_modul, "_schreib_queue", None)
        if q is not None:
            q.clear()
        for nr, auftrag in enumerate(self.eilig):
            try:
                art.get_scaled(*auftrag)
                while q:
                    self.ablegen(art_modul, q.pop())
            except Exception as e:                       # noqa: BLE001
                protokoll("Cover %s: %r" % (os.path.basename(auftrag[0]), e))
            signal.alarm(0)
            art.ram_leeren()
            self.status[Z_EILIG] = nr + 1
        os.nice(12)
        if not self.status[Z_GEZAEHLT] \
                and getattr(art_modul, "_thumb_cache_anzahl", None) == 0:
            # einmal je Start zaehlen lassen: so greift Dragends Obergrenze
            # auch hier
            self.status[Z_GEZAEHLT] = 1
            art_modul._thumb_cache_anzahl = None
        if self.eilig:
            time.sleep(VORRAT_NACH)
        try:
            self.startbild_bauen(fe, art)
        except Exception as e:                           # noqa: BLE001
            protokoll("Startbild fuer die Roehre: %r" % e)
        if fe.page == 0:
            auftraege = [a for a in fe._kat_logo_eintraege(
                fe.aktuelle_ansicht_haupt()) if not art_modul.thumb_cache_has(*a)]
        else:
            auftraege, sk = [], fe.cats[fe.cat_i][2]
            for geo in fe._ansicht_geometrien(fe.aktuelle_ansicht()):
                auftraege += w["auftraege_und_nachladen"](
                    fe._display_items(), fe.item_i,
                    lambda it, g=geo: fe.cover_pfad_und_kasten(it, sk, g),
                    vorwaerts=getattr(fe, "_last_scroll_dir", 1) >= 0,
                    voraus=VORRAT_VOR, zurueck=VORRAT_ZURUECK)[0]
        t, n = self.uhr(), 0
        for pfad, b, h in auftraege:
            if os.getppid() != eltern:
                return                  # der Zwilling ist weg
            frei = freier_speicher()
            if frei is not None and frei < MINDESTENS_FREI:
                return
            if q is not None:
                q.clear()
            if art.get_scaled(pfad, b, h) is not None:
                n += 1
            while q:
                self.ablegen(art_modul, q.pop())
            art.ram_leeren()        # die grossen Originale nicht sammeln
            time.sleep(0.01)
        if n:
            protokoll("Cover-Helfer: %d Cover vorbereitet, je %.0f ms"
                      % (n, (self.uhr() - t) * 1000 / n))

    def startbild_bauen(self, fe, art):
        """Dragends Bootlogo fuer die Roehre, fertig fuer das naechste
        Einschalten: start() zeigt es sofort."""
        w = self.welt
        datei = None if fe._eigene_bootanimation() else w["boot_logo_datei"]()
        if datei is None:
            if os.path.exists(STARTBILD):
                os.remove(STARTBILD)
            return
        kenn = "%s|%d" % (startwahl(), os.path.getsize(datei))
        if startbild_lesen()[0] == kenn:
            return
        bild = art.get(datei)
        if not bild:
            return
        b, h, pix, x, y = fe._bootlogo_platz(datei, CRT_B, CRT_H, bild)
        self.crt.clear((0, 0, 0))
        fe.blit(x, y, b, h, pix)
        fe._bootlogo_titel(y + h)
        self.crt.flip()
        with open(STARTBILD + ".tmp", "wb") as f:
            f.write(kenn.encode("utf-8") + b"\n" + zlib.compress(
                verdoppeln(self.crt.mm), 6))
        os.replace(STARTBILD + ".tmp", STARTBILD)
        protokoll("Startbild fuer die Roehre angelegt")

    def uebernehmen(self, fe, neu):
        """Den Stand des Originals einsetzen, ohne was am Bildschirm haengt."""
        if "_track_mq_name" in neu:
            fe.track_mq_off, fe.track_mq_pause = 0, 4
        for k, v in neu.items():
            if k == "_zwei_town":
                town = getattr(fe, "town", None)
                if town is not None:
                    town.online_andere, town.post_neu = v
            elif k not in self.eigen or k in GEMEINSAM:
                fe.__dict__[k] = v

    def voll(self, fe, ruhig_seit):
        """Die ganze Seite. ruhig_seit 0: Cover, die erst zu laden waeren,
        auslassen. False: ein Schritt kam dazwischen, es fehlt etwas."""
        vorher = {k: v for k, v in fe.__dict__.items() if type(v) in KLEIN}
        art = self.art
        # kommt beim Laden schon der naechste Schritt, aufhoeren. Der erste
        # Aufbau hoert auch auf, wenn die Karte zu lange braucht: dann steht
        # die Seite, und die uebrigen Bilder kommen im zweiten.
        if hasattr(art, "abbruch_setzen"):
            ende = None if ruhig_seit else self.uhr() + ERST_ZEIT
            art.abbruch_setzen(
                lambda: bool(select.select([self.rohr], [], [], 0)[0])
                or (ende is not None and self.uhr() > ende))
        self.fehlt = []
        self.abgeben = bool(ruhig_seit) and not fe.attract_mode \
            and fe.page in (0, 1)
        self.zwilling_malen(fe, ruhig_seit)
        self.abgeben = False
        ganz = not getattr(art, "_abgebrochen", False)
        if hasattr(art, "abbruch_setzen"):
            art.abbruch_setzen(None)
        for k, v in fe.__dict__.items():
            if type(v) in KLEIN and vorher.get(k, vorher) is not v \
                    and vorher.get(k, vorher) != v:
                self.eigen.add(k)
        self.schneien(fe, 0)
        # Die Cover kommen erst, wenn es still ist: sie duerfen immer weich
        self.zeigen(weich="immer" if ruhig_seit else True)
        return ganz

    def schritt(self, fe, werte):
        """Ein Schritt in der Liste, auf Dragends eigenem leichten Weg - und
        nur wenn der nicht geht, die ganze Seite."""
        self.flocken = None             # wie auf HDMI: Pause beim Blaettern
        alt_i, alt_c = fe.item_i, fe.cat_i
        fe.__dict__.update(werte)
        weit = fe.item_i - alt_i if fe.page == 1 else fe.cat_i - alt_c
        if weit:
            fe._last_scroll_dir = 1 if weit > 0 else -1
        fe._last_input_time = self.uhr()
        if self.art is not None:
            self.art._defer_uncached = True
        if hasattr(fe, "marquee_reset"):
            fe.marquee_reset()
        leicht = getattr(fe, "_draw_navigate_items" if fe.page == 1
                         else "_draw_navigate_cats", None)
        alt = alt_i if fe.page == 1 else alt_c
        if leicht is None or not leicht(alt):
            fe.draw()

    def bewegt_sich(self, fe):
        """Gibt es auf dieser Seite etwas, das von allein laeuft?"""
        if fe.confirm_quit or fe.confirm_update or fe._overlay_active():
            return False
        if getattr(fe, "_weihnacht_an", False):
            return True
        if fe.attract_mode or fe.page not in (0, 1):
            return False
        w = self.welt
        return bool(fe.marquee_needed() or w["pulse_effect_enabled"]() or (
            fe._track_mq_name and (w["eq_effect_enabled"]()
                                   or fe._track_marquee_needs_scroll(24))))

    def ticken(self, fe):
        """Ein Takt von dem, was von allein laeuft - wie in next_action()."""
        t = self.uhr()
        self.tick_nr += 1
        w = self.welt
        try:
            if not fe.attract_mode and not fe._nav_active() \
                    and self.tick_nr % 2:
                nr = self.tick_nr // 2
                if fe.marquee_needed():
                    fe.marquee_tick()
                titel = fe._track_mq_name
                lauf = fe._track_marquee_needs_scroll(24) \
                    and fe._track_marquee_tick(24)
                # der Equalizer 15-, der Schimmer 7mal je Sekunde
                if titel and w["eq_effect_enabled"]() or (
                        nr % 2 and w["pulse_effect_enabled"]()):
                    if fe.page == 0:
                        fe._draw_dynamic_cats()
                    else:
                        fe._draw_dynamic_items()
                if lauf:
                    fe._draw_dynamic_track_marquee()
        except Exception as e:                           # noqa: BLE001
            if not getattr(self, "tick_gemeldet", False):
                self.tick_gemeldet = True
                protokoll("Bewegung auf der Seite: %r" % e)
        self.schneien(fe, self.tick_alle)
        self.zeigen()
        d = self.uhr() - t
        self.tick_kosten = self.tick_kosten * 0.9 + d * 0.1
        # Lieber gleichmaessig 15 Bilder als ungleichmaessig 30
        if self.tick_nr % 30 == 0:
            alle = 1 if self.tick_kosten < 0.022 else \
                2 if self.tick_kosten < 0.045 else 3
            if self.tick_nr in (60, 300, 3000) or alle != self.tick_alle:
                protokoll("Bewegung: %.1f ms je Bild, %d Bilder je Sekunde"
                          % (self.tick_kosten * 1000, 30 // alle))
            self.tick_alle = alle

    def schneien(self, fe, weiter):
        """Dragends Schnee, aber erst beim Zeigen ueber das Bild gelegt:
        das Bild selbst bleibt sauber, und es kostet fast nichts."""
        W = self.welt.get("WEIHNACHT")
        self.flocken = None
        if W is None or not getattr(fe, "_weihnacht_an", False):
            return
        dialog = bool(fe.confirm_quit or fe.confirm_update
                      or fe._overlay_active())
        if not fe._schnee_moeglich(dialog):
            return
        sn = self.schnee
        if sn is None:
            sn = self.schnee = W.Schnee(CRT_B, CRT_H,
                                        self.welt["_skala"](CRT_B, CRT_H))
            self.schnee_teile = [W._flaechen(f) for f in sn.formen]
            self.schnee_farbe = [struct.unpack("<i", self.crt.px(c))[0]
                                 for c in W.SCHNEE_FARBEN]
        for _ in range(weiter):
            sn.schritt(1)
        raus = array.array("i")
        dazu = raus.extend
        for x, y, tiefe, _p, _e, form in sn.flocken:
            xi, yi = int(x), int(y)
            h = len(sn.formen[form])
            if xi < 0 or yi < 0 or xi + h > CRT_B or yi + h > CRT_H:
                continue
            c = self.schnee_farbe[tiefe]
            for dx, dy, w, hh in self.schnee_teile[form]:
                dazu((xi + dx, yi + dy, w, hh, c))
        self.flocken = raus

    @staticmethod
    def schlange(art_modul, offen):
        q = getattr(art_modul, "_schreib_queue", None)
        return q if q is not None and len(q) > offen else None

    @staticmethod
    def ablegen(art_modul, auftrag):
        signal.alarm(FRIST * 3)
        try:
            if auftrag[0] == "bild":
                art_modul._thumb_cache_put(*auftrag[1:])
            else:
                art_modul._thumb_cache_put_marke(*auftrag[1:4])
        except Exception:                                # noqa: BLE001
            pass
        signal.alarm(0)
        if not getattr(art_modul, "_schreib_queue", None):
            # Buch fuehrt sonst Dragends Schreib-Faden, und der steht hier:
            # ohne das gilt die Schlange irgendwann als voll
            art_modul._schreib_bytes = 0
            getattr(art_modul, "_schreib_index", {}).clear()

    def empfangen(self, rohr, fe):
        """Alles, was wartet - gezeichnet wird nur der neueste Stand.
        None: das Original ist weg. Sonst (Art, Blatt, Werte); kamen nur
        Schritte in der Liste, ist es "k" mit dem letzten davon."""
        werte, nur_schritt = {}, {}
        self.schritt_seit = None
        while True:
            kopf = self.lies(rohr, 4)
            if kopf is None:
                return None
            roh = self.lies(rohr, struct.unpack("<I", kopf)[0])
            if roh is None:
                return None
            art, a, neu, w = marshal.loads(roh)
            if art == "k" and nur_schritt is not None:
                nur_schritt.update(neu)
                self.schritt_seit = w
                w = None
            else:
                if nur_schritt:
                    fe.__dict__.update(nur_schritt)
                nur_schritt = None
                self.uebernehmen(fe, neu)
            if isinstance(w, dict):
                werte.update(w)
            if not select.select([rohr], [], [], 0)[0]:
                if nur_schritt:
                    return "k", None, nur_schritt
                return ("s" if art == "k" else art), a, werte

    @staticmethod
    def lies(rohr, n):
        teile = b""
        while len(teile) < n:
            x = os.read(rohr, n - len(teile))
            if not x:
                return None
            teile += x
        return teile

    def zwilling_malen(self, fe, ruhig_seit):
        """ruhig_seit 0: Cover, die erst zu laden waeren, auslassen."""
        t = self.uhr()
        eingabe = getattr(fe, "_last_input_time", t)
        fe._last_input_time = t - ruhig_seit
        fe._force_full_redraw = True
        meldung = None
        if t < getattr(fe, "_popup_message_until", 0.0):
            meldung = getattr(fe, "_popup_message", None)
        bis = getattr(fe, "_popup_message_until", 0.0)
        fe.draw(meldung) if meldung else fe.draw()
        fe._popup_message_until = bis       # draw() verlaengert sie sonst
        fe._last_input_time = eingabe

    def blatt_malen(self, fe, name, args):
        self.flocken = None
        name, args = self.blatt_klein(fe, name, args)
        gen = self.crt.full_redraw_gen
        getattr(fe, name)(*args)
        if self.crt.full_redraw_gen == gen:
            # nur ein Fenster: darunter gehoert die Seite
            self.zwilling_malen(fe, 100.0)
            getattr(fe, name)(*args)

    def blatt_klein(self, fe, name, args):
        """Die grossen Town-Bilder gibt es erst ab 640 Punkten. Auf der
        Roehre nimmt Dragend dafuer seine Textseiten - der Zwilling auch."""
        t = self.welt.get("t")
        if name == "_town_tafel_zeichnen":
            tafel, hint = args
            return "_textseite", [t("town_tafel_titel"),
                                  fe._town_tafel_zeilen(tafel), hint]
        if name == "_town_fenster_zeichnen":
            if hasattr(fe, "_town_reiter_zeichnen"):        # ab Build 472
                return "_town_reiter_zeichnen", (
                    list(args[:2]) + [t("town_reiter_hinweis")]
                    + list(args[3:]))
            eintraege, zurueck, hint = args[:3]
            return "_town_seite", [t("town_fenster_titel"),
                                   fe._town_verlauf_zeilen(eintraege), hint,
                                   zurueck]
        if name == "_town_meinungen_zeichnen":
            spiel, hint = args
            return "_textseite", [t("tw_meinungen_titel"),
                                  fe._town_meinungen_zeilen(spiel), hint]
        return name, args

    # -- In der Kopie: Bewegung ----------------------------------------------------
    def bewegtes_bild(self):
        t = self.uhr()
        if t - getattr(self, "bewegt_seit", 0.0) < 0.03:
            time.sleep(max(0.0, 0.03 - (t - self.bewegt_seit)))
        self.bewegt_seit = self.uhr()
        self.zeigen()

    def lauf_leben(self, rahmen):
        code, werte = rahmen.f_code, rahmen.f_locals
        args = [werte.get(n) for n in code.co_varnames[1:code.co_argcount]]
        signal.alarm(20)
        self.bewegt = True
        try:
            getattr(self.fe, code.co_name)(*args)
        finally:
            self.bewegt = False
        # Das letzte Bild des Reise-Effekts ist weiss - nicht stehen lassen
        self.crt.clear(self.welt.get("C_BG", (0, 0, 0)))
        self.crt.flip()
        if code.co_name == "_zm_effekt" and self.blende is not None:
            self.zeigen(weich="immer", dauer=BLITZ_WEG)
            self.blende_halten()
        else:
            self.zeigen()

    def blende_halten(self, rohr=None):
        """Bis die Blende durch ist, oder bis etwas Neues kommt"""
        bl = self.blende
        while bl is not None:
            rest = bl.rest()
            if rest is None:
                return
            if select.select([rohr] if rohr is not None else [], [], [],
                             rest)[0]:
                return
            bl.weiter(self.menue())

    # -- In der Kopie: ein fremdes Programm abmalen --------------------------------
    def spiegel_leben(self):
        """HDMI verkleinert, solange dort etwas anderes malt (Anleitung,
        Skript). Gelesen wird der echte Bildspeicher."""
        fe = self.fe
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        try:
            os.nice(10)
        except OSError:
            pass
        _echt["open"] = open
        eltern, fb = self.pid, fe.fb
        art_modul = sys.modules.get("fe.art")
        w, h, zl, mm = fb.width, fb.height, fb.stride, fb.mm
        letzte, pause, zahl = None, 0.1, 0
        while os.getppid() == eltern:
            time.sleep(pause)
            pause = 0.15
            t = self.uhr()
            probe = 0
            for y in range(0, h, 12):
                probe = zlib.crc32(mm[y * zl:y * zl + w * 4], probe)
            if probe == letzte:
                continue
            letzte = probe
            if zl == w * 4:
                roh = mm[0:zl * h]
            else:
                roh = b"".join(mm[y * zl:y * zl + w * 4] for y in range(h))
            self.zeigen(verkleinern(roh, w, h, art_modul))
            d = self.uhr() - t
            pause = max(0.15, 2 * d)
            zahl += 1
            if zahl in (1, 10):
                protokoll("Spiegel: Bild %d in %.0f ms" % (zahl, d * 1000))

    # -- Einzelbilder ----------------------------------------------------------------
    def abspalten(self, art, rahmen, stelle):
        t0 = self.uhr()
        self.dirty = None
        self.sig_neu = False
        self.gedrueckt = False
        self.letzter_start = t0
        if not self.menue():
            return
        frei = freier_speicher()
        if frei is not None and frei < MINDESTENS_FREI:
            protokoll("nur %d MB frei, diesmal kein zweites Bild" % frei)
            return
        self.status[Z_BILDER] = 0
        self.kind_name = (art, stelle)
        self.kind_seit = t0
        self.kind_frist = FRIST + 4
        if art == "vorlage":
            self.kind_frist += self.vf["dauer"]
        try:
            self.schirm_pflegen()
            if art != "grob":           # das liest den HDMI-Puffer
                self.auslassen.davor(self.fe.fb, self.art_objekt())
            pid = os.fork()
        except (OSError, MemoryError) as e:
            self.auslassen.danach()
            protokoll("Abspalten ging nicht: %s" % e)
            self.aus = True
            return
        if pid == 0:
            code = 1
            try:
                self.auslassen.in_der_kopie(self.art_objekt())
                code = self.kopie(art, rahmen)
            except BaseException as e:                   # noqa: BLE001
                import traceback
                protokoll("%s %s: %s" % (art, stelle, traceback.format_exc()
                                         if not isinstance(e, Gesperrt)
                                         else "braucht %s" % e))
                code = 3
            finally:
                os._exit(code)
        self.auslassen.danach()
        self.kind = pid

    def schirm_pflegen(self):
        """Der kleine Bildschirm mit seinem Hintergrund entsteht einmal im
        Original - jede Kopie bekommt ihn fertig mit."""
        fe, haupt = self.fe, sys.modules.get("__main__")
        neu = self.crt is None
        if self.rf is not None and self.hd_fuer != (fe.fb.width, fe.fb.height):
            self.hd_fuer = (fe.fb.width, fe.fb.height)
            self.hd_kaesten = self.rf.hdmi_kaesten(fe)
        if neu:
            self.crt = schirm_bauen(self.fbk, fe.fb)
        kenn = (getattr(fe.fb, "hintergrund_kennung", None),
                getattr(haupt, "C_BG", None), id(getattr(fe.fb, "font", None)))
        if neu or kenn != getattr(self, "_kenn", None):
            self._kenn = kenn
            for f, a in (("schrift_anwenden", ()), ("hintergrund_anwenden", ())):
                fn = getattr(haupt, f, None)
                if fn is not None:
                    try:
                        fn(self.crt, *a)
                    except Exception as e:               # noqa: BLE001
                        protokoll("%s: %s" % (f, e))
            bg = getattr(haupt, "C_BG", None)
            if bg is not None:
                self.crt.clear(bg)
                if hasattr(self.crt, "auftraege_raus"):
                    self.crt.auftraege_raus()

    # -- In der Kopie ------------------------------------------------------------
    def zeigen(self, bild=None, weich=False, dauer=None):
        """bild: fertige 640x240. Ohne: was auf dem kleinen Bildschirm steht,
        und davon nur, was sich geaendert hat. weich: siehe einblenden.py"""
        fb, bl = self.crt, self.blende
        if bild is None and getattr(fb, "_auftraege", None) is not None:
            fb.auftraege_raus()
        if not self.menue():
            self.alt = None
            if bl is not None:
                bl.vergessen()
            return
        if self.speicher is None:
            pass
        elif bild is not None:
            if bl is not None:
                bl.fertig()
                bl.ziel(None, None, True, False)
            self.speicher[0:GROESSE] = bild
            self.alt = None
            if bl is not None:
                bl.gezeigt()
        elif self.lib is not None:
            alles = self.alt is None
            if alles:
                if bl is not None:
                    bl.fertig()         # sie kennt noch die alten Orte
                self.alt = bytearray(len(fb.mm))
                self.misch = bytearray(len(fb.mm))
                self.schatten = bytearray(GROESSE if self.halb else 4)
                self.c_felder = [ctypes.c_char.from_buffer(x) for x in (
                    fb.mm, self.alt, self.speicher, self.misch,
                    self.schatten)]
                self.c_orte = [ctypes.addressof(x) for x in self.c_felder]
            neu, alt, ziel, misch, schatten = self.c_orte
            fl = self.flocken
            if self.halb:
                liste, n, halten = self.fein.felder() \
                    if self.fein is not None else ((), 0, None)
                if bl is not None:
                    ziel = bl.ziel(ziel, schatten, alles, weich, dauer)
                if not self.lib.zwei_fein(
                        neu, alt, ziel, alles, misch,
                        fl.buffer_info()[0] if fl else None,
                        len(fl) // 5 if fl else 0, schatten,
                        liste.buffer_info()[0] if n else None, n):
                    return
                if bl is not None:
                    bl.gezeigt()
            else:
                # 320 Punkte: hier steht nirgends, was in A ist, also hart
                if bl is not None:
                    bl.fertig()
                    bl.ziel(None, None, alles, False)
                if not self.lib.zwei_zeigen(
                        neu, alt, ziel, alles, misch,
                        fl.buffer_info()[0] if fl else None,
                        len(fl) // 5 if fl else 0):
                    return
                if bl is not None:
                    bl.gezeigt()
        else:
            jetzt = bytes(fb.mm)
            if self.flocken:
                b = bytearray(jetzt)
                for i in range(0, len(self.flocken), 5):
                    x, y, w, h, c = self.flocken[i:i + 5]
                    for j in range(y, y + h):
                        a = (j * CRT_B + x) * 4
                        b[a:a + w * 4] = struct.pack("<i", c) * w
                jetzt = bytes(b)
            if jetzt == self.alt:
                return
            self.speicher[0:GROESSE] = verdoppeln(jetzt)
            self.alt = jetzt
        if not os.path.exists(FLAGGE):
            try:
                os.close(os.open(FLAGGE, os.O_CREAT | os.O_WRONLY, 0o644))
            except OSError:
                pass
        self.status[Z_BILDER] = min(255, self.status[Z_BILDER] + 1)
        n = struct.unpack("<I", self.status[4:8])[0] + 1
        self.status[4:8] = struct.pack("<I", n & 0xFFFFFFFF)

    def kopie(self, art, rahmen):
        self.in_kopie = True
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.alarm(FRIST)
        gc.disable()
        _echt["open"] = open
        fe = self.fe
        art_modul = sys.modules.get("fe.art")

        if art == "grob":
            # erst das Bild sichern, dann ist nichts weiter noetig
            fb = fe.fb
            if hasattr(fb, "auftraege_raus") and fb._auftraege is not None:
                fb.auftraege_raus()
            self.zeigen(verkleinern(fb.buf, fb.width, fb.height, art_modul))
            return 0

        self.einrichten(art in ("seite", "vorlage"))
        if art == "vorlage":
            self.vorfuehrung_malen()
        elif art == "haupt":
            for ruhig in (0.0, 100.0):
                self.zwilling_malen(fe, ruhig)
                self.zeigen()
        else:
            self.fe._play_ducked_sfx = lambda *a, **k: None
            self.zeichne_seite(fe, rahmen, False)
        return 0

    def einrichten(self, streng, behalten=None):
        """Aus der frischen Abspaltung eine harmlose Kopie machen."""
        fe = self.fe
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        try:
            os.nice(5)          # HDMI geht vor, Dragends Vorarbeit (10) nicht
        except OSError:
            pass
        _echt["open"] = open
        _rohre_kappen(behalten)
        module = [m for n, m in list(sys.modules.items())
                  if m is not None and (n.startswith("fe.") or n == "__main__")]
        _frische_sperren(module)
        _frische_sperren([v for v in list(vars(fe).values())
                          if hasattr(v, "__dict__")])
        _frische_sperren([fe])
        _sperren(streng)

        fe.fb = self.crt
        # In der Vorfuehrung drueckt ein Drehbuch die Tasten. Hier wartet die
        # Seite wie bei einem Menschen.
        while "_echt" in getattr(fe.inp, "__dict__", ()):
            fe.inp = fe.inp._echt
        fe._hausarbeit_jetzt = lambda *a, **k: False
        for name in ("_seiten_aktionen_melden",):
            if hasattr(fe, name):
                setattr(fe, name, lambda *a, **k: None)
        helfer = getattr(sys.modules.get("__main__"), "INDEX_HELFER", None)
        if isinstance(helfer, list) and helfer:
            helfer[0] = None
        # der Schnee des Originals kennt nur die Punkte des grossen
        # Bildschirms; die Kopie macht sich eigenen (schneien())
        fe._schnee = None
        fe._schnee_offen = None
        self.crt.vor_flip = None
        try:
            fe.inp.held = None      # hier haelt niemand eine Taste
        except AttributeError:
            pass
        # Cover rechnet die Kopie selbst: Dragends Arbeitsprozess und sein
        # Nachlade-Faden gehoeren dem Original und antworten hier nie
        art_modul = sys.modules.get("fe.art")
        art = getattr(art_modul, "ART", None)
        if art is not None:
            art.auslagern = None
            art.lader_frage = None
            art.abbruch_frage = None
            art._warte_start = {}
        # Dragend haelt die Miniaturen fuer HDMI und Roehre getrennt. Im
        # Ordner fuer HDMI wuerde "Miniaturen pruefen" unsere als
        # ueberfluessig loeschen.
        if hasattr(art_modul, "thumb_cache_modus_setzen"):
            art_modul.thumb_cache_modus_setzen(self.crt.height >= 720)
            if self.rf is not None and hasattr(art_modul, "original_lesen"):
                self.quelle = self.rf.HdmiQuelle(art_modul, self.hd_kaesten)
                self.quelle.einbauen()
            # nicht mitten im Zeichnen durchzaehlen, siehe helfer_arbeit()
            art_modul._thumb_cache_anzahl = 0
        return art_modul

    def seite_leben(self, rahmen, mit_bewegung):
        """Die Seite noch einmal von vorn auf dem kleinen Bildschirm - und
        dann bleibt sie stehen und bekommt jeden Schritt geschickt."""
        fe = self.fe
        if rahmen.f_code.co_name == ZOCK:
            self.zock_vorbereiten(fe, rahmen, mit_bewegung)
        self.zeichne_seite(fe, rahmen, True)

    def zock_vorbereiten(self, fe, rahmen, mit_bewegung):
        """Zufalls-Zock wuerfelt. Die Kopie bekommt genau die drei Spiele
        des Originals, und die laufenden Titel dazu."""
        import random
        werte = rahmen.f_locals
        picks = list(werte.get("picks") or ())
        if not picks:
            raise RuntimeError("keine Ziehung")
        wirbel = werte.get("wirbel") or picks
        # _next_three() nimmt vom Ende, deshalb umgedreht
        pool = [(p[1], p[0], (p[4],)) for p in reversed(picks)]
        fe._attract_games_pool = lambda *a, **k: pool
        random.shuffle = lambda x, *a: None
        echt = fe._zufallszock_ziehung_zeigen
        einmal = [mit_bewegung]
        code = echt.__func__.__code__
        n = code.co_varnames[1:code.co_argcount].index("playable")

        def ziehung(*args):
            if not einmal[0]:
                return
            einmal[0] = False
            args = list(args)
            args[n] = wirbel
            self.bewegt = True
            signal.alarm(20)
            try:
                echt(*args)
            finally:
                self.bewegt = False
                signal.alarm(FRIST)
        fe._zufallszock_ziehung_zeigen = ziehung

    def zeichne_seite(self, fe, rahmen, bleiben):
        """Die Methode laeuft auf dem kleinen Bildschirm noch einmal von vorn.
        Beim ersten Warten auf eine Taste bekommt sie den Stand des Originals
        (kopie_wartet) und zeichnet damit neu. Danach ist sie fertig - oder
        bleibt stehen und laeuft mit (bleiben)."""
        code = rahmen.f_code
        werte = rahmen.f_locals
        self.k_code = code
        self.k_stelle = rahmen.f_lasti
        self.k_schleife = schleife_um(code, rahmen.f_lasti)
        self.k_antwort = None
        self.k_werte = {}
        fest = set(code.co_varnames[:code.co_argcount + code.co_kwonlyargcount])
        for name in NUR_WERTE.get(code.co_name) \
                or schleifen_namen(code, rahmen.f_lasti):
            if name in werte and name not in fest \
                    and isinstance(werte[name], EINFACH + KISTEN):
                self.k_werte[name] = werte[name]
        args = [werte.get(n) for n in code.co_varnames[:code.co_argcount]]
        kw = {n: werte.get(n) for n in code.co_varnames[
            code.co_argcount:code.co_argcount + code.co_kwonlyargcount]}
        signal.alarm(FRIST)
        for anlauf in (0, 1):
            self.k_stufe = 0
            self.k_flips = None
            self.k_leer = 0
            self.k_gen = self.crt.full_redraw_gen
            self.k_bleiben = bleiben
            self.k_anlauf = anlauf
            try:
                getattr(fe, code.co_name)(*args[1:], **kw)
            except Fertig:
                pass
            if self.k_stufe < 2:
                raise RuntimeError("Seite kam nicht bis zum Warten")
            if self.crt.full_redraw_gen != self.k_gen or anlauf:
                break
            # Sie hat nur ein Fenster gemalt: es gehoert ueber die Seite,
            # von der aus sie aufgerufen wurde.
            code_merken, self.k_code = self.k_code, None
            self.zwilling_malen(fe, 100.0)
            self.k_code = code_merken
        self.zeigen()

    def kopie_wartet(self, rahmen, timeout=None):
        """read_action() in der Kopie."""
        if self.bewegt:
            # eine Bewegung: so lange warten wie das Original, und aufhoeren,
            # wenn dort jemand uebersprungen hat
            ende = self.uhr() + min(timeout or 0.0, 5.0)
            while True:
                if self.status[Z_SCHLUSS]:
                    return "ok"
                rest = ende - self.uhr()
                if rest <= 0:
                    return None
                time.sleep(min(0.02, rest))
        f = rahmen
        if f.f_code.co_name == "next_action":
            f = f.f_back
        if self.k_code is None or f.f_code is not self.k_code:
            # eine Zwischenfrage auf dem Weg dorthin - die gibt es im
            # Original gerade nicht, also koennen wir sie nicht zeigen
            raise RuntimeError("wartet an anderer Stelle: %s"
                               % f.f_code.co_name)
        if self.k_stufe == 0:
            ab, bis = self.k_schleife
            if f.f_code.co_name != ZOCK and f.f_lasti != self.k_stelle \
                    and not ab <= f.f_lasti <= bis:
                raise RuntimeError("wartet in einer anderen Schleife")
            if not bis or nur_warten(self.k_code, ab, bis):
                # Zeichnen, warten, weg: mehr gibt es hier nicht zu sehen
                self.k_stufe = 2
                if not self.k_bleiben or (
                        self.crt.full_redraw_gen == self.k_gen
                        and not self.k_anlauf):
                    raise Fertig()
                self.zeigen(weich=True)
                signal.alarm(0)
                self.blende_halten(self.rohr)
                while self.empfangen(self.rohr, self.fe) is not None:
                    pass
                os._exit(0)
            self.k_stufe = 1
            self.k_flips = self.crt.flip_gen
            self.einsetzen(f, self.k_werte)
            return None
        if self.crt.flip_gen == self.k_flips:
            # nicht neu gezeichnet: die Seite wartet auf eine echte Taste
            self.k_leer += 1
            if self.k_leer == 1:
                self.k_antwort = "dragend_nichts"
                return self.k_antwort
            raise RuntimeError("Seite zeichnet nicht neu")
        self.k_stufe = 2
        self.k_leer = 0
        if not self.k_bleiben or (
                self.crt.full_redraw_gen == self.k_gen and not self.k_anlauf):
            raise Fertig()
        # Fertig gezeichnet: zeigen und auf den naechsten Schritt warten
        self.zeigen(weich=True)
        signal.alarm(0)
        self.blende_halten(self.rohr)
        auftrag = self.empfangen(self.rohr, self.fe)
        if auftrag is None:
            os._exit(0)
        if self.blende is not None:
            self.blende.auftrag()
        signal.alarm(FRIST)
        self.einsetzen(f, auftrag[2])
        self.k_flips = self.crt.flip_gen
        if self.k_antwort is not None:
            self.k_leer = 1
        return self.k_antwort

    @staticmethod
    def einsetzen(f, werte):
        loc = f.f_locals
        for k, v in werte.items():
            loc[k] = v
        ctypes.pythonapi.PyFrame_LocalsToFast(ctypes.py_object(f),
                                              ctypes.c_int(0))


class Messer(object):
    """Wie lange dauert es von der Richtungstaste bis zum Bild auf HDMI?
    Laeuft mit und ohne Roehre, sonst laesst sich beides nicht vergleichen.
    Kostet je Schritt zwei Blicke auf die Uhr."""

    def __init__(self, klasse_fb, klasse_eingabe, mit_roehre):
        self.wo = "Roehre an" if mit_roehre else "Roehre aus"
        self.seit = None
        self.werte = {}
        self.ganz = {}          # bis zum letzten Stueck, also mit Cover
        self.wofuer = None
        self.anfang = self.ende = 0.0
        self.pid = os.getpid()
        m = self
        lesen = klasse_eingabe.read_action

        def read_action(inp, *a, **k):
            if m.wofuer is not None:
                m.ganz.setdefault(m.wofuer, []).append(
                    (m.ende - m.anfang) * 1000)
                m.wofuer = None
            r = lesen(inp, *a, **k)
            if r is not None:
                m.seit = time.monotonic() if r in RICHTUNGEN else None
            return r
        klasse_eingabe.read_action = read_action

        def huelle(name):
            echt = getattr(klasse_fb, name)

            def neu(fb, *a, **k):
                r = echt(fb, *a, **k)
                if m.seit is not None:
                    m.fertig()
                elif m.wofuer is not None:
                    m.ende = time.monotonic()
                return r
            setattr(klasse_fb, name, neu)
        for n in ("flip", "flip_rows", "flip_rechtecke"):
            if hasattr(klasse_fb, n):
                huelle(n)

    def fertig(self):
        self.anfang, self.ende = self.seit, time.monotonic()
        d, self.seit = self.ende - self.seit, None
        if os.getpid() != self.pid or d > 2:
            return
        f = sys._getframe(2)
        for _ in range(8):
            if f is None:
                return
            if f.f_code.co_name in ("draw", "_draw_navigate_items_impl",
                                    "_draw_navigate_cats_impl"):
                break
            f = f.f_back
        else:
            return
        fe = f.f_locals.get("self")
        try:
            ansicht = "Spiele " + fe.aktuelle_ansicht() if fe.page == 1 \
                else "Hauptseite " + fe.aktuelle_ansicht_haupt()
        except Exception:                                # noqa: BLE001
            return
        self.wofuer = ansicht
        w = self.werte.setdefault(ansicht, [])
        w.append(d * 1000)
        if len(w) >= 60:
            w.sort()
            g = sorted(self.ganz.pop(ansicht, ()))
            protokoll("Taste bis Bild auf HDMI (%s, %s): Mitte %.0f ms, "
                      "90 von 100 unter %.0f, laengstes %.0f; mit Cover "
                      "Mitte %.0f"
                      % (ansicht, self.wo, w[30], w[54], w[-1],
                         g[len(g) // 2] if g else 0))
            del w[:]


def nichts_verfolgen(rahmen, was, wert):
    return None


def schleife_um(code, stelle):
    """(von, bis) der aeussersten Schleife um diese Stelle, sonst (1, 0)."""
    import dis
    ab, bis = 1 << 30, 0
    for b in dis.get_instructions(code):
        # Rueckspruenge, die ueber die wartende Stelle hinweg gehen
        if b.opname in ("JUMP_ABSOLUTE", "POP_JUMP_IF_TRUE",
                        "POP_JUMP_IF_FALSE", "JUMP_BACKWARD") \
                and isinstance(b.argval, int) and b.argval <= stelle <= b.offset:
            ab, bis = min(ab, b.argval), max(bis, b.offset)
    return (ab, bis) if bis else (1, 0)


def nur_warten(code, ab, bis):
    """Tut die Schleife nichts weiter, als auf eine Taste zu warten?"""
    import dis
    return not any(b.opname in ("LOAD_METHOD", "CALL_FUNCTION",
                                "CALL_FUNCTION_KW", "CALL_FUNCTION_EX")
                   and b.argval != "read_action"
                   for b in dis.get_instructions(code) if ab <= b.offset <= bis)


_namen_merker = {}


def schleifen_namen(code, stelle):
    """Namen, denen innerhalb der Warteschleife etwas zugewiesen wird: das ist
    der Stand der Seite (Auswahl, Rollstand). Was davor steht (Breite, Hoehe,
    Zeilenzahl), hat die Kopie selbst passend ausgerechnet."""
    if (code, stelle) in _namen_merker:
        return _namen_merker[code, stelle]
    import dis
    ab, bis = schleife_um(code, stelle)
    namen = []
    for b in dis.get_instructions(code):
        if ab <= b.offset <= bis and b.opname in ("STORE_FAST", "STORE_DEREF") \
                and b.argval not in namen:
            namen.append(b.argval)
    _namen_merker[code, stelle] = namen
    return namen


def startwahl():
    """Welches Bootlogo der Nutzer gewaehlt hat."""
    try:
        from fe.startbild import wahl_roh
        return wahl_roh()
    except Exception:                                    # noqa: BLE001
        return ""


def startbild_lesen():
    """-> (Kennung, fertiges Bild 640x240) oder (None, None)"""
    try:
        with open(STARTBILD, "rb") as f:
            kenn, daten = f.read().split(b"\n", 1)
        bild = zlib.decompress(daten)
        if len(bild) == GROESSE:
            return kenn.decode("utf-8"), bild
    except (OSError, ValueError, zlib.error):
        pass
    return None, None


def speicher_oeffnen(pfad="/dev/mem", adresse=ADRESSE):
    try:
        import schnell
        bild = schnell.oeffnen(adresse, GROESSE, pfad)
        protokoll("Bildspeicher der Roehre: %s" % (
            "schneller Weg" if isinstance(bild, memoryview) else "alter Weg"))
        return bild
    except ImportError:
        pass
    fd = os.open(pfad, os.O_RDWR | os.O_SYNC)
    try:
        return mmap.mmap(fd, GROESSE, mmap.MAP_SHARED,
                         mmap.PROT_READ | mmap.PROT_WRITE, offset=adresse)
    finally:
        os.close(fd)


def nur_crt():
    """Steht Dragend selbst auf 320x240 fuer die Roehre? Dann gibt es nichts
    dazuzuschalten."""
    try:
        import fe.settings
        return fe.settings.crt_menu_active()
    except Exception:                                    # noqa: BLE001
        return False


def start():
    """Vor Dragend rufen. Geht etwas nicht, laeuft Dragend einfach ohne."""
    if not os.path.exists(AN) or nur_crt():
        try:
            os.remove(FLAGGE)
        except OSError:
            pass
        protokoll("Roehre ist nicht dazugeschaltet, Dragend laeuft allein")
        try:
            import fe.framebuffer as FBM
            import fe.input as INM
            Messer(FBM.Framebuffer, INM.InputManager, False)
        except Exception as e:                           # noqa: BLE001
            protokoll("Messen geht nicht: %s" % e)
        return None
    try:
        import fe.framebuffer as FBM
        import fe.input as INM
        Messer(FBM.Framebuffer, INM.InputManager, True)
        z = Zweitbild(FBM.Framebuffer, INM.InputManager, speicher_oeffnen())
        kenn, bild = startbild_lesen()
        if bild is None or kenn.rsplit("|", 1)[0] != startwahl():
            bild = bytes(GROESSE)
        z.speicher[0:GROESSE] = bild
        try:
            import einblenden
            z.blende = einblenden.bauen()
        except Exception as e:                           # noqa: BLE001
            protokoll("Weiches Einblenden geht nicht: %r" % e)
        protokoll("Weiches Einblenden: %s" % (
            "geht hier nicht" if z.blende is None else
            "an" if z.blende.an else "aus"))
        # erst jetzt darf die Roehre darauf umschalten
        os.close(os.open(FLAGGE, os.O_CREAT | os.O_WRONLY, 0o644))
        z.einhaengen()
        protokoll("zweites Bild bereit (Python %s)" % sys.version.split()[0])
        return z
    except Exception as e:                               # noqa: BLE001
        protokoll("zweites Bild nicht moeglich: %s: %s" % (type(e).__name__, e))
        return None
