#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verstreute kleine Ein/Aus-Einstellungen: eigenes Boot-Logo, Setup-
Assistent-Erledigt-Markierung, CRT-Menue-Modus (MiSTer.ini), kuratierte
Filterung (nur Spiele mit Metadaten anzeigen), Attract-Modus
(Verzoegerung/Ein-Aus). Ausgelagert aus frontend.py (Modularisierung,
Git-Branch 'modular-refactor') - mehrere ehemals ueber die Datei
verstreute kleine Bloecke hier sinnvoll zusammengefuehrt.
"""
import os, glob, time, re
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht
from fe.log import LOG
from fe.zwischenspeicher import hole as _hole, vergessen as _vergessen


def _nach_aenderung(fn):
    """Verwirft den Einstellungs-Zwischenspeicher, NACHDEM die Funktion
    gelaufen ist (Build 135).

    KORRIGIERT beim Testen: zuerst stand das Verwerfen am ANFANG jeder
    Schreibfunktion - und war damit wirkungslos. Die Umschalter lesen
    naemlich erst den alten Zustand ("wenn an, dann ausschalten"), und
    genau dieses Lesen fuellt den Zwischenspeicher wieder, bevor die
    neue Datei geschrieben ist. Ergebnis: der Schalter im Menue tat eine
    halbe Sekunde lang scheinbar nichts.

    Mit "finally" wird auch dann aufgeraeumt, wenn das Schreiben
    fehlschlaegt - sonst haette man einen gemerkten Wert, der nicht zur
    Karte passt."""
    def _lauf(*a, **k):
        try:
            return fn(*a, **k)
        finally:
            _vergessen()
    _lauf.__name__ = getattr(fn, "__name__", "_lauf")
    _lauf.__doc__ = fn.__doc__
    return _lauf


from fe.art import get_meta, mra_meta

DRAGEND_LOGO_FILE = "/media/fat/frontend/boot_logo/dragend_logo.art"
DRAGEND_LOGO_DISABLED_FLAG = "/media/fat/frontend/dragend_logo_disabled"

# BUILD 326: DAS BOOTLOGO ZUM AUSSUCHEN. Nutzerwunsch: "die beiden logos
# bitte als bootlogos zum aussuchen mit einbinden". (Build 340: eines
# davon auf Wunsch des Nutzers wieder entfernt - eine alte Wahl dieses
# Logos faellt auf die Vorgabe zurueck, siehe boot_logo_wahl().) Die Logos liegen wie das Dragend-Logo als .art in
# frontend/boot_logo/ und werden von den Installern mitkopiert (alle
# *.art des Ordners). Die Wahl steht als ein Wort in BOOT_LOGO_WAHL_FILE.
#
# "zufall" nimmt bei jedem Start eines der vorhandenen Logos, "neutral"
# ist das alte D-Pad-Symbol ohne Logo.
#
# DER ALTE SCHALTER BLEIBT GUELTIG: wer vor Build 326 auf "neutral"
# geschaltet hatte, hat DRAGEND_LOGO_DISABLED_FLAG - solange noch keine
# Wahl gespeichert ist, gilt das weiter als "neutral". Beim ersten
# Umschalten wird die Datei geschrieben und der alte Schalter entfernt.
BOOT_LOGO_DIR = os.path.dirname(DRAGEND_LOGO_FILE)
BOOT_LOGO_WAHL_FILE = "/media/fat/frontend/boot_logo_wahl"
# (Name, Datei, angezeigter Name) - die Reihenfolge ist die im Menue.
BOOT_LOGOS = (
    ("dragend", DRAGEND_LOGO_FILE, "Dragend"),
    ("cirdan", os.path.join(BOOT_LOGO_DIR, "cirdan_logo.art"), "Cirdan"),
)
BOOT_LOGO_WAHLEN = tuple(n for n, _d, _a in BOOT_LOGOS) + ("zufall",
                                                          "neutral")


def boot_logo_wahl():
    """Die gespeicherte Wahl - eines aus BOOT_LOGO_WAHLEN."""
    try:
        with open(BOOT_LOGO_WAHL_FILE) as f:
            wahl = f.read().strip().lower()
        if wahl in BOOT_LOGO_WAHLEN:
            return wahl
    except OSError:
        pass
    return "neutral" if os.path.exists(DRAGEND_LOGO_DISABLED_FLAG) \
        else "dragend"


def boot_logo_anzeigename(wahl=None):
    """Der Name fuers Menue ("Dragend", "Cirdan", ...) - fuer
    "zufall" und "neutral" der Schluessel selbst; den Text dafuer holt
    das Menue aus den Uebersetzungen."""
    wahl = wahl or boot_logo_wahl()
    for name, _datei, anzeige in BOOT_LOGOS:
        if name == wahl:
            return anzeige
    return wahl


def boot_logo_datei(wahl=None, zufall=None):
    """Die .art-Datei, die beim Start gezeigt wird - oder None (dann
    das D-Pad-Symbol). Fehlt die Datei des gewaehlten Logos (z.B. ein
    Update ohne den Ordner), gilt dasselbe wie bisher beim Dragend-Logo:
    None, und es kommt das D-Pad-Symbol. zufall: eine Funktion, die aus
    einer Liste waehlt (fuer den Test); Vorgabe random.choice."""
    wahl = wahl or boot_logo_wahl()
    if wahl == "neutral":
        return None
    if wahl == "zufall":
        da = [d for _n, d, _a in BOOT_LOGOS if os.path.exists(d)]
        if not da:
            return None
        if zufall is None:
            import random
            zufall = random.choice
        return zufall(da)
    for name, datei, _anzeige in BOOT_LOGOS:
        if name == wahl:
            return datei if os.path.exists(datei) else None
    return None


@_nach_aenderung
def boot_logo_weiter():
    """Zur naechsten Wahl schalten (Menuepunkt System -> Anzeige &
    Sound). Liefert die neue Wahl."""
    alt = boot_logo_wahl()
    i = BOOT_LOGO_WAHLEN.index(alt) if alt in BOOT_LOGO_WAHLEN else -1
    neu = BOOT_LOGO_WAHLEN[(i + 1) % len(BOOT_LOGO_WAHLEN)]
    try:
        os.makedirs(os.path.dirname(BOOT_LOGO_WAHL_FILE), exist_ok=True)
        tmp = BOOT_LOGO_WAHL_FILE + ".tmp"
        with open(tmp, "w") as f:
            f.write(neu + "\n")
        os.replace(tmp, BOOT_LOGO_WAHL_FILE)
    except OSError:
        return alt
    try:
        os.remove(DRAGEND_LOGO_DISABLED_FLAG)
    except OSError:
        pass
    return neu


def dragend_logo_enabled():
    """Wird ueberhaupt ein Logo gezeigt? (Name aus der Zeit vor Build
    326, als es nur das Dragend-Logo gab.)"""
    return boot_logo_wahl() != "neutral"


def toggle_dragend_logo():
    """Seit Build 326: zur naechsten Wahl schalten - siehe
    boot_logo_weiter()."""
    return boot_logo_weiter()

# ENTFERNT (Build 87, Nutzerentscheidung: "grossen
# Systembildhintergrund komplett rausnehmen, war eh bloede"). Hier stand
# SYSTEM_BG_DISABLED_FLAG mit system_bg_enabled()/toggle_system_bg().
# Der Schalter existierte, weil das Feature nachweislich Leistung
# kostete, aber andere es vielleicht behalten wollten. Jetzt ist das
# Feature selbst weg, damit auch der Schalter. Eine eventuell noch
# vorhandene Datei /media/fat/frontend/system_bg_disabled wird einfach
# nicht mehr gelesen und stoert nicht.


# NEUES FEATURE (Nutzerwunsch: "wenn wir den Schimmer-Effekt rausnehmen
# wuerde das noch was bringen?" - Puls-/Schimmer-Animation auf der
# markierten Zeile/Kachel, siehe _pulse_tick()/_pulsed() in
# frontend.py). Haengt am selben leichten Tick-Mechanismus, der gerade
# erst per DRAGEND_PROFILE messbar gemacht wurde (siehe "PERF tick" in
# next_action()) - laeuft bis zu 12.5x/Sekunde UNABHAENGIG vom
# Scrollen, sobald man einfach nur auf einem Eintrag steht. Bewusst
# ALS SCHALTER statt fest zu entfernen (rein optische Praeferenz,
# manche moegen die Animation) - Standard AN (bestehendes Verhalten
# bleibt unveraendert), gleiches Muster wie oben.
PULSE_EFFECT_DISABLED_FLAG = "/media/fat/frontend/pulse_effect_disabled"

def pulse_effect_enabled():
    # Ueber den Zwischenspeicher (Build 135): auch dieser Schalter wurde
    # bei jedem Bild von der Karte gelesen - in der Listenansicht war er
    # nach dem Umbau der einzige verbliebene Kartenzugriff je Schritt.
    return _hole(("pulse_effect", PULSE_EFFECT_DISABLED_FLAG),
                 lambda: not os.path.exists(PULSE_EFFECT_DISABLED_FLAG))

@_nach_aenderung
def toggle_pulse_effect():
    if pulse_effect_enabled():
        try:
            os.makedirs(os.path.dirname(PULSE_EFFECT_DISABLED_FLAG), exist_ok=True)
            open(PULSE_EFFECT_DISABLED_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(PULSE_EFFECT_DISABLED_FLAG)
        except OSError:
            pass

# NEUES FEATURE (Nutzerwunsch: "ich haette gerne denn Equalizer im HDMI-
# Modus abschaltbar, um zu sehen ob es dadurch besser wird mit dem
# Scrollen im Menue"): gleiches Ein/Aus-Muster wie beim Schimmer-Effekt
# oben. Wichtig fuer die Erwartungshaltung: die eigentliche HDMI-Scroll-
# Traegheit wurde bereits an anderer Stelle behoben (siehe
# _scroll_skip_vsync() in frontend.py - urspruenglich GENAU wegen des
# Verdachts "liegt es am Equalizer/der Laufschrift?" eingefuehrt, aber
# als Vsync-Wartezeit bei den Tick-Pfaden identifiziert, nicht als
# Equalizer-Zeichenkosten selbst). Dieser Schalter existiert trotzdem,
# damit der Nutzer es auf seiner eigenen Hardware selbst gegenpruefen
# kann - schadet im deaktivierten Zustand nichts (die Balken werden dann
# schlicht nie gezeichnet, kein eigener Tick faellig).
EQ_EFFECT_DISABLED_FLAG = "/media/fat/frontend/eq_effect_disabled"

def eq_effect_enabled():
    # UEBER DEN KURZLEBIGEN ZWISCHENSPEICHER (Build 224), genau wie der
    # Pulseffekt darueber. Im Bericht des Nutzers vom 02.10. stand in
    # Abschnitt J "1.0/Schritt eq_effect_enabled > exists" - ein
    # Zugriff auf die SD-Karte JE SCROLLSCHRITT, nur um zu erfahren, ob
    # ein Schalter gesetzt ist, den niemand waehrend des Blaetterns
    # umlegt. Ein warmes os.stat kostet auf dem Geraet rund 0,2 ms
    # (Abschnitt G).
    return not _hole(("eq_effect", EQ_EFFECT_DISABLED_FLAG),
                     lambda: os.path.exists(EQ_EFFECT_DISABLED_FLAG))

@_nach_aenderung
def toggle_eq_effect():
    if eq_effect_enabled():
        try:
            os.makedirs(os.path.dirname(EQ_EFFECT_DISABLED_FLAG), exist_ok=True)
            open(EQ_EFFECT_DISABLED_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(EQ_EFFECT_DISABLED_FLAG)
        except OSError:
            pass

# NEUES FEATURE (Nutzerwunsch: "Musik-Laufschrift haette ich auch gerne
# noch ein und ausschaltbar"): gleiches Ein/Aus-Muster wie beim
# Equalizer direkt oberhalb - betrifft NUR die scrollende Songtitel-
# Anzeige (frontend.py: track_marquee_text()/_track_marquee_tick()),
# NICHT die Laufschrift fuer zu lange Spieletitel in der Liste
# (marquee_needed()/marquee_tick() - komplett getrenntes, eigenes
# System, siehe dortige Kommentare). Deaktiviert zeigt der Songtitel
# weiterhin (nur) seinen Anfang statt zu scrollen, statt ganz zu
# verschwinden - naeher an "Laufschrift aus" als an "Songtitel
# ausblenden".
TRACK_MARQUEE_DISABLED_FLAG = "/media/fat/frontend/track_marquee_disabled"

def track_marquee_enabled():
    return not os.path.exists(TRACK_MARQUEE_DISABLED_FLAG)

@_nach_aenderung
def toggle_track_marquee():
    if track_marquee_enabled():
        try:
            os.makedirs(os.path.dirname(TRACK_MARQUEE_DISABLED_FLAG), exist_ok=True)
            open(TRACK_MARQUEE_DISABLED_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(TRACK_MARQUEE_DISABLED_FLAG)
        except OSError:
            pass

# NEUES FEATURE (Nutzerwunsch: "kann man das mit Stream Overlay in den
# Optionen mit einem an/aus schaltbar machen?"): bisher nur ueber das
# externe Scripts/Frontend_Stream_Toggle.sh umschaltbar (legt/entfernt dieselbe
# Datei) - Kern-Mechanismus unveraendert (siehe frontend.py __init__:
# der StreamServer wird nur gestartet, wenn diese Datei beim Start
# existiert), NUR der Zugriffsweg ist jetzt zusaetzlich direkt im
# Menue moeglich, ohne SSH/externes Skript. GLEICHE Einschraenkung wie
# beim externen Skript (dort auch so dokumentiert): wirkt erst nach
# einem Neustart des Frontends, da der StreamServer (Port-Bindung,
# Hintergrund-Thread) nur einmal beim Start aufgebaut wird - ein
# Live-Start/Stop waere ein groesserer, riskanterer Eingriff fuer
# denselben Nutzen.
STREAM_ENABLED_FLAG = "/media/fat/frontend/stream_enabled"

def stream_overlay_enabled():
    return os.path.exists(STREAM_ENABLED_FLAG)

@_nach_aenderung
def toggle_stream_overlay():
    if stream_overlay_enabled():
        try:
            os.remove(STREAM_ENABLED_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(STREAM_ENABLED_FLAG), exist_ok=True)
            open(STREAM_ENABLED_FLAG, "w").close()
        except OSError:
            pass

# NEUES FEATURE (Nutzerwunsch: "waere es machbar diese Funktion unter
# der Kategorie System an/aus schaltbar zu machen?" - zum Bildschirm-
# spiegel-Feature, siehe publish_screen() in stream_server.py): setzt
# technisch auf dem Stream-Overlay-Server auf, deshalb NUR wirksam,
# wenn Stream-Overlay (oben) ebenfalls aktiv ist - eigener Schalter,
# da nicht jeder, der das Overlay fuer OBS nutzt, auch den Bildschirm
# spiegeln moechte (staendiges Kodieren kostet etwas CPU, siehe
# Drosselung in frontend.py).
SCREEN_MIRROR_ENABLED_FLAG = "/media/fat/frontend/screen_mirror_enabled"

def screen_mirror_enabled():
    return os.path.exists(SCREEN_MIRROR_ENABLED_FLAG)

@_nach_aenderung
def toggle_screen_mirror():
    if screen_mirror_enabled():
        try:
            os.remove(SCREEN_MIRROR_ENABLED_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(SCREEN_MIRROR_ENABLED_FLAG), exist_ok=True)
            open(SCREEN_MIRROR_ENABLED_FLAG, "w").close()
        except OSError:
            pass

# NEUES FEATURE (Nutzerwunsch: vereinfachte Installation, ein
# Ersteinrichtungs-Assistent, der einmalig durch alle wichtigen
# Schritte fuehrt): anders als BOOTANIM_PLAYED_MARKER (liegt in /tmp,
# wird bei JEDEM Neustart neu abgespielt) liegt diese Markierung
# bewusst auf der SD-Karte (/media/fat/...) - der Assistent soll nur
# EINMAL im Leben automatisch erscheinen, nicht bei jedem Boot.
SETUP_WIZARD_DONE_FILE = "/media/fat/frontend/setup_wizard_done"

def setup_wizard_done():
    return os.path.exists(SETUP_WIZARD_DONE_FILE)

def mark_setup_wizard_done():
    try:
        os.makedirs(os.path.dirname(SETUP_WIZARD_DONE_FILE), exist_ok=True)
        open(SETUP_WIZARD_DONE_FILE, "w").close()
    except OSError:
        pass

MISTER_INI = "/media/fat/MiSTer.ini"
CRT_MENU_BLOCK = """
[Menu]
vga_scaler=1
fb_terminal=1
video_mode=320,8,32,24,240,4,3,16,6048
"""

# NEUES FEATURE (Nutzerwunsch nach einem Fehlerbild bei einem Bekannten,
# bei dem das HDMI-Bild nach dem Frontend-Start wackelte: "falls das die
# Ursache ist, sollten wir da Vorkehrungen treffen, das heisst bei
# uninstall mit raus ... nicht dass es noch mehrere betrifft"):
#
# Das Frontend setzt selbst KEINEN Videomodus - es liest die Geometrie aus
# /sys/class/graphics/fb0/ und schreibt Pixel. Die EINZIGEN beiden Stellen,
# an denen es das Bild des MiSTers ueberhaupt beeinflussen kann, sind
# dieser [Menu]-Block und fb_size in der [MiSTer]-Sektion. Genau deshalb
# muessen beide bei einer Deinstallation zuverlaessig wieder verschwinden -
# sonst bleibt eine Video-Einstellung zurueck, die niemand mehr dem
# Frontend zuordnet.
#
# Die Schwierigkeit dabei: ein [Menu]-Block kann auch VOM NUTZER SELBST
# stammen (der Block ist eine ganz normale MiSTer-Funktion). Den einfach
# mitzuloeschen waere schlimmer als das Problem. Deshalb zwei Merkmale,
# und nur wenn eines zutrifft, gilt der Block als "vom Frontend erzeugt":
#
#   1. die Markierungsdatei unten - wird beim Einschalten angelegt und
#      beim Ausschalten wieder entfernt;
#   2. der Blockinhalt entspricht Zeile fuer Zeile CRT_MENU_BLOCK.
#
# Merkmal 2 ist der Rueckfall fuer alle, die den CRT-Modus mit einer
# aelteren Fassung eingeschaltet haben, als es die Markierung noch nicht
# gab - ohne ihn waere die Aufraeumfunktion genau bei den bestehenden
# Installationen wirkungslos, um die es hier eigentlich geht.
CRT_MENU_OWNED_FLAG = "/media/fat/frontend/crt_menu_by_frontend"

# BUILD 339: MiSTer.ini als latin-1 lesen und schreiben.
#
# DER FEHLER (Nutzer nach dem Update: "bleibt im welcome to mister
# login: stehen"). Sein Log:
#
#     crt_menu_active()  return "[Menu]" in open(MISTER_INI).read()
#     UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe4 in
#     position 17907
#
# 0xe4 ist ein "ae" in Windows-/latin-1-Kodierung - irgendein Werkzeug
# oder Editor hat einen Kommentar mit Umlaut so in seine MiSTer.ini
# geschrieben. MiSTer selbst stoert das nicht, Python im UTF-8-Modus
# schon: der Fehler ist kein OSError, also fing ihn kein except, und das
# Frontend stuerzte beim Start ab.
#
# WARUM LATIN-1 UND NICHT "errors=replace": latin-1 ordnet JEDEM Byte
# genau ein Zeichen zu - Lesen kann nie scheitern, und Lesen plus
# Schreiben gibt die Datei Byte fuer Byte zurueck, auch eine in UTF-8.
# Mit "replace" wuerde ein Umlaut beim Zurueckschreiben zu einem
# Fragezeichen - die eine Stelle, die MiSTer.ini schreibt (der
# [Menu]-Block), haette dann seine Datei veraendert. Gesucht wird in
# der Datei nur nach ASCII ("[Menu]", "fb_size=", ...), und ASCII ist
# in beiden Kodierungen dasselbe.
MISTER_INI_KODIERUNG = "latin-1"


def _mister_ini_lesen():
    """Der Inhalt von MiSTer.ini als Text - wirft nur OSError."""
    with open(MISTER_INI, encoding=MISTER_INI_KODIERUNG) as f:
        return f.read()


@_nach_aenderung
def _mister_ini_schreiben(text):
    """MiSTer.ini sicher ersetzen. Rueckgabe True/False.

    Gleiches Vorgehen wie beim Autostart-Eintrag (_startup_schreiben):
    einmalige Sicherungskopie, Schreiben in eine Temp-Datei im SELBEN
    Verzeichnis (sonst waere os.replace kein atomarer Rename), Rueck-Lesen
    zur Kontrolle und erst dann das atomare Umbenennen. Eine halb
    geschriebene MiSTer.ini kann einen MiSTer unbedienbar machen - hier ist
    Vorsicht billiger als eine Fehlersuche am Fernseher.
    """
    sicherung = MISTER_INI + ".dragend_backup"
    if not os.path.exists(sicherung):
        try:
            # Build 339: die Sicherung als BYTES - eine Kopie, die beim
            # Lesen umkodiert wird, ist keine Sicherung.
            with open(MISTER_INI, "rb") as f:
                alt = f.read()
            # Build 423: ganz oder gar nicht - eine bei voller Karte
            # leer angelegte Sicherung galt danach fuer immer als da.
            with ATOMAR.datei(sicherung, "wb") as f:
                f.write(alt)
        except OSError:
            pass          # kein Grund abzubrechen - nur eine Bequemlichkeit
    tmp = MISTER_INI + ".tmp"
    try:
        # Build 339: dieselbe Kodierung wie beim Lesen (siehe
        # MISTER_INI_KODIERUNG) - sonst kaeme ein Umlaut anders zurueck.
        with open(tmp, "w", encoding=MISTER_INI_KODIERUNG) as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        with open(tmp, encoding=MISTER_INI_KODIERUNG) as f:
            if f.read() != text:
                raise OSError("Rueck-Lesen der Temp-Datei stimmt nicht ueberein")
        os.replace(tmp, MISTER_INI)
    except OSError as e:
        LOG("MiSTer.ini konnte nicht geschrieben werden: %s" % e)
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False
    return True


def _crt_menu_block_text(ini):
    """Den [Menu]-Block aus dem ini-Text ausschneiden (ohne Rest).
    Rueckgabe: (start, ende, text) oder None, wenn kein Block da ist."""
    i = ini.find("[Menu]")
    if i == -1:
        return None
    j = ini.find("\n[", i + 1)
    ende = len(ini) if j == -1 else j + 1
    return i, ende, ini[i:ende]


def _block_zeilen(text):
    """Vergleichsform eines ini-Blocks: leere Zeilen und Randzeichen weg,
    damit ein zusaetzlicher Zeilenumbruch keinen Unterschied macht."""
    return [z.strip() for z in text.strip().splitlines() if z.strip()]


def crt_menu_block_is_ours(ini=None):
    """True, wenn der vorhandene [Menu]-Block inhaltlich genau der ist,
    den dieses Frontend schreibt (siehe Merkmal 2 oben)."""
    if ini is None:
        try:
            ini = _mister_ini_lesen()
        except OSError:
            return False
    teil = _crt_menu_block_text(ini)
    if teil is None:
        return False
    return _block_zeilen(teil[2]) == _block_zeilen(CRT_MENU_BLOCK)


def crt_menu_by_frontend():
    """True, wenn der [Menu]-Block der MiSTer.ini dem Frontend zuzurechnen
    ist - nur dann darf eine Deinstallation ihn entfernen."""
    if not crt_menu_active():
        return False
    if os.path.exists(CRT_MENU_OWNED_FLAG):
        return True
    return crt_menu_block_is_ours()


def _mark_crt_menu_owned(an):
    try:
        if an:
            os.makedirs(os.path.dirname(CRT_MENU_OWNED_FLAG), exist_ok=True)
            open(CRT_MENU_OWNED_FLAG, "w").close()
        else:
            os.remove(CRT_MENU_OWNED_FLAG)
    except OSError:
        pass


def crt_menu_active():
    try:
        return "[Menu]" in _mister_ini_lesen()
    except OSError:
        return False

@_nach_aenderung
def toggle_crt_menu():
    """[Menu]-Block in der MiSTer.ini setzen/entfernen.
    Rueckgabe: True wenn danach CRT-Modus aktiv ist."""
    try:
        ini = _mister_ini_lesen()
    except OSError:
        return None
    teil = _crt_menu_block_text(ini)
    if teil is not None:
        # Block entfernen: von der [Menu]-Zeile bis zur naechsten
        # Sektion oder zum Dateiende
        i, ende, _text = teil
        ini = ini[:i].rstrip() + "\n" + ini[ende:]
        active = False
    else:
        ini = ini.rstrip() + "\n" + CRT_MENU_BLOCK
        active = True
    if not _mister_ini_schreiben(ini):
        return None
    _mark_crt_menu_owned(active)
    # Eine verkleinerte Framebuffer-Groesse in BEIDE Richtungen zuruecknehmen:
    #
    # Richtung CRT: der CRT-Framebuffer ist ohnehin nur 320x240, halbiert
    # (160x120) waere er unlesbar - und der Menuepunkt dafuer ist im
    # CRT-Modus bewusst ausgeblendet (siehe fe/menu.py), der Nutzer koennte
    # ihn dort also gar nicht selbst zuruecksetzen.
    #
    # Richtung HDMI (NEU): genau weil der Menuepunkt im CRT-Modus
    # ausgeblendet ist, kann ein dort vorgefundener Wert gar keine bewusste
    # Entscheidung sein - er ist ein Rest aus einer aelteren Fassung oder
    # von Hand eingetragen. Ihn beim Rueckweg auf HDMI stehenzulassen hiesse,
    # jemanden mit einem halb aufgeloesten Bild sitzen zu lassen, ohne dass
    # er weiss, woher es kommt. Umgekehrt geht dabei nichts verloren: eine
    # bewusst auf HDMI getroffene Wahl kann hier nicht betroffen sein, weil
    # dieser Zweig nur aus dem CRT-Modus heraus erreicht wird.
    try:
        if fb_size_value():
            set_fb_size(0)
    except Exception:
        pass
    return active


def remove_crt_menu_block(force=False):
    """Den [Menu]-Block bei einer Deinstallation entfernen.

    Rueckgabe: True  = entfernt
               False = nichts zu tun / fremder Block bewusst stehengelassen
               None  = Datei nicht les-/schreibbar
    """
    try:
        ini = _mister_ini_lesen()
    except OSError:
        return None
    teil = _crt_menu_block_text(ini)
    if teil is None:
        return False
    if not force and not crt_menu_by_frontend():
        # Fremder [Menu]-Block: NICHT anfassen. Lieber ein Rest, den der
        # Nutzer selbst gesetzt hat, als eine geloeschte Einstellung, die
        # er nie wieder findet.
        return False
    i, ende, _text = teil
    neu = ini[:i].rstrip() + "\n" + ini[ende:]
    if not _mister_ini_schreiben(neu):
        return None
    _mark_crt_menu_owned(False)
    return True


def mister_ini_video_zustand():
    """Kurzfassung dessen, was das Frontend beim Start in der MiSTer.ini
    an Video-Einstellungen VORFINDET - fuer eine Zeile im Log.

    Hintergrund: bei einem Fehlerbild ("das Bild wackelt, seit das
    Frontend laeuft") gab es bisher nichts, woran man haette ablesen
    koennen, ob ueberhaupt eine dieser beiden Einstellungen gesetzt war.
    Das kostet jedes Mal eine Rueckfrage-Runde. Diese Zeile beantwortet
    sie im Voraus.
    """
    try:
        ini = _mister_ini_lesen()
    except OSError:
        return "MiSTer.ini nicht lesbar"
    teil = _crt_menu_block_text(ini)
    if teil is None:
        menu = "[Menu] nicht vorhanden"
    elif crt_menu_by_frontend():
        menu = "[Menu] vorhanden (vom Frontend gesetzt)"
    else:
        eigene = " | ".join(_block_zeilen(teil[2])[1:]) or "leer"
        menu = "[Menu] vorhanden (NICHT vom Frontend - eigener Block: %s)" % eigene
    return "%s, fb_size=%d" % (menu, fb_size_value())


# NEUES FEATURE (Nutzerwunsch: "sowas darf nicht passieren, wenn jemand im
# CRT-Modus landet, der kein CRT hat - wie soll er da wieder rauskommen?"):
# eine ECHTE Sperre ("CRT nur waehlbar, wenn wirklich eins angeschlossen
# ist") laesst sich auf einem MiSTer software-seitig NICHT zuverlaessig
# bauen - anders als HDMI (EDID/Hotplug-Erkennung) meldet ein per VGA/SCART
# angeschlossener CRT dem System normalerweise gar nichts zurueck, es gibt
# also kein generisches Signal "CRT ist da". Und selbst wenn: das Zeichnen
# selbst laeuft immer weiter, ob am anderen Ende tatsaechlich ein Bild
# ankommt, weiss die Software nie.
#
# Deshalb hier das praktische Gegenstueck: ein Sicherheitsnetz NACH dem
# Umschalten statt einer Sperre VORHER. Wird kurz vor einem Neustart in den
# CRT-Modus diese Markierung gesetzt, ueberwacht next_action() nach dem
# naechsten Boot automatisch, ob innerhalb von CRT_CONFIRM_TIMEOUT Sekunden
# UEBERHAUPT eine Eingabe ankommt (siehe next_action()-Kommentar dort). Bleibt
# es (z.B. mangels Bild) komplett still, wechselt das System GANZ VON ALLEIN
# zurueck auf HDMI und startet neu - der Nutzer muss dafuer nichts sehen
# oder druecken koennen. Jede echte Eingabe beweist dagegen, dass das Bild
# ankommt UND bedienbar ist, und bestaetigt CRT dauerhaft.
CRT_PENDING_CONFIRM_FILE = "/media/fat/frontend/crt_menu_pending_confirm"
CRT_CONFIRM_TIMEOUT = 20   # s ohne jede Eingabe nach einem Wechsel IN den
                          # CRT-Modus, bevor automatisch auf HDMI zurueck-
                          # gewechselt wird - grosszuegig genug fuer jemanden,
                          # der tatsaechlich vor einem CRT sitzt und kurz
                          # liest, kurz genug, um nicht ewig auf einem
                          # dunklen Fernseher zu warten.

def crt_pending_confirm():
    return os.path.exists(CRT_PENDING_CONFIRM_FILE)

def mark_crt_pending_confirm():
    try:
        os.makedirs(os.path.dirname(CRT_PENDING_CONFIRM_FILE), exist_ok=True)
        open(CRT_PENDING_CONFIRM_FILE, "w").close()
    except OSError:
        pass

def clear_crt_pending_confirm():
    try:
        os.remove(CRT_PENDING_CONFIRM_FILE)
    except OSError:
        pass


# ----------------------------------------------------------------------------

def _node_has_any_meta(node, syskey):
    """Rekursiv prüfen, ob IRGENDWO im Baum ein Eintrag Metadaten hat -
    entscheidet, ob das Sicherheitsnetz (kein Filtern bei komplett
    fehlender Datenbank) greift."""
    for it in node["items"]:
        label, kind, arg = it
        meta = mra_meta(arg) if (syskey == "ARCADE" and kind == "core") \
              else ({} if syskey == "ARCADE" else get_meta(syskey, label))
        if meta:
            return True
    for sub in node["folders"].values():
        if _node_has_any_meta(sub, syskey):
            return True
    return False

def _filter_node_curated(node, syskey):
    """Rekursiv jeden Knoten auf katalogisierte Eintraege einschraenken.
    Ordner, die dadurch komplett leer werden (keine Items, keine
    nicht-leeren Unterordner), fallen ganz weg."""
    kept_items = []
    for it in node["items"]:
        label, kind, arg = it
        meta = mra_meta(arg) if (syskey == "ARCADE" and kind == "core") \
              else ({} if syskey == "ARCADE" else get_meta(syskey, label))
        if meta:
            kept_items.append(it)
    kept_folders = {}
    for fname, sub in node["folders"].items():
        filtered_sub = _filter_node_curated(sub, syskey)
        if filtered_sub["folders"] or filtered_sub["items"]:
            kept_folders[fname] = filtered_sub
    return {"folders": kept_folders, "items": kept_items}

def filter_curated(name, node, syskey):
    """Wenn der 'Nur katalogisierte Spiele'-Schalter aktiv ist (System-
    Menue), auf Eintraege einschraenken, die einen Treffer in der
    libretro-Datenbank haben (von mister_gameinfo.py geladen,
    meta/<System>.json bzw. fuer Arcade die MRA-Datei selbst) - das ist
    die "Source of Authority", die Hyperspin frueher mit seinen
    XML-Datenbanken pro System bereitgestellt hat: nur tatsaechlich
    katalogisierte, offiziell erschienene Spiele, keine Hacks/Homebrew/
    unbekannten Dumps. Arbeitet rekursiv ueber die komplette
    Ordnerstruktur - leer gewordene Unterordner fallen weg.

    Sicherheitsnetz: Hat ein System UEBERHAUPT keine Metadaten (z.B.
    weil mister_gameinfo.py dafuer noch nie gelaufen ist), wird NICHT
    gefiltert - sonst wuerde die Liste faelschlich komplett leer
    werden, nur weil noch keine Datenbank geladen wurde."""
    if not syskey or not (node["folders"] or node["items"]):
        return (name, node, syskey)
    if not _node_has_any_meta(node, syskey):
        return (name, node, syskey)
    return (name, _filter_node_curated(node, syskey), syskey)

CURATED_FLAG = "/media/fat/frontend/curated_only"
ATTRACT_DISABLED_FLAG = "/media/fat/frontend/attract_disabled"
ATTRACT_DELAY_FILE = "/media/fat/frontend/attract_delay"
# NEUES FEATURE (Nutzerwunsch: "fuer denn attract Modus eventuell aus
# nur an und aus zu machen noch eine Einstellung dabei damit man sich
# selber aussuchen kann ab wieviel Minuten der anfaengt"): bisher war
# die Verzoegerung mit ATTRACT_IDLE_SECONDS = 90 fest verdrahtet, nur
# AN/AUS liess sich einstellen (siehe attract_enabled()). Jetzt
# zusaetzlich einstellbar - gleiches Muster wie die bestehende
# Zeitzonen-Einstellung (load/save/cycle-Dreiklang mit einer festen
# Schrittliste).
ATTRACT_DELAY_STEPS = [30, 60, 90, 120, 180, 300, 600, 900]   # Sekunden

def load_attract_delay():
    try:
        with open(ATTRACT_DELAY_FILE) as f:
            val = int(f.read().strip())
            return val if val in ATTRACT_DELAY_STEPS else 90
    except (OSError, ValueError):
        return 90   # bisheriger fester Standardwert bleibt der Default

def save_attract_delay(seconds):
    try:
        os.makedirs(os.path.dirname(ATTRACT_DELAY_FILE), exist_ok=True)
        with ATOMAR.datei(ATTRACT_DELAY_FILE) as f:
            f.write(str(seconds))
    except OSError:
        pass

def cycle_attract_delay():
    """Naechsten Wert in ATTRACT_DELAY_STEPS waehlen (wrap-around).
    Liefert den neuen Wert in Sekunden."""
    current = load_attract_delay()
    try:
        idx = ATTRACT_DELAY_STEPS.index(current)
    except ValueError:
        idx = -1
    new_val = ATTRACT_DELAY_STEPS[(idx + 1) % len(ATTRACT_DELAY_STEPS)]
    save_attract_delay(new_val)
    return new_val

# NEUES FEATURE (Build 113, uebernommen von Degauss - dort laesst sich
# Randbreite und Bildlage im Menue einstellen).
#
# Bei uns standen die beiden Werte bisher als feste Zahlen im Quelltext
# (OVERSCAN_X = 7, OVERSCAN_Y = 5 in frontend.py). Auf HDMI ist das
# unkritisch, auf einer Roehre nicht: jede Bildroehre sitzt anders,
# manche schneiden rechts mehr ab als links, und wer das korrigieren
# wollte, musste bisher Python editieren.
#
# Prozent statt Bildpunkte, weil die Werte so fuer CRT und HDMI
# gleichermassen gelten - genau dafuer waren sie von Anfang an in
# Prozent gerechnet.
OVERSCAN_FILE = "/media/fat/frontend/overscan"
OVERSCAN_X_STD = 7           # dieselben Werte wie bisher im Quelltext
OVERSCAN_Y_STD = 5
OVERSCAN_STUFEN = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15)

def overscan_lesen():
    """(x, y) in Prozent - die Vorgabe, wenn nichts gespeichert ist."""
    try:
        roh = open(OVERSCAN_FILE).read().split(",")
        x, y = int(roh[0]), int(roh[1])
    except (OSError, ValueError, IndexError):
        return OVERSCAN_X_STD, OVERSCAN_Y_STD
    # Eine von Hand verstellte Datei darf das Bild nicht unbrauchbar
    # machen - ein Rand von 40 % liesse praktisch nichts uebrig.
    if not (0 <= x <= 20 and 0 <= y <= 20):
        return OVERSCAN_X_STD, OVERSCAN_Y_STD
    return x, y

@_nach_aenderung
def overscan_schreiben(x, y):
    try:
        os.makedirs(os.path.dirname(OVERSCAN_FILE), exist_ok=True)
        with ATOMAR.datei(OVERSCAN_FILE) as f:
            f.write("%d,%d" % (x, y))
    except OSError:
        pass

def overscan_weiter(achse):
    """Naechste Stufe fuer 'x' oder 'y' waehlen (wrap-around).
    Liefert das neue Paar (x, y)."""
    x, y = overscan_lesen()
    aktuell = x if achse == "x" else y
    try:
        idx = OVERSCAN_STUFEN.index(aktuell)
    except ValueError:
        idx = -1
    neu = OVERSCAN_STUFEN[(idx + 1) % len(OVERSCAN_STUFEN)]
    if achse == "x":
        x = neu
    else:
        y = neu
    overscan_schreiben(x, y)
    return x, y

# NEUES FEATURE (Nutzerwunsch: "kann man bei zufalls zock wenn man
# spiele zieht noch ein ziehungssound einbauen? der abgespielt wird bis
# die spiele erscheinen!").
#
# WARUM DARAUS EINE EINSTELLUNG WURDE und nicht nur ein Sound: das
# Ziehen selbst dauert nichts. Drei Spiele aus einer gemischten Liste
# zu nehmen ist eine Listenoperation; was ueberhaupt Zeit braucht, sind
# die drei Cover, und die liegen bei warmem Zwischenspeicher in
# Millisekunden da. Ein Ziehungssound haette also nach einem Bruchteil
# einer Sekunde abgebrochen - und der Sound des Nutzers ist 7,9
# Sekunden lang.
#
# Deshalb gibt es eine SPANNUNGSPHASE: nach dem Druck auf "Neu ziehen"
# laeuft fuer diese Zeit eine Ziehung ueber den Schirm (wechselnde
# Titel, wie bei einem Rad), der Sound laeuft dazu, und danach stehen
# die drei Spiele da. Das ist bewusst Wartezeit, die es vorher nicht
# gab - darum ist sie einstellbar UND abschaltbar, und 0 stellt genau
# das Verhalten von vorher wieder her (kein Warten, kein Sound).
#
# Gleiches Muster wie die Attract-Verzoegerung darueber: Lesen,
# Schreiben, Weiterschalten mit einer festen Stufenliste.
ZIEHUNG_SPANNUNG_FILE = "/media/fat/frontend/ziehung_spannung"
ZIEHUNG_SPANNUNG_STUFEN = (0, 1000, 2000, 3000, 5000)   # Millisekunden
ZIEHUNG_SPANNUNG_STD = 2000

def load_ziehung_spannung():
    """Dauer der Spannungsphase in Millisekunden; 0 = aus."""
    try:
        with open(ZIEHUNG_SPANNUNG_FILE) as f:
            val = int(f.read().strip())
    except (OSError, ValueError):
        return ZIEHUNG_SPANNUNG_STD
    # Eine von Hand verstellte Datei darf den Bildschirm nicht
    # minutenlang blockieren - deshalb nur bekannte Stufen.
    return val if val in ZIEHUNG_SPANNUNG_STUFEN else ZIEHUNG_SPANNUNG_STD

def save_ziehung_spannung(ms):
    try:
        os.makedirs(os.path.dirname(ZIEHUNG_SPANNUNG_FILE), exist_ok=True)
        with ATOMAR.datei(ZIEHUNG_SPANNUNG_FILE) as f:
            f.write(str(int(ms)))
    except OSError:
        pass

def cycle_ziehung_spannung():
    """Naechste Stufe waehlen (wrap-around). Liefert den neuen Wert."""
    current = load_ziehung_spannung()
    try:
        idx = ZIEHUNG_SPANNUNG_STUFEN.index(current)
    except ValueError:
        idx = -1
    neu = ZIEHUNG_SPANNUNG_STUFEN[(idx + 1) % len(ZIEHUNG_SPANNUNG_STUFEN)]
    save_ziehung_spannung(neu)
    return neu

def format_attract_delay(seconds):
    """z.B. '30s', '2min', '10min' - fuer die Menu-Beschriftung."""
    if seconds < 60:
        return "%ds" % seconds
    if seconds % 60 == 0:
        return "%dmin" % (seconds // 60)
    return "%.1fmin" % (seconds / 60)

ATTRACT_IDLE_SECONDS = 90   # so lange ohne Eingabe, bevor der Attract-
                            # Modus (Bildschirmschoner) automatisch startet
                            # - BLEIBT als Standardwert/Sicherheitsnetz
                            # bestehen (siehe load_attract_delay()), wird
                            # aber nicht mehr direkt fuer den eigentlichen
                            # Check verwendet (siehe next_action()).
ATTRACT_CHANGE_SECONDS = 6  # wie lange ein Spiel im Attract-Modus gezeigt wird
COVER_SETTLE = 0.15         # s nach letzter Eingabe, bis waehrend des
                            # Scrollens uebersprungene Cover nachgeladen
                            # werden (haelt das Scrollen selbst fluessig)

# NEUES FEATURE (Nutzerwunsch: "kann man das Vsync-Warten beim Scrollen
# weglassen, um schneller zu werden? Will ich probieren" - AUSDRUECKLICH
# vom Nutzer angefragter Kompromiss, nicht unilateral entschieden): siehe
# ausfuehrliche Begruendung/Risiko-Erklaerung bei flip()/flip_rows() in
# fe/framebuffer.py. Standard AUS (bewusster Opt-in) - Bildriss-Risiko
# soll niemand ungefragt bekommen, der einfach nur aktualisiert.
FAST_SCROLL_ENABLED_FLAG = "/media/fat/frontend/fast_scroll_enabled"

# NEU (Build 215, Nutzer-Rueckmeldung: "das scrollen koennte echt
# ueberall ob nach links rechts oben unten viel schneller sein").
#
# Standard AN, und das ist der Unterschied zum Schalter darueber: dort
# geht es um einen KOMPROMISS (Bildriss gegen Zeit), den niemand
# ungefragt bekommen soll. Hier geht es um dasselbe Bild mit weniger
# kopierten Bytes - gemessen der Faktor acht (siehe flip_rechtecke() in
# fe/framebuffer.py). Es gibt nichts abzuwaegen, und deshalb ist es an.
#
# Die Datei ist trotzdem da, und zwar aus EINEM Grund: kurze Zeilen
# koennten auf echter Hardware je Byte teurer sein als lange. Sollte
# sich das zeigen, ist es ein "touch" und kein Update:
#
#     touch /media/fat/frontend/rechteck_flip_aus
#
# Die Zahl dazu liefern die Abschnitte H und I des Benchs.
RECHTECK_FLIP_AUS_FLAG = "/media/fat/frontend/rechteck_flip_aus"

# MESSGEGENSTAND (Build 181), kein Feature - siehe
# _flip_haeppchenweise() in fe/framebuffer.py. Standard AUS.
#
# Ein Vollbild sind auf 1080p 7,9 MB, geschrieben in EINEM Zug
# (gemessen 12,6 ms). Die Vermutung: der Scaler bekommt in dieser Zeit
# seine Zeilen nicht, unsere Anzeige-Ebene faellt fuer ein bis zwei
# Bilder aus, und darunter wird MiSTers eigenes Bild sichtbar - das
# gemeldete Zucken. Mit dieser Datei wird dasselbe Bild in Haeppchen
# geschrieben.
#
#     touch /media/fat/frontend/flip_haeppchen      # 16 Stuecke
#     echo "16:200" > /media/fat/frontend/flip_haeppchen
#            ^ Stuecke  ^ Mikrosekunden Pause dazwischen
#
# GELESEN WIRD DIE DATEI NUR BEIM START, nicht je Bild - der Schalter
# aendert sich zur Laufzeit nicht, und eine Kartenabfrage je Bild war
# schon einmal ein Fehler (siehe Build 135). Zum Vergleichen zweier
# Laeufe ohne Datei gibt es DRAGEND_FLIP_HAEPPCHEN.
FLIP_HAEPPCHEN_FLAG = "/media/fat/frontend/flip_haeppchen"

# MESSGEGENSTAND (Build 182), kein Feature - siehe
# _rueckleser_pruefen() in fe/framebuffer.py. Standard AUS.
#
# ERGEBNIS zum Haeppchen-Schalter oben: er hat NICHTS geaendert. Mit
# 16 Stuecken und 500 us Pause brauchte der Flip 34 ms statt 12,6 -
# dreimal so entzerrt, und das Zucken blieb. Der Speicherdurchsatz
# ist damit als Ursache erledigt, ebenso der Cover-Weg (es zuckt auch
# in Kategorien ohne ein einziges Cover).
#
# Uebrig bleiben zwei Moeglichkeiten, die einander ausschliessen:
# jemand SCHREIBT in den Bildspeicher hinein, oder die Anzeige-Ebene
# wird WEGGESCHALTET. Der Rueckleser merkt sich beim Schreiben ein
# paar Zeilen und vergleicht sie beim naechsten Bild mit dem, was
# dort jetzt steht. Abweichung = geschrieben. Nie eine Abweichung,
# waehrend es sichtbar zuckt = weggeschaltet.
#
#     touch /media/fat/frontend/flip_rueckleser    # 8 Proben-Zeilen
#     echo "16" > /media/fat/frontend/flip_rueckleser
#
# Gelesen wird die Datei nur beim Start. Zum Vergleichen ohne Datei
# gibt es DRAGEND_FLIP_RUECKLESER. Die Treffer stehen im Log
# (/tmp/frontend.log), hoechstens eine Zeile je Sekunde.
RUECKLESER_FLAG = "/media/fat/frontend/flip_rueckleser"
FAST_SCROLL_WINDOW = 0.15   # s nach letzter Eingabe, in der Vsync beim
                            # Scrollen uebersprungen wird (danach: normal
                            # synchronisiert, kein Tearing im Ruhezustand) -
                            # bewusst derselbe Wert wie COVER_SETTLE, beide
                            # beschreiben dasselbe "gerade aktiv am
                            # Scrollen"-Zeitfenster.

# NEUES FEATURE (Build 138, Nutzerwunsch: "ich haette gerne mal
# ausprobiert, ob wir in der Listenansicht das Cover sofort anzeigen
# lassen - in der Galerie klappt das ja mittlerweile sehr gut").
#
# Worum es geht: in der Liste wird die GANZE Cover-Spalte waehrend des
# Scrollens ausgelassen - unabhaengig davon, ob das Cover schon fertig
# im Speicher liegt oder nicht. Das stammt aus Build 89/96, als jeder
# Panel-Aufbau noch teuer war und ein nicht zwischengespeichertes Cover
# im Zeichenweg bis zu 1,2 Sekunden kosten konnte.
#
# Die Galerie macht es seit Build 125 feiner: sie zeichnet immer, und
# nur das EINZELNE nicht fertige Cover wird uebersprungen (und an den
# zweiten Kern gegeben, siehe ArtCache._auslagern_versuchen()). Liegt
# es im Speicher, ist es sofort da. Genau das ist der Unterschied, den
# der Nutzer beschreibt.
#
# Standard AUS, damit ein Update niemandem ungefragt das Scrollgefuehl
# aendert - wer es probieren will, schaltet es im System-Menue ein und
# sieht es sofort, ohne Neustart.
COVER_SOFORT_FLAG = "/media/fat/frontend/cover_sofort_enabled"

# NEUES FEATURE (Build 143, Nutzerfrage: "kann man das nicht einmalig
# auf dem MiSTer als Option unter System laufen lassen, oder es gleich
# bei Miniaturen vorbereiten mit drin?").
#
# Gemeint sind die JPEG-Arbeitskopien aus Build 129. Sie machen aus
# einem Cover, das beim Verkleinern 353-410 ms kostet, eines mit
# 71-85 ms - gemessen im Geraete-Profil des Nutzers.
#
# Die zweite Haelfte der Frage ist die bessere: "Miniaturen
# vorbereiten" dekodiert jedes PNG ohnehin in voller Groesse, weil
# libpng nicht verkleinert dekodieren kann. Die Bildpunkte liegen also
# schon im Speicher - die Arbeitskopie kostet dann nur noch das
# JPEG-Kodieren, nicht das Dekodieren. Ein eigener Durchlauf muesste
# beides tun und waere damit grob doppelt so teuer.
#
# Standard AUS, weil es DATEIEN IN DIE COVER-ORDNER SCHREIBT. Alles,
# was ungefragt auf der Karte des Nutzers Dateien anlegt, gehoert
# hinter einen Schalter - und nur in unsere eigenen Ordner, nie in die
# fremde Datenbank unter /media/fat/docs (siehe dortiger Kommentar in
# fe/art.py: "WIR SCHREIBEN DORT NIE HIN").
ARBEITSKOPIEN_FLAG = "/media/fat/frontend/arbeitskopien_enabled"

# FREMDE ARTWORK-/DATENQUELLE (Build 115). Gemeint ist die
# Handbuch-/Artwork-Datenbank unter /media/fat/docs, die viele Nutzer
# ueber den MiSTer-Downloader installiert haben, ohne es zu merken -
# beim Nutzer lagen dort 21.198 Cover und eine vollstaendige
# Spieledaten-Tabelle, ungenutzt.
#
# Standard AN, und das ist anders als beim Turbo-Scroll oben bewusst
# so: der Pfad wird ausschliesslich als RUECKFALL benutzt. Er kann
# also nur dort etwas zeigen, wo bisher "kein Artwork" stand, und
# nichts ersetzen, was jemand selbst hingelegt hat. Wer ihn trotzdem
# nicht will (etwa weil ihm die fremden Cover nicht gefallen), schaltet
# ihn hier ab.
FREMDQUELLEN_AUS_FLAG = "/media/fat/frontend/fremdquellen_aus"


def fremdquellen_enabled():
    return not os.path.exists(FREMDQUELLEN_AUS_FLAG)


@_nach_aenderung
def toggle_fremdquellen():
    if fremdquellen_enabled():
        try:
            os.makedirs(os.path.dirname(FREMDQUELLEN_AUS_FLAG), exist_ok=True)
            open(FREMDQUELLEN_AUS_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(FREMDQUELLEN_AUS_FLAG)
        except OSError:
            pass


def fast_scroll_enabled():
    # GEAENDERT (Build 135): ueber den kurzlebigen Zwischenspeicher.
    # Diese Pruefung lief bei JEDEM Bild, also auch bei jedem einzelnen
    # Scrollschritt - ein Kartenzugriff fuer einen Schalter, den nur
    # das Menue aendert. Siehe fe/zwischenspeicher.py.
    # Der Schluessel enthaelt den PFAD, nicht nur einen Namen: Tests
    # (und die Umschaltung CRT/HDMI) biegen solche Konstanten um, und
    # ein Wert, der unter dem alten Pfad gemerkt wurde, waere danach
    # schlicht falsch. Genau darueber ist tools/test_cover_prewarm.py
    # beim Bauen gestolpert.
    return _hole(("fast_scroll", FAST_SCROLL_ENABLED_FLAG),
                 lambda: os.path.exists(FAST_SCROLL_ENABLED_FLAG))


# NEU (Build 219): das Fuellen von Flaechen in C (fb.rect() und die
# Karte mit Schatten, siehe rechtecke_farben() in c/dragend.c).
#
# Standard AN, und der Schalter hat einen anderen Grund als die beiden
# darueber: hier ist NICHT die Wirkung unsicher, sondern ihre GROESSE.
# Auf dem Entwicklungsrechner ist C exakt gleich schnell wie Python
# (0,53 gegen 0,51 ms auf 700x900) - dort ist eine Zuweisung je Bildzeile
# ohnehin fast umsonst. Auf dem DE10-Nano kostet dieselbe Zuweisung
# gemessen rund 0,009 ms (Abschnitt I), bei 900 Zeilen also 8 ms, und
# genau die nimmt C weg. Erwartet ist damit etwa der Faktor zwei -
# bestaetigt oder widerlegt wird das von Abschnitt I, Teil 3.
#
# Sollte es dort NICHT lohnen, ist der Weg zurueck ein "touch":
#
#     touch /media/fat/frontend/flaechen_c_aus
#
# WIRKT NACH EINEM NEUSTART des Frontends, und das ist Absicht: der
# Haken wird einmal beim Laden gesetzt. Eine Abfrage je Aufruf waere
# genau die Sorte stiller Kosten, gegen die Build 212 angetreten ist -
# fb.rect() laeuft einige hundert Mal je Seitenaufbau.
FLAECHEN_C_AUS_FLAG = "/media/fat/frontend/flaechen_c_aus"


def flaechen_c_enabled():
    """Darf das Fuellen von Flaechen in C laufen? Standard ja.

    Wird EINMAL beim Laden gefragt (siehe FLAECHEN_C_AUS_FLAG), nicht je
    Aufruf - deshalb hier auch ohne den kurzlebigen Zwischenspeicher."""
    return not os.path.exists(FLAECHEN_C_AUS_FLAG)


def rechteck_flip_enabled():
    """Duerfen die Kachelansichten nur RECHTECKE auf den Schirm bringen?

    Standard AN - siehe RECHTECK_FLIP_AUS_FLAG oben. Ueber denselben
    kurzlebigen Zwischenspeicher wie fast_scroll_enabled(), aus
    demselben Grund: die Frage faellt bei JEDEM Scrollschritt an, und
    ein Kartenzugriff je Schritt ist genau die Sorte stiller Kosten,
    gegen die Build 212 angetreten ist."""
    return not _hole(("rechteck_flip_aus", RECHTECK_FLIP_AUS_FLAG),
                     lambda: os.path.exists(RECHTECK_FLIP_AUS_FLAG))

def arbeitskopien_enabled():
    """Sollen beim Vorbereiten JPEG-Arbeitskopien entstehen?
    Siehe ARBEITSKOPIEN_FLAG oben."""
    return _hole(("arbeitskopien", ARBEITSKOPIEN_FLAG),
                 lambda: os.path.exists(ARBEITSKOPIEN_FLAG))


@_nach_aenderung
def toggle_arbeitskopien():
    if arbeitskopien_enabled():
        try:
            os.remove(ARBEITSKOPIEN_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(ARBEITSKOPIEN_FLAG), exist_ok=True)
            open(ARBEITSKOPIEN_FLAG, "w").close()
        except OSError:
            pass


def cover_sofort_enabled():
    """Soll die Cover-Spalte der Liste auch WAEHREND des Scrollens
    gezeichnet werden? Siehe COVER_SOFORT_FLAG oben.

    Ueber denselben kurzlebigen Zwischenspeicher wie
    fast_scroll_enabled() - die Abfrage liegt im Zeichenweg und lief
    sonst je Scrollschritt einmal auf die SD-Karte. Der Schluessel
    enthaelt den Pfad, aus demselben Grund wie dort."""
    return _hole(("cover_sofort", COVER_SOFORT_FLAG),
                 lambda: os.path.exists(COVER_SOFORT_FLAG))


# Build 197: der Aufschub der Artbox im Hauptmenue (Build 196) laesst
# sich EINZELN abschalten.
#
# Warum nicht einfach COVER_SOFORT_FLAG dafuer nehmen, der den Aufschub
# ohnehin aufhebt: der schaltet ZWEI Dinge gleichzeitig um (auf Seite 1
# auch das Cover-Panel). Wer nachmessen will, ob eine Beobachtung an
# Build 196 haengt, braucht einen Schalter, der nur das eine anfasst -
# sonst ist die Messung wertlos. Genau diese Sorte Doppelaenderung hat
# mich in dieser Sitzung mehrfach an die falsche Stelle geschickt.
#
# Standard AUS, also Aufschub AN.
ARTBOX_AUFSCHUB_AUS_FLAG = "/media/fat/frontend/artbox_aufschub_aus"


def artbox_aufschub_aus():
    """Soll das Abzeichen im Hauptmenue auch bei gehaltener Taste bei
    JEDEM Schritt neu gezeichnet werden (Verhalten vor Build 196)?

    Ueber denselben kurzlebigen Zwischenspeicher wie die beiden
    Schalter darueber - die Abfrage liegt im Zeichenweg."""
    return _hole(("artbox_aufschub_aus", ARTBOX_AUFSCHUB_AUS_FLAG),
                 lambda: os.path.exists(ARTBOX_AUFSCHUB_AUS_FLAG))


RASTER_KLEIN_FLAG = "/media/fat/frontend/raster_klein"


def raster_gross():
    """Zeigt die Rasteransicht GROSSE Kacheln? Ab Build 211 der
    Standard - der Schalter dreht sich um und heisst jetzt
    raster_klein.

    GESCHICHTE IN DREI ZEILEN. Build 210 hat die grossen Kacheln
    probeweise gebaut, mit Flagdatei raster_gross und Standard aus.
    Urteil des Nutzers: "das mit denn gross kacheln uebernehmen wir
    fest!" - also Standard AN. Die alte Flagdatei wird nicht mehr
    gelesen; wer zurueck will, legt raster_klein an.

    DIE ARITHMETIK, nachgerechnet statt gehofft. Die Rasterflaeche ist
    bei 1080p 1652x741 Punkte. Die Galerie zeigt ihr grosses Bild in
    342x456 - davon passt in 741 Punkte Hoehe nur EINE Reihe, also vier
    Kacheln. Bei ZWEI Reihen bleibt je Kachel (741-6)/2 = 367 Punkte
    Hoehe, bei 3:4 also 275 Breite - und damit passen fuenf hinein:

        klein        7x3 = 21 Kacheln, Cover 176x235
        gross        5x2 = 10 Kacheln, Cover 270x361
        Galerie                        gross 342x456

    Es sind also 10 statt der erhofften 8, und die Kachel ist 79 % der
    Galerie-Groesse.

    WAS ES KOSTET, und das ist keine Kleinigkeit: 270x361 ist eine
    andere Kastengroesse als die 176x235 von vorher, und der
    Miniaturen-Cache traegt den Kasten im Schluessel (siehe
    _thumb_cache_key() in fe/art.py). Nach dem Umstieg ist also fuer
    jedes Spiel eine Miniatur neu zu rechnen - einmal "Miniaturen
    vorbereiten" im Systemmenue laufen lassen, dann ist es warm. Die
    alten Miniaturen bleiben liegen, ein Rueckweg kostet daher nichts.

        touch /media/fat/frontend/raster_klein     # zurueck zu 7x3
        rm    /media/fat/frontend/raster_klein     # wieder gross

    Ueber denselben kurzlebigen Zwischenspeicher wie die Schalter
    darueber - die Abfrage liegt im Zeichenweg."""
    return not _hole(("raster_klein", RASTER_KLEIN_FLAG),
                     lambda: os.path.exists(RASTER_KLEIN_FLAG))


@_nach_aenderung
def toggle_cover_sofort():
    if cover_sofort_enabled():
        try:
            os.remove(COVER_SOFORT_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(COVER_SOFORT_FLAG), exist_ok=True)
            open(COVER_SOFORT_FLAG, "w").close()
        except OSError:
            pass


@_nach_aenderung
def toggle_fast_scroll():
    if fast_scroll_enabled():
        try:
            os.remove(FAST_SCROLL_ENABLED_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(FAST_SCROLL_ENABLED_FLAG), exist_ok=True)
            open(FAST_SCROLL_ENABLED_FLAG, "w").close()
        except OSError:
            pass


# ENTFERNT (Build 102). Hier stand der Schalter fuer das
# Scroll-Blitting aus Build 96, zusammen mit der ausfuehrlichen
# Begruendung, warum er trotz enttaeuschender Messung erst einmal drin
# blieb: "Die Entwicklungsumgebung ist nicht das Geraet. Bestaetigt
# sich die Messung dort, gehoert der ganze Pfad geloescht."
#
# Er hat sich bestaetigt - auf dem Geraet wie hier. Nachgemessen in
# allen drei Aufloesungen kostet das Verschieben mehr, als es spart
# (CRT 0.50 -> 0.65 ms, 720p 1.25 -> 1.63 ms, HDMI 2.04 -> 2.84 ms).
# Der Grund steht ausfuehrlich an der Stelle in frontend.py, an der
# der Pfad frueher aufgerufen wurde. Mit dem Schalter faellt auch das
# flache Vignetten-Band weg, das nur seinetwegen existierte.

# NEUES FEATURE (Nutzerwunsch: "eventuell unter System und dann unter
# Optionen dafuer einen Schalter einbauen, der beim Neustart das an- und
# ausschaltet"): Groesse des Linux-Framebuffers ueber die MiSTer.ini
# steuern.
#
# HINTERGRUND (gemessen, nicht geschaetzt): der gesamte Aufwand eines
# Bildaufbaus - Hintergrund fuellen, Zeilen zeichnen, Text setzen,
# Hintergrund wiederherstellen UND die fertige Seite in den Framebuffer
# kopieren - haengt direkt an der Pixelzahl. Derselbe Seitenaufbau kostet
# im Profiling auf 1920x1080 rund das Sechsfache von 320x240. MiSTer kann
# den Linux-Framebuffer kleiner betreiben und per Hardware wieder auf die
# Ausgabeaufloesung hochskalieren - bei halber Groesse sind das ein
# Viertel der Pixel, bei einem Viertel sogar ein Sechzehntel, ohne dass am
# Frontend selbst irgendetwas geaendert werden muss (die Geometrie wird
# beim Start aus /sys/class/graphics/fb0 gelesen, das Layout skaliert
# automatisch mit).
#
# Der Preis ist ehrlich zu nennen: das Bild wird sichtbar weicher bzw.
# kloetziger, weil die Hardware wieder hochrechnet. Deshalb bewusst als
# Menuepunkt zum Ausprobieren statt als stille Voreinstellung - Standard
# bleibt die volle Groesse.
#
# Die Einstellung ist ein GLOBALER Schluessel der MiSTer.ini (also vor der
# ersten [Sektion]) - bewusst NICHT im [Menu]-Block, den der CRT-Schalter
# oben komplett anlegt und wieder entfernt; sonst wuerde ein
# CRT-Umschalten diese Einstellung stillschweigend mit loeschen.
FB_SIZE_STEPS = [0, 2, 4]   # 0 = volle Groesse (MiSTer-Standard/automatisch),
                            # 2 = halbe Aufloesung, 4 = ein Viertel
                            # (Werte laut MiSTer.ini: "0 - automatic,
                            # 1 - full size, 2 - 1/2 of resolution,
                            # 4 - 1/4 of resolution")

_FB_SIZE_RE = re.compile(r"^[ \t]*fb_size[ \t]*=[ \t]*([0-9]+)",
                         re.MULTILINE)

# In WELCHE Sektion der Schluessel gehoert.
#
# BUGFIX (Nutzer-Rueckmeldung: "ich merke da keinen Unterschied, egal was
# ich auswaehle und dann Neustart mache"): die erste Fassung schrieb
# fb_size VOR die erste [Sektion], in der Annahme, es gaebe in der
# MiSTer.ini so etwas wie einen "globalen Teil". Den gibt es NICHT - im
# ini-Parser des MiSTers (cfg.cpp, ini_parse()) startet die Variable
# 'section' auf 0, und Zeilen werden nur ausgewertet, solange eine
# Sektion aktiv ist ("else if (section) ini_parse_var(line);"). Alles vor
# der ersten Sektionszeile wird also STILLSCHWEIGEND VERWORFEN - die
# Einstellung kam nie beim MiSTer an, deshalb sah jede Stufe gleich aus.
#
# Die allgemeine Sektion heisst [MiSTer] und passt laut ini_get_section()
# immer (fester Namensvergleich, unabhaengig vom geladenen Core). Genau
# dorthin gehoert der Schluessel. Bewusst NICHT nach [Menu]: den Block
# legt der CRT-Schalter komplett an und entfernt ihn wieder, die
# Einstellung waere beim naechsten CRT-Umschalten stillschweigend weg.
FB_SIZE_SECTION = "MiSTer"


def _ini_split_section(ini, name):
    """Teilt den ini-Text in (davor, Inhalt der Sektion, danach).

    Der mittlere Teil ist der Inhalt der genannten Sektion OHNE deren
    Kopfzeile - also alles zwischen "[name]" und der naechsten
    Sektionszeile bzw. dem Dateiende. Fehlt die Sektion, ist der mittlere
    Teil None (der Aufrufer legt sie dann an).
    """
    m = re.search(r"^[ \t]*\[[ \t]*" + re.escape(name) + r"[ \t]*\][ \t]*\r?\n",
                  ini, re.MULTILINE | re.IGNORECASE)
    if m is None:
        return ini, None, ""
    start = m.end()
    m2 = re.search(r"^[ \t]*\[", ini[start:], re.MULTILINE)
    end = start + m2.start() if m2 else len(ini)
    return ini[:start], ini[start:end], ini[end:]


def fb_size_value():
    """Aktueller fb_size-Wert aus der [MiSTer]-Sektion der MiSTer.ini
    (0 wenn nicht gesetzt oder nicht lesbar - das entspricht dem
    MiSTer-Standard)."""
    try:
        ini = _mister_ini_lesen()
    except OSError:
        return 0
    _vor, mitte, _nach = _ini_split_section(ini, FB_SIZE_SECTION)
    if mitte is None:
        return 0
    m = _FB_SIZE_RE.search(mitte)
    if not m:
        return 0
    try:
        val = int(m.group(1))
    except ValueError:
        return 0
    return val if val in FB_SIZE_STEPS else 0


def set_fb_size(value):
    """fb_size in der [MiSTer]-Sektion der MiSTer.ini setzen. value=0
    entfernt die Zeile wieder (zurueck zum MiSTer-Standard). Rueckgabe:
    der neue Wert, oder None wenn die Datei nicht geschrieben werden
    konnte."""
    try:
        ini = _mister_ini_lesen()
    except OSError:
        return None
    vor, mitte, nach = _ini_split_section(ini, FB_SIZE_SECTION)
    if mitte is None:
        # Sektion fehlt - ohne sie wuerde der Schluessel wieder ins Leere
        # laufen (siehe Kommentar bei FB_SIZE_SECTION). Nur anlegen, wenn
        # ueberhaupt etwas gesetzt werden soll.
        if not value:
            return 0
        vor = ini.rstrip("\n")
        vor = (vor + "\n\n") if vor else ""
        vor += "[" + FB_SIZE_SECTION + "]\n"
        mitte, nach = "", ""
    # Bestehende Zeile(n) in der Sektion zuerst entfernen - so entsteht
    # auch bei mehrfach vorhandenem Schluessel ein eindeutiger Zustand.
    mitte = re.sub(r"^[ \t]*fb_size[ \t]*=[^\n]*\n?", "", mitte,
                   flags=re.MULTILINE)
    if value:
        if mitte and not mitte.endswith("\n"):
            mitte += "\n"
        mitte += "fb_size=%d\n" % value
    new_ini = vor + mitte + nach
    # Sicher schreiben (Sicherung, Temp-Datei, Rueck-Lesen, atomarer
    # Rename - siehe _mister_ini_schreiben): ein Abbruch mitten im
    # Schreiben darf die MiSTer.ini nicht zerstoeren.
    if not _mister_ini_schreiben(new_ini):
        return None
    return value


def cycle_fb_size():
    """Naechsten Wert aus FB_SIZE_STEPS waehlen (wrap-around).
    Rueckgabe: der neue Wert, oder None bei Schreibfehler."""
    current = fb_size_value()
    try:
        idx = FB_SIZE_STEPS.index(current)
    except ValueError:
        idx = -1
    return set_fb_size(FB_SIZE_STEPS[(idx + 1) % len(FB_SIZE_STEPS)])


def fb_size_label_key(value=None):
    """Uebersetzungs-Schluessel fuer die Menuezeile zum aktuellen Wert."""
    if value is None:
        value = fb_size_value()
    return {2: "sys_fb_size_half", 4: "sys_fb_size_quarter"}.get(
        value, "sys_fb_size_full")


# ENTFERNT (Build 77, Nutzerwunsch: "F4 kann raus komplett, auch der
# Schalter unter System, weil die Funktion ja nicht geht").
#
# Hier stand der F4-Schnellstart: ein eigener Hintergrund-Waechter
# (frontend/f4_hotkey.py), der beim Booten die Eingabegeraete mitlas
# und das Frontend startete, sobald im MiSTer-OSD F4 gedrueckt wurde -
# gedacht fuer alle, die keinen Autostart eingerichtet haben.
#
# In der Sandbox und in der Tastenerkennung auf dem Geraet lief er
# nachweislich ("Taste gedrueckt: Code 62" im Log des Nutzers), im
# Alltag hat er beim Nutzer trotzdem nie zuverlaessig getan, was er
# sollte. Statt weiter daran zu suchen, faellt er ersatzlos weg: der
# Autostart-Schalter (siehe unten) erfuellt denselben Zweck ohne
# zusaetzlichen Dauerprozess, der bei jedem Boot alle Eingabegeraete
# mitliest.
#
# Die Installer und Frontend_Update.sh raeumen die Startzeile aus
# /media/fat/linux/user-startup.sh sowie die zurueckgebliebenen
# Dateien bei bestehenden Installationen aktiv weg - sonst startete
# dort bei jedem Boot ein Waechter, den es nicht mehr gibt.


# NEUES FEATURE (Nutzerfrage: "ist da jetzt quasi ein Schalter unter
# System/Optionen drin, der den Autostart an- und ausschaltbar macht?" -
# war bis dahin NEIN: der Autostart wurde einmalig beim Installieren
# eingerichtet und liess sich danach nur per SSH wieder loswerden).
#
# WARUM NICHT die vorhandene "disable"-Datei
# ---------------------------------------------------------------
# /media/fat/frontend/disable gibt es laengst - die prueft aber AUCH
# Frontend_Start.sh. Damit waere alles aus, auch der manuelle Start -
# das genaue Gegenteil des Wunsches ("Autostart aus, aber von Hand
# starten koennen").
#
# WAS HIER PASSIERT - und warum das die heikelste Stelle im Projekt ist
# ---------------------------------------------------------------
# Auf ausdruecklichen Wunsch wird die Zeile WIRKLICH aus
# /media/fat/linux/user-startup.sh entfernt (statt sie nur ueber eine
# Schalterdatei wirkungslos zu machen). Diese Datei gehoert dem MiSTer,
# und ein kaputter Inhalt legt den naechsten Boot lahm. Deshalb wird
# hier deutlich mehr Aufwand getrieben als bei jedem anderen Schalter:
#
#   1. Vor der ERSTEN Aenderung wird eine Sicherheitskopie angelegt
#      (user-startup.sh.dragend_backup) - einmalig, sie wird nie
#      ueberschrieben, damit sie den Originalzustand bewahrt.
#   2. Geschrieben wird NIE in die Zieldatei selbst, sondern in eine
#      Nebendatei im GLEICHEN Verzeichnis, die anschliessend per
#      os.replace() darueber geschoben wird. Das ist auf demselben
#      Dateisystem ein atomarer Vorgang: entweder die alte oder die
#      neue Fassung ist da, niemals eine halb geschriebene.
#   3. Vor dem Umbenennen wird der neue Inhalt zurueckgelesen und
#      geprueft (Shebang vorhanden, gewuenschte Aenderung tatsaechlich
#      drin). Faellt die Pruefung durch, wird die Nebendatei verworfen
#      und die Zieldatei bleibt unangetastet.
#   4. Alle anderen Zeilen bleiben zeichengenau erhalten - alles, was
#      der Nutzer sonst dort stehen hat, wird nicht angefasst.
USER_STARTUP_FILE = "/media/fat/linux/user-startup.sh"
AUTOSTART_MARKER = "frontend_boot.sh"
AUTOSTART_LINE = "/media/fat/frontend/frontend_boot.sh &"
_AUTOSTART_BACKUP = USER_STARTUP_FILE + ".dragend_backup"


def _startup_zeilen():
    """Inhalt von user-startup.sh als Zeilenliste, oder None wenn die
    Datei nicht lesbar ist."""
    try:
        with open(USER_STARTUP_FILE, "r", encoding="utf-8",
                  errors="surrogateescape") as f:
            return f.read().splitlines()
    except OSError:
        return None


def autostart_enabled():
    """True, wenn das Frontend beim Booten mitgestartet wird.

    Bewusst am tatsaechlichen Dateiinhalt abgelesen statt an einer
    eigenen Merkdatei: der Eintrag kann auch vom Installer, per SSH oder
    von Hand gesetzt/entfernt worden sein. Eine Merkdatei wuerde in dem
    Fall etwas anderes behaupten als der MiSTer tatsaechlich tut."""
    zeilen = _startup_zeilen()
    if not zeilen:
        return False
    for z in zeilen:
        s = z.strip()
        if s and not s.startswith("#") and AUTOSTART_MARKER in s:
            return True
    return False


@_nach_aenderung
def _startup_schreiben(neue_zeilen, pruefung):
    """Schreibt user-startup.sh sicher neu. Liefert True bei Erfolg.

    pruefung(text) muss True liefern, damit die neue Fassung ueberhaupt
    an ihren Platz geschoben wird - siehe Punkt 3 im Kopfkommentar."""
    verzeichnis = os.path.dirname(USER_STARTUP_FILE)
    text = "\n".join(neue_zeilen).rstrip("\n") + "\n"
    try:
        os.makedirs(verzeichnis, exist_ok=True)
        # Einmalige Sicherheitskopie des Originals
        if os.path.exists(USER_STARTUP_FILE) \
                and not os.path.exists(_AUTOSTART_BACKUP):
            # Build 423: ganz oder gar nicht (siehe MiSTer.ini oben)
            with open(USER_STARTUP_FILE, "rb") as q:
                _orig = q.read()
            with ATOMAR.datei(_AUTOSTART_BACKUP, "wb") as z:
                z.write(_orig)
            LOG("autostart: Sicherheitskopie angelegt: %s" % _AUTOSTART_BACKUP)
        tmp = USER_STARTUP_FILE + ".dragend_tmp"
        with open(tmp, "w", encoding="utf-8", errors="surrogateescape") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        # Zurueckgelesen pruefen, BEVOR die Datei an ihren Platz kommt
        with open(tmp, "r", encoding="utf-8", errors="surrogateescape") as f:
            zurueck = f.read()
        if not pruefung(zurueck):
            os.remove(tmp)
            LOG("autostart: Pruefung der neuen Fassung fehlgeschlagen - "
                "user-startup.sh bleibt unveraendert.")
            return False
        os.chmod(tmp, 0o755)
        os.replace(tmp, USER_STARTUP_FILE)     # atomar
        return True
    except OSError as e:
        LOG("autostart: Schreiben fehlgeschlagen: %s" % e)
        try:
            os.remove(USER_STARTUP_FILE + ".dragend_tmp")
        except OSError:
            pass
        return False


def set_autostart(an):
    """Autostart ein- oder ausschalten. Liefert True bei Erfolg.

    Wirkt ab dem naechsten Neustart - beim Booten liest MiSTer die Datei
    einmal, ein laufendes Frontend ist davon nicht betroffen."""
    zeilen = _startup_zeilen()
    if zeilen is None:
        if not an:
            # Keine Datei -> es gibt auch keinen Eintrag zu entfernen.
            return True
        zeilen = ["#!/bin/bash"]
    if an:
        if autostart_enabled():
            return True
        neu = list(zeilen)
        if not neu or not neu[0].startswith("#!"):
            neu.insert(0, "#!/bin/bash")
        neu.append(AUTOSTART_LINE)
        return _startup_schreiben(
            neu, lambda t: t.startswith("#!") and AUTOSTART_MARKER in t)
    # Ausschalten: NUR die Zeilen mit dem Marker fallen weg, alles
    # andere bleibt zeichengenau stehen.
    behalten = [z for z in zeilen if AUTOSTART_MARKER not in z]
    if len(behalten) == len(zeilen):
        return True                            # war schon aus
    if not behalten or not behalten[0].startswith("#!"):
        behalten.insert(0, "#!/bin/bash")
    return _startup_schreiben(
        behalten, lambda t: t.startswith("#!") and AUTOSTART_MARKER not in t)


@_nach_aenderung
def toggle_autostart():
    """Schaltet um. Liefert (erfolgreich, neuer_zustand)."""
    ziel = not autostart_enabled()
    ok = set_autostart(ziel)
    return ok, autostart_enabled()


# NEUES FEATURE (Nutzerwunsch: "vielleicht sollten wir das komplett
# rausnehmen, dass jeder wirklich das angezeigt bekommt, was er auch in
# seinen ROM-Ordnern sieht").
#
# Vorgeschichte: beim Einlesen liefen ZWEI Filter, immer, ohne Schalter
# und ohne Hinweis - _is_junk() (beta/proto/demo/sample/[b]/program/
# test/kiosk) und _is_japan_only(). Sie laufen VOR der kuratierten
# Liste, weshalb deren Abschalten nichts half: die Datei war da schon
# verworfen. Aufgefallen ist das an "Tetris (Japan) (En).gb", das
# nirgends auftauchte - weder mit noch ohne kuratierte Liste.
#
# Das eigentliche Problem war nicht die Filterregel, sondern dass sie
# unsichtbar war. Ein Nutzer sieht eine Datei im Ordner und im Frontend
# nicht, und nichts sagt ihm warum. Deshalb jetzt ein Schalter -
# und zwar STANDARDMAESSIG AUS, also standardmaessig wird nichts mehr
# weggefiltert. Das ist eine bewusste Verhaltensaenderung fuer alle:
# "zeig mir, was in meinen Ordnern liegt" ist die Erwartung, die
# niemanden ueberrascht. Wer die Aufraeumfunktion moechte, schaltet sie
# ein.
#
# Die Datei bedeutet also "Filter AN", nicht "abgeschaltet" - was
# standardmaessig aus ist, wird durch eine Datei eingeschaltet, nicht
# umgekehrt.
ROM_FILTER_FLAG = "/media/fat/frontend/rom_filter"


def rom_filter_enabled():
    """True, wenn Beta/Proto/Demo- und Nur-Japan-Titel beim Einlesen
    ausgefiltert werden sollen. Standard: False (nichts filtern)."""
    return os.path.exists(ROM_FILTER_FLAG)


@_nach_aenderung
def toggle_rom_filter():
    """Schaltet um. Liefert den NEUEN Zustand.

    WICHTIG: der Aufrufer MUSS danach die Spieleliste neu einlesen
    lassen - die Filter wirken beim Einlesen, nicht beim Anzeigen. Der
    Cache-Fingerabdruck enthaelt den Schalterzustand (siehe
    _games_signature() in fe/scan.py), ein Neustart wuerde also ohnehin
    neu einlesen; der Menuepunkt stoesst es sofort an."""
    if rom_filter_enabled():
        try:
            os.remove(ROM_FILTER_FLAG)
        except OSError as e:
            LOG("toggle_rom_filter: Loeschen fehlgeschlagen: %s" % e)
            return True
        return False
    try:
        d = os.path.dirname(ROM_FILTER_FLAG)
        if d:
            os.makedirs(d, exist_ok=True)
        open(ROM_FILTER_FLAG, "w").close()
    except OSError as e:
        LOG("toggle_rom_filter: Anlegen fehlgeschlagen: %s" % e)
        return False
    return True


# ---------------------------------------------------------------------------
# EINZELSPIEL-ORDNER AUFLOESEN (Build 156)
# ---------------------------------------------------------------------------
# Nutzer-Rueckmeldung: "meine psx roms liegen im ordner games/PSX dort
# bekomme ich nur die listenansicht. und cover erscheint nur wenn ich in
# denn ordner vom spiel reingehe. bei mega cd das gleiche und saturn
# auch."
#
# Die Ursache ist keine Panne, sondern zwei bewusste Entscheidungen, die
# sich hier unguenstig treffen: hat_artspalte() blendet die Cover-Spalte
# aus, wenn eine Liste NUR aus Ordnern besteht (Build 89, auf seinen
# eigenen Wunsch hin), und eine reine Ordnerauswahl faellt immer auf die
# Listenansicht zurueck (Build 122). Bei CD-Systemen liegt aber
# ueblicherweise jedes Spiel in einem eigenen Ordner, weil eine .cue
# mehrere .bin-Dateien mitbringt - die erste Ebene besteht also
# ausschliesslich aus Ordnern.
#
# Dieser Schalter loest einen Ordner auf, der GENAU EIN Spiel und keine
# Unterordner enthaelt: das Spiel steht dann direkt in der Liste. Die
# .bin-Dateien zaehlen dabei nicht mit, weil kein System sie als
# ROM-Endung fuehrt - sie waren fuer den Scanner noch nie sichtbar.
#
# Mehrteilige Spiele (zwei .cue im selben Ordner) bleiben Ordner. Das
# ist kein Kompromiss, sondern richtig: dort MUSS man auswaehlen.
#
# STANDARD AN. Anders als beim ROM-Filter wird hier nichts versteckt -
# es faellt nur eine Ebene weg, hinter der ohnehin immer genau dasselbe
# eine Spiel stand. Die Datei bedeutet deshalb "abgeschaltet".
# NEU (Build 175): scharf verkleinern statt weich.
#
# Standard bleibt das Flaechenmittel - es ist auf HDMI das bessere
# Bild und seit Build 118/155 sorgfaeltig optimiert. Die Datei
# bedeutet "scharf", nicht "weich": wer nichts tut, bekommt genau das
# bisherige Verhalten.
SCHARF_VERKLEINERN_FLAG = "/media/fat/frontend/verkleinern_scharf"


def scharf_verkleinern():
    """True, wenn Cover ohne Mitteln verkleinert werden sollen
    (Nearest-Neighbor). Standard: False."""
    return os.path.exists(SCHARF_VERKLEINERN_FLAG)


@_nach_aenderung
def toggle_scharf_verkleinern():
    """Schaltet um. Liefert den NEUEN Zustand.

    KEIN Neu-Einlesen noetig, und auch kein Leeren des
    Miniaturen-Caches: der Zustand steckt im Cache-Schluessel (siehe
    _thumb_cache_key() in fe/art.py). Beide Fassungen duerfen
    nebeneinander liegen - wer zurueckschaltet, hat seine alten
    Miniaturen sofort wieder da, statt sie neu rechnen zu muessen."""
    if scharf_verkleinern():
        try:
            os.remove(SCHARF_VERKLEINERN_FLAG)
        except OSError as e:
            LOG("toggle_scharf_verkleinern: Loeschen fehlgeschlagen: %s" % e)
            return True
        return False
    try:
        d = os.path.dirname(SCHARF_VERKLEINERN_FLAG)
        if d:
            os.makedirs(d, exist_ok=True)
        open(SCHARF_VERKLEINERN_FLAG, "w").close()
    except OSError as e:
        LOG("toggle_scharf_verkleinern: Anlegen fehlgeschlagen: %s" % e)
        return False
    return True


EINZELORDNER_AUS_FLAG = "/media/fat/frontend/einzelordner_aus"


def einzelordner_aufloesen():
    """True, wenn ein Ordner mit genau einem Spiel durch dieses Spiel
    ersetzt werden soll. Standard: True."""
    return not os.path.exists(EINZELORDNER_AUS_FLAG)


@_nach_aenderung
def toggle_einzelordner():
    """Schaltet um. Liefert den NEUEN Zustand.

    WICHTIG, genau wie bei toggle_rom_filter(): der Aufrufer MUSS
    danach neu einlesen lassen. Der Schalter wirkt beim Einlesen, nicht
    beim Anzeigen - er formt den Baum. Der Cache-Fingerabdruck traegt
    den Zustand mit (siehe _games_signature() in fe/scan.py), ein
    Neustart laese also ohnehin neu ein; der Menuepunkt stoesst es
    sofort an."""
    if einzelordner_aufloesen():
        try:
            d = os.path.dirname(EINZELORDNER_AUS_FLAG)
            if d:
                os.makedirs(d, exist_ok=True)
            open(EINZELORDNER_AUS_FLAG, "w").close()
        except OSError as e:
            LOG("toggle_einzelordner: Anlegen fehlgeschlagen: %s" % e)
            return True
        return False
    try:
        os.remove(EINZELORDNER_AUS_FLAG)
    except OSError as e:
        LOG("toggle_einzelordner: Loeschen fehlgeschlagen: %s" % e)
        return False
    return True


def attract_enabled():
    """Standardmaessig AN (im Gegensatz zu curated_only_active(), das
    standardmaessig AUS ist) - die Datei bedeutet hier 'abgeschaltet',
    nicht 'aktiviert'."""
    return not os.path.exists(ATTRACT_DISABLED_FLAG)

@_nach_aenderung
def toggle_attract_mode():
    existed_before = os.path.exists(ATTRACT_DISABLED_FLAG)
    if existed_before:
        try:
            os.remove(ATTRACT_DISABLED_FLAG)
        except OSError as e:
            LOG("toggle_attract_mode: Loeschen der Markierungsdatei "
                "fehlgeschlagen: %s" % e)
    else:
        try:
            dirname = os.path.dirname(ATTRACT_DISABLED_FLAG)
            if dirname:
                os.makedirs(dirname, exist_ok=True)
            open(ATTRACT_DISABLED_FLAG, "w").close()
        except OSError as e:
            LOG("toggle_attract_mode: Anlegen der Markierungsdatei "
                "fehlgeschlagen: %s" % e)
    LOG("toggle_attract_mode: vorher %s -> jetzt %s (Datei existiert: %s)"
        % ("AUS" if existed_before else "AN",
           "AN" if existed_before else "AUS",
           os.path.exists(ATTRACT_DISABLED_FLAG)))

def curated_only_active():
    return os.path.exists(CURATED_FLAG)

@_nach_aenderung
def toggle_curated_only():
    if os.path.exists(CURATED_FLAG):
        try:
            os.remove(CURATED_FLAG)
        except OSError:
            pass
    else:
        try:
            dirname = os.path.dirname(CURATED_FLAG)
            if dirname:
                os.makedirs(dirname, exist_ok=True)
            open(CURATED_FLAG, "w").close()
        except OSError:
            pass


# NEUES FEATURE (Build 122, Nutzerwunsch nach den Kachel-Entwuerfen:
# "B und D und das alte als Schalter einbauen" - und auf die Frage, wo
# der Schalter hingehoert: "besser nur per Schalter unter Anzeige und
# Sound").
#
# Drei Ansichten fuer die Spieleliste:
#
#   liste    das, was wir bisher hatten - Textliste links, ein grosses
#            Cover mit Daten rechts. Bleibt die Vorgabe, und zwar
#            bewusst: sie ist die einzige, die auch ohne ein einziges
#            Cover noch etwas anzeigt, und die einzige, in der ein
#            langer Titel vollstaendig lesbar ist.
#   raster   Entwurf B - dichtes Kachelraster ohne Beschriftung an der
#            einzelnen Kachel; der Name des markierten Spiels steht
#            unten. Zeigt auf HDMI 28 Spiele auf einen Blick.
#   galerie  Entwurf D - ein grosses Cover links, Spieldaten rechts,
#            die Nachbarn als Leiste darunter.
#
# Eine Datei mit einem Wort, wie bei allen anderen Schaltern hier.
# Bewusst KEINE Zahl: wer die Datei aufmacht, soll lesen koennen, was
# drinsteht.
ANSICHT_FILE = "/media/fat/frontend/ansicht"
# BUILD 318: VIER Ansichten. Der Coverflow aus Build 313 hing bis
# dahin an einem ZWEITEN Schalter ("Galerie-Stil") ueber der Ansicht -
# genau die Verdopplung, die auf der Hauptseite in Build 314/316 schon
# einmal schiefgegangen ist (zwei Schalter, von denen einer den
# anderen stumm aussticht). Sein Wunsch: "koennen wir zusaetzlich die
# alte galerie ansicht auch noch wieder dazuholen?" - also beide
# nebeneinander, an einer Stelle waehlbar.
ANSICHTEN = ("liste", "raster", "galerie", "coverflow")
# Welche davon ein HDMI-Bild braucht. "nur fuer hdmi modus" war seine
# Vorgabe fuer den Coverflow von Anfang an: fuenf Cover nebeneinander
# waeren auf 320x240 fuenf Flecken.
ANSICHTEN_NUR_HD = ("coverflow",)

# BUILD 338: welche HD-Ansichten JE benutzt wurden - auch nur einmal
# ueber die Taste. Nutzer: "coverflow hab ich das gefuehl das die covers
# nicht mit vorbereitet wurden". Stimmte: "Miniaturen vorbereiten"
# rechnete den Coverflow nur, wenn er die Vorgabe war oder in DIESER
# Sitzung fuer eine Kategorie gewaehlt wurde (_ansicht_je_kat lebt nur
# im Speicher). Wer ihn per Taste nutzt und nach einem Neustart
# vorbereitet, bekam seine drei Kastengroessen nie. Die Datei merkt sich
# das ueber Neustarts hinweg; ein Eintrag je Zeile.
ANSICHTEN_BENUTZT_FILE = "/media/fat/frontend/ansichten_benutzt"


def ansichten_benutzt():
    """Die HD-Ansichten, die je eingeschaltet waren (Menge)."""
    try:
        with open(ANSICHTEN_BENUTZT_FILE, encoding="utf-8") as f:
            return {z.strip() for z in f if z.strip() in ANSICHTEN_NUR_HD}
    except OSError:
        return set()


def ansicht_benutzt_merken(wert):
    """Eine HD-Ansicht als benutzt vermerken - nur, wenn sie neu ist,
    damit nicht jeder Tastendruck auf die Karte schreibt."""
    if wert not in ANSICHTEN_NUR_HD or wert in ansichten_benutzt():
        return False
    try:
        d = os.path.dirname(ANSICHTEN_BENUTZT_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(ANSICHTEN_BENUTZT_FILE, "a", encoding="utf-8") as f:
            f.write(wert + "\n")
        return True
    except OSError:
        return False

# ---------------------------------------------------------------------------
# BUILD 313: DER STIL DER GALERIE
# ---------------------------------------------------------------------------
#
# NUTZERWUNSCH vom 08.11.: nach drei Entwuerfen fuer Liste, Kachel und
# Galerie hat er sich fuer "Entwurf 6" entschieden - eine Galerie im
# Coverflow: das gewaehlte Cover gross in der Mitte, die Nachbarn
# links und rechts kleiner, Titel und Daten mittig darunter.
#
# WARUM ES EIN SCHALTER IST UND KEINE ABLOESUNG, und das ist eine
# Messfrage, keine Geschmacksfrage. Die heutige Galerie hat seit Build
# 125 einen schnellen Pfad, und der steht und faellt mit einem Satz
# aus ihrem Quelltext:
#
#     "Seitenweise bleibt die Leiste die meiste Zeit STEHEN - dann ist
#      nur das grosse Cover neu, also EIN Bild statt zwoelf."
#
# Ein Coverflow kann das per Bauart nicht: dort rueckt bei jedem
# Schritt JEDES Cover eine Stelle weiter und wechselt dabei die
# Groesse. Statt einem Bild sind es fuenf. Was das auf SEINEM Geraet
# kostet, weiss niemand - der Bench misst beide Stile, sobald einer
# eingestellt ist, und erst danach gehoert entschieden, welcher die
# Vorgabe wird.
#
# NUR AUF HDMI, und das hat er ausdruecklich so gewuenscht ("nur fuer
# hdmi modus"). Auf einer Roehre bleibt die Galerie, wie sie ist -
# dort waeren fuenf Cover nebeneinander ohnehin fuenf Flecken.
GALERIE_STILE = ("klassisch", "flow")
GALERIE_STIL_FILE = "/media/fat/frontend/galerie_stil.txt"


def galerie_stil_lesen():
    """Welcher Galerie-Stil ist eingestellt? Vorgabe "klassisch".

    Ein unbekannter oder kaputter Inhalt faellt auf "klassisch"
    zurueck - dieselbe Regel wie bei ansicht_lesen(), und hier mit
    einem zweiten Grund: "klassisch" ist der gemessene Stil."""
    def _lesen():
        try:
            wert = open(GALERIE_STIL_FILE).read().strip().lower()
        except OSError:
            return "klassisch"
        return wert if wert in GALERIE_STILE else "klassisch"
    # Ueber den kurzlebigen Zwischenspeicher, aus demselben Grund wie
    # bei ansicht_lesen(): gefragt wird bei JEDEM Bild.
    return _hole(("galerie_stil", GALERIE_STIL_FILE), _lesen)


@_nach_aenderung
def galerie_stil_schreiben(wert):
    if wert not in GALERIE_STILE:
        wert = "klassisch"
    try:
        d = os.path.dirname(GALERIE_STIL_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(GALERIE_STIL_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("galerie_stil_schreiben: %s" % e)
    return wert


def galerie_stil_weiter():
    """Zum naechsten Stil - fuer den Menuepunkt."""
    jetzt = galerie_stil_lesen()
    try:
        i = GALERIE_STILE.index(jetzt)
    except ValueError:
        i = 0
    return galerie_stil_schreiben(GALERIE_STILE[(i + 1) % len(GALERIE_STILE)])


def galerie_stil_uebernehmen():
    """EINMALIGE Uebernahme des Schalters aus Build 313.

    Wer "Galerie-Stil: Coverflow" eingestellt hatte, soll nach dem
    Update nicht wieder vor der klassischen Galerie sitzen und sich
    fragen, wo sein Coverflow hin ist. Steht in galerie_stil.txt
    "flow", wird daraus die Ansicht "coverflow" und die alte Datei auf
    "klassisch" zurueckgesetzt - danach passiert hier nichts mehr.

    Dasselbe Vorgehen wie bei haupt_stil_uebernehmen() in Build 316,
    bis hin zum NICHT-Loeschen der alten Datei: eine Datei zu
    entfernen, die ein Nutzer vielleicht selbst angelegt hat, ist eine
    Entscheidung, die ein Update nicht treffen muss."""
    try:
        alt = open(GALERIE_STIL_FILE).read().strip().lower()
    except OSError:
        return None
    if alt != "flow":
        return None
    ansicht_schreiben("coverflow")
    try:
        with ATOMAR.datei(GALERIE_STIL_FILE) as f:
            f.write("klassisch")
    except OSError as e:
        LOG("galerie_stil_uebernehmen: %s" % e)
    LOG("Build 318: Galerie-Stil 'flow' in die Ansicht uebernommen")
    return "coverflow"


# ----------------------------------------------------------------------
# BUILD 314: der Stil der HAUPTSEITE (seine Entwuerfe 7, 8 und 9)
#
# NUTZERWUNSCH, woertlich: "alle drei machen unter menue mit schalter
# zum hin und herwechseln". Also kein Entweder-oder und keine
# Abloesung, sondern vier Werte an einem Schalter.
#
# WARUM EIN STIL UND KEINE VIERTE ANSICHT, und das ist der Punkt, an
# dem man sich sonst eine Dauerbaustelle einhandelt: die Hauptseite hat
# bereits DREI Ansichten (Liste, Raster, Galerie - ANSICHT_HAUPT_FILE),
# und die beantworten eine andere Frage, naemlich "wie dicht stehen die
# Kategorien". Seine drei Entwuerfe beantworten "wie sieht eine
# Kategorie aus". Beides in eine Liste zu werfen, haette sieben
# Zustaende ergeben, von denen sechs erklaert werden muessen.
#
# "klassisch" IST DIE VORGABE, und zwar aus demselben Grund wie bei
# GALERIE_STILE: es ist der gemessene Zustand. Die drei neuen Stile
# zeichnen mehr je Schritt (die Kachelwand eine Beschriftung je Kachel,
# das Dashboard eine ganze Tafel, das Karussell fuenf Karten statt
# einer). Was das auf SEINEM Geraet kostet, steht in keiner Messung,
# die es schon gibt - Abschnitt J des Bench misst, was eingestellt ist.
#
# NUR AUF HDMI. Dieselbe Vorgabe wie bei der Galerie ("gilt nur fuer
# hdmi crt modus bleibt so !!"), und dieselbe Schwelle: fb.height >=
# 720. Der Wert wird trotzdem immer geschrieben - er gilt ja fuers
# naechste Mal am Fernseher.
HAUPT_STILE = ("klassisch", "kachelwand", "dashboard", "karussell")
HAUPT_STIL_FILE = "/media/fat/frontend/haupt_stil.txt"


def haupt_stil_lesen():
    """Welcher Hauptseiten-Stil ist eingestellt? Vorgabe "klassisch".

    Unbekannter oder kaputter Inhalt faellt auf "klassisch" zurueck -
    dieselbe Regel wie bei galerie_stil_lesen()."""
    def _lesen():
        try:
            wert = open(HAUPT_STIL_FILE).read().strip().lower()
        except OSError:
            return "klassisch"
        return wert if wert in HAUPT_STILE else "klassisch"
    # Ueber den kurzlebigen Zwischenspeicher: gefragt wird bei JEDEM
    # Bild der Hauptseite.
    return _hole(("haupt_stil", HAUPT_STIL_FILE), _lesen)


@_nach_aenderung
def haupt_stil_schreiben(wert):
    if wert not in HAUPT_STILE:
        wert = "klassisch"
    try:
        d = os.path.dirname(HAUPT_STIL_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(HAUPT_STIL_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("haupt_stil_schreiben: %s" % e)
    return wert


def haupt_stil_weiter():
    """Zum naechsten Stil - fuer den Menuepunkt."""
    jetzt = haupt_stil_lesen()
    try:
        i = HAUPT_STILE.index(jetzt)
    except ValueError:
        i = 0
    return haupt_stil_schreiben(HAUPT_STILE[(i + 1) % len(HAUPT_STILE)])


def ansicht_lesen():
    """Die eingestellte Vorgabe-Ansicht der Spieleliste.

    Ein unbekannter oder kaputter Inhalt faellt auf "liste" zurueck -
    dieselbe Regel wie bei overscan_lesen(): eine von Hand verstellte
    Datei darf das Frontend nicht in einen Zustand bringen, aus dem man
    ohne Texteditor nicht mehr herauskommt."""
    def _lesen():
        try:
            wert = open(ANSICHT_FILE).read().strip().lower()
        except OSError:
            return "liste"
        return wert if wert in ANSICHTEN else "liste"
    # GEAENDERT (Build 135): ueber den kurzlebigen Zwischenspeicher -
    # aufgerufen wird das bei jedem Bild (siehe aktuelle_ansicht() in
    # frontend.py), und ein open() auf der SD-Karte je Tastendruck war
    # einer der Haenger beim Scrollen.
    return _hole(("ansicht", ANSICHT_FILE), _lesen)


@_nach_aenderung
def ansicht_schreiben(wert):
    if wert not in ANSICHTEN:
        wert = "liste"
    try:
        d = os.path.dirname(ANSICHT_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(ANSICHT_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("ansicht_schreiben: %s" % e)
    return wert


# NEU (Build 124, Nutzerwunsch: "das gleiche was wir jetzt gemacht
# haben haette ich gerne noch auf der Hauptseite").
#
# Eigene Datei, NICHT derselbe Wert wie fuer die Spieleliste. Die
# beiden Seiten zeigen Verschiedenes - dort Spiele-Cover, hier
# Kategorie-Abzeichen -, und es gibt keinen Grund anzunehmen, dass wer
# das eine als Raster will, auch das andere so will. Zwei Dateien sind
# hier billiger als eine Regel, die man sich merken muss.
ANSICHT_HAUPT_FILE = "/media/fat/frontend/ansicht_haupt"


# BUILD 316: SECHS ANSICHTEN STATT DREI PLUS DREI STILE.
#
# NUTZER-RUECKMELDUNG, die das ausgeloest hat: "also in der alten
# ansicht geht alles, ich kann auf der hauptseite durch die ansichten
# wechseln, laeuft alles wunderbar. wenn ich dann neuen wechseln [...]
# da ist irgendwas durcheinander, er wechselt wohl, bleibt aber in der
# listen ansicht, aber steuerung ist dann zum beispiel wie beim
# raster". Und auf die Frage, wie er es lieber haette: "Eine Liste aus
# sechs".
#
# ER HAT RECHT, UND ZWAR GRUNDSAETZLICH. Build 314 hat die drei neuen
# Entwuerfe als eigenen Schalter ueber die Ansicht gelegt - zwei
# Einstellungen, von denen eine die andere aussticht. Das hat genau
# zwei Dinge gekostet:
#
#   1. Die Ansicht tat stumm nichts mehr, sobald ein Stil stand. Eine
#      Einstellung, die stumm nichts tut, haelt man fuer kaputt - der
#      Satz steht seit Build 313 im Haus und galt hier gegen mich.
#   2. Es gab ZWEI Quellen fuer "wie sieht die Hauptseite aus", und
#      prompt liefen sie auseinander: das Bild kam von der einen, die
#      Navigation (cats_visible) von der anderen. Genau das hat er
#      gesehen - Listenbild, Rastersteuerung.
#
# Eine Liste aus sechs Werten kann das per Bauart nicht. Es gibt
# wieder EINE Frage mit EINER Antwort, und wer sie beantwortet, hat
# alles beantwortet.
#
# Die Spieleliste behaelt ihre drei (ANSICHTEN) - dort gibt es die
# drei neuen Entwuerfe gar nicht.
ANSICHTEN_HAUPT = ("liste", "raster", "galerie",
                   "kachelwand", "dashboard", "karussell")
# Welche davon ein HDMI-Bild brauchen. Auf einer Roehre waeren sechs
# beschriftete Kacheln sechs Flecken mit drei Zeichen darunter - seine
# Vorgabe war von Anfang an "gilt nur fuer hdmi, crt modus bleibt so".
ANSICHTEN_HAUPT_NUR_HD = ("kachelwand", "dashboard", "karussell")


def ansicht_haupt_lesen():
    """Die eingestellte Vorgabe-Ansicht der HAUPTSEITE (Kategorien).

    Sechs moegliche Werte seit Build 316 - siehe ANSICHTEN_HAUPT."""
    def _lesen():
        try:
            wert = open(ANSICHT_HAUPT_FILE).read().strip().lower()
        except OSError:
            return "liste"
        return wert if wert in ANSICHTEN_HAUPT else "liste"
    return _hole(("ansicht_haupt", ANSICHT_HAUPT_FILE), _lesen)


def haupt_stil_uebernehmen():
    """EINMALIGE Uebernahme des Schalters aus Build 314.

    Wer in Build 314/315 "Hauptseite: Kachelwand" eingestellt hatte,
    soll nach dem Update nicht wieder vor der Liste sitzen und sich
    fragen, wo sein Bild hin ist. Steht in haupt_stil.txt etwas
    anderes als "klassisch", wird es in die Ansicht uebernommen und
    die alte Datei auf "klassisch" zurueckgesetzt - danach passiert
    hier nichts mehr.

    KEIN LOESCHEN DER ALTEN DATEI: eine Datei zu entfernen, die ein
    Nutzer vielleicht selbst angelegt hat, ist eine Entscheidung, die
    ein Update nicht treffen muss. Sie zurueckzusetzen genuegt, und
    man sieht hinterher noch, dass sie da war."""
    try:
        alt = open(HAUPT_STIL_FILE).read().strip().lower()
    except OSError:
        return None
    if alt not in ANSICHTEN_HAUPT_NUR_HD:
        return None
    ansicht_haupt_schreiben(alt)
    try:
        with ATOMAR.datei(HAUPT_STIL_FILE) as f:
            f.write("klassisch")
    except OSError as e:
        LOG("haupt_stil_uebernehmen: %s" % e)
    LOG("Build 316: Hauptseiten-Stil %r in die Ansicht uebernommen" % alt)
    return alt


@_nach_aenderung
def ansicht_haupt_schreiben(wert):
    if wert not in ANSICHTEN_HAUPT:
        wert = "liste"
    try:
        d = os.path.dirname(ANSICHT_HAUPT_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(ANSICHT_HAUPT_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("ansicht_haupt_schreiben: %s" % e)
    return wert


# ===========================================================================
# DIE SCHRIFT (Build 223)
# ===========================================================================
#
# MiSTer bringt eigene OSD-Schriften mit, einstellbar in der MiSTer.ini,
# und der Nutzer hat gefragt, ob wir die nicht nutzen koennen. Koennen
# wir, und es ist der sauberste Weg: die Dateien liegen bereits auf
# SEINER Karte. Wir legen keine fremde Schrift ins Paket, wir lesen nur,
# was da ist - dieselbe Haltung wie bei /media/fat/docs.
#
# Das Format passt ohne Umweg: eine .pf-Datei ist 768 Byte, 96 Zeichen zu
# je 8 Byte, ein Byte je Bildzeile, ab Leerzeichen (0x20) aufsteigend -
# also genau unser FONT8X8, nur mit umgekehrter Bitfolge (dort ist das
# oberste Bit links, bei uns das unterste). Siehe schrift_laden() in
# fe/framebuffer.py.
#
# DREI EINSTELLUNGEN, und die mittlere ist die, nach der gefragt wurde:
#   ""      - die eigene Schrift des Frontends (Vorgabe)
#   "osd"   - die, die in der MiSTer.ini unter font= steht
#   <Datei> - eine bestimmte Datei aus /media/fat/font/
# GEAENDERT (Build 228): das Durchschalten mit links/rechts
# (schrift_dateien/schrift_auswahl/schrift_weiter) ist entfallen. Die
# Auswahl ist jetzt eine eigene Seite mit Ordnern - siehe
# fe/schriften.py und schrift_bildschirm() in frontend.py. Zwei Wege in
# dieselbe Sammlung sind einer zuviel; bei den Masken stand genau
# dieselbe Entscheidung an (Build 227).
SCHRIFT_FILE = "/media/fat/frontend/schrift"
SCHRIFT_DIR = "/media/fat/font"
SCHRIFT_EIGEN = ""
SCHRIFT_OSD = "osd"


def schrift_lesen():
    """Welche Schrift ist eingestellt - "", "osd" oder ein Dateiname."""
    def _lesen():
        try:
            return open(SCHRIFT_FILE).read().strip()
        except OSError:
            return SCHRIFT_EIGEN
    return _hole(("schrift", SCHRIFT_FILE), _lesen)


@_nach_aenderung
def schrift_schreiben(wert):
    wert = (wert or "").strip()
    try:
        d = os.path.dirname(SCHRIFT_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(SCHRIFT_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("schrift_schreiben: %s" % e)
    return wert


def schrift_aus_ini():
    """Der Wert hinter font= in der MiSTer.ini - oder None.

    NUR GELESEN. In die MiSTer.ini schreibt dieses Frontend an genau
    einer Stelle (dem [Menu]-Block fuer den Roehrenmodus), und das ist
    eine bewusste Ausnahme mit Sicherungskopie. Die Schriftwahl des
    Nutzers fassen wir nicht an - wir sehen nur nach, was er gewaehlt
    hat.

    MiSTer schreibt dort einen Pfad relativ zu /media/fat, also
    typischerweise "font/Arcade_Pacman.pf"."""
    try:
        with open(MISTER_INI, encoding="utf-8", errors="replace") as f:
            inhalt = f.read()
    except OSError:
        return None
    for zeile in inhalt.splitlines():
        z = zeile.strip()
        if z.startswith(";") or z.startswith("#") or "=" not in z:
            continue
        name, _, wert = z.partition("=")
        if name.strip().lower() != "font":
            continue
        wert = wert.split(";")[0].strip().strip('"')
        return wert or None
    return None


def schrift_pfad(wert=None):
    """Der Dateipfad zur eingestellten Schrift - oder None fuer die
    eigene. Prueft NICHT, ob die Datei existiert; das tut der Lader,
    der ohnehin auf die eigene Schrift zurueckfaellt."""
    if wert is None:
        wert = schrift_lesen()
    if not wert or wert == SCHRIFT_EIGEN:
        return None
    if wert == SCHRIFT_OSD:
        aus_ini = schrift_aus_ini()
        if not aus_ini:
            return None
        if os.path.isabs(aus_ini):
            return aus_ini
        return os.path.join("/media/fat", aus_ini)
    if os.path.isabs(wert):
        return wert
    return os.path.join(SCHRIFT_DIR, wert)


# ===========================================================================
# DIE LOCHMASKE (Build 226)
# ===========================================================================
#
# MiSTers eigene Shadow Masks, angewandt auf UNSER Bild. Dieselbe
# Haltung wie bei den Schriften: die Dateien liegen in
# /media/fat/Shadow_Masks auf der Karte des Nutzers, wir lesen sie nur
# und liefern keine einzige mit.
#
# ZWEI EINSTELLUNGEN, und das ist Absicht - der Nutzer hat ausdruecklich
# "Auswahl UND an/aus Schalter" gewuenscht. Wer die Maske kurz abschaltet,
# soll seine Auswahl nicht verlieren und sie nicht wieder heraussuchen
# muessen.
# ===========================================================================
# DAS EIGENE HINTERGRUNDBILD (Build 235)
# ===========================================================================
#
# NUTZERWUNSCH: "das benutzer ihr gewuenschtes background bild selbst in
# einen ordner legen koennen und dieses statt jetzt schwarzen hintergrund
# dann hier background bild an und ausschalten koennen".
#
# DREI Einstellungen, aus demselben Grund wie bei der Lochmaske: wer den
# Hintergrund kurz abschaltet, soll seine Auswahl behalten. Die dritte
# ist die Abdunklung - Text auf einem Foto ist schwer zu lesen, und das
# ist die einzige Schraube, die man dafuer wirklich braucht.
# DIE FEINHEITEN (Build 236): Scrollbalken, Akzentbalken an den Zeilen,
# Haarlinie zwischen Liste und Coverspalte.
#
# EIN Schalter fuer alle drei, nicht drei. Es ist eine Frage ("soll es
# schlichter sein?"), und drei Schalter fuer eine Frage sind zwei zuviel.
FEINHEITEN_AUS_FLAG = "/media/fat/frontend/feinheiten_aus"


def feinheiten_an():
    return not _hole(("feinheiten_aus", FEINHEITEN_AUS_FLAG),
                     lambda: os.path.exists(FEINHEITEN_AUS_FLAG))


@_nach_aenderung
def toggle_feinheiten():
    if feinheiten_an():
        try:
            d = os.path.dirname(FEINHEITEN_AUS_FLAG)
            if d:
                os.makedirs(d, exist_ok=True)
            open(FEINHEITEN_AUS_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(FEINHEITEN_AUS_FLAG)
        except OSError:
            pass
    return feinheiten_an()


HINTERGRUND_FILE = "/media/fat/frontend/hintergrund"
HINTERGRUND_AUS_FLAG = "/media/fat/frontend/hintergrund_aus"
HINTERGRUND_DIM_FILE = "/media/fat/frontend/hintergrund_dim"


def hintergrund_lesen():
    """Der gewaehlte Pfad, relativ zum Bilderordner - oder ""."""
    def _lesen():
        try:
            return open(HINTERGRUND_FILE).read().strip()
        except OSError:
            return ""
    return _hole(("hintergrund", HINTERGRUND_FILE), _lesen)


@_nach_aenderung
def hintergrund_schreiben(wert):
    wert = (wert or "").strip()
    try:
        d = os.path.dirname(HINTERGRUND_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(HINTERGRUND_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("hintergrund_schreiben: %s" % e)
    return wert


def hintergrund_an():
    """Der Schalter - unabhaengig von der Auswahl. Dieselbe Trennung
    wie bei der Lochmaske: wer kurz abschaltet, behaelt seine Wahl."""
    return not _hole(("hintergrund_aus", HINTERGRUND_AUS_FLAG),
                     lambda: os.path.exists(HINTERGRUND_AUS_FLAG))


@_nach_aenderung
def toggle_hintergrund():
    if hintergrund_an():
        try:
            d = os.path.dirname(HINTERGRUND_AUS_FLAG)
            if d:
                os.makedirs(d, exist_ok=True)
            open(HINTERGRUND_AUS_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(HINTERGRUND_AUS_FLAG)
        except OSError:
            pass
    return hintergrund_an()


def hintergrund_dim_lesen():
    """Die Abdunklung in Prozent - immer eine der angebotenen Stufen."""
    try:
        wert = int(open(HINTERGRUND_DIM_FILE).read().strip())
    except (OSError, ValueError):
        return 40
    return wert if 0 <= wert <= 100 else 40


@_nach_aenderung
def hintergrund_dim_schreiben(wert):
    try:
        wert = max(0, min(100, int(wert)))
    except (TypeError, ValueError):
        wert = 40
    try:
        d = os.path.dirname(HINTERGRUND_DIM_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(HINTERGRUND_DIM_FILE) as f:
            f.write(str(wert))
    except OSError as e:
        LOG("hintergrund_dim_schreiben: %s" % e)
    return wert


MASKE_FILE = "/media/fat/frontend/maske"
MASKE_AUS_FLAG = "/media/fat/frontend/maske_aus"


def maske_lesen():
    """Die gewaehlte Maskendatei (Pfad relativ zu /media/fat/Shadow_Masks)
    oder "" fuer keine."""
    def _lesen():
        try:
            return open(MASKE_FILE).read().strip()
        except OSError:
            return ""
    return _hole(("maske", MASKE_FILE), _lesen)


@_nach_aenderung
def maske_schreiben(wert):
    wert = (wert or "").strip()
    try:
        d = os.path.dirname(MASKE_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(MASKE_FILE) as f:
            f.write(wert)
    except OSError as e:
        LOG("maske_schreiben: %s" % e)
    return wert


def maske_an():
    """Der Schalter - unabhaengig von der Auswahl. Standard AN, damit
    eine gewaehlte Maske auch wirkt; ohne Auswahl passiert ohnehin
    nichts."""
    return not _hole(("maske_aus", MASKE_AUS_FLAG),
                     lambda: os.path.exists(MASKE_AUS_FLAG))


@_nach_aenderung
def toggle_maske():
    if maske_an():
        try:
            d = os.path.dirname(MASKE_AUS_FLAG)
            if d:
                os.makedirs(d, exist_ok=True)
            open(MASKE_AUS_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(MASKE_AUS_FLAG)
        except OSError:
            pass
    return maske_an()


def maske_pfad():
    """Vollpfad der aktiven Maske - oder None (keine gewaehlt oder
    abgeschaltet)."""
    if not maske_an():
        return None
    wert = maske_lesen()
    if not wert:
        return None
    if os.path.isabs(wert):
        return wert
    return os.path.join("/media/fat/Shadow_Masks", wert)


def ansicht_weiter():
    """Eine Ansicht weiterschalten (rundum). Liefert die neue."""
    jetzt = ansicht_lesen()
    try:
        idx = ANSICHTEN.index(jetzt)
    except ValueError:
        idx = 0
    return ansicht_schreiben(ANSICHTEN[(idx + 1) % len(ANSICHTEN)])


# ---------------------------------------------------------------------------
# BUILD 256: vier Kleinigkeiten an der Liste, nach einem Blick auf Degauss.
#
# Alle vier sind dort vorhanden und haben sich als nuetzlich erwiesen;
# der Code ist NICHT uebernommen (Degauss steht unter PolyForm
# Noncommercial, das ist keine freie Lizenz) - nur die Idee.
# ---------------------------------------------------------------------------

# 1. SCROLLGESCHWINDIGKEIT ALS ZAHL.
#
# Bisher gab es dafuer keinen Schalter: das Wiederhol-Intervall ergibt
# sich seit Build 93 aus der GEMESSENEN Zeichendauer (siehe
# _repeat_floor() in fe/input.py). Das ist gut, aber es ist nicht fuer
# jeden das richtige Tempo - der eine will durch 3000 Spiele fliegen,
# der andere will lesen koennen, woran er vorbeikommt.
#
# DIESE EINSTELLUNG IST EIN FAKTOR AUF DEN GEMESSENEN BODEN, keine
# feste Schrittzahl, und das ist der entscheidende Unterschied:
# langsamer geht immer, schneller nur bis zu dem, was das Geraet
# tatsaechlich zeichnen kann. Genau daran ist Build 93 gescheitert -
# wer mehr Wiederholungen anfordert, als das Bild hergibt, bekommt
# keine schnellere Liste, sondern eine Warteschlange, die nach dem
# Loslassen noch weiterlaeuft. Das fuehlt sich nicht nach "schnell" an,
# sondern nach kaputt.
SCROLL_TEMPO_FILE = "/media/fat/frontend/scroll_tempo"
#
# BUILD 336, NUTZERWUNSCH: "auf 2X stellen. koennen wir das noch
# schneller machen?" - dazu 3x und 4x. Die Wiederholrate bleibt dabei
# an der gemessenen Zeichendauer gebunden (Build 93). Schneller wird es
# auf diesen Stufen durch die WEITE: beim Halten von hoch/runter springt
# ein Schritt mehrere Zeilen, sobald die Wiederholung ihr Endtempo
# erreicht hat. Siehe _sprung_merken() in fe/input.py.
SCROLL_TEMPO_STUFEN = (0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0)
SCROLL_TEMPO_STD = 1.0


def load_scroll_tempo():
    """Faktor auf die Scrollgeschwindigkeit; 1.0 = wie gemessen."""
    def _lesen():
        try:
            with open(SCROLL_TEMPO_FILE) as f:
                val = float(f.read().strip())
        except (OSError, ValueError):
            return SCROLL_TEMPO_STD
        # Eine von Hand verstellte Datei darf die Bedienung nicht
        # unbrauchbar machen - deshalb nur bekannte Stufen.
        return val if val in SCROLL_TEMPO_STUFEN else SCROLL_TEMPO_STD
    return _hole(("scroll_tempo", SCROLL_TEMPO_FILE), _lesen)


@_nach_aenderung
def cycle_scroll_tempo():
    """Naechste Stufe (umlaufend). Liefert den neuen Wert."""
    jetzt = load_scroll_tempo()
    try:
        idx = SCROLL_TEMPO_STUFEN.index(jetzt)
    except ValueError:
        idx = -1
    neu = SCROLL_TEMPO_STUFEN[(idx + 1) % len(SCROLL_TEMPO_STUFEN)]
    try:
        d = os.path.dirname(SCROLL_TEMPO_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(SCROLL_TEMPO_FILE) as f:
            f.write("%g" % neu)
    except OSError:
        pass
    return neu


# BUILD 342: DIE WEIHNACHTS-DEKO. Nutzerwunsch: "fallender Schnee,
# Automatik und Kleinigkeiten" - und "wer es nicht will sollte es in
# system mit schalter an und ausschalten koennen".
#
#   auto  vom 1. Dezember bis zum 6. Januar (Standard)
#   an    das ganze Jahr
#   aus   nie
#
# Was die Deko zeichnet, steht in fe/weihnachten.py.
WEIHNACHTEN_FILE = "/media/fat/frontend/weihnachten"
WEIHNACHTEN_STUFEN = ("auto", "an", "aus")


def load_weihnachten():
    """"auto", "an" oder "aus". Unbekanntes in der Datei zaehlt als
    "auto" - eine von Hand verstellte Datei soll die Deko weder
    erzwingen noch verschlucken."""
    def _lesen():
        try:
            with open(WEIHNACHTEN_FILE) as f:
                val = f.read().strip().lower()
        except OSError:
            return "auto"
        return val if val in WEIHNACHTEN_STUFEN else "auto"
    return _hole(("weihnachten", WEIHNACHTEN_FILE), _lesen)


@_nach_aenderung
def cycle_weihnachten():
    """auto -> an -> aus -> auto. Liefert den neuen Wert."""
    jetzt = load_weihnachten()
    neu = WEIHNACHTEN_STUFEN[(WEIHNACHTEN_STUFEN.index(jetzt) + 1)
                             % len(WEIHNACHTEN_STUFEN)]
    try:
        d = os.path.dirname(WEIHNACHTEN_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        with ATOMAR.datei(WEIHNACHTEN_FILE) as f:
            f.write(neu)
    except OSError:
        pass
    return neu


# 2. ORDNER VOR ODER NACH DEN SPIELEN.
#
# Bisher standen Ordner immer oben (fest verdrahtet in
# _display_items()). Wer in einem System hauptsaechlich Spiele hat und
# die Ordner nur gelegentlich braucht, scrollt jedesmal daran vorbei.
# Vorgabe bleibt "zuerst" - niemand, der nichts einstellt, merkt etwas.
ORDNER_HINTEN_FLAG = "/media/fat/frontend/ordner_hinten"


def ordner_zuerst():
    return not _hole(("ordner_hinten", ORDNER_HINTEN_FLAG),
                     lambda: os.path.exists(ORDNER_HINTEN_FLAG))


@_nach_aenderung
def toggle_ordner_zuerst():
    _flag_setzen(ORDNER_HINTEN_FLAG, ordner_zuerst())
    return ordner_zuerst()


# 3. FAVORITEN ZUERST.
#
# Sammelt die Favoriten eines Ordners an dessen Anfang. Vorgabe AUS:
# wer seine Liste alphabetisch kennt, soll sie nicht umsortiert
# vorfinden, nur weil er irgendwann ein Herz vergeben hat.
FAVORITEN_ZUERST_FLAG = "/media/fat/frontend/favoriten_zuerst"


def favoriten_zuerst():
    return _hole(("favoriten_zuerst", FAVORITEN_ZUERST_FLAG),
                 lambda: os.path.exists(FAVORITEN_ZUERST_FLAG))


@_nach_aenderung
def toggle_favoriten_zuerst():
    _flag_setzen(FAVORITEN_ZUERST_FLAG, not favoriten_zuerst())
    return favoriten_zuerst()


# 4. SPIELZAHL AM ORDNER.
#
# "Hacks [412]" statt "Hacks". Durch Unterordner durchgezaehlt, denn
# die Zahl an der obersten Ebene ist sonst nichtssagend. Vorgabe AN:
# die Zahl nimmt keinen Platz weg, der vorher belegt war, und
# beantwortet die Frage "lohnt es sich, da reinzugehen?" ohne einen
# einzigen Tastendruck.
ORDNER_ZAHLEN_AUS_FLAG = "/media/fat/frontend/ordner_zahlen_aus"


def ordner_zahlen_an():
    return not _hole(("ordner_zahlen_aus", ORDNER_ZAHLEN_AUS_FLAG),
                     lambda: os.path.exists(ORDNER_ZAHLEN_AUS_FLAG))


@_nach_aenderung
def toggle_ordner_zahlen():
    _flag_setzen(ORDNER_ZAHLEN_AUS_FLAG, ordner_zahlen_an())
    return ordner_zahlen_an()


def _flag_setzen(pfad, anlegen):
    """Flagdatei anlegen oder entfernen - dasselbe Muster wie bei
    toggle_feinheiten() weiter oben, nur einmal statt viermal
    hingeschrieben."""
    if anlegen:
        try:
            d = os.path.dirname(pfad)
            if d:
                os.makedirs(d, exist_ok=True)
            open(pfad, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(pfad)
        except OSError:
            pass


# BUILD 257: die Tastenlegende unten neben Uhr und Netzwerksymbol.
#
# Vorgabe AN - sie ist genau fuer die da, die noch nicht wissen, welche
# Taste was tut, und wer sie nicht braucht, schaltet sie einmal ab. Auf
# CRT erscheint sie ohnehin nicht (dort fehlt der Platz, siehe
# _draw_tastenlegende() in frontend.py); der Schalter ist fuer alle da,
# die sie auf HDMI nicht sehen wollen.
TASTENLEGENDE_AUS_FLAG = "/media/fat/frontend/tastenlegende_aus"


def tastenlegende_an():
    return not _hole(("tastenlegende_aus", TASTENLEGENDE_AUS_FLAG),
                     lambda: os.path.exists(TASTENLEGENDE_AUS_FLAG))


@_nach_aenderung
def toggle_tastenlegende():
    _flag_setzen(TASTENLEGENDE_AUS_FLAG, tastenlegende_an())
    return tastenlegende_an()


# BUILD 258: der ROM-Waechter (siehe fe/romwacht.py).
#
# Vorgabe AN. Er kostet alle 20 Sekunden ein Dutzend getmtime()-Aufrufe
# im Ruhemoment und liest NICHTS von selbst nach - wer trotzdem jeden
# zusaetzlichen Zugriff auf die Karte vermeiden will (sehr langsame
# USB-Platte, Netzlaufwerk im Standby), schaltet ihn hier ab.
ROMWACHT_AUS_FLAG = "/media/fat/frontend/romwacht_aus"


def romwacht_an():
    return not _hole(("romwacht_aus", ROMWACHT_AUS_FLAG),
                     lambda: os.path.exists(ROMWACHT_AUS_FLAG))


@_nach_aenderung
def toggle_romwacht():
    _flag_setzen(ROMWACHT_AUS_FLAG, romwacht_an())
    return romwacht_an()


# BUILD 296: und jetzt liest er auch von selbst nach.
#
# NUTZERWUNSCH: "kannst du bitte noch einrichten das wenn ich neue roms
# drauf kopiere, sagt mir der rom waechter ja bescheid, das auch
# automatisch aktualisiert wird? ist bloede es immer per hand erst
# durchlaufen zu lassen fuer das jeweilige system wo was neu gekommen
# ist!"
#
# BUILD 258 HAT DAS AUSDRUECKLICH NICHT GETAN, und die Begruendung
# stand woertlich im Modulkopf: "Das dauert bei einer grossen Sammlung
# Sekunden bis Minuten, und mitten im Scrollen waere es ein sichtbarer
# Haenger. Es ist ausserdem eine Entscheidung des Nutzers und keine
# des Programms."
#
# DER ERSTE TEIL DAVON WAR SCHON DAMALS ZU VORSICHTIG. Nachgelesen
# wird NICHT die ganze Sammlung: scan_games() vergleicht seit Build 248
# den Fingerabdruck je System und liest alles Unveraenderte aus dem
# Zwischenspeicher. Es kostet also EIN System - genau das, was der
# Nutzer heute von Hand anstoesst. Der Satz beschreibt den Preis eines
# vollen Neuscans, und der ist hier nicht gemeint.
#
# DER ZWEITE TEIL BLEIBT RICHTIG, und deshalb gibt es diesen Schalter:
# es ist seine Entscheidung. Vorgabe AN, weil er danach gefragt hat.
#
# "mitten im Scrollen" ist ebenfalls geregelt, siehe
# _rom_nachscan_faellig() in frontend.py: nachgelesen wird nur bei
# Ruhe, nur auf Seite 0, und erst wenn sich seit dem letzten Blick
# NICHTS MEHR geaendert hat - sonst liest man mitten in einen
# laufenden Kopiervorgang hinein.
ROMWACHT_AUTO_AUS_FLAG = "/media/fat/frontend/romwacht_auto_aus"


def romwacht_auto_an():
    return not _hole(("romwacht_auto_aus", ROMWACHT_AUTO_AUS_FLAG),
                     lambda: os.path.exists(ROMWACHT_AUTO_AUS_FLAG))


@_nach_aenderung
def toggle_romwacht_auto():
    _flag_setzen(ROMWACHT_AUTO_AUS_FLAG, romwacht_auto_an())
    return romwacht_auto_an()


# BUILD 298: das Cover des Basis-Spiels erben.
#
# BEFUND DES NUTZERS: "mir fehlen immer noch einige boxarts zu vielen
# spielen, kann man da noch was aendern?" Fuer eigene Sammlungen wie
# SMW_HACKS kann man: es gibt kein Cover fuer "Brutal Mario", aber eines
# fuer Super Mario World. Die Tabelle und die ganze Begruendung stehen
# bei COVER_BASIS in fe/art.py.
#
# VORGABE AN, und dieser Schalter ist der Grund, warum das vertretbar
# ist: ein geerbtes Cover ist eine ANNAHME, nicht ein Fund. In der
# Galerie steht dann eine Wand aus demselben Bild, und wer das nicht
# will, soll es nicht erst erklaert bekommen muessen. Abschalten laesst
# die Platzhalter zurueckkommen - also genau den Stand von Build 297.
COVER_BASIS_AUS_FLAG = "/media/fat/frontend/cover_basis_aus"


def cover_basis_an():
    return not _hole(("cover_basis_aus", COVER_BASIS_AUS_FLAG),
                     lambda: os.path.exists(COVER_BASIS_AUS_FLAG))


@_nach_aenderung
def toggle_cover_basis():
    _flag_setzen(COVER_BASIS_AUS_FLAG, cover_basis_an())
    return cover_basis_an()


# BUILD 259: mehrteilige Spiele zu EINEM Eintrag zusammenfassen.
#
# "Final Fantasy VII (Disc 1/2/3)" sind drei Zeilen fuer ein Spiel. Bei
# PSX, Sega CD und Saturn summiert sich das.
#
# Vorgabe AN - es ist dieselbe Sorte Aufraeumen wie das Zusammenfassen
# doppelter Regionen beim Einlesen, und niemand sucht ein Spiel unter
# "Disc 2". Wer die Teile einzeln sehen will, schaltet es ab; die
# Einstellung steckt im Fingerabdruck, die Liste wird also sofort neu
# aufgebaut.
MULTIDISC_AUS_FLAG = "/media/fat/frontend/multidisc_aus"


def multidisc_buendeln():
    return not _hole(("multidisc_aus", MULTIDISC_AUS_FLAG),
                     lambda: os.path.exists(MULTIDISC_AUS_FLAG))


@_nach_aenderung
def toggle_multidisc():
    _flag_setzen(MULTIDISC_AUS_FLAG, multidisc_buendeln())
    return multidisc_buendeln()


# BUILD 360: Regionen und Versionen unter EINEM Titel (fe/versionen.py).
#
# Nutzerwunsch: "wenn ich doppelte ROMs habe, bitte nur eine anzeigen,
# und falls moeglich zwischen den ROM-Versionen waehlen". Vorgabe AN.
# Anders als bei den Discs braucht es kein neues Einlesen: gebuendelt
# wird beim Aufbereiten der Liste, der Schalter wirkt sofort.
VERSIONEN_AUS_FLAG = "/media/fat/frontend/versionen_aus"


def versionen_buendeln():
    return not _hole(("versionen_aus", VERSIONEN_AUS_FLAG),
                     lambda: os.path.exists(VERSIONEN_AUS_FLAG))


@_nach_aenderung
def toggle_versionen():
    _flag_setzen(VERSIONEN_AUS_FLAG, versionen_buendeln())
    return versionen_buendeln()
