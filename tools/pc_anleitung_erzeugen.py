#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drei Anleitungen, deutsch und englisch, aus einer Quelle: "Dragend mit
dem PC einrichten", "OBS einrichten" und die Kurzanleitung auf zwei Seiten
(Build 493).

Die erste ist seit Build 480 die eine Anleitung fuer den Anfang. Sie
ersetzt die Kurzanleitung, die Einsteiger-Anleitung und "Installation &
Update". Beide Sprachen stehen hier nebeneinander: (deutsch, englisch). Die
HTML-Dateien in docs/ sind erzeugt, wer dort aendert, verliert es wieder.

    python3 tools/pc_anleitung_erzeugen.py          schreibt die sechs HTML
    python3 tools/pc_anleitung_erzeugen.py --pruefen   nur vergleichen

Die Bilder des PC-Programms macht tools/bilder_pc.py. Die PDFs: siehe
docs/PDF_ERZEUGEN.md.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, "docs")
# (Anleitung, Sprache): (Quelle, PDF)
DATEIEN = {
    ("pc", "de"): ("dragend_mit_dem_pc_source.html",
                   "Dragend_mit_dem_PC.pdf"),
    ("pc", "en"): ("dragend_with_the_pc_source_en.html",
                   "Dragend_with_the_PC_EN.pdf"),
    ("obs", "de"): ("obs_source.html", "Dragend_OBS_Einrichtung_DE.pdf"),
    ("obs", "en"): ("obs_source_en.html", "Dragend_OBS_Setup_EN.pdf"),
    ("kurz", "de"): ("kurzanleitung_source.html",
                     "Dragend_Kurzanleitung.pdf"),
    ("kurz", "en"): ("quick_guide_source_en.html",
                     "Dragend_Quick_Guide_EN.pdf")}
GH = "github.com/dragrem2k-coder/mister-frontend"


def _lies(*teile):
    with open(os.path.join(REPO, *teile), encoding="utf-8") as f:
        return f.read()


VERSION = _lies("VERSION").strip()
PC = re.search(r'^VERSION = "([\d.]+)"',
               _lies("pc_tools", "dragend_pc.py"), re.M).group(1)
PC_LINK = "https://%s/releases/tag/pc-v%s" % (GH, PC)
SKRIPT = ("https://%s/releases/download/installer/Frontend_Install.sh" % GH)

STIL = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #101218; }
body { font-family: Arial, Helvetica, "Segoe UI", sans-serif; color: #fff;
  font-size: 14.6px; line-height: 1.5;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden;
  background: #101218; page-break-after: always; }
.page:last-child { page-break-after: auto; }
.kopf { position: absolute; left: 16mm; right: 16mm; top: 12mm; height: 15mm;
  display: flex; align-items: center; gap: 5mm;
  border-bottom: 1px solid #2b3145; }
.nr { width: 9mm; height: 9mm; border-radius: 50%; background: #7a4dff;
  display: flex; align-items: center; justify-content: center;
  font-weight: bold; font-size: 14px; flex-shrink: 0; }
.kopf h1 { font-size: 24px; flex: 1; }
.kopf img { height: 13mm; }
.logo, .kopf img { mix-blend-mode: screen; }
.inhalt { position: absolute; left: 16mm; right: 16mm; top: 33mm;
  bottom: 18mm; }
.fuss { position: absolute; left: 16mm; right: 16mm; bottom: 9mm;
  display: flex; justify-content: space-between; font-size: 9.5px;
  color: #8c92a0; border-top: 1px solid #262b3a; padding-top: 2.5mm; }
h2 { color: #22d3ee; font-size: 16px; margin: 6mm 0 2.2mm; }
.inhalt > h2:first-child { margin-top: 0; }
p { color: #d5d9e2; margin-bottom: 2.6mm; }
b { color: #fff; }
i { font-style: normal; color: #b9a5ff; }
code { font-family: Consolas, "Courier New", monospace; font-size: 13px;
  background: #1c2130; border-radius: 3px; padding: 0.3mm 1.2mm;
  color: #ffd98a; }
a { color: #22d3ee; text-decoration: none; }
.bild { display: block; margin: 1mm auto 4.5mm; border-radius: 7px;
  border: 1px solid #3a4258; }
.paar { display: flex; gap: 5mm; align-items: flex-start; }
.paar .bild { margin: 1mm 0 4.5mm; }
ol { list-style: none; }
ol li { display: flex; gap: 4mm; margin-bottom: 2.8mm; color: #d5d9e2; }
ol li > span { width: 6.4mm; height: 6.4mm; border-radius: 50%;
  border: 1.3px solid #7a4dff; color: #b9a5ff; font-weight: bold;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; font-size: 11.5px; }
ul { margin: 0 0 2.6mm 5mm; color: #d5d9e2; }
ul li { margin-bottom: 1.5mm; }
.merke { border-left: 3px solid #d2af46; background: #1b1d26;
  border-radius: 0 6px 6px 0; padding: 2.6mm 4mm; margin: 3mm 0;
  color: #e6dcc0; }
.achtung { border-left-color: #ff5c6c; color: #ffd0d4; }
table { width: 100%; border-collapse: collapse; margin-bottom: 3mm; }
th { text-align: left; color: #8c92a0; font-size: 12.5px; font-weight: normal;
  padding: 1mm 2.5mm; border-bottom: 1px solid #3a4258; }
td { padding: 1.6mm 2.5mm; border-bottom: 1px solid #222737;
  color: #d5d9e2; vertical-align: top; }
td:first-child { color: #fff; font-weight: bold; }
.titel { text-align: center; }
.titel .logo { width: 62mm; margin: 22mm auto 0; display: block; }
.titel h1 { font-size: 33px; margin-top: 9mm; }
.titel .unter { font-size: 17px; color: #c7ccd6; margin-top: 3mm; }
.titel .fassung { font-size: 12.5px; color: #8c92a0; margin-top: 3mm; }
.karten { display: flex; gap: 4.5mm; margin-top: 9mm; }
.karten div { flex: 1; background: #181c28; border: 1px solid #2b3145;
  border-radius: 9px; padding: 4mm 3.5mm; text-align: left;
  font-size: 13px; color: #c7ccd6; line-height: 1.42; }
.karten b { display: block; font-size: 15px; margin: 1.5mm 0 1mm; }
.karten span { color: #b9a5ff; font-size: 19px; font-weight: bold; }
.verz { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm 12mm;
  margin-top: 13mm; text-align: left; }
.verz div { display: flex; justify-content: space-between; font-size: 14px;
  color: #d5d9e2; border-bottom: 1px dotted #3a4258; padding-bottom: 1mm; }
.verz span { color: #8c92a0; }
.neben { display: flex; gap: 6mm; align-items: flex-start; }
.neben > div { flex: 1; }
.neben .bild { margin: 1mm 0 0; }
.taste { white-space: nowrap; }
"""


# Bausteine: ("p", (de, en)), ("h", ...), ("merke", ...), ("achtung", ...),
# ("schritte", [(de, en), ...]), ("punkte", [(de, en), ...]),
# ("bild" oder "menue", Name, Breite in mm), ("paar", [zwei Bilder]),
# ("tabelle", [(de, en) je Spalte], [[Zelle oder (de, en), ...], ...])
SEITEN = [
 (("Was du brauchst", "What you need"), [
  ("p", ("Dragend ist ein eigenes Menü für den MiSTer. Du siehst deine Spiele "
         "nach Systemen sortiert, mit Cover und Beschreibung, und startest "
         "sie mit einem Tastendruck. Beendest du ein Spiel, bist du wieder in "
         "Dragend. Kernel, Linux und Cores des MiSTer bleiben unverändert.",
         "Dragend is a menu of its own for the MiSTer. You see your games "
         "sorted by system, with cover and description, and start them with "
         "one button. When you quit a game, you are back in Dragend. Kernel, "
         "Linux and cores of the MiSTer stay untouched.")),
  ("punkte", [
   ("einen <b>MiSTer FPGA</b>, am besten mit Netzwerk (Kabel oder WLAN)",
    "a <b>MiSTer FPGA</b>, ideally with network (cable or Wi-Fi)"),
   ("einen <b>PC mit Windows</b> 10 oder 11 und einen Kartenleser. Für "
    "Linux gibt es eine Beta",
    "a <b>PC with Windows</b> 10 or 11 and a card reader. There is a beta "
    "for Linux"),
   ("eine <b>SD-Karte</b>, sinnvoll ab 32 GB. Viele große Spiele liegen "
    "besser auf einer USB-Platte am MiSTer",
    "an <b>SD card</b>, 32 GB or more makes sense. Many large games are "
    "better kept on a USB drive at the MiSTer"),
   ("deine eigenen <b>Spiele</b>. Dragend bringt keine mit",
    "your own <b>games</b>. Dragend does not come with any")]),
  ("h", ("Dragend PC laden", "Get Dragend PC")),
  ("p", ("Dragend PC ist ein Programm aus einer einzigen Datei. Es wird nicht "
         "installiert, nur gestartet.",
         "Dragend PC is a program in one single file. It is not installed, "
         "just started.")),
  ("schritte", [
   ("<div><code>Dragend-PC.exe</code> laden:<br><a href=\"@PC@\">"
    "@GH@/releases/tag/pc-v@PCV@</a><br>Auf GitHub unter <i>Releases</i> ist es "
    "das mit „pc-v“ im Namen. Linux: <code>Dragend-PC-Linux.tar.gz</code> "
    "entpacken, <code>Dragend-PC</code> starten.</div>",
    "<div>Download <code>Dragend-PC.exe</code>:<br><a href=\"@PC@\">"
    "@GH@/releases/tag/pc-v@PCV@</a><br>On GitHub it is the one with “pc-v” in "
    "its name under <i>Releases</i>. Linux: unpack "
    "<code>Dragend-PC-Linux.tar.gz</code>, start <code>Dragend-PC</code>."
    "</div>"),
   ("<div>Doppelklick. Windows warnt beim ersten Mal vielleicht vor einem "
    "unbekannten Herausgeber: <i>Weitere Informationen → Trotzdem "
    "ausführen</i>.</div>",
    "<div>Double-click it. The first time, Windows may warn about an unknown "
    "publisher: <i>More info → Run anyway</i>.</div>"),
   ("<div>Unten links steht später die Verbindung zum MiSTer. Für die ersten "
    "Schritte brauchst du sie noch nicht.</div>",
    "<div>The connection to the MiSTer will be at the bottom left. You do not "
    "need it for the first steps.</div>")]),
  ("h", ("Wo fange ich an?", "Where do I start?")),
  ("tabelle", [("Deine Lage", "Your situation"), ("Weiter mit", "Go to")], [
   [("Die SD-Karte ist leer oder neu", "The SD card is empty or new"),
    ("Seite @S:neu@", "page @S:neu@")],
   [("Der MiSTer läuft schon, Dragend fehlt",
     "The MiSTer already runs, Dragend is missing"),
    ("Seite @S:karte@", "page @S:karte@")],
   [("Dragend läuft schon", "Dragend already runs"),
    ("Seite @S:verbinden@", "page @S:verbinden@")],
   [("Kein PC da", "No PC at hand"),
    ("Seite @S:ohne@", "page @S:ohne@")]]),
 ], "start"),

 (("Eine leere Karte vorbereiten", "Prepare an empty card"), [
  ("p", ("Läuft auf der Karte schon ein MiSTer, überspringe diese Seite. Sonst "
         "macht das Programm aus einer leeren SD-Karte eine MiSTer-Karte. Es "
         "nimmt dafür Mr. Fusion vom MiSTer-Projekt und lädt es selbst.",
         "If the card already runs a MiSTer, skip this page. Otherwise the "
         "program turns an empty SD card into a MiSTer card. It uses "
         "Mr. Fusion from the MiSTer project and downloads it by itself.")),
  ("bild", "neu", 168),
  ("achtung", ("<b>Dabei wird die ganze Karte gelöscht.</b> Zur Auswahl stehen "
               "nur SD-Karten und USB-Sticks, nie die Festplatten des PCs. "
               "Sieh trotzdem zweimal hin, welche Karte ausgewählt ist.",
               "<b>This erases the whole card.</b> You can only choose SD "
               "cards and USB sticks, never the hard drives of the PC. Still, "
               "look twice at which card is selected.")),
  ("schritte", [
   ("<div>Karte in den PC, Seite <i>Einrichten</i>, <i>Neue Karte "
    "vorbereiten …</i></div>",
    "<div>Card into the PC, page <i>Set up</i>, <i>Prepare a new card "
    "…</i></div>"),
   ("<div>Karte auswählen. Findet das Programm Spielstände, ist der Haken für "
    "die Sicherung auf den PC schon gesetzt.</div>",
    "<div>Choose the card. If the program finds saves, the backup to the PC "
    "is already ticked.</div>"),
   ("<div><code>LÖSCHEN</code> eintippen und starten. Windows fragt nach der "
    "Erlaubnis. Danach wird geschrieben, zurückgelesen und verglichen.</div>",
    "<div>Type <code>ERASE</code> and start. Windows asks for permission. "
    "Then it writes, reads back and compares.</div>"),
   ("<div>Karte in den MiSTer, einschalten und warten, bis das MiSTer-Menü "
    "kommt. Das dauert einige Minuten. Dann ausschalten und die Karte "
    "zurück in den PC.</div>",
    "<div>Card into the MiSTer, switch on and wait for the MiSTer menu. This "
    "takes a few minutes. Then switch off and put the card back into the "
    "PC.</div>")]),
 ], "neu"),

 (("Dragend auf die Karte bringen", "Put Dragend on the card"), [
  ("bild", "karte", 178),
  ("schritte", [
   ("<div>MiSTer ausschalten, SD-Karte in den PC. Auf der Seite "
    "<i>Einrichten</i> steht sie schon in der Auswahl.</div>",
    "<div>Switch the MiSTer off, SD card into the PC. It is already in the "
    "list on the page <i>Set up</i>.</div>"),
   ("<div>Einstellungen wählen. <b>Verwaltung im Browser</b> bitte anlassen: "
    "Darüber spricht das PC-Programm später mit dem MiSTer. Eine PIN "
    "schützt sie im Heimnetz.</div>",
    "<div>Choose the settings. Please leave <b>browser management</b> on: the "
    "PC program uses it later to talk to the MiSTer. A PIN protects it on "
    "your home network.</div>"),
   ("<div><b>Dragend auf die Karte bringen.</b> Rund 70 MB kommen von GitHub. "
    "Liegen Spielstände auf der Karte, bietet das Programm vorher eine "
    "Sicherung an.</div>",
    "<div><b>Put Dragend on the card.</b> About 70 MB come from GitHub. If "
    "there are saves on the card, the program offers a backup first.</div>"),
   ("<div>Karte in Windows auswerfen, in den MiSTer stecken, "
    "einschalten.</div>",
    "<div>Eject the card in Windows, put it into the MiSTer, switch "
    "on.</div>")]),
  ("merke", ("Hier wird nichts formatiert. Spiele, Spielstände, "
             "<code>MiSTer.ini</code> und WLAN-Zugang bleiben, wie sie sind. "
             "Ist Dragend schon auf der Karte, ändert das Programm daran "
             "nichts.",
             "Nothing is formatted here. Games, saves, "
             "<code>MiSTer.ini</code> and Wi-Fi access stay as they are. If "
             "Dragend is already on the card, the program does not change "
             "it.")),
 ], "karte"),

 (("Erster Start und Verbinden", "First start and connecting"), [
  ("p", ("Beim ersten Einschalten liest Dragend einmal alle Spiele ein und "
         "zeigt den Fortschritt. Danach ist die Liste sofort da. Hast du die "
         "Einrichtung am Fernseher nicht übersprungen, fragt es nach Sprache, "
         "Zeitzone, Covern und eigenen Wertungen. Alles lässt sich später "
         "ändern.",
         "When you switch on for the first time, Dragend reads all games once "
         "and shows the progress. After that the list is there at once. If "
         "you did not skip the setup on the TV, it asks for language, time "
         "zone, covers and your own ratings. Everything can be changed "
         "later.")),
  ("menue", "haupt", 178),
  ("h", ("PC und MiSTer verbinden", "Connect PC and MiSTer")),
  ("schritte", [
   ("<div>Beide müssen im selben Heimnetz sein. WLAN richtest du am MiSTer "
    "ein: <i>System → Netzwerk & Stream → Netzwerk & Bluetooth</i>.</div>",
    "<div>Both have to be on the same home network. Set up Wi-Fi on the "
    "MiSTer: <i>System → Network & stream → Network & Bluetooth</i>.</div>"),
   ("<div>Im Programm unten links <b>Suchen</b>, dann <b>Verbinden</b>. Hast "
    "du eine PIN gesetzt, fragt es einmal danach.</div>",
    "<div>In the program at the bottom left press <b>Search</b>, then "
    "<b>Connect</b>. If you set a PIN, it asks for it once.</div>"),
   ("<div>Wird nichts gefunden: Am MiSTer <i>System → Netzwerk & Stream → "
    "Verwaltung im Browser</i> einschalten. Dort steht auch die Adresse, "
    "die du von Hand eintragen kannst.</div>",
    "<div>If nothing is found: switch on <i>System → Network & stream → "
    "Browser management</i> on the MiSTer. It also shows the address, which "
    "you can type in by hand.</div>")]),
  ("merke", ("Ab jetzt bleibt die Karte im MiSTer. Alles Weitere geht übers "
             "Netz. Nur für sehr viele Cover auf einmal ist der Weg über die "
             "Karte schneller (Seite @S:cover@).",
             "From now on the card stays in the MiSTer. Everything else works "
             "over the network. Only for a very large number of covers at once "
             "is it faster to use the card (page @S:cover@).")),
 ], "verbinden"),

 (("Spiele auf den MiSTer", "Games onto the MiSTer"), [
  ("bild", "roms", 178),
  ("schritte", [
   ("<div>Seite <i>ROMs</i>: System wählen, dann das Ziel, also SD-Karte oder "
    "USB-Platte.</div>",
    "<div>Page <i>ROMs</i>: choose the system, then the target, that is SD "
    "card or USB drive.</div>"),
   ("<div>Dateien oder ganze Ordner ins Fenster ziehen und "
    "<b>Hochladen</b>. Unterordner bleiben erhalten.</div>",
    "<div>Drag files or whole folders into the window and press "
    "<b>Upload</b>. Subfolders are kept.</div>")]),
  ("punkte", [
   ("<b>ROM patchen …</b> macht aus einem ROM und einem Patch (IPS, BPS, UPS) "
    "eine neue Datei. Das Original bleibt.",
    "<b>Patch a ROM …</b> turns a ROM and a patch (IPS, BPS, UPS) into a new "
    "file. The original stays."),
   ("<b>In den Papierkorb</b> löscht nicht endgültig. Der Papierkorb liegt am "
    "MiSTer, Spielstände bleiben.",
    "<b>Move to trash</b> does not delete for good. The trash is on the "
    "MiSTer, saves stay.")]),
  ("h", ("Wo die Spiele liegen", "Where the games are")),
  ("p", ("Genau dort, wo der MiSTer sie auch sucht: "
         "<code>games/SNES</code>, <code>games/PSX</code> und so weiter, auf "
         "der SD-Karte, einer USB-Platte oder einem Netzlaufwerk. "
         "Arcade-Spiele holt <i>update_all</i> nach <code>_Arcade</code>.",
         "Exactly where the MiSTer looks for them: <code>games/SNES</code>, "
         "<code>games/PSX</code> and so on, on the SD card, a USB drive or a "
         "network drive. <i>update_all</i> gets arcade games into "
         "<code>_Arcade</code>.")),
  ("merke", ("Auf eine USB-Platte mit NTFS schreibt der MiSTer langsam, "
             "gemessen 0,6 MB je Sekunde. Für viele große Spiele hängst du "
             "die Platte besser direkt an den PC.",
             "The MiSTer writes slowly to a USB drive with NTFS, 0.6 MB per "
             "second measured. For many large games, connect the drive "
             "directly to the PC.")),
 ], "spiele"),

 (("Cover und Miniaturen", "Covers and thumbnails"), [
  ("p", ("Cover zeigt Dragend nicht in voller Größe, sondern als vorbereitete "
         "Miniaturen. Der PC lädt und rechnet beides in Minuten, wofür der "
         "MiSTer Stunden braucht.",
         "Dragend does not show covers in full size but as prepared "
         "thumbnails. The PC downloads and computes both in minutes, which "
         "takes the MiSTer hours.")),
  ("bild", "cover", 152),
  ("tabelle", [("Weg", "Way"), ("So geht es", "How it works")], [
   [("Karte im PC", "Card in the PC"),
    ("Seite <i>SD-Karte</i>, <b>Miniaturen auf die Karte rechnen</b>. Liegen "
     "die Spiele auf einer USB-Platte, diese auch anstecken und auswählen. "
     "Am schnellsten bei einer neuen Sammlung.",
     "Page <i>SD card</i>, <b>Compute thumbnails onto the card</b>. If the "
     "games are on a USB drive, connect and choose it too. The fastest way "
     "for a new collection.")],
   [("Übers Netz", "Over the network"),
    ("Seite <i>Miniaturen</i>, <b>Cover laden und Miniaturen rechnen</b>. "
     "Die Karte bleibt im MiSTer.",
     "Page <i>Thumbnails</i>, <b>Fetch covers and compute thumbnails</b>. The "
     "card stays in the MiSTer.")],
   [("Fehlende Cover", "Missing covers"),
    ("Seite <i>Cover</i>, <b>Fehlende laden</b> für ein System oder "
     "<b>Alle Systeme</b>. Die Miniaturen kommen gleich mit.",
     "Page <i>Covers</i>, <b>Fetch missing</b> for one system or <b>All "
     "systems</b>. The thumbnails come along right away.")],
   [("Einzelne Cover", "Single covers"),
    ("Seite <i>Cover</i>: System wählen, Bild auf die Zeile ziehen. Ein "
     "Doppelklick zeigt ein Cover und tauscht es.",
     "Page <i>Covers</i>: choose the system, drag a picture onto the row. A "
     "double click shows a cover and swaps it.")],
   [("Ohne PC", "Without a PC"),
    ("Am MiSTer <i>System → Cover & Spieldaten → Cover nachladen</i>, danach "
     "<i>Miniaturen vorbereiten</i>.",
     "On the MiSTer <i>System → Covers & game data → Download covers</i>, "
     "then <i>Prepare thumbnails</i>.")]]),
  ("merke", ("<b>Am besten geeignet</b> sind Boxarts, Screenshots und "
             "Anleitungen aus Update All: unter <i>Settings → Extra "
             "Content</i> die Game Artwork DBs und die Anleitungen "
             "einschalten. Dragend liest sie von sich aus. Eigene Cover haben "
             "immer Vorrang.",
             "<b>Box art, screenshots and manuals from Update All suit it "
             "best</b>: switch on the Game Artwork DBs and the manuals under "
             "<i>Settings → Extra Content</i>. Dragend reads them by itself. "
             "Your own covers always come first.")),
 ], "cover"),

 (("Bilder und Anleitungen laden", "Getting images and manuals"), [
  ("p", ("Auf den Seiten <i>Cover</i>, <i>ROMs</i> und <i>Anleitungen & "
         "Tests</i> öffnet <i>Bilder & PDFs …</i> dieses Fenster. Es nutzt "
         "die Sammlungen von Update All, du wählst aber selbst, was du "
         "möchtest. Nötig ist Dragend ab Build 499.",
         "On the pages <i>Covers</i>, <i>ROMs</i> and <i>Manuals & "
         "reviews</i>, <i>Images & PDFs …</i> opens this window. It uses the "
         "collections of Update All, but you choose what you want. This needs "
         "Dragend build 499 or later.")),
  ("h", ("Für alle Systeme", "For all systems")),
  ("p", ("<i>Alle Systeme</i> zeigt je System, wie viele Spiele schon etwas "
         "haben und in Klammern, was dazukommen kann. Ankreuzen, "
         "<i>Vorher</i> und <i>Nachher</i> ansehen, <b>Angekreuztes "
         "laden</b>.",
         "<i>All systems</i> shows per system how many games already have "
         "something and, in brackets, what can be added. Tick what you want, "
         "look at <i>Before</i> and <i>After</i>, then <b>Get what is "
         "ticked</b>.")),
  ("bild", "uebersicht", 106),
  ("h", ("Für ein einzelnes Spiel", "For a single game")),
  ("bild", "laden", 106),
  ("schritte", [
    ("Links das Spiel anklicken. ✓ heißt vorhanden, ↓ ladbar, – nicht im "
     "Angebot.",
     "Click the game on the left. ✓ means it is there, ↓ it can be added, – "
     "it is not available."),
    ("<div>Rechts siehst du den Vorschlag. Passt er nicht, suchst du unter "
     "<i>Anderen Eintrag suchen</i> selbst.</div>",
     "<div>On the right you see the suggestion. If it does not fit, look for "
     "another one under <i>Search another entry</i>.</div>"),
    ("<div><b>Nur das laden</b> oder <b>Alles für dieses Spiel</b>.</div>",
     "<div><b>Get only this</b> or <b>Everything for this game</b>.</div>")]),
  ("p", ("<i>Meine Spiele</i> holt nur, was zu deinen Spielen passt, "
         "<i>Ganze Sammlung</i> alles. Zu neuen Covern rechnet der PC gleich "
         "die Miniaturen.",
         "<i>My games</i> only gets what fits your games, <i>Whole "
         "collection</i> gets everything. The PC computes the thumbnails for "
         "new covers right away.")),
  ("merke", ("<b>Es kommt nur dazu, was fehlt.</b> Vorhandene Dateien bleiben, "
             "wie sie sind. Anleitungen brauchen oft 10 Sekunden und mehr je "
             "Stück, anhalten und später weitermachen geht jederzeit.",
             "<b>Only what is missing is added.</b> Existing files stay as "
             "they are. Manuals often take 10 seconds or more each. You can "
             "stop and carry on later at any time.")),
 ], "laden"),

 (("Tasten und Pad", "Keys and pad"), [
  ("p", ("Ein Pad oder eine Tastatur genügt, mit beidem kommst du überall "
         "hin.",
         "A pad or a keyboard is enough, both get you everywhere.")),
  ("tabelle", [("In Dragend", "In Dragend"), ("Pad", "Pad"),
               ("Tastatur", "Keyboard")], [
   [("Bewegen", "Move"), ("Steuerkreuz, Stick", "D-pad, stick"),
    ("Pfeiltasten", "Arrow keys")],
   [("Auswählen, Spiel starten", "Select, start game"),
    ("A oder Start", "A or Start"), "Enter"],
   [("Zurück", "Back"), "B", "Esc"],
   [("Seite blättern", "Page up, down"), "L / R",
    ("Links / Rechts", "Left / Right")],
   [("Alles zu diesem Spiel", "Everything about this game"), "X", "F1"],
   [("Suchen", "Search"), "Select + A", ("F2 oder /", "F2 or /")],
   [("Anfang, Ende der Liste", "Top, end of the list"),
    "Select + L / Select + R", "F3 / F4"],
   [("Zum Buchstaben", "Jump to a letter"),
    ("über X", "via X"), ("Buchstabentaste", "Letter key")],
   [("Favorit", "Favorite"), "L2", "F8"],
   [("Ansicht wechseln", "Switch view"), "Select + Y", "F10"],
   [("Cover, Bildschirmfoto, Titelbild", "Cover, screenshot, title screen"),
    "R2", "–"],
   [("Erfolge des Spiels", "Achievements of the game"),
    ("über X", "via X"), "F6"],
   [("Als durchgespielt markieren", "Mark as completed"),
    ("über X", "via X"), "F7"],
   [("Zufälliges Spiel", "Random game"), ("über X", "via X"), "F11"],
   [("Nächster Musiktitel", "Next music track"), "Y", "F5"],
   [("Menü des MiSTer (OSD)", "Menu of the MiSTer (OSD)"),
    "Mode / Home", "F12"]]),
  ("tabelle", [("Im Spiel", "While playing"), ("Pad", "Pad"),
               ("Tastatur", "Keyboard")], [
   [("Zurück zu Dragend", "Back to Dragend"),
    ("Start + Select + L + R kurz halten",
     "Hold Start + Select + L + R briefly"),
    ("F1, oder Esc 0,6 s halten", "F1, or hold Esc for 0.6 s")],
   [("Spiel neu starten", "Reset the game"), "–", "F5"]]),
  ("merke", ("Fehlt deinem Pad eine Taste? <i>System → Eingabe & Sprache</i> "
             "belegt alles neu, der Controller-Test dort zeigt, was dein Pad "
             "meldet. Pads an SNAC sieht Dragend nicht: Dort hilft eine "
             "Tastatur oder das Menü des MiSTer.",
             "Is your pad missing a button? <i>System → Input & language</i> "
             "remaps everything, the controller test there shows what your "
             "pad reports. Dragend cannot see pads on SNAC: a keyboard or the "
             "menu of the MiSTer helps there.")),
 ], "tasten"),

 (("Im Menü zurechtkommen", "Finding your way around"), [
  ("tabelle", [("Auf der Hauptseite", "On the main page"),
               ("Was es ist", "What it is")], [
   [("Weiterspielen", "Continue Playing"),
    ("Macht an der Stelle weiter, an der du aufgehört hast, mit Bild. Geht "
     "bei NES, SNES, PSX, Game Boy, GBA und Master System.",
     "Carries on where you stopped, with a picture. Works with NES, SNES, "
     "PSX, Game Boy, GBA and Master System.")],
   [("Zuletzt gespielt, Favoriten", "Recently Played, Favorites"),
    ("Deine letzten Spiele und alles, was du markiert hast.",
     "Your latest games and everything you marked.")],
   [("Die Systeme, Arcade, Computer", "The systems, arcade, computers"),
    ("Je System eine Kategorie, wenn Spiele da sind.",
     "One category per system, if there are games.")],
   [("Sammlungen", "Collections"),
    ("Zusammenstellungen über alle Systeme.",
     "Selections across all systems.")],
   [("Zufalls-Zock", "Zufalls-Zock"),
    ("Drei Spiele zur Wahl, wenn du dich nicht entscheiden kannst.",
     "Three games to choose from if you cannot decide.")],
   [("System", "System"),
    ("Alle Einstellungen, immer ganz unten.",
     "All settings, always at the very bottom.")]]),
  ("paar", [("menue", "liste", 86), ("menue", "galerie", 86)]),
  ("p", ("<b>Ansichten:</b> <i>F10</i> oder <i>Select + Y</i> wechselt "
         "zwischen Liste, Raster, Galerie und mehr. Die Vorgabe steht unter "
         "<i>System → Listen & Hauptseite</i>.",
         "<b>Views:</b> <i>F10</i> or <i>Select + Y</i> switches between "
         "list, grid, gallery and more. The default is under <i>System → "
         "Lists & main page</i>.")),
  ("p", ("<b>Kontextmenü:</b> <i>X</i> oder <i>F1</i> auf einem Spiel zeigt "
         "Steckbrief, Anleitung, Favorit, eigene Tasten und Einstellungen "
         "nur für dieses Spiel, einen anderen Core und die Suche.",
         "<b>Context menu:</b> <i>X</i> or <i>F1</i> on a game shows its "
         "profile, manual, favorite, buttons and settings just for this "
         "game, another core and the search.")),
  ("p", ("<b>Mehrere Cores:</b> Gibt es für ein System mehrere, fragt "
         "Dragend beim Start: normaler Core, RetroAchievements oder Netplay.",
         "<b>Several cores:</b> if a system has more than one, Dragend asks "
         "when starting: normal core, RetroAchievements or netplay.")),
  ("p", ("<b>Computer:</b> C64, Amiga, Amstrad CPC und DOS brauchen teils "
         "eigene Dateien. <i>System → Spiele & Cores → Computer-Check</i> "
         "nennt, was fehlt.",
         "<b>Computers:</b> C64, Amiga, Amstrad CPC and DOS partly need files "
         "of their own. <i>System → Games & cores → Computer check</i> names "
         "what is missing.")),
  ("merke", ("Einstellung nicht gefunden? <i>System → Einstellung suchen</i>. "
             "Jeden Punkt einzeln erklärt die PDF „Das Systemmenü "
             "erklärt“.",
             "Cannot find a setting? <i>System → Find a setting</i>. The PDF "
             "“The system menu explained” covers every single entry.")),
 ], "menue"),

 (("Dateien, Sicherung, Prüfen", "Files, backup, checking"), [
  ("bild", "mister", 164),
  ("p", ("<b>Mein MiSTer</b> zeigt freien Platz, zählt Spiele und Cover und "
         "holt bei Problemen den Fehlerbericht. Passwörter sind darin "
         "geschwärzt.",
         "<b>My MiSTer</b> shows free space, counts games and covers and gets "
         "the error report if there is a problem. Passwords are blacked out "
         "in it.")),
  ("h", ("Dateien", "Files")),
  ("p", ("<i>Mein MiSTer → Dateien …</i> ersetzt WinSCP: Dateien holen, "
         "hinaufschicken, umbenennen, in den Papierkorb legen, auf SD-Karte, "
         "USB-Platte und Netzlaufwerk. Was der MiSTer zum Laufen braucht, ist "
         "gesperrt.",
         "<i>My MiSTer → Files …</i> replaces WinSCP: get files, send them, "
         "rename, move to trash, on the SD card, USB drive and network drive. "
         "What the MiSTer needs to run is locked.")),
  ("h", ("Sicherung auf den PC", "Backup to the PC")),
  ("p", ("Seite <i>SD-Karte</i>, <b>Jetzt sichern</b>. Es geht mit der Karte "
         "im PC und übers Netz. In die ZIP kommen Spielstände, Savestates, "
         "Tasten, Einstellungen, Favoriten und Spielzeiten. Zugangsdaten "
         "bleiben draußen, Spiele und Cover auch.",
         "Page <i>SD card</i>, <b>Back up now</b>. It works with the card in "
         "the PC and over the network. The ZIP holds saves, savestates, "
         "buttons, settings, favorites and play times. Credentials stay out, "
         "and so do games and covers.")),
  ("p", ("<b>Spielstände zurückbringen …</b> kopiert nur, was fehlt. Ein "
         "vorhandener Spielstand wird nie überschrieben.",
         "<b>Bring saves back …</b> only copies what is missing. An existing "
         "save is never overwritten.")),
  ("h", ("Karte prüfen", "Check card")),
  ("p", ("Sieht nach, ob Platz frei ist, ob Dragend von selbst startet, ob "
         "Dateien fehlen oder beschädigt sind und wie viele Spiele kein Cover "
         "haben. Geändert wird nichts.",
         "Looks at the free space, whether Dragend starts by itself, whether "
         "files are missing or damaged and how many games have no cover. "
         "Nothing is changed.")),
 ], "dateien"),

 (("Auf dem neuesten Stand bleiben", "Staying up to date"), [
  ("tabelle", [("Was", "What"), ("Wie", "How")], [
   ["Dragend",
    ("Dragend meldet selbst, wenn es etwas Neues gibt, das PC-Programm auch. "
     "Dann am MiSTer im OSD <i>Scripts → Frontend Install</i> ausführen. "
     "Cover, Musik und Einstellungen bleiben.",
     "Dragend tells you when there is something new, and so does the PC "
     "program. Then run <i>Scripts → Frontend Install</i> in the OSD of the "
     "MiSTer. Covers, music and settings stay.")],
   [("Cores und MiSTer", "Cores and MiSTer"),
    ("Im PC-Programm <i>Mein MiSTer → update_all …</i> Der Text vom "
     "Fernseher steht im Fenster, die Knöpfe wirken wie die Tasten dort. "
     "Am MiSTer: <i>System → Start & Updates</i>.",
     "In the PC program <i>My MiSTer → update_all …</i> The text from the TV "
     "is in the window, the buttons work like the keys there. On the MiSTer: "
     "<i>System → Start & updates</i>.")],
   ["Dragend PC",
    ("Links unten steht, wenn es eine neue Fassung gibt. Neue EXE laden, "
     "die alte ersetzen.",
     "The bottom left shows when there is a new version. Download the new "
     "EXE and replace the old one.")]]),
  ("merke", ("Für update_all muss am MiSTer die Spieleliste von Dragend zu "
             "sehen sein, nicht ein Spiel. Der MiSTer kann danach neu "
             "starten.",
             "For update_all the MiSTer has to show Dragend's game list, not "
             "a game. The MiSTer may restart afterwards.")),
  ("p", ("Läuft eine neue Fassung nicht rund, holst du die alte zurück: "
         "<i>System → Start & Updates → Vorige Version zurückholen</i>.",
         "If a new version causes trouble, bring the old one back: <i>System "
         "→ Start & updates → Restore previous version</i>.")),
  ("h", ("Dragend-OSD (Beta)", "Dragend OSD (beta)")),
  ("p", ("Damit ersetzt Dragend das Menü des MiSTer, ist nach dem Einschalten "
         "schneller da und zeigt auf Wunsch HDMI und Röhre gleichzeitig. Ein- "
         "und ausschalten: <i>System → Start & Updates</i>. Ganz entfernen: "
         "im OSD <i>Scripts → Frontend_OSD_Beta</i>. Das Original bleibt auf "
         "der Karte.",
         "With it, Dragend replaces the menu of the MiSTer, is there sooner "
         "after switching on and shows HDMI and CRT at the same time if you "
         "like. Switch it on and off: <i>System → Start & updates</i>. Remove "
         "it completely: <i>Scripts → Frontend_OSD_Beta</i> in the OSD. The "
         "original stays on the card.")),
  ("h", ("Röhrenfernseher", "CRT televisions")),
  ("p", ("<i>System → Bild & Röhre</i> stellt das Bild auf 15 kHz um und "
         "rückt den Rand zurecht, falls etwas abgeschnitten ist. Dragend "
         "rechnet für die Röhre eigene kleine Miniaturen.",
         "<i>System → Picture & CRT</i> switches the picture to 15 kHz and "
         "adjusts the margins if something is cut off. Dragend computes "
         "separate small thumbnails for the CRT.")),
 ], "updates"),

 (("Erfolge, Anleitungen, Heft-Tests",
   "Achievements, manuals, magazine reviews"), [
  ("bild", "erfolge", 130),
  ("p", ("<b>Erfolge</b> zeigt alle Spiele, die du mit RetroAchievements "
         "gespielt hast, und je Spiel, was geschafft ist und was noch fehlt. "
         "Oben rechts wechselst du zwischen Softcore und Hardcore, erspielte "
         "Hardcore-Erfolge haben einen goldenen Rahmen.",
         "<b>Achievements</b> shows all games you played with "
         "RetroAchievements, and for each game what is done and what is still "
         "open. Switch between softcore and hardcore at the top right. "
         "Hardcore achievements you earned have a golden frame.")),
  ("p", ("Dafür braucht Dragend deinen RetroAchievements-Namen und den Web "
         "API Key aus deinem RA-Konto (<i>Settings → Keys</i>), je eine Zeile "
         "in <code>/media/fat/frontend/retroachievements.cfg</code>. Am "
         "einfachsten geht das mit der Karte im PC und einem Texteditor. Der "
         "Schlüssel bleibt auf dem MiSTer.",
         "For this Dragend needs your RetroAchievements name and the web API "
         "key from your RA account (<i>Settings → Keys</i>), one line each in "
         "<code>/media/fat/frontend/retroachievements.cfg</code>. The easiest "
         "way is with the card in the PC and a text editor. The key stays on "
         "the MiSTer.")),
  ("bild", "lesen", 110),
  ("p", ("<b>Anleitungen & Tests:</b> <i>Anleitung öffnen</i> holt die "
         "Spielanleitung vom MiSTer und zeigt sie am PC. Die Anleitungen "
         "lädst du mit Dragend PC oder Update All (Seite @S:laden@). "
         "<i>Heft-Tests im Browser</i> "
         "öffnet kultboy.com mit Tests aus alten deutschen Spieleheften.",
         "<b>Manuals & reviews:</b> <i>Open manual</i> gets the game manual "
         "from the MiSTer and shows it on the PC. You get the manuals "
         "with Dragend PC or Update All (page @S:laden@). <i>Magazine reviews in the browser</i> "
         "opens kultboy.com with reviews from old German game "
         "magazines.")),
  ("p", ("Cover, ROMs und Anleitungen merkt sich das Programm. Hast du Spiele "
         "auf anderem Weg auf den MiSTer kopiert, klick auf <i>Neu "
         "einlesen</i>.",
         "The program remembers covers, ROMs and manuals. If you copied games "
         "to the MiSTer another way, click <i>Read again</i>.")),
 ], "erfolge"),

 (("Streamen und Dragend Town", "Streaming and Dragend Town"), [
  ("bild", "stream", 132),
  ("schritte", [
   ("<div>Am MiSTer <i>System → Netzwerk & Stream → Stream-Overlay</i> "
    "einschalten und Dragend neu starten.</div>",
    "<div>On the MiSTer switch on <i>System → Network & stream → Stream "
    "overlay</i> and restart Dragend.</div>"),
   ("<div>Seite <i>Streamer</i>: <b>Adresse für OBS kopieren</b> und in OBS "
    "als Browser-Quelle eintragen.</div>",
    "<div>Page <i>Streamer</i>: <b>Copy address for OBS</b> and add it as a "
    "browser source in OBS.</div>"),
   ("<div>Tasten-Anzeige, Timer und Todeszähler nach Wunsch einschalten. Mit "
    "einem Twitch-Kanal darf der Chat beim Zufalls-Zock abstimmen.</div>",
    "<div>Switch on button display, timer and death counter as you like. With "
    "a Twitch channel, the chat may vote in the random draw.</div>")]),
  ("bild", "town", 124),
  ("p", ("<b>Dragend Town</b> zeigt dir, wer gerade am MiSTer sitzt, mit Chat, "
         "Wertung und Netplay-Räumen. Die Adresse bekommst du von dem, der "
         "die Town betreibt. Seite <i>Dragend Town</i>: Adresse und Spitzname "
         "eintragen, wählen, was andere sehen, <b>Anmelden</b>. Discord "
         "brauchst du dafür nicht.",
         "<b>Dragend Town</b> shows you who is at their MiSTer right now, "
         "with chat, rankings and netplay rooms. You get the address from "
         "whoever runs the Town. Page <i>Dragend Town</i>: enter address and "
         "nickname, choose what others see, <b>Sign up</b>. You do not need "
         "Discord for it.")),
 ], "stream"),

 (("Ohne PC-Programm", "Without the PC program"), [
  ("p", ("Dragend braucht das PC-Programm nicht. Einrichten, Cover laden und "
         "Sichern geht auch am MiSTer allein. Das MiSTer-System muss dafür "
         "schon auf der Karte sein.",
         "Dragend does not need the PC program. Setting up, downloading "
         "covers and backups also work on the MiSTer alone. The MiSTer system "
         "has to be on the card already.")),
  ("h", ("A: eine Datei, ein Klick", "A: one file, one click")),
  ("schritte", [
   ("<div><a href=\"@SKRIPT@\"><code>Frontend_Install.sh</code></a> von "
    "GitHub laden (<i>Releases → Dragend Installer</i>).</div>",
    "<div>Download <a href=\"@SKRIPT@\"><code>Frontend_Install.sh</code></a> "
    "from GitHub (<i>Releases → Dragend Installer</i>).</div>"),
   ("<div>Nach <code>/media/fat/Scripts/</code> kopieren, mit der Karte an "
    "einem Rechner oder per SFTP.</div>",
    "<div>Copy it to <code>/media/fat/Scripts/</code>, with the card in any "
    "computer or over SFTP.</div>"),
   ("<div>Im OSD des MiSTer <i>Scripts → Frontend Install</i>. Das Skript "
    "fragt: normal oder Dragend-OSD (Beta). Danach lädt es alles selbst und "
    "startet Dragend.</div>",
    "<div>In the OSD of the MiSTer <i>Scripts → Frontend Install</i>. The "
    "script asks: normal or Dragend OSD (beta). Then it downloads everything "
    "by itself and starts Dragend.</div>")]),
  ("h", ("B: per SSH", "B: over SSH")),
  ("p", ("<code>curl -Ls https://raw.githubusercontent.com/dragrem2k-coder/"
         "mister-frontend/main/Scripts/Frontend_Install_Remote.sh | "
         "bash</code>",) * 2),
  ("h", ("C: ohne Internet am MiSTer", "C: no internet at the MiSTer")),
  ("p", ("Das Paket von GitHub laden (<i>Code → Download ZIP</i>), auf die "
         "Karte entpacken und im Ordner starten: "
         "<code>./Scripts/Frontend_Install_Offline.sh --yes</code>",
         "Download the package from GitHub (<i>Code → Download ZIP</i>), "
         "unpack it onto the card and run in that folder: "
         "<code>./Scripts/Frontend_Install_Offline.sh --yes</code>")),
  ("h", ("Vom Handy, Mac oder Linux aus", "From a phone, Mac or Linux")),
  ("p", ("Vieles aus dem PC-Programm gibt es auch als Webseite: am MiSTer "
         "<i>System → Netzwerk & Stream → Verwaltung im Browser</i> "
         "einschalten und die angezeigte Adresse im Browser öffnen. Auf Mac "
         "und Linux läuft das PC-Programm mit Python, siehe "
         "<code>pc_tools/README.md</code>.",
         "Much of the PC program also exists as a web page: switch on "
         "<i>System → Network & stream → Browser management</i> on the MiSTer "
         "and open the address shown in a browser. On Mac and Linux the PC "
         "program runs with Python, see <code>pc_tools/README.md</code>.")),
  ("h", ("Wieder entfernen", "Remove it again")),
  ("p", ("Im OSD <i>Scripts → Frontend Uninstall</i>. Das Skript fragt, ob "
         "eigene Cover, Musik und Einstellungen bleiben sollen. Der MiSTer "
         "ist danach wie vorher.",
         "In the OSD <i>Scripts → Frontend Uninstall</i>. The script asks "
         "whether your own covers, music and settings should stay. After "
         "that the MiSTer is as it was before.")),
 ], "ohne"),

 (("Wenn etwas nicht klappt", "If something does not work"), [
  ("tabelle", [("Was ist los?", "What is wrong?"),
               ("Was hilft", "What helps")], [
   [("Ich weiß es nicht", "I do not know"),
    ("<i>System → Sicherung & Hilfe → Erste Hilfe</i> sieht nach und sagt, "
     "was zu tun ist. Verändert wird nichts.",
     "<i>System → Backup & help → First aid</i> takes a look and says what to "
     "do. Nothing is changed.")],
   [("Der PC findet die Karte nicht", "The PC does not find the card"),
    ("Karte neu einstecken, <i>Neu suchen</i>. Fragt Windows, ob es sie "
     "formatieren soll: Nein. Oft hilft ein anderer Kartenleser.",
     "Insert the card again, <i>Search again</i>. If Windows asks to format "
     "it: no. A different card reader often helps.")],
   [("Der PC findet den MiSTer nicht", "The PC does not find the MiSTer"),
    ("Läuft Dragend, und ist die <i>Verwaltung im Browser</i> an? Sonst die "
     "Adresse von Hand eintragen (Seite @S:verbinden@).",
     "Is Dragend running and <i>browser management</i> on? Otherwise type in "
     "the address by hand (page @S:verbinden@).")],
   [("Nach dem Einrichten kommt kein Dragend",
     "No Dragend after setting up"),
    ("Kurz warten, der erste Start liest alles ein. Danach im OSD "
     "<i>Scripts → Frontend Start</i>.",
     "Wait a moment, the first start reads everything. Then <i>Scripts → "
     "Frontend Start</i> in the OSD.")],
   [("Neue Spiele fehlen", "New games are missing"),
    ("<i>System → Spiele & Cores → Spieleliste neu einlesen</i>. Heißt der "
     "Ordner anders: <i>ROM-Ordner suchen</i>.",
     "<i>System → Games & cores → Rescan game list</i>. If the folder has "
     "another name: <i>Find ROM folders</i>.")],
   [("Ein Spiel startet nicht", "A game does not start"),
    ("Ist der Core da? <i>System → Spiele & Cores → Core-Übersicht</i>. Bei "
     "Arcade hilft dort die <i>Arcade-Prüfung</i>.",
     "Is the core there? <i>System → Games & cores → Core overview</i>. For "
     "arcade, the <i>arcade check</i> there helps.")],
   [("Das Blättern stockt", "Scrolling stutters"),
    ("Miniaturen rechnen lassen (Seite @S:cover@).",
     "Have the thumbnails computed (page @S:cover@).")],
   [("Zurück ins Menü des MiSTer", "Back to the menu of the MiSTer"),
    ("<i>System → Dragend beenden</i>, oder F12 für das OSD.",
     "<i>System → Quit Dragend</i>, or F12 for the OSD.")]]),
  ("h", ("Für den Notfall, per SSH", "In an emergency, over SSH")),
  ("tabelle", [("Befehl", "Command"), ("Wirkung", "Effect")], [
   ["<code>tail -50 /tmp/frontend.log</code>",
    ("zeigt, was Dragend zuletzt gemacht hat",
     "shows what Dragend did last")],
   ["<code>kill $(cat /tmp/frontend.lock)</code>",
    ("beendet ein hängendes Dragend", "stops a Dragend that hangs")],
   ["<code>touch /media/fat/frontend/disable</code>",
    ("schaltet den Autostart ab", "switches off the autostart")]]),
  ("h", ("Fehler melden", "Report a problem")),
  ("p", ("Am PC <i>Mein MiSTer → Fehlerbericht holen …</i>, am MiSTer "
         "<i>System → Sicherung & Hilfe → Fehler melden</i>. Den Bericht mit "
         "ein paar Sätzen auf GitHub unter <i>Issues</i> anhängen.",
         "On the PC <i>My MiSTer → Get error report …</i>, on the MiSTer "
         "<i>System → Backup & help → Report a problem</i>. Attach the report "
         "with a few words on GitHub under <i>Issues</i>.")),
  ("p", ("<b>Mehr lesen:</b> Das Handbuch <code>docs/HANDBUCH.md</code> "
         "erklärt jede Funktion. Eigene PDFs gibt es für das Systemmenü, "
         "Dragend Town, OBS und den eigenen Server.",
         "<b>Read more:</b> the manual <code>docs/MANUAL_EN.md</code> "
         "explains every feature. There are separate PDFs for the system "
         "menu, Dragend Town, OBS and your own server.")),
 ], "hilfe"),
]

OBS = [
 (("Das Overlay in OBS", "The overlay in OBS"), [
  ("p", ("Das Stream-Overlay zeigt im Stream, was gerade läuft: Cover, Titel, "
         "System, Spielzeit und RetroAchievements, auf Wunsch auch Tasten, "
         "Timer und Tode. Es ist eine Webseite, die OBS über dein Bild legt. "
         "MiSTer und Streaming-PC müssen im selben Heimnetz sein.",
         "The stream overlay shows in the stream what is running: cover, "
         "title, system, play time and RetroAchievements, and if you like "
         "also buttons, timer and deaths. It is a web page that OBS puts on "
         "top of your picture. MiSTer and streaming PC have to be on the same "
         "home network.")),
  ("schritte", [
   ("<div>Am MiSTer <i>System → Netzwerk & Stream → Stream-Overlay</i> "
    "einschalten und Dragend neu starten.</div>",
    "<div>On the MiSTer switch on <i>System → Network & stream → Stream "
    "overlay</i> and restart Dragend.</div>"),
   ("<div>In Dragend PC auf der Seite <i>Streamer</i> <b>Adresse für OBS "
    "kopieren</b>. Ohne das PC-Programm lautet sie "
    "<code>http://ADRESSE-DES-MISTER:8080/</code></div>",
    "<div>In Dragend PC, on the page <i>Streamer</i>, press <b>Copy address "
    "for OBS</b>. Without the PC program it is "
    "<code>http://ADDRESS-OF-THE-MISTER:8080/</code></div>"),
   ("<div>In OBS eine <b>Browser-Quelle</b> anlegen, die Adresse einfügen, "
    "Breite und Höhe wie deine Leinwand, zum Beispiel 1920 x 1080. Der Rest "
    "der Seite ist durchsichtig.</div>",
    "<div>Add a <b>browser source</b> in OBS, paste the address, set width "
    "and height like your canvas, for example 1920 x 1080. The rest of the "
    "page is transparent.</div>")]),
  ("bild", "stream", 172),
  ("merke", ("Das Overlay zeigt nie das Bild des Spiels. Dafür brauchst du "
             "eine Capture-Karte am HDMI-Ausgang des MiSTer.",
             "The overlay never shows the picture of the game. For that you "
             "need a capture card at the HDMI output of the MiSTer.")),
 ], "overlay"),
 (("Aussehen, Tasten, Timer", "Look, buttons, timer"), [
  ("p", ("<b>Aussehen:</b> <i>Einstellen im Browser</i> öffnet die Seite mit "
         "Farben, Ecken, Größen und Schaltern für jede einzelne Anzeige "
         "(<code>:8080/admin</code>). Alles wirkt sofort.",
         "<b>Look:</b> <i>Settings in the browser</i> opens the page with "
         "colours, corners, sizes and a switch for every single item "
         "(<code>:8080/admin</code>). Everything takes effect at once.")),
  ("tabelle", [("Anzeige", "Item"), ("Was sie macht", "What it does")], [
   [("Tasten-Anzeige", "Button display"),
    ("Zeigt ein Pad und was du drückst, passend zum System. Für Pads an "
     "SNAC gibt es eine Beta mit eigenem Schalter.",
     "Shows a pad and what you press, matching the system. For pads "
     "on SNAC there is a beta with its own switch.")],
   ["Timer",
    ("Läuft von Hand oder mit dem Spiel. Im Menü hält er dann an.",
     "Runs by hand or with the game. It then stops in the menu.")],
   [("Todeszähler", "Death counter"),
    ("Merkt sich den Stand je Spiel, auch über Neustarts.",
     "Remembers its count for each game, even after a restart.")],
   [("Erfolge", "Achievements"),
    ("Blendet einen neuen RetroAchievements-Erfolg sofort ein.",
     "Shows a new RetroAchievements achievement right away.")]]),
  ("h", ("Timer und Tode bedienen", "Using timer and deaths")),
  ("punkte", [
   ("in <b>Dragend PC</b> auf der Seite <i>Streamer</i>",
    "in <b>Dragend PC</b> on the page <i>Streamer</i>"),
   ("am <b>Handy</b> oder im Browser: <code>:8080/steuern</code>",
    "on a <b>phone</b> or in a browser: <code>:8080/steuern</code>"),
   ("am <b>Pad</b>, wenn <i>Auch am Pad bedienen</i> an ist: Select halten "
    "und dazu eine Richtung. Hoch: ein Tod mehr. Runter: einer weniger. "
    "Rechts: Timer an oder aus. Links: Timer auf null.",
    "on the <b>pad</b>, if <i>Also control it with the pad</i> is on: hold "
    "Select plus a direction. Up: one more death. Down: one less. Right: "
    "timer on or off. Left: reset the timer.")]),
  ("h", ("Der Chat entscheidet", "Chat decides")),
  ("p", ("Trage deinen <b>Twitch-Kanal</b> ein. Im Zufalls-Zock erscheint dann "
         "<i>Chat entscheidet</i>, und die Zuschauer stimmen mit 1, 2 oder 3 "
         "ab. Dragend liest nur mit, ohne Anmeldung, und schreibt nichts in "
         "den Chat.",
         "Enter your <b>Twitch channel</b>. The random draw then offers "
         "<i>Chat decides</i>, and your viewers vote with 1, 2 or 3. Dragend "
         "only reads along, without signing in, and writes nothing in the "
         "chat.")),
  ("h", ("Einzelne Teile", "Single parts")),
  ("p", ("Jeder Teil geht auch als eigene Browser-Quelle, dann schiebst du ihn "
         "in OBS, wohin du willst: <code>:8080/?nur=pad</code>, ebenso "
         "<code>karte</code>, <code>zaehler</code>, <code>wahl</code> und "
         "<code>erfolge</code>.",
         "Each part also works as a browser source of its own, so you can "
         "move it anywhere in OBS: <code>:8080/?nur=pad</code>, likewise "
         "<code>karte</code> (card), <code>zaehler</code> (counters), "
         "<code>wahl</code> (vote) and <code>erfolge</code> "
         "(achievements).")),
 ], "teile"),
 (("Automatischer Szenenwechsel", "Automatic scene switching"), [
  ("p", ("Wer das Spiel über eine Capture-Karte streamt, kann OBS umschalten "
         "lassen: beim Start eines Spiels zur Spiel-Szene, danach zurück zum "
         "Menü. Das ist freiwillig.",
         "If you stream the game through a capture card, OBS can switch by "
         "itself: to the game scene when a game starts, and back to the menu "
         "afterwards. This is optional.")),
  ("schritte", [
   ("<div>In OBS zwei Szenen anlegen, zum Beispiel „Menü“ und "
    "„Spiel“.</div>",
    "<div>Create two scenes in OBS, for example “Menu” and "
    "“Game”.</div>"),
   ("<div>In OBS <i>Werkzeuge → WebSocket-Server-Einstellungen</i> den "
    "Server einschalten. Port und Passwort stehen dort.</div>",
    "<div>In OBS, switch on the server under <i>Tools → WebSocket Server "
    "Settings</i>. Port and password are shown there.</div>"),
   ("<div>In Dragend PC <i>Einstellen im Browser</i>, hinunter zu "
    "<b>Automatischer Szenenwechsel</b>: Adresse des OBS-PCs, Port, Passwort "
    "und beide Szenennamen genau wie in OBS eintragen, dann "
    "einschalten.</div>",
    "<div>In Dragend PC <i>Settings in the browser</i>, scroll down to "
    "<b>automatic scene switching</b>: enter the address of the OBS PC, port, "
    "password and both scene names exactly as in OBS, then switch it "
    "on.</div>")]),
  ("merke", ("Das Passwort bleibt auf dem MiSTer. Die Seite zeigt nur, dass "
             "eines gespeichert ist. Lässt du das Feld leer, bleibt es, wie "
             "es ist.",
             "The password stays on the MiSTer. The page only shows that one "
             "is saved. If you leave the field empty, it stays as it is.")),
  ("h", ("Wenn etwas nicht klappt", "If something does not work")),
  ("tabelle", [("Was ist los?", "What is wrong?"),
               ("Was hilft", "What helps")], [
   [("OBS zeigt nichts", "OBS shows nothing"),
    ("Dragend nach dem Einschalten neu gestartet? Öffne die Adresse zum "
     "Testen am PC im Browser.",
     "Did you restart Dragend after switching it on? Open the address in a "
     "browser on the PC to test it.")],
   [("Die Adresse stimmt nicht mehr", "The address is no longer right"),
    ("Der Router hat dem MiSTer eine neue gegeben. Stell im Router eine feste "
     "ein.",
     "The router gave the MiSTer a new one. Set a fixed one in the "
     "router.")],
   [("Die Szene wechselt nicht", "The scene does not switch"),
    ("Sind beide Namen gleich geschrieben, läuft der WebSocket-Server, und "
     "lässt die Windows-Firewall OBS zu? Das Spiel startet in jedem Fall.",
     "Are both names spelled the same, is the WebSocket server running, and "
     "does the Windows firewall let OBS through? The game starts in any "
     "case.")],
   [("Das Pad fehlt", "The pad is missing"),
    ("Es erscheint mit dem ersten Tastendruck im Spiel. An SNAC geht es "
     "nur mit der Beta (Handbuch, Abschnitt 12.2).",
     "It appears with the first button press in the game. On SNAC it only "
     "works with the beta (manual, section 12.2).")],
   [("Es stehen zwei Pads da", "Two pads are shown"),
    ("Schalte <i>Nur ein Pad zeigen</i> ein, in Dragend PC auf der Seite "
     "<i>Streamer</i> oder unter <code>/admin</code>.",
     "Switch on <i>Show only one pad</i>, in Dragend PC on the <i>Streamer</i> "
     "page or at <code>/admin</code> (<i>Nur ein Pad zeigen</i>).")]]),
 ], "szene"),
]

# Zwei Seiten, mehr nicht: Was man in den ersten fuenf Minuten braucht.
# Alles andere steht in den grossen Anleitungen. Die Namen der Ordner sind
# die der einfachen Ansicht, denn mit ihr faengt jede neue Karte an.
KURZ = [
 (("In fünf Minuten startklar", "Ready in five minutes"), [
  ("p", ("Dragend ist ein eigenes Menü für den MiSTer: deine Spiele nach "
         "Systemen sortiert, mit Cover, und ein Tastendruck startet sie. "
         "Spiele und Cores bringt es nicht mit.",
         "Dragend is a menu of its own for the MiSTer: your games sorted by "
         "system, with covers, and one button starts them. It does not come "
         "with games or cores.")),
  ("h", ("1. Dragend auf die Karte", "1. Dragend onto the card")),
  ("schritte", [
   ("<div><b>Dragend PC</b> laden und starten: <a href=\"@PC@\">"
    "@GH@/releases/tag/pc-v@PCV@</a></div>",
    "<div>Download and start <b>Dragend PC</b>: <a href=\"@PC@\">"
    "@GH@/releases/tag/pc-v@PCV@</a></div>"),
   ("<div>MiSTer aus, SD-Karte in den PC. Auf der Seite <i>Einrichten</i> "
    "auf <b>Dragend auf die Karte bringen</b> klicken.</div>",
    "<div>MiSTer off, SD card into the PC. On the page <i>Set up</i> click "
    "<b>Put Dragend on the card</b>.</div>"),
   ("<div>Karte auswerfen, zurück in den MiSTer, einschalten.</div>",
    "<div>Eject the card, put it back into the MiSTer, switch on.</div>")]),
  ("merke", ("<b>Ohne PC:</b> <a href=\"@SKRIPT@\">"
             "Frontend_Install.sh</a> nach <code>/media/fat/Scripts</code> "
             "kopieren und am MiSTer unter <i>Scripts</i> starten. Dafür "
             "braucht er Internet.",
             "<b>Without a PC:</b> copy <a href=\"@SKRIPT@\">"
             "Frontend_Install.sh</a> to <code>/media/fat/Scripts</code> and "
             "start it on the MiSTer under <i>Scripts</i>. It needs internet "
             "for that.")),
  ("h", ("2. Spiele dazu", "2. Add your games")),
  ("p", ("Jedes System hat seinen Ordner unter <code>games</code>, auf der "
         "SD-Karte oder einer USB-Platte: <code>games/SNES</code>, "
         "<code>games/NES</code>, <code>games/PSX</code> und so weiter. Cores "
         "und Arcade-Spiele holt <b>update_all</b>.",
         "Each system has its folder in <code>games</code>, on the SD card or "
         "a USB drive: <code>games/SNES</code>, <code>games/NES</code>, "
         "<code>games/PSX</code> and so on. <b>update_all</b> fetches cores "
         "and arcade games.")),
  ("h", ("3. Der erste Start", "3. The first start")),
  ("p", ("Dragend fragt nach Sprache, Zeitzone und Covern. Nimm bei den "
         "Covern <i>@T:cl_hintergrund@</i>, dann musst du "
         "nicht auf sie warten. Danach liest es einmal alle Spiele ein. Das "
         "dauert nur beim ersten Mal.",
         "Dragend asks for language, time zone and covers. For the covers, "
         "choose <i>@T:cl_hintergrund@</i>, then you do not have to "
         "wait for them. After that it reads all your games once. This only takes time "
         "on the first start.")),
  ("menue", "haupt", 158),
 ], "start"),
 (("Bedienen und einstellen", "Using it and settings"), [
  ("tabelle", [("Am Pad", "On the pad"), ("Was passiert", "What happens")], [
   [("A", "A"), ("öffnen, Spiel starten", "open, start the game")],
   [("B", "B"), ("zurück", "back")],
   [("X", "X"), ("Menü zum Spiel: Favorit, Infos, Anleitung, Filter und mehr",
                 "menu for the game: favourite, info, manual, filter and "
                 "more")],
   [("Links / Rechts", "Left / right"),
    ("in der Liste eine Seite weiter", "one page on in the list")],
   [("Select + A", "Select + A"), ("Spiel suchen", "search for a game")],
   [("Select + Y", "Select + Y"),
    ("andere Ansicht: Liste, Raster, Galerie, Coverflow",
     "another view: list, grid, gallery, coverflow")],
   [("<span class=\"taste\">Start + Select + L + R</span>",
     "<span class=\"taste\">Start + Select + L + R</span>"),
    ("<b>Spiel verlassen</b>, kurz zusammen halten. Auf der Tastatur F1",
     "<b>leave the game</b>, hold together briefly. On a keyboard F1")]]),
  ("h", ("Einstellungen", "Settings")),
  ("neben", [
   ("p", ("Ganz hinten auf der Hauptseite liegt <i>System</i>. Auf neuen "
          "Karten zeigt es nur das Wichtigste. <i>@T:sys_einf_aus@</i> "
          "bringt den Rest.<br><br>Du weißt nicht, wo etwas steht? "
          "<i>@T:sys_suche@</i> öffnen und ein paar Buchstaben "
          "tippen.<br><br>Ein anderes Aussehen: <i>@T:sys_einf_look@ → "
          "Layout-Pakete</i>.",
          "<i>System</i> is at the very end of the main page. On new cards it "
          "only shows what matters most. <i>@T:sys_einf_aus@</i> brings the "
          "rest.<br><br>Not sure where something is? Open "
          "<i>@T:sys_suche@</i> and type a few letters.<br><br>A different "
          "look: <i>@T:sys_einf_look@ → Layout packages</i>.")),
   ("menue", "einfach", 92)]),
  ("h", ("Wenn etwas nicht klappt", "If something does not work")),
  ("tabelle", [("Was ist los?", "What is wrong?"),
               ("Was hilft", "What helps")], [
   [("Neue Spiele fehlen", "New games are missing"),
    ("<i>System → @T:sys_einf_games@ → @T:sys_rescan@</i>",
     "<i>System → @T:sys_einf_games@ → @T:sys_rescan@</i>")],
   [("Cover fehlen", "Covers are missing"),
    ("<i>System → @T:sys_einf_games@ → @T:sys_boxart_download@</i>",
     "<i>System → @T:sys_einf_games@ → @T:sys_boxart_download@</i>")],
   [("Dragend startet nach einem Update nicht",
     "Dragend does not start after an update"),
    ("im MiSTer-Menü <i>Scripts → Frontend_Rueckfall</i>, das holt die "
     "vorige Version zurück",
     "in the MiSTer menu <i>Scripts → Frontend_Rueckfall</i>, which brings "
     "back the previous version")],
   [("Du willst ins MiSTer-Menü", "You want the MiSTer menu"),
    ("<i>System → @T:sys_quit@</i>. Zurück: <i>Scripts → "
     "Frontend_Start</i>",
     "<i>System → @T:sys_quit@</i>. Back again: <i>Scripts → "
     "Frontend_Start</i>")],
   [("Etwas anderes", "Something else"),
    ("<i>System → @T:sys_einf_system@ → @T:sys_erste_hilfe@</i> sucht die "
     "Ursache",
     "<i>System → @T:sys_einf_system@ → @T:sys_erste_hilfe@</i> looks for "
     "the cause")]]),
  ("merke", ("<b>Mehr lesen:</b> <i>Dragend mit dem PC einrichten</i> zeigt "
             "jeden Schritt mit Bildern, <i>Das Systemmenü erklärt</i> jeden "
             "Punkt. Beide liegen als PDF unter <a href=\"https://@GH@\">"
             "@GH@</a>.",
             "<b>Read more:</b> <i>Setting up Dragend with the PC</i> shows "
             "every step with pictures, <i>The system menu explained</i> every "
             "entry. Both are PDFs at <a href=\"https://@GH@\">@GH@</a>.")),
 ], "bedienen"),
]

TITEL = {
 "de": ("Dragend mit dem PC einrichten",
        "Von der leeren SD-Karte bis zum fertigen MiSTer",
        [("Karte", "Leere Karte? Das Programm macht eine MiSTer-Karte "
                   "daraus."),
         ("Dragend", "Ein Knopf bringt Dragend auf die Karte."),
         ("Verbinden", "Karte in den MiSTer, einschalten, am PC suchen."),
         ("Füllen", "Spiele hinüberziehen, Cover rechnet der PC.")],
        "Seite"),
 "en": ("Setting up Dragend with the PC",
        "From an empty SD card to a finished MiSTer",
        [("Card", "Empty card? The program turns it into a MiSTer card."),
         ("Dragend", "One button puts Dragend on the card."),
         ("Connect", "Card into the MiSTer, switch on, search from the PC."),
         ("Fill", "Drag your games over, the PC computes the covers.")],
        "Page")}


def _menuetext(name, sprache):
    """Ein Menuepunkt genau so, wie Dragend ihn nennt"""
    if os.path.join(REPO, "frontend") not in sys.path:
        sys.path.insert(0, os.path.join(REPO, "frontend"))
    from fe.translations import TRANSLATIONS
    return TRANSLATIONS[name][sprache]


def bauen(sprache, art="pc"):
    n = 0 if sprache == "de" else 1
    titel = art == "pc"
    seiten = {"pc": SEITEN, "obs": OBS, "kurz": KURZ}[art]
    wo = {s[2]: i for i, s in enumerate(seiten, 1 + titel)}

    def t(x):
        s = x if isinstance(x, str) else x[n]
        s = re.sub(r"@S:(\w+)@", lambda m: str(wo[m.group(1)]), s)
        s = re.sub(r"@T:(\w+)@", lambda m: _menuetext(m.group(1), sprache), s)
        for a, b in (("@PC@", PC_LINK), ("@PCV@", PC), ("@GH@", GH),
                     ("@SKRIPT@", SKRIPT)):
            s = s.replace(a, b)
        return s.replace(" & ", " &amp; ")

    def teil(b):
        art = b[0]
        if art == "p":
            return "<p>%s</p>" % t(b[1])
        if art == "h":
            return "<h2>%s</h2>" % t(b[1])
        if art in ("merke", "achtung"):
            return '<div class="merke%s">%s</div>' % (
                " achtung" if art == "achtung" else "", t(b[1]))
        if art == "schritte":
            return "<ol>%s</ol>" % "".join(
                "\n<li><span>%d</span>%s</li>" % (i, t(x))
                for i, x in enumerate(b[1], 1))
        if art == "punkte":
            return "<ul>%s</ul>" % "".join("\n<li>%s</li>" % t(x)
                                           for x in b[1])
        if art in ("bild", "menue"):
            name = "%s_%s_%s" % ("pc" if art == "bild" else art, b[1],
                                 sprache)
            return ('<img class="bild" src="_anleitung_assets/%s.png" alt="" '
                    'style="width:%dmm">' % (name, b[2]))
        if art == "neben":
            return '<div class="neben"><div>%s</div>%s</div>' % tuple(
                map(teil, b[1]))
        if art == "paar":
            return '<div class="paar">%s</div>' % "".join(map(teil, b[1]))
        kopf = "".join("<th>%s</th>" % t(x) for x in b[1])
        return "<table><tr>%s</tr>%s</table>" % (kopf, "".join(
            "\n<tr>%s</tr>" % "".join("<td>%s</td>" % t(z) for z in zeile)
            for zeile in b[2]))

    name, unter, karten, seite = TITEL[sprache]
    if not titel:
        name = (("OBS einrichten", "Setting up OBS") if art == "obs" else
                ("Dragend: Kurzanleitung", "Dragend: quick guide"))[n]
    fuss = ('<div class="fuss"><span>%s</span><span>Dragend %s &middot; '
            'Dragend PC %s</span><span>%s %%d / %d</span></div>'
            % (GH, VERSION, PC, seite, len(seiten) + titel))
    raus = ['<!DOCTYPE html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">'
            '\n<!-- Erzeugt von tools/pc_anleitung_erzeugen.py. Dort aendern, '
            'nicht hier. -->\n<title>%s</title>\n<style>%s</style>\n</head>\n'
            '<body>' % (sprache, name, STIL)]
    if titel:
        raus.append(
            '<div class="page"><div class="inhalt titel" style="top:0">\n'
            '<img class="logo" src="_anleitung_assets/logo_zeichen.png" alt="Dragend">\n'
            '<h1>%s</h1>\n<div class="unter">%s</div>\n<div class="fassung">'
            'Dragend %s &middot; Dragend PC %s</div>\n<div class="karten">%s</div>'
            '\n<div class="verz">%s</div>\n</div>%s</div>' % (
                name, unter, VERSION, PC,
                "".join("\n<div><span>%d</span><b>%s</b>%s</div>" % (i, a, b)
                        for i, (a, b) in enumerate(karten, 1)),
                "".join("\n<div>%s<span>%d</span></div>" % (t(s[0]), wo[s[2]])
                        for s in SEITEN), fuss % 1))
    for i, (kopf, teile, _k) in enumerate(seiten, 1 + titel):
        raus.append(
            '<div class="page"><div class="kopf"><div class="nr">%d</div>'
            '<h1>%s</h1><img src="_anleitung_assets/logo_zeichen.png" alt=""></div>\n'
            '<div class="inhalt">\n%s\n</div>%s</div>' % (
                i, t(kopf), "\n".join(map(teil, teile)), fuss % i))
    return "\n\n".join(raus) + "\n</body>\n</html>\n"


def main():
    schlecht = 0
    for (art, s), (datei, _pdf) in DATEIEN.items():
        p, neu = os.path.join(DOCS, datei), bauen(s, art)
        if "--pruefen" in sys.argv:
            with open(p, encoding="utf-8") as f:
                if f.read() != neu:
                    print("veraltet:", datei)
                    schlecht = 1
            continue
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(neu)
        print(datei)
    return schlecht


if __name__ == "__main__":
    sys.exit(main())
