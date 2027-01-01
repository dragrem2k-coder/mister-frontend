# -*- coding: utf-8 -*-
"""Die Vorfuehrung: Dragend in neun Kapiteln (Build 345, Kapitel 3
seit Build 367: ein Spiel - von der Liste und zurueck; Kapitel 7 und 8
seit Build 427: Town und Netplay, alles im Systemmenue).

WUNSCH DES NUTZERS: "show mit demo gerne zusammengefuehrt damit das
frontend besser dargestellt wird, funktionen anleitungen zeigen ect -
statt einfach Textseiten durchzublaettern, wuerde ich die Vorfuehrung
in thematische Praesentationsseiten aufteilen." Dazu: die
Geschwindigkeit verstaendlich und EHRLICH zeigen ("die Anzeige muss die
tatsaechlich gemessenen Werte verwenden und darf nicht einfach eine
pauschale Bewertung vergeben"), die Einstellungen in Gruppen, eine
echte Design-Vorschau, Bedienung mit Weiter/Zurueck/Blaettern, ein
Fortschrittsbalken und eine richtige Abschlussseite.

BUILD 427, NUTZERWUNSCH: "ich haette gerne das Netplay und alles mit in
die Vorfuehrung eingebaut - es soll alles gezeigt werden, damit jeder
sieht, was Dragend mittlerweile alles kann: Funktionen, Menues, einfach
alles!" - Kapitel 7 (Zusammen spielen: Town und Netplay) und Kapitel 8
(Alles, was Dragend kann: eine Uebersicht mit den echten Werten und jede
Gruppe des Systemmenues live, dazu Erste Hilfe, Speicherplatz, Netzwerk,
Geheimnisse und das Testbild). Auch dort gilt: nur ansehen - die Hand
drueckt hoch, runter und am Ende B, nie A. "Netplay einrichten" laeuft
NICHT live (es holte den Schluessel beim Town-Bot); es steht auf der Seite.

DER AUFBAU. Neun Kapitel (seit Build 427); jedes besteht aus
Schritten:

  - einer PRAESENTATIONSSEITE, die dieses Modul selbst zeichnet - mit
    Kopf (Fortschrittsbalken "4 / 6"), Titel, Inhalt und Fusszeile, in
    den Farben des eingestellten Schemas;
  - und LIVE-STATIONEN: das echte Frontend, mit den echten Kategorien,
    Covern und Bildschirmen. Die Stationen sind die aus fe/demo.py -
    kein zweiter Zeichenweg (siehe dort, warum das wichtig ist). Vor
    jeder Station steht eine kurze Ansage im Stil der Seiten; ueber
    dem laufenden Bild steht NICHTS - eine Einblendung muesste bei
    jedem Schritt mitgezeichnet werden und verfaelschte genau das,
    was gezeigt wird.

DIE BEDIENUNG
    Rechts / A / Start     weiter
    Links / B              zurueck (auf der ersten Seite: Ende)
    Hoch / Runter          innerhalb einer Seite blaettern
    Select                 von vorn
    B eine Sekunde halten, Esc      beenden
Ohne Taste laeuft alles von selbst. Die erste Taste schaltet auf
Handbetrieb; der Kopf zeigt das an.

DIE GESCHWINDIGKEIT wird nicht gegen 16,7 ms (ein Bild bei 60 Hz)
gestellt - ein Scrollschritt braucht keine 60 Bilder je Sekunde, und
neben dieser Zahl stuende ueberall "zu langsam", obwohl es sich fluessig
anfuehlt. Gestellt wird sie gegen das, was beim Halten einer Taste
WIRKLICH passiert: wie oft die Wiederholung bei der eingestellten
Scrollgeschwindigkeit kommt und wie weit ein Schritt springt - gerechnet
mit genau den Funktionen aus fe/input.py, die das im Betrieb tun.

GESCHRIEBEN WIRD NICHTS. Ansichten, Farbschema und Position werden am
Ende zurueckgesetzt; das Farbschema wird fuer die Vorfuehrung nur
angewendet, nie gespeichert. Kapitel 3 (Build 367) startet ein echtes
Spiel - ohne Spielzeit, Tagebuch, Erfolge oder "Wie war's?" (siehe
Frontend.run_core(vorfuehrung=...)); die Startdatei liegt wie immer in
/tmp. Der Heft-Test merkt sich, welche Kultboy-Seite zum Spiel gehoert -
genau wie beim normalen Oeffnen, sonst nichts.
"""
import fcntl
import os
import random
import sys
import time

import fe.demo as DEMO
import fe.messwerte as MESS
from fe.translations import current_lang, t

KAPITEL = (
    (1, ("WILLKOMMEN BEI DRAGEND", "WELCOME TO DRAGEND")),
    (2, ("DEINE SPIELESAMMLUNG", "YOUR GAME COLLECTION")),
    (3, ("EIN SPIEL - VON DER LISTE UND ZURÜCK",
         "A GAME - FROM THE LIST AND BACK")),
    (4, ("GESTALTUNG UND EINSTELLUNGEN", "DESIGN AND SETTINGS")),
    (5, ("WIE SCHNELL IST DRAGEND?", "HOW FAST IS DRAGEND?")),
    (6, ("DEIN DRAGEND", "YOUR DRAGEND")),
    # Build 427
    (7, ("ZUSAMMEN SPIELEN: TOWN UND NETPLAY",
         "PLAYING TOGETHER: TOWN AND NETPLAY")),
    (8, ("ALLES, WAS DRAGEND KANN", "EVERYTHING DRAGEND CAN DO")),
    (9, ("DAS ERGEBNIS", "THE RESULT")),
)

# BUILD 367, NUTZERWUNSCH: "koenntest du zum Beispiel ein wenig durch die
# SNES-Liste scrollen, Super Mario World starten, wieder ins Frontend
# wechseln, mal die Anleitung oeffnen, etwas blaettern und zurueck, und
# einen Testbericht oeffnen und wieder schliessen?" - und: "Zeitmaschine
# eventuell auch?" Das ist Kapitel 3. Gespielt wird SPIEL_SEKUNDEN lang,
# dann geht es von selbst zurueck (Frontend.run_core(vorfuehrung=...)).
# Build 374: 25 statt 12 Sekunden ("Super Mario World koennte ruhig 20-30
# Sekunden laufen").
SPIEL_SEKUNDEN = 25.0
# Build 374: nach der Rueckkehr aus dem Spiel und bevor der Heft-Test
# weiterblaettert, je 2 s laenger ("bevor du die Anleitung zeigst, kurz 2
# Sekunden laenger warten, und den Testbericht auch 2 Sekunden laenger").
NACH_SPIEL = 3.5
HEFT_ERSTER = 4.0
SPIEL_SYSTEM = "SNES"
SPIEL_NAME = "super mario world"
# BUILD 420, NUTZERWUNSCH: "in der Vorfuehrung nicht mehr durch die Arcade-
# oder C64-Spiele scrollen, sondern durch SNES oder Mega Drive" - und
# "irgendein SNES-Spiel starten anstatt Super Mario World und dann auch
# wieder die Anleitung dazu sowie den Testbericht von Kultboy! Auch die
# eigenen Testseiten mit Bewertung anzeigen!"
#
# Die Spieleliste-Stationen nehmen eine dieser Kategorien (zufaellig,
# sofern sie lang genug ist), sonst wie bisher die laengste.
LISTE_SYSTEME = ("SNES", "Genesis")
# Das Spiel in Kapitel 3: ein zufaelliges SNES-Spiel - bevorzugt eins, zu
# dem es eine Anleitung, einen bekannten Kultboy-Test und eine eigene
# Wertung gibt (Punkte: SPIEL_PUNKTE). Geprueft werden nur die Spiele mit
# Kultboy-Zuordnung oder eigener Wertung und eine Stichprobe von
# SPIEL_STICHPROBE weiteren - die Anleitung jedes Spiels zu suchen,
# dauerte auf dem MiSTer Sekunden.
SPIEL_PUNKTE = {"anleitung": 2, "kultboy": 2, "wertung": 1}
SPIEL_STICHPROBE = 150
# Was die Hand in den Bildschirmen drueckt, die schreiben KOENNTEN (Build
# 420): nur hoch und runter - speichern, loeschen, senden geht dort nur
# mit A, links/rechts, Select oder einem Buchstaben. Am Ende kommt B.
EIGENER_TEST_TASTEN = ("down", "down", "down", "up", "up", "up")
TOWN_FENSTER_TASTEN = ("up", "up", "up", "down", "down", "down")
# Build 427: Netplay-Raeume, Erste Hilfe, Speicherplatz, Netzwerk und
# Geheimnisse - auch dort nur hoch und runter (A taete etwas: beitreten,
# WLAN einrichten, Details oeffnen).
NETPLAY_TASTEN = ("down", "down", "up", "up")
BLAETTERN_TASTEN = ("down", "down", "down", "up", "up", "up")
# Die Gruppen des Systemmenues, die Kapitel 8 der Reihe nach oeffnet
# ("Aussehen" zeigt Kapitel 4, "Dragend Town" Kapitel 7).
MENUE_RUNDGANG = ("sys_group_lists", "sys_group_picture", "sys_group_sound",
                  "sys_group_covers", "sys_group_games", "sys_group_attract",
                  "sys_group_input", "sys_group_net", "sys_group_start",
                  "sys_group_help", "sys_group_ra", "sys_group_stats",
                  "sys_group_info")
# Das Jahr, in das die Zeitmaschine reist (das naechste mit Spielen).
ZEITREISE_JAHR = 1991

# Wie lange B gehalten werden muss, damit die Vorfuehrung endet.
HALTEN_ENDE = 0.9
TAKT = 0.05


def _t(de, en):
    return de if current_lang() == "de" else en


def _zahl(n):
    try:
        s = "{:,}".format(int(n))
    except Exception:                                    # noqa: BLE001
        return str(n)
    return s.replace(",", ".") if current_lang() == "de" else s


def _dez(x, stellen=1):
    s = ("%." + str(stellen) + "f") % x
    return s.replace(".", ",") if current_lang() == "de" else s


# ======================================================================
# DIE EINSTELLUNGEN IN SECHS GRUPPEN
# ======================================================================
# Nach dem, was eine Einstellung FUER DEN NUTZER tut - nicht nach dem
# Ordner, in dem sie im Systemmenue steht. Damit die Zuordnung nicht
# still veraltet, prueft tools/test_vorfuehrung.py, dass JEDE Aktion aus
# fe/menu.py hier einer Gruppe zugeordnet ist.
#
# (schluessel, (Name de, en), (Erklaerung de, en), Aktionen, gezeigt)
# "gezeigt" sind die Aktionen, deren aktueller Wert auf der Seite steht.
GRUPPEN = (
    ("darstellung", ("Darstellung", "Appearance"),
     ("Farben, Ansichten, Schrift, Masken, Rand und Effekte.",
      "Colours, views, font, masks, margins and effects."),
     ("pakete", "theme", "theme_eigen_speichern", "theme_eigen_bearbeiten",
      "dragend_logo", "menu_bild", "schrift", "feinheiten", "hintergrund",
      "masken",
      "ansicht", "ansicht_haupt", "overscan_x", "overscan_y",
      "pulse_effect", "weihnachten", "ladebild", "eq_effect",
      "track_marquee",
      "crtmenu", "scharf_verkleinern", "tastenlegende", "crt_test"),
     ("theme", "ansicht_haupt", "ansicht", "masken")),
    ("navigation", ("Navigation", "Navigation"),
     ("Wie schnell und in welcher Ordnung du durch die Listen kommst.",
      "How fast and in what order you move through the lists."),
     ("scroll_tempo", "ordner_zuerst", "favoriten_zuerst",
      "ordner_zahlen", "versteckt", "hauptseite"),
     ("scroll_tempo", "ordner_zuerst", "favoriten_zuerst")),
    ("bibliothek", ("Spielebibliothek", "Game library"),
     ("Was in den Listen steht, woher Cover kommen, Cores und Erfolge.",
      "What is in the lists, where covers come from, cores, achievements."),
     ("curated", "rom_filter", "einzelordner", "fremdquellen",
      "cover_basis", "multidisc", "versionen", "romwacht", "romwacht_auto", "rescan",
      "nachscan", "rom_suche", "boxart_download", "gameinfo_download", "cores",
      "core_neu", "core_uebersicht", "stelle_an", "eigen_liste", "ra_umgehung",
      "zaparoo", "computer_check",
      # Build 359
      "arcade_check",
      "invade_a_load", "ra_status", "ra_settings", "ra_settings_missing",
      "ra_toggle", "ra_profil", "top10_time", "top10_launches",
      "milestones", "trophy_room", "year_review", "diary",
      # Build 346: die eigenen Wertungen
      "wertungen", "wertung_fragen", "wertung_fragen_ab", "wertung_liste",
      "wertung_kategorien", "wertung_stempel", "wertung_zweit",
      "wertung_heft", "wertung_monatsheft", "wertung_csv",
      # Build 350
      "kultboy_an",
      # Build 351
      "zeitmaschine_an",
      # Build 352
      "zeitreise_effekt_an"),
     ("fremdquellen", "rom_filter", "multidisc")),
    ("performance", ("Performance", "Performance"),
     ("Was das Frontend schneller macht - Miniaturen und Scrollen.",
      "What makes the frontend faster - thumbnails and scrolling."),
     ("thumb_prewarm", "thumb_pruefen", "thumb_auftrag", "thumb_clear",
      "arbeitskopien",
      "fb_size", "fast_scroll", "cover_sofort", "network_wait"),
     ("fast_scroll", "cover_sofort")),
    ("bedienung", ("Bedienung", "Controls"),
     ("Tasten, Sprache, Ton, Musik und der Bildschirmschoner.",
      "Buttons, language, sound, music and the screensaver."),
     ("language", "remap", "remap_reset", "pad_wie_osd", "swap_ok_back",
      "y_favorit", "menue_einfach",
      "pad_ausstieg",
      "padtest",
      "sfx", "music", "music_source", "volume", "attract",
      "attract_delay", "attract_art", "attract_spielzeit",
      "attract_systeme",
      "ziehung_spannung", "zufall_systeme", "help",
      "setup_wizard"),
     ("language", "music", "attract")),
    ("system", ("System", "System"),
     ("Start, Updates, Uhrzeit, Stream und alles rund um den MiSTer.",
      "Start-up, updates, clock, stream and everything about the MiSTer."),
     ("timezone", "autostart", "update_check", "version", "update_all", "osd",
      "osd_beta",
      "reboot", "quit", "redraw", "secrets", "credits", "stream_overlay",
      "vorfuehrung", "sicherung", "spielstaende",
      "speicherplatz", "aufraeumen", "rom_loeschen_an",
      "rom_papierkorb", "rueckfall", "erste_hilfe", "netzwerk",
      "verwaltung", "verwaltung_pin", "handy",
      "fehlerbericht",
      # Build 477: anmelden ohne Discord
      "town_anmelden",
      # Build 399: Dragend Town
      "town_test", "town_spielt", "town_erfolge", "town_netplay_an",
      # Build 400: der Town-Bot
      "town_tafel", "town_tafel_an",
      # Build 405: Town-Fenster und Freundesnachrichten
      "town_fenster", "town_post", "town_post_an", "town_dm_an",
      # Build 411: gemeinsame Wertungen
      "town_wertungen_an", "town_vergleich",
      # Build 413: Retro-Quiz und Town-Ticker
      "town_quiz", "town_ticker_an",
      # Build 424: Netplay-Raeume (misternetplay)
      "netplay_raeume",
      # Build 426: Netplay mit dem Pad einrichten
      "netplay_einrichten"),
     ("autostart", "update_check", "timezone")),
)


def gruppe_von(kind):
    """Der Gruppenschluessel einer Aktion - oder None."""
    for schl, _n, _e, kinds, _g in GRUPPEN:
        if kind in kinds:
            return schl
    return None


def einstellungen_gruppiert(MENU):
    """{gruppe: [(kind, beschriftung)]} aus GENAU dem Systemmenue, das der
    Nutzer sieht - mit den Werten von jetzt. Unbekanntes landet unter
    "system", damit nichts verschwindet."""
    raus = dict((g[0], []) for g in GRUPPEN)
    try:
        baum = MENU.system_items()
    except Exception:                                    # noqa: BLE001
        return raus

    def lauf(knoten, tiefe=0):
        if tiefe > 4 or not isinstance(knoten, dict) or knoten.get("suche"):
            return
        for unter in (knoten.get("folders", {}) or {}).values():
            lauf(unter, tiefe + 1)
        for e in (knoten.get("items", ()) or ()):
            try:
                text, kind = str(e[0]), e[1]
            except Exception:                            # noqa: BLE001
                continue
            if not isinstance(kind, str):
                continue
            raus[gruppe_von(kind) or "system"].append((kind, text))
    lauf(baum)
    return raus


def wert_aus_beschriftung(text):
    """ "Farbschema: Dunkel (Standard) -> naechstes" -> "Farbschema:
    Dunkel (Standard)". Die Beschriftung nennt den Wert VOR dem Pfeil."""
    return str(text).split(" -> ")[0].strip()


# ======================================================================
# DIE GESCHWINDIGKEIT
# ======================================================================
def _wiederholung(fe, ms):
    """(Intervall in ms, Sprungweite) beim Halten von hoch/runter - mit
    den Funktionen, die das im Betrieb rechnen (fe/input.py)."""
    try:
        import fe.input as I
        g = ms / 1000.0
        boden = min(I.REPEAT_FLOOR_MAX,
                    max(I.REPEAT_FLOOR_MIN, g * I.REPEAT_MESS_RESERVE))
        iv = fe.inp._tempo_anwenden(boden, g, I.REPEAT_FLOOR_MIN, False)
        # _sprung_merken() legt die Weite in der echten Eingabe ab - nach
        # dem Ablesen wieder so wie vorher, die Vorfuehrung aendert nichts.
        alt = dict(getattr(fe.inp, "_sprung_je_akt", None) or {})
        try:
            fe.inp._sprung_merken("down", boden, iv, g, False)
            k = int(fe.inp._sprung_je_akt.get("down", 1) or 1)
        finally:
            fe.inp._sprung_je_akt = alt
        return iv * 1000.0, max(1, k)
    except Exception:                                    # noqa: BLE001
        return ms * 1.15, 1


class SitzungUnberuehrt(object):
    """Die Ansichten der Sitzung danach genau so, wie sie waren - und
    solange NICHT als "benutzt" merken: sonst bereitete "Miniaturen
    vorbereiten" danach Kastengroessen fuer Ansichten vor, die der Nutzer
    nie eingeschaltet hat (Build 338, ANSICHTEN_BENUTZT_FILE). Gilt fuer
    die Messung (auch die von --show) und die ganze Vorfuehrung; darf
    verschachtelt werden."""

    def __init__(self, fe, fm=None):
        self.fe = fe
        # Stillgelegt wird genau der Name, den ansicht_setzen() aufruft:
        # die globalen Namen seines Moduls (auf dem Geraet __main__).
        self.g = None
        methode = getattr(type(fe), "ansicht_setzen", None)
        if methode is not None:
            self.g = getattr(methode, "__globals__", None)
        if self.g is None:
            modul = fm if fm is not None else sys.modules.get(
                type(fe).__module__)
            self.g = getattr(modul, "__dict__", None)

    def __enter__(self):
        fe = self.fe
        self.je_kat = dict(getattr(fe, "_ansicht_je_kat", None) or {})
        self.hatte_je_kat = hasattr(fe, "_ansicht_je_kat")
        self.haupt = getattr(fe, "_ansicht_haupt", None)
        self.hatte_haupt = hasattr(fe, "_ansicht_haupt")
        self.echt = (self.g or {}).get("ansicht_benutzt_merken")
        if self.echt is not None:
            self.g["ansicht_benutzt_merken"] = lambda *a, **k: None
        return self

    def __exit__(self, *_a):
        fe = self.fe
        if self.echt is not None:
            self.g["ansicht_benutzt_merken"] = self.echt
        if self.hatte_je_kat:
            fe._ansicht_je_kat = self.je_kat
        if self.hatte_haupt:
            fe._ansicht_haupt = self.haupt
        return False


def tempo_messen(fe, S, BENCH, schritte=12, abbrechen=None, kat=None):
    """Ein Scrollschritt je Ansicht, alles warm - mit DERSELBEN
    Schrittfunktion wie Abschnitt J des Bench. Liefert eine Liste von
    dicts (seite, ansicht, ms, schritte_s, iv_ms, sprung, zeilen_s) und
    (kategorie, eintraege). abbrechen() wird zwischen den Ansichten
    gefragt; True beendet die Messung mit dem, was da ist. Seite,
    Position und die Ansichten der Sitzung stehen danach wie vorher,
    auf die Karte wird nichts gemerkt (SitzungUnberuehrt).

    kat (Build 420): (Index, Eintraege, Name) der Kategorie fuer die
    Spieleliste - None heisst die laengste (wie bisher, so misst --show)."""
    with SitzungUnberuehrt(fe):
        return _tempo_messen(fe, S, BENCH, schritte, abbrechen, kat)


def _tempo_messen(fe, S, BENCH, schritte, abbrechen, kat=None):
    raus = []
    merk = (getattr(fe, "page", 0), getattr(fe, "cat_i", 0),
            getattr(fe, "item_i", 0), list(getattr(fe, "nav_path", []) or []),
            getattr(fe, "scroll", 0))
    kat_i, kat_n, kat_name = kat or BENCH._groesste_kategorie(fe)
    try:
        for seite in (0, 1):
            if seite == 1:
                if kat_i is None:
                    continue
                fe.cat_i = kat_i
                fe.nav_path = []
            fe.page = seite
            for ansicht in BENCH.ansichten_der_seite(S, seite):
                if abbrechen is not None and abbrechen():
                    return raus, (kat_name, kat_n)
                try:
                    if BENCH.ansicht_einstellen(fe, seite,
                                                ansicht) != ansicht:
                        continue
                    schritt = BENCH.schritt_funktion(fe, seite)
                    for i in range(schritte):
                        schritt(i)
                    fenster = BENCH.fenster_spanne(fe, seite)
                    t0 = time.perf_counter()
                    for i in range(schritte):
                        schritt(i % fenster)
                    ms = (time.perf_counter() - t0) * 1000.0 / schritte
                except Exception:                        # noqa: BLE001
                    continue
                iv, k = _wiederholung(fe, ms)
                raus.append({"seite": seite, "ansicht": ansicht,
                             "ms": ms, "schritte_s": 1000.0 / max(0.01, ms),
                             "iv_ms": iv, "sprung": k,
                             "zeilen_s": 1000.0 / max(0.01, iv) * k})
    finally:
        fe.page, fe.cat_i, fe.item_i, fe.nav_path, fe.scroll = merk
    return raus, (kat_name, kat_n)


def kategorie_oeffnen_ms(fe, BENCH, kat=None):
    """Die groesste Kategorie oeffnen: Liste aufbereiten und erstes Bild
    (wie Abschnitt R des Bench, einmal). (ms, name, eintraege) oder
    None. kat (Build 420): eine andere Kategorie, siehe tempo_messen()."""
    kat_i, kat_n, kat_name = kat or BENCH._groesste_kategorie(fe)
    if kat_i is None:
        return None
    merk = (fe.page, fe.cat_i, getattr(fe, "item_i", 0),
            getattr(fe, "scroll", 0), list(getattr(fe, "nav_path", []) or []))
    try:
        node = fe.cats[kat_i][1]
        node.pop("_display_items_cache", None)
        if hasattr(fe, "_anzeige_geaendert"):
            fe._anzeige_geaendert()
        t0 = time.perf_counter()
        fe.page, fe.cat_i, fe.nav_path = 1, kat_i, []
        fe.item_i = fe.scroll = 0
        fe._force_full_redraw = True
        fe.fb.mark_full_redraw()
        fe.draw()
        return (time.perf_counter() - t0) * 1000.0, kat_name, kat_n
    except Exception:                                    # noqa: BLE001
        return None
    finally:
        (fe.page, fe.cat_i, fe.item_i, fe.scroll, fe.nav_path) = merk


def ansicht_name(ansicht):
    try:
        return t("ansicht_" + ansicht)
    except Exception:                                    # noqa: BLE001
        return ansicht


# ======================================================================
# HALTEN ERKENNEN (B eine Sekunde = Ende)
# ======================================================================
def _eviocgkey(laenge):
    return (2 << 30) | (laenge << 16) | (ord("E") << 8) | 0x18


def taste_gehalten(inp, codes):
    """Ist eine dieser Tasten JETZT an irgendeinem Geraet gedrueckt?
    Gefragt wird der Kernel (EVIOCGKEY) - die Eingabeschicht meldet
    Tasten nur beim Druecken. Geht das nicht, ist die Antwort False."""
    try:
        geraete = list(getattr(inp, "devices", {}).values())
    except Exception:                                    # noqa: BLE001
        return False
    for d in geraete:
        fd = getattr(d, "fd", None)
        if fd is None or fd < 0:
            continue
        try:
            puffer = bytearray(96)
            fcntl.ioctl(fd, _eviocgkey(len(puffer)), puffer, True)
        except Exception:                                # noqa: BLE001
            continue
        for c in codes:
            if 0 <= c < len(puffer) * 8 and puffer[c // 8] & (1 << (c % 8)):
                return True
    return False


def _zurueck_codes():
    try:
        import fe.input as I
        return [c for c, a in I.KEYMAP.items() if a == "back" and c >= 0]
    except Exception:                                    # noqa: BLE001
        return []


# ======================================================================
# DAS ZEICHNEN DER SEITEN
# ======================================================================
class Leinwand(object):
    """Masse und Farben einer Seite - einmal je Zeichnen geholt, damit
    ein waehrend der Vorfuehrung angewendetes Farbschema sofort gilt."""

    def __init__(self, fe, fm):
        fb = fe.fb
        self.fb = fb
        self.W, self.H = fb.width, fb.height
        try:
            L = fe.layout_cats()
            self.ox, self.oy = L["ox"], L["oy"]
        except Exception:                                # noqa: BLE001
            self.ox, self.oy = self.W // 20, self.H // 20
        self.s = max(1, min(3, self.H // 360))
        # Titel eine Stufe groesser - ausser auf der Roehre, dort passt
        # die Haelfte der Kapiteltitel sonst nicht in die Zeile, und
        # wechselnde Groessen von Seite zu Seite saehen nach Fehler aus.
        self.st = self.s + 1 if self.W >= 640 else self.s
        self.zh = 12 * self.s                     # Zeilenhoehe
        self.bg = getattr(fm, "C_BG", (16, 18, 24))
        self.panel = getattr(fm, "C_PANEL", (28, 32, 44))
        self.text = getattr(fm, "C_TEXT", (220, 224, 232))
        self.dim = getattr(fm, "C_DIM", (120, 126, 140))
        self.titel = getattr(fm, "C_TITLE", (255, 255, 255))
        self.akzent = getattr(fm, "C_ACCENT", (66, 133, 244))
        self.breite = self.W - 2 * self.ox
        self.zeichen = max(10, self.breite // (8 * self.s))

    def schrift(self, x, y, text, skala, farbe, hg=None):
        if y < 0 or y + 8 * skala > self.H:
            return
        maxc = max(1, (self.W - x) // (8 * skala))
        self.fb.text(x, y, str(text)[:maxc], skala, farbe,
                     self.bg if hg is None else hg)

    def passend(self, text, skala, breite=None):
        """Die groesste Skala <= skala, in der text in die Breite passt."""
        breite = self.breite if breite is None else breite
        while skala > 1 and len(text) * 8 * skala > breite:
            skala -= 1
        return skala


def umbrechen(text, zeichen):
    zeilen, cur = [], ""
    for wort in str(text).split():
        probe = (cur + " " + wort).strip()
        if len(probe) <= zeichen:
            cur = probe
        else:
            if cur:
                zeilen.append(cur)
            cur = wort[:zeichen]
    if cur:
        zeilen.append(cur)
    return zeilen or [""]


def _rahmen(fb, x, y, w, h, farbe, dicke=1):
    fb.rect(x, y, w, dicke, farbe)
    fb.rect(x, y + h - dicke, w, dicke, farbe)
    fb.rect(x, y, dicke, h, farbe)
    fb.rect(x + w - dicke, y, dicke, h, farbe)


def mini_oberflaeche(lw, x, y, w, h, farben, name=None, aktiv=False):
    """Eine kleine Beispieloberflaeche in den Farben eines Schemas:
    Hintergrund, Titel, drei Listenzeilen (eine markiert), ein Panel."""
    fb = lw.fb
    bg, panel, text, dim, titel, akzent = (
        farben["C_BG"], farben["C_PANEL"], farben["C_TEXT"],
        farben["C_DIM"], farben["C_TITLE"], farben["C_ACCENT"])
    fb.rect(x, y, w, h, bg)
    _rahmen(fb, x, y, w, h, lw.akzent if aktiv else panel,
            max(1, lw.s) if aktiv else 1)
    pad = max(2, w // 16)
    k = max(1, min(lw.s, (w - 2 * pad) // (6 * 8 * 2) or 1))
    if 6 * 8 * k <= w - 2 * pad and 8 * k < h // 3:
        fb.text(x + pad, y + pad, "MiSTer", k, titel, bg)
    zeile_h = max(2, h // 9)
    y0 = y + pad + 10 * k
    liste_w = (w - 3 * pad) * 3 // 5
    for i, (farbe, laenge) in enumerate(((text, 0.8), (titel, 0.6),
                                         (dim, 0.7))):
        yy = y0 + i * (zeile_h + max(2, zeile_h // 2))
        if yy + zeile_h > y + h - pad:
            break
        if i == 1:
            fb.rect(x + pad, yy - 1, liste_w, zeile_h + 2, akzent)
        fb.rect(x + pad + 2, yy + zeile_h // 4,
                int((liste_w - 4) * laenge), max(1, zeile_h // 2), farbe)
    px = x + 2 * pad + liste_w
    ph = max(4, h - (y0 - y) - pad)
    if px + pad < x + w:
        fb.rect(px, y0, x + w - pad - px, ph, panel)
    if name:
        lw.schrift(x, y + h + 2 * lw.s, name[:max(1, w // (8 * lw.s))],
                   lw.s, lw.akzent if aktiv else lw.text)


class Seite(object):
    """Eine Praesentationsseite: Kopf, Titel, Bloecke, Fusszeile.

    Bloecke (Tupel):
      ("h", text)                    Zwischenueberschrift (Akzentfarbe)
      ("t", text)                    Fliesstext, umgebrochen
      ("d", text)                    leiser Text
      ("kv", schluessel, wert)       Zeile: links leise, rechts hell
      ("bar", text, wert, anteil)    Balken 0..1 mit Beschriftung
      ("gross", text)                grosse Zeile, zentriert
      ("schemata", [(name, farben, aktiv)])   Design-Vorschau
      ("muster", farben)             grosse Vorschau mit Farbfeldern
      ("leer",)
    """

    def __init__(self, kapitel, titel, bloecke, fuss=None):
        self.kapitel = kapitel
        self.titel = titel
        self.bloecke = list(bloecke)
        self.fuss = fuss

    # --- Hoehen -------------------------------------------------------
    def _zeilen(self, lw, block):
        """Ein Block als Liste von Teilzeilen (hoehe, zeichnen(y))."""
        art = block[0]
        s, zh, x0 = lw.s, lw.zh, lw.ox
        raus = []
        if art == "leer":
            raus.append((zh // 2, lambda y: None))
        elif art in ("t", "d"):
            farbe = lw.text if art == "t" else lw.dim
            for z in umbrechen(block[1], lw.zeichen):
                raus.append((zh, lambda y, z=z, f=farbe:
                             lw.schrift(x0, y, z, s, f)))
        elif art == "h":
            raus.append((zh + 3 * s, lambda y, z=block[1]:
                         lw.schrift(x0, y + 3 * s, z, s, lw.akzent)))
        elif art == "kv":
            k, v = str(block[1]), str(block[2])
            spalte = getattr(lw, "kv_spalte", None) or min(len(k) + 2,
                                                            lw.zeichen // 2)
            if len(k) + 2 > spalte:
                # Schmaler Schirm, langer Name: der Name bekommt eine
                # eigene Zeile, der Wert steht eingerueckt darunter -
                # abgeschnitten ("Ansicht Hauptsei") liest es niemand.
                raus.append((zh, lambda y, k=k: lw.schrift(x0, y, k, s,
                                                            lw.dim)))
                for z in umbrechen(v, max(6, lw.zeichen - 2)):
                    raus.append((zh, lambda y, z=z: lw.schrift(
                        x0 + 2 * 8 * s, y, z, s, lw.titel)))
            else:
                vz = umbrechen(v, max(6, lw.zeichen - spalte))
                for i, z in enumerate(vz):
                    def zeich(y, z=z, i=i):
                        if i == 0:
                            lw.schrift(x0, y, k, s, lw.dim)
                        lw.schrift(x0 + spalte * 8 * s, y, z, s, lw.titel)
                    raus.append((zh, zeich))
        elif art == "bar":
            text, wert, anteil = block[1], block[2], max(0.0, min(1.0,
                                                                   block[3]))

            def zeich(y):
                lw.schrift(x0, y, text, s, lw.text)
                wz = str(wert)
                lw.schrift(x0 + lw.breite - len(wz) * 8 * s, y, wz, s,
                           lw.titel)
                by = y + 9 * s
                bh = max(3, 4 * s)
                lw.fb.rect(x0, by, lw.breite, bh, lw.panel)
                lw.fb.rect(x0, by, max(1, int(lw.breite * anteil)), bh,
                           lw.akzent)
            raus.append((9 * s + max(3, 4 * s) + 5 * s, zeich))
        elif art == "gross":
            k = lw.passend(block[1], lw.st + 1)

            def zeich(y, k=k):
                tx = block[1]
                lw.schrift(x0 + max(0, (lw.breite - len(tx) * 8 * k) // 2),
                           y, tx, k, lw.titel)
            raus.append((12 * k, zeich))
        elif art == "schemata":
            eintraege = block[1]
            n = max(1, len(eintraege))
            spalten = min(n, 4 if lw.W >= 640 else 3)
            luecke = max(4, 6 * s)
            tw = (lw.breite - (spalten - 1) * luecke) // spalten
            th = max(24, tw * 9 // 16)
            reihen = (n + spalten - 1) // spalten
            zeile_h = th + 12 * s + luecke
            for r in range(reihen):
                def zeich(y, r=r):
                    for c in range(spalten):
                        i = r * spalten + c
                        if i >= n:
                            break
                        name, farben, aktiv = eintraege[i]
                        mini_oberflaeche(lw, x0 + c * (tw + luecke), y, tw,
                                         th, farben, name, aktiv)
                raus.append((zeile_h, zeich))
        elif art == "muster":
            farben = block[1]
            th = max(30, min(lw.H // 3, lw.breite * 9 // 32))
            tw = th * 16 // 9

            def zeich(y):
                mini_oberflaeche(lw, x0, y, tw, th, farben)
                fx = x0 + tw + 8 * s
                feld = max(6, 7 * s)
                namen = ((_t("Hintergrund", "Background"), "C_BG"),
                         (_t("Panel", "Panel"), "C_PANEL"),
                         (_t("Text", "Text"), "C_TEXT"),
                         (_t("Titel", "Title"), "C_TITLE"),
                         (_t("Akzent", "Accent"), "C_ACCENT"),
                         (_t("Leise", "Dim"), "C_DIM"))
                for i, (nm, key) in enumerate(namen):
                    yy = y + i * max(feld + 2 * s, th // 6)
                    if yy + feld > y + th + 6 * s:
                        break
                    lw.fb.rect(fx, yy, feld, feld, farben[key])
                    _rahmen(lw.fb, fx, yy, feld, feld, lw.dim)
                    lw.schrift(fx + feld + 4 * s, yy, nm, s, lw.text)
            raus.append((th + 8 * s, zeich))
        return raus

    def alle_zeilen(self, lw):
        # Alle Werte einer Seite in EINER Spalte - sonst springt der
        # rechte Rand von Zeile zu Zeile.
        schl = [len(str(b[1])) for b in self.bloecke if b[0] == "kv"]
        lw.kv_spalte = (min(max(schl) + 2, lw.zeichen // 2)
                        if schl else None)
        raus = []
        for b in self.bloecke:
            raus.extend(self._zeilen(lw, b))
        return raus

    # --- Zeichnen ----------------------------------------------------
    def zeichnen(self, fe, fm, scroll=0, auto=True, hinweis=None):
        """Die Seite zeichnen. Liefert das groesste sinnvolle scroll."""
        lw = Leinwand(fe, fm)
        fb, s = lw.fb, lw.s
        fb.clear(lw.bg)
        y = kopf_zeichnen(lw, self.kapitel, auto)
        k = lw.passend(self.titel, lw.st)
        lw.schrift(lw.ox, y, self.titel, k, lw.titel)
        y += 10 * k + 4 * s
        fb.rect(lw.ox, y, lw.breite, max(1, s // 2 or 1), lw.panel)
        y += 5 * s
        unten = lw.H - lw.oy - 2 * lw.zh
        zeilen = self.alle_zeilen(lw)
        # das groesste scroll, bei dem der Rest noch die Flaeche fuellt
        platz = unten - y
        maxscroll = 0
        rest = 0
        for i in range(len(zeilen) - 1, -1, -1):
            rest += zeilen[i][0]
            if rest > platz:
                maxscroll = i + 1
                break
        scroll = max(0, min(scroll, maxscroll))
        yy = y
        for hoehe, zeich in zeilen[scroll:]:
            if yy + hoehe > unten:
                break
            zeich(yy)
            yy += hoehe
        fuss_zeichnen(lw, self.fuss, scroll > 0, scroll < maxscroll,
                      hinweis)
        fb.flip()
        return maxscroll


def kopf_zeichnen(lw, kapitel, auto):
    """Kopf: 'DRAGEND - VORFUEHRUNG', 'k / 6', Fortschrittsbalken.
    Liefert das y unter dem Kopf."""
    s = lw.s
    y = lw.oy
    links = _t("DRAGEND - VORFÜHRUNG", "DRAGEND - PRESENTATION")
    rechts = "%d / %d" % (kapitel, len(KAPITEL))
    if not auto:
        rechts = _t("Handbetrieb   ", "manual   ") + rechts
    lw.schrift(lw.ox, y, links, s, lw.dim)
    lw.schrift(lw.ox + lw.breite - len(rechts) * 8 * s, y, rechts, s,
               lw.dim)
    y += 10 * s
    n = len(KAPITEL)
    luecke = max(2, 2 * s)
    sw = (lw.breite - (n - 1) * luecke) // n
    bh = max(2, 2 * s)
    for i in range(n):
        lw.fb.rect(lw.ox + i * (sw + luecke), y, sw, bh,
                   lw.akzent if i < kapitel else lw.panel)
    return y + bh + 8 * s


def fuss_zeichnen(lw, fuss, nach_oben, nach_unten, hinweis=None):
    s = lw.s
    y = lw.H - lw.oy - 9 * s
    if hinweis is None:
        # Die laengste Fassung, die in die Zeile passt - abgeschnitten
        # waere genau das Ende weg ("B halten: E...").
        blaettern = bool(nach_oben or nach_unten)
        fassungen = [
            ("^v " + _t("blättern   ", "scroll   ") if blaettern else "")
            + _t("< zurück   > weiter   Select: von vorn   B halten: Ende",
                 "< back   > next   Select: restart   hold B: end"),
            ("^v   " if blaettern else "")
            + _t("< zurück   > weiter   Select   B halten: Ende",
                 "< back   > next   Select   hold B: end"),
            ("^v  " if blaettern else "")
            + _t("<  >   Select   B halten", "<  >   Select   hold B"),
        ]
        hinweis = fassungen[-1]
        for f in fassungen:
            if len(f) <= lw.zeichen:
                hinweis = f
                break
    lw.schrift(lw.ox, y, hinweis[:lw.zeichen], s, lw.dim)
    if fuss:
        fy = y - lw.zh
        lw.schrift(lw.ox, fy, str(fuss)[:lw.zeichen], s, lw.dim)


def ansage_zeichnen(fe, fm, kapitel, titel, zeilen, auto):
    """Die kurze Ansage vor einer Live-Station - im Stil der Seiten."""
    Seite(kapitel, titel, [("leer",)] + [("t", z) for z in zeilen if z]
          + [("leer",), ("d", _t("Gleich live im Frontend ...",
                                  "Live in the frontend in a moment ..."))]
          ).zeichnen(fe, fm, auto=auto)


# ======================================================================
# DIE VORFUEHRUNG
# ======================================================================
def grundname(label):
    """Ein Spielname ohne Klammerzusaetze, klein: "Super Mario World
    (USA) [!]" -> "super mario world"."""
    out, tiefe = [], 0
    for ch in str(label or ""):
        if ch in "([":
            tiefe += 1
        elif ch in ")]":
            tiefe = max(0, tiefe - 1)
        elif tiefe == 0:
            out.append(ch)
    return " ".join("".join(out).lower().split())


def spiel_finden(items, name=SPIEL_NAME):
    """Index des Spiels `name` in einer Spieleliste: zuerst genau der
    Name, sonst einer, der damit beginnt. None, wenn es keins gibt -
    dann wird NICHT irgendein anderes Spiel gestartet."""
    beginnt = None
    for i, it in enumerate(items or ()):
        try:
            if it[1] != "game":
                continue
            g = grundname(it[0])
        except (IndexError, TypeError):
            continue
        if g == name:
            return i
        if beginnt is None and g.startswith(name):
            beginnt = i
    return beginnt


def liste_kategorie(fe, BENCH, systeme=LISTE_SYSTEME, rnd=random):
    """(Index, Eintraege, Name) der Kategorie fuer die Spieleliste-
    Stationen (Build 420): zufaellig eine aus `systeme`, die direkt
    mindestens DEMO.LISTE_MIN_EINTRAEGE Eintraege (Spiele und Ordner)
    hat - sonst die laengste (BENCH._groesste_kategorie)."""
    passend = []
    try:
        for i, e in enumerate(getattr(fe, "cats", ()) or ()):
            if len(e) < 3 or e[2] not in systeme or not isinstance(
                    e[1], dict):
                continue
            n = (len(e[1].get("items") or ())
                 + len(e[1].get("folders") or {}))
            if n >= DEMO.LISTE_MIN_EINTRAEGE:
                passend.append((i, n, e[0]))
    except Exception:                                    # noqa: BLE001
        passend = []
    if passend:
        return rnd.choice(passend)
    return BENCH._groesste_kategorie(fe)


def spiele_im_baum(knoten, tiefe_max=6):
    """Alle startbaren Spiele eines Kategoriebaums: [(Ordnerpfad,
    Eintrag)] - flache zuerst. Keine fertigen .mgl."""
    raus = []
    schlange = [([], knoten)]
    while schlange:
        pfad, k = schlange.pop(0)
        if not isinstance(k, dict):
            continue
        for it in k.get("items") or ():
            try:
                if it[1] != "game" or not isinstance(it[0], str):
                    continue
                if it[2][4][1] == "mgl":
                    continue
            except (IndexError, TypeError):
                continue
            raus.append((pfad, it))
        if len(pfad) < tiefe_max:
            ordner = k.get("folders") or {}
            for n in sorted(ordner, key=lambda x: str(x).lower()):
                schlange.append((pfad + [n], ordner[n]))
    return raus


def spiel_waehlen(spiele, anleitung, kultboy, wertung,
                  stichprobe=SPIEL_STICHPROBE, rnd=random):
    """Das Spiel fuer Kapitel 3 (Build 420): aus [(pfad, eintrag)] eins
    mit den meisten Punkten (SPIEL_PUNKTE), unter gleich guten zufaellig.
    anleitung(eintrag), kultboy(eintrag), wertung(eintrag) -> bool.
    Geprueft werden die mit Kultboy-Zuordnung oder Wertung und eine
    Stichprobe. None ohne Spiele."""
    if not spiele:
        return None
    kandidaten, gesehen = [], set()

    def dazu(e):
        if id(e[1]) not in gesehen:
            gesehen.add(id(e[1]))
            kandidaten.append(e)

    for e in spiele:
        try:
            if kultboy(e[1]) or wertung(e[1]):
                dazu(e)
        except Exception:                                # noqa: BLE001
            continue
    for e in rnd.sample(spiele, min(stichprobe, len(spiele))):
        dazu(e)
    beste, punkte_max = [], -1
    for e in kandidaten:
        punkte = 0
        for art, fn in (("anleitung", anleitung), ("kultboy", kultboy),
                        ("wertung", wertung)):
            try:
                if fn(e[1]):
                    punkte += SPIEL_PUNKTE[art]
            except Exception:                            # noqa: BLE001
                pass
        if punkte > punkte_max:
            beste, punkte_max = [e], punkte
        elif punkte == punkte_max:
            beste.append(e)
    return rnd.choice(beste) if beste else None


def scroll_ziele(ziel, frames=28, einzeln=8):
    """Die Zeigerpositionen von 0 bis ziel: erst grosse Spruenge, die
    letzten `einzeln` Schritte einzeln - so sieht man, wie weit die Liste
    ist, und trotzdem dauert es nicht Minuten."""
    if ziel <= 0:
        return []
    einzeln = min(einzeln, ziel)
    grob = ziel - einzeln
    raus = []
    n = max(0, min(frames - einzeln, grob))
    for k in range(1, n + 1):
        raus.append(grob * k // n)
    raus.extend(range(grob + 1, ziel + 1))
    # doppelte heraus, Reihenfolge bleibt
    gesehen, ohne = set(), []
    for p in raus:
        if p not in gesehen and p > 0:
            gesehen.add(p)
            ohne.append(p)
    return ohne


class Ablauf(DEMO._Hand):
    """Wie DEMO._Hand, aber mit einem FESTEN Drehbuch (Build 367):
    jede Taste aus `schritte` genau einmal, die erste nach `erster`
    Sekunden, dann je `pause`; danach nichts mehr, und am Ende "back".

    WARUM NICHT DIE HAND SELBST: sie rechnet die naechste Taste bei
    jedem Aufruf neu ab "jetzt" - wer mit timeout=0 fragt (der
    Anleitungs-Betrachter fragt so, alle 0,05 s), bekaeme nie eine.
    Hier steht der Zeitpunkt fest."""

    # Bei timeout=0 auch nach dem echten Pad sehen (Build 466). Ab Werk
    # nicht: speist _anleitung_pult() Tasten in eine Tastatur ein, kaemen
    # sie hier als echte zurueck und braechen die Vorfuehrung ab.
    mitlesen = False

    def __init__(self, echt, schritte, pause, ende, erster=None):
        DEMO._Hand.__init__(self, echt, schritte, pause, ende)
        self._naechste = time.monotonic() + (
            self._pause if erster is None else max(0.0, erster))

    def read_action(self, timeout=None):
        frist = None if timeout is None else time.monotonic() + timeout
        while True:
            jetzt = time.monotonic()
            if jetzt >= self._ende:
                self._geduld -= 1
                if self._geduld < 0:
                    raise DEMO._Raus()
                return "back"
            if self._i < len(self._schritte) and jetzt >= self._naechste:
                akt = self._schritte[self._i]
                self._i += 1
                self._naechste = jetzt + self._pause
                return akt
            if frist is not None and jetzt >= frist and not (
                    self.mitlesen and self._echt is not None):
                return None
            if self._echt is not None:
                warte = TAKT if frist is None else max(
                    0.0, min(TAKT, frist - jetzt))
                try:
                    _akt = self._echt.read_action(timeout=warte)
                    if _akt is not None:
                        self.abbruch = True
                        DEMO.LETZTE_TASTE[0] = _akt
                        return "back"
                    if warte <= 0:
                        return None
                    continue
                except Exception:                        # noqa: BLE001
                    self._echt = None
            time.sleep(TAKT if frist is None
                       else max(0.0, min(TAKT, frist - jetzt)))
            if frist is not None and time.monotonic() >= frist:
                return None


class Schritt(object):
    """Eine Seite oder eine Live-Station.

    art "seite": bauen() liefert eine Seite.
    art "live":  ausfuehren(dauer) zeigt das echte Frontend und liefert
                 None (durchgelaufen) oder die gedrueckte Aktion."""

    def __init__(self, kapitel, art, name, dauer, bauen=None,
                 ausfuehren=None, ansage=None):
        self.kapitel = kapitel
        self.art = art
        self.name = name
        self.dauer = dauer
        self.bauen = bauen
        self.ausfuehren = ausfuehren
        self.ansage = ansage         # (titel, zeilen) vor einer Station


class Vorfuehrung(object):
    """Siehe Modulkommentar. lauf() ist der einzige Einstieg."""

    def __init__(self, fe, fm, S, BENCH, MENU=None, MASKEN=None,
                 SCHRIFTEN=None, A=None, log=None, messung=None,
                 tempo=1.0):
        self.fe, self.fm, self.S, self.BENCH = fe, fm, S, BENCH
        self.MENU, self.MASKEN, self.SCHRIFTEN, self.A = (MENU, MASKEN,
                                                          SCHRIFTEN, A)
        self.log = log
        self.messung = messung       # vorab gemessen (--show) oder None
        self.oeffnen = None
        self.tempo = tempo           # Faktor auf alle Dauern
        self.auto = True
        self.ende = False
        self._kat = None
        self._liste_kat = None       # Build 420: SNES oder Mega Drive
        self._wahl = None            # Build 420: (Kategorie, Pfad, Spiel)
        self._eingabe_kaputt = False
        self._kats = []              # Build 466: siehe _nachruecken()

    # --- Hilfen -------------------------------------------------------
    def _log(self, text):
        if self.log:
            try:
                self.log("Vorfuehrung: " + text)
            except Exception:                            # noqa: BLE001
                pass

    def _taste(self, timeout):
        """Eine Taste lesen. Klemmt die Eingabe, wird sie nicht weiter
        gefragt - und die Vorfuehrung laeuft von selbst weiter (ohne
        Eingabe gaebe es aus dem Handbetrieb sonst keinen Ausweg).
        fe.inp selbst wird NICHT angefasst: das Frontend braucht es
        danach wieder."""
        inp = None if self._eingabe_kaputt else getattr(self.fe, "inp", None)
        if inp is None:
            self.auto = True
            time.sleep(timeout)
            return None
        try:
            return inp.read_action(timeout=timeout)
        except Exception:                                # noqa: BLE001
            self._eingabe_kaputt = True
            self.auto = True
            return None

    def _kapitel_titel(self, nr):
        for k, (de, en) in KAPITEL:
            if k == nr:
                return _t(de, en)
        return ""

    def _spiele(self):
        try:
            from fe.show import _zaehlen
            return sum(_zaehlen(e[1]) for e in self.fe.cats
                       if isinstance(e[1], dict))
        except Exception:                                # noqa: BLE001
            return 0

    def _kategorien(self):
        raus = []
        for e in getattr(self.fe, "cats", ()) or ():
            try:
                from fe.show import _zaehlen
                n = _zaehlen(e[1])
            except Exception:                            # noqa: BLE001
                continue
            if n:
                raus.append((n, str(e[0])))
        raus.sort(reverse=True)
        return raus

    def _schemata(self):
        """[(schluessel, name, farben, aktiv)] der VERFUEGBAREN Schemata
        und die Zahl der noch geheimen."""
        fm = self.fm
        try:
            reihe = list(fm._available_theme_order())
            aktiv = fm.current_theme_name()
            namen = (fm.THEME_NAMES_DE if current_lang() == "de"
                     else fm.THEME_NAMES_EN)
            raus = [(k, namen.get(k, k), fm.THEMES[k], k == aktiv)
                    for k in reihe if k in fm.THEMES]
            geheim_alle = 1 + len(getattr(fm, "SECRET_THEME_META", {}))
            geheim_frei = sum(1 for k in reihe
                              if k == "secret_gold"
                              or k in [m["theme"] for m in getattr(
                                  fm, "SECRET_THEME_META", {}).values()])
            return raus, max(0, geheim_alle - geheim_frei)
        except Exception:                                # noqa: BLE001
            return [], 0

    def _zaehlen_ordner(self, modul, attr, endung):
        try:
            return modul.BAUM.zaehlen(getattr(modul, attr), endung)
        except Exception:                                # noqa: BLE001
            return None

    def _c_modul(self):
        try:
            if self.A is not None and self.A._LIB is not None:
                return _t("C-Modul libdragend Version %d",
                          "C module libdragend version %d") \
                    % self.A._LIB.dragend_version()
        except Exception:                                # noqa: BLE001
            pass
        return _t("reines Python (C-Modul nicht geladen)",
                  "pure Python (C module not loaded)")

    def _build(self):
        try:
            import json
            hier = os.path.dirname(os.path.dirname(os.path.abspath(
                __file__)))
            with open(os.path.join(hier, "LATEST_BUILD.json")) as f:
                return json.load(f).get("build_id", "?")
        except Exception:                                # noqa: BLE001
            return "?"

    def _rueckkehr(self):
        """(Median ms, Anzahl) der Rueckkehr aus dem Spiel - bevorzugt
        die Messungen seit Build 344 (mit Vorzeichnen)."""
        alle = MESS.rueckkehr_laden()
        neu = [e for e in alle if "vorgezeichnet_ms" in e] or alle
        werte = [e["gesamt_ms"] for e in neu]
        if not werte:
            return None
        return MESS.median(werte), len(werte)

    def _einstellungen(self):
        if self.MENU is None:
            return dict((g[0], []) for g in GRUPPEN)
        return einstellungen_gruppiert(self.MENU)

    # --- Die Seiten ---------------------------------------------------
    def seite_willkommen(self):
        fe = self.fe
        kats = self._kategorien()
        bl = [("t", _t("Dragend ist ein eigenes Menü für deinen MiSTer: "
                       "Spiele nach Systemen, mit Cover, Jahr und "
                       "Beschreibung - mit einem Tastendruck gestartet.",
                       "Dragend is a menu of its own for your MiSTer: "
                       "games by system, with cover, year and description "
                       "- started with one button press.")),
              ("leer",),
              ("kv", "Build", self._build()),
              ("kv", _t("Version", "Version"), self._version()),
              ("kv", _t("System", "System"), self._system()),
              ("kv", _t("Auflösung", "Resolution"),
               "%d x %d" % (fe.fb.width, fe.fb.height)),
              ("kv", _t("Rechenkern", "Engine"), self._c_modul()),
              ("kv", _t("Sammlung", "Collection"),
               _t("%s Spiele in %d Kategorien",
                  "%s games in %d categories")
               % (_zahl(self._spiele()), len(kats))),
              ("leer",),
              ("d", _t("In neun Kapiteln: deine Sammlung, ein Spiel von "
                       "der Liste und zurück, Gestaltung und "
                       "Einstellungen, die Geschwindigkeit - gemessen, "
                       "nicht behauptet -, dein Dragend, zusammen spielen "
                       "mit Town und Netplay und alles, was Dragend sonst "
                       "noch kann.",
                       "In nine chapters: your collection, a game from "
                       "the list and back, design and settings, the speed "
                       "- measured, not claimed -, your Dragend, playing "
                       "together with Town and netplay and everything else "
                       "Dragend can do."))]
        return Seite(1, self._kapitel_titel(1), bl)

    def _version(self):
        try:
            from fe.update_check import FRONTEND_VERSION
            return FRONTEND_VERSION
        except Exception:                                # noqa: BLE001
            return "?"

    def _system(self):
        try:
            u = os.uname()
            return "%s %s (%s)" % (u.sysname, u.release, u.machine)
        except Exception:                                # noqa: BLE001
            return "?"

    def seite_sammlung(self):
        kats = self._kategorien()
        gesamt = self._spiele()
        bl = [("kv", _t("Spiele", "Games"), _zahl(gesamt)),
              ("kv", _t("Kategorien", "Categories"), str(len(kats)))]
        try:
            kat_i, kat_n, kat_name = self.BENCH._groesste_kategorie(self.fe)
            if kat_i is not None:
                bl.append(("kv", _t("Längste Liste", "Longest list"),
                           _t("%s - %s Einträge", "%s - %s entries")
                           % (kat_name, _zahl(kat_n))))
        except Exception:                                # noqa: BLE001
            pass
        bl += [("leer",), ("h", _t("DIE GRÖSSTEN SAMMLUNGEN",
                                   "THE LARGEST COLLECTIONS"))]
        oben = kats[0][0] if kats else 1
        for n, name in kats[:8]:
            bl.append(("bar", name, _zahl(n), float(n) / max(1, oben)))
        if len(kats) > 8:
            bl.append(("d", _t("... und %d weitere Kategorien",
                               "... and %d more categories")
                       % (len(kats) - 8)))
        return Seite(2, self._kapitel_titel(2), bl)

    def seite_designs(self):
        schemata, geheim = self._schemata()
        bl = [("t", _t("Jedes Farbschema färbt das ganze Frontend - "
                       "hier im Kleinen, gleich darauf im Grossen.",
                       "Every colour scheme colours the whole frontend - "
                       "small here, full size in a moment.")),
              ("schemata", [(n, f, a) for _k, n, f, a in schemata])]
        zeilen = [("kv", _t("Farbschemata", "Colour schemes"),
                   _t("%d verfügbar", "%d available") % len(schemata)
                   + (_t(", %d weitere geheim", ", %d more secret")
                      % geheim if geheim else ""))]
        try:
            zeilen.append(("kv", _t("Ansichten", "Views"),
                           _t("Hauptseite %d, Spieleliste %d",
                              "main page %d, game list %d")
                           % (len(getattr(self.S, "ANSICHTEN_HAUPT", ())),
                              len(getattr(self.S, "ANSICHTEN", ())))))
        except Exception:                                # noqa: BLE001
            pass
        n = self._zaehlen_ordner(self.MASKEN, "MASKEN_DIR", ".txt")
        if n is not None:
            zeilen.append(("kv", _t("Lochmasken", "Shadow masks"),
                           _t("%d auf deiner Karte", "%d on your card") % n))
        n = self._zaehlen_ordner(self.SCHRIFTEN, "SCHRIFTEN_DIR", ".pf")
        if n is not None:
            zeilen.append(("kv", _t("Schriften", "Fonts"),
                           _t("%d auf deiner Karte", "%d on your card") % n))
        return Seite(4, self._kapitel_titel(4), bl + zeilen)

    def seite_einstellungen(self):
        gr = self._einstellungen()
        gesamt = sum(len(v) for v in gr.values())
        bl = [("t", _t("%d Einstellungen und Aktionen im Systemmenü - "
                       "nach dem geordnet, was sie für dich tun:",
                       "%d settings and actions in the system menu - "
                       "ordered by what they do for you:") % gesamt)]
        for schl, (de, en), (ede, een), _kinds, gezeigt in GRUPPEN:
            eintraege = gr.get(schl, [])
            bl.append(("h", "%s  (%d)" % (_t(de, en).upper(),
                                          len(eintraege))))
            bl.append(("d", _t(ede, een)))
            nach_kind = dict(eintraege)
            for kind in gezeigt:
                if kind in nach_kind:
                    bl.append(("t", "  " + wert_aus_beschriftung(
                        nach_kind[kind])))
        return Seite(4, _t("EINSTELLUNGEN IM ÜBERBLICK",
                           "SETTINGS AT A GLANCE"), bl)

    def seite_tempo(self):
        messung = self.messung or []
        bl = []
        try:
            faktor = float(self.S.load_scroll_tempo())
        except Exception:                                # noqa: BLE001
            faktor = 1.0
        if not messung:
            bl.append(("t", _t("Die Messung wurde abgebrochen - es gibt "
                               "keine Zahlen.",
                               "The measurement was cancelled - there "
                               "are no numbers.")))
        else:
            bl.append(("d", _t("Gemessen eben auf diesem Gerät: ms je "
                               "Schritt, wie viele Schritte das Bild "
                               "schafft, und - als Balken - wie viele "
                               "Zeilen je Sekunde kommen, wenn du die Taste "
                               "hältst (Scrollgeschwindigkeit %sx).",
                               "Measured just now on this device: ms per "
                               "step, how many steps the picture can do, "
                               "and - as bars - how many lines per second "
                               "arrive while you hold the button (scroll "
                               "speed %sx).")
                       % _dez(faktor, 2).rstrip("0").rstrip(",.")))
            oben = max(m["zeilen_s"] for m in messung) or 1.0
            for seite, kopf in ((0, _t("HAUPTSEITE", "MAIN PAGE")),
                                (1, _t("SPIELELISTE", "GAME LIST"))):
                teil = [m for m in messung if m["seite"] == seite]
                if not teil:
                    continue
                bl.append(("h", kopf))
                schmal = self.fe.fb.width < 640
                for m in teil:
                    if schmal:
                        wert = "%s ms  %d/s" % (_dez(m["ms"]),
                                                int(round(m["zeilen_s"])))
                    else:
                        wert = _t("%s ms - möglich %d/s - gehalten "
                                  "%d Zeilen/s",
                                  "%s ms - up to %d/s - held %d lines/s") % (
                            _dez(m["ms"]), int(round(m["schritte_s"])),
                            int(round(m["zeilen_s"])))
                    bl.append(("bar", ansicht_name(m["ansicht"]), wert,
                               m["zeilen_s"] / oben))
            bl.append(("d", _t("Eine gehaltene Taste wiederholt nie "
                               "schneller, als das Bild gezeichnet ist - "
                               "sonst liefe die Liste nach dem Loslassen "
                               "weiter. Auf 3x und 4x springt ein Schritt "
                               "mehrere Zeilen.",
                               "A held button never repeats faster than the "
                               "picture is drawn - otherwise the list would "
                               "keep running after you let go. At 3x and 4x "
                               "a step jumps several lines.")))
        bl.append(("h", _t("UND SONST", "AND ALSO")))
        sd = getattr(self.fe, "_startdauer", None)
        if sd:
            bl.append(("kv", _t("Start bis Kategorien", "Start to categories"),
                       "%s s" % _dez(sd)))
        if self.oeffnen:
            ms, name, n = self.oeffnen
            bl.append(("kv", _t("Kategorie öffnen", "Open a category"),
                       _t("%s ms (%s, %s Einträge)",
                          "%s ms (%s, %s entries)")
                       % (_dez(ms, 0), name, _zahl(n))))
        rk = self._rueckkehr()
        if rk:
            bl.append(("kv", _t("Rückkehr aus dem Spiel", "Back from a game"),
                       _t("%s s (Median aus %d)", "%s s (median of %d)")
                       % (_dez(rk[0] / 1000.0, 2), rk[1])))
        else:
            bl.append(("kv", _t("Rückkehr aus dem Spiel", "Back from a game"),
                       _t("noch nicht gemessen - einmal ein Spiel starten",
                          "not measured yet - start a game once")))
        return Seite(5, self._kapitel_titel(5), bl)

    def seite_dein(self):
        schemata, _g = self._schemata()
        aktiv = [s for s in schemata if s[3]]
        bl = []
        if aktiv:
            _k, name, farben, _a = aktiv[0]
            bl += [("kv", _t("Farbschema", "Colour scheme"), name),
                   ("muster", farben)]
        try:
            bl.append(("kv", _t("Ansicht Hauptseite", "Main page view"),
                           ansicht_name(self.S.ansicht_haupt_lesen())))
            bl.append(("kv", _t("Ansicht Spieleliste", "Game list view"),
                           ansicht_name(self.S.ansicht_lesen())))
        except Exception:                                # noqa: BLE001
            pass
        try:
            bl.append(("kv", _t("Scrollgeschwindigkeit", "Scroll speed"),
                       "%sx" % _dez(float(self.S.load_scroll_tempo()), 2)
                       .rstrip("0").rstrip(",.")))
        except Exception:                                # noqa: BLE001
            pass
        bl.append(("kv", _t("Sprache", "Language"),
                   _t("Deutsch", "English")))
        gr = self._einstellungen()
        alle = dict(kv for v in gr.values() for kv in v)
        for kind in ("music", "masken", "schrift", "hintergrund"):
            if kind in alle:
                text = wert_aus_beschriftung(alle[kind])
                if ":" in text:
                    k, v = text.split(":", 1)
                    bl.append(("kv", k.strip(), v.strip()))
        bl.append(("h", _t("RESSOURCEN", "RESOURCES")))
        sp = MESS.speicher()
        sysm = MESS.system_speicher()
        if sp.get("belegt"):
            bl.append(("kv", _t("Speicher", "Memory"),
                       _t("%s MB belegt", "%s MB in use")
                       % _dez(sp["belegt"] / 1024.0)
                       + (_t(" von %s MB", " of %s MB")
                          % _dez(sysm["gesamt"] / 1024.0, 0)
                          if sysm.get("gesamt") else "")))
        bl.append(("kv", _t("Rechenkern", "Engine"), self._c_modul()))
        return Seite(6, self._kapitel_titel(6), bl)

    # --- Build 427: Kapitel 7 und 8 ------------------------------------
    def _werte(self, kinds):
        """Die aktuellen Beschriftungen dieser Aktionen aus dem echten
        Systemmenue - als Zeilen (was fehlt, fehlt)."""
        gr = self._einstellungen()
        alle = dict(kv for v in gr.values() for kv in v)
        raus = []
        for kind in kinds:
            if kind in alle:
                raus.append(("t", "  " + wert_aus_beschriftung(alle[kind])))
        return raus

    def _town_stand(self):
        """(modus, name): modus None, "webhook" oder "bot"."""
        try:
            import fe.town as TOWN
            d = TOWN.laden()
            return TOWN.modus(d), TOWN.anzeigename(d, "")
        except Exception:                                # noqa: BLE001
            return None, ""

    def _town_text(self):
        modus, name = self._town_stand()
        if modus == "bot":
            return _t("mit Town-Bot", "with the Town bot") + (
                _t(" (als %s)", " (as %s)") % name if name else "")
        if modus == "webhook":
            return _t("über Webhook", "via webhook") + (
                _t(" (als %s)", " (as %s)") % name if name else "")
        return _t("nicht eingerichtet", "not set up")

    def _netplay_stand(self):
        """(zustand, offene Raeume oder None) - nur gelesen."""
        try:
            import fe.netplay_raeume as NP
            z, ordner = NP.zustand()
            return z, (len(NP.raeume(ordner)) if z == NP.BEREIT else None)
        except Exception:                                # noqa: BLE001
            return None, None

    def _netplay_text(self):
        z, n = self._netplay_stand()
        return {
            "kein_netplay": _t("noch nicht installiert",
                               "not installed yet"),
            "aus": _t("installiert, ausgeschaltet",
                      "installed, switched off"),
            "kein_server": _t("an, aber kein Server eingetragen",
                              "on, but no server set"),
            "nicht_bereit": _t("an - die Räume kommen gleich",
                               "on - the rooms arrive shortly"),
            "bereit": (_t("an - %d Räume offen", "on - %d rooms open")
                       % (n or 0)),
        }.get(z, "?")

    def seite_zusammen(self):
        """Kapitel 7: Dragend Town und Netplay - was es kann und wie es
        bei dir steht."""
        modus, _name = self._town_stand()
        bl = [("t", _t("Dragend verbindet MiSTer miteinander: deine "
                       "Freunde sehen, was du spielst - und ihr spielt "
                       "übers Internet zusammen.",
                       "Dragend connects MiSTers: your friends see what you "
                       "play - and you play together over the internet.")),
              ("leer",),
              ("h", "DRAGEND TOWN"),
              ("d", _t("Ein Discord-Kanal für euch: „spielt gerade“, "
                       "RetroAchievements-Erfolge, wer Mitspieler sucht. "
                       "Mit dem eigenen Town-Bot dazu die Live-Tafel, "
                       "Bestenlisten, das Town-Fenster am Fernseher, "
                       "Freundesnachrichten, gemeinsame Wertungen, das "
                       "Retro-Quiz des Tages und der Ticker auf der "
                       "Hauptseite.",
                       "A Discord channel for you all: \"is playing\", "
                       "RetroAchievements, who is looking for players. With "
                       "your own Town bot also the live board, charts, the "
                       "town window on the TV, friend messages, shared "
                       "ratings, the retro quiz of the day and the ticker "
                       "on the main page.")),
              ("kv", "Town", self._town_text())]
        bl += self._werte(("town_spielt", "town_erfolge", "town_ticker_an",
                           "town_wertungen_an"))
        bl += [("leer",),
               ("h", "NETPLAY"),
               ("d", _t("Zwei MiSTer spielen NES, SNES und Game Boy "
                        "zusammen - über euren eigenen Netplay-Server "
                        "(misternetplay). Dragend zeigt die offenen Räume, "
                        "A tritt bei; der Town-Bot meldet neue Räume in "
                        "Discord, auf der Tafel und mit /netplay.",
                        "Two MiSTers play NES, SNES and Game Boy together "
                        "- over your own netplay server (misternetplay). "
                        "Dragend shows the open rooms, A joins; the Town bot "
                        "reports new rooms in Discord, on the board and "
                        "with /netplay.")),
               ("kv", "Netplay", self._netplay_text()),
               ("kv", _t("Einrichten", "Set up"),
                _t("mit dem Pad - System > Dragend Town > Netplay "
                   "einrichten", "with the pad - System > Dragend Town > "
                   "Set up netplay")
                if modus == "bot" else
                _t("per Script mit Tastatur - System > Scripts > "
                   "Frontend Netplay Einrichten", "with the script and a "
                   "keyboard - System > Scripts > Frontend Netplay "
                   "Einrichten")),
               ("d", _t("Beim Einrichten lädt Dragend misternetplay, prüft "
                        "jede Datei und trägt Adresse, Schlüssel und Namen "
                        "ein - mit dem Town-Bot ganz ohne Abtippen. Der "
                        "Schlüssel wird nie angezeigt.",
                        "When setting up, Dragend downloads misternetplay, "
                        "checks every file and enters address, key and name "
                        "- with the Town bot without any typing. The key is "
                        "never shown."))]
        return Seite(7, self._kapitel_titel(7), bl)

    def seite_alles(self):
        """Kapitel 8: alles, was Dragend sonst noch kann - mit den echten
        Werten aus dem Systemmenue."""
        gr = self._einstellungen()
        gesamt = sum(len(v) for v in gr.values())
        bl = [("t", _t("%d Punkte im Systemmenü - hier das, was noch nicht "
                       "zu sehen war, mit deinen Werten:",
                       "%d entries in the system menu - here what has not "
                       "been shown yet, with your values:") % gesamt)]
        abschnitte = (
            (("RETROACHIEVEMENTS", "RETROACHIEVEMENTS"),
             ("Erfolge sammeln wie auf der Konsole - Hardcore, eigene "
              "RA-Cores, dein Profil und die Erfolgsvitrine je Spiel.",
              "Collect achievements like on the console - hardcore, own RA "
              "cores, your profile and the showcase per game."),
             ("ra_status", "ra_toggle")),
            (("BILDSCHIRMSCHONER UND ATTRACT-MODUS",
              "SCREENSAVER AND ATTRACT MODE"),
             ("Steht der MiSTer still, zeigt Dragend Cover - oder spielt "
              "echte Spiele an, aus den Systemen deiner Wahl.",
              "When the MiSTer is idle, Dragend shows covers - or plays "
              "real games, from the systems you pick."),
             ("attract", "attract_art", "attract_delay",
              "attract_systeme")),
            (("DEINE BIBLIOTHEK", "YOUR LIBRARY"),
             ("Cover und Spieldaten nachladen, ein Eintrag je Titel mit "
              "Versionswahl, Mehr-Disc-Spiele, der ROM-Wächter für neue "
              "Spiele, die Arcade-Prüfung und ähnliche Spiele.",
              "Download covers and game data, one entry per title with a "
              "version choice, multi-disc games, the ROM watcher for new "
              "games, the arcade check and similar games."),
             ("fremdquellen", "multidisc", "versionen", "romwacht")),
            (("HEFTE UND WERTUNGEN", "MAGAZINES AND RATINGS"),
             ("Die Tests der Zeitschriften (Kultboy), deine eigenen "
              "Wertungen als Testkasten und Monatsheft, die Zeitmaschine.",
              "The magazine reviews (Kultboy), your own ratings as review "
              "box and monthly issue, the time machine."),
             ("kultboy_an", "wertungen", "zeitmaschine_an")),
            (("STREAMEN", "STREAMING"),
             ("Ein Overlay für OBS: Cover, Titel, Spielzeit und Erfolge, "
              "Tasten-Anzeige, Timer und Todeszähler. Der Twitch-Chat "
              "stimmt ab, was gespielt wird.",
              "An overlay for OBS: cover, title, play time and "
              "achievements, input display, timer and death counter. "
              "Twitch chat votes on what to play."),
             ("stream_overlay",)),
            (("SICHER UND GEPFLEGT", "SAFE AND CARED FOR"),
             ("Sicherung, Spielstände, Speicherplatz, Erste Hilfe, die "
              "Vorversion zurückholen, Fehlerbericht und Updates.",
              "Backup, save games, disk space, first aid, going back to the "
              "previous version, error report and updates."),
             ("sicherung", "spielstaende", "update_check", "update_all")),
            (("GEHEIMNISSE", "SECRETS"),
             ("Versteckte Farbschemata, Töne und ein Entwicklerraum - "
              "gefunden mit Tastenfolgen.",
              "Hidden colour schemes, sounds and a developer room - found "
              "with key sequences."),
             ("secrets",)),
        )
        for (hde, hen), (dde, den), kinds in abschnitte:
            bl += [("leer",), ("h", _t(hde, hen)), ("d", _t(dde, den))]
            bl += self._werte(kinds)
        bl += [("leer",), ("h", _t("IM BROWSER UND AM PC", "IN THE BROWSER "
                                   "AND ON THE PC")),
               ("d", _t("Die Verwaltung im Browser: Einstellungen, Town, "
                        "Spiele, Cover und Miniaturen vom Handy oder PC aus. "
                        "Dragend PC: ROMs und Cover am Windows-PC "
                        "vorbereiten und auf die Karte bringen.",
                        "The management in the browser: settings, Town, "
                        "games, covers and thumbnails from phone or PC. "
                        "Dragend PC: prepare ROMs and covers on a Windows "
                        "PC and bring them to the card."))]
        adr = None
        try:
            if getattr(self.fe, "verwaltung", None) is not None:
                adr = self.fe.verwaltung_adresse()
        except Exception:                                # noqa: BLE001
            adr = None
        if adr:
            bl.append(("kv", _t("Verwaltung", "Management"), adr))
        return Seite(8, self._kapitel_titel(8), bl)

    def seite_ergebnis(self):
        schemata, geheim = self._schemata()
        gr = self._einstellungen()
        bl = [("kv", _t("Spiele", "Games"), _zahl(self._spiele())),
              ("kv", _t("Kategorien", "Categories"),
               str(len(self._kategorien()))),
              ("kv", _t("Einstellungen", "Settings"),
               str(sum(len(v) for v in gr.values()))),
              ("kv", _t("Designs", "Designs"),
               str(len(schemata)) + (_t(" (+%d geheim)", " (+%d secret)")
                                     % geheim if geheim else ""))]
        if self.messung:
            best = min(self.messung, key=lambda m: m["ms"])
            schnell = max(self.messung, key=lambda m: m["zeilen_s"])
            bl.append(("kv", _t("Schnellster Schritt", "Fastest step"),
                       "%s ms (%s)" % (_dez(best["ms"]),
                                       ansicht_name(best["ansicht"]))))
            bl.append(("kv", _t("Gehalten bis zu", "Held up to"),
                       _t("%d Zeilen/s", "%d lines/s")
                       % int(round(schnell["zeilen_s"]))))
        rk = self._rueckkehr()
        if rk:
            bl.append(("kv", _t("Zurück aus dem Spiel", "Back from a game"),
                       "%s s" % _dez(rk[0] / 1000.0, 2)))
        # Build 427
        bl += [("kv", "Town", self._town_text()),
               ("kv", "Netplay", self._netplay_text())]
        bl += [("kv", _t("Rechenkern", "Engine"), self._c_modul()),
               ("leer",),
               ("gross", _t("Das ist Dragend.", "This is Dragend.")),
               ("gross", _t("Deine Sammlung. Dein Design.",
                            "Your collection. Your design.")),
               ("gross", _t("Deine Geschwindigkeit.", "Your speed.")),
               ("gross", _t("Deine Freunde.", "Your friends."))]
        return Seite(9, self._kapitel_titel(9), bl,
                     fuss=_t("Nichts auf der Karte geändert.",
                             "Nothing on the card was changed."))

    # --- Die Live-Stationen -------------------------------------------
    def _demo_station(self, schluessel):
        """Eine Station aus fe/demo.py als Ausfuehrung."""
        def ausfuehren(dauer):
            fe, S = self.fe, self.S
            DEMO.LETZTE_TASTE[0] = None
            try:
                kat_i, sys_i = self._kat
                if schluessel.startswith("schirm:"):
                    weiter = DEMO._schirm_station(fe, S, schluessel[7:],
                                                  dauer, kat_i, sys_i,
                                                  self.log)
                else:
                    seite, _a = DEMO._station_einstellen(fe, S, schluessel,
                                                         kat_i, sys_i)
                    if seite is None:
                        self._log("Station %s uebersprungen" % schluessel)
                        return None
                    weiter = DEMO._scrollen(fe, self.BENCH, seite, dauer)
            except Exception as e:                       # noqa: BLE001
                self._log("Station %s: %s" % (schluessel, e))
                return None
            if weiter:
                return None
            return DEMO.LETZTE_TASTE[0] or "right"
        return ausfuehren

    def _schemata_live(self, dauer):
        """Die echte Hauptseite in bis zu vier Farbschemata - nur
        angewendet, nie gespeichert."""
        fe = self.fe
        schemata, _g = self._schemata()
        if not schemata:
            return None
        auswahl = schemata[:4]
        je = max(1.0, dauer / len(auswahl))
        merk = (fe.page, getattr(fe, "cat_i", 0))
        try:
            fe.page = 0
            for k, _n, _f, _a in auswahl:
                self._schema_anwenden(k)
                fe._force_full_redraw = True
                fe.fb.mark_full_redraw()
                fe.draw()
                akt = self._warten(je)
                if akt is not None:
                    return akt
        finally:
            self._schema_anwenden(None)
            fe.page, fe.cat_i = merk
        return None

    def _schema_anwenden(self, name):
        fm, fb = self.fm, self.fe.fb
        try:
            fm.apply_theme(name if name else fm.current_theme_name())
            fb._rowcache.clear()
            fb._rectcache.clear()
        except Exception:                                # noqa: BLE001
            pass

    def _messen_live(self, dauer):
        """Kapitel 4: die Messung laeuft SICHTBAR - jede Ansicht wird
        echt gescrollt. Jede Taste beendet sie mit dem, was da ist."""
        if self.messung is None:
            gedrueckt = [None]

            def abbrechen():
                akt = self._taste(0)
                if akt is not None:
                    gedrueckt[0] = akt
                    return True
                return False
            self.messung, _kat = tempo_messen(self.fe, self.S, self.BENCH,
                                              abbrechen=abbrechen,
                                              kat=self._liste_kat)
            if gedrueckt[0] is not None:
                return gedrueckt[0]
        if self.oeffnen is None:
            self.oeffnen = kategorie_oeffnen_ms(self.fe, self.BENCH,
                                                kat=self._liste_kat)
        return None

    def _warten(self, sekunden):
        """Warten, auf eine Taste hoerend. Liefert die Taste oder None."""
        ende = time.monotonic() + max(0.0, sekunden)
        runden = int(sekunden / TAKT) + 10
        while runden > 0 and time.monotonic() < ende:
            runden -= 1
            akt = self._taste(TAKT)
            if akt is not None:
                return akt
        return None

    # --- Kapitel 3: ein Spiel (Build 367) -------------------------------
    def _ablauf_zeigen(self, aufruf, dauer, schritte, pause, erster=None,
                       name=""):
        """Einen echten Bildschirm mit festem Drehbuch zeigen (Ablauf).
        None = durchgelaufen, sonst die Taste, mit der jemand abbrach."""
        fe = self.fe
        echt = getattr(fe, "inp", None)
        hand = Ablauf(echt, schritte, pause, time.monotonic() + dauer,
                      erster)
        DEMO.LETZTE_TASTE[0] = None
        fe.inp = hand
        try:
            aufruf()
        except DEMO._Raus:
            self._log("%s kam nicht von selbst zurueck" % name)
        except Exception as e:                           # noqa: BLE001
            self._log("%s: %s" % (name, e))
        finally:
            fe.inp = echt
            try:
                fe._force_full_redraw = True
                fe.draw()
            except Exception:                            # noqa: BLE001
                pass
        if hand.abbruch:
            return DEMO.LETZTE_TASTE[0] or "right"
        return None

    def _spiel_markiert(self):
        """Steht der Zeiger noch auf dem Spiel aus der SNES-Station?"""
        sp = getattr(self, "_spiel", None)
        if not sp:
            return None
        fe = self.fe
        try:
            items = fe._display_items()
            if 0 <= fe.item_i < len(items) and items[fe.item_i] == sp:
                return sp
            for i, it in enumerate(items):
                if it == sp:
                    fe.item_i = i
                    return sp
        except Exception:                                # noqa: BLE001
            pass
        return None

    def _spiel_wahl(self):
        """Build 420: (Kategorie-Index, Ordnerpfad, Eintrag) des Spiels fuer
        Kapitel 3 - ein zufaelliges aus der SNES-Kategorie, bevorzugt mit
        Anleitung, Kultboy-Test und eigener Wertung. None ohne SNES."""
        fe = self.fe
        k = None
        for i, e in enumerate(getattr(fe, "cats", ()) or ()):
            if len(e) > 2 and e[2] == SPIEL_SYSTEM:
                k = i
                break
        if k is None:
            return None
        spiele = spiele_im_baum(fe.cats[k][1])
        if not spiele:
            return None

        def sk_von(it):
            try:
                return fe._item_syskey(it, SPIEL_SYSTEM) or SPIEL_SYSTEM
            except Exception:                            # noqa: BLE001
                return SPIEL_SYSTEM

        zuordnung = {}
        try:
            import fe.kultboy as KB
            if KB.an():
                import json
                with open(KB.ZUORDNUNG_FILE, encoding="utf-8") as f:
                    zuordnung = json.load(f)
                if not isinstance(zuordnung, dict):
                    zuordnung = {}
        except Exception:                                # noqa: BLE001
            zuordnung = {}
        try:
            import fe.wertungen as WT
            eigene = WT.alle()
        except Exception:                                # noqa: BLE001
            eigene = {}
            WT = None

        def kultboy(it):
            return bool(zuordnung) and bool(zuordnung.get(
                "%s|%s" % (sk_von(it), it[0])))

        def wertung(it):
            return bool(eigene) and WT is not None and (
                WT.schluessel(sk_von(it), it[0]) in eigene)

        def anleitung(it):
            import fe.anleitung as ANL
            pfad = ANL.anleitung_finden(sk_von(it), it[0])
            return bool(pfad and ANL.betrachter_fuer(pfad))

        erg = spiel_waehlen(spiele, anleitung, kultboy, wertung)
        if erg is None:
            return None
        self._log("Spiel fuer Kapitel 3: %s (Anleitung %s, Kultboy %s, "
                  "Wertung %s)" % (erg[1][0], anleitung(erg[1]),
                                   kultboy(erg[1]), wertung(erg[1])))
        return (k, erg[0], erg[1])

    def _snes_live(self, dauer):
        """Die SNES-Liste oeffnen und bis zum gewaehlten Spiel blaettern
        (Build 420: ein zufaelliges, siehe _spiel_wahl())."""
        fe = self.fe
        self._spiel = None
        if self._wahl is None:
            try:
                self._wahl = self._spiel_wahl()
            except Exception as e:                       # noqa: BLE001
                self._log("Spielwahl: %s" % e)
        if self._wahl is None:
            self._log("keine %s-Kategorie mit Spielen - Kapitel 3 ohne "
                      "Spiel" % SPIEL_SYSTEM)
            return None
        k, pfad, ziel_spiel = self._wahl
        fe.page = 0
        fe.cat_i = k
        fe._force_full_redraw = True
        fe.draw()
        akt = self._warten(1.2)
        if akt is not None:
            return akt
        fe.page = 1
        fe.nav_path = []
        fe._nav_position_stack = []
        fe.item_i = 0
        fe.scroll = 0
        fe._force_full_redraw = True
        fe.draw()
        zeichnen = self.BENCH.zeichen_funktion(fe, 1)
        anteil = (dauer - 2.5) / float(len(pfad) + 1)

        def _blaettern(ziel):
            ziele = scroll_ziele(ziel)
            takt = max(0.06, anteil / max(1, len(ziele)))
            for pos in ziele:
                alt = fe.item_i
                fe.item_i = pos
                zeichnen(alt)
                akt = self._warten(takt)
                if akt is not None:
                    return akt
            return None

        # Durch die Ordner hindurch, so wie man es mit dem Pad taete:
        # bis zum Ordner blaettern, hinein.
        for ordner in pfad:
            try:
                items = fe._display_items()
            except Exception:                            # noqa: BLE001
                items = []
            oi = None
            for i, it in enumerate(items):
                if len(it) > 2 and it[1] == "folder" and it[2] == ordner:
                    oi = i
                    break
            if oi is None:
                self._log("Ordner %r nicht gefunden" % ordner)
                return self._warten(2.0)
            akt = _blaettern(oi)
            if akt is not None:
                return akt
            akt = self._warten(0.6)
            if akt is not None:
                return akt
            fe._nav_position_stack.append((fe.item_i, fe.scroll))
            fe.nav_path.append(ordner)
            fe.item_i = 0
            fe.scroll = 0
            fe._force_full_redraw = True
            fe.draw()
            akt = self._warten(0.8)
            if akt is not None:
                return akt
        try:
            items = fe._display_items()
        except Exception:                                # noqa: BLE001
            items = []
        ziel = None
        for i, it in enumerate(items):
            if it == ziel_spiel:
                ziel = i
                break
        if ziel is None:
            # Die Liste kann Fassungen buendeln - dann ueber den Namen.
            ziel = spiel_finden(items, grundname(ziel_spiel[0]))
        if ziel is None:
            self._log("%r nicht in der Liste von %s"
                      % (ziel_spiel[0], "/".join(pfad) or SPIEL_SYSTEM))
            return self._warten(2.0)
        akt = _blaettern(ziel)
        if akt is not None:
            return akt
        self._spiel = items[ziel]
        self._log("%s gefunden (Zeile %d)" % (items[ziel][0], ziel))
        return self._warten(1.5)

    def _spiel_live(self, dauer):
        """Das Spiel starten - und von selbst zurueck."""
        sp = self._spiel_markiert()
        if not sp:
            return None
        try:
            if not self.fe.vorfuehrung_spiel_starten(sp, dauer):
                self._log("%s ist nicht startbar" % sp[0])
        except Exception as e:                           # noqa: BLE001
            self._log("Spielstart: %s" % e)
        return self._warten(NACH_SPIEL)

    def _anleitung_live(self, dauer):
        """Die Anleitung zum Spiel: oeffnen, blaettern, schliessen."""
        fe = self.fe
        sp = self._spiel_markiert()
        if not sp or not fe._anleitung_zum_eintrag(sp):
            self._log("keine Anleitung zum Spiel - uebersprungen")
            return None
        return self._ablauf_zeigen(
            fe.anleitung_zeigen, dauer,
            ("right", "right", "right", "down", "down", "left"), 1.6,
            erster=2.5, name="Anleitung")

    def _heft_live(self, dauer):
        """Ein Testbericht aus der Zeitschrift: oeffnen und schliessen."""
        fe = self.fe
        sp = self._spiel_markiert()
        try:
            import fe.kultboy as KB
            an = KB.an()
        except Exception:                                # noqa: BLE001
            an = False
        if not sp or not an:
            self._log("Heft-Tests aus oder kein Spiel - uebersprungen")
            return None
        # Nur, wenn schon bekannt ist, welche Kultboy-Seite zum Spiel
        # gehoert. Sonst wuerde gesucht - und bei mehreren Treffern
        # waehlte die Vorfuehrung blind den ersten und merkte ihn sich
        # fuer immer. Einmal von Hand oeffnen (Kontextmenue), dann geht es.
        try:
            kat_sk = fe.cats[fe.cat_i][2]
            sk = fe._item_syskey(sp, kat_sk)
            if KB.zuordnung(sk, sp[0]) is None:
                self._log("Heft-Test: zu %s noch keine Zuordnung - einmal "
                          "von Hand oeffnen" % sp[0])
                return None
        except Exception as e:                           # noqa: BLE001
            self._log("Heft-Test: %s" % e)
            return None
        return self._ablauf_zeigen(
            fe._kultboy_zeigen, dauer,
            ("ok", "ok", "down", "down", "down", "down"), 1.8,
            erster=HEFT_ERSTER, name="Heft-Test")

    def _eigener_test_live(self, dauer):
        """Build 420: die eigene Testseite - der Wertungskasten des Spiels,
        wenn es bewertet ist, sonst der der besten eigenen Wertung. Die
        Hand blaettert nur hoch und runter und schliesst mit B: gespeichert
        oder geloescht wird nichts (das ginge nur mit A)."""
        fe = self.fe
        try:
            import fe.wertungen as WT
            if not WT.an():
                self._log("Wertungen aus - eigener Test uebersprungen")
                return None
        except Exception:                                # noqa: BLE001
            return None
        eintrag = None
        sp = self._spiel_markiert()
        if sp:
            try:
                kat_sk = fe.cats[fe.cat_i][2]
                sk = fe._wertung_syskey(sp, kat_sk)
                if WT.wertung(sk, sp[0]):
                    eintrag = (sp[0], sp[1], sp[2] if len(sp) > 2 else None,
                               sk)
            except Exception as e:                       # noqa: BLE001
                self._log("eigener Test: %s" % e)
        if eintrag is None:
            try:
                beste = None
                for e in WT.alle().values():
                    if not isinstance(e, dict) or not e.get("label"):
                        continue
                    if beste is None or (WT.runden(e.get("spass")) or 0) > (
                            WT.runden(beste.get("spass")) or 0):
                        beste = e
                if beste is not None:
                    eintrag = (beste["label"], beste.get("kind") or "game",
                               beste.get("arg"), beste.get("syskey") or None)
            except Exception as e:                       # noqa: BLE001
                self._log("eigener Test: %s" % e)
        if eintrag is None:
            self._log("noch keine eigene Wertung - uebersprungen")
            return None
        label, kind, arg, sk = eintrag
        return self._ablauf_zeigen(
            lambda: fe.wertungskasten(label, kind, arg, sk), dauer,
            EIGENER_TEST_TASTEN, 1.6, erster=3.0, name="Eigener Test")

    # --- Kapitel 6: Dragend Town (Build 420) ----------------------------
    def _town_bot_da(self):
        try:
            import fe.town as TOWN
            return (getattr(self.fe, "town", None) is not None
                    and TOWN.modus(TOWN.laden()) == "bot")
        except Exception:                                # noqa: BLE001
            return False

    def _town_tafel_live(self, dauer):
        """Die Tafel des Town-Bots: wer gerade spielt, die Bestenlisten.
        Nur ansehen - am Ende fuehrt B zurueck."""
        if not self._town_bot_da():
            self._log("kein Town-Bot - Tafel uebersprungen")
            return None
        return self._ablauf_zeigen(self.fe.town_tafel_bildschirm, dauer, (),
                                   dauer, name="Town-Tafel")

    def _town_fenster_live(self, dauer):
        """Das Town-Fenster: der Verlauf - hoch und runter blaettern, nie
        schreiben (das ginge nur mit A oder einem Buchstaben)."""
        if not self._town_bot_da():
            self._log("kein Town-Bot - Town-Fenster uebersprungen")
            return None
        return self._ablauf_zeigen(self.fe.town_fenster_bildschirm, dauer,
                                   TOWN_FENSTER_TASTEN, 1.5, erster=3.0,
                                   name="Town-Fenster")

    # --- Build 427: Kapitel 7 und 8 live -------------------------------
    def _schirm_live(self, methode, tasten, name, erster=2.5, pause=1.4):
        """Ein echter Bildschirm des Frontends mit festem Drehbuch - nur
        hoch/runter, am Ende B. Fehlt er hier, wird er uebersprungen."""
        def ausfuehren(dauer):
            fn = getattr(self.fe, methode, None)
            if fn is None:
                self._log("%s fehlt - %s uebersprungen" % (methode, name))
                return None
            return self._ablauf_zeigen(fn, dauer, tasten, pause,
                                       erster=erster, name=name)
        return ausfuehren

    def _zeitreise_live(self, dauer):
        """Die Zeitmaschine: am Rad drehen, reisen, die Spiele des Jahres,
        zurueck in die Gegenwart. Nur, wenn sie schon vorbereitet ist -
        das erste Vorbereiten liest Daten zu jedem Spiel und gehoert
        nicht in eine Vorfuehrung."""
        fe, fm = self.fe, self.fm
        try:
            if not fe._zm_moeglich():
                self._log("Zeitmaschine aus - uebersprungen")
                return None
            bereit = (getattr(fe, "_zm_vz", None) is not None
                      and not getattr(fe, "_zm_veraltet", False))
            if not bereit and fm.ZM.offen(fe.cats, fm.mra_meta,
                                          fm.meta_stand) > 0:
                self._log("Zeitmaschine noch nicht vorbereitet - "
                          "uebersprungen")
                return None
            if not fe._zm_vorbereiten():
                return None
            vz = fe._zm_vz
            if not vz.jahre:
                return None
        except Exception as e:                           # noqa: BLE001
            self._log("Zeitmaschine: %s" % e)
            return None
        alt_jahr = getattr(fe, "_zm_jahr", None)
        merk = (fe.page, fe.cat_i, fe.item_i, getattr(fe, "scroll", 0),
                list(getattr(fe, "nav_path", []) or []))
        try:
            von_j, bis_j = vz.bereich()
            start = alt_jahr or vz.startjahr()
            start = vz.weiter(max(von_j, min(bis_j, start)), 0)
            ziel = vz.weiter(max(von_j, min(bis_j, ZEITREISE_JAHR)), 0)
            jahre = [start]
            j = start
            for _ in range(60):
                if j == ziel:
                    break
                if abs(ziel - j) >= 10:
                    n = vz.weiter(j, 10 if ziel > j else -10)
                else:
                    n = vz.weiter(j, 1 if ziel > j else -1)
                if n == j:
                    break
                j = n
                jahre.append(j)
            ziel = jahre[-1]
            for j in jahre:
                fe._zm_rad_zeichnen(j, von_j, bis_j)
                akt = self._warten(0.35)
                if akt is not None:
                    return akt
            akt = self._warten(1.0)
            if akt is not None:
                return akt
            fe._zm_jahr = ziel
            # Der Effekt liest die Eingabe (jede Taste ueberspringt ihn):
            # waehrenddessen eine Hand, die nichts drueckt.
            echt = fe.inp
            fe.inp = Ablauf(echt, (), 1.0, time.monotonic() + 30.0)
            try:
                fe._zm_effekt(start, ziel)
            finally:
                fe.inp = echt
            fe._zm_ersetzen(oeffnen=True)
            fe._force_full_redraw = True
            fe.draw()
            self._log("Zeitreise nach %d" % ziel)
            zeichnen = self.BENCH.zeichen_funktion(fe, 1)
            for pos in range(1, 7):
                alt = fe.item_i
                fe.item_i = pos
                try:
                    zeichnen(alt)
                except Exception:                        # noqa: BLE001
                    break
                akt = self._warten(max(0.4, (dauer - 8.0) / 6.0))
                if akt is not None:
                    return akt
            return self._warten(1.0)
        except Exception as e:                           # noqa: BLE001
            self._log("Zeitreise: %s" % e)
            return None
        finally:
            # Zurueck in die Gegenwart - oder in das Jahr, in dem man
            # vor der Vorfuehrung war.
            try:
                if alt_jahr:
                    fe._zm_jahr = alt_jahr
                    fe._zm_ersetzen(oeffnen=False)
                else:
                    fe._zm_gegenwart(meldung=False)
            except Exception:                            # noqa: BLE001
                pass
            fe.page, fe.cat_i, fe.item_i, fe.scroll = merk[:4]
            fe.nav_path = merk[4]

    # --- Der Ablauf ---------------------------------------------------
    def schritte(self):
        L, S_ = "live", "seite"
        d = self.tempo

        def ansage(de_titel, en_titel, de, en):
            return (_t(de_titel, en_titel), [_t(de, en)])
        # Build 420: die Ansagen nennen Liste und Spiel.
        liste_name = (self._liste_kat[2] if self._liste_kat
                      else _t("Die größte Kategorie", "The largest category"))
        if self._wahl is not None:
            spiel_name_de = spiel_name_en = self._wahl[2][0]
        else:
            spiel_name_de, spiel_name_en = ("einem zufälligen Spiel",
                                            "a random game")
        return [
            Schritt(1, S_, "willkommen", 10 * d, bauen=self.seite_willkommen),
            Schritt(2, S_, "sammlung", 11 * d, bauen=self.seite_sammlung),
            Schritt(2, L, "haupt_liste", 8 * d,
                    ausfuehren=self._demo_station("haupt_liste"),
                    ansage=ansage("DIE HAUPTSEITE", "THE MAIN PAGE",
                                  "Deine Kategorien, rechts das Cover zum "
                                  "markierten Eintrag.",
                                  "Your categories, on the right the cover "
                                  "of the selected entry.")),
            Schritt(2, L, "liste_liste", 8 * d,
                    ausfuehren=self._demo_station("liste_liste"),
                    ansage=ansage("DIE SPIELELISTE", "THE GAME LIST",
                                  "%s, Eintrag für Eintrag." % liste_name,
                                  "%s, entry by entry." % liste_name)),
            Schritt(2, L, "suche", 6 * d,
                    ausfuehren=self._demo_station("schirm:suche"),
                    ansage=ansage("SUCHEN", "SEARCH",
                                  "Buchstabe für Buchstabe - am Pad mit "
                                  "Select+A.", "Letter by letter - Select+A "
                                  "on the pad.")),
            Schritt(2, L, "kontext", 6 * d,
                    ausfuehren=self._demo_station("schirm:kontext"),
                    ansage=ansage("DAS KONTEXTMENÜ", "THE CONTEXT MENU",
                                  "X am Pad: alles, was mit diesem Spiel "
                                  "geht.", "X on the pad: everything you "
                                  "can do with this game.")),
            Schritt(2, L, "zufallszock", 10 * d,
                    ausfuehren=self._demo_station("schirm:zufallszock"),
                    ansage=ansage(t("zufallszock_title"),
                                  t("zufallszock_title"),
                                  "Keine Lust zu suchen? Drei Spiele zur "
                                  "Wahl.", "Can't decide? Three games to "
                                  "choose from.")),
            Schritt(3, L, "snes", 9 * d, ausfuehren=self._snes_live,
                    ansage=ansage("DURCH DIE SNES-LISTE", "THROUGH THE SNES "
                                  "LIST", "Bis zu %s - wie mit dem Pad."
                                  % spiel_name_de, "Down to %s - just like "
                                  "with the pad." % spiel_name_en)),
            Schritt(3, L, "spiel", SPIEL_SEKUNDEN,
                    ausfuehren=self._spiel_live,
                    ansage=ansage("JETZT WIRD GESPIELT", "LET'S PLAY",
                                  "%d Sekunden, dann geht es von selbst "
                                  "zurück ins Frontend." % SPIEL_SEKUNDEN,
                                  "%d seconds, then back to the frontend "
                                  "on its own." % SPIEL_SEKUNDEN)),
            Schritt(3, L, "anleitung", 14 * d,
                    ausfuehren=self._anleitung_live,
                    ansage=ansage("DIE ANLEITUNG", "THE MANUAL",
                                  "Zum markierten Spiel - blättern und "
                                  "zurück.", "For the selected game - "
                                  "turn pages and back.")),
            Schritt(3, L, "heft", 20 * d, ausfuehren=self._heft_live,
                    ansage=ansage("DER TEST IM HEFT", "THE MAGAZINE REVIEW",
                                  "Wie die Zeitschriften das Spiel damals "
                                  "bewertet haben.", "How the magazines "
                                  "rated the game back then.")),
            Schritt(3, L, "eigener_test", 12 * d,
                    ausfuehren=self._eigener_test_live,
                    ansage=ansage("DEIN EIGENER TEST", "YOUR OWN REVIEW",
                                  "Deine Wertung wie ein Testkasten im "
                                  "Heft.", "Your rating like a review box "
                                  "in a magazine.")),
            Schritt(3, L, "zeitreise", 16 * d,
                    ausfuehren=self._zeitreise_live,
                    ansage=ansage("DIE ZEITMASCHINE", "THE TIME MACHINE",
                                  "Ein Jahr wählen - und alle Spiele aus "
                                  "diesem Jahr.", "Pick a year - and every "
                                  "game from that year.")),
            Schritt(4, S_, "designs", 11 * d, bauen=self.seite_designs),
            Schritt(4, L, "schemata", 12 * d, ausfuehren=self._schemata_live,
                    ansage=ansage("FARBSCHEMATA LIVE", "COLOUR SCHEMES LIVE",
                                  "Dieselbe Hauptseite in verschiedenen "
                                  "Schemata.", "The same main page in "
                                  "different schemes.")),
            Schritt(4, S_, "einstellungen", 16 * d,
                    bauen=self.seite_einstellungen),
            Schritt(4, L, "haupt_raster", 5 * d,
                    ausfuehren=self._demo_station("haupt_raster"),
                    ansage=ansage("ANSICHTEN", "VIEWS",
                                  "Die Hauptseite als Raster und als "
                                  "Galerie.", "The main page as grid and "
                                  "gallery.")),
            Schritt(4, L, "haupt_galerie", 5 * d,
                    ausfuehren=self._demo_station("haupt_galerie")),
            Schritt(4, L, "liste_raster", 5 * d,
                    ausfuehren=self._demo_station("liste_raster"),
                    ansage=ansage("ANSICHTEN DER SPIELELISTE",
                                  "GAME LIST VIEWS",
                                  "Dieselben Spiele als Raster und als "
                                  "Galerie.", "The same games as grid and "
                                  "gallery.")),
            Schritt(4, L, "liste_galerie", 5 * d,
                    ausfuehren=self._demo_station("liste_galerie")),
            Schritt(4, L, "einst_anzeige", 8 * d,
                    ausfuehren=self._demo_station("einst:sys_group_look"),
                    ansage=ansage("DAS SYSTEMMENÜ", "THE SYSTEM MENU",
                                  "Jeder Punkt zeigt seinen Wert - OK "
                                  "schaltet weiter.", "Every entry shows its "
                                  "value - OK switches on.")),
            Schritt(4, L, "hilfe", 7 * d,
                    ausfuehren=self._demo_station("schirm:hilfe"),
                    ansage=ansage("HILFE IM FRONTEND", "HELP IN THE FRONTEND",
                                  "Alle Tasten und Kniffe auf einen Blick.",
                                  "Every button and trick at a glance.")),
            Schritt(5, L, "messen", 0,
                    ausfuehren=self._messen_live,
                    ansage=ansage("ES WIRD GEMESSEN", "MEASURING",
                                  "Jede Ansicht wird jetzt echt gescrollt - "
                                  "so schnell sie kann.",
                                  "Every view is now really scrolled - as "
                                  "fast as it can.")),
            Schritt(5, S_, "tempo", 16 * d, bauen=self.seite_tempo),
            Schritt(6, S_, "dein", 13 * d, bauen=self.seite_dein),
            Schritt(6, L, "trophy", 7 * d,
                    ausfuehren=self._demo_station("schirm:trophy"),
                    ansage=ansage("DEINE SPIELZEIT", "YOUR PLAY TIME",
                                  "Trophäenraum, Meilensteine, Top 10, "
                                  "Jahresrückblick, Tagebuch.",
                                  "Trophy room, milestones, top 10, year in "
                                  "review, diary.")),
            Schritt(6, L, "meilen", 6 * d,
                    ausfuehren=self._demo_station("schirm:meilen")),
            Schritt(6, L, "top10", 6 * d,
                    ausfuehren=self._demo_station("schirm:top10")),
            Schritt(6, L, "jahr", 5 * d,
                    ausfuehren=self._demo_station("schirm:jahr")),
            Schritt(6, L, "tagebuch", 5 * d,
                    ausfuehren=self._demo_station("schirm:tagebuch")),
            # Build 427: Kapitel 7 - zusammen spielen
            Schritt(7, S_, "zusammen", 15 * d, bauen=self.seite_zusammen),
            Schritt(7, L, "town_menue", 7 * d,
                    ausfuehren=self._demo_station("einst:sys_group_town"),
                    ansage=ansage("DRAGEND TOWN", "DRAGEND TOWN",
                                  "Deine Freunde am MiSTer: wer spielt, "
                                  "Bestenlisten, Quiz und Verlauf.",
                                  "Your friends on the MiSTer: who is "
                                  "playing, charts, quiz and feed.")),
            Schritt(7, L, "town_tafel", 9 * d,
                    ausfuehren=self._town_tafel_live),
            Schritt(7, L, "town_fenster", 10 * d,
                    ausfuehren=self._town_fenster_live),
            Schritt(7, L, "netplay", 10 * d,
                    ausfuehren=self._schirm_live(
                        "netplay_raeume_bildschirm", NETPLAY_TASTEN,
                        "Netplay-Raeume"),
                    ansage=ansage("NETPLAY-RÄUME", "NETPLAY ROOMS",
                                  "Wer gerade auf einen Mitspieler wartet - "
                                  "A tritt bei. Fehlt noch etwas, steht hier, "
                                  "was.", "Who is waiting for a player right "
                                  "now - A joins. If something is missing, it "
                                  "says what.")),
            # Build 427: Kapitel 8 - alles, was Dragend kann
            Schritt(8, S_, "alles", 22 * d, bauen=self.seite_alles),
        ] + [
            Schritt(8, L, "menue_" + gruppe[10:], 3 * d,
                    ausfuehren=self._demo_station("einst:" + gruppe),
                    ansage=(ansage("DAS GANZE SYSTEMMENÜ",
                                   "THE WHOLE SYSTEM MENU",
                                   "Gruppe für Gruppe - jeder Punkt zeigt "
                                   "seinen Wert.", "Group by group - every "
                                   "entry shows its value.")
                            if k == 0 else None))
            for k, gruppe in enumerate(MENUE_RUNDGANG)
        ] + [
            Schritt(8, L, "erste_hilfe", 8 * d,
                    ausfuehren=self._schirm_live(
                        "erste_hilfe_bildschirm", BLAETTERN_TASTEN,
                        "Erste Hilfe", erster=3.0),
                    ansage=ansage("ERSTE HILFE", "FIRST AID",
                                  "Dragend sieht nach, was nicht stimmt - "
                                  "und ändert dabei nichts.",
                                  "Dragend checks what is wrong - and "
                                  "changes nothing.")),
            Schritt(8, L, "speicherplatz", 7 * d,
                    ausfuehren=self._schirm_live(
                        "speicherplatz_bildschirm", BLAETTERN_TASTEN,
                        "Speicherplatz", erster=3.0),
                    ansage=ansage("SPEICHERPLATZ", "DISK SPACE",
                                  "Karte und USB - und wie viel jedes "
                                  "System belegt.", "Card and USB - and how "
                                  "much every system takes.")),
            Schritt(8, L, "netzwerk", 6 * d,
                    ausfuehren=self._schirm_live(
                        "netzwerk_bildschirm", ("down", "up"),
                        "Netzwerk", erster=2.5, pause=1.5),
                    ansage=ansage("NETZWERK & BLUETOOTH",
                                  "NETWORK & BLUETOOTH",
                                  "Verbindung, Adresse der Verwaltung, WLAN "
                                  "und Pads koppeln.", "Connection, address "
                                  "of the management, WiFi and pairing "
                                  "pads.")),
            Schritt(8, L, "geheimnisse", 7 * d,
                    ausfuehren=self._schirm_live(
                        "draw_secrets_screen", ("down", "down", "down"),
                        "Geheimnisse", erster=2.5, pause=1.2),
                    ansage=ansage("GEHEIMNISSE", "SECRETS",
                                  "Was du schon gefunden hast - der Rest "
                                  "bleibt ein Rätsel.", "What you have found "
                                  "so far - the rest stays a mystery.")),
            Schritt(8, L, "testbild", 5 * d,
                    ausfuehren=self._demo_station("schirm:crt"),
                    ansage=ansage("DAS CRT-TESTBILD", "THE CRT TEST PATTERN",
                                  "Zum Einstellen der Röhre: Geometrie und "
                                  "Farben.", "For adjusting the tube: "
                                  "geometry and colours.")),
            Schritt(9, S_, "ergebnis", 16 * d, bauen=self.seite_ergebnis),
        ]

    def _taste_behandeln(self, akt, i, n):
        """Neuer Index fuer eine Taste - oder None fuer Ende, oder i fuer
        'hier bleiben'. Jede Taste schaltet auf Handbetrieb."""
        self.auto = False
        if akt == "exit":
            return None
        if akt == "back":
            # B halten = Ende: noch gedrueckt nach HALTEN_ENDE?
            codes = _zurueck_codes()
            ende = time.monotonic() + HALTEN_ENDE
            gehalten = bool(codes)
            while gehalten and time.monotonic() < ende:
                if not taste_gehalten(self.fe.inp, codes):
                    gehalten = False
                    break
                time.sleep(TAKT)
            if gehalten:
                return None
            return i - 1 if i > 0 else None
        if akt == "left":
            return i - 1 if i > 0 else None
        if akt in ("right", "ok"):
            return i + 1
        if akt == "select":
            return 0
        return i

    def _nachruecken(self, merk):
        """Hat sich die Hauptseite geaendert, die gemerkten Plaetze
        mitnehmen (Build 466).

        Gleich nach dem Start setzt das Frontend im Hintergrund den
        RA-Erfolgsjaeger ein. "System" rueckt dann eine Stelle weiter, und
        am alten Platz fand die Vorfuehrung keine einzige Gruppe des
        Systemmenues mehr: alle acht Stationen fielen still aus."""
        fe = self.fe
        neu = list(fe.cats)
        alt, self._kats = self._kats, neu
        if [id(e[1]) for e in alt] == [id(e[1]) for e in neu]:
            return
        wohin = dict((id(e[1]), i) for i, e in enumerate(neu))
        namen = dict((fe._category_match_key(e), i)
                     for i, e in reversed(list(enumerate(neu))))

        def platz(i):
            if i is None or not 0 <= i < len(alt):
                return None
            j = wohin.get(id(alt[i][1]))
            return j if j is not None \
                else namen.get(fe._category_match_key(alt[i]))

        self._kat = tuple(platz(i) for i in self._kat)
        for feld in ("_liste_kat", "_wahl"):
            wert = getattr(self, feld)
            if wert is not None:
                i = platz(wert[0])
                setattr(self, feld,
                        None if i is None else (i,) + tuple(wert[1:]))
        i = platz(merk.get("cat_i"))
        if i is not None:
            merk["cat_i"] = i

    def lauf(self):
        fe = self.fe
        if getattr(fe, "fb", None) is None:
            return False
        self._kats = list(fe.cats)
        try:
            self._liste_kat = liste_kategorie(fe, self.BENCH)
            kat_i, kat_n, _nm = self._liste_kat
        except Exception:                                # noqa: BLE001
            kat_i, kat_n = None, 0
            self._liste_kat = None
        if kat_i is not None and kat_n < DEMO.LISTE_MIN_EINTRAEGE:
            kat_i = None
            self._liste_kat = None
        self._kat = (kat_i, DEMO._system_kategorie(fe))
        # Build 420: das Spiel fuer Kapitel 3 vorab - die Ansage nennt es.
        try:
            self._wahl = self._spiel_wahl()
        except Exception as e:                           # noqa: BLE001
            self._log("Spielwahl: %s" % e)
            self._wahl = None
        merk = {}
        for feld in ("page", "cat_i", "item_i", "scroll", "nav_path",
                     "cat_scroll", "_nav_position_stack"):
            if hasattr(fe, feld):
                wert = getattr(fe, feld)
                # Listen als Abzug: Kapitel 3 geht in Unterordner
                # (Build 368) und haengt an nav_path und den Stapel an.
                merk[feld] = list(wert) if isinstance(wert, list) else wert
        schritte = self.schritte()
        i = 0
        self._log("beginnt (%d Schritte)" % len(schritte))
        # Die Ansichten der Sitzung danach wie vorher, nichts als
        # "benutzt" gemerkt (SitzungUnberuehrt).
        unberuehrt = SitzungUnberuehrt(fe, self.fm).__enter__()
        try:
            while 0 <= i < len(schritte):
                st = schritte[i]
                try:
                    self._nachruecken(merk)
                except Exception as e:                   # noqa: BLE001
                    self._log("Plaetze: %s" % e)
                if st.art == "seite":
                    akt = self._seite_zeigen(st)
                else:
                    akt = self._live_zeigen(st)
                if akt is None:
                    if self.auto:
                        i += 1
                        continue
                    # Handbetrieb: auf eine Taste warten - klemmt die
                    # Eingabe, schaltet _taste() zurueck auf Automatik.
                    while akt is None and not self.auto:
                        akt = self._taste(0.2)
                    if akt is None:
                        i += 1
                        continue
                neu = self._taste_behandeln(akt, i, len(schritte))
                if neu is None:
                    self._log("beendet bei Schritt %s (Taste)" % st.name)
                    return False
                i = neu
            self._log("durchgelaufen")
            return True
        finally:
            self._schema_anwenden(None)
            try:
                self._nachruecken(merk)
            except Exception as e:                       # noqa: BLE001
                self._log("Plaetze: %s" % e)
            unberuehrt.__exit__(None, None, None)
            for feld, wert in merk.items():
                try:
                    setattr(fe, feld, wert)
                except Exception:                        # noqa: BLE001
                    pass
            try:
                fe._last_input_time = time.monotonic()
                fe._force_full_redraw = True
                fe.fb.mark_full_redraw()
            except Exception:                            # noqa: BLE001
                pass

    def _seite_zeigen(self, st):
        """Eine Seite zeigen. None = Zeit um (Automatik), sonst die
        Taste, die nicht hoch/runter war."""
        try:
            seite = st.bauen()
        except Exception as e:                           # noqa: BLE001
            self._log("Seite %s: %s" % (st.name, e))
            return None
        scroll = 0
        maxscroll = seite.zeichnen(self.fe, self.fm, scroll, self.auto)
        ende = time.monotonic() + st.dauer
        # Automatik: ist die Seite laenger als der Schirm, blaettert sie
        # sich in der zweiten Haelfte ihrer Zeit von selbst durch.
        naechstes = (time.monotonic() + st.dauer / 2.0) if maxscroll else None
        takt_scroll = (st.dauer / 2.0) / max(1, maxscroll)
        runden = int(max(st.dauer, 0.1) / TAKT) + 50
        while True:
            if self.auto:
                runden -= 1
                if time.monotonic() >= ende or runden <= 0:
                    return None
                if naechstes is not None and time.monotonic() >= naechstes \
                        and scroll < maxscroll:
                    scroll += 1
                    naechstes += takt_scroll
                    seite.zeichnen(self.fe, self.fm, scroll, self.auto)
            akt = self._taste(TAKT if self.auto else 0.2)
            if akt is None:
                continue
            if akt in ("up", "down"):
                war_auto = self.auto
                self.auto = False
                scroll = max(0, min(maxscroll,
                                    scroll + (1 if akt == "down" else -1)))
                maxscroll = seite.zeichnen(self.fe, self.fm, scroll, False)
                if war_auto:
                    naechstes = None
                continue
            return akt

    def _live_zeigen(self, st):
        """Ansage, dann die Station. None = durchgelaufen."""
        if st.ansage:
            titel, zeilen = st.ansage
            ansage_zeichnen(self.fe, self.fm, st.kapitel, titel, zeilen,
                            self.auto)
            akt = self._warten(1.8 * self.tempo if self.auto else 1.2)
            if akt is not None:
                return akt
        try:
            akt = st.ausfuehren(st.dauer)
        except Exception as e:                           # noqa: BLE001
            self._log("Station %s: %s" % (st.name, e))
            akt = None
        return akt


def lauf(fe, fm, S, BENCH, MENU=None, MASKEN=None, SCHRIFTEN=None, A=None,
         log=None, messung=None, tempo=1.0):
    """Die Vorfuehrung zeigen. True, wenn sie durchgelaufen ist."""
    return Vorfuehrung(fe, fm, S, BENCH, MENU, MASKEN, SCHRIFTEN, A, log,
                       messung, tempo).lauf()
