#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - das Zusatzprogramm fuer den PC (Build 391, neu gestaltet
in Build 393).

Was die "Verwaltung im Browser" kann, als eigenes Programm - und dazu,
was ein Programm besser kann als eine Webseite:

  * Miniaturen: den Auftrag am MiSTer erstellen lassen und auf allen
    Kernen dieses Rechners rechnen (bitgenau wie der MiSTer bei PNG und
    .art), hochladen. Fortschritt auch in der Taskleiste.
  * Cover: je System die Spiele OHNE Cover - einzeln ein Bild waehlen oder
    auf die Zeile ziehen; einen ganzen Bilder-Ordner draufziehen
    (zugeordnet ueber den Dateinamen); fehlende am MiSTer laden lassen.
    Auch Arcade.
  * ROMs: Dateien oder ganze Ordner (Unterordner bleiben erhalten) in
    ein System laden.
  * Statistik und die eigenen Bewertungen (im Heft-Stil).
  * Den MiSTer im Heimnetz von selbst finden.
  * Schliessen waehrend eines Laufs: auf Wunsch minimiert weiterrechnen;
    am Ende blinkt das Fenster in der Taskleiste.

AUSSEHEN (Build 393, Nutzerwahl "A"): dunkel, in den Farben des Dragend-
Logos (Lila/Tuerkis), links eine Leiste mit Logo und den Bereichen,
rechts Kacheln. CustomTkinter fuer Knoepfe/Rahmen, ttk.Treeview fuer die
langen Listen, tk.Canvas fuer Balken und Wertungskaesten.

EINRICHTEN (1.6): Dragend vom PC aus auf die SD-Karte eines fertigen
MiSTer legen, mit Sprache, Uhrzeit und Verwaltung (dragend_pc_karte.py).
Dazu ein Hinweis, wenn es eine neuere Fassung gibt (dragend_pc_update.py).

SD-KARTE (1.7): Cover und Miniaturen fuer die Spiele auf der Karte rechnen
und direkt darauf ablegen (dragend_pc_kartenmini.py), Spielstaende und
Einstellungen auf den PC sichern (dragend_pc_sicherung.py).

NEU IN 1.9 (dragend_pc_seiten.py): "Mein MiSTer" mit Laufwerken, Spielen
und Covern je System, Sicherung uebers Netz, Fehlerbericht, "Karte pruefen",
Spielstaende sichern vor dem Einrichten, vorhandene Cover ansehen und
tauschen, bei der Dragend Town anmelden und das Town-Fenster oeffnen.

NEU IN 2.0 (dragend_pc_fenster.py): eine leere Karte mit Mr. Fusion
vorbereiten (dragend_pc_fusion.py) und ROM-Patches anwenden
(dragend_pc_patch.py). Dateien auf dem MiSTer und update_all
(dragend_pc_dateien.py, ab Build 478).

NEU IN 2.1 (dragend_pc_stream.py): die Seite "Streamer" fuer das
Stream-Overlay.

NEU IN 2.2 (dragend_pc_erfolge.py): die Seite "Erfolge" mit allen Spielen und
Erfolgen von RetroAchievements, ab Build 480. Dazu (dragend_pc_lesen.py)
Spielanleitungen vom MiSTer und Heft-Tests im Browser.

Verbindung: die Verwaltung im Browser des Frontends (am MiSTer unter
System -> Netzwerk & Stream einschalten), Port 8090, PIN auf Wunsch. Kein SSH,
kein Root-Passwort.

Starten:  python3 dragend_pc.py      (Python 3.8+, Pillow, customtkinter
                                      5.2.2; tkinterdnd2 fuer Ziehen und
                                      Ablegen, optional)
EXE:      bauen_pc.bat - oder fertig unter GitHub "Releases".
"""
import json
import locale
import multiprocessing
import os
import queue
import sys
import threading
import time
import webbrowser

HIER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402
import dragend_pc_karte as KARTE                         # noqa: E402
import dragend_pc_update as NEU                          # noqa: E402
import dragend_pc_kartenmini as KMINI                    # noqa: E402
import dragend_pc_sicherung as SICH                      # noqa: E402
import dragend_pc_mister as MISTER                       # noqa: E402
import dragend_pc_town as TOWN                           # noqa: E402
import dragend_pc_seiten as SEITEN                       # noqa: E402
import dragend_pc_stream as STREAM                       # noqa: E402
import dragend_pc_erfolge as ERFOLGE                     # noqa: E402
import dragend_pc_lesen as LESEN                         # noqa: E402
import dragend_pc_linux as LINUX                         # noqa: E402
import dragend_pc_merken as MERKEN                       # noqa: E402
import dragend_pc_fusion as FUSION                       # noqa: E402
import dragend_pc_fenster as FENSTER                     # noqa: E402
import dragend_pc_dateien as DATEIEN                     # noqa: E402
import dragend_pc_auswahl as AUSWAHL                     # noqa: E402
import dragend_pc_laden as LADEN                         # noqa: E402
import dragend_pc_uebersicht as UEBERSICHT               # noqa: E402

VERSION = "2.9"
# Ab diesem Frontend-Build kann der MiSTer alles, was das Programm fragt
# (er meldet seinen Build seit 394 in /api/info). Aelter: Hinweis.
MINDEST_BUILD = 394
TITEL = "Dragend PC"
SYMBOL_PNG = os.path.join(HIER, "dragend.png")
SYMBOL_ICO = os.path.join(HIER, "dragend.ico")

# Die Farben des Dragend-Logos
F = {"bg": "#0e0b1c", "seite": "#15112b", "karte": "#17132e",
     "rand": "#2a2350", "feld": "#1d1838", "feld2": "#241e45",
     "text": "#e9e6f7", "leise": "#9a93c2", "dunkel": "#7f78a8",
     "akzent": "#7c4dff", "akzent_hell": "#9b74ff", "tuerkis": "#22d3ee",
     "rot": "#ff7a8f", "gruen": "#3ee08f", "gelb": "#f2d14b",
     "hit": "#e04a5a", "auswahl": "#3b2a9e"}

TEXTE = {
    "de": {
        "unter": "FOR MISTER FPGA", "mister": "MiSTer", "suchen": "Suchen",
        "verbinden": "Verbinden", "verbunden": "● verbunden",
        "getrennt": "○ nicht verbunden",
        "sucht": "sucht … %d/%d", "keiner": "Kein MiSTer gefunden.\n\n"
        "Ist am MiSTer die Verwaltung eingeschaltet?\nSystem → Netzwerk & Stream → "
        "Verwaltung im Browser",
        "mehrere": "Mehrere gefunden – welcher?", "pin_titel": "PIN",
        "pin_text": "PIN eingeben (steht am Fernseher unter System → "
        "Netzwerk & Stream → Browser-PIN):",
        "gesperrt": "Zu viele falsche PINs – bitte eine Minute warten.",
        "nicht_erreichbar": "Der MiSTer antwortet nicht.\n\n%s\n\nIst die "
        "Verwaltung eingeschaltet (System → Netzwerk & Stream → Verwaltung im Browser im "
        "Browser)?",
        "n_karte": "Einrichten", "ka_sub": "Dragend auf die SD-Karte eines "
        "MiSTer bringen – ohne WinSCP und ohne Skript.",
        "ka_1": "1 · SD-Karte", "ka_2": "2 · Einstellungen",
        "ka_3": "3 · Auf die Karte bringen", "ka_neu": "Neu suchen",
        "ka_sucht": "Suche …", "ka_keine": "Keine MiSTer-Karte gefunden. "
        "MiSTer ausschalten, die Karte in diesen PC stecken und „Neu "
        "suchen“ drücken. Der MiSTer muss schon einmal eingerichtet sein.",
        "ka_leer": "MiSTer-Karte erkannt, %s frei. "
        "Dragend ist noch nicht drauf.", "ka_halb": "Hier wurde eine "
        "Einrichtung nicht fertig. Einfach noch einmal starten.",
        "ka_da": "Dragend ist schon drauf (Build %s). Updates macht es am "
        "MiSTer selbst: System → Start & Updates.",
        "ka_sprache": "Sprache", "ka_zeit": "Uhrzeit dieses PCs übernehmen "
        "(%s)", "ka_auto": "Dragend beim Einschalten starten",
        "ka_verw": "Verwaltung im Browser (braucht dieses Programm)", "ka_pin": "PIN dafür (4 Ziffern, leer = ohne)",
        "ka_wert": "Spiele bewerten (Prozent wie im Heft)",
        "ka_assi": "Einrichtung am Fernseher überspringen",
        "ka_start": "Dragend auf die Karte bringen",
        "ka_paket": "Paket von der Festplatte …",
        "ka_text": "Lädt Dragend von GitHub (rund 70 MB). Ohne Internet: "
        "die ZIP von GitHub (Code → Download ZIP) selbst wählen.",
        "ka_frage": "Dragend auf diese Karte bringen?\n\n%s\n\nVorhandene "
        "Spiele, Spielstände und Einstellungen des MiSTer bleiben.",
        "ka_laden": "Lade Dragend … %s", "ka_kopieren": "Kopiere %s von %s "
        "Dateien", "ka_einrichten": "Richte ein …",
        "ka_fertig": "Fertig: Dragend (Build %s) ist auf der Karte.\n\n"
        "Tipp: Auf der Seite „SD-Karte“ rechnet dieser PC gleich die "
        "Miniaturen dazu.\n\n"
        "1. Karte in Windows auswerfen und in den MiSTer stecken.\n"
        "2. Einschalten. Der erste Start dauert etwas länger.\n"
        "3. Hier unten links „Suchen“ drücken (MiSTer am Netzwerk).\n\n"
        "Ein Spiel verlassen: Esc auf der Tastatur halten.",
        "ka_fertig_ohne": "Fertig: Dragend (Build %s) ist auf der Karte.\n\n"
        "Tipp: Auf der Seite „SD-Karte“ rechnet dieser PC gleich die "
        "Miniaturen dazu.\n\n"
        "Karte in Windows auswerfen und in den MiSTer stecken. Starten dort "
        "über das MiSTer-Menü: Scripts → Frontend_Start.",
        "ka_angehalten": "Angehalten. Die Karte ist noch nicht fertig – der "
        "MiSTer startet damit wie bisher. Noch einmal starten macht weiter.",
        "ka_f_keine_karte": "Das ist keine MiSTer-Karte (mehr). Steckt sie "
        "noch?", "ka_f_schon_da": "Auf dieser Karte ist Dragend schon "
        "installiert. Updates bitte am MiSTer: System → Start & Updates.",
        "ka_f_kein_paket": "In dieser ZIP steckt kein Dragend.",
        "ka_f_unvollstaendig": "Diese ZIP ist kein vollständiges Paket (es "
        "fehlt %s). Bitte auf GitHub Code → Download ZIP nehmen.",
        "ka_f_kaputt": "Die ZIP ist beschädigt. Bitte noch einmal laden.",
        "ka_f_laden": "Dragend ließ sich nicht laden. Ist der PC im "
        "Internet?\n\n%s", "ka_f_platz": "Auf der Karte ist zu wenig Platz, "
        "nötig sind %s.", "ka_f_schreiben": "Schreiben auf die Karte ist "
        "fehlgeschlagen (%s). Ist sie schreibgeschützt?",
        "ka_f_pin_falsch": "Die PIN braucht genau vier Ziffern.",
        # ---- 1.7: die SD-Karte im PC
        "n_sd": "SD-Karte", "sd_sub": "Karte prüfen, Miniaturen "
        "rechnen, Spielstände sichern – auch vom verbundenen MiSTer.",
        "sd_1": "1 · SD-Karte", "sd_2": "2 · Cover und Miniaturen",
        "sd_3": "3 · Sicherung auf den PC",
        "sd_da": "Dragend Build %s, %s frei.",
        "sd_nicht": "Auf dieser Karte ist noch kein Dragend. Erst "
        "„Einrichten“, dann gehen auch die Miniaturen.",
        "sd_cover": "Fehlende Cover vorher laden",
        "sd_usb": "Spiele auf USB-Platte", "sd_usb_keine": "keine",
        "sd_text": "Dragend sieht sich die Karte an und nennt die "
        "Miniaturen für HDMI in 1080p, dieser PC rechnet sie. Nichts wird "
        "ersetzt.",
        "sd_start": "Miniaturen auf die Karte rechnen",
        "sd_sichern": "Jetzt sichern", "sd_zurueck": "Spielstände "
        "zurückbringen …", "sd_ordner": "Ordner …",
        "sd_stext": "Spielstände, Tasten und Einstellungen in eine ZIP. "
        "Zugangsdaten bleiben draußen.",
        "sd_l_paket": "Lade Dragend … %s", "sd_l_start": "Dragend startet …",
        "sd_l_lesen": "Dragend liest die Spieleliste der Karte …",
        "sd_l_cover": "Suche Spiele ohne Cover …",
        "sd_l_auftrag": "Dragend stellt die Miniaturen zusammen …",
        "sd_l_sammeln": "Sehe nach, was zu sichern ist …",
        "sd_l_sichern": "Sichere %s von %s Dateien (%s)",
        "sd_l_pruefen": "Prüfe die Sicherung …",
        "sd_l_zurueck": "Bringe Spielstände zurück … %s von %s",
        "sd_fertig": "Fertig: %s Cover geladen, %s Miniaturen neu.\n\n%s "
        "Spiele auf der Karte, %s verschiedene Cover.\n\nJetzt in Windows "
        "„Auswerfen“, dann die Karte in den MiSTer.",
        "sd_fehler": "\n\n%s ließen sich nicht rechnen, das macht dann der "
        "MiSTer.",
        "sd_leer": "\n\nEs gab nichts zu rechnen. Liegen die Spiele "
        "vielleicht auf einer USB-Platte? Die lässt sich oben dazunehmen.",
        "sd_angehalten": "Angehalten. Was fertig ist, bleibt auf der Karte, "
        "ein neuer Lauf macht weiter.",
        "sd_s_fertig": "Gesichert und geprüft.\n\nSpielstände: %s\n"
        "Dateien zusammen: %s\n\n%s",
        "sd_s_angehalten": "Angehalten. Es wurde keine Sicherung angelegt.",
        "sd_z_frage": "Spielstände aus dieser Sicherung auf die Karte "
        "bringen?\n\n%s\n\nNur was dort fehlt. Vorhandene Spielstände "
        "bleiben, wie sie sind.",
        "sd_z_fertig": "Fertig.\n\nSpielstände zurückgebracht: %s\n"
        "Schon da: %s", "sd_z_anders": "\nAuf der Karte anders, nicht "
        "angefasst: %s",
        "sd_z_dragend": "\n\nDragends Einstellungen liegen bereit: am "
        "MiSTer unter System die „Sicherung“ öffnen und zurückspielen.",
        "sd_z_angehalten": "Angehalten. Ein neuer Lauf macht weiter.",
        "ka_f_kein_dragend": "Auf dieser Karte ist noch kein Dragend.",
        "ka_f_andere_fassung": "Die Fassungen passen nicht zusammen (Karte/"
        "GitHub: %s). Bitte Dragend erst am MiSTer aktualisieren, sonst "
        "findet es die Miniaturen nicht.",
        "ka_f_dragend": "Dragend ließ sich am PC nicht starten:\n\n%s",
        "ka_f_ziel_karte": "Der Ordner liegt auf der Karte selbst. Bitte "
        "einen auf dem PC wählen.",
        "ka_f_platz_pc": "Auf dem PC ist zu wenig Platz, nötig sind %s.",
        "ka_f_zip_falsch": "Die Sicherung ließ sich nicht fehlerfrei lesen. "
        "Bitte noch einmal.",
        "ka_f_keine_sicherung": "Das ist keine Sicherung von Dragend PC, "
        "oder sie ist beschädigt.",
        "neu_pc": "Dragend PC %s ist da – ansehen", "neu_build": "Neuer "
        "Build %s für Dragend. Am MiSTer: System → Start & Updates",
        "neu_schalter": "Nach neuen Fassungen sehen (GitHub)",
        "n_mini": "Miniaturen", "n_cover": "Cover", "n_rom": "ROMs",
        "n_stat": "Statistik", "n_wert": "Bewertungen",
        "mi_sub": "Rechnet die Miniaturen auf diesem PC – auf allen Kernen "
        "– und legt sie auf dem MiSTer ab. Anhalten verliert nichts.",
        "mi_auftrag": "Auftrag am MiSTer erstellen", "start": "Start",
        "anhalten": "Anhalten", "mi_kein": "Noch kein Auftrag.",
        "mi_wartet": "Das Frontend stellt den Auftrag zusammen … (am "
        "Fernseher zu sehen)", "mi_stand": "Auftrag vom %s: %s Miniaturen "
        "aus %s Covern – %s, %s.", "weich": "weich verkleinert",
        "scharf": "scharf verkleinert", "mi_passt_nicht": "Der Auftrag "
        "stammt von einer anderen Frontend-Fassung – bitte neu erstellen.",
        "mi_lauf": "%s von %s Covern · %s neu · %s lagen schon · %s Fehler "
        "· %.1f/s", "rest": " · noch etwa %s",
        "mi_fertig": "Fertig: %s Miniaturen neu abgelegt.",
        "mi_angehalten": "Angehalten: %s Miniaturen neu abgelegt.",
        "mi_nichts": "Im Auftrag fehlt nichts mehr.",
        "ko_titel": "Alles in einem Durchgang",
        "ko_text": "Holt die fehlenden Cover selbst (dieselbe Quelle wie "
        "„Cover nachladen“ am MiSTer), legt sie als JPEG ab, lässt den "
        "Auftrag erstellen und rechnet gleich die Miniaturen – der MiSTer "
        "rechnet nichts. Braucht Dragend ab Build 417.",
        "ko_start": "Cover laden und Miniaturen rechnen",
        "ko_suchen": "Suche Spiele ohne Cover … %s von %s Systemen (%s "
        "Spiele geprüft)",
        "ko_laden": "Cover %s von %s · %s geladen · %s nicht gefunden · "
        "%s Fehler",
        "ko_auftrag": "Das Frontend stellt den Miniaturen-Auftrag zusammen "
        "… (am Fernseher zu sehen)",
        "ko_fertig": "Fertig: %s Cover geladen (%s nicht gefunden, %s MB "
        "gespart), %s Miniaturen neu abgelegt.",
        "ko_angehalten": "Angehalten: %s Cover geladen, %s Miniaturen neu "
        "abgelegt.",
        "cv_sub": "Fehlende Cover finden und ergänzen – einzeln oder ganze "
        "Ordner.", "k_spiele": "Spiele", "k_mit": "mit Cover",
        "k_fehlen": "fehlen", "boxart": "Am MiSTer laden",
        "ch_start": "Fehlende laden", "ch_alle": "Alle Systeme",
        "ch_fertig": "Fertig: %s Cover geladen, %s nicht gefunden.",
        "ch_nichts": "Hier fehlt kein Cover, das sich laden ließe.",
        "ch_angehalten": "Angehalten: %s Cover geladen.",
        "ch_spaeter": "Die Miniaturen dazu rechnet der MiSTer beim Ansehen.",
        "boxart_keins": "Für dieses System gibt es keinen Boxart-Download.",
        "boxart_laeuft": "Boxart-Download läuft …", "boxart_fertig":
        "Boxart-Download beendet.", "ohne_cover": "Ohne Cover (%s)",
        "bild_waehlen": "Bild wählen …", "cv_zeile_hinweis":
        "Doppelklick zeigt das Cover. Bild auf eine Zeile ziehen setzt "
        "eins. Markieren und Strg+C (oder rechte Maustaste) kopiert Namen.",
        "alle_da": "Alle Spiele haben ein Cover.",
        "cv_einzeln_ok": "Cover gesetzt: %s", "ablage_cover":
        "Viele auf einmal: Bilder-Ordner hierher ziehen\n"
        "zugeordnet über den Dateinamen", "ablage_rom":
        "Dateien oder Ordner hierher ziehen", "ohne_dnd": "(Ziehen und "
        "Ablegen braucht tkinterdnd2 – die Knöpfe gehen immer)",
        "ordner_waehlen": "Ordner wählen …",
        "dateien_waehlen": "Dateien wählen …", "vorschlag": "Vorschlag",
        "c_bild": "Bild", "c_spiel": "Spiel", "c_treffer": "Treffer",
        "c_datei": "Datei", "genau": "genau", "aehnlich": "ähnlich",
        "kein_treffer": "kein Treffer", "doppelt": "doppelt",
        "auswahl_hoch": "Ausgewählte hochladen",
        "cv_vorschlag": "%s Bilder: %s genau, %s ähnlich, %s ohne Treffer "
        "(Haken per Klick).", "cv_lauf": "%s von %s hochgeladen, %s Fehler",
        "mn_lauf": "Rechne die Miniaturen dazu, %d von %d …",
        "mn_fertig": "%d Miniaturen gleich mit gerechnet.",
        "rom_sub": "Dateien oder ganze Ordner aufs MiSTer laden – "
        "Unterordner bleiben erhalten.", "system": "System",
        "ziel": "Ziel", "unterordner": "Unterordner", "ersetzen":
        "Vorhandene ersetzen (alte in den Papierkorb)",
        "rom_auswahl": "%s Dateien (%s) – %s passen nicht zum System.",
        "hochladen": "Hochladen", "rom_lauf": "%s von %s · %s neu · %s "
        "schon da · %s Fehler · %s",
        "st_titel": "Statistik", "aktualisieren": "Aktualisieren",
        "st_zeit": "Spielzeit", "st_starts": "Starts",
        "st_spiele": "Spiele", "st_systeme": "Systeme",
        "st_tage": "Die letzten 30 Tage", "st_tage_info":
        "gespielt an %s von 30 Tagen, zusammen %s",
        "st_top_zeit": "Am längsten gespielt", "st_top_starts":
        "Am häufigsten gestartet", "st_je_system": "Spielzeit je System",
        "st_leer": "Noch keine Spielzeit aufgezeichnet.",
        "w_titel": "Meine Bewertungen", "w_sub": "Deine Wertungen im "
        "Heft-Stil – so, wie sie am Fernseher stehen.",
        "w_aus": "Die Wertungen sind am MiSTer ausgeschaltet.",
        "w_leer": "Noch keine Spiele bewertet.", "w_anzahl": "%s bewertet",
        "sortieren": "Sortieren", "s_wertung": "Wertung", "s_name": "Name",
        "s_system": "System", "s_zeit": "Spielzeit",
        "w_gespielt": "%s gespielt",
        "zu_titel": "Läuft noch", "zu_frage": "Es läuft noch etwas.\n\n"
        "Ja: minimiert weiterrechnen (das Fenster blinkt am Ende).\nNein: "
        "anhalten und beenden.", "fertig_titel": "Fertig",
        "fehler": "Fehler", "erst_verbinden": "Bitte zuerst verbinden.",
        "laeuft_schon": "Es läuft schon etwas – bitte warten oder "
        "anhalten.", "nur_bild": "Nur JPG oder PNG (bis 10 MB).",
        "im_system": "Im System (%s)", "suchen_feld": "Suchen",
        "k_name": "Name kopieren", "k_namen": "Namen kopieren (%d)",
        "k_datei": "Dateiname kopieren", "k_dateien":
        "Dateinamen kopieren (%d)", "k_alle": "Alle Namen kopieren (%d)",
        "kopiert": "In die Zwischenablage kopiert: %d",
        "c_ordner": "Ordner", "c_groesse": "Größe",
        "am_tv": "▶ Am Fernseher", "papierkorb": "In den Papierkorb",
        "hochladen_titel": "Hinzufügen", "keine_roms":
        "Keine ROMs in diesem System.", "zip_am_tv": "ZIP-Dateien am "
        "Fernseher aus der Liste starten.", "startet":
        "Startet am Fernseher: %s", "frage_loeschen": "„%s“ in den "
        "Papierkorb legen?\n\nWiederherstellen geht in der Verwaltung im "
        "Browser (Reiter Papierkorb).", "geloescht":
        "In den Papierkorb gelegt: %s",
        "veraltet_kurz": "Frontend am MiSTer bitte aktualisieren",
        "veraltet": "Das kann das Frontend auf deinem MiSTer noch nicht – "
        "es ist älter als dieses Programm.\n\nBitte am MiSTer das Frontend "
        "aktualisieren: Scripts → „Frontend Install“ noch einmal ausführen "
        "(Einstellungen bleiben erhalten).",
    },
    "en": {
        "unter": "FOR MISTER FPGA", "mister": "MiSTer", "suchen": "Search",
        "verbinden": "Connect", "verbunden": "● connected",
        "getrennt": "○ not connected",
        "sucht": "searching … %d/%d", "keiner": "No MiSTer found.\n\n"
        "Is the browser management switched on at the MiSTer?\nSystem → "
        "Network & stream → Browser management",
        "mehrere": "Several found – which one?", "pin_titel": "PIN",
        "pin_text": "Enter the PIN (shown on the TV under System → "
        "Network & stream → Browser PIN):",
        "gesperrt": "Too many wrong PINs – please wait a minute.",
        "nicht_erreichbar": "The MiSTer does not answer.\n\n%s\n\nIs the "
        "browser management switched on (System → Network & stream → Browser "
        "management)?",
        "n_karte": "Set up", "ka_sub": "Put Dragend on the SD card of a "
        "MiSTer – no WinSCP, no script.",
        "ka_1": "1 · SD card", "ka_2": "2 · Settings",
        "ka_3": "3 · Put it on the card", "ka_neu": "Search again",
        "ka_sucht": "Searching …", "ka_keine": "No MiSTer card found. "
        "Switch the MiSTer off, put its card into this PC and press “Search "
        "again”. The MiSTer must have been set up before.",
        "ka_leer": "MiSTer card found, %s free. Dragend is "
        "not on it yet.", "ka_halb": "A setup did not finish here. Just "
        "start it again.",
        "ka_da": "Dragend is already on it (build %s). It updates itself on "
        "the MiSTer: System → Start & updates.",
        "ka_sprache": "Language", "ka_zeit": "Use the time of this PC (%s)",
        "ka_auto": "Start Dragend at power-on",
        "ka_verw": "Browser management (this program needs it)", "ka_pin": "PIN for it (4 digits, empty = none)",
        "ka_wert": "Rate games (percent, like in the magazines)",
        "ka_assi": "Skip the setup on the TV",
        "ka_start": "Put Dragend on the card",
        "ka_paket": "Package from disk …",
        "ka_text": "Downloads Dragend from GitHub (about 70 MB). Offline: "
        "choose the ZIP from GitHub (Code → Download ZIP) yourself.",
        "ka_frage": "Put Dragend on this card?\n\n%s\n\nGames, saves and "
        "settings already on the MiSTer stay.",
        "ka_laden": "Downloading Dragend … %s", "ka_kopieren": "Copying %s "
        "of %s files", "ka_einrichten": "Setting up …",
        "ka_fertig": "Done: Dragend (build %s) is on the card.\n\n"
        "Tip: on the page “SD card” this PC can compute the thumbnails "
        "right away.\n\n"
        "1. Eject the card in Windows and put it into the MiSTer.\n"
        "2. Switch it on. The first start takes a little longer.\n"
        "3. Press “Search” at the bottom left (MiSTer on the network).\n\n"
        "To leave a game: hold Esc on the keyboard.",
        "ka_fertig_ohne": "Done: Dragend (build %s) is on the card.\n\n"
        "Tip: on the page “SD card” this PC can compute the thumbnails "
        "right away.\n\n"
        "Eject the card in Windows and put it into the MiSTer. Start it "
        "there from the MiSTer menu: Scripts → Frontend_Start.",
        "ka_angehalten": "Stopped. The card is not finished – the MiSTer "
        "starts as before. Starting again carries on.",
        "ka_f_keine_karte": "This is not a MiSTer card (any more). Is it "
        "still in?", "ka_f_schon_da": "Dragend is already installed on this "
        "card. Please update on the MiSTer: System → Start & updates.",
        "ka_f_kein_paket": "There is no Dragend in this ZIP.",
        "ka_f_unvollstaendig": "This ZIP is not a complete package (%s is "
        "missing). Please use Code → Download ZIP on GitHub.",
        "ka_f_kaputt": "The ZIP is damaged. Please download it again.",
        "ka_f_laden": "Dragend could not be downloaded. Is the PC online?"
        "\n\n%s", "ka_f_platz": "Not enough space on the card, %s are "
        "needed.", "ka_f_schreiben": "Writing to the card failed (%s). Is "
        "it write-protected?",
        "ka_f_pin_falsch": "The PIN needs exactly four digits.",
        # ---- 1.7: the SD card in the PC
        "n_sd": "SD card", "sd_sub": "Check the card, compute "
        "thumbnails, back up saves – also from the connected MiSTer.",
        "sd_1": "1 · SD card", "sd_2": "2 · Covers and thumbnails",
        "sd_3": "3 · Backup to the PC",
        "sd_da": "Dragend build %s, %s free.",
        "sd_nicht": "There is no Dragend on this card yet. Use “Set up” "
        "first, then thumbnails work too.",
        "sd_cover": "Fetch missing covers first",
        "sd_usb": "Games on a USB drive", "sd_usb_keine": "none",
        "sd_text": "Dragend looks at the card and names the thumbnails for "
        "HDMI at 1080p, this PC computes them. Nothing is replaced.",
        "sd_start": "Compute thumbnails onto the card",
        "sd_sichern": "Back up now", "sd_zurueck": "Bring saves back …",
        "sd_ordner": "Folder …",
        "sd_stext": "Saves, buttons and settings in one ZIP. Credentials "
        "stay out.",
        "sd_l_paket": "Downloading Dragend … %s",
        "sd_l_start": "Dragend is starting …",
        "sd_l_lesen": "Dragend is reading the game list of the card …",
        "sd_l_cover": "Looking for games without a cover …",
        "sd_l_auftrag": "Dragend is collecting the thumbnails …",
        "sd_l_sammeln": "Looking at what to back up …",
        "sd_l_sichern": "Backing up %s of %s files (%s)",
        "sd_l_pruefen": "Checking the backup …",
        "sd_l_zurueck": "Bringing saves back … %s of %s",
        "sd_fertig": "Done: %s covers fetched, %s new thumbnails.\n\n%s "
        "games on the card, %s different covers.\n\nNow “Eject” in "
        "Windows, then put the card into the MiSTer.",
        "sd_fehler": "\n\n%s could not be computed, the MiSTer will do "
        "those.",
        "sd_leer": "\n\nThere was nothing to compute. Are the games on a "
        "USB drive? You can add it above.",
        "sd_angehalten": "Stopped. What is finished stays on the card, a new "
        "run carries on.",
        "sd_s_fertig": "Backed up and checked.\n\nSaves: %s\n"
        "Files in all: %s\n\n%s",
        "sd_s_angehalten": "Stopped. No backup was made.",
        "sd_z_frage": "Bring the saves of this backup onto the card?\n\n%s"
        "\n\nOnly what is missing there. Existing saves stay as they are.",
        "sd_z_fertig": "Done.\n\nSaves brought back: %s\n"
        "Already there: %s",
        "sd_z_anders": "\nDifferent on the card, not "
        "touched: %s",
        "sd_z_dragend": "\n\nThe Dragend settings are ready: on the MiSTer "
        "open the backup page under System and restore them.",
        "sd_z_angehalten": "Stopped. A new run carries on.",
        "ka_f_kein_dragend": "There is no Dragend on this card yet.",
        "ka_f_andere_fassung": "The versions do not match (card/GitHub: %s). "
        "Please update Dragend on the MiSTer first, otherwise it will not "
        "find the thumbnails.",
        "ka_f_dragend": "Dragend could not be started on the PC:\n\n%s",
        "ka_f_ziel_karte": "That folder is on the card itself. Please choose "
        "one on the PC.",
        "ka_f_platz_pc": "Not enough space on the PC, %s are needed.",
        "ka_f_zip_falsch": "The backup could not be read back without "
        "errors. Please try again.",
        "ka_f_keine_sicherung": "This is not a Dragend PC backup, or it is "
        "damaged.",
        "neu_pc": "Dragend PC %s is out", "neu_build": "New "
        "build %s of Dragend. On the MiSTer: System → Start & updates",
        "neu_schalter": "Look for new versions (GitHub)",
        "n_mini": "Thumbnails", "n_cover": "Covers", "n_rom": "ROMs",
        "n_stat": "Statistics", "n_wert": "Ratings",
        "mi_sub": "Computes the thumbnails on this PC – on all cores – and "
        "stores them on the MiSTer. Stopping loses nothing.",
        "mi_auftrag": "Create job on the MiSTer", "start": "Start",
        "anhalten": "Stop", "mi_kein": "No job yet.",
        "mi_wartet": "The frontend is collecting the job … (visible on the "
        "TV)", "mi_stand": "Job from %s: %s thumbnails from %s covers – %s, "
        "%s.", "weich": "smooth scaling", "scharf": "sharp scaling",
        "mi_passt_nicht": "The job comes from a different frontend version "
        "– please create it again.",
        "mi_lauf": "%s of %s covers · %s new · %s already there · %s errors "
        "· %.1f/s", "rest": " · about %s left",
        "mi_fertig": "Done: %s thumbnails stored.",
        "mi_angehalten": "Stopped: %s thumbnails stored.",
        "mi_nichts": "Nothing is missing in the job any more.",
        "ko_titel": "Everything in one run",
        "ko_text": "Fetches the missing covers itself (same source as "
        "\u201cDownload covers\u201d on the MiSTer), stores them as JPEG, has "
        "the job created and computes the thumbnails right away – the "
        "MiSTer computes nothing. Needs Dragend build 417 or newer.",
        "ko_start": "Fetch covers and compute thumbnails",
        "ko_suchen": "Looking for games without a cover … %s of %s systems "
        "(%s games checked)",
        "ko_laden": "Cover %s of %s · %s fetched · %s not found · %s errors",
        "ko_auftrag": "The frontend is collecting the thumbnail job … "
        "(visible on the TV)",
        "ko_fertig": "Done: %s covers fetched (%s not found, %s MB saved), "
        "%s thumbnails stored.",
        "ko_angehalten": "Stopped: %s covers fetched, %s thumbnails stored.",
        "cv_sub": "Find missing covers and add them – one by one or whole "
        "folders.", "k_spiele": "Games", "k_mit": "with cover",
        "k_fehlen": "missing", "boxart": "On the MiSTer",
        "ch_start": "Fetch missing", "ch_alle": "All systems",
        "ch_fertig": "Done: %s covers fetched, %s not found.",
        "ch_nichts": "No cover is missing here that could be fetched.",
        "ch_angehalten": "Stopped: %s covers fetched.",
        "ch_spaeter": "The MiSTer computes their thumbnails when you look "
        "at them.",
        "boxart_keins": "There is no box art download for this system.",
        "boxart_laeuft": "Box art download running …", "boxart_fertig":
        "Box art download finished.", "ohne_cover": "Without cover (%s)",
        "bild_waehlen": "Choose image …", "cv_zeile_hinweis":
        "Double-click shows the cover. Drop an image onto a row to set "
        "one. Select and Ctrl+C (or right-click) copies the names.",
        "alle_da": "Every game has a cover.",
        "cv_einzeln_ok": "Cover set: %s", "ablage_cover":
        "Many at once: drop an image folder here\nmatched by file name",
        "ablage_rom": "Drop files or folders here", "ohne_dnd": "(drag and "
        "drop needs tkinterdnd2 – the buttons always work)",
        "ordner_waehlen": "Choose folder …",
        "dateien_waehlen": "Choose files …", "vorschlag": "Proposal",
        "c_bild": "Image", "c_spiel": "Game", "c_treffer": "Match",
        "c_datei": "File", "genau": "exact", "aehnlich": "similar",
        "kein_treffer": "no match", "doppelt": "duplicate",
        "auswahl_hoch": "Upload selected",
        "cv_vorschlag": "%s images: %s exact, %s similar, %s without match "
        "(click to tick).", "cv_lauf": "%s of %s uploaded, %s errors",
        "mn_lauf": "Making the thumbnails for it, %d of %d …",
        "mn_fertig": "%d thumbnails made right away.",
        "rom_sub": "Upload files or whole folders to the MiSTer – "
        "sub-folders are kept.", "system": "System",
        "ziel": "Target", "unterordner": "Sub-folder", "ersetzen":
        "Replace existing (old one to the trash)",
        "rom_auswahl": "%s files (%s) – %s do not match the system.",
        "hochladen": "Upload", "rom_lauf": "%s of %s · %s new · %s already "
        "there · %s errors · %s",
        "st_titel": "Statistics", "aktualisieren": "Refresh",
        "st_zeit": "Play time", "st_starts": "Starts",
        "st_spiele": "Games", "st_systeme": "Systems",
        "st_tage": "The last 30 days", "st_tage_info":
        "played on %s of 30 days, %s in total",
        "st_top_zeit": "Played longest", "st_top_starts":
        "Started most often", "st_je_system": "Play time per system",
        "st_leer": "No play time recorded yet.",
        "w_titel": "My ratings", "w_sub": "Your ratings in magazine style "
        "– just as they appear on the TV.",
        "w_aus": "Ratings are switched off at the MiSTer.",
        "w_leer": "No games rated yet.", "w_anzahl": "%s rated",
        "sortieren": "Sort", "s_wertung": "Rating", "s_name": "Name",
        "s_system": "System", "s_zeit": "Play time",
        "w_gespielt": "%s played",
        "zu_titel": "Still running", "zu_frage": "Something is still "
        "running.\n\nYes: keep computing minimised (the window flashes at "
        "the end).\nNo: stop and quit.", "fertig_titel": "Done",
        "fehler": "Error", "erst_verbinden": "Please connect first.",
        "laeuft_schon": "Something is running already – please wait or "
        "stop it.", "nur_bild": "Only JPG or PNG (up to 10 MB).",
        "im_system": "In this system (%s)", "suchen_feld": "Search",
        "k_name": "Copy name", "k_namen": "Copy names (%d)",
        "k_datei": "Copy file name", "k_dateien": "Copy file names (%d)",
        "k_alle": "Copy all names (%d)",
        "kopiert": "Copied to the clipboard: %d",
        "c_ordner": "Folder", "c_groesse": "Size",
        "am_tv": "▶ On the TV", "papierkorb": "Move to trash",
        "hochladen_titel": "Add", "keine_roms":
        "No ROMs in this system.", "zip_am_tv": "Start ZIP files on the TV "
        "from the list.", "startet": "Starting on the TV: %s",
        "frage_loeschen": "Move “%s” to the trash?\n\nRestoring works in "
        "the browser management (Trash tab).", "geloescht":
        "Moved to the trash: %s",
        "veraltet_kurz": "Please update the frontend on the MiSTer",
        "veraltet": "The frontend on your MiSTer cannot do this yet – it is "
        "older than this program.\n\nPlease update the frontend on the "
        "MiSTer: run Scripts → “Frontend Install” once more (settings are "
        "kept).",
    },
}


# ------------------------------------------------------- Einstellungen
def einstellungen_pfad():
    if sys.platform == "win32":
        basis = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(basis, "Dragend-PC", "einstellungen.json")
    basis = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config")
    return os.path.join(basis, "dragend-pc", "einstellungen.json")


def einstellungen_lesen(pfad=None):
    try:
        with open(pfad or einstellungen_pfad(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def einstellungen_schreiben(d, pfad=None):
    pfad = pfad or einstellungen_pfad()
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(tmp, pfad)
    except OSError:
        pass


def sprache_vorgabe():
    try:
        loc = (locale.getlocale()[0] or os.environ.get("LANG") or "")
    except ValueError:
        loc = ""
    return "de" if loc.lower().startswith("de") else "en"


def dauer(sek):
    sek = int(round(sek))
    if sek >= 3600:
        return "%d h %d min" % (sek // 3600, (sek % 3600) // 60)
    if sek >= 60:
        return "%d min" % round(sek / 60.0)
    return "%d s" % sek


def groesse(n):
    for e in ("B", "KB", "MB", "GB"):
        if n < 1024 or e == "GB":
            return ("%d %s" % (n, e)) if e == "B" else ("%.1f %s" % (n, e))
        n /= 1024.0


MINI_B, MINI_H = 48, 64


def miniatur_bild(roh, breite=MINI_B, hoehe=MINI_H):
    """Bytes eines Covers (JPG/PNG) -> verkleinertes PIL-Bild (RGB) oder
    None. Seitenverhaeltnis bleibt, passt in breite x hoehe."""
    if not roh:
        return None
    try:
        import dragend_kern
        b = dragend_kern.bild_oeffnen(roh)
        b.thumbnail((breite, hoehe))
        return b.convert("RGB")
    except Exception:                                    # noqa: BLE001
        return None


def fortschritt_text(art, st, t):
    """Die Zeile unter dem Balken - ohne tkinter, damit pruefbar."""
    if art in ("komplett", "holen"):
        # Build 416: der Komplettlauf - je Abschnitt eine eigene Zeile
        ab = st.get("abschnitt")
        if art == "holen" and ab == "miniaturen":
            return fortschritt_text("cover", {"mini": st.get("mini") or {}},
                                    t)
        if ab == "miniaturen" and isinstance(st.get("mini"), dict):
            return fortschritt_text("mini", st["mini"], t)
        if ab == "auftrag":
            return t["ko_auftrag"], 0, 0
        if ab == "laden":
            return (t["ko_laden"] % (st.get("fertig", 0), st.get("gesamt", 0),
                                     st.get("geladen", 0),
                                     st.get("nicht_gefunden", 0),
                                     st.get("fehler", 0)),
                    st.get("fertig", 0), st.get("gesamt", 0))
        return (t["ko_suchen"] % (st.get("sys_fertig", 0),
                                  st.get("sys_gesamt", 0),
                                  st.get("geprueft", 0)),
                st.get("sys_fertig", 0), st.get("sys_gesamt", 0))
    if art == "sd":
        ab = st.get("abschnitt") or ""
        n, ges = st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)
        if ab == "laden" and ges:
            # das Paket; danach heisst "laden" wieder: Cover laden
            if not st.get("build"):
                return t["sd_l_paket"] % groesse(n), n, ges
        texte = {"laden_paket": "sd_l_start", "dragend_laden": "sd_l_start",
                 "dragend_einlesen": "sd_l_lesen",
                 "dragend_cover_suchen": "sd_l_cover",
                 "dragend_auftrag": "sd_l_auftrag", "auftrag":
                 "sd_l_auftrag", "suchen": "sd_l_cover"}
        if ab in texte:
            return t[texte[ab]], 0, 1
        return fortschritt_text("komplett", st, t)
    if art == "pruefen":
        ab = st.get("abschnitt")
        n, ges = st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)
        if ab == "laden":
            return t["sd_l_paket"] % groesse(n), n, ges or 1
        return t[{"vergleichen": "pr_vergleich",
                  "dragend_einlesen": "sd_l_lesen",
                  "dragend_cover_suchen": "sd_l_cover"}.get(
                      ab, "pr_laeuft")], 0, 1
    if art == "fusion":
        ab = st.get("abschnitt")
        n, ges = st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)
        if ab == "laden":
            return t["mf_laden"] % groesse(n), n, ges
        return t[FENSTER.MF_ABSCHNITT[ab]], n, ges
    if art in ("sich", "vorher", "mfvorher"):
        ab = st.get("abschnitt")
        n, ges = st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)
        if ab == "sichern":
            return t["sd_l_sichern"] % (st.get("fertig", 0),
                                        st.get("gesamt", 0), groesse(n)), \
                n, ges
        if ab == "zurueck":
            return t["sd_l_zurueck"] % (st.get("fertig", 0),
                                        st.get("gesamt", 0)), n, ges or 1
        if ab == "pruefen":
            return t["sd_l_pruefen"], 1, 1
        return t["sd_l_sammeln"], 0, 1
    if art == "karte":
        ab = st.get("abschnitt")
        n, ges = st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)
        if ab == "laden":
            # beim Start ist die Groesse noch unbekannt: kein voller Balken
            return t["ka_laden"] % groesse(n), n, ges or 1
        if ab == "kopieren":
            return (t["ka_kopieren"] % (st.get("fertig", 0),
                                        st.get("gesamt", 0)), n, ges)
        return t["ka_einrichten"], n, ges
    if art == "mini":
        erledigt = st.get("cover", 0) + st.get("weg", 0)
        sek = max(0.001, time.time() - (st.get("t0") or time.time()))
        txt = t["mi_lauf"] % (erledigt, st.get("cover_gesamt", 0),
                              st.get("neu", 0), st.get("da", 0),
                              st.get("fehler", 0), st.get("mini", 0) / sek)
        if st.get("cover", 0) >= 5 and erledigt < st.get("cover_gesamt", 0):
            rest = (st["cover_gesamt"] - erledigt) * sek / st["cover"]
            txt += t["rest"] % dauer(rest)
        return txt, erledigt, st.get("cover_gesamt", 0)
    if art == "cover":
        if isinstance(st.get("mini"), dict):        # 2.8
            m = st["mini"]
            return (t["mn_lauf"] % (m.get("cover", 0),
                                    m.get("cover_gesamt", 0)),
                    m.get("cover", 0), m.get("cover_gesamt", 0))
        return (t["cv_lauf"] % (st.get("fertig", 0), st.get("gesamt", 0),
                                st.get("fehler", 0)),
                st.get("fertig", 0), st.get("gesamt", 0))
    txt = t["rom_lauf"] % (st.get("fertig", 0), st.get("gesamt", 0),
                           st.get("neu", 0), st.get("vorhanden", 0),
                           st.get("fehler", 0), st.get("aktuell", ""))
    return txt, st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)


# ------------------------------------------------------ nur Windows
class Taskleiste(object):
    """Fortschritt im Taskleisten-Symbol (ITaskbarList3) und Blinken.
    Ausserhalb von Windows - oder wenn irgendetwas nicht klappt - tut
    sie still nichts: ein Komfort darf das Programm nie stoeren."""

    def __init__(self, hwnd):
        self.ok = False
        self.hwnd = hwnd
        if sys.platform != "win32" or not hwnd:
            return
        try:
            import ctypes
            from ctypes import wintypes
            ole32 = ctypes.windll.ole32
            ole32.CoInitialize(None)

            class GUID(ctypes.Structure):
                _fields_ = [("a", ctypes.c_ulong), ("b", ctypes.c_ushort),
                            ("c", ctypes.c_ushort),
                            ("d", ctypes.c_ubyte * 8)]

            def guid(s):
                g = GUID()
                ole32.CLSIDFromString(ctypes.c_wchar_p(s), ctypes.byref(g))
                return g
            clsid = guid("{56FDF344-FD6D-11d0-958A-006097C9A090}")
            iid = guid("{ea1afb91-9e28-4b86-90e9-9e9f8a5eefaf}")
            p = ctypes.c_void_p()
            if ole32.CoCreateInstance(ctypes.byref(clsid), None, 1,
                                      ctypes.byref(iid),
                                      ctypes.byref(p)) != 0 or not p:
                return
            vt = ctypes.cast(ctypes.cast(p, ctypes.POINTER(
                ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))

            def methode(i, *typen):
                return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                          *typen)(vt[i])
            methode(3)(p)                                # HrInit
            self._wert = methode(9, wintypes.HWND, ctypes.c_ulonglong,
                                 ctypes.c_ulonglong)     # SetProgressValue
            self._art = methode(10, wintypes.HWND, ctypes.c_int)
            self._p = p
            self._ctypes = ctypes
            self.ok = True
        except Exception:                                # noqa: BLE001
            self.ok = False

    def wert(self, n, gesamt):
        if self.ok:
            try:
                self._art(self._p, self.hwnd, 2)         # TBPF_NORMAL
                self._wert(self._p, self.hwnd, max(0, int(n)),
                           max(1, int(gesamt)))
            except Exception:                            # noqa: BLE001
                pass

    def aus(self):
        if self.ok:
            try:
                self._art(self._p, self.hwnd, 0)         # TBPF_NOPROGRESS
            except Exception:                            # noqa: BLE001
                pass

    def blinken(self):
        if sys.platform != "win32" or not self.hwnd:
            return
        try:
            import ctypes
            from ctypes import wintypes

            class FLASHWINFO(ctypes.Structure):
                _fields_ = [("cbSize", wintypes.UINT),
                            ("hwnd", wintypes.HWND),
                            ("dwFlags", wintypes.DWORD),
                            ("uCount", wintypes.UINT),
                            ("dwTimeout", wintypes.DWORD)]
            fi = FLASHWINFO(ctypes.sizeof(FLASHWINFO), self.hwnd,
                            3 | 12, 0, 0)    # ALLES, bis nach vorne geholt
            ctypes.windll.user32.FlashWindowEx(ctypes.byref(fi))
        except Exception:                                # noqa: BLE001
            pass




for _m in (SEITEN, FENSTER, DATEIEN, STREAM, ERFOLGE, LESEN,
           MERKEN, LADEN, UEBERSICHT):
    for _s, _t in _m.TEXTE.items():
        TEXTE[_s].update(_t)
SEITEN.Seiten.F = FENSTER.Fenster.F = DATEIEN.Dateien.F = F
STREAM.Stream.F = ERFOLGE.Erfolge.F = LESEN.Lesen.F = F
MERKEN.Merken.F = LADEN.Laden.F = F
FENSTER.Fenster.groesse = DATEIEN.Dateien.groesse = staticmethod(groesse)
LADEN.Laden.groesse = staticmethod(groesse)


# ------------------------------------------------------------ Oberflaeche
SCHRIFT = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"


def build_nummer(build_id):
    """'2026-11-28-394' -> 394; fehlt (Frontend vor Build 394) -> 0."""
    try:
        return int(str(build_id).rsplit("-", 1)[-1])
    except (TypeError, ValueError):
        return 0


def kasten_farbe(eintrag):
    """Farbe des Wertungskastens: Hit rot, Klassiker lila, Gurke gruen,
    sonst gelb (wie das Heft)."""
    art = eintrag.get("stempel_art")
    if art == "hit":
        return F["hit"], "#ffffff"
    if art == "klassiker":
        return F["akzent"], "#ffffff"
    if art == "gurke":
        return "#3c8f4a", "#ffffff"
    return F["gelb"], "#1b1500"


def wertungen_sortiert(liste, art):
    if art == "name":
        return sorted(liste, key=lambda x: (x["anzeige"].lower(),
                                            -x["spass"]))
    if art == "system":
        return sorted(liste, key=lambda x: (x["system"].lower(),
                                            -x["spass"],
                                            x["anzeige"].lower()))
    if art == "zeit":
        return sorted(liste, key=lambda x: (-x["sekunden"], -x["spass"]))
    return sorted(liste, key=lambda x: (-x["spass"], x["anzeige"].lower()))


class App(SEITEN.Seiten, FENSTER.Fenster, DATEIEN.Dateien, STREAM.Stream,
          ERFOLGE.Erfolge, LESEN.Lesen, MERKEN.Merken, LADEN.Laden,
          UEBERSICHT.Uebersicht):
    TAKT_MS = 250
    titel = TITEL
    town_pfad = None                 # Einstellungen des Town-Fensters
    SEITEN = ("karte", "sd", "lw", "mini", "cover", "rom", "stat", "wert",
              "lesen", "erfolge", "stream", "town")
    ZEICHEN = {"karte": "▤", "sd": "▣", "lw": "▧", "town": "☗", "mini": "▦", "cover": "◩", "rom": "◉",
               "stat": "▥", "wert": "★", "stream": "◎",
               "erfolge": "✪", "lesen": "❏"}

    def __init__(self, root, einst=None, einst_pfad=None, dnd=False):
        import tkinter as tk
        from tkinter import ttk
        import customtkinter as ctk
        self.tk, self.ttk, self.ctk = tk, ttk, ctk
        self.root = root
        self.einst_pfad = einst_pfad
        self.einst = einst if einst is not None else einstellungen_lesen(
            einst_pfad)
        self.sprache = self.einst.get("sprache") or sprache_vorgabe()
        self.t = TEXTE.get(self.sprache, TEXTE["de"])
        self.dnd = dnd
        self.klient = None
        self.systeme = []
        self.lauf = None
        self.lauf_art = None
        self._post = queue.Queue()
        self._mini_poll = None
        self._boxart_poll = None
        self._boxart_vor = None              # 2.8: (System, ohne Cover)
        self._auswahl = None                 # 2.8: Menue mit Mausrad
        self.cover_zeilen = []
        self.cv_fehlend = []
        self.rom_liste = []
        self.taskleiste = None
        self.still = False
        self.letzte_meldung = ""
        self.statistik = None
        self.wertungen = None
        # Build 394: Cover-Miniaturen der Bewertungen - (sys, name) ->
        # CTkImage oder None (keins); geladen nacheinander in einem Faden
        self.w_cover = {}
        self.w_bildfelder = {}
        self.w_offen = []
        self.w_lader = False
        self.w_sperre = threading.Lock()
        self.seite = None
        self.mister_build = 0
        self.veraltet = False
        self.ka_liste, self.sd_platten = [], {}
        self.neu_pc, self.neu_build = None, 0
        self.seiten_anfang()
        self.fenster_anfang()
        self.dateien_anfang()
        self.stream_anfang()
        self.erfolge_anfang()
        self.lesen_anfang()
        self.merken_anfang()
        self.laden_anfang()
        ctk.set_appearance_mode("dark")
        try:
            root.configure(fg_color=F["bg"])
        except Exception:                                # noqa: BLE001
            root.configure(bg=F["bg"])
        root.title(TITEL)
        root.geometry("1120x740")
        root.minsize(960, 680)
        self._symbol()
        self._stil()
        self._bauen()
        root.protocol("WM_DELETE_WINDOW", self.schliessen)
        root.after(100, self._pumpe)
        root.after(self.TAKT_MS, self._takt)
        # 1.6: wer noch nie verbunden war, faengt beim Einrichten an
        self.zeige("mini" if self.einst.get("host") else "karte")
        self.neues_suchen()

    # ------------------------------------------------- Grundlagen
    def _symbol(self):
        """Das Dragend-Emblem als Fenster- und Taskleistensymbol."""
        self.symbol_bild = None
        try:
            if os.path.exists(SYMBOL_PNG):
                self.symbol_bild = self.tk.PhotoImage(file=SYMBOL_PNG)
                self.root.iconphoto(True, self.symbol_bild)
        except Exception:                                # noqa: BLE001
            self.symbol_bild = None
        if sys.platform == "win32" and os.path.exists(SYMBOL_ICO):
            try:
                self.root.iconbitmap(SYMBOL_ICO)
            except Exception:                            # noqa: BLE001
                pass

    def _schrift(self, groesse=13, fett=False):
        return self.ctk.CTkFont(family=SCHRIFT, size=groesse,
                                weight="bold" if fett else "normal")

    def _stil(self):
        st = self.ttk.Style(self.root)
        try:
            st.theme_use("clam")
        except self.tk.TclError:
            pass
        st.configure("D.Treeview", background=F["karte"],
                     fieldbackground=F["karte"], foreground=F["text"],
                     rowheight=30, borderwidth=0, relief="flat",
                     font=(SCHRIFT, 10))
        st.map("D.Treeview", background=[("selected", F["auswahl"])],
               foreground=[("selected", "#ffffff")])
        st.configure("D.Treeview.Heading", background=F["feld"],
                     foreground=F["leise"], relief="flat",
                     font=(SCHRIFT, 10, "bold"))
        st.map("D.Treeview.Heading", background=[("active", F["feld2"])])
        st.layout("D.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    einst_pfad_vorgabe = staticmethod(einstellungen_pfad)

    def einst_sichern(self):
        einstellungen_schreiben(self.einst, self.einst_pfad)

    def hintergrund(self, arbeit, fertig=None, fehler=None):
        """arbeit() in einem Faden; fertig(ergebnis)/fehler(ausnahme)
        danach im Faden der Oberflaeche."""
        def lauf():
            try:
                erg = arbeit()
            except Exception as e:                       # noqa: BLE001
                self._post.put((fehler or self._fehler_zeigen, e))
                return
            if fertig:
                self._post.put((fertig, erg))
        threading.Thread(target=lauf, daemon=True).start()

    def _pumpe(self):
        try:
            while True:
                fn, arg = self._post.get_nowait()
                try:
                    fn(arg)
                except Exception as e:                   # noqa: BLE001
                    self._fehler_zeigen(e)
        except queue.Empty:
            pass
        self.root.after(100, self._pumpe)

    def _meldung(self, art, text):
        """Meldungsfenster - ausser im stillen Betrieb (Pruefungen)."""
        self.letzte_meldung = text
        if self.still:
            return
        from tkinter import messagebox
        getattr(messagebox, art)(TITEL, text)

    def _fehler_zeigen(self, e):
        if isinstance(e, NETZ.Veraltet):
            self._meldung("showwarning", self.t["veraltet"])
        elif isinstance(e, NETZ.PinNoetig):
            self.pin_fragen(lambda: None)
        elif isinstance(e, NETZ.Gesperrt):
            self._meldung("showerror", self.t["gesperrt"])
        else:
            self._meldung("showerror", "%s: %s" % (self.t["fehler"], e))

    # ------------------------------------------------- Bausteine
    def _karte(self, eltern, **kw):
        return self.ctk.CTkFrame(eltern, fg_color=F["karte"],
                                 border_color=F["rand"], border_width=1,
                                 corner_radius=14, **kw)

    def _knopf(self, eltern, text, befehl, haupt=False, **kw):
        ctk = self.ctk
        if haupt:
            k = ctk.CTkButton(eltern, text=text, command=befehl,
                              fg_color=F["akzent"],
                              hover_color=F["akzent_hell"],
                              text_color="#ffffff",
                              text_color_disabled="#8f86b8",
                              corner_radius=9, height=34,
                              font=self._schrift(13, True), **kw)
            # gesperrt soll man es sehen: dann gedeckt statt leuchtend
            # (CustomTkinter 5.2 kennt keine eigene Farbe dafuer)
            ursprung = k.configure

            def configure(*a, **kw2):
                if "state" in kw2:
                    kw2.setdefault("fg_color", F["akzent"]
                                   if kw2["state"] == "normal"
                                   else "#3a3166")
                return ursprung(*a, **kw2)
            k.configure = configure
            if kw.get("state") == "disabled":
                ursprung(fg_color="#3a3166")
            return k
        return ctk.CTkButton(eltern, text=text, command=befehl,
                             fg_color=F["feld"], hover_color=F["feld2"],
                             border_color="#352d63", border_width=1,
                             text_color=F["text"],
                             text_color_disabled=F["dunkel"],
                             corner_radius=9, height=34,
                             font=self._schrift(13), **kw)

    def _label(self, eltern, text="", groesse=13, fett=False, farbe=None,
               **kw):
        return self.ctk.CTkLabel(eltern, text=text,
                                 font=self._schrift(groesse, fett),
                                 text_color=farbe or F["text"], **kw)

    def _seitenkopf(self, seite, titel, sub):
        self._label(seite, titel, 22, True).pack(anchor="w")
        self._label(seite, sub, 13, farbe=F["leise"]).pack(anchor="w",
                                                           pady=(0, 14))

    def _kachel(self, eltern, titel, farbe=None, balken=False):
        k = self._karte(eltern)
        self._label(k, titel, 11, farbe=F["leise"]).pack(
            anchor="w", padx=14, pady=(10, 0))
        wert = self._label(k, "–", 24, True, farbe=farbe)
        wert.pack(anchor="w", padx=14, pady=(0, 10 if not balken else 2))
        b = None
        if balken:
            b = self.ctk.CTkProgressBar(k, progress_color=F["tuerkis"],
                                        fg_color=F["rand"], height=8)
            b.set(0)
            b.pack(fill="x", padx=14, pady=(0, 12))
        return k, wert, b

    def _menue(self, eltern, befehl, breite=240):
        if self._auswahl is None:
            self._auswahl = AUSWAHL.bauen(self.tk, self.ctk, F)
        return self._auswahl(
            eltern, values=[""], command=lambda _v: befehl(), width=breite,
            fg_color=F["feld"], button_color=F["feld2"],
            button_hover_color=F["auswahl"], text_color=F["text"],
            dropdown_fg_color=F["feld"], dropdown_hover_color=F["auswahl"],
            dropdown_text_color=F["text"], font=self._schrift(13),
            dynamic_resizing=False)

    def _baum(self, eltern, spalten, hoehe=10, auswahl="browse"):
        """(Rahmen, Treeview) - dunkel, mit Rollbalken."""
        rahmen = self.tk.Frame(eltern, bg=F["karte"])
        baum = self.ttk.Treeview(rahmen, columns=[s[0] for s in spalten],
                                 show="headings", height=hoehe,
                                 style="D.Treeview", selectmode=auswahl)
        for name, titel, breite, dehnen in spalten:
            baum.heading(name, text=titel, anchor="w")
            baum.column(name, width=breite, stretch=dehnen, anchor="w")
        rollen = self.ctk.CTkScrollbar(rahmen, command=baum.yview,
                                       button_color=F["rand"],
                                       button_hover_color=F["auswahl"])
        baum.configure(yscrollcommand=rollen.set)
        baum.pack(side="left", fill="both", expand=True)
        rollen.pack(side="right", fill="y")
        baum.tag_configure("leise", foreground=F["dunkel"])
        return rahmen, baum

    # ------------------------------------------------------ Kopieren
    def _kopierbar(self, baum, meld, grundtext):
        """Build 394 (Nutzer: "die titel von denn fehlenden cover ...
        makieren ... zum text und namen zu kopieren"): Strg+C und ein
        Menue auf der rechten Maustaste kopieren Namen in die
        Zwischenablage."""
        baum._dragend_meld = (meld, grundtext)
        for taste in ("<Control-c>", "<Control-C>"):
            baum.bind(taste, lambda e, b=baum: self.kopieren(b) and "break")
        if str(baum.cget("selectmode")) == "extended":
            baum.bind("<Control-a>", lambda e, b=baum: (b.selection_set(
                [i for i in b.get_children() if i != "leer"]), "break")[1])
        baum.bind("<Button-3>", lambda e, b=baum: self._kopier_menue(b, e))

    def _kopier_zeilen(self, baum):
        """[(Name, Dateiname)] je Zeile der Liste, in ihrer Reihenfolge."""
        if baum is getattr(self, "cv_fbaum", None):
            quelle = self.cv_liste
        else:
            quelle = (getattr(self, "rom_gezeigt", None) or [])[:5000]
        return [(x.get("anzeige") or x.get("name") or "",
                 x.get("datei") or os.path.basename(x.get("pfad") or ""))
                for x in quelle]

    def _kopier_auswahl(self, baum, zeilen):
        return sorted(int(i) for i in baum.selection()
                      if i.isdigit() and int(i) < len(zeilen))

    def kopieren(self, baum, art="name", alle=False):
        """Namen ("name") oder Dateinamen ("datei") der markierten - oder
        aller - Zeilen in die Zwischenablage, eine je Zeile. Gibt den Text
        zurueck ("" = nichts markiert)."""
        zeilen = self._kopier_zeilen(baum)
        nr = list(range(len(zeilen))) if alle else \
            self._kopier_auswahl(baum, zeilen)
        teile = [zeilen[i][1 if art == "datei" else 0] for i in nr]
        teile = [x for x in teile if x]
        if not teile:
            return ""
        text = "\n".join(teile)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.letzte_meldung = self.t["kopiert"] % len(teile)
        meld, grund = getattr(baum, "_dragend_meld", (None, ""))
        if meld is not None:
            meld.configure(text=self.letzte_meldung)
            if grund:
                def zurueck(m=meld, g=grund, alt=self.letzte_meldung):
                    try:
                        if m.cget("text") == alt:
                            m.configure(text=g)
                    except Exception:                    # noqa: BLE001
                        pass
                self.root.after(4000, zurueck)
        return text

    def _kopier_menue(self, baum, e):
        zeile = baum.identify_row(e.y)
        if zeile and zeile != "leer" and zeile not in baum.selection():
            baum.selection_set(zeile)
        baum.focus_set()
        zeilen = self._kopier_zeilen(baum)
        n = len(self._kopier_auswahl(baum, zeilen))
        t = self.t
        m = self.tk.Menu(self.root, tearoff=0, bg=F["feld"],
                         fg=F["text"], activebackground=F["auswahl"],
                         activeforeground=F["text"], bd=0,
                         font=(SCHRIFT, 10))
        zustand = "normal" if n else "disabled"
        m.add_command(label=t["k_name"] if n < 2 else t["k_namen"] % n,
                      accelerator="Strg+C" if self.sprache == "de"
                      else "Ctrl+C", state=zustand,
                      command=lambda: self.kopieren(baum))
        m.add_command(label=t["k_datei"] if n < 2 else t["k_dateien"] % n,
                      state=zustand,
                      command=lambda: self.kopieren(baum, "datei"))
        m.add_separator()
        m.add_command(label=t["k_alle"] % len(zeilen),
                      state="normal" if zeilen else "disabled",
                      command=lambda: self.kopieren(baum, alle=True))
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()
        return "break"

    def _ablage(self, eltern, text_key, ziel_fn):
        """Ein Feld zum Ablegen - mit tkinterdnd2, sonst nur Hinweis."""
        text = self.t[text_key] + ("" if self.dnd else
                                   "\n" + self.t["ohne_dnd"])
        f = self.tk.Label(eltern, text=text, bg=F["karte"], fg=F["leise"],
                          font=(SCHRIFT, 11), height=4, relief="flat",
                          highlightthickness=2,
                          highlightbackground="#4b3f8f",
                          highlightcolor="#4b3f8f")
        if self.dnd:
            self._drop(f, lambda pfade, _e: ziel_fn(pfade))
        return f

    def _drop(self, widget, fn):
        try:
            from tkinterdnd2 import DND_FILES
            widget.drop_target_register(DND_FILES)

            def ab(e):
                fn(list(self.root.tk.splitlist(e.data)), e)
                return e.action
            widget.dnd_bind("<<Drop>>", ab)
        except Exception:                                # noqa: BLE001
            pass

    # ---------------------------------------------------------- Aufbau
    def _bauen(self):
        ctk, tk, t = self.ctk, self.tk, self.t
        leiste = ctk.CTkFrame(self.root, width=230, corner_radius=0,
                              fg_color=F["seite"])
        leiste.pack(side="left", fill="y")
        leiste.pack_propagate(False)
        kopf = ctk.CTkFrame(leiste, fg_color="transparent")
        kopf.pack(fill="x", padx=14, pady=(12, 8))
        self.logo_bild = None
        try:
            from PIL import Image
            if os.path.exists(SYMBOL_PNG):
                self.logo_bild = ctk.CTkImage(Image.open(SYMBOL_PNG),
                                              size=(42, 42))
        except Exception:                                # noqa: BLE001
            self.logo_bild = None
        if self.logo_bild is not None:
            ctk.CTkLabel(kopf, text="", image=self.logo_bild).pack(
                side="left")
        tx = ctk.CTkFrame(kopf, fg_color="transparent")
        tx.pack(side="left", padx=10)
        self._label(tx, "DRAGEND PC", 16, True).pack(anchor="w")
        self._label(tx, t["unter"], 9, farbe=F["tuerkis"]).pack(anchor="w")
        self.nav = {}
        for k in self.SEITEN:
            b = ctk.CTkButton(leiste, text="  %s   %s" % (
                self.ZEICHEN[k], t["n_" + k]), anchor="w", height=26,
                corner_radius=10, fg_color="transparent",
                hover_color=F["feld2"], text_color=F["leise"],
                font=self._schrift(14), command=lambda k=k: self.zeige(k))
            b.pack(fill="x", padx=12, pady=1)
            self.nav[k] = b
        # Verbindung unten, darueber der Hinweis auf eine neuere Fassung
        box = ctk.CTkFrame(leiste, fg_color=F["feld"], corner_radius=12)
        box.pack(side="bottom", fill="x", padx=12, pady=14)
        self.k_neu = self._knopf(leiste, "", self.neues_ansehen)
        self.k_neu.configure(height=26)
        self._label(box, t["mister"], 11, farbe=F["leise"]).pack(
            anchor="w", padx=10, pady=(8, 0))
        self.host = tk.StringVar(value=self.einst.get("host") or "MiSTer")
        ctk.CTkEntry(box, textvariable=self.host, height=30,
                     fg_color=F["bg"], border_color=F["rand"],
                     text_color=F["text"]).pack(fill="x", padx=10, pady=4)
        z = ctk.CTkFrame(box, fg_color="transparent")
        z.pack(fill="x", padx=10)
        self.k_suchen = self._knopf(z, t["suchen"], self.suchen, width=90)
        self.k_suchen.pack(side="left")
        self._knopf(z, t["verbinden"], self.verbinden, haupt=True,
                    width=100).pack(side="right")
        self.status = self._label(box, t["getrennt"], 12, farbe=F["leise"])
        self.status.pack(anchor="w", padx=10, pady=(6, 0))
        self.alt_hinweis = self._label(box, "", 11, farbe=F["gelb"],
                                       wraplength=190, justify="left")
        self.alt_hinweis.pack(anchor="w", padx=10, pady=(0, 10))

        self.inhalt = ctk.CTkFrame(self.root, fg_color=F["bg"],
                                   corner_radius=0)
        self.inhalt.pack(side="left", fill="both", expand=True)
        self.seiten = {}
        for k in self.SEITEN:
            s = ctk.CTkFrame(self.inhalt, fg_color=F["bg"], corner_radius=0)
            self.seiten[k] = s
            getattr(self, "_seite_" + k)(s)

    def zeige(self, k):
        for name, s in self.seiten.items():
            if name == k:
                s.pack(fill="both", expand=True, padx=26, pady=22)
            else:
                s.pack_forget()
        for name, b in self.nav.items():
            an = name == k
            b.configure(fg_color=F["auswahl"] if an else "transparent",
                        text_color="#ffffff" if an else F["leise"])
        self.seite = k
        self._seite_neu()

    # Seite: Einrichten (Dragend PC 1.6)
    def _haken(self, eltern, text, an=True, befehl=None):
        v = self.tk.BooleanVar(value=an)
        c = self.ctk.CTkCheckBox(
            eltern, text=text, variable=v, command=befehl,
            font=self._schrift(13), text_color=F["text"],
            fg_color=F["akzent"], hover_color=F["akzent_hell"],
            border_color="#4b3f8f", checkbox_width=20, checkbox_height=20)
        c.pack(anchor="w", padx=16, pady=3)
        return v

    def _seite_karte(self, s):
        ctk, t = self.ctk, self.t
        self._seitenkopf(s, t["n_karte"], t["ka_sub"])
        k = self._karte(s)
        k.pack(fill="x")
        self._label(k, t["ka_1"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(10, 4))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=16)
        self.ka_wahl = self._menue(z, self.ka_zeigen, breite=330)
        self.ka_wahl.pack(side="left")
        self.ka_k_neu = self._knopf(z, t["ka_neu"], self.ka_suchen)
        self.ka_k_neu.pack(side="left", padx=8)
        self.ka_info = self._label(k, "", 12, farbe=F["leise"],
                                   wraplength=760, justify="left")
        self.ka_info.pack(anchor="w", padx=16, pady=(6, 0))
        self.ka_k_mister = ctk.CTkButton(
            k, text=t["mf_knopf"], anchor="w", fg_color="transparent",
            hover_color=F["feld"], text_color=F["tuerkis"], height=24,
            font=self._schrift(12),
            command=self.mf_fenster)
        if sys.platform == "win32":      # Mr. Fusion schreibt nur dort
            self.ka_k_mister.pack(anchor="w", padx=10, pady=(0, 8))
        else:
            self._label(k, "", 4).pack()

        k = self._karte(s)
        k.pack(fill="x", pady=12)
        self._label(k, t["ka_2"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(10, 4))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=(0, 4))
        self._label(z, t["ka_sprache"], 13).pack(side="left", padx=(0, 10))
        self.ka_sprache = ctk.CTkSegmentedButton(
            z, values=["Deutsch", "English"],
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"], font=self._schrift(12))
        self.ka_sprache.set("Deutsch" if self.sprache == "de" else "English")
        self.ka_sprache.pack(side="left")
        sp = ctk.CTkFrame(k, fg_color="transparent")
        sp.pack(fill="x", pady=(0, 8))
        sp.columnconfigure((0, 1), weight=1, uniform="ka")
        k, k2 = (ctk.CTkFrame(sp, fg_color="transparent") for _ in (0, 1))
        k.grid(row=0, column=0, sticky="new")
        k2.grid(row=0, column=1, sticky="new")
        v = KARTE.versatz_pc()
        self.ka_zeit = self._haken(k, t["ka_zeit"] % (
            "UTC%+g" % v if v else "UTC"))
        self.ka_auto = self._haken(k, t["ka_auto"])
        self.ka_assi = self._haken(k, t["ka_assi"])
        self.ka_verw = self._haken(k2, t["ka_verw"], befehl=self.ka_pin_frei)
        z = ctk.CTkFrame(k2, fg_color="transparent")
        z.pack(fill="x", padx=(44, 16), pady=3)
        self._label(z, t["ka_pin"], 12, farbe=F["leise"]).pack(side="left")
        self.ka_pin = self.tk.StringVar()
        self.ka_pinfeld = ctk.CTkEntry(
            z, textvariable=self.ka_pin, width=70, height=26,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        self.ka_pinfeld.pack(side="left", padx=8)
        self.ka_wert = self._haken(k2, t["ka_wert"], False)

        k = self._karte(s)
        k.pack(fill="x")
        self._label(k, t["ka_3"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(10, 2))
        self._label(k, t["ka_text"], 12, farbe=F["leise"], wraplength=760,
                    justify="left").pack(anchor="w", padx=16)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=16, pady=(8, 0))
        self.ka_k_start = self._knopf(z, t["ka_start"], self.ka_starten,
                                      haupt=True, state="disabled")
        self.ka_k_start.pack(side="left")
        self.ka_k_paket = self._knopf(z, t["ka_paket"], self.ka_paket,
                                      state="disabled")
        self.ka_k_paket.pack(side="left", padx=8)
        self.ka_k_stopp = self._knopf(z, t["anhalten"], self.anhalten,
                                      state="disabled")
        self.ka_k_stopp.pack(side="left")
        self.ka_balken = ctk.CTkProgressBar(
            k, progress_color=F["akzent"], fg_color=F["rand"], height=12)
        self.ka_balken.set(0)
        self.ka_balken.pack(fill="x", padx=16, pady=(10, 2))
        self.ka_text = self._label(k, "", 12, farbe=F["leise"])
        self.ka_text.pack(anchor="w", padx=16)
        self.ka_meld = self._label(k, "", 12, farbe=F["rot"], wraplength=760,
                                   justify="left")
        # Fehler kommen hier als Fenster, die Zeile braucht keinen Platz
        # oben rechts: dort ist auch im kleinsten Fenster Platz
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.place(relx=1.0, y=2, anchor="ne")
        self.neu_an = self._haken(
            z, t["neu_schalter"], self.einst.get("neues", True) is not False,
            befehl=self.neues_schalten)

    # Seite: SD-Karte (Dragend PC 1.7)
    def _seite_sd(self, s):
        ctk, t = self.ctk, self.t
        self._seitenkopf(s, t["n_sd"], t["sd_sub"])

        def kasten(titel, **pack):
            k = self._karte(s)
            k.pack(fill="x", **pack)
            self._label(k, t[titel], 14, True, farbe="#c8c1ee").pack(
                anchor="w", padx=16, pady=(8, 2))
            return k

        def reihe(k, **pack):
            z = ctk.CTkFrame(k, fg_color="transparent")
            z.pack(fill="x", padx=16, **pack)
            return z

        def balken(k):
            b = ctk.CTkProgressBar(k, progress_color=F["akzent"],
                                   fg_color=F["rand"], height=12)
            b.set(0)
            b.pack(fill="x", padx=16, pady=(10, 2))
            x = self._label(k, "", 12, farbe=F["leise"])
            x.pack(anchor="w", padx=16, pady=(0, 4))
            return b, x
        k = kasten("sd_1")
        z = reihe(k)
        self.sd_wahl = self._menue(z, self.sd_zeigen, breite=330)
        self.sd_wahl.pack(side="left")
        self.sd_k_neu = self._knopf(z, t["ka_neu"], self.ka_suchen)
        self.sd_k_neu.pack(side="left", padx=8)
        self.sd_k_pruefen = self._knopf(z, t["sd_pruefen"], self.pr_starten,
                                        state="disabled")
        self.sd_k_pruefen.pack(side="left")
        self.sd_info = self._label(k, "", 12, farbe=F["leise"],
                                   wraplength=760, justify="left")
        self.sd_info.pack(anchor="w", padx=16, pady=(4, 8))

        aussen = kasten("sd_2", pady=10)
        # MiSTer im Netz: dieser Kasten gilt nur fuer eine Karte im PC
        self.sd_statt = ctk.CTkFrame(aussen, fg_color="transparent")
        self._label(self.sd_statt, t["sd_statt"], 12, farbe=F["leise"],
                    wraplength=760, justify="left").pack(anchor="w", padx=16)
        self._knopf(self.sd_statt, t["sd_statt_k"], lambda: self.zeige(
            "mini"), haupt=True).pack(anchor="w", padx=16, pady=(8, 14))
        k = self.sd_innen = ctk.CTkFrame(aussen, fg_color="transparent")
        k.pack(fill="x", padx=2, pady=(0, 2))
        self._label(k, t["sd_text"], 12, farbe=F["leise"], wraplength=760,
                    justify="left").pack(anchor="w", padx=16)
        z = reihe(k, pady=(6, 2))
        self._label(z, t["sd_usb"], 13).pack(side="left", padx=(0, 10))
        self.sd_usb = self._menue(z, lambda: None, breite=170)
        self.sd_usb.configure(values=[t["sd_usb_keine"]])
        self.sd_usb.set(t["sd_usb_keine"])
        self.sd_usb.pack(side="left")
        self.sd_cover = self._haken(k, t["sd_cover"])
        z = reihe(k, pady=(4, 0))
        self.sd_k_start = self._knopf(z, t["sd_start"], self.sd_starten,
                                      haupt=True, state="disabled")
        self.sd_k_start.pack(side="left")
        self.sd_k_paket = self._knopf(z, t["ka_paket"], self.sd_paket,
                                      state="disabled")
        self.sd_k_paket.pack(side="left", padx=8)
        self.sd_k_stopp = self._knopf(z, t["anhalten"], self.anhalten,
                                      state="disabled")
        self.sd_k_stopp.pack(side="left")
        self.sd_balken, self.sd_text = balken(k)
        self.sd_meld = self._label(k, "", 12, farbe=F["rot"])

        k = kasten("sd_3")
        self._label(k, t["sd_stext"], 12, farbe=F["leise"], wraplength=760,
                    justify="left").pack(anchor="w", padx=16)
        z = reihe(k, pady=(6, 0))
        self.si_k_start = self._knopf(z, t["sd_sichern"], self.si_sichern,
                                      haupt=True, state="disabled")
        self.si_k_start.pack(side="left")
        self.si_k_zurueck = self._knopf(z, t["sd_zurueck"], self.si_zurueck,
                                        state="disabled")
        self.si_k_zurueck.pack(side="left", padx=8)
        self.si_k_stopp = self._knopf(z, t["anhalten"], self.anhalten,
                                      state="disabled")
        self.si_k_stopp.pack(side="left")
        self._knopf(z, t["sd_ordner"], self.si_ordner_waehlen,
                    width=80).pack(side="left", padx=8)
        self.si_balken, self.si_text = balken(k)
        self.si_text.configure(text=self.si_ordner())
        self.si_meld = self._label(k, "", 12, farbe=F["rot"])

    # Seite: Miniaturen
    def _seite_mini(self, s):
        t = self.t
        self._seitenkopf(s, t["n_mini"], t["mi_sub"])
        k = self._karte(s)
        k.pack(fill="x")
        self.mi_stand = self._label(k, "", 14, wraplength=760,
                                    justify="left")
        self.mi_stand.pack(anchor="w", padx=16, pady=(14, 10))
        z = self.ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=16)
        self.mi_k_auftrag = self._knopf(z, t["mi_auftrag"], self.mi_auftrag)
        self.mi_k_auftrag.pack(side="left")
        self.mi_k_start = self._knopf(z, t["start"], self.mi_start,
                                      haupt=True, state="disabled")
        self.mi_k_start.pack(side="left", padx=8)
        self.mi_k_stopp = self._knopf(z, t["anhalten"], self.anhalten,
                                      state="disabled")
        self.mi_k_stopp.pack(side="left")
        self.mi_balken = self.ctk.CTkProgressBar(
            k, progress_color=F["akzent"], fg_color=F["rand"], height=12)
        self.mi_balken.set(0)
        self.mi_balken.pack(fill="x", padx=16, pady=(16, 6))
        self.mi_text = self._label(k, "", 12, farbe=F["leise"])
        self.mi_text.pack(anchor="w", padx=16)
        self.mi_meld = self._label(k, "", 12, farbe=F["rot"],
                                   wraplength=760, justify="left")
        self.mi_meld.pack(anchor="w", padx=16, pady=(4, 14))
        # Build 416: der Komplettlauf - eigene Karte, derselbe Balken oben
        k2 = self._karte(s)
        k2.pack(fill="x", pady=(14, 0))
        self._label(k2, t["ko_titel"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(12, 4))
        self._label(k2, t["ko_text"], 12, farbe=F["leise"], wraplength=760,
                    justify="left").pack(anchor="w", padx=16)
        self.mi_k_komplett = self._knopf(k2, t["ko_start"],
                                         self.mi_komplett, haupt=True)
        self.mi_k_komplett.pack(anchor="w", padx=16, pady=(10, 14))

    # Seite: Cover
    def _seite_cover(self, s):
        ctk, t = self.ctk, self.t
        self._seitenkopf(s, t["n_cover"], t["cv_sub"])
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x")
        self.cv_sys = self._menue(z, self.cv_system_neu, 200)
        self.cv_sys.pack(side="left")
        # 2.9: am PC holen und gleich die Miniaturen dazu
        self.cv_k_holen = self._knopf(z, t["ch_start"], self.cv_holen,
                                      haupt=True, width=110)
        self.cv_k_holen.pack(side="left", padx=(8, 0))
        self.cv_k_alle = self._knopf(
            z, t["ch_alle"], lambda: self.cv_holen(True), width=100)
        self.cv_k_alle.pack(side="left", padx=6)
        self._knopf(z, t["ld_knopf"], lambda: self.ld_fenster(
            self.cv_sys, self._ld_von_liste(self.cv_fbaum)),
            width=110).pack(side="left")
        self.cv_k_boxart = self._knopf(z, t["boxart"], self.cv_boxart,
                                       width=110)
        self.cv_k_boxart.pack(side="left", padx=6)
        self.cv_boxinfo = self._label(s, "", 12, farbe=F["leise"], height=16)
        self.cv_boxinfo.pack(anchor="w", pady=(6, 0))
        kz = ctk.CTkFrame(s, fg_color="transparent")
        kz.pack(fill="x", pady=(4, 12))
        kz.columnconfigure((0, 1, 2), weight=1, uniform="k")
        k1, self.cv_k_spiele, _ = self._kachel(kz, t["k_spiele"])
        k2, self.cv_k_mit, self.cv_k_balken = self._kachel(
            kz, t["k_mit"], balken=True)
        k3, self.cv_k_fehlen, _ = self._kachel(kz, t["k_fehlen"],
                                               farbe=F["rot"])
        for i, k in enumerate((k1, k2, k3)):
            k.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6,
                                                         0 if i == 2 else 6))
        # fuer die Pruefungen: der Stand als eine Zeile
        self.cv_stand = self._label(s, "", 1)
        unten = ctk.CTkFrame(s, fg_color="transparent")
        unten.pack(fill="both", expand=True)
        unten.columnconfigure(0, weight=5)
        unten.columnconfigure(1, weight=4)
        unten.rowconfigure(0, weight=1)
        links = self._karte(unten)
        links.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.cv_fehlend_titel = self._label(links, t["ohne_cover"] % "–",
                                            14, True, farbe="#c8c1ee")
        self.cv_fehlend_titel.pack(anchor="w", padx=14, pady=(12, 0))
        self.me_leiste(links, "cover", self.cv_neu_lesen).pack(
            fill="x", padx=14, pady=(0, 6))
        zz = ctk.CTkFrame(links, fg_color="transparent")
        zz.pack(fill="x", padx=12, pady=(0, 6))
        self.cv_art = ctk.CTkSegmentedButton(
            zz, values=[t["cv_ohne"], t["cv_alle"]],
            command=self.cv_filtern,
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"], font=self._schrift(12))
        self.cv_art.set(t["cv_ohne"])
        self.cv_art.pack(side="left")
        self.cv_such = self.tk.StringVar()
        feld = ctk.CTkEntry(
            zz, placeholder_text=t["cv_suchen"], height=28, width=120,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        feld.pack(side="left", fill="x", expand=True, padx=(8, 0))

        def gesucht(_e=None):
            self.cv_such.set(feld.get())
            self.cv_filtern()
        feld.bind("<KeyRelease>", gesucht)
        rahmen, self.cv_fbaum = self._baum(links, (
            ("spiel", t["c_spiel"], 160, True),
            ("datei", t["c_datei"], 120, True),
            ("tun", "", 112, False)), hoehe=12, auswahl="extended")
        rahmen.pack(fill="both", expand=True, padx=12)
        self.cv_fbaum.bind("<Button-1>", self.cv_fehlend_klick)
        self.cv_fbaum.bind("<Double-1>", self.cv_doppelt)
        if self.dnd:
            self._drop(self.cv_fbaum, self.cv_fehlend_drop)
        self.cv_hinweis = self._label(links, t["cv_zeile_hinweis"], 11,
                                      farbe=F["dunkel"], wraplength=360,
                                      justify="left")
        self.cv_hinweis.pack(anchor="w", padx=14, pady=8)
        self._kopierbar(self.cv_fbaum, self.cv_hinweis,
                        t["cv_zeile_hinweis"])
        rechts = ctk.CTkFrame(unten, fg_color="transparent")
        rechts.grid(row=0, column=1, sticky="nsew")
        self._ablage(rechts, "ablage_cover", self.cv_pfade).pack(fill="x")
        zz = ctk.CTkFrame(rechts, fg_color="transparent")
        zz.pack(fill="x", pady=8)
        self._knopf(zz, t["ordner_waehlen"], lambda: self._waehlen(
            True, self.cv_pfade, [("Bilder", "*.png *.jpg *.jpeg")])).pack(
                side="left")
        self._knopf(zz, t["dateien_waehlen"], lambda: self._waehlen(
            False, self.cv_pfade, [("Bilder", "*.png *.jpg *.jpeg")])).pack(
                side="left", padx=8)
        vk = self._karte(rechts)
        vk.pack(fill="both", expand=True)
        self._label(vk, t["vorschlag"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=14, pady=(12, 6))
        rahmen, self.cv_baum = self._baum(vk, (
            ("an", "✓", 30, False), ("bild", t["c_bild"], 120, True),
            ("spiel", t["c_spiel"], 100, True),
            ("treffer", t["c_treffer"], 76, False)), hoehe=6)
        # erst der Fuss: In einem kleinen Fenster wird die Liste kuerzer,
        # Knoepfe und Balken bleiben zu sehen (2.9)
        fuss = ctk.CTkFrame(vk, fg_color="transparent")
        fuss.pack(side="bottom", fill="x")
        rahmen.pack(fill="both", expand=True, padx=12)
        self.cv_baum.bind("<Button-1>", self.cv_klick)
        self.cv_baum.tag_configure("genau", foreground=F["gruen"])
        self.cv_baum.tag_configure("aehnlich", foreground=F["gelb"])
        self.cv_baum.tag_configure("keiner", foreground=F["rot"])
        self.cv_info = self._label(fuss, "", 11, farbe=F["leise"],
                                   wraplength=380, justify="left")
        self.cv_info.pack(anchor="w", padx=14, pady=(6, 0))
        zz = ctk.CTkFrame(fuss, fg_color="transparent")
        zz.pack(fill="x", padx=14, pady=8)
        self.cv_k_hoch = self._knopf(zz, t["auswahl_hoch"], self.cv_hoch,
                                     haupt=True, state="disabled")
        self.cv_k_hoch.pack(side="left")
        self.cv_k_stopp = self._knopf(zz, t["anhalten"], self.anhalten,
                                      state="disabled")
        self.cv_k_stopp.pack(side="left", padx=8)
        self.cv_balken = ctk.CTkProgressBar(fuss, progress_color=F["akzent"],
                                            fg_color=F["rand"], height=8)
        self.cv_balken.set(0)
        self.cv_balken.pack(fill="x", padx=14)
        self.cv_text = self._label(fuss, "", 11, farbe=F["leise"])
        self.cv_text.pack(anchor="w", padx=14)
        self.cv_meld = self._label(fuss, "", 11, farbe=F["rot"],
                                   wraplength=380, justify="left")
        self.cv_meld.pack(anchor="w", padx=14, pady=(0, 10))

    # Seite: ROMs
    def _seite_rom(self, s):
        """Build 394 (Nutzer: "hier werden meine roms immer noch nicht
        angezeigt"): links die ROMs des Systems - suchen, am Fernseher
        starten, in den Papierkorb -, rechts das Hochladen."""
        ctk, tk, t = self.ctk, self.tk, self.t
        self._seitenkopf(s, t["n_rom"], t["rom_sub"])
        g = ctk.CTkFrame(s, fg_color="transparent")
        g.pack(fill="x")
        for i, txt in enumerate((t["system"], t["ziel"], t["unterordner"])):
            self._label(g, txt, 12, farbe=F["leise"]).grid(
                row=0, column=i, sticky="w", padx=(0, 12))
        self.rom_sys = self._menue(g, self.rom_system_neu, 220)
        self.rom_sys.grid(row=1, column=0, sticky="w", padx=(0, 12))
        self.rom_ziel = self._menue(g, lambda: None, 320)
        self.rom_ziel.grid(row=1, column=1, sticky="w", padx=(0, 12))
        self.rom_unter = tk.StringVar()
        ctk.CTkEntry(g, textvariable=self.rom_unter, width=180,
                     fg_color=F["feld"], border_color=F["rand"],
                     text_color=F["text"]).grid(row=1, column=2, sticky="w")
        unten = ctk.CTkFrame(s, fg_color="transparent")
        unten.pack(fill="both", expand=True, pady=(14, 0))
        unten.columnconfigure(0, weight=5)
        unten.columnconfigure(1, weight=4)
        unten.rowconfigure(0, weight=1)
        # links: die ROMs im System
        links = self._karte(unten)
        links.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        z = ctk.CTkFrame(links, fg_color="transparent")
        z.pack(fill="x", padx=14, pady=(12, 6))
        self.rom_titel = self._label(z, t["im_system"] % "–", 14, True,
                                     farbe="#c8c1ee")
        self.rom_titel.pack(side="left")
        self.rom_suche = tk.StringVar()
        self.rom_suche.trace_add("write", lambda *_a: self._rom_zeigen())
        ctk.CTkEntry(z, textvariable=self.rom_suche, width=180,
                     fg_color=F["feld"], border_color=F["rand"],
                     text_color=F["text"]).pack(side="right")
        self._label(z, t["suchen_feld"], 12, farbe=F["leise"]).pack(
            side="right", padx=6)
        self.me_leiste(links, "rom", lambda: self.rom_liste_laden(
            True)).pack(fill="x", padx=14, pady=(0, 6))
        rahmen, self.rom_baum = self._baum(links, (
            ("spiel", t["c_spiel"], 200, True),
            ("ordner", t["c_ordner"], 110, True),
            ("groesse", t["c_groesse"], 80, False)), hoehe=12)
        rahmen.pack(fill="both", expand=True, padx=12)
        self.rom_baum.bind("<Double-1>", lambda e: self.rom_starten())
        z = ctk.CTkFrame(links, fg_color="transparent")
        z.pack(fill="x", padx=14, pady=10)
        self.rom_k_start = self._knopf(z, t["am_tv"], self.rom_starten)
        self.rom_k_start.pack(side="left")
        self.rom_k_weg = self._knopf(z, t["papierkorb"], self.rom_loeschen)
        self.rom_k_weg.pack(side="left", padx=8)
        self.rom_hinweis = self._label(z, "", 11, farbe=F["leise"])
        self.rom_hinweis.pack(side="left", padx=4)
        self._kopierbar(self.rom_baum, self.rom_hinweis, "")
        # rechts: hochladen
        k = self._karte(unten)
        k.grid(row=0, column=1, sticky="nsew")
        self._label(k, t["hochladen_titel"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=14, pady=(12, 6))
        self.rom_ersetzen = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(k, text=t["ersetzen"], variable=self.rom_ersetzen,
                        fg_color=F["akzent"], hover_color=F["akzent_hell"],
                        border_color=F["rand"], text_color=F["text"],
                        font=self._schrift(12)).pack(anchor="w", padx=14,
                                                     pady=4)
        self._ablage(k, "ablage_rom", self.rom_pfade).pack(
            fill="x", padx=14, pady=6)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=14, pady=4)
        self._knopf(z, t["ordner_waehlen"], lambda: self._waehlen(
            True, self.rom_pfade)).pack(side="left")
        self._knopf(z, t["dateien_waehlen"], lambda: self._waehlen(
            False, self.rom_pfade)).pack(side="left", padx=8)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=14, pady=4)
        self._knopf(z, t["pa_knopf"], self.pa_fenster).pack(side="left")
        self._knopf(z, t["ld_knopf"], lambda: self.ld_fenster(
            self.rom_sys, self._ld_von_liste(self.rom_baum))).pack(
                side="left", padx=8)
        self.rom_info = self._label(k, "", 12, wraplength=380,
                                    justify="left")
        self.rom_info.pack(anchor="w", padx=14, pady=4)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=14, pady=4)
        self.rom_k_hoch = self._knopf(z, t["hochladen"], self.rom_hoch,
                                      haupt=True, state="disabled")
        self.rom_k_hoch.pack(side="left")
        self.rom_k_stopp = self._knopf(z, t["anhalten"], self.anhalten,
                                       state="disabled")
        self.rom_k_stopp.pack(side="left", padx=8)
        self.rom_balken = ctk.CTkProgressBar(k, progress_color=F["akzent"],
                                             fg_color=F["rand"], height=10)
        self.rom_balken.set(0)
        self.rom_balken.pack(fill="x", padx=14, pady=(10, 4))
        self.rom_text = self._label(k, "", 11, farbe=F["leise"],
                                    wraplength=380, justify="left")
        self.rom_text.pack(anchor="w", padx=14)
        self.rom_meld = self._label(k, "", 11, farbe=F["rot"],
                                    wraplength=380, justify="left")
        self.rom_meld.pack(anchor="w", padx=14, pady=(0, 12))
        self.rom_spiele = []
        self.rom_gezeigt = []

    # Seite: Statistik
    def _seite_stat(self, s):
        ctk, tk, t = self.ctk, self.tk, self.t
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x", pady=(0, 14))
        self._label(z, t["st_titel"], 22, True).pack(side="left")
        self._knopf(z, t["aktualisieren"], self.stat_laden).pack(
            side="right")
        kz = ctk.CTkFrame(s, fg_color="transparent")
        kz.pack(fill="x")
        kz.columnconfigure((0, 1, 2, 3), weight=1, uniform="k")
        self.st_kacheln = {}
        for i, key in enumerate(("st_zeit", "st_starts", "st_spiele",
                                 "st_systeme")):
            k, w, _ = self._kachel(kz, t[key])
            k.grid(row=0, column=i, sticky="nsew",
                   padx=(0 if i == 0 else 6, 0 if i == 3 else 6))
            self.st_kacheln[key] = w
        g = ctk.CTkFrame(s, fg_color="transparent")
        g.pack(fill="both", expand=True, pady=(14, 0))
        g.columnconfigure((0, 1), weight=1, uniform="g")
        g.rowconfigure((0, 1), weight=1)
        self.st_flaechen = {}
        for (r, c, key) in ((0, 0, "st_tage"), (1, 0, "st_top_zeit"),
                            (0, 1, "st_top_starts"), (1, 1, "st_je_system")):
            k = self._karte(g)
            k.grid(row=r, column=c, sticky="nsew", padx=(0 if c == 0 else 7,
                                                         7 if c == 0 else 0),
                   pady=(0 if r == 0 else 7, 7 if r == 0 else 0))
            self._label(k, t[key], 14, True, farbe="#c8c1ee").pack(
                anchor="w", padx=14, pady=(12, 4))
            cv = tk.Canvas(k, bg=F["karte"], highlightthickness=0,
                           height=150)
            cv.pack(fill="both", expand=True, padx=14, pady=(0, 12))
            cv.bind("<Configure>", lambda e: self._stat_zeichnen())
            self.st_flaechen[key] = cv
        # fuer die Pruefungen: der Kopf als eine Zeile
        self.st_kopf = self._label(s, "", 1)

    # Seite: Bewertungen
    def _seite_wert(self, s):
        ctk, t = self.ctk, self.t
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x")
        self._label(z, t["w_titel"], 22, True).pack(side="left")
        self.w_sort = ctk.CTkSegmentedButton(
            z, values=[t["s_wertung"], t["s_name"], t["s_system"],
                       t["s_zeit"]], command=lambda _v: self._wert_zeigen(),
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"],
            font=self._schrift(12))
        self.w_sort.set(t["s_wertung"])
        self.w_sort.pack(side="right")
        self._label(z, t["sortieren"], 12, farbe=F["leise"]).pack(
            side="right", padx=8)
        self.w_info = self._label(s, t["w_sub"], 13, farbe=F["leise"])
        self.w_info.pack(anchor="w", pady=(0, 12))
        self.w_liste = ctk.CTkScrollableFrame(
            s, fg_color=F["karte"], corner_radius=14, border_width=1,
            border_color=F["rand"], scrollbar_button_color=F["rand"],
            scrollbar_button_hover_color=F["auswahl"])
        self.w_liste.pack(fill="both", expand=True)
        self.w_zeilen = []

    # ------------------------------------------------------ Verbinden
    def _neuer_klient(self):
        host, port = NETZ.host_und_port(self.host.get())
        return NETZ.Klient(host, port, self.einst.get("pin", ""))

    def verbinden(self, danach=None):
        k = self._neuer_klient()
        self.status.configure(text="…")

        def arbeit():
            info = k.info()
            systeme = k.systeme()          # braucht die PIN, falls gesetzt
            return info, systeme

        def fertig(erg):
            info, systeme = erg
            self.klient = k
            self.systeme = systeme
            self.mister_build = build_nummer(info.get("build"))
            self.veraltet = self.mister_build < MINDEST_BUILD
            self.neues_zeigen()
            self.status.configure(text="%s  ·  %s" % (self.t["verbunden"],
                                                      k.host),
                                  text_color=F["gruen"])
            self.einst["host"] = self.host.get().strip()
            if info.get("sprache") in TEXTE:
                self.einst["sprache"] = info["sprache"]
            einstellungen_schreiben(self.einst, self.einst_pfad)
            self.lw_systeme, self.cv_alle_spiele = {}, None
            self.lw_nummer += 1
            self.lw_baum.delete(*self.lw_baum.get_children())
            self.cf_zu()
            self.tn_ziele_setzen()
            self._systeme_fuellen()
            self._seite_neu()
            if danach:
                danach()

        def fehler(e):
            self.status.configure(text=self.t["getrennt"],
                                  text_color=F["leise"])
            if isinstance(e, NETZ.PinNoetig):
                self.pin_fragen(lambda: self.verbinden(danach))
            elif isinstance(e, NETZ.Gesperrt):
                self._meldung("showerror", self.t["gesperrt"])
            else:
                self._meldung("showerror", self.t["nicht_erreichbar"] % e)
        self.hintergrund(arbeit, fertig, fehler)

    def pin_fragen(self, weiter):
        from tkinter import simpledialog
        p = simpledialog.askstring(self.t["pin_titel"], self.t["pin_text"],
                                   parent=self.root, show="•")
        if p is None:
            return
        self.einst["pin"] = p.strip()
        einstellungen_schreiben(self.einst, self.einst_pfad)
        if self.klient is not None:
            self.klient.pin = self.einst["pin"]
        weiter()

    def suchen(self):
        self.k_suchen.configure(state="disabled")

        def melden(n, gesamt):
            self._post.put((lambda a: self.status.configure(
                text=self.t["sucht"] % a), (n, gesamt)))

        def fertig(gefunden):
            self.k_suchen.configure(state="normal")
            if not gefunden:
                self.status.configure(text=self.t["getrennt"])
                self._meldung("showinfo", self.t["keiner"])
                return
            adr = gefunden[0][0]
            if len(gefunden) > 1:
                adr = self._eins_waehlen([g[0] for g in gefunden]) or adr
            self.host.set(adr)
            self.verbinden()

        def fehler(e):
            self.k_suchen.configure(state="normal")
            self._fehler_zeigen(e)
        self.hintergrund(lambda: NETZ.suchen(fortschritt=melden), fertig,
                         fehler)

    def _eins_waehlen(self, liste):
        tk = self.tk
        w = tk.Toplevel(self.root)
        w.title(TITEL)
        w.configure(bg=F["bg"])
        w.transient(self.root)
        tk.Label(w, text=self.t["mehrere"], bg=F["bg"], fg=F["text"]).pack(
            padx=12, pady=8)
        lb = tk.Listbox(w, height=min(8, len(liste)), bg=F["feld"],
                        fg=F["text"], selectbackground=F["auswahl"])
        for x in liste:
            lb.insert("end", x)
        lb.selection_set(0)
        lb.pack(padx=12, fill="x")
        erg = [None]

        def ok():
            sel = lb.curselection()
            erg[0] = liste[sel[0]] if sel else None
            w.destroy()
        tk.Button(w, text="OK", command=ok).pack(pady=10)
        w.grab_set()
        self.root.wait_window(w)
        return erg[0]

    def _systeme_fuellen(self):
        cover = [s["name"] for s in self.systeme if s.get("ordner")]
        rom = [s["name"] for s in self.systeme if s.get("ziele")
               and not s.get("nur_cover")]
        rom_da = [s["name"] for s in self.systeme if s.get("ordner")
                  and s.get("ziele") and not s.get("nur_cover")]
        self.cv_sys.configure(values=cover or [""])
        self.rom_sys.configure(values=rom or [""])
        if cover and self.cv_sys.get() not in cover:
            self.cv_sys.set(cover[0])
        if rom and self.rom_sys.get() not in rom:
            # vorne ein System, dessen Ordner es schon gibt
            self.rom_sys.set((rom_da or rom)[0])
        self.rom_system_neu()

    def _sys(self, menue):
        n = menue.get()
        for s in self.systeme:
            if s["name"] == n:
                return s
        return None

    def _bereit(self):
        if self.klient is None:
            self._meldung("showinfo", self.t["erst_verbinden"])
            return False
        if self.lauf is not None and self.lauf.laeuft():
            self._meldung("showinfo", self.t["laeuft_schon"])
            return False
        return True

    def _seite_neu(self):
        self.st_leitung()
        if self.seite in ("karte", "sd", "town"):
            self.ka_suchen()
            return
        if self.seite == "lw":
            self.lw_laden()
            return
        if self.seite == "erfolge":
            self.er_laden()
            return
        if self.seite == "lesen":
            self.le_laden()
            return
        if self.klient is None:
            return
        if self.seite == "mini":
            self.mi_stand_laden()
        elif self.seite == "cover":
            self.cv_stand_laden()
        elif self.seite == "rom":
            self.rom_liste_laden(nur_neues=True)
        elif self.seite == "stat":
            self.stat_laden()
        elif self.seite == "wert":
            self.wert_laden()

    def _waehlen(self, ordner, ziel, typen=None):
        from tkinter import filedialog
        if ordner:
            p = filedialog.askdirectory(parent=self.root)
            if p:
                ziel([p])
        else:
            p = filedialog.askopenfilenames(parent=self.root,
                                            filetypes=typen or [])
            if p:
                ziel(list(p))

    # ------------------------------------------------------ Einrichten
    def ka_suchen(self):
        """Die Laufwerke in einem Faden ansehen - ein muedes Laufwerk soll
        das Fenster nicht anhalten."""
        if self.lauf_art in ("karte", "sd", "sich", "pruefen", "vorher",
                             "mfvorher", "fusion"):
            return
        for i, k in ((self.ka_info, self.ka_k_neu),
                     (self.sd_info, self.sd_k_neu)):
            i.configure(text=self.t["ka_sucht"])
            k.configure(state="disabled")

        def fertig(beide):
            liste, platten = beide
            self.ka_liste = liste
            for wahl, knopf, quellen in (
                    (self.ka_wahl, self.ka_k_neu, liste),
                    (self.sd_wahl, self.sd_k_neu, self.sd_quellen())):
                namen = [self._ka_name(k) for k in quellen]
                knopf.configure(state="normal")
                wahl.configure(values=namen or [""])
                if wahl.get() not in namen or not namen:
                    wahl.set(namen[0] if namen else "")
            self.sd_platten = {"%s  %s" % (w, n): w for w, n in platten}
            keine = self.t["sd_usb_keine"]
            self.sd_usb.configure(values=[keine] + list(self.sd_platten))
            if self.sd_usb.get() not in self.sd_platten:
                self.sd_usb.set(keine)
            self.ka_zeigen()
            self.sd_zeigen()
            self.tn_ziele_setzen()

        def fehler(e):
            fertig(([], []))
            self._fehler_zeigen(e)
        self.hintergrund(lambda: (KARTE.karten(), KARTE.usb_platten()),
                         fertig, fehler)

    @staticmethod
    def _ka_name(k):
        if k.get("netz"):
            return k["name"]
        return "%s  %s  (%s)" % (k["wurzel"], k["name"],
                                 groesse(k["gesamt"]))

    def ka_karte(self, wahl=None):
        for k in self.ka_liste if wahl is None else self.sd_quellen():
            if self._ka_name(k) == (wahl or self.ka_wahl).get():
                return k
        return None

    # ---------------------------------------- Seite "SD-Karte" (1.7)
    def sd_zeigen(self):
        k, t = self.ka_karte(self.sd_wahl), self.t
        netz = k is not None and k.get("netz")
        if k is None:
            txt = t["ka_keine"]
        elif netz:
            txt = t["sd_netz_da" if self.netz_kann() else "sd_netz_alt"] \
                % (k["build"] or "?")
        elif k["stand"] == "da":
            txt = t["sd_da"] % (k["build"] or "?", groesse(k["frei"]))
        else:
            txt = t["sd_nicht"]
        self.sd_info.configure(text=txt)
        if self.lauf is None:
            weg, hin = (self.sd_innen, self.sd_statt) if netz else (
                self.sd_statt, self.sd_innen)
            weg.pack_forget()
            hin.pack(fill="x", padx=2, pady=(0, 2))
        frei = k is not None and self.lauf is None
        mini = "normal" if frei and k["stand"] == "da" else "disabled"
        self.sd_k_start.configure(state=mini)
        self.sd_k_paket.configure(state=mini)
        self.sd_k_pruefen.configure(
            state="normal" if frei and not netz else "disabled")
        for b in (self.si_k_start, self.si_k_zurueck):
            b.configure(state="normal" if frei and (
                not netz or self.netz_kann()) else "disabled")

    def sd_paket(self):
        from tkinter import filedialog
        p = filedialog.askopenfilename(parent=self.root,
                                       filetypes=[("ZIP", "*.zip")])
        if p:
            self.sd_starten(p)

    def sd_starten(self, paket=None):
        k = self.ka_karte(self.sd_wahl)
        if k is None or k.get("netz") or self.lauf is not None:
            return
        self._lauf_starten("sd", KMINI.KartenMini(
            k["wurzel"], bool(self.sd_cover.get()),
            self.sd_platten.get(self.sd_usb.get()), paket))

    def si_ordner(self):
        return self.einst.get("sicherung_ordner") or SICH.standardordner()

    def si_ordner_waehlen(self):
        from tkinter import filedialog
        o = filedialog.askdirectory(parent=self.root)
        if o:
            self.einst["sicherung_ordner"] = os.path.normpath(o)
            einstellungen_schreiben(self.einst, self.einst_pfad)
            self.si_text.configure(text=self.si_ordner())

    def si_sichern(self):
        k = self.ka_karte(self.sd_wahl)
        if k is not None and self.lauf is None:
            self._lauf_starten("sich", SICH.NetzSicherung(
                self.klient, self.si_ordner()) if k.get("netz")
                else SICH.SicherungLauf(k["wurzel"], self.si_ordner()))

    def si_zurueck(self, datei=None, bestaetigt=None):
        k = self.ka_karte(self.sd_wahl)
        if k is None or self.lauf is not None:
            return
        if datei is None:
            from tkinter import filedialog
            datei = filedialog.askopenfilename(
                parent=self.root, initialdir=self.si_ordner(),
                filetypes=[("ZIP", "*.zip")])
        if not datei:
            return
        if bestaetigt is None:
            from tkinter import messagebox
            bestaetigt = messagebox.askyesno(
                TITEL, self.t["sd_z_frage"] % self._ka_name(k))
        if bestaetigt:
            self._lauf_starten("sich", SICH.NetzZurueck(
                self.klient, datei) if k.get("netz")
                else SICH.ZurueckLauf(k["wurzel"], datei))

    def _sd_ende(self, art, st):
        t = self.t
        zurueck = "neu" in st and art == "sich"
        if st.get("phase") == "fehler":
            self._ka_fehler(st)
        elif st.get("phase") == "angehalten":
            self._meldung("showinfo", t[
                "sd_angehalten" if art == "sd" else
                "sd_z_angehalten" if zurueck else "sd_s_angehalten"])
        else:
            if self.taskleiste:
                self.taskleiste.blinken()
            self.root.bell()
            if art == "sd":
                m = st.get("mini") or {}
                txt = t["sd_fertig"] % (st["geladen"], m.get("neu", 0),
                                        st["spiele"], st["mit_cover"])
                if m.get("fehler"):
                    txt += t["sd_fehler"] % m["fehler"]
                if not st["spiele"]:
                    txt += t["sd_leer"]
            elif zurueck:
                txt = t["sd_z_fertig"] % (st["neu"], st["gleich"])
                if st["anders"]:
                    txt += t["sd_z_anders"] % st["anders"]
                if st["dragend"]:
                    txt += t["sd_z_dragend"]
            else:
                txt = t["sd_s_fertig"] % (st["spielstaende"], st["gesamt"],
                                          st["datei"])
            self._meldung("showinfo", txt)
        if art == "sd":
            self.sd_text.configure(text="")
        else:
            self.si_text.configure(text=self.si_ordner())
        self.ka_suchen()

    def ka_zeigen(self):
        k, t = self.ka_karte(), self.t
        if k is None:
            txt = t["ka_keine"]
        elif k["stand"] == "da":
            txt = t["ka_da"] % (k["build"] or "?")
        elif k["stand"] == "halb":
            txt = t["ka_halb"]
        else:
            txt = t["ka_leer"] % groesse(k["frei"])
        self.ka_info.configure(text=txt)
        frei = "normal" if k is not None and k["stand"] != "da" \
            and self.lauf is None else "disabled"
        self.ka_k_start.configure(state=frei)
        self.ka_k_paket.configure(state=frei)

    def ka_pin_frei(self):
        self.ka_pinfeld.configure(
            state="normal" if self.ka_verw.get() else "disabled")

    def ka_paket(self):
        from tkinter import filedialog
        p = filedialog.askopenfilename(parent=self.root,
                                       filetypes=[("ZIP", "*.zip")])
        if p:
            self.ka_starten(p)

    def ka_starten(self, paket=None, bestaetigt=None):
        k = self.ka_karte()
        if k is None:
            return
        if self.lauf is not None:
            self._meldung("showinfo", self.t["laeuft_schon"])
            return
        try:
            einst = KARTE.einstellungen(
                "de" if self.ka_sprache.get() == "Deutsch" else "en",
                KARTE.versatz_pc() if self.ka_zeit.get() else None,
                self.ka_verw.get(), self.ka_pin.get(), self.ka_wert.get(),
                self.ka_assi.get())
        except KARTE.KartenFehler as e:
            self._meldung("showerror", self.t["ka_f_" + e.grund])
            return
        if bestaetigt is None:
            # 1.9: erst nach Spielstaenden sehen und die Sicherung anbieten
            self.ka_vorher(k, paket)
            return
        if not bestaetigt:
            return
        self._lauf_starten("karte", KARTE.KartenLauf(
            k["wurzel"], einst, self.ka_auto.get(), paket))

    def _ka_fehler(self, st):
        g = self.t.get("ka_f_" + (st.get("grund") or ""))
        if g and "%s" in g:
            g = g % st.get("zusatz")
        self._meldung("showerror", g or "%s: %s" % (
            self.t["fehler"], st.get("fehlertext")))

    def _ka_ende(self, st):
        t = self.t
        if st.get("phase") == "fehler":
            self._ka_fehler(st)
        elif st.get("phase") == "angehalten":
            self.ka_text.configure(text="")
            self._meldung("showinfo", t["ka_angehalten"])
        else:
            if self.taskleiste:
                self.taskleiste.blinken()
            self.root.bell()
            txt = t["ka_fertig" if self.ka_auto.get()
                    else "ka_fertig_ohne"] % (st.get("build") or "?")
            if self.ka_sicherung:
                txt += t["vs_fertig"] % self.ka_sicherung
            self._meldung("showinfo", txt)
            if self.ka_verw.get() and self.ka_pin.get().strip():
                # die PIN gleich merken, sonst fragt das Verbinden danach
                self.einst["pin"] = self.ka_pin.get().strip()
                einstellungen_schreiben(self.einst, self.einst_pfad)
        self.ka_sicherung = ""
        self.ka_suchen()

    # --------------------------------------------- neuere Fassungen
    def neues_suchen(self):
        if self.einst.get("neues", True) is False:
            return

        def fertig(d):
            self.neu_pc, self.neu_build = d["pc"], d["build"]
            self.neues_zeigen()
        self.hintergrund(lambda: NEU.fragen(VERSION), fertig,
                         lambda e: None)

    def neues_zeigen(self):
        if self.einst.get("neues", True) is False:
            self.neu_pc, self.neu_build = None, 0
        if self.neu_pc:
            self.k_neu.configure(text=self.t["neu_pc"] % self.neu_pc,
                                 text_color=F["gelb"])
            self.k_neu.pack(side="bottom", fill="x", padx=12)
        else:
            self.k_neu.pack_forget()
        if self.veraltet:
            txt = self.t["veraltet_kurz"]
        elif self.klient is not None and self.mister_build \
                and self.neu_build > self.mister_build:
            txt = self.t["neu_build"] % self.neu_build
        else:
            txt = ""
        self.alt_hinweis.configure(text=txt)

    def neues_ansehen(self):
        if self.neu_pc:
            webbrowser.open(NEU.SEITE % self.neu_pc)

    def neues_schalten(self):
        self.einst["neues"] = bool(self.neu_an.get())
        einstellungen_schreiben(self.einst, self.einst_pfad)
        self.neues_zeigen()
        self.neues_suchen()

    # ------------------------------------------------------ Miniaturen
    def mi_stand_laden(self):
        if self.klient is None:
            return
        k = self.klient

        def fertig(st):
            t = self.t
            if st.get("angefordert"):
                txt = t["mi_wartet"]
            elif not st.get("da"):
                txt = t["mi_kein"]
            elif not st.get("passt"):
                txt = t["mi_passt_nicht"]
            else:
                txt = t["mi_stand"] % (
                    time.strftime("%d.%m.%Y %H:%M",
                                  time.localtime(st["zeit"])),
                    st["miniaturen"], st["cover"],
                    "HDMI" if st.get("hd") else "CRT",
                    t["scharf"] if st.get("scharf") else t["weich"])
            self.mi_stand.configure(text=txt)
            frei = not (self.lauf is not None and self.lauf.laeuft())
            self.mi_k_start.configure(state="normal" if (
                frei and st.get("da") and st.get("passt")
                and not st.get("angefordert")) else "disabled")
            self.mi_k_auftrag.configure(state="normal" if (
                frei and not st.get("angefordert")) else "disabled")
            self.mi_k_komplett.configure(state="normal" if (
                frei and not st.get("angefordert")) else "disabled")
            self.cv_k_alle.configure(state="normal" if frei else "disabled")
            if self._mini_poll:
                self.root.after_cancel(self._mini_poll)
                self._mini_poll = None
            if st.get("angefordert"):
                self._mini_poll = self.root.after(2000, self.mi_stand_laden)
        self.hintergrund(k.miniaturen, fertig)

    def mi_auftrag(self):
        if not self._bereit():
            return
        self.hintergrund(self.klient.auftrag_anfordern,
                         lambda _e: self.mi_stand_laden())

    def mi_start(self):
        if not self._bereit():
            return
        self._lauf_starten("mini", ARB.MiniaturLauf(self.klient))

    def mi_komplett(self):
        """Build 416: Cover am PC holen und gleich die Miniaturen."""
        if not self._bereit():
            return
        self._lauf_starten("komplett", ARB.KomplettLauf(self.klient))

    # ------------------------------------------------------------ Cover
    def cv_system_neu(self):
        """Anderes System: Stand holen, alten Vorschlag verwerfen."""
        self.cv_alle_spiele = None
        self.cf_zu()
        if not self.cv_stand_laden():
            # nicht die Spiele des vorigen Systems stehen lassen
            for x in (self.cv_k_spiele, self.cv_k_mit, self.cv_k_fehlen):
                x.configure(text="–")
            self.cv_k_balken.set(0)
            self.cv_fehlend = []
            self.cv_filtern()
        if self.cover_zeilen:
            self.cover_zeilen = []
            self.cv_baum.delete(*self.cv_baum.get_children())
            self.cv_info.configure(text="")
            self.cv_k_hoch.configure(state="disabled")

    def cv_neu_lesen(self):
        """Der Knopf "Neu einlesen"."""
        if self.cv_stand_laden(True) or self.klient is None:
            return
        if self.cv_art.get() == self.t["cv_alle"]:
            self._cv_alle_laden()
        else:
            self.cv_alle_spiele = None

    def cv_stand_laden(self, neu=False):
        """-> True: Der Stand war gemerkt und steht schon da."""
        def fertig(st):
            t = self.t
            fehlen = st["spiele"] - st["mit"]
            self.cv_k_spiele.configure(text=str(st["spiele"]))
            self.cv_k_mit.configure(text=str(st["mit"]))
            self.cv_k_fehlen.configure(text=str(fehlen))
            self.cv_k_balken.set(st["mit"] / float(st["spiele"])
                                 if st["spiele"] else 1.0)
            self.cv_stand.configure(text="%s/%s/%s" % (st["mit"],
                                                       st["spiele"], fehlen))
            self.cv_k_boxart.configure(
                state="normal" if st.get("boxart") else "disabled")
            self.cv_k_holen.configure(state="normal" if st.get("boxart")
                                      and not (self.lauf is not None
                                               and self.lauf.laeuft())
                                      else "disabled")
            if not self._boxart_poll:
                self.cv_boxinfo.configure(
                    text="" if st.get("boxart") else t["boxart_keins"])
            self.cv_fehlend = list(st.get("fehlend") or [])
            self.cv_filtern()
        return self.me_laden("cover", self.cv_sys, fertig, neu)

    def cv_fehlend_klick(self, e):
        zeile = self.cv_fbaum.identify_row(e.y)
        if not zeile or zeile == "leer":
            return
        if self.cv_fbaum.identify_column(e.x) != "#3":
            return
        # wer schon ein Cover hat: ansehen und tauschen (1.9)
        if self.cv_fbaum.set(zeile, "tun") == self.t["cv_ansehen"]:
            self.cv_fenster(int(zeile))
            return
        from tkinter import filedialog
        p = filedialog.askopenfilename(parent=self.root, filetypes=[
            ("Bilder", "*.png *.jpg *.jpeg")])
        if p:
            self.cv_einzeln(int(zeile), p)

    def cv_doppelt(self, e):
        zeile = self.cv_fbaum.identify_row(e.y)
        if zeile and zeile != "leer" \
                and self.cv_fbaum.identify_column(e.x) != "#3":
            self.cv_fenster(int(zeile))

    def cv_fehlend_drop(self, pfade, e):
        try:
            y = int(e.y_root) - self.cv_fbaum.winfo_rooty()
        except (TypeError, ValueError, AttributeError):
            return
        zeile = self.cv_fbaum.identify_row(y)
        bilder = [p for p in pfade if os.path.splitext(p)[1].lower()
                  in ARB.BILD_ENDUNGEN]
        if zeile and zeile != "leer" and bilder:
            self.cv_einzeln(int(zeile), bilder[0])

    def cv_einzeln(self, i, datei):
        """Ein Bild fuer das i-te Spiel ohne Cover hochladen."""
        s = self._sys(self.cv_sys)
        if s is None or not self._bereit() or not (
                0 <= i < len(self.cv_liste)):
            return
        spiel = self.cv_liste[i]
        k = self.klient

        def arbeit():
            if os.path.getsize(datei) > ARB.COVER_MAX:
                raise NETZ.Fehler(self.t["nur_bild"])
            with open(datei, "rb") as f:
                daten = f.read()
            if not ARB.ist_bild(daten):
                raise NETZ.Fehler(self.t["nur_bild"])
            return k.cover_hochladen(s["key"], spiel["pfad"], daten)

        def fertig(_e):
            self.letzte_meldung = self.t["cv_einzeln_ok"] % (
                spiel.get("anzeige") or spiel["name"])
            self.cv_meld.configure(text="")
            self.cv_text.configure(text=self.letzte_meldung)
            self.merker.cover_da(self.me_host(k), s["key"], spiel["name"])
            self.cv_stand_laden()
            self.minis_nach(k, s["key"], [spiel["name"]],
                            lambda x, ok=self.letzte_meldung:
                            self.cv_text.configure(text=ok + " " + x))
        self.hintergrund(arbeit, fertig, lambda e: self.me_fehler(
            e, self.cv_neu_lesen))

    def cv_pfade(self, pfade):
        s = self._sys(self.cv_sys)
        if s is None or self.klient is None:
            self._bereit()
            return
        k = self.klient
        bilder, _ = ARB.dateien_sammeln(pfade, ARB.BILD_ENDUNGEN)

        def fertig(zeilen):
            self.cover_zeilen = zeilen
            self._cv_zeigen()
        self.hintergrund(lambda: ARB.cover_vorschlag(
            k, s["key"], [b for b, _u in bilder]), fertig)

    def _cv_zeigen(self):
        t = self.t
        b = self.cv_baum
        b.delete(*b.get_children())
        n = {"genau": 0, "aehnlich": 0, None: 0, "doppelt": 0}
        for i, z in enumerate(self.cover_zeilen):
            z.setdefault("an", bool(z.get("pfad")))
            art = z.get("art") if z.get("art") in n else None
            n[art] += 1
            b.insert("", "end", iid=str(i), values=(
                "✓" if z["an"] else "", z["name"], z.get("spiel") or "–",
                t.get(z.get("art") or "kein_treffer", z.get("art"))),
                tags=(art or "keiner",) if art != "doppelt" else ("leise",))
        self.cv_info.configure(text=t["cv_vorschlag"] % (
            len(self.cover_zeilen), n["genau"], n["aehnlich"],
            n[None] + n["doppelt"]))
        self.cv_k_hoch.configure(state="normal" if any(
            z["an"] for z in self.cover_zeilen) else "disabled")

    def cv_klick(self, e):
        zeile = self.cv_baum.identify_row(e.y)
        if not zeile:
            return
        z = self.cover_zeilen[int(zeile)]
        if z.get("pfad"):
            z["an"] = not z["an"]
            self.cv_baum.set(zeile, "an", "✓" if z["an"] else "")
            self.cv_k_hoch.configure(state="normal" if any(
                x["an"] for x in self.cover_zeilen) else "disabled")

    def cv_hoch(self):
        s = self._sys(self.cv_sys)
        if s is None or not self._bereit():
            return
        liste = [(z["datei"], z["pfad"]) for z in self.cover_zeilen
                 if z.get("an") and z.get("pfad")]
        if liste:
            self._lauf_starten("cover", ARB.CoverLauf(
                self.klient, s["key"], liste, self.mister_build))

    def cv_holen(self, alle=False):
        """2.9: fehlende Cover am PC holen, samt Miniaturen."""
        s = self._sys(self.cv_sys)
        if (s is None and not alle) or not self._bereit():
            return
        self._lauf_starten("holen", ARB.CoverHolen(
            self.klient, self.mister_build, None if alle else s["key"]))

    def cv_boxart(self):
        s = self._sys(self.cv_sys)
        if s is None or not self._bereit():
            return
        k = self.klient
        self._boxart_vor = (s["key"], [x["name"] for x in self.cv_fehlend])
        self.me_vergessen("cover", s["key"])
        self.hintergrund(lambda: k.boxart_laden(s["key"]),
                         lambda _e: self._boxart_takt())

    def _boxart_takt(self):
        k = self.klient
        self._boxart_poll = None

        def fertig(st):
            if st.get("laeuft"):
                zeile = (st.get("zeilen") or [""])[-1]
                self.cv_boxinfo.configure(text="%s %s" % (
                    self.t["boxart_laeuft"], zeile[:60]))
                self.cv_k_boxart.configure(state="disabled")
                self._boxart_poll = self.root.after(2000, self._boxart_takt)
            else:
                self.cv_boxinfo.configure(text=self.t["boxart_fertig"])
                self.me_vergessen("cover")
                self.cv_stand_laden()
                self._boxart_minis(k)
        self.hintergrund(k.boxart_stand, fertig)

    def _boxart_minis(self, k):
        """Was der MiSTer eben selbst an Covern geladen hat: gleich die
        Miniaturen dazu (2.8)."""
        vorher, self._boxart_vor = self._boxart_vor, None
        if vorher is None:
            return
        sk, fehlten = vorher

        def arbeit():
            noch = {x["name"] for x in k.cover_stand(sk)["fehlend"]}
            return [n for n in fehlten if n not in noch]

        def fertig(namen):
            self.minis_nach(k, sk, namen, lambda x: self.cv_boxinfo.configure(
                text=self.t["boxart_fertig"] + " " + x))
        if self.mister_build >= ARB.NeuMiniLauf.AB_BUILD:
            self.hintergrund(arbeit, fertig, lambda _e: None)

    def minis_nach(self, k, sk, namen, sagen):
        """2.8: zu eben geaenderten Covern gleich die Miniaturen rechnen.
        sagen(Text) schreibt den Stand dorthin, wo das Cover getauscht
        wurde. Geht es nicht, rechnet sie der MiSTer beim Ansehen selbst,
        das braucht keine Fehlermeldung."""
        if not namen or self.mister_build < ARB.NeuMiniLauf.AB_BUILD:
            return None
        lauf = ARB.NeuMiniLauf(k, self.mister_build, [(sk, namen)])
        lauf.starten()

        def blick():
            laeuft, st = lauf.laeuft(), lauf.stand()
            if laeuft:
                text = self.t["mn_lauf"] % (st["cover"], st["cover_gesamt"])
            elif st["phase"] == "fertig" and st["neu"]:
                text = self.t["mn_fertig"] % st["neu"]
            else:
                text = ""
            try:
                sagen(text)
            except self.tk.TclError:
                pass                 # das Fenster ist schon zu
            if laeuft:
                self.root.after(150, blick)
        blick()
        return lauf

    # ------------------------------------------------------------- ROMs
    def rom_system_neu(self):
        s = self._sys(self.rom_sys)
        if s is None:
            return
        ziele = s.get("ziele") or []
        self.rom_ziel.configure(values=ziele or [""])
        self.rom_ziel.set(ziele[0] if ziele else "")
        if self.rom_liste:
            self.rom_liste = []
            self.rom_info.configure(text="")
            self.rom_k_hoch.configure(state="disabled")
        if not self.rom_liste_laden():
            self.rom_spiele = []             # nicht die des vorigen Systems
            self._rom_zeigen()

    def rom_liste_laden(self, neu=False, nur_neues=False):
        """Die ROMs des gewaehlten Systems: gemerkt oder vom MiSTer."""
        def fertig(spiele):
            self.rom_spiele = spiele
            self._rom_zeigen()
        return self.me_laden("rom", self.rom_sys, fertig, neu,
                             nur_neues=nur_neues)

    def _rom_zeigen(self):
        if not hasattr(self, "rom_baum"):
            return
        q = self.rom_suche.get().strip().lower()
        liste = [x for x in self.rom_spiele if not q or q in (
            x.get("anzeige") or "").lower() or q in x["datei"].lower()
            or q in (x.get("ordner") or "").lower()]
        self.rom_gezeigt = liste
        b = self.rom_baum
        b.delete(*b.get_children())
        for i, x in enumerate(liste[:5000]):
            b.insert("", "end", iid=str(i), values=(
                x.get("anzeige") or x["name"], x.get("ordner") or "",
                groesse(x.get("groesse") or 0)))
        if not self.rom_spiele:
            b.insert("", "end", iid="leer", values=(
                self.t["me_liest" if self.me_liest("rom", self.rom_sys)
                       else "keine_roms"], "", ""),
                     tags=("leise",))
        n = len(self.rom_spiele)
        self.rom_titel.configure(text=self.t["im_system"] % (
            n if len(liste) == n else "%d / %d" % (len(liste), n)))

    def _rom_gewaehlt(self):
        sel = self.rom_baum.selection()
        if not sel or sel[0] == "leer":
            return None
        return self.rom_gezeigt[int(sel[0])]

    def rom_starten(self):
        s = self._sys(self.rom_sys)
        x = self._rom_gewaehlt()
        if s is None or x is None or self.klient is None:
            return
        if x["datei"].lower().endswith(".zip"):
            self.rom_hinweis.configure(text=self.t["zip_am_tv"])
            return
        k = self.klient

        def fertig(_e):
            self.letzte_meldung = self.t["startet"] % (x.get("anzeige")
                                                       or x["name"])
            self.rom_hinweis.configure(text=self.letzte_meldung)
        self.hintergrund(lambda: k.starten(s["key"], x["pfad"]), fertig,
                         self._rom_fehler)

    def _rom_fehler(self, e):
        self.me_fehler(e, lambda: self.rom_liste_laden(True))

    def rom_loeschen(self, bestaetigt=None):
        """In den Papierkorb des Laufwerks (wiederherstellbar ueber die
        Verwaltung im Browser) - mit Rueckfrage."""
        s = self._sys(self.rom_sys)
        x = self._rom_gewaehlt()
        if s is None or x is None or not self._bereit():
            return
        if bestaetigt is None:
            from tkinter import messagebox
            bestaetigt = messagebox.askyesno(
                TITEL, self.t["frage_loeschen"] % x["datei"])
        if not bestaetigt:
            return
        k = self.klient

        def fertig(_e):
            self.letzte_meldung = self.t["geloescht"] % x["datei"]
            self.rom_hinweis.configure(text=self.letzte_meldung)
            self.merker.spiel_weg(self.me_host(k), s["key"], x["pfad"],
                                  x["name"])
            self.rom_liste_laden()
        self.hintergrund(lambda: k.loeschen(s["key"], x["pfad"]), fertig,
                         self._rom_fehler)

    def rom_pfade(self, pfade):
        s = self._sys(self.rom_sys)
        if s is None:
            self._bereit()
            return
        # die Liste kommt vom MiSTer (mit .zip) - genau das nimmt er an
        endungen = set(e.lower() for e in s.get("endungen") or [])
        self.rom_liste, uebrig = ARB.dateien_sammeln(pfade, endungen)
        summe = sum(os.path.getsize(d) for d, _u in self.rom_liste
                    if os.path.exists(d))
        self.rom_info.configure(text=self.t["rom_auswahl"] % (
            len(self.rom_liste), groesse(summe), uebrig))
        self.rom_k_hoch.configure(
            state="normal" if self.rom_liste else "disabled")

    def rom_hoch(self):
        s = self._sys(self.rom_sys)
        if s is None or not self.rom_liste or not self._bereit():
            return
        self._lauf_starten("rom", ARB.RomLauf(
            self.klient, s["key"], self.rom_ziel.get(),
            self.rom_unter.get().strip(), self.rom_liste,
            ersetzen=bool(self.rom_ersetzen.get())))

    # --------------------------------------------------------- Statistik
    def stat_laden(self):
        if self.klient is None:
            return

        def fertig(s):
            t = self.t
            self.statistik = s
            werte = {"st_zeit": dauer(s["gesamt_sekunden"]),
                     "st_starts": "{:,}".format(s["gesamt_starts"]).replace(
                         ",", "."),
                     "st_spiele": str(s["spiele"]),
                     "st_systeme": str(s["systeme"])}
            for k, v in werte.items():
                self.st_kacheln[k].configure(text=v)
            self.st_kopf.configure(text=" · ".join(
                "%s: %s" % (t[k], werte[k]) for k in (
                    "st_zeit", "st_starts", "st_spiele", "st_systeme")))
            self._stat_zeichnen()
        self.hintergrund(self.klient.statistik, fertig)

    def _stat_zeichnen(self):
        s = self.statistik
        if not s:
            return
        t = self.t
        cv = self.st_flaechen["st_tage"]
        cv.delete("all")
        w, h = max(cv.winfo_width(), 200), max(cv.winfo_height(), 100)
        tage = s.get("tage") or []
        hoch = max([x["sekunden"] for x in tage] + [1])
        n = max(1, len(tage))
        spalte = w / float(n)
        for i, x in enumerate(tage):
            hh = int((h - 24) * x["sekunden"] / hoch) if x["sekunden"] \
                else 2
            x0 = int(i * spalte + 2)
            x1 = int((i + 1) * spalte - 2)
            cv.create_rectangle(x0, h - 22 - hh, x1, h - 22,
                                fill=F["tuerkis"] if x["sekunden"]
                                else F["rand"], width=0)
        gespielt = [x for x in tage if x["sekunden"]]
        cv.create_text(0, h - 8, anchor="w", fill=F["leise"],
                       font=(SCHRIFT, 9), text=t["st_tage_info"] % (
                           len(gespielt), dauer(sum(x["sekunden"]
                                                    for x in tage))))
        for key, liste, wert, text in (
                ("st_top_zeit", s.get("top_zeit") or [],
                 lambda x: x["sekunden"], lambda x: dauer(x["sekunden"])),
                ("st_top_starts", s.get("top_starts") or [],
                 lambda x: x["starts"], lambda x: str(x["starts"])),
                ("st_je_system", s.get("je_system") or [],
                 lambda x: x["sekunden"], lambda x: dauer(x["sekunden"]))):
            self._balken_liste(self.st_flaechen[key], liste, wert, text)

    def _balken_liste(self, cv, liste, wert, text):
        cv.delete("all")
        w = max(cv.winfo_width(), 260)
        if not liste:
            cv.create_text(0, 14, anchor="w", fill=F["dunkel"],
                           font=(SCHRIFT, 10), text=self.t["st_leer"])
            return
        hoch = max([wert(x) for x in liste] + [1])
        name_w = int(w * 0.38)
        zahl_w = 78
        bw = max(20, w - name_w - zahl_w - 12)
        for i, x in enumerate(liste[:10]):
            y = 12 + i * 24
            name = x.get("name") or x.get("system") or "?"
            if len(name) > 26:
                name = name[:25] + "…"
            cv.create_text(0, y, anchor="w", fill=F["text"],
                           font=(SCHRIFT, 10), text=name)
            cv.create_rectangle(name_w, y - 4, name_w + bw, y + 4,
                                fill=F["rand"], width=0)
            cv.create_rectangle(name_w, y - 4,
                                name_w + max(3, int(bw * wert(x) / hoch)),
                                y + 4, fill=F["akzent"], width=0)
            cv.create_text(w, y, anchor="e", fill=F["leise"],
                           font=(SCHRIFT, 10), text=text(x))
        cv.configure(height=max(150, 24 + len(liste[:10]) * 24))

    # -------------------------------------------------------- Bewertungen
    def wert_laden(self):
        if self.klient is None:
            return

        def fertig(w):
            self.wertungen = w
            # neu geladen: auch die Cover neu (eins kann neu sein)
            self.w_cover = {}
            self._wert_zeigen()
        self.hintergrund(self.klient.bewertungen, fertig)

    def _wert_art(self):
        t = self.t
        return {t["s_name"]: "name", t["s_system"]: "system",
                t["s_zeit"]: "zeit"}.get(self.w_sort.get(), "wertung")

    def _wert_zeigen(self):
        ctk, tk, t = self.ctk, self.tk, self.t
        for z in self.w_zeilen:
            z.destroy()
        self.w_zeilen = []
        self.w_bildfelder = {}
        w = self.wertungen
        if not w:
            return
        if not w.get("an"):
            self.w_info.configure(text=t["w_aus"])
            return
        liste = wertungen_sortiert(w.get("liste") or [], self._wert_art())
        self.w_info.configure(text=(t["w_anzahl"] % len(liste)) + "  ·  "
                              + t["w_sub"] if liste else t["w_leer"])
        fehlt = []
        for e in liste[:500]:
            z = ctk.CTkFrame(self.w_liste, fg_color="transparent")
            z.pack(fill="x", padx=6, pady=4)
            # Build 394 (Nutzer: "eine miniatur vom cover wäre dort noch
            # schön"): das Cover klein vorne - nachgeladen
            schl = (e.get("syskey") or "", e.get("label") or "")
            feld = ctk.CTkLabel(z, text="", width=MINI_B, height=MINI_H,
                                fg_color=F["feld"], corner_radius=6)
            feld.pack(side="left", padx=(0, 8))
            self.w_bildfelder.setdefault(schl, []).append(feld)
            if schl in self.w_cover:
                self._wert_bild_setzen(feld, self.w_cover[schl])
            elif schl[0] and schl[1] and schl not in fehlt:
                fehlt.append(schl)
            farbe, schrift = kasten_farbe(e)
            cv = tk.Canvas(z, width=74, height=64, bg=F["karte"],
                           highlightthickness=0)
            cv.create_rectangle(2, 2, 72, 62, fill=farbe, width=0)
            cv.create_text(37, 28 if e.get("stempel") else 32,
                           text=str(e["spass"]), fill=schrift,
                           font=(SCHRIFT, 20, "bold"))
            if e.get("stempel"):
                kurz = e["stempel"].replace("DRAGEND-", "").replace(
                    "DRAGEND ", "")[:10]
                cv.create_text(37, 49, text=kurz, fill=schrift,
                               font=(SCHRIFT, 7, "bold"))
            cv.pack(side="left")
            mitte = ctk.CTkFrame(z, fg_color="transparent")
            mitte.pack(side="left", fill="x", expand=True, padx=12)
            self._label(mitte, e["anzeige"], 14, True).pack(anchor="w")
            teile = [e["system"]]
            if e.get("sekunden"):
                teile.append(t["w_gespielt"] % dauer(e["sekunden"]))
            for k in ("fazit", "schwierigkeit", "spieler"):
                if e.get(k):
                    teile.append(e[k])
            self._label(mitte, "  ·  ".join(teile), 12,
                        farbe=F["leise"]).pack(anchor="w")
            werte = "\n".join("%s %d %%" % (n, v) for n, v in e["werte"])
            if e.get("zweit") is not None:
                werte += ("\n" if werte else "") + "%s %d %%" % (
                    (w.get("titel") or {}).get("zweit", "2."), e["zweit"])
            self._label(z, werte, 12, farbe="#c8c1ee",
                        justify="right").pack(side="right", padx=8)
            self.w_zeilen.append(z)
        self._wert_cover_laden(fehlt)

    def _wert_bild_setzen(self, feld, bild):
        try:
            if bild is None:
                feld.configure(fg_color=F["feld"])
            else:
                feld.configure(image=bild, fg_color="transparent")
        except Exception:                                # noqa: BLE001
            pass                                         # Zeile schon weg

    def _wert_cover_laden(self, schluessel):
        """Die fehlenden Cover nacheinander holen - ein Faden, der sich
        die naechsten aus w_offen nimmt; Ergebnis je Bild gleich zeigen."""
        k = self.klient
        if k is None:
            return
        with self.w_sperre:
            for x in schluessel:
                if x not in self.w_offen:
                    self.w_offen.append(x)
            if self.w_lader or not self.w_offen:
                return
            self.w_lader = True

        def naechster():
            with self.w_sperre:
                if not self.w_offen:
                    self.w_lader = False
                    return None
                return self.w_offen.pop(0)

        def lauf():
            while True:
                schl = naechster()
                if schl is None:
                    return
                try:
                    roh = k.cover_bild(schl[0], schl[1])
                except NETZ.Veraltet:
                    with self.w_sperre:
                        self.w_offen = []
                        self.w_lader = False
                    return
                except Exception:                        # noqa: BLE001
                    roh = None
                self._post.put((self._wert_cover_da,
                                (schl, miniatur_bild(roh))))
        threading.Thread(target=lauf, daemon=True).start()

    def _wert_cover_da(self, arg):
        schl, pil = arg
        bild = None
        if pil is not None:
            bild = self.ctk.CTkImage(pil, size=pil.size)
        self.w_cover[schl] = bild
        for feld in self.w_bildfelder.get(schl, []):
            self._wert_bild_setzen(feld, bild)

    # ------------------------------------------------------------ Laeufe
    def _teile(self, art):
        # Sicherung vor dem Einrichten, Mr. Fusion
        if art in ("vorher", "mfvorher", "fusion"):
            art = "karte"
        elif art == "pruefen":
            art = "sd"
        return {"karte": (self.ka_balken, self.ka_text, self.ka_meld,
                          self.ka_k_stopp),
                "sd": (self.sd_balken, self.sd_text, self.sd_meld,
                       self.sd_k_stopp),
                "sich": (self.si_balken, self.si_text, self.si_meld,
                         self.si_k_stopp),
                "mini": (self.mi_balken, self.mi_text, self.mi_meld,
                         self.mi_k_stopp),
                "komplett": (self.mi_balken, self.mi_text, self.mi_meld,
                             self.mi_k_stopp),
                "cover": (self.cv_balken, self.cv_text, self.cv_meld,
                          self.cv_k_stopp),
                "holen": (self.cv_balken, self.cv_text, self.cv_meld,
                          self.cv_k_stopp),
                "rom": (self.rom_balken, self.rom_text, self.rom_meld,
                        self.rom_k_stopp)}[art]

    def _me_lauf(self, art, lauf):
        """Was dieser Lauf aendert, neu lesen. Vor dem Start und danach:
        Dazwischen kann das Programm zugehen."""
        if art == "rom":
            self.me_vergessen(None, lauf.sk, lauf.klient)
        elif art in ("cover", "holen"):      # holen: sk None heisst alle
            self.me_vergessen("cover", lauf.sk, lauf.klient)
        elif art == "komplett":
            self.me_vergessen("cover", None, lauf.klient)
        elif art == "sd":
            # Cover auf einer Karte: Welcher MiSTer sie bekommt, weiss
            # niemand
            self.merker.vergessen(None, "cover")
        elif art in ("karte", "fusion"):
            self.merker.vergessen()

    def _lauf_starten(self, art, lauf):
        self._me_lauf(art, lauf)
        self.lauf, self.lauf_art = lauf, art
        for k in (self.mi_k_start, self.mi_k_auftrag, self.cv_k_hoch,
                  self.cv_k_holen, self.cv_k_alle,
                  self.rom_k_hoch, self.mi_k_komplett, self.ka_k_start,
                  self.ka_k_paket, self.sd_k_start, self.sd_k_paket,
                  self.si_k_start, self.si_k_zurueck, self.sd_k_pruefen):
            k.configure(state="disabled")
        self._teile(art)[3].configure(state="normal")
        self._teile(art)[2].configure(text="")
        if self.taskleiste is None:
            try:
                self.root.update_idletasks()
                hwnd = int(self.root.wm_frame(), 16) \
                    if sys.platform == "win32" else 0
            except (ValueError, self.tk.TclError):
                hwnd = 0
            self.taskleiste = Taskleiste(hwnd)
        lauf.starten()

    def anhalten(self):
        if self.lauf is not None:
            self.lauf.anhalten()

    def _takt(self):
        try:
            self._takt_inhalt()
        finally:
            self.root.after(self.TAKT_MS, self._takt)

    def _takt_inhalt(self):
        if self.lauf is None:
            return
        st = self.lauf.stand()
        balken, text, meld, stopp = self._teile(self.lauf_art)
        txt, n, gesamt = fortschritt_text(self.lauf_art, st, self.t)
        anteil = (n / float(gesamt)) if gesamt else 1.0
        balken.set(min(1.0, anteil))
        text.configure(text=txt)
        meld.configure(text="\n".join(st.get("meldungen") or []))
        if self.lauf.laeuft():
            self.root.title("%d %% – %s" % (int(100 * anteil), TITEL))
            if self._mf_schreibt():
                stopp.configure(state="disabled")
            if self.taskleiste:
                self.taskleiste.wert(n, gesamt)
            return
        # vorbei
        art, lauf = self.lauf_art, self.lauf
        self.lauf = self.lauf_art = None
        stopp.configure(state="disabled")
        self.root.title(TITEL)
        if self.taskleiste:
            self.taskleiste.aus()
        self._lauf_ende(art, st, lauf)

    def _lauf_ende(self, art, st, lauf=None):
        t = self.t
        self._me_lauf(art, lauf)
        if art in ("karte", "sd", "sich", "pruefen", "vorher", "mfvorher",
                   "fusion"):
            if art == "mfvorher":
                self._mfvorher_ende(st)
                if self.lauf is not None:
                    return               # jetzt wird geschrieben
            elif art == "fusion":
                self._mf_ende(st)
            elif art == "vorher":
                self._vorher_ende(st)
                if self.lauf is not None:
                    return               # jetzt wird eingerichtet
            elif art == "pruefen":
                self._pr_ende(lauf, st)
            elif art == "karte":
                self._ka_ende(st)
            else:
                self._sd_ende(art, st)
            # was waehrend des Laufs gesperrt war, wieder frei
            if self.klient is None:
                self.mi_k_auftrag.configure(state="normal")
                self.mi_k_komplett.configure(state="normal")
            self.mi_stand_laden()
            self._cv_zeigen()
            self.rom_k_hoch.configure(
                state="normal" if self.rom_liste else "disabled")
            return
        self.ka_zeigen()
        if st.get("phase") == "pin":
            self.pin_fragen(lambda: None)
        elif st.get("phase") == "fehler":
            self._meldung("showerror", "%s: %s" % (t["fehler"],
                                                   st.get("fehlertext")))
        else:
            if art == "komplett":
                m = st.get("mini") or {}
                if st.get("phase") == "angehalten":
                    msg = t["ko_angehalten"] % (st.get("geladen", 0),
                                                m.get("neu", 0))
                else:
                    msg = t["ko_fertig"] % (
                        st.get("geladen", 0), st.get("nicht_gefunden", 0),
                        "%.1f" % (st.get("gespart", 0) / 1048576.0),
                        m.get("neu", 0))
            elif art == "holen":
                msg = self._ch_text(st)
            elif art == "mini":
                if not (st.get("neu") or st.get("da") or st.get("fehler")) \
                        and st.get("phase") == "fertig":
                    msg = t["mi_nichts"]
                else:
                    msg = (t["mi_angehalten"] if st.get("phase") ==
                           "angehalten" else t["mi_fertig"]) % st.get("neu")
            else:
                m = st.pop("mini", None) or {}
                msg = fortschritt_text(art, st, t)[0]
                if m.get("neu"):
                    msg += "\n" + t["mn_fertig"] % m["neu"]
            if self.taskleiste:
                self.taskleiste.blinken()
            self.root.bell()
            self._meldung("showinfo", msg)
        if art in ("cover", "holen"):
            # die hochgeladenen nicht noch einmal anbieten
            for z in self.cover_zeilen if art == "cover" else ():
                z["an"] = False
            self.cv_stand_laden()
            self._cv_zeigen()
        elif art == "rom":
            self.rom_k_hoch.configure(
                state="normal" if self.rom_liste else "disabled")
            self.rom_liste_laden()
        self.mi_stand_laden()

    def _ch_text(self, st):
        t, n = self.t, st.get("geladen", 0)
        neu = (st.get("mini") or {}).get("neu", 0)
        if st.get("phase") == "angehalten":
            msg = t["ch_angehalten"] % n
        elif not st.get("gesamt"):
            return t["ch_nichts"]
        else:
            msg = t["ch_fertig"] % (n, st.get("nicht_gefunden", 0))
        if neu:
            msg += "\n" + t["mn_fertig"] % neu
        if n and (st.get("spaeter") or st.get("phase") == "angehalten"):
            msg += "\n" + t["ch_spaeter"]
        return msg

    def schliessen(self):
        if self._mf_schreibt():
            self._meldung("showinfo", self.t["mf_zu"])
            return
        if self.lauf is not None and self.lauf.laeuft():
            from tkinter import messagebox
            a = messagebox.askyesno(self.t["zu_titel"], self.t["zu_frage"])
            if a:
                self.root.iconify()
                return
            self.lauf.anhalten()
            self.lauf.warten(10)
        self.root.destroy()


def fenster_bauen():
    """Das Hauptfenster: CustomTkinter, wenn moeglich mit Ziehen und
    Ablegen (tkinterdnd2). Rueckgabe (fenster, dnd)."""
    import customtkinter as ctk
    try:
        from tkinterdnd2 import TkinterDnD
    except Exception:                                    # noqa: BLE001
        TkinterDnD = None
    if TkinterDnD is not None:
        class Fenster(ctk.CTk, TkinterDnD.DnDWrapper):
            def __init__(self, *a, **k):
                ctk.CTk.__init__(self, *a, **k)
                self.dnd_ok = False
                try:
                    self.TkdndVersion = TkinterDnD._require(self)
                    self.dnd_ok = True
                except Exception:                        # noqa: BLE001
                    pass
        root = Fenster()
        return root, root.dnd_ok
    return ctk.CTk(), False


def windows_kennung():
    """Unter Windows eine eigene App-Kennung: dann zeigt die Taskleiste
    das Dragend-Symbol und gruppiert das Fenster nicht unter Python."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "Dragend.DragendPC")
        return True
    except Exception:                                    # noqa: BLE001
        return False


def main():
    multiprocessing.freeze_support()
    if sys.argv[1:2] == [MISTER.KENNWORT]:
        # die EXE startet sich selbst als Prozess fuer Dragend
        MISTER.main(sys.argv[2:])
    if sys.argv[1:2] == [FUSION.KENNWORT]:
        # mit Administratorrechten gestartet: nur die Karte beschreiben
        FUSION.schreiber(sys.argv[2:])
        return
    if sys.argv[1:2] == [TOWN.KENNWORT]:
        # ebenso das Town-Fenster
        TOWN.FENSTER.main(sys.argv[2:])
        return
    windows_kennung()
    LINUX.browser()
    root, dnd = fenster_bauen()
    LINUX.mausrad(root)
    App(root, dnd=dnd)
    root.mainloop()


if __name__ == "__main__":
    main()
