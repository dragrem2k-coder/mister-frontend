#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eingabe: Tastatur + Gamepads parallel, mit Hotplug und exklusivem Grab.
Ausgelagert aus frontend.py (Modularisierung, Git-Branch
'modular-refactor').

KEYMAP ist ein normales, veraenderliches Dictionary - wird an mehreren
Stellen (hier UND weiterhin in frontend.py selbst, fuer das Remap-
Feature im System-Menue) per .update()/.clear()/Item-Zuweisung
mutiert, NIE komplett neu zugewiesen. Ein einfaches
"from fe.input import KEYMAP" ist hier deshalb GEFAHRLOS (anders als
z.B. CURRENT_LANG in fe/translations.py) - alle Seiten teilen sich
dasselbe Dict-Objekt im Speicher, eine Mutation von der einen Seite
ist sofort auch von der anderen sichtbar.
"""
import os, sys, struct, fcntl, time, select, threading, json, re, glob
from collections import defaultdict, deque
from fe.log import LOG
from fe.launch import current_core
from fe.hidraw import (_find_keyboard_hidraws, _hid_report_has_exit_key,
                        _hid_report_has_reset_key, _hid_report_has_f1_key,
                        hidraw_kennung, ist_nintendo_pad,
                        nintendo_pad_tasten, PAD_AUSSTIEG)
from fe.reset_trigger import send_reset_combo
from fe import osd_belegung as OSDB
from fe import virtuelle_tastatur as VTAST
from fe import uhrfest as UHRFEST   # Build 431

KEYMAP_CUSTOM_FILE = "/media/fat/frontend/keymap_custom.json"

EVIOCGRAB = 0x40044590
EV_SYN, EV_KEY, EV_ABS = 0, 1, 3

# BUILD 321: DREI DINGE, DIE DER KERNEL KANN UND DIE WIR NICHT GENUTZT
# HABEN. Anlass, in seinen Worten: "wenn ich denn mister anmache und das
# frontend startet hab ich das gefuehl als wenn die ersten 10 sekunden
# das joypad manchmal wie eingefroren ist ! und eingaben uebersprungen
# oder nicht wahrgenommen werden! danach wirds dann besser".
#
# 1. SYN_DROPPED. Jedes geoeffnete Geraet hat im Kernel eine eigene
#    Warteschlange fester Groesse - bei einem Pad wie dem Pro
#    Controller in der Groessenordnung von hundert Ereignissen. Sein
#    Bench vom 14.11. zeigt, dass das Pad auch in Ruhe sendet (Rauschen
#    der Sticks). Liest eine Weile niemand, ist die Schlange voll - und
#    dann wirft der Kernel ALLES Ungelesene weg, Druck und Loslassen
#    eingeschlossen, und legt ein einzelnes SYN_DROPPED hinein. Das
#    stand in fe/input.py nirgends: es wurde wie ein gewoehnliches
#    EV_SYN uebergangen. Die Folgen sind genau "uebersprungen" (der
#    Druck ist weg) und "eingefroren" (ist nur das LOSLASSEN einer
#    Richtung weg, steht axis_state weiter auf dieser Richtung - dann
#    ergibt derselbe Druck danach KEINE Aktion mehr, bis man einmal
#    loslaesst).
#
#    Jetzt nach dem Protokoll des Kernels (Documentation/input/
#    event-codes.rst): alles bis zum naechsten SYN_REPORT verwerfen,
#    dann den WIRKLICHEN Zustand abfragen (EVIOCGKEY, EVIOCGABS) und
#    held, axis_state und die Select-Taste danach richten. Jedes
#    SYN_DROPPED steht im Log, mit Sekunden seit dem Start.
#
# 2. EVIOCSCLOCKID. Der Zeitstempel eines Ereignisses lief bisher auf
#    CLOCK_REALTIME und war deshalb unbrauchbar (die Uhr springt beim
#    ersten NTP-Abgleich um Stunden - siehe eingabe_zeit). Auf
#    CLOCK_MONOTONIC gestellt ist er dieselbe Uhr wie time.monotonic(),
#    und damit sagt er, wie lange ein Druck UNGELESEN beim Kernel lag.
#    Genau diese Zeit war bisher in keiner Messung: eingabe_zeit wurde
#    beim LESEN genommen, und die Begruendung dafuer ("wir haengen in
#    select() und sind sofort dran") stimmt nur, solange die
#    Hauptschleife nichts anderes tut.
#
# 3. abholen(). Was im Kernel liegt, kann jederzeit in unseren eigenen
#    Puffer (_ereignis_rest) geholt werden - read_action() arbeitet den
#    ohnehin zuerst ab. Lange Arbeiten auf dem Hauptfaden (Start,
#    Namensverzeichnisse) holen deshalb zwischendurch ab, und die
#    Schlange im Kernel laeuft nicht mehr ueber.
EVIOCSCLOCKID = 0x400445a0          # _IOW('E', 0xa0, int)
CLOCK_MONOTONIC = 1
SYN_REPORT, SYN_DROPPED = 0, 3
# _IOC(_IOC_READ, 'E', 0x18, 96): der Tastenzustand, KEY_MAX+1 = 768 Bit.
EVIOCGKEY_96 = 0x80604518

# BUILD 322: DAS LOG VOM 14.11. HAT DEN SCHLUSS AUS BUILD 321 BESTAETIGT.
#
#   EINGABE: der Kernel hat ungelesene Ereignisse von /dev/input/event3
#   'Nintendo Co., Ltd. Pro Controller' verworfen (SYN_DROPPED,
#   1. Mal, 8.9 s nach dem Start)
#
# Sechsmal in 67 Sekunden, bei 8.9 / 19.5 / 33.1 / 35.4 / 51.8 / 66.8 s.
# Und die EINGABE-STAU-Zeilen daneben sagen, dass die laengste
# Leerlauf-Arbeit davor nur einen Teil der Zeit erklaert (742 ms
# gewartet, Warmlauf 55 ms). Die Hauptschleife ist also an MEHR als
# einer Stelle laenger als eine halbe Sekunde ohne Blick auf das Pad -
# beim Zeichnen, beim Betreten einer Kategorie, beim Vorauslader. Jede
# einzelne zu finden und zu kuerzen waere ein Wettlauf, den man nie
# ganz gewinnt.
#
# DESHALB ZWEI DINGE, DIE UNABHAENGIG DAVON WIRKEN:
#
# 1. EVIOCSMASK. Abschnitt L.1b von Bench 22 sagt, woraus die 162
#    Ereignisse je Sekunde des Pro Controllers bestehen: SYN 33, ABS X
#    32, ABS Y 32, ABS RX 32, ABS RY 32. RX und RY sind der RECHTE
#    Stick, und den fragt das Frontend nirgends ab (Device.axis kennt
#    nur X, Y, die Kreuz-Achsen und die Trigger). Der Kernel kann sie
#    fuer UNSEREN Dateigriff abbestellen; MiSTer selbst bekommt sie
#    weiter. Damit ist der Strom um rund 40 % kleiner, und die Schlange
#    haelt entsprechend laenger.
#
# 2. DER WAECHTER (siehe wache_starten()). Ein Faden, der alle 0,1 s
#    nachsieht, ob die Hauptschleife das Pad seit 0,1 s nicht gelesen
#    hat - und es dann selbst in den Puffer holt. Er wertet nichts aus:
#    das tut weiter allein read_action(), in derselben Reihenfolge.
EVIOCSMASK = 0x40104593             # _IOW('E', 0x93, struct input_mask)
KEY_ESC, KEY_ENTER = 1, 28
KEY_BACKSPACE = 14
KEY_SLASH = 53
KEY_TAB = 15
# BUGFIX (Nutzer-Rueckmeldung: "F2 Volltextsuche erkennt keine
# Leertaste? Wenn ich super mario suchen will schreibt der
# supermario"): die Leertaste war bisher komplett unbelegt (kein
# Eintrag in KEYMAP) - jeder Tastendruck ohne bekannte Zuordnung wird
# von read_action() stillschweigend verworfen (kein Fehler, einfach
# keine Aktion), das Leerzeichen landete dadurch nie in
# self._search_query. Bindet die Leertaste an dieselbe "letter:X"-
# Aktion wie die normalen Buchstabentasten weiter unten (LETTER_KEYS),
# nur mit X=" " (ein Leerzeichen) - im Suchmodus haengt
# jump_to_substring() das genau wie jeden anderen Buchstaben einfach an
# self._search_query an (siehe run()). Ausserhalb des Suchmodus loest
# dieselbe Aktion den klassischen Anfangsbuchstaben-Sprung
# (jump_to_letter()) aus - dort schadet ein Leerzeichen nichts: KEIN
# Name beginnt mit einem Leerzeichen, jump_to_letter() findet also nie
# einen Treffer und laesst die Auswahl unveraendert, exakt wie bei
# jeder anderen ungenutzten Buchstabentaste.
KEY_SPACE = 57
KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT = 103, 108, 105, 106
# NICHT IN DER KEYMAP, sondern zum EINSPEISEN (Build 268): der
# Anleitungs-Betrachter blaettert mit Bild-auf/Bild-ab, und das
# Frontend speist diese Tasten fuer das Pad selbst ein (siehe
# ANLEITUNG_TASTEN in frontend.py). Sie stehen hier, weil alle
# Tastencodes hier stehen - zwei Zahlen an einer zweiten Stelle waere
# genau die Sorte Doppelwissen, die uns schon einmal eingeholt hat.
KEY_PAGEUP, KEY_PAGEDOWN = 104, 109
# NEUES FEATURE (Nutzerwunsch: "waere F2 im Frontend noch frei? wuerde
# gerne die Volltextsuche mit der Taste einbauen"): F2 war bislang
# tatsaechlich komplett unbelegt (siehe Kommentar bei KEY_F5 weiter
# unten: "F1-F5 waren noch nie belegt" - F1/F3/F4 sind es bis heute
# immer noch nicht). Bindet KEIN neues Feature, sondern nur eine
# ZWEITE Taste fuer den schon vorhandenen Suchmodus (siehe KEY_SLASH
# unten) - wer eine Tastatur nutzt, muss dafuer nicht mehr "/" tippen,
# beide Tasten loesen exakt dieselbe, bereits bestehende Logik aus.
KEY_F2 = 60
# Build 114: F3/F4 - bis dahin die letzten voellig unbelegten
# Funktionstasten im Frontend. Jetzt Sprung an den Listenanfang bzw.
# ans Listenende (siehe KEYMAP weiter unten).
KEY_F3 = 61
KEY_F4 = 62
KEY_F7 = 65
KEY_F6 = 64
KEY_F8, KEY_F9, KEY_F10, KEY_F11, KEY_F12 = 66, 67, 68, 87, 88
KEY_F1 = 59
# Gamepad-Buttons (Linux-Standardcodes)
BTN_A, BTN_B, BTN_X, BTN_Y = 304, 305, 307, 308
KEY_Y = 21                   # Scancode an der QWERTY-"Y"-Position (evdev
                              # KEY_Y) - auf deutschen Tastaturen physisch
                              # mit "Z" beschriftet, siehe LETTER_KEYS
                              # weiter unten. Aktuell nirgends mehr aktiv
                              # gebunden (siehe Kommentar direkt darunter),
                              # nur noch importiert/historisch vorhanden.
# BUGFIX (Nutzer-Rueckmeldung: "die Y-Taste zum Musik skippen hat mich
# ziemlich verwirrt, ich dachte das ist nur eine Controller-Belegung" -
# bei der Untersuchung noch etwas Wichtigeres gefunden, als zunaechst
# vermutet): KEY_Y: "music_next" stand zwar in der KEYMAP, wurde aber
# von der LETTER_KEYS-Schleife weiter unten STILLSCHWEIGEND ueberschrieben
# ("Y" ist eine der Buchstabentasten fuer den Direktsprung im Menue,
# z.B. zu "Yoshi's Island") - diese Tastatur-Bindung hat vermutlich noch
# NIE funktioniert, unabhaengig vom Tastaturlayout (QWERTY oder QWERTZ
# waere gleichermassen betroffen gewesen, da beide "Y" UND "Z" als
# Buchstaben fuer den Direktsprung verwenden). Y als Musik-Taste zu
# erzwingen wuerde umgekehrt den Buchstabensprung zu "Y"-Spielen kaputt
# machen - keine der beiden Funktionen sollte der anderen geopfert werden.
# Neue, konfliktfreie Loesung: eine bislang komplett ungenutzte
# Funktionstaste (F1-F5 waren noch nie belegt) PLUS die dedizierte
# Multimedia-Taste "naechster Titel", die viele Tastaturen ohnehin
# haben (Linux-Standardcode, siehe KEY_NEXTSONG unten) - bei sowas
# druecken Nutzer intuitiv genau diese Taste, ganz ohne Anleitung.
KEY_F5 = 63
KEY_NEXTSONG = 163            # Medientaste "naechster Titel", falls vorhanden
BTN_TL, BTN_TR = 310, 311
BTN_TL2, BTN_TR2 = 312, 313  # zusaetzliche Schultertasten (L2/R2), sofern vorhanden
BTN_SELECT, BTN_START, BTN_MODE = 314, 315, 316

# BUILD 380: DIE PAD-KOMBINATION UEBER DEN TASTENZUSTAND.
#
# NUTZER, nach dem MiSTer-Update vom 3.12.2026: "die L, R, Start, Select
# Kombi geht bei keinem System mehr" - im Xbox-Modus, mit D-Input und im
# Switch-Modus. Bis hierher las das Frontend sie im Spiel ueber hidraw
# und nur im Nintendo-Format (Build 326).
#
# DER WEG, DER FUER JEDES PAD GEHT: MiSTer sperrt die Eingabegeraete im
# Spiel mit EVIOCGRAB. Die Sperre gilt aber nur fuer die EREIGNISSE
# (input_pass_values im Kernel); den ZUSTAND jeder Taste fuehrt der
# Kernel vorher und unabhaengig davon (input_get_disposition aendert
# dev->key), und EVIOCGKEY liest genau diesen Zustand - auch bei einem
# gesperrten Geraet. Das ist dieselbe Abfrage, die seit Build 321 nach
# einem SYN_DROPPED den wirklichen Stand holt (tasten_jetzt()). Damit
# braucht es kein hidraw und kein Berichtsformat: Xbox-Pads (xpad),
# Pro Controller, 8BitDo in jedem Modus, per Kabel oder Bluetooth.
# Nur SNAC nicht - das sieht Linux nie.
#
# Zwei Belegungen, wie Linux sie vergibt:
#   Gamepad (die allermeisten, auch xpad und hid-nintendo):
#       L = BTN_TL, R = BTN_TR, Select = BTN_SELECT, Start = BTN_START
#   "Joystick"-Klasse (manche D-Input-Pads, z. B. 8BitDo D-Input):
#       Taste 7/8 = L/R -> BTN_BASE/BTN_BASE2, 11/12 = Select/Start
#       -> BTN_BASE5/BTN_BASE6
BTN_BASE, BTN_BASE2, BTN_BASE5, BTN_BASE6 = 294, 295, 298, 299
ZUSTAND_AUSSTIEG = (
    ("Gamepad", frozenset((BTN_TL, BTN_TR, BTN_SELECT, BTN_START))),
    ("Joystick", frozenset((BTN_BASE, BTN_BASE2, BTN_BASE5, BTN_BASE6))),
)


def zustand_ausstieg(tasten):
    """Name der Belegung, deren vier Tasten alle gedrueckt sind - oder
    None."""
    for name, satz in ZUSTAND_AUSSTIEG:
        if satz <= tasten:
            return name
    return None
BTN_DPAD_UP, BTN_DPAD_DOWN, BTN_DPAD_LEFT, BTN_DPAD_RIGHT = 544, 545, 546, 547
# Achsen
ABS_X, ABS_Y, ABS_HAT0X, ABS_HAT0Y = 0, 1, 16, 17
ABS_Z, ABS_RZ = 2, 5   # analoge L2/R2-Trigger bei vielen Xbox-artigen Pads
# Interne Pseudo-Codes fuer L2/R2, WENN sie analog (als Achse) statt als
# eigene Taste ankommen - negative Zahlen, damit sie garantiert nicht mit
# einem echten evdev-Code (immer >= 0) kollidieren. Werden genau wie ein
# normaler Tastencode im KEYMAP behandelt (siehe InputManager._translate()
# und read_raw_key()) - dadurch bleiben sie ganz normal frei belegbar,
# auch wenn L2/R2 auf dem jeweiligen Pad nicht als BTN_TL2/BTN_TR2 ankommen.
AXIS_L2, AXIS_R2 = -2, -5
EVENT_FMT  = "llHHi"
EVENT_SIZE = struct.calcsize(EVENT_FMT)

# Standard-evdev-Scancodes der Buchstabentasten - fuer den Direktsprung
# per Tastatur: A druecken -> naechster Eintrag mit A. Ausserdem die
# Grundlage fuer die Buchstaben-Positionen in den Geheimcodes (siehe
# SECRET_CODES in fe/achievements.py).
#
# BUGFIX (Nutzer-Rueckmeldung: "der Code fuer den Entwicklerraum
# funktioniert nicht", dann auf Nachfrage bestaetigt: "geh davon aus,
# dass jeder eine deutsche Tastatur hat"): Linux liest Tastatureingaben
# als rohe, layoutlose Scancodes - der Kernel selbst nennt sie nur nach
# ihrer PHYSISCHEN Position auf einem US-QWERTY-Referenzboard (KEY_Y=21
# an der Position, wo QWERTY ein "Y" hat). Y und Z sind die einzigen
# beiden Buchstaben, die zwischen QWERTY und QWERTZ (deutsches Layout)
# die Position tauschen: physisch mit "Z" beschriftet sitzt auf
# Scancode 21 (der "QWERTY-Y-Position"), physisch mit "Y" beschriftet
# sitzt auf Scancode 44 (der "QWERTY-Z-Position"). Dieses Projekt ist
# durchgehend auf deutsche Nutzer ausgelegt (Sprache, Doku, Community) -
# deshalb bewusst NICHT layoutneutral geloest (z.B. durch Vermeiden von
# Y/Z in Codes), sondern die Zuordnung direkt an die tatsaechliche
# deutsche Tastatur angepasst: 21 -> "Z", 44 -> "Y" (vertauscht
# gegenueber der reinen US-QWERTY-Scancode-Bedeutung). Wer eine
# US-QWERTY-Tastatur anschliesst, bekommt dadurch umgekehrt ein
# vertauschtes Y/Z beim Buchstabensprung - fuer die weit ueberwiegende
# Nutzerbasis (DE-Tastatur) ist das der richtige Kompromiss.
LETTER_KEYS = {
    16: "Q", 17: "W", 18: "E", 19: "R", 20: "T", 21: "Z", 22: "U",
    23: "I", 24: "O", 25: "P",
    30: "A", 31: "S", 32: "D", 33: "F", 34: "G", 35: "H", 36: "J",
    37: "K", 38: "L",
    44: "Y", 45: "X", 46: "C", 47: "V", 48: "B", 49: "N", 50: "M",
}

# Tasten/Buttons -> logische Aktionen des Frontends
# Seit v1.11 bewusst schlank gehalten: Enter oeffnet/startet, ESC/B geht
# eine Ebene zurueck (bzw. fragt im Hauptmenue nach), hoch/runter
# navigiert einzeln, links/rechts springt seitenweise. Bild auf/ab und
# Pos1/Ende gibt es dafuer nicht mehr - die Schultertasten L/R sind
# jetzt einfach ein zweiter Weg fuer den Seitensprung (wie D-Pad
# links/rechts), statt eine eigene Buchstabensprung-Logik zu haben.
KEYMAP = {
    KEY_UP: "up", KEY_DOWN: "down", KEY_LEFT: "left", KEY_RIGHT: "right",
    KEY_ENTER: "ok", KEY_ESC: "exit",
    # ENTFERNT (Build 77, Nutzerwunsch: "F10 kann auch komplett raus,
    # funktioniert genauso wenig"): hier stand KEY_F10: "back_fe".
    # Waehrend eines laufenden Cores konnte das ueber diese evdev-Ebene
    # ohnehin nie ankommen (MiSTer sperrt sie exklusiv, siehe
    # fe/hidraw.py), und der HID-Weg prueft seit jeher versehentlich
    # 0x44 - das ist F11, nicht F10. Die Aufgabe uebernimmt jetzt F1
    # (sofort, ueber die HID-Ebene); im Frontend selbst bleibt Esc.
    # NEU (Build 122, VERLEGT in Build 124): F10 schaltet die Ansicht
    # live um (Liste -> Raster -> Galerie).
    #
    # In Build 122 stand hier F9, weil es die letzte noch freie
    # Funktionstaste war. Das war ein Fehler, und er stand seit jeher in
    # unserer eigenen README: F9 ist bei MiSTer fuer den Wechsel
    # zwischen Konsole und Grafikmodus reserviert. Wir SELBST spielen
    # die Taste ein, wenn wir in den Konsolenmodus wollen (siehe
    # enter_console_mode() in frontend.py), und der
    # Tastenbelegungs-Assistent lehnt ein erfasstes F9 ausdruecklich ab.
    #
    # In der Praxis waere es gutgegangen - solange das Frontend laeuft,
    # greift es die Tastatur exklusiv, MiSTer sieht die Taste also gar
    # nicht. Aber zwei Bedeutungen fuer dieselbe Taste, von denen eine
    # in der eigenen Dokumentation als Problemfall steht, ist eine zu
    # viel.
    #
    # F10 ist frei und hat bei MiSTer keine Bedeutung. Es stand hier
    # frueher schon einmal (als "back_fe") und wurde in Build 77
    # entfernt, weil es WAEHREND EINES LAUFENDEN CORES nie ankommen
    # konnte - im Frontend selbst ist das kein Thema.
    # NEU (Build 256): F1 oeffnet im Frontend das Kontextmenue.
    #
    # DIESELBE AKTION WIE PAD-X ("back_fe"), und das ist kein
    # Zufall: X ist innerhalb des Frontends seit jeher tot (die
    # Aktion kommt an, niemand behandelt sie) und wirkt nur,
    # WAEHREND ein Core laeuft. F1 tut im Spiel genau dasselbe -
    # aber ueber einen voellig anderen Weg: wait_game_exit() liest
    # dort rohe HID-Berichte (siehe _hid_report_has_f1_key()) und
    # fragt diese Tabelle gar nicht. Hier etwas einzutragen kann
    # den Ausstieg aus einem Spiel deshalb nicht beeintraechtigen.
    #
    # Die Regel ist damit auf Pad und Tastatur dieselbe: im Spiel
    # zurueck ins Frontend, im Frontend das Menue.
    KEY_F1: "back_fe",
    KEY_F12: "osd", KEY_F9: None, KEY_F10: "ansicht", KEY_F11: "random",
    # BUILD 294: R2 IST JETZT DIE BILDART, L2 BLEIBT DER FAVORIT.
    #
    # NUTZERFRAGE: "aktuell nutzen wir ja L2 und r2 um spiele zu
    # Favoriten hinzuzufuegen, koennten wir dann r2 nutzen um die
    # Bilder durchzuwechseln?"
    #
    # DAS KOSTET NICHTS, und das war beim Nachsehen die Ueberraschung:
    # hier stand
    #
    #     KEY_F8: "favorite", BTN_TL2: "favorite", BTN_TR2: "favorite",
    #     AXIS_L2: "favorite", AXIS_R2: "favorite",
    #
    # R2 war also nur ein ZWILLING von L2 und keine eigene Funktion.
    # Es freizugeben nimmt niemandem etwas weg - der Favoritenschalter
    # bleibt auf L2 (und auf F8).
    #
    # BEIDE ZEILEN MUESSEN WANDERN, und das ist die Falle: BTN_TR2 ist
    # R2 als Knopf, AXIS_R2 ist R2 als Analogtrigger (Xbox-artige
    # Pads, siehe _absinfo() und die Schwellwert-Erkennung weiter
    # unten). Aenderte man nur eine, verhielte sich ein Pad mit
    # Analogtriggern anders als eines mit Knoepfen - ein Fehler, den
    # niemand bei sich nachstellen kann, weil er am Pad haengt.
    KEY_F8: "favorite", BTN_TL2: "favorite", AXIS_L2: "favorite",
    BTN_TR2: "bildart", AXIS_R2: "bildart",
    KEY_F7: "completed",
    # NEUES FEATURE (Nutzerwunsch: Volltextsuche statt nur Anfangs-
    # buchstaben-Sprung, "bei vielen ROMs ist das besser") - "/" ist die
    # klassische Suche-Taste (vim/less-Konvention), Backspace loescht
    # das letzte eingegebene Zeichen der Suchanfrage. Siehe
    # self._search_mode/self._search_query weiter unten.
    KEY_SLASH: "search",
    # NEUES FEATURE (Build 142): Tabulator oeffnet den Listenfilter.
    # Die F-Tasten sind voll (F9 ist bei MiSTer reserviert, siehe
    # oben), Buchstaben gehen an den Buchstabensprung. Tab war die
    # einzige naheliegende Taste, die noch voellig unbelegt war.
    KEY_TAB: "filter",
    # NEUES FEATURE (Nutzerwunsch: "F2 als Taste fuer die Suche"): zweite,
    # gleichwertige Taste fuer denselben Suchmodus wie "/" oben - manche
    # finden eine dedizierte Funktionstaste intuitiver als "/". Loest
    # exakt dieselbe Aktion "search" aus, keine eigene Logik noetig.
    KEY_F2: "search",
    # NEUES FEATURE (Build 114): F3/F4 springen an den Anfang bzw. ans
    # Ende der Liste. Die beiden waren im Frontend als einzige
    # Funktionstasten noch voellig unbelegt (siehe Kommentar oben:
    # "F1/F3/F4 sind es bis heute"), und bei 3500 Eintraegen ist der
    # Sprung an den Rand mehr wert, als es klingt.
    KEY_F3: "list_start",
    KEY_F4: "list_end",
    KEY_BACKSPACE: "search_backspace",
    # BUGFIX (siehe ausfuehrlicher Kommentar bei KEY_SPACE weiter oben):
    # Leertaste fehlte bisher komplett in der KEYMAP.
    KEY_SPACE: "letter: ",
    KEY_F6: "ra_showcase",
    BTN_A: "ok", BTN_START: "ok",
    BTN_B: "back", BTN_X: "back_fe",
    BTN_Y: "music_next", KEY_F5: "music_next", KEY_NEXTSONG: "music_next",
    BTN_TL: "left", BTN_TR: "right",
    BTN_MODE: "osd", BTN_SELECT: "select",
    BTN_DPAD_UP: "up", BTN_DPAD_DOWN: "down",
    BTN_DPAD_LEFT: "left", BTN_DPAD_RIGHT: "right",
}
for _code, _ch in LETTER_KEYS.items():
    KEYMAP[_code] = "letter:" + _ch

# Schnappschuss der Standardbelegung (fuer "Auf Standard zuruecksetzen")
DEFAULT_KEYMAP = dict(KEYMAP)

def _load_custom_keymap():
    """Eigene Tastenbelegung laden und in KEYMAP einmischen (ueberschreibt
    einzelne Eintraege, der Rest bleibt Standard)."""
    try:
        data = json.load(open(KEYMAP_CUSTOM_FILE))
        for k, v in data.items():
            KEYMAP[int(k)] = v
    except (OSError, ValueError, TypeError):
        pass

_load_custom_keymap()

# NEU (Nutzerwunsch: "waere es nicht sinnvoll, sich darauf zu verlassen,
# was im MiSTer entsprechend gemapped ist? Grade sowas ist einfach ne
# bloede Conveniencefalle" - anschliessende Recherche ergab: MiSTers
# eigene Belegungsdateien unter /media/fat/config/inputs/*.map sind ein
# undokumentiertes, sich zwischen Firmware-Versionen bereits mehrfach
# geaendertes Binaerformat (Suffix "_v3" beweist mind. zwei stille
# Formatwechsel seither) - selbst die MiSTer-Community-eigenen Tools
# behandeln diese Dateien nur als komplette, undurchsichtige Kopier-
# Bloecke, nie als auswertbare Daten. Verlaesslich auslesen ist damit
# nicht seriös machbar. Praktikablere Abhilfe fuer den haeufigsten
# Einzelfall (Bestaetigen/Abbrechen ist auf dem eigenen Pad andersherum
# belegt als hier angenommen, z.B. Nintendo- vs. Xbox-Layout): ein
# einziger, expliziter Umschalter statt der kompletten Remap-Prozedur -
# vertauscht ueberall dort, wo aktuell "ok" bzw. "back" hinterlegt ist,
# beide Rollen. Wirkt UNABHAENGIG von einer eigenen Tastenbelegung
# (KEYMAP_CUSTOM_FILE, oben bereits eingemischt) und ist sein eigenes
# Gegenstueck (zweimal anwenden = wieder Ausgangszustand) - siehe
# save_swap_ok_back() fuer den Umschalt-Aufruf aus dem Menue.
SWAP_OK_BACK_FILE = "/media/fat/frontend/swap_ok_back.flag"

def swap_ok_back_enabled():
    """Liest die Einstellung "Bestaetigen/Abbrechen vertauscht" -
    Standard NEIN (reine Existenz der Datei als Schalter, kein Inhalt
    noetig)."""
    return os.path.exists(SWAP_OK_BACK_FILE)

# Ab hier faengt der Gamepad-Bereich der Linux-Eingabecodes an: alle
# BTN_*-Werte liegen bei 304 und darueber, jede Tastaturtaste darunter
# (siehe die Konstanten oben). Die Achsen-Ersatzcodes sind negativ und
# tragen ohnehin nie "ok" oder "back".
PAD_CODE_AB = 256

# Tasten, die der Umschalter auch am Pad NICHT anfasst. Start ist auf
# jedem Controller dieser Welt eine Bestaetigung - es gibt kein Layout,
# auf dem Start abbricht. Ohne diese Ausnahme hatte man nach dem
# Umschalten ZWEI Abbrechen-Tasten (A und Start) und nur eine zum
# Bestaetigen; derselbe Fehler wie bei der Enter-Taste, nur eine Etage
# tiefer.
SWAP_AUSNAHMEN = frozenset((315,))          # BTN_START


def _swap_ok_back_in_keymap():
    """Vertauscht in KEYMAP (dem tatsaechlich aktiven Dict, siehe
    Modul-Docstring oben - eine Mutation ist ueberall sofort sichtbar)
    einmalig alle "ok"<->"back"-Eintraege AM GAMEPAD. Selbstinvers:
    zweimaliger Aufruf stellt den Ausgangszustand wieder her - genau
    deshalb reicht beim Umschalten im Menue ein einzelner Aufruf in
    beide Richtungen.

    BUGFIX (Build 119, Nutzer-Rueckmeldung: "wenn ich unter Eingabe und
    Sprache Bestaetigen/Abbrechen vertauschen aktiviere, aendert auf
    einmal die Enter-Taste auf der Tastatur ihre Funktion und hat statt
    Eingabe die Zurueck-Funktion - das ist Mist").

    Er hat recht, und es war schlimmer als beschrieben. Die Schleife
    lief ueber ALLE Eintraege, also auch ueber die Tastatur. Dort ist
    Enter die einzige Taste mit "ok" und es gibt gar keine mit "back"
    (zurueck liegt auf Esc, und das ist "exit") - nach dem Umschalten
    wurde Enter also zu "zurueck", und die Tastatur hatte ueberhaupt
    keine Bestaetigungstaste mehr.

    Der Schalter ist ausdruecklich fuer das PAD gedacht: er loest den
    Fall, dass Bestaetigen/Abbrechen dort andersherum belegt sind als
    hier angenommen (Nintendo- gegen Xbox-Anordnung). Auf einer Tastatur
    gibt es dieses Problem nicht - Enter ist auf jeder Tastatur der
    Welt die Bestaetigung."""
    for code, act in list(KEYMAP.items()):
        if code < PAD_CODE_AB or code in SWAP_AUSNAHMEN:
            continue                 # Tastatur und Start bleiben, wie sie sind
        if act == "ok":
            KEYMAP[code] = "back"
        elif act == "back":
            KEYMAP[code] = "ok"

def save_swap_ok_back(enabled):
    """Schalter setzen/loeschen UND sofort auf die laufende KEYMAP
    anwenden (kein Neustart noetig, wirkt ab dem naechsten Tastendruck)."""
    try:
        if enabled:
            d = os.path.dirname(SWAP_OK_BACK_FILE)
            if d:
                os.makedirs(d, exist_ok=True)
            open(SWAP_OK_BACK_FILE, "w").close()
        else:
            if os.path.exists(SWAP_OK_BACK_FILE):
                os.remove(SWAP_OK_BACK_FILE)
    except OSError:
        pass
    _swap_ok_back_in_keymap()

# Beim Programmstart bereits eingeschalteter Schalter (aus einer
# frueheren Sitzung) muss einmalig angewendet werden, BEVOR irgendeine
# Eingabe verarbeitet wird - sonst wuerde er erst beim naechsten
# manuellen Umschalten im Menue wirksam.
if swap_ok_back_enabled():
    _swap_ok_back_in_keymap()

# Richtungs-Aktionen, die beim Halten wiederholt werden - sowohl
# hoch/runter (einzelne Position) als auch links/rechts (Seitensprung)
# beschleunigen beim Halten.
REPEAT_ACTIONS = {"up", "down", "left", "right"}
REPEAT_DELAY    = 0.40      # Sekunden bis zur ersten Wiederholung
REPEAT_INTERVAL = 0.14      # Start-Intervall, beschleunigt bis 0.05

# BUGFIX (Nutzer-Rueckmeldung: "wenn ich nach unten gedrueckt halte und
# dann wieder nach oben druecke um zu scrollen, bleibt der kurz haengen,
# das fuehlt sich klemmig an"). Ursache nachgerechnet: _hold() setzt bei
# JEDEM frischen Tastendruck die volle Anlaufverzoegerung von 400ms und
# wirft die bereits erreichte Beschleunigung weg - ein Richtungswechsel
# ist fuer die Eingabeschicht aber genau so ein frischer Tastendruck.
# Wer gerade mit 80ms pro Schritt gescrollt hat, landet dadurch
# schlagartig bei 400ms (Faktor 5) und ist erst nach 0.79s und 5
# Schritten wieder auf voller Geschwindigkeit.
#
# Die 400ms haben ihren Sinn - sie verhindern, dass ein EINZELNER,
# bewusster Tastendruck ungewollt in eine Wiederholung laeuft. Dieser
# Fall liegt hier aber nachweislich nicht vor: es wurde ja unmittelbar
# davor bereits wiederholt. Deshalb greift die verkuerzte Anlaufzeit
# ausschliesslich dann, wenn die letzte echte Wiederholung derselben
# Achse (hoch/runter bzw. links/rechts) weniger als
# REPEAT_CONTINUE_WINDOW zurueckliegt - ein normaler einzelner
# Tastendruck aus dem Stand behaelt die volle 400ms-Sperre unveraendert.
REPEAT_REVERSE_DELAY  = 0.14   # Anlaufzeit bei Richtungswechsel im Scrollen
REPEAT_CONTINUE_WINDOW = 0.5   # so lange gilt ein Scrollvorgang als "laufend"

# BUGFIX (Nutzer-Rueckmeldung: "wenn ich nach links oder rechts druecke um
# mehrere zu ueberspringen, fuehlt sich das auch noch etwas stockend an im
# HDMI-Modus"). Ursache gemessen: links/rechts springt eine ganze
# Bildschirmseite weit, danach zeigen ALLE sichtbaren Zeilen Titel, die
# noch nie gezeichnet wurden - die Trefferquote des Text-Caches bricht
# dabei von ~86% auf ~20% ein, und einen leichten Zeichenpfad gibt es
# fuer Seitenspruenge nicht (den gibt es nur fuer Einzelschritte
# hoch/runter). Gemessen kostet ein Seitensprung dadurch das 4-fache
# eines normalen Schritts; hochgerechnet auf die auf echter Hardware
# gemessenen 45-110ms fuer einen vollen Aufbau sind das rund 110-260ms.
#
# Bei einem gemeinsamen Wiederhol-Boden von 0.08s werden aber 12.5
# Seitenspruenge pro Sekunde ANGEFORDERT - liefern lassen sich real nur
# etwa 4-9. Das Frontend hinkt dauerhaft hinterher, und weil die Dauer je
# nach Anteil neuer Titel schwankt, kommen die Bildaktualisierungen
# unregelmaessig an: genau das fuehlt sich als Stocken an.
#
# Deshalb ein EIGENER, langsamerer Boden fuer links/rechts. Es wird nur
# noch so viel angefordert, wie sich gleichmaessig liefern laesst - ruhige,
# regelmaessige Seitenwechsel statt unregelmaessig durchkommender. Der
# erste Tastendruck reagiert unveraendert sofort; betroffen ist nur die
# WIEDERHOLRATE bei gehaltener Taste. Nebeneffekt: man kann ueberhaupt
# noch lesen, wo man gelandet ist.
PAGE_ACTIONS      = {"left", "right"}

# GEAENDERT (Build 136, Nutzer-Rueckmeldung: "das nach links und rechts
# scrollen kann trotzdem schneller passieren wenn ich die Richtung
# gedrueckt halte").
#
# Die Menge oben ist die VORGABE fuer die Listenansicht, und dort ist
# sie richtig: links/rechts blaettert eine ganze Seite, und mehr als
# vier Seiten je Sekunde kann niemand lesen.
#
# In den Kachelansichten stimmt sie nicht mehr. Seit Build 127 folgen
# die Richtungstasten der Anordnung (siehe _schritte() in frontend.py):
#
#   Liste     links/rechts = eine Seite      -> langsamer Boden
#   Raster    links/rechts = EIN Nachbar     -> normaler Boden
#             hoch/runter  = eine Reihe      -> normaler Boden
#   Galerie   links/rechts = EIN Nachbar     -> normaler Boden
#             hoch/runter  = eine Seite      -> langsamer Boden
#
# Im Raster war links/rechts damit auf vier Schritte je Sekunde
# gedeckelt - fuer die billigste Bewegung, die es ueberhaupt gibt (zwei
# Kacheln, schneller Pfad). Genau das hat der Nutzer gespuert.
#
# Das Frontend meldet die passende Menge beim Zeichnen (siehe
# seiten_aktionen_setzen unten und _seiten_aktionen_melden() in
# frontend.py).
REPEAT_FLOOR      = 0.08   # hoch/runter: eine Zeile pro Schritt
REPEAT_FLOOR_PAGE = 0.25   # links/rechts: eine ganze Seite pro Schritt

# NEU (Build 93, Nutzerwunsch: "auf jeden Fall muss die Latenz deutlich
# besser werden und noch schneller von der Bedienung und scrollen").
#
# DAS PROBLEM MIT FESTEN BOEDEN: die beiden Werte oben sind geraten -
# gut geraten, aber eben fest. Was ein Bildaufbau WIRKLICH kostet,
# schwankt um mehr als das Zehnfache:
#
#   CRT 240 Zeilen, leichter Navigations-Pfad     ~3 ms
#   HDMI 1080p, leichter Navigations-Pfad        ~15 ms
#   HDMI 1080p, voller Aufbau mit Cover          45-110 ms
#
# Bei festen 0.08 s fordern wir immer 12,5 Schritte/s an. In der ersten
# Zeile sind das viel zu wenige (dort waeren 40+ moeglich, das Frontend
# fuehlt sich unnoetig traege an), in der letzten viel zu viele: es
# kommen mehr Wiederholungen herein, als das Frontend zeichnen kann.
# Der Ueberschuss verschwindet nicht, er staut sich - die Liste laeuft
# nach dem Loslassen noch weiter, und genau das nimmt man als "Lag"
# wahr. Wir haben also gleichzeitig zu langsam UND zu schnell
# angefordert, je nach Situation.
#
# Deshalb misst das Frontend jetzt, wie lange das Neuzeichnen nach
# einer Wiederholung tatsaechlich gedauert hat (run() hat die noetigen
# Zeitstempel fuer den Ruckler-Detektor ohnehin schon) und meldet es
# ueber zeichenzeit_melden() hierher. Der Boden ist dann kein Ratewert
# mehr, sondern die gemessene Lieferzeit plus etwas Reserve. Getrennt
# je Achse, weil hoch/runter und links/rechts voellig verschieden teuer
# sind.
#
# REPEAT_MESS_FENSTER: gleitendes Mittel ueber die letzten ~8 Aufbauten.
# Bewusst traege - ein einzelner Ausreisser (ein Cover, das gerade von
# der SD-Karte geladen wurde) darf die Wiederholrate nicht sofort
# einbrechen lassen.
# REPEAT_MESS_RESERVE: das Zeichnen ist nicht alles, was pro Runde
# passiert (Eingaben lesen, Musik, Laufschrift). 15 % Aufschlag halten
# die Warteschlange auch dann leer, wenn eine Runde etwas teurer war
# als der Durchschnitt.
# REPEAT_FLOOR_MAX: Notbremse nach oben. Ohne sie koennte eine einzelne
# sehr langsame Phase (kalter Cache, Netzwerk-Nachladen) die Bedienung
# fuer Sekunden auf Kriechtempo festnageln. Bei 0.5 s wiederholt es
# zweimal pro Sekunde - langsam, aber nie "kaputt".
# REPEAT_FLOOR_MIN: Untergrenze nach unten, gilt NUR fuer hoch/runter.
# 25 Schritte/s ist bereits sehr flott; darunter wuerde die gemessene
# Zeit ohnehin mehr Messrauschen als Signal enthalten.
#
# WICHTIG - die Messung darf nur bei hoch/runter auch BESCHLEUNIGEN:
# bei links/rechts ist nicht die Rechenzeit die Grenze, sondern der
# Mensch. Wer pro Sekunde mehr als vier ganze Seiten weiterspringt,
# kann nicht mehr lesen, wo er gelandet ist - schnellere Hardware
# aendert daran nichts. Deshalb bleibt REPEAT_FLOOR_PAGE dort die harte
# Untergrenze, und die Messung kann links/rechts nur noch VERLANGSAMEN
# (falls ein Seitenaufbau laenger dauert als 0.25 s), nie beschleunigen.
REPEAT_MESS_FENSTER = 8
# BUILD 297: ein ZWEITES, kuerzeres Fenster fuer den Fall, dass das
# Zeichnen TEURER geworden ist.
#
# WARUM ZWEI FENSTER. Der laufende Mittelwert mit Fenster 8 braucht
# rund acht Schritte, um eine Verlangsamung zu bemerken - und genau
# diese acht Schritte sind die Ueberlastung, die der Nutzer als "hackt,
# reagiert nicht, zieht nach" gemeldet hat. In der Zeit fragt das
# Frontend weiter im alten, schnellen Takt, obwohl ein Schritt
# inzwischen ein Mehrfaches kostet.
#
# DIE BEIDEN FEHLERRICHTUNGEN TUN UNTERSCHIEDLICH WEH, und das ist der
# ganze Grund fuer die Asymmetrie:
#   zu LANGSAM fragen  -> man drueckt eben noch einmal, faellt kaum auf
#   zu SCHNELL fragen  -> Stau, Haenger, Nachziehen = der gemeldete Fehler
# Bei einer Groesse, deren Fehler so verschieden wiegen, ist ein
# symmetrischer Mittelwert die falsche Form.
#
# WARUM NICHT SOFORT (Fenster 1). Das war die erste Fassung, und
# tools/test_vsync_und_wiederholrate.py hat sie zu Recht abgelehnt:
# Test 12 sichert seit Build 93 zu, dass "ein einzelnes langsam
# geladenes Cover die Wiederholrate nicht sofort halbiert". Dieser
# Einwand gilt - beim Scrollen laesst das Frontend die Cover-Spalte
# zwar aus (siehe _nav_active), aber ein einzelner teurer Schritt
# kommt trotzdem vor, etwa wenn das sichtbare Fenster ueber seinen
# Rand hinaus muss. Ein Ausreisser darf den Takt nicht festnageln.
#
# ZWEI ist der Kompromiss, und er ist nachgerechnet: eine ANHALTENDE
# Verlangsamung von 69 auf 284 ms ist nach drei Schritten erfasst
# (statt acht), ein EINZELNER Ausreisser bewegt den Boden nur um die
# halbe Strecke und wird vom naechsten billigen Schritt wieder
# eingesammelt.
REPEAT_MESS_FENSTER_HOCH = 2
# BUILD 302: die beiden Fenster oben sind ERSETZT. Sie bleiben als
# Konstanten stehen, weil der lange Text darueber die Begruendung
# traegt und weil REPEAT_MESS_FENSTER weiterhin die Laenge des
# Messfensters ist - nur die Rechnung dahinter ist eine andere.
#
# WARUM EIN MITTELWERT HIER DIE FALSCHE GROESSE WAR, und zwar ganz
# gleich, mit welchem Fenster.
#
# Gesucht ist kein Durchschnitt, sondern eine FRIST: "in welcher Zeit
# ist ein Schritt FAST IMMER fertig?" Ein Mittelwert beantwortet eine
# andere Frage, und seine Antwort ist per Definition in der Haelfte der
# Faelle zu knapp. Der Zuschlag REPEAT_MESS_RESERVE war der Versuch,
# das mit 15 Prozent auszubuegeln. Aus seinem Bericht (Abschnitt L,
# Bench 16, Liste raster): Mittel 20,32 ms, groesstes 60,43 ms. Die
# Spanne ist Faktor DREI - da buegelt kein Zuschlag von 15 Prozent
# etwas gerade.
#
# UND DAS FENSTER MACHTE ES SCHLIMMER, NICHT BESSER. Mit
# REPEAT_MESS_FENSTER_HOCH = 2 zieht ein EINZELNER teurer Schritt das
# Mittel um die halbe Strecke mit. Nachgerechnet mit genau seinen zwei
# Zahlen, bei Scrollgeschwindigkeit 2.0:
#
#   Ruhe 23,37 ms -> ein Ausreisser -> 46,43 ms (+99 %)
#   und 30 billige Schritte, bis es wieder bei 23,37 ist
#
# Der Abfrageabstand VERDOPPELT sich also durch einen einzigen teuren
# Schritt und braucht eine halbe Sekunde zurueck. Genau so fuehlt sich
# "ungleichmaessig" an - und es ist kein Nebeneffekt von Build 302,
# sondern war vorher genauso da, nur von der starren 40-ms-Grenze
# verdeckt (bei Tempo 1.0: 40,00 -> 46,43 ms, +16 %).
#
# DIE FORM, DIE BEIDES KANN. Statt eines gleitenden Mittels werden die
# letzten REPEAT_MESS_FENSTER Messungen aufgehoben, und massgeblich ist
# der ZWEITGROESSTE Wert darin (REPEAT_MESS_AUSREISSER = 1). Das ist
# ein hohes Quantil, also tatsaechlich eine Frist, und es erfuellt die
# beiden Zusagen, um die seit Build 93 und Build 297 gerungen wird,
# ohne sie gegeneinander abzuwaegen:
#
#   EIN Ausreisser unter acht Messungen ist der GROESSTE Wert und
#   damit nicht massgeblich -> er bewegt den Boden GAR NICHT, nicht
#   nur "um weniger als die Haelfte". Das ist strenger als die alte
#   Zusage aus Test 12, und es gibt nichts mehr zu erholen.
#
#   Eine ANHALTENDE Verlangsamung liefert beim ZWEITEN teuren Schritt
#   einen zweitgroessten teuren Wert -> erfasst nach zwei Schritten.
#   Das ist so schnell wie Fenster 2 und schneller als die drei
#   Schritte, die Build 297 erreicht hat.
#
# Beides zugleich war mit einem Mittelwert nicht zu haben: dort ist
# "reagiert schnell" und "laesst sich von einem Ausreisser nicht
# kapern" dieselbe Stellschraube in zwei Richtungen. Mit einem
# Quantil sind es zwei verschiedene Dinge - wie oft etwas teuer ist,
# und wie teuer.
REPEAT_MESS_AUSREISSER = 1
REPEAT_MESS_RESERVE = 1.15
REPEAT_FLOOR_MAX    = 0.50
REPEAT_FLOOR_MIN    = 0.04
# BUILD 302: die absolute Untergrenze, wenn der Nutzer AUSDRUECKLICH
# schneller gestellt hat UND eine Messung vorliegt.
#
# WARUM ES DIESE ZWEITE, TIEFERE GRENZE BRAUCHT. REPEAT_FLOOR_MIN steht
# seit Build 93 bei 40 ms, und die Begruendung darueber ist ehrlich:
# 25 Schritte/s sind sehr flott, und darunter enthaelt eine Messung mehr
# Rauschen als Signal. Beides stimmt - fuer die Vorgabe. Als harte
# Grenze macht es die Scrollgeschwindigkeit aber in genau dem Fall tot,
# fuer den sie gebaut wurde: ist ein Schritt BILLIGER als 40 ms, zieht
# die letzte Zeile von _tempo_anwenden() das Ergebnis wieder auf 40 ms
# hoch, und die Stufe 2.0 bewirkt nichts.
#
# NACHGERECHNET AN SEINEM BERICHT (Abschnitt L, Build 301, Scroll-
# geschwindigkeit 2.00):
#
#   Liste raster  (rechts)  Schritt 20,32 ms  noetig 23,37  Boden 40,00
#   Haupt raster  (rechts)  Schritt 21,38 ms  noetig 24,59  Boden 40,00
#   Haupt liste   (runter)  Schritt 21,81 ms  noetig 25,09  Boden 40,00
#
# Dreimal "noetig" deutlich unter "Boden" - das Geraet zeichnet in
# 20 ms, gefragt wird alle 40 ms. 25 Schritte je Sekunde, wo 43
# lieferbar waeren. Seine Meldung lautet woertlich "scrollt immer noch
# so scheisse", und das ist hier kein Gefuehl, sondern diese Tabelle.
#
# WARUM EINE BILDPERIODE DIE RICHTIGE GRENZE IST, und nicht einfach
# "gar keine". Mehr als ein Schritt je ausgegebenem Bild ist nicht
# DARSTELLBAR - der zweite Schritt waere fertig, bevor der erste je zu
# sehen war. Das ist keine Vorsicht und kein Geschmack, sondern die
# Ausgaberate: 60 Hz sind 16,6 ms. Eine Grenze, die man begruenden
# kann, ist einer runden Zahl immer vorzuziehen.
#
# IN DER PRAXIS BINDET SIE NIE. Die hoechste Stufe ist 2.0 (siehe
# SCROLL_TEMPO_STUFEN), und wirksam bleibt gemessen * REPEAT_MESS_RESERVE
# als harte Grenze - bei seinen Zahlen 23,37 bis 45,50 ms, also ueberall
# weit ueber 16,6. Die Konstante ist der Sicherheitsgurt fuer eine
# absurd kleine Messung, nicht der neue Arbeitspunkt.
REPEAT_FLOOR_BILD   = 1.0 / 60.0
# BUILD 336: Zeilensprung beim Halten auf den Stufen ueber 2x - siehe
# _sprung_merken(). SPRUNG_MAX haelt es lesbar: vier Zeilen je Bild
# sind bei 25 Bildern je Sekunde schon hundert Eintraege.
SPRUNG_AB = 2.0
SPRUNG_MAX = 4
# BUILD 306: wieviele Ereignisse ein Leseaufruf hoechstens holt.
#
# DER BEFUND. Nutzermeldung vom 07.11.: "wenn ich hoch und runter
# scrolle und dann mal eine richtung gedrueckt halte und dann nach oben
# gedrueckt halte reagiert manchmal die eingabe ueberhaupt nicht! oder
# sehr langsam und dauert lange".
#
# read_action() las bisher GENAU EIN Ereignis je os.read(). Eine
# gehaltene Taste liefert aber Buendel (EV_MSC, EV_KEY mit value==2,
# EV_SYN), und ein Pad mit Lagesensoren sendet dauernd - der
# Kommentar bei Build 280 nennt genau das Geraet, an dem es zuerst
# auffiel: "Die Lagesensoren senden dauernd, und keines ihrer
# Ereignisse ist eine Aktion."
#
# Jedes dieser Ereignisse kostete also einen eigenen Systemaufruf, UND
# ZWAR AUF DEM FADEN, DER AUCH ZEICHNET. Bei einem Schritt von 55 ms
# liegt beim naechsten Hinsehen ein ganzer Stapel vor, und der musste
# Stueck fuer Stueck abgeholt werden, bevor der echte Tastendruck
# dahinter sichtbar wurde.
#
# EIN BUENDEL IN EINEM AUFRUF. evdev liefert bei einem groesseren
# Puffer so viele vollstaendige Ereignisse, wie anliegen - flush()
# macht das in dieser Datei seit langem genauso ("os.read(d.fd,
# EVENT_SIZE * 64)"). 64 ist dieselbe Zahl und dieselbe Begruendung.
#
# WAS DABEI NICHT VERLOREN GEHEN DARF: wird mitten im Buendel eine
# Aktion gefunden, muss der REST aufgehoben werden - sonst faellt ein
# Loslassen hinter einem Tastendruck weg, und genau das war der Fehler
# aus Build 276, den Build 277 behoben hat. Dafuer gibt es
# _ereignis_rest, und der wird VOR dem naechsten select() abgearbeitet.
EREIGNIS_BUENDEL = 64
# BUILD 307: wieviele gestaute Navigationsschritte hoechstens zu EINEM
# Sprung zusammengefasst werden.
#
# DER BEFUND, Nutzermeldung vom 08.11.: "wenn ich 10 mal kurz
# hintereinander hoch druecke und dann wieder nach unten druecke bleibt
# er auch ab und zu haengen !! fuehlt sich bloed an".
#
# DAS IST EIN ANDERER FEHLER ALS DAS HALTEN, und die Messung sagt das
# auch: Abschnitt L 1b weist fuer alle drei Geraete 0 Ereignisse je
# Sekunde aus - es gibt keinen Dauerstrom. Was es gibt, ist ein STAU.
#
# Zehn kurze Drucker sind zehn Tastendruecke in wenigen Zehntelsekunden.
# Ein Listenschritt kostet laut Abschnitt J 46,57 ms. Die Druecke kommen
# also schneller an, als sie gezeichnet werden - sie sammeln sich im
# Puffer, und danach wird jeder einzeln abgearbeitet: rund eine halbe
# Sekunde Nachlauf, in der die Liste von selbst weiterwandert. Und
# drueckt er in dieser Zeit die andere Richtung, liegt die HINTER den
# neun restlichen. Das ist das "bleibt haengen".
#
# ZUSAMMENFASSEN IST HIER NICHT EIN WEGWERFEN. Wer zehnmal drueckt,
# will zehn Eintraege weiter - er bekommt sie, nur in EINEM Schritt
# statt in zehn. Die Endposition ist bitgenau dieselbe, gezeichnet wird
# einmal statt zehnmal, und die andere Richtung ist sofort dran.
#
# Die Obergrenze ist die Puffergroesse: mehr als EREIGNIS_BUENDEL
# Ereignisse holt ein Leseaufruf nicht, und ein Tastendruck sind
# mindestens zwei (Druecken und Loslassen). Mehr als die Haelfte kann
# also nie anliegen.
NAV_ZUSAMMEN_MAX = EREIGNIS_BUENDEL // 2
def _zeit_aus_proben(proben):
    """Build 302: aus den letzten Messungen die FRIST machen, in der ein
    Schritt fast immer fertig ist - nicht den Durchschnitt.

    Massgeblich ist der (REPEAT_MESS_AUSREISSER+1)-groesste Wert, bei
    der Vorgabe 1 also der zweitgroesste. Die lange Begruendung steht
    bei REPEAT_MESS_AUSREISSER.

    SOLANGE ES ZU WENIGE MESSUNGEN GIBT, gilt der GROESSTE Wert, und
    das ist die vorsichtige Seite: bei zwei Messungen waere der
    "zweitgroesste" die kleinere von beiden, und eine echte
    Verlangsamung beim zweiten Schritt wuerde uebersehen - genau der
    Fehler, den Build 297 behoben hat (Test 12b: "nach EINEM Schritt
    nach unten stimmt der Boden"). Zu langsam zu fragen merkt niemand,
    zu schnell zu fragen ist der gemeldete Fehler."""
    if len(proben) <= REPEAT_MESS_AUSREISSER + 1:
        return max(proben)
    return sorted(proben, reverse=True)[REPEAT_MESS_AUSREISSER]


# Zuordnung Aktion -> Achse: nur ein Wechsel INNERHALB derselben Achse
# gilt als Richtungswechsel (hoch<->runter, links<->rechts).
REPEAT_AXIS = {"up": "y", "down": "y", "left": "x", "right": "x"}

# NEUES FEATURE (Build 88, Nutzerwunsch: "Suche per Pad, mit der
# Tastenkombi Select gedrueckt halten und A druecken waere super.
# Schaukasten dann Select und X").
#
# DER HINTERGRUND, der das noetig macht: durchgezaehlt waren FUENF
# Funktionen ausschliesslich ueber die Tastatur erreichbar -
# Volltextsuche ("/"/F2), Buchstabensprung (alle Buchstabentasten),
# Zufallsspiel (F11), Durchgespielt-Markierung (F7) und der
# RA-Schaukasten (F6). Am Pad belegt waren nur A, B, X, Y, Start,
# Select, L/R, L2/R2 und Mode. Wer mit dem Controller auf dem Sofa
# sitzt, konnte in einer Liste mit tausenden Eintraegen also nur
# seitenweise blaettern.
#
# Freie Pad-Tasten gibt es aber keine mehr. Loesung: SELECT wird zum
# MODIFIKATOR - gehalten und mit einer zweiten Taste kombiniert loest
# es eine andere Aktion aus. Bewusst ueber die ZIELAKTION der zweiten
# Taste zugeordnet, nicht ueber deren Tastencode: wer sich im Menue
# eine eigene Belegung eingerichtet hat (Menuepunkt "Tastenbelegung
# anpassen"), behaelt die Kombination trotzdem, weil "die Taste, die
# OK ausloest" mitwandert.
# BUGFIX (Build 142, Nutzer-Rueckmeldung: "ab und zu, wenn ich lange
# eine Richtung gedrueckt habe und dann wieder ins Hauptmenue gehe und
# dann mit der Taste am Joypad in eine Kategorie will, oeffnet sich auf
# einmal die Volltextsuche").
#
# Genau das, was der Kommentar bei der Geraete-Aufraeumung weiter unten
# schon vorhergesagt hat: geht das LOSLASSEN von Select verloren, gilt
# Select fuer den Rest der Sitzung als gehalten - und Select+A ist die
# Suche. Abgeraeumt wurde bisher nur der eine Fall "Pad verschwindet".
#
# Verloren gehen kann es auch anders: ein langer Tastendruck erzeugt
# hunderte Ereignisse, direkt danach laeuft der Nachlade-Redraw. Ist
# das Frontend in dem Moment lange beschaeftigt - im Geraete-Profil des
# Nutzers standen Faelle mit 1089 ms und 722 ms -, kann der
# Eingabepuffer des Kernels ueberlaufen und ein Ereignis wegfallen.
# Das erklaert das "ab und zu".
#
# Deshalb ein Wachhund statt einer weiteren Sonderbehandlung: Select,
# das laenger als diese Zeit als "gehalten" gilt, ohne dass eine
# Kombination ausgeloest hat, gilt als losgelassen. Niemand haelt
# Select vier Sekunden und erwartet danach noch eine Kombination - und
# selbst wer es taete, bekaeme nur die einzelne Aktion statt der
# Kombination. Ein viel kleinerer Aerger als eine Suche aus dem Nichts.
SELECT_MAX_HOLD = 4.0

SELECT_COMBOS = {
    # "search_pad" statt "search": beides oeffnet dieselbe Suche, aber
    # nur der Pad-Weg blendet zusaetzlich den Buchstabenwaehler ein
    # (siehe _draw_letter_picker() in frontend.py). Wer eine Tastatur
    # hat, tippt weiter einfach los.
    "ok": "search_pad",         # Select + A  -> Suche mit Waehler
    "back_fe": "ra_showcase",   # Select + X  -> RA-Schaukasten
    # Build 114: L/R springen ohnehin schon seitenweise - mit Select
    # dazu gleich ganz an den Rand der Liste. Dieselbe Taste, dieselbe
    # Richtung, nur weiter; das muss man sich nicht getrennt merken.
    "left": "list_start",       # Select + L  -> an den Anfang
    "right": "list_end",        # Select + R  -> ans Ende
    # Build 122: Select + Y schaltet die Ansicht der Spieleliste um.
    # Y ALLEIN ist der naechste Musiktitel - das ist der Grund, warum
    # der Schluessel hier "music_next" heisst und nicht "y": diese
    # Tabelle ist nach der GRUNDAKTION der Taste geschluesselt, nicht
    # nach ihrer Beschriftung.
    "music_next": "ansicht",    # Select + Y  -> Ansicht wechseln
    # Build 142: Select + L2/R2 oeffnet den Filter. L2/R2 ALLEIN sind
    # der Favoritenschalter - dieselbe Ueberlegung wie bei "music_next"
    # oben: der Schluessel ist die Grundaktion der Taste, nicht ihre
    # Beschriftung.
    "favorite": "filter",       # Select + L2 -> Filter
    # BUILD 294: und Select + R2 ebenfalls, unveraendert.
    #
    # Diese Tabelle ist nach der GRUNDAKTION der Taste geschluesselt,
    # nicht nach ihrer Beschriftung (siehe "music_next" oben). R2s
    # Grundaktion heisst seit Build 294 "bildart" - ohne diesen
    # Eintrag waere Select+R2 also STILL aus dem Filter
    # herausgefallen, und zwar ohne Fehlermeldung. Genau die Sorte
    # Nebenwirkung, die man erst Wochen spaeter als Nutzermeldung
    # wiedersieht.
    "bildart": "filter",        # Select + R2 -> Filter, wie bisher
}
# Select ALLEIN soll weiterhin wie Zurueck wirken (und den bestehenden
# Dreifach-Select-Kurzbefehl fuers Beenden ausloesen). Damit sich beides
# nicht ins Gehege kommt, wird "select" jetzt erst beim LOSLASSEN
# gemeldet - und nur dann, wenn zwischendurch keine Kombination
# ausgeloest hat. Der Unterschied ist ein Tastendruck lang und faellt
# beim Bedienen nicht auf; ohne ihn wuerde jede Kombination zusaetzlich
# ein ungewolltes "zurueck" mitschicken.

def _absinfo(fd, axis):
    """min/max einer Achse per EVIOCGABS-ioctl auslesen."""
    buf = bytearray(24)
    fcntl.ioctl(fd, 0x80184540 + axis, buf)
    _val, amin, amax, _f, _fl, _res = struct.unpack("6i", buf)
    return amin, amax

def _achsen_maske_setzen(fd, achsen):
    """Beim Kernel nur diese Achsen bestellen (EVIOCSMASK, Build 322).

    struct input_mask { __u32 type; __u32 codes_size; __u64 codes_ptr; }
    - codes_ptr zeigt auf eine Bitmaske der ERLAUBTEN Codes. Die Maske
    gilt nur fuer diesen Dateigriff. Rueckgabe True, wenn der Kernel sie
    angenommen hat; ein aelterer Kernel (vor 4.4) kennt den Aufruf nicht,
    dann bleibt alles wie bisher."""
    try:
        import ctypes
        bits = (ctypes.c_ubyte * 8)()        # ABS_CNT = 64 Bit
        for code in achsen:
            if 0 <= code < 64:
                bits[code // 8] |= 1 << (code % 8)
        maske = struct.pack("IIQ", EV_ABS, 8, ctypes.addressof(bits))
        fcntl.ioctl(fd, EVIOCSMASK, maske)
        return True
    except (OSError, ValueError, ImportError):
        return False


def _mit_lesesperre(fn):
    """Waehrend fn laeuft, liest der Waechter NICHT (Build 322).

    Alles, was die Dateigriffe der Eingabegeraete liest oder den Puffer
    durchgeht, laeuft unter derselben Sperre - der Waechter nimmt sie nur
    ohne Warten (siehe _wache_schleife()). Damit liest immer genau EINER,
    und die Reihenfolge im Puffer ist die Reihenfolge, in der gelesen
    wurde. wait_game_exit() haelt sie waehrend des ganzen Spiels: dann
    ruht der Waechter, und die Exit-Kombination bekommt jedes Ereignis.

    Eine RLock: read_action() ruft rescan(), eingabe_anstehend() ruft
    abholen() - derselbe Faden darf erneut hinein.

    Ohne Sperre (InputManager ueber __new__ gebaut, wie in mehreren
    Tests) laeuft fn einfach so."""
    def innen(self, *a, **k):
        sperre = getattr(self, "_lese_lock", None)
        if sperre is None:
            return fn(self, *a, **k)
        with sperre:
            try:
                return fn(self, *a, **k)
            finally:
                if threading.current_thread() is threading.main_thread():
                    self._zuletzt_gelesen = time.monotonic()
    innen.__name__ = fn.__name__
    innen.__doc__ = fn.__doc__
    innen.__wrapped__ = fn
    return innen


def _wartezeit_zaehlen(fn):
    """Die Zeit in fn auf wartezeit_summe buchen (Build 325).

    Fuer die Lesewege, die auf einen DRUCK warten: read_action() und
    read_raw_key(). Die Hauptschleife in frontend.py misst, wie lange
    eine Aktion gebraucht hat - und ein Dialog, der waehrend dieser
    Aktion auf den Nutzer wartet (die Core-Auswahl beim Betreten einer
    Kategorie, jede Ja/Nein-Frage), stand bisher mit in dieser Zahl.
    Im Log vom 15.11.:

        RUCKLER: 956 ms busy (stream=224 haus=3 zeichnen=53 rest=676
        | ... vorige Aktion=ok Seite=1 Ansicht=liste)

    Wie viel von rest=676 die Maschine war und wie viel der Daumen,
    stand nirgends. Mit dieser Summe zieht die Hauptschleife das Warten
    heraus und weist es getrennt aus.

    Gebucht wird AUCH die Wartezeit von next_action() - die Hauptschleife
    nimmt ihren Stand deshalb an genau den Stellen, zwischen denen nur
    die Verarbeitung liegt (siehe run())."""
    def innen(self, *a, **k):
        t0 = time.monotonic()
        try:
            return fn(self, *a, **k)
        finally:
            self.wartezeit_summe = (getattr(self, "wartezeit_summe", 0.0)
                                    + (time.monotonic() - t0))
    innen.__name__ = fn.__name__
    innen.__doc__ = fn.__doc__
    innen.__wrapped__ = fn
    return innen


class Device:
    def __init__(self, path, name, is_kbd):
        self.path = path
        self.name = name
        self.is_kbd = is_kbd
        self.fd = os.open(path, os.O_RDWR)
        self.grabbed = False
        self.axis = {}            # axis -> (min, max)
        self.axis_state = {}      # axis -> -1/0/1 (fuer Flankenerkennung)
        for ax in (ABS_X, ABS_Y, ABS_HAT0X, ABS_HAT0Y, ABS_Z, ABS_RZ):
            try:
                self.axis[ax] = _absinfo(self.fd, ax)
                self.axis_state[ax] = 0
            except OSError:
                pass
        # Build 321: Zeitstempel auf die Uhr von time.monotonic() - siehe
        # EVIOCSCLOCKID oben. Gilt nur fuer UNSERE Sicht auf das Geraet
        # (die Uhr haengt am geoeffneten Dateigriff, nicht am Geraet);
        # MiSTer selbst merkt davon nichts.
        self.uhr_monoton = False
        try:
            fcntl.ioctl(self.fd, EVIOCSCLOCKID,
                        struct.pack("i", CLOCK_MONOTONIC))
            self.uhr_monoton = True
        except OSError:
            pass
        # Nach einem SYN_DROPPED bis zum naechsten SYN_REPORT alles
        # verwerfen (Protokoll des Kernels), und wie oft es vorkam.
        self.nach_drop = False
        self.verworfen = 0
        # Build 322: nur die Achsen, die wir auswerten - siehe EVIOCSMASK.
        self.maske_gesetzt = False
        if self.axis:
            self.maske_gesetzt = _achsen_maske_setzen(self.fd, self.axis)

    def tasten_jetzt(self):
        """Die Codes aller Tasten, die JETZT gedrueckt sind (EVIOCGKEY).
        Fuer den Abgleich nach einem SYN_DROPPED (Build 321)."""
        buf = bytearray(96)
        fcntl.ioctl(self.fd, EVIOCGKEY_96, buf)
        return {i * 8 + bit for i, byte in enumerate(buf) if byte
                for bit in range(8) if byte & (1 << bit)}

    def achse_jetzt(self, axis):
        """Der Wert, den diese Achse JETZT hat (EVIOCGABS)."""
        buf = bytearray(24)
        fcntl.ioctl(self.fd, 0x80184540 + axis, buf)
        return struct.unpack("6i", buf)[0]

    def grab(self, on):
        try:
            fcntl.ioctl(self.fd, EVIOCGRAB, 1 if on else 0)
            self.grabbed = on
        except OSError:
            pass

    def close(self):
        try:
            self.grab(False)
            os.close(self.fd)
        except OSError:
            pass

# ---------------------------------------------------------------------------
# BUILD 320: EIN BEWEGUNGSSENSOR IST KEIN PAD
# ---------------------------------------------------------------------------
#
# NUTZERMELDUNG: "ausserdem moechte ich das die joypad eingabe sofort
# erkannt und angenommen wird".
#
# DER BEFUND STEHT SEIT BUILD 306 IN SEINEM EIGENEN BENCH, Abschnitt L,
# und ich habe ihn vierzehn Builds lang als Auskunft gelesen statt als
# Auftrag:
#
#     Pad      event3      96 Ereignisse =     320 je Sekunde
#     Pad      event4    1545 Ereignisse =    5150 je Sekunde
#
#     "bei einem Schritt von 55 ms liegen im Schnitt 301 Ereignisse
#      vor, wenn der Zeichenfaden das naechste Mal hinsieht. Jedes
#      davon muss er lesen und verwerfen, BEVOR er den echten
#      Tastendruck findet - und das auf dem Faden, der auch zeichnet."
#
# 5150 Ereignisse je Sekunde drueckt kein Mensch. So sieht ein
# BEWEGUNGSSENSOR aus: ein 8BitDo im Switch-Modus meldet sich (wie ein
# Switch Pro Controller, ein DualShock 4 oder ein DualSense) als ZWEI
# Geraete - das Pad selbst und ein zweites namens "... IMU" bzw.
# "... Motion Sensors" mit Beschleunigung und Drehrate auf sechs
# Achsen, einige hundert Mal je Sekunde.
#
# EHRLICH DAZU: dass event4 genau das ist, ist ein SCHLUSS aus der
# Rate und nicht nachgesehen - der Bench hat bis Build 319 den Namen
# des Geraets nicht mit ausgegeben. Seit Build 320 tut er es, samt
# der Liste dessen, was uebersprungen wurde. Steht dort nach diesem
# Build weiterhin ein Geraet mit tausenden Ereignissen je Sekunde,
# war der Schluss falsch, und der Name sagt dann, was es ist.
#
# scan_devices() hat bis hierher JEDES Eingabegeraet genommen, das
# nicht MiSTers virtuelles ist. Der Sensor wurde also geoeffnet,
# gegriffen und gelesen wie ein Pad:
#
#   * Im Leerlauf kam select() nie zur Ruhe - das Frontend hat
#     ununterbrochen Sensorwerte gelesen und verworfen.
#   * Bei gehaltener Taste raeumt read_action() bis zu LEEREN_MAX
#     Runden zu je 64 Ereignissen ab. Was der Sensor in einem
#     Zeichenschritt nachliefert, wurde in JEDEM Schritt einzeln durch
#     struct.unpack und _translate() gezogen - in Python, auf dem
#     Faden, der auch zeichnet. Abschnitt J des Bench merkt davon
#     nichts (dort drueckt niemand), im Betrieb kam es auf jeden
#     Schritt obendrauf.
#   * Und die Achsen des Sensors heissen ABS_X und ABS_Y - genau wie
#     die des Steuerkreuzes. Gedeutet wurden sie also als Stick. Dass
#     daraus keine Geisterschritte wurden, liegt nur daran, dass die
#     Erdbeschleunigung unter der Ausloeseschwelle bleibt.
#
# WORAN MAN IHN ERKENNT, und zwar ohne ein einziges Geraet beim Namen
# zu kennen: der Kernel sagt es selbst. In /proc/bus/input/devices
# steht fuer jedes Geraet eine Zeile "B: PROP=", und Bit 6
# (INPUT_PROP_ACCELEROMETER) heisst woertlich "das ist ein
# Beschleunigungssensor". Dazu die zweite, unabhaengige Eigenschaft:
# ein Sensor hat KEINE EINZIGE TASTE - die Zeile "B: KEY=" fehlt ganz.
# Ein Geraet ohne Tasten kann im Frontend nichts ausloesen, was man
# nicht auch versehentlich durch Kippen ausloesen wuerde.
#
# DREI Merkmale schliessen aus, jedes fuer sich: das PROP-Bit, die
# fehlende KEY-Zeile, und als drittes der NAME ("IMU", "Motion
# Sensors", "Accelerometer", "Gyro"). Der Grund fuer die Dopplung:
# aeltere Kernel-Treiber setzen das PROP-Bit nicht, und ein Treiber,
# der dem Sensor versehentlich eine Taste mitgibt, haette sonst alle
# drei Sicherungen auf einmal umgangen.
#
# TASTATUREN BLEIBEN IMMER - auch eine ohne erkennbare KEY-Zeile. Eine
# uebersprungene Tastatur waere der schlimmste denkbare Ausgang dieser
# Aenderung (kein F1, kein Esc), ein zuviel gelesenes Geraet der
# harmloseste.
INPUT_PROP_ACCELEROMETER = 6

# Ganze Woerter, damit "Gyro" nicht in einem Herstellernamen anschlaegt.
_SENSOR_NAME = re.compile(
    r"(?i)(\bIMU\b|\bMotion Sensors?\b|\bAccelerometer\b|\bGyro(scope)?\b)")

# Was uebersprungen wurde - nur zum Nachsehen (Log, Bench Abschnitt L).
# [(pfad, name, grund), ...]
UEBERSPRUNGEN = []


def geraet_grund_zum_ueberspringen(block):
    """Warum dieses Geraet NICHT geoeffnet wird - oder None.

    block ist der Abschnitt eines Geraets aus /proc/bus/input/devices.
    Eigene Funktion, damit sich die Regel an echten Abschnitten pruefen
    laesst, ohne dass ein Geraet angeschlossen sein muss (siehe
    tools/test_eingabegeraete.py)."""
    if "kbd" in block:
        return None
    m = re.search(r"^B: PROP=([0-9a-fA-F ]+)$", block, re.M)
    if m:
        try:
            # Mehrere Woerter gibt es nur bei mehr als 32/64 Bits; das
            # niederwertigste steht hinten.
            prop = int(m.group(1).split()[-1], 16)
        except (ValueError, IndexError):
            prop = 0
        if prop & (1 << INPUT_PROP_ACCELEROMETER):
            return "Bewegungssensor"
    if not re.search(r"^B: KEY=", block, re.M):
        return "keine Tasten"
    n = re.search(r'^N: Name="([^"]*)"', block, re.M)
    if n and _SENSOR_NAME.search(n.group(1)):
        return "Bewegungssensor (Name)"
    return None


# BUILD 395: WAS EIN GERAET KANN, UND WER ES IST.
#
# NUTZER (MiSTer Pi, ohne Tastatur, mit einem PlayStation-Classic-
# Empfaenger): "bleib ich im osd hängen und Frontend läuft noch Musik".
# Das F9 fuer den Bildwechsel ging in die "Consumer Control"-
# Nebenschnittstelle des Pads - die hat einen kbd-Handler, kann aber
# kein F9 senden (in /proc/bus/input/devices fehlt das Bit in "B: KEY=").
# Der Kernel verwirft eine Taste, die ein Geraet nicht hat, still.
#
# Deshalb steht hier je Geraet, welche Tasten es ueberhaupt senden kann
# (aus der KEY-Zeile) und seine Hersteller-/Geraetenummer (fuer die
# OSD-Belegung, fe/osd_belegung.py). Gefuellt von scan_devices();
# fehlt ein Geraet hier, gilt: unbekannt - und dann bleibt alles wie
# bisher.
GERAETE_INFO = {}     # Pfad -> {"vid", "pid", "tasten" (frozenset|None)}

# Unser eigenes virtuelles Geraet (fe/virtuelle_tastatur.py) - wie
# MiSTers eigenes nie als Eingabe oeffnen.
from fe.virtuelle_tastatur import NAME as _EIGENES_VIRTUELLES   # noqa: E402

_LONG_BITS = struct.calcsize("l") * 8


def tasten_aus_block(block, wortbreite=None):
    """Die Codes aller Tasten, die ein Geraet senden KANN (Zeile
    "B: KEY=" in /proc/bus/input/devices) - oder None, wenn die Zeile
    fehlt. Die Woerter sind so breit wie ein long des Kernels; das
    niederwertigste steht hinten."""
    m = re.search(r"^B: KEY=([0-9a-fA-F ]+)$", block, re.M)
    if not m:
        return None
    breite = wortbreite or _LONG_BITS
    raus = set()
    for i, wort in enumerate(reversed(m.group(1).split())):
        try:
            w = int(wort, 16)
        except ValueError:
            return None
        b = 0
        while w:
            if w & 1:
                raus.add(i * breite + b)
            w >>= 1
            b += 1
    return frozenset(raus)


def kennung_aus_block(block):
    """(vid, pid) aus der Zeile "I: Bus=... Vendor=... Product=..." -
    oder (None, None)."""
    m = re.search(r"^I: .*Vendor=([0-9a-fA-F]+) Product=([0-9a-fA-F]+)",
                  block, re.M)
    if not m:
        return None, None
    return int(m.group(1), 16), int(m.group(2), 16)


def kann_taste(pfad, code):
    """Kann dieses Geraet die Taste senden? Unbekannt zaehlt als ja."""
    info = GERAETE_INFO.get(pfad)
    tasten = info.get("tasten") if info else None
    return tasten is None or code in tasten


def ziel_waehlen(geraete, code=None):
    """Der Pfad, in den eine Taste eingespeist wird - oder None, wenn
    keins der Geraete sie senden kann.

    geraete: [(Pfad, Name, ist_Tastatur)] in der Reihenfolge der Liste.
    Die Wahl wie seit jeher: zuerst "keyboard" im Namen, dann ein Geraet
    mit kbd-Handler, dann das erste ueberhaupt - seit Build 395 jeweils
    nur, wenn es die Taste auch senden KANN (siehe GERAETE_INFO). Weiss
    man das nicht, ist alles wie bisher. EINE Stelle fuer das Frontend
    (InputManager.inject_ziel) und den Schnellstart
    (dragend_frontend.geraet_wie_frontend)."""
    code = KEY_F9 if code is None else code
    geraete = list(geraete)
    for pfad, name, _kbd in geraete:
        if "keyboard" in (name or "").lower() and kann_taste(pfad, code):
            return pfad
    for pfad, _name, kbd in geraete:
        if kbd and kann_taste(pfad, code):
            return pfad
    for pfad, _name, _kbd in geraete:
        if kann_taste(pfad, code):
            return pfad
    return None


def osd_belegung_setzen(dev, ordner=None):
    """Build 395: die Belegung aus MiSTers OSD an ein Pad haengen.

    dev.osd_belegung  was in input_<vid>_<pid>_v4.map steht (oder None)
    dev.umbelegung    {Code am Pad: Code fuers Frontend} - nur bei Pads
                      ohne die ueblichen Select/Start-Codes, sonst leer
    dev.ausstieg      (Codes, lang, osd_im_weg) fuer L+R+Select+Start
                      im Spiel - oder None (die festen Belegungen)

    Nur gelesen. Ein Geraet, das keine der Tasten aus der Datei hat (die
    Medientasten-Schnittstelle desselben Pads), bekommt nichts."""
    info = GERAETE_INFO.get(getattr(dev, "path", None)) or {}
    faehig = info.get("tasten")
    # Nur Pads: Joystick-/Gamepad-Tasten (0x120-0x13f). Eine Tastatur -
    # auch eine, die im OSD als Pad belegt wurde - und eine Maus bekommen
    # nichts; ihre Tasten bleiben im Frontend, was sie sind.
    pad = faehig is None or any(0x120 <= c < 0x140 for c in faehig)
    bel = OSDB.lesen(info.get("vid"), info.get("pid"), ordner) if pad \
        else None
    if bel and faehig is not None \
            and not set(bel["tasten"].values()) & set(faehig):
        bel = None
    dev.osd_belegung = bel
    # Build 434: "Pad-Tasten wie im OSD" - siehe pad_wie_osd_aktiv().
    voll = bool(bel) and pad and pad_wie_osd_aktiv()
    dev.umbelegung = OSDB.umbelegung(bel, faehig, voll)
    dev.richtungs_achsen, dev.trigger_achsen = (
        OSDB.achsen(bel) if voll else ({}, {}))
    _osd_achsen_oeffnen(dev)
    # Build 396: welche Kombination (System -> Eingabe & Sprache ->
    # "Ausstieg am Pad"); "auto" ist fuer jedes Pad ausser der
    # PlayStation-Classic-Art genau die bisherige.
    art = OSDB.art_fuer(pad_ausstieg_art(), faehig)
    dev.ausstieg_art = art
    dev.ausstieg = OSDB.ausstieg(bel, faehig, ZUSTAND_AUSSTIEG[0][1], art) \
        if pad else None
    dev.ausstieg_achsen = frozenset()
    dev.ausstieg_text = None
    if dev.ausstieg:
        codes, lang, osd = dev.ausstieg
        dev.ausstieg_text = OSDB.tasten_text(codes, bel, faehig)
        if art == "schultern" and faehig is not None:
            # L2/R2 als Analog-Trigger (Xbox-artige Pads): statt der
            # Taste die Achse - der Zustand ist auch im Spiel lesbar
            # (EVIOCGABS, wie EVIOCGKEY).
            achsen = getattr(dev, "axis", None) or {}
            ersatz = {STANDARD_L2: ABS_Z, STANDARD_R2: ABS_RZ}
            fehlt = [c for c in codes if c not in faehig]
            if fehlt and all(ersatz.get(c) in achsen for c in fehlt):
                dev.ausstieg = (frozenset(c for c in codes if c in faehig),
                                lang, osd)
                dev.ausstieg_achsen = frozenset(ersatz[c] for c in fehlt)
            elif fehlt:
                LOG("Pad %s: L+R+L2+R2 geht an diesem Pad nicht (fehlt: %s)"
                    " - es gilt L+R+Select+Start"
                    % (getattr(dev, "path", "?"), fehlt))
                dev.ausstieg = None
                dev.ausstieg_text = None
    if bel or dev.ausstieg:
        teile = []
        if bel:
            teile.append("OSD-Belegung %s" % os.path.basename(
                OSDB.datei_name(info["vid"], info["pid"], ordner)))
        if dev.umbelegung:
            teile.append("umgelegt %s" % ", ".join(
                "%d->%d" % kv for kv in sorted(dev.umbelegung.items())))
        if voll:
            teile.append("wie im OSD")
        if dev.ausstieg:
            codes, lang, osd = dev.ausstieg
            teile.append("Ausstieg %s%s%s%s" % (
                dev.ausstieg_text, " (lang halten)" if lang else "",
                " - OSD liegt auf einer der Tasten" if osd else "",
                " [Trigger als Achse]" if dev.ausstieg_achsen else ""))
        LOG("Pad %s '%s': %s" % (getattr(dev, "path", "?"),
                                 getattr(dev, "name", "?"),
                                 "; ".join(teile)))


STANDARD_L2, STANDARD_R2 = OSDB.STANDARD["l2"], OSDB.STANDARD["r2"]

# BUILD 396: "Ausstieg am Pad" - siehe ARTEN in fe/osd_belegung.py.
PAD_AUSSTIEG_FILE = "/media/fat/frontend/pad_ausstieg"


def pad_ausstieg_art():
    """"auto" (Vorgabe), "lrss" oder "schultern"."""
    try:
        with open(PAD_AUSSTIEG_FILE, encoding="utf-8") as f:
            art = f.read().strip()
    except OSError:
        return "auto"
    return art if art in OSDB.ARTEN else "auto"


# BUILD 434: "Pad-Tasten wie im OSD" - siehe pad_wie_osd_aktiv().
PAD_WIE_OSD_FILE = "/media/fat/frontend/pad_wie_osd"
PAD_WIE_OSD_ARTEN = ("auto", "an", "aus")


def pad_wie_osd_art():
    """"auto" (Vorgabe), "an" oder "aus"."""
    try:
        with open(PAD_WIE_OSD_FILE, encoding="utf-8") as f:
            art = f.read().strip()
    except OSError:
        return "auto"
    return art if art in PAD_WIE_OSD_ARTEN else "auto"


def pad_wie_osd_setzen(art):
    """Speichern (ueber .tmp und os.replace); "auto" heisst: Datei weg."""
    try:
        if art not in ("an", "aus"):
            if os.path.exists(PAD_WIE_OSD_FILE):
                os.remove(PAD_WIE_OSD_FILE)
        else:
            d = os.path.dirname(PAD_WIE_OSD_FILE)
            if d:
                os.makedirs(d, exist_ok=True)
            tmp = PAD_WIE_OSD_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(art)
            os.replace(tmp, PAD_WIE_OSD_FILE)
    except OSError as e:
        LOG("Pad-Tasten wie im OSD: nicht gespeichert: %s" % e)
    return pad_wie_osd_art()


def pad_wie_osd_weiter():
    arten = PAD_WIE_OSD_ARTEN
    return pad_wie_osd_setzen(
        arten[(arten.index(pad_wie_osd_art()) + 1) % len(arten)])


def eigene_pad_belegung():
    """Steht in keymap_custom.json mindestens eine Pad-Taste?"""
    try:
        with open(KEYMAP_CUSTOM_FILE) as f:
            daten = json.load(f)
        return any(int(k) >= PAD_CODE_AB for k in daten)
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def pad_wie_osd_aktiv():
    """BUILD 434 - SOLLEN DIE PAD-TASTEN IM FRONTEND SO LIEGEN WIE IM OSD?

    NUTZER: "ich hätte gerne das die tastenbelegung genauso ist wie im
    osd selber". Seine Datei (8BitDo Ultimate, 2dc8:3106): A liegt auf
    der rechten Taste (305), B auf der unteren (304) - das Frontend nahm
    bisher fuer jedes Pad mit Select/Start die untere als Bestaetigen.

    "an":   jedes Pad mit OSD-Datei folgt ihr (Tasten, Richtungen, L2/R2).
    "aus":  wie bis Build 433 (nur Pads ohne Select/Start).
    "auto": an - AUSSER der Nutzer hat im Frontend schon selbst
            eingegriffen: "Bestaetigen/Abbrechen vertauschen" an, oder
            eine eigene Belegung mit Pad-Tasten aus der Zeit davor. Die
            sind auf die rohen Tasten gemacht; sie umzuwerfen waere genau
            die Ueberraschung, die niemand will."""
    art = pad_wie_osd_art()
    if art in ("an", "aus"):
        return art == "an"
    return not swap_ok_back_enabled() and not eigene_pad_belegung()


def pad_ausstieg_weiter():
    """Die naechste Art einstellen (ueber .tmp und os.replace) und
    zurueckgeben. "auto" heisst: Datei weg."""
    arten = OSDB.ARTEN
    neu = arten[(arten.index(pad_ausstieg_art()) + 1) % len(arten)]
    try:
        if neu == "auto":
            if os.path.exists(PAD_AUSSTIEG_FILE):
                os.remove(PAD_AUSSTIEG_FILE)
        else:
            d = os.path.dirname(PAD_AUSSTIEG_FILE)
            if d:
                os.makedirs(d, exist_ok=True)
            tmp = PAD_AUSSTIEG_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(neu)
            os.replace(tmp, PAD_AUSSTIEG_FILE)
    except OSError as e:
        LOG("Ausstieg am Pad: nicht gespeichert: %s" % e)
    return pad_ausstieg_art()


# ---------------------------------------------------------------------
# Build 405: TEXT TIPPEN (Town-Fenster, Freundesnachrichten). Die KEYMAP
# kennt nur grosse Buchstaben ("letter:A") - fuer Nachrichten braucht es
# klein/gross, Ziffern, Satzzeichen und Umlaute. Deutsche Belegung
# (QWERTZ) wie bei LETTER_KEYS. Nur Zeichen, die die Schrift des
# Frontends zeigen kann.
# ---------------------------------------------------------------------
KEY_LEFTSHIFT, KEY_RIGHTSHIFT, KEY_RIGHTALT = 42, 54, 100
TEXT_TASTEN = {
    # code: (normal, mit Umschalt, mit AltGr)
    2: ("1", "!", None), 3: ("2", '"', None), 4: ("3", "§", None),
    5: ("4", "$", None), 6: ("5", "%", None), 7: ("6", "&", None),
    8: ("7", "/", "{"), 9: ("8", "(", "["), 10: ("9", ")", "]"),
    11: ("0", "=", "}"), 12: ("ß", "?", "\\"),
    16: ("q", "Q", "@"), 17: ("w", "W", None), 18: ("e", "E", None),
    19: ("r", "R", None), 20: ("t", "T", None), 21: ("z", "Z", None),
    22: ("u", "U", None), 23: ("i", "I", None), 24: ("o", "O", None),
    25: ("p", "P", None), 26: ("ü", "Ü", None), 27: ("+", "*", "~"),
    30: ("a", "A", None), 31: ("s", "S", None), 32: ("d", "D", None),
    33: ("f", "F", None), 34: ("g", "G", None), 35: ("h", "H", None),
    36: ("j", "J", None), 37: ("k", "K", None), 38: ("l", "L", None),
    39: ("ö", "Ö", None), 40: ("ä", "Ä", None), 43: ("#", "'", None),
    44: ("y", "Y", None), 45: ("x", "X", None), 46: ("c", "C", None),
    47: ("v", "V", None), 48: ("b", "B", None), 49: ("n", "N", None),
    50: ("m", "M", None), 51: (",", ";", None), 52: (".", ":", None),
    53: ("-", "_", None), 86: ("<", ">", "|"), 57: (" ", " ", None),
}


def zeichen_fuer(code, umschalt=False, altgr=False):
    """Das Zeichen zu einem Tastencode (deutsche Belegung) - oder None."""
    eintrag = TEXT_TASTEN.get(code)
    if eintrag is None:
        return None
    if altgr:
        return eintrag[2]
    return eintrag[1] if umschalt else eintrag[0]


def _osd_achsen_oeffnen(dev):
    """Build 434: Achsen aus der OSD-Datei, die das Geraet bisher nicht
    abfragt (etwa ein zweites Steuerkreuz), dazunehmen - mit min/max und
    in der Kernel-Maske. Achsen, die es nicht hat, fallen weg."""
    achsen = getattr(dev, "axis", None)
    fd = getattr(dev, "fd", None)
    if achsen is None or fd is None:
        return
    neu = False
    for tabelle in (getattr(dev, "richtungs_achsen", None) or {},
                    getattr(dev, "trigger_achsen", None) or {}):
        for ax in list(tabelle):
            if ax in achsen:
                continue
            try:
                achsen[ax] = _absinfo(fd, ax)
                dev.axis_state[ax] = 0
                neu = True
            except (OSError, ValueError, TypeError):
                tabelle.pop(ax, None)
    if neu and getattr(dev, "maske_gesetzt", False):
        dev.maske_gesetzt = _achsen_maske_setzen(fd, achsen)


def umgelegt(dev, code):
    """Der Code, den das Frontend fuer diese Taste nimmt (Build 395)."""
    um = getattr(dev, "umbelegung", None)
    return um.get(code, code) if um else code


def scan_devices():
    """Alle echten Input-Geraete finden (MiSTers virtuelles ueberspringen
    - und seit Build 320 alles, was kein Pad und keine Tastatur ist)."""
    devs = []
    try:
        blocks = open("/proc/bus/input/devices").read().split("\n\n")
    except OSError:
        return devs
    del UEBERSPRUNGEN[:]
    GERAETE_INFO.clear()
    for b in blocks:
        if "event" not in b or "MiSTer virtual" in b \
                or _EIGENES_VIRTUELLES in b:
            continue
        m = re.search(r"event(\d+)", b)
        n = re.search(r'N: Name="([^"]*)"', b)
        if not m:
            continue
        path = "/dev/input/event" + m.group(1)
        name = n.group(1) if n else "?"
        grund = geraet_grund_zum_ueberspringen(b)
        if grund:
            UEBERSPRUNGEN.append((path, name, grund))
            continue
        vid, pid = kennung_aus_block(b)
        GERAETE_INFO[path] = {"vid": vid, "pid": pid,
                              "tasten": tasten_aus_block(b)}
        devs.append((path, name, "kbd" in b))
    return devs

class InputManager:
    RESCAN_EVERY = 3.0            # Sekunden - fuer Hotplug neuer Pads

    # BUILD 296: SOLANGE KEIN PAD DA IST, WIRD OEFTER NACHGESEHEN.
    #
    # NUTZERMELDUNG: "ausserdem ist mir aufgefallen das mein joypad
    # 8bitdo manchmal erst Recht spaet nach einen Neustart oder
    # Kaltstart reagiert oder lagt".
    #
    # DER GRUND STECKT IN DER ZAHL DARUEBER. Nach einem Kaltstart
    # braucht ein Funk-Pad (Dongle anmelden, Verbindung aushandeln)
    # laenger als unser Start - der ist seit Build 292 bei knapp zwei
    # Sekunden. Taucht das Pad danach auf, sieht es erst der naechste
    # Blick, und der kommt bis zu RESCAN_EVERY = 3 Sekunden spaeter.
    # Genau das ist das gemeldete "erst recht spaet": man drueckt, und
    # eine Weile passiert nichts.
    #
    # WARUM DAS BILLIG IST, und deshalb ohne Messung vertretbar: ein
    # Blick ist EIN os.stat auf /dev/input. Das teure Teil
    # (scan_devices() liest und zerlegt /proc/bus/input/devices) laeuft
    # nur, wenn sich die mtime des Ordners geaendert hat - also genau
    # dann, wenn wirklich ein Geraet dazugekommen oder weggefallen ist.
    # Der kurze Takt kostet damit zwei zusaetzliche stat()-Aufrufe je
    # Sekunde, und zwar NUR, solange kein Pad offen ist.
    #
    # UND ER ENDET VON SELBST: sobald ein Pad da ist, gilt wieder der
    # normale Takt. Wer gar kein Pad benutzt (reine Tastatur), zahlt
    # dauerhaft diese zwei stat()-Aufrufe - gemessen an einem
    # Verzeichnisdurchlauf von 167 ms (Abschnitt H des Benchs) ist das
    # nichts, und die Alternative waere eine Frist, nach der das
    # Frontend aufhoert, nach dem Pad zu suchen. Die waere genau dann
    # falsch, wenn jemand sein Pad nach einer Minute einschaltet.
    RESCAN_OHNE_PAD = 0.4

    def _rescan_takt(self):
        """Wie lange bis zum naechsten Hotplug-Blick (Build 296).

        Kurz, solange KEIN Pad offen ist - siehe RESCAN_OHNE_PAD.

        getattr MIT VORGABE True, und die Richtung ist bewusst
        gewaehlt: in Betrieb liegen hier ausschliesslich Device-Objekte,
        die is_kbd immer haben. Ein Attrappen-Geraet aus einem Test hat
        es moeglicherweise nicht - die erste Fassung dieser Funktion
        hat tools/test_input_repeat.py mit einem AttributeError
        abgeschossen, und zwar MITTEN IM EINGABEWEG. Ein Absturz dort
        ist das Schlimmste, was diese Funktion anrichten kann; sie
        entscheidet ja nur ueber eine Wartezeit.

        Unbekannt gilt deshalb als "keine Tastatur-Ausnahme, also kein
        Pad" - dann bleibt der kurze Takt. Das kostet im schlimmsten
        Fall zwei stat()-Aufrufe je Sekunde zuviel und kann nie dazu
        fuehren, dass ein Pad uebersehen wird. Die andere Richtung
        (unbekannt = Pad) wuerde die Suche vorzeitig beenden, und
        genau das soll hier nicht passieren."""
        for d in self.devices.values():
            if not getattr(d, "is_kbd", True):
                return self.RESCAN_EVERY
        return self.RESCAN_OHNE_PAD

    def __init__(self):
        self.devices = {}
        self.want_grab = False
        # Geraetepfad, der vom Grab ausgenommen bleibt - siehe grab().
        self.grab_ausnahme = None
        self.last_scan = 0.0
        self.held = None          # (key_id, aktion, naechste_zeit, intervall)
        # Letzte TATSAECHLICHE Wiederholung (nicht: letzter Tastendruck) -
        # Grundlage fuer die verkuerzte Anlaufzeit beim Richtungswechsel,
        # siehe REPEAT_REVERSE_DELAY und _hold(). Bewusst nur bei einer
        # echten Wiederholung gesetzt: so gilt ein Scrollvorgang nur dann
        # als "laufend", wenn wirklich gescrollt wurde - einzelne
        # Tastendruecke hintereinander loesen die Verkuerzung nicht aus.
        # Welche Richtungen gerade eine ganze SEITE bewegen - haengt an
        # der Ansicht, siehe den Kommentar bei PAGE_ACTIONS. Vorgabe ist
        # die Listenansicht; das Frontend meldet Abweichungen.
        self.seiten_aktionen = set(PAGE_ACTIONS)
        self._last_repeat_time = 0.0
        self._last_repeat_act = None
        self._last_repeat_iv = REPEAT_INTERVAL
        self._last_input_mtime = None
        # Select-als-Modifikator (siehe SELECT_COMBOS): merkt sich, auf
        # welchem Geraet Select gerade gehalten wird, und ob waehrend
        # dieses Haltens schon eine Kombination ausgeloest hat.
        # GEAENDERT (Build 142): Menge -> {Geraetepfad: Zeitpunkt}.
        # Siehe SELECT_MAX_HOLD und _select_gehalten().
        self._select_down = {}
        self._select_kombiniert = False
        # Build 93: gemessene Zeichendauer je Achse ("y" = hoch/runter,
        # "x" = links/rechts) als gleitendes Mittel in Sekunden. Leer =
        # noch nichts gemessen, dann gelten die festen Boeden. Siehe
        # zeichenzeit_melden()/_repeat_floor().
        self._zeichenzeit = {}
        # BUILD 306: aufgehobene Ereignisse eines Buendels, siehe
        # EREIGNIS_BUENDEL und _aus_rest().
        self._ereignis_rest = deque()
        # BUILD 307: eine Aktion, die beim Zusammenfassen zuviel
        # gelesen wurde und beim naechsten Aufruf zuerst dran ist.
        self._vorgelegt = None
        # Build 376: der Code der Taste hinter der letzten Aktion (None
        # bei Achsen) - siehe schulter().
        self.letzter_code = None
        # BUILD 302: je Aktion die letzten Messungen, siehe
        # zeichenzeit_melden() und REPEAT_MESS_AUSREISSER.
        self._zeichenproben = {}
        # Build 321: wann es losging (fuer "x s nach dem Start" in den
        # Meldungen zu SYN_DROPPED) und wie oft der Kernel je Geraet
        # verworfen hat (Pfad -> Anzahl; Bench Abschnitt L).
        self._t_start = time.monotonic()
        self.syn_dropped = {}
        # Build 322: der Waechter - siehe wache_starten().
        self._lese_lock = threading.RLock()
        self._zuletzt_gelesen = time.monotonic()
        self._wache_faden = None
        self._wache_ende = threading.Event()
        self.wache_laeufe = 0
        self.wache_geholt = 0
        self.rescan(force=True)

    # BUILD 192: wann die zuletzt gelieferte Aktion entstanden ist
    # (time.monotonic()). Hier als KLASSENvorgabe, damit jede Attrappe
    # in den Tests sie hat, ohne sie nachbauen zu muessen - die Lehre
    # aus Build 181.
    eingabe_zeit = 0.0
    # BUILD 276: wie oft eine FAELLIGE Wiederholung trotz eintreffender
    # (aktionsloser) Ereignisse ausgeliefert wurde - also wie oft die
    # alte Regel sie aufgehalten haette. Klassenvorgabe aus demselben
    # Grund wie oben.
    repeat_durchgelassen = 0
    # BUILD 277: wie viele Leer-Runden eine Abfrage hoechstens macht,
    # bevor ein faelliger Schritt Vorrang bekommt. Jede Runde liest ein
    # Ereignis je Geraet; ein Tasten-Buendel umfasst drei (EV_MSC,
    # EV_KEY, EV_SYN). 64 ist also weit mehr als jedes Buendel - und
    # eine harte Grenze gegen einen Strom, der nie abreisst.
    LEEREN_MAX = 64
    # Build 321: wie lange das Ereignis, aus dem die letzte Aktion
    # entstand, UNGELESEN beim Kernel lag (Sekunden). 0.0, wenn das
    # Geraet keine monotone Uhr hat oder die Aktion eine faellige
    # Wiederholung war. Die Hauptschleife meldet grosse Werte als
    # EINGABE-STAU.
    eingabe_wartezeit = 0.0
    # Build 325: alle Zeit, die read_action() und read_raw_key() bisher
    # zusammen gelaufen sind (Sekunden) - siehe _wartezeit_zaehlen().
    wartezeit_summe = 0.0
    # Hoechstens so viele SYN_DROPPED-Zeilen je Sitzung im Log; danach
    # nur noch jede fuenfzigste. Gezaehlt wird immer.
    DROPPED_LOG_MAX = 20

    # Wie oft der Waechter nachsieht (Sekunden). Bei den 162 Ereignissen
    # je Sekunde aus Bench 22 (mit der Maske rund 100) und einer Schlange
    # in der Groessenordnung von hundert Ereignissen reicht das mehrfach.
    WACHE_TAKT = 0.1

    def wache_starten(self, takt=None):
        """Den Waechter starten (Build 322) - nur aus der Hauptschleife.

        WARUM EIN FADEN UND NICHT NOCH MEHR STELLEN, DIE ABHOLEN: das Log
        zeigt Wartezeiten, die keine einzelne Leerlauf-Arbeit erklaert.
        Wer jede lange Stelle einzeln mit abholen() versieht, uebersieht
        die naechste. Ein Faden sieht unabhaengig davon nach.

        WARUM ER DEM ZEICHNEN NICHTS WEGNIMMT: er schlaeft fast immer.
        Er wird nur aktiv, wenn die Hauptschleife das Pad 0,1 s lang nicht
        gelesen hat, und dann liest er ein paar Dutzend Ereignisse - das
        dauert auf dem Geraet einen Bruchteil einer Millisekunde.

        WARUM ER NICHTS AUSWERTET: held, axis_state, die Wiederholung,
        das Zusammenfassen aus Build 307 - all das gehoert read_action()
        und laeuft auf dem Hauptfaden. Der Waechter legt nur in den
        Puffer, und read_action() arbeitet den zuerst ab.

        Der Bench startet ihn NICHT (er ruft run() nicht auf): Abschnitt
        L.1b und M lesen die Geraete selbst, und zwei Leser wuerden sich
        die Ereignisse teilen."""
        if self._wache_faden is not None:
            return
        if getattr(self, "_lese_lock", None) is None:
            return
        self._wache_takt = takt or self.WACHE_TAKT
        self._wache_ende.clear()
        t = threading.Thread(target=self._wache_schleife,
                             name="eingabe-waechter", daemon=True)
        self._wache_faden = t
        t.start()
        LOG("Eingabe-Waechter gestartet (alle %.0f ms)"
            % (self._wache_takt * 1000.0))

    def wache_stoppen(self):
        t, self._wache_faden = getattr(self, "_wache_faden", None), None
        if t is None:
            return
        self._wache_ende.set()
        t.join(timeout=1.0)

    def _wache_schleife(self):
        takt = self._wache_takt
        # Build 431: UHRFEST.ruhen() statt _wache_ende.wait(takt). Nach
        # einem Uhrsprung zurueck (beim Nutzer eine Stunde, kurz nach dem
        # Start) haette wait() auf Python 3.9 so lange geschlafen - der
        # Waechter waere genau dann taub gewesen. Siehe fe/uhrfest.py.
        # Und weil er ohnehin alle 0,1 s wach ist: er meldet den Sprung.
        melder = UHRFEST.SprungMelder()
        while not UHRFEST.ruhen(self._wache_ende, takt):
            try:
                sprung = melder.pruefen()
                if sprung is not None:
                    LOG("UHR-SPRUNG: die Systemuhr ist um %s gesprungen"
                        % UHRFEST.sprung_text(sprung))
            except Exception:                            # noqa: BLE001
                pass
            sperre = self._lese_lock
            # OHNE WARTEN: haelt die Hauptschleife die Sperre, liest sie
            # gerade selbst (oder ein Spiel laeuft, siehe
            # _mit_lesesperre) - dann gibt es nichts zu tun.
            if not sperre.acquire(blocking=False):
                continue
            try:
                if time.monotonic() - self._zuletzt_gelesen < takt:
                    continue
                n = self.abholen()
                if n:
                    self.wache_laeufe += 1
                    self.wache_geholt += n
            except Exception:                            # noqa: BLE001
                # Ein Waechter, der eine Ausnahme wirft, waere schlimmer
                # als keiner - er stirbt dann still, und niemand merkt es.
                pass
            finally:
                sperre.release()

    def _richtung_aus_wert(self, dev, code, value):
        """Die Stellung einer Achse als -1/0/1 (Trigger: 0/1).

        EINE Stelle fuer diese Rechnung (Build 321): _translate() braucht
        sie fuer die Flanke, eingabe_anstehend() fuer die Frage "waere das
        eine Aktion?", und der Abgleich nach SYN_DROPPED fuer den echten
        Zustand. Drei Fassungen derselben Schwellen waeren drei
        Gelegenheiten, auseinanderzulaufen."""
        amin, amax = dev.axis[code]
        span = max(1, amax - amin)
        # Build 434: Trigger-Achsen aus der OSD-Datei (Seite 0 = zur
        # negativen Seite hin gedrueckt)
        trig = (getattr(dev, "trigger_achsen", None) or {}).get(code)
        if trig is not None or code in (ABS_Z, ABS_RZ):
            # BUILD 441: nicht mehr genau die Mitte. Bei manchen Pads
            # liegt auf diesen Achsen der rechte Stick (oder im OSD ist
            # L2/R2 auf einen Stick gelegt) - der steht in Ruhe bei 0,50
            # und zittert, und mit 0,5 als Grenze war das ein staendiges
            # Druecken und Loslassen von L2/R2. Zur negativen Seite hin
            # galt er in Ruhe sogar als dauernd gedrueckt.
            anteil = (value - amin) / span
            if trig is not None and not trig[1]:
                return 1 if anteil < 0.40 else 0
            return 1 if anteil > 0.60 else 0
        if code in (ABS_HAT0X, ABS_HAT0Y):
            return -1 if value < 0 else (1 if value > 0 else 0)
        rel = (value - amin) / span
        return -1 if rel < 0.30 else (1 if rel > 0.70 else 0)

    @_mit_lesesperre
    def abholen(self, runden=8):
        """Alles, was im Kernel bereitliegt, in den eigenen Puffer holen
        - ohne es auszuwerten (Build 321, siehe oben bei EVIOCSCLOCKID).

        NUR VOM HAUPTFADEN. _ereignis_rest gehoert read_action(); ein
        zweiter Faden, der hier anhaengt, waehrend dort abgearbeitet
        wird, waere ein Wettlauf um die Reihenfolge.

        Rueckgabe: die Zahl der abgeholten Ereignisse."""
        devs = getattr(self, "devices", None) or {}
        fds = {}
        for d in devs.values():
            fd = getattr(d, "fd", None)
            if isinstance(fd, int) and fd >= 0:
                fds[fd] = d
        if not fds:
            return 0
        rest = getattr(self, "_ereignis_rest", None)
        if rest is None:
            rest = self._ereignis_rest = deque()
        n = 0
        for _ in range(runden):
            try:
                r, _, _ = select.select(list(fds), [], [], 0)
            except (OSError, ValueError):
                return n
            if not r:
                break
            for fd in r:
                try:
                    data = os.read(fd, EVENT_SIZE * EREIGNIS_BUENDEL)
                except OSError:
                    continue
                for _off in range(0, len(data) - EVENT_SIZE + 1,
                                  EVENT_SIZE):
                    rest.append((fds[fd],)
                                + struct.unpack_from(EVENT_FMT, data, _off))
                    n += 1
        return n

    @_mit_lesesperre
    def eingabe_anstehend(self):
        """Wartet eine Eingabe, die eine AKTION ergeben kann? (Build 321)

        Fuer Arbeit im Leerlauf, die abbrechen soll, sobald jemand
        drueckt (index_warmlaufen in fe/art.py). Holt dafuer ab (siehe
        abholen()) und sieht im eigenen Puffer nach - OHNE etwas
        auszuwerten: held und axis_state bleiben unberuehrt, das tut
        erst read_action().

        "Kann eine Aktion ergeben" ist bewusst grosszuegig: jede Taste,
        die gedrueckt oder losgelassen wird, jede Achse, deren Stellung
        sich gegenueber axis_state aendert, und jedes SYN_DROPPED. Das
        blosse Rauschen eines Sticks (sein Bench: ein stetiger Strom in
        Ruhe) zaehlt nicht - sonst braeche die Vorarbeit bei jedem Pad
        nach dem ersten Happen ab und kaeme nie voran."""
        if getattr(self, "_vorgelegt", None) is not None:
            return True
        self.abholen()
        rest = getattr(self, "_ereignis_rest", None)
        if not rest:
            return False
        for dev, _s, _us, etype, code, value in rest:
            if etype == EV_KEY:
                if value in (0, 1):
                    return True
            elif etype == EV_SYN:
                if code == SYN_DROPPED:
                    return True
            elif etype == EV_ABS:
                _ax = getattr(dev, "axis", None) or {}
                if code in _ax and (self._richtung_aus_wert(dev, code, value)
                                    != dev.axis_state.get(code, 0)):
                    return True
        return False

    def _verworfen_beginnen(self, dev):
        """Der Kernel hat Ereignisse dieses Geraets weggeworfen."""
        try:
            dev.nach_drop = True
            dev.verworfen = getattr(dev, "verworfen", 0) + 1
        except AttributeError:
            pass
        pfad = getattr(dev, "path", "?")
        _sd = getattr(self, "syn_dropped", None)
        if _sd is None:
            _sd = self.syn_dropped = {}
        _sd[pfad] = _sd.get(pfad, 0) + 1
        gesamt = sum(_sd.values())
        if gesamt <= self.DROPPED_LOG_MAX or gesamt % 50 == 0:
            _t0 = getattr(self, "_t_start", None)
            LOG("EINGABE: der Kernel hat ungelesene Ereignisse von %s '%s' "
                "verworfen (SYN_DROPPED, %d. Mal%s) - die Schlange war "
                "voll, weil zu lange niemand gelesen hat"
                % (pfad, getattr(dev, "name", "?"), _sd[pfad],
                   (", %.1f s nach dem Start" % (time.monotonic() - _t0))
                   if _t0 is not None else ""))

    def _neu_abgleichen(self, dev):
        """Nach einem SYN_DROPPED den WIRKLICHEN Zustand uebernehmen.

        Was zwischen Ueberlauf und SYN_REPORT war, ist verloren - ein
        Druck, der in dieser Zeit kam UND schon wieder losgelassen ist,
        laesst sich nicht wiederherstellen. Was sich wiederherstellen
        laesst, ist der Zustand, und genau der ist die gefaehrliche
        Haelfte:

          * eine Richtung, deren LOSLASSEN verloren ging, stuende sonst
            in axis_state weiter auf -1/1, und derselbe Druck danach
            ergaebe keine Aktion ("eingefroren");
          * eine Wiederholung (held), deren Loslassen verloren ging,
            liefe von selbst weiter;
          * eine Select-Taste, deren Loslassen verloren ging, machte aus
            dem naechsten Druck eine Kombination.

        Es wird KEINE Aktion erfunden. Eine Richtung, die jetzt noch
        gehalten wird, steht danach in axis_state - beim Loslassen wird
        sie sauber beendet, und der naechste Druck zaehlt wieder."""
        try:
            tasten = {umgelegt(dev, c) for c in dev.tasten_jetzt()}
        except Exception:                                # noqa: BLE001
            tasten = None
        _ax = getattr(dev, "axis", None) or {}
        for code in list(_ax):
            try:
                wert = dev.achse_jetzt(code)
            except Exception:                            # noqa: BLE001
                wert = None
            dev.axis_state[code] = (0 if wert is None
                                    else self._richtung_aus_wert(dev, code,
                                                                 wert))
        held = self.held
        pfad = getattr(dev, "path", None)
        if held is not None and held[0][0] == pfad:
            art, code = held[0][1], held[0][2]
            if art in ("k", "key"):
                noch = tasten is not None and code in tasten
            elif art == "a":
                soll = -1 if held[1] in ("left", "up") else 1
                noch = dev.axis_state.get(code, 0) == soll
            elif art == "a2":
                noch = dev.axis_state.get(code, 0) == 1
            else:
                noch = False
            if not noch:
                self.held = None
        _sd = getattr(self, "_select_down", None) or {}
        if pfad in _sd:
            sel = [c for c, a in KEYMAP.items() if a == "select" and c >= 0]
            if tasten is None or not any(c in tasten for c in sel):
                _sd.pop(pfad, None)
                self._select_kombiniert = False

    def _zeit_der_eingabe(self):
        """eingabe_zeit fuer die Aktion, die gerade aus dem Puffer kam:
        der Zeitstempel des Kernels, wenn er auf der monotonen Uhr liegt
        und plausibel ist, sonst jetzt. Setzt eingabe_wartezeit."""
        jetzt = time.monotonic()
        self.eingabe_wartezeit = 0.0
        e = getattr(self, "_letztes_ereignis", None)
        self._letztes_ereignis = None
        if e is not None and getattr(e[0], "uhr_monoton", False):
            ts = e[1] + e[2] / 1000000.0
            warte = jetzt - ts
            if 0.0 <= warte < 10.0:
                self.eingabe_wartezeit = warte
                return ts
        return jetzt

    def zeichenzeit_melden(self, act, dauer):
        """Build 93: das Frontend meldet nach jeder verarbeiteten Aktion,
        wie lange Verarbeitung + Neuzeichnen tatsaechlich gedauert haben.
        Daraus wird die Wiederholrate abgeleitet - siehe den
        ausfuehrlichen Kommentar bei REPEAT_MESS_FENSTER.

        Bewusst tolerant gegen Unsinn (None, 0, negative Werte durch
        Uhrensprung, absurd grosse Werte durch ein zwischendurch
        gestartetes Spiel): solche Meldungen werden verworfen, statt das
        Mittel zu vergiften. Die Obergrenze ist REPEAT_FLOOR_MAX - alles
        darueber wuerde ohnehin abgeschnitten und traegt nichts bei,
        wuerde das Mittel aber lange nachwirkend verzerren.

        BUILD 297 - ZWEI AENDERUNGEN, EINE URSACHE.

        NUTZERMELDUNG: "woran liegt das wenn ich in denn menues schnell
        nach oben drueucke mehrmals hintereinander und dann wieder nach
        unten drueucke mehrmals hintereinander das die eingabe dann
        manchmal hackt oder nicht reagiert und dann nachzieht?"

        1. GESCHLUESSELT WIRD MIT DER AKTION, NICHT MIT DER ACHSE.
           Hier stand REPEAT_AXIS.get(act), und REPEAT_AXIS ordnet
           "up" UND "down" derselben Achse "y" zu. Beide Richtungen
           haben sich damit EINEN Messwert geteilt - obwohl sie
           systematisch verschieden teuer sind. Aus seinem
           LATENZ-Protokoll:

               up/S1   19x Mittel  69 ms
               down/S1 18x Mittel 284 ms

           Rauf geht in schon Gesehenes (Cover warm), runter in neues
           Gebiet (Cover kalt) - der Bench nennt dieselben Zahlen
           (Spieleliste liste: 66 ms warm, 201 ms kalt). Faktor 4, und
           kein Zufall.

           Nach schnellem Hochscrollen stand der Boden damit bei
           69 x 1.15 = rund 80 ms. Beim Wechsel nach unten kostet ein
           Schritt aber 284 ms: das Frontend bekam VIERMAL mehr
           Auftraege, als es zeichnen kann. Die stauen sich, und weil
           Build 276 eine faellige Wiederholung ausdruecklich
           durchlaesst (auch wenn frische Ereignisse warten), werden
           sie alle abgearbeitet - genau das gemeldete "hakt, reagiert
           nicht, zieht nach".

           Andersrum faellt es kaum auf: erst runter (teuer, Boden
           hoch), dann rauf (billig) heisst langsamer fragen als
           moeglich. Dass seine Beschreibung genau die eine Richtung
           nennt, war der entscheidende Hinweis.

        2. DER MITTELWERT REAGIERT JETZT UNSYMMETRISCH.
           "alt + (dauer - alt) / 8" braucht rund acht Schritte, um
           eine Verlangsamung zu bemerken - und GENAU DIESE ACHT
           SCHRITTE sind die Ueberlastung. Die Trennung aus Punkt 1
           behebt den Richtungswechsel, aber nicht den ersten Wechsel
           ueberhaupt (da ist die neue Richtung noch nicht gemessen)
           und nicht eine kalte Strecke innerhalb einer Richtung.

           Wird ein Schritt TEURER, gilt der neue Wert deshalb
           SOFORT. Wird er billiger, weiter gemaechlich ueber das
           Fenster.

           DIE ASYMMETRIE IST ABSICHT UND HAT EINEN GRUND: zu langsam
           zu fragen merkt niemand - man druckt dann eben noch einmal.
           Zu schnell zu fragen ist der gemeldete Fehler. Bei einer
           Groesse, deren beide Fehlerrichtungen so verschieden weh
           tun, ist ein symmetrischer Mittelwert die falsche Form.

           EIN AUSREISSER KANN DAS NICHT KAPERN: Werte ueber
           REPEAT_FLOOR_MAX werden weiter verworfen (siehe unten), und
           der Boden ist ohnehin auf REPEAT_FLOOR_MAX gedeckelt. Im
           schlimmsten Fall fragt das Frontend also eine halbe Sekunde
           lang nur zweimal - und holt sich das Tempo ueber das
           Fenster zurueck.
        """
        if REPEAT_AXIS.get(act) is None:
            return
        try:
            dauer = float(dauer)
        except (TypeError, ValueError):
            return
        if not (0.0 < dauer <= REPEAT_FLOOR_MAX):
            return
        # BUILD 302: die letzten REPEAT_MESS_FENSTER Messungen aufheben
        # und daraus ein hohes Quantil bilden, statt ein gleitendes
        # Mittel fortzuschreiben. Die ganze Begruendung steht oben bei
        # REPEAT_MESS_AUSREISSER.
        #
        # getattr mit Rueckfall, aus demselben Grund wie bei
        # seiten_aktionen in _repeat_floor(): mehrere Tests bauen einen
        # InputManager ueber __new__, also ohne __init__.
        proben = getattr(self, "_zeichenproben", None)
        if proben is None:
            proben = self._zeichenproben = {}
        reihe = proben.get(act)
        if reihe is None:
            reihe = proben[act] = deque(maxlen=REPEAT_MESS_FENSTER)
        reihe.append(dauer)
        self._zeichenzeit[act] = _zeit_aus_proben(reihe)

    @_mit_lesesperre
    def rescan(self, force=False):
        # Billiger Schnellcheck: aendert sich /dev/input ueberhaupt? Neue
        # oder entfernte Geraete aendern die mtime des Ordners. Solange
        # die gleich bleibt (im Menue-Alltag praktisch immer), sparen wir
        # uns das teure Parsen von /proc/bus/input/devices - nur ein
        # einziger stat()-Syscall alle RESCAN_EVERY Sekunden statt
        # unnoetiger Dauerlast auf der eher schwachen CPU. Hotplug wird
        # weiterhin zuverlaessig erkannt, nur eben nicht teurer als noetig.
        self.last_scan = time.monotonic()
        try:
            mt = os.stat("/dev/input").st_mtime
        except OSError:
            mt = 0.0
        if not force and mt == self._last_input_mtime:
            return
        self._last_input_mtime = mt
        seen = set()
        _gefunden = scan_devices()
        # Build 320: einmal je Geraet ins Log, was NICHT geoeffnet wird
        # - sonst sucht man im Zweifel ein Pad, das stumm bleibt.
        _gemeldet = getattr(self, "_uebersprungen_gemeldet", None)
        if _gemeldet is None:
            _gemeldet = self._uebersprungen_gemeldet = set()
        for _p, _n, _g in UEBERSPRUNGEN:
            if _p not in _gemeldet:
                _gemeldet.add(_p)
                LOG("Geraet uebersprungen: %s '%s' (%s)" % (_p, _n, _g))
        for path, name, is_kbd in _gefunden:
            seen.add(path)
            if path not in self.devices:
                try:
                    d = Device(path, name, is_kbd)
                    # Die Ausnahme aus grab(..., ausser=...) gilt auch
                    # fuer ein Geraet, das erst jetzt auftaucht.
                    d.grab(self.want_grab
                           and path != getattr(self, "grab_ausnahme", None))
                    self.devices[path] = d
                    LOG("Geraet: %s '%s' kbd=%s achsen=%s"
                        % (path, name, is_kbd, sorted(d.axis)))
                    osd_belegung_setzen(d)
                except OSError as e:
                    LOG("Geraet %s nicht nutzbar: %s" % (path, e))
        for path in list(self.devices):
            if path not in seen:
                self.devices[path].close()
                del self.devices[path]
                # Verschwindet ein Pad, waehrend Select gehalten wird
                # (Funkverbindung weg, Kabel raus), kaeme das Loslassen
                # nie an - Select bliebe fuer den Rest der Sitzung als
                # Modifikator "haengen" und jedes A waere eine Suche.
                self._select_down.pop(path, None)
        if not self._select_down:
            self._select_kombiniert = False
        try:
            self._virtuell_bei_bedarf()
        except Exception as e:                           # noqa: BLE001
            LOG("Virtuelle Tastatur: %s" % e)

    def grab(self, on, ausser=None):
        """Eingabegeraete exklusiv uebernehmen - oder freigeben.

        "ausser" ist ein Geraetepfad, der AUSGENOMMEN bleibt (Build
        268). Gebraucht wird das genau einmal: waehrend der Anleitung
        gehoert das Pad uns (damit wir die Blaettertasten selbst
        einspeisen koennen und MiSTer die Knoepfe nicht sieht), die
        TASTATUR aber nicht - in ein gegriffenes Geraet eingespeiste
        Tasten bekommt nur der Greifer selbst, und das waeren dann
        wir statt des Betrachters.

        Die Ausnahme wird gemerkt, weil rescan() neu aufgetauchte
        Geraete nach want_grab greift - ohne das Merken waere die
        Ausnahme beim naechsten Hotplug-Blick wieder weg."""
        LOG("grab(%s%s)" % (on, (" ausser %s" % ausser) if ausser else ""))
        self.want_grab = on
        self.grab_ausnahme = ausser if on else None
        for d in self.devices.values():
            d.grab(on and d.path != ausser)

    def inject_ziel(self, code=None):
        """Das Geraet, in das inject() schreiben wuerde - oder None.

        HERAUSGELOEST (Build 268), damit der Aufrufer VORHER weiss,
        welches Geraet frei bleiben muss. Die Suche steht damit
        weiterhin an genau EINER Stelle; zwei Fassungen davon waeren
        genau der Nachbau, der in Build 260 die Cover gekostet hat.

        Build 395: die Wahl steht in ziel_waehlen() (auch fuer den
        Schnellstart) und nimmt nur ein Geraet, das die Taste senden
        kann. None heisst dann: keins kann es - inject() nimmt die
        eigene virtuelle Tastatur."""
        geraete = [(k, getattr(d, "name", ""), getattr(d, "is_kbd", False))
                   for k, d in self.devices.items()]
        pfad = ziel_waehlen(geraete, code)
        return self.devices.get(pfad) if pfad else None

    def _virtuell_bei_bedarf(self):
        """Build 395: kann keins der Geraete F9 senden (und weiss man das
        sicher), die virtuelle Tastatur gleich anlegen - nicht erst beim
        ersten F9. Dann hat MiSTer sie schon geoeffnet, wenn es zaehlt."""
        if VTAST.vorhanden() or not self.devices:
            return
        if any(GERAETE_INFO.get(p, {}).get("tasten") is None
               for p in self.devices):
            return
        if self.inject_ziel(KEY_F9) is None:
            VTAST.holen()

    def seiten_aktionen_setzen(self, aktionen):
        """Welche Richtungen gerade eine ganze Seite bewegen (Build 136).

        Wird beim Zeichnen gemeldet, weil nur das Frontend weiss, welche
        Ansicht offen ist. Aendert sich dabei nichts, passiert auch
        nichts - der Aufruf ist billig genug, um ihn bei jedem Bild zu
        machen."""
        # getattr aus demselben Grund wie in _repeat_floor(): dieses
        # Objekt kann ohne __init__ entstanden sein.
        neu = set(aktionen or ())
        if neu != getattr(self, "seiten_aktionen", None):
            self.seiten_aktionen = neu

    def _repeat_floor(self, act):
        """Kleinstmoegliches Wiederhol-Intervall fuer eine Aktion - fuer
        links/rechts bewusst groesser, siehe REPEAT_FLOOR_PAGE.

        Seit Build 93 nicht mehr fest, sondern an die TATSAECHLICH
        gemessene Zeichendauer gekoppelt (siehe zeichenzeit_melden() und
        den ausfuehrlichen Kommentar bei REPEAT_MESS_FENSTER). Solange
        noch nichts gemessen wurde - also beim allerersten Tastendruck
        nach dem Start - gelten unveraendert die bisherigen festen
        Werte; die Anpassung greift erst, wenn echte Zahlen vorliegen."""
        # getattr mit Rueckfall auf die Vorgabe: tools/test_input_repeat.py
        # baut einen InputManager bewusst ueber __new__, also ohne
        # __init__ und damit ohne dieses Feld - und derselbe Fall kann
        # bei einem Objekt aus einer aelteren Fassung auftreten. Ohne
        # den Rueckfall waere die Wiederholrate dann gar nicht mehr
        # berechenbar.
        seite = act in getattr(self, "seiten_aktionen", PAGE_ACTIONS)
        if seite:
            basis = minimum = REPEAT_FLOOR_PAGE
        else:
            basis, minimum = REPEAT_FLOOR, REPEAT_FLOOR_MIN
        # BUILD 297: der eigene Messwert dieser Richtung. Siehe die
        # lange Begruendung in zeichenzeit_melden() - hier stand
        # REPEAT_AXIS.get(act), womit "up" und "down" sich einen Wert
        # geteilt haben, obwohl sie um Faktor 4 verschieden teuer sind.
        gemessen = self._zeichenzeit.get(act)
        if gemessen is None:
            # NOCH NICHT GEMESSEN: der Partner derselben Achse ist die
            # bessere Schaetzung als der feste Grundwert - er beschreibt
            # dieselbe Liste, dieselben Zeilen, nur die andere
            # Richtung. Gebraucht wird das genau einmal je Richtung und
            # Sitzung; ab der ersten echten Messung zaehlt der eigene
            # Wert, und weil eine Verlangsamung sofort uebernommen wird
            # (siehe dort), ist eine zu optimistische Schaetzung nach
            # einem Schritt korrigiert.
            partner = REPEAT_AXIS.get(act)
            if partner is not None:
                for anderer, achse in REPEAT_AXIS.items():
                    if achse == partner and anderer != act:
                        gemessen = self._zeichenzeit.get(anderer)
                        if gemessen is not None:
                            break
        if gemessen is None:
            boden = basis
        else:
            boden = min(REPEAT_FLOOR_MAX,
                        max(minimum, gemessen * REPEAT_MESS_RESERVE))
        iv = self._tempo_anwenden(boden, gemessen, minimum, seite)
        self._sprung_merken(act, boden, iv, gemessen, seite)
        return iv

    def _sprung_merken(self, act, boden, iv, gemessen, seite):
        """Wieviele Zeilen EIN Wiederholschritt springt (Build 336).

        NUTZERWUNSCH: "Scrollgeschwindigkeit auf 2X ... koennen wir das
        noch schneller machen?" - Stufen 3x und 4x.

        DIE GRENZE AUS BUILD 93 BLEIBT: schneller fragen als das Bild
        zeichnet, staut nur (die Liste laeuft nach dem Loslassen
        weiter). Auf 2x ist die Wiederholung deshalb oft schon an der
        gemessenen Zeichendauer angeschlagen - eine hoehere Rate gibt
        es nicht. Was es gibt, ist eine groessere WEITE: wer in
        derselben Zeit zwei Zeilen statt einer weitergeht, scrollt
        doppelt so schnell, und gezeichnet wird trotzdem nur ein Bild.

        Gerechnet wird, wieviele Zeilen der gewuenschte Takt
        (boden / faktor) in das tatsaechlich lieferbare Intervall iv
        packt: k = iv * faktor / boden, gerundet, 1 bis SPRUNG_MAX.

        BEWUSST NUR:
          - ab Stufe ueber 2x (SPRUNG_AB) - bis 2x bleibt alles, wie es
            ist, auch fuer den, der sich daran gewoehnt hat;
          - hoch/runter - links/rechts sind Seiten oder Spalten, ein
            Doppelsprung dort waere ein Ruck, keine Beschleunigung;
          - mit einer Messung - ohne sie ist nicht bekannt, was das
            Geraet liefert.
        Angewandt wird der Wert nur auf eine Wiederholung im Endtempo,
        nie auf den ersten Druck - siehe read_action()."""
        k = 1
        if act in ("up", "down") and not seite and gemessen is not None \
                and boden > 0 and iv > 0:
            try:
                from fe.settings import load_scroll_tempo
                faktor = float(load_scroll_tempo())
            except Exception:                            # noqa: BLE001
                faktor = 1.0
            if faktor > SPRUNG_AB:
                k = int(round(iv * faktor / boden))
                k = max(1, min(SPRUNG_MAX, k))
        sprung = getattr(self, "_sprung_je_akt", None)
        if sprung is None:
            sprung = self._sprung_je_akt = {}
        sprung[act] = k

    def sprung_abholen(self):
        """Die Weite der zuletzt gelieferten Aktion (Build 336) - 1 fuer
        jeden echten Tastendruck, mehr nur fuer eine Wiederholung im
        Endtempo auf Stufe 3x/4x. Wird beim Abholen auf 1 gesetzt, damit
        derselbe Wert nie zweimal wirkt."""
        k = getattr(self, "wiederhol_sprung", 1) or 1
        self.wiederhol_sprung = 1
        return k

    def _tempo_anwenden(self, boden, gemessen, minimum, seite=False):
        """Die eingestellte Scrollgeschwindigkeit (Build 256) auf den
        berechneten Boden anwenden.

        DER FAKTOR WIRKT NUR NACH UNTEN FREI. Langsamer geht immer -
        wer lesen will, woran er vorbeifaehrt, bekommt das sofort.
        Schneller geht nur bis zu dem, was das Geraet TATSAECHLICH
        zeichnet: der gemessene Wert bleibt die harte Grenze.

        BUILD 302: und nur bis dahin, nicht bis zu einem Vorsichtswert
        daneben. Bis hierher stand am Ende max(minimum, ...) mit
        minimum = REPEAT_FLOOR_MIN = 40 ms, was die eingestellte
        Geschwindigkeit ueberall dort aufhob, wo ein Schritt billiger
        als 40 ms ist - auf seinem Geraet in drei von sechs Ansichten.
        Die lange Rechnung dazu steht unten an der Stelle selbst und
        bei REPEAT_FLOOR_BILD.

        Das ist keine Vorsicht, sondern die Lehre aus Build 93. Wer
        mehr Wiederholungen anfordert, als das Bild hergibt, bekommt
        keine schnellere Liste - der Ueberschuss staut sich, die Liste
        laeuft nach dem Loslassen weiter, und genau das nimmt man als
        "Lag" wahr. Ein Regler, der auf Stufe 2.0 die Bedienung
        schlechter macht als auf 1.0, waere ein Regler, den man besser
        nicht gebaut haette.

        Die Einstellung wird bei JEDEM Wiederholschritt gelesen - ueber
        denselben kurzlebigen Zwischenspeicher wie alle anderen
        (fe/zwischenspeicher.py). Ohne das muesste eine Aenderung im
        Menue hierher durchgereicht werden, und genau solche Drähte
        reisst spaeter jemand ab."""
        try:
            from fe.settings import load_scroll_tempo
            faktor = float(load_scroll_tempo())
        except Exception:                                # noqa: BLE001
            return boden
        if faktor <= 0 or faktor == 1.0:
            return boden
        neu = boden / faktor
        if gemessen is not None:
            # BEHOBEN IN BUILD 301: hier stand max(neu, gemessen) - also
            # der NACKTE Messwert als harte Grenze. Damit war die
            # Reserve aus Build 93 bei jeder Scrollgeschwindigkeit ueber
            # 1,0 weg, und das Frontend fragte genau im Takt des
            # DURCHSCHNITTS.
            #
            # NACHGERECHNET an den Zahlen seines Berichts vom 31.10.:
            #
            #   gemessen 39,75 ms -> Boden roh 45,71 ms -> ausgegeben 40,00
            #   gemessen 46,32 ms -> Boden roh 53,27 ms -> ausgegeben 46,32
            #
            # Die zweite Zeile ist der ganze Fehler: gefragt wurde alle
            # 46,32 ms, und genau 46,32 ms dauert ein Schritt IM MITTEL.
            # Die Haelfte aller Schritte ist langsamer als das Mittel -
            # jeder davon staut sich. Abschnitt L desselben Berichts
            # nennt die Spanne: Galerie Mittel 36,10 ms, groesstes
            # 72,94 ms.
            #
            # Dieselbe Sorte Fehler wie in Build 297, nur eine Etage
            # tiefer: dort teilten zwei Richtungen einen Messwert, hier
            # wird der Messwert ohne Reserve benutzt. Beides laeuft auf
            # "mehr anfordern als lieferbar" hinaus, und das ist das
            # gemeldete "hakt und zieht nach".
            #
            # Die Reserve gehoert ZUR Lieferzeit, nicht obendrauf: der
            # Mittelwert ist eine Schaetzung, und ohne Zuschlag liegt
            # man in der Haelfte der Faelle darunter.
            neu = max(neu, gemessen * REPEAT_MESS_RESERVE)
            # BUILD 302: und genau hier wurde die Einstellung wieder
            # eingesammelt. Die Zeile darunter lautete
            #
            #     return min(REPEAT_FLOOR_MAX, max(minimum, neu))
            #
            # mit minimum = REPEAT_FLOOR_MIN = 40 ms. Ein Rasterschritt
            # kostet auf seinem Geraet 20 ms, die Lieferzeit mit Reserve
            # ist 23,37 ms - und max(40, 23,37) ist 40. Die Stufe 2.0
            # hat also NICHTS getan, und zwar umso weniger, je
            # schneller das Zeichnen wurde. Die Builds 296 bis 301 haben
            # den Schritt von 26 auf 20 ms gedrueckt; jede dieser
            # Verbesserungen verschwand hinter dieser Zeile.
            #
            # DIE ZWEI MINIMA SIND NICHT DASSELBE, und das ist der Kern:
            #   links/rechts in der Liste (seite=True) -> 250 ms, und
            #     das ist eine MENSCHLICHE Grenze. Wer mehr als vier
            #     ganze Seiten je Sekunde springt, kann nicht mehr
            #     lesen, wo er gelandet ist. Schnellere Hardware aendert
            #     daran nichts, also bleibt sie unangetastet - siehe den
            #     Kommentar bei REPEAT_MESS_FENSTER.
            #   eine Zeile / eine Spalte (seite=False) -> 40 ms, und das
            #     ist nur ein Rausch-Schutz fuer die Vorgabe. Liegt eine
            #     Messung vor und hat der Nutzer ausdruecklich schneller
            #     gestellt, ist die Messung die bessere Auskunft als
            #     dieser Vorsichtswert.
            #
            # Die Messung bleibt die harte Grenze (die Zeile darueber).
            # Ersetzt wird nur der Vorsichtswert, und auch das nur bei
            # faktor > 1.0 - bei 1.0 und darunter aendert sich hier
            # nichts, worauf tools/test_vsync_und_wiederholrate.py und
            # tools/test_listen_kleinzeug.py weiter bestehen.
            if faktor > 1.0 and not seite:
                minimum = min(minimum, REPEAT_FLOOR_BILD)
        return min(REPEAT_FLOOR_MAX, max(minimum, neu))

    def _select_gehalten(self):
        """Wird Select JETZT noch gehalten? Siehe SELECT_MAX_HOLD.

        Raeumt dabei abgelaufene Eintraege weg - das ist der einzige
        Ort, der das tun muss: gefragt wird genau dann, wenn es darauf
        ankommt (eine Kombination stuende an), und ein abgelaufener
        Eintrag hat sonst keinerlei Wirkung."""
        if not self._select_down:
            return False
        jetzt = time.monotonic()
        for pfad, seit in list(self._select_down.items()):
            if jetzt - seit > SELECT_MAX_HOLD:
                self._select_down.pop(pfad, None)
        if not self._select_down:
            # Nichts mehr gehalten - dann ist auch die Merkung, dass
            # eine Kombination gewirkt hat, hinfaellig. Sonst
            # verschluckt das naechste echte Select-Loslassen sein
            # "zurueck".
            self._select_kombiniert = False
            return False
        return True

    def _hold(self, key_id, act):
        if act not in REPEAT_ACTIONS:
            return
        now = time.monotonic()
        floor = self._repeat_floor(act)
        # Das Start-Intervall darf den Boden nicht unterschreiten - bei
        # links/rechts liegt REPEAT_INTERVAL (0.14s) bereits darunter,
        # dort wird also von Anfang an mit dem groesseren Boden gearbeitet.
        delay, iv = REPEAT_DELAY, max(REPEAT_INTERVAL, floor)
        # Richtungswechsel mitten in einem laufenden Scrollvorgang -
        # siehe ausfuehrliche Begruendung bei REPEAT_REVERSE_DELAY oben.
        # Statt der vollen Anlaufsperre nur eine kurze Pause, und das
        # bereits erreichte Tempo wird beibehalten, statt den kompletten
        # Beschleunigungs-Anlauf von vorne zu beginnen.
        if (self._last_repeat_act is not None
                and REPEAT_AXIS.get(act) is not None
                and REPEAT_AXIS.get(act) == REPEAT_AXIS.get(self._last_repeat_act)
                and now - self._last_repeat_time < REPEAT_CONTINUE_WINDOW):
            # Auch die verkuerzte Anlaufzeit darf den Boden nicht
            # unterschreiten - sonst wuerde ein Links/Rechts-Wechsel
            # sofort wieder mehr anfordern als lieferbar ist.
            delay = max(REPEAT_REVERSE_DELAY, floor)
            iv = max(self._last_repeat_iv, floor)
        self.held = (key_id, act, now + delay, iv)

    def _release(self, key_id):
        if self.held and self.held[0] == key_id:
            self.held = None

    def _cancel_repeat(self):
        """Eine laufende Tasten-Wiederholung abbrechen, sobald eine NICHT
        wiederholbare Aktion kommt (Zurueck, OK, Menue, ...).

        BUGFIX (Nutzer-Rueckmeldung: "wenn ich in einem Ordner laenger
        gescrollt habe und dann einen Ordner zurueckgehe, bewegt sich der
        Cursor teilweise nicht und dann kommt auf einmal eine ploetzliche
        Bewegung"). Ursache: _translate() fasste self.held im Zweig fuer
        nicht wiederholbare Aktionen ueberhaupt nicht an - weder setzend
        noch loeschend. Wer beim Druecken von "Zurueck" die Richtungstaste
        noch gedrueckt hielt, dessen Wiederholung lief im uebergeordneten
        Ordner einfach weiter, ohne dass er etwas Neues gedrueckt hat.
        Der zugehoerige Loslass-Event kommt zwar spaeter und raeumt
        korrekt auf - bis dahin ist der Cursor aber schon von selbst
        weitergewandert. Ein bewusster Tastendruck auf etwas anderes
        beendet den Scrollvorgang jetzt sofort.

        Setzt auch die Merker fuer die verkuerzte Anlaufzeit zurueck
        (siehe _hold()) - nach einem Ordnerwechsel soll die naechste
        Richtungstaste wieder ganz normal mit voller Sperre anlaufen."""
        self.held = None
        self._last_repeat_act = None
        self._last_repeat_iv = REPEAT_INTERVAL

    # Wann zuletzt ein F9 ueber die Tastatur kam - 0.0 heisst "noch
    # nie". Klassenvorgabe, damit Attrappen in den Tests (die den
    # Konstruktor nicht durchlaufen) nicht darueber fallen.
    f9_gesehen = 0.0

    def _translate(self, dev, etype, code, value):
        if etype == EV_KEY:
            # Build 395: Pads ohne die ueblichen Select/Start-Codes (z. B.
            # PlayStation Classic) nach ihrer OSD-Belegung - siehe
            # osd_belegung_setzen(). Alle anderen: unveraendert.
            code = umgelegt(dev, code)
            # NEU (Build 207). KEY_F9 ist in der KEYMAP auf None gelegt,
            # weil MiSTer die Taste fuer den Anzeigewechsel braucht
            # (siehe dort) - das Frontend erfaehrt davon deshalb bisher
            # GAR NICHTS. Und genau das ist der Grund, warum nach einem
            # F9 des Nutzers niemand aufraeumt:
            #
            # _konsole_sichern() in frontend.py schreibt es selbst hin -
            # "jedes eingespeiste F9 weckt den Login-Prozess, und der
            # schreibt seinen Prompt in denselben Framebuffer, in den
            # wir zeichnen". Fuer das EIGENE F9 wird deshalb seit Build
            # 150 gleich hinterher aufgeraeumt (_f9_aufraeumen_ab).
            # Beim F9 des NUTZERS passiert dasselbe im Framebuffer -
            # nur hat es bisher niemand mitbekommen.
            #
            # Hier wird nur der Zeitpunkt notiert, nichts entschieden
            # und nichts zurueckgegeben: die Taste bleibt fuer das
            # Frontend wirkungslos, wie sie es sein muss. Auch das
            # selbst eingespeiste F9 landet hier, wenn es ueber die
            # eigenen Geraete zurueckkommt - harmlos, denn dann ist das
            # Aufraeumen ohnehin schon angesetzt.
            if code == KEY_F9 and value == 1:
                self.f9_gesehen = time.monotonic()
            if code in (BTN_DPAD_UP, BTN_DPAD_DOWN,
                        BTN_DPAD_LEFT, BTN_DPAD_RIGHT):
                key_id = (dev.path, "k", code)
                if value == 1:
                    act = KEYMAP.get(code)
                    self._hold(key_id, act)
                    return act
                if value == 0:
                    self._release(key_id)
                return None
            act = KEYMAP.get(code)
            if value == 1:
                self.taste_am_pad = code >= PAD_CODE_AB      # Build 489
            key_id = (dev.path, "key", code)
            # Select-als-Modifikator (siehe SELECT_COMBOS oben). Bewusst
            # VOR der Wiederholungs-Behandlung: "select" ist keine
            # wiederholbare Aktion, und die zweite Taste der Kombination
            # ebenfalls nicht.
            # GEAENDERT (Build 114): hier stand "die Richtungstasten
            # laufen unten ganz normal weiter, auch bei gehaltenem
            # Select". Das gilt jetzt nur noch fuer hoch/runter -
            # Select+L/R sind zu "an den Anfang"/"ans Ende" geworden
            # (L/R springen ohnehin schon seitenweise). Gehaltenes
            # Select ist dabei Absicht, kein Versehen: alleine gedrueckt
            # wirkt Select weiterhin wie Zurueck.
            if act == "select":
                if value == 1:
                    self._select_down[dev.path] = time.monotonic()
                    self._select_kombiniert = False
                    return None          # erst beim Loslassen melden
                if value == 0:
                    self._select_down.pop(dev.path, None)
                    if self._select_kombiniert:
                        # Die Kombination hat schon gewirkt - kein
                        # zusaetzliches "zurueck" hinterherschicken.
                        self._select_kombiniert = False
                        return None
                    self._cancel_repeat()
                    return "select"
                return None
            if value == 1 and act in SELECT_COMBOS and self._select_gehalten():
                self._select_kombiniert = True
                self._cancel_repeat()
                return SELECT_COMBOS[act]
            if act in REPEAT_ACTIONS:
                # Wiederholbare Aktionen (Navigation) laufen über unsere
                # EIGENE kontrollierte, beschleunigende Wiederholung -
                # die Auto-Wiederholung der Tastatur selbst (value==2)
                # wird ignoriert, sonst staut sich das bei ARM-Tempo
                # und laeuft nach dem Loslassen noch Sekunden nach.
                if value == 1:
                    self._hold(key_id, act)
                    return act
                if value == 0:
                    self._release(key_id)
                return None
            if value == 1:
                if act:
                    self._cancel_repeat()
                return act
            return None
        _trig = getattr(dev, "trigger_achsen", None) or {}
        if etype == EV_ABS and code in dev.axis and (
                code in _trig or (code in (ABS_Z, ABS_RZ) and code not in
                                  (getattr(dev, "richtungs_achsen", None)
                                   or {}))):
            # Analoger L2/R2-Trigger: Schwellwert-Erkennung (>50% =
            # "gedrueckt"), danach ganz normal ueber KEYMAP behandelt -
            # wie ein echter Tastencode frei belegbar (Pseudo-Code
            # AXIS_L2/AXIS_R2), inklusive derselben Wiederholungslogik
            # wie bei echten Tasten, falls die zugewiesene Aktion
            # wiederholbar ist (z.B. bei Belegung auf Navigation).
            pressed = self._richtung_aus_wert(dev, code, value)
            if pressed == dev.axis_state.get(code, 0):
                return None
            dev.axis_state[code] = pressed
            if code in _trig:                    # Build 434
                pseudo_code = _trig[code][0]
            else:
                pseudo_code = AXIS_L2 if code == ABS_Z else AXIS_R2
            key_id = (dev.path, "a2", code)
            act = KEYMAP.get(pseudo_code)
            if not pressed:
                self._release(key_id)
                return None
            self.taste_am_pad = True                         # Build 489
            if act in REPEAT_ACTIONS:
                self._hold(key_id, act)
                return act
            if act:
                self._cancel_repeat()   # siehe dort - gleiche Begruendung
            return act
        if etype == EV_ABS and code in dev.axis:
            direction = self._richtung_aus_wert(dev, code, value)
            if direction == dev.axis_state.get(code, 0):
                return None
            dev.axis_state[code] = direction
            key_id = (dev.path, "a", code)
            if direction == 0:
                self._release(key_id)
                return None
            # Build 434: wie im OSD - welche Achse waagerecht ist und ob
            # sie andersherum laeuft
            _ri = (getattr(dev, "richtungs_achsen", None) or {}).get(code)
            if _ri is not None:
                waagerecht = _ri[0]
                if _ri[1]:
                    direction = -direction
            else:
                waagerecht = code in (ABS_HAT0X, ABS_X)
            if waagerecht:
                act = "left" if direction < 0 else "right"
            else:
                act = "up" if direction < 0 else "down"
            self._hold(key_id, act)
            return act
        return None

    def _aus_rest(self):
        """Aufgehobene Ereignisse abarbeiten, bis eine Aktion kommt.

        BUILD 306. Rueckgabe: die Aktion, oder None wenn der Puffer
        leer ist, ohne dass eine Aktion darin stand.

        WICHTIG - DER PUFFER WIRD VOR DEM NAECHSTEN select() GELEERT.
        Ein Buendel kann ein Loslassen und danach einen neuen
        Tastendruck enthalten. Wer beim Tastendruck zurueckkehrt und
        den Rest liegenlaesst, verliert das Loslassen - das war der
        Fehler aus Build 276, den Build 277 behoben hat. Hier bleibt
        der Rest stehen und wird beim naechsten Aufruf zuerst
        angesehen, also vor jeder faelligen Wiederholung.

        Dass _translate() dabei Nebenwirkungen hat (es setzt und
        loescht self.held), ist Absicht und der Grund fuer die
        Reihenfolge: ein Loslassen im Puffer muss self.held raeumen,
        BEVOR die Wiederholung geprueft wird."""
        rest = getattr(self, "_ereignis_rest", None)
        if not rest:
            return None
        while rest:
            dev, _s, _us, etype, code, value = rest.popleft()
            # BUILD 321: das Protokoll nach einem Ueberlauf - siehe
            # SYN_DROPPED oben. Bis zum naechsten SYN_REPORT ist nichts
            # verlaesslich, danach gilt der abgefragte Zustand.
            if etype == EV_SYN:
                if code == SYN_DROPPED:
                    self._verworfen_beginnen(dev)
                    continue
                if code == SYN_REPORT and getattr(dev, "nach_drop", False):
                    dev.nach_drop = False
                    self._neu_abgleichen(dev)
                    continue
            if getattr(dev, "nach_drop", False):
                continue
            act = self._translate(dev, etype, code, value)
            if act:
                # Build 321: woher die Aktion kam, fuer eingabe_zeit.
                self._letztes_ereignis = (dev, _s, _us)
                # Build 376: welche TASTE es war - siehe schulter().
                self.letzter_code = code if etype == EV_KEY else None
                return act
        return None

    def gestaute_schritte(self, act, maximal=None):
        """Wieviele GLEICHE Navigationsschritte liegen noch im Puffer?

        BUILD 307. Rueckgabe: die Zahl der ZUSAETZLICHEN Schritte (0,
        wenn nichts gestaut ist). Der Aufrufer bewegt dann um
        1 + diese Zahl Eintraege und zeichnet EINMAL.

        KOSTET NICHTS, WENN NICHTS GESTAUT IST: gelesen wird
        ausschliesslich aus dem schon vorhandenen Puffer
        (_ereignis_rest), nie vom Geraet. Kein select(), kein
        os.read(), keine Wartezeit. Im Normalfall - ein Druck, ein
        Schritt - ist der Puffer leer und diese Funktion kehrt sofort
        mit 0 zurueck.

        EINE ANDERE AKTION WIRD ZURUECKGELEGT, nicht verschluckt.
        Liegt hinter den gleichen Schritten etwas anderes (die andere
        Richtung, ein OK, ein Zurueck), landet es in _vorgelegt und
        read_action() liefert es beim naechsten Aufruf als Erstes. Ein
        verschluckter Tastendruck waere ein schlimmerer Fehler als der,
        den dieser Build behebt.

        NUR NAVIGATION. Zwei OKs hintereinander sind zwei
        Entscheidungen und duerfen nicht zu einer werden; REPEAT_AXIS
        enthaelt genau die vier Richtungen und ist deshalb die
        richtige Liste."""
        if act not in REPEAT_AXIS:
            return 0
        if maximal is None:
            maximal = NAV_ZUSAMMEN_MAX
        n = 0
        while n < maximal:
            weiter = self._aus_rest()
            if weiter is None:
                break
            if weiter != act:
                self._vorgelegt = weiter
                break
            n += 1
        return n

    def schulter(self, act):
        """BUILD 376: kam dieses "left"/"right" von L oder R am Pad?

        NUTZER: "ich haette gerne, dass man mit L und R umblaettert am
        Joypad, an der Tastatur natuerlich nicht". L/R tragen in der
        Belegung dieselben Aktionen wie das Steuerkreuz (in Listen
        springen sie seitenweise) - wer im Heft-Betrachter zwischen
        Blaettern und Verschieben unterscheiden will, fragt hier nach
        der Taste. Eine eigene Belegung, die L/R etwas anderes gibt,
        liefert gar kein "left"/"right" - dann gilt das hier nie."""
        return (act in ("left", "right")
                and getattr(self, "letzter_code", None) in (BTN_TL, BTN_TR))

    @_wartezeit_zaehlen
    @_mit_lesesperre
    def read_action(self, timeout=None):
        """Blockierend (oder mit Timeout) auf die naechste logische
        Aktion warten. Geraete-Events haben IMMER Vorrang vor Halte-
        Wiederholungen, damit ein Loslassen nie verloren geht.

        BUGFIX (Nutzer-Rueckmeldung von echter Hardware: Bildschirm
        bleibt nach dem Start schwarz, ueberlebte sogar den v3.1-Fix,
        der flip()/VSync als Ursache ausschloss - also musste das
        eigentliche Haengenbleiben anderswo stecken): die Deadline-
        Pruefung stand bisher NUR am ENDE der Schleife. Schlaegt
        select.select() mit OSError fehl (z.B. ein kaputtes/abgezogenes
        Eingabegeraet), sprang der Code per "continue" DIREKT zurueck
        an den Schleifenanfang - UNTER UMGEHUNG der Deadline-Pruefung
        am Ende. Wiederholt sich der Fehler (z.B. weil rescan() dasselbe
        problematische Geraet immer wieder findet, ohne das
        zugrundeliegende Problem zu loesen), entsteht eine Endlosschleife,
        die die Zeitueberschreitung NIE prueft - unabhaengig vom
        uebergebenen timeout-Wert. Das erklaert vermutlich, warum der
        erste Fix (VSync in der Boot-Animation umgehen) allein nicht
        reichte: das eigentliche Haengenbleiben steckte in DIESER
        Funktion, nicht im Bildschirmaufbau selbst - read_action(timeout=
        ...) wird durch die neue Boot-Animation zum ALLERERSTEN MAL so
        frueh im Programmablauf aufgerufen, zu einem Zeitpunkt, an dem
        Eingabegeraete moeglicherweise noch nicht vollstaendig bereit
        sind.

        Fix: Deadline-Pruefung zusaetzlich an den ANFANG jeder
        Schleifenrunde verschoben - dadurch kann KEIN Pfad durch die
        Schleife (auch nicht nach einem continue) die Pruefung mehr
        umgehen. Selbst eine dauerhaft fehlschlagende select()-Abfrage
        kann die Funktion jetzt nicht mehr laenger als die angeforderte
        Zeit blockieren."""
        # BUILD 307: eine beim Zusammenfassen zuviel gelesene Aktion
        # ist die AELTESTE, die es gibt - sie geht allem vor, auch
        # einer faelligen Wiederholung. Siehe gestaute_schritte().
        # Build 336: jede Aktion ist zunaechst EIN Schritt weit; nur die
        # Wiederholung unten setzt mehr. Siehe sprung_abholen().
        self.wiederhol_sprung = 1
        _vor = getattr(self, "_vorgelegt", None)
        if _vor is not None:
            self._vorgelegt = None
            self.eingabe_zeit = time.monotonic()
            self.eingabe_wartezeit = 0.0
            return _vor
        deadline = None if timeout is None else time.monotonic() + timeout
        # BUGFIX (Nutzer-Rueckmeldung: "ausserdem kann ich durch
        # Tastendruck nicht abbrechen, oder er reagiert gar nicht" -
        # gemeint war "Miniaturen vorbereiten", das mit
        # read_action(timeout=0) auf einen Abbruch prueft).
        #
        # Genau dieser Aufruf konnte NIE etwas liefern. Bei timeout=0
        # ist deadline = jetzt; die Pruefung gleich hier oben griff
        # deshalb schon in der ERSTEN Schleifenrunde (time.monotonic()
        # ist beim zweiten Aufruf immer mindestens gleich gross), und
        # die Funktion kehrte zurueck, OHNE select() ueberhaupt
        # aufgerufen zu haben. Ein "Poll ohne Warten" war damit ein
        # "gar nicht nachsehen" - lautlos, weil None auch der normale
        # Rueckgabewert fuer "keine Taste" ist.
        #
        # Die Pruefung selbst muss bleiben (sie verhindert eine
        # Endlosschleife bei dauerhaft fehlschlagendem select(), siehe
        # ausfuehrlich oben). Deshalb wird sie nur fuer die erste Runde
        # ausgesetzt: es gibt garantiert genau einen Durchlauf, und
        # dieser eine Durchlauf wartet bei timeout=0 mit 0 Sekunden -
        # also ein echter, nicht blockierender Blick in die
        # Eingabe-Warteschlange. Fuehrt er ueber "continue" zurueck an
        # den Anfang, greift die Pruefung ab der zweiten Runde ganz
        # normal.
        erste_runde = True
        while True:
            now = time.monotonic()
            if deadline is not None and now >= deadline and not erste_runde:
                return None
            erste_runde = False
            # BUILD 306: ERST DER AUFGEHOBENE REST, DANN ALLES ANDERE.
            #
            # Steht hier noch etwas aus einem Buendel, ist es AELTER
            # als alles, was select() jetzt liefern koennte - und es
            # kann ein Loslassen sein, das self.held raeumen muss,
            # bevor die Wiederholung unten geprueft wird. Ein Puffer,
            # der erst nach dem Warten angesehen wird, ist ein Puffer,
            # der die Reihenfolge verdreht.
            _r_act = self._aus_rest()
            if _r_act:
                # Build 321: der Zeitstempel des Kernels - siehe
                # _zeit_der_eingabe(). Lag das Ereignis schon im Puffer,
                # weil abholen() es geholt hat, zaehlt die Wartezeit
                # trotzdem ab dem Druck.
                self.eingabe_zeit = self._zeit_der_eingabe()
                return _r_act
            if now - self.last_scan > self._rescan_takt():
                self.rescan()
            due = self.held is not None and now >= self.held[2]
            wait = 0.0 if due else self._rescan_takt()
            if not due:
                if deadline is not None:
                    wait = min(wait, max(0.0, deadline - now))
                if self.held is not None:
                    wait = min(wait, max(0.0, self.held[2] - now))
            fds = {d.fd: d for d in self.devices.values()}
            if not fds:
                # Nie laenger schlafen als der Aufrufer warten wollte -
                # sonst haette der neue Poll-Durchlauf (timeout=0, siehe
                # oben) ohne angeschlossenes Eingabegeraet eine halbe
                # Sekunde gekostet, und zwar bei JEDER Abfrage.
                time.sleep(min(0.5, wait) if deadline is not None else 0.5)
            else:
                try:
                    r, _, _ = select.select(list(fds), [], [], wait)
                except OSError:
                    self.rescan()
                    continue
                # DIE WARTESCHLANGE WIRKLICH LEEREN (Build 277)
                # ----------------------------------------------------
                # Build 276 hat den faelligen Schritt durchgelassen,
                # SOBALD ein Ereignis gelesen wurde - und damit die
                # Zusage gebrochen, auf der die alte Regel beruhte:
                # "ein Loslassen darf nie hinter einer Wiederholung
                # verloren gehen". Die Folge hat der Nutzer sofort
                # gemeldet: "wenn ich nach unten gedrueckt halte und
                # dann nach 2-3 Sekunden loslasse, scrollt er von
                # alleine weiter, bis ich eine andere Richtung
                # druecke."
                #
                # Jede Runde liest nur EIN Ereignis je Geraet. Eine
                # gehaltene Taste liefert aber Buendel (EV_MSC,
                # EV_KEY mit value==2, EV_SYN), und das Loslassen
                # steht hinten darin. Wer nach dem ersten Ereignis
                # abbiegt, laesst den Rest liegen.
                #
                # Also beides: erst leeren, dann die Wiederholung.
                # Geleert wird mit select(timeout=0) - die Geraete
                # sind blockierend geoeffnet (os.O_RDWR, siehe
                # rescan()), ein Leseversuch auf Verdacht wuerde also
                # haengen bleiben.
                # NUR WENN ES ETWAS ZU SCHUETZEN GIBT (Build 280)
                # ----------------------------------------------------
                # Build 277 hat IMMER geleert - auch dann, wenn gar
                # keine Wiederholung aussteht. Das hat den
                # Anleitungs-Betrachter lahmgelegt: "wenn ich jetzt die
                # anleitung schliessen will reagiert nichts mehr! das
                # ging vorher!"
                #
                # Warum: _anleitung_pult() macht alle 20 ms EINEN Blick
                # ohne Warten (read_action(timeout=0)), und ein solcher
                # Blick hat per Bauart genau EINE Runde (siehe
                # erste_runde oben). Build 277 verbrauchte diese eine
                # Runde darauf, bis zu LEEREN_MAX Ereignisse
                # wegzuraeumen - und sein Pad ist ein Nintendo Pro
                # Controller, der laut seinem dmesg ein ZWEITES
                # Eingabegeraet mitbringt:
                #
                #   input: Nintendo ... Pro Controller (IMU) as ...
                #
                # Die Lagesensoren senden dauernd, und keines ihrer
                # Ereignisse ist eine Aktion. Der Blick lief damit ins
                # Leeren, und der Tastendruck zum Schliessen kam nie
                # an.
                #
                # DAS LEEREN SCHUETZT GENAU EINE SACHE: dass ein
                # Loslassen nicht hinter einer faelligen Wiederholung
                # liegenbleibt (Build 277). Steht keine Wiederholung
                # aus, gibt es nichts zu schuetzen - dann gilt
                # unveraendert, was vor 277 galt: ein Ereignis je
                # Geraet, dann zurueck an den Anfang.
                #
                # Lehre: eine Behebung gehoert in den Fall, den sie
                # behebt. Build 277 war richtig und an der falschen
                # Stelle allgemein.
                got_event = False
                runden = 0
                # UND NIE BEI EINEM BLICK OHNE WARTEN. timeout=0
                # heisst "sieh einmal nach, ohne zu warten", und ein
                # solcher Blick hat per Bauart genau eine Runde. Wer
                # sie aufs Leeren verwendet, hat nicht nachgesehen -
                # genau das hat den Anleitungs-Betrachter lahmgelegt.
                leeren = (self.held is not None and timeout != 0)
                while r and runden < (self.LEEREN_MAX if leeren else 1):
                    runden += 1
                    for fd in r:
                        dev = fds[fd]
                        try:
                            # BUILD 306: EIN BUENDEL IN EINEM AUFRUF.
                            # Hier stand os.read(fd, EVENT_SIZE), also
                            # genau ein Ereignis je Systemaufruf. Die
                            # ganze Begruendung steht bei
                            # EREIGNIS_BUENDEL.
                            data = os.read(fd, EVENT_SIZE
                                           * EREIGNIS_BUENDEL)
                        except OSError:      # Geraet abgezogen
                            self.rescan()
                            continue
                        if len(data) < EVENT_SIZE:
                            continue
                        got_event = True
                        # ALLE vollstaendigen Ereignisse aufheben, in
                        # Ankunftsreihenfolge. Ein unvollstaendiger
                        # Rest am Ende kann nicht auftreten - evdev
                        # liefert nur ganze Ereignisse -, aber die
                        # Schranke kostet nichts und macht die
                        # Zusage sichtbar.
                        # getattr mit Anlegen, aus demselben Grund
                        # wie bei seiten_aktionen in _repeat_floor():
                        # mehrere Tests bauen einen InputManager ueber
                        # __new__, also ohne __init__.
                        _rest = getattr(self, "_ereignis_rest", None)
                        if _rest is None:
                            _rest = self._ereignis_rest = deque()
                        for _off in range(0, len(data) - EVENT_SIZE + 1,
                                          EVENT_SIZE):
                            _rest.append(
                                (dev,) + struct.unpack_from(EVENT_FMT,
                                                            data, _off))
                        act = self._aus_rest()
                        if act:
                            # BUILD 192: wann diese Aktion entstanden
                            # ist. Siehe eingabe_zeit - das ist die
                            # eine Zahl, die bisher fehlte, um Latenz
                            # ueberhaupt messen zu koennen.
                            #
                            # Bewusst time.monotonic() und NICHT der
                            # Zeitstempel aus dem evdev-Ereignis: der
                            # laeuft auf CLOCK_REALTIME, und auf dem
                            # MiSTer springt die Uhr beim ersten
                            # NTP-Abgleich um Stunden. Eine Messung,
                            # die davon abhaengt, misst irgendwann
                            # Unsinn. Der Unterschied ist
                            # bedeutungslos: wir haengen in select()
                            # und sind sofort dran.
                            #
                            # BUILD 321: "sofort dran" stimmt nur, wenn
                            # die Hauptschleife gerade in select() hing.
                            # Lief sie, lag der Druck im Kernel, und
                            # diese Zeit fehlte in jeder Messung. Seit
                            # EVIOCSCLOCKID ist der Zeitstempel des
                            # Kernels monoton - siehe _zeit_der_eingabe().
                            self.eingabe_zeit = self._zeit_der_eingabe()
                            return act
                    # Noch etwas da? Dann weiterleeren - aber nur, wenn
                    # ueberhaupt geleert wird (Build 280). Ohne
                    # ausstehende Wiederholung ist dieser zweite
                    # select() reine Arbeit ohne Zweck, und bei einem
                    # Pad mit Lagesensoren kommt er nie zur Ruhe.
                    if not leeren:
                        break
                    try:
                        r, _, _ = select.select(list(fds), [], [], 0)
                    except OSError:
                        r = []
                # JETZT ist die Warteschlange leer (oder der Strom
                # reisst nicht ab - siehe LEEREN_MAX). Erst hier darf
                # die Wiederholung dran, und nur hier kann kein
                # Loslassen mehr dahinter liegen.
                _faellig_jetzt = (self.held is not None
                                  and time.monotonic() >= self.held[2])
                if r:
                    # DER DAUERSTROM (Build 276/277). Eine gehaltene
                    # Taste erzeugt Ereignisse, die KEINE Aktion sind:
                    # die Auto-Wiederholung der Tastatur (EV_KEY mit
                    # value==2, in _translate() bewusst verworfen),
                    # EV_MSC, EV_SYN, beim Pad die unveraenderten
                    # Achsen. Reisst der Strom nicht ab, waere die
                    # faellige Wiederholung beliebig lange aufgehalten
                    # - und genau das war "bei gehaltener Taste lagt es
                    # ohne Ende" (im Mittel 291 ms je Schritt, dabei
                    # keine einzige RUCKLER-Zeile: wir waren nicht
                    # beschaeftigt, wir waren zu spaet).
                    #
                    # Nach LEEREN_MAX Runden liegt mehr vor, als jedes
                    # Buendel umfasst. Dann zaehlt der Schritt mehr als
                    # die Reihenfolge.
                    if not _faellig_jetzt:
                        continue
                    self.repeat_durchgelassen = \
                        getattr(self, "repeat_durchgelassen", 0) + 1
                elif got_event and not _faellig_jetzt:
                    continue
            if self.held is not None and time.monotonic() >= self.held[2]:
                kid, act, _faellig, iv = self.held
                # Untergrenze bewusst bei 0.08s (12.5/s) statt zuvor 0.05s
                # (20/s) - auf HDMI dauert ein volles Neuzeichnen auf
                # schwacher ARM-Hardware laenger als 0.05s, wodurch sich
                # Eingaben stauen konnten (spuerbarer "Lag" beim Halten
                # einer Richtungstaste). CRT ist so schnell, dass es den
                # Unterschied nicht merkt - 12.5 Spruenge/Sekunde sind
                # immer noch sehr flott fuer eine kleine Liste.
                # Untergrenze jetzt aktionsabhaengig (siehe
                # _repeat_floor()): hoch/runter behaelt die bisherigen
                # 0.08s, links/rechts bekommt den groesseren Boden, da
                # dort jeder Schritt eine ganze Seite neu aufbaut.
                _boden_jetzt = self._repeat_floor(act)
                iv = max(_boden_jetzt, iv * 0.85)
                self.held = (kid, act, time.monotonic() + iv, iv)
                # Build 336: die Weite erst im Endtempo. Waehrend des
                # Anlaufs (iv noch ueber dem Boden) springt nichts -
                # sonst wuerde schon der zweite Schritt nach dem
                # Druecken ueber Eintraege hinweggehen.
                if iv <= _boden_jetzt + 1e-9:
                    self.wiederhol_sprung = \
                        getattr(self, "_sprung_je_akt", {}).get(act, 1)
                # Nur HIER (bei einer echten Wiederholung) vermerken,
                # nicht bei jedem Tastendruck - siehe _hold()/
                # REPEAT_REVERSE_DELAY: nur ein nachweislich laufender
                # Scrollvorgang darf die verkuerzte Anlaufzeit ausloesen.
                self._last_repeat_time = time.monotonic()
                self._last_repeat_act = act
                self._last_repeat_iv = iv
                # BUILD 192: bei einer Wiederholung zaehlt der
                # FAELLIGKEITStermin, nicht der Augenblick.
                #
                # Der Nutzer drueckt hier nicht neu - er haelt. Was er
                # spuert, ist der Abstand zwischen zwei Schritten auf
                # dem Schirm. Wuerde hier "jetzt" stehen, waere die
                # gemessene Latenz per Bauart immer nahe null, egal wie
                # spaet der Schritt kommt. Der Termin sagt dagegen
                # genau, wie weit wir hinter dem Takt liegen - und das
                # ist die Groesse, die besser werden soll.
                self.eingabe_zeit = _faellig
                self.eingabe_wartezeit = 0.0     # Build 321: eine Wiederholung lag nirgends
                # Build 376: die Wiederholung kommt von derselben Taste.
                self.letzter_code = (kid[2] if isinstance(kid, tuple)
                                     and len(kid) > 2
                                     and kid[1] in ("k", "key") else None)
                return act
            if deadline is not None and time.monotonic() >= deadline:
                return None

    @_wartezeit_zaehlen
    @_mit_lesesperre
    def read_text_key(self, timeout=None):
        """Build 405: fuer das Tippen einer Nachricht. Liefert
            ("zeichen", "a")      eine Zeichentaste (mit Umschalt/AltGr)
            ("loeschen", None)    Ruecktaste
            ("aktion", "ok")      alles andere, wie im Betrieb belegt
                                  (Enter -> ok, Esc -> exit, Pad-Tasten)
        oder None nach timeout. Gehaltene Zeichen- und Ruecktasten
        wiederholen sich (Wiederholung der Tastatur)."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            now = time.monotonic()
            if now - self.last_scan > self._rescan_takt():
                self.rescan()
            wait = self._rescan_takt()
            if deadline is not None:
                wait = min(wait, max(0.0, deadline - now))
            fds = {d.fd: d for d in self.devices.values()}
            if not fds:
                time.sleep(min(0.3, wait))
            else:
                try:
                    r, _, _ = select.select(list(fds), [], [], wait)
                except OSError:
                    self.rescan()
                    continue
                for fd in r:
                    dev = fds.get(fd)
                    if not dev:
                        continue
                    try:
                        data = os.read(fd, EVENT_SIZE)
                    except OSError:
                        self.rescan()
                        continue
                    if len(data) < EVENT_SIZE:
                        continue
                    _, _, etype, code, value = struct.unpack(EVENT_FMT, data)
                    if etype != EV_KEY or value not in (1, 2):
                        continue
                    if code == KEY_BACKSPACE:
                        return ("loeschen", None)
                    if code in TEXT_TASTEN:
                        try:
                            gedrueckt = dev.tasten_jetzt()
                        except (OSError, AttributeError):
                            gedrueckt = set()
                        z = zeichen_fuer(
                            code,
                            bool(gedrueckt & {KEY_LEFTSHIFT, KEY_RIGHTSHIFT}),
                            KEY_RIGHTALT in gedrueckt)
                        if z is not None:
                            return ("zeichen", z)
                        continue
                    if value != 1:
                        continue
                    act = KEYMAP.get(umgelegt(dev, code))
                    if act:
                        return ("aktion", act)
            if deadline is not None and time.monotonic() >= deadline:
                return None

    @_wartezeit_zaehlen
    @_mit_lesesperre
    def read_raw_key(self, timeout=None, allow_axis_skip=False):
        """Blockierend auf den naechsten PHYSISCHEN Tastendruck warten
        und dessen rohen evdev-Code liefern - ignoriert KEYMAP. Fuer den
        Tastenbelegungs-Assistenten: so kann auch eine bisher unbelegte
        oder anders belegte Taste erfasst werden.

        allow_axis_skip=True: ein klarer Analogstick-/D-Pad-Ausschlag
        (egal in welche Richtung) wird als "diese Aktion funktioniert
        schon nativ ueber die Achse" gewertet und liefert die spezielle
        Rueckgabe "AXIS" statt eines Codes - der Aufrufer soll dann
        einfach zur naechsten Abfrage weitergehen, ohne etwas zu
        ueberschreiben. Ohne diese Erkennung wuerde der Assistent bei
        Pads, deren D-Pad als Achse (nicht als Taste) ankommt, bei der
        allerersten Abfrage endlos haengen bleiben."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            now = time.monotonic()
            if now - self.last_scan > self._rescan_takt():
                self.rescan()
            wait = self._rescan_takt()
            if deadline is not None:
                wait = min(wait, max(0.0, deadline - now))
            fds = {d.fd: d for d in self.devices.values()}
            if not fds:
                time.sleep(0.3)
            else:
                try:
                    r, _, _ = select.select(list(fds), [], [], wait)
                except OSError:
                    self.rescan()
                    continue
                for fd in r:
                    dev = fds.get(fd)
                    if not dev:
                        continue
                    try:
                        data = os.read(fd, EVENT_SIZE)
                    except OSError:
                        self.rescan()
                        continue
                    if len(data) < EVENT_SIZE:
                        continue
                    _, _, etype, code, value = struct.unpack(EVENT_FMT, data)
                    if etype == EV_KEY and value == 1:
                        # Build 395: derselbe Code wie im Betrieb
                        return umgelegt(dev, code)
                    if etype == EV_ABS and code in (ABS_Z, ABS_RZ) and code in dev.axis:
                        # Analoger L2/R2-Trigger - unabhaengig von
                        # allow_axis_skip erkennbar, damit sich JEDE
                        # Aktion (nicht nur Navigation) darauf legen
                        # laesst. Schwellwert wie beim eigentlichen
                        # Ablesen im Hauptbetrieb (siehe _translate()).
                        # Build 321: dieselbe Rechnung wie im Betrieb,
                        # aus EINER Stelle - siehe _richtung_aus_wert().
                        if self._richtung_aus_wert(dev, code, value) == 1:
                            return AXIS_L2 if code == ABS_Z else AXIS_R2
                    if allow_axis_skip and etype == EV_ABS and code in dev.axis:
                        if self._richtung_aus_wert(dev, code, value) != 0:
                            return "AXIS"
            if deadline is not None and time.monotonic() >= deadline:
                return None

    COMBO_HOLD = 0.8          # Sekunden Start+Select halten

    # Build 395: hat eine Pad-Kombination eine Taste weniger, weil MiSTers
    # OSD sonst mit aufginge (L+R+Select statt L+R+Select+Start), wird sie
    # laenger gehalten - drei Tasten streift man leichter als vier.
    PAD_COMBO_HOLD_LANG = 1.0

    PAD_COMBO_HOLD = 0.25     # Build 326: Sekunden Start+Select+L+R am Pad
                              # halten (rohe HID-Ebene, siehe PAD_AUSSTIEG
                              # in fe/hidraw.py). Kurz, aber nicht null:
                              # vier Tasten landen selten im selben Bericht,
                              # und ein Griff, der sie nur streift, soll
                              # nicht aus dem Spiel werfen.

    KBD_COMBO_HOLD = 0.6      # Sekunden Esc halten (hidraw-Notausstieg) -
                              # bewusst laenger als bei Strg+Alt+Esc, da
                              # ein einzelnes Esc leichter mal kurz in
                              # einem spiel-eigenen Pause-Menue gedrueckt
                              # wird als eine Dreifach-Kombination

    RESET_HOLD = 0.0          # NUTZERWUNSCH (Build 75): "F5-Reset-Funktion
                              # haette ich gerne auf sofortigen Tastendruck,
                              # wenn das geht". 0 = ausloesen, sobald die
                              # Taste erkannt wird - siehe die Stelle in
                              # wait_game_exit(), wo das Bit gesetzt wird:
                              # bei 0 wird DORT sofort ausgeloest, nicht erst
                              # in der naechsten Schleifenrunde (die haengt
                              # an select(..., 0.2) und haette allein schon
                              # bis zu 0,2 s Verzoegerung gebracht).
                              #
                              # EHRLICH BENANNTES RISIKO: ein versehentlicher
                              # F5-Antipper waehrend des Spielens ist jetzt
                              # sofort ein Reset, also im Zweifel ein
                              # verlorener Spielstand. Die Haltezeit war
                              # genau dafuer da. Der Nutzer hat das
                              # ausdruecklich so gewuenscht; wer sie
                              # zurueckhaben will, setzt hier wieder 0.6.
                              # Ein mehrfaches Ausloesen durch blosses
                              # HALTEN ist unabhaengig davon ausgeschlossen
                              # (siehe reset_gefeuert unten) - es braucht
                              # immer erst ein Loslassen.
                              #
                              # Frueherer Wert: 0.6 Sekunden halten.
                              #
                              # Reset im laufenden
                              # Core, ueber denselben hidraw-Weg wie
                              # der Esc-Notausstieg - siehe dortiger
                              # Kommentar). Nutzerwunsch: Reset per
                              # Tastatur fuer ALLE Cores, nicht nur
                              # RA-Cores, OHNE den Core selbst neu zu
                              # laden (wichtig fuer RA-Fortschritt).
                              # War urspruenglich Tab - nach einem
                              # echten Hardware-Test auf F5 umgestellt,
                              # siehe Kommentar bei
                              # _hid_report_has_reset_key() in
                              # fe/hidraw.py fuer den genauen Grund.

    # BUILD 344: wie oft waehrend des Spiels nachgesehen wird, ob MiSTer
    # wieder im Menue ist. Bis hierher 0,7 s - nach einem Ausstieg ueber
    # das OSD hat das Frontend im Mittel 0,35 s gebraucht, um es auch nur
    # zu BEMERKEN (Bench 25, Abschnitt S). Gefragt wird eine Datei im
    # Arbeitsspeicher (/tmp/CORENAME); die Schleife wacht ohnehin alle
    # 0,2 s auf (select), es kommt also kein Aufwachen dazu.
    KERN_PRUEF_TAKT = 0.2

    def _zustand_kombi(self):
        """Build 380: haelt ein Pad gerade L+R+Start+Select? Fragt den
        Tastenzustand jedes geoeffneten Geraets (EVIOCGKEY) - das geht
        auch, waehrend MiSTer die Geraete gesperrt hat. Rueckgabe: der
        Name der Belegung oder None. Ein Geraet, bei dem die Abfrage
        scheitert, wird einmal protokolliert und dann ausgelassen."""
        fehler = getattr(self, "_zustand_fehler", None)
        if fehler is None:
            fehler = self._zustand_fehler = set()
        for pfad, dev in list(self.devices.items()):
            if pfad in fehler:
                continue
            try:
                tasten = dev.tasten_jetzt()
            except (OSError, AttributeError, ValueError) as e:
                fehler.add(pfad)
                LOG("wait_game_exit: Tastenzustand von %s nicht lesbar: %s"
                    % (pfad, e))
                continue
            # Build 395: das Pad hat seine eigene Kombination (aus der
            # OSD-Belegung, siehe osd_belegung_setzen()) - sonst die
            # festen Belegungen wie bisher.
            eigene = getattr(dev, "ausstieg", None)
            if eigene:
                codes, lang, _osd = eigene
                if codes <= tasten and self._trigger_gedrueckt(dev):
                    self._zustand_halten = (self.PAD_COMBO_HOLD_LANG if lang
                                            else self.PAD_COMBO_HOLD)
                    return ((getattr(dev, "ausstieg_text", None)
                             or "eigene Belegung")
                            + (", ohne die OSD-Taste" if lang else ""))
                continue
            belegung = zustand_ausstieg(tasten)
            if belegung:
                self._zustand_halten = self.PAD_COMBO_HOLD
                return belegung
        return None

    def _trigger_gedrueckt(self, dev):
        """Build 396: sind die Analog-Trigger der Kombination (L2/R2 als
        Achse, dev.ausstieg_achsen) durchgedrueckt? Ohne solche: ja."""
        for ax in getattr(dev, "ausstieg_achsen", None) or ():
            try:
                if self._richtung_aus_wert(dev, ax, dev.achse_jetzt(ax)) != 1:
                    return False
            except (OSError, AttributeError, ValueError):
                return False
        return True

    def pad_ausstieg_neu(self):
        """Build 396: nach dem Umstellen im Menue jedes Pad neu einstellen
        - wirkt ab dem naechsten Spiel, ohne Neustart."""
        for d in list(self.devices.values()):
            try:
                osd_belegung_setzen(d)
            except Exception as e:                       # noqa: BLE001
                LOG("Ausstieg am Pad: %s" % e)

    # Build 419: wie oft der Attract-Modus nach "jeder Taste" fragt.
    JEDE_TASTE_TAKT = 0.05

    # Build 490: Die Handy-Seite bittet, das laufende Spiel zu beenden. Gemeldet
    # wird "combo": derselbe Weg wie mit dem Pad, samt gemerkter Stelle. Es
    # steht der Zeitpunkt darin, damit eine Bitte, die niemand abgeholt hat,
    # nicht das naechste Spiel beendet.
    fern_ende = 0.0
    FERN_ENDE_GILT = 40.0         # so lange laedt ein Core hoechstens

    @_mit_lesesperre
    def wait_game_exit(self, bis=None, jede_taste=False):
        """Waehrend ein Core laeuft: warten, bis MiSTer zurueck im
        Menue ist, Start+Select lange genug gehalten werden, ODER auf
        der Tastatur F1 gedrueckt (sofort) bzw. Esc laenger gehalten
        wird - beide erkannt ueber die rohe HID-Ebene. Rueckgabe:
        "menu", "combo" oder "hid_combo".

        Build 419: jede_taste=True (Attract-Modus mit Gameplay) - dann
        beendet JEDE neue Taste oder Richtung an einem Geraet das Spiel,
        Rueckgabe "taste" (fe/attract_spiel.TastenWache, ueber den
        Tastenzustand und die Achsen, das geht auch bei gesperrten
        Geraeten).

        GEAENDERT (Build 77): F10 ist ersatzlos entfallen. Es wurde ueber
        die evdev-Ebene abgefragt, die MiSTer waehrend eines laufenden
        Cores exklusiv sperrt - der Zweig konnte nie ausloesen; und die
        HID-Pruefung dafuer verglich versehentlich 0x44 (das ist F11,
        nicht F10). F1 uebernimmt die Aufgabe, ueber den nachweislich
        funktionierenden HID-Weg und ohne Haltezeit.

        WICHTIG: F10/Start+Select werden ueber die normale evdev-Ebene
        gelesen, die MiSTer waehrend eines laufenden Cores exklusiv
        sperrt - vermutlich hat dieser Zweig dadurch in der Praxis nie
        tatsaechlich ausgeloest. Bleibt trotzdem als Absicherung
        bestehen. Esc laeuft stattdessen ueber /dev/hidrawX (siehe
        _find_keyboard_hidraws()).

        BUGFIX Runde 3 (per echter Nutzer-Log-Datei bestaetigt: manche
        Tastaturen legen MEHRERE hidraw-Schnittstellen unter demselben
        Namen an, z.B. eine "Boot"- und eine NKRO-Schnittstelle - die
        tatsaechlichen Tastendruecke koennen ueber eine ANDERE
        Schnittstelle laufen als die zuerst erkannte): _find_keyboard_
        hidraws() liefert jetzt eine LISTE aller Schnittstellen
        desselben Tastatur-Namens, ALLE werden hier gleichzeitig
        ueberwacht (kbd_fds statt kbd_fd) - welche davon tatsaechlich
        die Tasten sendet, muss dadurch nicht mehr erraten werden."""
        down = set()              # (geraetepfad, code) gedrueckter Tasten
        # Build 470: F1 laedt in Cores mit Savestates Platz 1 - wer damit
        # aussteigt, steht nicht mehr da, wo er war (fe/stelle.py).
        self.ausstieg_f1 = False
        combo_since = None
        # NEU: siehe ausfuehrlicher Kommentar an der eigentlichen
        # Protokollierstelle unten - eigenes Budget PRO Geraetepfad
        # (gleiches Muster wie kbd_diag_budget), damit ein einzelner
        # "gespraechiger" Controller nicht das ganze Log flutet oder
        # das Budget fuer andere Geraete vorwegnimmt. defaultdict statt
        # vorab bekannter Pfade, da Controller waehrend des laufenden
        # Spiels erst noch erkannt werden koennen.
        combo_diag_budget = defaultdict(lambda: 40)
        last_core_check = 0.0
        kbd_paths = _find_keyboard_hidraws()
        kbd_fds = {}               # fd -> True/False (Esc gerade gehalten?)
        kbd_fd_paths = {}          # fd -> Pfad (nur fuers Diagnose-Log)
        for kp in kbd_paths:
            try:
                fd = os.open(kp, os.O_RDONLY | os.O_NONBLOCK)
                kbd_fds[fd] = False
                kbd_fd_paths[fd] = kp
            except OSError as e:
                LOG("wait_game_exit: Oeffnen fehlgeschlagen fuer %s: %s" % (kp, e))
        LOG("wait_game_exit: %d von %d Schnittstelle(n) erfolgreich geoeffnet: %s"
            % (len(kbd_fds), len(kbd_paths), list(kbd_fd_paths.values())))
        # DIAGNOSE (Nutzerwunsch: Esc wird trotz korrekt gefundener und
        # geoeffneter Schnittstellen weiterhin nicht erkannt - naechster
        # Verdacht: das Report-FORMAT selbst, nicht mehr die Schnittstellen-
        # Auswahl. Manche NKRO-faehigen Tastaturen senden Tastendruecke als
        # BITMASKE statt als Byte-Array von Tastencodes - _hid_report_
        # has_esc() sucht aber nach dem blossen Byte-WERT 0x29 irgendwo im
        # Report, was bei einer Bitmaske nie zutrifft). Protokolliert die
        # rohen Bytes der ersten 30 tatsaechlich empfangenen Reports (ueber
        # alle Schnittstellen zusammen begrenzt, nicht pro Schnittstelle -
        # sonst koennte eine sehr "gespraechige" Schnittstelle das Log
        # fluten) - zeigt beim naechsten Testlauf schwarz auf weiss, wie
        # ein Tastendruck auf DIESER Tastatur tatsaechlich aussieht.
        #
        # BUGFIX (per echter Diagnose-Ausgabe von Sutefan bestaetigt):
        # ein GEMEINSAMES Budget ueber alle Schnittstellen hinweg war
        # ein Fehler - hidraw2 sendete ALLE 30 protokollierten Reports
        # (regelmaessig wechselndes Muster, sieht nach einem periodischen
        # Status-/Heartbeat-Signal aus, NICHT nach Tastendruecken), noch
        # bevor hidraw0/hidraw1 - die vermutlich tatsaechlichen
        # Tastatur-Schnittstellen - ueberhaupt einmal zu Wort kamen.
        # Jetzt: eigenes Budget PRO Schnittstelle, damit eine
        # "gespraechige" Schnittstelle die anderen nicht mehr verdraengt.
        kbd_diag_budget = {fd: 10 for fd in kbd_fds}
        kbd_combo_since = None
        # NEU (Nutzer-Rueckmeldung: "Start+Select am Controller
        # funktioniert gar nicht, auch nach breiterer Diagnose kommt
        # WAEHREND des Spiels ueberhaupt kein Ereignis mehr an - egal
        # welche Taste"): per echtem Test bestaetigt, dass die normale
        # evdev-Ebene fuer Controller waehrend eines laufenden Cores
        # komplett taub ist (bekanntes MiSTer-Verhalten, siehe
        # _find_keyboard_hidraws() oben). Bei Tastaturen hilft der
        # tiefere hidraw-Kanal - ob das bei DIESEM Controller-Empfaenger
        # (siehe _find_keyboard_hidraws()-Log: '8BitDo 8BitDo Receiver'
        # hat eine EIGENE hidraw-Schnittstelle, wurde bisher aber nie
        # ueberwacht, da _find_keyboard_hidraws() nur nach Tastaturen
        # sucht) ebenfalls funktioniert oder ob auch dieser Kanal
        # gesperrt ist, ist noch unbekannt - genau das soll diese
        # Diagnose klaeren. ALLE hidraw-Geraete oeffnen, die NICHT
        # bereits als Tastatur erkannt/geoeffnet wurden (kbd_paths),
        # und jeden eingehenden rohen Report protokollieren (gleiches
        # Budget-pro-Geraet-Muster wie bei kbd_diag_budget oben, verhindert
        # Log-Flut durch periodische Status-/Heartbeat-Reports).
        try:
            all_hidraws = sorted(glob.glob("/dev/hidraw*"))
        except OSError:
            all_hidraws = []
        extra_hidraw_paths = [p for p in all_hidraws if p not in kbd_paths]
        extra_hidraw_fds = {}      # fd -> Pfad
        for hp in extra_hidraw_paths:
            try:
                fd = os.open(hp, os.O_RDONLY | os.O_NONBLOCK)
                extra_hidraw_fds[fd] = hp
            except OSError as e:
                LOG("wait_game_exit: Controller-hidraw-Oeffnen "
                    "fehlgeschlagen fuer %s: %s" % (hp, e))
        LOG("wait_game_exit: %d weitere(s) (Nicht-Tastatur-)hidraw-"
            "Geraet(e) zusaetzlich geoeffnet: %s"
            % (len(extra_hidraw_fds), list(extra_hidraw_fds.values())))
        extra_hidraw_budget = {fd: 15 for fd in extra_hidraw_fds}
        # BUILD 326: Start+Select+L+R am Pad - siehe PAD_AUSSTIEG in
        # fe/hidraw.py. Welche der Geraete Nintendo-Berichte liefern,
        # wird einmal beim Oeffnen bestimmt; je Geraet der zuletzt
        # gelesene Tastenstand, zusammengezaehlt ueber alle Geraete
        # (zwei Joy-Con sind zwei Geraete).
        pad_nintendo = {}
        for hfd, hp in extra_hidraw_fds.items():
            try:
                _kennung = hidraw_kennung(hp)
            except Exception:                            # noqa: BLE001
                _kennung = (0, 0, "")
            if ist_nintendo_pad(_kennung):
                pad_nintendo[hfd] = frozenset()
                LOG("wait_game_exit: %s ist ein Nintendo-Pad (%04x:%04x %s)"
                    " - Start+Select+L+R fuehrt zurueck ins Frontend"
                    % (hp, _kennung[0], _kennung[1], _kennung[2]))
        pad_combo_since = None
        zustand_since = None       # Build 380, siehe _zustand_kombi()
        self._zustand_fehler = set()
        # NEU (Nutzerwunsch: Reset per F5 laenger halten, fuer ALLE
        # Cores inkl. RA, ohne Core-Wechsel): eigene Verfolgung analog
        # zu kbd_fds/kbd_combo_since oben, aber komplett unabhaengig -
        # F5 und Esc/F10 sollen sich gegenseitig nicht beeinflussen
        # koennen (z.B. F5+Esc gleichzeitig gehalten soll trotzdem
        # beides unabhaengig weiterzaehlen, nicht das jeweils andere
        # zuruecksetzen).
        kbd_reset_fds = {fd: False for fd in kbd_fds}
        reset_since = None
        # NEU (Build 75, sofortiges Ausloesen): merkt sich, dass fuer den
        # AKTUELLEN Tastendruck bereits ein Reset gesendet wurde. Ohne
        # das wuerde blosses Halten von F5 immer wieder ausloesen - bei
        # der frueheren Haltezeit von 0,6 s fiel das nicht auf, bei 0 s
        # waere es ein Dauerfeuer. Wird erst zurueckgesetzt, wenn die
        # Taste nachweislich losgelassen wurde.
        reset_gefeuert = False
        wache = None
        wache_naechste = 0.0
        if jede_taste:
            from fe.attract_spiel import TastenWache
            wache = TastenWache(
                self._richtung_aus_wert,
                lambda dev: [ax for ax in (ABS_X, ABS_Y, ABS_HAT0X,
                                           ABS_HAT0Y)
                             if ax in getattr(dev, "axis", {})])
            wache.gedrueckt(self.devices)       # Ausgangsstand merken
        try:
            while True:
                now = time.monotonic()
                if now - self.last_scan > self._rescan_takt():
                    self.rescan()
                    down = {k for k in down if k[0] in self.devices}
                if wache is not None and now >= wache_naechste:
                    wache_naechste = now + self.JEDE_TASTE_TAKT
                    _wer = wache.gedrueckt(self.devices)
                    if _wer:
                        LOG("wait_game_exit: Taste an %s - Attract-Spiel "
                            "endet" % _wer)
                        return "taste"
                # Build 367: die Vorfuehrung spielt nur kurz - zum
                # Zeitpunkt "bis" (monotonic) geht es von selbst zurueck,
                # wie mit der Pad-Kombination. Ausserhalb der
                # Vorfuehrung ist bis None und das hier tut nichts.
                if self.fern_ende:           # Build 490: vom Handy aus
                    _seit, self.fern_ende = now - self.fern_ende, 0.0
                    if _seit < self.FERN_ENDE_GILT:
                        LOG("wait_game_exit: am Handy beendet - zurueck ins "
                            "Frontend")
                        return "combo"
                if bis is not None and now >= bis:
                    return "vorfuehrung"
                if now - last_core_check > self.KERN_PRUEF_TAKT:
                    last_core_check = now
                    if current_core() == "MENU":
                        return "menu"
                # WICHTIG (per Test gefunden): Reset-Pruefung bewusst VOR
                # den beiden Ausstiegs-Pruefungen - bei exakt
                # gleichzeitigem Erreichen beider Haltezeiten (seltener,
                # aber moeglicher Randfall) wuerde sonst der Ausstieg per
                # "return" die Funktion sofort verlassen, BEVOR der
                # bereits faellige Reset in derselben Schleifenrunde noch
                # ausgeloest werden konnte - der Reset ginge dadurch
                # spurlos verloren. Der Reset selbst verlaesst die
                # Funktion nicht (kein "return"), die nachfolgenden
                # Ausstiegs-Pruefungen laufen also in jedem Fall noch mit.
                if (reset_since is not None
                        and now - reset_since >= self.RESET_HOLD):
                    LOG("wait_game_exit: F5 %.1fs gehalten - loese "
                        "Reset aus (Strg+Alt+AltGr ueber uinput)"
                        % self.RESET_HOLD)
                    send_reset_combo()
                    reset_since = None
                    reset_gefeuert = True
                if combo_since is not None and now - combo_since >= self.COMBO_HOLD:
                    return "combo"
                if (kbd_combo_since is not None
                        and now - kbd_combo_since >= self.KBD_COMBO_HOLD):
                    return "hid_combo"
                if (pad_combo_since is not None
                        and now - pad_combo_since >= self.PAD_COMBO_HOLD):
                    LOG("wait_game_exit: Start+Select+L+R am Pad - zurueck "
                        "ins Frontend")
                    return "pad_combo"
                # Build 380: der Tastenzustand aller Pads (EVIOCGKEY) -
                # geht trotz MiSTers Sperre, siehe ZUSTAND_AUSSTIEG.
                _belegung = self._zustand_kombi()
                if _belegung:
                    if zustand_since is None:
                        zustand_since = now
                    elif now - zustand_since >= getattr(
                            self, "_zustand_halten", self.PAD_COMBO_HOLD):
                        LOG("wait_game_exit: Start+Select+L+R am Pad "
                            "(Tastenzustand, %s) - zurueck ins Frontend"
                            % _belegung)
                        return "pad_combo"
                else:
                    zustand_since = None
                fds = {d.fd: d for d in self.devices.values()}
                for kfd in kbd_fds:
                    fds[kfd] = None
                for hfd in extra_hidraw_fds:
                    fds[hfd] = None
                if not fds:
                    time.sleep(0.5)
                    continue
                try:
                    r, _, _ = select.select(list(fds), [], [], 0.2)
                except OSError:
                    self.rescan()
                    continue
                for fd in r:
                    if fd in extra_hidraw_fds:
                        try:
                            data = os.read(fd, 64)
                        except OSError:
                            try:
                                os.close(fd)
                            except OSError:
                                pass
                            extra_hidraw_fds.pop(fd, None)
                            extra_hidraw_budget.pop(fd, None)
                            pad_nintendo.pop(fd, None)
                            if not PAD_AUSSTIEG <= frozenset().union(
                                    *pad_nintendo.values()):
                                pad_combo_since = None
                            continue
                        if fd in pad_nintendo:
                            _tasten = nintendo_pad_tasten(data)
                            if _tasten is not None:
                                pad_nintendo[fd] = _tasten
                                _alle = frozenset().union(
                                    *pad_nintendo.values())
                                if PAD_AUSSTIEG <= _alle:
                                    if pad_combo_since is None:
                                        pad_combo_since = time.monotonic()
                                        if self.PAD_COMBO_HOLD <= 0:
                                            LOG("wait_game_exit: Start+"
                                                "Select+L+R am Pad - zurueck"
                                                " ins Frontend")
                                            return "pad_combo"
                                else:
                                    pad_combo_since = None
                        if extra_hidraw_budget.get(fd, 0) > 0:
                            extra_hidraw_budget[fd] -= 1
                            LOG("wait_game_exit DIAGNOSE Controller-hidraw "
                                "(%s): %s" % (extra_hidraw_fds.get(fd, "?"),
                                              data.hex()))
                        continue
                    if fd in kbd_fds:
                        try:
                            data = os.read(fd, 64)
                        except OSError:
                            try:
                                os.close(fd)
                            except OSError:
                                pass
                            kbd_fds.pop(fd, None)
                            kbd_reset_fds.pop(fd, None)
                            kbd_diag_budget.pop(fd, None)
                            continue
                        if kbd_diag_budget.get(fd, 0) > 0:
                            kbd_diag_budget[fd] -= 1
                            LOG("wait_game_exit DIAGNOSE (%s): %s"
                                % (kbd_fd_paths.get(fd, "?"), data.hex()))
                        # NEUES FEATURE (Build 77, Nutzerwunsch:
                        # "Esc-Funktion haette ich dann gerne auf F1, und
                        # die soll so schnell ausloesen wie die
                        # F5-Reset-Funktion"): F1 steigt SOFORT aus, ohne
                        # jede Haltezeit - und zwar hier, im selben
                        # Moment, in dem die Taste erkannt wird. Wuerde
                        # man auf den Schleifenanfang warten, kaeme die
                        # Wartezeit von select(..., 0.2) obendrauf.
                        #
                        # Warum das bei F1 gefahrlos ist, bei Esc aber
                        # nicht: Cores und Spiele belegen Esc haeufig
                        # selbst (Pause-/Ingame-Menue), F1 praktisch nie.
                        # Deshalb behaelt Esc seine Haltezeit als Schutz
                        # und bleibt unveraendert daneben bestehen.
                        if _hid_report_has_f1_key(data):
                            LOG("wait_game_exit: F1 gedrueckt - steige "
                                "SOFORT aus dem Core aus")
                            self.ausstieg_f1 = True      # Build 470
                            return "hid_combo"
                        kbd_fds[fd] = _hid_report_has_exit_key(data)
                        any_held = any(kbd_fds.values())
                        if any_held and kbd_combo_since is None:
                            kbd_combo_since = time.monotonic()
                        elif not any_held:
                            kbd_combo_since = None
                        kbd_reset_fds[fd] = _hid_report_has_reset_key(data)
                        any_reset_held = any(kbd_reset_fds.values())
                        # NEU (Nutzer-Rueckmeldung: Bit-Position stimmt
                        # nachweislich exakt (Byte 9 = 0x40 im Log
                        # bestaetigt), aber der Reset loest trotzdem
                        # nicht aus - Codepruefung fand keinen
                        # offensichtlichen Fehler). Zusaetzliches,
                        # gezieltes Logging genau an der Stelle, wo es
                        # bisher im Dunkeln blieb: wird reset_since
                        # ueberhaupt gesetzt, und bleibt es bis zur
                        # Ausloese-Schwelle bestehen, oder wird es
                        # vorher wieder auf None zurueckgesetzt (z.B.
                        # durch zwischenzeitliche "losgelassen"-Reports,
                        # die bei einem echten, ununterbrochenen Halten
                        # eigentlich nicht auftreten sollten)?
                        if any_reset_held and reset_since is None \
                                and not reset_gefeuert:
                            reset_since = time.monotonic()
                            LOG("wait_game_exit: reset_since GESETZT "
                                "(F5-Bit erkannt)")
                            # NEU (Build 75, Nutzerwunsch "sofortiger
                            # Tastendruck"): ohne Haltezeit HIER
                            # ausloesen, im selben Moment, in dem die
                            # Taste erkannt wird. Wuerde man auf den
                            # Schleifenanfang warten, kaeme die
                            # Wartezeit von select(..., 0.2) obendrauf -
                            # bis zu 0,2 s, die man deutlich merkt,
                            # wenn man "sofort" erwartet.
                            if self.RESET_HOLD <= 0:
                                LOG("wait_game_exit: F5 gedrueckt - loese "
                                    "Reset SOFORT aus (Strg+Alt+AltGr "
                                    "ueber uinput)")
                                send_reset_combo()
                                reset_since = None
                                reset_gefeuert = True
                        elif not any_reset_held:
                            if reset_since is not None:
                                LOG("wait_game_exit: reset_since ZURUECKGESETZT "
                                    "nach %.2fs (F5-Bit nicht mehr erkannt, "
                                    "Schwelle war %.1fs)"
                                    % (time.monotonic() - reset_since,
                                       self.RESET_HOLD))
                            reset_since = None
                            # Taste losgelassen: der naechste Druck darf
                            # wieder ausloesen.
                            reset_gefeuert = False
                        continue
                    dev = fds.get(fd)
                    try:
                        data = os.read(fd, EVENT_SIZE)
                    except OSError:
                        self.rescan()
                        continue
                    if len(data) < EVENT_SIZE:
                        continue
                    _, _, etype, code, value = struct.unpack(EVENT_FMT, data)
                    # ENTFERNT (Build 77): hier wurde F10 ueber die
                    # evdev-Ebene abgefragt. Genau die sperrt MiSTer
                    # waehrend eines laufenden Cores exklusiv - der
                    # Zweig konnte also nie ausloesen. Siehe KEYMAP oben.
                    # ERWEITERTE DIAGNOSE (Nutzer-Test bestaetigt: bei einem
                    # 8BitDo-Controller kam ueber mehrere Tests hinweg nur EIN
                    # einziges, unzusammenhaengend wirkendes EV_KEY-Ereignis
                    # an - weder von der Gamepad- noch von der zusaetzlichen
                    # "Receiver Keyboard"-Schnittstelle des Adapters kam
                    # irgendetwas Erwartbares. Zwei verbliebene Verdaechte:
                    # (a) der Empfaenger sendet fuer diese Kombination einen
                    # ANDEREN Ereignistyp als EV_KEY (bisher komplett
                    # ausgefiltert), oder (b) der Empfaenger faengt die
                    # Kombination selbst ab, noch bevor sie Linux erreicht.
                    # Jetzt werden ALLE Ereignistypen protokolliert (ausser
                    # dem reinen SYN-Trennzeichen, das viel zu haeufig und
                    # bedeutungslos ist und sonst das Budget sofort
                    # aufbrauchen wuerde) - zeigt beim naechsten Test, ob
                    # ueberhaupt IRGENDETWAS ankommt, wenn die Kombination
                    # gedrueckt wird.
                    if etype != EV_SYN and etype != EV_ABS:
                        if combo_diag_budget[dev.path] > 0:
                            combo_diag_budget[dev.path] -= 1
                            LOG("wait_game_exit DIAGNOSE Controller (%s): "
                                "etype=%d code=%d value=%d (EV_KEY=%d "
                                "BTN_START=%d BTN_SELECT=%d BTN_MODE=%d)"
                                % (dev.path, etype, code, value, EV_KEY,
                                   BTN_START, BTN_SELECT, BTN_MODE))
                    if etype == EV_KEY and code in (BTN_START, BTN_SELECT):
                        key = (dev.path, code)
                        if value == 1:
                            down.add(key)
                        elif value == 0:
                            down.discard(key)
                        # Kombo: Start UND Select am selben Geraet gedrueckt?
                        active = False
                        for path in set(p for p, _c in down):
                            codes = {c for p, c in down if p == path}
                            if BTN_START in codes and BTN_SELECT in codes:
                                active = True
                        if active and combo_since is None:
                            combo_since = time.monotonic()
                        elif not active:
                            combo_since = None
        finally:
            for fd in kbd_fds:
                try:
                    os.close(fd)
                except OSError:
                    pass
            for fd in extra_hidraw_fds:
                try:
                    os.close(fd)
                except OSError:
                    pass

    @_mit_lesesperre
    def flush(self):
        # BUILD 306: DEN AUFGEHOBENEN REST MITLEEREN.
        #
        # flush() heisst "alles wegwerfen, was noch anliegt" - es wird
        # unter anderem beim Zurueckkommen aus einem Spiel gerufen
        # (back_to_frontend). Ein Buendelrest, der das ueberlebt,
        # waere ein Tastendruck aus der Zeit VOR dem Spiel, der
        # danach ploetzlich wirkt. Genau die Sorte Rest, die dieses
        # Projekt mehrfach gejagt hat.
        _rest = getattr(self, "_ereignis_rest", None)
        if _rest is not None:
            _rest.clear()
        # BUILD 307: und die zurueckgelegte Aktion, aus demselben
        # Grund - sie waere sonst ein Tastendruck aus der Zeit vor dem
        # Spiel.
        self._vorgelegt = None
        for d in self.devices.values():
            fl = fcntl.fcntl(d.fd, fcntl.F_GETFL)
            fcntl.fcntl(d.fd, fcntl.F_SETFL, fl | os.O_NONBLOCK)
            try:
                while os.read(d.fd, EVENT_SIZE * 64):
                    pass
            except (BlockingIOError, OSError):
                pass
            finally:
                fcntl.fcntl(d.fd, fcntl.F_SETFL, fl)

    def inject(self, keycode, pause=None):
        """Tasten-Event einspeisen (bevorzugt ueber die Tastatur).
        Funktioniert nur bei geloestem Grab.

        "pause" ist die Haltedauer je Richtung; None heisst
        INJECT_PAUSE (siehe die Begruendung dort).

        BUGFIX (Nutzer-Rueckmeldung): auf MiSTer-Setups mit einem
        Sony/PlayStation-artigen Controller wurde bisher IMMER dessen
        "Consumer Control"- bzw. "System Control"-Nebenschnittstelle
        getroffen statt der tatsaechlichen Tastatur - is_kbd basiert
        nur darauf, ob der Linux-Kernel IRGENDEINEN "kbd"-Handler an
        das Geraet gehaengt hat (siehe scan_devices()), was bei
        Controller-Nebenschnittstellen mit Medien-/Systemtasten
        ebenfalls zutrifft. Landete diese Nebenschnittstelle in der
        Aufzaehlung VOR der echten Tastatur, ging das injizierte F9
        (fuer den Wechsel in den Konsolenmodus) ins Leere - MiSTer
        blieb dauerhaft im eigenen Menue haengen, ohne dass unser Code
        abstuerzte (schwer zu finden, weil das Log ganz normal
        aussah). Deshalb jetzt ZUERST gezielt nach einem Geraet
        suchen, das "keyboard" im NAMEN traegt (deutlich zuverlaessigeres
        Signal als der generische Kernel-Handler) - nur wenn keins
        gefunden wird, auf die bisherige is_kbd-Heuristik zurueckfallen."""
        target = self.inject_ziel(keycode)
        halt = self.INJECT_PAUSE if pause is None else pause
        if target is None:
            # Build 395: keins der Geraete kann diese Taste senden (oder
            # es gibt keins) - ueber die eigene virtuelle Tastatur.
            if VTAST.senden(keycode, halt):
                LOG("inject(%d) -> virtuelle Tastatur" % keycode)
            else:
                LOG("inject(%d): KEIN Zielgeraet!" % keycode)
            return
        LOG("inject(%d) -> %s" % (keycode, target.path))
        for value in (1, 0):
            ev  = struct.pack(EVENT_FMT, 0, 0, EV_KEY, keycode, value)
            syn = struct.pack(EVENT_FMT, 0, 0, EV_SYN, 0, 0)
            try:
                os.write(target.fd, ev + syn)
            except OSError:
                pass
            if halt > 0:
                time.sleep(halt)

    # WIE LANGE EINE EINGESPEISTE TASTE GEDRUECKT BLEIBT.
    #
    # Die 0,05 s stehen hier seit dem F9-Einspeisen, und fuer F9
    # bleiben sie auch: dort wartet MiSTers Main darauf, die Taste in
    # seiner eigenen Abfrage zu SEHEN, und ein zu kurzer Druck ist
    # genau der Fehler, der in den Builds 146-152 gejagt wurde ("ein
    # einzelnes F9 sitzt auf diesem Geraet nicht immer").
    #
    # GEZAEHLT, NICHT GESCHAETZT: die Schleife schlaeft ZWEIMAL, nach
    # dem Druecken und nach dem Loslassen. Ein eingespeister
    # Tastendruck kostet damit 0,1 s - und wer in einer Anleitung
    # blaettert, bezahlt das je Seite (Build 269,
    # Nutzer-Rueckmeldung: "l und r Taste funktioniert, aber alles
    # sehr langsam").
    #
    # Fuer eine Taste, die an ein LINUX-PROGRAMM geht, braucht es das
    # Warten nicht: dort liest der Kernel das Ereignis sofort und
    # legt das Zeichen in die Konsole. Deshalb ist die Pause jetzt ein
    # Parameter, und nur der Anleitungs-Betrachter macht sie kurz.
    INJECT_PAUSE = 0.05

    def close(self):
        for d in self.devices.values():
            d.close()
        self.devices = {}
