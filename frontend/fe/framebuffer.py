#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Framebuffer - reine Zeichen-Grundfunktionen, ausgelagert aus
frontend.py (Modularisierung, Git-Branch 'modular-refactor').

WICHTIG (dieselbe Python-Import-Falle wie bei fe/translations.py/
CURRENT_LANG): C_BG/C_TEXT werden als Rueckfallwerte in text()
verwendet, wenn keine Farbe explizit uebergeben wird - und aendern
sich beim Theme-Wechsel (apply_theme() in frontend.py). Ein einfacher
Import wuerde hier ebenfalls eine eingefrorene Kopie erzeugen.

Diesmal ANDERE Loesung als current_lang() (bewusst KEINE Funktions-
Indirektion): text() ist eine sehr heisse Stelle (wird fuer JEDES
einzelne gezeichnete Zeichen aufgerufen) - ein Funktionsaufruf pro
Zeichen nur fuer die Farbe waere unnoetiger Overhead. Stattdessen
haelt dieses Modul C_BG/C_TEXT als EIGENE globale Variablen mit
sinnvollen Standardwerten (identisch zum "dark"-Theme), und
frontend.py schreibt bei jedem Themenwechsel per Modul-qualifiziertem
Zugriff (fe.framebuffer.C_BG = ...) direkt hinein - das ist eine
normale Zuweisung, kein Neu-Binden einer importierten Kopie, wirkt
also sofort auch hier.
"""
from bisect import bisect_left
import os, sys, mmap, fcntl, time, struct, threading
from array import array as _feld
import fe.glas as GLAS   # Build 499
from fe.log import LOG

FBDEV = "/dev/fb0"

# NEU (Build 111, Nutzer-Rueckmeldung: "einige Nutzer haben auf den
# neuen Kernel gewechselt, und da lief unser Frontend nicht mehr").
#
# Das MiSTer-Update vom 07.09.2026 hat den Linux-Kernel gewechselt und
# dabei den Zugriff auf den Bildspeicher veraendert. Mehrere Frontends
# (Zaparoo, Degauss) starteten danach nicht mehr - sie beendeten sich,
# BEVOR ueberhaupt etwas auf dem Schirm stand. Kernelseitig ist nichts
# zurueckgenommen worden; jedes Programm hat sich selbst gepatcht.
#
# Bei uns haengt genau eine Stelle daran: _read_geometry() las drei
# Dateien unter /sys/class/graphics/fb0/. Fehlt oder aendert sich eine
# davon, fliegt eine Ausnahme, und das Frontend endet still - Wort fuer
# Wort das gemeldete Verhalten.
#
# Der Ausweg sind die beiden ioctls hier. Sie sind stabile Kernel-ABI
# und seit Jahrzehnten unveraendert; die sysfs-Attribute sind es nicht.
# Benutzt werden sie NUR als Rueckfall - der sysfs-Weg bleibt der erste
# Versuch, damit sich auf dem alten Kernel buchstaeblich nichts aendert.
# (Dieselben Konstanten benutzt tools/fb_probe.py schon laenger, dort
# auf echter Hardware erprobt.)
FBIOGET_VSCREENINFO = 0x4600
FBIOGET_FSCREENINFO = 0x4602

# Falls der neue Kernel das Geraet anders benennt. Der erste Eintrag ist
# der Normalfall und wird auf jedem bisherigen MiSTer sofort treffen.
FBDEV_KANDIDATEN = ("/dev/fb0", "/dev/fb1", "/dev/fb2")

# Als Konstante, damit der Test beide Wege gegen einen nachgebauten
# Ordner pruefen kann - auf dem Geraet gibt es nur diesen einen Pfad.
SYSFS_GRAPHICS = "/sys/class/graphics"

# Grenzen fuer die Plausibilitaetspruefung. Ein Kernel, der Unsinn
# liefert, soll nicht in einem mmap ueber mehrere Gigabyte enden,
# sondern sauber in den naechsten Versuch laufen.
GEO_MAX_KANTE = 8192
GEO_MAX_BYTES = 64 * 1024 * 1024
C_BG = (16, 18, 24)          # siehe Modul-Kommentar oben - von
C_TEXT = (220, 224, 232)     # apply_theme() aktuell gehalten

FONT8X8 = bytes.fromhex('000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000183c3c1818001800363600000000000036367f367f3636000c3e031e301f0c00006333180c6663001c361c6e3b336e000606030000000000180c0606060c1800060c1818180c060000663cff3c660000000c0c3f0c0c000000000000000c0c060000003f0000000000000000000c0c006030180c060301003e63737b6f673e000c0e0c0c0c0c3f001e33301c06333f001e33301c30331e00383c36337f3078003f031f3030331e001c06031f33331e003f3330180c0c0c001e33331e33331e001e33333e30180e00000c0c00000c0c00000c0c00000c0c06180c0603060c180000003f00003f0000060c1830180c06001e3330180c000c003e637b7b7b031e000c1e33333f3333003f66663e66663f003c66030303663c001f36666666361f007f46161e16467f007f46161e16060f003c66030373667c003333333f333333001e0c0c0c0c0c1e007830303033331e006766361e366667000f06060646667f0063777f7f6b63630063676f7b736363001c36636363361c003f66663e06060f001e3333333b1e38003f66663e366667001e33070e38331e003f2d0c0c0c0c1e003333333333333f0033333333331e0c006363636b7f7763006363361c1c3663003333331e0c0c1e007f6331184c667f001e06060606061e0003060c18306040001e18181818181e00081c36630000000000000000000000ff0c0c18000000000000001e303e336e000706063e66663b0000001e3303331e003830303e33336e0000001e333f031e001c36060f06060f0000006e33333e301f0706366e666667000c000e0c0c0c1e00300030303033331e070666361e3667000e0c0c0c0c0c1e000000337f7f6b630000001f333333330000001e3333331e0000003b66663e060f00006e33333e307800003b6e66060f0000003e031e301f00080c3e0c0c2c18000000333333336e0000003333331e0c000000636b7f7f3600000063361c36630000003333333e301f00003f190c263f00380c0c070c0c38001818180018181800070c0c380c0c07006e3b0000000000000000000000000000')

# NEU (uebernommen von TheRealSutefan): Latin-1-Ergaenzung (0xA0-0xFF,
# gleiches 8x8-Bitmap-Format wie FONT8X8) - damit Umlaute (ä/ö/ü/ß) und
# Akzente in Spielnamen/Texten echt dargestellt werden statt als "?".
FONT_EXTRA = bytes.fromhex('0000000000000000181800181818180018187e03037e18181c36260f06673f000000633e363e630033331e3f0c3f0c0c18181800181818007cc61c36361c331e33000000000000003c4299858599423c3c36367c0000000000cc663366cc00000000003f3030000000000000000000003c429da59da5423c7e000000000000001c36361c0000000018187e1818007e001c30180c3c0000001c3018301c000000180c00000000000000006666663e0603fedbdbded8d8d8000000001818000000000000000018301e080c081c000000001c36361c00000000003366cc66330000c36333bdecf6f303c363337bcc6633f003c463b4dbace6800c000c0603331e0007001c36637f630070001c36637f63001c36003e637f63006e3b003e637f6300631c36637f6363000c0c001e333f33007c36337f333373001e3303331e18301e07003f061e063f0038003f061e063f000c123f061e063f0036003f061e063f0007001e0c0c0c1e0038001e0c0c0c1e000c12001e0c0c1e0033001e0c0c0c1e003f666f6f66663f003f0033373f3b33000e00183c663c18007000183c663c18003c66183c663c18006e3b003e63633e00c3183c66663c180000361c081c3600005c36737b6f361d000e00666666663c007000666666663c003c66006666663c003300333333331e00700066663c1818000f063e66663e060f001e331f331f030307001e303e337e0038001e303e337e007ec33c607c66fc006e3b1e303e337e0033001e303e337e000c0c1e303e337e000000fe30fe33fe0000001e03031e301c07001e333f031e0038001e333f031e007ec33c667e063c0033001e333f031e0007000e0c0c0c1e001c000e0c0c0c1e003e631c1818183c0033000e0c0c0c1e001b0e1b303e331e00001f001f333333000007001e33331e000038001e33331e001e33001e33331e006e3b001e33331e000033001e33331e001818007e0018180000603c767e6e3c060007003333337e000038003333337e001e33003333337e000033003333337e0000380033333e301f0000063e663e060000330033333e301f')

# DIE AKTIVE 8x8-TABELLE (Build 223).
#
# None heisst "unsere eigene" - dann gilt FONT8X8 wie bisher. Steht hier
# eine andere Tabelle, wurde sie aus einer MiSTer-OSD-Schrift geladen
# (siehe schrift_laden()). Umgeschaltet wird genau an einer Stelle, und
# die Zeichen-Zwischenspeicher muessen dabei mit - siehe
# Framebuffer.schrift_setzen().
FONT_AKTIV = None

# DIE ACHT SCHRIFTBYTES JE ZEICHEN (Build 227).
#
# Fuer den Weg nach C wird nicht mehr ein fertiger Pixelstreifen
# gebraucht, sondern nur noch die Bitmuster - acht Byte je Zeichen. Das
# ist der billigste Teil der ganzen Textarbeit und laesst sich deshalb
# unbesehen merken: ein Eintrag sind acht Byte, nicht dreissig Kilobyte
# wie beim Streifen, und die Zahl der Eintraege ist durch den
# Zeichenvorrat gedeckelt.
#
# GELEERT WIRD ER MIT DER SCHRIFT (Framebuffer.schrift_setzen) - genau
# wie _glyphcache und _textcache, und genau das ist die Haelfte, die man
# vergisst.
_GLYPHBYTES = {}

# BUILD 377: TYPOGRAFISCHE ZEICHEN AUF IHR SCHRIFTBILD.
#
# Die Schrift kennt ASCII und Latin-1 (bis 0xFF). Deutsche Texte
# schreiben aber Anfuehrungen „so“, Gedankenstriche – und Pfeile → -
# alles jenseits von 0xFF, also ein "?" auf dem Schirm. Aufgefallen bei
# der Ersten Hilfe ('?8BitDo ... Controller?'); dieselben Fragezeichen
# standen seit Build 369 in den Erklaerungen ("Was macht das?"). Ersetzt
# wird ZEICHEN FUER ZEICHEN (eins gegen eins), damit jede Breitenrechnung
# mit len() stimmt.
ERSATZ = {
    "\u201e": '"', "\u201c": '"', "\u201d": '"', "\u201a": "'",
    "\u2018": "'", "\u2019": "'", "\u2013": "-", "\u2014": "-",
    "\u2212": "-", "\u2192": ">", "\u2190": "<", "\u2026": ".",
    "\u2022": "\xb7", "\u00a0": " ", "\u202f": " ", "\u2009": " ",
}


def _glyphbytes(s):
    """Die Schriftbytes aller Zeichen von s hintereinander (8 je Zeichen).

    Die Zuordnung ist dieselbe wie in _text_strip(): bis 0x7F die aktive
    Tabelle, 0xA0 bis 0xFF immer unsere eigene Latin-1-Ergaenzung (eine
    MiSTer-.pf hat 96 Zeichen und endet bei 0x7F - ohne diese Zeile
    stuende "Koenig der Loewen" voller Fragezeichen da), alles andere
    als "?".

    BUILD 406, DER SCHNELLE WEG: sind alle Zeichen schon in der Tabelle
    (beim Blaettern praktisch immer), setzt ein einziges join() ueber
    map() die Bytes zusammen - ohne Python-Schleife je Zeichen. Beim
    Halten der Taste in der Spieleliste waren das rund 560 Zeichen je
    Schritt, jedes mit eigenem get() und append(). Fehlt ein Zeichen,
    faellt es in die alte Schleife, die es nachtraegt - das Ergebnis ist
    Byte fuer Byte dasselbe (tools/test_zeilen_buendel.py)."""
    tab = _GLYPHBYTES
    try:
        return b"".join(map(tab.__getitem__, s))
    except KeyError:
        pass
    teile = []
    for ch in s:
        g = tab.get(ch)
        if g is None:
            code = ord(ERSATZ.get(ch, ch))
            if code <= 127:
                quelle, basis = (FONT_AKTIV or FONT8X8), code * 8
            elif 0xA0 <= code <= 0xFF:
                quelle, basis = FONT_EXTRA, (code - 0xA0) * 8
            else:
                quelle, basis = (FONT_AKTIV or FONT8X8), 0x3F * 8
            g = bytes(quelle[basis:basis + 8])
            if len(g) != 8:
                g = b"\x00" * 8
            tab[ch] = g
        teile.append(g)
    return b"".join(teile)


def schrift_laden(pfad):
    """Eine MiSTer-OSD-Schrift (.pf) in unsere Tabellenform bringen.

    Rueckgabe: 1024 Byte wie FONT8X8 (128 Zeichen zu 8 Byte) - oder None,
    wenn die Datei fehlt oder nicht passt. Dann bleibt es bei der eigenen
    Schrift, ohne Aufhebens: eine fehlende Schriftdatei ist kein Grund,
    ein Frontend nicht zu starten.

    DAS FORMAT, nachgesehen am Werkzeug pf2png.py aus MiSTer-devel/
    Fonts_MiSTer: 768 Byte, 96 Zeichen zu je 8 Byte, ein Byte je
    Bildzeile, beginnend beim Leerzeichen (0x20). Also genau unsere
    Form - mit EINEM Unterschied: dort ist das oberste Bit der linke
    Bildpunkt (`for bit in range(7, -1, -1)`), bei uns das unterste
    (siehe _glyph_row: `bits >> i & 1` fuer i von 0 bis 7). Jedes Byte
    wird deshalb gespiegelt.

    Geprueft wurde das an einer echten Datei: in
    Arcade_Afterburner_(Sega).pf steht an Index 33 ein "A" und an Index
    16 eine "0" - 0x20+33 = 'A', 0x20+16 = '0'. Die Zuordnung ist also
    schlicht ASCII ab 0x20.

    0x00 bis 0x1F sind in einer .pf nicht enthalten; dort bleibt es bei
    unserer Tabelle (dort stehen ohnehin nur Steuerzeichen und ein paar
    Symbole, die das Frontend selbst zeichnet)."""
    try:
        with open(pfad, "rb") as f:
            roh = f.read()
    except OSError:
        return None
    if len(roh) < 96 * 8:
        return None
    tabelle = bytearray(FONT8X8)
    for i in range(96):
        ziel = (0x20 + i) * 8
        for z in range(8):
            b = roh[i * 8 + z]
            # Bits spiegeln: 0b10000000 -> 0b00000001 usw.
            g = 0
            for k in range(8):
                if b >> (7 - k) & 1:
                    g |= 1 << k
            tabelle[ziel + z] = g
    return bytes(tabelle)


# ----------------------------------------------------------------------------
# FRAMEBUFFER
# ----------------------------------------------------------------------------

ROWCACHE_MAX_ENTRIES = 150  # siehe Framebuffer.rect()/clear() - verhindert
                            # unbegrenztes Cache-Wachstum durch leicht
                            # wechselnde (Farbe, Breite)-Kombinationen
# ENTFERNT (Build 102): hier stand VIGNETTE_FLAT_BAND, ein Zeilenband
# mit flacher statt verlaufender Randabdunkelung. Es existierte
# ausschliesslich als Voraussetzung fuer das Scroll-Blitting aus Build
# 96 (verschobene Bildzeilen haetten ihre Abdunkelung mitgenommen und
# der Fehler haette sich Schritt fuer Schritt aufsummiert). Mit dem
# Blitting faellt auch das Band weg - die Vignette verlaeuft wieder
# ueber das ganze Bild, so wie vor Build 96.

VIGNETTE_ENABLED = True    # dezente Randabdunkelung auf einfarbigen
                            # Flaechen (siehe Framebuffer.clear()) - rein
                            # optisch, kostet dank Zeilen-Cache nichts
                            # beim eigentlichen Zeichnen

class Framebuffer:
    # Der haeppchenweise Flip, siehe _flip_haeppchenweise(). Hier als
    # KLASSENvorgabe und nicht nur in _map(): der Regressionstest und
    # die Zeichen-Tests ersetzen __init__() durch eine Attrappe, die
    # _map() nie ruft - ohne diese beiden Zeilen liefe flip() dort in
    # einen AttributeError, und zwar in jedem einzelnen Test.
    haeppchen = 1
    haeppchen_pause = 0.0

    # Der Rueckleser, siehe _rueckleser_pruefen(). Aus denselben
    # Gruenden hier als Klassenvorgabe: eine Attrappe, die _map() nie
    # ruft, soll flip() trotzdem ueberstehen.
    rueckleser = 0
    _rueck_offsets = ()
    _rueck_proben = None

    # DER BILDWAECHTER (Build 198), siehe _waechter_pruefen(). Aus
    # denselben Gruenden Klassenvorgaben: eine Attrappe, die _map() nie
    # ruft, soll flip_rows() trotzdem ueberstehen.
    # Die beiden Ansichten auf Bildspeicher und Puffer. Klassenvorgabe
    # aus demselben Grund wie bei haeppchen/rueckleser: eine Attrappe,
    # die _map() nie ruft, soll flip_rows() trotzdem ueberstehen - die
    # legt sie sich dann beim ersten Aufruf selbst an.
    _mv_mm = None
    # Build 371: ein einmaliger Haken VOR dem naechsten Flip - siehe
    # _vor_flip(). Klassenvorgabe, damit auch Attrappen ihn haben.
    vor_flip = None
    # Build 374: was zuletzt geflippt wurde, mit seiner flip_gen - fuer
    # den Weihnachts-Schnee: der muss wissen, ob jemand ueber seine
    # Flocken gezeichnet hat, seit er sie gelegt hat. None = Vollbild.
    flip_log = None
    FLIP_LOG_MAX = 48
    _mv_buf = None

    _waechter_an = False
    _waechter_offsets = ()
    _waechter_sortiert = ()     # Build 446, siehe _waechter_merken_viele()
    _waechter_zeilen = ()
    _waechter_soll = None
    _waechter_letzte = 0.0
    _waechter_repariert = 0
    _waechter_meldung = 0.0
    WAECHTER_PUNKTE = 8
    # Build 209: die Proben sind ganze Zeilen. Klassenvorgaben aus
    # demselben Grund wie alles darueber - eine Attrappe, die _map()
    # nie ruft, soll flip_rows() trotzdem ueberstehen.
    _waechter_zeile_bytes = 0
    _waechter_gueltig = ()
    # Bis zu welcher Bildzeile dicht geprobt wird und in welchem
    # Abstand. Eine Textzeile der Linux-Konsole ist 16 Bildpunkte hoch;
    # mit 8 kann keine uebersprungen werden. 96 deckt die ersten sechs
    # Textzeilen ab - der Login-Gruss braucht drei.
    WAECHTER_OBEN_BIS = 96
    WAECHTER_OBEN_ABSTAND = 8
    # Wieviele Proben je Blick angesehen werden (Build 210, nach der
    # Messung auf dem Geraet - siehe _waechter_pruefen()). Der Rest
    # kommt beim naechsten Blick dran, im Ringverfahren. Vier von zwanzig
    # heisst: jede Probe ist nach fuenf Blicken einmal dran, beim
    # Scrollen also mehrmals je Sekunde.
    WAECHTER_PRO_BLICK = 4
    _waechter_zeiger = 0
    # Kuerzester Abstand zwischen zwei Reparaturen. Wischt MiSTer
    # dauerhaft, wuerde sonst jeder Teil-Flip zu einer Vollbildkopie -
    # aus 1 ms wuerden 13, und das Scrollen waere langsamer als vor
    # Build 196. Dann lieber das Band schreiben und die naechste
    # Gelegenheit abwarten; die Zaehlung im Log sagt, dass es passiert.
    WAECHTER_TAKT = 0.2

    # FBIO_WAITFORVSYNC (siehe linux/fb.h: _IOW('F', 0x20, __u32)) - wartet
    # auf den naechsten vertikalen Bildwechsel der Anzeige-Hardware, BEVOR
    # in den Framebuffer geschrieben wird. Ohne das kann ein Schreibvorgang
    # (egal ob flip() oder flip_rows()) mitten in einem laufenden Scanvorgang
    # der Hardware landen - der Bildschirm zeigt dann fuer einen Sekundenbruch-
    # teil einen Mix aus altem und neuem Bildinhalt ("Tearing"). Sichtbar wird
    # das z.B. als leicht verschobener, "doppelt belichtet" wirkender Text bei
    # der markierten Zeile (Nutzer-Rueckmeldung: Text ueberlappt beim
    # Scrollen). Je groesser der Schreibvorgang (volle Seite vs. einzelne
    # Zeile), desto laenger dauert er und desto wahrscheinlicher ein
    # sichtbarer Treffer mitten im Scan.
    FBIO_WAITFORVSYNC = 0x40044620

    def __init__(self):
        # BUGFIX Teil 2 (Nutzer-Rueckmeldung: "1 von 10 Faellen startet
        # nicht richtig, bleibt im OSD" - siehe frontend_boot.sh fuer
        # Teil 1/die volle Herleitung): selbst mit der grosszuegigeren
        # 120s-Wartezeit in frontend_boot.sh kann es in seltenen Faellen
        # noch vorkommen, dass MiSTer's eigener Uebergang vom OSD zum
        # Framebuffer im exakt falschen Sekundenbruchteil noch nicht
        # ganz abgeschlossen ist, wenn wir hier ankommen - das Oeffnen
        # des Geraets (oder das Lesen seiner Geometrie) schlaegt dann
        # kurzzeitig fehl, obwohl eine Sekunde spaeter alles bereit
        # waere. Bisher fuehrte das zu einem sofortigen, harten Absturz
        # (sauber geloggt, aber das Frontend erschien nie - das alte
        # OSD blieb einfach stehen). Fix: bis zu 5 Versuche mit 0.5s
        # Pause dazwischen (insgesamt max. 2.5s zusaetzliche Wartezeit,
        # nur im Fehlerfall - beim ERSTEN, ueblichen erfolgreichen
        # Versuch entsteht KEINE zusaetzliche Verzoegerung).
        # GEAENDERT (Build 111): erst das Geraet OEFFNEN, dann die
        # Geometrie lesen - vorher war es umgekehrt. Der Rueckfall ueber
        # ioctl braucht einen offenen Dateideskriptor, und ohne ihn
        # haette er gar nicht erst zum Zug kommen koennen.
        self.fd = -1
        last_error = None
        for attempt in range(5):
            try:
                self._geraet_oeffnen()
                self._read_geometry()
                break
            except OSError as e:
                last_error = e
                if self.fd >= 0:
                    try:
                        os.close(self.fd)
                    except OSError:
                        pass
                    self.fd = -1
                LOG("Framebuffer-Oeffnen fehlgeschlagen (Versuch %d/5): %s"
                    % (attempt + 1, e))
                time.sleep(0.5)
        else:
            # Bevor wir aufgeben: aufschreiben, WAS der Kernel anbietet.
            # Genau diese Zeilen fehlen den anderen Frontends, die nach
            # dem Kernelwechsel "einfach nicht mehr starten".
            LOG("Framebuffer: alle 5 Versuche gescheitert - Diagnose folgt")
            self.diagnose()
            raise last_error
        self._map()
        self._rowcache = {}
        # DIE FORM EINER RUNDUNG, EINMAL GERECHNET (Build 271).
        #
        # Nicht die Bildpunkte - die liegen in _rectcache - sondern die
        # LISTE DER STREIFEN, aus denen eine abgerundete Ecke besteht.
        # Sie haengt nur an Breite, Hoehe, Radius, Versatz und der
        # ausgesparten Spanne, NICHT an der Position und nicht an der
        # Farbe; gespeichert wird deshalb relativ zur linken obveren
        # Ecke, und der Aufrufer rechnet seine Position dazu.
        #
        # WARUM, und es ist gemessen (Bench 10, Abschnitt K, Liste/
        # liste mit Cover): karte_mit_schatten kostet 13,04 ms, davon
        # 5,83 ms im C-Fueller und 7,21 ms DAVOR in Python. Diese 7,2 ms
        # sind die Zeilenschleifen ueber die Eckenzeilen (bei Radius 96
        # rund 300 Durchlaeufe je Karte, zweimal - Schatten und Karte),
        # das Buendeln und der Bau des Tupels. Dieselbe Karte an
        # derselben Stelle, in jedem Scrollschritt neu.
        self._formcache = {}
        # Build 299: fertig gerechnete Karten samt Schatten, je
        # Groesse und Farbpaar eine. Siehe _karte_vorlage().
        self._kartenvorlagen = {}
        self._kartenvorlagen_bytes = 0
        self._rectcache = {}   # eigener Cache fuer rect() (siehe dort) -
                                # getrennt von _rowcache, damit dessen
                                # Obergrenze nicht die selten wechselnden,
                                # teuren Hintergrundmuster von clear() mitloescht
        self._glyphcache = {}
        self._textcache = {}          # (text, scale, fg, bg) -> Liste von Byte-Zeilen
        self._textcache_order = []
        # DAS GEMERKTE "SCHON EINMAL DA" (Build 227). Ein Text, den es
        # zum ersten Mal gibt, wird ueber C gezeichnet und NICHT
        # gecacht - das ist der billige Weg fuer die Titel und
        # Datenzeilen, die beim Scrollen staendig wechseln und nie
        # wiederkommen. Wer ZWEIMAL kommt, bekommt beim zweiten Mal
        # seinen Streifen und danach Treffer. Dieselbe Ueberlegung wie
        # beim gemerkten Nein aus Build 222, nur andersherum.
        self._text_einmal = set()
        # BUGFIX (Nutzerwunsch "Scrollen soll butterweich sein" fuehrte zu
        # echten DRAGEND_PROFILE-Logs auf echter Hardware - siehe TEXTCACHE-
        # Zeilen dort): die fruehere Vermutung aus dem Kommentar unten
        # ("ob das an echten Cache-Fehltreffern liegt... laesst sich ohne
        # echte Daten nicht serioes unterscheiden") ist jetzt beantwortet -
        # Verdraengungen wurden auf echter Hardware nachweislich beobachtet
        # (von 0 auf ueber 350 waehrend weniger Minuten aktiven Scrollens
        # durch eine grosse NES-Sammlung angestiegen). 400 Eintraege waren
        # zu knapp: bereits gecachte, kuerzlich gesehene Titel flogen
        # wieder raus, bevor man zu ihnen zurueckscrollte, und mussten
        # unnoetig neu gerendert werden. Auf 2000 angehoben (~60MB bei
        # typischen Labellaengen, siehe Rechnung unten) - grosszuegiger
        # Puffer fuer auch sehr grosse Sammlungen, weiterhin unbedenklich
        # auf einem MiSTer mit ueblicherweise ≥1GB RAM.
        self._TEXTCACHE_LIMIT = 2000  # ~60MB bei typischen Labellaengen
        # NEU (Nutzerwunsch: "noch mehr Performance rausholen" - text()
        # hat bereits einen Ganze-Zeile-Cache, im echten Profiling aber
        # weiterhin 20-100ms je nach Bild). Ob das an echten Cache-
        # Fehltreffern liegt (z.B. weil _TEXTCACHE_LIMIT=400 bei einer
        # grossen Sammlung zu knapp bemessen ist und haeufig gesehene
        # Titel wieder rausfliegen) oder schlicht daran, dass beim
        # Scrollen staendig NEUE, noch nie gezeichnete Titel auftauchen
        # (strukturell kaum vermeidbar), laesst sich ohne echte Daten
        # nicht serioes unterscheiden - hier NUR mitzaehlen (guenstige
        # Zaehler-Erhoehung, kein spuerbarer Zusatzaufwand), Auswertung
        # optional ueber DRAGEND_PROFILE (siehe frontend.py).
        self._textcache_hits = 0
        self._textcache_misses = 0
        self._textcache_evictions = 0
        # None = noch nicht getestet, True/False = Ergebnis des ersten
        # Versuchs. Wird nur EINMAL probiert - unterstuetzt der Treiber es
        # nicht (ENOTTY/EINVAL o.ae.), schalten wir dauerhaft ab, statt bei
        # JEDEM Frame erneut einen fehlschlagenden ioctl-Aufruf zu riskieren.
        self._vsync_supported = None
        # NEU (Nutzerwunsch: "HDMI-Modus muss fluessiger laufen" - der
        # groesste verbliebene Einzelposten war der komplette Puffer-
        # Neuaufbau bei JEDEM Bild, selbst beim reinen Scrollen innerhalb
        # derselben Liste). Zaehler, der bei JEDEM vollstaendigen
        # Neuaufbau (clear() oder eine gleichwertige volle Pufferkopie)
        # hochgezaehlt wird - unabhaengig davon, WELCHE Funktion das
        # ausloest. _draw_page_items_impl() nutzt das, um zuverlaessig zu
        # erkennen, ob seit dem letzten eigenen vollen Neuaufbau
        # ZWISCHENDURCH irgendetwas anderes (Hilfe-Bildschirm, Zufalls-Zock,
        # Bestaetigungsdialog, Attract-Modus, ...) den Puffer ebenfalls
        # komplett neu geschrieben hat - nur dann ist der schnelle,
        # NICHT-loeschende Pfad wirklich sicher.
        self.full_redraw_gen = 0

        # Zaehlt bei JEDER sichtbaren Aenderung hoch (flip() UND
        # flip_rows(), z.B. auch Laufschrift und Puls) - full_redraw_gen
        # oben zaehlt bewusst nur volle Neuaufbauten. Gefragt wird er in
        # flips_seit() und im Schnee (fe/weihnachten.py).
        self.flip_gen = 0

    def mark_full_redraw(self):
        """Von JEDEM Code aufzurufen, der den Puffer auf andere Weise als
        clear() komplett neu schreibt (aktuell: die Hintergrundbild-Kopie
        in _draw_page_items_impl()) - haelt full_redraw_gen konsistent,
        egal auf welchem Weg ein voller Neuaufbau passiert ist."""
        self.full_redraw_gen += 1

    def _wait_vsync(self):
        """Wartet, falls moeglich, auf den naechsten vertikalen Bildwechsel -
        siehe FBIO_WAITFORVSYNC oben. Schlaegt der ioctl fehl (Treiber
        unterstuetzt es nicht), wird das dauerhaft vermerkt und nie wieder
        versucht - kostet dann nichts mehr, faellt einfach auf das bisherige
        Verhalten (ohne Vsync-Wartezeit) zurueck."""
        if self._vsync_supported is False:
            return
        # NEU (Build 214): die Wartezeit wird MITGEZAEHLT.
        #
        # WARUM DAS NOETIG IST, und der Anlass sind zwei
        # Fehldeutungen an einem Tag - eine fremde und eine von mir.
        # In der RUCKLER-Zeile stand das Warten bisher INNERHALB von
        # "flip", also zusammen mit dem eigentlichen Uebertragen.
        # Aus "flip=27" liest niemand heraus, dass davon 14 ms reines
        # Warten auf den Bildwechsel sind - und wer es nicht
        # herausliest, schliesst aus einem warmen Schritt von 45 ms,
        # die Renderkosten dominierten. Sie tun es nicht; ein Drittel
        # ist Stillstand.
        #
        # Es ist ein Zaehler und eine Subtraktion, laeuft also auch im
        # Zeichenweg ohne messbare Kosten. Die Summe holt
        # vsync_ms_und_zuruecksetzen() ab.
        _v0 = time.monotonic()
        try:
            fcntl.ioctl(self.fd, self.FBIO_WAITFORVSYNC, struct.pack("I", 0))
            self._vsync_supported = True
        except (OSError, AttributeError):
            self._vsync_supported = False
            return
        self._vsync_summe += time.monotonic() - _v0

    # Aufsummierte Vsync-Wartezeit seit dem letzten Abholen, in
    # Sekunden. Klassenvorgabe, damit Attrappen in den Tests, die
    # _map() nie rufen, darueber nicht fallen - dieselbe Regel wie bei
    # haeppchen, rueckleser und Bildwaechter.
    _vsync_summe = 0.0

    def vsync_ms_und_zuruecksetzen(self):
        """Die gewartete Zeit seit dem letzten Abruf, in Millisekunden -
        und danach bei null anfangen.

        Abholen UND zuruecksetzen in einem Schritt, damit es keine zwei
        Aufrufe gibt, von denen einer vergessen werden kann. Genau so
        macht es _perf_zuruecksetzen() fuer die uebrigen Messpunkte."""
        ms = self._vsync_summe * 1000.0
        self._vsync_summe = 0.0
        return ms

    def _geraet_oeffnen(self):
        """Den Bildspeicher oeffnen und sich merken, welcher es war.

        Bisher stand hier fest /dev/fb0. Das ist weiterhin der erste und
        in aller Regel einzige Versuch - die Liste dahinter kostet
        nichts, solange der erste trifft, und faengt den Fall ab, dass
        ein neuer Kernel das Geraet anders durchnummeriert.
        DRAGEND_FBDEV setzt den Weg fuer eine gezielte Fehlersuche
        ausser Kraft."""
        kandidaten = list(FBDEV_KANDIDATEN)
        erzwungen = os.environ.get("DRAGEND_FBDEV")
        if erzwungen:
            kandidaten = [erzwungen]
        letzter = None
        for pfad in kandidaten:
            try:
                self.fd = os.open(pfad, os.O_RDWR)
            except OSError as e:
                letzter = e
                continue
            self.fbdev = pfad
            self.fbname = os.path.basename(pfad)
            if pfad != FBDEV:
                LOG("Framebuffer: %s statt %s benutzt" % (pfad, FBDEV))
            return
        raise letzter or OSError("kein Bildspeicher-Geraet gefunden")

    @staticmethod
    def _geo_plausibel(w, h, bpp, stride):
        """Sieht das nach einem echten Bildspeicher aus?

        Ohne diese Pruefung wuerde ein Kernel, der unerwartete Werte
        liefert, direkt in ein mmap ueber viele Gigabyte laufen - der
        Fehler daraus waere dann weit weg von seiner Ursache."""
        return (0 < w <= GEO_MAX_KANTE and 0 < h <= GEO_MAX_KANTE
                and bpp in (16, 24, 32)
                and stride >= w * (bpp // 8)
                and 0 < stride * h <= GEO_MAX_BYTES)

    def _geometrie_aus_sysfs(self):
        """Der bisherige Weg. Liefert None, wenn irgendetwas fehlt."""
        basis = "%s/%s" % (SYSFS_GRAPHICS, self.fbname)
        try:
            w, h = open(basis + "/virtual_size").read().strip().split(",")
            bpp = int(open(basis + "/bits_per_pixel").read())
            stride = int(open(basis + "/stride").read())
            return int(w), int(h), bpp, stride
        except (OSError, ValueError) as e:
            LOG("Framebuffer: sysfs nicht verwendbar (%s: %s)"
                % (type(e).__name__, e))
            return None

    def _geometrie_per_ioctl(self):
        """Der Rueckfall: direkt beim Geraetetreiber nachfragen.

        fb_var_screeninfo beginnt mit acht 32-Bit-Werten (xres, yres,
        xres_virtual, yres_virtual, xoffset, yoffset, bits_per_pixel,
        grayscale) - das ist der stabile Teil der Struktur, mehr
        brauchen wir nicht.

        Die Zeilenlaenge steht in fb_fix_screeninfo, und deren Aufbau
        haengt an der Wortbreite (smem_start ist ein unsigned long).
        Deshalb wird sie nicht fest ausgerechnet, sondern beide
        moeglichen Stellen werden probiert und die genommen, die zur
        Breite passt. Faellt auch das aus, tut es w * 4 - bei 32 Bit je
        Bildpunkt ohne Zeilenauffuellung ist das genau richtig, und mehr
        als eine unnoetig grosse Kopie kann dabei nicht herauskommen."""
        roh = bytearray(160)
        fcntl.ioctl(self.fd, FBIOGET_VSCREENINFO, roh, True)
        xres, yres, _xv, _yv, _xo, _yo, bpp, _gray = struct.unpack_from("<8I", roh)
        stride = 0
        try:
            fix = bytearray(160)
            fcntl.ioctl(self.fd, FBIOGET_FSCREENINFO, fix, True)
            for offset in (44, 52):          # 32-Bit- bzw. 64-Bit-Aufbau
                kandidat = struct.unpack_from("<I", fix, offset)[0]
                if xres * (bpp // 8) <= kandidat <= GEO_MAX_KANTE * 4:
                    stride = kandidat
                    break
        except OSError as e:
            LOG("Framebuffer: FBIOGET_FSCREENINFO nicht verfuegbar (%s)" % e)
        if not stride:
            stride = xres * (bpp // 8 or 4)
        return xres, yres, bpp, stride

    def _read_geometry(self):
        """Groesse und Zeilenlaenge des Bildspeichers bestimmen.

        GEAENDERT (Build 111): erst sysfs wie bisher, dann der ioctl-
        Rueckfall. Auf dem alten Kernel greift Zweig eins und es aendert
        sich nichts; auf einem Kernel, der die sysfs-Dateien nicht mehr
        so anbietet, uebernimmt Zweig zwei, statt dass das Frontend
        lautlos endet."""
        geo = self._geometrie_aus_sysfs()
        quelle = "sysfs"
        if geo is None or not self._geo_plausibel(*geo):
            if geo is not None:
                LOG("Framebuffer: sysfs liefert unplausible Werte %r" % (geo,))
            geo = self._geometrie_per_ioctl()
            quelle = "ioctl"
            if not self._geo_plausibel(*geo):
                raise OSError("Bildspeicher-Geometrie unbrauchbar: %r" % (geo,))
        w, h, bpp, stride = geo
        if getattr(self, "_geo_quelle", None) != quelle:
            LOG("Framebuffer: %s, Geometrie per %s: %dx%d, %d bpp, "
                "Zeile %d Bytes" % (self.fbname, quelle, w, h, bpp, stride))
            self._geo_quelle = quelle
        self.width, self.height, self.bpp, self.stride = w, h, bpp, stride
        if self.bpp != 32:
            # Der gesamte Zeichenweg rechnet mit vier Bytes je Bildpunkt
            # (BGRA). Das ist keine Kleinigkeit, die sich hier abfangen
            # laesst - aber es soll wenigstens IM LOG stehen und nicht
            # nur auf einer Konsole, die in diesem Moment niemand sieht.
            LOG("Framebuffer: %d bpp - nur 32 werden unterstuetzt, Abbruch"
                % self.bpp)
            sys.exit("Nur 32bpp wird unterstuetzt, gefunden: %d" % self.bpp)
        self.size = self.stride * self.height

    @staticmethod
    def diagnose():
        """Alles ins Log schreiben, was ueber den Bildspeicher zu
        erfahren ist - gerufen, wenn das Oeffnen endgueltig scheitert.

        Ohne das steht im Log nur "ging nicht". Mit dem hier steht da,
        WAS der Kernel anbietet, und die naechste Runde ist eine Frage
        von Minuten statt von Rueckfragen."""
        try:
            LOG("FB-DIAGNOSE: /dev/fb* -> %s"
                % sorted(n for n in os.listdir("/dev") if n.startswith("fb")))
        except OSError as e:
            LOG("FB-DIAGNOSE: /dev nicht lesbar: %s" % e)
        try:
            knoten = sorted(os.listdir(SYSFS_GRAPHICS))
        except OSError as e:
            LOG("FB-DIAGNOSE: %s nicht lesbar: %s" % (SYSFS_GRAPHICS, e))
            return
        LOG("FB-DIAGNOSE: %s -> %s" % (SYSFS_GRAPHICS, knoten))
        for k in knoten:
            if not k.startswith("fb"):
                continue
            basis = SYSFS_GRAPHICS + "/" + k
            try:
                dateien = sorted(os.listdir(basis))
            except OSError:
                continue
            LOG("FB-DIAGNOSE: %s hat %s" % (k, dateien))
            for name in ("virtual_size", "stride", "bits_per_pixel", "name"):
                try:
                    LOG("FB-DIAGNOSE:   %s/%s = %r"
                        % (k, name, open(basis + "/" + name).read().strip()))
                except OSError as e:
                    LOG("FB-DIAGNOSE:   %s/%s nicht lesbar (%s)" % (k, name, e))

    def _map(self):
        """Den Bildspeicher einblenden - mit Rueckfall ueber /dev/mem.

        WOZU DER RUECKFALL (Build 168).

        Das MiSTer-Linux-Update vom 07.09.2026 (Kernel 6.18.x) hat den
        Treiber MiSTer_fb auf die System-Memory-Helfer umgestellt,
        obwohl sein Speicher in einem iomem/CMA-Bereich liegt, der gar
        nicht im virtuellen Adressraum des Kernels steht. Im Log des
        Geraets steht dann woertlich:

            fb0: sys_fillrect: framebuffer is not in virtual address
            space.

        Der Treiber bringt seither keine eigene mmap-Funktion mehr mit.
        Bei manchen Programmen schlaegt das Einblenden von /dev/fb0
        deshalb fehl (Console Mode meldet "Unable to memory map the
        video hardware", Degauss startete gar nicht mehr). Degauss hat
        genau diesen Rueckfall eingebaut: bleibt /dev/fb0 verschlossen,
        wird die vom Treiber GEMELDETE physische Adresse ueber /dev/mem
        eingeblendet - derselbe Weg, den MiSTers eigenes OSD benutzt.

        EHRLICH DAZU: auf dem Geraet, an dem dieser Fehler gemeldet
        wurde, ging der normale Weg weiterhin - das Frontend war ja
        sichtbar. Dieser Rueckfall ist also KEINE Reparatur des dort
        beobachteten Fehlers, sondern Vorsorge fuer die Geraete, auf
        denen das Einblenden hart scheitert. Er kostet nichts, solange
        der erste Versuch klappt, und auf dem alten Kernel wird er nie
        betreten.

        Unsere Zeichenweise passt ohnehin schon dazu: gezeichnet wird
        in self.buf (normaler Arbeitsspeicher), und flip() kopiert das
        Ergebnis in einem Rutsch hinueber. Genau darauf musste Degauss
        bei physischer Einblendung erst umstellen - Schreibzugriffe
        direkt in nicht gepufferten Gerätespeicher sind langsam."""
        # refresh_geometry() ruft _map() ein zweites Mal (nach einem
        # Aufloesungswechsel). Einen alten /dev/mem-Zeiger hier
        # schliessen - sonst bliebe er bei jedem Wechsel liegen.
        alt = getattr(self, "_mem_fd", None)
        if alt is not None:
            try:
                os.close(alt)
            except OSError:
                pass
        self._mem_fd = None
        try:
            self.mm = mmap.mmap(self.fd, self.size, mmap.MAP_SHARED,
                                mmap.PROT_READ | mmap.PROT_WRITE)
        except (OSError, ValueError) as e:
            LOG("Framebuffer: mmap auf %s schlug fehl (%s) - versuche "
                "den Weg ueber /dev/mem" % (self.fbdev, e))
            self.mm = self._map_ueber_dev_mem()
        self.buf = bytearray(self.size)
        self._haeppchen_einrichten()
        self._rueckleser_einrichten()
        self._waechter_einrichten()

    def _haeppchen_einrichten(self):
        """Den haeppchenweisen Flip vorbereiten - siehe
        _flip_haeppchenweise().

        EINMAL beim Oeffnen, nicht bei jedem Bild: der Schalter aendert
        sich zur Laufzeit nicht, und die beiden memoryview-Objekte
        haetten pro Bild sonst nichts zu tun, als erzeugt und wieder
        weggeworfen zu werden.

        Der Schalter wird hier direkt gelesen und NICHT ueber
        fe.settings geholt: dieses Modul kommt bewusst ohne
        Abhaengigkeit zum Einstellungsmodul aus (der Framebuffer muss
        auch dann aufgehen, wenn oben etwas fehlt). Die Umgebungs-
        variable steht daneben, damit sich zwei Laeufe vergleichen
        lassen, ohne eine Datei anzulegen."""
        self.haeppchen = 1
        self.haeppchen_pause = 0.0
        self._mv_mm = self._mv_buf = None
        wert = os.environ.get("DRAGEND_FLIP_HAEPPCHEN")
        if wert is None:
            try:
                with open("/media/fat/frontend/flip_haeppchen") as f:
                    wert = f.read().strip() or "16"
            except OSError:
                return
        wert = (wert or "").strip()
        if not wert or wert in ("0", "1", "aus", "off"):
            return
        # "16" oder "16:200" - Haeppchen, und wieviele Mikrosekunden
        # dazwischen gewartet wird.
        teile = wert.split(":")
        try:
            n = int(teile[0])
        except ValueError:
            n = 16
        us = 0
        if len(teile) > 1:
            try:
                us = int(teile[1])
            except ValueError:
                us = 0
        # Obergrenze mit Ansage: bei sehr vielen Haeppchen misst man
        # vor allem den eigenen Mehraufwand.
        self.haeppchen = max(2, min(n, 256))
        self.haeppchen_pause = max(0.0, min(us, 5000)) / 1000000.0
        try:
            self._mv_mm = memoryview(self.mm)
            self._mv_buf = memoryview(self.buf)
        except TypeError as e:
            LOG("Flip-Haeppchen: memoryview geht hier nicht (%s) - "
                "bleibe beim Flip in einem Zug" % e)
            self.haeppchen = 1
            return
        LOG("Flip-Haeppchen: %d Stuecke, %.0f us Pause dazwischen"
            % (self.haeppchen, self.haeppchen_pause * 1000000))

    def _rueckleser_einrichten(self):
        """Den Rueckleser vorbereiten - siehe _rueckleser_pruefen().

        MESSGEGENSTAND (Build 182), standardmaessig AUS. Geschaltet
        ueber DRAGEND_FLIP_RUECKLESER oder die Datei
        /media/fat/frontend/flip_rueckleser; der Wert ist die Anzahl
        der Proben-Zeilen (leer = 8, Grenzen 1 bis 64).

        Wie beim Haeppchen-Schalter wird hier direkt gelesen und nicht
        ueber fe.settings: dieses Modul kommt ohne Abhaengigkeit nach
        oben aus."""
        self.rueckleser = 0
        self._rueck_offsets = ()
        self._rueck_proben = None
        self._rueck_treffer = 0
        self._rueck_bilder = 0
        self._rueck_letzte_meldung = 0.0
        self._rueck_letzte_bilanz = time.monotonic()
        self._rueck_start = time.monotonic()
        wert = os.environ.get("DRAGEND_FLIP_RUECKLESER")
        if wert is None:
            try:
                with open("/media/fat/frontend/flip_rueckleser") as f:
                    wert = f.read().strip() or "8"
            except OSError:
                return
        wert = (wert or "").strip()
        if not wert or wert in ("0", "aus", "off"):
            return
        try:
            n = int(wert)
        except ValueError:
            n = 8
        n = max(1, min(n, 64))
        # DIE PROBEN LIEGEN NICHT NUR GLEICHMAESSIG (Build 189).
        #
        # Vorher waren es schlicht n gleich verteilte Zeilen - bei acht
        # Proben also 0, 135, 270, 405 ... Genau dazwischen liegt aber
        # der Bereich, in dem fremde Ausgabe auf diesem Geraet
        # nachweislich auftaucht: der Textcursor der Konsole sitzt in
        # den Zeilen 32 bis 47 (gemessen mit fb_wacht --wache, 116
        # Treffer in 30 Sekunden), und der Login-Gruss steht in
        # denselben obersten Zeilen.
        #
        # Der Rueckleser war damit blind fuer genau das, wofuer man ihn
        # am dringendsten braucht. Deshalb liegt jetzt ein Viertel der
        # Proben dicht im oberen Textbereich, der Rest wie bisher
        # gleichmaessig ueber das Bild - ein Vollbild-Ereignis faellt
        # so weiterhin auf, ein Fleck oben aber eben auch.
        # Verteilt ueber die obersten TEXTHOEHE Zeilen, nicht in den
        # ersten paar: der Cursor sass bei 32-47, und eine Probe bei
        # Zeile 0 und 8 haette ihn wieder verfehlt. Genau dieser Fehler
        # war beim ersten Anlauf noch drin.
        TEXTHOEHE = 64
        dicht = max(1, n // 4)
        abstand = max(1, TEXTHOEHE // dicht)
        oben = [z for z in range(0, min(self.height, TEXTHOEHE), abstand)]
        schritt = max(1, self.height // max(1, n - len(oben)))
        gleich = [z for z in range(0, self.height, schritt)]
        zusammen = sorted(set(oben + gleich))
        self._rueck_offsets = tuple(zusammen[:n])
        self._rueck_proben = [None] * len(self._rueck_offsets)
        self.rueckleser = n
        LOG("Rueckleser: %d Proben-Zeilen (%s) - es wird nach jedem Bild "
            "geprueft, ob unser Inhalt noch im Bildspeicher steht"
            % (len(self._rueck_offsets),
               ",".join(str(z) for z in self._rueck_offsets[:8])))

    def _rueckleser_pruefen(self):
        """Nachsehen, ob im Bildspeicher noch steht, was wir zuletzt
        hineingeschrieben haben.

        WOZU (Build 182). Beim Zucken auf 1080p sind vier Erklaerungen
        durchgemessen und tot: Eingabe-Leck, uebersprungenes Vsync,
        Speicherdurchsatz (Build 181: dreifach entzerrter Flip aendert
        nichts) und der Cover-Weg (es zuckt auch ohne ein einziges
        Cover). Uebrig bleiben genau zwei, die einander ausschliessen:

          A) Jemand SCHREIBT in den Bildspeicher hinein.
          B) Niemand schreibt, die Anzeige-Ebene wird WEGGESCHALTET.

        fb_wacht.py entscheidet das ohne Frontend - aber eben ohne
        Frontend, und MiSTer verhaelt sich anders, wenn niemand sonst
        zeichnet. Der Rueckleser stellt dieselbe Frage IM LAUFENDEN
        BETRIEB: er merkt sich beim Schreiben ein paar Zeilen und
        vergleicht sie beim naechsten Bild mit dem, was dort jetzt
        steht.

          Abweichung -> A, mit Zeitpunkt und Zeilennummern.
          Nie eine Abweichung, waehrend es sichtbar zuckt -> B.

        Warum nur Proben und nicht alles: gelesen wird aus
        ungepuffertem Speicher. Acht Zeilen sind 61 KB je Bild und
        damit bezahlbar; 7,9 MB waeren es nicht, und die Messung
        wuerde vor allem sich selbst messen."""
        proben = self._rueck_proben
        if not proben:
            return
        zl = self.stride
        kaputt = []
        for i, z in enumerate(self._rueck_offsets):
            soll = proben[i]
            if soll is None:
                continue
            a = z * zl
            if self.mm[a:a + zl] != soll:
                kaputt.append(z)
        self._rueck_bilder += 1
        if not kaputt:
            self._rueckleser_bilanz()
            return
        self._rueck_treffer += 1
        jetzt = time.monotonic()
        # Hoechstens eine Zeile je Sekunde: ein Dauerfeuer im Log waere
        # unbrauchbar, und die Gesamtzahl steht ja daneben.
        if jetzt - self._rueck_letzte_meldung < 1.0:
            return
        self._rueck_letzte_meldung = jetzt
        LOG("RUECKLESER: nach %.1f s steht in %d von %d Proben-Zeilen "
            "fremder Inhalt (Zeilen %s) - %d Treffer bei %d Bildern"
            % (jetzt - self._rueck_start, len(kaputt),
               len(self._rueck_offsets),
               ",".join(str(z) for z in kaputt[:8]),
               self._rueck_treffer, self._rueck_bilder))

    def _rueckleser_bilanz(self):
        """Alle 30 Sekunden eine Zeile ins Log, auch wenn nichts war.

        NEU (Build 183), und der Grund ist ein Fehler in Build 182:
        dort schrieb der Rueckleser nur bei einem TREFFER. Bleibt er
        stumm, weiss niemand, ob er nichts gefunden hat oder ob er gar
        nicht gelaufen ist - und aus 'kein Eintrag im Log' laesst sich
        dann beides lesen. Genau das ist bei der ersten Messung
        passiert: ein einzelner Treffer beim Start, danach Stille, und
        die Stille war nicht auswertbar.

        Ein Messgegenstand, der nur bei Erfolg redet, kann eine
        Vermutung nur bestaetigen und nie widerlegen. Mit dieser Zeile
        wird aus dem Schweigen eine Messung: so und so viele Bilder
        geprueft, so und so viele Treffer."""
        jetzt = time.monotonic()
        if jetzt - self._rueck_letzte_bilanz < 30.0:
            return
        self._rueck_letzte_bilanz = jetzt
        LOG("RUECKLESER-BILANZ: %.0f s, %d Bilder geprueft, %d Treffer"
            % (jetzt - self._rueck_start, self._rueck_bilder,
               self._rueck_treffer))

    def _waechter_einrichten(self):
        """Den Bildwaechter vorbereiten - siehe _waechter_pruefen().

        Standardmaessig AN, abschaltbar ueber DRAGEND_BILDWAECHTER=0
        oder die Datei /media/fat/frontend/bildwaechter_aus. Wie beim
        Rueckleser wird hier direkt gelesen und nicht ueber fe.settings:
        dieses Modul kommt ohne Abhaengigkeit nach oben aus.

        Die Probenpunkte liegen bewusst so:

          - ZWEI in den obersten Zeilen (16 und 40). Dort landet der
            Login-Prompt (frontend_boot.sh setzt den Cursor ganz am
            Anfang auf Position 1), dort ist also im Ernstfall heller
            Text auf dunklem Grund - der deutlichste Unterschied, den
            es gibt.
          - SECHS ueber die restliche Bildhoehe verteilt, jeder in einer
            anderen Bildspalte. Ein Wischen faerbt praktisch jeden
            Bildpunkt um; die Streuung ist dagegen versichert, dass
            eine einzelne Probe zufaellig auf eine Stelle faellt, die
            vorher und nachher gleich aussieht."""
        self._waechter_an = False
        self._waechter_offsets = ()
        self._waechter_soll = None
        self._waechter_letzte = 0.0
        self._waechter_repariert = 0
        self._waechter_meldung = 0.0
        wert = os.environ.get("DRAGEND_BILDWAECHTER")
        if wert is None:
            if os.path.exists("/media/fat/frontend/bildwaechter_aus"):
                return
            n = self.WAECHTER_PUNKTE
        else:
            wert = (wert or "").strip()
            if wert in ("0", "aus", "off"):
                return
            try:
                n = int(wert)
            except ValueError:
                n = self.WAECHTER_PUNKTE
        n = max(2, min(n, 64))
        if self.height <= 0 or self.width <= 0:
            return
        # GEAENDERT (Build 209): ganze ZEILEN statt einzelner Punkte.
        # Siehe den Kommentarblock bei _waechter_pruefen() - acht Punkte
        # finden ein weggeschaltetes Bild sofort, einen
        # hineingeschriebenen Login-Gruss praktisch nie.
        zeilen = []
        # Dicht im oberen Bereich: dort schreibt der Login-Prozess
        # (frontend_boot.sh setzt den Cursor ganz am Anfang auf
        # Position 1). Alle ZEILEN_OBEN_ABSTAND Bildzeilen eine Probe -
        # eine Textzeile der Konsole ist 16 Bildpunkte hoch, ein
        # Abstand von 8 kann sie also nicht ueberspringen.
        y = 0
        while y < min(self.height, self.WAECHTER_OBEN_BIS):
            zeilen.append(y)
            y += self.WAECHTER_OBEN_ABSTAND
        # Und der Rest gestreut ueber die ganze Hoehe - das ist der
        # Teil, der das WEGGESCHALTETE Bild findet (Build 198).
        rest = max(1, n)
        for i in range(rest):
            zeilen.append((self.height * (2 * i + 1)) // (2 * rest))
        # Doppelte entfernen, Reihenfolge behalten, und keine Zeile, die
        # ueber den Bildspeicher hinausragt.
        gesehen = set()
        offsets = []
        zeile_bytes = self.width * 4
        grenze = self.height * self.stride
        for z in zeilen:
            z = max(0, min(self.height - 1, z))
            if z in gesehen:
                continue
            off = z * self.stride
            if off + zeile_bytes > grenze:
                continue
            gesehen.add(z)
            offsets.append(off)
        if not offsets:
            return
        self._waechter_offsets = tuple(offsets)
        # Build 446: dieselben Zeilen aufsteigend, mit ihrer Nummer
        self._waechter_sortiert = sorted(
            (off // self.stride, i) for i, off in enumerate(offsets))
        self._waechter_zeilen = [z for z, _i in self._waechter_sortiert]
        self._waechter_zeile_bytes = zeile_bytes
        self._waechter_soll = bytearray(len(offsets) * zeile_bytes)
        self._waechter_gueltig = [False] * len(offsets)
        self._waechter_zeiger = 0
        self._waechter_an = True

    def _waechter_merken(self, y0=0, y1=None):
        """Was wir gerade geschrieben haben, als Sollwert festhalten.

        Genau wie beim Rueckleser: verglichen wird spaeter gegen DAS
        ZULETZT GESCHRIEBENE, nicht gegen den aktuellen Puffer. Das ist
        der ganze Trick, und er macht Fehlalarme unmoeglich. Der Puffer
        laeuft dem Schirm naemlich voellig legitim voraus - mehrere
        Zeichenpfade malen erst alles in den Puffer und flippen dann
        Band fuer Band. Wer gegen den Puffer vergleicht, meldet dieses
        normale Vorauslaufen als Fremdschreiben; wer gegen das zuletzt
        Geschriebene vergleicht, kann nur echte Fremdschreiber finden,
        denn zwischen zwei Flips schreibt NIEMAND SONST in mm."""
        soll = self._waechter_soll
        if not soll:
            return
        if y1 is None:
            y1 = self.height
        a0 = y0 * self.stride
        a1 = y1 * self.stride
        zb = self._waechter_zeile_bytes
        buf = self.buf
        gueltig = self._waechter_gueltig
        # EINE Zuweisung je Probe, und die ist ein memcpy - der
        # Python-Rahmen faellt je Probe an, nicht je Byte. Genau daran
        # ist der Versuch gescheitert, das nach C zu holen; die Messung
        # steht in c/dragend.c.
        # MIT MASKE IST DER SCHIRM NICHT MEHR DER PUFFER (Build 226).
        # Beide Waechter vergleichen byteweise gegen diese Proben - und
        # auf dem Schirm steht Puffer MAL Maske. Gemerkt wird deshalb,
        # was tatsaechlich dort steht, sonst meldete der Waechter bei
        # eingeschalteter Maske in jedem Bild "das ist nicht mehr unser
        # Bild" und kopierte alles neu.
        #
        # Das Lesen aus dem Bildspeicher kostet etwa das Doppelte des
        # Puffers (Abschnitt F) - das faellt nur an, wenn eine Maske
        # laeuft, und nur beim Auffrischen der Proben, nicht je Schritt.
        quelle = self.mm if self.maske is not None else buf
        for i, off in enumerate(self._waechter_offsets):
            if off < a0 or off + zb > a1:
                continue
            soll[i * zb:(i + 1) * zb] = quelle[off:off + zb]
            gueltig[i] = True

    def _waechter_merken_viele(self, stuecke):
        """Wie _waechter_merken() fuer jedes Rechteck - nur in einem Gang.

        Build 446: der Schnee bringt rund 110 kleine Rechtecke je Bild,
        und _waechter_merken() ging fuer JEDES alle Probenzeilen durch.
        Gemessen waren das zwei Drittel des ganzen Flips. Hier wird nur
        gesucht, welche Probenzeilen getroffen sind, und jede einmal
        aufgefrischt."""
        soll = self._waechter_soll
        if not soll:
            return
        zeilen = self._waechter_zeilen
        anz = len(zeilen)
        treffer = set()
        for (_x, y, _w, h) in stuecke:
            k = bisect_left(zeilen, y)
            while k < anz and zeilen[k] < y + h:
                treffer.add(k)
                k += 1
        if not treffer:
            return
        zb = self._waechter_zeile_bytes
        # Mit Maske steht auf dem Schirm Puffer MAL Maske, siehe oben.
        quelle = self.mm if self.maske is not None else self.buf
        for k in treffer:
            i = self._waechter_sortiert[k][1]
            off = self._waechter_offsets[i]
            soll[i * zb:(i + 1) * zb] = quelle[off:off + zb]
            self._waechter_gueltig[i] = True

    def _waechter_pruefen(self):
        """Steht auf dem Schirm noch unser Bild?

        DER FUND, DER DAZU GEFUEHRT HAT (Build 198). Der Nutzer meldete
        nach Build 196, dass beim gehaltenen Scrollen wieder der
        Login-Gruss aufblitzt. Der Rueckleser hat gesagt, was los ist:

            RUECKLESER: nach 26.9 s steht in 15 von 15 Proben-Zeilen
            fremder Inhalt (Zeilen 0,16,32,48,90,180,270,360)
            - 2 Treffer bei 109 Bildern

        FUENFZEHN VON FUENFZEHN. Das ist kein Text, den jemand oben
        hineinschreibt - das ist das ganze Bild, das nicht mehr unseres
        ist. Selten (rund einmal je hundert Bilder), aber vollstaendig.
        Dazu passt, was im dmesg des Nutzers steht: MiSTer richtet den
        Bildspeicher im Betrieb mehrfach neu ein ("MiSTer_fb:
        width = 1920, height = 1080" bei Sekunde 3, 41, 48, 51). Dabei
        ist unser Bild weg, und weil bei ihm fb_terminal=1 steht, ist
        die Linux-Konsole die Ebene darunter - deshalb erscheint
        ausgerechnet der Login-Gruss.

        WARUM ES ERST MIT BUILD 196 AUFFIEL, und das ist die eigentliche
        Lehre: vorher kopierte jeder Scrollschritt 804 von 1080
        Bildzeilen, ein Wischen war also binnen 80 ms zu drei Vierteln
        uebermalt und fiel nicht auf. Seit Build 196 sind es 120 Zeilen,
        und der Rest bleibt stehen, solange die Taste gehalten wird.
        Der Fehler ist damit AELTER als Build 196 - der hat nur
        aufgehoert, ihn zufaellig zu verdecken, und 85 ms je Schritt war
        der unfreiwillige Preis dafuer.

        Zu reparieren ist nichts: unser Puffer ist unversehrt. Es muss
        nur einmal alles kopiert werden.

        GEAENDERT (Build 209): ganze ZEILEN statt einzelner Punkte, und
        der Vergleich in C.

        WARUM. Der Nutzer hat ueber mehrere Builds dasselbe gemeldet:
        "login prompt ploppt immer noch kurz zwischendurch auf". Der
        Waechter hat das nie gefunden, und der Grund ist einfache
        Wahrscheinlichkeit: acht EINZELNE Bildpunkte. Dass einer davon
        genau auf einem Buchstaben des Grusses liegt, ist praktisch
        ausgeschlossen - deshalb fand er nur den Fall, in dem das GANZE
        Bild weg war (dort 15 von 15 Proben).

        Ganze Zeilen finden beides. Ich hatte sie fuer zu teuer
        gehalten und erst nach C geholt - die Messung hat das
        widerlegt, Python ist dort sogar minimal schneller (ein
        Schnittvergleich auf einem bytearray IST ein memcmp, der
        Python-Rahmen faellt je PROBE an, nicht je Byte). Die Zahlen
        und der ganze Irrweg stehen in c/dragend.c; hier steht
        deshalb EINE Fassung, ohne Rueckfall und ohne zwei Wege, die
        auseinanderlaufen koennen.

        UND DANN HAT MICH DAS GERAET KORRIGIERT (Build 210). Im
        Profillauf des Nutzers stand:

            2   0.004   0.002   0.004   0.002
            fe/framebuffer.py:843(_waechter_pruefen)

        ZWEI MILLISEKUNDEN je Blick, zweimal je Scrollschritt - von 46
        ms Gesamtdauer. Auf meinem Rechner waren es 0,013 ms, und der
        Unterschied ist der ganze Punkt: dort ist mm ein bytearray im
        normalen Arbeitsspeicher, hier ist es der BILDSPEICHER. Aus dem
        zu lesen ist ungecacht und langsam - 150 kB kosten dort so viel
        wie 12 MB im RAM. Meine Messung war richtig und die
        Schlussfolgerung fuer das Geraet trotzdem falsch, weil ich das
        falsche Stueck Speicher gemessen habe.

        ABHILFE, ohne die Erkennung aufzugeben: je Blick wird nur ein
        TEIL der Proben angesehen, im Ringverfahren (siehe
        WAECHTER_PRO_BLICK). Bei 20 Proben und 4 je Blick ist jede
        Probe nach fuenf Blicken einmal dran - beim Scrollen also
        mehrmals je Sekunde, und der Login-Gruss steht ja, bis ihn
        jemand wegwischt. Aus 150 kB je Blick werden 30 kB, aus
        gemessenen 2 ms rund 0,4 ms.

        Damit das nicht wieder auf meinem Rechner "nachgemessen" wird,
        misst es jetzt der Bench auf dem Geraet - Abschnitt F.

        Die Proben liegen bis Zeile WAECHTER_OBEN_BIS alle
        WAECHTER_OBEN_ABSTAND Bildzeilen - eng genug, dass keine
        Textzeile der Konsole hindurchpasst - und darunter gestreut
        ueber die ganze Hoehe."""
        soll = self._waechter_soll
        if not soll:
            return False
        zb = self._waechter_zeile_bytes
        mm = self.mm
        gueltig = self._waechter_gueltig
        offsets = self._waechter_offsets
        anz = len(offsets)
        wieviele = min(self.WAECHTER_PRO_BLICK, anz)
        start = self._waechter_zeiger % anz
        self._waechter_zeiger = (start + wieviele) % anz
        for k in range(wieviele):
            i = (start + k) % anz
            # Die Marke ist die Antwort auf "dort haben wir noch nie
            # geschrieben" - so eine Probe darf nichts melden.
            if not gueltig[i]:
                continue
            off = offsets[i]
            if mm[off:off + zb] != soll[i * zb:(i + 1) * zb]:
                return True
        return False

    def _rueckleser_merken(self, y0=0, y1=None):
        """Die Proben der gerade geschriebenen Zeilen auffrischen.

        Muss nach JEDEM Schreiben geschehen, auch nach flip_rows() -
        sonst meldete der Rueckleser die Laufschrift als fremden
        Inhalt, und das waere ein Fehlalarm, der wie ein Befund
        aussieht."""
        proben = self._rueck_proben
        if proben is None:
            return
        if y1 is None:
            y1 = self.height
        zl = self.stride
        # Siehe _waechter_merken(): mit Maske steht auf dem Schirm
        # Puffer MAL Maske, und genau das muss die Probe sein.
        quelle = self.mm if self.maske is not None else self.buf
        for i, z in enumerate(self._rueck_offsets):
            if y0 <= z < y1:
                a = z * zl
                proben[i] = bytes(quelle[a:a + zl])

    def _map_ueber_dev_mem(self):
        """Die physische Adresse des Bildspeichers direkt einblenden.

        Die Adresse kommt aus FBIOGET_FSCREENINFO (smem_start), also
        vom Treiber selbst - nicht geraten und nicht fest verdrahtet.

        Ist sie nicht seitenausgerichtet, wird hier ABGEBROCHEN statt
        mit einem Versatz weiterzumachen: der gesamte Zeichenweg
        rechnet damit, dass Bildpunkt (0,0) bei Index 0 liegt. Ein
        stillschweigender Versatz waere ein um ein paar Bytes
        verschobenes Bild - der unangenehmste Fehler von allen, weil
        er aussieht wie ein Grafikproblem und keines ist."""
        fix = bytearray(160)
        try:
            fcntl.ioctl(self.fd, FBIOGET_FSCREENINFO, fix, True)
        except OSError as e:
            raise OSError("weder mmap noch FBIOGET_FSCREENINFO "
                          "funktionieren (%s)" % e)
        # fb_fix_screeninfo: char id[16]; unsigned long smem_start;
        # __u32 smem_len; ... - auf 32-Bit-ARM ist unsigned long
        # vier Bytes gross.
        smem_start, smem_len = struct.unpack_from("<II", fix, 16)
        LOG("Framebuffer: Treiber meldet smem_start=0x%08X, smem_len=%d "
            "(gebraucht: %d)" % (smem_start, smem_len, self.size))
        if not smem_start:
            raise OSError("der Treiber meldet keine physische Adresse - "
                          "der Rueckfall ueber /dev/mem ist nicht moeglich")
        if smem_len and smem_len < self.size:
            raise OSError("der Treiber meldet nur %d Bytes, gebraucht "
                          "werden %d" % (smem_len, self.size))
        if smem_start % mmap.PAGESIZE:
            raise OSError("smem_start 0x%08X ist nicht seitenausgerichtet "
                          "- abgebrochen, bevor ein verschobenes Bild "
                          "entsteht" % smem_start)
        self._mem_fd = os.open("/dev/mem", os.O_RDWR | os.O_SYNC)
        try:
            mm = mmap.mmap(self._mem_fd, self.size, mmap.MAP_SHARED,
                           mmap.PROT_READ | mmap.PROT_WRITE,
                           offset=smem_start)
        except (OSError, ValueError):
            os.close(self._mem_fd)
            self._mem_fd = None
            raise
        LOG("Framebuffer: ueber /dev/mem eingeblendet - das Geraet laeuft "
            "auf einem Kernel, dessen fb-Treiber kein eigenes mmap mehr "
            "anbietet (Linux-Update vom 07.09.2026)")
        return mm

    def refresh_geometry(self):
        """Nach Rueckkehr aus einem Core neu einlesen - die Aufloesung
        kann sich geaendert haben (z.B. anderer Videomodus)."""
        old = (self.width, self.height, self.stride)
        self._read_geometry()
        if (self.width, self.height, self.stride) != old:
            try:
                self.mm.close()
            except Exception:
                pass
            self._map()
            self._rowcache.clear()

    @staticmethod
    def _vignette_row_variants(rgb, width, stride, levels=12, strength=0.30):
        """Vorberechnet `levels` unterschiedlich dunkle Varianten einer
        vollen Bildzeile in EINER Farbe - Grundlage fuer eine schnelle,
        zeilenbasierte Vignette (siehe clear()). NUR fuer Flaechen mit
        einer einzelnen Fuellfarbe geeignet (kein Bild), da eine ganze
        Zeile hier IMMER dieselbe Farbe hat - genau das macht die
        Kopie so billig (eine Slice-Zuweisung pro Zeile statt Pixel
        fuer Pixel).

        WICHTIG (Performance-Grund): eine echte, pixelgenaue radiale
        Vignette (mit Verlauf auch in X-Richtung, wie bei einem Foto)
        wurde direkt gemessen - ueber 1 Sekunde fuer eine einzelne
        1080p-Flaeche, selbst nur EINMALIG berechnet - das haette bei
        jedem Wechsel der Hintergrundfarbe (Themenwechsel) zu
        spuerbaren Haengern gefuehrt, nicht vertretbar. Diese Zeilen-Variante ist rein vertikal
        (oben/unten dunkler, kein staerkerer Effekt in den Ecken) -
        optisch ein etwas einfacherer, aber immer noch deutlich
        hochwertiger wirkender Verlauf, dafuer um Groessenordnungen
        schneller (siehe _apply_vignette_rows())."""
        pad = b"\x00" * (stride - width * 4)
        r, g, b = rgb
        out = []
        for lvl in range(levels):
            f = 1.0 - strength * (lvl / max(1, levels - 1))
            drgb = (int(r * f), int(g * f), int(b * f))
            out.append(Framebuffer.px(drgb) * width + pad)
        return out

    @staticmethod
    def _apply_vignette_rows(out, height, stride, row_variants):
        """Setzt out (bytearray, bereits mit vollem Puffer-Speicher
        allokiert) zeilenweise aus den vorberechneten, unterschiedlich
        dunklen Varianten zusammen - Mitte hell, Rand oben/unten
        dunkler. Aufeinanderfolgende Zeilen mit derselben (quantisierten)
        Helligkeitsstufe werden zu einem Block zusammengefasst und per
        EINER Bytes-Multiplikation (variante * anzahl) statt einzelner
        Zeilen-Kopien geschrieben - deutlich weniger Einzeloperationen."""
        levels = len(row_variants)
        cy = height / 2.0

        def stufe(zeile):
            d_ = abs(zeile - cy) / cy if cy else 0.0
            return min(levels - 1, int(d_ * d_ * (levels - 1)))

        y = 0
        while y < height:
            lvl = stufe(y)
            run_start = y
            y += 1
            while y < height:
                if stufe(y) != lvl:
                    break
                y += 1
            run_len = y - run_start
            off = run_start * stride
            block = row_variants[lvl] * run_len
            out[off:off + len(block)] = block

    @staticmethod
    def _scale_brightness(pix, factor):
        """Skaliert die Helligkeit eines kompletten BGRA-Pixelpuffers
        (siehe blit()) um factor (0.0-1.0+) - per bytes.translate() mit
        vorberechneter 256-Werte-Tabelle, deutlich schneller als eine
        Python-Schleife pro Byte. Der Alpha-Kanal wird zwar mit
        skaliert (translate() kennt keine Kanaele, wirkt gleichmaessig
        auf JEDES Byte), das ist aber unschaedlich: blit() kopiert
        Pixel direkt ohne Alpha-Blending, der Alpha-Wert wird beim
        Zeichnen also nie ausgewertet. Fuer den Logo-Flacker-Effekt
        beim Start (siehe _draw_dragend_logo_boot()) - dieselbe
        Wirkung wie das bisherige dunkel/mittel/voll beim generischen
        D-Pad-Symbol, nur auf ein echtes Bild statt auf einfache
        Rechtecke angewendet."""
        factor = max(0.0, min(1.0, factor))
        lut = bytes(min(255, int(i * factor)) for i in range(256))
        return pix.translate(lut)

    @staticmethod
    def px(rgb):
        r, g, b = rgb
        return bytes((b, g, r, 0))

    @staticmethod
    def _darken(rgb, factor=0.82):
        r, g, b = rgb
        return (int(r*factor), int(g*factor), int(b*factor))

    # DAS EIGENE HINTERGRUNDBILD (Build 235).
    #
    # Eine fertige Vollbildvorlage - oder None fuer die einfarbige
    # Flaeche mit Vignette, wie bisher.
    #
    # WARUM DAS NICHTS KOSTET: clear() kopiert SCHON HEUTE einen
    # Vollbildpuffer. Die einfarbige Flaeche ist naemlich gar nicht
    # einfarbig - sie traegt die Vignette, und deshalb liegt im
    # _rowcache bereits ein fertiges Bild in Bildschirmgroesse. Was in
    # diesem Puffer steht, ist dem Kopieren egal. Nachgemessen:
    # 0,680 ms mit Farbvorlage, 0,667 ms mit Bildvorlage.
    #
    # Dasselbe gilt fuer _restore_row_bg() und _bg_fill(), die beim
    # Scrollen Zeilen aus derselben Vorlage holen - sie finden sie
    # ueber bg_key() und merken von alledem nichts.
    hintergrund = None
    # Build 499: die Farbe der Karten (C_PANEL). Liegt ein eigenes Bild
    # dahinter, sind Flaechen in genau dieser Farbe durchsichtig und die
    # Schrift steht ohne Kasten, siehe fe/glas.py. None: wie vorher.
    glas_panel = None
    # Geht in bg_key() ein, damit ein Wechsel die alte Vorlage nicht
    # weiterbenutzt. Ohne das zeigte das Bild nach dem Umschalten
    # weiterhin den alten Hintergrund, und zwar still.
    hintergrund_kennung = None

    def hintergrund_setzen(self, vorlage, kennung=None):
        """Die Vollbildvorlage wechseln (oder None fuer einfarbig).

        Rueckgabe True, wenn sich etwas geaendert hat."""
        if vorlage is not None and len(vorlage) != self.stride * self.height:
            # Eine Vorlage mit falscher Groesse wuerde das ganze Bild
            # verschieben (buf[:] = bg). Lieber einfarbig.
            vorlage = None
            kennung = None
        if (vorlage is None) == (self.hintergrund is None) \
                and kennung == self.hintergrund_kennung:
            return False
        self.hintergrund = vorlage
        self.hintergrund_kennung = kennung
        # Die alten Vorlagen sind damit hinfaellig - sie haengen am
        # alten Schluessel und wuerden sonst nur Speicher halten.
        self._rowcache.clear()
        return True

    def bg_key(self, rgb):
        """Schluessel des zwischengespeicherten Hintergrundmusters.

        Bewusst EINE Stelle, an der dieser Schluessel gebildet wird. Er
        stand vorher an drei Stellen von Hand ausgeschrieben (hier, in
        _restore_row_bg() und in _bg_fill()) - waechst der Schluessel um
        einen Bestandteil, greifen die anderen sonst still daneben und
        fuellen einfarbig statt mit Vignette.

        Build 235: das Hintergrundbild gehoert dazu. Ohne es zeigten
        _restore_row_bg() und _bg_fill() nach einem Wechsel weiter den
        alten Hintergrund - genau der Fehler, vor dem der Absatz
        darueber warnt."""
        return ("bg", rgb, self.width, self.height, self.hintergrund_kennung)

    def clear(self, rgb):
        key = self.bg_key(rgb)
        bg = self._rowcache.get(key)
        if bg is None:
            if self.hintergrund is not None:
                # Das eigene Bild ist die Vorlage. Es liegt fertig da -
                # abgedunkelt und zugeschnitten wurde EINMAL beim Laden
                # (siehe fe/hintergrund.py), nicht hier.
                bg = self.hintergrund
            elif VIGNETTE_ENABLED:
                # Build 491: auf hellem Grund ohne - dort stand die Schrift
                # sonst sichtbar in Kaestchen der reinen Farbe.
                variants = self._vignette_row_variants(
                    rgb, self.width, self.stride,
                    strength=0.0 if sum(rgb) > 384 else 0.30)
                bg = bytearray(self.stride * self.height)
                self._apply_vignette_rows(bg, self.height, self.stride, variants)
            else:
                row = self.px(rgb) * self.width
                pad = b"\x00" * (self.stride - self.width * 4)
                bg = (row + pad) * self.height
            self._rowcache[key] = bg
        if (self.auftrag_ausfuehrer is not None
                and self.rechteck_kopierer is not None
                and self.adresse_von(bg) is not None):
            # Build 445: was noch aussteht, waere gleich zugedeckt.
            if self._auftrag_faden == threading.get_ident():
                self._auftraege = self._auftrag_halt = None
            self.sammle_kopie(bg, ((0, 0, self.stride // 4, self.height),))
        else:
            self.buf[:] = bg
        self.mark_full_redraw()

    def blend_rect_fast(self, x, y, w, h, base_bg, color, alpha):
        """Eine Flaeche ueberblenden - mit vorgemischter FESTER Farbe statt
        echter Pixel-fuer-Pixel-Mischung - fuer FLAECHEN (z.B. den
        Boxart-Schatten). Der Trick: die
        Zielfarbe wird EINMAL berechnet statt pro Pixel, dann ueber
        das gecachte rect() gezeichnet. Wichtig bei groesseren
        Flaechen (z.B. schattenbreite = Cover-Breite) - echtes
        Pixel-Blending kostete hier auf HDMI bei einem Boxart-Schatten
        gemessen ueber 60% der gesamten Zeichenzeit einer Navigation
        (per cProfile bestaetigt), obwohl der Schatten selbst klein
        wirkt. Nimmt an, dass der Untergrund etwa base_bg entspricht -
        bei aktivem Hintergrundbild kann die Farbe dadurch leicht
        abweichen, bewusster Kompromiss fuer Geschwindigkeit."""
        mixed = tuple(int(bg + (c - bg) * alpha)
                      for bg, c in zip(base_bg, color))
        self.rect(x, y, w, h, mixed)

    def rect(self, x, y, w, h, rgb, scanlines=False):
        """scanlines=True: jede 2. Zeile dezent abgedunkelt (Retro-Look) -
        nur fuer reine Hintergrundflaechen, nicht fuer Markierungsbalken."""
        x = max(0, x); y = max(0, y)
        w = min(w, self.width - x); h = min(h, self.height - y)
        if w <= 0 or h <= 0:
            return
        if self.hintergrund is not None and rgb == self.glas_panel:
            GLAS.karte(self, ((x, y, w, h),), True)
            return
        # ERST DER WEG NACH C, DANN DER ZEILENPUFFER - in dieser
        # Reihenfolge, und das ist Absicht (Build 220). Vorher stand der
        # Zwischenspeicher fuer die Musterzeile darueber, und der Weg
        # nach C baute sich eine Zeile, die er nie anfasst: bei der
        # Boxart-Karte 700 Punkte, also 2800 Byte je Aufruf fuer nichts.
        if self._nach_c(w, h, scanlines):
            try:
                if self._fuellen(
                        ((x, y, w, h, self._farbwert(self.px(rgb))),)):
                    return
            except Exception:                            # noqa: BLE001
                pass         # Meldung steht in fe/art.py, hier der Weg
        # WICHTIG (Bugfix): _rectcache cacht nach (Farbe, EXAKTER Breite)
        # - bei leicht wechselnden Breiten (z.B. je nach Cover-
        # Seitenverhaeltnis, Glow-Ring-Position, Info-Textlaenge) sammelt
        # sich ueber viele Navigationen hinweg eine WACHSENDE Zahl nie
        # wieder verwendeter Eintraege an, die nie geloescht wird -
        # aehnliches Muster wie der in v1.32 behobene Pulsier-Cache-Bug,
        # nur an anderer Stelle. Per Differenzmessung bestaetigt: das
        # macht sich als spuerbare, mit der Zeit zunehmende Verzoegerung
        # bemerkbar. Einfache, sichere Absicherung: Cache bei
        # Ueberschreiten einer Obergrenze komplett leeren, statt einzelne
        # Eintraege aufwendig zu verwalten (LRU o.ae.) - der haeufige
        # Fall (dieselbe Farbe/Breite ueber mehrere Bilder hinweg, z.B.
        # Equalizer-Balken, Zeilen-Markierungen) bleibt dadurch weiterhin
        # schnell. Eigener Cache (nicht _rowcache), damit das Leeren
        # nicht die selten wechselnden, teuren Hintergrundmuster von
        # clear() mitreisst.
        if len(self._rectcache) > ROWCACHE_MAX_ENTRIES:
            self._rectcache.clear()
        key = (rgb, w)
        row = self._rectcache.get(key)
        if row is None:
            row = self.px(rgb) * w
            self._rectcache[key] = row
        row_dark = None
        if scanlines:
            key2 = (rgb, w, "dark")
            row_dark = self._rectcache.get(key2)
            if row_dark is None:
                row_dark = self.px(self._darken(rgb)) * w
                self._rectcache[key2] = row_dark
        # PERFORMANCE (gemessen, HDMI 1920x1080): diese Schleife laeuft bei
        # grossen Flaechen mehrere hundert Mal pro Aufruf und war im
        # Profiling der teuerste Einzelposten eines Seitenaufbaus. Die
        # Arbeit pro Durchlauf war unnoetig hoch: zwei Attributzugriffe
        # (self.stride, self.buf), eine Multiplikation und - obwohl
        # scanlines fast immer False ist - bei JEDEM Durchlauf eine
        # Bedingung samt Modulo-Rechnung.
        #
        # Jetzt: Puffer und Schrittweite einmal in lokale Variablen
        # (in CPython deutlich billiger als Attributzugriffe), Offset
        # fortlaufend addiert statt neu berechnet, und der haeufige Fall
        # ohne Scanlines bekommt eine eigene, minimale Schleife. Der
        # Scanlines-Fall bleibt unveraendert. Gemessen: 0.427 -> 0.382 ms
        # fuer eine 700x800-Flaeche (-11%), bei bitgenau gleichem
        # Ergebnis - es werden dieselben Bytes an dieselben Stellen
        # geschrieben, nur mit weniger Rechnerei drumherum.
        buf = self.buf
        stride = self.stride
        need = w * 4
        off = y * stride + x * 4
        # NEU (Build 219): die Schleife nach C - siehe rechtecke_farben()
        # in c/dragend.c.
        #
        # WARUM GERADE HIER: Abschnitt J des Benchs weist rect(),
        # rect_rounded(), rect_rounded_schatten() und
        # karte_mit_schatten() seit Build 216 gemeinsam als "karten" aus,
        # und auf dem DE10-Nano war das der groesste benannte Posten
        # eines Scrollschritts: 47,0 ms in der Spieleliste (37 % des
        # Schritts), 35,2 in der Galerie, 28,7 auf der Hauptseite. Rund
        # 4,7 ms je Aufruf.
        #
        # UND WARUM DIESE EINE STELLE FAST ALLES DAVON ERWISCHT: die
        # abgerundeten Fassungen zeichnen nur ihre Eckenzeilen selbst
        # (zweimal radius Stueck, meist zwei Dutzend) und lassen den
        # ganzen Mittelteil von hier fuellen. Bei der Boxart-Karte sind
        # das 876 von 900 Zeilen. Die Eckenzeilen bleiben absichtlich in
        # Python: ihre Geometrie ist der heikle Teil, und sie kosten
        # nichts.
        #
        # scanlines bleibt ebenfalls in Python - dort wechselt die Farbe
        # je Zeile, und der Fall kommt nur bei reinen
        # Hintergrundflaechen vor.
        if scanlines:
            for yy in range(y, y + h):
                buf[off:off + need] = row_dark if (yy % 2) else row
                off += stride
        else:
            for _ in range(h):
                buf[off:off + need] = row
                off += stride

    # VORGABE AUF KLASSENEBENE, und das ist kein Schoenheitsfehler:
    # ein Framebuffer-Objekt kann ohne den Oeffnungsweg entstehen
    # (Pruefstaende bauen eines ueber __new__, und eine aeltere
    # Fassung hat das Feld nicht). None heisst "nicht merken" - dann
    # rechnet jeder Aufruf wie vor Build 271, statt mit einem
    # AttributeError mitten im Zeichnen auszusteigen. Genau das ist
    # beim ersten Suite-Lauf von Build 271 passiert, in 29 Tests.
    _formcache = None

    def _form_merken(self, schluessel, bauen):
        """Die FORM einer Rundung einmal rechnen und dann merken
        (Build 271).

        "bauen" liefert die gebuendelte Streifenliste RELATIV zur
        linken oberen Ecke. Dass das zulaessig ist, haengt an einer
        Zusage, die beide Aufrufer vorher herstellen: die Form liegt
        VOLLSTAENDIG im Bild. rect_rounded() beschneidet dafuer x, y,
        w und h gleich am Anfang, rect_rounded_schatten() tut dasselbe
        in gestalt() fuer beide Kaesten. Danach kann keine Zeile und
        keine Spalte mehr aus dem Bild fallen - und genau deshalb
        haengt die Form nur noch an den Massen, nicht an der Position.

        Wer das aendert, muss diesen Cache anfassen: eine Form, die am
        Bildrand anders aussieht als in der Mitte, waere unter
        demselben Schluessel falsch gemerkt. Dagegen prueft
        tools/test_form_cache.py ausdruecklich die Raender.

        Der Schalter dazu ist ein None: wer self._formcache auf None
        setzt, rechnet jedes Mal neu - so vergleicht der Test beide
        Wege bitgenau gegeneinander."""
        cache = self._formcache
        if cache is None:
            return bauen()
        fertig = cache.get(schluessel)
        if fertig is None:
            if len(cache) > ROWCACHE_MAX_ENTRIES:
                cache.clear()
            fertig = bauen()
            cache[schluessel] = fertig
        return fertig

    @staticmethod
    def _zeilen_buendeln(zeilen):
        """Senkrecht aneinandergrenzende Zeilen gleicher Startspalte und
        Breite zu EINEM Rechteck zusammenfassen (Build 220).

        DER FUND, DER DAZU GEFUEHRT HAT: die Einzugstabelle einer
        Eckenrundung besteht aus genau ZWEI Stufen (siehe
        _rounded_indents) - die 192 Eckenzeilen der Boxart-Karte sind
        also in Wahrheit vier Rechtecke. Vorher wanderten sie als 192
        Einzeleintraege in das ctypes-Feld, und dessen Aufbau war danach
        der groesste Posten des Aufrufs (gemessen 53 von 60
        Mikrosekunden). Auch wenn die Rundung eines Tages eine echte
        Rundung wird, bleibt die Zusammenfassung richtig: eine Rundung
        hat immer Plateaus.

        Die Reihenfolge der Ausgabe kann von der Eingabe abweichen. Das
        ist zulaessig und wird ausgenutzt, weil sich die Zeilen einer
        Rundung nicht ueberlappen - geprueft in tools/test_flaechen_in_c.py
        (bitgenauer Vergleich mit dem Python-Weg)."""
        offen = {}
        fertig = []
        for (zx, zy, zw, zh) in zeilen:
            schluessel = (zx, zw)
            stelle = offen.get(schluessel)
            if stelle is not None:
                (fx, fy, fw, fh) = fertig[stelle]
                if fy + fh == zy:
                    fertig[stelle] = (fx, fy, fw, fh + zh)
                    continue
            offen[schluessel] = len(fertig)
            fertig.append((zx, zy, zw, zh))
        return fertig

    def rect_viele(self, rechtecke, rgb):
        """MEHRERE Flaechen EINER Farbe in EINEM Aufruf (Build 220).

        Gedacht fuer Rahmen: vier Balken, die zusammen einen Rand bilden.
        Bisher waren das vier rect()-Aufrufe, und jeder einzelne war zu
        klein fuer den Sprung nach C - zusammen sind sie es nicht. Der
        Kachelrahmen in der Rasteransicht (288x361, 9 breit) kostet als
        vier Python-Schleifen 0,199 ms und als ein C-Aufruf 0,014 ms, der
        Platzhalterrahmen der Boxart-Spalte (697x771, 3 breit) 0,404
        gegen 0,018 ms. Auf dem Geraet sind das je Scrollschritt rund
        1550 Zeilen in der Liste und 1415 in der Galerie, also je Schritt
        gut 13 ms.

        `rechtecke` ist eine Folge von (x, y, w, h). Ueberlappen sie
        sich, ist das gleichgueltig - es ist EINE Farbe. Das Ergebnis ist
        bitgenau dasselbe wie einzelne rect()-Aufrufe in derselben
        Reihenfolge, und genau so prueft es tools/test_flaechen_in_c.py.
        """
        fertig = []
        zeilen = 0
        punkte = 0
        for (x, y, w, h) in rechtecke:
            # DIESELBE Beschneidung wie rect() - sonst waere das Ergebnis
            # an den Bildschirmraendern ein anderes, und genau dort
            # zeichnet ein Rahmen.
            x = max(0, x); y = max(0, y)
            w = min(w, self.width - x); h = min(h, self.height - y)
            if w <= 0 or h <= 0:
                continue
            fertig.append((x, y, w, h))
            zeilen += h
            punkte += w * h
        if not fertig:
            return
        if self.hintergrund is not None and rgb == self.glas_panel:
            GLAS.karte(self, fertig, True)
            return
        if self._nach_c_viele(zeilen, punkte, len(fertig)):
            farbe = self._farbwert(self.px(rgb))
            try:
                if self._fuellen(tuple((x, y, w, h, farbe)
                                       for (x, y, w, h) in fertig)):
                    return
            except Exception:                            # noqa: BLE001
                pass
        for (x, y, w, h) in fertig:
            self.rect(x, y, w, h, rgb)

    def ecken_stempeln(self, x, y, w, h, rgb, radius=None):
        """Die vier Ecken eines Rechtecks in rgb uebermalen, damit es
        abgerundet AUSSIEHT (Build 243).

        WOFUER: ein Cover wird als Rechteck in den Puffer kopiert
        (self.blit) - eine Rundung laesst sich dort nicht einbauen, ohne
        je Bildpunkt zu entscheiden, und das waere der teuerste
        denkbare Weg. Stattdessen wird HINTERHER gestempelt: die Ecken
        bekommen die Farbe der Karte darunter, und fertig ist die
        Rundung.

        DIE FORM KOMMT AUS _rounded_indents(), und das ist der ganze
        Punkt an dieser Funktion. Es gibt im Frontend genau EINE
        Beschreibung davon, was "abgerundet" heisst; eine zweite waere
        eine zweite Gelegenheit, um einen Bildpunkt auseinanderzulaufen.
        Dieselbe Tabelle benutzen rect_rounded() und
        rect_rounded_schatten().

        EIN AUFRUF FUER ALLE VIER ECKEN, und gleiche Einzuege werden
        vorher zu einem Rechteck zusammengefasst. Die Begruendung steht
        in Abschnitt I.3 des Bench: ein C-Fuellaufruf kostet auf dem
        DE10-Nano rund 0,39 ms Grundpreis, ein weiteres Rechteck im
        selben Aufruf dagegen rund 0,02 ms (Abschnitt H.2). Vier
        einzelne Aufrufe je Ecke waeren also teurer als die Rundung
        wert ist.

        Gezeichnet wird nur in den PUFFER; auf den Schirm kommt es mit
        dem naechsten Flip."""
        x = int(x); y = int(y)
        w = int(w); h = int(h)
        if w <= 0 or h <= 0:
            return
        if radius is None:
            radius = max(1, min(w, h) // 8)
        radius = max(0, min(int(radius), w // 2, h // 2))
        if radius <= 0:
            return
        indents = self._rounded_indents(radius)
        # GLEICHE EINZUEGE ZU EINEM RECHTECK: die Tabelle ist monoton,
        # benachbarte Zeilen haben oft denselben Einzug. Aus 2 x radius
        # Zeilen werden dadurch typischerweise eine Handvoll Rechtecke
        # je Ecke statt radius Stueck.
        laeufe = []
        start = 0
        for i in range(1, radius + 1):
            if i == radius or indents[i] != indents[start]:
                laeufe.append((start, i - start, indents[start]))
                start = i
        teile = []
        for (off, hoch, ein) in laeufe:
            if ein <= 0:
                continue
            breit = min(ein, w)
            # oben links / oben rechts
            teile.append((x, y + off, breit, hoch))
            teile.append((x + w - breit, y + off, breit, hoch))
            # unten links / unten rechts - gespiegelt
            uy = y + h - off - hoch
            teile.append((x, uy, breit, hoch))
            teile.append((x + w - breit, uy, breit, hoch))
        if not teile:
            return
        # DIESELBE BESCHNEIDUNG WIE rect(), sonst waere das Ergebnis am
        # Bildschirmrand ein anderes - und ein Cover kann dort liegen.
        fertig = []
        zeilen = 0
        punkte = 0
        for (tx, ty, tw, th) in teile:
            tx2 = max(0, tx); ty2 = max(0, ty)
            tw2 = min(tw - (tx2 - tx), self.width - tx2)
            th2 = min(th - (ty2 - ty), self.height - ty2)
            if tw2 <= 0 or th2 <= 0:
                continue
            fertig.append((tx2, ty2, tw2, th2))
            zeilen += th2
            punkte += tw2 * th2
        if not fertig:
            return
        if self.hintergrund is not None and self.glas_panel is not None:
            if rgb == self.glas_panel or rgb == C_BG:
                GLAS.flaechen(self, GLAS.dunkel(self) if rgb != C_BG
                              else self.hintergrund, fertig)
                return
        if self.flaechen_fueller is not None:
            farbe = self._farbwert(self.px(rgb))
            try:
                if self._fuellen(tuple((a, b, c, d, farbe)
                                       for (a, b, c, d) in fertig)):
                    return
            except Exception:                            # noqa: BLE001
                pass
        # Ohne libdragend: einzeln. Bitgenau dasselbe, nur langsamer -
        # und richtig ist wichtiger als schnell.
        for (a, b, c, d) in fertig:
            self.rect(a, b, c, d, rgb)

    def _rounded_indents(self, radius):
        """Einzug je Randzeile fuer eine Eckenrundung dieses Radius -
        einmal berechnet, dann aus dem Zwischenspeicher. Ausgelagert in
        Build 97, weil rect_rounded_schatten() dieselbe Tabelle braucht:
        nur mit exakt derselben Rundung laesst sich ausrechnen, welcher
        Teil des Schattens von der Karte verdeckt wird.

        KORRIGIERT (Build 221) - und zwar ein Fehler, der seit Build 97
        drinsteckt. Die Abbruchbedingung war umgedreht:

            while dx < radius and (radius-dx-1)**2 + dy*dy <= r2:

        Diese Bedingung ist bei dx=0 entweder falsch - dann bleibt der
        Einzug bei `radius` - oder sie wird mit jedem Schritt noch
        wahrer und laeuft bis dx=radius durch, dann ist der Einzug 0.
        Etwas dazwischen kann nicht herauskommen. Die Tabelle hatte
        deshalb fuer JEDEN Radius genau ZWEI Werte, und die "Rundung"
        war in Wirklichkeit eine rechteckige Kerbe: bei der Boxart-Karte
        (Radius 96) waren die obersten 82 Zeilen um 96 Punkte auf JEDER
        Seite eingerueckt, die restlichen 14 gar nicht. Gefunden beim
        Buendeln der Eckenzeilen in Build 220 - die Tabelle hatte nur
        zwei Laeufe, und das war die Spur.

        Richtig ist: die kleinste Zahl von Punkten suchen, die von links
        wegfallen muessen, damit der erste gezeichnete Punkt INNERHALB
        des Kreises liegt. Also so lange weitergehen, wie er ausserhalb
        ist - `>` statt `<=`, und der Einzug ist dx selbst.

        Gemessen kostet die echte Rundung nichts: die Boxart-Karte
        769x945 braucht mit C 0,304 ms statt 0,322 ms, weil die
        Eckenzeilen eines Viertelkreises im Mittel SCHMALER sind als die
        der Kerbe. Die Zahl der Laeufe steigt von 2 auf 56, aber sie
        gehen weiterhin in EINEM Aufruf nach C, und das ctypes-Feld
        dafuer wird seit Build 221 wiederverwendet."""
        key_ind = ("rounded_indent", radius)
        indents = self._rectcache.get(key_ind)
        if indents is None:
            indents = []
            r2 = radius * radius
            for ry in range(radius):
                dy = radius - ry - 1
                dx = 0
                while dx < radius and (radius - dx - 1) ** 2 + dy * dy > r2:
                    dx += 1
                indents.append(dx)
            self._rectcache[key_ind] = indents
        return indents

    def _zeilenband(self, rgb, n):
        """n Bildpunkte einer Farbe als fertige Bytes - gleiche
        Zwischenspeicher-Konvention wie rect()/rect_rounded()."""
        key = (rgb, n)
        row = self._rectcache.get(key)
        if row is None:
            row = self.px(rgb) * n
            self._rectcache[key] = row
        return row

    @staticmethod
    def _ohne_teile(a, b, ohne):
        """[a, b) abzueglich des ausgesparten Bereichs `ohne`, als bis zu
        zwei Teilstuecke."""
        if ohne is None:
            return ((a, b),) if b > a else ()
        oa, ob = ohne
        teile = []
        for p, q in ((a, min(b, oa)), (max(a, ob), b)):
            if q > p:
                teile.append((p, q))
        return tuple(teile)

    def karte_band(self, x, y, w, h, versatz, radius=None):
        """(Radius, Band) einer Karte mit Schatten. Das Band sind die
        geraden Mittelzeilen (von, bis) - nur dort wirkt aussparen=...
        None, wenn es keines gibt (Build 444 herausgeloest: wer im
        ausgesparten Rechteck etwas stehen laesst, muss wissen, welche
        Zeilen davon doch ueberschrieben wurden)."""
        r = radius
        if r is None:
            r = max(1, min(w, h) // 8)
        r = max(0, min(r, w // 2, h // 2))
        # Das zusammengefasste Band gibt es nur, wenn NICHTS beschnitten
        # wird - sonst haetten Karte und Schatten verschiedene Formen
        # (rect_rounded() beschneidet vor dem Runden, siehe dort), und
        # die einfache Nebeneinander-Annahme gilt nicht mehr.
        band = None
        if (x >= 0 and y >= 0 and x + w + versatz <= self.width
                and y + h + versatz <= self.height and h - r > versatz + r):
            band = (y + versatz + r, y + h - r)
        return r, band

    def karte_mit_schatten(self, x, y, w, h, versatz, karte_rgb,
                           schatten_rgb, radius=None, aussparen=None,
                           hintergrund_rgb=None):
        """Einen abgerundeten Kasten MIT Schlagschatten zeichnen -
        bitgenau dasselbe Ergebnis wie

            rect_rounded_schatten(x, y, w, h, versatz, schatten_rgb, r)
            rect_rounded(x, y, w, h, karte_rgb, r)

        nur schneller.

        NEU (Build 98). WARUM: Karte und sichtbarer Schattenstreifen
        liegen in den geraden Mittelzeilen direkt NEBENEINANDER - die
        Karte endet bei x+w, der Streifen geht von x+w bis x+w+versatz.
        Zwei getrennte Zeichenwege bedeuten dort zwei Zeilenschleifen
        ueber dieselben rund 900 Bildzeilen, und die Zeilenschleife ist
        der teure Teil, nicht die kopierten Bytes (gemessen: eine Zeile
        mit 36 Byte kostet 0,25 us, eine mit 3076 Byte 0,40 us - der
        Grundaufwand ueberwiegt).

        Hier wird stattdessen EINE vorgefertigte Zeile aus Kartenfarbe
        und Schattenfarbe geschrieben. Gemessen auf 1080p:

            getrennt              0,636 ms
            zusammengefasst       0,45  ms

        Ausserhalb der geraden Mittelzeilen (Eckenrundungen, die
        Schattenzeilen unterhalb der Karte) bleibt alles beim
        bewaehrten Weg - dort ueberlappen die beiden Formen nicht so
        einfach, und es sind nur wenige Dutzend Zeilen.

        aussparen=(ax, ay, aw, ah) (Build 234): dieses Rechteck NICHT
        fuellen.

        WARUM ES DAS GIBT. Im Bericht vom 03.10. ist "karten" mit 13,75
        ms der groesste Posten eines Scrollschritts in der Listenansicht,
        und tools/diag_kartenkosten.py sagt, woher: EINE Karte, 769x945
        Punkte, in JEDEM Schritt. Darueber liegt gleich darauf das
        Cover - rund drei Viertel der Flaeche werden also gefuellt und
        sofort wieder uebermalt. Genau derselbe Fund wie in Build 97
        beim Schatten, nur eine Ebene hoeher.

        Ausgespart wird nur, was wirklich sicher verdeckt wird: der
        Aufrufer gibt das Rechteck erst mit, wenn das Cover schon im
        Speicher liegt und genau dorthin kommt. Liegt es ausserhalb der
        geraden Mittelzeilen, wird nichts ausgespart - dort ist die
        Form gerundet, und eine Aussparung muesste die Rundung kennen.

        Das Bild ist bitgenau dasselbe. Nachgewiesen wird das nicht
        durch Nachdenken, sondern von tools/diag_karte_aussparen.py:
        dieselbe Seite zweimal gezeichnet, einmal mit und einmal ohne
        Aussparung, Byte fuer Byte verglichen."""
        if w <= 0 or h <= 0:
            return
        if self.hintergrund is not None and karte_rgb == self.glas_panel:
            self._glas_karte(x, y, w, h, karte_rgb, radius, aussparen)
            return
        if versatz <= 0:
            self.rect_rounded(x, y, w, h, karte_rgb, radius)
            return
        r, band = self.karte_band(x, y, w, h, versatz, radius)

        # BUILD 299: DIE GANZE KARTE AUS EINER VORLAGE KOPIEREN.
        #
        # Dieselbe Bedingung wie beim Band oben, und zwar aus demselben
        # Grund: eine am Bildrand beschnittene Karte hat eine andere
        # Form (gestalt() in rect_rounded_schatten() beschneidet vor dem
        # Runden). Eine Vorlage kennt nur die freistehende Form, also
        # kommt sie nur dann in Frage.
        if band is not None and self._karte_aus_vorlage(
                x, y, w, h, versatz, karte_rgb, schatten_rgb, r,
                aussparen, band, hintergrund_rgb):
            return

        self.rect_rounded_schatten(x, y, w, h, versatz, schatten_rgb,
                                   radius, ohne=band)
        self.rect_rounded(x, y, w, h, karte_rgb, radius, ohne=band)
        if band is None:
            return

        if len(self._rectcache) > ROWCACHE_MAX_ENTRIES:
            self._rectcache.clear()
        key = ("karte+schatten", karte_rgb, schatten_rgb, w, versatz)
        zeile = self._rectcache.get(key)
        if zeile is None:
            zeile = self.px(karte_rgb) * w + self.px(schatten_rgb) * versatz
            self._rectcache[key] = zeile
        # DIE AUSSPARUNG (Build 234) - siehe Docstring. Sie gilt nur,
        # wenn sie VOLLSTAENDIG in den geraden Mittelzeilen liegt; sonst
        # muesste sie die Eckenrundung kennen, und das waere eine zweite
        # Stelle, an der die Form beschrieben steht.
        lueck = None
        if aussparen:
            _ax, _ay, _aw, _ah = (int(v) for v in aussparen)
            # BESCHNEIDEN STATT ABWEISEN (Build 238).
            #
            # In Build 234 wurde die Aussparung verworfen, sobald sie
            # auch nur einen Punkt ueber die geraden Mittelzeilen
            # hinausragte. Genau das war in der Listenansicht IMMER der
            # Fall: die Karte liegt bei (1035,36,769,945) mit Versatz 9
            # und Radius 12, das Band beginnt also bei y=57 - die
            # Oberkante des Covers liegt bei y=54. Drei Punkte zu hoch,
            # und die ganze Ersparnis fiel weg. Im Geraetebericht stand
            # "karten" danach unveraendert bei 14,4 ms, und das war kein
            # Messfehler, sondern die Wahrheit: die Aussparung hat nie
            # gegriffen.
            #
            # Beschneiden ist genauso sicher wie Abweisen und ungleich
            # nuetzlicher: was uebrigbleibt, ist eine TEILMENGE dessen,
            # was der Aufrufer als "wird gleich uebermalt" zugesagt hat.
            # Weniger auszusparen ist immer erlaubt, mehr nie.
            _x1 = max(_ax, x)
            _y1 = max(_ay, band[0])
            _x2 = min(_ax + _aw, x + w)
            _y2 = min(_ay + _ah, band[1])
            if _aw > 0 and _ah > 0 and _x2 > _x1 and _y2 > _y1:
                lueck = (_x1, _y1, _x2 - _x1, _y2 - _y1)

        # Die Kartenflaeche als Rechtecke: eines ohne Aussparung, sonst
        # die bis zu vier Streifen darum herum. Der Schattenstreifen
        # rechts bleibt unberuehrt - die Aussparung liegt in der Karte.
        if lueck is None:
            karten_teile = [(x, band[0], w, band[1] - band[0])]
        else:
            _ax, _ay, _aw, _ah = lueck
            karten_teile = []
            if _ay > band[0]:
                karten_teile.append((x, band[0], w, _ay - band[0]))
            if _ax > x:
                karten_teile.append((x, _ay, _ax - x, _ah))
            if _ax + _aw < x + w:
                karten_teile.append((_ax + _aw, _ay, x + w - _ax - _aw, _ah))
            if _ay + _ah < band[1]:
                karten_teile.append((x, _ay + _ah, w, band[1] - _ay - _ah))

        need = (w + versatz) * 4
        # Build 219: auch dieses Band in C - als ZWEI Rechtecke in EINEM
        # Aufruf (Karte und Schattenstreifen liegen nebeneinander, siehe
        # der Docstring oben). Das Ergebnis ist bitgenau dasselbe wie die
        # vorgefertigte Doppelzeile darunter: dieselben Bytes an
        # dieselben Stellen, nur ohne eine Python-Zuweisung je Bildzeile.
        _kf = self._farbwert(self.px(karte_rgb))
        _sf = self._farbwert(self.px(schatten_rgb))
        _zeilen = sum(t[3] for t in karten_teile) + (band[1] - band[0])
        _punkte = (sum(t[2] * t[3] for t in karten_teile)
                   + versatz * (band[1] - band[0]))
        if self._nach_c_viele(_zeilen, _punkte,
                              len(karten_teile) + 1):
            try:
                if self._fuellen(
                        tuple([(tx, ty, tw, th, _kf)
                               for (tx, ty, tw, th) in karten_teile]
                              + [(x + w, band[0], versatz,
                                  band[1] - band[0], _sf)])):
                    return
            except Exception:                            # noqa: BLE001
                pass
        if lueck is None:
            buf, stride = self.buf, self.stride
            off = band[0] * stride + x * 4
            for _ in range(band[1] - band[0]):
                buf[off:off + need] = zeile
                off += stride
            return
        # Der Weg ohne C, mit Aussparung: Streifen fuer Streifen. Er
        # laeuft nur, wenn libdragend fehlt - dann ist ohnehin alles
        # langsamer, und richtig ist wichtiger als schnell.
        for (tx, ty, tw, th) in karten_teile:
            self.rect(tx, ty, tw, th, karte_rgb)
        self.rect(x + w, band[0], versatz, band[1] - band[0], schatten_rgb)

    # ------------------------------------------------------------------
    # BUILD 299: DIE KARTE ALS VORLAGE
    # ------------------------------------------------------------------
    #
    # BEFUND DES NUTZERS: "in raster und galerie ist das seitliche
    # scrollen etwas am ruckeln hakt! was da los?"
    #
    # Der Bench sagt es genau. In Raster und Galerie ist links/rechts
    # EIN Eintrag - und genau diesen Schritt misst Abschnitt J (die
    # Bewegung steht dort als item_i = i % n). Seine Zahlen sind also
    # die Seitwaertsbewegung:
    #
    #     Raster   32,13 ms   ~2 Bilder   (Bildperiode 16,6 ms)
    #     Galerie  49,93 ms   ~3 Bilder
    #
    # In der Galerie ist "karten" mit 10,64 ms der zweitgroesste Posten,
    # und Abschnitt K sagt, woraus er besteht: karte_mit_schatten()
    # zeichnet dort 47 RECHTECKE in 3 Aufrufen, davon 2,67 ms reine
    # Python-Vorbereitung und 2,04 ms "ungeklaert innerhalb von C". Die
    # Leseanweisung von K dazu lautet woertlich: bei vielen kleinen
    # Rechtecken hilft ZUSAMMENFASSEN und nicht eine kleinere Flaeche.
    #
    # UND DIE KARTE SIEHT IMMER GLEICH AUS. Dieselbe Groesse, dieselben
    # zwei Farben, derselbe Radius - 47 Rechtecke je Schritt fuer ein
    # Bild, das sich nie aendert. Also einmal rechnen und danach
    # kopieren.
    #
    # DAS MUSTER GIBT ES IM PROJEKT SCHON: der Hintergrund liegt als
    # Vorlage in fb._rowcache, und _restore_spuren() kopiert daraus
    # (Build 155). Hier dasselbe eine Ebene hoeher.
    #
    # WARUM DAS UEBERHAUPT GEHT: die Rundung ist reine Geometrie. Weder
    # rect_rounded() noch rect_rounded_schatten() lesen den Untergrund -
    # sie fuellen mit einer Farbe. Was die Form bestimmt, sind w, h,
    # versatz, der Radius und die Beschneidung am Bildrand. Die ersten
    # vier stehen im Schluessel, die fuenfte schliesst der Aufrufer aus
    # (nur bei freistehender Karte, siehe dort).
    #
    # DIE VORLAGE WIRD MIT DEMSELBEN ZEICHENCODE GEBAUT und nicht mit
    # nachgerechneter Geometrie. Das ist die wichtigste Entscheidung
    # hier: stuende die Form ein zweites Mal ausgeschrieben, waere das
    # genau der Fehler, den rect_rounded_schatten() in seinem eigenen
    # Docstring beschreibt ("Statt die sichtbare Form von Hand als zwei
    # Streifen nachzubauen - naheliegend, aber an den vier gerundeten
    # Ecken nicht exakt"). Gebaut wird, indem der Framebuffer fuer die
    # Dauer des Renderns auf den Vorlagenpuffer zeigt.
    # Wie flaechen_fueller und text_zeichner: von frontend.py gesetzt.
    # fe/framebuffer.py darf NICHTS aus fe/art.py importieren - die
    # Abhaengigkeit laeuft in diesem Projekt nur in eine Richtung.
    zeilen_kopierer = None

    # Klassenvorgabe NUR als Vorgabe - die Instanz legt sich ihr
    # eigenes Wortbuch an (siehe _karte_vorlage). Ein gemeinsames dict
    # hier waere ein Zwischenspeicher ueber alle Framebuffer hinweg,
    # und davon gibt es im Bench mehrere nebeneinander.
    _kartenvorlagen = None
    _kartenvorlagen_bytes = 0
    # BUILD 320: VON 4 AUF 48 STUECK, VON 12 AUF 24 MB.
    #
    # Vier Vorlagen reichten, solange jede Ansicht EINE Karte hatte.
    # Die Kachelwand (Build 314) hat achtzehn - jede Kachel ist eine
    # Karte mit Schatten, an einer eigenen Stelle. Mit vier Plaetzen
    # hat sie ihre Vorlagen bei JEDEM Schritt verdraengt und neu
    # gebaut, und sein Bench vom 13.11. zeigt es an drei Stellen:
    #
    #     Hauptseite kachelwand voller Aufbau   243,56 ms
    #         (Raster, gleiche Kachelzahl:       77,84 ms)
    #     Haupt kachelwand   karten 13,07 ms    je Schritt
    #         Karten: 0,48 MB Flaeche, 0,52 MB wirklich kopiert
    #     Zeiger nach C: 1,2 neu gebaut je Schritt
    #
    # Die dritte Zeile ist dieselbe Ursache von der anderen Seite:
    # jede neu gebaute Vorlage ist ein neuer Puffer und damit ein
    # neuer Zeiger. Abschnitt J hat darunter "der Zeigerspeicher haelt
    # seine Eintraege nicht" geschrieben - das war die falsche
    # Adresse, der Speicher hielt, die VORLAGEN nicht.
    #
    # Dazu kommt weiter unten in _karte_vorlage(): ohne eigenes
    # Hintergrundbild haengt die Vorlage nicht mehr an x. Dann
    # braucht die Kachelwand drei statt achtzehn - eine je Reihe.
    # Diese Zahl hier ist fuer den Fall MIT Hintergrundbild, in dem
    # es bei achtzehn bleibt.
    KARTE_VORLAGE_MAX = 48
    KARTE_VORLAGE_BYTES = 24 * 1024 * 1024
    # Von frontend.py gesetzt wie zeilen_kopierer: wirft die gemerkten
    # Zeiger in fe/art.py weg. Gerufen, wenn die Vorlagen geleert
    # werden - der Zeigerspeicher haelt jeden gemerkten Puffer am
    # Leben, und eine verworfene Vorlage bliebe sonst so lange im
    # Speicher stehen, bis er zufaellig selbst ueberlaeuft.
    zeiger_leerer = None

    # BUILD 299: DER WEICHE SCHATTEN.
    #
    # Er ist der Grund, warum die Vorlage nicht nur schneller, sondern
    # auch schoener ist: ein Verlauf kostet je Schritt NICHTS mehr als
    # eine Flaeche, weil beides einmal gerechnet und danach nur noch
    # kopiert wird. Vorher war ein weicher Schatten undenkbar - er
    # haette die 47 Rechtecke je Schritt auf ein Vielfaches gebracht.
    #
    # ABGESCHALTET ist er ohne hintergrund_rgb, und das ist keine
    # Bequemlichkeit: ein Schatten verlaeuft NACH AUSSEN HIN zum
    # Hintergrund, und wer den nicht kennt, kann nur raten. Geraten
    # waere hier ein Rand in der falschen Farbe um jede Karte.
    KARTE_SCHATTEN_WEICH = True

    # Wieviele Stufen hoechstens. Mehr als der Versatz breit ist gibt
    # es nicht - jede Stufe ist eine Bildzeile beziehungsweise -spalte.
    #
    # GESENKT IN BUILD 300, von 12 auf 4, und das ist keine Kosmetik.
    # Jede Stufe ist ein VOLLER Aufruf von rect_rounded_schatten() beim
    # Bau der Vorlage. Mit Versatz 9 (3 * Skala auf 1080p) waren das
    # neun Aufrufe, und im Geraetebericht vom 31.10. ist genau das zu
    # sehen: 'Spieleliste galerie voller Aufbau' stieg von 131 auf 249
    # ms, waehrend der beste Lauf nur von 100 auf 119 ms ging. Eine
    # Luecke zwischen Mittel und Bestwert heisst Einmalposten - hier
    # der Bau der Vorlage.
    #
    # VIER STUFEN SEHEN WEITER WEICH AUS, weil der Verlauf ueber
    # wenige Bildpunkte laeuft: bei Versatz 9 sind das Ringe von 9, 7,
    # 5 und 3 Punkten Breite. Was man bei vier Stufen nicht mehr
    # unterscheiden kann, braucht keine neun.
    KARTE_SCHATTEN_STUFEN_MAX = 4

    @staticmethod
    def _mischen(a, b, anteil):
        """Farbe a nach b, anteil 0.0 = a, 1.0 = b."""
        if anteil <= 0.0:
            return a
        if anteil >= 1.0:
            return b
        return tuple(int(round(a[i] + (b[i] - a[i]) * anteil))
                     for i in range(3))

    def _schattenstufen(self, versatz, schatten_rgb, hintergrund_rgb):
        """Die Ringe des Schattens - von AUSSEN (hell) nach INNEN
        (dunkel).

        KEINE NEUE GEOMETRIE, und das ist der ganze Trick. Gezeichnet
        wird mit demselben rect_rounded_schatten() wie bisher, nur
        mehrfach mit abnehmendem Versatz: jeder Aufruf malt den
        SICHTBAREN Teil eines Schattens, also genau den L-foermigen
        Ring, den der naechstkleinere noch nicht bedeckt. Von hell nach
        dunkel gezeichnet, ueberschreibt der dunklere Ring jeweils den
        Teil naeher an der Karte - heraus kommt ein Verlauf, ohne dass
        die Form ein zweites Mal beschrieben waere.

        Genau davor warnt rect_rounded_schatten() in seinem eigenen
        Docstring: "Statt die sichtbare Form von Hand als zwei Streifen
        nachzubauen - naheliegend, aber an den vier gerundeten Ecken
        nicht exakt".

        Ohne weichen Schatten (oder ohne bekannten Hintergrund) kommt
        genau eine Stufe zurueck, und dann ist das Ergebnis bitgenau
        das von Build 298."""
        if (not self.KARTE_SCHATTEN_WEICH or hintergrund_rgb is None
                or versatz < 2):
            return ((versatz, schatten_rgb),)
        stufen = min(versatz, self.KARTE_SCHATTEN_STUFEN_MAX)
        raus = []
        for i in range(stufen):
            # i = 0 ist der aeusserste, breiteste Ring und der hellste.
            breite = versatz - (versatz * i) // stufen
            # Der aeusserste Ring liegt dicht am Hintergrund, der
            # innerste behaelt die volle Schattenfarbe - sonst waere
            # der Schatten insgesamt heller als vorher und die
            # Aenderung waere nicht "weicher", sondern "weniger".
            anteil = (stufen - 1 - i) / float(stufen)
            raus.append((breite, self._mischen(schatten_rgb,
                                               hintergrund_rgb, anteil)))
        # Von aussen nach innen, damit der dunklere Ring den helleren
        # ueberschreibt und nicht umgekehrt.
        raus.sort(key=lambda s: -s[0])
        return tuple(raus)

    def _karte_vorlage(self, x, y, w, h, versatz, karte_rgb,
                       schatten_rgb, r, hintergrund_rgb=None):
        """Karte samt Schatten einmal rendern und behalten.

        Rueckgabe: der Eintrag, oder None wenn es nicht geht. Der
        Eintrag ist ein dict, damit die zerlegten Teile (siehe
        _karte_aus_vorlage) mit hineinwachsen koennen."""
        if self.zeilen_kopierer is None:
            return None
        # ERST BEIM BEDARF ANLEGEN, und das ist kein Stilmittel: dieser
        # Framebuffer wird nicht nur ueber __init__ gebaut. Der
        # Pruefstand (tools/_harness.py) hat seine eigene Init-Fassung,
        # und die kennt neue Felder nicht. Die erste Fassung von Build
        # 299 hat sie nur in __init__ angelegt - Ergebnis waren ELF rote
        # Tests mit AttributeError, und zwar zu Recht: ein Feld, das von
        # einer bestimmten Init-Fassung abhaengt, ist eine zweite Stelle,
        # die mitgepflegt werden muss. Hier haengt es an nichts.
        if getattr(self, "_kartenvorlagen", None) is None:
            self._kartenvorlagen = {}
            self._kartenvorlagen_bytes = 0
        # OHNE BEKANNTEN HINTERGRUND KEINE VORLAGE, und das ist der
        # Fund, der diesen Build zweimal umgeschrieben hat.
        #
        # Die Vorlage ist ein Rechteck, die Karte mit ihrem Schatten
        # aber nicht: an den vier gerundeten Ecken und im Winkel oben
        # links (der Versatz) bleiben LUECKEN, in denen im Bild der
        # HINTERGRUND steht. Die erste Fassung hat das ganze Rechteck
        # kopiert - und damit Nullen in diese Luecken geschrieben, also
        # schwarze Zacken um jede Karte.
        #
        # AUFGEFALLEN IST ES NICHT IN MEINEM EIGENEN DIAGNOSEWERKZEUG,
        # und das ist die eigentliche Lehre: dort begannen BEIDE
        # Vergleichspuffer schwarz, die Luecken stimmten also zufaellig
        # ueberein. Gefunden hat es tools/test_cover_panel.py, weil der
        # vorher den Hintergrund fuellt. Ein Vergleich gegen einen
        # leeren Puffer prueft weniger, als er zu pruefen verspricht.
        #
        # Geloest wird es, indem der ECHTE Hintergrund an genau dieser
        # Stelle in die Vorlage kommt, bevor Schatten und Karte darauf
        # gezeichnet werden - dieselbe Vorlage, aus der auch
        # _restore_spuren() seinen Hintergrund holt. Damit sind die
        # Luecken bitgenau richtig, Vignette eingeschlossen, statt
        # "fast richtig".
        #
        # Und deshalb gehoeren POSITION und Hintergrundkennung in den
        # Schluessel: die Vignette ist ortsabhaengig, und ein neues
        # Hintergrundbild macht jede Vorlage ungueltig. Je Ansicht gibt
        # es genau eine Position, der Zwischenspeicher bleibt also
        # klein.
        if hintergrund_rgb is None:
            return None
        hg = self._rowcache.get(self.bg_key(hintergrund_rgb))
        if hg is None:
            return None
        # BUILD 320: OHNE EIGENES HINTERGRUNDBILD HAENGT DIE VORLAGE
        # NICHT AN x.
        #
        # Der Absatz darueber sagt "die Vignette ist ortsabhaengig" -
        # das stimmt, aber nur in EINER Richtung. clear() baut den
        # Hintergrund ohne Bild aus _vignette_row_variants(): jede
        # Bildzeile ist in sich einfarbig, die Helligkeit wechselt nur
        # von Zeile zu Zeile. Zwei Karten in derselben Reihe liegen
        # also auf demselben Untergrund, und ihre Vorlagen sind Byte
        # fuer Byte gleich.
        #
        # Fuer die Kachelwand sind das drei Vorlagen statt achtzehn -
        # eine je Reihe. Gebaut wird eine Vorlage mit vier Schatten-
        # ringen und einer gerundeten Karte, also rund zehn
        # Millisekunden auf dem Geraet; fuenfzehn davon je vollem
        # Aufbau entfallen.
        #
        # MIT eigenem Hintergrundbild (fb.hintergrund) gilt das nicht:
        # ein Foto wechselt in beiden Richtungen. Dann bleibt x im
        # Schluessel, wie bisher.
        #
        # UND NUR, WENN DIE KARTE GANZ IM BILD LIEGT. Rechts vom Bild
        # kann der Puffer Fuellbytes haben (stride > width * 4); eine
        # Karte, die dort hineinragt, liegt nicht mehr auf einer
        # einfarbigen Zeile. Kommt im Frontend nicht vor - aber "kommt
        # nicht vor" ist keine Bedingung, auf die sich ein
        # Zwischenspeicher verlassen darf.
        _ganz_im_bild = (x >= 0 and x + w + versatz <= self.width)
        _x_im_schluessel = (None if (self.hintergrund is None
                                     and _ganz_im_bild) else x)
        schluessel = (_x_im_schluessel, y, w, h, versatz, karte_rgb,
                      schatten_rgb, r, hintergrund_rgb,
                      self.hintergrund_kennung, self.KARTE_SCHATTEN_WEICH)
        eintrag = self._kartenvorlagen.get(schluessel)
        if eintrag is not None:
            return eintrag
        vb, vh = w + versatz, h + versatz
        vstride = vb * 4
        groesse = vstride * vh
        if groesse <= 0 or groesse > self.KARTE_VORLAGE_BYTES:
            return None
        # DIE OBERGRENZE RAEUMT GANZ, nicht anteilig: eine Vorlage ist
        # mehrere Megabyte, und es gibt je Ansicht genau eine Groesse.
        # Wird die Grenze erreicht, hat sich die Geometrie geaendert
        # (Aufloesung, Ansicht) - dann sind die alten ohnehin tot.
        if (len(self._kartenvorlagen) >= self.KARTE_VORLAGE_MAX
                or self._kartenvorlagen_bytes + groesse
                > self.KARTE_VORLAGE_BYTES):
            self._kartenvorlagen.clear()
            self._kartenvorlagen_bytes = 0
            # Build 320: und die gemerkten Zeiger auf sie gleich mit -
            # siehe zeiger_leerer oben.
            _leerer = self.zeiger_leerer
            if _leerer is not None:
                try:
                    _leerer()
                except Exception:                        # noqa: BLE001
                    pass
        puffer = bytearray(groesse)
        # Der echte Hintergrund an dieser Stelle - EIN C-Aufruf, aus
        # derselben Vorlage, die auch _restore_spuren() benutzt.
        quell_off = y * self.stride + x * 4
        if not self.zeilen_kopierer(puffer, vstride, hg, self.stride,
                                    0, 0, vb * 4, vh, quell_off):
            return None
        # DER TAUSCH. Er laeuft nur auf dem Zeichenfaden (der
        # Schreib-Arbeiter und der Musikfaden fassen fb.buf nicht an),
        # und try/finally stellt in jedem Fall zurueck - auch wenn das
        # Rendern eine Ausnahme wirft. _mv_buf muss mit, sonst zeigt
        # eine gemerkte memoryview danach auf den falschen Puffer; die
        # Flip-Wege bauen sie bei None von selbst neu auf.
        # Build 445: die Vorlage entsteht SOFORT, in ihrem eigenen Puffer -
        # was fuer das Bild gesammelt ist, bleibt solange liegen.
        wartet = (self._auftraege, self._auftrag_halt, self._auftrag_faden)
        self._auftraege = self._auftrag_halt = None
        alt = (self._buf, self.stride, self.width, self.height,
               self._mv_buf)
        try:
            self._buf, self.stride = puffer, vstride
            self.width, self.height = vb, vh
            self._mv_buf = None
            for (stufe, farbe) in self._schattenstufen(versatz,
                                                       schatten_rgb,
                                                       hintergrund_rgb):
                self.rect_rounded_schatten(0, 0, w, h, stufe, farbe, r)
            self.rect_rounded(0, 0, w, h, karte_rgb, r)
            if self._auftraege is not None:
                self.auftraege_raus()
        except Exception:                                # noqa: BLE001
            return None
        finally:
            (self._buf, self.stride, self.width, self.height,
             self._mv_buf) = alt
            (self._auftraege, self._auftrag_halt,
             self._auftrag_faden) = wartet
        eintrag = {"puffer": puffer, "stride": vstride, "b": vb, "h": vh,
                   "teile": {}}
        self._kartenvorlagen[schluessel] = eintrag
        self._kartenvorlagen_bytes += groesse
        return eintrag

    def _karte_teile(self, eintrag, w, versatz, band_hoehe, lueck_rel):
        """Die Kopierstuecke der Vorlage - gemerkt je Aussparung.

        Rueckgabe: Liste von (quell_off, tx, ty, breite_byte, hoehe).

        BUILD 319: EIN VERSATZ STATT EINER memoryview. Bis hierher war
        jedes Stueck eine eigene memoryview mit Versatz, weil
        zeilen_kopieren() in der Quelle immer bei Null anfing. Der
        Docstring an dieser Stelle hat die Gefahr sogar benannt ("der
        Zwischenspeicher dort waere dauernd voll und wuerde sich
        laufend leeren") und sie mit dem Merken der Scheiben fuer
        erledigt gehalten. War sie nicht: auch GEMERKTE Scheiben sind
        vier Objekte, der Zeigerspeicher in fe/art.py hatte sechs
        Plaetze, und drei davon waren schon vergeben. Nachgezaehlt
        wurde er in jedem einzelnen Schritt geleert (siehe dort).

        Jetzt steht hier eine Zahl. Die Vorlage selbst ist EIN Puffer
        und belegt EINEN Platz, gleich wieviele Scheiben und wieviele
        verschiedene Aussparungen es gibt."""
        gemerkt = eintrag["teile"].get(lueck_rel)
        if gemerkt is not None:
            return gemerkt
        if len(eintrag["teile"]) > 16:
            eintrag["teile"].clear()
        vb, vh = eintrag["b"], eintrag["h"]
        if lueck_rel is None:
            kaesten = [(0, 0, vb, vh)]
        else:
            lx, ly, lw, lh = lueck_rel
            # Oben, links, rechts, unten - dieselbe Zerlegung wie im
            # bisherigen Weg, nur in Vorlagen-Koordinaten und ueber die
            # ganze Karte statt nur ueber das Band.
            kaesten = []
            if ly > 0:
                kaesten.append((0, 0, vb, ly))
            if lx > 0:
                kaesten.append((0, ly, lx, lh))
            if lx + lw < vb:
                kaesten.append((lx + lw, ly, vb - lx - lw, lh))
            if ly + lh < vh:
                kaesten.append((0, ly + lh, vb, vh - ly - lh))
        stride = eintrag["stride"]
        teile = []
        for (tx, ty, tw, th) in kaesten:
            if tw <= 0 or th <= 0:
                continue
            teile.append((ty * stride + tx * 4, tx, ty, tw * 4, th))
        eintrag["teile"][lueck_rel] = teile
        return teile

    def _karte_aus_vorlage(self, x, y, w, h, versatz, karte_rgb,
                           schatten_rgb, r, aussparen, band,
                           hintergrund_rgb=None):
        """Die Karte aus der Vorlage kopieren. True, wenn erledigt.

        Die Aussparung wird GENAUSO beschnitten wie im bisherigen Weg
        (auf das Band der geraden Mittelzeilen). Geometrisch waere das
        hier nicht mehr noetig - eine Kopie kennt keine Rundung -, aber
        sie weiter gleich zu behandeln ist der Grund, warum
        tools/diag_kartenvorlage.py beide Wege byteweise vergleichen
        kann. Eine Abweichung im Bild soll von EINER Entscheidung
        kommen (dem weichen Schatten), nicht von zweien."""
        eintrag = self._karte_vorlage(x, y, w, h, versatz, karte_rgb,
                                      schatten_rgb, r, hintergrund_rgb)
        if eintrag is None:
            return False
        lueck_rel = None
        if aussparen:
            _ax, _ay, _aw, _ah = (int(v) for v in aussparen)
            _x1 = max(_ax, x)
            _y1 = max(_ay, band[0])
            _x2 = min(_ax + _aw, x + w)
            _y2 = min(_ay + _ah, band[1])
            if _aw > 0 and _ah > 0 and _x2 > _x1 and _y2 > _y1:
                lueck_rel = (_x1 - x, _y1 - y, _x2 - _x1, _y2 - _y1)
        teile = self._karte_teile(eintrag, w, versatz,
                                  band[1] - band[0], lueck_rel)
        if not teile:
            return False
        stride = eintrag["stride"]
        quelle = eintrag["puffer"]
        for (off, tx, ty, breite_byte, hoehe) in teile:
            if not self.zeilen_malen(quelle, stride, x + tx, y + ty,
                                     breite_byte, hoehe, off):
                # MITTENDRIN GESCHEITERT: der Aufrufer darf jetzt NICHT
                # den alten Weg nehmen und auch nicht einfach
                # weitermachen - ein Teil der Karte steht schon. Also
                # den Rest noch aus der Vorlage holen und True melden;
                # schlaegt auch das fehl, ist libdragend weg, und dann
                # ist alles langsam, nicht nur das hier.
                for (off2, tx2, ty2, b2, h2) in teile:
                    self.zeilen_malen(quelle, stride, x + tx2, y + ty2,
                                      b2, h2, off2)
                return True
        return True

    def rect_rounded_schatten(self, x, y, w, h, versatz, rgb,
                              radius=None, ohne=None):
        """Den SICHTBAREN Teil eines Schlagschattens zeichnen - also den
        abgerundeten Kasten bei (x+versatz, y+versatz) OHNE alles, was
        der gleich grosse Kasten bei (x, y) gleich darueber legt.

        NEU (Build 97). WARUM: der Schatten des Cover-Panels wurde als
        volles Rechteck in Kartengroesse gemalt und danach von der Karte
        fast vollstaendig ueberdeckt. Auf 1080p sind das 769x945 =
        726.705 Bildpunkte, von denen **15.210 (2,1 %) jemals zu sehen
        sind** - der Rest wird im selben Atemzug uebermalt. Gemessen
        kostete das 0,461 ms pro Panel-Aufbau, also 35 % des gesamten
        Panels, fuer nichts.

        Statt die sichtbare Form von Hand als zwei Streifen nachzubauen
        (naheliegend, aber an den vier gerundeten Ecken nicht exakt -
        auch die Karte hat Eckkerben, durch die der Schatten stellenweise
        durchscheint), wird hier Bildzeile fuer Bildzeile gerechnet: der
        Schatten hat in jeder Zeile eine Spanne, die Karte auch, und
        gezeichnet wird die Differenz. Damit ist das Ergebnis
        bitgenau dasselbe wie vorher - nur ohne die verdeckten Punkte.
        Genau das prueft tools/test_cover_panel.py."""
        if w <= 0 or h <= 0 or versatz <= 0:
            return
        if len(self._rectcache) > ROWCACHE_MAX_ENTRIES:
            self._rectcache.clear()

        def gestalt(gx, gy):
            """Position, Groesse und Einzugstabelle eines der beiden
            Kaesten - GENAU so beschnitten, wie rect_rounded() es tut.

            Das ist keine Kosmetik: rect_rounded() beschneidet Breite und
            Hoehe am Bildrand ZUERST und rundet danach - eine am rechten
            Rand abgeschnittene Karte bekommt also eine andere Rundung
            als eine freistehende. Wer das hier nicht nachbildet, malt
            am Bildrand einen anders geformten Schatten. Genau daran ist
            der erste Versuch gescheitert (Test 2)."""
            gx_ = max(0, gx)
            gy_ = max(0, gy)
            gw = min(w, self.width - gx_)
            gh = min(h, self.height - gy_)
            if gw <= 0 or gh <= 0:
                return None
            r = radius
            if r is None:
                r = max(1, min(gw, gh) // 8)
            r = max(0, min(r, gw // 2, gh // 2))
            return (gx_, gy_, gw, gh, r,
                    self._rounded_indents(r) if r > 0 else None)

        schatten = gestalt(x + versatz, y + versatz)
        if schatten is None:
            return
        karte = gestalt(x, y)
        sx, sy, sw, sh, sr, sind = schatten

        def einzug(gestalt_, j):
            if gestalt_ is None:
                return None
            _gx, _gy, gw, gh, r, ind = gestalt_
            if not ind or not (0 <= j < gh):
                return 0 if 0 <= j < gh else None
            if j < r:
                return ind[j]
            if j >= gh - r:
                return ind[gh - 1 - j]
            return 0

        breite = self.width

        # NEU (Build 220): gesammelt statt sofort geschrieben, und am
        # Ende EIN Aufruf nach C - dieselbe Ueberlegung wie bei den Ecken
        # in rect_rounded(). Bei der Boxart-Karte ist der Radius 96, also
        # laufen hier rund 200 Zeilen durch; auf dem Geraet kostet jede
        # als Python-Zuweisung rund 0,009 ms.
        #
        # Die Reihenfolge bleibt erhalten, und die Zeilen ueberlappen
        # sich nicht - das Ergebnis ist deshalb bitgenau dasselbe.
        _gesammelt = []

        def zeile(zy, a, b):
            a = max(a, 0)
            b = min(b, breite)
            if b <= a:
                return
            _gesammelt.append((a, zy, b - a, 1))

        # SCHNELLER WEG fuer den Normalfall: solange beide Kaesten
        # unbeschnitten und gleich geformt sind, ist in jeder Zeile, in
        # der BEIDE gerade verlaufen, genau ein Streifen der Breite
        # `versatz` sichtbar - der rechts neben der Karte. Das sind fast
        # alle Zeilen, und sie gehen in EINEM rect()-Aufruf weg statt in
        # neunhundert Einzelzuweisungen. Ohne diese Abkuerzung war die
        # "sparsame" Fassung gemessen VIERMAL LANGSAMER als das volle
        # Rechteck, das sie ersetzen sollte.
        gerade_von, gerade_bis = None, None
        if (karte is not None and karte[2] == sw and karte[3] == sh
                and karte[4] == sr and (sx, sy) == (x + versatz, y + versatz)
                and (karte[0], karte[1]) == (x, y)):
            gerade_von = sr
            gerade_bis = sh - sr - versatz
            if gerade_bis > gerade_von:
                # ohne= spart die Zeilen aus, die karte_mit_schatten()
                # gleich in EINER Zuweisung zusammen mit der Karte
                # schreibt.
                for a, b in self._ohne_teile(sy + gerade_von,
                                             sy + gerade_bis, ohne):
                    self.rect(sx + sw - versatz, a, versatz, b - a, rgb)
            else:
                gerade_von, gerade_bis = None, None

        # NEU (Build 220): nur ueber die Zeilen laufen, die ueberhaupt
        # etwas zu tun haben.
        #
        # Hier stand "for j in range(sh)" mit einem continue fuer den
        # geraden Mittelteil - bei der Boxart-Karte also 945 Durchlaeufe,
        # von denen rund 750 sofort wieder aussteigen. Die Schleife ist
        # damit fast vollstaendig Leerlauf, und auf dem Geraet kostet
        # jeder Durchlauf trotzdem seinen Python-Rahmen (Aufruf von
        # einzug(), zwei Vergleiche, ein continue).
        #
        # Gemessen auf dem Entwicklungsrechner war die Karte mit allen
        # Flaechen in C GENAUSO teuer wie ganz in Python (1,14 gegen
        # 1,13 ms) - ihre Kosten liegen also nicht im Schreiben, sondern
        # in dieser Schleife. Jetzt werden die beiden Enden einzeln
        # durchlaufen; welche Zeilen dabei herauskommen, ist bitgenau
        # dieselbe Menge (das continue tat nichts anderes).
        if gerade_von is not None:
            _bereich = list(range(0, gerade_von)) + list(range(gerade_bis,
                                                              sh))
        else:
            _bereich = range(sh)

        # EINMAL RECHNEN, DANN MERKEN (Build 271) - siehe
        # _form_merken(). Gebaut wird relativ zu (sx, sy): gestalt()
        # hat beide Kaesten schon ins Bild beschnitten, also kann hier
        # keine Zeile und keine Spalte mehr herausfallen, und die Form
        # haengt nur noch an den Massen.
        def _streifen_bauen():
            for j in _bereich:
                zy = sy + j
                if ohne is not None and ohne[0] <= zy < ohne[1]:
                    continue
                e = einzug(schatten, j)
                s0, s1 = sx + e, sx + sw - e
                if s1 <= s0:
                    continue
                ce = einzug(karte, zy - (karte[1] if karte else 0))
                if karte is None or ce is None:
                    zeile(zy, s0, s1)
                    continue
                cx, _cy, cw = karte[0], karte[1], karte[2]
                zeile(zy, s0, min(s1, cx + ce))
                zeile(zy, max(s0, cx + cw - ce), s1)
            return [(zx - sx, zy_ - sy, zw, zh)
                    for (zx, zy_, zw, zh) in self._zeilen_buendeln(
                        _gesammelt)]

        _rel = self._form_merken(
            ("rund+schatten", sw, sh, sr, versatz,
             None if karte is None else (karte[0] - sx, karte[1] - sy,
                                         karte[2], karte[3], karte[4]),
             None if ohne is None else (ohne[0] - sy, ohne[1] - sy)),
            _streifen_bauen)
        _gesammelt = [(sx + zx, sy + zy_, zw, zh)
                      for (zx, zy_, zw, zh) in _rel]

        # Und jetzt alles auf einmal. Der Rueckfall schreibt genau das,
        # was zeile() vorher direkt geschrieben hat.
        if _gesammelt:
            erledigt = False
            if self._nach_c_viele(sum(z[3] for z in _gesammelt),
                                  sum(z[2] * z[3] for z in _gesammelt),
                                  len(_gesammelt)):
                _f = self._farbwert(self.px(rgb))
                try:
                    erledigt = self._fuellen(
                        tuple((zx, zy_, zw, zh, _f)
                              for (zx, zy_, zw, zh) in _gesammelt))
                except Exception:                        # noqa: BLE001
                    erledigt = False
            if not erledigt:
                stride, buf = self.stride, self.buf
                for (zx, zy_, zw, zh) in _gesammelt:
                    band = self._zeilenband(rgb, zw)
                    o = zy_ * stride + zx * 4
                    for _ in range(zh):
                        buf[o:o + zw * 4] = band
                        o += stride

    def _glas_karte(self, x, y, w, h, rgb, radius, aussparen):
        """Build 499: eine durchsichtige Karte, ohne Schatten. Die Aussparung
        ist hier Pflicht und nicht nur schneller: Wer sie mitgibt, laesst das
        Bild darin stehen (draw_art_panel(), der kurze Weg)."""
        x = max(0, x); y = max(0, y)
        w = min(w, self.width - x); h = min(h, self.height - y)
        if w <= 0 or h <= 0:
            return
        if radius is None:
            radius = max(1, min(w, h) // 8)
        r = max(0, min(radius, w // 2, h // 2))
        if aussparen:
            ax, ay, aw, ah = (int(v) for v in aussparen)
            links, rechts = max(x, ax), min(x + w, ax + aw)
            oben, unten = max(y + r, ay), min(y + h - r, ay + ah)
            if rechts > links and unten > oben:
                self.rect_rounded(x, y, w, h, rgb, r, ohne=(oben, unten))
                GLAS.karte(self, ((x, oben, links - x, unten - oben),
                                  (rechts, oben, x + w - rechts,
                                   unten - oben)))
                return
        self.rect_rounded(x, y, w, h, rgb, r)

    def rect_rounded(self, x, y, w, h, rgb, radius=None, ohne=None):
        """Wie rect(), aber mit abgerundeten Ecken. radius in Pixeln
        (bereits skaliert) - ohne Angabe ein kleiner, dezenter Wert.
        Kostet nur ein paar zusaetzliche, KUERZERE Randzeilen (die
        Eckenrundung), nicht die ganze Flaeche neu - der Mittelteil
        laeuft weiterhin ueber das normale, gecachte rect(). Die
        Einzugstabelle pro Randzeile wird nur einmal pro radius-Wert
        berechnet und mitgecacht, nicht bei jedem Aufruf neu.

        ohne=(ya, yb) (Build 98): diese Bildzeilen NICHT anfassen. Nur
        fuer karte_mit_schatten() gedacht - dort werden Karte und
        Schattenstreifen in den geraden Mittelzeilen in EINER
        Zuweisung geschrieben, und dieser Aufruf muss sie in Ruhe
        lassen. Standardwert None laesst jeden bestehenden Aufrufer
        unveraendert."""
        x = max(0, x); y = max(0, y)
        w = min(w, self.width - x); h = min(h, self.height - y)
        if w <= 0 or h <= 0:
            return
        if radius is None:
            radius = max(1, min(w, h) // 8)
        radius = max(0, min(radius, w // 2, h // 2))
        if radius <= 0:
            # BEHOBEN IN BUILD 299: hier stand nur self.rect(...), und
            # damit war "ohne" bei Radius 0 WIRKUNGSLOS - die Zusage
            # "diese Bildzeilen nicht anfassen" galt also nur fuer
            # gerundete Kaesten.
            #
            # Aufgefallen ist es nicht beim Lesen, sondern weil
            # tools/diag_kartenvorlage.py beide Zeichenwege byteweise
            # verglichen hat: im Fall "Radius 0 mit Aussparung" gingen
            # sie auseinander, und der alte Weg war der falsche. Er
            # malte die ganze Karte und danach die Streifen darum noch
            # einmal - sichtbar war das nie (dieselbe Farbe), bezahlt
            # wurde es trotzdem, und die Aussparung aus Build 234 war
            # an dieser Stelle umsonst.
            #
            # Dass es niemandem auffiel, hat einen Grund: radius=None
            # rechnet immer mindestens 1 heraus (siehe oben), eine
            # ausdrueckliche 0 kommt im Betrieb praktisch nicht vor. Ein
            # Fehler, der nur im unbenutzten Fall auftritt, ist
            # trotzdem einer - und er haette beim naechsten Aufrufer
            # zugeschlagen, der eine 0 uebergibt.
            if ohne is None:
                self.rect(x, y, w, h, rgb)
                return
            ya, yb = ohne
            if ya > y:
                self.rect(x, y, w, min(ya, y + h) - y, rgb)
            if yb < y + h:
                self.rect(x, max(yb, y), w, y + h - max(yb, y), rgb)
            return
        indents = self._rounded_indents(radius)
        # PERFORMANCE-FIX (Nutzerwunsch: "noch mehr Performance rausholen,
        # vor allem HDMI" - echtes Profiling auf echter Hardware zeigte
        # rect_rounded() bei nur 3 Aufrufen pro Bild trotzdem 40-50ms
        # (~15ms PRO Aufruf) - 5-6x teurer als das normale, bereits
        # gecachte rect() (~2.5-3.5ms pro Aufruf). Ursache: die FORM der
        # Rundung (indents) war zwar schon gecacht, aber die
        # eigentlichen PIXEL-ZEILEN dafuer (px * rw) wurden bei JEDEM
        # Aufruf neu berechnet - obwohl sie sich bei gleicher Farbe und
        # gleicher Zeilenbreite nicht aendern. Fix: dieselbe (Farbe,
        # Breite)-Cache-Konvention wie rect() nutzen, im GLEICHEN
        # self._rectcache - Auswahl-Markierung und Cover-Panel-Karte
        # nutzen ueber viele Navigationen hinweg immer wieder dieselben
        # paar (Farbe, Randbreite)-Kombinationen, der Cache greift also
        # praktisch sofort ab dem zweiten Aufruf.
        if len(self._rectcache) > ROWCACHE_MAX_ENTRIES:
            self._rectcache.clear()

        if ohne is None:
            def _ausgespart(_zy):
                return False
        else:
            _oa, _ob = ohne

            def _ausgespart(zy):
                return _oa <= zy < _ob

        # NEU (Build 219, erweitert in Build 220): die Eckenzeilen als EIN
        # Bund nach C, statt eine Python-Zuweisung je Zeile.
        #
        # WARUM DAS NACHGEZOGEN WERDEN MUSSTE: Build 219 hat den
        # MITTELTEIL nach C geholt (er laeuft ueber rect()), die Ecken
        # blieben in Python. Das ist bei einem kleinen Radius auch
        # richtig - bei der Boxart-Karte ist der Radius aber
        # min(w,h)//8 = 96, und dann sind es 192 Zeilen je Aufruf, in
        # der Liste zweimal (Schatten und Karte). Gemessen auf dem
        # Geraet kostet eine solche Zeile rund 0,009 ms, das sind also
        # gut drei Millisekunden je Schritt fuer die Rundung allein.
        #
        # Gesammelt wird in derselben Reihenfolge, in der die Schleife
        # sonst schreibt - das Ergebnis ist bitgenau dasselbe, denn die
        # Zeilen ueberlappen sich nicht.
        # EINMAL RECHNEN, DANN MERKEN (Build 271) - siehe
        # _form_merken(). Gebaut wird relativ zu (x, y); die Pruefung
        # auf den Bildrand ist hier nicht mehr noetig, weil x, y, w
        # und h oben schon beschnitten wurden: y >= 0 und y + h <=
        # self.height, also liegt jede Zeile zwischen y und y+h-1 im
        # Bild. Genau diese Zusage traegt den Cache.
        def _ecken_bauen():
            roh = []
            for i, indent in enumerate(indents):
                rw = w - 2 * indent
                if rw <= 0:
                    continue
                dy_bot = h - 1 - i
                if not _ausgespart(y + i):
                    roh.append((indent, i, rw, 1))
                if dy_bot != i and not _ausgespart(y + dy_bot):
                    roh.append((indent, dy_bot, rw, 1))
            return self._zeilen_buendeln(roh)

        ecken = [(x + ex, y + ey, ew, eh) for (ex, ey, ew, eh)
                 in self._form_merken(
                     ("rund", w, h, radius,
                      None if ohne is None else (ohne[0] - y, ohne[1] - y)),
                     _ecken_bauen)]
        erledigt = False
        if self.hintergrund is not None and rgb == self.glas_panel:
            GLAS.karte(self, ecken, True)
            erledigt = True
        elif ecken and self._nach_c_viele(sum(e[3] for e in ecken),
                                        sum(e[2] * e[3] for e in ecken),
                                        len(ecken)):
            _f = self._farbwert(self.px(rgb))
            try:
                erledigt = self._fuellen(
                    tuple((ex, ey, ew, eh, _f)
                          for (ex, ey, ew, eh) in ecken))
            except Exception:                            # noqa: BLE001
                erledigt = False
        if not erledigt:
            for (ex, ey, ew, eh) in ecken:
                row_key = (rgb, ew)
                row = self._rectcache.get(row_key)
                if row is None:
                    row = self.px(rgb) * ew
                    self._rectcache[row_key] = row
                off = ey * self.stride + ex * 4
                for _ in range(eh):
                    self.buf[off:off + ew * 4] = row
                    off += self.stride
        mid_top = y + radius
        mid_h = h - 2 * radius
        if mid_h > 0:
            if ohne is None:
                self.rect(x, mid_top, w, mid_h, rgb)
            else:
                # Der Mittelteil zerfaellt in bis zu zwei Stuecke.
                ya, yb = ohne
                for a, b in ((mid_top, min(mid_top + mid_h, ya)),
                             (max(mid_top, yb), mid_top + mid_h)):
                    if b > a:
                        self.rect(x, a, w, b - a, rgb)

    @staticmethod
    def schrift_tabelle():
        """Die gerade aktive Tabelle - oder None fuer die eigene.

        Gibt es, damit eine VORSCHAU sie sich merken und am Ende
        zuruecksetzen kann (Build 228, Schriftauswahl). Ohne sie muesste
        der Bildschirm die Einstellung erneut lesen und die Datei
        nochmals laden - und bei einer inzwischen kaputten Datei saehe
        das Frontend nach dem Abbrechen anders aus als davor."""
        return FONT_AKTIV

    def schrift_setzen(self, tabelle):
        """Die aktive 8x8-Tabelle wechseln und die Zwischenspeicher
        leeren.

        DIE ZWEITE HAELFTE IST DER PUNKT: _glyphcache und _textcache
        halten FERTIG GERECHNETE Bildpunkte. Wird nur die Tabelle
        getauscht, bleibt jeder schon einmal gezeichnete Text in der
        alten Schrift stehen - und zwar genau die haeufigen Texte, denn
        die liegen sicher im Zwischenspeicher. Das saehe aus wie ein
        halb umgestelltes Frontend und waere schwer zu finden.

        DRITTER UND VIERTER ZWISCHENSPEICHER (Build 227): _GLYPHBYTES
        haelt die Schriftbytes je Zeichen, _text_einmal die Schluessel,
        die schon einmal ueber C gezeichnet wurden. Beide haengen
        genauso an der Schrift wie die zwei darueber."""
        global FONT_AKTIV
        if tabelle is FONT_AKTIV:
            return False
        FONT_AKTIV = tabelle
        self._glyphcache.clear()
        self._textcache.clear()
        del self._textcache_order[:]
        _GLYPHBYTES.clear()
        self._text_einmal.clear()
        return True

    def _glyph_row(self, bits, scale, fg, bg):
        key = (bits, scale, fg, bg)
        row = self._glyphcache.get(key)
        if row is None:
            f = self.px(fg); b = self.px(bg)
            row = b"".join((f if bits >> i & 1 else b) * scale for i in range(8))
            self._glyphcache[key] = row
        return row

    def _text_strip(self, s, scale, fg, bg, cachen=True):
        """Fertigen Pixel-Streifen fuer eine komplette Textzeile liefern -
        aus dem Cache, oder einmal gebaut und dort abgelegt. Rueckgabe ist
        eine Liste von 8*scale Byte-Zeilen.

        Ganze Text-Zeile cachen: Beim Scrollen/Neuzeichnen sind die
        meisten Labels bereits bekannt (Spieltitel, Menuepunkte usw.) -
        dann reicht ein fertiger Streifen zum Blitten, statt jedes Mal
        wieder Buchstabe fuer Buchstabe (und Zeile fuer Zeile pro
        Buchstabe) zusammenzusetzen. Groesster Hebel bei den reinen
        Zeichenkosten, siehe Kopfkommentar-Changelog.

        AUSGELAGERT aus text() (wo dieser Block frueher direkt stand),
        damit text() UND text_window() sich denselben Cache-Eintrag
        teilen koennen - die ausfuehrliche Begruendung dafuer steht bei
        text_window()."""
        key = (s, scale, fg, bg)
        strip = self._textcache.get(key)
        if strip is None:
            self._textcache_misses += 1
            # cachen=False (Build 141): fuer Text, der GARANTIERT nur
            # einmal vorkommt - die Spielbeschreibung in der Galerie.
            # Jede ihrer Zeilen ist ein eigener Satz; ein Eintrag dafuer
            # wird nie wieder getroffen, verdraengt aber einen, der
            # getroffen wuerde. Im Profil des Nutzers standen 502
            # Fehltreffer bei 78,7 % Trefferquote. Gebaut wird der
            # Streifen natuerlich trotzdem - er wandert nur nicht in
            # den Cache. Dieselbe Ueberlegung wie bei text_window()
            # fuer die Laufschrift, nur andersherum geloest.
            # PERFORMANCE-FIX (Nutzer-Rueckmeldung: "muss unter HDMI
            # fluessiger laufen" - diesmal aus einer gezielten Messung
            # statt aus einer Vermutung). Der TEXTCACHE-Mitschnitt von
            # echter Hardware zeigte eine Trefferquote von 83-85% - gut
            # aussehend, aber entscheidend ist, was ein FEHLTREFFER
            # kostet: nachgemessen ist er 45x so teuer wie ein Treffer
            # (0.45ms gegen 0.010ms bei einem 40-Zeichen-Titel). Die
            # verbleibenden 15-17% Fehltreffer verursachen dadurch rund
            # 90% der gesamten text()-Zeit - genau die 34-74ms, die im
            # echten Profiling unter draw_page_items() auftauchten. Nicht
            # die Trefferquote war also das Problem, sondern der Preis
            # pro Fehltreffer.
            #
            # Der Streifen entsteht jetzt mit 8 b"".join()-Aufrufen (einer
            # je Glyphenzeile, ueber alle Zeichen auf einmal) statt mit
            # len(s)*8*scale einzelnen Slice-Zuweisungen in vorab
            # angelegte Bytearrays - bei einem 40-Zeichen-Titel auf HDMI
            # (scale=3) also 8 statt 960 Einzeloperationen, und ohne die
            # anschliessende komplette bytes()-Zweitkopie aller Zeilen.
            # Ausserdem sind die scale Wiederholungen EINER Glyphenzeile
            # zwangslaeufig identisch - sie referenzieren deshalb dasselbe
            # unveraenderliche bytes-Objekt, statt es scale-mal zu
            # kopieren (nur lesend genutzt, siehe Blit-Schleife unten).
            #
            # Gemessen: Listenzeile (40 Zeichen, scale=3) 0.382ms ->
            # 0.116ms (3.3x), Kopfzeile (scale=6) 0.243ms -> 0.049ms
            # (5.0x); Speicherbedarf pro Cache-Eintrag bei scale=3 von
            # 90KB auf 30KB (3x weniger, entlastet zusaetzlich das
            # _TEXTCACHE_LIMIT bei langen Sitzungen). Das ERGEBNIS ist
            # dabei bitgenau dasselbe wie vorher - geprueft mit 580
            # Byte-Vergleichen (kompletter ASCII- UND Latin-1-Bereich,
            # der "?"-Rueckfall ausserhalb davon, die Grenzfaelle der
            # Bereichspruefung, alle Skalierungen, 300 Zufallstexte)
            # sowie einem Vorher/Nachher-Vergleich von 40 komplett
            # gerenderten Bildschirmseiten (CRT und HDMI, inkl. einem
            # vollen Schimmer-Zyklus) - 0 Abweichungen.
            #
            # Die Font-Zuordnung passiert jetzt einmal PRO ZEICHEN statt
            # einmal pro Zeichen UND Glyphenzeile (vorher 8x redundant).
            # NEU (uebernommen von TheRealSutefan - Latin-1-Ergaenzung,
            # gleiches 8x8-Format wie FONT8X8): Umlaute/Akzente (ä/ö/ü/ß
            # usw.) wurden bisher als "?" dargestellt. FONT_EXTRA deckt
            # den Latin-1-Bereich 0xA0-0xFF ab; alles ausserhalb bleibt
            # beim bisherigen "?"-Rueckfall.
            glyphs = []
            _f8 = FONT_AKTIV or FONT8X8
            for ch in s:
                code = ord(ERSATZ.get(ch, ch))
                if code <= 127:
                    glyphs.append((_f8, code * 8))
                elif 0xA0 <= code <= 0xFF:
                    # UMLAUTE KOMMEN IMMER AUS UNSERER EIGENEN TABELLE,
                    # auch wenn eine MiSTer-Schrift gewaehlt ist: eine
                    # .pf-Datei hat 96 Zeichen und endet bei 0x7F. Ohne
                    # diese Zeile stuenden "Koenig der Loewen" und jeder
                    # zweite deutsche Titel voller Fragezeichen da.
                    glyphs.append((FONT_EXTRA, (code - 0xA0) * 8))
                else:
                    glyphs.append((_f8, 0x3F * 8))
            _glyph_row = self._glyph_row
            strip = []
            for gy in range(8):
                grow = b"".join([_glyph_row(_fnt[_base + gy], scale, fg, bg)
                                 for _fnt, _base in glyphs])
                for _rep in range(scale):
                    strip.append(grow)
            if cachen:
                self._textcache[key] = strip
                self._textcache_order.append(key)
                if len(self._textcache_order) > self._TEXTCACHE_LIMIT:
                    self._textcache_evictions += 1
                    self._textcache.pop(self._textcache_order.pop(0), None)
        else:
            self._textcache_hits += 1
        return strip

    def text_viele(self, auftraege):
        """Mehrere Textzeilen in EINEM Sprung nach C zeichnen.

        auftraege: Folge von (x, y, s, scale, fg, bg) - fg und bg sind
        Farbtupel wie bei text(), nicht None.

        WARUM GEBUENDELT, und das ist nach Build 221 der ganze Punkt:
        ein Sprung nach C kostet auf dem DE10-Nano rund eine
        Millisekunde. Die acht Zeilen unter dem Cover (Titel und
        Datenzeilen) einzeln waeren acht Millisekunden allein an
        Aufrufen - zusammen ist es eine.

        Rueckgabe True, wenn C es erledigt hat. Bei False hat sich
        NICHTS veraendert, und der Aufrufer muss selbst zeichnen -
        deshalb darf diese Methode nichts halb erledigen.

        DAS ABSCHNEIDEN AM RECHTEN RAND macht C, mit genau derselben
        Regel wie text() (maxch = (Breite - x) // cw). Stuende sie hier
        noch einmal, waere sie zweimal da und liefe irgendwann
        auseinander - tools/test_text_in_c.py vergleicht Byte fuer
        Byte."""
        if self.hintergrund is not None and self.glas_panel is not None \
                and any(a[5] == C_BG or a[5] == self.glas_panel
                        for a in auftraege):
            for a in auftraege:
                self.text(*a)
            return True
        if self.text_zeichner is None or not auftraege:
            return False
        if (self.auftrag_ausfuehrer is not None
                and all(1 <= a[3] <= 64 for a in auftraege)):
            for x, y, s, scale, fg, bg in auftraege:
                if s:
                    g = _glyphbytes(s)
                    self._auftrag((4, x, y, len(s), scale,
                                   self.adresse_von(g), len(g),
                                   self._farbwert(self.px(fg)),
                                   self._farbwert(self.px(bg))), g)
            return True
        try:
            teile = []
            jobs = []
            off = 0                       # in ZEICHEN
            for x, y, s, scale, fg, bg in auftraege:
                if not s:
                    continue
                g = _glyphbytes(s)
                teile.append(g)
                jobs.append((x, y, off, len(s), scale,
                             self._farbwert(self.px(fg)),
                             self._farbwert(self.px(bg))))
                off += len(s)
            if not jobs:
                return True               # nichts zu tun ist erledigt
            return bool(self.text_zeichner(
                self.buf, self.stride, len(self.buf), self.width,
                self.height, b"".join(teile), jobs))
        except Exception:                                # noqa: BLE001
            return False

    def _text_nach_c(self, zeichen, scale):
        """Lohnt der Sprung nach C fuer einen Streifen dieser Groesse?

        Gezaehlt werden die Punkte des fertigen Textes: Zeichen mal
        8*scale breit, 8*scale hoch. Die Begruendung der Schwelle steht
        bei TEXT_C_MIN_PUNKTE."""
        if self.text_zeichner is None:
            return False
        if self.auftrag_ausfuehrer is not None:
            return True          # gesammelt kostet es keinen Sprung
        return zeichen * 8 * scale * 8 * scale >= self.TEXT_C_MIN_PUNKTE

    def text(self, x, y, s, scale=2, fg=None, bg=None, cachen=True):
        if fg is None:
            fg = C_TEXT
        if bg is None:
            bg = C_BG
        cw = 8 * scale
        if y + 8 * scale > self.height or y < 0 or x < 0:
            return
        # Nur so viele Zeichen wie auf den Schirm passen - identischer
        # Abschneidepunkt wie die alte, zeichenweise Fassung (die bei
        # gx + cw > self.width abgebrochen hat), nur vorab statt
        # mitten in der Schleife berechnet.
        maxch = (self.width - x) // cw
        if maxch <= 0:
            return
        if len(s) > maxch:
            s = s[:maxch]
        if not s:
            return
        if self._glas_text(x, y, s, scale, fg, bg):
            return
        # DER ERSTE AUFTRITT GEHT NACH C (Build 227), und zwar OHNE
        # Streifen und ohne Cache-Eintrag. Beim Scrollen ist das der
        # Normalfall: jeder Schritt zeigt einen anderen Titel und andere
        # Datenzeilen, der Textcache kann dort prinzipiell kaum greifen,
        # und ein Fehltreffer ist auf dem Geraet um ein Vielfaches
        # teurer als der Sprung nach C.
        #
        # WER ZWEIMAL KOMMT, BEKOMMT SEINEN STREIFEN. Menuepunkte,
        # Kopfzeilen, Spaltenueberschriften - alles, was bei jedem Bild
        # wieder da ist - faellt beim zweiten Mal in den Weg darunter,
        # wird gecacht und kostet danach nur noch die Blit-Schleife, und
        # die ist billiger als ein C-Aufruf.
        #
        # cachen=False (die Beschreibung in der Galerie) geht IMMER nach
        # C: diese Zeilen kommen kein zweites Mal vor.
        if self.auftrag_ausfuehrer is not None and self.text_viele(
                ((x, y, s, scale, fg, bg),)):
            return                              # Build 445
        schluessel = (s, scale, fg, bg)
        if schluessel not in self._textcache:
            if ((not cachen or schluessel not in self._text_einmal)
                    and self._text_nach_c(len(s), scale)):
                if self.text_viele(((x, y, s, scale, fg, bg),)):
                    if cachen:
                        if len(self._text_einmal) >= self.TEXT_EINMAL_MAX:
                            self._text_einmal.clear()
                        self._text_einmal.add(schluessel)
                    return
        strip = self._text_strip(s, scale, fg, bg, cachen)
        w4 = len(strip[0])
        xo = x * 4
        # GEAENDERT (Build 132): memoryview auf das Ziel.
        #
        # Im DRAGEND_PROFILE des Nutzers stand text() mit 13 ms EIGENER
        # Zeit (tottime) bei 21 Aufrufen - also nicht im Aufbauen des
        # Streifens, sondern in genau dieser Schleife. Bei Schriftgroesse
        # 3 sind das 24 Zeilen je Aufruf, rund 500 Zuweisungen je
        # Seitenaufbau.
        #
        # "self.buf[off:off+w4] = row" auf einem bytearray muss den
        # allgemeinen Fall abdecken, in dem sich die Laenge aendert und
        # der Puffer wachsen oder schrumpfen koennte. Auf einem
        # memoryview ist die Groesse fest - es bleibt reines Kopieren.
        # Gemessen 0.008 -> 0.005 ms je Aufruf bei warmem Streifen-Cache.
        ziel = memoryview(self.buf)
        for i, row in enumerate(strip):
            off = (y + i) * self.stride + xo
            ziel[off:off + w4] = row

    def _glas_text(self, x, y, s, scale, fg, bg):
        """Build 499: Schrift ohne Kasten. False: hier wie immer."""
        if self.hintergrund is None or self.glas_panel is None:
            return False
        karte = bg == self.glas_panel
        if not karte and bg != C_BG:
            return False
        GLAS.schrift(self, x, y, s, scale, fg, karte, _glyphbytes)
        return True

    def texte(self, zeilen):
        """BUILD 461: mehrere Texte, dieselben Bildpunkte wie text() fuer
        jeden einzeln. zeilen: (x, y, s, scale, fg, bg) - alle Angaben
        noetig. Am Rand schneidet C nach derselben Regel ab wie text()."""
        if self.auftrag_ausfuehrer is not None and self.text_viele(zeilen):
            return
        for x, y, s, k, f, b in zeilen:
            self.text(x, y, s, k, f, b)

    # Obergrenze fuer text_window(): laengere Texte werden NICHT am Stueck
    # gecacht, sondern fallen auf das bisherige Verhalten zurueck (nur den
    # sichtbaren Ausschnitt rendern). Grosszuegig gewaehlt - echte
    # Spieltitel liegen weit darunter -, verhindert aber, dass ein
    # pathologisch langer Name einen entsprechend breiten Streifen anlegt.
    TEXT_WINDOW_MAX_CHARS = 300

    def text_window(self, x, y, full, off, maxc, scale=2, fg=None, bg=None):
        """Einen AUSSCHNITT von `full` zeichnen (maxc Zeichen ab Zeichen
        `off`) - gedacht fuer die Laufschrift der markierten Zeile.

        PERFORMANCE-FIX (Nutzer-Rueckmeldung: "Scrollen soll butterweich
        sein" - die Ursache wurde erst durch eine gezielte Messung
        gefunden, nicht durch Codelesen). Die Laufschrift rueckt alle
        0.18s um ein Zeichen weiter und zeichnete dafuer bisher den
        Teilstring full[off:off+maxc] - fuer den Text-Cache ist das jedes
        Mal ein voellig neuer Schluessel, also ein GARANTIERTER
        Fehltreffer im Sekundentakt, dauerhaft, auch wenn man einfach nur
        stillsteht. Nachgemessen an einem typischen langen Titel: 23
        Fehltreffer und 23 Cache-Eintraege fuer einen EINZIGEN Titel bei
        einer Trefferquote von 86.1% - das deckt sich fast exakt mit den
        83-85%, die auf echter Hardware gemessen wurden, und erklaert
        damit den Hauptteil der dortigen Fehltreffer.

        Da jedes Zeichen im fertigen Streifen exakt cw*4 Bytes an fester
        Position belegt (keine Unterschneidung), IST der Ausschnitt ab
        Zeichen `off` schlicht ein Byte-Bereich des Streifens fuer den
        VOLLEN Titel. Der volle Titel wird deshalb EINMAL gerendert und
        danach nur noch ein Fenster daraus geblittet - aus 23 teuren
        Neu-Renderings werden 3 (eines je Schimmer-Stufe), alles Weitere
        sind reine Kopien. Das Ergebnis ist bitgenau dasselbe wie vorher,
        geprueft ueber 10576 Laufschrift-Positionen (44 Titel inklusive
        Umlauten, alle Skalierungen, mehrere Farbkombinationen)."""
        if fg is None:
            fg = C_TEXT
        if bg is None:
            bg = C_BG
        cw = 8 * scale
        if y + 8 * scale > self.height or y < 0 or x < 0:
            return
        maxch = (self.width - x) // cw
        if maxch <= 0 or maxc <= 0 or not full:
            return
        # Nie mehr Zeichen zeichnen als auf den Schirm passen - dieselbe
        # Abschneide-Regel wie in text().
        maxc = min(maxc, maxch)
        if len(full) > self.TEXT_WINDOW_MAX_CHARS or (
                self.hintergrund is not None and self.glas_panel is not None
                and (bg == C_BG or bg == self.glas_panel)):
            # Rueckfall auf das bisherige Verhalten, siehe Obergrenze oben.
            off = max(0, min(off, max(0, len(full) - maxc)))
            self.text(x, y, full[off:off + maxc], scale, fg, bg)
            return
        # DERSELBE ERSTE AUFTRITT WIE IN text() (Build 227): solange es
        # den Streifen des vollen Titels noch nicht gibt, zeichnet C
        # schlicht den sichtbaren Ausschnitt. Beim zweiten Mal wird der
        # Streifen gebaut - und ab dann greift wieder das, wofuer es
        # text_window() ueberhaupt gibt: die Laufschrift rueckt im
        # fertigen Streifen nur ihr Fenster weiter.
        if self.auftrag_ausfuehrer is not None:
            o = max(0, min(off, max(0, len(full) - maxc)))
            if self.text_viele(((x, y, full[o:o + maxc], scale, fg, bg),)):
                return                          # Build 445
        schluessel = (full, scale, fg, bg)
        if (schluessel not in self._textcache
                and schluessel not in self._text_einmal):
            o = max(0, min(off, max(0, len(full) - maxc)))
            teil = full[o:o + maxc]
            if teil and self._text_nach_c(len(teil), scale):
                if self.text_viele(((x, y, teil, scale, fg, bg),)):
                    if len(self._text_einmal) >= self.TEXT_EINMAL_MAX:
                        self._text_einmal.clear()
                    self._text_einmal.add(schluessel)
                    return
        strip = self._text_strip(full, scale, fg, bg)
        total = len(strip[0]) // (cw * 4)
        off = max(0, min(off, max(0, total - maxc)))
        b0 = off * cw * 4
        b1 = min(b0 + maxc * cw * 4, len(strip[0]))
        if b1 <= b0:
            return
        n = b1 - b0
        xo = x * 4
        for i, row in enumerate(strip):
            o = (y + i) * self.stride + xo
            self.buf[o:o + n] = row[b0:b1]

    # ------------------------------------------------------------------
    # BUILD 445: EIN ZEICHENSCHRITT, EIN AUFTRAG
    # ------------------------------------------------------------------
    #
    # Ein Schritt in der Galerie sind rund zwanzig Spruenge nach C (jeder
    # kostet auf dem Geraet etwa eine halbe Millisekunde, bevor er etwas
    # tut), und viele Bildpunkte werden dabei mehrfach geschrieben. Jetzt
    # wird der Schritt GESAMMELT und beim Flip in einem Zug gezeichnet -
    # die ausfuehrliche Begruendung steht in c/dragend.c bei
    # auftraege_ausfuehren().
    #
    # DIE EINE REGEL, die das sicher macht: `buf` ist eine Eigenschaft.
    # Wer den Puffer anfasst - lesen, vergleichen, von Hand
    # hineinschreiben -, loest vorher aus, was noch aussteht. Es kann also
    # niemand einen halben Stand sehen. Die Zeichenwege, die sammeln,
    # benutzen `_buf` und fassen ihn dabei nicht an.
    #
    # Ausgeloest wird nur im Faden, der zeichnet. Der Spiegel fuer den
    # Stream liest den Puffer in einem eigenen Faden, nach einem Flip - da
    # steht nichts mehr aus.
    #
    # `auftrag_ausfuehrer` und `adresse_von` setzt frontend.py, wenn die
    # geladene libdragend das kann. Ohne sie ist alles wie vorher.
    auftrag_ausfuehrer = None
    adresse_von = None
    _buf = None
    _auftraege = None          # array "q" - oder None: es steht nichts aus
    _auftrag_halt = None       # haelt die Quellen fest, bis gezeichnet ist
    _auftrag_faden = 0
    # So viele Werte (neun je Auftrag) sammeln sich hoechstens an.
    AUFTRAG_MAX = 9 * 4000

    @property
    def buf(self):
        if self._auftraege is not None:
            self.auftraege_raus()
        return self._buf

    @buf.setter
    def buf(self, puffer):
        # Was fuer den alten Puffer noch aussteht, gehoert auch dorthin.
        if self._auftraege is not None:
            self.auftraege_raus()
        self._buf = puffer

    def _auftrag(self, werte, quelle=None):
        a = self._auftraege
        if a is None:
            a = self._auftraege = _feld("q")
            self._auftrag_halt = []
            self._auftrag_faden = threading.get_ident()
        a.extend(werte)
        if quelle is not None:
            self._auftrag_halt.append(quelle)
        if len(a) >= self.AUFTRAG_MAX:
            self.auftraege_raus()

    def auftraege_raus(self, flips=()):
        """Alles Gesammelte jetzt zeichnen - und, wenn flips genannt sind,
        diese Rechtecke im selben Zug auf den Schirm. True, wenn C es
        erledigt hat."""
        a = self._auftraege
        if a is None:
            return not flips
        if self._auftrag_faden != threading.get_ident():
            return False
        halt, self._auftrag_halt = self._auftrag_halt, None
        self._auftraege = None
        ok = self.auftrag_ausfuehrer is not None and bool(
            self.auftrag_ausfuehrer(
                self._buf, self.stride, self.height, self.width, a,
                self.mm if flips else None, flips))
        del halt
        if not ok:
            # Darf nicht vorkommen - und wenn doch: ab jetzt einzeln wie
            # frueher, und das naechste Bild wird ganz neu aufgebaut.
            LOG("Zeichnen am Stueck geht hier nicht - ab jetzt einzeln")
            type(self).auftrag_ausfuehrer = None
            self.mark_full_redraw()
        return ok

    def _in_einem_zug(self):
        """Duerfen Zeichnen und Flip zusammen laufen? Nicht mit Lochmaske -
        die liegt nur auf dem Schirm, nie im Puffer."""
        return (self._auftraege is not None and self.maske is None
                and self._auftrag_faden == threading.get_ident())

    def sammle_kopie(self, vorlage, rechtecke):
        """Rechtecke aus einer Vorlage im selben Raster wie der Puffer
        (der Hintergrund). False: hier wird nicht gesammelt."""
        if self.auftrag_ausfuehrer is None or self.rechteck_kopierer is None:
            return False
        adr = self.adresse_von(vorlage)
        if adr is None:
            return False
        n = len(vorlage)
        werte = []
        for (x, y, w, h) in rechtecke:
            werte += (1, x, y, w, h, adr, n, 0, 0)
        self._auftrag(werte, vorlage)
        return True

    def zeilen_malen(self, quelle, schritt, x, y, breite, hoehe,
                     quell_off=0):
        """Ein dicht gepacktes Bild in den Puffer (breite in BYTE) - wie
        zeilen_kopieren() in fe/art.py, aber gesammelt, wenn es geht."""
        if self.zeilen_kopierer is None:
            return False
        if (self.auftrag_ausfuehrer is not None and breite > 0 and hoehe > 0
                and x >= 0 and y >= 0 and schritt > 0
                and 0 <= quell_off < len(quelle)):
            adr = self.adresse_von(quelle)
            if adr is not None:
                self._auftrag((2, x, y, breite, hoehe, adr + quell_off,
                               schritt, len(quelle) - quell_off, 0), quelle)
                return True
        return self.zeilen_kopierer(self.buf, self.stride, quelle, schritt,
                                    x, y, breite, hoehe, quell_off)

    def _fuellen(self, liste):
        """Rechtecke (x, y, w, h, Farbwert) fuellen. False: der Aufrufer
        zeichnet selbst."""
        if self.flaechen_fueller is None:
            return False
        if self.auftrag_ausfuehrer is not None:
            werte = []
            for (x, y, w, h, farbe) in liste:
                werte += (3, x, y, w, h, farbe, 0, 0, 0)
            self._auftrag(werte)
            return True
        return bool(self.flaechen_fueller(
            self.buf, self.stride, self.height, len(self._buf), liste))

    def _flip_merken(self, bereich):
        """Build 374: einen Flip ins Protokoll (flip_gen ist da schon
        hochgezaehlt). bereich: None (alles), ein Rechteck (x, y, w, h)
        oder eine Liste davon."""
        log = self.flip_log
        if log is None:
            log = self.flip_log = []
        if bereich is None or isinstance(bereich, tuple):
            log.append((self.flip_gen, bereich))
        else:
            log.append((self.flip_gen, list(bereich)))
        if len(log) > self.FLIP_LOG_MAX:
            del log[:len(log) - self.FLIP_LOG_MAX]

    def geflippt_seit(self, gen):
        """Build 374: welche Bereiche seit flip_gen gen geflippt wurden -
        eine Liste von Rechtecken, oder None, wenn darunter ein Vollbild
        war oder das Protokoll nicht so weit zurueckreicht."""
        if self.flip_gen <= gen:
            return []
        log = self.flip_log or []
        if not log or log[0][0] > gen + 1:
            return None
        raus = []
        for g, b in log:
            if g <= gen:
                continue
            if b is None:
                return None
            if isinstance(b, tuple):
                raus.append(b)
            else:
                raus.extend(b)
        return raus

    def _vor_flip(self):
        """Build 371 (Weihnachts-Schnee, der beim Druecken liegen bleibt).

        Das Frontend kann hier EINMAL etwas einhaengen, das unmittelbar
        vor dem naechsten Flip laeuft - gleich welcher der drei. Es darf
        dabei in den Puffer zeichnen und Rechtecke zurueckgeben, die
        zusaetzlich auf den Schirm muessen. Wozu: der Schnee wird vor
        einem Neuzeichnen nur im PUFFER weggeraeumt und vor dem Flip an
        derselben Stelle wieder eingesetzt - auf dem Schirm ist er nie
        weg. Ist Einsetzen nicht erlaubt (ein Fenster, eine andere
        Seite), kommen die geraeumten Stellen als Rechtecke zurueck,
        und der Schirm wird an ihnen sauber.

        Ein Fehler darin darf kein Bild kosten: dann eben ohne."""
        haken = self.vor_flip
        if haken is None:
            return ()
        self.vor_flip = None
        try:
            return tuple(haken() or ())
        except Exception:                                # noqa: BLE001
            return ()

    def flip(self, skip_vsync=False):
        # Build 371: siehe _vor_flip(). Ein Vollbild kopiert ohnehin
        # alles, die Rechtecke braucht es hier nicht.
        self._vor_flip()
        # Erst auf den Vertical-Blank warten (falls unterstuetzt), DANN
        # schreiben - vermeidet Tearing bei der grossen Vollbild-Kopie.
        #
        # NEUES FEATURE (Nutzerwunsch: "kann man das Vsync-Warten waehrend
        # des Scrollens weglassen, um schneller zu werden?" - AUSDRUECKLICH
        # als Kompromiss erklaert und vom Nutzer angefragt, nicht von mir
        # unilateral entschieden): skip_vsync=True ueberspringt das Warten
        # bewusst - spart die gemessenen 8-17ms auf echter Hardware, aber
        # mit echtem Bildriss-Risiko (Tearing), da der naechste Bildaufbau
        # dann NICHT mehr zwingend mit dem Monitor-Bildwechsel
        # synchronisiert ist. Der Aufrufer (siehe fast_scroll_enabled() in
        # fe/settings.py, verwendet in frontend.py) entscheidet gezielt UND
        # NUR waehrend aktiven Scrollens - im Ruhezustand bleibt Vsync
        # immer aktiv. Standardwert False haelt jeden bestehenden
        # Aufrufer automatisch beim bisherigen, sicheren Verhalten.
        #
        # Build 445: gezeichnet wird VOR dem Warten - die Zeit bis zum
        # Bildwechsel ist sonst verschenkt.
        if self._auftraege is not None:
            self.auftraege_raus()
        if not skip_vsync:
            self._wait_vsync()
        # Nach dem Warten, unmittelbar vor dem Schreiben: so ist das
        # beobachtete Fenster so gross wie moeglich.
        if self._rueck_proben is not None:
            self._rueckleser_pruefen()
        if self.haeppchen > 1:
            self._flip_haeppchenweise()
        else:
            # Direkte Slice-Zuweisung: mmap nimmt das bytearray ohne die
            # teure bytes()-Zwischenkopie (auf 1080p ~8 MB pro Frame).
            # Mit Maske geht es ueber C, sonst waere das Vollbild die
            # einzige Stelle ohne Effekt (Build 226).
            if not self._maske_kopieren(((0, 0, self.width, self.height),)):
                self.mm[:] = self.buf
        # BUILD 198: ein Vollbild schreibt ohnehin alles - hier ist
        # nichts zu pruefen und nichts zu reparieren, nur der Sollwert
        # des Waechters gehoert aufgefrischt. Ohne das meldete der
        # naechste Teil-Flip das eben selbst geschriebene Bild als
        # fremd, und zwar bei jedem Seitenaufbau.
        if self._waechter_an:
            self._waechter_merken()
        if self._rueck_proben is not None:
            self._rueckleser_merken()
        self.flip_gen += 1
        self._flip_merken(None)      # Build 374

    def _flip_haeppchenweise(self):
        """Dasselbe Bild, aber in mehreren Stuecken statt in einem Zug.

        NEU (Build 181) - ein MESSGEGENSTAND, kein Feature. Standard
        ist aus, siehe FLIP_HAEPPCHEN_FLAG in fe/settings.py.

        WORUM ES GEHT

        Bei 1920x1080 blitzt achtmal je Minute MiSTers eigenes
        Menuebild durch, je ein bis zwei Bilder lang, jedes Mal dicht
        an einem Scrollschritt. Bei halber Aufloesung nicht.
        Nachgemessen (zuck_probe.py, zwei Abschnitte): MiSTer wacht
        dabei nicht oefter auf als im Leerlauf - er zeichnet also
        nicht dazwischen. Unsere Ebene faellt kurz aus.

        DIE VERMUTUNG, DIE HIER GEPRUEFT WIRD

        ARM und FPGA teilen sich beim DE10-Nano denselben Speicher.
        Ein Vollbild sind 7,9 MB, und die schreiben wir in EINEM Zug -
        gemessen 12,6 ms, also fast eine ganze Bildperiode am Stueck.
        Bekommt der Scaler in dieser Zeit seine Zeilen nicht
        rechtzeitig, faellt unsere Ebene weg. Bei halber Aufloesung
        ist es ein Viertel davon, und es passt in die Luecken.

        Trifft das zu, muss es besser werden, wenn derselbe Inhalt in
        Haeppchen mit Atempausen dazwischen geschrieben wird. Trifft
        es nicht zu, aendert sich nichts - und wir sind eine
        Moeglichkeit los. Beides ist ein Ergebnis.

        WARUM MEMORYVIEW

        self.mm[a:b] = self.buf[a:b] waere der naheliegende Weg und
        der falsche: das Stueck rechts erzeugt jedes Mal eine KOPIE
        des Ausschnitts. Bei sechzehn Haeppchen waeren das sechzehn
        Zwischenkopien von je einem halben Megabyte - die Messung
        haette dann vor allem den Mehraufwand gemessen, den sie selbst
        verursacht. Ueber memoryview geht es ohne Zwischenkopie."""
        n = self.haeppchen
        schritt = ((self.size + n - 1) // n + 3) & ~3    # 4-Byte-Raster
        ziel, quelle = self._mv_mm, self._mv_buf
        pause = self.haeppchen_pause
        pos = 0
        while pos < self.size:
            ende = pos + schritt
            if ende > self.size:
                ende = self.size
            ziel[pos:ende] = quelle[pos:ende]
            pos = ende
            if pause and pos < self.size:
                time.sleep(pause)

    def flip_rows(self, y, h, skip_vsync=False):
        """Nur einen Zeilenbereich auf den Schirm bringen (Laufschrift).
        skip_vsync: siehe ausfuehrlichen Kommentar bei flip()."""
        # Build 371: siehe _vor_flip() - was ausserhalb des Bandes liegt,
        # geht als Rechtecke hinterher (vorher, die Reihenfolge ist
        # gleich: beides kommt aus dem Puffer).
        _extra = self._vor_flip()
        if _extra:
            self.flip_rechtecke(_extra, skip_vsync=True)
        y0 = max(0, y)
        y1 = min(self.height, y + h)
        if y1 <= y0:
            return
        # Build 445: wird nicht gewartet, geht beides in einem Zug (weiter
        # unten). Sonst zuerst zeichnen, dann warten - wie in flip().
        zusammen = skip_vsync and self._in_einem_zug()
        if not zusammen and self._auftraege is not None:
            self.auftraege_raus()
        if not skip_vsync:
            self._wait_vsync()
        off = y0 * self.stride
        end = y1 * self.stride
        # BUILD 198: erst nachsehen, ob auf dem Schirm ueberhaupt noch
        # unser Bild steht - siehe _waechter_pruefen() fuer den Fund.
        # VOR dem Schreiben, nicht danach: steht dort etwas Fremdes,
        # wird gleich alles kopiert statt nur das Band, und das ist EIN
        # Schreibvorgang statt zwei.
        if self._waechter_an and self._waechter_pruefen():
            jetzt = time.monotonic()
            if jetzt - self._waechter_letzte >= self.WAECHTER_TAKT:
                self._waechter_letzte = jetzt
                self._waechter_repariert += 1
                if not self._maske_kopieren(
                        ((0, 0, self.width, self.height),)):
                    self.mm[:] = self.buf
                self._waechter_merken()
                if self._rueck_proben is not None:
                    self._rueckleser_merken()
                if jetzt - self._waechter_meldung >= 1.0:
                    self._waechter_meldung = jetzt
                    LOG("BILDWAECHTER: der Schirm war nicht mehr unser "
                        "Bild - ganz neu kopiert (%d. Mal)"
                        % self._waechter_repariert)
                self.flip_gen += 1
                self._flip_merken(None)      # Build 374
                return
        # BUILD 206: ueber memoryview - auf BEIDEN Seiten.
        #
        # WAS DEN ANSTOSS GAB: der Bench auf dem Geraet des Nutzers
        # (Build 205) hat einen Unterschied gefunden, der kein Detail
        # ist:
        #
        #   Voller Flip   7.9 MB in 14.06 ms  ->  1.78 ms je MB
        #   Band-Flip     2.6 MB in 16.29 ms  ->  6.18 ms je MB
        #
        # Dreieinhalbmal teurer je Byte, und das betrifft JEDEN leichten
        # Zeichenweg - Listennavigation, Kacheln, Laufschrift,
        # Kopfzeilen.
        #
        # WELCHE HAELFTE ES WIRKLICH IST, und daran haette ich mich fast
        # verlaufen. Der naheliegende Verdacht ist das Stueck RECHTS:
        # "self.buf[off:end]" erzeugt eine Kopie des Ausschnitts, bevor
        # ueberhaupt etwas geschrieben wird - genau davor warnt der
        # Block "WARUM MEMORYVIEW" bei _flip_haeppchenweise() seit Build
        # 181. Nachgemessen stimmt das aber NICHT (360 Zeilen):
        #
        #   mm[a:e] = buf[a:e]          0.392 ms   naiv
        #   mm[a:e] = mv_buf[a:e]       0.395 ms   nur rechts  -> nichts
        #   mv_mm[a:e] = mv_buf[a:e]    0.199 ms   beide       -> halb
        #
        # Der Gewinn kommt von LINKS: in eine memoryview zu schreiben
        # statt in den Bildspeicher selbst zu schneiden. Die
        # Zwischenkopie rechts kostet wirklich nichts.
        #
        # Das ist hier festgehalten, weil ich zuerst nur die rechte
        # Seite gemessen, "kein Unterschied" gefunden und die ganze
        # Erklaerung verworfen hatte. Beide Messungen waren richtig, die
        # Schlussfolgerung war es nicht.
        #
        # Die Ansichten werden lazy angelegt und gemerkt: _map() erzeugt
        # self.buf genau einmal, und die Attrappen der Tests ersetzen
        # _map() komplett - ein "if None" ist hier also nicht Vorsicht,
        # sondern der Weg, auf dem es auch dort funktioniert.
        #
        # Mit Maske als EIN Rechteck ueber die volle Breite - sonst
        # waere das Band der eine Weg ohne Effekt (Build 226).
        if (not (zusammen and self.auftraege_raus(
                ((0, y0, self.stride // 4, y1 - y0),)))
                and not self._maske_kopieren(((0, y0, self.width, y1 - y0),))):
            mvm = self._mv_mm
            mvb = self._mv_buf
            if mvm is None or mvb is None:
                mvm = self._mv_mm = memoryview(self.mm)
                mvb = self._mv_buf = memoryview(self.buf)
            mvm[off:end] = mvb[off:end]
        if self._waechter_an:
            self._waechter_merken(y0, y1)
        if self._rueck_proben is not None:
            self._rueckleser_merken(y0, y1)
        self.flip_gen += 1
        self._flip_merken((0, y0, self.width, y1 - y0))      # Build 374

    # Der C-Kopierer fuer flip_rechtecke(), von aussen eingehaengt.
    #
    # WARUM EINGEHAENGT UND NICHT IMPORTIERT: dieses Modul kennt genau
    # einen Import aus dem Projekt (fe.log). Das ist Absicht - der
    # Framebuffer ist die unterste Schicht, und fe/art.py darueber ist
    # ein schweres Modul (libdragend, Zwischenspeicher, Dateisystem).
    # Ein Import von dort nach hier waere eine Abhaengigkeit in die
    # falsche Richtung, und die Testattrappen in tools/ wuerden sie
    # mitschleppen.
    #
    # frontend.py setzt das Feld beim Laden auf
    # fe.art.rechtecke_kopieren (dieselbe Funktion, die seit Build 209
    # den Hintergrund im Puffer wiederherstellt - sie kopiert
    # Rechtecke zeilenweise zwischen zwei gleich gerasterten Puffern
    # und ist damit genau das, was hier gebraucht wird). Bleibt das
    # Feld None, laeuft der Python-Weg darunter - das ist kein
    # Notnagel, sondern der Weg, auf dem die Tests BEIDE Fassungen
    # gegeneinander pruefen koennen.
    rechteck_kopierer = None

    # Der C-Fueller fuer rect() und die Karte mit Schatten, von aussen
    # eingehaengt (Build 219) - aus demselben Grund wie der Kopierer
    # darueber: dieses Modul kennt genau einen Import aus dem Projekt.
    # frontend.py setzt das Feld auf fe.art.rechtecke_farben. Bleibt es
    # None, laufen die Python-Schleifen darunter - und die sind
    # gleichzeitig das Vergleichsmass der Tests.
    flaechen_fueller = None

    # DIE LOCHMASKE (Build 226) - MiSTers eigene Shadow Masks, angewandt
    # auf unser Bild. `maske` ist (breite, hoehe, faktoren) aus
    # fe/masken.py, `masken_kopierer` wird von frontend.py auf
    # fe.art.rechtecke_maske gesetzt. Beides None heisst "ohne Maske",
    # und das ist die Vorgabe.
    #
    # ANGEWANDT WIRD SIE AUF DEM WEG ZUM BILDSPEICHER, nicht im Puffer:
    # der Puffer muss sauber bleiben, sonst legte der naechste
    # Teilaufbau die Maske ein zweites Mal darueber und das Bild wuerde
    # mit jedem Scrollschritt dunkler.
    maske = None
    masken_kopierer = None

    # WANN DER SPRUNG NACH C SICH LOHNT - und das sind ZWEI Fragen, nicht
    # eine. Beide Zahlen sind gemessen (Abschnitt I Teil 3 des Benchs und
    # die Messreihe unten), und der Weg dorthin ging ueber zwei Irrtuemer.
    #
    # DER AUFRUF SELBST KOSTET: die Rechtecke muessen in ein ctypes-Feld,
    # und der Uebergang ist nicht gratis - auf dem Entwicklungsrechner
    # rund 0,007 ms. Dagegen steht die Arbeit, die Python haette: EINE
    # Zuweisung je Bildzeile, jede so breit wie das Rechteck.
    #
    # ERSTER IRRTUM (Build 219): die Schwelle stand in ZEILEN (256).
    #
    #     700x900   Python 0,396 ms   C 0,226 ms   ->  1,8x
    #     400x300   Python 0,075 ms   C 0,027 ms   ->  2,8x
    #     700x32    Python 0,010 ms   C 0,007 ms   ->  1,4x
    #      60x40    Python 0,006 ms   C 0,062 ms   ->  0,1x
    #
    # 700x32 hat NUR 32 Zeilen und lohnt trotzdem, 60x40 hat mehr Zeilen
    # und lohnt nicht. Also nicht die Zeilenzahl, sondern die FLAECHE.
    #
    # ZWEITER IRRTUM (Build 220): eine Schwelle in Punkten ALLEIN ist
    # genauso falsch, nur andersherum. Der Mitschnitt eines leichten
    # Scrollschritts zeigte, welche Flaechen im Python-Weg uebrig
    # geblieben sind - und es sind fast nur RAHMEN:
    #
    #       3x771   Python 0,195 ms   C 0,014 ms   -> 14,5x   (2314 Punkte)
    #       9x361   Python 0,092 ms   C 0,017 ms   ->  5,6x
    #       4x128   Python 0,032 ms   C 0,008 ms   ->  4,1x
    #      60x40    Python 0,011 ms   C 0,008 ms   ->  1,4x
    #      16x32    Python 0,009 ms   C 0,007 ms   ->  1,2x
    #     288x9     Python 0,004 ms   C 0,008 ms   ->  0,6x   LANGSAMER
    #     697x3     Python 0,002 ms   C 0,007 ms   ->  0,3x   LANGSAMER
    #       4x16    Python 0,005 ms   C 0,007 ms   ->  0,7x   LANGSAMER
    #
    # Ein 3x771-Balken hat nur 2314 Punkte und lag damit klar unter der
    # Flaechenschwelle - er kostet Python aber 771 Zuweisungen von je
    # zwoelf Byte, und das ist der teuerste Fall, den es gibt: fast nur
    # Grundaufwand je Zeile, fast keine Nutzlast. Die Liste zeichnet zwei
    # davon je Schritt.
    #
    # DAHER ZWEI SCHWELLEN, UND OR DAZWISCHEN: viele ZEILEN lohnen (der
    # Grundaufwand je Zeile faellt weg), UND viel FLAECHE lohnt (die
    # Nutzlast wandert in memcpy). Nur wenig von beidem bleibt in Python.
    # Der Umschlagpunkt in Zeilen liegt hier bei 24 bis 32; 32 ist die
    # vorsichtige Wahl. Auf dem Geraet liegt er TIEFER - eine Zuweisung
    # kostet dort rund 0,0088 ms statt 0,0006 -, dort laesst die Schwelle
    # also etwas liegen, und das ist der bewusste Preis dafuer, dass sie
    # auf dem Entwicklungsrechner nichts verschlechtert.
    #
    # WICHTIG FUER DIE GEBUENDELTEN AUFRUFE: fuer die Eckenzeilen der
    # abgerundeten Kaesten und fuer rect_viele() zaehlt die SUMME - bei
    # einem Kachelrahmen aus vier Balken also 740 Zeilen in EINEM Aufruf
    # statt vier Schleifen (gemessen 0,199 ms gegen 0,014 ms, 14x).
    #
    # DIE ZAHLEN SIND JETZT DIE DES GERAETS (Build 221). Build 220 hat
    # sie auf dem Entwicklungsrechner bestimmt, und der Bericht vom
    # 29.09. hat gezeigt, dass das nicht reicht: dort steht 60x40 mit
    # "0,6x - genutzt: ja", also eine Flaeche, die durch die Schwelle
    # kam und in C LANGSAMER ist. Aus den sieben Zeilen von Abschnitt
    # I/3 laesst sich beides ausrechnen:
    #
    #   C      = 1,00 ms + 0,0000057 * Punkte
    #   Python = 0,25 ms + Zeilen * (0,0080 + 0,000012 * Breite)
    #
    # (geprueft an allen sieben: 700x900 15,0 gegen gemessene 15,9;
    #  400x300 4,09 gegen 4,32; 60x40 0,60 gegen 0,58; 3x771 6,4 gegen
    #  6,0; C bei 128x128 1,09 gegen gemessene 1,090.)
    #
    # Der Sprung kostet auf dem DE10-Nano also rund eine MILLISEKUNDE,
    # nicht 0,007 wie hier - das ist der ganze Unterschied. C lohnt ab
    #
    #   0,008 * Zeilen + 0,0000063 * Punkte > 0,75
    #
    # also ab rund 94 Zeilen (bei schmalen Formen) oder ab rund 119.000
    # Punkten (bei flachen). Daraus 96 und 65536, beide mit Abstand nach
    # unten. Geprueft gegen alle gemessenen Formen: 700x900, 400x300,
    # 3x771, 9x361, 128x128 und der Rahmen gehen nach C (Faktoren 1,4
    # bis 5,2), waehrend 60x40 und 697x3 in Python bleiben - und mit
    # ihnen 853x21, die Zeilenmarkierung der Liste, die bisher wegen
    # ihrer 17919 Punkte nach C ging und dort nach diesem Modell rund
    # 0,5 ms JE AUFRUF verloren hat.
    FLAECHEN_C_MIN_PUNKTE = 65536
    FLAECHEN_C_MIN_ZEILEN = 96
    # Build 247: die dritte Schwelle, und bei einem BUND die
    # wichtigste. Gemessen im Bericht vom 04.10., Abschnitt I.3:
    # "Rahmen aus 4 Balken  Python 6.441  C 0.764  8.4x" - vier
    # Streifen, von denen einzeln keiner eine der beiden Schwellen
    # darueber erreicht, und C ist achtmal schneller. Begruendung
    # vollstaendig bei _nach_c_viele().
    FLAECHEN_C_MIN_STUECKE = 4

    # DER TEXTZEICHNER (Build 227), von frontend.py auf
    # fe.art.texte_zeichnen gesetzt - wie die beiden Haken darueber.
    # Bleibt er None, laeuft der Weg ueber den Streifen, und der ist
    # gleichzeitig das Vergleichsmass der Tests.
    text_zeichner = None

    # UND SEINE EIGENE SCHWELLE, denn hier wird etwas anderes bezahlt als
    # beim Fuellen. Eine Flaeche kostet Python eine Zuweisung je Zeile;
    # ein noch nicht gesehener Text kostet zusaetzlich das BAUEN des
    # Streifens, und das ist der teure Teil - Build 141 hat dafuer auf
    # dem Geraet 11 ms je Zeile gemessen (15 Zeilen Beschreibung, 159 ms).
    # Nach dem Umbau auf acht b"".join() ist es rund ein Drittel davon,
    # also etwa 3 ms fuer einen Streifen von 1248 x 16 Punkten.
    #
    # Dagegen steht dasselbe Modell wie oben: C = 1,00 ms + 0,0000057 je
    # Punkt. Gleichgesetzt mit 0,25 ms + 0,000138 je Punkt (die 3 ms auf
    # 19968 Punkte umgelegt) ergibt den Umschlagpunkt bei rund 5700
    # Punkten. Gewaehlt: 6000, mit Abstand nach oben.
    #
    # Was das praktisch heisst:
    #   HDMI, Groesse 3, 40 Zeichen -> 960 x 24 = 23040 Punkte -> C
    #   HDMI, Groesse 3, 10 Zeichen ->  240 x 24 =  5760 Punkte -> Python
    #   CRT,  Groesse 1, 30 Zeichen ->  240 x  8 =  1920 Punkte -> Python
    # Auf der Roehre bleibt also fast alles in Python, und das ist
    # richtig so: dort sind die Streifen klein und der Sprung nach C
    # waere der groesste Posten der Rechnung.
    TEXT_C_MIN_PUNKTE = 6000

    # Obergrenze fuer das gemerkte "schon einmal da". Laeuft es voll,
    # wird es GANZ geleert - ein zweites Mal ueber C ist harmlos, eine
    # Verdraengungsliste waere teurer als das, was sie spart.
    TEXT_EINMAL_MAX = 4096

    def _nach_c(self, w, h, scanlines=False):
        """Geht eine Flaeche dieser Groesse nach C? Eine Stelle fuer die
        Entscheidung, damit rect(), die Rundungen, die Karte und
        rect_viele() nicht vier leicht verschiedene Bedingungen haben -
        genau so sind in Build 219 die Ecken durchs Raster gefallen.

        scanlines bleibt immer in Python: dort wechselt die Farbe je
        Zeile, und der Fall kommt nur bei Hintergrundflaechen vor."""
        if scanlines:
            return False
        return self._nach_c_viele(h, w * h)

    def _nach_c_viele(self, zeilen, punkte, stuecke=0):
        """Dieselbe Frage fuer einen BUND aus mehreren Rechtecken: dann
        zaehlen die Summe der Zeilen und die Summe der Flaechen, denn
        bezahlt wird der EINE Aufruf.

        stuecke (Build 247): die ZAHL der Rechtecke im Bund - und das
        ist bei einem Bund das eigentliche Mass.

        WARUM DAS DAZUKAM, und es steht als Messwert im Bericht vom
        04.10. (Abschnitt I.3, letzte Zeile):

            Rahmen aus 4 Balken   Python 6.441   C 0.764   8.4x   ja

        Vier Balken, von denen einzeln keiner eine der beiden Schwellen
        erreicht - und C ist trotzdem achtmal schneller. Der Grund ist
        nicht die Flaeche, sondern dass Python JE RECHTECK eine eigene
        Zeilenschleife fahren muss, waehrend C alle vier in einem
        Aufruf erledigt. Genau deshalb reichen Zeilen und Punkte als
        Mass nicht aus: ein Bund aus vielen kleinen Streifen hat von
        beidem wenig und kostet trotzdem.

        VIER IST DIE GEMESSENE ZAHL, nicht eine geschaetzte - bei vier
        Balken gewinnt C auf diesem Geraet 8,4-fach. Fuer zwei oder
        drei steht keine Messung da, und darum greift es dort nicht.

        WAS DAS KONKRET LOEST: die Eckenrundung. Ein
        karte_mit_schatten()-Aufruf sammelt rund 21 Streifen fuer die
        vier Ecken und die Schattenkante - 33 Zeilen, ein paar tausend
        Punkte, also unter BEIDEN alten Schwellen. Im Bericht vom
        04.10. ist das der ungeklaerte Rest, den Abschnitt K bei jedem
        Kartenaufruf mit rund 5 ms ausweist, und zwar unabhaengig von
        der Kartengroesse - weil er nicht an der Flaeche haengt,
        sondern am Radius."""
        if self.flaechen_fueller is None:
            return False
        if self.auftrag_ausfuehrer is not None:
            return True          # gesammelt kostet es keinen Sprung
        return (zeilen >= self.FLAECHEN_C_MIN_ZEILEN
                or punkte >= self.FLAECHEN_C_MIN_PUNKTE
                or (stuecke and stuecke >= self.FLAECHEN_C_MIN_STUECKE))

    @staticmethod
    def _farbwert(pixel):
        """Die vier Bytes eines Bildpunktes als 32-Bit-Wert, so wie die
        C-Seite sie erwartet.

        BEIDE ZIELE SIND LITTLE-ENDIAN (armv7l und x86_64), und deshalb
        ist "<I" hier keine Bequemlichkeit, sondern die Zusage: der Wert
        enthaelt genau die Bytes von px() in genau dieser Reihenfolge,
        und C schreibt sie mit memcpy zurueck. Waere eines der beiden
        Ziele big-endian, muesste hier ein Tausch stehen - dann waere
        aber auch das Bild verkehrt, und das faellt sofort auf."""
        return struct.unpack("<I", pixel)[0]

    def _maske_kopieren(self, rechtecke):
        """Rechtecke MIT Maske in den Bildspeicher. True, wenn erledigt.

        False heisst "ohne Maske weiterkopieren" - lieber ein Bild ohne
        Effekt als gar keines."""
        if self.maske is None or self.masken_kopierer is None:
            return False
        try:
            return bool(self.masken_kopierer(
                self.buf, self.mm, self.stride, self.height, self.size,
                rechtecke, self.maske))
        except Exception:                                # noqa: BLE001
            return False

    def flip_rechtecke(self, rechtecke, skip_vsync=False):
        """Nur die angefassten RECHTECKE auf den Schirm bringen.

        NEU (Build 215, Nutzer-Rueckmeldung: "das scrollen koennte echt
        ueberall ob nach links rechts oben unten viel schneller sein").

        WARUM ES flip_rows() NICHT SCHON TAT: flip_rows() kennt nur
        Zeilen. Ein Band geht immer ueber die VOLLE Breite, auch wenn
        sich darin nur zwei Kacheln geaendert haben. Nachgemessen auf
        1920x1080, je Scrollschritt:

            Kachelansicht links/rechts   3,74 MB   ->  0,83 MB
            Kachelansicht hoch/runter    6,50 MB   ->  0,83 MB
            Galerie (Vollbild!)          7,91 MB   ->  1,02 MB

        Es sind also nicht ein paar Prozent, sondern der Faktor acht.

        DIE EINE ZAHL, DIE DAS GERAET LIEFERN MUSS: ein Rechteck von
        270 Punkten Breite sind Zeilen von 1080 Byte, ein Band sind
        Zeilen von 7680. Ist der Bildspeicher je Byte bei kurzen Zeilen
        deutlich teurer, sind weniger Bytes trotzdem mehr Zeit. Die
        Groessen-Tabelle in Abschnitt H des Benchs (Build 214) und der
        direkte Vergleich in Abschnitt I messen genau das. Deshalb
        gibt es den Schalter rechteck_flip_enabled() - nicht aus
        Unsicherheit ueber die Richtigkeit, sondern weil eine
        Geschwindigkeitsfrage auf dem Geraet entschieden wird und nicht
        hier.

        rechtecke: Folge von (x, y, w, h). Ueberlappungen sind
        erlaubt und werden NICHT zusammengefasst - doppelt kopieren ist
        billiger als die Flaechenrechnung, die das vermeiden wuerde.

        Rueckgabe: die Zahl der kopierten Bytes (0, wenn nichts zu tun
        war). Der Aufrufer braucht sie fuer die Ruckler-Zeile und der
        Bench fuer den Vergleich."""
        # Build 371: siehe _vor_flip().
        _extra = self._vor_flip()
        if _extra:
            rechtecke = list(rechtecke) + list(_extra)
        fertig = []
        gesamt = 0
        for stueck in rechtecke:
            x, y, w, h = stueck
            x0 = max(0, x)
            y0 = max(0, y)
            x1 = min(self.width, x + w)
            y1 = min(self.height, y + h)
            if x1 <= x0 or y1 <= y0:
                continue
            fertig.append((x0, y0, x1 - x0, y1 - y0))
            gesamt += (x1 - x0) * 4 * (y1 - y0)
        if not fertig:
            return 0
        zusammen = skip_vsync and self._in_einem_zug()     # Build 445
        if not zusammen and self._auftraege is not None:
            self.auftraege_raus()
        if not skip_vsync:
            self._wait_vsync()
        # Genau wie in flip_rows(): VOR dem Schreiben nachsehen, ob auf
        # dem Schirm ueberhaupt noch unser Bild steht. Steht dort etwas
        # Fremdes, wird alles kopiert statt der Rechtecke - ein
        # Schreibvorgang statt zwei, und die Rechtecke waeren ohnehin
        # nur ein Flicken auf fremdem Grund.
        if self._waechter_an and self._waechter_pruefen():
            jetzt = time.monotonic()
            if jetzt - self._waechter_letzte >= self.WAECHTER_TAKT:
                self._waechter_letzte = jetzt
                self._waechter_repariert += 1
                if not self._maske_kopieren(
                        ((0, 0, self.width, self.height),)):
                    self.mm[:] = self.buf
                self._waechter_merken()
                if self._rueck_proben is not None:
                    self._rueckleser_merken()
                if jetzt - self._waechter_meldung >= 1.0:
                    self._waechter_meldung = jetzt
                    LOG("BILDWAECHTER: der Schirm war nicht mehr unser "
                        "Bild - ganz neu kopiert (%d. Mal)"
                        % self._waechter_repariert)
                self.flip_gen += 1
                self._flip_merken(None)      # Build 374
                return self.size
        kop = self.rechteck_kopierer
        erledigt = ((zusammen and self.auftraege_raus(fertig))
                    or self._maske_kopieren(fertig))
        if not erledigt and kop is not None:
            try:
                erledigt = bool(kop(self.buf, self.mm, self.stride,
                                    self.height, self.size, fertig))
            except Exception:                            # noqa: BLE001
                # Nicht weiterwerfen: ein Fehler im C-Weg darf hoechstens
                # Geschwindigkeit kosten, nie ein Bild. Die Meldung steht
                # in fe/art.py, hier bleibt nur der Rueckfall.
                erledigt = False
        if not erledigt:
            mvm = self._mv_mm
            mvb = self._mv_buf
            if mvm is None or mvb is None:
                mvm = self._mv_mm = memoryview(self.mm)
                mvb = self._mv_buf = memoryview(self.buf)
            zl = self.stride
            for (x, y, w, h) in fertig:
                n = w * 4
                off = y * zl + x * 4
                # Ueber memoryview auf BEIDEN Seiten - aus demselben
                # Grund wie in flip_rows() seit Build 206: der Gewinn
                # kommt vom Schreiben in eine Ansicht, nicht vom
                # Vermeiden der Zwischenkopie rechts.
                for _ in range(h):
                    mvm[off:off + n] = mvb[off:off + n]
                    off += zl
        # DER SUBTILE TEIL, und er hat einen eigenen Absatz verdient.
        #
        # Die Proben des Bildwaechters (und die des Rueckelesers) sind
        # GANZE ZEILEN. Ein Rechteck schreibt eine Zeile nur zum Teil.
        # Trotzdem muss der Sollwert fuer jede beruehrte Probenzeile
        # aufgefrischt werden, und zwar aus dem PUFFER:
        #
        #   - Taete man es nicht, verglich der naechste Blick die neu
        #     beschriebene Stelle gegen den alten Sollwert und meldete
        #     das eben selbst Geschriebene als fremdes Bild. Bei jedem
        #     Scrollschritt eine Vollbild-"Reparatur" - der Fehler aus
        #     Build 198, nur umgekehrt.
        #   - Dass der Puffer dabei die richtige Quelle ist, haengt an
        #     einer Bedingung: ausserhalb der Rechtecke muss der Puffer
        #     schon vorher dem Schirm entsprochen haben. Genau das ist
        #     die Voraussetzung, unter der ein Rechteck-Flip ueberhaupt
        #     erlaubt ist - und genau das prueft der Pixelvergleich in
        #     tools/test_rechteck_flip.py, indem er fb.mm gegen einen
        #     vollen Aufbau stellt.
        if self._waechter_an:
            self._waechter_merken_viele(fertig)
        if self._rueck_proben is not None:
            for (_x, y, _w, h) in fertig:
                self._rueckleser_merken(y, y + h)
        self.flip_gen += 1
        self._flip_merken(fertig)      # Build 374
        return gesamt

    def close(self):
        try:
            self.mm.close(); os.close(self.fd)
        except Exception:
            pass
        # Build 168: der Rueckfall ueber /dev/mem haelt einen zweiten
        # Dateizeiger. Eigener try-Block, damit ein Fehler oben ihn
        # nicht ueberspringt - sonst bliebe /dev/mem offen.
        try:
            if getattr(self, "_mem_fd", None) is not None:
                os.close(self._mem_fd)
                self._mem_fd = None
        except Exception:
            pass
