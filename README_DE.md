# Dragend — MiSTer Custom Frontend v5.5

**Von Dragrem2K**, mit Beiträgen von **TheRealSuTefan** und **Dfense**.

🇬🇧 **[English version](README.md)** · 📖 [Handbuch](docs/HANDBUCH.md) ·
⚡ **[Kurzanleitung, zwei Seiten (PDF)](docs/Dragend_Kurzanleitung.pdf)** ·
🔰 **[Dragend mit dem PC einrichten (PDF)](docs/Dragend_mit_dem_PC.pdf)** ·
🧭 [Das Systemmenü erklärt (PDF)](docs/Dragend_System_erklaert.pdf) ·
📝 [Changelog](CHANGELOG.md)

Ein Spiele-Browser für den MiSTer FPGA: Boxart, Spielinfos, Gamepad- und
Tastatursteuerung, Hintergrundmusik, CRT und HDMI gleichwertig. Reines
Standard-Python, keine einzige zusätzliche Abhängigkeit auf dem MiSTer.

**⬇ Am einfachsten mit dem PC:** [Dragend PC](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9)
laden, SD-Karte einstecken, *Dragend auf die Karte bringen* drücken. Die
[Anleitung](docs/Dragend_mit_dem_PC.pdf) zeigt jeden Schritt, auch mit einer leeren Karte.

**Oder in drei Schritten am MiSTer:** [`Frontend_Install.sh`
herunterladen](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh), nach `/media/fat/Scripts/` kopieren, am MiSTer
*Scripts → Frontend Install* ausführen – den Rest lädt und installiert es
selbst ([Einzelheiten](#installieren-eine-datei-ein-klick)).

<p align="center">
  <img src="screenshots/preview_13_haupt_kachelwand.png" width="420" alt="Hauptseite als Kachelwand">
  &nbsp;&nbsp;
  <img src="screenshots/preview_2_spieleliste.png" width="420" alt="Spieleliste mit Cover">
</p>
<p align="center">
  <img src="screenshots/preview_9_liste_raster.png" width="280" alt="Rasteransicht">
  &nbsp;
  <img src="screenshots/preview_12_galerie_flow.png" width="280" alt="Coverflow">
  &nbsp;
  <img src="screenshots/preview_11_spiel_info.png" width="280" alt="Spiel-Steckbrief">
</p>
<p align="center">
  <img src="screenshots/preview_16_town_tafel.png" width="280" alt="Dragend Town: die Tafel">
  &nbsp;
  <img src="screenshots/preview_17_town_fenster.png" width="280" alt="Dragend Town: das Town-Fenster">
  &nbsp;
  <img src="screenshots/preview_18_weihnachten.png" width="280" alt="Weihnachts-Deko mit Schnee">
</p>
<p align="center">
  <img src="screenshots/preview_22_menue_kacheln.png" width="280" alt="Das Menü auf X als Kacheln">
  &nbsp;
  <img src="screenshots/preview_23_erfolge.png" width="280" alt="Erfolge eines Spiels als Abzeichen">
  &nbsp;
  <img src="screenshots/preview_24_hintergrund.png" width="280" alt="Hauptseite mit eigenem Hintergrundbild">
</p>
<p align="center">
  <img src="screenshots/preview_20_systemmenue.png" width="420" alt="Das neu geordnete Systemmenü">
</p>
<p align="center">
  <img src="screenshots/preview_21_ladebilder.png" width="860" alt="Zehn Ladebildschirme im Stil der Systeme">
</p>
<p align="center"><sub>Hauptseite als Kachelwand, Spieleliste, Raster, Coverflow, Steckbrief, Dragend Town (Tafel und Town-Fenster), die Weihnachts-Deko, das Menü auf X, Erfolge, ein eigenes Hintergrundbild, das Systemmenü und die zehn Ladebildschirme (dort steht das Cover des Spiels, hier ein erfundenes). Alle Bilder direkt aus dem Programmcode gerendert (<code>tools/screenshots_bauen.py</code>); Cover, Namen, Nachrichten und Spielstände sind Platzhalter.</sub></p>

---

## Neu in v5.5

Siebzehn Builds seit v5.4 (456–472). Das Wichtigste —
alles Weitere im [Changelog](CHANGELOG.md):

- **Sofort weiterspielen:** Dragend merkt sich beim Verlassen eines Spiels die
  Stelle samt Bild. Beim nächsten Start geht es genau dort weiter, auch wenn
  der MiSTer dazwischen aus war. Für NES, SNES, PlayStation, Game Boy, Game
  Boy Advance und Master System.
- **Eigene Tasten und Einstellungen für ein einzelnes Spiel**, eingeschaltet
  im Kontextmenü. Spielstände und Erfolge bleiben dieselben.
- **Neue Ladebildschirme:** zehn kleine Szenen im Stil des Systems, mit dem
  Cover des Spiels.
- **Neues Systemmenü:** 15 Gruppen mit klaren Namen, keine länger als zwölf
  Zeilen, dazu **„Einstellung suchen“**. „Was macht das?“ gibt es jetzt auch
  auf Englisch.
- **Dragend-OSD (Beta):** Dragend ersetzt auf Wunsch das Menü des MiSTer, ist
  nach dem Einschalten gleich da und zeigt HDMI und Röhre gleichzeitig. Der
  Installer fragt danach, Vorgabe bleibt die normale Variante.
- **Schneller:** Das Menü steht nach dem Einschalten früher, und das Raster
  blättert beim Halten der Taste flüssiger.
- **Dragend-Town übersichtlicher:** Chat und das, was passiert, stehen
  getrennt.
- **Dragend-Town am PC:** ein kleines Fenster zeigt, wer online ist und was er
  macht ([`pc_tools/`](pc_tools/README.md)).
- **Behoben:** Der Installer beschädigt keine fremden Programme mehr, die im
  Ordner `Scripts` liegen, und ein Skript aus dem MiSTer-Menü kann den MiSTer
  nicht mehr blockieren.

## Neu in v5.4

Fünfundvierzig Builds seit v5.3 (411–455). Das Wichtigste —
alles Weitere im [Changelog](CHANGELOG.md):

- **Schneller da:** Beim Einschalten steht das Bootlogo schon nach gut zwei
  Sekunden statt eines schwarzen Schirms, und das Menü kommt zuerst; alles
  andere startet danach. Das Blättern in Raster, Galerie und Coverflow ist
  flüssiger, Arcade öffnet schneller.
- **Aufräumen am MiSTer:** **Spiele löschen** (auch Arcade, mit Papierkorb,
  ab Werk aus), **Cover ohne Spiel** finden und **ROM-Ordner suchen**, die
  anders heißen oder woanders liegen.
- **Einrichten ohne Warten:** Boxarts und Miniaturen laden im Hintergrund,
  während du schon stöberst. Pads sind so belegt wie im MiSTer-OSD.
- **Zusammen spielen:** **Netplay** mit misternetplay, eingerichtet mit dem
  Pad, mit einer Liste der offenen Räume. In der Town dazu **gemeinsame
  Wertungen**, der **Ticker** und das **Retro-Quiz des Tages**.
- **Attract-Modus mit echtem Gameplay**, auf Wunsch nur aus bestimmten
  Systemen. Die **Vorführung** zeigt jetzt alles, in neun Kapiteln.
- **Ein Bild für Spiele ohne Cover**, **Ähnliche Spiele** im Kontextmenü und
  der Filter „nie gespielt“. Die Heft-Tests von **kultboy.com** laufen jetzt
  mit dem Einverständnis des Betreibers.

<details>
<summary><b>Ältere Versionen: v5.3, v5.2, v5.1 und v5.0</b></summary>

### Neu in v5.3

Vierzig Builds seit v5.2 (371–410). Das Wichtigste in sechs Zeilen —
alles Weitere im [Changelog](CHANGELOG.md):

- **Dragend Town:** der MiSTer im Discord — wer gerade was spielt,
  RA-Erfolge, Netplay-Suche. Mit dem eigenen **Town-Bot** dazu eine
  Live-**Tafel**, Bestenlisten, „2 online“ auf der Hauptseite, das
  **Town-Fenster** zum Lesen und Schreiben am Fernseher und **Post**
  von Spieler zu Spieler; von überall erreichbar über Tailscale Funnel.
  Anleitungen als PDF für [Betreiber](docs/Dragend_Town_Einrichtung.pdf)
  und [Mitspieler](docs/Dragend_Town_Mitspieler.pdf).
- **Verwaltung im Browser:** Spiele umbenennen, verschieben, löschen und
  hochladen, Cover zuordnen, Statistik, Miniaturen — vom Handy oder PC
  aus. Die **Handy-Seite** sucht in allen Spielen und startet sie am
  Fernseher (QR-Code im Systemmenü). Dazu **Dragend PC** für Windows (eigenes Release, siehe unten).
- **Pads und OSD:** Pads folgen der OSD-Belegung, L+R+Start+Select führt
  mit jedem Pad zurück (wahlweise L+R+L2+R2), kein Hängen im OSD ohne
  Tastatur, **Update All aus dem OSD** (Dragend wartet), Netzwerk &
  Bluetooth unter System → Netzwerk & Stream.
- **RetroAchievements:** Ton und Hardcore-Modus, NES und SNES über den
  RA-Core; **Arcade** mit einer Zeile je Spiel, ein **Ladebildschirm je
  System**, die Hauptseite zählt Spiele statt Dateien.
- **Schneller:** die Spieleliste beim Halten der Taste, das erste eigene
  Bild kommt beim Einschalten rund eine halbe Sekunde früher; der
  Weihnachts-Schnee läuft in C und pausiert beim Blättern.
- **Erste Hilfe** kennt SMW-Hacks, Zelda-Randomizer und Pads im
  Xbox-Modus; die **Kultboy**-Tests gehen über mehrere Heftseiten.

### Neu in v5.2

Zweiunddreißig Builds seit v5.1 (339–370). Das Wichtigste in sechs
Zeilen — alles Weitere im [Changelog](CHANGELOG.md):

- **Deine Daten in Sicherheit:** **Spielstände sichern** auf USB oder
  NAS (auf Wunsch jede Woche, einzeln zurückspielen mit Rückfrage),
  **Sicherung & Umzug** für alle Einstellungen, **Vorige Version
  zurückholen** und **Fehler melden** — unter System → Sicherung & Hilfe und Start & Updates.
- **Schneller ins Frontend:** das MiSTer-Menü ist beim Einschalten nur
  noch etwa **2 Sekunden** zu sehen (vorher 3,7), der Weg zurück aus dem
  Spiel ist kürzer, und das Hängenbleiben im OSD danach ist behoben.
- **Die Zeitmaschine:** eine Kategorie nach Erscheinungsjahr, mit
  Reise-Effekt. Dazu **eigene Wertungen im Heft-Stil** („Old but Gold“)
  und die **Heft-Tests von kultboy.com** im Kontextmenü.
- **Ein Eintrag je Titel** mit Versionswahl, ein **ROM-Wächter**, der
  neue Spiele nach 2–3 Sekunden zeigt, und eine **Arcade-Prüfung**, die
  sagt, warum ein Spiel nicht startet.
- **Die Vorführung** in neun Kapiteln startet jetzt selbst ein Spiel,
  blättert in der Anleitung und reist mit der Zeitmaschine. Dazu der
  **MiSTer-Hintergrund in Dragend-Optik** und die **Weihnachts-Deko**.
- **Verständlich:** jeder Punkt im Systemmenü erklärt — als PDF und
  direkt im Menü („Was macht das?“) —, dazu die **Speicherplatz**-Übersicht.
  Neue Lizenz: **GPL-3.0-or-later**.

### Neu in v5.1

Zwanzig Builds seit v5.0 (319–338). Das Wichtigste in sechs Zeilen —
alles Weitere im [Changelog](CHANGELOG.md):

- **Die Computer mit Spielen:** C64 (One-Load), Amiga (AmigaVision und
  ADF-Disketten), Amstrad CPC und DOS (0MHz) als eigene Kategorien mit
  Gerätefoto und Abzeichen — dazu ein **Computer-Check**, der sagt, was
  fehlt.
- **Per Pad zurück aus dem Spiel:** Start+Select+L+R am Nintendo-Pad,
  auch wenn MiSTer den Controller sperrt. Dazu ein **Controller-Test**,
  der jede gedrückte Taste zeigt.
- **Schnell und ruhig:** Start in **1,9 Sekunden** bei 41.397 Spielen
  (Bench 24), Seitenwechsel ohne Vollbild, kein Pad-Hänger in den ersten
  Sekunden, und ein erster Start auf einer frischen Karte, den man sieht.
- **Scrollgeschwindigkeit bis 4x** — auf 3x und 4x springt ein
  gehaltener Schritt mehrere Zeilen.
- **Attract-Modus zum Bedienen:** nur Spiele mit Cover, OK startet das
  gezeigte Spiel, links/rechts wechselt das System. Dazu ein
  **Bootlogo zum Aussuchen** und **RetroAchievements-Auszeichnungen**
  direkt in der Liste.
- **Boxart-Download ohne fremden Spiegel:** was Update All schon
  geliefert hat, wird erkannt und nicht noch einmal geladen. Neu: eine
  **Einsteiger-Anleitung** als PDF.

### Neu in v5.0

Vierundvierzig Builds seit v4.9 (275–318). Das Wichtigste in sechs
Zeilen — alles Weitere im [Changelog](CHANGELOG.md):

- **Die Hauptseite hat sechs Ansichten** statt drei: zu Liste, Raster
  und Galerie kommen **Kachelwand**, **Dashboard** und **Karussell**
  (nur HDMI). Dazu **20 freigestellte Gerätefotos** als Kategoriebild —
  Kategorien ohne Foto behalten ihr Abzeichen.
- **Die Spieleliste hat vier:** der **Coverflow** steht jetzt
  gleichberechtigt neben der klassischen Galerie — das gewählte Cover
  groß in der Mitte, die Nachbarn kleiner daneben.
- **Der Steckbrief eines Spiels** (Kontextmenü → *Infos*): Cover,
  Daten, Spielzeit und Beschreibung auf einer Seite.
- **Core-Verwaltung:** eine Übersicht aller installierten Cores mit
  Alter, eine Core-Fassung **pro Spiel**, und beim Start die Wahl
  zwischen Standard-, RetroAchievements- und **Netplay**-Core.
- **Gehaltene Tasten stauen sich nicht mehr:** zehn Drücker werden ein
  Sprung. Ein Richtungswechsel brauchte vorher bis zu 424 ms, jetzt
  81 ms — am Gerät gemessen (Bench, Abschnitt M).
- **Der Bench drückt selbst.** Abschnitt M spielt echte Tastendrücke
  durch den echten Eingabeweg, statt den Index zu setzen und zu
  zeichnen — gemessen wird damit, was beim Drücken passiert.

</details>

## Installieren: eine Datei, ein Klick

1. **[`Frontend_Install.sh` herunterladen](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)** – eine
   einzige kleine Datei. (Oder aus dem Repository:
   [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh), Rechtsklick →
   *Speichern unter*.)
2. Nach `/media/fat/Scripts/` kopieren — per WinSCP oder mit der SD-Karte
   am PC.
3. Auf dem MiSTer: **Scripts → „Frontend Install"** ausführen.

Das Skript lädt alles Weitere selbst, richtet den Autostart ein und
startet das Frontend am Ende von allein. Kein SSH, kein Entpacken.

**Update:** dasselbe Skript noch einmal ausführen. Boxart, Musik und
Einstellungen bleiben unangetastet.

**Deinstallieren:** `Frontend_Uninstall.sh` — der MiSTer ist danach exakt
wie vorher. Es wird nichts am System verändert, kein Kernel, kein Image.

Ohne Internet am MiSTer, per SSH, oder von Hand: siehe
[Dragend mit dem PC einrichten (PDF)](docs/Dragend_mit_dem_PC.pdf), Seite 14.

### Dragend-OSD (Beta): Dragend statt des MiSTer-Menüs

Der Installer fragt beim ersten Mal, wie Dragend laufen soll:

- **Normal** (Vorgabe): Dragend startet über dem MiSTer-Menü, wie bisher.
- **Dragend-OSD (Beta):** Dragend ersetzt das Menü. Nach dem Einschalten kommt
  gleich Dragend, das MiSTer-Menü hat Dragends Aussehen, und auf Wunsch laufen
  **HDMI und Röhre gleichzeitig**, jede in eigener Auflösung.

Schon installiert? Dann **System → Start & Updates → Dragend-OSD (Beta)**, dort
geht es auch wieder aus. Ganz entfernen: **Scripts → Frontend_OSD_Beta**, danach
ist alles wie vorher.

> **Es ist eine Beta:** neu und auf wenigen Geräten geprüft. `MiSTer` und
> `menu.rbf` bleiben unverändert auf der Karte. Kommt das Dragend-OSD einmal
> nicht hoch, startet beim nächsten Mal von selbst das Original. Notfall am PC:
> den Ordner `dragend_osd` auf der SD-Karte löschen.

Mehr dazu im [Handbuch, Abschnitt 3b](docs/HANDBUCH.md#3b-dragend-osd-beta-build-467).

### Zusatzprogramm für den PC: Dragend PC

**[Dragend-PC.exe herunterladen](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9)** – Dragend PC hat ein **eigenes
Release** (*Dragend PC pc-v2.9*), getrennt von Dragend selbst: unter
*Releases* das mit „pc-v“ im Namen. Eine einzelne Datei, ohne Installation. Für Linux
liegt dort `Dragend-PC-Linux.tar.gz` (Beta).

<p align="center">
  <img src="docs/_anleitung_assets/pc_erfolge_de.png" width="49%" alt="Dragend PC: Erfolge">
  <img src="docs/_anleitung_assets/pc_karte_de.png" width="49%" alt="Dragend PC: Einrichten">
</p>

- **Mit der SD-Karte im PC:** eine leere Karte vorbereiten, Dragend darauf bringen,
  Cover laden und Miniaturen rechnen, Spielstände sichern.
- **Übers Netz:** Spiele hinaufladen und patchen, Cover laden und tauschen, Dateien verwalten,
  sichern, update_all starten.
- **Neu in 2.2:** alle RetroAchievements mit Icons, Spielanleitungen vom MiSTer
  lesen, Heft-Tests bei Kultboy öffnen.
- **Dazu:** Stream-Overlay bedienen, Dragend Town, Statistik und eigene Wertungen.

Es findet den MiSTer im Heimnetz von selbst; am MiSTer dafür *System → Netzwerk & Stream → Verwaltung im
Browser* einschalten. Kein SSH, kein Passwort. Anleitung:
[als PDF](docs/Dragend_mit_dem_PC.pdf), ausführlich im Handbuch 13k.

### Empfohlen: Boxarts, Screenshots und Anleitungen über Update All

Am besten passen zum Frontend die Bilder und Anleitungen, die **Update
All** mitbringt. Dort unter *Settings → Extra Content* die
**Game Artwork DBs** (Cover, Screenshots, Titelbilder) und die
**Anleitungen** (Manuals) auswählen – die Namen der Einträge können je
nach Fassung von Update All etwas anders lauten. Alles landet unter
`/media/fat/docs/<System>/`, genau dort, wo Dragend es von selbst
findet:

- **Cover** erscheinen in jeder Ansicht, ohne Kopieren oder Umbenennen.
- **Screenshots und Titelbilder** schaltet R2 beim markierten Spiel durch.
- **Anleitungen** öffnet das Kontextmenü (X am Pad, F1) mit *Anleitung
  anzeigen*.
- Aus denselben Ordnern kommen **Jahr, Genre, Spieleranzahl** und die
  **Beschreibungen**.

Die Dateinamen passen zu den MiSTer-Sammlungen, und Update All hält sie
aktuell. Was dann noch fehlt, holt *System → Cover & Spieldaten → Cover nachladen* aus dem Netz – Gefundenes wird nicht noch einmal geladen.
Ein Muss ist Update All nicht: eigene Cover haben immer Vorrang.

---

## Funktionen

### Sammlung

| | |
|---|---|
| **Ansichten** | Spieleliste: Liste, Raster, Galerie, Coverflow. Hauptseite: dieselben ersten drei, dazu Kachelwand, Dashboard und Karussell — getrennt einstellbar, umschaltbar mit F10 / Select+Y. Auf der Röhre: Liste, Raster, Galerie |
| **Listen-Feinschliff** | Scrollgeschwindigkeit als Zahl (0,5x bis 4x, nie schneller als dein Gerät zeichnen kann), Ordner vor oder hinter den Spielen, Favoriten zuerst, Spielzahl am Ordner („Hacks [412]“) |
| **Große Rasterkacheln** | Zehn Kacheln à 270×361 statt einundzwanzig à 176×235. Zurück zum kleinen Raster mit `touch /media/fat/frontend/raster_klein` |
| **Boxart & Spielinfos** | Eigene Sammlung unter `art/`, dazu die Datenbank unter `/media/fat/docs`, falls vorhanden. Download-Skript liegt bei |
| **Spielbeschreibungen** | Deutscher Text neben dem Cover in der Galerie |
| **Filter** | Nach Genre, Jahr, Spielerzahl und Entwickler (Tab / Select+L2+R2), je Kategorie merkbar — mit automatischem oder **eigenem Namen** |
| **Hauptseite einrichten** | Reihenfolge und Sichtbarkeit der Kategorien selbst bestimmen. „System“ bleibt immer, zuletzt |
| **Suche** | Tippen filtert die Liste sofort |
| **Kontextmenü** | **F1** oder **X** am Pad zeigt, was hier gerade geht — Favorit, durchgespielt, ausblenden, suchen, filtern, zu Buchstabe springen, Ansicht, Zufall. Alles davon gab es schon, nur über sieben verschiedene Tasten verteilt |
| **Tastenlegende** | Unten rechts neben Uhr und Netzwerksymbol: „A:Öffnen  B:Zurück  X:Menü  Y:Musik“, in den Listen neben der Zahl und mit „L2:Favorit“. Auf HDMI, und sie weicht jeder Meldung |
| **Einträge ausblenden** | Einzelne Spiele, ganze Ordner oder eine Kategorie aus der Anzeige nehmen. Auf der Karte wird nichts angefasst, und eine Übersicht holt alles zurück |
| **Listen-Bereinigung** | Boot-Dateien, Beta/Proto/Hack-Tags und doppelte Regionen fallen beim Einlesen weg — beste Region gewinnt. Dazu auf Wunsch „nur Spiele mit Datenbank-Treffer“ |
| **`gamelist.xml`** | Hast du dein ROM-Verzeichnis mit Skraper gepflegt, wird die Datei gelesen: Jahr, Genre, Spielerzahl, Hersteller, Beschreibung, Cover. Ohne Einstellung, und deine eigenen Daten haben immer Vorrang |
| **Favoriten & Sammlungen** | Eigene Listen quer über alle Systeme — **einschließlich der Favoriten, die du im MiSTer-OSD markiert hast** (eine Liste, zwei Quellen; in deine Favoritendatei wird nichts geschrieben) |
| **Zuletzt gespielt** | Eigene Kategorie, sortiert nach letztem Start |
| **ZIP-Archive** | ROMs in Archiven werden gefunden und gestartet, ohne je etwas zu entpacken |
| **Ordner mit einem Spiel** | Werden aufgelöst — wichtig bei PSX, Mega CD und Saturn, wo jedes Spiel in einem eigenen Ordner liegt |
| **Mehrteilige Spiele** | „Spiel (Disc 1/2/3)“ wird **ein** Eintrag; beim Starten fragt das Frontend, welche Disc. Nur bei mindestens zwei Teilen im selben Ordner mit demselben Restnamen — zwei Fassungen bleiben zwei Einträge |
| **Anleitung zum Spiel** | Liegt unter `/media/fat/docs/<Core>/` eine Anleitung (PDF, Text, Markdown), zeigt das Kontextmenü **Anleitung anzeigen** — dargestellt mit MiSTers eigenem Betrachter. Der Punkt erscheint nur, wenn es wirklich eine gibt |
| **ROMs auf NAS/USB** | Netzlaufwerke und USB-Nummern über 5 werden dynamisch gefunden |
| **NFC-Tags** | Zaparoo wird erkannt und gestartet; das Frontend nennt dir den Befehl für den Tag. In Zaparoos Ordner wird nichts geschrieben |
| **Speicher-Wächter** | Stick eingesteckt? Das Frontend sagt es — und liest auf Wunsch **nur das Geänderte** nach statt alles |
| **ROM-Wächter** | Legst du im laufenden Betrieb per WinSCP oder MiSTer Companion ein ROM dazu oder nimmst eines weg, liest Dragend **nur das betroffene System** nach, sobald nichts mehr kopiert wird. Abschaltbar |
| **Spiele löschen** | Auch Arcade: X auf dem Spiel, erst in einen Papierkorb, jederzeit zurückholbar. Spielstände und ZIPs, die ein anderes Spiel braucht, bleiben. Ab Werk aus |
| **Aufräumen** | Findet Cover und Miniaturen von Spielen, die es nicht mehr gibt, mit Anzahl und Größe je System. Gelöscht wird nichts von selbst |
| **ROM-Ordner suchen** | Findet Spieleordner, die anders heißen („Super Nintendo“) oder woanders liegen, und fragt bei jedem nach. Verschoben wird nichts |

### Persönliches

| | |
|---|---|
| **Trophäenraum** | Profil-Bildschirm: meistgespieltes Spiel, Lieblingssystem, Erfolgs-Zähler |
| **Jahresrückblick** | Statistik für das laufende Kalenderjahr |
| **Spielzeit-Tracker** | Wie lange, wie oft, wann zuletzt — pro Spiel und pro System |
| **Top-10-Listen** | Nach Spielzeit, Startzahl, Systemen |
| **Zeitmaschine** | Jahr am Drehrad wählen, und Dragend zeigt die Spiele aus genau diesem Jahr – alle zusammen, je System und deine Wertungen von damals. Die Jahre werden nur einmal gelesen und gemerkt. „Zurück in die Gegenwart“ mit einem Druck. Beim Reisen Blitz, Wirbel und Zeitreise-Sound (abschaltbar, jede Taste überspringt). Kostet nichts, solange man nicht reist |
| **Heft-Tests von kultboy.com** | Zu jedem Spiel die Tests aus den alten Magazinen: Liste mit Heft, Ausgabe und Wertung, dazu die **gescannte Heftseite** mit Zoom – online auf Knopfdruck, nichts wird gespeichert. Schalter, Vorgabe AUS |
| **Eigene Wertungen** | Wie früher im Heft: Spielspaß in Prozent, auf Wunsch Grafik, Sound/Musik, Steuerung je nach Gerät, Stempel „Dragend-Hit“ ab 85 %. Kurze Frage nach dem Spielen (A speichert, B später), Kurzfazit, Zweitmeinung, „damals – heute“, Testarchiv je System, ein **Monatsheft** und Export als CSV. **Abschaltbar — und nach einem Update erst einmal aus** |
| **RetroAchievements** | Fortschritt, Erfolge zu jedem Spiel (Menü auf X), Popup bei neuen Erfolgen |
| **Durchgespielt & eigene Erfolge** | Auch für Spiele ohne RA-Unterstützung |
| **Easter Eggs & Frontend-Level** | Versteckte Erfolge, Jubiläums-Hinweise, saisonale Dekorationen |
| **Zufalls-Zock** | Zieht zufällig Spiele, die du noch nicht gespielt hast – auf Wunsch nur aus den Systemen, die du auswählst |
| **Ziehung mit Ton** | Beim Ziehen laufen die Titel wie auf einem Rad, dazu ein Ziehungssound — Dauer 1–5 s einstellbar oder ganz aus |

### Anzeige & Ton

| | |
|---|---|
| **CRT (15 kHz) und HDMI** | Beide mit eigener Optik und eigenem Layout, nicht als Nebeneffekt |
| **Hochkant (TATE)** | Eigene Aufteilung für gedrehte Bildschirme — die Kachelgröße wird gerechnet, nicht gesetzt |
| **Theme-Editor** | Farben im laufenden Betrieb ändern und speichern, ohne Datei von Hand |
| **Themes** | Farbschemata, Akzentfarbe, einstellbarer Bildrand |
| **System-Artbox** | Im Kategorien-Menü steht rechts das Logo des markierten Systems — die Logos liegen bei |
| **Attract-Modus** | Bildschirmschoner mit Cover-Schau, auf Wunsch mit echtem Gameplay und nur aus gewählten Systemen; Verzögerung 30 s bis 15 min |
| **Boot-Animation** | Eigenes Startvideo oder die eingebaute D-Pad-Animation |
| **Musik** | Eigene MP3s oder Rainwave-Internetradio (fünf Sender), gemeinsamer Lautstärkeregler |
| **Navigations-Sounds** | Selbst erzeugte Klänge, abschaltbar |
| **MiSTers eigene Schriften** | Die `.pf`-Zeichensätze aus `/media/fat/font` werden gelesen und im Frontend benutzt — dieselbe Schrift wie im OSD |
| **Lochmasken** | MiSTers eigene `.png`-Masken als Gitter über das Bild, vier Stärken |
| **Hintergrundbilder** | Eigene Bilder hinter der Liste, abgedunkelt und zugeschnitten; mehrere werden durchgeschaltet |
| **Feinheiten** | Scrollbalken rechts, Akzentbalken je Zeile, Haarlinie zur Coverspalte, Akzentstrich über der Liste — in einem Schalter zusammengefasst, Kosten gemessen (+0,04 ms je Scrollschritt) |
| **CRT-Testbild** | Zum Einstellen von Geometrie und Schärfe |

### Technik & Bedienung

| | |
|---|---|
| **Sprache** | Deutsch / Englisch, jederzeit umschaltbar |
| **Eigene Tastenbelegung** | Tastatur und Joypad frei belegbar |
| **Autostart** | An/aus, jederzeit im Menü |
| **Stream-Overlay für OBS** | Zeigt Spiel, Cover und Musiktitel im Browser; jede Zeile einzeln abschaltbar, Spieltitel inbegriffen. Die **Erfolgs-Einblendung** zeigt neue RA-Erfolge sofort — mit Warteschlange, zählenden Punkten und eigener Ecke. Dazu die **Erfolgs-Wand**: alle Erfolge des laufenden Spiels als Raster, die frisch freigeschaltete Kachel blitzt auf, und auf Wunsch läuft sie in einem festen Ausschnitt durch. Daneben kann das **Cover des laufenden Spiels** stehen — oben, unten, links oder rechts |
| **Für Streamer** | **Tasten-Anzeige** mit einem Pad im Stil des Systems, **Timer** und **Todeszähler** je Spiel, bedient am Handy oder am Pad, und der **Twitch-Chat** entscheidet im Zufalls-Zock, was gespielt wird |
| **Uhrzeit** | MiSTer hat keine Batterieuhr; das Frontend holt die Zeit per SNTP, die Zeitzone stellst du einmal in halben Stunden ein |
| **Miniaturen vorbereiten** | Cover einmalig vorberechnen, damit nichts mehr nachlädt |
| **Dragend PC** | Zusatzprogramm für Windows, als Beta auch für Linux: Dragend auf die SD-Karte bringen, eine neue Karte vorbereiten, Karte prüfen, Miniaturen am PC rechnen, Spielstände sichern (auch übers Netz), Cover tauschen, Cover- und ROM-Ordner hochladen, Dateien auf dem MiSTer verwalten, update_all starten, ROMs patchen, RetroAchievements ansehen, Cover, Screenshots, Titelbilder und Spielanleitungen für ein System oder ein einzelnes Spiel laden, Spielanleitungen lesen, das Stream-Overlay bedienen, Dragend Town, Statistik — [Download: eigenes Release pc-v2.9](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9) (`pc_tools/`) |
| **Dragend Town** | Chat und Post am Fernseher, seit Build 477 auch ohne Discord. Auf Wunsch in Discord melden, was du spielst, RA-Erfolge und Netplay-Suche; mit dem Town-Bot dazu eine Live-Tafel, Bestenlisten, die Tafel am Fernseher, Town-Fenster, Post und gemeinsame Wertungen (Town-Wertung, Meinungskasten, Geschmacksvergleich) (`town_bot/`). Am PC zeigt ein kleines Fenster, wer online ist, und man kann mitschreiben ([`pc_tools/`](pc_tools/README.md)) |
| **Netplay** | Mit misternetplay übers Internet zusammen spielen (NES, SNES, Game Boy): Einrichten mit dem Pad über die Town oder per Script, offene Räume sehen und beitreten. Spiele verteilt Dragend nicht. [Anleitung für Mitspieler](docs/Dragend_Netplay_Mitspieler.pdf). |
| **C-Modul** | `libdragend.so` rechnet die Bildskalierung 100-fach schneller. Optional; fehlt sie, rechnet Python weiter |
| **Bildwächter** | Holt das Bild zurück, wenn MiSTer den Bildspeicher neu einrichtet und die Linux-Konsole durchscheint (Kernel 6.18) |
| **Miniaturen als JPEG** | Große Miniaturen werden platzsparend abgelegt — Ordner öffnen sich merkbar schneller |
| **Schutz beim Einlesen** | Symlink-Schleifen und zu tiefe Verschachtelungen werden erkannt statt endlos verfolgt |
| **`update_all` aus dem Menü** | Startet das vorhandene Skript; die Beschriftung nennt den letzten Lauf („vor 23 Tagen“) |
| **Sofort weiterspielen** | Dragend merkt sich beim Verlassen die Stelle samt Bild und macht dort weiter, auch nach dem Ausschalten. NES, SNES, PSX, Game Boy, GBA, Master System |
| **Eigene Einstellungen je Spiel** | Tasten, Filter und Core-Optionen nur für ein einzelnes Spiel, einzuschalten im Kontextmenü. Spielstände und Erfolge bleiben |
| **Core-Browser** | Je System die Core-Fassung wählen, mit Warnung, wenn die gewählte Datei von `update_all` gelöscht wurde |
| **Core-Updates: was ist neu** | Nach einem `update_all`-Lauf: welche Cores neu sind, geändert oder weg. Das Protokoll von `update_all` wird dafür **nicht** gelesen — verglichen wird der Stand der Core-Ordner vorher und nachher, und der ist richtig, egal in welcher Fassung `update_all` vorliegt |
| **Bericht über sich selbst** | `--show` schreibt auf, was drin ist, wie es eingestellt ist und wie schnell es läuft — als Datei in `/tmp` — und zeigt danach die Vorführung |
| **Vorführung** | System → Info → Vorführung (oder `--demo`): Dragend in neun Kapiteln — Präsentationsseiten und die **echten Bildschirme**: Sammlung, alle Farbschemata als Mini-Oberfläche, Einstellungen in sechs Gruppen, die **am Gerät gemessene** Geschwindigkeit je Ansicht, deine Zahlen. Rechts/A weiter, links/B zurück, B halten beendet |
| **Paket-Prüfung** | Ein halb eingespieltes Update endet in einer Anleitung, nicht in einem Absturz |

Alles ausführlich: **[Handbuch](docs/HANDBUCH.md)**.

---

## Bedienung, kurz

| Taste | Pad | |
|---|---|---|
| Pfeiltasten | D-Pad | Navigieren |
| **F1** | **X** | **Kontextmenü** — was hier gerade geht |
| Enter | A / Start | Auswählen, Ordner betreten |
| Esc | B / Select | Zurück |
| F2 oder `/` | Select + A | Suche |
| Tab | Select + L2/R2 | Filter |
| F6 | Select + X | Erfolge zum Spiel (auch im Menü auf X) |
| F7 | — | Durchgespielt |
| F8 | L2 | Favorit, auch in Arcade |
| — | R2 | Bild wechseln |
| F10 | Select + Y | Ansicht umschalten |
| F11 | — | Zufälliges Spiel starten |
| F12 | Guide / Mode | MiSTer-OSD öffnen |
| **F1** *(im Spiel)* | **X** | Zurück ins Frontend. Esc tut dasselbe, muss aber ~0,6 s gehalten werden |

**F9 ist absichtlich frei.** MiSTer benutzt sie selbst für den Wechsel
zwischen Konsole und Grafikmodus — das Frontend spielt sie sogar selbst
ein. Der Belegungs-Assistent lehnt sie deshalb ab.

Die vollständige Belegung steht in der
[Anleitung als PDF](docs/Dragend_mit_dem_PC.pdf), Seite 8.

---

## Alle Anleitungen als PDF

| Anleitung | | |
|---|---|---|
| **Kurzanleitung** – das Nötigste auf zwei Seiten | [Deutsch](docs/Dragend_Kurzanleitung.pdf) | [English](docs/Dragend_Quick_Guide_EN.pdf) |
| **Dragend mit dem PC einrichten** – jeder Schritt mit Bildern | [Deutsch](docs/Dragend_mit_dem_PC.pdf) | [English](docs/Dragend_with_the_PC_EN.pdf) |
| Das Systemmenü erklärt | [Deutsch](docs/Dragend_System_erklaert.pdf) | [English](docs/Dragend_System_explained_EN.pdf) |
| Alle Funktionen | [Deutsch](docs/Dragend_Funktionsliste.pdf) | [English](docs/Dragend_Feature_List_EN.pdf) |
| Dragend Town: für Mitspieler | [Deutsch](docs/Dragend_Town_Mitspieler.pdf) | [English](docs/Dragend_Town_Players_EN.pdf) |
| **Netplay: für Mitspieler** – einrichten, Raum öffnen, beitreten | [Deutsch](docs/Dragend_Netplay_Mitspieler.pdf) | [English](docs/Dragend_Netplay_Players_EN.pdf) |
| Dragend Town: Einrichtung für Betreiber | [Deutsch](docs/Dragend_Town_Einrichtung.pdf) | [English](docs/Dragend_Town_Setup_EN.pdf) |
| Town-Bot und Netplay-Server unter Linux | [Deutsch](docs/Dragend_Server_Linux.pdf) | [English](docs/Dragend_Server_Linux_EN.pdf) |
| OBS einrichten | [Deutsch](docs/Dragend_OBS_Einrichtung_DE.pdf) | [English](docs/Dragend_OBS_Setup_EN.pdf) |
| SNES ALTTP Tracker & SMW Hacks | [Deutsch](docs/Einrichtung_SNES_Tracker_SMW_Hacks.pdf) | [English](docs/SNES_Tracker_SMW_Hacks_Setup_EN.pdf) |
| Geheimcodes: Hinweise | [Deutsch](docs/Geheimcodes_Hinweise.pdf) | [English](docs/Secret_Codes_Hints_EN.pdf) |

---

## MiSTer-Linux ab 07.09.2026 (Kernel 6.18) — läuft, ab Build 169

Das MiSTer-Linux-Update vom **7. September 2026** hebt den Kernel von
5.15.1 auf 6.18.x und hat dabei den Zugriff auf den Bildspeicher
geändert. Im MiSTer-Forum heißt es dazu, dass *„Front Ends have to be
patched due to framebuffer changes"* — **Degauss**, das **Zaparoo
Frontend** und **Console Mode** mussten alle nachziehen.

Erkennbar an dieser Zeile in `dmesg`:

```
fb0: sys_fillrect: framebuffer is not in virtual address space.
```

**Was auf diesem Kernel anders ist — nachgemessen, nicht vermutet:**

Beim Beenden schickt das Frontend ein F12, damit MiSTer sein OSD
zurückholt. Auf dem neuen Kernel **kommt dieses erste F12 nicht an.**
Aus dem Log eines Geräts mit 6.18.38:

```
Exit: injiziere F12 (1/3)
Exit: MiSTer bei   1% - das OSD ist NICHT gekommen, fasse nach
Exit: injiziere F12 (2/3)
Exit: MiSTer bei 100% - das OSD ist da
```

Deshalb prüft das Frontend seit Build 169 nach dem F12 an MiSTers
CPU-Last, ob das OSD wirklich da ist, und fasst bis zu dreimal nach.
Ohne das bleibt beim Beenden ein schwarzes Bild mit blinkendem Cursor
stehen, kurz darauf der Login-Gruß — genau das war das Symptom.

Dazu kommt ein Rückfall über `/dev/mem`, falls sich `/dev/fb0` auf
einem Gerät gar nicht mehr einblenden lässt (derselbe Weg, den Degauss
gebaut hat). Auf Geräten, wo das normale Einblenden noch geht, wird er
nie betreten.

**Und seit Build 184: der Start ist auf 6.18 wieder abgesichert.**
Gemeldet wurde nach dem Update *„ich hänge im OSD und höre die Musik
vom Frontend"*, dazu ein Login-Gruß, der nach 20–30 Sekunden Ruhe
zurückkam und bis zum nächsten Tastendruck stehen blieb. Ursache ist
dieselbe wie beim F12: **ein einzelnes F9 sitzt auf diesem Kernel
nicht mehr zuverlässig.** MiSTer richtet den Bildspeicher mehrfach neu
ein — im `dmesg` eines Geräts bei Sekunde 3, 41, 48 und 51 — und wer
vorher einmal klopft, klopft an eine Tür, die es noch nicht gibt.

Das Frontend schaltet deshalb **auf Kernel 6 und neuer automatisch**
die Konsolen-Mechanik aus den Builds 146–166 ein: das F9 wird
wiederholt, eine Wache räumt fremde Ausgabe im Bild weg, und die
Bildschirmschonung der Textkonsole bleibt aus. Auf 5.15.1 ändert sich
**nichts** — dort gilt weiterhin das Verhalten aus Build 145, das dort
seit Wochen läuft.

Erzwingen lässt sich beides, ohne auf einen Build zu warten:

```
touch /media/fat/frontend/konsole_mechanik_an     # immer an
touch /media/fat/frontend/konsole_mechanik_aus    # immer aus
```

Welcher Weg genommen wurde, steht in `/tmp/frontend.log`:
`Konsole: Mechanik AN (Kernel 6.18.38-MiSTer)`.

**Etwas kaputt?** Dann bitte das Messwerkzeug laufen lassen — es
braucht zwei Minuten, ändert nichts und sagt am Ende in Klartext,
woran es liegt:

```
python3 /media/fat/frontend/kernel_probe.py
```

**Lieber beim alten Kernel bleiben?** Geht auch:
`update_linux = false` in `/media/fat/downloader.ini`, dann `linux.img`
und `zImage_dtb` auf Release 20250402 (Kernel 5.15.1) zurücklegen.
`update_all` stellt inzwischen von selbst auf eine Distribution um, die
Linux auf einer stabilen Ausgabe hält — wer die neueste will, wählt
*MiSTer-devel (Edge Linux)* im Einstellungsbildschirm.

---

## Voraussetzungen

- MiSTer FPGA mit aktuellem Main und Linux-Image
- Freier Platz auf der SD-Karte: rund 20 MB für das Frontend, dazu die
  Boxart
- Für Downloads und Radio: Netzwerk. Alles andere läuft offline

Nicht nötig: SSH, ein zusätzliches Paket, eine Systemänderung.

---

## Warum ein eigenes Frontend?

Die übliche Sorge bei einem Frontend auf dem MiSTer ist die Leistung —
es gibt keine GPU, und die ARM-CPU ist ohnehin beschäftigt. Genau darin
lag der Schwerpunkt: der größere Teil der Arbeit floss nicht in
Funktionen, sondern in Messen und Nachbessern. Man soll das Menü im
Alltag nicht spüren.

Es gibt Alternativen, und sie sind gut: **Zaparoo Frontend** (größer,
von mehreren getragen, mit NFC-Tags) und **Taki Udons Console Mode**
(komplett per Controller, sehr zugänglich). Was hier anders ist:

- **Keine Systemänderung.** Ein Python-Programm auf einem unveränderten
  MiSTer. Eine Deinstallation lässt nichts zurück.
- **Keine Abhängigkeiten.** Nur die Python-Standardbibliothek.
- **CRT gleichwertig zu HDMI**, nicht als Nebeneffekt.
- **Die Sammlung soll sich lebendig anfühlen**, nicht nur schnell
  bedienbar sein — Trophäenraum, Jahresrückblick und Spieltagebuch sind
  der eigentliche Kern, kein Beiwerk.

Ehrlich gesagt: ein Hobbyprojekt, kein Team-Produkt. Weniger getestete
Aufbauten als bei einem großen Community-Projekt, dafür sehr genau auf
die eigene, täglich genutzte Hardware abgestimmt.

---

## Gemessen auf dem MiSTer

Eigene Zahlen statt „schnell" und „leicht": gemessen mit dem
eingebauten Bench (unten) auf einem DE10-Nano bei 1920×1080, mit
**40 183 Spielen in 29 Kategorien** (Start: Bench 36, Build 453,
24.12.2026; das übrige: Bench 34, Build 447).

| Was | Zeit |
|---|---|
| Einschalten: vom fertigen MiSTer-Menü bis zu **Dragends Bootlogo** | **2,4 s** |
| … bis Dragend **bedienbar** ist | **7,2 s** — davon 1,0 s Programmteile laden, 0,9 s Spieleliste, 1,1 s erstes Menübild |
| Start aus dem Menü heraus, bis die **Kategorien bereitstehen** | **2,1 s** — 0,052 ms je Spiel |
| Scrollschritt **Hauptseite** (Median) | Liste 9,0 ms · Raster 11,2 ms · Galerie 19,6 ms · Kachelwand 15,6 ms · Dashboard 19,0 ms · Karussell 30,4 ms |
| Scrollschritt **Spieleliste**, Cover im Speicher (Median) | Liste 28,3 ms · Raster 13,2 ms · Galerie 24,2 ms · Coverflow 23,5 ms |
| Taste gehalten, **Cover von der Karte** (Mittel) ¹ | Raster 19 ms · Galerie 33 ms · Coverflow 40 ms |
| **Kategorie öffnen** mit 1 259 Einträgen | 0,23 s beim ersten Mal, danach 0,12 s |
| **Rückkehr aus einem Spiel** (Median aus 20 Spielen) | 1,6 s vom Menü bis zum ersten Bild, 2,5 s ab der Ausstiegs-Taste |
| **Speicher** | 91 MB nach dem Start, 136 MB während eines Spiels — Linux hat auf dem MiSTer 491 MB |

¹ Coverflow: Bench 36, Build 451 (vorher 50 ms). Die Zeiten hängen von
der Sammlung ab. Die Rückkehr misst das Frontend bei jedem echten Spiel
selbst.

Ehrlich dazu: Dragend läuft in Python, ohne eine einzige zusätzliche
Abhängigkeit. Ein fertig übersetztes Programm startet schneller und
braucht weniger Speicher. Dafür ändert Dragend am MiSTer nichts —
kein eigenes Main-Programm, kein Kernel, kein Image — und kommt nach
dem Spiel trotzdem von selbst zurück.

## Selbst nachmessen: `--bench`

Ab Build 177 kann das Frontend sich selbst vermessen — ein fester,
wiederholbarer Ablauf statt Handarbeit mit Profilschalter und
Logdatei:

```
killall -q python3                         # laufendes Frontend beenden
python3 /media/fat/frontend/frontend.py --bench
```

Der Bericht erscheint auf der Konsole und landet zusätzlich in
`/tmp/dragend_bench.txt`. Er dauert je nach Gerät zwei bis vier Minuten
und besteht inzwischen aus vierundzwanzig Abschnitten (A bis X) — jeder ist
entstanden, weil eine Zahl fehlte, die eine Entscheidung gebraucht
hätte. Die wichtigsten:

| | |
|---|---|
| **A Start** | Wie lange der Start dauert — auch **je Spiel**, damit 2 000 und 97 000 Spiele vergleichbar bleiben |
| **B Zeichnen** | Voller Seitenaufbau und Zeit je Scrollschritt, für jede Ansicht auf beiden Seiten. Getrennt nach **kalt / von der Karte / warm**, mit Aufteilung des kalten Falls in Dekodieren, Verkleinern und Rest |
| **C Bildkette** | Verkleinern in C gegen Python, Miniatur packen, schreiben, lesen, PNG dekodieren — an einem **erzeugten** Bild fester Größe und damit zwischen Geräten direkt vergleichbar |
| **D Echte Datei** | Dasselbe an einem Cover von der Karte. Hängt an genau dieser Datei und ist ausdrücklich **nicht** vergleichbar — der Unterschied zu C ist selbst die Auskunft |
| **E Scroll-Blitting** | Ob sich das Verschieben des Listenblocks gegenüber dem Neuzeichnen lohnt. Misst abwechselnd über drei Runden und sagt **„zu knapp"**, wenn der Unterschied in der Streuung liegt |
| **F Bildspeicher lesen** | Was ein Blick des Bildwächters kostet — der Posten, der in Build 209 einmal 2 ms je Bild gekostet hat |
| **G Dateisystem** | `os.stat` und `os.utime` im Zeichenweg, mit und ohne Zwischenspeicher |
| **H Übertragungs-Matrix** | Preis je Megabyte und je Aufruf, in acht Größen — die Grundlage für jede Entscheidung über Teilkopien |
| **I Kurze Zeilen gegen lange** | Warum der Rechteck-Flip lohnt, und ab welcher Fläche das Füllen nach C gehört |
| **J Woraus besteht ein Scrollschritt** | Jeder Posten einzeln: Wiederherstellen, Kopieren, Flip, Text, Karten, Cover — und der **Rest**. Bleibt der groß, fehlt noch ein Posten |
| **K Welche Füllaufrufe** | Jeder äußerste Füllaufruf mit Maß, Anzahl und Zeit, je Ansicht zweimal: mit Cover und mit übersprungenem Cover (so, wie es sich beim Schnellscrollen verhält). Der größte Posten steht neben dem, was seine Fläche nach dem Kostenmodell erklärt |
| **R Kategorie öffnen** | Die größte Liste öffnen: aufbereiten und erstes Bild — erstes Mal, neu aufbereitet, ganz warm (Build 343) |
| **S Rückkehr aus dem Core** | Aus den Messungen bei echten Spielen: vom erkannten Menü bis zum ersten Bild, aufgeteilt, und ab der Ausstiegs-Taste (Build 343) |
| **T Speicher** | Was das Frontend belegt — nach dem Start, nach dem Bench, Spitze, und während ein Spiel läuft (Build 343) |

Die Abschnitte J und K sind der Grund, warum hier überhaupt etwas
schneller geworden ist: sie nennen den **größten Einzelposten mit Namen
und Zahl**, statt eine Gesamtzeit zu zeigen. Und sie haben mehr als
einmal einen Fehler im Messwerkzeug selbst überführt — zuletzt in
Build 245, als sich zeigte, dass Abschnitt K den Fall gar nicht
herstellte, in dem die Verbesserung aus Build 244 überhaupt greift.

Der Lauf **schreibt nichts auf die SD-Karte**. Keine Miniatur, keine
Einstellung, keine Cache-Datei; was er zum Messen schreiben muss,
landet in einem temporären Ordner, der danach wieder verschwindet.

Wenn etwas klemmt und du eine Rückmeldung schickst: `--bench` ist das
Nützlichste, was mitkommen kann. Es sagt in einer Datei, auf welchem
Gerät, mit welcher Auflösung, mit oder ohne C-Modul gemessen wurde —
genau die Angaben, die sonst jedes Mal nachgefragt werden müssen.

**Ergebnisse auf dem DE10-Nano:** [docs/MESSUNG.md](docs/MESSUNG.md) — unter anderem C gegenüber Python beim Verkleinern: Faktor 121–124, über drei Läufe innerhalb von 2 %.

---

## Wo was liegt

| | |
|---|---|
| `frontend/` | Das Programm. `frontend.py` plus das Paket `fe/` |
| `frontend/c/` | Das optionale C-Modul samt Bauanleitung |
| `Scripts/` | Installer, Deinstaller, Boxart-Download |
| `dragend_osd/` | Das Dragend-OSD (Beta): Hauptprogramm, `menu.rbf`, Skripte und alle Änderungen am Quelltext |
| `pc_tools/` | Dragend PC, das Zusatzprogramm für Windows (fertig unter *Releases*) |
| `town_bot/` | Der Discord-Bot für Dragend Town (nur für den Server-Admin; als `Dragend-Town-Bot.exe` von Hand unter *Actions* gebaut) |
| `tools/` | Tests und Diagnosewerkzeuge |
| `docs/` | Handbuch, PDFs, Changelog-Archiv |

---

## Hilfe

Läuft etwas nicht, steht die Fehlersuche im
[Handbuch](docs/HANDBUCH.md#13-fehlerbehebung). Das Frontend schreibt
mit nach `/tmp/frontend.log` — diese Datei ist bei einer Meldung das
Nützlichste, was man mitschicken kann.

Lizenz: [GPL-3.0-or-later](LICENSE) (ab Build 351) — Dragend darf jeder
nutzen, verändern und weitergeben; wer es verändert weitergibt oder darauf
aufbaut, muss das ebenfalls unter der GPL und mit Quelltext tun. Versionen
bis Build 350 waren MIT-lizenziert und bleiben es
([LICENSE_MIT_bis_Build_350.txt](LICENSE_MIT_bis_Build_350.txt)).
`Scripts/MiSTer_RA.sh` stammt von sage2050 und steht weiter unter MIT.
Der Zeitreise-Sound `frontend/sfx/zeitreise.mp3` (AudioPapkin, pixabay.com)
steht unter der Pixabay-Inhaltslizenz, nicht unter der GPL
([QUELLEN.txt](frontend/sfx/QUELLEN.txt)).
