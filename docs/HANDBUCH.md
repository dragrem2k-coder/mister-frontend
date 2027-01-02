# Dragend — Handbuch (ausführlich)

Das ist die vollständige Beschreibung aller Funktionen. Die kurze
Übersicht steht in der [README](../README_DE.md) im Wurzelverzeichnis.
English: [`MANUAL_EN.md`](MANUAL_EN.md).
**Von Dragrem2K**, mit Beiträgen von **TheRealSuTefan** und **Dfense**.

Mein selbstgebautes Frontend für den MiSTer FPGA: Spiele-Browser mit
Boxart und Spielinfos, Gamepad- und Tastatursteuerung, Hintergrundmusik,
Deutsch/Englisch umschaltbar, eigene Tastenbelegung, CRT- und
HDMI-Unterstützung, Autostart - alles in reinem Standard-Python, keine
einzige externe Abhängigkeit auf dem MiSTer selbst nötig.

**Zu den Screenshots unten:** direkt aus dem echten Programmcode
gerendert, keine Fotomontage - Boxart, Spieltitel und Spielstände sind
Platzhalter, die Systemlogos sind echt. Erzeugt werden sie mit
`tools/screenshots_bauen.py`, damit sie nicht wieder veralten.
Kompakter Überblick zusätzlich in `notizen/VORSCHAU.md`.

<p align="center">
  <img src="../screenshots/preview_1_kategorien.png" width="420" alt="Kategorien-Menue mit Uhrzeit und Netzwerksymbol">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_2_spieleliste.png" width="420" alt="Spieleliste mit Boxart, Akzentfarbe und Glow-Effekt">
</p>
<p align="center">
  <img src="../screenshots/preview_3_ordner.png" width="420" alt="Ordner-Navigation bei Mehrfach-CD-Spielen">
</p>
<p align="center"><sub>Links: Hauptmenue mit Uhrzeit, Netzwerksymbol, Akzentfarbe und pulsierender Markierung &nbsp;|&nbsp; Mitte: Spieleliste mit Boxart, Glow-Effekt und Schlagschatten &nbsp;|&nbsp; Rechts: Ordner-Navigation - Boxart erscheint auch auf Ordner-Ebene bei Mehrfach-CD-Spielen</sub></p>

**Nicht nur eine Spieleliste** - der eigentliche Kern der Idee sind
Bildschirme wie diese, die die eigene Sammlung persönlich machen statt
nur durchsuchbar:

<p align="center">
  <img src="../screenshots/preview_5_trophaeenraum.png" width="420" alt="Trophaeenraum - persoenlicher Profil-Bildschirm">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_6_jahresrueckblick.png" width="420" alt="Jahresrueckblick - Statistik fuer das laufende Kalenderjahr">
</p>
<p align="center"><sub>Links: Trophäenraum - Cover des meistgespielten Spiels, Lieblingssystem, Erfolgs-Zähler &nbsp;|&nbsp; Rechts: Jahresrückblick - eingegrenzt auf das laufende Kalenderjahr, nicht "seit Aufzeichnungsbeginn"</sub></p>

**Ansichten zur Wahl** - die Spieleliste hat vier (Liste, Raster, Galerie,
Coverflow), die Hauptseite sechs (Abschnitt 8r). Drei davon:

<p align="center">
  <img src="../screenshots/preview_9_liste_raster.png" width="280" alt="Spieleliste als dichtes Kachelraster">
  &nbsp;
  <img src="../screenshots/preview_10_liste_galerie.png" width="280" alt="Spieleliste als Galerie mit grossem Cover und Nachbarleiste">
  &nbsp;
  <img src="../screenshots/preview_8_hauptseite_galerie.png" width="280" alt="Hauptseite als Galerie mit Kategorie-Abzeichen">
</p>
<p align="center"><sub>Links: Raster - auf HDMI 21 Spiele auf einen Blick &nbsp;|&nbsp; Mitte: Galerie - großes Cover, Daten und seit Build 139 eine deutsche Spielbeschreibung daneben, Nachbarn als Leiste &nbsp;|&nbsp; Rechts: dieselbe Galerie auf der Hauptseite, mit den Kategorie-Abzeichen</sub></p>

**Und auf der Röhre?** Das ist die Frage, an der sich eine Ansicht
entscheidet - deshalb hier dieselben Ansichten in 320×240:

<p align="center">
  <img src="../screenshots/preview_crt_1_liste.png" width="240" alt="CRT: Liste">
  &nbsp;
  <img src="../screenshots/preview_crt_2_raster.png" width="240" alt="CRT: Raster">
  &nbsp;
  <img src="../screenshots/preview_crt_3_galerie.png" width="240" alt="CRT: Galerie">
</p>
<p align="center"><sub>CRT 320×240, Originalgröße - Liste, Raster, Galerie</sub></p>

## Installieren: eine Datei, ein Klick

Du brauchst **nur eine einzige Datei** auf dem MiSTer, nicht das ganze
Paket:

1. **[`Frontend_Install.sh` herunterladen](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)** (seit Build 428
   ein fester Download unter *Releases → Dragend Installer*; oder aus dem
   Repository: [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh), Rechtsklick →
   *Speichern unter*).
2. Die Datei nach `/media/fat/Scripts/` kopieren — per WinSCP, oder
   einfach die SD-Karte in den PC stecken.
3. Auf dem MiSTer im OSD: **Scripts → „Frontend Install"** einmal
   ausführen.

Das war's. Das Skript lädt alles Weitere selbst herunter, richtet den
Autostart ein und startet das Frontend am Ende von allein. Kein SSH,
kein Terminal, kein Entpacken.

Dasselbe Skript ist auch der **Update-Weg**: einfach noch einmal
ausführen. Eigene Boxart, Musik und Einstellungen bleiben dabei
unangetastet, nur die Programmdateien werden ersetzt.

Ohne Internet am MiSTer → [Option C](#option-c-ohne-internet-offline-aus-dem-paket).
Alle Wege im Detail stehen in [Abschnitt 3](#3-installation-schritt-für-schritt).

## Warum ein eigenes Frontend?

In der MiSTer-Community wird immer wieder diskutiert, ob ein
grafisches Frontend überhaupt Sinn macht - die Sorge ist meistens
Performance: MiSTer hat keine GPU, und ein schwergewichtiges Menü auf
der Linux-Seite könnte die ohnehin ausgelastete ARM-CPU zusätzlich
belasten. Berechtigte Sorge, und genau da lag mein Schwerpunkt beim
Bauen: der größte Teil der Zeit floss nicht in neue Features, sondern
in gezielte Performance-Arbeit (unter anderem ein Boxart-Schlagschatten,
der allein 60% der Zeichenzeit auf HDMI gefressen hat - gefunden und
auf einen Bruchteil reduziert). Ziel war, dass man das Menü im Alltag
nicht spürt, wenn man's gerade nicht aktiv benutzt.

Mit **Zaparoo Frontend** gibt's inzwischen auch ein aktiv entwickeltes
Community-Projekt mit ähnlicher Zielsetzung für MiSTer (Bibliothek
durchsuchen, Boxart, Zuletzt gespielt, dazu NFC-Tags) - wer eine
größere, von mehreren Leuten getragene Lösung sucht, oder wer NFC-
Karten zum Spiele-Starten will, sollte sich das anschauen. Genauso
gibt's mit **Taki Udons Console Mode** inzwischen eine sehr
zugängliche, komplett per Controller bedienbare Lösung (an die
SuperStation One gekoppelt, funktioniert aber auf jedem MiSTer).

Was hier anders ist:
- **Keine Systemänderung, jederzeit rückgängig** - das hier ist ein
  Python-Programm, das auf einem völlig unveränderten MiSTer
  läuft. Kein Austausch von Kernel/Linux-Image, keine zusätzliche
  Hardware nötig. Ausprobieren ohne Risiko: ein Befehl deinstalliert
  wieder rückstandslos (siehe `Frontend_Uninstall.sh`), dein MiSTer ist danach
  exakt wie vorher.
- **Keine externe Abhängigkeit** - reines Python aus der
  Standardbibliothek, läuft ohne ein einziges zusätzliches Paket.
- **CRT und HDMI gleichwertig** - beide mit eigens abgestimmter Optik
  und Geschwindigkeit, nicht nur "HDMI mit CRT-Kompatibilität als
  Nebeneffekt".
- **Klein und nachvollziehbar** - `frontend/frontend.py` plus das
  Paket `frontend/fe/` mit klar geschnittenen Modulen (Eingabe, Bilder,
  Menü, Spielstände ...), keine Abstraktionsschichten, gut lesbar für
  alle, die selbst was anpassen wollen.
- **Die eigene Sammlung soll sich lebendig anfühlen, nicht nur schnell
  bedienbar** - Trophäenraum, Jahresrückblick, Spieltagebuch,
  Sammlungen und ein kleines Easter-Egg-System sind hier kein
  Beiwerk, sondern der eigentliche Kern der Idee.

Ehrlich gesagt: das hier ist ein Hobbyprojekt, kein Team-Produkt.
Weniger durchgetestete Setups als bei einem großen Community-Projekt,
dafür sehr genau auf die eigene, täglich genutzte Hardware abgestimmt
- inklusive einer ziemlich ausführlichen Entwicklungshistorie zum
Nachlesen (`CHANGELOG.md`).

## Inhaltsverzeichnis

1. Paketinhalt
2. Voraussetzungen
3. Installation Schritt für Schritt
   - 3b. Dragend-OSD (Beta, Build 467)
4. Bedienung
5. Hintergrundmusik einrichten
   - 5b. Internetradio (Rainwave)
6. Boxart und Spielinfos laden
   - 6b. Automatische Listen-Bereinigung + kuratierte Liste
7. System-Hintergrundbilder — mit Build 87 entfernt
   - 7b. System-Artbox im Kategorien-Menü
8. CRT-Bildschirme (15 kHz) einrichten
   - 8c. Zuletzt gespielt, Lade-Fortschritt
   - 8b. Optische Verfeinerungen
   - 8d. Attract-Modus / Bildschirmschoner
   - 8e. Favoriten
   - 8e-2. Drei Bildarten: Cover, Bildschirmfoto, Titelbild
   - 8f. Uhrzeit-Synchronisierung
   - 8f-2. ROMs auf einem NAS/Netzlaufwerk
   - 8g. Themes/Farbschemata
   - 8h. Navigations-Soundeffekte
   - 8h-2. Zufalls-Zock: die Ziehung mit Ton
   - 8h-3. Die Hauptseite selbst einrichten
   - 8h-3b. Die Kategorie „Hybrid & Ports“
   - 8h-3c. Nintendo DS
   - 8h-4. Gemerkte Filter mit eigenem Namen
   - 8h-5. Core-Updates: was ist neu
   - 8h-6. NFC-Tags über Zaparoo
   - 8h-7. Nur das Geänderte nachlesen
   - 8h-8. Metadaten aus einer `gamelist.xml`
   - 8h-9. Der ROM-Wächter
   - 8b-2. Hochkant (TATE)
   - 8g-2. Eigenes Farbschema: speichern und bearbeiten
   - 8g-3. Layout-Pakete (seit Build 491)
   - 8v. MiSTers eigene Schriften
   - 8w. Lochmasken (Shadow Masks)
   - 8x. Eigene Hintergrundbilder
   - 8y. MiSTers eigene Favoriten
   - 8z. Cores: Fassung wählen und aktualisieren
   - 8i. Spielzeit-Tracker
   - 8j. Top-10-Listen
   - 8j-2. Eigene Wertungen im Heft-Stil
   - 8j-3. Heft-Tests von kultboy.com
   - 8j-4. Die Zeitmaschine
   - 8k. RetroAchievements-Fortschritt
   - 8l. Standard- oder RA-Core wählen
   - 8l-2. Dragend Town: Discord (Build 399)
   - 8l-3. Dragend Town mit dem Town-Bot (Build 400)
   - 8l-4. Gemeinsame Wertungen mit der Town (Build 411)
   - 8l-5. Town-Ticker und Retro-Quiz des Tages (Build 413)
   - 8l-6. Netplay mit misternetplay und der Town (Build 424)
   - 8m. Durchgespielt-Status + eigene Erfolge
   - 8n. Easter-Egg-System (Geheimnisse) + Frontend-Level
   - 8o. CRT-Testbild
   - 8p. Mitwirkende
   - 8q. Autostart an/aus
   - 8r. Ansichten: Liste, Raster, Galerie
   - 8r-2. Das Kontextmenü
   - 8r-3. Vier Kleinigkeiten an der Liste
   - 8r-4. Einträge ausblenden
   - 8r-5. Die Tastenlegende
   - 8r-6. Die Weihnachts-Deko
   - 8r-7. Der Ladebildschirm
   - 8s. ROMs in ZIP-Archiven
   - 8s-2. Mehrteilige Spiele
   - 8s-3. Die Anleitung zum Spiel
   - 8t. Spielbeschreibungen
   - 8u. Cover beim Scrollen
9. Sprache umschalten
10. Eigene Tastenbelegung
11. Boot-Animation (Startvideo)
12. Stream-Overlay für OBS (optional)
13. Fehlerbehebung
   - 13b. MiSTer-Linux ab 07.09.2026 (Kernel 6.18)
   - 13c. Sicherung & Umzug (seit Build 356)
   - 13d. Vorige Version zurückholen (seit Build 357)
   - 13e. Spielstände sichern (seit Build 369)
   - 13f. Speicherplatz (seit Build 369)
   - 13g. Erste Hilfe (seit Build 377)
   - 13h. Nach dem MiSTer-Update vom 3.12.2026
   - 13i. Netzwerk & Bluetooth
   - 13j. Verwaltung im Browser
   - 13j-2. Handy-Seite: suchen und starten (seit Build 490)
   - 13k. Dragend PC – das Zusatzprogramm für Windows
14. Bekannte Grenzen
15. Startoptionen (`--show`, `--bench`, `--demo`, `--help`)
16. Das Systemmenü von A bis Z — alles an einer Stelle

---

## 1. Paketinhalt

| Datei                          | Zielort auf dem MiSTer          | Zweck |
|----------------------------------|----------------------------------|-------|
| frontend/frontend.py            | /media/fat/frontend/             | Das Frontend selbst (v4.8) |
| frontend/frontend_boot.sh       | /media/fat/frontend/             | Autostart-Wrapper (bei jedem Boot) |
| frontend/mister_boxart.py       | /media/fat/frontend/             | Boxart-Downloader (läuft auf dem MiSTer) |
| frontend/mister_gameinfo.py     | /media/fat/frontend/             | Spielinfo-Downloader (läuft auf dem MiSTer) |
| frontend/stream_server.py       | /media/fat/frontend/             | Web-Server fürs Stream-Overlay (optional) |
| frontend/stream_overlay.html    | /media/fat/frontend/             | OBS-Browser-Quelle (optional) |
| frontend/stream_admin.html      | /media/fat/frontend/             | Stream-Overlay-Konfiguration (optional) |
| Scripts/Frontend_Install_Remote.sh | /media/fat/frontend/skripte/ | Installation mit Internetzugang (lädt von GitHub) |
| Scripts/Frontend_Install_Offline.sh | /media/fat/frontend/skripte/ | Installation ohne Internetzugang (aus diesem Paket) |
| Scripts/Frontend_Uninstall.sh   | /media/fat/Scripts/              | Alles wieder sauber entfernen, eigene Daten optional behalten |
| Scripts/Frontend_Install.sh     | /media/fat/Scripts/              | Installation/Update direkt aus dem MiSTer-Menü (Option A) |
| Scripts/Frontend_OSD_Beta.sh    | /media/fat/Scripts/              | Das Dragend-OSD (Beta) einrichten oder entfernen, siehe Abschnitt 3b |
| dragend_osd/                    | /media/fat/dragend_osd/          | Das Dragend-OSD (Beta), nur wenn man es wählt |
| Scripts/Frontend_Start.sh       | /media/fat/Scripts/              | Frontend manuell aus dem MiSTer-OSD starten |
| Scripts/Frontend_Update.sh      | /media/fat/frontend/skripte/ | Nach einem Datei-Update sauber neu starten (1 statt mehrerer Befehle) |
| Scripts/Frontend_Boxart_Download.sh | /media/fat/frontend/skripte/ | Boxart-Download aus OSD/Frontend starten |
| Scripts/Frontend_Gameinfo_Download.sh | /media/fat/frontend/skripte/ | Spielinfo-Download aus OSD/Frontend starten |
| Scripts/Frontend_Stream_Toggle.sh | /media/fat/frontend/skripte/ | Stream-Overlay an/aus schalten (optional) |
| frontend/fe/                    | /media/fat/frontend/fe/          | Das Modulpaket des Frontends (Eingabe, Bilder, Menü, Spielstände ...) - gehört vollständig mit dazu |
| frontend/sysart/                | /media/fat/frontend/sysart/      | Die Kategorie-Abzeichen der Hauptseite (alle 48 Systeme) |
| frontend/sfx/                   | /media/fat/frontend/sfx/         | Navigations-Klänge |
| frontend/boot_logo/             | /media/fat/frontend/boot_logo/   | Bilder der Startanimation |
| frontend/rainwave.py            | /media/fat/frontend/             | Internetradio als Musikquelle (optional) |
| frontend/mister_zufallszock.py          | /media/fat/frontend/             | Zufalls-Zock |
| frontend/mister_ini_cleanup.py  | /media/fat/frontend/             | Aufräumhilfe für die MiSTer.ini |
| frontend/VERSION, LATEST_BUILD.json | /media/fat/frontend/         | Für die Update-Prüfung im Frontend |
| Scripts/Frontend_FB_Probe.sh    | /media/fat/frontend/skripte/ | Bildspeicher-Diagnose (nur bei Anzeigeproblemen nötig) |
| Scripts/MiSTer_RA.sh            | /media/fat/Scripts/              | RetroAchievements-Start |
| PC-Tools/arbeitskopien.py       | bleibt auf dem PC (Python+Pillow) | **Neu (Build 129):** legt JPEG-Arbeitskopien neben vorhandene PNG-Cover - macht "Miniaturen vorbereiten" spürbar schneller |
| PC-Tools/sysart_abzeichen.py    | bleibt auf dem PC (Python+Pillow) | Erzeugt die Kategorie-Abzeichen |
| PC-Tools/sysart_convert.py      | bleibt auf dem PC (Python+Pillow) | Eigene System-Logos ins .art-Format bringen |
| PC-Tools/art_convert.py         | bleibt auf dem PC (Python+Pillow) | Bilder -> .art-Format (die --bg-Option hat seit Build 87 keine Wirkung mehr) |
| PC-Tools/boxart_fetch.py        | bleibt auf dem PC (optional)      | Alternative: Boxart-Download am PC statt MiSTer |
| PC-Tools/video_to_bootanim.py   | bleibt auf dem PC (Python+Pillow) | Video/Bildfolge -> Boot-Animation |
| PC-Tools/obs_setup.py           | bleibt auf dem PC (optional)      | Lokale OBS-Overlay-Datei mit fest eingetragener MiSTer-IP anlegen |
| PC-Tools/OBS_Setup_starten.bat  | bleibt auf dem PC (optional)      | Windows-Doppelklick-Starter für obs_setup.py |
| music/                          | (nur als Hinweis, Inhalt egal)    | Zielordner für deine eigenen MP3s |

**Weniger Skripte im MiSTer-Menü (seit Build 493):** Unter *Scripts* stehen
von Dragend nur noch sieben: `Frontend_Install`, `Frontend_Start`,
`Frontend_Rueckfall`, `Frontend_Uninstall`, `Frontend_OSD_Beta`,
`Frontend_Netplay_Einrichten` und `MiSTer_RA`. Die übrigen räumt Dragend bei
jedem Start nach `/media/fat/frontend/skripte/`. Was sie tun, gibt es im
Systemmenü als eigenen Punkt, oder man braucht es nur per SSH. Skripte anderer
Projekte fasst Dragend nicht an. Wer alle wieder unter *Scripts* haben möchte,
legt die leere Datei `/media/fat/frontend/skripte_alle` an und startet Dragend
neu.

Alle Skripte im MiSTer-OSD (`Scripts/`) tragen bewusst ein einheitliches
`Frontend_`-Präfix, damit sie im OSD-Menü zusammen einsortiert und auf
Anhieb erkennbar sind (statt wie zuvor mit uneinheitlichen Namen wie
`install_frontend.sh` oder `stream_toggle.sh` zwischen fremden Skripten
zu verschwinden). Wer noch eine ältere Version installiert hat: die
Umbenennung läuft automatisch mit dem nächsten Update mit, ein manuelles
Aufräumen ist nicht nötig.

## 2. Voraussetzungen

- Ein MiSTer FPGA mit aktueller Firmware (Python 3 ist immer schon
  drauf)
- Netzwerkzugriff per SSH (`ssh root@<MiSTer-IP>`) und WinSCP (oder
  ein anderer SFTP-Client) zum Kopieren der Dateien
- Für Hintergrundmusik: `mpg123` muss auf dem MiSTer vorhanden sein.
  Prüfen per SSH: `which mpg123` - kommt ein Pfad zurück (z.B.
  `/usr/bin/mpg123`), passt alles. **Fehlt es:** `mpg123` gehört
  eigentlich zur MiSTer-Firmware selbst, ist also kein separat zu
  installierendes Paket - hilft meist ein einmaliges "Update All" im
  MiSTer-OSD (komplette Firmware auf den neuesten Stand bringen),
  danach nochmal prüfen. Bleibt es trotzdem leer: läuft das Frontend
  ganz normal weiter, einfach ohne Musik.
- Für die PC-Tools (optional): Python 3 und `pip install Pillow`

## 3. Installation Schritt für Schritt

### Option A: Eine Datei, direkt aus dem MiSTer-Menü (am einfachsten)

Kein SSH/Terminal nötig - nur eine einzige, kleine Datei einmalig
per WinSCP kopieren:

1. [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh)
   herunterladen (Rechtsklick -> Speichern unter, bzw. Browser-Download).
2. Die Datei per WinSCP nach `/media/fat/Scripts/` kopieren.
3. Im MiSTer-OSD: **Scripts -> "Frontend Install"** antippen.

Der Rest läuft von selbst - herunterladen, einrichten, Autostart, und
am Ende ein automatischer Neustart des Frontends mit dem gerade
installierten Stand. Am Ende kurz eine Taste drücken oder 20 Sekunden
warten (seit Build 486), dann übernimmt
das Skript den Rest von selbst - kein manuelles Neustarten mehr
nötig, auch nicht bei einem späteren erneuten Ausführen für ein
Update.

Lässt sich jederzeit erneut ausführen (z.B. für ein Update) - eigene
Daten (Musik, Boxart, Einstellungen) bleiben dabei unangetastet, nur
die Programmdateien werden ersetzt. Braucht Internetzugang auf dem
MiSTer (im Heimnetz meist automatisch vorhanden).

**Seit Build 415** lädt das Skript zuerst **mit** Zertifikatsprüfung –
mit den Stammzertifikaten, die MiSTer bzw. Update All mitbringen – und
nur über IPv4 (der MiSTer kann kein IPv6). Die frühere Meldung „Erster
Versuch fehlgeschlagen, versuche es erneut OHNE SSL-Zertifikatsprüfung“
kam bei jedem Update, weil curl diese Zertifikate allein nicht fand.
Klappt es jetzt nicht, steht der Grund da: Name nicht auflösbar (DNS),
keine Verbindung, Zeitüberschreitung oder Zertifikat – bei einem
Zertifikatsfehler auch, ob dem MiSTer die Zertifikate fehlen oder seine
Uhr falsch geht. Ohne Prüfung wird nur noch geladen, wenn es am
Zertifikat lag.

### Option B: Per SSH, ein Befehl

Falls du sowieso schon eine SSH-Sitzung offen hast:
```bash
curl -Ls https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install_Remote.sh | bash
```
(Falls `curl` fehlt, geht auch `wget -qO- ... | bash` - das Skript
sagt dir Bescheid, falls beides fehlt.)

Macht inhaltlich genau dasselbe wie Option A, nur eben per Terminal
statt aus dem MiSTer-Menü. Lässt sich ebenfalls jederzeit erneut
ausführen, eigene Daten bleiben unangetastet.

### Option C: Ohne Internet (offline aus dem Paket)

Falls der MiSTer keinen Internetzugang hat, eine bestimmte Version
gewünscht ist, oder Option A/B an veralteten SSL-Zertifikaten scheitern:
das komplette Paket per WinSCP auf den MiSTer kopieren, dann per SSH
oder aus dem OSD unter Scripts:
```bash
cd /media/fat/MiSTer_Frontend   # Ordner, in den du das Paket kopiert hast
./Scripts/Frontend_Install_Offline.sh
```
Seit Build 140 ist dabei egal, von wo aus du das Skript startest: aus
dem Paketordner, direkt aus dessen `Scripts/`-Unterordner, oder als
Kopie in `/media/fat/Scripts/` für den Aufruf über das OSD. Vorher
fand es sein eigenes Paket nur, wenn es eine Ebene höher lag (danke an
**SuTe** für den Fund).
Fragt interaktiv nach Autostart und Stream-Overlay. Ohne Rückfragen:
```bash
./Scripts/Frontend_Install_Offline.sh --yes                # Autostart an, Overlay aus
./Scripts/Frontend_Install_Offline.sh --yes --stream        # zusätzlich Overlay an
./Scripts/Frontend_Install_Offline.sh --yes --no-autostart  # ohne Autostart
```
Erneutes Ausführen ist gefahrlos: eigene Boxart, Metadaten, Musik,
selbst ersetzte System-Logos und Einstellungen bleiben unangetastet,
die bisherigen Programmdateien werden vorher automatisch gesichert
(`frontend/backup_<Datum>/`).

### Option D: Manuell per WinSCP

1. Auf dem MiSTer per WinSCP anlegen: `/media/fat/frontend/`
2. Alle Dateien aus dem Ordner `frontend/` dorthin kopieren.
3. Alle Dateien aus dem Ordner `Scripts/` nach `/media/fat/Scripts/`
   kopieren.
4. Per SSH einmalig den Autostart einrichten, damit das Frontend bei
   jedem Einschalten automatisch erscheint:
   ```bash
   chmod +x /media/fat/frontend/frontend_boot.sh
   echo '/media/fat/frontend/frontend_boot.sh &' >> /media/fat/linux/user-startup.sh
   ```
5. MiSTer einmal neu starten - das Frontend sollte automatisch
   erscheinen.

### Nach der Installation (alle drei Wege)

Manueller Start (z.B. zum Testen, ohne neu zu booten), per SSH:
```bash
python3 /media/fat/frontend/frontend.py
```

Oder aus dem echten MiSTer-OSD heraus: Hauptmenü -> Scripts ->
`Frontend_Start` (MiSTer listet automatisch jedes `.sh`-Skript in
`/media/fat/Scripts/` im OSD).

**Wieder entfernen:** `./Scripts/Frontend_Uninstall.sh` (im Paketordner) macht alles
rückgängig - Autostart, Scripts, optional auch die Programmdateien
selbst. Fragt nach, ob eigene Boxart/Musik/Einstellungen erhalten
bleiben sollen (`./Scripts/Frontend_Uninstall.sh --yes` für "alles weg" ohne
Rückfrage, `./Scripts/Frontend_Uninstall.sh --keep-data` für "nur Programmdateien weg"
ohne Rückfrage).

## 3b. Dragend-OSD (Beta, Build 467)

Dragend gibt es in zwei Varianten. **Normal** startet es über dem Menü des
MiSTer, wie bisher. Mit dem **Dragend-OSD** ersetzt es dieses Menü:

- Nach dem Einschalten kommt gleich Dragend.
- Das MiSTer-Menü (F12 oder die Menü-Taste) erscheint im Aussehen von Dragend,
  mit denselben Punkten wie im Original. Im Spiel läuft das Bild dahinter
  weiter.
- **HDMI und Röhre gleichzeitig:** jede in eigener Auflösung und mit eigenem
  Aufbau. Ab Werk aus, siehe unten.

**Es ist eine Beta.** Sie ist neu und auf wenigen Geräten geprüft. Das Original
bleibt auf der Karte: `/media/fat/MiSTer` und `/media/fat/menu.rbf` werden nicht
verändert.

### Einrichten

- **Neu installiert:** Das Installer-Skript fragt danach. Hoch/Runter und
  Enter, oder die Ziffer. Kommt eine Minute lang keine Taste, gilt „Normal“.
- **Dragend ist schon da:** *System → Start & Updates → Dragend-OSD (Beta)*
  (seit Build 478) oder *Scripts → Frontend_OSD_Beta*. Dafür läuft die
  Installation einmal durch, sie braucht Internet. Danach startet der MiSTer neu.
- **Ohne Internet:** `Frontend_Install_Offline.sh` fragt ebenso, mit `--yes`
  geht es über `--osd`.

Vor dem Einrichten prüft das Skript, ob das Programm auf dem Gerät läuft und
genug Platz ist. Sonst bleibt es bei der normalen Variante. Updates kommen mit
jedem Dragend-Update, die Schalter bleiben.

### Schalter

| Wo | Was |
|---|---|
| *System → Start & Updates* | „Dragend-OSD (Beta)“ schaltet es ein und aus, „Dragend-OSD beim Einschalten“ nur den Start damit, „Original-Menü überspringen“ |
| *System → Bild & Röhre → Menü-Video* | HDMI, HDMI + CRT oder nur CRT |
| *darunter* | „Röhre schärfer (640)“, „Röhre blendet weich“, „Röhre: Auswahl gleitet“, „Cover weich einblenden“ |

„Original-Menü überspringen“ ist ab Werk aus. Es trägt einen Block in die
`MiSTer.ini` ein (mit Sicherung), dann erscheint beim Einschalten gleich
Dragends Logo. Was ein Punkt macht, steht im Kontextmenü unter „Was macht das?“.
Alles Weitere steht auf der Karte in `dragend_osd/LIESMICH.txt`.

### Zurück zum Original

| Was du willst | Wie |
|---|---|
| Nur für jetzt | *System → Start & Updates → Dragend-OSD (Beta) → Aus bis zum nächsten Einschalten* |
| Ausschalten | *System → Start & Updates → Dragend-OSD (Beta) → Ausschalten*. Es bleibt auf der Karte und lässt sich dort wieder einschalten |
| Ganz entfernen | *Scripts → Frontend_OSD_Beta* |
| Notfall | Am PC den Ordner `dragend_osd` auf der SD-Karte löschen |

Kommt das Dragend-OSD einmal nicht hoch, startet beim nächsten Mal von selbst
das Original. Nach dem dritten Fehler hintereinander schaltet es sich ab.
`Frontend_Uninstall.sh` entfernt es mit.

### Wenn dein MiSTer neuer ist

Update All erneuert das Hauptprogramm des MiSTer, aber nicht das im Dragend-OSD.
Ist deines neuer, sagt Dragend das einmal, und an der Zeile „Dragend-OSD (Beta)“ steht
„MiSTer ist neuer“. Es läuft weiter, nur Neuerungen des MiSTer fehlen darin, bis
ein neues Dragend-OSD kommt.

### Bekannt

- Netplay-Räume gehen auf, die Raumliste in Dragend bleibt aber leer. Beitreten
  geht im Core: *OSD → Netplay → Join*.
- Bei Direct Video, gedrehtem OSD und in „Video processing“ erscheint das
  normale OSD.

## 4. Bedienung

Zwei Seiten: Seite 1 (Hauptmenü) zeigt nur die Kategorien (Systeme,
Arcade, Zufalls-Zock, System) als große Liste; Enter/A öffnet eine
Kategorie auf Seite 2, wo links die Spieleliste steht und rechts bei
Spiele-Systemen eine breite Boxart+Info-Spalte.

**Die "System"-Kategorie ist seit Build 468 in 15 Gruppen unterteilt**,
jede mit höchstens zwölf Zeilen - genau wie bei eigenen ROM-Unterordnern
einmal reinklicken, dann die gewünschte Einstellung auswählen. Was man
selten braucht, steht in der Gruppe unter **Erweitert** (ganz unten).
Direkt unter *System*, ohne Ordner, stehen **MiSTer-OSD öffnen**,
**MiSTer neu starten** und **Dragend beenden**. Dazu kommen im Betrieb
noch die Ordner **Cores** und **Scripts**.

**Einstellung suchen (seit Build 468):** der oberste Ordner im
Systemmenü. Er fragt nach ein paar Buchstaben - am Pad mit dem
Buchstabenwähler, an der Tastatur einfach tippen - und zeigt alle
Einstellungen, die dazu passen, mit ihrer Gruppe in Klammern. Gefunden
wird auch, was nur in der Erklärung steht ("Lautstärke" findet "Musik",
"wlan" findet "Netzwerk & Bluetooth"). Umlaute dürfen als ae, oe, ue
getippt werden. Die Treffer lassen sich dort direkt schalten.

**Weniger Einstellungen zeigen (seit Build 492, bis Build 496 „Einfache
Ansicht“):** zeigt im Systemmenü nur die
Punkte, die man wirklich braucht, in sechs Ordnern. Der Schalter steht
ganz unten, direkt unter *System*: **Weniger Einstellungen zeigen**
blendet den Rest aus, **Alle Einstellungen zeigen** bringt ihn zurück. Auf einer neuen
Karte ist sie an. Wer Dragend schon benutzt, sieht weiter alles.

| Ordner | Enthält |
|---|---|
| Aussehen | Layout-Pakete, Farbschema, Hintergrundbild, beide Ansichten, Kategorien sortieren und ausblenden |
| Bild, Ton & Tasten | Menü-Video, Musik, Lautstärke, Tastenbelegung, Controller-Test, Sprache, Bildrand |
| Spiele & Cover | Cover und Spieldaten nachladen, Spieleliste neu einlesen, Core je System wählen, Attract-Modus |
| Netzwerk & Handy | Netzwerk & Bluetooth, Handy-Seite, Verwaltung im Browser |
| Town & Erfolge | Anmelden, Verlauf & Nachrichten, Wer ist am MiSTer, Netplay-Räume, RetroAchievements-Konto, Meistgespielt, Meine Erfolge |
| System & Hilfe | Autostart, update_all, Einrichtung, Erste Hilfe, Sicherung & Umzug, Speicherplatz, Hilfe, Version |

Was ausgeblendet ist, wirkt weiter wie eingestellt. *Einstellung suchen*
findet auch hier jeden Punkt; steht „Alle:“ vor der Gruppe, gibt es ihn
nur in der vollen Ansicht. Auch die Ordner **Cores** und **Scripts**
stehen nur dort. Wege in diesem Handbuch gehen von der vollen Ansicht
aus. Hinweise, die Dragend selbst zeigt, nennen den passenden.

**Was in welcher Gruppe steckt** - die Übersicht, weil einzelne Punkte
weiter unten erklärt werden, aber nirgends beisammenstehen (volle
Ansicht):

| Gruppe | Enthält unter anderem |
|---|---|
| Aussehen | Layout-Pakete, Farbschema, Hintergrundbild, Schrift, Feinheiten, Schimmer, Zeitmaschine, Weihnachts-Deko, Ladebildschirm, Boot-Logo |
| Listen & Hauptseite | Ansichten, Kategorien sortieren und ausblenden, Ordner und Favoriten zuerst, ein Eintrag je Titel, Scrolltempo, Tastenlegende; in *Erweitert* die Filter |
| Bild & Röhre | Menü-Video (HDMI/CRT), **Bildrand** (Build 113), Röhren-Testbild |
| Musik & Ton | Musik, **Musik-Quelle** (eigene MP3s oder Internetradio), Lautstärke, Navigationstöne, Laufschrift, Equalizer |
| Cover & Spieldaten | **Cover nachladen**, **Spieldaten nachladen**, Miniaturen vorbereiten und prüfen, fremdes Artwork, Heft-Tests; in *Erweitert* Miniaturen leeren und der PC-Auftrag |
| Spiele & Cores | Spieleliste neu einlesen, ROM-Ordner suchen, ROM-Wächter, Core je System wählen, Core-Übersicht, **Arcade-Prüfung** (Abschnitt 8k), **Computer-Check**, Spiele löschen; in *Erweitert* Zaparoo |
| Attract & Zufall | **Attract-Modus** mit Wartezeit, Inhalt und Systemen, Zufalls-Zock-Systeme, Ziehung Spannung |
| Eingabe & Sprache | Sprache, Tastenbelegungs-Assistent, A/B tauschen, **Controller-Test**, Ausstieg am Pad |
| Netzwerk & Stream | Netzwerk & Bluetooth, **Verwaltung im Browser**, Browser-PIN, Handy-Seite, Stream-Overlay |
| Start & Updates | Autostart, auf NAS warten, Zeitzone, Updates, **Vorige Version zurückholen** (13d), Einrichtung erneut starten, Dragend-OSD (Beta) ein und aus |
| Sicherung & Hilfe | Erste Hilfe, **Sicherung & Umzug** (13c), **Spielstände sichern** (13e), **Speicherplatz** (13f), Aufräumen, **Fehler melden** (13), Anzeige neu aufbauen |
| RetroAchievements | RA an/aus, Anmeldedaten, *Popups & Anzeige* (die MiSTer-eigenen RA-Einstellungen, Build 95) |
| Dragend Town | Tafel, Post, Quiz, Netplay-Räume, was gemeldet wird |
| Statistiken & Erfolge | Trophäenraum, Jahresrückblick, Spieltagebuch, Top-10-Listen, Meilensteine, Wertungen |
| Info | Hilfe/Übersicht, Vorführung, Version und Build, Mitwirkende, Geheimnisse, als Gimmick **Invade-a-Load** auf dem C64-Core |

**"Weiterspielen" ganz oben im Hauptmenü** (falls vorhanden): schlägt
gezielt das Spiel vor, das du zuletzt gestartet, aber noch nicht als
durchgespielt markiert hast (F7, siehe Abschnitt 8m). Verschwindet von
selbst, sobald nichts mehr offen ist.

**"Sammlungen"** (falls vorhanden): automatische, kuratierte
Gruppierungen aus deiner Bibliothek - aktuell "Dieses Jahr entdeckt"
(Spiele, die du im laufenden Kalenderjahr zum ersten Mal gestartet
hast) und "Kurzweilige Spiele" (Spiele mit kurzer durchschnittlicher
Sitzungsdauer, mindestens 2 Starts nötig). Erscheint nur, wenn
tatsächlich etwas reinpasst.

**"Zufalls-Zock"** (im Hauptmenü unter
System oder als eigener Menüpunkt je nach Konfiguration): zieht drei
zufällige, noch nicht bewertete Spiele auf einmal zur Auswahl -
wiederholungsfrei, bis alle einmal dran waren. Praktisch, wenn "keine
Ahnung was ich spielen soll" zur echten Entscheidung werden soll,
statt nur ein einzelnes Zufallsspiel vorzuschlagen (siehe F11 in der
Tabelle unten).

**Eigene Ordnerstruktur wird 1:1 übernommen.** Hast du deine ROMs in
Unterordnern organisiert (z.B. "1 US-A-E", "2 Beliebt"), zeigt das
Frontend diese Ordner als eigene, anklickbare Einträge - beliebig
tief verschachtelt, genau wie auf dem Datenträger abgelegt. Enter/A
auf einem Ordner wechselt hinein, ESC/B geht eine Ebene nach oben
(erst ganz oben geht's zurück zu den Kategorien). Ordner erscheinen
immer zuerst in der Liste, danach die Spiele - beides alphabetisch.
Systeme ohne Unterordner zeigen weiterhin sofort die normale Liste.

**Uhrzeit + Netzwerksymbol unten rechts im Hauptmenü.** Die Uhrzeit
(HH:MM) steht immer da; das kleine Balkensymbol daneben erscheint nur,
wenn ein Netzwerk verbunden ist. Reine Statusanzeige ("Netzwerk
vorhanden"), keine echte Signalstärke. Wird alle 5 Sekunden neu
geprüft, ohne echten Netzwerkverkehr zu erzeugen.

| Eingabe                          | Funktion |
|-------------------------------------|----------|
| Hoch/Runter                        | Einzelne Position navigieren (beschleunigt beim Halten: 1->2->4->10) |
| Links/Rechts                       | Seitenweise blättern, hält am Anfang und Ende der Liste an (beim Halten nach kurzer Zeit zwei Seiten je Schritt) |
| Enter/A                            | Kategorie/Ordner öffnen bzw. Spiel/Script starten |
| ESC/B                              | Eine Ordner-/Menüebene zurück; im Hauptmenü: Beenden-Bestätigung |
| Ein Buchstabe (Tastatur, A-Z)      | Direktsprung zum nächsten Eintrag mit diesem Anfangsbuchstaben |
| F12 / Guide-Button                 | Echtes MiSTer-OSD öffnen (Joystick-Belegung, ini-Settings) |
| X-Button (Pad)                     | Aus dem OSD zurück ins Frontend |
| Y-Button (Pad) / F5 oder Medientaste "nächster Titel" (Tastatur) | Nächster Song (manueller Musik-Wechsel) |
| F11                                 | Zufälliges Spiel/Kategorie ("weiß nicht was ich spielen soll") |
| F8 / L2-Taste                       | Favorit umschalten (bei Spielen, seit Build 488 auch in Arcade) |
| R2-Taste (Pad)                      | Bild wechseln: Cover -> Bildschirmfoto -> Titelbild, nur was vorhanden ist (Abschnitt 8e-2, seit Build 294) |
| F7                                  | Durchgespielt-Status umschalten (nur bei Spiele-Einträgen) |
| **F10** (Tastatur) / **Select halten + Y** (Pad) | Ansicht umschalten: Liste -> Raster -> Galerie (Abschnitt 8r). Auf der Hauptseite merkt sich Dragend die Wahl (seit Build 496), in der Spieleliste gilt sie nur für die offene Kategorie |
| **F3 / F4** (Tastatur) / **Select halten + L / R** (Pad) | An den Listenanfang bzw. ans Listenende springen (seit Build 114) |
| **F6** (Tastatur) | Erfolge zum markierten Spiel, auch im Kontextmenü auf X (Abschnitt 8k) |
| Im laufenden Spiel: **F1** auf der Tastatur | Sofort zurück ins Frontend, ohne Haltezeit und ohne Umweg über MiSTers OSD |
| **X** (Pad) / **F1** (Tastatur) in der Liste | Kontextmenü (Spiel-Infos, Anleitung, Favorit, Suche, Filter, Buchstabe, Ansicht, Zufall) - seit Build 327 scrollt es mit, wenn nicht alle Einträge aufs Bild passen (^ und v am Rand) |
| Im laufenden Spiel: Esc auf der Tastatur, ~0,6s halten | Dasselbe wie F1, nur mit Haltezeit - die ist nötig, weil viele Spiele Esc selbst für ihr Pausemenü benutzen |
| Im laufenden Spiel: **Start + Select + L + R** am Pad, kurz zusammen halten (seit Build 326) | Dasselbe wie F1. Geht seit Build 380 mit jedem Pad außer an SNAC; am Pro Controller ist Start „+", Select „−" |
| Im laufenden Spiel: **F5** auf der Tastatur | Reset im laufenden Core, ohne Haltezeit (alle Cores, auch RA - lädt den Core NICHT neu, RA-Fortschritt bleibt erhalten) |
| / oder F2 (Tastatur) | Volltextsuche starten - Treffer auch mitten im Namen, nicht nur am Anfang (beide Tasten lösen exakt dieselbe Funktion aus) |
| **Select gedrückt halten + A** (Pad, seit Build 88) | Dieselbe Volltextsuche, aber mit einem Buchstabenraster auf dem Bildschirm - mit dem D-Pad bedienbar, A wählt, B geht zurück, das Feld OK beendet |
| **Select gedrückt halten + X** (Pad, seit Build 88) | Erfolge zum markierten Spiel (dasselbe wie F6, seit Build 494 auch im Kontextmenü auf X) |
| Select allein (Pad) | Zeigt kurz die Kombinationen an (seit Build 90 **kein** Zurück mehr - das macht B; sonst löste jedes abgebrochene Halten ein ungewolltes "zurück" aus) |
| Im laufenden Spiel: F12 -> "Exit to Menu Core" | Alternative über MiSTers eigenes Menü |

**Zum Zurückkehren aus einem laufenden Spiel:** Sobald ein Core läuft,
sperrt MiSTer die normale Tastatur-/Pad-Ebene komplett (selbst
nachgeprüft: `cat /dev/input/eventX` liefert während des Spiels 0
Bytes, egal was man drückt) - auf dem normalen Weg kommt dort kein
Tastendruck an, das ist eine Plattformgrenze, kein
Bug im Frontend. Es gibt aber Wege drumherum: die *rohe*
HID-Ebene einer angeschlossenen Tastatur bleibt auch während eines
laufenden Spiels lesbar. **Seit Build 326 gilt das auch für Pads, die
über den Nintendo-Treiber laufen** (Pro Controller, Joy-Con, Pads im
Switch-Modus): **Start + Select + L + R** zusammen kurz halten (eine
Viertelsekunde) bringt dich zurück ins Frontend. Andere Pads (z.B. ein
Empfänger im XInput-Modus) liefern dort nichts oder ein anderes Format.
**Seit Build 380 geht die Kombination mit jedem Pad**, das Linux kennt –
Xbox-Modus, D-Input, Switch-Modus, per Kabel, Empfänger oder Bluetooth:
MiSTer sperrt im Spiel nur die *Ereignisse* der Geräte, nicht ihren
*Zustand*, und den fragt das Frontend jetzt alle 0,2 Sekunden ab
(EVIOCGKEY). Nur Pads an **SNAC** sieht Linux nie – dort bleiben F1/Esc
oder MiSTers Menü. Esc etwas länger gedrückt halten (die
Haltezeit ist bewusst so gewählt, dass ein normaler kurzer
Esc-Druck in einem spieleigenen Pausemenü nicht aus Versehen den
Ausstieg auslöst) bringt dich deshalb direkt zurück ins Frontend.
Klappt das aus irgendeinem Grund nicht (z.B. keine Tastatur
angeschlossen), bleibt der Weg über MiSTers eigenes Menü: F12/
Menü-Taste am Pad öffnet MiSTers On-Screen-Menü über dem laufenden
Spiel, dort "Exit to Menu Core" wählen - sobald MiSTer wirklich ins
Menü wechselt, übernimmt das Frontend automatisch wieder.

## 5. Hintergrundmusik einrichten

1. Eigene MP3-Dateien nach `/media/fat/music/` kopieren (Ordner ggf.
   selbst anlegen).
2. Frontend neu starten - die Wiedergabe beginnt automatisch, zufällig
   gemischt.
3. Steuerung:
   - Y-Button am Pad, F5 oder die Medientaste "nächster Titel" auf der
     Tastatur (je nachdem, was gerade zur Hand ist): nächster Song
   - System -> "Music: On/Off": Musik komplett ein-/ausschalten
     (Status bleibt über Neustarts erhalten)
   - Musik pausiert automatisch, sobald ein Spiel oder Script startet,
     und läuft automatisch weiter, sobald du zurück im Frontend bist
4. Der aktuell spielende Titel läuft als Laufschrift oben neben dem
   "MiSTer"-Logo (Hauptmenü) und unterhalb der Spielinfos im
   Boxart-Block (Kategorie-Ansicht).

Ohne MP3s im Ordner oder ohne `mpg123` bleibt das Frontend einfach
stumm - keine Fehlermeldung, läuft nur ohne Musik weiter.

## 5b. Internetradio (Rainwave)

Neben eigenen MP3s kann auch ein **Internetradio** als Hintergrundmusik
laufen: **Rainwave** (rainwave.cc), ein kostenloser Sender für
Videospielmusik - mit fünf Kanälen (*Game*, *OCReMix*, *Covers*,
*Chiptune*, *All*). Es läuft über dasselbe `mpg123` wie die
MP3-Wiedergabe, braucht also **keine zusätzliche Software** - nur eine
Internetverbindung.

**Umschalten:** im Systemmenü unter **Musik & Ton -> „Musik-Quelle"**.
Der Eintrag schaltet der Reihe nach weiter: MP3 (eigene Dateien) ->
Radio: Game -> OCReMix -> Covers -> Chiptune -> All -> zurück zu MP3.
Die Wahl bleibt über Neustarts erhalten.

Der An/Aus-Schalter („Music: On/Off") bleibt davon unberührt - er regelt
nur, *ob* Musik läuft; die Quelle wählst du getrennt.

**Laufender Titel:** im Radiobetrieb zeigt die Laufschrift den
**wirklich gerade gespielten Titel** des Senders (Interpret - Titel)
statt eines Dateinamens - dieselbe Anzeige wie bei MP3s, oben neben dem
„MiSTer"-Logo und im Boxart-Block. Für Streamer praktisch: der Titel
geht **automatisch** auch ins OBS-Overlay (Abschnitt 12), ohne dass du
dort etwas einrichten musst.

Ohne Internetverbindung, oder wenn der Stream kurz abreißt, versucht das
Frontend von allein, sich wieder zu verbinden. Rainwave ist ein
kostenloser Dienst - wir hören hier nur passiv zu (anonym, ohne Konto).

## 6. Boxart und Spielinfos laden

**Im Hintergrund (seit Build 435).** *System → Cover & Spieldaten → „Cover nachladen“* und der Boxart-Schritt der Einrichtung bieten zuerst **„Im
Hintergrund laden“** an. Der Download läuft dann mit niedrigster
Priorität neben dem Frontend, du kannst weiter blättern und spielen. Die
Cover erscheinen nach und nach, am Ende kommt eine Meldung („Cover
geladen: … neu, … ohne Cover“). Während ein Spiel läuft, pausiert der
Download und geht danach weiter. Ruft man den Punkt während des Downloads
noch einmal auf, zeigt er den Stand (z. B. „SNES 120/845“) und bietet das
Abbrechen an. Beim nächsten Mal geht es dort weiter, wo er war, denn
Vorhandenes wird übersprungen. „Jetzt hier laden“ ist der bisherige Weg
über die Konsole.

Direkt auf dem MiSTer, kein PC nötig (bequemer geht es über
*System -> Cover & Spieldaten -> "Cover nachladen"*, oder über den
Scripts-Ordner im System-Menü):
```bash
python3 /media/fat/frontend/mister_boxart.py            # Cover, CRT-Groesse
python3 /media/fat/frontend/mister_boxart.py hd          # zusätzlich scharfe Cover für HDMI
python3 /media/fat/frontend/mister_boxart.py hd neu      # vorhandene Cover ERSETZEN
python3 /media/fat/frontend/mister_gameinfo.py           # Jahr/Genre/Spieler/Entwickler
```

**Woher die Cover kommen - zwei Stufen, erster Treffer gewinnt (seit Build 336):**

1. **Vom MiSTer selbst.** Bevor irgendetwas geladen wird, schaut der
   Download nach, ob **Update All** (Extra Content → Game Artwork DBs)
   oder ein Artpack die Cover schon unter `/media/fat/docs` oder
   daneben abgelegt hat, und sagt das gleich am Anfang („Gefunden: …
   Cover in … Systemen“). Diese Spiele werden nicht geladen, auch
   nicht im Modus `neu` - das Frontend zeigt sie ohnehin an.
2. **Aus dem Netz**, für alles, was dann noch fehlt. Je Cover der Reihe
   nach, bis ein Bild kommt (seit Build 500 in dieser Folge): der
   **Webhost von Dragend**, dann **thumbnails.libretro.com**, dann
   **GitHub**.

Den Webhost braucht es, weil Libretro viele Cover zwar in seiner Liste
führt, aber nicht ausliefert (am 30.12.2026 jedes vierte einer
Stichprobe). Er hat 32 Systeme. Arcade, DOS und Nintendo DS sind nicht
dabei, dort kommt das Cover weiter von Libretro.
Antwortet er nicht, geht es ohne ihn weiter. Wer ihn nicht nutzen will,
legt eine leere Datei `/media/fat/frontend/cover_host_aus` an. Die
Quelle steht hinter jedem Cover (seit Build 487), am Ende die Summe je
Quelle. Neue Cover sind sofort zu sehen, ohne Neustart (seit Build 500).
Die Namensliste am Anfang kommt fast immer von Libretro, das sagt
über die Cover selbst nichts.

**Woher die Spielinfos kommen:** aus der libretro-Datenbank (GitHub) –
Gattung, Jahr, Spielerzahl und seit Build 414 auch **Entwickler,
Publisher und Spielreihe**. Der Entwickler steht dann in der Info-Zeile
(wenn keine gamelist.xml einen Hersteller nennt) und hilft dem Filter,
„Ähnliche Spiele“ und dem Retro-Quiz. Wer schon einmal geladen hat,
startet *Spieldaten nachladen* einfach noch einmal: die alten
Datenbanken liegen im Zwischenspeicher, nur die drei neuen werden
geholt. Ist die SD-Karte voll, bleibt die alte Datei ganz und der
Lauf sagt, welche Systeme nicht gespeichert wurden; eine dabei
abgeschnittene Datenbank wird beim nächsten Lauf neu geholt. Für
Computer-Systeme, Neo Geo, Saturn, PlayStation und Mega-CD hat libretro
keine solchen Daten – dort hilft nur eine `gamelist.xml` (z. B. aus
Skraper).

**Wenn der Abruf scheitert (seit Build 415):** Spieledaten und Boxarts
laden nur über IPv4 – vorher stand dort oft „Errno 97 Address family not
supported“, das den eigentlichen Fehler verdeckte. Jetzt steht der Grund
da, zum Beispiel „raw.githubusercontent.com wird von einem DNS- oder
Werbeblocker gesperrt“ (dann dort freigeben) oder „lässt sich nicht
auflösen (DNS)“. Ist GitHub nicht erreichbar, sagt der Lauf das einmal
und nimmt für den Rest nur den Zwischenspeicher. Kommt Python nicht
durch, curl aber schon, lädt er über curl weiter.

Die Dateiendung wird nach dem **Inhalt** bestimmt, nicht nach dem
Namen auf dem Server - manche Server melden für Bilder einen falschen
Dateityp. Was kein Bild ist, wird nicht geschrieben, sondern an die
nächste Stufe weitergereicht.

**Fremdes Artwork und Spieldaten vom Gerät** lassen sich unter
*System -> Cover & Spieldaten -> "Fremdes Artwork"* ausschalten.
Standard ist **an**: die Quelle füllt nur Lücken und ersetzt nie
eigenes Artwork.

### Empfohlen: Boxarts, Screenshots und Anleitungen über Update All (Build 375)

**Am besten geeignet für das Frontend sind die Boxarts, Screenshots und
Anleitungen, die Update All mitbringt.** In Update All unter *Settings →
Extra Content* die **Game Artwork DBs** (Cover, Screenshots,
Titelbilder) und die **Anleitungen** (Manuals) auswählen – je nach
Fassung von Update All können die Einträge etwas anders heißen. Warum
gerade diese:

- Sie landen unter `/media/fat/docs/<System>/` – **genau dort, wo
  Dragend von selbst nachsieht**: Cover in `Artwork/`, Bildschirmfotos
  in `Screenshots/`, Titelbilder in `Titles/`, Anleitungen in den
  Anleitungsordnern daneben. Nichts kopieren, nichts umbenennen.
- Die **Dateinamen passen zu den MiSTer-Sammlungen**, die Zuordnung zum
  Spiel trifft also fast immer.
- Alles wird genutzt: das **Cover** in jeder Ansicht, **Screenshot und
  Titelbild** mit R2 (Abschnitt 8e-2), die **Anleitung** über das
  Kontextmenü (Abschnitt 8s-3), dazu **Jahr, Genre, Spieleranzahl und
  Beschreibung** (`gameinfo.tsv`).
- **Update All hält sie aktuell** – bei jedem Lauf kommt Neues dazu.

Was danach noch fehlt, lädt *System → Cover & Spieldaten → „Cover nachladen"*
nach; was Update All schon geliefert hat, wird dabei erkannt und nicht
noch einmal geladen.

### Cover über Update All beziehen — geht auch, ist aber kein Muss

Viele haben die Cover längst auf der Karte, ohne es zu wissen. **Update
All** (das bekannte MiSTer-Wartungsskript) kann die *MiSTer Game
Artwork Database* mitinstallieren; sie landet dann unter
`/media/fat/docs/<System>/Artwork/`. Beim Nutzer, der das gemeldet hat,
lagen dort **21.198 Cover** — ungenutzt.

Das Frontend liest diesen Ordner seit Build 115 von sich aus. Es muss
nichts kopiert, umbenannt oder umgewandelt werden: liegt das Cover
dort, wird es angezeigt (Stufe 1 der Liste oben).

**Das ist eine Möglichkeit, keine Voraussetzung.** Wer Update All nicht
nutzt oder nicht nutzen will, lädt die Cover einfach wie oben
beschrieben über *System → Cover & Spieldaten → „Cover nachladen"* — das
Ergebnis ist dasselbe. Und wer beides hat, bekommt keinen Konflikt:
eigenes Artwork hat immer Vorrang, die Datenbank füllt nur Lücken.

Nebenbei kommen aus denselben Ordnern auch **Jahr, Genre, Entwickler
und Spieleranzahl** (`gameinfo.tsv`) sowie seit Build 139 die
**Spielbeschreibungen** (siehe Abschnitt 8t).

### Artwork nachträglich hinkopieren (Build 298)

Das Frontend merkt sich, welche Cover es **nicht** gibt — sonst würde
jeder Scrollschritt dieselben fehlenden Dateien erneut suchen, und
genau das war als Hakeln an coverlosen Spielen gemeldet. Damit ein
nachträglich hinzugekommenes Cover trotzdem auftaucht, sieht das
Frontend im Stillstand nach, ob sich in den Artwork-Ordnern etwas
getan hat, und liest nur dann neu ein. Höchstens alle 30 Sekunden,
nie während du eine Taste hältst.

In der Praxis: **Cover hinkopieren, Hände vom Pad, nach ein paar
Sekunden ist es da.**

**Eine Grenze gehört dazu:** erkannt wird, wenn eine Datei *dazukommt,
verschwindet oder umbenannt wird*. Wird eine vorhandene Datei an Ort
und Stelle durch eine bessere **gleichen Namens** ersetzt, ändert sich
die Änderungszeit des Ordners nicht — dann hilft *System → Spiele & Cores →
„Spieleliste neu einlesen"* oder ein Neustart.

### „Miniaturen vorbereiten" — was es tut und wann es sich lohnt

Zu finden unter *System → Cover & Spieldaten → „Miniaturen vorbereiten"*.

**Im Hintergrund (seit Build 436).** Der Punkt bietet zuerst **„Im
Hintergrund“** an: Das Frontend bleibt bedienbar, die Miniaturen
entstehen mit niedrigster Priorität auf dem zweiten Kern, und während
ein Spiel läuft, pausiert es. Am Ende kommt dieselbe Meldung wie beim
bisherigen Weg. Ruft man den Punkt während des Laufs auf, zeigt er den
Stand und bietet das Abbrechen an; was fertig ist, bleibt. **„Jetzt
hier“** ist der bisherige Weg mit Fortschrittsbalken auf beiden Kernen:
schneller, dafür wartet man. Wer die Cover im Hintergrund lädt (Abschnitt
6), bekommt die Miniaturen danach von selbst dazu.

**Das Problem, das es löst.** Die Cover liegen im Original auf der
Karte, oft 900×1200 Bildpunkte. Auf den Bildschirm kommen sie aber in
drei viel kleineren Kästen — auf HDMI 733×909 für die Liste, 342×456
für die Galerie und 176×235 für das Raster. Jedes Cover muss also beim
allerersten Anschauen in *jeden* dieser Kästen gerechnet werden, und
das dauert auf dem MiSTer ein bis zwei Sekunden. Genau dieser eine
Moment ist das kurze Stocken, das man beim ersten Durchblättern einer
neuen Sammlung merkt.

**Was der Punkt macht.** Er rechnet diese Miniaturen einmal im Voraus
durch und legt sie im Zwischenspeicher auf der SD-Karte ab. Ab dann
sind sie sofort da — auch nach einem Neustart, denn der
Zwischenspeicher überlebt das Ausschalten.

**Was es kostet.** Zeit, einmalig, und Platz auf der Karte. Bei einer
großen Sammlung läuft das durchaus eine Weile; es lässt sich jederzeit
mit einer Taste abbrechen und später fortsetzen, und schon Berechnetes
bleibt erhalten. CRT und HDMI haben getrennte Zwischenspeicher — wer
beides nutzt, lässt es einmal je Betriebsart laufen.

**HDMI und Röhre in einem Durchgang (seit Build 472).** Läuft das
Dragend-OSD mit „HDMI + CRT“, entstehen beide Größen zusammen. Zwei
Prozesse teilen sich die Sammlung: Einer fängt vorn an, der andere hinten.
Der zweite rechnet je Cover erst HDMI und daraus gleich die Röhre, das
große Original wird dafür nur einmal gelesen. Bei jeder Taste und
während eines Spiels stehen beide still.

**Muss man das?** Nein. Ohne den Lauf funktioniert alles genauso, nur
holt sich das Frontend jede Miniatur eben in dem Moment, in dem du das
Spiel zum ersten Mal ansiehst. Wer eine kleine Sammlung hat, merkt
kaum einen Unterschied. Wer mehrere tausend Spiele hat und flüssig
durchblättern will, lässt es einmal über Nacht laufen.

**Und der Coverflow?** Er braucht jedes Cover in **drei** Größen
(Mitte, naher und ferner Nachbar). Zusammen mit den vier anderen wären
das sieben Miniaturen je Cover — bei einer großen Sammlung läge der
Lauf damit an der Grenze des Zwischenspeichers (150.000 Dateien) und
würde am Ende verdrängen, was er am Anfang gerechnet hat. Deshalb
nimmt der Lauf den Coverflow **nur mit, wenn er als Ansicht
eingestellt ist** (*System → Listen & Hauptseite → „Ansicht Spieleliste"*)
**oder seit dem letzten Start in einer Kategorie benutzt wurde** (seit
Build 322 — vorher zählte nur die Vorgabe). Wer ihn nie benutzt, zahlt
dafür also keinen Platz. Unabhängig davon bereitet das Frontend seit
Build 319 in jeder Ruhepause die nächsten zwanzig in allen drei Größen
vor.

**CRT und HDMI wechseln – bleibt alles liegen? (seit Build 376)** Ja.
Beide Betriebsarten haben ihren eigenen Ordner auf der SD-Karte
(`thumb_cache/sd` und `thumb_cache/hd`), und das Umschalten löscht
nichts. Zwei Dinge konnten trotzdem dazu führen, dass Cover scheinbar
neu gemacht wurden, und beide sind behoben:

- **Die Nummer des USB-Laufwerks.** Liegen deine Cover auf einem Stick
  oder einer Platte, hängt MiSTer sie der Reihe nach unter `usb0`,
  `usb1` … ein – nach einem Neustart kann das eine andere Nummer sein.
  Die Nummer zählt jetzt nicht mehr; was schon vorbereitet war, wird
  beim ersten Anzeigen nur umbenannt, nicht neu gerechnet.
- **Die Grenze des Zwischenspeichers.** Mit dem Coverflow braucht jedes
  Cover bis zu sieben Miniaturen; bei einer großen Sammlung war das mehr
  als die festen 150.000 Dateien, und die ältesten wurden wieder
  gelöscht. Jetzt zählt „Miniaturen vorbereiten“ vorher, wie viele deine
  Sammlung braucht, und die Grenze wächst mit (plus 15 % Luft, höchstens
  600.000).

**Miniaturen prüfen (seit Build 376).** Unter *System → Cover & Spieldaten →
„Miniaturen prüfen (je Kategorie)“* steht für den aktuellen Modus je
Kategorie, wie viele Cover es gibt und ob ihre Miniaturen schon auf der
Karte liegen – grün „alle fertig“, rot „… fehlen“, grau „keine Cover“.
Oben stehen die Zahl der gespeicherten Dateien und die Grenze. **A**
bereitet genau das Fehlende vor, **B** geht zurück. Gezählt wird mit
denselben Kästen wie beim Vorbereiten; das Ergebnis steht zusätzlich im
Log (`MINIATUREN PRUEFEN`). Spiele ohne Cover zählen seit Build 483 weder
hier noch beim Vorbereiten noch im Auftrag für den PC mit.

**Der Auftrag für PC/Browser (seit Build 393):** nach dem
Zusammenstellen der Cover prüft das Frontend, was schon im
Zwischenspeicher liegt – mit eigener Anzeige („Auftrag: was liegt schon
da?“) und deutlich schneller als vorher (der Ordner wird einmal gelesen
statt jede Miniatur einzeln zu fragen). Vorher stand das Bild in dieser
Phase scheinbar still.

**Schneller: im Browser rechnen lassen (seit Build 390).** In der
*Verwaltung im Browser* (Abschnitt 13j) gibt es den Reiter
**Miniaturen**: *Auftrag am MiSTer erstellen*, dann *Start* – PC,
Tablet oder Handy rechnen die fehlenden Miniaturen und legen sie auf
dem MiSTer ab. Siehe 13j.

Leeren lässt sich der Zwischenspeicher unter *System → Cover & Spieldaten → Erweitert →
„Miniaturen leeren"* — getrennt für CRT und HDMI.

**Einmalig empfehlenswert: der Lauf mit `neu`.** Beim Erzeugen der Cover
wurde früher schlicht jede zweite oder dritte Bildzeile weggeworfen -
die Vorlagen sind mehrere hundert bis über tausend Pixel breit, das Ziel
misst 300×350 (hd) bzw. 104×168 (sd), da ging entsprechend viel
verloren. Inzwischen wird über die zusammenfallenden Bildpunkte
gemittelt, was sichtbar sauberer aussieht. Cover, die du **vorher**
geladen hast, liegen aber weiterhin in der alten Qualität auf der Karte
und werden bei einem normalen Lauf übersprungen - `neu` erzeugt sie noch
einmal. Der Lauf dauert dann so lange wie beim ersten Mal und lässt sich
jederzeit mit Strg+C abbrechen und später fortsetzen.
**Nutzt du sowohl CRT als auch HDMI, führ beide Zeilen aus** - ohne den
`hd`-Lauf zeigt das Frontend auf HDMI die kleinen, für die Röhre
gedachten Cover einfach hochskaliert (wirkt verpixelt). Mit `hd` liegen
beide Größen nebeneinander vor (`art/` für CRT, `art_hd/` für HDMI),
das Frontend wählt automatisch die passende - nichts muss
gelöscht/ersetzt werden.

**Wenn ein Cover verkleinert werden muss, dauert das EINMALIG einen
Moment.** Das Frontend mittelt beim Verkleinern über die
zusammenfallenden Bildpunkte, statt einfach Bildzeilen wegzuwerfen -
das sieht deutlich besser aus, kostet beim allerersten Betrachten eines
Covers aber spürbar Rechenzeit (auf dem MiSTer grob ein bis zwei
Sekunden). Das Ergebnis landet danach im Zwischenspeicher auf der
SD-Karte: ab dem zweiten Mal ist es sofort da, auch nach einem
Neustart. Beim Scrollen passiert das grundsätzlich nicht - dort werden
noch nicht fertige Cover übersprungen und erst nachgeladen, wenn du
stehen bleibst.

Verkleinert wird praktisch immer. Seit Build 119 liegen die Cover im
Original auf der Karte (früher als fertig verkleinerte `.art`-Datei),
und ein 900×1200-Scan muss in jeden der drei Kästen gerechnet werden -
auf HDMI 733×909 für die Liste, 411×548 für die Galerie und 128×171
für das Raster.

Das ist der Grund, warum *„Miniaturen vorbereiten"* Zeit braucht und
warum Build 128/129 so viel Arbeit hineingesteckt haben. Die Rechenzeit
hängt dabei an der **Quelle** und nicht am Ziel.

Auf HDMI zeigt Dragend sein Menü immer in voller Auflösung. Die Auswahl
halb und viertel gibt es seit Build 474 nicht mehr. Hattest du eine davon
eingestellt, steht unter *System -> Bild & Röhre* noch *Menü-Auflösung
zurück auf voll*: einmal drücken, neu starten, danach ist der Punkt weg.

### JPEG-Arbeitskopien (seit Build 129)

Genau daran setzt die Arbeitskopie an. TurboJPEG kann ein JPEG gleich
**verkleinert dekodieren** (1/2, 1/4, 1/8 direkt aus dem Dekoder),
libpng kann das nicht. Aus einem JPEG ist dieselbe Arbeit deshalb
deutlich billiger - gemessen an einem 900×1200-Cover mit den drei
HDMI-Kästen:

| Quelle | „Miniaturen vorbereiten" |
|---|---|
| PNG | 689 ms |
| JPEG | **416 ms** |

Deshalb legt der Download seit Build 129 neben jedes heruntergeladene
PNG eine **JPEG-Arbeitskopie**. Das Original wird dabei nicht
angefasst - es bleibt liegen, genau wie seit Build 119 versprochen.
Liegen beide Dateien nebeneinander, nimmt das Frontend die `.jpg`.

**Für Cover, die schon auf der Karte liegen**, gibt es
`PC-Tools/arbeitskopien.py`. Auf einem PC dauert das Minuten, auf dem
MiSTer Stunden:

```bash
# Erst schauen, was passieren würde:
python arbeitskopien.py --ordner "D:\MiSTer\frontend\art" --probe

# Und dann wirklich:
python arbeitskopien.py --ordner "D:\MiSTer\frontend\art" --jobs 8
```

**Was das kostet:** rund 0,2-0,4 MB je Cover, zusätzlich zum Original.
Wer das nicht will, löscht die `.jpg`-Dateien einfach wieder - dann
nimmt das Frontend wieder die PNG. Kategorie-Abzeichen werden
übersprungen: JPEG kennt keine Transparenz, und die brauchen ihren
durchsichtigen Rand.

**Auch für Arcade** - läuft automatisch mit, keine eigene Option
nötig. Findet alle `_Arcade`-Ordner, sammelt die MRA-Dateinamen (das
ist bei MiSTer-Sammlungen üblicherweise schon der Spieletitel) und
lädt passende Cover von `libretro-thumbnails/MAME`. Spiele ohne
Datenbank-Treffer bleiben wie bei den Konsolen ohne Cover, landen aber
in `fehlend_ARCADE.txt`.

- Beide Skripte durchsuchen deine ROM-Ordner (SD-Karte und
  angeschlossene USB-Laufwerke) und holen passende Daten automatisch
  von thumbnails.libretro.com bzw. der libretro-database (jeweils mit
  GitHub-Spiegel als Fallback)
- Läuft mit mehreren parallelen Downloads statt einem nach dem
  anderen - macht bei großen Sammlungen einen spürbaren Unterschied
- Namensabgleich: exakt -> ohne Regions-Tags -> Ähnlichkeitssuche,
  bevorzugt in dieser Reihenfolge: USA > World > Europe > Japan > Germany
- Jederzeit mit Strg+C abbrechbar, setzt beim nächsten Start genau
  dort fort, wo es aufgehört hat
- ROMs ohne gefundenes Cover landen in `fehlend_<System>.txt` im
  jeweiligen `art`-Ordner unter `/media/fat/frontend/`

Alternative für den PC (`PC-Tools/boxart_fetch.py`, braucht
`pip install Pillow`, ebenfalls mit parallelen Downloads): dieselbe
Quelle vom Rechner aus abfragen und die fertigen `.art`-Dateien per
WinSCP hochladen. Nützlich für eigene Bildquellen (z.B.
emumovies.com) - dafür wandelt `PC-Tools/art_convert.py` beliebige
PNG/JPGs ins `.art`-Format um:
```
python art_convert.py --images "meine_bilder/SNES" --roms "D:\roms\SNES" --out "art_out\SNES" --profile sd
```

## 6b. Automatische Listen-Bereinigung + kuratierte Liste

Der Spiele-Scan räumt automatisch auf, ohne deine eigene
Ordnerstruktur anzutasten:
- Geht beliebig tief - eigene Sortierungen wie "1 TOP 100/Unterordner/
  Spiel.chd" werden vollständig gefunden.
- Bekannte Boot-/Test-Dateien (`boot.rom`, `mister-boot.*` usw.) werden
  ausgeblendet.
- Beta/Proto/Demo/Hack/Bad-Dump-Tags werden ausgefiltert.
- Mehrfach-Regionen desselben Spiels ("Spiel (USA)", "Spiel (Europe)")
  werden zu einem Eintrag zusammengefasst - beste Region gewinnt
  (USA > World > Europe > Japan > Germany). Bei vollständigen
  No-Intro-Sets kann das die Listengröße spürbar reduzieren.
- **Rein japanische ROMs werden komplett ausgeblendet** (nicht nur
  zusammengefasst, sondern generell rausgefiltert) - erkennt
  "(Japan)"/"[Japan]" und "(J)". Mehrfach-Region-Tags wie "(Japan,
  USA)" bleiben erhalten, da diese Version auch USA/Europa abdeckt.
  Gilt für den Frontend-Scan UND alle drei Boxart-/Info-Tools
  einheitlich.

Zusätzlich optional im System-Menü: **"Known games only (DB-matched
only)"** zeigt nur Spiele mit einem Treffer in der libretro-Datenbank
- so wie früher bei Hyperspin die XML-Datenbank pro System. Hat ein
System noch gar keine Metadaten geladen, wird es NICHT gefiltert
(kein Risiko einer leeren Liste). Wirkt sofort, ohne Neustart.

## 7. System-Hintergrundbilder — mit Build 87 entfernt

Bis Build 86 konnte pro System ein abgedunkeltes Konsolenfoto aus
`/media/fat/frontend/bg/` hinterlegt werden. Es erschien an zwei
Stellen: bildschirmfüllend hinter der Spieleliste, und klein in der
Boxart-Spalte als Ersatz, wenn ein Spiel kein eigenes Cover hatte.

**Beides ist mit Build 87 ersatzlos entfallen.** Der Grund war
Leistung, an beiden Stellen gemessen:

- Der bildschirmfüllende Hintergrund musste bei jedem Kategoriewechsel
  neu zusammengesetzt werden — bei 1920×1080 sind das 8,3 MB, zeilenweise
  in Python. Dazu hielt das Frontend bis zu vier solcher Vollbildpuffer
  im Speicher, bei 1080p rund 33 MB.
- Der kleine Ersatz in der Boxart-Spalte war die teuerste Einzeloperation
  im ganzen Frontend: 200–700 ms je Skalierung, und er wurde von keinem
  Vorauslader erfasst. Wer viele Spiele ohne eigenes Cover hat — und
  jeder Ordner zählt dazu —, bezahlte das beim Blättern immer wieder.

Fehlt ein Cover, erscheint seit Build 444 das Bild einer alten
Spieleschachtel mit dem Namen des Spiels, bei Ordnern ein Ordner im
gleichen Stil (siehe Abschnitt 7a). Der Ordner
`/media/fat/frontend/bg/` wird nicht mehr gelesen und kann gelöscht
werden; der Menüpunkt „System-Hintergrundbilder" ist entsprechend
verschwunden.

## 7a. Das Bild für Spiele ohne Cover und für Ordner

Hat ein Spiel kein Cover, zeigen Liste, Raster, Galerie und Coverflow
eine alte Spieleschachtel; im hellen Feld steht der Name (in der Liste
„keine Boxart vorhanden“, der Name steht dort direkt darunter). Ordner
bekommen einen Ordner im gleichen Stil. Hat ein Ordner ein eigenes
Cover, gewinnt das.

- Es sind zwei Dateien für alle Spiele: `ERSATZ_BOX.jpg` und
  `ERSATZ_ORDNER.jpg` in `/media/fat/frontend/sysart/`. Wer eigene
  Bilder möchte, ersetzt sie (gleicher Name, gleiches Seitenverhältnis:
  800×1127 und 800×932) – ein Update überschreibt sie nicht. Das helle
  Feld muss an derselben Stelle liegen, dort schreibt Dragend hinein.
- Für alles andere zählt das Spiel weiter als „ohne Cover“: Der
  Cover-Download sucht es, die Vorführung lässt es auf Wunsch aus.
- Fehlen die Dateien, erscheint wie früher „kein Artwork“.

## 7b. System-Artbox im Kategorien-Menü

Im Kategorien-Hauptmenü (Seite 1) erscheint rechts neben der Liste
eine Artbox mit dem Logo/Cover des gerade markierten Systems - wechselt
live beim Hoch/Runter-Blättern durch die Kategorien.

**Bereits im Build enthalten** (liegt in `frontend/sysart/`, muss
nicht mehr selbst erzeugt werden): **alle 48 Systeme** haben
inzwischen ein echtes Logo. Seit Build 79 sind das neben den ursprünglichen 14 auch
Atari 5200/7800, Jaguar, ColecoVision, CD-i, Sega 32X, Super Game Boy
und TurboGrafx-CD - deren Logos lagen schon länger im Unterordner
`_weitere_systeme_noch_nicht_unterstuetzt/` und sind jetzt an ihren
Platz gerückt, da es die Systeme nun wirklich gibt. Mit Build 80 kamen
3DO, Atari 2600, Atari Lynx, Famicom Disk System, Gamate, Intellivision,
Neo Geo CD, Vectrex und WonderSwan dazu.

Einen Platzhalter bekommt damit nur noch, wer eine eigene Kategorie
anlegt, für die es naturgemäß kein Logo gibt. In welchem Format
Nachschub gehört, steht in `docs/LOGOS_NACHLIEFERN.md`.

Eigene/weitere Bilder erzeugen - dafür gibt es seit Build 80 ein eigenes
Werkzeug (`art_convert.py` ist für Boxart da und skaliert auf die
kleinen Kästen, das passt hier nicht):
```
python PC-Tools/sysart_convert.py konsolen_logo.png frontend/sysart/SMS.art
```
Liegt das Logo auf schwarzem oder weißem Grund, kommt `--fluten` dazu;
ist es schwarze Schrift, zusätzlich `--aufhellen` (sonst wäre es auf der
dunklen Karte unsichtbar). Details in `docs/LOGOS_NACHLIEFERN.md`.
Datei nach `/media/fat/frontend/sysart/<Systemkey>.art` kopieren (z.B.
`sysart/SMS.art`, `sysart/NES.art`). Ohne passende Datei erscheint ein
dezenter Platzhalter statt eines Fehlers - kann also nach und nach
befüllt werden.

## 8. CRT-Bildschirme (15 kHz) einrichten

Fürs Menü/Frontend auf einem 15-kHz-Röhrenbildschirm sorgt dieser
Block am Ende der `/media/fat/MiSTer.ini` (wird über System ->
"Menu video: HDMI -> switch to CRT" im Frontend automatisch verwaltet,
muss also normalerweise nicht von Hand eingetragen werden):
```ini
[Menu]
vga_scaler=1
fb_terminal=1
video_mode=320,8,32,24,240,4,3,16,6048
```
Der Scaler kann nur einen Modus gleichzeitig - das Menü ist daher
entweder auf dem CRT oder auf HDMI sichtbar (Spiele selbst laufen
weiterhin auf beiden Ausgängen gleichzeitig, unabhängig vom Menü).

**Sicherheitsnetz gegen "kein Signal":** Schaltest du über System ->
Bild & Röhre von HDMI auf CRT um, obwohl gar kein CRT angeschlossen
ist, bleibt der Fernseher/Monitor nach dem automatischen Neustart
schwarz - und ohne eigene CRT-Erkennung (auf dem MiSTer technisch
nicht möglich) käme man ohne physischen Zugriff auf die Hardware da
nicht mehr raus. Deshalb zeigt das Frontend direkt nach dem Umschalten
einen deutlichen Hinweis mit Countdown an. Kommt innerhalb von 20
Sekunden keine einzige echte Eingabe (Taste/Pad) an - z.B. weil
tatsächlich kein CRT dranhängt und das Bild schlicht leer bleibt -,
schaltet das Frontend automatisch zurück auf HDMI und startet
selbstständig neu. Eine einzige Eingabe innerhalb der 20 Sekunden
bestätigt den CRT-Modus dagegen dauerhaft, der Hinweis verschwindet
und es wird nichts zurückgesetzt.

**Das Layout passt sich der kleinen Auflösung an.** Bei 240 Bildzeilen
werden Kopfblock, Zeilenabstände und die Breite der Logo-Spalte enger
gefasst als auf HDMI. Hintergrund: mehrere dieser Abstände standen als
feste Pixelzahl im Code und belegten bei 240 Zeilen den doppelten
Bildanteil wie bei 1080. Nachgemessen an echten, in beiden Auflösungen
gerenderten Bildern:

| | CRT 320x240 vorher | CRT 320x240 jetzt | HDMI 1920x1080 |
|---|---|---|---|
| Zeichen pro Zeile | 17 | **20** | 35 |
| Sichtbare Spiele | 10 | **13** | 17 |
| Kategorien im Hauptmenü | 7 | **9** | 12 |
| Anteil für den Kopfblock | 24 % | **20 %** | 18 % |

Auf HDMI und bei 640x480 ändert sich dadurch **nichts** - dort war kein
Mangel messbar. Der Overscan-Sicherheitsrand (siehe `OVERSCAN_X`/
`OVERSCAN_Y`) bleibt ebenfalls unangetastet: Platz am Bildrand zu holen
wäre bei einer Röhre genau der falsche Ort, dort wird ohnehin
beschnitten. Der breitere Listenanteil geht zu Lasten der Cover-Spalte,
die dafür einen kleineren Abstand zur Liste bekommt - unterm Strich
bleiben dem Cover 96 statt 101 Pixel Breite.

Die engere Zeilenhöhe hat dabei zwei ältere Zeichenfehler ans Licht
gebracht, die beide mit behoben sind (siehe CHANGELOG, Build 64): beim
Aufräumen einer Zeile blieb die unterste Pixelzeile jedes Buchstabens
stehen - sichtbar als farbiger Strich neben dem Text -, und Zeilen, über
die der Cursor gelaufen war, bekamen einen minimal helleren Hintergrund
als nie berührte. Beides fiel auf HDMI praktisch nicht auf und auf der
Röhre sofort.

## 8c. Zuletzt gespielt, Lade-Fortschritt

Automatisch aktiv, keine Einrichtung nötig:
- **"Zuletzt gespielt"**: neue Kategorie ganz oben im Hauptmenü,
  sobald du das erste Spiel gestartet hast - bis zu 100 Einträge,
  neuestes zuerst. Erscheint erst nach dem ersten Spielstart.
- **Lade-Fortschritt**: zeigt einen Fortschrittsbalken, falls die
  Spieleliste tatsächlich neu von der Platte eingelesen werden muss.
  Beim normalen, schnellen Cache-Treffer erscheint gar nichts davon.
- Vor einem tatsächlichen Scan wartet das Frontend kurz (bis zu 4
  Sekunden), falls USB-Laufwerke gerade erst nach einem Kaltstart
  einhängen - verhindert, dass ein zu früh gestarteter Scan
  fälschlich weniger Spiele findet.
- **Der Start liest die Liste jetzt während einer Wartezeit ein
  (Build 303).** Direkt nach dem Start schaltet das Frontend per F9 auf
  seinen eigenen Bildschirm um und muss dem MiSTer danach eine kurze
  Frist lassen. Gemessen waren das 465 ms, in denen schlicht nichts
  geschah - während gleich danach das Einlesen der Spieleliste mit
  538 ms der größte Einzelposten des ganzen Starts war. Das Einlesen
  läuft jetzt während dieser Frist mit. **Nur der schnelle Fall**: ist
  die Liste unverändert, kommt sie aus dem Zwischenspeicher. Muss
  wirklich neu gescannt werden oder hängt ein USB-Laufwerk noch nicht,
  macht das Frontend alles wie bisher, mit Fortschrittsbalken und
  Warten - das gehört auf den Bildschirm und nicht in einen
  Hintergrundfaden.

## 8b. Optische Verfeinerungen

Automatisch aktiv, keine Einrichtung nötig:
- **Pro-System-Akzentfarbe**: Markierung, Boxart-Rahmen und
  Artbox-Rahmen färben sich passend zum aktuellen System (NES-Rot,
  Sega-Blau, SNES-Lila usw.).
- **Pulsierende Markierung**: dezentes, bewusst langsames
  Aufhellen/Abdunkeln der Auswahl. Mit *System → Aussehen →
  Markierungs-Schimmer* auf AUS bleibt eine ruhige, dunkle Fläche mit
  einem Strich in der Systemfarbe, auch in den Spielelisten (seit
  Build 500).
- **Glow-Effekt** um die Markierung, **Schlagschatten** unter dem
  Boxart-Cover — seit Build 299 ein **weicher Verlauf** statt einer
  Fläche mit harter Kante (siehe unten).
- **Equalizer-Balken** neben der Now-Playing-Anzeige, solange Musik
  läuft (rein animiert, keine echte Lautstärke-Messung).

### Der weiche Schatten (Build 299)

Er kam zusammen mit einer Tempo-Änderung, und das ist kein Zufall: die
Karte unter dem Cover wurde bei **jedem** Scrollschritt aus 47
Rechtecken neu zusammengesetzt, obwohl sie immer gleich aussieht. Jetzt
wird sie **einmal je Größe vorgerechnet** und danach nur noch kopiert.

Und *weil* sie nur einmal entsteht, darf der Schatten ein echter
Verlauf sein: ein Verlauf kostet im Scrollweg nichts mehr als eine
Fläche. Vorher wäre er undenkbar gewesen — er hätte die 47 Rechtecke
vervielfacht. **Design und Tempo waren hier dieselbe Arbeit.**

Nichts einzustellen, nichts abzuschalten. Ohne `libdragend` (oder mit
abgeschaltetem C-Teil) fällt automatisch der alte Weg mit der harten
Kante ein — das Bild ist dann das von Build 298.

Falls dir das zu unruhig ist: die pulsierende Markierung und die
Equalizer-Balken lassen sich jeweils einzeln über System ->
Aussehen und Musik & Ton abschalten (z.B. praktisch, um zu testen, ob das beim
HDMI-Scrollen etwas bringt). Glow-Effekt und Schlagschatten bleiben
bewusst code-only - sag Bescheid, falls du dafür auch einen
Menüschalter hättest.

## 8d. Attract-Modus / Bildschirmschoner

Nach 90 Sekunden ohne Eingabe (einstellbar unter *System -> Attract & Zufall
-> "Attract startet nach"*, von 30 Sekunden bis 15 Minuten) erscheint
automatisch ein zufälliges
Spiel großflächig mit Cover, Titel und Systemname - wechselt danach
alle 6 Sekunden weiter (vermeidet dabei Wiederholungen, solange mehr
als ein Spiel vorhanden ist). Jede beliebige Taste beendet den
Attract-Modus sofort und bringt dich genau dorthin zurück, wo du
vorher warst - die Taste selbst löst dabei nichts Zusätzliches aus.

Praktisch für Vorführungen/Streams: läuft das Menü eine Weile im
Hintergrund, zeigt's von selbst eine Art Diashow der eigenen Sammlung.

Über System-Menü an-/ausschaltbar (Standard: an). Betroffen sind nur
echte Spiele-Systeme (Zuletzt gespielt/Scripts/System bleiben außen
vor).

**Seit Build 334 nur Spiele mit Cover.** Der Attract-Modus zeigt nur
noch Spiele, zu denen ein Cover da ist — nach derselben Regel wie das
Bild selbst: auf HDMI (ab 720 Zeilen) zählt nur ein Cover in `art_hd/`,
auf der Röhre eines in `art/` oder `art_hd/`. Findet sich keins, startet
der Attract-Modus nicht. Geprüft werden nur die Spiele, die er zieht,
nicht die ganze Sammlung (seit Build 335 — in Build 334 kostete das bei
jedem Start 15 Sekunden).

**Seit Build 335 bedienbar:** im Attract-Modus startet **OK** das gezeigte
Spiel (mit derselben Core-Frage wie der Zufallsstart), **Links/Rechts**
wechselt das System (Systeme ohne ein einziges Cover werden
übersprungen). Jede andere Taste weckt wie bisher nur auf.

**Seit Build 419 auch mit Gameplay.** Unter *System → Attract & Zufall →
„Attract zeigt“* wählst du:

| Einstellung | Was passiert |
|---|---|
| **nur Cover** (Vorgabe) | wie bisher: alle 6 Sekunden ein anderes Cover |
| **Cover + Gameplay** | 30 Sekunden Cover, dann läuft das gerade gezeigte Spiel (oder ein anderes, wenn dieses nicht geht), danach wieder Cover … |
| **nur Gameplay** | ein Spiel nach dem anderen, dazwischen kurz das Cover |

Wie lange ein Spiel läuft, stellst du direkt darunter ein:
*„Attract-Gameplay je Spiel“*, 30 Sekunden bis 3 Minuten (Vorgabe:
1 Minute; der Punkt erscheint nur, wenn Gameplay gewählt ist). Gut zu
wissen:

- **Gameplay heißt meist die Demo des Spiels selbst.** Ohne Eingabe zeigt
  ein Spiel erst den Titelbildschirm und oft nach 20–60 Sekunden seine
  eigene Spieldemo. Arcade macht das schnell, Konsolenspiele sehr
  unterschiedlich. Unter 45 Sekunden siehst du oft nur Titelbildschirme.
- **Gespielt wird nur, was ohne Fragen anläuft:** Arcade (eine `.mra`,
  deren Core und ZIP-Dateien da sind) und Modul-Konsolen – NES, SNES (auch
  SMW-Hacks), Mega Drive, Master System, Game Gear, SG-1000, 32X,
  PC Engine, Game Boy, Game Boy Color, GBA, Atari 2600/7800, WonderSwan.
  CD-Systeme, Computer und Systeme mit BIOS-Pflicht bleiben bei den Covern.
- **Jede Taste beendet** den Attract-Modus – auch während ein Spiel läuft
  (über den Tastenzustand, das geht auch, während MiSTer die Pads hat).
  Die Taste landet dabei auch kurz im Spiel; danach bist du im Frontend,
  wo du vorher warst.
- **Jeder Wechsel kostet ein paar Sekunden Schwarzbild,** weil der Core
  geladen wird; manche Fernseher blenden kurz „kein Signal“ ein. Der Ton
  kommt in der Zeit aus dem Spiel.
- **Nichts wird gemerkt:** keine Spielzeit, kein Tagebuch, keine Erfolge,
  kein Town, kein „Wie war's?“, nichts unter „Zuletzt gespielt“.
- **Spielstände bleiben, wie sie waren.** Vor dem Start merkt sich
  Dragend den Ordner `/media/fat/saves` und sichert den Spielstand des
  Spiels (in den Arbeitsspeicher). Danach wird, was neu dazukam, wieder
  entfernt, und ein veränderter Spielstand zurückgeschrieben. Seit Build
  423 genauso `/media/usbN/saves`, falls im OSD „Speicher: USB“ gewählt
  ist.
- Startet ein Spiel dreimal hintereinander nicht, bleibt der
  Attract-Modus für diesen Durchgang bei den Covern.

**Seit Build 421: welche Systeme.** Unter *System → Attract & Zufall →
„Attract-Systeme“* schaltest du jedes System einzeln an oder aus –
etwa nur SNES und NES. Das gilt für Cover und Gameplay gleichermaßen;
Arcade steht mit in der Liste (Arcade-Spiele laufen nur im Gameplay).
Bedienung wie beim Zufalls-Zock: hoch/runter wählt, A oder links/rechts
schaltet, oben „Alle Systeme an/aus“, B speichert. Ist keines gewählt,
zeigt der Attract-Modus wieder alle – auch Systeme, die später
dazukommen. Hat keines der gewählten Systeme ein Cover (etwa nur Arcade)
und ist Gameplay eingestellt, beginnt der Attract-Modus gleich mit einem
Spiel.

**Controller-Test (seit Build 335).** Unter *System → Eingabe & Sprache
→ „Controller-Test"* zeigt das Frontend je Gerät die gerade gedrückten
Tasten — auch mehrere gleichzeitig, etwa Start+Select+L+R — mit dem, was
das Frontend daraus macht (z.B. „A (ok)"), und die Richtung von
Steuerkreuz und Stick. Zurück: eine Taste zwei Sekunden halten oder Esc.

## 8e. Favoriten

Eigene, bewusst kuratierte Auswahl - unabhängig von "Zuletzt
gespielt" (das füllt sich automatisch, Favoriten nur durch dich
selbst). F8 (Tastatur) bzw. **L2** (Gamepad) schaltet den
Favoritenstatus des gerade markierten Spiels um - funktioniert nur bei
echten Spiele-Einträgen, nicht bei Ordnern, Scripts oder Cores.
Favorisierte Spiele zeigen ein kleines "*" vor dem Namen.

**Seit Build 488 auch in Arcade**, mit L2, mit F8 und im Kontextmenü auf X.
Erkannt wird ein Arcade-Spiel an seiner Datei: Der Stern gilt deshalb auch
für die Kopien in anderen Ordnern, aber nicht für ein gleichnamiges
Konsolenspiel. Hat ein Spiel mehrere Fassungen, steht danach die markierte
in der Liste. Ältere Builds zeigen diese Favoriten nicht an, verlieren sie
aber auch nicht.

**Seit Build 294 ist R2 nicht mehr derselbe Schalter.** Vorher taten L2
und R2 genau dasselbe; R2 wechselt jetzt die Bildart (Abschnitt 8e-2).
Der Favorit sitzt weiter auf L2 und auf F8.

L2 funktioniert dabei unabhängig davon, ob dein Pad die Taste als
eigene Taste oder als analogen Trigger sendet (bei vielen
Xbox-artigen Controllern üblich) - beides wird erkannt. L1/R1 bleiben
unverändert fürs Blättern zuständig, lassen sich aber genau wie jede
andere Taste über den Assistenten (Abschnitt 10) umbelegen.

## 8e-2. Drei Bildarten: Cover, Bildschirmfoto, Titelbild

MiSTers `update_all` bietet unter *Settings → Extra Content → Game
Artwork DBs* nicht nur Cover an, sondern auch **Screenshots** und
**Title Screens**. Wer sie heruntergeladen hat, findet sie unter
`/media/fat/docs/<System>/Screenshots` bzw. `.../Titles`. Seit Build 498 holt sie
auch Dragend PC, je System oder nur für ein Spiel (Abschnitt 13k).

Beim markierten Spiel wechselt **R2** zwischen diesen Bildern durch -
und zwar nur zwischen denen, die es für dieses Spiel wirklich gibt.
Gibt es nur ein Bild, sagt das Frontend das und ändert nichts.

Unten links auf dem Cover steht dann ein kleiner Vermerk wie
`R2 1/3` - die erste Zahl ist das gerade gezeigte Bild, die zweite,
wie viele es gibt. **Der Vermerk erscheint nur, wenn es wirklich
etwas zu wechseln gibt**; bei Spielen mit nur einem Bild bleibt die
Ecke leer.

Zwei Dinge dazu, die Absicht sind:

- **Ein Bildschirmfoto landet nie von selbst an der Stelle eines
  Covers.** Die Vorgabe ist immer das Cover; die anderen Bilder
  kommen nur, wenn du R2 drückst.
- **Die Umschaltung hält nicht über einen Neustart.** Sie ist ein
  Hinsehen, keine Einstellung - was man versehentlich drückt, soll
  nicht dauerhaft die Verpackung ersetzen.

Eigenes Artwork behält überall Vorrang: die Reihenfolge bleibt
eigener `art/`-Ordner → `gamelist.xml` → fremde Datenbank. Die beiden
neuen Bildarten kommen ausschließlich aus der fremden Datenbank -
dort liegen sie.

Erscheint als eigene Kategorie "Favoriten" direkt nach "Zuletzt
gespielt" und verschwindet automatisch wieder, sobald keine Favoriten
mehr vorhanden sind.

## 8f. Uhrzeit-Synchronisierung

MiSTer hat keine batteriegepufferte Echtzeituhr - die Systemuhr
startet bei jedem Neustart nahe Null. Das Frontend holt sich die
aktuelle Uhrzeit deshalb selbst per Internet (SNTP), gleich am Anfang
- vorausgesetzt, ein Netzwerk ist vorhanden. Ohne Netzwerk wird gar
nichts versucht, mit Netzwerk aber ohne Antwort vom Zeitserver bricht
der Versuch nach kurzer Zeit von selbst ab.

**Zeitzone:** Der Zeitserver liefert grundsätzlich UTC - da MiSTer
keine eigene Zeitzonen-Datenbank hat, muss der Versatz zur eigenen
Ortszeit einmalig manuell eingestellt werden. Im System-Menü:
"Zeitzone: UTC±X -> nächste" schaltet in 0,5-Stunden-Schritten durch
(z.B. UTC+2 für deutsche Sommerzeit, UTC+1 für Winterzeit). Nach dem
Umschalten wird die Uhr sofort neu synchronisiert, kein Neustart nötig
(vorausgesetzt, gerade Netzwerk vorhanden). Ohne Einstellung: UTC.

**Seit Build 431:** Hast du deinem MiSTer selbst eine Zeitzone gegeben
(Datei `/media/fat/linux/timezone`), gilt diese. Dragend stellt die Uhr
dann in UTC, und Linux rechnet die Ortszeit samt Sommer- und Winterzeit
selbst. Im Menü steht dann z. B. „Zeitzone: UTC+1 (MiSTer)“, der eigene
Versatz spielt keine Rolle. Vorher kamen beide zusammen, und die Uhr
sprang kurz nach dem Start eine Stunde zurück. Solche Sprünge übersteht
Dragend jetzt auch selbst: Die Hintergrund-Aufgaben warten nicht mehr
auf die Uhrzeit, und das Protokoll vermerkt einen Sprung als
`UHR-SPRUNG:`.

## 8f-1. ROM-Ordner mit anderem Namen oder an anderer Stelle (seit Build 437)

Das Frontend sucht ROMs in den üblichen Ordnern je System, also
`games/SNES`, `games/MegaDrive`, `games/PSX` usw. auf der Karte, den
USB-Laufwerken und dem Netzlaufwerk. Heißt ein Ordner anders („Super
Nintendo“, „SFC“, „Sega Genesis“) oder liegt er woanders (z. B.
`/media/usb0/ROMs/snes` oder `/media/fat/Retro/Nintendo/SNES`), findet
**System → Spiele & Cores → „ROM-Ordner suchen“** ihn:

- erkannt **am Namen** (Groß-/Kleinschreibung, Leerzeichen und
  Bindestriche egal) oder **an den Dateien** darin (mindestens drei mit
  einer Endung, die nur ein System hat, etwa `.sfc` oder `.gba`);
- bis zu drei Ebenen tief, auf allen Laufwerken und auf der Karte;
- **jeder Fund wird einzeln bestätigt** („Übernehmen“, „Diesen und alle
  weiteren übernehmen“, „Überspringen“, „Nicht weiter fragen“);
- übernommene Ordner merkt sich das Frontend in
  `/media/fat/frontend/rom_orte.json` und liest danach neu ein. Die
  Spiele erscheinen in der richtigen Kategorie und starten wie alle
  anderen. **Verschoben oder umbenannt wird nichts.**
- Wechselt ein USB-Laufwerk nach einem Neustart die Nummer (`usb0` →
  `usb1`), wird derselbe Ordner dort gefunden.
- Ruft man den Punkt erneut auf, kann man neu suchen oder alle
  gespeicherten Ordner wieder vergessen.

Die Suche läuft auch am Ende der Einrichtung (nur wenn etwas gefunden
wird, fragt sie nach).

## 8f-2. ROMs auf einem NAS/Netzlaufwerk

Liegen deine ROMs über CIFS/SMB oder NFS auf einem Netzlaufwerk statt
auf SD-Karte/USB, kann es beim Booten passieren, dass unser Scan
startet, bevor die Verbindung wirklich steht - die dann leere oder
unvollständige Spieleliste würde sogar dauerhaft gecacht werden.

Dafür gibt's im System-Menü die Option **"Beim Start auf NAS/Netzwerk
warten"** (Standard AUS). Eingeschaltet wartet das Frontend beim Start
erst auf eine Netzwerkverbindung und darauf, dass sich der Inhalt der
ROM-Ordner nicht mehr ändert, bevor gescannt wird. Für SD-Karte/USB
(die meisten Nutzer) lass die Option einfach aus - sie würde dort nur
unnötig verzögern.

**Das erste Einlesen über das NAS (seit Build 341).** Über das Netz kostet
jeder Zugriff eine Rückfrage beim NAS. Das Frontend liest deshalb mehrere
Systeme gleichzeitig ein (sechs, sobald eine Netzfreigabe eingehängt ist,
sonst zwei) und merkt sich das Inhaltsverzeichnis jedes Zips: ein Zip wird
nur einmal geöffnet und danach erst wieder, wenn es sich geändert hat. Im
Log (`/tmp/frontend.log`) steht je System eine Zeile `Einlesen: <System> -
N Einträge, X ms` - damit ist zu sehen, wo die Zeit bleibt.

**Leere Bildordner werden gemerkt (Build 347).** Für die fremde
Cover-Datenbank sieht Dragend auch neben den ROMs nach – auf einer
USB-Platte kostete die Frage nach einem Ordner `Artwork`, den es dort
nicht gibt, bis zu 0,4 Sekunden (Bench 26), weil dafür der ganze
ROM-Ordner gelesen werden muss. Was fehlt oder keine Bilder hat, merkt
sich Dragend jetzt in `/media/fat/frontend/art_leer.json` und fragt beim
nächsten Start nicht mehr. Ändert sich der Ordner darüber, wird wieder
gefragt. Weil Windows auf FAT-Datenträgern diese Änderung nicht
vermerkt, sieht Dragend etwa 20 Sekunden nach dem Start im Hintergrund
noch einmal nach; neue Bilder erscheinen dann von selbst.
`Spieleliste neu einlesen` vergisst alle Merker.

## 8g. Themes/Farbschemata

Im System-Menü: "Farbschema" schaltet der Reihe nach durch die
Farbschemata - Dunkel (Standard), Hell, Retro-Grün, seit Build 491 auch
Nachtblau, Kino, Neon, Papier und Bernstein. Die
Pro-System-Akzentfarben bleiben dabei bewusst unverändert, nur
Hintergrund/Text/Panel wechseln.

## 8h. Navigations-Soundeffekte

Im System-Menü: "Navigationstöne" schaltet kurze Klicktöne
beim Bewegen/Bestätigen/Zurückgehen ein oder aus (Standard: AN). Die
Töne werden beim ersten Start selbst erzeugt (keine Downloads nötig)
und laufen parallel zur Hintergrundmusik.

**Lautstärke ohne Hänger (seit Build 420).** Die Lautstärke steckt in den
Tönen selbst (das Abspielprogramm hat keinen Regler). Bis Build 419
wurden deshalb bei jedem Druck auf *Musik & Ton → Lautstärke* alle
Töne gelöscht und Wert für Wert neu gerechnet – auf dem MiSTer Sekunden,
in denen das Frontend kurz hing. Jetzt werden sie einmal je Start
gerechnet und danach nur noch umskaliert; ab dem zweiten Druck dauert
das wenige Millisekunden, und es fehlt dabei nie ein Ton.

## 8h-2. Zufalls-Zock: die Ziehung mit Ton (Build 246)

Im System-Menü unter *Attract & Zufall*: **"Ziehung Spannung"**,
Stufen `aus / 1,0s / 2,0s / 3,0s / 5,0s`, Standard **2,0s**.

Drückt man in Zufalls-Zock auf *Neu ziehen* (oder betritt den
Bildschirm), laufen die Titel für diese Zeit wie auf einem Rad über den
Schirm — immer langsamer werdend — und dazu läuft ein Ziehungssound.
Danach stehen die drei gezogenen Spiele da.

**Warum es diese Einstellung überhaupt gibt:** das Ziehen selbst dauert
nichts. Drei Spiele aus einer gemischten Liste zu nehmen ist eine
Listenoperation; Zeit brauchen nur die drei Cover, und die liegen bei
warmem Zwischenspeicher in Millisekunden da. Ein Sound „bis die Spiele
erscheinen" wäre also nach einem Wimpernschlag abgebrochen. Die
Spannungsphase ist deshalb **bewusst Wartezeit** — und damit etwas, das
man abschalten können muss. `aus` stellt genau das Verhalten von vor
Build 246 wieder her: kein Warten, kein Ton.

Die Cover werden **während** der Phase geladen. Die Phase kostet also
nur, was über die Ladezeit hinausgeht, und nicht beides hintereinander.

**Jede Taste überspringt** die Ziehung und wird dabei verbraucht — ein
gehaltener OK-Knopf startet also nicht gleich ein Spiel.

**Seit Build 418** haben die drei Spielzeilen bei jeder Ziehung dieselbe
Schriftgröße (so groß, dass 44 Zeichen passen – auf HDMI eine Stufe
größer als der übrige Text, auf der Röhre normal). Ein längerer Titel
wird mit „~“ gekürzt, das System bleibt stehen. Vorher richtete sich die
Größe nach der längsten der drei Zeilen und sprang von Ziehung zu
Ziehung. Außerdem öffnet der Bildschirm schneller: gegen die
gespielt-Liste geprüft werden nur noch die gezogenen Spiele, nicht mehr
vor dem ersten Bild der ganze Bestand.

**Eigener Klang:** gespielt wird `/media/fat/frontend/sfx/zufall_ziehung.mp3`.
Die Datei liegt bei; wer einen anderen Klang will, legt einfach seine
eigene MP3 unter diesem Namen dorthin. Fehlt die Datei, erzeugt das
Frontend einen Ersatzklang (einen beschleunigenden Wirbel) — stumm
bleibt die Ziehung nie.

**Der Schalter "Navigationstöne" redet NICHT mit** (korrigiert
in Build 247). In Build 246 hing der Ziehungssound zusätzlich daran —
wer die Klicktöne beim Scrollen abgeschaltet hatte, hatte damit auch
die Ziehung stumm, ohne dass irgendwo stand, woran es liegt. Es gibt
genau einen Schalter für das ganze Feature: die Dauer oben. Steht sie
auf "aus", passiert nichts; steht sie auf einer Dauer, gehört der Ton
dazu.

**Hörst du nichts?** Dann sagt diese Probe in Klartext, woran es liegt
— sie geht die ganze Kette durch (Ordner, Datei, Abspielprogramm,
Einstellungen, belegte Soundkarte) und spielt am Ende einmal ab:

```
python3 /media/fat/frontend/sound_probe.py
```

Seit Build 247 steht außerdem eine Zeile in `/tmp/frontend.log`, wenn
für einen Klang gar keine Datei gefunden wurde — vorher kam dort
nichts, und genau das machte die Suche unnötig schwer.

### Aus welchen Systemen gezogen wird (Build 354)

Im System-Menü unter *Attract & Zufall*, direkt über der Ziehung:
**„Zufalls-Zock-Systeme: alle"**. Dort steht jedes System, das Spiele
hat, mit ihrer Zahl – **A** oder **Links/Rechts** schaltet es an oder
aus, ganz oben gibt es „Alle Systeme an" und „Alle Systeme aus", **B**
speichert. Unten steht, wie viele Spiele dann im Topf sind.

Wer nur SNES, Mega Drive, NES und Game Boy will, schaltet erst alles
aus und dann diese vier an. Gemerkt wird, was **an** ist – ein System,
das später dazukommt, ist also nicht automatisch dabei. „Alle Systeme
an" heißt dagegen wirklich alle, auch künftige. Ist beim Speichern gar
keines an, zieht der Zufalls-Zock wieder aus allen; ein leerer Topf
wäre eine Sackgasse. Gespeichert in
`/media/fat/frontend/zufallszock_systeme.json`.

Nur der Zufalls-Zock richtet sich danach – Attract-Modus,
Zufallsstart (F11) und Sammlungen ziehen weiter aus allem.

**Seit Build 457** ist auf der Röhre unten alles frei: der zweizeilige
Hinweis verdeckt „Zurück“ nicht mehr. Auf der Startseite des gewählten
Spiels wird ein langer Titel umgebrochen, und das Cover endet über dem
Hinweis.

## 8h-3. Die Hauptseite selbst einrichten (Build 250)

Im System-Menü unter *Listen & Hauptseite*: **„Kategorien sortieren
und ausblenden"**.

Du bekommst eine Liste aller Kategorien in ihrer jetzigen Reihenfolge.
Bedienung:

| Taste | Was sie tut |
|---|---|
| Hoch/Runter | Auswahl bewegen |
| Links/Rechts | Kategorie **ein- oder ausblenden** |
| Enter | Eintrag **aufnehmen** — dann verschiebt Hoch/Runter ihn; Enter legt ihn wieder ab |
| Zurück / ESC | speichern und zurück |

Der aufgenommene Eintrag steht in der Zeile als `= Name =`, man sieht
ihn also wandern. Die Nummer links sagt, wie weit man gekommen ist,
ohne zählen zu müssen.

**„System" steht nicht in der Liste, und das ist Absicht.** Es bleibt
immer sichtbar und immer zuletzt. Wer es ausblenden oder vorziehen
könnte, käme an die Einstellungen nicht mehr heran — und um die Datei
von Hand zu löschen, bräuchte man SSH. Auch eine von Hand verstellte
`/media/fat/frontend/hauptseite.json` kann es nicht ausblenden.

**Auf einer neuen Karte** stehen seit Build 489 Arcade und die Sammlungen
vor den Konsolen. Hast du Dragend schon benutzt, ändert sich an deiner
Reihenfolge nichts.

**Eine neu hinzugekommene Kategorie bleibt sichtbar.** Stellst du ein
System dazu oder merkst einen Filter, erscheint es am Ende (vor
„System") und kann von dort verschoben werden — es verschwindet nicht,
nur weil es in der gespeicherten Reihenfolge noch nicht steht.

Ausgeblendet ist nicht gelöscht: die Kategorie steht im Editor weiter
in der Liste, nur in Grau, und ein Druck auf Links/Rechts holt sie
zurück.

## 8h-3b. Die Kategorie „Hybrid & Ports“ (Build 483)

Bei einem Hybrid läuft das Spiel auf dem ARM-Prozessor des MiSTer, Bild und Ton gibt
ein Core im FPGA aus. Diese Spiele stehen seit Build 483 zusammen in *Hybrid & Ports*.
Die Kategorie hieß vorher *Custom Cores*. Was du dafür eingestellt hattest (Platz,
ausgeblendet, gemerkte Filter), gilt weiter.

| Ordner auf der Karte | Was davon erscheint |
|---|---|
| `_Custom Cores` | alles, wie bisher |
| `_Pinedra Collection` | alles, je Spiel eine Verknüpfung |
| `_Other` | nur bekannte Hybride: Quake, Duke Nukem 3D, Blood, Diablo, Sonic Mania, Maldita Castilla, Solarus, Street Fighter III (3S-ARM), PICO-8, OpenBOR |

Dragend zeigt nur, was auf der Karte liegt. Installieren und aktualisieren macht weiter
update_all, die Spieldaten brauchst du selbst. Gibt es ein Spiel einzeln und von
Pinedra, stehen beide da, das zweite mit dem Zusatz „- Pinedra“. Eigene Cover gibt es
hier noch nicht.

Stand auf dem Abzeichen nach dem Update noch „Custom Cores“? Das tauscht Dragend seit
Build 485 beim ersten Start aus. Ein eigenes Bild unter `sysart/CUSTOM_CORES.art` bleibt.

## 8h-3c. Nintendo DS (Build 496)

Die Kategorie erscheint, sobald Core und Spiele da sind:

| Was | Wohin |
|---|---|
| der Core `NDS_<Datum>.rbf` ([MiSTer-devel/NDS_MiSTer](https://github.com/MiSTer-devel/NDS_MiSTer)) | `_Console` |
| die Spiele, Endung `.nds` | `games/NDS`, auf der Karte oder auf USB |
| `boot2.rom` (Schrift für manche DSi-Spiele) und `boot1.vhd` (Einstellungen des DS), beide freiwillig | `games/NDS` |

Ein BIOS brauchst du nicht, der Core bringt ein freies mit. Nötig ist ein
SDRAM-Modul mit 32 MB, für DSi-Spiele mit 64 MB. Spiele bis 466 MB laden direkt, volle
Dateien mit 512 MB brauchen laut Anleitung des Cores rund fünf Minuten.

- **Zwei Bildschirme:** Wie sie stehen, stellst du im OSD des Cores unter *Display
  Options* ein. Für die Röhre ist *Single* gedacht, *HDMI+Analog* zeigt auf jedem Ausgang
  einen (nur ohne Direct Video).
- **Tippen:** Der rechte Stick oder eine Maus bewegt den Zeiger, die Taste *Touch* oder
  ein Mausknopf tippt.
- **Cover und Spieldaten** kommen mit *Cover nachladen* und *Spieldaten nachladen*.
- **Erfolge** gibt es noch nicht, dafür fehlt ein Core mit RetroAchievements.
- ***Sofort weiterspielen*** geht seit Build 497 (Abschnitt 8r-2), mit dem offiziellen
  Core ab `NDS_20270101.rbf`. Die ältere Fassung NDS4MiSTer hat nur einen Speicherplatz,
  dort merkt sich Dragend nichts.

## 8h-4. Gemerkte Filter mit eigenem Namen (Build 250)

Seit Build 143 kann man eine Filterbedingung als eigene Kategorie
merken — der Name entstand dabei automatisch aus der Bedingung („SNES /
Platform / 1990-1994"). **Das bleibt genau so**, ein Tastendruck.

Neu ist eine zweite Zeile darunter: **„…oder mit eigenem Namen
merken"**, und bei einer schon gemerkten Kategorie **„Diese Kategorie
umbenennen"**. Dort kommt der Buchstabenwähler aus der Suche — derselbe,
der auf Röhre und HDMI funktioniert. Vorbelegt ist der automatische
Name: wer ihn behalten will, drückt zweimal; wer ihn nicht will, löscht
ihn mit `<` und tippt „Beste Jump'n'Runs".

Ein Name kann nur einmal vorkommen — der Name ist der Schlüssel, über
den das Frontend die Kategorie wiederfindet. Ist er vergeben, sagt das
Frontend es und lässt den alten stehen. Ein leeres Feld ist ein
Abbruch, keine Kategorie ohne Beschriftung.

**Umbenennen ändert nur den Namen.** Die Bedingung und die
Quellkategorie bleiben, die Kategorie zeigt also weiterhin dieselben
Spiele und bleibt weiterhin aktuell.

**Gespielt / nie gespielt (Build 412).** Der Filter hat eine fünfte
Zeile: **Gespielt** mit *gespielt* oder *nie gespielt*. Gemeint ist: schon
einmal gestartet – das weiß Dragend aus der eigenen Spielzeit. Zur Wahl
steht nur, was in der Liste vorkommt. Gemerkt als Kategorie („SNES / nie
gespielt“) wird sie **nach jedem Spiel neu gebaut**: das gerade gespielte
Spiel fällt heraus, eine leer gewordene Kategorie verschwindet und kommt
wieder, sobald es dort wieder etwas gibt. Arcade-Spiele (.mra) filtert der
Filter wie bisher nicht.

## 8h-5. Core-Updates: was ist neu (Build 250)

`update_all` kann man seit Build 213 aus dem System-Menü starten.
Danach stand da bisher nichts — das Skript schreibt Hunderte Zeilen auf
die Konsole, und wer nicht mitgelesen hat, wusste hinterher nicht, ob
überhaupt etwas passiert ist.

Jetzt sieht das Frontend **vor** dem Start nach, welche `.rbf`-Dateien
in `_Console`, `_Computer`, `_Other`, `_Utility` und `_Arcade` liegen,
und **danach** noch einmal. Der Unterschied erscheint sofort als Liste
in drei Gruppen:

- **Neu** — diesen Core gab es vorher nicht
- **Weg** — diesen Core gibt es jetzt nicht mehr
- **Aktualisiert** — derselbe Core, andere Fassung (`20260603 -> 20260915`)

Die Gruppe **Weg** steht bewusst direkt nach „Neu" und nicht am Ende:
`update_all` räumt alte Cores weg, und ein verschwundener Core ist
genau das, was man wissen will, wenn ein Spiel danach nicht mehr
startet.

Hat sich nichts geändert, sagt das Frontend auch das — sonst steht man
vor dem alten Bild und weiß nicht, ob der Lauf durch ist. Der Bericht
bleibt danach als Menüpunkt **„Core-Updates: was ist neu (N)"**
erreichbar; gibt es keinen, erscheint der Punkt gar nicht.

**Gelesen wird kein Protokoll von `update_all`.** Verglichen wird die
Karte mit sich selbst — eine Beobachtung an unserem eigenen
Dateisystem, die richtig bleibt, egal in welcher Fassung `update_all`
vorliegt oder was es intern tut. Eine Abfrage „gibt es Updates?" über
das Netz gibt es weiterhin bewusst **nicht**: dafür müsste das Frontend
die Datenbanken des MiSTer-Downloaders nachbauen, und das wäre eine
zweite Quelle der Wahrheit für die wichtigsten Dateien auf der Karte.

## 8h-6. NFC-Tags über Zaparoo (Build 251)

[Zaparoo](https://zaparoo.org) (früher TapTo) ist ein **eigenes
Projekt**, nicht Teil von Dragend: es liest am MiSTer NFC-Tags und
startet das Spiel, das darauf steht. Kärtchen auflegen, Spiel läuft.

Im System-Menü unter *Spiele & Cores → Erweitert* steht ein Punkt, der
den Stand nennt — **nicht installiert**, **Dienst nicht eingetragen**,
**läuft nicht** oder **läuft**. Du musst also nicht erst hineingehen, um
zu sehen, ob es bereit ist.

Darin:

- **Enter startet das Zaparoo-Skript.** Beim ersten Start richtet es
  sich selbst als Dienst ein. Gestartet wird über denselben Weg wie
  `update_all` — es wird kein eigener Startweg gebaut.
- **Deine zuletzt gespielten Spiele** stehen als Liste da, und für das
  gewählte zeigt das Frontend unten die eine Zeile, die du in der
  Zaparoo-App auf einen Tag schreibst:

  ```
  **launch:/media/fat/games/SNES/Super Mario World.sfc
  ```

  Sie wird umgebrochen und nicht abgeschnitten — ein halber Pfad wäre
  wertlos.

**Warum „zuletzt gespielt" und keine Spieleauswahl:** einen Tag legt man
für ein Spiel an, das man gerade gespielt hat. Ein zweiter Weg durch die
ganze Spieleliste wäre überflüssig, und eine zusätzliche Taste in der
Liste müsste man sich merken.

**In Zaparoos eigenen Ordner wird nichts geschrieben.** In
`/media/fat/zaparoo` liegen Konfiguration und Zuordnungen eines fremden
Programms — dieselbe Haltung wie bei der fremden Artwork-Datenbank unter
`/media/fat/docs` und bei MiSTers Favoritendatei: wir lesen, wir
schreiben nicht. Dazu kommt: Zaparoo muss nach einer Änderung an diesen
Dateien neu gestartet werden, damit sie gilt — wir könnten also etwas
hinschreiben, das erst später wirkt, und dir bliebe unklar, ob es
angekommen ist. Tags beschreibt man mit der App am Telefon; dort fehlt
nur die eine Zeile, und die steht jetzt hier.

Wer noch das alte **TapTo** installiert hat, wird auch erkannt.

## 8h-7. Nur das Geänderte nachlesen (Build 251)

Steckst du im Betrieb einen USB-Stick ein, sagt das Frontend Bescheid.
Diese Meldung ist jetzt **nicht mehr flüchtig**: im System-Menü
erscheint danach ein zusätzlicher Punkt direkt über *„Spieleliste neu
einlesen"* —

> **Nur Geändertes nachlesen (USB: +usb0)**

Der Unterschied ist groß. *„Spieleliste neu einlesen"* liest **alle**
Systeme von der Karte; bei 30.000 Spielen sind das Minuten. Der neue
Punkt vergleicht je System, was sich geändert hat, und holt alles
Unveränderte aus dem Zwischenspeicher — für einen eingesteckten Stick
also Sekunden.

Beide Wege bleiben: der eine schnell, der andere gründlich. Wenn etwas
nicht stimmt und du dir unsicher bist, nimm weiter das volle
Neueinlesen.

Die Meldung sagt außerdem, **was** dazugekommen ist: USB, Netzlaufwerk,
Karte oder allgemein Speicher.

**Zu physischen CDs/DVDs:** MiSTer unterstützt keine optischen
Laufwerke. Ein USB-Laufwerk mit einer CD darin erscheint wie jeder
andere USB-Datenträger, und eine Spiele-CD für PSX oder Mega CD liegt
ohnehin als Abbild (`.cue`/`.chd`) auf der Karte. Es gibt also nichts
eigenes zu erkennen — was es gibt, ist die ehrliche Auskunft, was
dazukam.

## 8h-8. Metadaten aus einer `gamelist.xml` (seit Build 188)

Das ist nicht neu, stand aber bisher nur im Changelog. Wer sein
ROM-Verzeichnis mit **Skraper** oder einem ähnlichen Werkzeug gepflegt
hat, hat dort eine `gamelist.xml` im EmulationStation-Format liegen —
mit Jahr, Genre, Spielerzahl, Hersteller, Beschreibung und oft auch dem
Cover. Liegt sie da, wird sie gelesen. Kein Werkzeug, kein Download,
keine Einstellung.

**Die Rangfolge, und die ist bewusst so:**

1. deine eigenen Daten (`/media/fat/frontend/meta/<SYSTEM>.json`)
2. die `gamelist.xml`
3. die fremde Datenbank unter `/media/fat/docs`
4. **das Cover des Basis-Spiels** (Build 298, nur beim Cover — siehe
   den nächsten Abschnitt)

Gefüllt wird **feldweise**: eine Quelle ergänzt nur, was die vorige
nicht hatte, und ersetzt nie. Beim Cover genauso — dein eigenes
Artwork kommt immer zuerst.

### Cover vom Basis-Spiel erben (Build 298)

Für „Brutal Mario" gibt es in keiner Artwork-Datenbank eine Verpackung.
Für *Super Mario World* schon — und ein SMW-Hack ist nun einmal Super
Mario World. Ein System darf deshalb ein **Basis-Spiel** benennen:
findet ein Eintrag auf keinem der drei Wege oben ein Cover, bekommt er
das des Basis-Spiels.

Mitgeliefert ist das für zwei Systeme:

| System | Basis-Spiel |
|---|---|
| SMW Hacks | Super Mario World |
| SNES ALTTP Tracker | The Legend of Zelda – A Link to the Past |

**Eigene Zuordnungen** kommen in `/media/fat/frontend/cover_basis.txt`,
eine je Zeile. Die Datei wird nur gelesen und **nie angelegt** — wer
sie nicht hat, merkt von der ganzen Sache nichts:

```
# Systemschluessel = Spielname
SONIC_HACKS = Sonic the Hedgehog
# Mehrere Kandidaten mit "|", der erste Treffer gewinnt. Praktisch,
# weil Datenbanken den Artikel mal vorn und mal hinten schreiben:
ZELDA_HACKS = Legend of Zelda, The | The Legend of Zelda
```

**Was ausdrücklich nicht passiert:** aus dem Hack-Namen wird nicht auf
das Original *geraten*. Geerbt wird nur in Systemen, für die ein
Eintrag existiert — ein normales SNES-Spiel ohne Cover bekommt also
**nie** das Bild eines anderen Spiels. Ein eigenes Cover gewinnt
immer: lege `art_hd/SMW_HACKS/Brutal Mario.png` an und der Hack zeigt
seins.

**Nebenbei wird das Scrollen dort schneller.** Alle Hacks zeigen
denselben Cover-Pfad, und die Miniatur wird je Pfad gerechnet — also
einmal für den ganzen Ordner statt gar nicht. Vorher kostete jeder
Eintrag drei vergebliche Dateizugriffe.

**Abschalten:** *System → Cover & Spieldaten → „Cover vom Basis-Spiel"*, direkt unter den Fremdquellen. Aus heißt: Platzhalter wie
vorher.

Abschalten, falls du sie nicht willst:
`touch /media/fat/frontend/gamelist_aus` — kein Update nötig.

**Korrigiert in Build 251:** der **Entwickler-Filter** war für
gamelist-Sammlungen und für Arcade dauerhaft leer. Die Quellen benutzen
zwei Namen für dieselbe Sache (`developer` bzw. `manufacturer`), und
gefiltert wurde nur nach dem einen. Angezeigt wurde der Hersteller die
ganze Zeit — es sah also nach „keine Daten" aus und nicht nach einem
Fehler.

Außerdem werden `gamelist.xml`-Dateien mit einer DOCTYPE- oder
ENTITY-Erklärung jetzt übergangen (mit einer Zeile im Log). Eine echte
gamelist von Skraper hat keine; eine Datei mit verschachtelten Entities
kann dagegen beim Einlesen auf ein Gigabyte anwachsen, und auf einem
Gerät mit 1 GB RAM wäre das Frontend dann weg.

## 8h-9. Der ROM-Wächter (Build 258)

**Das Problem:** du legst im laufenden Betrieb per WinSCP oder MiSTer
Companion ein ROM dazu oder nimmst eines weg — und das Frontend merkt
nichts davon, bis du die Spieleliste neu einliest.

**Jetzt sagt es Bescheid.** Seit Build 361 meldet **Linux selbst**
(inotify), sobald in einem ROM-Ordner eine Datei dazukommt, fertig
geschrieben, umbenannt oder gelöscht wird – sofort, und im Leerlauf
kostet das nichts. Zusätzlich sieht das Frontend im Ruhemoment, also
wenn du gerade nichts drückst, **alle 4 Sekunden** nach (bis Build 360
alle 20) – das braucht es für Netzlaufwerke: was am PC auf das NAS
kopiert wird, meldet Linux nicht. Hat sich etwas geändert, erscheint eine
Meldung, und im Systemmenü unter *Spiele & Cores* steht dann **„Nur
Geändertes nachlesen (SNES)"** — derselbe Punkt, den auch der
Speicher-Wächter benutzt.

**Und seit Build 296 liest es auch von selbst nach.** Bis dahin musstest
du den Menüpunkt selbst anstoßen. Der Grund dafür steht unten unter
„Warum es früher nicht automatisch ging"; er war zur Hälfte zu
vorsichtig.

Nachgelesen wird nur, wenn es gefahrlos ist — vier Bedingungen, jede
mit eigenem Grund:

1. **Erst wenn sich nichts mehr ändert.** Das ist die wichtigste und
   nicht die naheliegende: wer über WinSCP oder das Netz kopiert,
   verändert den Ordner *während* des Kopierens immer weiter. Sofort
   nachzulesen hieße, in einen halb fertigen Ordner zu lesen. Seit
   Build 361: **2 Sekunden nach der letzten Änderung**, und keine
   Datei ist mehr angelegt-aber-offen (WinSCPs `.filepart`-Dateien
   zählen nicht, erst die Umbenennung am Ende). Hat nur das
   Nachsehen die Änderung bemerkt (Netzlaufwerk), muss ein weiterer
   Blick bestätigen, dass nichts mehr kommt.
2. **Nur bei ruhiger Eingabe.** Hältst du eine Taste oder scrollst,
   passiert nichts.
3. **Auf der Hauptseite und in der Liste** (seit Build 361; vorher nur
   auf der Hauptseite). Stehst du in der SNES-Liste, erscheint das
   neue ROM dort – und du bleibst **auf demselben Spiel**, auch wenn
   davor eines dazukam. Dasselbe im geöffneten Unterordner.
4. **Ohne deine Position zu verlieren.** Der Menüpunkt springt bewusst
   an den Anfang zurück — das automatische Nachlesen merkt sich
   Kategorie, Ordner und Spiel und findet sie wieder. Es zeigt dabei
   keinen Fortschrittsbildschirm, nur unten „… nachgelesen".

**Wie schnell:** neue ROMs stehen etwa **2–3 Sekunden** nach dem Ende
des Kopierens in der Liste (Karte, USB), auf einem Netzlaufwerk etwa
**6–10 Sekunden**. Nachgelesen wird nur das geänderte System.

**Abschaltbar** im Systemmenü unter *Spiele & Cores → Erweitert*:
**„Änderungen automatisch nachlesen: AN/AUS"**. Der Punkt
erscheint nur, wenn der Wächter selbst an ist.

### Warum es früher nicht automatisch ging

Im Quelltext stand dazu: *„Das dauert bei einer großen Sammlung
Sekunden bis Minuten, und mitten im Scrollen wäre es ein sichtbarer
Hänger. Es ist außerdem eine Entscheidung des Nutzers und keine des
Programms."*

Der erste Teil war zu vorsichtig: nachgelesen wird **nicht** die ganze
Sammlung. Seit Build 248 vergleicht das Einlesen den Fingerabdruck je
System und holt alles Unveränderte aus dem Zwischenspeicher — es kostet
also genau das eine geänderte System, dasselbe wie der Menüpunkt. Die
„Sekunden bis Minuten" beschreiben einen vollen Neuscan, und der ist
hier nicht gemeint.

Der zweite Teil bleibt richtig — deshalb der Schalter.

**Was erkannt wird und was nicht.** Der Wächter sieht

- **die oberste Ebene jedes Systemordners** — ein ROM, das direkt in
  `games/SNES/` landet, wird erkannt;
- **den Ordner, den du gerade ansiehst** — auch tief in einer
  Sammlung. Seit Build 361 wird so ein Ordner, wenn er in einem
  Unterordner liegt, gezielt nachgelesen (vorher sah der Wächter die
  Änderung, das Nachlesen holte sie aber aus dem Zwischenspeicher);
- **alles unter `games/SNES/ZELDA_MSU` und `games/SNES/SMW_HACKS`** (seit
  Build 487), egal wie tief: neue MSU-Spiele, Randomizer-Seeds und Hacks.
  Höchstens 600 Ordner je System;
- **jeden Ordner, der neu entsteht** (seit Build 487), bei allen Systemen.
  Kopierst du ein Spiel mitsamt seinem Ordner, wird er beobachtet, bis
  alles darin ist. Auf einem Netzlaufwerk meldet Linux das nicht, dort gilt
  es nur für `ZELDA_MSU` und `SMW_HACKS`.

Er sieht **nicht** jeden anderen Unterordner. Das ist kein Versehen: ein
rekursiver Blick wurde in v1.32 schon einmal gebaut und wieder
entfernt, weil bei einer großen Sammlung über USB jeder *Start*
minutenlang dauerte, bevor überhaupt ein Bild kam. Ein ROM, das in
`games/SNES/Hacks/` landet, während du woanders stehst, bemerkt er
also erst, wenn du diesen Ordner öffnest — oder beim nächsten
Einlesen.

Und was prinzipiell nie geht: Karte raus, am PC bearbeiten, wieder
rein. Dann läuft das Frontend nicht. Ausnahme seit Build 487:
`ZELDA_MSU` und `SMW_HACKS` prüft es beim nächsten Start.

**Was es kostet:** inotify nichts. Das Nachsehen ein `getmtime()` je
System, bei 34 Systemen also 34 Zugriffe — alle 4 Sekunden, und nur,
wenn du gerade nichts tust (seit Build 363 wirklich: erst nach einer
Sekunde ohne Eingabe, nie beim Blättern - vorher lief es auch zwischen
zwei Schritten einer gehaltenen Taste). Seit Build 373 misst er dabei
in einem eigenen Hintergrund-Faden: über USB oder ein NAS dauert ein
Blick schon einmal eine halbe Sekunde, und so lange stand vorher alles
andere still - zu sehen am Weihnachts-Schnee, der alle paar Sekunden
kurz stockte. Wer
auch das vermeiden will (sehr langsame USB-Platte, Netzlaufwerk im
Standby), schaltet ihn im Systemmenü unter *Spiele & Cores → ROM-Wächter* ab.

**Update All aus dem MiSTer-OSD (seit Build 398).** Startest du ein
Skript aus dem MiSTer-Menü (*Scripts*, z. B. Update All), hält sich Dragend
heraus, bis es fertig ist: kein Bild, keine Ordnersuche, Musik aus, und die
Tasten gehören dem Skript – auch B oder Esc holen Dragend in dieser Zeit
nicht zurück. Danach kommt Dragend wie nach einem Spiel zurück, und der
ROM-Wächter liest in Ruhe ein, was das Skript Neues gebracht hat. Vorher
konnte Dragend sich mitten in Update All einklinken (Ordnersuche über der
Update-All-Ausgabe, Dialoge nicht wegklickbar). Dienste, die aus
*Scripts* dauerhaft laufen (z. B. Zaparoo), zählen nicht.

## 8b-2. Hochkant (TATE) — ohne Schalter

Dreht man den Bildschirm (TATE, 90 Grad), ist die **Breite** plötzlich
die knappe Seite. Das Frontend erkennt das an den Maßen des
Bildspeichers und rechnet dann anders — einen Schalter dafür gibt es
nicht, weil es keine Entscheidung gibt, die du treffen müsstest.

Was sich ändert:

- **Die Textbreite wird an der Breite gemessen, nicht an der Höhe.**
  Ohne das blieben bei 1080×1920 nur 23 Zeichen je Zeile übrig — ein
  Spieltitel wäre auf ein Drittel abgeschnitten. Mit der Regel sind es
  38, und das ist lesbar.
- **Die Kachelgröße im Raster wird gerechnet, nicht gesetzt.** Hochkant
  stehen die Kacheln 1×2 statt nebeneinander.

Geprüft bei 1080×1920, 720×1280, 480×640 und 240×320. Dass **quer**
dabei unverändert bleibt, ist keine Behauptung: `regression_test.py`
vergleicht 18 Kombinationen bitgenau, `diag_lightpath.py` 34 weitere.

---

## 8g-2. Eigenes Farbschema: speichern und bearbeiten

Unter *Aussehen → Erweitert* stehen zwei weitere Punkte zum Farbschema:

| Menüpunkt | Aktion | Was er tut |
|---|---|---|
| Farben als eigenes Schema speichern | `theme_eigen_speichern` | Nimmt das gerade aktive Schema als Grundlage und legt daraus ein eigenes an |
| Eigenes Farbschema bearbeiten | `theme_eigen_bearbeiten` | Öffnet den Editor |

Im Editor änderst du die Farben **im laufenden Betrieb** und siehst die
Wirkung sofort an einer Vorschauzeile — keine Datei von Hand, kein
Neustart. Zusätzlich lässt sich dort einstellen, ob die Systemfarben
**zum Akzent hin abgemischt** werden (ein ruhigeres Gesamtbild) oder ob
jedes System seine eigene Farbe behält. Gespeichert wird mit *Speichern
und aktivieren*.

**Im Browser (Build 412):** Verwaltung (siehe 13j), Reiter **Farben**.
Dort gibt es für jede der sechs Farben einen Farbwähler und das Feld für
`#rrggbb`, dazu *Einfarbig*. Mit *Ausgehen von* übernimmst du ein Schema
als Grundlage (die mitgelieferten, freigeschaltete geheime, das
eigene). Die **Vorschau** folgt jeder Änderung, und bei zu wenig Kontrast
(unter 3:1, etwa Text auf Hintergrund) steht eine Warnung darunter.
*Speichern und einschalten* zeigt es gleich am Fernseher, *Nur speichern*
legt es als „Eigenes“ ab. **Exportieren** lädt das Schema als
`dragend_farbschema.json` herunter, **Importieren** lädt so eine Datei
wieder ins Formular – zum Tauschen mit Freunden. Gespeichert wird in
dieselbe Datei wie am Fernseher, `/media/fat/frontend/theme_eigen.json`.

---

## 8g-3. Layout-Pakete (seit Build 491)

*System → Aussehen → Layout-Pakete* setzt Farbschema, Ansicht der
Hauptseite, Ansicht der Spielelisten und Feinheiten auf einmal. Du
probierst sie auf deiner echten Hauptseite an: **Links/Rechts** wechselt,
**A** nimmt das Paket, **B** stellt alles zurück. Vorher wird nichts
gespeichert.

| Paket | Farben | Hauptseite | Spielelisten |
|---|---|---|---|
| Dragend klassisch | Dunkel | Liste | Liste |
| Kachelwand | Nachtblau | Kachelwand | Raster |
| Kino | Kino | Karussell | Coverflow |
| Spielhalle | Neon | Kachelwand | Galerie |
| Spieleheft | Papier | Dashboard | Galerie |
| Handheld | Retro-Grün | Raster | Raster |
| Terminal | Bernstein | Liste | Liste, ohne Feinheiten |

Kachelwand, Dashboard, Karussell und Coverflow gibt es nur auf HDMI. Auf
der Röhre bekommst du dafür Raster oder Galerie.

Hast du dir vorher selbst etwas eingestellt, merkt Dragend es sich. Es
steht danach als **Mein Aussehen** an erster Stelle der Auswahl.
Hintergrundbild, Schrift, Reihenfolge und Musik ändert ein Paket nie.
Alle Teile lassen sich danach wie gewohnt einzeln umstellen.

---

## 8v. MiSTers eigene Schriften

Das Frontend liest die `.pf`-Zeichensätze aus **`/media/fat/font`** —
dieselben, die MiSTers OSD benutzt — und kann in einer davon zeichnen.

- Menüpunkt *Schrift* (Aktion `schrift`) unter *Aussehen*.
- Drei Möglichkeiten: **eigene** (die eingebaute Schrift des Frontends),
  **wie im MiSTer-OSD** (nimmt die, die MiSTer gerade benutzt) oder eine
  bestimmte Datei.
- Der Auswahl-Bildschirm zeigt eine **Probezeile**
  (`0O 1lI 8B 5S Gg Qq 123 ABC abc`) — gerade bei Pixelschriften
  entscheidet sich an diesen Zeichen, ob eine Schrift taugt.
- Liegen die Schriften in **Unterordnern**, wird dorthin navigiert; „alle
  Ordner" zeigt sie zusammen.
- **Gelesen, nicht verändert.** In `/media/fat/font` wird nichts
  geschrieben; gemerkt wird die Auswahl in
  `/media/fat/frontend/schrift`.

---

## 8w. Lochmasken (Shadow Masks)

MiSTers eigene `.png`-Masken lassen sich als Gitter über das Bild des
Frontends legen — derselbe Look, den die Cores auf einer Röhre
nachbilden.

- Menüpunkt *Lochmaske* (Aktion `masken`) unter *Aussehen → Erweitert*.
- Gelesen wird aus **`/media/fat/Shadow_Masks`**, dazu die
  **MiSTer-Presets** aus `/media/fat/Presets` als eigener Eintrag
  („MiSTer-Presets (Empfehlungen)") — also genau die Auswahl, die MiSTer
  selbst empfiehlt.
- **Vier Modi**: `1x`, `1x gedreht`, `2x`, `2x gedreht`. Gedreht ist für
  hochkant gedachte Masken, `2x` für hohe Auflösungen.
- *Effekt: AN/AUS* schaltet die gewählte Maske aus, ohne die Auswahl zu
  verlieren.
- **Gelesen, nicht verändert.** Weder in `Shadow_Masks` noch in
  `Presets` wird geschrieben, und `MiSTer.ini` wird dafür nur
  **gelesen**.

---

## 8x. Eigene Hintergrundbilder

Eigene Bilder hinter der Liste — nicht zu verwechseln mit den
System-Hintergründen aus Abschnitt 7, die es seit Build 87 nicht mehr
gibt.

- Bilder ablegen in **`/media/fat/frontend/backgrounds`** (PNG oder
  JPEG).
- Menüpunkt *Hintergrundbild* (Aktion `hintergrund`) unter
  *Aussehen*: eines auswählen, alle durchschalten oder *aus*.
- Das Bild wird **abgedunkelt und zugeschnitten**, damit die Schrift
  darauf lesbar bleibt; liegen mehrere vor, werden sie durchgeschaltet.
- **Es kostet beim Zeichnen nichts.** Der Hintergrund steht im
  Schattenpuffer und wird beim Scrollen nicht neu gerechnet — gemessen,
  nicht geschätzt.
- **Der Markierungsbalken** reicht mit Hintergrundbild nur so weit wie
  die Schrift (seit Build 374) – vorher ging er über die ganze Breite
  der Liste und verdeckte viel vom Bild. Ohne Bild bleibt er breit.
- **Das Bild scheint durch (seit Build 499).** Hinter der Schrift liegt kein
  schwarzer Kasten mehr, sie hat stattdessen einen dunklen Rand. Karten und
  Tafeln sind durchsichtig und dunkeln das Bild nur ab. Ohne Hintergrundbild
  sieht alles aus wie vorher. Wer die deckenden Flächen wiederhaben will, legt
  die leere Datei `/media/fat/frontend/glas_aus` an und startet Dragend neu.

---

## 8y. MiSTers eigene Favoriten

Was du im **MiSTer-OSD** als Favorit markiert hast, steht mit in deiner
Favoriten-Kategorie: **eine Liste, zwei Quellen.** Deine eigenen zuerst,
MiSTers dahinter, Doppelte nur einmal.

Die Einträge verhalten sich wie jedes andere Spiel — Boxart,
Beschreibung, Spielzeit, RetroAchievements, alles greift.

**In MiSTers Favoritendatei wird nichts geschrieben.** Entfernst du
einen Favoriten im OSD, ist er auch hier weg. Deine eigenen Favoriten
(F8 / L2) liegen weiter in der Datei des Frontends.

---

## 8z. Cores: Fassung wählen und aktualisieren

Diese Punkte stehen unter *Spiele & Cores* (`update_all` unter
*Start & Updates*, der RA-Core unter *Erweitert*):

| Menüpunkt | Aktion | Was er tut |
|---|---|---|
| Core je System wählen | `cores` | Liegen mehrere Fassungen eines Cores auf der Karte, wählst du hier je System die, die gestartet wird — mit links/rechts. „automatisch" nimmt die neueste. Fehlt die gewählte Datei, weil `update_all` sie weggeräumt hat, sagt die Zeile das und es wird automatisch gewählt. **Seit Build 312 zeigt die Seite alle Systeme**, und die **Filtertaste** (F6 / Select+L2) schaltet zwischen *alle*, *mehrere Fassungen* und *ohne Core* um. Eine Lücke heißt „kein Core auf der Karte"; hinter Systemen mit RetroAchievements-Fassung steht **[RA]** |
| NES/SNES über RA-Core: AUTOMATISCH/AUS | `ra_umgehung` | **Seit Build 378, ab Build 385 Vorgabe AUS.** Startet Standard- und Netplay-Core von NES/SNES über den RA-Core. Seit Build 385 nicht mehr nötig – die Ursache war der index in der Startdatei (Abschnitt 13h) |
| Stelle im Spiel merken: AN/AUS | `stelle_an` | **Seit Build 470**, unter *Erweitert*, ab Werk AN. Beim Verlassen eines Spiels die Stelle samt Bild merken und beim nächsten Start dort weitermachen. Siehe Abschnitt 8r-2. |
| Spiele mit eigenen Einstellungen (N) | `eigen_liste` | **Seit Build 469**, unter *Erweitert*. Die Spiele, für die du im Kontextmenü eigene Einstellungen eingeschaltet hast. **OK** schaltet sie dort wieder aus. Siehe Abschnitt 8r-2. |
| Core-Übersicht | `core_uebersicht` | Eine **Leseseite mit allen** installierten Cores: Ordner, Name, Fassung und Alter in Tagen. **OK** wechselt die Sortierung (Alter / Name / Ordner), links/rechts blättert seitenweise. Alles älter als ein Jahr ist farbig hervorgehoben. Das Datum kommt aus dem Dateinamen auf **deiner** Karte — die Seite sagt bewusst **nichts** darüber, was es im Netz gibt (siehe unten) |
| update_all | `update_all` | Startet das **vorhandene** Skript — nachgebaut wird nichts. Die Beschriftung nennt den letzten Lauf („vor 23 Tagen"), damit die Frage „brauche ich das jetzt?" ohne Nachsehen zu beantworten ist. Ist `update_all` nicht installiert, sagt die Zeile das |

**Eine Netzabfrage „gibt es Core-Updates?" gibt es bewusst nicht.**
Dafür müsste das Frontend die Datenbanken des MiSTer-Downloaders
nachbauen, und das wäre eine zweite Quelle der Wahrheit für die
wichtigsten Dateien auf der Karte.

Was ein Lauf geändert hat, steht danach unter *Core-Updates: was ist
neu* — siehe **Abschnitt 8h-5**.

### Der Speicher-Wächter

Steckst du im Betrieb einen USB-Stick ein oder kommt ein Netzlaufwerk
dazu, sagt das Frontend Bescheid und nennt die Art (USB / Netzlaufwerk /
Karte). **Neu eingelesen wird nicht von selbst** — das dauert bei großen
Sammlungen Minuten und bleibt deine Entscheidung. Danach steht der Punkt
*Nur Geändertes nachlesen* im Systemmenü, bis du ihn benutzt; was er
genau tut, steht in **Abschnitt 8h-7**.

---

## 8i. Spielzeit-Tracker

Ganz automatisch, ohne etwas einzustellen: das Frontend merkt sich pro
Spiel, wie lange tatsächlich gespielt wurde (Ladezeiten und ein
fehlgeschlagener Start zählen nicht mit). Sichtbar im Info-Bereich
neben Boxart/Spieleranzahl/Jahr/Genre, z.B. "Gespielt: 2h 15min".
Gespeichert in `playtime.json` im `frontend`-Ordner.

## 8j. Top-10-Listen

Im System-Menü: "Top 10: meistgespielt" und "Top 10: meistgestartet"
zeigen eine Vollbild-Übersicht der 10 Spiele mit der längsten
Gesamtspielzeit bzw. den meisten Starts. Rein informativ - eine
beliebige Taste kehrt zurück ins Menü.

## 8j-2. Eigene Wertungen im Heft-Stil (Build 346)

Spiele bewerten wie früher im Heft: **Spielspaß in Prozent** als
Hauptzahl, auf Wunsch dazu Grafik, Sound und Co. Alles ist
**abschaltbar** – und nach einem Update erst einmal **aus**.

**Einschalten:** System → Statistiken & Erfolge → `Wertungen: AUS`
(alles Weitere zu den Wertungen steht dort im Ordner *Wertungen einstellen*)
drücken. Bei einer neuen Installation fragt der Einrichtungs-Assistent
einmal danach. Steht der Schalter auf AUS, ist von allem hier nichts zu
sehen: keine Frage nach dem Spielen, keine Prozente in der Liste, kein
Testarchiv, kein Menüpunkt „Bewerten…“, und die Wertungsdatei wird gar
nicht gelesen. Schon vergebene Wertungen bleiben dabei erhalten.

**Nach dem Spielen:** Wer mindestens 5 Minuten gespielt hat (einstellbar:
5, 10 oder 20) und das Spiel noch nicht bewertet hat, sieht unten eine
schmale Leiste: *Wie war's? Spielspaß < 75% >*. Links/Rechts ändern in
5er-Schritten, **A** speichert, **B** heißt „später“, **Select** öffnet
den ganzen Wertungskasten. Nach 6 Sekunden ohne Taste verschwindet die
Leiste; jede andere Taste schließt sie und wirkt danach ganz normal.
Vorbelegt ist ein Vorschlag aus deiner Spielzeit (ab 10 Stunden 85 %,
ab 3 Stunden oder 10 Starts 80 %, ab 1 Stunde oder 5 Starts 75 %,
sonst 70 %) – ein Druck auf A bestätigt ihn.

**Der Wertungskasten:** Kontextmenü (X am Pad, F1) → `Bewerten…`.
Hoch/Runter wählt die Zeile, Links/Rechts ändert, Select leert eine
Zeile, A speichert, B bricht ab. Die Kategorien richten sich nach dem
Gerät:

| Gerät | Kategorien |
|---|---|
| Konsole | Grafik, Sound, Steuerung |
| Computer (C64, Amiga, CPC, PC) | Grafik, Musik, Soundeffekte |
| Arcade | Grafik, Sound, Nur noch ein Credit |

So sieht der Kasten aus (Build 348): wie ein Testkasten im Heft – ein
Rahmen mit einem Kopfband in der Farbe des Systems, links das Cover und
darunter der Spielspaß groß in einem farbigen Feld, rechts die Werte als
**Pegel aus Segmenten** (rot bis 49, gelb bis 79, grün ab 80), unten
rechts der Stempel als roter Stempelrahmen. Die gewählte Zeile trägt ein
Band in der Akzentfarbe. Auf der Röhre (unter 640 Punkten Breite) bleibt
er schmal: Kopfband, Zeilen mit Segmenten, der Stempel als Schrift.

Dazu Schwierigkeit (leicht/mittel/knackig/unfair) und Spieler (1, 1-2,
2 gleichzeitig). **Spielspaß ist kein Durchschnitt**, sondern dein
Gesamturteil. Wer nur den Spielspaß vergeben will, stellt
`Wertungs-Kategorien: nur Spielspaß` ein. Hat ein Spiel schon eine
Wertung, steht unten `Wertung löschen`.

**Stempel:** ab 85 % **DRAGEND-HIT**, ab 90 % und mehr als 10 Stunden
Spielzeit **DRAGEND-KLASSIKER**, unter 30 % **GURKE**. Zu sehen im
Kasten, im Steckbrief und in der Meldung nach dem Speichern;
abschaltbar mit `Wertungs-Stempel`.

**Wo die Wertung steht:** vor dem Namen in der Liste („91% Turrican
II“, abschaltbar mit `Wertung in Listen`) und im Steckbrief (Wertung,
Einzelwerte, Stempel).

**Das Testarchiv:** eine eigene Kategorie auf der Hauptseite, sobald es
eine Wertung gibt – ein Ordner „Alle Hits“ (ab 85 %, über alle Systeme)
und je System ein Ordner, darin sortiert nach Spielspaß. Die Spiele starten von dort wie aus
jeder Liste.

**Kurzfazit (Build 347):** im Kasten eine Zeile mit einem Satz aus einer
festen Liste – Pflicht!, Für Fans, Nur zu zweit, Old but Gold,
Nostalgie pur, Zu schwer, Finger weg. Steht im Steckbrief.

**Zweitmeinung (Build 347):** wie der zweite Tester im Heft. Mit
`Zweitmeinung: AN` bekommt der Kasten zwei Zeilen: einen zweiten
Spielspaß und dessen Fazit. Der Steckbrief zeigt beides und den
Schnitt. Vorgabe: AUS.

**Damals – heute (Build 347):** jede Änderung des Spielspaßes wird mit
Datum gespeichert. Hat sich der Wert geändert, steht im Kasten neben
dem System „80% (22.11.2026) -> 92% (03.03.2027)“, im Steckbrief kurz
„80% -> 92%“.

**Das Monatsheft (Build 347):** System → Statistiken & Erfolge →
`Monatsheft ansehen`. Eine Seite je Monat: Spiel des Monats, neu
getestet, nachgetestet, Hits, die Gurke und deine Charts (die fünf
besten bis zum Monatsende). Links/Rechts blättert zwischen den
Ausgaben, B geht zurück. Abschaltbar mit `Monatsheft: AN/AUS`.

**Export als CSV (Build 347):** `Testarchiv speichern (CSV)` schreibt
`/media/fat/frontend/bewertungen.csv` – Semikolon als Trenner und
UTF-8 mit BOM, damit Excel die Umlaute richtig zeigt. Eine Zeile je
Spiel: System, Spiel, alle Prozente, Schwierigkeit, Spieler, Fazit,
Zweitmeinung, Stempel, Datum, erste Wertung, Spielzeit in Stunden.

**Die Datei:** `/media/fat/frontend/bewertungen.json`, ein Eintrag je
Spiel (System und Name), mit Datum und den bisherigen Werten. Sie wird
über eine Zwischendatei geschrieben; eine beschädigte Datei wird als
`bewertungen.json.kaputt` beiseitegelegt statt überschrieben.

## 8j-3. Heft-Tests von kultboy.com (Build 350)

Zu einem Spiel die Tests aus den alten Magazinen ansehen – Heft,
Ausgabe, Wertung und die **gescannte Heftseite** – direkt von
[kultboy.com](https://www.kultboy.com).

**Einschalten:** System → Cover & Spieldaten → `Heft-Tests
(Kultboy): AUS` drücken. Vorgabe ist AUS. Der MiSTer braucht dafür eine
Internetverbindung.

**So geht's:** In der Spieleliste das Kontextmenü öffnen (X am Pad, F1)
→ `Heft-Tests (Kultboy)`.

1. Dragend sucht das Spiel bei Kultboy (Name ohne Klammerzusätze, zuerst
   mit dem System). Ist der Treffer nicht eindeutig, wählst du einmal
   aus einer Liste – danach merkt sich Dragend die Nummer der
   Kultboy-Seite und sucht für dieses Spiel nicht mehr.
2. Es erscheint die Liste der Tests, die zum eigenen System zuerst:
   `Amiga Joker 3/91  89%  Amiga`. Bei mehreren Systemen in einem Test
   steht die Wertung des eigenen.
3. Ein Test öffnet die Heftseite. **A** zoomt (passend, 1:1, doppelt),
   das **Steuerkreuz** verschiebt, **L/R** am Pad oder **Select**
   blättern, **B** geht zurück. L/R blättern auch vergrößert; an der
   Tastatur verschieben die Pfeiltasten wie das Steuerkreuz.

**Tests über mehrere Heftseiten (seit Build 376).** Manche Tests gehen
über zwei oder mehr Seiten – etwa Mario Kart 64 in der Man!ac 7/97.
Kultboy zeigt jede Seite unter einer eigenen Adresse („Seiten: 1 2“);
das Frontend holt jetzt alle und zeigt sie nacheinander („Seite 1/2“).
Fällt eine weitere Seite aus, bleiben die anderen sichtbar.

Während etwas geladen wird, steht ein eigener Bildschirm da; **B**
bricht ab. Kein Netz, keine Antwort (nach 8 Sekunden) oder kein Test
gefunden: eine Meldung, das Frontend hängt nie.

**Gespeichert wird nichts** außer der Zuordnung Spiel → Kultboy-Seite
(`/media/fat/frontend/kultboy_zuordnung.json`, nur Nummern). Listen und
Heftseiten liegen nur im Arbeitsspeicher und sind beim Verlassen weg.

**Hinweis:** Der Betreiber von kultboy.com ist damit einverstanden, dass
Dragend die Tests zeigt. Dragend meldet sich dort seit Build 447 mit
eigenem Namen und ruft nur auf Knopfdruck ab. Der Schalter ist von Haus
aus AUS. Steht da „Kultboy lehnt den Zugriff ab“, lässt der Schutz der
Seite Dragend (noch) nicht durch; der Grund steht im Protokoll.

## 8j-4. Die Zeitmaschine (Build 351, überarbeitet in Build 353)

Ein Jahr wählen – und Dragend zeigt die Spiele deiner Sammlung, die in
genau diesem Jahr erschienen sind, dazu deine Wertungen von damals.

**So geht's:** Auf der Hauptseite die Kategorie `Zeitmaschine` öffnen →
`Zeitreise starten ...`. Es erscheint das Drehrad mit der Jahreszahl:

| Taste | Wirkung |
|---|---|
| Links / Rechts | zum vorigen / nächsten Jahr mit Spielen |
| Hoch / Runter | zehn Jahre vor / zurück (dann das nächste Jahr mit Spielen) |
| A | reisen |
| B | abbrechen |

Jahre ohne ein einziges Spiel überspringt das Rad. Unter der Zahl steht,
wie viele Spiele aus diesem Jahr es gibt, dazu der Bereich deiner
Sammlung. Das Rad beginnt beim Jahr mit den meisten Spielen, ab der
zweiten Reise beim letzten Reiseziel.

**Auf der Reise** heißt die Kategorie `Zeitmaschine · 1991` und zeigt
**nur Spiele aus 1991**:

- `Zurück in die Gegenwart` und `Anderes Jahr ...` ganz oben,
- `Alle Spiele aus 1991` – alle Systeme zusammen, nach Name,
- `Deine Wertungen` – deine bewerteten Spiele aus diesem Jahr, die
  besten zuerst (nur bei eingeschalteten Wertungen, siehe 8j-2),
- je System ein Ordner mit seinen Spielen aus diesem Jahr.

Die Spiele darin sind die echten Einträge – starten, Kontextmenü,
Favoriten, alles geht wie gewohnt.

**Der Reise-Effekt (Build 352, seit Build 353 so lang wie der Sound):**
Beim Druck auf A blitzt es, ein Wirbel dreht sich, die Jahreszahl
rattert bis zum Ziel, es blitzt noch einmal – dazu ein Zeitreise-Sound,
die Musik wird dabei leiser. Das dauert gut sechs Sekunden; **jede
Taste überspringt** den Rest und beendet den Sound. Den weichen Wirbel
rechnet das C-Modul (`libdragend.so` ab Fassung 9); ohne C-Modul zeigt
Dragend stattdessen einen Tunnel aus farbigen Ringen. Abschalten:
System → Aussehen → `Reise-Effekt: AN` (Vorgabe AN; Merker beim Ausschalten:
`/media/fat/frontend/zeitreise_effekt_aus`). Dann geht die Reise ohne
Umweg direkt ins Jahr.

**Zurück in die Gegenwart:** über den Punkt ganz oben oder mit **B** auf
der obersten Ebene der Zeitmaschine. In einem Ordner geht B wie immer
nur eine Ebene hoch. Auch Ausschalten und ein Neu-Einlesen der Spiele
(System → Spieleliste neu einlesen) beenden die Reise.

**Woher die Jahre kommen:** aus den Spieledaten, die Dragend ohnehin hat
(System → Cover & Spieldaten → `Spieldaten nachladen`, eine eigene `gamelist.xml`, bei
Arcade die `.mra`-Datei). Spiele ohne bekanntes Jahr fahren nicht mit –
wie viele das sind, steht unter dem Drehrad. Hat noch kein Spiel ein
Jahr, sagt die Zeitmaschine das, statt ein leeres Rad zu zeigen.

**Gelesen wird nur einmal (Build 353).** Die erste Reise liest die Jahre
aller Spiele (mit Fortschrittsanzeige, **B** bricht ab – das bis dahin
Gelesene bleibt gemerkt) und merkt sie sich in
`/media/fat/frontend/zeitmaschine_jahre.json`. Danach – auch nach einem
Neustart – liest Dragend nur noch, was neu dazugekommen ist, und ein
System neu, dessen Spieledaten sich geändert haben (neu geladen, eigene
`gamelist.xml` geändert). Die Datei darf jederzeit gelöscht werden; dann
liest die nächste Reise eben wieder alles.

**Kostet nichts, solange man nicht reist.** Beim Start steht nur die
Kategorie mit einem einzigen Eintrag da – kein Lesen, kein Rechnen,
auch der Merker wird erst bei der ersten Reise geladen. Ins Netz geht
nichts.

**Ausblenden:** wie jede Kategorie (System → Listen & Hauptseite →
„Kategorien sortieren und ausblenden“), oder ganz abschalten:
System → Aussehen → `Zeitmaschine: AN`
(Vorgabe AN; Merker beim Ausschalten:
`/media/fat/frontend/zeitmaschine_aus`).

**Abzeichen (Build 353):** Zeitmaschine und Testarchiv haben rechts
neben der Kategorienliste ein eigenes Abzeichen wie alle anderen
Kategorien.

## 8k. RetroAchievements-Fortschritt

Zeigt im Info-Bereich, wie viele Achievements du bei einem Spiel
schon erreicht hast ("RA: 20/50") - komplett unsichtbar, solange
nicht eingerichtet, ohne jede Verzögerung beim Start.

**Einrichtung:** Datei `/media/fat/frontend/retroachievements.cfg`
per SSH/Texteditor anlegen, zwei Zeilen:
```
DeinRABenutzername
DeinRAWebApiSchluessel
```
Den Web-API-Schlüssel findest du in deinem RA-Kontrollbereich unter
"Keys". Danach im System-Menü "RetroAchievements: DeinName (neu
laden)" antippen, um den Abgleich anzustoßen.

Das zeigt nur etwas an, wenn du für ein Spiel tatsächlich schon
Achievements erreicht hast - entweder über eine RA-fähige
MiSTer-Sonderversion (odelots Fork, separat zu installieren), oder
weil du dasselbe Spiel schon mal anderswo RA-getrackt gespielt hast.
Bei ganz normalem MiSTer ohne Zusatz-Version zeigt's für die meisten
Spiele nichts an. Der Abgleich läuft über den Spieletitel (RA liefert
keine Dateipfade) - bewusst vorsichtig: passt der Name oder das
System nicht eindeutig, wird lieber nichts angezeigt als ein
möglicherweise falscher Treffer.

**Erfolge eines Spiels:** Kontextmenü (**X** am Pad, F1) →
**Erfolge (RetroAchievements)**, oder direkt mit Select + X bzw. F6.

- **Seit Build 499 als Abzeichen.** Alle Erfolge stehen als Icons auf einer
  Seite: mit goldenem Rahmen im Hardcore-Modus geschafft, mit blauem in
  Softcore, die offenen sind abgedunkelt. Unten steht zum markierten, was zu tun
  ist, wie viele Punkte es gibt und wann du ihn geschafft hast. **OK** wechselt
  zwischen allen, geschafften und offenen.
- Die Liste von früher gibt es weiter, siehe Abschnitt 8r-2 (`menue_liste`).
- **Seit Build 494 auch ohne eigenen Erfolg.** Dragend sieht dafür im
  Verzeichnis von RetroAchievements nach. Das holt es je System einmal und
  merkt es sich auf der Karte, danach braucht diese Suche kein Netz mehr.
- Der Punkt steht nur da, wenn RetroAchievements eingerichtet ist und das
  Spiel dort vorkommt. Arcade-Spiele gehören nicht dazu.
- Fehlende Icons erscheinen nach und nach, die Liste ist sofort da.
- **Ein Spiel fehlt?** Der Dateiname muss zum Titel bei RetroAchievements
  passen. Nachgestellte Artikel („Simpsons, The“), „&“, Apostrophe und
  Dateien mit zwei Titeln („… ~ Streets of Rage“) sind kein Problem, ein
  ganz anderer Titel schon.

**Auszeichnungen (seit Build 327):** RetroAchievements vergibt je Spiel
eine höchste Auszeichnung, und das Frontend zeigt sie an drei Stellen:

- **In der Liste** steht vor dem Namen **„M "** für *gemeistert* (alle
  Erfolge; dazu zählt auch „abgeschlossen" = alle im Softcore-Modus) und
  **„B "** für *beendet* (RA: durchgespielt, aber noch nicht alle
  Erfolge) — so wie „* " für Favoriten und „V " für deine eigene
  Durchgespielt-Markierung.
- **Auf dem Cover** steht oben rechts ein Abzeichen: **MEISTER** (gold,
  alles im Hardcore-Modus), **100%** (gold, alles) oder **BEENDET**
  (silber).
- **In der Infozeile** hinter dem Fortschritt, z.B. „RA: 40/40 -
  gemeistert".

Außerdem holt der Abgleich jetzt **alle** deine Spiele — vorher kamen
nur die ersten 100 an.

**Sitzungsbilanz (seit Build 327):** Startest du ein Spiel mit dem
**RA-Core** (siehe 8l) und schaltest dabei Erfolge frei, zeigt das
Frontend nach der Rückkehr kurz eine Bilanz: wie viele Erfolge und
Punkte dazugekommen sind, den neuen Stand mit Balken und die Namen der
neuen Erfolge. Beliebige Taste geht weiter (nach 20 Sekunden von
selbst). Ohne neue Erfolge kommt kein Bildschirm — der Fortschritt in
der Liste wird trotzdem nachgezogen. Mit dem normalen Core wird gar
nicht erst nachgefragt.

**RA-Profil (seit Build 327):** System → RetroAchievements → „RA-Profil"
zeigt deine Punkte (Hardcore, Softcore, True Points), deinen Rang, seit
wann du dabei bist, dein Motto, wie viele Spiele deiner Sammlung
gemeistert/abgeschlossen/beendet/angefangen sind, und die zuletzt
freigeschalteten Erfolge (Hardcore hell, Softcore gedimmt). Ohne
Internet zeigt es wenigstens die Zahlen deiner Sammlung.

### Gimmick: Invade-a-Load (seit Build 329)

Unter System → Info kann das Frontend **Invade-a-Load** starten — den
C64-Kassettenlader von 1987, in dem man Space Invaders spielt, während
das eigentliche Spiel lädt (Programm Richard Aplin, Musik Rob Hubbard).

Das Spiel wird **nicht mitgeliefert** — es ist ein fremdes Programm,
und das Frontend wird öffentlich verteilt. Leg deine Datei
(`.T64` oder `.PRG`, der Name beginnt mit „Invade-a-Load") in einen
dieser Ordner:

```
/media/fat/frontend/gimmick/
/media/fat/games/C64/
```

Dazu muss der C64-Core in `/media/fat/_Computer/` liegen. Fehlt eines
von beiden, steht der Menüpunkt gar nicht da. Aus einer `.T64` holt das
Frontend beim ersten Start das Programm heraus und legt es als `.PRG`
in `/media/fat/frontend/gimmick/` ab — deine Datei bleibt unangetastet.

Ob das Programm sofort losläuft, hängt an einer Einstellung des
C64-Cores: **„Reset & Run PRG"** im Menü des Cores (F12) einschalten.
Sonst steht der C64 nach dem Laden bei READY. — dann `RUN` tippen.
Zurück ins Frontend wie bei jedem Spiel: F1, Esc halten oder
Start+Select+L+R am Pad.

### Computer: C64, Amiga, Amstrad CPC und DOS (seit Build 330)

Die vier Computer stehen wie die Konsolen als eigene Kategorie da —
sobald ihr Core in `/media/fat/_Computer/` liegt. Gesucht wird wie
überall in `/media/fat/games`, auf USB-Laufwerken und auf dem NAS.

| Computer | Ordner | Was gelesen wird | Was passiert beim Start |
|---|---|---|---|
| Commodore 64 | `games/C64/` | `.crt` `.prg` `.t64` `.tap` `.d64` `.g64` `.d81` | Module (z.B. die **OneLoad64**-Sammlung) und PRGs laufen von selbst los; aus einer `.t64` wird das Programm herausgeholt. Disketten werden in Laufwerk 8 eingelegt — vorher zeigt das Frontend, was zu tippen ist: `LOAD"*",8,1` und `RUN` |
| Amiga 500 | `games/Amiga/` | `.adf` | Auf der Hauptseite heißt die Kategorie **„Amiga 500"**. Ist AmigaVision installiert, fragt sie beim Betreten: **„AmigaVision starten"** oder **„ADF-Disketten (Spieleliste)"**. Ohne eine einzige ADF startet AmigaVision gleich, ohne AmigaVision öffnet sich die ADF-Liste wie bei jedem System |
| Amstrad CPC | `games/Amstrad/` | `.dsk` `.cdt` `.sna` | Snapshots laufen sofort. Bei einer Diskette liest das Frontend das Verzeichnis und zeigt z.B. `RUN"DISC`; beim Band `\|TAPE` und `RUN"` |
| DOS (ao486) | `games/AO486/` und `/media/fat/_DOS Games/` | die **0MHz**-MGLs, dazu `.vhd` `.img` `.ima` `.vfd` | Eine 0MHz-MGL wird unverändert gestartet; ihre Abbilder erscheinen nicht noch ein zweites Mal. Eine eigene VHD wird mit dem CD-Abbild aus demselben Ordner und einem Reset gestartet |

**AmigaVision (seit Build 334).** „AmigaVision starten" startet
AmigaVision als Ganzes — mit AmigaVisions eigener MGL aus `_Computer`
(normalerweise `Amiga.mgl`), also genau so wie im MiSTer-Menü unter
Computer. Das Spiel wählst du dann in AmigaVisions eigenem Menü.

Bis Build 333 stand jedes AmigaVision-Spiel einzeln in der Liste und
sollte über die Datei `ags_boot` direkt starten. Mit der Ausgabe
2026.04.26 klappt das nicht: deren `games.txt` enthält nur Anzeigenamen,
AmigaVision braucht aber die vollen Startnamen. Deshalb der Weg über
AmigaVisions eigenes Menü.

**Der Hinweis vor dem Start** kommt nur bei Disketten und Bändern, die
nicht von selbst losgehen. OK startet, ESC nicht. Zum Eintippen braucht
es eine Tastatur am MiSTer.

**Mit welchen Einstellungen der Amiga startet (seit Build 331).** Der
Minimig-Core liest seine Einstellungen aus `config/<Setname>.cfg` —
dort stehen Kickstart und Festplatte. Fehlt die Datei oder der
Kickstart darin, bleibt er beim Kickstart-Bild stehen. Das Frontend
schreibt den Setnamen deshalb nicht mehr fest hinein, sondern sieht nach:

- **AmigaVision** startet mit AmigaVisions eigener MGL in `_Computer`
  (normalerweise `Amiga.mgl` mit den Einstellungen `config/Amiga.cfg`).
  Gibt es sie nicht, schreibt das Frontend eine mit dem Setnamen der
  Einstellung, die `AmigaVision.hdf` einhängt.
- **ADF-Disketten** starten mit deiner eigenen `config/Minimig.cfg`,
  wenn deren Kickstart da ist. Sonst mit der Einstellung „Amiga500"
  aus dem AmigaVision-Paket (Kickstart `games/Amiga500/1.3.rom`), und
  wenn es die nicht gibt, mit der AmigaVision-Einstellung — ein Amiga
  bootet von der Diskette, bevor er auf die Festplatte schaut.

**0MHz-Spiele müssen entpackt sein.** Die Sammlung kommt als ein ZIP je
Spiel; darin liegen `_DOS Games/<Spiel>.mgl` und
`games/ao486/media/<spiel>/`. Eine Festplatte kann MiSTer nicht aus
einem ZIP heraus einhängen. Fehlen die Abbilder einer MGL, zeigt das
Frontend vor dem Start „Spieldateien fehlen" mit dem fehlenden Pfad
(OK startet trotzdem, ESC nicht).

**Computer-Check** unter System → Spiele & Cores zeigt je Computer, was da ist
und was fehlt: der Core, der Spieleordner, die AmigaVision-Installation,
**seit Build 331** auch die Einstellungsdatei,
den Kickstart und die Festplatten, die der Minimig beim Start wirklich
liest, und mit welcher Einstellung eine ADF startet; dazu die
ao486-Boot-ROMs (`boot0.rom`, `boot1.rom` in `games/AO486/`), wie viele
0MHz-Spiele gefunden wurden und wie viele davon ohne Spieldateien sind.

Die Cover kommen aus den libretro-Datenbanken „Commodore - 64",
„Commodore - Amiga", „Amstrad - CPC" und „DOS". **Seit Build 331** haben
die vier ein eigenes Kategorie-Abzeichen (Pixel-Art) und für Kachelwand,
Dashboard und Karussell ein Gerätefoto.

### Arcade-Prüfung (seit Build 359)

Ein Arcade-Spiel, das nicht startet, sagt auf dem MiSTer nichts dazu –
man sieht ein schwarzes Bild oder landet wieder im Menü. Die
**Arcade-Prüfung** sagt, warum. Sie liest die `.mra`-Datei und prüft:

- **den Core** (`<rbf>`): `<name>.rbf` oder `<name>_<Datum>.rbf` neben
  der `.mra`, in `cores/` daneben und in jedem `cores/` darüber – ein
  Spiel aus `_alternatives` findet so `_Arcade/cores`;
- **die ROM-Datei**: eine der genannten ZIPs (`sf2.zip|sf2ce.zip` – eine
  reicht) in `games/mame` oder `games/hbmame` auf Karte, USB oder Netz,
  oder im alten `_Arcade/mame`;
- **jedes Teil mit seiner Prüfsumme (CRC)** – gelesen wird nur das
  Inhaltsverzeichnis der ZIP, entpackt wird nichts.

Ergebnis je Spiel: **Sollte starten**, **Startet vielleicht** (ein Teil
ist da, aber mit anderer Prüfsumme – ein anderer Stand des ROM-Sets)
oder **Startet so nicht** (mit dem Grund: Core fehlt, ROM-Datei fehlt
oder beschädigt, welche Teile fehlen, `.mra` nicht lesbar).
**Nicht geprüft** wird die md5 der fertig zusammengesetzten ROM – dafür
müsste jedes Teil entpackt werden.

- **Ein Spiel:** Kontextmenü (X am Pad, F1) → **Arcade-Spiel prüfen** –
  nur bei Arcade-Spielen.
- **Alle Spiele:** System → Spiele & Cores → **Arcade-Prüfung**. Mit
  Fortschritt, Zurück bricht ab. Danach die Zahlen und die Spiele mit
  Fehlern; alle Einzelheiten stehen in
  `/media/fat/frontend/arcade_pruefung.txt`.

Die Prüfung **ändert nichts** auf der Karte – sie schreibt nur diesen
Bericht.

## 8l. Standard- oder RA-Core wählen

Nutzt du **sage2050s "MiSTer_RetroAchievements"-Werkzeug** (separater
`_RA_Cores`-Ordner, RA-Core liegt neben dem normalen Core statt ihn zu
ersetzen): beim Betreten eines Systems, für das eine RA-Core-Variante
gefunden wird, fragt das Frontend kurz, ob der normale oder der
RA-Core geladen werden soll. Hoch/Runter wählt, OK bestätigt, ESC
bricht ab und du bleibst auf der Systemliste (betritt die Kategorie
dann NICHT). Die Wahl gilt für die laufende Sitzung, bis du die
Kategorie erneut betrittst.

Findet sich für ein System keine passende RA-Core-Datei (oder hast du
das Werkzeug nicht installiert), taucht die Frage dort gar nicht erst
auf - keine Unterbrechung für alle anderen Systeme/Nutzer.

**Ehrlich dazu:** Die genaue Dateibenennung dieses
Drittanbieter-Werkzeugs konnte ich nicht gegen eine echte Installation
verifizieren - das Frontend probiert deshalb pro System mehrere
plausible Namen durch. Taucht die Auswahl bei einem System nicht auf,
obwohl du einen RA-Core dafür installiert hast, sag Bescheid, dann
ergänzen wir die passende Namensvariante.

### Netplay-Core als dritte Möglichkeit (Build 315)

Liegt auf der Karte eine **Netplay-Fassung** eines Cores, steht sie in
derselben Abfrage als dritte Zeile. Der Bildschirm erscheint auch
dann, wenn es *nur* eine Netplay-Fassung und gar keinen RA-Core gibt.
Erkannt werden:

```
_Console/SNES_netplay.rbf
_Console/SNES_Netplay_20260220.rbf
_Console/SNES_20260110_netplay.rbf
_Netplay/Cores/SNES_netplay_20260401.rbf
```

also: der Core-Name, ein Unterstrich, und irgendwo danach „netplay" —
oder der Core-Name allein in einem Ordner, dessen Name „netplay"
enthält. **Nicht** erkannt wird `SNESNetplay.rbf` ohne Trennzeichen:
ohne Unterstrich könnte das ein ganz anderer Core sein, und dieselbe
Vorsicht hält auch den `SNES_Tracker`-Core aus der SNES-Auswahl
heraus.

**Ehrlich dazu:** anders als beim RA-Core gibt es hier **keinen**
`setname` in der .mgl. Beim RA-Core ist der an einer echten
Installation verifiziert; für die Netplay-Fassung ist er das nicht,
und einen zu erfinden hieße, ausgerechnet an der Stelle zu raten, an
der ein Spiel startet oder eben nicht. Ohne `setname` läuft sie wie
jeder andere Core auch. Falls deine Netplay-Cores eine eigene
Konfiguration brauchen, sag Bescheid.

**Der genaue Core-Name in der Startdatei (seit Build 377).** Nach einem
Lauf von Update All lagen auf einer Karte `SNES_20260823.rbf` und
`SNES_netplay_20261105.rbf` nebeneinander (ebenso für NES). Das Frontend
schrieb bis dahin nur `_Console/SNES` in die Startdatei – MiSTer sucht
sich dann selbst eine Datei, die so anfängt, und darauf passen beide.
Jetzt steht dort der genaue Name der neuesten normalen Fassung
(`_Console/SNES_20260823`); eine Netplay-Fassung startet nur noch, wenn
du sie ausdrücklich wählst.

**NES/SNES laden seit dem MiSTer-Update vom 3.12. kein Spiel (Stand
04.12.2026).** Mit dem MiSTer-Hauptprogramm vom 3.12. lädt eine
Startdatei bei NES und SNES zwar den Core, aber nicht das Spiel – läuft
nebenher ein Programm wie Dragend, startet der MiSTer teils neu. Das OSD
und der RA-Core (eigenes Hauptprogramm `MiSTer_RA`) sind nicht betroffen,
andere Systeme auch nicht. Seit Build 378 startet das Frontend NES und
SNES dann automatisch über den RA-Core (siehe 13h). Den genauen
Core-Namen zeigt das Log als
`write_mgl: Core _Console/SNES -> _Console/SNES_20260823`.

**RA-Erfolgsjäger:** Eigene Kategorie im Hauptmenü (direkt vor
"Scripts") - zeigt alle Spiele in deiner Sammlung, die RA-Erfolge
haben, bei denen du aber noch nichts freigeschaltet hast. Nach System
sortiert wie deine eigenen ROM-Unterordner, pro System nach Anzahl
verfügbarer Erfolge (die größten Gelegenheiten zuerst). Taucht nur
auf, wenn RetroAchievements eingerichtet ist und tatsächlich etwas
gefunden wird.
Nach dem Einschalten erscheint sie, sobald deine Erfolge aus dem Netz da
sind. Seit Build 458 rechnet Dragend sie im Hintergrund, das Menü bleibt
dabei bedienbar.

## 8l-2. Dragend Town: Discord (Build 399)

Dragend kann in einen Kanal auf dem **Dragend-Discord-Server** schreiben –
so sehen alle, die mitmachen, wer gerade was spielt, wer welchen
RetroAchievements-Erfolg geholt hat und wer einen Mitspieler fürs
Netplay sucht. **Alles ist aus, bis du es einschaltest.**

**Was gemeldet wird** (jedes einzeln schaltbar):

- **Spielt gerade:** beim Spielstart „🎮 *Spitzname* spielt *Spiel*
  (*System*)“. Dasselbe Spiel höchstens alle 15 Minuten.
- **RA-Erfolge:** „🏆 *Spitzname*: *Erfolg* (+Punkte) – *Spiel*“. Braucht
  ein in Dragend eingerichtetes RA-Konto (8k).
- **Netplay-Suche:** bringt im Kontextmenü eines Spiels den Punkt
  **„Mitspieler suchen (Discord)“**. Verabreden kann man sich dann im
  Kanal.

Die Vorführung meldet nie etwas.

**Einrichten (einmal):**

1. Der Admin des Servers legt im Kanal einen Webhook an
   (Kanal bearbeiten → Integrationen → Webhooks → Neuer Webhook →
   Webhook-URL kopieren) und gibt die Adresse privat weiter.
2. Im Browser die Verwaltung öffnen (`http://<MiSTer>:8090`, siehe
   System → Verwaltung), Reiter **„Town“**: Adresse einfügen, einen
   Spitznamen wählen, Häkchen setzen, **Speichern**. **Testnachricht**
   prüft die Verbindung.
3. Am Fernseher lassen sich die Schalter jederzeit unter **System →
   Dragend Town (Discord)** umlegen.

**Die Adresse ist ein Geheimnis:** wer sie kennt, kann in diesen einen
Kanal schreiben (nicht lesen, nichts anderes). Sie steht nur in
`/media/fat/frontend/town.json`, nie im Repo, im Protokoll und im Browser
nur gekürzt (`discord.com/api/webhooks/1234…/****`), nicht in Sicherungen
und im Fehlerbericht geschwärzt. Wird sie doch bekannt: der Admin löscht
den Webhook und legt einen neuen an.

**Keine Erwähnungen:** Nachrichten gehen ohne @-Erwähnungen hinaus – ein
Spielname wie „@everyone“ pingt niemanden an. Gesendet wird in einem
eigenen Faden; ohne Netz oder bei einem Fehler startet das Spiel ganz
normal, im Protokoll steht nur der Grund.

ROMs werden über Town **nicht** getauscht.

## 8l-3. Dragend Town mit dem Town-Bot (Build 400)

**Am einfachsten anmelden (seit Build 477, Bot 2.4), ohne Discord:** *System →
Dragend Town → Bei der Town anmelden*. Du brauchst die Adresse der Town (vom
Betreiber) und einen Spitznamen. Eingeben geht mit dem Pad oder einer Tastatur,
genauso in der Verwaltung im Browser (Reiter *Town*) und mit Dragend PC. Danach
wählst du, was andere sehen: online und dein Spiel, nur dass du online bist, oder
nichts. Chatten kannst du in jedem Fall.

Wer angemeldet ist, hat **Dragend Town auf der Hauptseite**, mit Chat, Post und
Tafel. Nachrichten schreibst du mit einer Tastatur oder über *Mit dem Pad
schreiben …*. Unter *Mein Zugang* meldest du dich ab, dabei werden deine Daten in
der Town gelöscht. Netplay über die Town muss der Betreiber bei Anmeldungen ohne
Discord erst erlauben.

Der Webhook aus 8l-2 kann nur schreiben. Der **Town-Bot** merkt sich
außerdem, wer gerade am MiSTer ist, und zählt mit. Damit gibt es:

- **die Tafel in Discord:** eine angepinnte Nachricht im Town-Kanal, die der
  Bot laufend aktualisiert – wer gerade am MiSTer ist und was gespielt wird,
  dazu Spielzeit und RA-Erfolge der Woche;
- **Befehle in Discord:** `/wer`, `/bestenliste` (Spielzeit oder RA-Erfolge,
  Woche oder gesamt), `/spiel <Name>` (wer hat das gespielt?), für Admins
  `/town-einrichten` und seit Build 407 `/town-adresse`;
- **die Tafel am Fernseher:** *System → Dragend Town (Discord) → Tafel: wer
  ist am MiSTer* – alle 30 Sekunden neu, jede Taste führt zurück. Seit
  Build 409 als Anzeigetafel: links „Jetzt am MiSTer“ als Streifen in der
  Farbe des Systems (grüner Punkt = spielt, gelber = im Menü) mit Spiel,
  System und Minuten, rechts die Spielzeit der Woche mit Plaketten
  (Gold/Silber/Bronze) und Pegel wie beim Wertungskasten, darunter die
  RA-Erfolge, unten der Stempel „Wochensieger“. Auf der Röhre bleibt es bei
  der Textliste;
- **„2 online“ auf der Hauptseite** (seit Build 403, ab Bot 1.3): unten rechts
  neben Uhr und Netzwerksymbol, wie viele **andere** gerade auf der Tafel
  stehen. Die Zahl holt Dragend einmal pro Minute im Hintergrund; ist niemand
  sonst da oder antwortet der Bot nicht, steht dort nichts.

<p align="center">
  <img src="../screenshots/preview_16_town_tafel.png" width="420" alt="Die Tafel am Fernseher">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_17_town_fenster.png" width="420" alt="Das Town-Fenster am Fernseher">
</p>
<p align="center"><sub>Links die Tafel, rechts das Town-Fenster (Build 472) – mit erfundenen Beispieldaten.</sub></p>

Der Bot ist ein eigenes kleines Programm: **`Dragend-Town-Bot.exe`** für
Windows (von Hand auf GitHub gebaut: *Actions* → „Dragend Town Bot“ → *Run workflow*,
dann unten am Lauf unter *Artifacts*) oder `town_bot/dragend_town_bot.py`
mit Python und `discord.py`, etwa später auf einem Server.

**Unter Linux (seit Build 422, Bot 1.9)** – etwa auf einem Raspberry Pi ab
2B, einem alten PC oder einem Server: `python3 tools/town_bot_linux_paket.py`
baut `Dragend_Town_Bot_Linux.tar.gz` (Programm, `installieren.sh`,
`dienst_einrichten.sh`, Anleitung). Auf dem Linux-Rechner auspacken,
`./installieren.sh` (als normaler Benutzer, legt `~/dragend-town` mit eigener
Python-Umgebung an), einmal `~/dragend-town/start.sh` für den Token, dann
`sudo ~/dragend-town/dienst_einrichten.sh` – ab jetzt startet der Bot als
systemd-Dienst von selbst. Protokoll: `journalctl -u dragend-town-bot -f`.
`town_bot.json` und `town.db` sind dort nur für deinen Benutzer lesbar.
Alles Weitere (feste IP in der Fritzbox, Firewall, Aktualisieren) steht in
`town_bot/linux/LIESMICH.md`.

**Bot 2.4 (seit Build 477):** Ist Discord nicht erreichbar, läuft die Town weiter.
Wer beim ersten Start keinen Token eingibt, betreibt sie ganz ohne Discord. Der
Bot sichert `town.db` einmal am Tag nach `sicherung/` (sieben Tage). Mit
`~/dragend-town/usb_platte.sh` kommt eine USB-Platte dazu (30 Tage): Das Skript
formatiert nichts und legt nur den Ordner `dragend-town` an.
`~/dragend-town/verwalten.sh` zeigt und sperrt Spieler, löscht Nachrichten,
erlaubt Netplay und schaltet das Anmelden ohne Discord ein oder aus. In Discord
gibt es dafür `/town-spieler`, `/town-sperren`, `/town-entsperren`,
`/town-netplay`, `/town-anmeldung` und `/town-chat-loeschen` (nur Admins).

**Bot und Netplay-Server zusammen auf einem kleinen Linux-Rechner**
(Ubuntu Server, Intel/AMD), komplett von Windows 11 aus per PowerShell:
`python3 tools/server_linux_paket.py mister-netplay-v0.8.zip` baut das
Paket, `docs/Dragend_Server_Linux.pdf` erklärt jeden Schritt. Token,
Spieler, Netplay-Schlüssel und Zertifikat kommen vom alten PC mit.

### Den Bot einrichten (einmal, der Admin)

1. Auf <https://discord.com/developers/applications> **New Application**,
   Name zum Beispiel „Dragend Town“.
2. Links **Bot** → **Reset Token** → Token kopieren. Der Token ist ein
   Passwort: niemandem geben, nirgends posten. Auf derselben Seite unter
   *Privileged Gateway Intents* **Message Content Intent** einschalten (seit
   Build 405: dann steht auch im Town-Fenster am MiSTer, was direkt in
   Discord geschrieben wird; ohne den Schalter läuft der Bot trotzdem).
3. Links **OAuth2** → **URL Generator**: Haken bei `bot` und
   `applications.commands`; bei den Rechten *View Channels*, *Send
   Messages*, *Embed Links*, *Read Message History*, *Manage Messages*. Die
   erzeugte Adresse öffnen und den Bot auf deinen Server holen.
4. `Dragend-Town-Bot.exe` in einen **eigenen Ordner** legen und starten.
   Beim ersten Start fragt das Fenster nach dem Token (einfügen mit
   Rechtsklick; wird nicht angezeigt), dem Port (Enter = 8091) und der Adresse (Enter = dieser PC
   im Heimnetz). Gespeichert wird das in `town_bot.json` daneben, die
   Daten in `town.db`.
5. Fragt Windows nach der Firewall: **Private Netzwerke** erlauben.
6. In Discord im gewünschten Kanal `/town-einrichten` eingeben. Die Tafel
   erscheint dort und wird angepinnt.

Das Fenster muss offen bleiben – Schließen beendet den Bot. Die Tafel ist
nur aktuell, solange er läuft.

### Mitspieler verbinden

1. In Discord `/anmelden` (auf Wunsch mit Spitzname). Nur du siehst die
   Antwort: **Town-Server** und **Schlüssel**.
2. Im Browser die Verwaltung öffnen (`http://<MiSTer>:8090`), Reiter
   **Town**, beides bei „Town-Bot“ eintragen, Häkchen setzen, **Speichern**,
   **Testnachricht** – „Mit dem Town-Bot verbunden als …“. Seit Build 404
   (Bot 1.4) steht dazu im Town-Kanal „👋 *Spitzname* ist mit der Dragend
   Town verbunden.“ und im Bot-Fenster „Verbunden: *Spitzname*“.
3. **„Mich auf der Tafel zeigen“** einschalten, damit man auf der Tafel
   steht (jede Minute ein Lebenszeichen; das Spiel nur, wenn auch „Spielt
   gerade“ an ist). Ausschalten nimmt einen sofort herunter.

Ist der Bot eingetragen, geht alles über ihn; der Webhook ruht. Die
Spielzeit fürs Ranking zählt mit dem Schalter „Spielt gerade“ (Runden ab
einer Minute). `/anmelden` noch einmal gibt einen neuen Schlüssel, der alte
gilt dann nicht mehr. `/abmelden` löscht dich mit allen Daten beim Bot.

**Nur im Heimnetz oder von überall?** Läuft der Bot auf deinem PC, erreichen
ihn zunächst nur MiSTer im selben Netz. Seit Build 407 (Bot 1.6) geht es von
überall mit **Tailscale Funnel** – kostenlos, mit `https`, ohne Freigabe im
Router; die MiSTer der Mitspieler brauchen dafür nichts:

1. Auf dem Bot-PC Tailscale installieren (tailscale.com/download) und
   anmelden.
2. In der Eingabeaufforderung `tailscale funnel --bg 8091`. Beim ersten Mal
   den angezeigten Link öffnen, Funnel erlauben, den Befehl wiederholen.
   Tailscale nennt die Adresse, z. B. `https://dein-pc.tail1234.ts.net`.
3. Die Adresse im Browser prüfen: es erscheint „Dragend Town Bot“.
4. In Discord **`/town-adresse https://dein-pc.tail1234.ts.net`** (nur
   Admins). Ab jetzt verschickt `/anmelden` diese Adresse; `/town-adresse`
   ohne Angabe zeigt sie, `/town-adresse auto` geht zurück aufs Heimnetz.
5. Wer schon verbunden ist, trägt im Browser nur den neuen Town-Server ein –
   der Schlüssel bleibt.

Der PC muss dafür laufen. Hinter Funnel kommt jede Anfrage scheinbar vom PC
selbst; der Bot nimmt deshalb für die Sperre nach Fehlversuchen die Adresse
des wirklichen Absenders, die Funnel mitschickt – wer falsch klopft, sperrt
nur sich. Eine Portfreigabe mit DynDNS ginge auch, liefe aber unverschlüsselt
(`http`). Ausführlich, mit allen Schritten: **`docs/Dragend_Town_Einrichtung.pdf`**
(für dich als Betreiber) und **`docs/Dragend_Town_Mitspieler.pdf`** (zum
Weitergeben an die Mitspieler, mit Bildern).

### Town-Fenster und Freundesnachrichten (seit Build 405, Bot 1.5)

**Das Town-Fenster** – *System → Dragend Town → Verlauf & Nachrichten* oder im
Kontextmenü (X am Pad, F1) auf der Hauptseite und in jeder Liste: der Verlauf
wie im Discord-Kanal, alle 15 Sekunden neu. Seit Build 472 sind Gespräch und
Ereignisse getrennt:

- **Oben** steht, wer online ist und was er gerade spielt, dazu die Post.
- **Links der Chat:** nur Nachrichten, auch die direkt aus Discord, die eigenen
  rechts, das Neueste unten.
- **Rechts, was passiert:** wer was spielt, Erfolge, Netplay-Suchen, Quiz und
  Wertungen, das Neueste oben. Mehrere Erfolge derselben Person im selben
  Spiel stehen in einer Zeile, etwa „6 Erfolge (+35) – Donkey Kong“.
- **Links/Rechts** wechselt zwischen Chat, dem, was passiert, und einer Liste
  nur mit den Erfolgen und ihren Namen. **Hoch/Runter** blättert dort.

Auf der Röhre ist immer eins davon zu sehen, als Reiter *Chat*, *Spielt* und
*Erfolge*.

- **Schreiben mit Tastatur:** einfach lostippen (oder A → *Mit Tastatur
  schreiben*), Enter schickt, Esc bricht ab. Groß/klein, Ziffern, Umlaute und
  Satzzeichen gehen (deutsche Belegung, AltGr+Q = @). Höchstens 200 Zeichen.
- **Mit dem Pad:** A → eine **Schnellnachricht** („Bin dabei!“, „Jemand Lust
  auf Netplay?“, „Gleich zurück“, „Gute Runde!“, „Wer spielt mit?“, „Gute
  Nacht!“).
- Die Nachricht steht im Discord-Kanal als „💬 *Spitzname*: …“. Gegen Spam:
  höchstens eine alle 3 Sekunden und 10 pro Minute.

**Post: Freundesnachrichten** – Nachrichten von Spieler zu Spieler.

1. *System → Dragend Town → Erweitert →* **Nachrichten empfangen** einschalten
   (oder im Browser, Reiter Town). Erst dann können dir andere schreiben und
   du ihnen.
2. *Post* öffnen (oder **Y** im Town-Fenster): **Neue Nachricht schreiben** →
   Empfänger wählen (ein * heißt: gerade online) → Tastatur oder
   Schnellnachricht.
3. Kommt eine Nachricht an, steht einmal groß auf der Hauptseite **„Neue
   Nachricht von …“**, danach bleibt unten rechts ein **Umschlag mit der
   Zahl**, bis du die Post gelesen hast (seit Build 449, vorher „Post: 1“).
   Sie ist spätestens nach etwa 20 Sekunden da. Beim Öffnen
   der Post gilt alles als gelesen. Eine Nachricht auswählen: **Antworten**,
   **Löschen** oder den Absender **blockieren**. Unter *Blockierte Spieler*
   gibt man jemanden wieder frei.
4. **Auch als Discord-Nachricht** (Schalter, erst mit
   Freundesnachrichten AN): jede neue Freundesnachricht kommt zusätzlich als
   Direktnachricht vom Bot – praktisch, wenn man gerade nicht am MiSTer ist.

Wer blockiert ist, merkt es nicht – seine Nachrichten kommen einfach nicht an.
Gelesene Nachrichten löscht der Bot nach 14 Tagen, ungelesene nach 30.
Höchstens 10 Freundesnachrichten pro Minute.

**Ehrlich gesagt:** Die Nachrichten laufen über den Town-Bot und liegen in
seiner Datenbank. Wer den Bot betreibt, könnte sie lesen – das ist kein
verschlüsselter Messenger. Für das, was über den Bot geschrieben wird, gelten
die Regeln deines Discord-Servers.

### Wenn Dragend den Bot nicht erreicht

Meldet die Testnachricht „Town-Bot nicht erreichbar“ und erscheint im
Bot-Fenster keine Zeile „Verbunden: …“, kommt Dragend gar nicht bis zum Bot.
Fast immer ist es die **Windows-Firewall**:

1. **Gegenprobe mit dem Handy** (im selben WLAN): im Browser
   `http://<PC>:8091/` öffnen, also die Adresse, die das Bot-Fenster als
   Town-Server zeigt. Erscheint `{"dienst": "Dragend Town Bot", …}`, ist der
   Weg frei. Lädt die Seite ewig, blockt die Firewall.
2. **Netzwerk auf „Privat“:** Windows-Einstellungen → *Netzwerk und
   Internet* → dein WLAN/LAN → *Netzwerkprofiltyp* **Privat**.
3. **Bot zulassen:** *Windows-Sicherheit* → *Firewall- & Netzwerkschutz* →
   *Zugriff von App durch Firewall zulassen* → *Einstellungen ändern* →
   **Dragend-Town-Bot** suchen und bei **Privat** einen Haken setzen. Steht
   er nicht in der Liste: *Andere App zulassen…* → die EXE auswählen.
   Hat die EXE ihren Ort gewechselt, gilt eine alte Freigabe nicht mehr.
4. Oder mit einem Befehl (Eingabeaufforderung **als Administrator**):
   `netsh advfirewall firewall add rule name="Dragend Town Bot" dir=in action=allow protocol=TCP localport=8091 profile=private`

Steht im Bot-Fenster „Abgewiesen: Schlüssel ungültig“, kommt Dragend an,
aber mit einem alten Schlüssel: in Discord `/anmelden` und den neuen
Schlüssel eintragen. Hat der PC eine neue Adresse im Heimnetz bekommen,
steht die neue im Bot-Fenster – dann den Town-Server im Browser anpassen
(oder dem PC im Router immer dieselbe Adresse geben).

**Sicherheit:** Der Bot speichert von jedem Schlüssel nur eine Prüfsumme.
Ohne gültigen Schlüssel antwortet er nicht, nach zehn Fehlversuchen sperrt
er die Adresse für eine Minute, und jeder Schlüssel darf höchstens 60
Anfragen in der Minute stellen. In Dragend ist der Schlüssel geheim wie der
Webhook: im Browser nur gekürzt, nicht in Sicherungen, im Fehlerbericht
geschwärzt.

### Die Town am PC sehen (seit Build 471)

Unter `pc_tools/` liegt ein kleines Programm für Windows, **Dragend-Town am
PC**. Sein Fenster zeigt, wer gerade online ist, was er spielt und seit wann,
dazu offene Netplay-Räume und die letzten Meldungen. Es liest nur: Es schreibt
nichts nach Discord und meldet dich selbst nicht an.

- Starten mit `starten_town.bat` (braucht Python auf dem PC). `bauen_town.bat`
  macht daraus eine EXE, die ohne Python läuft.
- Beim ersten Start Town-Server und Schlüssel eintragen, dieselben wie in
  Dragend. **Nicht neu `/anmelden`**, sonst gilt der Schlüssel am MiSTer nicht
  mehr.
- Zu sehen ist nur, wer in Dragend die Tafel eingeschaltet hat.

Mehr dazu in `pc_tools/README.md`.

## 8l-4. Gemeinsame Wertungen mit der Town (Build 411)

Wer die eigenen Wertungen (8j-2) mit der Town teilt, sieht auch die der
anderen – und aus allen entsteht eine **Town-Wertung**. Braucht den
Town-Bot ab **1.7** und eingeschaltete Wertungen.

**Einschalten:** *System → Dragend Town (Discord) → Wertungen mit der
Town teilen* (`town_wertungen_an`) oder im Browser (Verwaltung, Reiter
„Town“). Vorgabe ist **AUS**. Dragend schickt dann alle eigenen
Wertungen an den Bot und gleicht sie alle fünf Minuten ab; neue und
geänderte gehen sofort hin. **Wer nicht teilt, sieht auch keine fremden
Wertungen** – Geben und Nehmen. Ausschalten löscht deine Wertungen beim
Bot.

**Was geschickt wird:** Spielname, System, Spielspaß und die
Einzelwerte (Grafik, Sound …) samt Kurzfazit – keine Dateinamen, keine
Pfade, keine Spielzeit.

**Dasselbe Spiel bei zwei Spielern** erkennt Dragend an System und
bereinigtem Namen: Region, Version und Klammern fallen weg, „II“ zählt
wie „2“, „The“ vorne oder hinten ist egal. „Turrican II (Europe)“ und
„Turrican 2“ sind also ein Spiel. Hacks, Übersetzungen und Randomizer
bleiben eigene Spiele.

**Die Town-Wertung** ist der Schnitt aller Wertungen (deine zählt mit),
aber erst **ab 2 Wertungen**. Ab 3 Wertungen gibt es den Stempel
**TOWN HIT** (ab 85 %) bzw. **TOWN GURKE** (unter 30 %).

Wo sie auftaucht:

- **Steckbrief:** „Town-Wertung 87% (4 Wertungen)“ und darunter die
  anderen mit Prozent („Sute 96%, Cirdan 88%, Bobo 84% +1“).
- **Meinungskasten:** Kontextmenü → **Town-Meinungen** (nur, wenn
  jemand anderes das Spiel bewertet hat). Links die Town-Wertung groß mit
  Stempel, rechts jeder Tester mit Prozent, Pegel, Kurzfazit und
  Einzelwerten – du selbst in der Akzentfarbe. Auf der Röhre als
  Textseite.
- **Geschmack vergleichen:** *System → Dragend Town → Geschmack
  vergleichen* (`town_vergleich`). Einen Mitspieler wählen:
  wie viele Spiele ihr beide bewertet habt, wie gleich euer Geschmack ist
  (100 % = immer dieselbe Wertung), die drei größten Streitfälle und was
  er mag, das in deiner Sammlung steht und du noch nicht bewertet hast.
- **Testarchiv:** ein Ordner **Dragend Town** mit **Town-Hits** (ab 85 %),
  **Streitfälle** (Wertungen liegen 30 und mehr auseinander), **Nur du
  liebst es** (du ab 80 %, die anderen mindestens 25 darunter) und **Von
  der Town empfohlen** (die anderen ab 80 %, du hast es noch nicht
  bewertet). Nur Spiele, die in deiner Sammlung stehen – startbar wie
  jeder andere Eintrag.
- **Kanal und Town-Fenster:** „⭐ Dragrem hat Turrican 2 (Amiga)
  bewertet: 91 % – Town-Wertung jetzt 87 % (4 Wertungen)“. Gemeldet wird
  nur eine neue Wertung oder ein anderer Spielspaß, höchstens vier je
  Minute.
- **Tafel:** unten rechts das **Spiel der Woche** – das bestbewertete
  Spiel (ab 2 Wertungen), das diese Woche jemand bewertet hat. In
  Discord steht es auch auf der angepinnten Tafel.
- **Discord-Befehle:** `/wertung <Spiel>` (Town-Wertung und wer wie
  bewertet hat) und `/town-hits` (die zehn bestbewerteten Spiele).

<p align="center">
  <img src="../screenshots/preview_19_town_meinungen.png" width="560" alt="Der Meinungskasten">
</p>
<p align="center"><sub>Der Meinungskasten – mit erfundenen Beispieldaten.</sub></p>

Ohne Netz zeigt Dragend die Wertungen vom letzten Abruf (eine Kopie
liegt in `/media/fat/frontend/town_wertungen.json`, ohne Schlüssel; sie
verschwindet beim Ausschalten). Ein älterer Bot (vor 1.7) kennt keine
Wertungen – dann bleibt alles leer, und Dragend fragt nur alle fünf
Minuten nach.

## 8l-5. Town-Ticker und Retro-Quiz des Tages (Build 413)

**Der Town-Ticker** zeigt unten auf der Hauptseite, was in der Town
passiert – wer was spielt, Erfolge, Netplay-Suchen, Wertungen,
Quiz-Ergebnisse und Nachrichten im Kanal. Alle 8 Sekunden kommt die
nächste Meldung; gezeigt werden die der letzten 12 Stunden (höchstens
zehn), die eigenen nicht. Er steht im unteren Rand unter der
Statuszeile, nur ab 640 Punkten Breite (HDMI) – auf der Röhre ist dort
kein Platz. Geholt wird einmal je Minute im Hintergrund; gewechselt wird
nur, wenn gerade niemand eine Taste drückt.

**Einschalten:** *System → Dragend Town (Discord) → Town-Ticker auf der
Hauptseite* (`town_ticker_an`) oder im Browser (Verwaltung, Reiter
„Town“). Vorgabe ist **AUS**. Braucht den Town-Bot.

**Das Retro-Quiz des Tages:** *System → Dragend Town (Discord) →
Retro-Quiz des Tages* (`town_quiz`) – zehn Fragen aus den Daten deiner
eigenen Spiele:

- Wer hat *Spiel* entwickelt?
- In welchem Jahr erschien *Spiel*?
- Was für ein Spiel ist *Spiel*?
- Welches Spiel erschien *Jahr* von *Studio*?

Vier Antworten, mit dem Steuerkreuz wählen, A antwortet. Richtig gibt
**100 Punkte**, dazu bis zu **50 Tempo-Bonus** (sofort 50, nach 10
Sekunden nichts mehr – der Balken zeigt, wie viel noch drin ist).
Höchstens 1500 Punkte. B fragt, ob du aufhören willst; die Punkte bis
dahin zählen.

**Jeden Tag neue Fragen, und es zählt der erste Versuch.** Wer am selben
Tag noch einmal spielt, bekommt dieselben Fragen als Übungsrunde – sie
wird nicht gemeldet. Gemerkt wird das in
`/media/fat/frontend/quiz.json`.

**Mit der Town** geht das Ergebnis des ersten Versuchs in den Kanal und
ins Town-Fenster („Anna: 1230 Punkte im Retro-Quiz (8/10)“); mit dem
Town-Bot (ab **1.8**) steht am Ende die Tagesliste, und in Discord zeigt
`/quiz` sie. Ohne Town spielst du nur für dich.

Die Fragen brauchen Spieledaten (*System → Cover & Spieldaten → Spieldaten nachladen* oder
eine gamelist.xml); fehlen sie, sagt das Quiz es. Arcade-Spiele sind
nicht dabei. Auf der Röhre steht das Quiz als schlichte Liste.

## 8l-6. Netplay mit misternetplay und der Town (Build 424)

[misternetplay](https://github.com/vivitheblackmage/misternetplay) (ab
**v0.8**) lässt zwei MiSTer übers Internet zusammen spielen (NES, SNES,
Game Boy 2P). Dafür braucht es einen **Netplay-Server** – den stellst du
selbst auf, am besten auf denselben Rechner wie den Town-Bot. Dragend
und der Town-Bot (ab **2.0**) lesen dann mit, welche Räume offen sind.
Spiele verteilen sie nicht: Jeder spielt mit seinen eigenen Spielen.

**1. Der Server (Windows).** Aus dem misternetplay-Paket den Ordner
`Server` auf den Rechner kopieren und `netplay-server.ini` anpassen:

- `key=` – ein langes, eigenes Passwort. Jeder Mitspieler braucht es;
  behandle es wie den Schlüssel der Town.
- `games=off` – der Server soll keine Spiele verteilen (Dragend und der
  Bot nutzen das nicht).
- `public_page=no` – keine öffentliche Statusseite.
- Wer mitspielen darf, steht unter `members` (siehe die Anleitung von
  misternetplay).

Dann `netplay-server.exe` starten. **In der Fritzbox** (*Internet →
Freigaben*) den Port **7845** für **UDP und TCP** auf diesen Rechner
freigeben, und ihm unter *Heimnetz → Netzwerk* immer dieselbe Adresse
geben. Mitspieler von außen brauchen deine Internet-Adresse (oder einen
DynDNS-Namen).

**2. Der Town-Bot meldet die Räume.** `Dragend-Town-Bot.exe` (ab 2.0) in
denselben Ordner `Server` legen, neben `netplay-server.ini`, und erst
den Netplay-Server, dann den Bot starten. Der Bot findet die Ini von
selbst und schreibt beim Start „Netplay: …“ ins Fenster (den Schlüssel
nie). Danach:

- Öffnet jemand einen Raum, steht im Town-Kanal „**Anna** hat einen
  Netplay-Raum geöffnet: *Spiel* (*System*)“, tritt jemand bei,
  „**Anna** und **Bert** spielen …“. Je Spieler höchstens drei
  Meldungen in zehn Minuten.
- Im Town-Fenster und im Ticker erscheint „Anna sucht Mitspieler: …“.
- Die Tafel zeigt einen Abschnitt „Netplay“ mit den offenen Räumen.
- In Discord zeigt `/netplay` die Räume.

Liegt die EXE woanders, in `town_bot.json` `"netplay_ini": "<Pfad zur
netplay-server.ini>"` eintragen; läuft der Server auf einem anderen
Rechner, `"netplay_adresse": "<Adresse>:7845"` und
`"netplay_schluessel": "<key>"`. `"netplay_melden": false` schaltet die
Meldungen ab.

**Zugang für Mitspieler (Bot 2.1, seit Build 426).** In Discord einmal
`/netplay-adresse <deine Adresse>:7845` eingeben (z. B. deine
MyFRITZ!-Adresse; nur für Admins; leer = anzeigen, `aus` = abschalten).
Sie steht dann als `"netplay_adresse_extern"` in `town_bot.json`. Ab da
holt Dragend bei angemeldeten Mitspielern Adresse und Schlüssel selbst
beim Bot – niemand muss sie abtippen, und im öffentlichen Repo steht
nichts davon. Den Schlüssel liest der Bot bei jeder Anfrage frisch aus
`netplay-server.ini`: änderst du ihn dort, bekommt jeder beim nächsten
Einrichten den neuen. Gegeben wird er nur über einen verschlüsselten Weg
– aus dem Heimnetz, über Tailscale oder Tailscale Funnel (https); über
eine reine Portfreigabe (http aus dem Internet) lehnt der Bot ab. Im
Bot-Fenster steht, wer den Zugang geholt hat (ohne Schlüssel).

**3. Der MiSTer – am einfachsten mit der Town (seit Build 426).** Ist
Town mit dem Bot eingerichtet: *System → Dragend Town (Discord) →
Netplay einrichten (von der Town)* (`netplay_einrichten`) – mit dem Pad,
ohne Tastatur. Dragend holt Adresse und Schlüssel beim Bot, schlägt den
Town-Namen als Namen vor (Umlaute umgeschrieben, höchstens 12 Zeichen;
steht schon ein Name in netplay.ini, bleibt der), lädt misternetplay
v0.8, prüft jede Datei und trägt alles ein. Danach mit A *netplay_on*
(Neustart). Der Schlüssel erscheint weder auf dem Bildschirm noch im
Protokoll.

Zum Weitergeben an Mitspieler gibt es seit Build 495 eine eigene Anleitung:
[Netplay für Mitspieler (PDF)](Dragend_Netplay_Mitspieler.pdf), auch auf
[Englisch](Dragend_Netplay_Players_EN.pdf).

**Ohne Town – per Script (seit Build 425).** Mit
einer Tastatur am MiSTer: *Scripts → Frontend Netplay Einrichten* (im
MiSTer-Menü oder in Dragend unter *System → Scripts*). Ist Town mit dem
Bot eingerichtet, fragt es zuerst, ob es Adresse und Schlüssel von der
Town holen soll. Das Script fragt
nach Adresse, Schlüssel und Namen, prüft, ob der Server antwortet, lädt
misternetplay v0.8 von GitHub (oder nimmt `mister-netplay-v0.8.zip`,
wenn sie schon im Hauptverzeichnis der Karte liegt), prüft jede Datei
gegen ihre fest hinterlegte Prüfsumme, spielt sie auf, trägt `server=`,
`key=` und `name=` in `netplay.ini` ein (alles andere bleibt) und startet
auf Wunsch *netplay_on*. Noch einmal gestartet, ändert es nur die
Zugangsdaten. Den Schlüssel zeigt es nie an. Die Server-Adresse steht
nicht im Script – sie kommt vom Betreiber.

**Von Hand:** Den Ordner `SD card` von misternetplay auf die Karte
kopieren (oder über update_all mit `downloader_misternetplay.ini`), dann
*Scripts → netplay_on* (der MiSTer startet neu, das normale Programm
bleibt als `MiSTer_offline` erhalten). In `/media/fat/netplay.ini`:

```
server=<deine Adresse>:7845
key=<der key aus netplay-server.ini>
name=<dein Spitzname>
```

**4. In Dragend:** *System → Dragend Town (Discord) → Netplay-Räume*
(`netplay_raeume`). Der Punkt erscheint nur, wenn Netplay-Cores auf der
Karte liegen, und zeigt die Zahl der offenen Räume. Die Liste kommt vom
Netplay-Hauptprogramm des MiSTer selbst (seinem Ordner
`_Netplay/_Join`) und wird alle zwei Sekunden neu gelesen; **A tritt
bei**, B geht zurück. Einen Raum selbst öffnen: ein Spiel mit dem
Netplay-Core starten (Core-Wahl: Netplay), dann im OSD *Netplay → Host*.
Fehlt etwas, sagt der Bildschirm was: keine Netplay-Cores, Netplay aus
(netplay_on), kein `server=` in netplay.ini, oder der MiSTer hat die
Räume noch nicht geholt. Dragend liest aus `netplay.ini` nur die Zeile
`server=`, nie den Schlüssel, und schreibt die Datei nie (das tut nur
das Script *Frontend Netplay Einrichten*, wenn du es startest).

Seit Build 449 bleibt die Zahl im Menü aktuell, solange du sie siehst
(vorher stand sie fest, seit das Menü gebaut wurde). Mit **Town-Bot ab
2.2** zählen auch Räume für Systeme mit, für die misternetplay keine
Startdatei anlegt (GBA, Neo Geo, Arcade, PC). Sie stehen in der Liste
unter „Außerdem offen“; beitreten geht dort im Netplay-Core selbst.

Hinweise zum MiSTer selbst (Meldungen im OSD) kommen von misternetplay,
nicht von Dragend (`notify=` in netplay.ini).

**Linux-Server:** Der Installer von misternetplay legt die Ini nach
`/opt/netplay-server`, lesbar nur für den Benutzer `netplay`. Der
Town-Bot kann sie dann nicht lesen – trage in seiner `town_bot.json`
`"netplay_schluessel": "<key>"` ein (die Datei ist nur für dich
lesbar).

## 8m. Durchgespielt-Status + eigene Erfolge

**Durchgespielt-Status:** F7 markiert das aktuelle Spiel als
durchgespielt (nochmal drücken schaltet es wieder ab) - eigene,
kombinierbare Markierung neben dem Favoriten-Stern in der Liste ("V "
bzw. "* V " bei beidem), zusätzlich im Info-Bereich sichtbar.

**Eigene, lokale Erfolge:** Komplett unabhängig von RetroAchievements
- basiert nur auf unseren eigenen Daten (Spielzeit, Starts,
ausprobierte Systeme, durchgespielte Spiele). Im System-Menü "Meine
Erfolge" zeigt eine Übersicht aller 15 Meilensteine (Spielzeit-,
Start-, Entdecker- und Durchgespielt-Stufen), erreichte hervorgehoben,
offene mit Fortschrittsangabe. Läuft komplett automatisch mit, keine
Einrichtung nötig.

Dazu **fünf versteckte Erfolge** - erscheinen als "???", bis sie
erreicht sind, danach wird aufgedeckt, worum es ging. Kein Spoiler
hier, einfach ausprobieren.

Wird ein Erfolg neu erreicht (egal ob normaler Meilenstein oder
versteckt), gibt's eine kurze Einblendung mit eigenem Erfolgston -
beim Zurückkehren aus einem Spiel, beim Favorisieren oder beim
Markieren als durchgespielt.

**Trophäenraum:** Im System-Menü "Mein Trophäenraum" - ein
persönlicher Profil-Bildschirm statt trockener Zahlen: großes Cover
deines meistgespielten Spiels, dein Lieblingssystem (anhand der
gesamten dort verbrachten Spielzeit, nicht nur des einzelnen
Top-Spiels), Erfolgs-Zähler und eine kurze Zusammenfassung.

**Jahresrückblick:** Im System-Menü "Jahresrückblick" - wie der
Trophäenraum, aber eingegrenzt auf das laufende Kalenderjahr statt
"seit Aufzeichnungsbeginn": Spielzeit dieses Jahr, meistgespieltes
Spiel dieses Jahr, Lieblingssystem dieses Jahr, und wie viele Spiele
du dieses Jahr zum ersten Mal entdeckt hast. Zeigt eine freundliche
Meldung, wenn für das laufende Jahr noch nichts aufgezeichnet wurde.

**Spieltagebuch:** Im System-Menü "Spieltagebuch" - ein rollierendes
Protokoll der letzten 30 Tage, "Heute"/"Gestern" und dann das Datum,
darunter jede einzelne Sitzung mit System und Dauer. Räumt sich
automatisch selbst auf, wächst also nie unbegrenzt. (Aktuell bewusst
eine kleine Version - eine dauerhafte Variante mit Archivierung ist
für später denkbar.)

## 8n. Easter-Egg-System (Geheimnisse) + Frontend-Level

Das Frontend selbst sammelt "Erfahrung" - abgeleitet aus Spielzeit,
Starts und Erfolgen, kein zusätzliches Einrichten nötig. Im System-
Menü "Geheimnisse" siehst du deinen Fortschritt: Level 1 bis 5,
höhere Stufen erreichst du über mehrere Wege (Spielzeit ODER Starts
ODER versteckte Erfolge - kein enger Zwangspfad).

Zusätzlich gibt's ein paar **geheime Cheat-Codes** - bewusst **nur per
Tastatur** eingebbar (nicht per Gamepad, siehe unten warum), im
**Hauptmenü** eingegeben (nicht in einer Spieleliste). Welche Codes es
genau sind und was sie freischalten, wird hier absichtlich nicht
verraten - das darfst du selbst herausfinden. Ein Code kann beliebig
oft wiederholt eingegeben werden, genau wie ein echter Cheat-Code -
nicht nur einmalig.

**Warum nur Tastatur, nicht Gamepad:** Im Hauptmenü haben "OK" und
"Zurück" auf einem Gamepad immer eine echte Wirkung (Kategorie
betreten bzw. Beenden-Dialog) - ein Code könnte dadurch nie
vollständig eingegeben werden. Bestimmte andere Tasten lösen dagegen
nur einen harmlosen Sprung in der Liste aus, völlig ungefährlich
mitten in einer Code-Eingabe. Ohne angeschlossene Tastatur bleiben die
Codes leider unerreichbar - das Level-System selbst braucht aber
keine Tastatur, das läuft automatisch mit.

Die Geheimnisse-Übersicht zeigt "???" für noch nicht Gefundenes, nach
dem Entdecken wird aufgedeckt, worum es ging - kein Spoiler hier,
einfach ausprobieren.

## 8o. CRT-Testbild

System-Menü -> Bild & Röhre -> "Röhren-Testbild" - ein klassisches Servicemenü-Testbild
wie bei echten Röhren-Monitoren: Geometrie-Rahmen am Bildrand, ein
Raster zur Prüfung der Linearität, ein Zentrierkreuz und Farbbalken
zum Farbabgleich. Nützlich beim Einstellen eines 15kHz-CRT-Setups
(siehe Abschnitt 8). Beliebige Taste kehrt zurück ins Menü.

## 8p. Mitwirkende

System-Menü -> "Mitwirkende" - wer das Frontend gebaut hat und wer
mitgeholfen hat. Ein kleines Dankeschön, kein Geheimnis wie der
Entwicklerraum aus Abschnitt 8n.

## 8q. Autostart an/aus

Ein Schalter unter System-Menü -> **Start & Updates**.

> **Entfallen mit Build 77:** hier stand daneben ein zweiter Schalter,
> der F4 im MiSTer-OSD auf den Frontend-Start legte. Die Funktion hat
> beim Nutzer im Alltag nicht zuverlässig gearbeitet und ist ersatzlos
> entfernt worden - samt Hintergrund-Wächter. Das Update räumt die
> Startzeile und die Dateien bei bestehenden Installationen von selbst
> weg. Wer das Frontend ohne Autostart starten will, nimmt
> OSD -> Scripts -> `Frontend_Start`.

### Autostart an/aus

Ob das Frontend beim Booten mitstartet, wurde bisher einmalig beim
Installieren festgelegt und ließ sich danach nur per SSH ändern. Jetzt
gibt es dafür einen Menüpunkt.

**Wirkt ab dem nächsten Neustart** - MiSTer liest die Autostart-Datei
nur beim Booten, ein laufendes Frontend merkt von der Umschaltung
nichts. Steht so auch in der Meldung, sonst wirkt "es passiert ja
nichts" wie ein Fehler.

**Was dabei passiert:** die Zeile `frontend_boot.sh &` wird aus
`/media/fat/linux/user-startup.sh` wirklich entfernt bzw. wieder
eingetragen. Diese Datei gehört dem MiSTer, deshalb wird hier deutlich
vorsichtiger vorgegangen als bei jedem anderen Schalter: vor der ersten
Änderung entsteht eine einmalige Sicherheitskopie
(`user-startup.sh.dragend_backup`), geschrieben wird in eine Nebendatei,
deren Inhalt vor dem Übernehmen zurückgelesen und geprüft wird, und erst
dann wird sie in einem einzigen, unteilbaren Schritt an ihren Platz
geschoben. Alle anderen Zeilen bleiben zeichengenau stehen - auch ein
NAS-Mount oder was du sonst dort eingetragen hast.

**Ausschalten sperrt das Frontend nicht.** Starten geht weiterhin über
OSD -> Scripts -> `Frontend_Start`.

Die Datei findest du über die Netzwerkfreigabe unter
`\\<MiSTer-IP>\fat\linux\user-startup.sh` bzw. auf der SD-Karte
direkt im Ordner `linux`. Es ist eine ganz normale Textdatei; die
Autostart-Zeile heißt `frontend_boot.sh &`.

**Beim Herunterfahren** ruft der MiSTer dieselbe Autostart-Datei noch einmal
auf. Seit Build 460 erkennt Dragend das und startet dann nicht.

## 8q-2. Der Start: schneller weg vom OSD (Build 362)

Beim Einschalten steht zuerst MiSTers eigenes Menü mit dem OSD auf dem
Schirm, dann übernimmt Dragend. **Ganz überspringen lässt sich das
nicht:** MiSTers Hauptprogramm lädt sein Menü und zeigt das OSD, bevor
Linux unser Startskript überhaupt erreicht. Im Menü verschwindet das OSD
nur nach `osd_timeout` (mindestens 5 Sekunden) oder per F9 - und F9
schickt Dragend selbst, sobald es läuft. Eine eigene `menu.rbf` könnte
das OSD unterdrücken, würde aber bei jedem MiSTer-Update überschrieben
und ließe bei einem Absturz nur ein leeres Bild übrig; deshalb nicht.

Was Dragend tut, damit die Zeit kurz ist und schon nach Dragend aussieht:

- **Der Schnellstart.** `frontend.py` sind über 1,6 MB Quelltext.
  Bisher hat Python sie bei jedem Einschalten neu übersetzt - für ein
  direkt gestartetes Programm legt Python keinen Zwischenspeicher an.
  Jetzt startet `frontend_boot.sh` über `dragend_frontend.py`, das den
  übersetzten Code aus `__pycache__` lädt. Nach einem Update wird einmal
  neu übersetzt (die Installer tun das schon vorab), danach geht es aus
  dem Zwischenspeicher. Ein kaputter Zwischenspeicher wird neu angelegt;
  fehlt der Schnellstart, startet `frontend.py` wie bisher direkt.
- **Das frühe F9 (Build 364).** Gemessen beim Nutzer nach Build 362:
  OSD 3,7 s - das F9 kam erst, als das Programm geladen und der
  Konstruktor halb durch war. Jetzt schickt es der Schnellstart sofort,
  bevor er `frontend.py` lädt, und das Startskript wartet nach "Menü
  bereit" nur noch 0,5 statt 1 Sekunde. Danach steht bis zum ersten Bild
  die geleerte, schwarze Konsole. Weil F9 umschaltet, misst der
  Konstruktor MiSTers CPU-Last seit dem frühen F9: schläft MiSTer, saß
  es, und es gibt kein zweites; zeichnet er noch sein OSD, wird wie
  bisher gedrückt. Schlimmstenfalls ist es also wie vorher. Nur beim
  Einschalten (`frontend_boot.sh`), nicht beim Start aus dem
  Skript-Menü.
  **Build 365:** In Build 364 kam das F9 zu früh - beim Nutzer stand
  "sitzt nicht (MiSTer bei 103%)". MiSTer meldet "Menü bereit", bevor er
  seine Eingabegeräte öffnet; ein F9 davor drückt auf eine Tastatur, die
  noch niemand liest. Jetzt wartet der Schnellstart in einem eigenen
  Faden, bis MiSTer die Tastatur wirklich geöffnet hat (zu sehen in
  `/proc/<pid>/fd`), und drückt erst dann - währenddessen lädt er das
  Programm weiter. Im Protokoll steht, nach wie vielen Sekunden MiSTer
  so weit war ("fruehes F9 auf /dev/input/eventN ...") oder warum es
  keines gab.
  **Build 366:** Auch das reichte noch nicht - MiSTer hatte die Tastatur
  längst offen, das F9 kam an und saß trotzdem nicht (106 %). Jetzt
  fasst der Schnellstart selbst nach: nach jedem F9 misst er MiSTers
  Last in Fenstern von 0,4 s; liegen zwei hintereinander auf Anschlag,
  drückt er noch einmal (höchstens viermal). Gedrückt wird auf genau das
  Gerät, das auch das Frontend nimmt. Im Protokoll steht jeder Druck und
  jede Messung - daran ist zu sehen, ab wann MiSTer das F9 annimmt.
  **Build 367:** gemessen beim Nutzer - erstes F9 0,23 s nach dem Öffnen
  der Tastatur nicht angenommen, zweites bei 1,18 s schon; OSD 2,4 statt
  3,3 s. Jetzt wird in Fenstern von 0,2 s gemessen (bis zu sechs
  Drucke), damit der Moment, ab dem MiSTer annimmt, früher getroffen
  wird.
- **Gemessen statt geschätzt.** Das Startskript notiert, wann MiSTers
  Menü bereit war; das Frontend rechnet daraus, wie lange das OSD zu
  sehen war. Steht im Protokoll (`STARTWEG: ...`) und im Bench unter
  Abschnitt A ("Startweg beim letzten Einschalten"). Nur in `/tmp`,
  nichts auf der Karte. Gespeichert wird nur der erste Start über den
  Schnellstart nach dem Einschalten - seit Build 363 überschreibt ein
  Bench (direkt gestartet) die Messung nicht mehr; in Build 362 tat er
  das, wenn er in den ersten zwei Minuten lief.
- **MiSTer-Hintergrund: Dragend** (System -> Aussehen -> Erweitert). Das Bild
  hinter MiSTers OSD in Dragend-Optik - fast schwarz, das Logo unten
  rechts, wo weder das OSD noch MiSTers eigenes Logo liegen. Geschrieben
  wird `/media/fat/menu.png`, **aber nur, wenn es dort kein eigenes
  `menu.png` oder `menu.jpg` gibt.** Bilder in `/media/fat/wallpapers/`
  bleiben liegen (ein `menu.png` hat nur Vorrang) und sind nach dem
  Ausschalten wieder da. Beim Ausschalten wird `menu.png` nur gelöscht,
  wenn es noch genau Dragends Bild ist (Prüfsumme). MiSTer lädt sein
  Hintergrundbild beim Start - zu sehen ist es also ab dem nächsten
  Einschalten.
- **Das Bootlogo beim Einschalten** (seit Build 450): Es steht schon da,
  während Dragend lädt, statt eines schwarzen Schirms. Das Intro danach
  entfällt, es geht gleich ins Menü. Das Bild dafür legt Dragend selbst an
  (`/media/fat/frontend/startbild.bin`), nach ein paar Sekunden Ruhe im
  Menü – es wirkt also ab dem **zweiten** Einschalten. Dasselbe gilt nach
  einem Wechsel von Logo oder Auflösung. Eine eigene Bildfolge
  (`bootanim`) läuft wie bisher.
- **Weniger Warten bis zum Menü** (seit Build 453): Das Update übersetzt
  alle Programmteile schon selbst (bis zu einer halben Minute), statt es dem
  ersten Start danach zu überlassen. Und Dragend merkt sich in
  `/media/fat/frontend/startliste.txt`, welche Logos die Startseite braucht;
  sie werden beim nächsten Einschalten schon gelesen, während MiSTer
  hochfährt. Die Datei darf jederzeit weg, sie entsteht neu.
- **Erst zeigen, dann prüfen** (seit Build 461): Dragend zeigt beim Start
  gleich die gemerkte Spieleliste und fragt die Spieleordner nebenher, ob
  sich etwas geändert hat. Neue Spiele tauchen dann einen Moment später auf,
  sobald du auf der Hauptseite kurz nichts drückst. Das gilt nur, wenn alle
  Laufwerke schon da sind; fehlt eine USB-Platte oder das NAS noch, wartet
  Dragend wie bisher darauf.
- **Das Systemmenü kommt nach dem ersten Bild** (seit Build 465): Beim
  Start zeigt Dragend zuerst die Hauptseite. Den Inhalt von „System“ samt
  Skripten und Core-Ordnern stellt es gleich danach zusammen. Falls das bei
  dir stört, schaltet diese leere Datei es ab:
  `touch /media/fat/frontend/systemmenue_spaeter_aus`
- **MiSTer-Hintergrund: Bootlogo** (seit Build 372, dritte Stellung
  desselben Punkts: MiSTers eigener → Dragend → Bootlogo). Statt des
  Hintergrunds zeigt MiSTer beim Einschalten schon **das gewählte
  Bootlogo**: schwarz, das Logo groß und mittig – genau das erste volle
  Bild unseres Intros, in der Auflösung des Frontends. Übernimmt Dragend
  nach rund zwei Sekunden, ist der Übergang nicht zu sehen; das Intro
  flackert dann nicht mehr aus dem Schwarzen (das Logo steht ja schon),
  nur der Titel kommt dazu. Wechselst du das Bootlogo oder zwischen CRT
  und HDMI, baut Dragend das Bild von selbst neu. Bei **Zufall** und
  **neutral** bleibt die Fläche schwarz – welches Logo kommt, steht erst
  beim Start fest. Zu sehen ist das Bild nur, wenn bei MiSTer als
  Hintergrund **„Bild“** eingestellt ist (im MiSTer-Menü mit **F1**
  durchschalten); liegt in dieser Zeit das OSD-Menü offen, liegt es über
  dem Logo. Für ein eigenes `menu.png` gilt dasselbe wie oben: es bleibt.

## 8q-3. Zurück aus dem Spiel: die Wache (Build 363)

Zurück ins Frontend geht es mit einem eingespeisten F9. Beendet man ein
Spiel, startet MiSTers Hauptprogramm neu und richtet sein Menü ein - kommt
das F9 mitten in diese Einrichtung, geht es verloren, und man blieb im OSD
hängen. Herauskommen ließ es sich von selbst nicht: das Frontend hält
Pad und Tastatur fest, MiSTer sieht sie nicht.

Seit Build 363 sieht nach jeder Rückkehr (aus einem Spiel, einem Skript
oder dem OSD) eine Wache nach, ob das Bild des Frontends wirklich oben
liegt. Das Signal ist dasselbe wie beim Start und beim Beenden: zeichnet
MiSTer sein OSD, läuft er auf Anschlag, liegt unser Bild oben, schläft er.
Steht das OSD zwei Sekunden lang, schiebt sie ein F9 nach - höchstens
dreimal, längstens 15 Sekunden. Eine einzelne Lastspitze reicht dafür
nicht, denn ein F9 schaltet um und nähme ein sichtbares Bild wieder weg.
Öffnest du selbst das OSD (F12), startest ein Spiel oder ein Skript, hört
die Wache sofort auf. Im Protokoll steht jede nachgeschobene Taste als
`Rueckkehr-Wache: ...`.

## 8r. Ansichten

Die **Spieleliste** hat vier Ansichten, die **Hauptseite** sechs.
Beide an je einem Schalter (*System -> Listen & Hauptseite*), beide auch
mit **F10** (am Pad **Select+Y**).

### Die Spieleliste

| | zeigt | gut wenn |
|---|---|---|
| **Liste** | Textliste plus ein großes Bild daneben | du lange Titel vollständig lesen willst - und die einzige Ansicht, die auch ganz ohne Cover noch etwas anzeigt |
| **Raster** | nur Bilder, dicht gepackt; der Name des markierten Eintrags steht unten | du viel auf einen Blick sehen willst: auf HDMI 28 Spiele ohne einen einzigen Blätterschritt |
| **Galerie** | ein großes Bild links, Daten rechts, die Nachbarn als Leiste darunter | du Details sehen willst, ohne den Überblick über die Nachbarn zu verlieren |
| **Coverflow** *(HDMI)* | das gewählte Cover groß in der Mitte, die beiden Nachbarn links und rechts kleiner, Titel, Daten und Beschreibung mittig darunter | du lieber blätterst als liest |

**Coverflow gibt es auf einer Röhre nicht** — fünf Cover nebeneinander
wären auf 320×240 fünf Flecken. Die Taste überspringt ihn dort, und
wer ihn eingestellt hat, bekommt die klassische Galerie zu sehen.

**Er ist teurer als die klassische Galerie, und das ist der Grund,
warum er nicht die Vorgabe ist:** die klassische blättert ihre
Nachbarleiste, steht also die meiste Zeit still, und ein Schritt
zeichnet **ein** Bild neu. Der Coverflow rückt bei jedem Schritt
*jedes* Cover eine Stelle weiter — **fünf** Bilder statt einem. Die
Wiederholrate passt sich seit Build 302 von selbst an: es wird
langsamer, nicht ruckelig.

> Bis Build 317 hing der Coverflow an einem zweiten Schalter
> („Galerie-Stil"). Seit Build 318 ist er eine Ansicht wie die
> anderen; eine alte Einstellung wird beim ersten Start einmalig
> übernommen.

### Die Hauptseite hat sechs Ansichten

Seit Build 316 stehen alle sechs an **einem** Schalter — *System →
Listen & Hauptseite → „Ansicht Hauptseite"*, oder mit **F10** (am Pad
**Select+Y**):

| Ansicht | Aussehen |
|---|---|
| **Liste** | wie bisher: Textliste, rechts das Abzeichen der markierten Kategorie. Die Vorgabe |
| **Raster** | alle Kategorien als gleich große, eckige Kacheln, mit Luft für dein Hintergrundbild dazwischen |
| **Galerie** | großes Abzeichen links, Zahlen rechts, die Nachbarn als Leiste darunter |
| **Kachelwand** *(HDMI)* | jede Kategorie als beschriftete Karte (6×3 auf 1080p): Gerätefoto, Name, Eintragszahl und ein Balken, der zeigt, wie groß die Kategorie im Verhältnis zur größten ist |
| **Dashboard** *(HDMI)* | links die Kategorienliste mit Zahlen, rechts eine Tafel zur markierten Kategorie: das Gerät groß, der Name, drei Zahlenkästen (Einträge, Ordner, Favoriten) und derselbe Balken |
| **Karussell** *(HDMI)* | die gewählte Kategorie groß in der Mitte, die Nachbarn links und rechts kleiner, darunter mittig Name und Zahlen. Umlaufend — hinter der letzten Kategorie kommt wieder die erste, genau wie die Tasten es tun |

**Die drei mit *(HDMI)* gibt es auf einer Röhre nicht.** Sechs
beschriftete Kacheln wären auf 320×240 sechs Flecken mit drei Zeichen
darunter. Dort überspringt die Taste sie einfach — eine Taste, die
dreimal hintereinander nichts tut, hält man für kaputt.

**Warum das ein Schalter ist und nicht zwei:** in Build 314 standen
die drei neuen Ansichten als eigener Punkt „Hauptseite-Stil" über der
Ansicht und stachen sie stumm aus. Das Ergebnis waren zwei Fehler, die
beide gemeldet wurden — „beide Ansichten überschneiden sich" und
„bleibt in der Listenansicht, aber die Steuerung ist wie beim Raster".
Eine Frage, eine Antwort, eine Stelle, an der sie beantwortet wird.
Wer in Build 314/315 schon einen Stil eingestellt hatte, dessen
Einstellung wird beim ersten Start einmalig übernommen.

**Eckige Kacheln (seit Build 499):** In Liste, Raster und Galerie sind die
Abzeichen jetzt gleich große, eckige Kacheln mit gleichem Grund. Mit eigenem
Hintergrundbild zeigen Kachelwand, Dashboard und Karussell die Gerätefotos
freigestellt, also ohne den Kasten dahinter. Hast du in `sysart` ein eigenes
Abzeichen abgelegt, bleibt genau das zu sehen. Die runden Abzeichen kommen mit
der leeren Datei `/media/fat/frontend/abzeichen_rund` und einem Neustart zurück. Eine neue
Kachel aus einem Abzeichen macht `PC-Tools/sysart_quadrat.py` am PC.

**Die Gerätefotos:** die drei neuen Ansichten zeigen als
Kategoriebild zuerst ein Foto aus `/media/fat/frontend/sysart_foto`
und erst dann das Abzeichen aus `sysart`. Mitgeliefert werden 20
Fotos (NES, SNES, Super Game Boy, Game Boy, GBC, GBA, N64, Virtual
Boy, Mega Drive, Mega CD, 32X, Master System, PlayStation, Saturn,
TurboGrafx-16, Neo Geo, Atari 2600, Arcade, Computer, externes
Laufwerk, seit Build 353 auch das Famicom Disk System, seit Build 496
der Nintendo DS). Seit Build 355
haben auch die Sonderkategorien ein Bild im selben Look – Weiterspielen
(Modul mit Play-Knopf), Zuletzt gespielt (Spielhüllen mit Uhr), Custom
Cores (FPGA-Chip), Sammlungen (Regal mit Spielboxen), Testarchiv
(Heftstapel mit Wertung), Zeitmaschine (Taschenuhr vor dem Wirbel),
Zufalls-Zock (Würfel) und System (Zahnräder); gezeichnet mit
`PC-Tools/sysart_foto_eigene.py`. Kategorien ohne Foto — Favoriten, Game Gear
… — behalten ihr Abzeichen, und Liste, Raster und Galerie bleiben
ganz bei den Abzeichen. Eigene Fotos legt
`PC-Tools/sysart_foto_convert.py` im richtigen Format ab; siehe
`docs/LOGOS_NACHLIEFERN.md`.

**Umgeschaltet wird auf zwei Wegen:**

- **Menü** unter *System -> Listen & Hauptseite* -> "Ansicht Spieleliste"
  bzw. "Ansicht Hauptseite". Das setzt die **Vorgabe** - sie gilt
  überall und beim nächsten Start.
- **F10** (am Pad **Select+Y**) schaltet das gerade Sichtbare um. Auf
  der **Hauptseite** bleibt die Wahl seit Build 496 auch nach einem
  Neustart. In der **Spieleliste** gilt sie nur für die offene
  Kategorie und nur bis zum Beenden: wer im Raster stöbern und bei SNES
  trotzdem die Liste haben will, kann das.

**Die Richtungstasten folgen der Anordnung, nicht der Gewohnheit:**

| Ansicht | hoch / runter | links / rechts |
|---|---|---|
| Liste | ein Eintrag | eine Seite |
| Raster | eine ganze **Reihe** | ein Nachbar |
| Galerie | eine **Seite** | ein Nachbar |
| Kachelwand *(Hauptseite)* | eine ganze **Reihe** | ein Nachbar |
| Dashboard *(Hauptseite)* | ein Eintrag | eine Seite |
| Karussell *(Hauptseite)* | eine **Seite** | ein Nachbar |

In der Galerie und im Karussell liegen die Nachbarn waagerecht
nebeneinander - also geht man mit links/rechts einen weiter.
Hoch/runter sind dort nicht tot: sie blättern eine Seite weiter, also
genau das, was in der Liste links/rechts tun. Die Kachelwand ist eine
Fläche wie das Raster, das Dashboard eine Liste wie die Liste.

**Am Rand der Liste** (seit Build 463): Ein Schritt um einen Eintrag läuft
herum, vom letzten geht es zum ersten und umgekehrt. Eine ganze Seite hält
dagegen am ersten und letzten Eintrag an. Im Raster und in der Kachelwand
bleiben hoch/runter in der ersten und letzten Reihe stehen, in derselben
Spalte.

**Raster: die nächste Seite wird vorbereitet** (seit Build 464). In den
Pausen zwischen zwei Schritten malt Dragend die nächste Seite schon in den
Arbeitsspeicher, aber nur mit Covern, die dort liegen. Eine Taste geht immer
vor. Falls das bei dir stört, schaltet diese leere Datei es ab:
`touch /media/fat/frontend/raster_vorbau_aus`

**Auch Ebenen aus lauter Ordnern** eines Systems folgen seit Build 444
der eingestellten Ansicht – jeder Ordner hat jetzt ein Bild mit seinem
Namen. In der Listenansicht steht dort weiter nur die Liste, ohne Bild
daneben. Skripte und das Systemmenü bleiben immer Liste.

> **Tipp:** Nach dem Umschalten lohnt sich *System -> Cover & Spieldaten ->
> "Miniaturen vorbereiten"* - die Bilder werden je Ansicht in einer
> anderen Größe gebraucht. Der Menüpunkt rechnet Liste, Raster und
> Galerie mit vor (den Coverflow dann, wenn er als Ansicht eingestellt
> ist oder seit dem Start benutzt wurde), du musst ihn also nur einmal laufen lassen (aber einmal je
> Bildmodus: CRT und HDMI haben eigene Größen).
>
> **Wie lange das dauert, und wovon es abhängt.** Gerechnet werden drei
> Kastengrößen je Cover, und der Preis hängt an der Größe der
> *Quelldatei*, nicht an der der Kachel. Grobe Richtwerte auf dem
> MiSTer, beide Kerne: rund eine halbe bis eine Sekunde je Cover. Bei
> 5000 Covern ist das etwa eine Stunde, bei 30 000 entsprechend mehr.
> Der Durchlauf lässt sich jederzeit mit einer Taste abbrechen und
> verliert dabei nichts — beim nächsten Mal macht er dort weiter, wo er
> aufgehört hat.
>
> **Platz auf der Karte:** rechne mit etwa 0,3–0,8 MB je Cover. Wird es
> zu viel, leert *System -> Cover & Spieldaten -> Erweitert -> "Miniaturen leeren"* alles
> wieder; verloren geht dabei nur Rechenzeit.

---

## 8r-2. Das Kontextmenü (Build 256)

**X am Pad, F1 auf der Tastatur** zeigt, was an dieser Stelle gerade geht.
**Seit Build 499 als Kacheln:** oben das Spiel mit Cover, Jahr, Spielzeit und
Erfolgen, darunter je Punkt eine Kachel. Das Steuerkreuz wählt, OK startet, und
unten steht der ganze Satz zur markierten Kachel. Ein goldener Punkt heißt: ist
schon an, etwa bei Favorit. Wer die Liste von früher lieber mag, legt die leere
Datei `/media/fat/frontend/menue_liste` an, sie gilt auch für die Erfolge.

Das gibt es dort:

- **Spiel-Infos** — der Steckbrief (siehe unten)
- Anleitung zum Spiel (wenn es eine gibt)
- **Erfolge (RetroAchievements)** (seit Build 494, wenn es zu dem Spiel
  welche gibt – siehe Abschnitt 8k)
- **Version wählen… (n)** (wenn das Spiel in mehreren Fassungen
  vorliegt, seit Build 360 – siehe unten)
- **Core-Fassung für dieses Spiel…** (wenn es mehr als eine gibt)
- **Gemerkte Stelle löschen…** (seit Build 470, nur wenn es eine gibt –
  siehe unten)
- **Eigene Einstellungen…** (seit Build 469 – siehe unten)
- Als Favorit merken / Favorit entfernen
- Als durchgespielt merken
- **Arcade-Spiel prüfen** (nur bei Arcade-Spielen, seit Build 359 –
  siehe Abschnitt 8k)
- Diesen Eintrag ausblenden
- Suchen, Filter, zu Buchstabe springen
- Ansicht wechseln
- Zufälliges Spiel, zufälliger Favorit
- **Ähnliche Spiele** (seit Build 412, nur bei einem Spiel mit Genre
  oder Entwickler – siehe unten)
- **Was macht das?** (im Systemmenü, seit Build 369 – ganz oben): zeigt
  zum markierten Punkt die Erklärung aus `docs/Dragend_System_erklaert.pdf`
  mit Vorgabe und Hinweisen; auf einem Gruppenordner (etwa *Aussehen*)
  die Einleitung der Gruppe. Steht Dragend auf Englisch, erscheinen die
  Texte seit Build 462 auf Englisch.

**Sofort weiterspielen (Build 470).** Dragend merkt sich beim Verlassen die
Stelle, an der du aufhörst, und das letzte Bild dazu. Einschalten musst du
nichts.

1. Spiel über Dragend starten und spielen.
2. Mit der **Pad-Kombination** oder **Esc** zurück zu Dragend. Das Merken
   dauert je nach System eine halbe bis zwei Sekunden, das Spiel läuft dabei
   kurz weiter.
3. Beim nächsten Start fragt Dragend: **Weiterspielen** oder **Neu starten**.

- **Weiterspielen auf der Hauptseite** zeigt alle Spiele mit gemerkter Stelle
  (höchstens zwölf, das neueste zuerst) mit ihrem letzten Bild.
- **Es geht bei** NES, SNES, PlayStation, Game Boy, Game Boy Color, Game Boy
  Advance, Master System und seit Build 497 Nintendo DS. **Nicht** bei Mega Drive, PC Engine, N64, Super
  Game Boy, Virtual Boy, Arcade, Computern und Netplay-Cores.
- **Nicht gemerkt wird**, wenn du über F12 ins MiSTer-Menü gehst oder einfach
  ausschaltest.
- **Savestate-Platz 4.** Dort liegt die Stelle. Hast du auf Platz 4 selbst
  einen Savestate, fasst Dragend ihn nicht an und merkt sich für dieses Spiel
  nichts. Die Plätze 1 bis 3 benutzt Dragend nie.
- **„Stelle nicht gemerkt – das Bild war leer“:** Viele Spiele starten bei
  L+R+Select+Start selbst neu oder brechen einen Vorspann ab. Ist das Bild in
  dem Moment leer, merkt sich Dragend nichts und behält die alte Stelle.
  Abhilfe: *System → Eingabe & Sprache → Ausstieg am Pad* auf **L+R+L2+R2**
  stellen.
- **Neu gestartet und nach weniger als einer Minute wieder weg:** Die alte
  Stelle bleibt.
- **Dein normaler Spielstand ist neuer?** Dann warnt Dragend, bevor du an
  einer älteren Stelle weitermachst.
- **RetroAchievements:** Im Hardcore-Modus lässt der RA-Core keine Savestates
  laden. Zur Wahl steht dann **Weiterspielen ohne Erfolge** mit dem normalen
  Core, voreingestellt ist *Neu starten*. Der RA-Core des Master Systems
  schreibt gar keine Savestates, dort merkt sich Dragend nichts.
- **Löschen:** Kontextmenü (X oder F1) → *Gemerkte Stelle löschen…*. Deine
  Spielstände bleiben.
- **Abschalten:** *System → Spiele & Cores → Erweitert → Stelle im Spiel
  merken*. Gemerkte Stellen bleiben dabei liegen.

Die Stelle selbst liegt in `/media/fat/savestates/<Core>/`, das Bild und die
Liste in `/media/fat/frontend/stellen/`.

**Eigene Tasten und Einstellungen für ein Spiel (Build 469).** MiSTer merkt
sich Tasten, Filter und Optionen je Core. Wer etwa in einem Spiel springen und
schießen tauschen will, ändert das sonst für alle Spiele des Cores. So geht es
nur für eines:

1. Spiel markieren, Kontextmenü, **Eigene Einstellungen…**, *Einschalten*.
2. Spiel starten und mit **F12** oder der OSD-Taste das MiSTer-Menü öffnen.
3. Optionen ändern und unter *System* mit **Save settings** speichern. Tasten
   legst du mit *Define … buttons* fest, Filter unter *Video processing*,
   beides speichert MiSTer von selbst.

- **Vorlage** sind die Einstellungen, die der Core beim ersten Start gerade
  hat. Dragend kopiert sie und ändert an denen des Cores nichts.
- **Tasten beginnen mit der Grundbelegung.** Die Tastendateien gehören MiSTer,
  Dragend schreibt sie nie. Hast du für den Core eine eigene Belegung, legst
  du sie für dieses Spiel einmal neu fest.
- **Spielstände, Savestates, Cheats und RetroAchievements** bleiben dieselben.
  Standard- und RA-Core haben auch hier getrennte Einstellungen.
- Es gilt nur, wenn du das Spiel **über Dragend** startest, nicht aus dem
  MiSTer-Menü.
- **Umziehen** von der Karte auf USB oder ins Netz schadet nicht, solange der
  Ordner unter `games/` gleich bleibt. Mehrere Discs zählen als ein Spiel.
- **Ausschalten** geht an derselben Stelle oder unter *System → Spiele & Cores
  → Erweitert → Spiele mit eigenen Einstellungen*. Gelöscht wird nichts: Wer
  wieder einschaltet, findet alles vor.
- **Nicht möglich** bei Arcade (dort trennt MiSTer die Spiele schon selbst),
  Amiga, Atari ST, DOS, C64-Bändern (`.t64`) und dem Netplay-Core.

Gemerkt wird die Auswahl in `/media/fat/frontend/eigene_einstellungen.json`,
sie kommt mit in die Sicherung. Die Einstellungen selbst liegen in
`/media/fat/config/`, zum Beispiel `SNES_SuperMarioWorldUSA_889c.CFG`.

**Ähnliche Spiele (Build 412).** Ohne Netz, aus denselben Spieldaten wie
der Filter: Dragend sucht im selben System bis zu **20** Spiele, die dem
markierten ähneln, und öffnet sie als eigene Liste **„Ähnlich wie
<Spiel>“** – mit Cover, Steckbrief und Start wie in jeder Liste.
**B führt zurück** genau zu dem Spiel, von dem du kamst; die Liste
verschwindet dabei wieder (eine neue Suche ersetzt sie). Gezählt wird so:

| Gemeinsam | Punkte |
|---|---|
| dieselbe Gattung (z. B. *Platform*) | 3, dasselbe volle Genre +1 |
| derselbe Entwickler | 2 |
| höchstens 2 Jahre auseinander | 2 (höchstens 5 Jahre: 1) |
| beide für mehrere Spieler | 0,5 |

Gezeigt wird ab 3 Punkten, das ähnlichste zuerst; bei Gleichstand zuerst,
was du selbst gut bewertet hast. Andere Fassungen des Spiels zählen nicht
als „ähnlich“, und von einem Treffer in mehreren Regionen steht nur eine
Fassung da.

**Version wählen (Build 360).** Liegt ein Spiel in mehreren Fassungen
auf der Karte – „Soul Blade (USA)" und „Soul Blade (Europe)", eine
„(Rev 1)", eine übersetzte –, steht es **einmal** in der Liste. Vorn
steht die zuletzt gewählte Fassung, sonst eine, die Favorit ist, sonst
nach Region (USA, World, Europe, Japan, Germany – dieselbe Reihenfolge
wie beim Cover-Download). **Version wählen** zeigt alle Fassungen mit
vollem Namen (die jetzige mit `*`); die gewählte **startet sofort** und
steht beim nächsten Mal vorn (gemerkt in
`/media/fat/frontend/versionen.json`). Zusammen gehören Einträge mit
demselben Namen ohne Klammerzusätze **im selben System**. Eigene
Einträge bleiben: **Hacks und Randomizer** (andere Spiele, keine
Fassungen) und die einzelnen **Discs** (die bündelt „Mehrteilige Spiele
bündeln"). Eingelesen wird weiter jede Fassung – Zufalls-Zock,
Spielzeit und Favoriten sehen alle. Wer jede Fassung einzeln sehen
will: System → **Ein Eintrag je Titel: AUS** – wirkt sofort. Im
Steckbrief steht, wie viele Fassungen es gibt.

**Arcade: eine Zeile je Spiel, die Version beim Start (seit Build 379).**
Dasselbe gilt jetzt für Arcade-Spiele (`.mra`): „Street Fighter II
(World 910522)" und „(USA 910522)" sind **eine** Zeile. Auf der obersten
Ebene der Arcade-Kategorie kommen die Fassungen aus
`_Arcade/_alternatives/` (alle Unterordner) dazu – der Ordner
`_alternatives` bleibt sichtbar, zeigt darin aber ebenfalls je Spiel eine
Zeile. Vorn steht die gemerkte Fassung, sonst die Hauptfassung ohne
Klammer, dann World, USA, Europe, Japan. **Die Zahl auf der Hauptseite
zählt seit Build 381 Titel statt Dateien** – für Arcade, C64 und jede
andere System-Kategorie, über alle Ordner (`_alternatives`, `_Organized`,
Buchstabenordner): jeder Titel einmal. Gezählt wird im Hintergrund; in
den ersten Sekunden nach dem Start steht noch die alte Zahl da. Seit Build
385 werden die Titelzahlen je Kategorie gemerkt (Name, System, Zahl der
Dateien; `/media/fat/frontend/titelzahl.json`): nach einem Spiel und nach
einem Neustart stehen sie sofort da, neu gezählt wird nur eine Kategorie,
in der sich die Dateizahl geändert hat. **Beim Start fragt das Frontend,
welche Version** – die jetzige ist vorgewählt (mit `*`), A startet sie
sofort, eine andere wird gemerkt, B startet nichts. Hat das Spiel nur eine
Fassung, wird nicht gefragt; nach *Version wählen* im Kontextmenü auch
nicht ein zweites Mal. Ein Hack bleibt eine eigene Zeile, ein `.rbf`
ebenfalls. Der Schalter *Ein Eintrag je Titel* gilt auch hier.

**Spiel-Infos — der Steckbrief (Build 311).** Eine eigene Seite zu
jedem Spiel: links das Cover groß, rechts Titel, System, Jahr, Genre
und Spielerzahl in der Systemfarbe, darunter die Beschreibung. Unten
Entwickler, Spielzeit, Starts, das System, **die Core-Fassung, die
dieses Spiel startet**, der Dateiname und die Markierungen (Favorit,
durchgespielt, Anleitung vorhanden). Eine beliebige Taste geht zurück.

Alles davon war schon da und stand nur nie zusammen auf einer Seite:
die Spieldaten kommen aus derselben Quelle wie der Filter, die
Beschreibung aus derselben wie in der Galerie. **Was es zu einem Spiel
nicht gibt, bekommt auch keine Zeile** — „Entwickler: unbekannt" ist
schlechter als gar nichts. Die Seite lädt nichts nach und ändert
nichts.

**Core-Fassung für dieses Spiel (Build 310).** Liegen mehrere Fassungen
eines Cores auf der Karte — beim NeXT-Core sind es vier, mit Namen wie
`scsi_dma_csr_fix` —, startest du hier **ein einzelnes Spiel** mit
einer anderen Fassung, ohne das ganze System umzustellen. Die erste
Zeile ist immer *automatisch* und nennt, was dann gelten würde; ein
`*` zeigt, was gerade gilt. Gemerkt wird am Dateipfad des Spiels, nicht
am Namen. Räumt `update_all` die gewählte Fassung weg, startet das
Spiel wieder mit der Systemwahl — die Wahl bleibt aber gemerkt und gilt
wieder, sobald die Datei zurück ist. Der Punkt erscheint nur, wenn es
wirklich etwas zu wählen gibt.

**Warum es das gibt:** das Frontend kann all das längst — nur verteilt
über F6, F7, F8, F10, F11, Tab und vier Select-Kombinationen. Wer ein
Pad in der Hand hat und keine Anleitung gelesen hat, findet davon fast
nichts. Das Menü ist keine neue Fähigkeit, nur eine Liste.

**Warum gerade X und F1:** beide tun im Spiel schon dasselbe —
*zurück ins Frontend*. **Im Frontend** waren beide bisher ohne
Funktion. Die Regel ist damit auf Pad und Tastatur dieselbe und in
einem Satz zu merken: **im Spiel zurück ins Frontend, im Frontend das
Menü.** An deinem Rückweg aus einem laufenden Spiel ändert sich
nichts.

Der Inhalt richtet sich danach, was markiert ist: bei einem Ordner
steht kein „Als Favorit merken" da, auf der Hauptseite kein Filter.

**Zu Buchstabe springen** zeigt nur die Buchstaben, die in dieser
Liste wirklich vorkommen — alles andere (Zahlen, Klammern) steht unter
„#". Auf der Tastatur brauchst du das nicht, dort drückst du den
Buchstaben einfach; der Eintrag ist für das Pad da.

## 8r-3. Vier Kleinigkeiten an der Liste (Build 256)

Alle vier stehen im Systemmenü unter *Listen & Hauptseite*; der Bildrand steht
unter *Bild & Röhre*.

**Scrolltempo** — 0,5x bis 4x. Der Wert ist ein **Faktor**,
keine feste Schrittzahl: das Frontend misst seit Build 93 selbst, wie
lange ein Bildaufbau dauert, und richtet die Wiederholrate danach.
Langsamer geht deshalb immer. **Schneller geht nur bis zu dem, was
dein Gerät wirklich zeichnen kann** — und das ist Absicht. Fordert man
mehr Wiederholungen an, als das Bild hergibt, wird die Liste nicht
schneller; der Überschuss staut sich und sie läuft nach dem Loslassen
weiter. Genau das war der Fehler, den Build 93 behoben hat.

**3x und 4x (seit Build 337).** Auf 2x fragt das Frontend meist schon
so oft, wie dein Gerät zeichnen kann — mehr Wiederholungen gibt es
nicht. Die beiden neuen Stufen machen es deshalb über die **Weite**
schneller: hältst du hoch/runter, springt ein Schritt nach dem kurzen
Anlauf mehrere Zeilen (bis zu vier), gezeichnet wird trotzdem nur ein
Bild. Der erste Druck und der Anlauf bleiben eine Zeile, links/rechts
und Seitensprünge springen nie, und am Listenende hält der Sprung auf
dem letzten Eintrag an, bevor es wie gewohnt herumgeht.

**Die Einstellung wirkt seit Build 302 wirklich (vorher nicht immer).**
Unter der Messung lag eine starre Untergrenze von 40 ms, und die hat
jede Stufe über 1,0 überall dort aufgehoben, wo ein Schritt **billiger
als 40 ms** ist. Auf einem gemessenen Gerät war das in drei von sechs
Ansichten der Fall: ein Rasterschritt kostet dort 20 ms, gefragt wurde
trotzdem nur alle 40 — **25 Schritte je Sekunde, wo 43 lieferbar
waren**. Je schneller das Zeichnen über die Builds wurde, desto mehr
verschwand hinter dieser Grenze. Jetzt ist die gemessene Zeit die
Untergrenze, nicht ein Vorsichtswert daneben; auf demselben Gerät sind
das im Raster **+71 % Schritte je Sekunde** bei Stufe 2x. Nach unten
begrenzt nur noch die Bildrate: mehr als ein Schritt je ausgegebenem
Bild wäre ohnehin nicht zu sehen.

**Bei 1x ändert sich dadurch nichts.** Wer nichts einstellt, merkt
nichts — die Änderung gilt nur für die Stufen 1,5x und 2x, also für
den Fall, dass du ausdrücklich schneller gestellt hast.

**Links/rechts in der Liste bleibt bei 250 ms, auch bei 2x.** Dort
springt eine ganze Seite, und die Grenze ist nicht das Gerät, sondern
du: wer mehr als vier Seiten je Sekunde weiterspringt, kann nicht mehr
lesen, wo er gelandet ist. Schnellere Hardware ändert daran nichts.

**Schnelles Tippen wird seit Build 307 zusammengefasst.** Drückst du
zehnmal kurz hintereinander hoch, kommen diese zehn Drücker schneller
an, als eine Zeile gezeichnet werden kann (gemessen rund 47 ms je
Schritt). Bisher wurden sie danach **einzeln** abgearbeitet — die Liste
wanderte noch eine halbe Sekunde von selbst weiter, und drücktest du in
der Zeit die andere Richtung, lag die *dahinter*. Jetzt springt das
Frontend die zehn Einträge in **einem** Schritt. Du landest genau dort,
wo du vorher auch gelandet wärst — nur sofort, und die andere Richtung
ist unmittelbar dran.

**Verschluckt wird dabei nichts.** Liegt hinter den gleichen Schritten
etwas anderes — die andere Richtung, ein OK, ein Zurück —, kommt das als
Nächstes dran, noch vor jeder Wiederholung. Und zwei OKs hintereinander
bleiben **zwei** Entscheidungen; zusammengefasst werden nur die vier
Richtungen.

**Die Galerie spart seit Build 305 die Cover-Fläche aus.** Hinter
jedem Cover liegt eine Karte mit Schatten, und die wurde bisher ganz
gefüllt — auch dort, wo das Cover sie im nächsten Atemzug wieder
überdeckt. Das war kein Versehen in der Rechnung, sondern eine
Reihenfolge: die Karte wurde gezeichnet, *bevor* feststand, wo das
Cover hinkommt. Für die große Boxart-Spalte war das schon seit
Build 234 getauscht, in der Galerie nicht — und weil die Ersparnis
dort nie griff, ist auch nie aufgefallen, dass sie fehlt. Gemessen
sind das **0,5 MB weniger je Karte**, auf einem gemessenen Gerät rund
1,3 ms je Schritt. Das Bild ist dabei bitgenau dasselbe; nachgewiesen
wird das nicht durch Nachdenken, sondern durch einen Vergleich über
8.294.400 Bildpunkte.

**Und der Takt ist ruhiger geworden (Build 302).** Maßgeblich war
bisher ein gleitender Mittelwert. Ein Mittelwert ist für diese Frage
die falsche Größe: gesucht ist nicht der Durchschnitt, sondern die
Frist, in der ein Schritt *fast immer* fertig ist — ein Durchschnitt
ist per Definition in der Hälfte der Fälle zu knapp. Schlimmer noch
zog ein **einzelner** teurer Schritt den Mittelwert um die halbe
Strecke mit: gemessen verdoppelte das den Abfrageabstand (23 → 46 ms)
und brauchte 30 billige Schritte zurück. Genau das fühlt sich
ungleichmäßig an. Jetzt zählt der **zweitgrößte der letzten acht
Messungen**: ein einzelner Ausreißer bewegt gar nichts mehr, zwei
schon, und eine echte, anhaltende Verlangsamung ist nach **zwei**
Schritten erfasst — schneller als vorher.

**Gemessen wird je Richtung getrennt (seit Build 297).** Hoch und
runter kosten systematisch unterschiedlich viel: nach oben geht es in
Zeilen, die du gerade gesehen hast (Cover liegen im Speicher), nach
unten in neues Gebiet (Cover müssen erst gerechnet werden). Gemessen
auf dem Gerät: rund 69 ms gegen 284 ms — Faktor 4. Bis Build 296
teilten sich beide Richtungen **einen** Messwert; wer schnell hoch und
dann schnell runter gescrollt hat, forderte unten viermal mehr an, als
lieferbar war — die Eingabe hakte und zog nach. Jetzt hat jede
Richtung ihren eigenen Wert.

Dazu merkt das Frontend eine **Verlangsamung schneller** als eine
Beschleunigung: wird ein Schritt teurer, zählt der neue Wert
vierfach stärker. Der Grund ist einfach — zu langsam zu fragen fällt
kaum auf, man drückt eben noch einmal; zu schnell zu fragen ist der
Stau von oben. Ein einzelner Ausrutscher nagelt den Takt trotzdem
nicht fest: er bewegt ihn um die halbe Strecke, und die nächsten
Schritte holen ihn zurück.

**Ordner: zuerst oder hinter den Spielen.** Vorgabe ist „zuerst", wie
bisher. Wer in einem System hauptsächlich Spiele hat, scrollt sonst
jedesmal an den Ordnern vorbei.

**Favoriten zuerst** sammelt die Favoriten eines Ordners an dessen
Anfang. Vorgabe aus — wer seine Liste alphabetisch kennt, soll sie
nicht umsortiert vorfinden.

**Spielzahl am Ordner** — „Hacks [412]", durch alle Unterordner
durchgezählt. Vorgabe an. Sie beantwortet „lohnt es sich, da
reinzugehen?", ohne dass du hineingehen musst. Nur in der
Listenansicht: im Raster und in der Galerie steht nur *ein* Name unter
dem Bild, dort wäre es keine Übersicht.

## 8r-4. Einträge ausblenden (Build 256)

Im Kontextmenü: **Diesen Eintrag ausblenden**. Geht für einzelne
Spiele und für ganze Ordner; auf der Hauptseite blendet derselbe
Eintrag die ganze Kategorie aus (und schreibt dafür in dieselbe
Einstellung wie *Kategorien sortieren und ausblenden* — nicht in eine zweite).

**Auf der Karte wird nichts angefasst.** Ausblenden ist eine
Anzeigesache, kein Löschen. Es entsteht genau eine Datei,
`/media/fat/frontend/versteckt.json`; wer sie löscht, hat alles
wieder.

Die Übersicht steht im Systemmenü unter *Ausgeblendete Einträge* —
dort siehst du, was weg ist, kannst einzelne zurückholen oder alles
auf einmal. Ohne diesen Bildschirm wäre das Ausblenden eine Falle: wer
den falschen Eintrag erwischt, müsste sonst wissen, dass es die Datei
gibt.

## 8r-5. Die Tastenlegende (Build 257)

Unten in der Mitte steht (bis Build 496 rechts, neben Netzwerksymbol und
Uhr):

```
A:Öffnen  B:Zurück  X:Menü  Y:Musik
```

**Seit Build 488 auch in den Listen**, in jeder Ansicht und im
Systemmenü, seit Build 497 ebenfalls in der Mitte:

```
L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik      12/300
```

Bei A steht, was gleich passiert: *Starten* bei einem Spiel, *Öffnen* bei
einem Ordner, *Wählen* bei einer Einstellung. L2 steht nur dort, wo es
einen Favoriten setzen kann. Links in derselben Zeile läuft der Songtitel.
Er behält neben der Legende mindestens 16 Zeichen und läuft durch. Ist in
der Mitte kein Platz, steht die Legende rechts neben der Zahl. Wird es auch
dort eng, fällt erst „Y:Musik“ weg, dann „L2:Favorit“.

**Y statt L2 für den Favoriten** (seit Build 489): Der Schalter *Y-Taste in
Listen* unter *Eingabe & Sprache* tauscht die beiden in den Listen. Y setzt
dann den Favoriten, L2 wechselt den Musiktitel, und die Legende zeigt es.
Auf der Hauptseite bleibt Y bei der Musik. Select + Y (Ansicht),
Select + L2 (Filter) und die Tastatur ändern sich nicht.

**Nur auf HDMI.** Auf einer Röhre ist die Zeile 320 Punkte breit,
davon gehen Uhr und Symbol ab — was bliebe, reicht für „A:Öf". Geprüft
wird dabei nicht die Betriebsart, sondern der tatsächlich freie Platz:
wird es eng, verschwindet sie von allein.

**Sie weicht einer Meldung.** Erscheint unten eine Statusmeldung,
verschwindet die Legende, solange die Meldung steht — und kommt danach
von allein zurück.

Abschalten im Systemmenü unter *Listen & Hauptseite → Tastenlegende*.
Vorgabe an: sie ist für die da, die noch nicht wissen, welche Taste
was tut.

## 8r-6. Die Weihnachts-Deko (Build 342)

Vom **1. Dezember bis zum 6. Januar** schmückt sich das Frontend von
selbst:

- **Fallender Schnee** auf der Hauptseite und in den Listen, mit 30
  Bildern je Sekunde und in gleichmäßigen Schritten (seit Build 371).
  **Solange du blätterst, fällt kein Schnee** (seit Build 406): mit dem
  ersten Tastendruck ist er weg, und erst nach etwa **einer Sekunde
  Ruhe** setzt er wieder ein – an denselben Stellen, an denen er war.
  So kostet er beim Blättern keine Zeit (am Gerät gemessen machte
  liegender Schnee jeden Tastendruck rund 19 ms langsamer). In Fenstern
  fällt keiner; im Attract-Modus schneit es seit Build 372 auch. Auf HDMI
  runde Flocken in drei Tiefen, auf der Röhre bewusst Pixel-Schnee mit
  weniger Flocken. Seit Build 374 zeichnet libdragend den Schnee (ein
  Schneebild kostete am Gerät vorher 34 ms – den ganzen Takt), und
  kostet ein Bild trotzdem mehr als ein knappes Drittel des Takts, lässt
  das Frontend Flocken weg, statt der Bedienung Zeit zu nehmen. Beim
  Halten einer Taste flackert er nicht mehr (er kam bis Build 373
  zwischen zwei Wiederholungen kurz wieder).
- Eine **warmweiße Lichterkette** im Rand über dem Titel. Wer den
  oberen Rand auf 0 gestellt hat, bekommt keine — sie würde sonst in
  den Titel hängen.
- Eine **Weihnachtsmütze**, die oben links am „M" von „MiSTer" hängt —
  in allen sechs Ansichten der Hauptseite.
- Aus **Zufalls-Zock** wird **Wichtel-Zock**. Ausgeblendet oder
  verschoben bleibt die Kategorie dabei, wo du sie hingestellt hast.

<p align="center">
  <img src="../screenshots/preview_18_weihnachten.png" width="560" alt="Hauptseite mit Weihnachts-Deko">
</p>

Einstellen im Systemmenü unter *Aussehen → Weihnachts-Deko*:
**automatisch (1.12. – 6.1.)** (Vorgabe), **immer an** oder **aus**.
Die Einstellung steht in `/media/fat/frontend/weihnachten`.

**Kostet sie Tempo?** Kaum. Mütze und Lichterkette werden einmal
gerechnet und danach nur noch hingelegt; beim Scrollen auf der
Hauptseite kostet die Mütze nichts Messbares. Der Schnee bewegt nur
die kleinen Rechtecke um die Flocken, nie das ganze Bild, und er
wartet dabei nicht auf den Bildwechsel — eine Taste wird also nicht
später gelesen. Damit er beim Drücken liegen bleibt, räumt das Frontend
ihn vor dem Neuzeichnen nur im Speicher weg und setzt ihn vor der
Ausgabe an derselben Stelle wieder ein — auf dem Bildschirm ist er
nie weg. Der Bench misst grundsätzlich ohne Deko; nur Abschnitt W
schaltet sie für sich ein und misst, was ein Schneebild und ein
Tastendruck mit liegendem Schnee kosten (seit Build 371).

## 8r-7. Der Ladebildschirm (Build 383, neue Bilder seit Build 472)

Bevor ein Spiel startet, läuft gut anderthalb Sekunden eine kleine
Animation mit Klang – im Stil des Systems und mit dem **Cover des Spiels**,
umgerechnet auf dessen Farben:

| System | Bild | Klang |
|---|---|---|
| NES, Master System, Atari und andere mit 8 Bit | Landschaft aus Kacheln, das Modul mit dem Cover fällt in die Konsole | Einschieben, Klack, Einschalt-Plopp |
| SNES, N64, Jaguar, PC Engine, Virtual Boy | das Modul dreht sich über einer Ebene bei Sonnenuntergang heran, der Titel hüpft | wie oben |
| Mega Drive, 32X | blaue Streifen rasen vorbei, das Cover kommt von der Seite | Klang im FM-Stil |
| Handhelds | das Cover rutscht auf das Display, beim Game Boy in vier Grüntönen | eigener Pling |
| CD-Systeme (PlayStation, Saturn, Mega-CD …) | CD-Hülle mit dem Cover, daneben dreht die CD, Anzeige mit Titel und Zeit | CD dreht hoch, der Laser sucht |
| C64 | „LOAD“, bunte Streifen im Rahmen, das Cover baut sich in den 16 Farben auf | Ladermusik im SID-Stil |
| Amstrad CPC | Kassetten-Streifen, das Cover erscheint Zeile für Zeile, erst schwarzweiß, dann farbig | Vorton und Datenkreischen |
| Amiga | farbige Balken und Laufschrift, die Diskette mit dem Cover fährt ins Laufwerk | Klack, Motor, Spur für Spur |
| DOS (ao486) | Eingabezeile, Ladebalken, dann das Cover aus groben Klötzen | Tasten, Festplatte, Akkord einer Soundkarte |
| Arcade (`.mra`) und Neo Geo | Sternenfeld, „MÜNZE EINWERFEN“, „CREDIT 01“, dann das Cover | Münze fällt, Zählwerk, kurze Fanfare |

Ohne Cover steht der Titel des Spiels an dessen Stelle.

<p align="center">
  <img src="../screenshots/preview_21_ladebilder.png" width="860" alt="Die zehn Ladebildschirme, mit einem erfundenen Cover">
</p>

**Jeder Knopf bricht ab** und startet sofort. Game & Watch hat keinen; die
Vorführung zeigt nie einen.

Alles ist selbst gezeichnet und selbst erzeugt – kein Logo und kein Klang
einer echten Konsole. Das Cover kommt aus deiner eigenen Sammlung.

**Einstellung:** *System → Aussehen → Ladebildschirm*: **AN** (Vorgabe) –
Bild und Klang; **NUR BILD** – ohne Klang; **AUS** – startet wie bisher.
Gespeichert in `/media/fat/frontend/ladebild`.

**Die alten Bilder zurück:** eine leere Datei
`/media/fat/frontend/ladebild_alt` anlegen. Laufen die neuen zweimal
hintereinander nicht flüssig, nimmt Dragend bis zum nächsten Start von
selbst die alten.

**Was es kostet:** Beim Blättern und im Spiel nichts, es läuft nichts im
Hintergrund. Der Start dauert so lange wie mit den alten Bildern. Sobald
MiSTer den Core lädt, zeigt es das Bild des Frontends nicht mehr – der
Ladebildschirm muss also vorher fertig sein. Das Log nennt je Start Art,
Dauer und gezeichnete Bilder (`Ladebild: c64 (C64, an) fertig nach 1.71 s,
33 Bilder, …` – 34 sind alle, also 20 je Sekunde).

**Die Klänge** liegen als Quelle in `frontend/sfx_source/lade_*.wav`
(erzeugt mit `tools/ladebild_klaenge.py`); beim Start schreibt das
Frontend daraus die abspielbereiten Dateien in `frontend/sfx/` – mit der
eingestellten Lautstärke. Die Bilder liegen in `frontend/ladeszenen/`
(erzeugt mit `tools/ladeszenen_bauen.py`).

## 8s. ROMs in ZIP-Archiven

Liegen ROMs in ZIP-Archiven, werden sie ganz normal gelistet. Ein
Archiv ist für das Frontend **ein Ordner wie jeder andere**:
Unterordner im Archiv werden zu Unterordnern, die Spiele stehen darin
und starten wie immer.

**Entpackt wird dabei nie etwas**, auch nicht teilweise - gelesen wird
nur das Inhaltsverzeichnis am Ende der Datei. Möglich ist das, weil
MiSTer ein Archiv im Startpfad selbst wie einen Ordner behandelt
(`path="some/other.zip/path/dummy.gg"` steht so in der offiziellen
MiSTer-Dokumentation).

Drei Dinge bewusst so:

- Ein **kaputtes oder halb kopiertes Archiv** wirft den Scan nicht um -
  es fällt still weg, wie eine unlesbare Datei auch.
- Ein **Archiv ohne passende ROMs** taucht gar nicht erst auf. Viele
  Sammlungen legen Handbücher als Archiv daneben; ein leerer Ordner
  dafür wäre nur im Weg.
- **Romsets bleiben Romsets.** Bei Neo Geo zählt nur `.neo` als
  ROM-Endung, bei Arcade nur `.mra` - die Teile in einem
  Romset-Archiv passen auf keine davon, und das Archiv bleibt genau
  das, was es vorher war.

---

## 8s-2. Mehrteilige Spiele (Build 259)

Bei PSX, Sega CD und Saturn besteht manches Spiel aus mehreren Discs.
Liegen sie in einem Ordner, standen sie bisher als drei Zeilen in der
Liste.

**Jetzt ist es eine.** „Final Fantasy VII (Disc 1/2/3)" wird zu
**„Final Fantasy VII"**, und beim Starten fragt das Frontend
**„Welche Disc?"**.

Zusammengefasst wird nur, was wirklich zusammengehört:

- **mindestens zwei Teile** — ein alleinstehendes „Spiel (Disc 1)"
  behält seinen Namen, denn die Beschriftung entscheidet, welches
  Cover gefunden wird;
- **derselbe Ordner** — gleiche Namen in verschiedenen Ablagen sind
  zwei verschiedene Sammlungen;
- **derselbe Restname** — „Spiel (USA) (Disc 1)" und „Spiel (Europe)
  (Disc 1)" sind zwei *Fassungen* und bleiben zwei Einträge.

Die Reihenfolge stimmt auch bei mehr als neun Teilen: **Disc 2 steht
vor Disc 10**.

**Warum keine `.m3u`-Playlisten?** Weil MiSTer sie nicht unterstützt.
Eine MGL verweist immer auf genau eine Datei; im MiSTer-Forum sagt ein
Core-Entwickler selbst, eine m3u-Umsetzung wäre „fairly awkward given
how things work now", und Nutzer berichten, dass m3u-Dateien beim
Laden einer CD gar nicht erst auswählbar sind. Zusammenfassen und beim
Start fragen ist deshalb nicht der zweitbeste Weg, sondern der
einzige.

**Mitten im Spiel die Disc wechseln** kann das Frontend nicht — das
macht der Core über MiSTers eigenes OSD. Ein Tipp aus dem Forum, der
dabei hilft: liegen die Teile im selben Ordner, muss die MegaCD-Core
beim Wechsel das BIOS nicht neu laden.

Abschalten im Systemmenü unter *Listen & Hauptseite → Mehrteilige Spiele
bündeln*.
Die Einstellung steckt im Fingerabdruck der Spieleliste, wirkt also
beim nächsten Einlesen.

## 8s-3. Die Anleitung zum Spiel (Build 263)

Steht in der Spieleliste ein Spiel, zu dem eine Anleitung auf der
Karte liegt, bietet das **Kontextmenü** (X am Pad, F1 auf der Tastatur)
ganz oben **Anleitung anzeigen** an. Der Punkt erscheint **nur dann** —
ein Eintrag, der bei neun von zehn Spielen „keine Anleitung vorhanden"
sagt, wäre schlimmer als keiner.

**Die Musik läuft weiter** (seit Build 354): der Betrachter macht
selbst keinen Ton, also hält das Frontend die Musik nicht mehr an, und
am Ende eines Titels kommt der nächste. Skripte bekommen die
Soundkarte weiterhin für sich – sie könnten selbst Ton machen.

**Wir bringen keinen eigenen Betrachter mit.** Angezeigt wird mit dem
Programm, das MiSTers eigene Help-Funktion benutzt:

```
/media/fat/linux/pdfviewer   (PDF, ein jfbview)
/media/fat/linux/glow        (Markdown und Text)
```

Beide kommen mit `update_all` (Filter „linux"). Fehlt der Betrachter,
erscheint der Punkt gar nicht erst.

**Am besten über Update All** (Build 375): unter *Settings → Extra
Content* die Anleitungen (Manuals) auswählen – dann liegen sie genau
dort, wo das Frontend sucht, mit Namen, die zu den Spielen passen.
Siehe auch „Empfohlen: Boxarts, Screenshots und Anleitungen über Update
All" in Abschnitt 6.

**Wo die Dateien liegen:** `/media/fat/docs/<Core>/…`, gern in einem
Unterordner, so wie die MiSTer-Sammlungen es machen:

```
/media/fat/docs/SMS/SMS Manuals/Ace of Aces.pdf
```

Gesucht wird im Core-Ordner und bis zu drei Ebenen darunter; der
**Artwork-Ordner wird dabei ausgelassen** (dort liegen tausende Bilder
und keine Anleitung). Der Name muss nicht genau stimmen — „Ace of
Aces.pdf" wird auch zu „Ace of Aces (Europe).sms" gefunden, mit
demselben unscharfen Vergleich wie bei den Covern.

**Geschrieben wird in `/media/fat/docs` nichts.** Der Ordner gehört uns
nicht.

**Beim Lesen gibt das Frontend den Bildschirm ab** und holt ihn danach
zurück — derselbe Weg wie bei einem Skript.

**Die Tasten im Betrachter (Build 268):**

| Pad | Tastatur | Wirkung |
|---|---|---|
| **L / R** oder links/rechts | Bild auf / Bild ab | eine Seite |
| hoch / runter | ↑ / ↓ | innerhalb der Seite scrollen |
| **A** | Enter | eine Seite vor |
| Tab-Knopf (Filter) | Tab | Inhaltsverzeichnis |
| **B** | Esc oder `q` | schließen |

Das Pad wird dabei **vom Frontend selbst** gelesen und in diese Tasten
übersetzt — seit Build 269 mit **4 ms** Haltedauer statt 50, also 92 ms
schneller je Seite (vorher war das Blättern am Pad fühlbar träger als
an der Tastatur, und genau daran lag es). Vorher hing es an MiSTers eigener Pad-Übersetzung, und die
sprang nicht immer an — ein Nutzer konnte erst blättern, nachdem er
einmal die Leertaste gedrückt hatte. Die Tastatur bleibt frei und wirkt
wie immer direkt.

**Reagiert der Betrachter nicht mehr, kommst du trotzdem heraus:** **B**
schickt ihm Escape, und wenn er darauf nicht reagiert, beendet ihn das
Frontend nach drei Sekunden selbst. Ein zweiter Druck macht es sofort.

**Zwei Vorsichtsmaßnahmen (Build 267):** der Betrachter bekommt
`--cache_size=1` mit, behält also immer nur **eine** Seite im Speicher
— auf einem Gerät mit 1 GB und eingescannten Anleitungen ist das der
Unterschied zwischen „blättert" und „bleibt stehen". Und das Frontend
wartet höchstens **15 Minuten** auf ihn; danach wird der Betrachter
beendet und die Seite neu aufgebaut, damit aus einem hängenden fremden
Programm nie ein hängendes Frontend wird. Danach wird die Textkonsole
**in jedem Fall** einmal gewischt und die Seite neu aufgebaut (Build
264): ein Konsolenprogramm hat mit Sicherheit dort hineingeschrieben,
und der Login-Gruß landet nicht zwingend oben, wo die übliche Prüfung
hinsieht.

**Und während gelesen wird, schweigt die Textkonsole (Build 266).** Der
Login-Gruß kam bei einem Nutzer *mitten im Lesen* über das PDF — dagegen
hilft kein Nachwischen, man würde das PDF mitwischen. Die Konsole wird
deshalb für die Dauer in den **Grafikmodus** geschaltet (dieselbe
Mechanik, die X11 benutzt): der Kernel malt dann keinen Text mehr in
den Bildspeicher. Danach geht es zurück in den Textmodus, auch wenn der
Betrachter abstürzt. Wer das nicht will, legt
`/media/fat/frontend/anleitung_textmodus` an.

**Und die Anleitung bekommt eine eigene Konsole (Build 268).** Auf
`tty1` sitzt ein Login-Prozess. Build 266 hat ihn unsichtbar gemacht,
aber nicht stumm: er **liest weiter von derselben Konsole wie der
Betrachter**. Zwei Leser teilen sich die Tastendrücke — bei einem
Nutzer kamen nach ein paar Sekunden keine Tasten mehr beim Betrachter
an (das Bild stand), bei einem anderen erschienen die Pfeiltasten als
`^[[A ^[[B` *auf* dem PDF, weil sie der andere Leser mitgeschrieben
hat. Die Anleitung läuft deshalb auf **`tty3`**, wo kein Login-Prozess
sitzt — dieselbe Lösung, die jeder Fenster-Server benutzt. Zurück geht
es in jedem Fall; klappt der Wechsel nicht, läuft alles wie bisher auf
`tty1`. Wer das nicht will, legt
`/media/fat/frontend/anleitung_tty1` an.

**Falls das Kontextmenü auf deinem Pad nicht aufgeht:** die Taste dafür
heißt intern *Zurück ins Frontend* und lässt sich unter *Eingabe &
Sprache → Tasten belegen* frei vergeben. Pads melden den X-Knopf nicht
alle unter demselben Code.

**Was nicht geht:** die Anleitung über das *laufende* Spiel legen.
Während ein Core läuft, kommt das Bild vom FPGA, und der
Linux-Framebuffer, in den wir zeichnen, ist gar nicht zu sehen. Dafür
bleibt **F12 → Help** der Weg, den MiSTer vorgesehen hat.

## 8t. Spielbeschreibungen (seit Build 139)

In der **Galerie** steht rechts neben dem Cover seit Build 139 eine
kurze Beschreibung des Spiels — auf Deutsch, wenn die Oberfläche auf
Deutsch steht.

Sie kommt aus derselben Artwork-Datenbank wie die Cover: neben
`gameinfo.tsv` liegt dort je Sprache eine `synopsis_<xx>.tsv`. Gelesen
werden **Deutsch und Englisch**; fehlt der deutsche Text zu einem
Spiel, springt der englische ein. Nachgemessen an der SNES-Tabelle:
**1.785 von 1.802** Spielen haben eine Beschreibung.

### Während des Scrollens ruht auch das Schreiben (Build 301)

Dasselbe gilt für den Arbeitsfaden, der Cover-Miniaturen packt und auf
die Karte schreibt: **solange du eine Taste hältst, pausiert er.**

Das war der größte Einzelposten für das *ungleichmäßige* Gefühl beim
Scrollen. Eine Miniatur zu packen und zu schreiben kostet auf dem
Gerät bis zu **709 ms**, und der MiSTer hat zwei Kerne, die sich eine
Speicherbandbreite teilen. Gemessen (Bench-Abschnitt L): ein
Seitwärtsschritt im Raster dauert im Mittel 22,67 ms — im schlechtesten
Fall aber **68,08 ms**. Nicht langsam, sondern unregelmäßig. Genau das
nimmt man als „er rechnet dauernd nach" wahr.

Verloren geht dabei nichts: während des Scrollens werden noch nicht
gerechnete Cover ohnehin übersprungen, der Faden arbeitet also für
**später** — und das kann er auch später tun. Nach dem Loslassen macht
er sofort weiter. Hältst du eine Taste minutenlang, legt er nach drei
Sekunden trotzdem los; ganz aufhalten soll ihn das nicht.

### Beim Scrollen bleibt sie weg (Build 300)

Sobald du dich durch die Galerie bewegst, wird die Beschreibung
**übersprungen** — sie erscheint, sobald du loslässt (nach etwa einer
Sechstelsekunde, demselben Moment, in dem auch nachgeladene Cover
auftauchen).

Das ist kein Sparen am falschen Ende, sondern der größte Einzelposten
des Scrollschritts: die Beschreibung reicht bis weit nach unten, und
deshalb musste die ganze Textspalte bei **jedem** Schritt freigeräumt
werden — rund 650 der 1201 Bildzeilen. Gemessen sind das **1,96 MB
Kopierarbeit je Schritt**, auf dem Gerät etwa 5 ms, plus 3 ms fürs
Zeichnen des Textes selbst.

Dasselbe Verfahren wie bei den Covern seit Build 134: was während der
Bewegung zu teuer ist, kommt danach.

Vorbereiten muss man dafür **nichts**. Es ist Text, kein Bild — kein
Dekodieren, keine Miniatur, kein Zwischenspeicher. Die Tabelle eines
Systems wird beim ersten Hinschauen einmal gelesen und liegt danach im
Arbeitsspeicher.

Drei Dinge bewusst so:

- **Nur in der Galerie.** Die Boxart-Spalte der Liste bestimmt über
  ihre Höhe die Größe der vorberechneten Miniaturen — eine Zeile Text
  mehr würde dort den ganzen Zwischenspeicher ungültig machen.
- **Eine Schriftstufe kleiner.** Sonst wären es bei 1080p zwei bis
  drei Zeilen, also ein angefangener Satz. Passt der Text trotzdem
  nicht vollständig, endet er sichtbar mit `~`.
- **Nicht während des Scrollens von der Karte gelesen.** Dieselbe
  Regel wie bei den Covern: der Text erscheint, sobald du stehen
  bleibst.

Abschalten geht über denselben Schalter wie für das fremde Artwork:
*System → Cover & Spieldaten → „Fremdes Artwork"*.

## 8u. Cover beim Scrollen (seit Build 138)

*System → Listen & Hauptseite → Erweitert → „Cover beim Scrollen"*, Standard **aus**.

In der Listenansicht wird die Cover-Spalte während des Scrollens
ausgelassen und erst gezeichnet, wenn du stehen bleibst — das stammt
aus einer Zeit, in der ein Cover im Zeichenweg bis zu 1,2 Sekunden
kosten konnte. Die Galerie macht es feiner: sie zeichnet immer und
überspringt nur das einzelne, noch nicht fertige Bild.

Eingeschaltet verhält sich die Liste wie die Galerie: ein Cover, das
schon im Speicher liegt, erscheint sofort. Der Schalter wirkt ohne
Neustart — einfach umlegen und eine große Liste durchscrollen.

**Seit Build 320 wird vorausgelesen.** Das Cover der Liste ist groß
(auf 1080p 2,7 MB), und es von der Karte zu holen dauert auf dem
MiSTer knapp eine Zehntelsekunde. Bis Build 319 geschah das bei jedem
Schritt im Zeichenweg — deshalb lief die Liste mit eingeschaltetem
Schalter spürbar langsamer. Jetzt holt der zweite Prozessorkern die
Cover der *nächsten* Einträge in Scrollrichtung, während der erste
zeichnet:

- **Beim Tippen** ist jedes Cover da, wenn der Zeiger ankommt.
- **Bei voll gehaltener Taste** scrollt die Liste schneller, als der
  zweite Kern lesen kann. Dann bleibt die Spalte für einzelne
  Einträge leer; sobald du langsamer wirst oder loslässt, steht das
  Cover da.

Wie das Verhältnis auf deinem Gerät ist, misst `--bench` in
Abschnitt O („ohne Cover x von y").

## 9. Sprache umschalten

System -> "Language: English -> switch to German" (bzw. umgekehrt auf
Deutsch) schaltet alle sichtbaren Texte im Frontend um - Kopf-/
Fußzeilen, System-Menü, Beenden-Dialog, Boxart-Infos, Now-Playing. Der
gewählte Stand bleibt über Neustarts erhalten.

## 10. Eigene Tastenbelegung

System -> "Configure buttons" startet einen Assistenten: er fragt
nacheinander nach Hoch, Runter, Links, Rechts, OK/Start, Zurück,
MiSTer-Menü öffnen - einfach die gewünschte Taste drücken (Tastatur
oder Gamepad, egal welches Gerät). Meldet dein Pad das D-Pad als
Analogachse (die meisten tun das), wird das automatisch erkannt und
übersprungen, da diese Richtung dann schon nativ funktioniert. ESC
bricht jederzeit ab, ohne die bisherige Belegung zu ändern. System ->
"Reset to default buttons" setzt alles wieder auf die
Werkseinstellung zurück.

**Bewegungssensoren werden ignoriert (seit Build 320).** Viele Pads
melden sich am MiSTer als zwei Geräte — das Pad und sein
Bewegungssensor (im Namen meist „IMU" oder „Motion Sensors"). Der
Sensor hat keine Tasten, schickt aber tausende Meldungen in der
Sekunde. Das Frontend öffnet ihn nicht mehr; an der Bedienung ändert
sich nichts, sie wird nur nicht mehr gebremst. Welche Geräte
übersprungen wurden, steht in `/tmp/frontend.log` („Geraet
uebersprungen") und im Bench, Abschnitt L. Reagiert ein Pad nach dem
Update gar nicht mehr, steht es dort — dann bitte genau diese Zeile
melden.

**Kein verschluckter Tastendruck mehr nach dem Start (seit Build 321).**
In den ersten Sekunden nach dem Start bereitet das Frontend im
Hintergrund die Cover-Verzeichnisse aller Systeme vor. Bis Build 320
lief so ein Stück Vorarbeit, einmal begonnen, durch — ein Tastendruck,
der hineinfiel, wartete, und in der Zeit las niemand das Pad. Läuft die
Warteschlange eines Pads im Kernel dabei über, wirft der Kernel alles
Ungelesene weg, Drücken und Loslassen eingeschlossen. Genau das war
„die ersten Sekunden wie eingefroren, Eingaben übersprungen". Jetzt hält
die Vorarbeit alle paar Millisekunden inne und bricht ab, sobald du
drückst; das Pad wird währenddessen weiter abgeholt; und sollte der
Kernel trotzdem einmal etwas verwerfen, gleicht das Frontend den
wirklichen Stand von Tasten und Steuerkreuz neu ab, statt hängen zu
bleiben. Jeder solche Fall steht in `/tmp/frontend.log` („SYN_DROPPED"),
und ein Druck, der merklich warten musste, ebenfalls („EINGABE-STAU",
mit Sekunden seit dem Start).

**Ein Wächter für das Pad (seit Build 322).** Das Log hat gezeigt, dass
die Hauptschleife auch an anderen Stellen länger beschäftigt sein kann
— beim Zeichnen, beim Betreten einer Kategorie. Damit dabei nichts
verloren geht, sieht ein eigener Wächter alle 0,1 s nach und holt das
Pad ab, wenn die Hauptschleife es gerade nicht tut. Ein Druck kann
dann noch kurz warten, geht aber nicht mehr verloren. Außerdem bestellt
das Frontend beim Kernel nur die Achsen, die es auswertet — das
Rauschen des rechten Sticks kommt gar nicht mehr an.

**Die Vorarbeit nach dem Start im Hintergrund (seit Build 323).** Das
Vorbereiten der Cover-Verzeichnisse liest von der SD-Karte, und direkt
nach dem Einschalten ist das langsam — einmal waren es 2,6 Sekunden am
Stück, in denen nichts reagiert hat. Diese Arbeit läuft jetzt in einem
eigenen Faden; die Bedienung wartet nicht mehr darauf.

Seit Build 446 rechnet daran der **zweite Prozessorkern**, und das
Ergebnis bleibt in `/media/fat/frontend/index_cache` liegen. Beim
nächsten Start vergleicht Dragend nur die Dateinamen: Ordner, in denen
sich nichts geändert hat, werden nicht neu gebaut. Den Ordner darfst du
jederzeit löschen, er entsteht von selbst wieder.

## 11. Boot-Animation (Startvideo)

Eine kleine Bildsequenz, die einmal pro MiSTer-Boot abgespielt wird,
bevor das normale Menü erscheint - kein echtes Videoformat (der
MiSTer hat keinen Video-Player), sondern ein Daumenkino aus
Einzelbildern im selben `.art`-Format wie Boxart und Hintergrundbilder.

Das Frontend erkennt beim Start selbst, ob gerade CRT- oder
HDMI-Menümodus aktiv ist, und spielt die passende Animation ab - du
kannst also für beide Modi unterschiedliche Videos/Bilder hinterlegen.

1. Auf dem PC (`pip install Pillow`, für Video-Quellen zusätzlich
   ffmpeg im PATH), einmal pro Modus:
   ```
   # CRT-Variante:
   python video_to_bootanim.py --video intro.mp4 --out bootanim_crt ^
       --fps 10 --duration 3 --size 320x240

   # HDMI-Variante (kann ein anderes Video/Ausschnitt sein):
   python video_to_bootanim.py --video intro.mp4 --out bootanim_hdmi ^
       --fps 10 --duration 3 --size 960x540
   ```
   **Für HDMI lieber nicht die volle 1920x1080 nehmen:** das Frontend
   zeigt jedes Bild in seiner tatsächlich gespeicherten Größe
   (zentriert, mit Rand) statt es zwanghaft aufs Vollbild
   hochzuskalieren - auf dem eher schwachen MiSTer-Prozessor deutlich
   schneller. `960x540` statt voller `1920x1080` spielt die Animation
   rund 7x flüssiger und sieht auf einem 1080p-Fernseher immer noch
   scharf aus. Ist eine Quelle doch größer als der Bildschirm, wird
   sie automatisch (aber langsamer) heruntergerechnet.
2. Die beiden Ordner per WinSCP nach
   `/media/fat/frontend/bootanim_crt/` bzw.
   `/media/fat/frontend/bootanim_hdmi/` kopieren (Ordnernamen exakt
   so, mit Unterstrich-Suffix).
3. Fertig - beim nächsten Boot erscheint automatisch die zum
   aktuellen Modus passende Animation.

**Nur einen Modus einrichten?** Reicht auch - fehlt der
modusspezifische Ordner, wird ersatzweise `bootanim/` (ohne Suffix,
die alte Struktur) verwendet, falls vorhanden.

Ein beliebiger Tastendruck während der Wiedergabe überspringt den
Rest sofort. Fehlt jeder passende Ordner oder ist er leer, passiert
einfach nichts.

**Bewusst kurz halten:** Jedes Bild wird auf dem MiSTer in reinem
Python dekodiert - für ein paar Sekunden Animation problemlos schnell
genug, aber keine echte Videowiedergabe. Empfehlung: 2-4 Sekunden,
8-12 Bilder/Sekunde. Länger geht, verlängert dann aber auch den
Bootvorgang.

## 12. Stream-Overlay für OBS (optional)

Ein Web-Overlay zeigt im Stream in Echtzeit, was gerade im Frontend
ausgewählt ist (Cover, Titel, System, Now-Playing, Genre/Jahr,
Spielzeit, RetroAchievements-Fortschritt, Favoriten-Stern) -
unabhängig vom Video-Ausgang des MiSTers, also ohne die CRT/HDMI-
Scaler-Grenze aus Abschnitt 8. Die "Menü-Ansicht" für den Stream
kommt dabei nicht aus dem Videoausgang, sondern wird direkt im
Browser gerendert und von OBS ins Bild gesetzt. Jede einzelne Anzeige
lässt sich über die Backend-Oberfläche getrennt ein-/ausschalten.

**Die Cover im Overlay (berichtigt in Build 260):** Das Overlay zeigt
dieselben Cover wie das Frontend — und zwar in **jedem** Format, das
das Frontend selbst liest: unser `.art`, **JPEG** und **PNG**, dazu die
Bilder aus einer `gamelist.xml` und aus der fremden Artwork-Datenbank.

Bis Build 259 hatte der Stream-Server dafür eine **eigene, nachgebaute
Suche**, und die kannte nur `.art`. Wer seine Cover auf JPEG/PNG
umgestellt hatte, bekam im Overlay gar kein Bild — weder die große
Karte noch (seit Build 259) das Cover an der Erfolgswand. Gefragt wird
jetzt dieselbe Stelle, die auch das Frontend fragt; eine zweite Suche
gibt es nicht mehr. JPEG und PNG gehen dabei **unverändert** an den
Browser, nur unser `.art` wird in PNG gewandelt.

**Beim Blättern wartet das Cover (seit Build 483).** Geholt wird es erst, wenn du
rund 0,3 Sekunden auf einem Spiel stehen bleibst. So hat der MiSTer beim Blättern
nichts für OBS zu tun. Bis dahin bleibt der Platz leer.

**Und seit Build 261 auch aus den gemischten Kategorien.** *Zuletzt
gespielt*, *Weiterspielen*, *Zufalls-Zock*, *RA-Erfolgsjäger* und
*Sammlungen* enthalten Spiele aus verschiedenen Systemen; das Overlay
hat bisher den Systemschlüssel der *Kategorie* gemeldet — und der ist
dort leer. Jetzt kommt er vom **Eintrag selbst**, womit nicht nur das
Cover erscheint, sondern auch Genre, Jahr und der RA-Fortschritt.

**Jede Anzeige einzeln abschaltbar — und bei Leere verschwindet der
Kasten (Build 265).** Cover, Überschrift, System, Spieltitel, Genre,
Jahr, Spielzeit, RetroAchievements, Nachbarliste und Musiktitel haben
je einen eigenen Schalter. Ist danach **nichts** mehr zu sehen, wird
auch die Karte selbst nicht mehr gezeichnet — kein Rahmen, kein
Schatten, kein Fleck im Bild. Entschieden wird dabei nach dem, was
*wirklich* sichtbar ist: ein Feld kann auch leer sein, weil es zu
diesem Spiel keine Angabe gibt.

**RA-Erfolge in Echtzeit:** Wird während des Spielens ein
RetroAchievements-Erfolg freigeschaltet, zeigt das Overlay das direkt
an - Icon, Titel, Beschreibung, Punkte, oben rechts eingeblendet, nach
7 Sekunden automatisch wieder weg. Kein Warten bis zur Rückkehr ins
Menü nötig. Eigener Admin-Schalter, falls nicht gewünscht.

**Überarbeitet in Build 252**, damit es im Stream auch als Moment
ankommt und nicht nur als Hinweis:

- **Mehrere Erfolge hintereinander** gehen nicht mehr verloren. Vorher
  überschrieb der zweite den ersten; jetzt werden sie nacheinander
  gezeigt, und daneben steht, wie viele noch warten („+3 weitere").
- **Die Punkte zählen hoch**, von 0 auf den Wert.
- Die Karte **federt beim Einblenden zurück**, das Icon dreht sich aus
  der Tiefe herein, und ein Lichtstreifen läuft einmal quer darüber.

**Die Ecke ist frei wählbar (Build 255):** im Backend unter
*Einblendung: Ecke*, direkt unter ihrem Schalter. Vorher stand die
Einblendung fest oben rechts.

- **Vorgabe bleibt oben rechts** — wer den Schalter nie anfasst, merkt
  nichts.
- Legst du sie **links** hin, kommt sie auch von links herein und trägt
  den Farbbalken an der linken Kante.
- Sie hat eine **eigene** Ecke, unabhängig von der Auswahl-Karte und
  von der Erfolgs-Wand. Legst du sie bewusst in dieselbe Ecke wie die
  Karte, dürfen sie sich überschneiden — das ist dann deine
  Entscheidung. **Eine Ausnahme:** liegt sie in derselben Ecke wie die
  **Erfolgs-Wand**, weicht sie dieser nach oben bzw. unten aus. Die
  Wand ist hoch, und die Einblendung mitten darauf wäre unlesbar.

Wer in seinem System *„weniger Bewegung"* eingestellt hat, bekommt
automatisch die schlichte Fassung von vorher — das Overlay fragt die
Einstellung ab.

Alles davon steckt in `stream_overlay.html`. Die Datenleitung ist
unverändert, du kannst die Datei also austauschen, ohne sonst etwas
anzufassen — und sie im Browser ansehen, ohne das Frontend neu zu
starten.

**Die Erfolgs-Wand (Build 253):** zusätzlich lässt sich eine Wand aus
*allen* Erfolgen des laufenden Spiels einblenden — die
freigeschalteten in Farbe, die übrigen ausgegraut, darüber „74 / 98",
die Punkte und ein Fortschrittsbalken.

Im Backend unter *Erfolgs-Wand*: **Vorgabe aus**, denn sie belegt
Platz. Dazu eine eigene Ecke (unabhängig von der Auswahl-Karte) und
die Zahl der Kacheln je Zeile, 4 bis 24.

Schaltest du einen Erfolg frei, **blitzt genau die eine Kachel auf**
und schlägt von grau auf Farbe um. Darum geht es — sonst wäre die Wand
nur eine Tabelle.

Zwei Dinge, die du wissen solltest:

- **Beim allerersten Mal** holt das Frontend die Erfolgs-Icons im
  Hintergrund von RetroAchievements nach — bei einem Spiel mit 98
  Erfolgen dauert das rund eine halbe Minute, währenddessen füllt sich
  die Wand nach und nach. Danach liegen die Icons dauerhaft auf der
  Karte, und sie ist sofort da.
- Die Wand erscheint **nur, während ein Spiel mit RetroAchievements
  läuft**. Nach der Rückkehr ins Menü verschwindet sie wieder.

**Sie ist jetzt gleich beim Spielstart da (Build 254):** vorher
erschien die Wand bei einem Spiel, in dem du **noch keinen Erfolg**
hast, überhaupt nicht — und beim nächsten Start dann doch. Der Grund:
die RA-Spielnummer kam aus der Liste der Spiele, mit denen du schon
einmal zu tun hattest, und ein völlig neues Spiel steht da nicht
drin. Das Frontend sucht die Nummer jetzt selbst im RA-Katalog des
Systems und merkt sie dauerhaft in
`/media/fat/frontend/ra_spielnummern.json`. Beim ersten Mal je System
kostet das einen Katalog-Abruf (ein paar Sekunden im Hintergrund),
danach steht die Wand sofort — mit 0 / 98 und einer komplett grauen
Wand, aus der du sie dir freispielst.

**Sichtbare Zeilen, der Rest läuft durch (Build 254):** bei 98
Erfolgen und 12 Kacheln je Zeile sind das 9 Zeilen — auf einer
1080p-Leinwand ist das eine halbe Bildschirmhöhe. Im Backend steht
darum neben den Kacheln je Zeile ein zweiter Regler, **Sichtbare
Zeilen**:

- **auf 0 (Vorgabe)** wird die Wand ganz gezeigt, so wie bisher.
- **auf 2 bis 20** ist nur dieser Ausschnitt zu sehen, und die Wand
  **läuft langsam von oben nach unten durch** — oben und unten hält
  sie kurz an, damit man die Ränder auch sieht, dann geht es zurück.
- Schaltest du dabei einen Erfolg frei, **fährt die Wand zu genau
  dieser Kachel und bleibt drei Sekunden dort stehen**. Sonst blitzte
  sie womöglich gerade in einem Bereich auf, der nicht im Ausschnitt
  liegt — und dann sähe man das Aufblitzen gar nicht, worum es bei der
  Wand ja geht.

Die Einstellung **bleibt beim Spielwechsel erhalten** (ab Build 255).
In Build 254 ging sie verloren, sobald du im laufenden Frontend das
Spiel gewechselt hast — die Wand stand dann wieder in voller Höhe da.
Gespeichert war sie immer, sie wurde nur nicht angewendet; wenn dir das
begegnet ist, genügt die neue `stream_overlay.html`.

**Der Spieltitel lässt sich abschalten (Build 254):** im Backend
*Spieltitel anzeigen*. Aus heißt: die ganze Titelzeile verschwindet,
Stern und Spielzeit inbegriffen — sinnvoll, wenn der Titel im Stream
schon anderswo steht oder das Spiel selbst ihn einblendet. Cover,
Kategorie und System bleiben davon unberührt und haben weiter ihre
eigenen Schalter.

**Einrichtung:**
1. Einschalten - zwei gleichwertige Wege:
   - **Direkt im Frontend-Menü** (neu, kein SSH nötig): System ->
     Netzwerk & Stream -> "Stream-Overlay: AUS -> einschalten". Wirkt
     wie beim SSH-Weg erst nach einem Neustart des Frontends (der
     Web-Server wird nur beim Start aufgebaut), die Menü-Beschriftung
     weist ausdrücklich darauf hin.
   - Per SSH:
     ```bash
     /media/fat/frontend/skripte/Frontend_Stream_Toggle.sh on
     ```
   Beide Wege legen dieselbe Freigabe-Datei an - ohne sie startet der
   Web-Server gar nicht erst, bestehende Nutzer merken also nichts
   davon.
2. Frontend neu starten (siehe Abschnitt 13 für den sauberen
   Neustart-Ablauf).
3. In OBS eine **Browser-Quelle** hinzufügen mit der Adresse
   `http://<MiSTer-IP>:8080/` (Breite/Höhe auf deine Stream-Canvas
   einstellen, z.B. 1920x1080 - der Rest bleibt transparent).

   **Komfort-Alternative:** `PC-Tools/obs_setup.py` (unter Windows per
   Doppelklick auf `OBS_Setup_starten.bat`) fragt nach der MiSTer-IP,
   prüft die Verbindung und legt eine lokale Overlay-Datei mit fest
   eingetragener Adresse an - dann in OBS statt der URL einfach diese
   Datei als "Lokale Datei" auswählen. Praktisch, wenn du die Optik
   per eigenem CSS anpassen möchtest. Komplett optional, die normale
   URL funktioniert genauso gut.
4. Aussehen anpassen (Position, Farben, was angezeigt wird) unter
   `http://<MiSTer-IP>:8080/admin` im Browser - wirkt sofort, ohne
   Neustart.
5. Wieder ausschalten: entweder derselbe Menüpunkt (jetzt "AN ->
   ausschalten") oder dasselbe Skript mit `off` - danach Frontend neu
   starten.

Läuft komplett über Standard-Python (`http.server` + Server-Sent-
Events), keine externen Pakete, als eigener Hintergrund-Thread neben
der normalen Frontend-Schleife - bindet auf Port 8080 im lokalen
Netzwerk. **Nicht** ins Internet weiterleiten, es gibt keine
Authentifizierung. Technische Details: `notizen/STREAM_fuer_Dragrem.md`.

**Das Frontend im Stream zeigen:** mit einer Capture-Karte am HDMI-Ausgang. Mit
dem Dragend-OSD (Abschnitt 3b) geht das auch, wenn du auf der Röhre spielst:
*Menü-Video* auf „HDMI + CRT“, dann liegt Dragends Bild auf beiden Ausgängen.
Der frühere Bildschirmspiegel ist seit Build 472 weg.

### 12.1 Automatischer OBS-Szenenwechsel (optional)

Für alle mit Capture-Karte am HDMI-Ausgang: OBS kann automatisch
zwischen zwei Szenen wechseln - zur Capture-Karten-Szene, sobald ein
Spiel startet, und zurück zur Frontend-Szene (z.B. mit einer
Kamera oder anderen Einblendungen), sobald du wieder im Menü bist. Das
Frontend weiß als einziges zuverlässig, wann genau das passiert.

**Voraussetzungen:**
- OBS' WebSocket-Server aktiviert (Werkzeuge -> WebSocket-Server-
  Einstellungen) - dort auch Port und Passwort einsehbar/einstellbar.
- Zwei bereits angelegte OBS-Szenen (Namen frei wählbar, z.B.
  "Frontend" und "Live-Spiel").

**Einrichtung:** unter `http://<MiSTer-IP>:8080/admin` im Abschnitt
"Automatischer Szenenwechsel" - IP-Adresse des OBS-Rechners, Port und
Passwort aus OBS' WebSocket-Einstellungen übernehmen, beide
Szenennamen exakt wie in OBS eintragen, "Aktiviert" anschalten. Wirkt
sofort, kein Neustart nötig.

Läuft komplett fehlertolerant: ist OBS nicht erreichbar, falsch
konfiguriert, oder das Feature schlicht nicht aktiviert, wird der
Szenenwechsel-Versuch einfach übersprungen - der Spielstart bzw. die
Rückkehr zum Menü selbst wird davon nie beeinträchtigt oder verzögert.

**Das Passwort (seit Build 480)** steht nur noch auf dem MiSTer. Das Overlay sagt
der Einstellseite, dass eines gespeichert ist, nennt es aber nicht mehr. Lässt du
das Feld leer, bleibt es. Vorher konnte es jedes Gerät im Heimnetz abfragen.

### 12.2 Tasten-Anzeige (seit Build 473)

Zeigt im Stream ein Pad und darauf, was du gerade drückst. Einschalten unter
`/admin` → *Tasten-Anzeige*, dort auch Ecke und Größe.

- Das Pad sieht aus wie das des Systems: NES, SNES, Mega Drive, Master System,
  Game Boy, GBA, PlayStation, TurboGrafx-16, Neo Geo, N64, Saturn. Bei
  Arcade-Spielen stehen die Namen der Tasten daneben, sonst erscheint ein
  allgemeines Pad.
- Welche Taste welche ist, liest Dragend aus den Tastendateien des MiSTer. Hast
  du die Tasten im Core umgelegt, stimmt die Anzeige trotzdem.
- Das Pad erscheint mit dem ersten Tastendruck im Spiel, bis zu zwei zugleich.
- **Nur ein Pad zeigen** (seit Build 482, ab Werk aus): Es steht immer nur das Pad da,
  auf dem zuletzt gedrückt wurde. Nützlich, wenn du Dragend mit einem anderen Pad
  bedienst als das Spiel. Für zwei Spieler ausschalten.
- **Pads an SNAC-Adaptern** hängen direkt am FPGA, Linux sieht sie nie. Seit
  Build 481 gibt es dafür eine Beta, siehe unten.
- Eine Tastatur wird nur angezeigt, wenn sie im MiSTer als Pad belegt ist, und
  dann nur die belegten Tasten.
- Es kostet nur Rechenzeit, solange ein Spiel läuft und das Overlay offen ist.

**SNAC-Pads (Beta, seit Build 481).** Einschalten unter `/admin` → *SNAC-Pads
anzeigen (Beta)*, ab Werk aus. Dragend liest die Tasten aus dem Speicher des
laufenden Spiels, also das, was das Spiel selbst gelesen hat.

| System | Core | Pad finden |
|---|---|---|
| PlayStation | RA-Core | von selbst |
| N64 | RA-Core oder normaler Core | von selbst, wenn das Spiel die übliche Pad-Routine nutzt |
| Saturn | RA-Core oder normaler Core | anlernen |
| SNES, Mega Drive, Mega-CD, 32X, Master System, TurboGrafx-16, Atari 7800 | RA-Core | anlernen |
| NES | RA-Core, nur ohne geladene Erfolge | anlernen |
| Neo Geo und Handhelds | – | kein SNAC-Anschluss |

- **Anlernen** geht einmal je Spiel: Spiel mit dem SNAC-Pad starten,
  `http://<MiSTer-IP>:8080/steuern` am Handy öffnen, an eine Stelle gehen, an der
  du spielen kannst, und *Anlernen* drücken. Dann nennt die Seite eine Taste nach
  der anderen. Halte jede, bis die nächste kommt. Was dein Pad nicht hat,
  überspringst du. Dragend merkt sich das Ergebnis (`stream_snac.json`).
- **Findet es nichts,** sucht der nächste Versuch im ganzen Speicher. Das Spiel
  darf dabei nicht pausieren.
- **Hardcore:** In RA-Spielen mit Erfolgen bleibt die Anzeige aus, solange
  Hardcore an ist, denn RetroAchievements will dort kein Programm, das mitliest.
  Im Softcore geht sie. Bei N64, Saturn und Atari 7800 bleibt sie im RA-Core mit
  Hardcore immer aus.
- **Nach dem Start** wartet Dragend bis zu 45 Sekunden, damit das Spiel erst seine
  Erfolge laden kann. Danach braucht die Suche bei der PlayStation noch einmal 5
  bis 30 Sekunden.
- Dragend zeigt das erste Pad. Geprüft ist bisher die PlayStation, die anderen
  Systeme sind am Gerät noch nicht ausprobiert.

### 12.3 Timer und Todeszähler (seit Build 473)

Beide einzeln einschalten unter `/admin` → *Timer und Todeszähler*.

- **Bedienen:** `http://<MiSTer-IP>:8080/steuern` am Handy oder im Browser, mit
  großen Knöpfen. Oder in Dragend PC auf der Seite *Streamer* (ab 2.1).
- **Am Pad,** wenn *Auch am Pad bedienen* an ist: Select halten und dazu gut eine halbe
  Sekunde eine Richtung. Hoch: ein Tod mehr. Runter: einer weniger. Rechts:
  Timer an oder aus. Links: Timer auf null. Das Spiel bekommt die Tasten auch.
- **Der Timer** läuft von Hand oder mit dem Spiel mit. Mit dem Spiel hält er im
  Menü an und fängt bei einem anderen Spiel von vorn an.
- **Der Todeszähler** merkt sich seinen Stand je Spiel, auch über Neustarts
  (`stream_zaehler.json`).

### 12.4 Der Chat entscheidet (seit Build 473)

Unter `/admin` → *Chat-Abstimmung* den Namen deines Twitch-Kanals eintragen. Im
Zufalls-Zock steht dann die Zeile *Chat entscheidet*. Damit stimmen die
Zuschauer mit **1**, **2** oder **3** im Chat ab, welches der gezogenen Spiele
startet.

- Der Stand steht am Fernseher, auf der Röhre und im Overlay.
- Jeder hat eine Stimme, die letzte zählt. Bei Gleichstand wird gelost. Stimmt
  niemand ab, startet nichts.
- Dauer: 15 bis 180 Sekunden, ab Werk 60. Esc bricht ab.
- Dragend liest nur mit, ohne Anmeldung und nur während der Abstimmung. Es
  schreibt nichts in den Chat, und wer wie gestimmt hat, wird nicht gespeichert.

**Einzelne Teile als eigene Browserquelle:** `http://<MiSTer-IP>:8080/?nur=pad`,
ebenso `karte`, `zaehler`, `wahl` und `erfolge`. So liegt in OBS jeder Teil
dort, wo du ihn haben willst.

## 13. Fehlerbehebung

**Fehler melden (seit Build 356).** Unter **System → Sicherung & Hilfe → Fehler
melden** packt Dragend alles, was man zur Fehlersuche braucht, in eine
Datei: `/media/fat/frontend/fehlerbericht/Dragend_Fehlerbericht_<Datum>.zip`.
Darin liegen `info.txt` (Build, Python, Kernel, Speicher, freier Platz,
Laufwerke, Auflösung, Zahl der Spiele und Kategorien, die Namen deiner
Einstellungsdateien – nicht ihr Inhalt), das Protokoll dieser Sitzung
(`/tmp/frontend.log`), das Ende des Absturzprotokolls
(`/media/fat/frontend_crash.log`) und, falls vorhanden, der letzte Bench.
**Vor dem Packen wird geschwärzt:** der RetroAchievements-Name und
-Schlüssel, das OBS-Passwort und alles, was wie `passwort=…`,
`token: …` oder `?y=…` aussieht. Die Datei holst du am PC von der
SD-Karte oder übers Netzwerk ab; es bleiben die letzten fünf Berichte
liegen. Kein SSH nötig. Tipp: direkt nach dem Fehler erstellen – das
Protokoll in `/tmp` ist nach einem Neustart weg.

**Ruckel-Protokoll (seit Build 429).** Stockt Dragend ab und zu, misst es
das selbst: dauert das Verarbeiten einer Taste länger als 80 ms, steht
im Protokoll eine Zeile `RUCKLER:` (wohin die Zeit beim Zeichnen ging).
Legst du die leere Datei `/media/fat/frontend/ruckel_protokoll` an,
steht darunter zusätzlich eine Zeile `RUCKEL:` – **wer** in diesem
Moment gerechnet hat: Dragend je Hintergrund-Aufgabe (z. B. `titelzahl
80`), das ganze System mit beiden Kernen, das Warten auf Karte oder USB
und andere Programme. **Seit Build 430** steht dort außerdem, **wo**
Dragend gerade rechnete (`Haupt bei: …` – die Funktion samt Datei und
Zeile, aus Proben alle 10 ms), und hält etwas Python länger als 150 ms
fest (ein langer Aufruf, der alles andere aufhält), steht sofort eine
Zeile `GIL-STAU:` mit dem Verursacher im Protokoll. Ohne die Datei kostet
das nichts; mit ihr je Taste ein paar Zugriffe auf `/proc` (im Speicher,
nicht auf der Karte) und ein kleiner Probenehmer im Hintergrund
(**seit Build 431** läuft er auch nach einem Uhrsprung weiter). **Seit Build 432**
hört ein Seitenaufbau auf, Bilder von der Karte zu laden, sobald eine
Taste wartet – die Taste kommt sofort dran, die fehlenden Bilder holt
das Nachzeichnen im nächsten ruhigen Moment. Und das Vorbereiten der
Bildverzeichnisse im Hintergrund pausiert, solange eine Seite gezeichnet
wird. **Seit Build 433** baut die Galerie der Hauptseite beim Wechsel auf
die nächste Seite der Leiste nicht mehr das ganze Bild neu, die
Weihnachtsdeko wird nur noch gemalt, wenn sich darunter etwas geändert
hat, und die Kategoriebilder der gewählten Ansicht lädt ein eigener
Hintergrund-Lader vor, der beim Blättern nicht abbricht. **Seit Build
438** baut Dragend die Kategorien neu (etwa wenn kurz nach dem Start die
RetroAchievements-Daten ankommen), ohne die Spieleliste noch einmal aus
der Datei zu lesen, solange sich an den Ordnern nichts geändert hat; im
Protokoll steht dann `Spieleliste aus dem Speicher` und darunter
`Kategorien neu aufgebaut (Anlass: …, … ms)` – wer den Neuaufbau
ausgelöst hat und was er gekostet hat. **Seit Build 439** fragt beim
Blättern nicht mehr Dragend selbst die Karte, ob die Miniaturen der
nächsten Einträge schon da sind – das erledigt der Nachlade-Faden
nebenher. Und Miniaturen aus der Zeit vor Build 201 (zlib-gepackt, bei
großen Covern rund ein Megabyte) stellt Dragend einmal auf das viel
kleinere JPG um: zwei Minuten nach dem Start, im Hintergrund, mit
niedrigster Priorität, angehalten während eines Spiels. Im Protokoll
steht `JPG-Umstellung der Miniaturen: FERTIG j=… s=…` (`j` umgestellt,
`s` waren schon JPG, `k`/`b` bleiben, weil sich JPG dort nicht lohnt).
Danach liegt im Miniaturen-Ordner die Marke `.jpg_umgestellt`, und der
Lauf kommt nicht wieder. **Seit Build 440** bricht nur noch das
Nachzeichnen im Leerlauf ab, wenn eine Taste wartet – ein Aufbau, den
du selbst auslöst (Ansichtswechsel, Blättern), lädt wieder alle Bilder,
wie bis Build 431. Ein abgebrochenes Nachzeichnen kommt in der nächsten
Ruhe wieder. Und im Speicher geschützt sind nur noch die Kategoriebilder
der Ansicht, in der die Hauptseite gerade steht (höchstens die Hälfte
des Bildspeichers, wenn Cover Platz brauchen); die einer früheren
Ansicht machen wieder Platz für Spiele-Cover. **Seit Build 441** kostet
der Tastenton fast keine Zeit mehr (bis dahin startete ohne Musik jeder
Tastendruck ein Programm und hielt Dragend dabei auf), und
Cover-Download, Miniaturen und JPG-Umstellung stehen, solange geblättert
wird: zwei Sekunden nach der letzten Taste laufen sie weiter. Wer beim
Zusehen blättert, wartet also länger auf „FERTIG“. So
geht's: Datei anlegen (z. B. per Netzwerkfreigabe oder `touch
/media/fat/frontend/ruckel_protokoll`), Dragend neu starten, eine Weile
normal bedienen – dort, wo es stockt –, dann *System → Sicherung & Hilfe → Fehler
melden* und den Bericht schicken. Danach die Datei wieder löschen.

- **Tastenbelegungs-Assistent friert beim Konfigurieren von "OSD
  öffnen" ein / Bildschirm wird schwarz mit Login-Prompt**: F9 ist
  bei MiSTer für den Wechsel zwischen Konsole und Grafikmodus
  reserviert - sendet dein Pad (z.B. über eine Home-/Guide-Taste) ein
  echtes F9, fängt vermutlich schon der Kernel das ab, bevor unser
  Prozess es sieht. Der Assistent hat deshalb ein Zeitlimit (20s,
  überspringt die Abfrage statt endlos zu warten) und lehnt ein
  erfasstes F9 grundsätzlich als Belegung ab. Tritt es trotzdem noch
  auf: `tail -60 /tmp/frontend.log` direkt danach teilen.
  **Aus demselben Grund belegt das Frontend F9 selbst nicht** - die
  Ansichts-Umschaltung liegt auf **F10** (Abschnitt 8r).
- **Nach einem Datei-Update** (neue Version installiert): immer den
  **kompletten** Ordner `frontend/` per WinSCP nach
  `/media/fat/frontend/` kopieren (überschreiben lassen), nicht nur
  einzelne bekannte Dateien wie `frontend.py` - neue Versionen bringen
  gelegentlich neue Unterordner/Dateien mit (z.B. neues Artwork), die
  bei einer Kopie "nur der geänderten Dateien" sonst leicht übersehen
  werden und dann fälschlich alt bleiben. Danach einfach
  `/media/fat/frontend/skripte/Frontend_Update.sh` per SSH ausführen
  oder den MiSTer neu starten. Das Skript beendet die alte Instanz sauber
  und startet automatisch neu.
- **Altes Bild/Artwork erscheint trotz Update weiterhin** (z.B. das
  Zufalls-Zock-Logo): der interne Bild-Cache ist über Dateigröße +
  Änderungszeitpunkt der Quelldatei abgesichert und verwendet nach
  einem echten Dateiaustausch nie eine alte Miniatur weiter - liegt
  eine alte Version trotzdem weiter vor, wurde die neue Datei beim
  Kopieren höchstwahrscheinlich gar nicht auf die SD-Karte übertragen
  (siehe Punkt oben). Zum Nachprüfen: auf der SD-Karte per WinSCP das
  Änderungsdatum/die Dateigröße der betroffenen Datei ansehen, oder
  `/tmp/frontend.log` nach dem nächsten Start durchsuchen - dort steht
  bei jedem Start Größe und Alter der tatsächlich geladenen Datei.
- Frontend startet nicht / reagiert nicht: Prüfen, ob schon eine
  Instanz läuft: `cat /tmp/frontend.lock`. Beenden mit
  `kill $(cat /tmp/frontend.lock)`, dann `rm -f /tmp/frontend.lock`.
  (Auf dem MiSTer gibt's kein `pkill`/`pgrep` - immer den
  `kill $(cat ...)`-Weg nutzen.)
- Bildschirm bleibt beim Booten im MiSTer-OSD hängen, Musik läuft
  aber bereits: sollte behoben sein (der Bildschirmwechsel passierte
  früher nach einem möglicherweise langsamen Scan statt davor). Tritt
  das trotzdem noch auf, hilft `/tmp/frontend.log` bei der Suche.
- Notaus bei Autostart-Problemen: `touch /media/fat/frontend/disable`
  und neu starten (Reaktivieren: Datei wieder löschen).
- Diagnose: `/tmp/frontend.log` protokolliert Geräte, Aktionen und
  Fehler (begrenzt sich automatisch auf max. ~512 KB, damit der
  meist RAM-basierte `/tmp`-Speicher nicht vollläuft):
  ```bash
  tail -50 /tmp/frontend.log
  ```
- Niemals über die WinSCP-Kommandozeile lange Programme starten (die
  Konsole meldet nach 15s "keine Daten mehr" und der Abbrechen-Knopf
  killt den Prozess) - immer eine echte SSH-Sitzung nutzen
  (`ssh root@<MiSTer-IP>`).

## 13b. MiSTer-Linux ab 07.09.2026 (Kernel 6.18)

Das MiSTer-Linux-Update vom **7. September 2026** hebt den Kernel von
5.15.1 auf 6.18.x und hat dabei den Zugriff auf den Bildspeicher
geaendert. Das betrifft nicht nur dieses Frontend: **Degauss**, das
**Zaparoo Frontend** und **Console Mode** mussten alle nachziehen.
Dragend laeuft auf beiden Kerneln - du musst nichts einstellen. Was
hier steht, ist zum Nachsehen, falls doch etwas klemmt.

Erkennbar ist der neue Kernel an dieser Zeile in `dmesg`:

```
fb0: sys_fillrect: framebuffer is not in virtual address space.
```

**Beim Beenden: das erste F12 kommt nicht an.** Das Frontend schickt
beim Verlassen ein F12, damit MiSTer sein OSD zurueckholt. Auf 6.18
kommt dieses erste F12 nicht durch - ohne Gegenmassnahme bleibt ein
schwarzes Bild mit blinkendem Cursor stehen, kurz darauf der
Login-Gruss. Das Frontend prueft deshalb **an MiSTers CPU-Last**, ob
das OSD wirklich da ist, und fasst bis zu dreimal nach:

```
Exit: injiziere F12 (1/3)
Exit: MiSTer bei   1% - das OSD ist NICHT gekommen, fasse nach
Exit: injiziere F12 (2/3)
Exit: MiSTer bei 100% - das OSD ist da
```

**Beim Starten dasselbe mit F9.** MiSTer richtet den Bildspeicher nach
dem Start **mehrfach** neu ein (im `dmesg` eines Geraets bei Sekunde 3,
41, 48 und 51). Wer vorher einmal klopft, klopft an eine Tuer, die es
noch nicht gibt - das Symptom war *"ich haenge im OSD und hoere die
Musik vom Frontend"*. Auf **Kernel 6 und neuer** schaltet das Frontend
darum automatisch die Konsolen-Mechanik ein: das F9 wird wiederholt,
eine Wache raeumt fremde Ausgabe im Bild weg, und die Bildschirmschonung
der Textkonsole bleibt aus. Auf 5.15.1 aendert sich **nichts**.

Erzwingen laesst sich beides, ohne auf einen Build zu warten:

```bash
touch /media/fat/frontend/konsole_mechanik_an     # immer an
touch /media/fat/frontend/konsole_mechanik_aus    # immer aus
```

Welcher Weg genommen wurde, steht im Log:

```bash
grep Konsole /tmp/frontend.log
# Konsole: Mechanik AN (Kernel 6.18.38-MiSTer)
```

**Wenn das Bild trotzdem schwarz bleibt**, hilft die Bildspeicher-
Diagnose - sie braucht zwei Minuten, aendert nichts und sagt am Ende in
Klartext, woran es liegt:

```bash
/media/fat/frontend/skripte/Frontend_FB_Probe.sh
```

## 13c. Sicherung & Umzug (seit Build 356)

Unter **System → Sicherung & Hilfe → Sicherung & Umzug** sicherst du mit
**Jetzt sichern** alles, was Dragend sich über dich merkt – Wertungen,
Favoriten, Sammlungen, Spielzeiten, Merker, gemerkte Filter,
ausgeblendete Einträge und alle Einstellungen – in eine ZIP-Datei:
`/media/fat/frontend/sicherung/Dragend_Sicherung_<Datum>.zip`.

**Was nicht hineingeht, und warum:**

- **Zugangsdaten** (`retroachievements.cfg` im Frontend-Ordner mit
  RA-Name und Schlüssel, `stream_config.json` mit dem OBS-Passwort). Eine
  Sicherung ist zum Herumtragen da; nach einem Umzug trägst du den
  Schlüssel einmal neu ein. MiSTers eigene `/media/fat/retroachievements.cfg`
  wird nie angefasst.
- `cover_basis.txt` (wird nur gelesen), was zu **dieser** Karte gehört
  (CRT-Merker, gesehene Cores, „Ersteinrichtung erledigt“ – auf einer
  neuen Karte soll die Einrichtung laufen) und Zwischenspeicher, die
  Dragend selbst neu baut.
- Unterordner (Cover, Miniaturen, Hintergründe) – groß und neu ladbar.

**Zurückspielen:** in derselben Liste eine Sicherung wählen, **A**, dann
zur Bestätigung noch einmal **A** (B bricht ab). Danach ist es **wie
damals** – auch ein Schalter, der heute an ist und damals aus war, ist
wieder aus. Vorher sichert Dragend den jetzigen Stand selbst („vor dem
Zurückspielen“, die letzten fünf bleiben), du kannst also jeden Irrtum
zurückholen. Eine kaputte oder fremde Datei bricht ab, **bevor** etwas
geändert ist. Danach startet der MiSTer neu, damit alles gilt.

**Umzug auf eine neue Karte oder einen zweiten MiSTer:** Dragend dort
installieren, die ZIP von der alten Karte in denselben Ordner
`frontend/sicherung/` der neuen kopieren, dann **Sicherung & Umzug** →
die Sicherung wählen → zweimal A.

**Automatisch (seit Build 357).** Die zweite Zeile im Bildschirm,
*„Automatisch (jede Woche und vor jedem Update): AN“*, sorgt dafür, dass
du nicht daran denken musst:

- **Jede Woche** sichert Dragend die Einstellungen von selbst – etwa
  anderthalb Minuten nach dem Start, und nur in Ruhe: das MiSTer-Menü
  ist vorne (kein Spiel lädt gerade von der Karte) und du hast ein paar
  Sekunden nichts gedrückt. Solange die Uhr noch nicht aus dem Netz
  gestellt ist, wartet sie lieber eine Woche, als jeden Start eine
  Sicherung mit falschem Datum anzulegen.
- **Vor jedem Update** sichert der Installer die Einstellungen
  (`Dragend_vor_Update_…`).
- Es bleiben die letzten **vier** Wochen- und die letzten **drei**
  Update-Sicherungen; in der Liste stehen sie gedimmt mit „automatisch“
  bzw. „vor Update“. Was du **von Hand** gesichert hast, löscht Dragend
  nie.
- **A** auf der Zeile schaltet die Automatik aus und wieder an.

## 13d. Vorige Version zurückholen (seit Build 357)

Läuft ein neuer Build nicht rund, holst du unter **System → Start & Updates →
„Vorige Version zurückholen“** die vorige Fassung zurück: oben steht,
welcher Build installiert ist, darunter jede gesicherte Fassung. Eine
wählen, **A**, zur Bestätigung noch einmal **A** (B bricht ab). Danach
startet der MiSTer neu. **Wertungen, Favoriten und Einstellungen
bleiben, wie sie sind** – zurück kommen nur die Programmdateien.

**Wann gesichert wird:**

- **Vor jedem Update** – der Installer sichert die laufende Fassung,
  bevor er etwas überschreibt (`Frontend_Install.sh`,
  `Frontend_Install_Remote.sh`, `Frontend_Install_Offline.sh`). Er tut
  das mit dem Code des **neuen** Pakets, greift also schon beim ersten
  Update. Klappt das Sichern nicht, läuft die Installation trotzdem
  weiter.
- **Einmal je Fassung von Dragend selbst**, kurz nach dem Start in Ruhe –
  für jeden anderen Weg auf das Gerät (WinSCP, ein älterer Installer).

Gesichert wird je Build eine ZIP in `/media/fat/frontend/rueckfall/`,
die letzten **drei** bleiben. Darin stehen `frontend.py`, `fe/`, die
Skripte und `libdragend` – keine Bilder, keine Daten.

**Startet Dragend gar nicht mehr:** im MiSTer-Menü **Scripts →
Frontend_Rueckfall**. Das Skript nennt installierte und vorige Fassung
und fragt einmal nach (J oder Enter: zurückholen, jede andere Taste:
abbrechen); danach startet der MiSTer neu. Es braucht nur Python,
nicht das Frontend.

**Und wieder vorwärts:** vor dem Zurückholen sichert Dragend die
Fassung, von der du kommst. Sie steht danach als „die vorige“ in der
Liste – ein zweites Zurückholen bringt dich also wieder auf den neuen
Stand.

## 13e. Spielstände sichern (seit Build 369)

*Sicherung & Umzug* (13c) sichert, was Dragend sich merkt – deine
**Spielstände** liegen aber bei MiSTer selbst, in `/media/fat/saves/`
und `/media/fat/savestates/`. Ausgerechnet die lassen sich nicht neu
laden. Unter **System → Sicherung & Hilfe → Spielstände sichern** kopierst du sie
auf einen USB-Stick, eine USB-Platte oder dein NAS:

- **Jetzt sichern** – beim ersten Mal fragt Dragend, **wohin** (alle
  eingesteckten USB-Laufwerke und eingebundenen Netzlaufwerke stehen zur
  Wahl; die Karte selbst nie). Kopiert wird nur, was sich seit dem
  letzten Mal geändert hat.
- **Ziel** – ein anderes Laufwerk wählen.
- **Automatisch jede Woche: AN/AUS** (Vorgabe AUS) – einmal pro Woche,
  in Ruhe (eine Minute nichts gedrückt) und nur, wenn das Ziel
  eingesteckt ist. Gesichert wird im Hintergrund, eine kurze Meldung
  sagt, was dazukam. Startest du ein Spiel, hört eine laufende Sicherung
  zwischen zwei Dateien auf – der Rest kommt beim nächsten Mal.
- **Einzeln zurückspielen…** – System wählen, dann den Spielstand; daneben
  steht, wie er zur Karte steht (*gleich*, *Karte älter*, *KARTE NEUER*,
  *fehlt auf Karte*).

**Auf dem Ziel** liegt alles im Ordner `Dragend_Spielstaende/`:
`aktuell/` ist der Spiegel deiner Karte, `alt/<Zeitpunkt>/` hält die
Fassungen, die dabei ersetzt wurden (die letzten zehn Läufe).

**Damit nichts verloren geht:**

- Auf dem Ziel wird **nie gelöscht**. Löschst du einen Spielstand auf der
  Karte, bleibt er in der Sicherung.
- Wird ein Spielstand in der Sicherung ersetzt, wandert der alte vorher
  nach `alt/` – ein kaputter Spielstand überschreibt also nicht die
  letzte gute Fassung.
- Zurückgespielt wird nur **einzeln** und mit Rückfrage; dort steht
  **„Nein" zuerst**. Ist der Spielstand auf der Karte **neuer** als die
  Sicherung, fragt Dragend ein zweites Mal. Der Stand der Karte wird
  vorher auf das Ziel nach `alt/…_vor_zurueckspielen/` gelegt – auch ein
  Irrtum lässt sich zurückholen.
- Reicht der Platz auf dem Ziel nicht, wird gar nichts kopiert, und
  Dragend sagt es.

Die Einstellung steht in `/media/fat/frontend/spielstaende.json`.

## 13f. Speicherplatz (seit Build 369)

**System → Sicherung & Hilfe → Speicherplatz** zeigt oben jedes Laufwerk – die
Karte (SD), USB-Laufwerke und eingebundene NAS – mit freiem und
gesamtem Platz und einem Balken. Ist weniger als ein Zehntel frei, steht
es rot da: **fast voll!**

Darunter steht, wie viel **jedes System** belegt (größtes zuerst), mit
Anzahl der Dateien und dem Laufwerk, auf dem es liegt – auch wenn ein
System auf Karte **und** USB verteilt ist. `saves` und `savestates`
stehen als eigene Zeilen dabei. Gezählt wird im Hintergrund; bei einer
großen Sammlung oder auf dem Netz dauert das etwas, die Liste füllt sich
nach und nach. Hoch/Runter blättert, **B** geht zurück und hält das
Zählen an. Geschrieben wird dabei nichts.

**Wenn die Karte voll ist (seit Build 423).** Dragend schreibt seine
Dateien – Spielzeit, Tagebuch, Favoriten, Zuletzt gespielt, Erfolge und
alle Einstellungen – ganz oder gar nicht: erst in eine `.tmp`-Datei,
dann wird ausgetauscht. Ist kein Platz mehr, bleibt der alte Stand
stehen, statt dass eine leere Datei übrig bleibt und eine Einstellung
plötzlich wieder auf der Vorgabe steht. Neues geht in so einem Moment
natürlich trotzdem nicht auf die Karte – Platz schaffen hilft.

**Aufräumen (seit Build 442).** Löschst du Spiele, blieben ihre Cover und
Miniaturen bisher liegen. **System → Sicherung & Hilfe → Aufräumen** sucht sie und
zeigt je System Anzahl und Größe. **OK** setzt oder nimmt den Haken,
**Rechts** zeigt die Namen, die oberste Zeile räumt nach einer Rückfrage
auf.

- **Cover** kommen in einen Papierkorb
  (`/media/fat/frontend/papierkorb`). Im selben Menü holst du alles
  zurück oder leerst ihn endgültig – erst das Leeren macht den Platz
  frei.
- **Miniaturen** werden gleich gelöscht: die der weggeräumten Cover, und
  alte, die zu keinem jetzigen Cover passen und seit 30 Tagen nicht
  gebraucht wurden. Fehlt doch eine, rechnet Dragend sie neu. Angesehen
  wird der Speicher des Modus, in dem du gerade bist (HDMI oder CRT).
- **Fehlt ein Laufwerk** (USB, NAS), auf dem schon einmal Spiele lagen,
  bleibt alles davon liegen – auch alle Miniaturen. Gibt es den Ordner
  wirklich nicht mehr, sagst du das mit **OK** auf der grauen Zeile.
- Ist mehr als die Hälfte der Cover eines Systems ohne Spiel, ist die
  Zeile orange und **nicht** angehakt: das kann ein ganzes Cover-Paket
  sein, oder ein Laufwerk, das Dragend noch nie gesehen hat.
- Spiele, `/media/fat/docs` und Bilder neben den ROMs rührt es nie an.

Von selbst wird nichts gelöscht. Sind Spiele verschwunden, sagt Dragend
es einmal in der Statuszeile.

**Spiele löschen (seit Build 451).** Vorgabe ist AUS. Unter **System →
Spiele & Cores → Spiele löschen** erlaubst du es einmal, dann steht bei **X** auf
einem Spiel **Spiel löschen …** – bei Konsolen, Computern und Arcade.

- Vorher siehst du, welche Dateien es sind und wie groß. Gibt es mehrere
  Fassungen, wählst du: nur diese oder alle.
- **Es kommt erst in einen Papierkorb** auf demselben Laufwerk
  (`dragend_papierkorb`). Unter **System → Spiele & Cores → Papierkorb**
  holst du es zurück oder löschst es endgültig. Erst das Leeren macht den
  Platz frei.
- **Spielstände bleiben immer.** Zu einem Spiel gehören alle Discs, die
  Spuren einer `.cue` und die Musik von MSU-1-Spielen.
- **Arcade:** Viele Spiele teilen sich ZIP-Dateien. Dragend liest vorher
  alle `.mra` und lässt jede ZIP liegen, die ein anderes Spiel nennt. Seit
  Build 454 merkt es sich das (`mra_zips.pkl` im Frontend-Ordner) und liest
  beim nächsten Mal nur, was neu ist; das erste Lesen erledigt es, während
  du nichts drückst. Update All lädt gelöschte
  Arcade-Spiele unter Umständen wieder herunter.
- **Nicht möglich** ist es bei einem Archiv mit mehreren Spielen, bei
  DOS-Festplatten-Abbildern und bei Verknüpfungen. Dragend sagt dann,
  warum.
- Die Cover bleiben, bis du **Aufräumen** benutzt.
- **Seit Build 454 geht es fast sofort:** Dragend nimmt das Spiel aus der
  Liste, statt das System neu einzulesen. Neu gelesen wird nur noch, wenn
  sich dadurch die Ordner ändern (etwa ein Ordner mit nur noch einem Spiel)
  oder inzwischen Spiele dazugekommen sind.

## 13g. Erste Hilfe (seit Build 377)

**System → Sicherung & Hilfe → Erste Hilfe** ist für alle, die nicht wissen, was
falsch ist. Das Frontend sieht nach und zeigt eine Liste, das Schlimmste
zuerst: rot **[PROBLEM]**, gelb **[TIPP]**, grün **[OK]**. **A** zeigt zu
jedem Punkt, was zu tun ist, **B** geht zurück. **Verändert wird nichts**
– keine Datei wird verschoben, umbenannt oder gelöscht; was zu ändern
ist, sagt der Text (meist am PC oder über Update All).

Geprüft wird:

| Punkt | Was das Frontend sagt |
|---|---|
| Keine Spiele | wo MiSTer sucht (`games/<System>` auf Karte, USB, Netz) und wie die Spiele dorthin kommen |
| Spiele am falschen Ort | Ordner wie `roms`, `Spiele`, `Emulation` (oder `Games` statt `games` auf einem USB-Laufwerk mit Groß/Klein) mit Spielen darin – welche Systeme, wie viele, und: Ordner am PC in `games` umbenennen |
| Ordner falsch benannt | `games/Super Nintendo` statt `games/SNES` und Ähnliches – mit dem richtigen Namen |
| SMW-Hacks, Zelda-Randomizer (seit Build 382) | `SMW_HACKS` und `ZELDA_MSU` gehören **in** `games/SNES`. Liegen sie daneben (`games/SMW_HACKS`, auf dem USB-Stick ganz oben) → Problem, denn dort sucht niemand. Liegen sie in `SNES`, heißen aber anders (`SMW Hacks`, `Zelda Randomizer`, `ALTTPR` …) → Tipp, denn dann stehen die Spiele in der normalen SNES-Liste. Liegt der SNES_Tracker-Core auf der Karte, meldet ein Tipp außerdem Randomizer-ROMs, die lose in `games/SNES` liegen (Namen wie `ALttPR - …`, `ALttP - VT_…`, `z3r…`) – die Kategorie SNES ALTTP Tracker zeigt nur `ZELDA_MSU`. Ein Ordner `Zelda` mit den normalen Spielen ist kein Fehler |
| Arcade | `.mra` in `_Arcade`, aber kein `games/mame` – Update All mit Arcade-ROMs |
| Cover | je System eine Stichprobe von 20 Spielen: keine oder wenige Cover → am besten über Update All |
| Platz | ein Laufwerk mit weniger als 5 % frei |
| Internet | ob der MiSTer online ist (für Update All, Boxarts, RA) |
| Beschädigte Programme in Scripts (seit Build 456) | Bis Build 455 hat unser Installer Programme anderer zerstört, die in `Scripts` liegen und auf `.sh` enden (z. B. `gamesmenu.sh`, `remote.sh`, `zaparoo.sh`). Sie starten nicht mehr („Bus error“) und müssen neu heruntergeladen werden, z. B. von mrext oder Zaparoo |

Gelesen wird flach und mit Deckel (zwei Ordnerebenen, höchstens 500
Dateien je Ordner) – auch bei großen Sammlungen dauert das Sekunden. Das
Ergebnis steht zusätzlich im Log (`ERSTE HILFE:`).

**Update All im Frontend (seit Build 377):** *Cover nachladen* und
Schritt 4 der Einrichtung nennen vorher den Tipp, Boxarts, Screenshots
und Anleitungen am besten über Update All (Settings → Extra Content) zu
holen; *Miniaturen prüfen* tut es, wenn eine Kategorie gar keine Cover
hat.

## 13h. Nach dem MiSTer-Update vom 3.12.2026

Mit diesem Update kamen ein neues MiSTer-Hauptprogramm und ein neues
Linux. Zwei Dinge, die danach auffallen können:

**Seit Build 385: die Ursache gefunden – der index in der Startdatei.**
Das neue Hauptprogramm verlangt in der Startdatei (`<file … index="N">`)
genau die Nummer des Ladeeintrags, die der Core selbst vergibt (sein
`CONF_STR`: `FS1,…` → 1, `FS,…` ohne Ziffer → 0, `S0,…` → 0). Passt sie
nicht, lädt es gar nichts; früher nahm es dann einfach den ersten
Eintrag. Dragend schrieb – wie die MiSTer-Dokumentation – NES 1, SNES 0,
GBA 1, 32X 1. Richtig sind NES 0, SNES 1, GBA 0, 32X 0; nachgelesen und
berichtigt sind außerdem Lynx, ColecoVision, Game & Watch, Astrocade
(0), Jaguar (`f`, 1), 3DO und CD-i (`s`, 0). Gemerkte Einträge
(Zuletzt gespielt, Zufalls-Zock) bekommen die richtige Nummer beim Start
(Log `write_mgl: type/index …`). Die Notlösung über den RA-Core (unten)
steht deshalb ab Build 385 auf **AUS**. Super Game Boy schrieb schon die
richtige Nummer (1) – lädt er weiterhin nicht, liegt es nicht am Index.

**NES und SNES laden über das Frontend kein Spiel.** Mit dem
Hauptprogramm vom 3.12. lädt eine Startdatei (MGL) bei NES und SNES den
Core, aber nicht das Spiel; läuft nebenher ein Programm wie Dragend,
startet der MiSTer teils neu. Das OSD und der **RA-Core** (eigenes
Hauptprogramm `MiSTer_RA`) sind nicht betroffen, andere Systeme auch
nicht. **Seit Build 378 weicht das Frontend selbst aus:** Wählst du für
NES oder SNES den Standard- oder den Netplay-Core, startet es das Spiel
über den RA-Core (Log `write_mgl: UMGEHUNG ...`). Das greift, solange
*System → Spiele & Cores → Erweitert → NES/SNES über RA-Core* auf
**AUTOMATISCH** steht (bis Build 384 die Vorgabe, seit Build 385 AUS), ein RA-Core auf der Karte liegt und das
Hauptprogramm eine Fassung ab 261202 trägt (`$VER:` im Programm; ist sie
nicht zu lesen, gilt es als betroffen). Hat MiSTer den Fehler behoben,
den Punkt auf **AUS** stellen. Netplay geht über den RA-Core natürlich
nicht – das kann erst MiSTer selbst wieder ermöglichen. Die Startdatei nennt seit
Build 377 außerdem immer den genauen Core (`_Console/SNES_20260823`
statt `_Console/SNES`), damit MiSTer nicht zwischen normaler Fassung und
Netplay-Fassung wählen muss.

**L+R+Start+Select geht bei keinem System mehr.** Das neue Linux lässt
manche Pads (z. B. 8BitDo im Xbox-Modus, Name „8BitDo Ultimate Wireless /
Pro 2 Wired Controller“) über den Xbox-Treiber laufen. Der legt keinen
hidraw-Zugang an, und usbmon ist nicht eingebaut – während ein Spiel
läuft, kam dann über hidraw nichts mehr an. Auch D-Input und der
Switch-Modus halfen nicht. **Seit Build 380 liest das Frontend die
Kombination anders:** über den Tastenzustand jedes Geräts (EVIOCGKEY),
den MiSTers Sperre nicht betrifft – damit geht sie mit jedem Pad, auch im
Xbox-Modus, per Kabel, Empfänger oder Bluetooth. Erkannt werden die
Gamepad-Belegung (L, R, Select, Start – Xbox, Nintendo, die meisten
Pads) und die der „Joystick“-Klasse (Tasten 7, 8, 11, 12 – manche
D-Input-Pads). Im Log steht dann `Start+Select+L+R am Pad
(Tastenzustand, Gamepad)`. Nicht erreichbar bleibt ein Pad an **SNAC**;
dort F1 an der Tastatur oder Home → OSD → Core beenden. Der Hinweis nach
dem Spiel aus Build 377 entfällt deshalb wieder.

**Pads nach der OSD-Belegung (seit Build 395).** Hast du ein Pad im
MiSTer-OSD unter *Define joypad buttons* belegt, liest das Frontend diese
Belegung mit (`/media/fat/config/inputs/input_<Hersteller>_<Gerät>_v4.map`,
nur lesend). Davon profitieren Pads, die Select und Start nicht unter den
üblichen Nummern melden – etwa ein Empfänger im PlayStation-Classic-Modus
(„Sony Interactive Entertainment Controller“, 054c:0cda): Select, Start,
L, R, L2, R2 und die vier Aktionstasten wirken im Frontend dann so, wie
du sie im OSD festgelegt hast. Pads mit den üblichen Nummern (Xbox,
Switch, 8BitDo …) bleiben im Menü genau wie bisher. Für den Ausstieg im
Spiel nimmt das Frontend L, R, Select und Start aus der Belegung. **Liegt
dein OSD selbst auf Tasten der Kombination** (z. B. Select+Start), würde
L+R+Select+Start auch das OSD öffnen – dann gilt an diesem Pad
**L + R + Select, eine Sekunde halten**. Die *Erste Hilfe* sagt das je
Pad. Wer lieber alle vier Tasten will, legt im OSD das OSD auf „Taste
halten“. Ohne OSD-Belegung erkennt das Frontend ein PlayStation-Classic-
Pad selbst (L, R, Select, Start = Tasten 7–10).

**Pad-Tasten wie im OSD (seit Build 434).** Seit diesem Build folgt
**jedes** Pad mit OSD-Belegung ihr auch im Menü, nicht nur die Pads ohne
Select/Start. Liegt A im OSD auf der rechten Taste (Nintendo-Art, etwa bei
einem 8BitDo), bestätigt im Frontend die rechte Taste und B (unten) geht
zurück. X und Y, L2/R2 (auch als Analog-Trigger) und das Steuerkreuz kommen
ebenfalls aus der Belegung, auch dann, wenn es dort auf Tasten oder einer
ungewöhnlichen Achse liegt. Der Schalter dazu steht unter *System →
Eingabe & Sprache*: **„Pad-Tasten wie im OSD“**:

- **automatisch** (Vorgabe): an, außer du hast im Frontend schon selbst
  eingegriffen, also „Bestätigen/Abbrechen tauschen“ eingeschaltet oder
  mit *Tastenbelegung anpassen* eigene Pad-Tasten gespeichert. Dann
  bleibt es wie bisher, damit deine Einstellung nicht durcheinandergerät.
  Die Zeile zeigt, was gerade gilt: „automatisch (an)“ oder
  „automatisch (aus)“.
- **AN**: immer wie im OSD.
- **AUS**: wie bis Build 433.

Die Belegungsdatei wird nur gelesen, nie geschrieben. *Auf
Standardbelegung zurücksetzen* stellt den Schalter wieder auf
automatisch.

**Ausstieg am Pad: L+R+L2+R2 (seit Build 396).** Manche Empfänger fangen
Select-Kombinationen selbst ab: Ein 8BitDo-Empfänger im
PlayStation-Classic-Modus meldet sich bei L + R + Select (mit oder ohne
Start) ab und neu an – in diesem Moment gibt es das Pad für den MiSTer gar
nicht, keine Kombination mit Select kann ankommen. Deshalb gibt es unter
*System → Eingabe & Sprache* den Punkt **„Ausstieg am Pad“**:

- **automatisch** (Vorgabe): Pads im PlayStation-Classic-Modus nehmen
  **L + R + L2 + R2** (alle vier Schultertasten, kurz halten), alle
  anderen Pads wie bisher L + R + Select + Start.
- **L+R+Select+Start**: für alle Pads.
- **L+R+L2+R2**: für alle Pads; bei Pads mit analogen Triggern (Xbox-Art)
  zählen L2/R2 als durchgedrückt ab der Hälfte.

Liegt dein OSD auf einer der Tasten der Kombination, fällt diese Taste
weg, und die Kombination wird eine Sekunde gehalten. Die *Erste Hilfe*
nennt für jedes Pad, das nicht L+R+Select+Start nimmt, die geltende
Kombination.

**Ohne Tastatur hängen im OSD (seit Build 395 behoben).** Das Frontend
schaltet das Bild mit einem F9 um. Ohne Tastatur ging das F9 bisher an die
„Consumer Control“-Schnittstelle des Pads – die kann gar kein F9 senden,
und man blieb im OSD, während schon die Musik lief. Jetzt nimmt das
Frontend nur ein Gerät, das F9 wirklich kann; gibt es keins, legt es eine
eigene virtuelle Tastatur an („Dragend virtuelle Tastatur“). Außerdem wird
das F9 nach der Rückkehr aus einem Spiel wie beim Start nachgedrückt,
solange MiSTer noch sein Menü zeigt (Log `F9 zur Absicherung nach der
Rueckkehr`).

**Deutsche Anführungszeichen, Gedankenstriche und Pfeile** zeichnet das
Frontend seit Build 377 als `"`, `-` und `>` – vorher standen dort in
manchen Erklärungen Fragezeichen.

## 13i. Netzwerk & Bluetooth (seit Build 386)

**System → Netzwerk & Stream → Netzwerk & Bluetooth** zeigt den Stand auf einen
Blick:

- je LAN-Anschluss: verbunden oder nicht, mit IP-Adresse,
- je WLAN-Stick: Netzname, IP-Adresse und Signal (in dBm – näher an 0 ist
  besser) – oder „kein WLAN-Stick erkannt“,
- ob ein Bluetooth-Stick erkannt ist.

Darunter zwei Punkte, die **MiSTers eigene Werkzeuge** starten – wie
jedes Script auf der Konsole, danach geht es ins Frontend zurück:

- **WLAN einrichten** startet `/media/fat/Scripts/wifi.sh` (Netze
  suchen, Ländercode, Passwort, Diagnose). Fehlt es, bringt Update All
  es zurück.
- **Bluetooth-Pad koppeln** startet `btpair` – nur, wenn ein Stick
  erkannt ist. Koppeln geht auch im MiSTer-Menü mit F11 oder durch
  langes Drücken der OSD-Taste.

**Neu prüfen** liest den Stand noch einmal (etwa nach dem Einstecken
eines Sticks). Das Frontend selbst liest die WLAN-Datei nicht und
schreibt sie nicht – das macht allein MiSTers Script.

**Wenn ein Script fertig ist** (seit Build 459), erscheint unten eine Tafel
„Skript fertig – Taste drücken“; nach einem Fehler ist sie rot umrandet und
nennt den Code. Die Ausgabe des Scripts bleibt darüber stehen, bis du eine
Taste oder einen Pad-Knopf drückst. Das gilt für jedes Script, das du aus
Dragend startest.

**Menü-Taste während eines Scripts:** Unter dem Dragend-OSD legt sich dann das Menü
darüber, das Script läuft dahinter weiter. Dieselbe Taste schließt es wieder. Bei
Installation, Update und Rückfall holt Dragend das Script seit Build 486 von selbst
nach vorn, damit keine Frage verdeckt bleibt. Abschalten: leere Datei
`/media/fat/frontend/skript_vorn_aus`.

**Anmelde-Bildschirm statt Update:** Bis Build 494 konnte beim Update unter dem
Dragend-OSD nach wenigen Sekunden `login:` erscheinen. Das Update lief dahinter
weiter und startete am Ende neu. Seit Build 495 bleibt es auf dem Schirm.

## 13j. Verwaltung im Browser (seit Build 387)

Eine Seite für PC, Tablet oder Handy im Heimnetz – ohne etwas zu
installieren. Einschalten unter **System → Netzwerk & Stream → Verwaltung im
Browser** (Vorgabe AUS); die Zeile nennt dann die Adresse, z. B.
`http://192.168.178.160:8090`. Die steht auch unter *Netzwerk &
Bluetooth*.

**Was die Seite kann (erste Stufe):**

- **Spiele je System** – direkt von der Karte gelesen, wie MiSTer sie
  sucht (`games/<System>`, auf USB/Netz auch `<System>` ganz oben), mit
  Unterordner und Größe; Suchfeld.
- **▶ Am Fernseher** startet das Spiel am MiSTer – auf dem normalen Weg
  (Core-Wahl des Systems, Zuletzt gespielt, Ladebildschirm). Ein Auftrag,
  der während eines Spiels kommt, verfällt nach 30 Sekunden. ZIP-Dateien
  startet man am Fernseher aus der Liste.
- **ROMs hinzufügen** – Dateien in das Feld ziehen oder klicken; Ziel ist
  der Systemordner (fehlt er, wird `games/<System>` auf der Karte
  angelegt) oder ein Unterordner. Nur die Endungen des Systems und
  `.zip`. Gibt es die Datei schon, fragt die Seite; ersetzt wird nur auf
  Wunsch, und die alte Datei kommt dabei in den Papierkorb.
- **Löschen** legt eine ROM (mit Rückfrage) in den **Papierkorb** ihres
  Laufwerks: `<Laufwerk>/dragend_papierkorb/`. Im Reiter *Papierkorb*:
  wiederherstellen, einzeln endgültig löschen oder den Papierkorb leeren –
  beides mit Rückfrage.

Die Listen am Fernseher aktualisiert der ROM-Wächter von selbst.

**Seit Build 388 – je Spiel (Name anklicken):**

- **Cover:** das jetzige ansehen und ein eigenes hochladen (JPG oder PNG,
  bis 10 MB). Es kommt in beide Cover-Ordner (`art_hd` und `art`), damit
  es bei jeder Auflösung gewinnt; ein bisheriges Cover gleichen Namens
  wird nicht gelöscht, sondern beiseitegelegt
  (`<Name>.<Endung>.dragend_alt` – umbenennen bringt es zurück).
- **Anzeigename:** berichtigen, z. B. „Legend of Zelda, The“ → „The
  Legend of Zelda“. Die Datei auf der Karte bleibt, wie sie ist; gemerkt
  wird der Name in `/media/fat/frontend/eigene_namen.json`.
  *Dateiname verwenden* nimmt ihn wieder zurück.
- **Favorit:** der Stern (auch direkt in der Liste) – genau wie die
  Favoritentaste am Fernseher.

Das Frontend übernimmt die Änderungen sofort und zeichnet neu.

**Seit Build 389 – Reiter *Cover*:**

- **Cover je System:** wie viele Spiele, wie viele mit Cover, wie viele
  ohne – mit Balken. Gezählt wird, was auch das Frontend fände (eigene
  Cover-Ordner, gamelist, fremde Datenbanken, Basis-Spiel).
- Ein Klick auf ein System zeigt die **Spiele ohne Cover**; je Zeile
  *Bild wählen* für ein einzelnes Cover.
- **Viele Cover auf einmal:** Bilder (JPG/PNG) in das Feld ziehen. Die
  Seite ordnet sie über den Dateinamen zu – *genau* (gleicher Name wie
  die ROM) oder *ähnlich* (gleicher Name ohne Klammern und Satzzeichen,
  z. B. „Super Mario World (Europe).png“ zu „Super Mario World
  (USA).sfc“; ein Spiel ohne Cover hat dabei Vorrang). Man sieht den
  Vorschlag, kann einzelne abwählen und lädt dann alle hoch – abgelegt
  wie beim Einzel-Cover.
- **Fehlende am MiSTer laden** startet den Boxart-Download
  (`mister_boxart.py`) für dieses eine System im Hintergrund – mit der
  Cover-Größe der jetzigen Auflösung (CRT oder HDMI), lädt nur, was
  fehlt. Den Fortschritt zeigt die Seite; danach übernimmt das Frontend
  die neuen Cover von selbst. Es läuft immer nur ein Download. Für
  Systeme ohne Datenbank (z. B. SMW-Hacks, Tracker, Game & Watch) gibt
  es den Knopf nicht – dort Cover hochladen.

**Seit Build 390 – Reiter *Miniaturen*:** das, was *Miniaturen
vorbereiten* am MiSTer stundenlang rechnet, erledigt der Browser – auf
einem PC meist in Minuten.

1. **Auftrag am MiSTer erstellen** – das Frontend stellt zusammen,
   welche Miniaturen fehlen (dasselbe wie der Menüpunkt *Miniaturen-
   Auftrag für PC schreiben*; am Fernseher zu sehen, läuft gerade ein
   Spiel, danach). Er gilt für die jetzige Betriebsart (CRT oder HDMI)
   und Einstellung (weich oder scharf verkleinert).
2. **Start** – die Seite holt die Cover, rechnet in mehreren
   Hintergrund-Arbeitern und lädt die fertigen Miniaturen hoch.
   Fortschritt, Tempo und Restzeit stehen darunter; **Anhalten** verliert
   nichts, ein neuer *Start* macht beim Rest weiter.
   Seit Build 413 gehen die fertigen Miniaturen **in Paketen** zum
   MiSTer (bis zu 48 Stück oder 4 MB je Anfrage, zwei Pakete gleichzeitig
   unterwegs, über eine offen gehaltene Verbindung) – statt einer Anfrage
   je Miniatur. Der MiSTer liest den Auftrag dann einmal je Paket statt
   für jedes Bild; geprüft wird weiterhin jede Miniatur einzeln.

Die Seite muss dabei offen bleiben. Bei PNG- und `.art`-Covern ist das
Ergebnis bitgenau dasselbe, das der MiSTer rechnen würde; JPEG-Cover
dekodiert der Browser selbst (wie beim PC-Werkzeug nicht bitgleich, aber
in derselben Größe – der MiSTer verkleinert JPEG beim Dekodieren). Der
MiSTer prüft jede Miniatur, bevor er sie ablegt: nur unter einem
Schlüssel aus dem Auftrag, nur mit genau den Maßen, die er selbst
ablegen würde, und nur in den Miniaturen-Zwischenspeicher.

**Seit Build 393 – Arcade:** im Reiter *Cover* steht auch **Arcade** –
mit den Spielen aus den `_Arcade`-Ordnern (die `.mra`, Name ohne
Datumsstempel, Verknüpfungen aus `_Organized` zählen nicht doppelt).
Cover hochladen und *Fehlende am MiSTer laden* gehen dort genauso;
starten, umbenennen und löschen nicht – Arcade-Spiele startet man am
Fernseher. Ein eben gesetztes Cover zählt jetzt sofort mit.

**Seit Build 389 – Reiter *Statistik*:** Spielzeit gesamt, Starts,
gespielte Spiele und Systeme; ein Balken je Tag der letzten 30 Tage; am
längsten gespielt und am häufigsten gestartet (je zehn); Spielzeit je
System und das Jahr im Rückblick. Die Zahlen sind dieselben wie am
Fernseher – die Seite liest sie nur.

**Seit Build 412 – Reiter *Farben*:** das eigene Farbschema mit
Farbwählern, Vorschau, Kontrast-Warnung, Export und Import (siehe 8g-2).

**Sicherheit:**

- nur aus dem Heimnetz erreichbar (private Adressen), nur unter der
  IP-Adresse oder einem Namen des Heimnetzes;
- fremde Webseiten können über deinen Browser nichts auslösen (jede
  Änderung braucht einen eigenen Kopf, den nur die Seite selbst setzt);
- **Browser-PIN** (darunter im Menü): wählen lost vier Ziffern aus, die
  dort stehen; der Browser fragt einmal danach. Fünf falsche Versuche
  sperren eine Minute. Nochmal wählen schaltet die PIN aus;
- nur Dateien in den Systemordnern mit den Endungen des Systems –
  Zugangsdaten (RetroAchievements, ScreenScraper, WLAN) liegen dort nicht
  und werden nie berührt.

## 13j-2. Handy-Seite: suchen und starten (seit Build 490)

**System → Netzwerk & Stream → Handy-Seite** zeigt einen QR-Code und die Adresse. Mit
der Kamera des Handys scannen, fertig. Installiert wird nichts. Die Seite gehört zur
Verwaltung im Browser: Ist die aus, fragt Dragend, ob es sie einschalten soll. Es gelten
dieselbe PIN und derselbe Schutz (nur im Heimnetz). Das Handy merkt sich die PIN.

- **Suchen:** ein Wort oder mehrere, die Reihenfolge ist egal. Gefunden wird, was auch am
  Fernseher in den Listen steht, samt **Arcade**, *Hybrid & Ports* und **gezippten ROMs**.
  Ausgeblendetes fehlt auch hier. Mit der Auswahl darunter blätterst du durch ein System.
- **Favoriten**, **Zuletzt** und **Zufall** als Knöpfe.
- **Spiel antippen:** Das Fenster fragt, was sonst der Fernseher fragt: normaler Core oder
  RA-Core, welche Disc, *Weiterspielen* an der gemerkten Stelle oder von vorn. Dazu der
  Stern für die Favoriten.
- **Läuft schon ein Spiel,** steht es unten. Startest du ein anderes, wird es beendet, wie
  mit Start + Select + L + R (die Stelle fürs Weiterspielen wird dabei gemerkt, wo das
  geht). *Beenden* führt zurück ins Menü. Was du nicht im Spiel gespeichert hast, ist
  sonst weg.

Nach dem Start von Dragend dauert die erste Suche bei großen Sammlungen einen Moment.
Steht am Fernseher noch ein Fenster offen, startet das Spiel erst, wenn es zu ist, nach
60 Sekunden gar nicht mehr. Die Seite sagt es dann. Arcade-Fassungen stehen einzeln in
der Liste. Den Netplay-Core wählst du weiter am Fernseher.

## 13k. Dragend PC – das Zusatzprogramm für Windows (seit Build 391)

Was die Verwaltung im Browser kann, als eigenes Programm – und dazu ein
paar Dinge, die ein Programm besser kann. Schritt für Schritt mit Bildern:
[Dragend mit dem PC einrichten (PDF)](Dragend_mit_dem_PC.pdf). Das Nötigste
auf zwei Seiten: [Kurzanleitung (PDF)](Dragend_Kurzanleitung.pdf).

**Herunterladen:** [Dragend-PC.exe im eigenen Release pc-v2.9](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9) (unter *Releases* das mit „pc-v“ im Namen – nicht das Release von Dragend selbst) – eine
einzelne Datei, keine Installation. Windows warnt beim ersten Start
womöglich („unbekannter Herausgeber“): *Weitere Informationen →
Trotzdem ausführen*. Ohne EXE (auch auf dem Mac): im Ordner
`pc_tools` `python3 dragend_pc.py` (dazu `pip install pillow
tkinterdnd2 customtkinter==5.2.2`), unter Windows `starten_pc.bat`.

**Linux (Beta, seit Dragend PC 2.9):** im selben Release liegt
`Dragend-PC-Linux.tar.gz`. Entpacken, `./Dragend-PC` starten, installiert wird
nichts. Gebraucht wird ein 64-Bit-PC mit grafischer Oberfläche, etwa ab Ubuntu
22.04. Eine SD-Karte vorher einhängen, zum Beispiel im Dateimanager öffnen: Das
Programm sucht unter `/media`, `/run/media` und `/mnt`. *Neue Karte vorbereiten*
mit Mr. Fusion gibt es unter Linux nicht. Einstellungen und Gemerktes liegen in
`~/.config/dragend-pc`. Diese Fassung ist neu und noch kaum erprobt, Fehler bitte
auf GitHub melden.

**Neu einrichten – Dragend auf die SD-Karte (seit Dragend PC 1.7):** Seite
*Einrichten*, dafür muss Dragend noch nicht laufen.
1. MiSTer ausschalten und seine SD-Karte in den PC stecken. Der MiSTer muss
   schon einmal eingerichtet sein. Eine leere Karte macht *Neue Karte
   vorbereiten* fertig (siehe unten).
   Das Programm nimmt nur Karten, auf denen es das Hauptprogramm, den
   Menü-Core und das Linux des MiSTer findet.
2. Einstellungen wählen: Sprache, Uhrzeit dieses PCs, Autostart, *Verwaltung im
   Browser* (auf Wunsch mit PIN), Bewertungen, und ob die Einrichtung am
   Fernseher entfällt.
3. **Dragend auf die Karte bringen.** Es lädt das Paket von GitHub (rund 70 MB)
   und kopiert es. Ohne Internet: *Paket von der Festplatte …* mit der ZIP von
   GitHub (*Code → Download ZIP*).
4. Karte in Windows auswerfen, in den MiSTer stecken, einschalten. Der erste
   Start dauert etwas länger. Danach findet *Suchen* den MiSTer.

Liegen Spielstände auf der Karte, bietet das Programm seit 1.9 vor dem Einrichten
eine Sicherung auf den PC an. **Sichern, dann einrichten** macht beides
nacheinander. Wird die Sicherung nicht fertig, richtet es auch nichts ein.

Hier wird nie formatiert. Spiele, Spielstände, `MiSTer.ini` und WLAN-Zugang bleiben,
wie sie sind. In `linux/user-startup.sh` kommt eine Zeile dazu, die alte
Fassung liegt daneben als `user-startup.sh.dragend_backup`. Bricht es ab,
startet der MiSTer wie bisher, und ein neuer Lauf macht weiter. Ist Dragend
schon auf der Karte, ändert das Programm nichts: Updates macht Dragend am
MiSTer selbst.

**Neue Karte vorbereiten (seit Dragend PC 2.0, nur Windows):** Seite
*Einrichten*, *Noch gar kein MiSTer auf der Karte?* Das Programm lädt Mr. Fusion
und schreibt es auf die Karte. **Dabei wird die ganze Karte gelöscht.**
1. Karte in den PC stecken und auswählen. Zu sehen sind nur SD-Karten und
   USB-Sticks, nie die Festplatten des PCs, dazu, was jetzt darauf liegt.
2. Findet das Programm Spielstände, ist der Haken für die Sicherung auf den PC
   schon gesetzt. Wird sie nicht fertig, bleibt die Karte, wie sie ist. Spiele
   und Cover sind nicht in der Sicherung.
3. Zum Bestätigen `LÖSCHEN` eintippen. Windows fragt nach der Erlaubnis. Danach
   schreibt das Programm, liest alles zurück und vergleicht.
4. Karte in den MiSTer, einschalten und warten, bis das MiSTer-Menü kommt. Dann
   die Karte wieder in den PC und Dragend darauf bringen, wie oben.

**Cover und Miniaturen auf der SD-Karte (seit Dragend PC 1.7):** Seite
*SD-Karte*. Der PC macht damit in Minuten, wofür der MiSTer Stunden braucht, und
der MiSTer muss dabei nicht laufen.
1. MiSTer ausschalten, SD-Karte in den PC. Dragend muss schon darauf sein, in
   derselben Fassung wie auf GitHub. Sonst erst am MiSTer aktualisieren.
2. Liegen die Spiele auf einer USB-Platte, diese auch anstecken und bei *Spiele
   auf USB-Platte* wählen. Auf die Platte wird nichts geschrieben.
3. **Miniaturen auf die Karte rechnen.** Mit dem Haken *Fehlende Cover vorher
   laden* holt das Programm die Cover aus derselben Quelle wie der MiSTer.
4. Karte in Windows auswerfen und zurück in den MiSTer.

Vorhandene Cover und Miniaturen bleiben. *Anhalten* geht jederzeit, ein neuer
Lauf macht weiter. 300 MB bleiben auf der Karte frei. Gerechnet wird für HDMI in
1080p. Die kleinen Bilder für eine Röhre rechnet weiter der MiSTer. Seit 1.8
belegen die Miniaturen weniger als die Hälfte des Platzes und laden schneller,
übers Netz ab Build 476.

**Sicherung auf den PC (seit Dragend PC 1.7):** ebenfalls auf der Seite
*SD-Karte*. **Jetzt sichern** legt eine ZIP im Ordner *Dokumente →
Dragend-Sicherung* an, einen anderen Ordner wählt *Ordner …*. Darin sind
Spielstände und Savestates, die Tasten und Einstellungen des MiSTer und Dragends
eigene Sicherung (Favoriten, Spielzeiten, Einstellungen). Zugangsdaten bleiben
draußen: RetroAchievements, WLAN, Netplay-Schlüssel, OBS und Discord.

**Spielstände zurückbringen …** kopiert aus so einer ZIP nur, was auf der Karte
fehlt. Einen vorhandenen Spielstand überschreibt das Programm nie. Dragends
Einstellungen legt es auf die Karte, zurückgespielt werden sie am MiSTer unter
*System* mit der *Sicherung*. `MiSTer.ini` und Tasten schreibt es nicht zurück,
sie liegen in der ZIP zum Nachsehen.

**Dasselbe übers Netz (seit Dragend PC 1.9):** Ist der MiSTer verbunden, steht er
auf der Seite *SD-Karte* mit in der Auswahl. *Jetzt sichern* und *Spielstände
zurückbringen …* laufen dann übers Netz, die Karte bleibt im MiSTer. Dafür
braucht er Build 477.

**Karte prüfen (seit Dragend PC 1.9):** der Knopf auf der Seite *SD-Karte*. Das
Programm sieht nach, ob Platz frei ist, ob Dragend von selbst startet und aktuell
ist, ob eine Datei fehlt oder beschädigt ist und wie viele Spiele noch kein Cover
haben. Dateien und Cover lassen sich nur vergleichen, wenn auf der Karte derselbe
Build ist wie auf GitHub. Geändert wird nichts.

**Mein MiSTer (seit Dragend PC 1.9, Build 477):** Eigene Seite mit den Laufwerken
des verbundenen MiSTer und ihrem freien Platz. *Spiele und Cover zählen* zeigt je
System, wie viele Spiele da sind, wie vielen ein Cover fehlt und auf welchem
Laufwerk sie liegen. Ein Doppelklick auf ein System öffnet seine Cover.
*Fehlerbericht holen …* speichert den Fehlerbericht des MiSTer als ZIP auf dem PC,
Passwörter und Schlüssel sind darin geschwärzt.

**Dateien auf dem MiSTer (seit Dragend PC 2.0, Build 478):** *Mein MiSTer →
Dateien …* zeigt SD-Karte, USB-Platte und Netzlaufwerk. Ein Doppelklick öffnet
einen Ordner.
- *Auf den PC holen …* kopiert Dateien und ganze Ordner. Am PC wird nichts
  ersetzt, Gleichnamiges bekommt eine Nummer.
- Hinauf geht es mit *Dateien hinauf …*, *Ordner hinauf …* oder durch Ziehen ins
  Fenster. Gibt es eine Datei dort schon, fragt das Programm. Die alte kommt in
  den Papierkorb.
- *Umbenennen …* ändert nur diese Datei. Cover und Spielstand eines Spiels
  behalten ihren Namen und gehören dann nicht mehr dazu.
- *In den Papierkorb* geht bis 500 Dateien auf einmal. Zurück kommen sie unter
  *Papierkorb*, oben links in der Auswahl.
- Auf eine USB-Platte mit NTFS schreibt der MiSTer langsam: gemessen 0,6 MB je
  Sekunde, auf die SD-Karte 10 MB. Eine CD mit 600 MB braucht so rund eine
  Viertelstunde. Für viele große Spiele die Platte lieber direkt an den PC hängen.

**Gesperrt** sind Dateien mit Zugangsdaten und der Ordner `linux`. Dragend, Cores,
`MiSTer.ini`, `config` und alles, was lose oben auf der Karte liegt, lassen sich
holen, aber nicht ändern. Die Ordner `games`, `saves` und `savestates` selbst
bleiben, ihr Inhalt ist frei. Ganz ausschalten: die leere Datei
`/media/fat/frontend/pc_dateien_aus` anlegen.

**update_all vom PC (seit Dragend PC 2.0, Build 478):** *Mein MiSTer → update_all …*
startet es auf dem MiSTer. Der Text vom Fernseher steht auch im Fenster, die
Knöpfe darunter wirken wie die Tasten dort. Am MiSTer muss Dragends Spieleliste
zu sehen sein, nicht ein Spiel. update_all kann den MiSTer danach neu starten.
Dann reißt die Verbindung kurz ab, das Fenster sagt es und meldet sich wieder.

**Dragend Town (seit Dragend PC 1.9):** Adresse der Town und Spitzname eintragen,
wählen, was andere sehen, **Anmelden**. Der Zugang landet auf dem verbundenen
MiSTer oder auf einer Karte mit Dragend. *Town-Fenster öffnen* zeigt in einem
eigenen kleinen Fenster, wer da ist und was zuletzt passiert ist, unten schreibt
man mit. Es bleibt offen, wenn Dragend PC zugeht.

**Neue Fassungen (seit Dragend PC 1.7):** Beim Start fragt das Programm einmal
GitHub, ob es selbst oder Dragend auf dem MiSTer veraltet ist, und zeigt das
links unten. Es lädt nichts von allein. Abschalten: Haken oben rechts auf der
Seite *Einrichten*.

**Verbinden:** am MiSTer *System → Netzwerk & Stream → Verwaltung im Browser*
einschalten. Im Programm **Suchen** – es findet den MiSTer im Heimnetz
von selbst (zuerst unter dem Namen „MiSTer“, dann im Netz dieses PCs) –
oder die Adresse eintragen und **Verbinden**. Ist am MiSTer eine
Browser-PIN gesetzt, fragt das Programm einmal danach und merkt sie
sich. Kein SSH, kein Root-Passwort: das Programm darf genau das, was
die Webseite darf.

**Miniaturen:** *Auftrag am MiSTer erstellen*, dann *Start*.
Gerechnet wird auf allen Kernen des PCs, bei PNG- und `.art`-Covern
bitgenau wie am MiSTer (JPEG wie beim Browser: gleiche Größe). Der
Fortschritt steht im Fenster, im Fenstertitel und – unter Windows – im
Symbol in der Taskleiste. **Anhalten** verliert nichts.

**Alles in einem Durchgang (seit Build 416, Dragend PC 1.3):** auf der
Seite *Miniaturen* der Knopf **Cover laden und Miniaturen rechnen**. Der
PC
1. sucht in allen Systemen die Spiele ohne Cover – dieselben, für die
   auch *Cover nachladen* am MiSTer laden würde (ohne Beta, Hacks und
   rein japanische Fassungen, je Spiel die beste Region),
2. holt die Cover selbst, aus denselben Quellen (seit 2.9 erst der
   Webhost von Dragend, dann Libretro, dann GitHub) und mit derselben Zuordnung wie
   der MiSTer,
3. legt sie als **JPEG** ab, und zwar nur im Cover-Ordner der jetzigen
   Betriebsart (HDMI `art_hd`, CRT `art`) – der MiSTer legt beim eigenen
   Download das PNG **und** eine JPEG-Arbeitskopie ab, hier landet nur
   das JPEG; durchsichtige PNG bleiben PNG,
4. lässt das Frontend den Miniaturen-Auftrag erstellen (am Fernseher zu
   sehen) und
5. rechnet gleich die Miniaturen – die eben geladenen Bilder hat er noch
   im Speicher.

Der MiSTer rechnet dabei nichts. Am Ende steht, wie viele Cover geladen
wurden, wie viele es bei libretro nicht gibt, wie viel Platz das JPEG
gespart hat und wie viele Miniaturen neu sind. Ein zweiter Lauf lädt nur
noch, was inzwischen fehlt. **Am MiSTer selbst bleibt alles wie
bisher:** *Cover nachladen* und *Miniaturen vorbereiten* gibt es
weiter, auch für alle ohne PC. Braucht Dragend ab Build 417 auf dem
MiSTer – ein älteres sagt das Programm gleich. Gesucht wird in kurzen
Teilen (seit Build 417 und Dragend PC 1.4), damit das Frontend am Fernseher dabei
bedienbar bleibt.

**Aussehen (seit Build 393):** dunkel, in den Farben des Dragend-Logos;
links die Leiste mit Logo und den Bereichen *Einrichten, SD-Karte, Mein MiSTer,
Miniaturen, Cover, ROMs, Statistik, Bewertungen, Anleitungen & Tests, Erfolge,
Streamer, Dragend Town*, unten die Verbindung. Das Programm trägt das
Drachen-Emblem als Symbol (EXE, Fenster, Taskleiste).

**Cover:** System wählen (auch **Arcade**); oben drei Kacheln – Spiele,
mit Cover, fehlen. Darunter links die Liste **Ohne Cover** mit jedem
Spiel, dem noch eines fehlt: *Bild wählen …* anklicken oder ein Bild
direkt auf die Zeile ziehen – es kommt sofort an, die Zahlen zählen
mit. Rechts für viele auf einmal: einen Ordner mit Bildern (auch mit
Unterordnern) auf das Feld ziehen – oder *Ordner wählen*. Die Bilder werden über den Dateinamen zugeordnet
(*genau* / *ähnlich*, wie in 13j); per Klick auf eine Zeile kommt der
Haken weg oder dazu, dann *Ausgewählte hochladen*. Ein Dateiname, der in
mehreren Unterordnern vorkommt, zählt einmal.

**Fehlende Cover laden (seit Dragend PC 2.9):** Oben auf der Seite *Cover*.
*Fehlende laden* holt am PC die fehlenden Cover des gewählten Systems und rechnet
gleich die Miniaturen dazu, *Alle Systeme* macht das für die ganze Sammlung. Am
Fernseher sind die neuen Bilder danach sofort da. Die Miniaturen brauchen Dragend ab
Build 499. Hat ein älteres Dragend sie nicht angenommen, rechnet der MiSTer sie selbst,
das steht dann da. *Am MiSTer laden* startet wie bisher den Boxart-Download auf dem
MiSTer, zum Beispiel wenn der PC danach ausgehen soll. *Bilder & PDFs …* holt auch
Screenshots, Titelbilder und Anleitungen (siehe unten).

**Vorhandene Cover tauschen (seit Dragend PC 1.9):** Über der Liste auf *Alle
Spiele* umschalten, auf Wunsch suchen, dann ein Doppelklick auf das Spiel. Ein
Fenster zeigt links das jetzige Cover und rechts das neue, sobald du ein Bild
gewählt oder hineingezogen hast. *Übernehmen* setzt es, *Altes zurückholen* macht
es rückgängig. Das alte Bild bleibt mit der Endung `.dragend_alt` auf dem MiSTer
liegen.

**Namen kopieren (seit Build 394):** Zeilen der Liste *Ohne Cover*
markieren (Strg/Umschalt für mehrere, Strg+A für alle), dann **Strg+C**
– oder die rechte Maustaste: *Name kopieren*, *Dateiname kopieren*,
*Alle Namen kopieren*. In der Zwischenablage steht ein Name je Zeile,
z. B. zum Suchen nach Covern. In der ROM-Liste geht das genauso.

**Streamer (seit Dragend PC 2.1):** die wichtigsten Schalter des Stream-Overlays
(Abschnitt 12), sobald das Programm mit dem MiSTer verbunden ist. Tasten-Anzeige,
Timer, Todeszähler und die Bedienung am Pad ein- und ausschalten, seit 2.4 auch *Nur
ein Pad zeigen* (ab Build 482) und *SNAC-Pads (Beta)* (ab Build 481). Wählen, ob der
Timer von Hand oder mit dem Spiel läuft, den Twitch-Kanal für die Abstimmung
eintragen, Timer und Tode bedienen. Alles wirkt sofort. *Auf null* fragt beim ersten
Druck nach. *Adresse für OBS kopieren* legt die Adresse des Overlays in die
Zwischenablage. Ecken, Größen, Farben und den Szenenwechsel in OBS öffnet
*Einstellen im Browser*.
Am MiSTer muss *System → Netzwerk & Stream → Stream-Overlay* an sein, nötig ist
Dragend ab Build 473. Nach dem Einschalten Dragend neu starten.

**Erfolge (seit Dragend PC 2.2, Build 480):** links alle Spiele, die du mit
RetroAchievements gespielt hast, mit Fortschritt. Suchen und sortieren geht nach
zuletzt gespielt, Fortschritt oder Name. Rechts die Erfolge des gewählten Spiels
mit Icon, Punkten und Datum. *Alle*, *Geschafft* und *Nicht geschafft* filtern.
Oben rechts wechselst du zwischen *Softcore* und *Hardcore*, dann zählen auch
Prozente und Filter danach. Im Softcore haben Erfolge, die du im Hardcore
geschafft hast, einen goldenen Rahmen. *Im Browser ansehen* öffnet das Spiel bei
RetroAchievements.
Die Daten holt der MiSTer mit dem Zugang aus Abschnitt 8k. Name und Schlüssel
bleiben dort, das Programm bekommt nur die Listen. Die Icons kommen vom MiSTer,
fehlende holt der PC bei RetroAchievements und merkt sie sich.

**Anleitungen & Tests (seit Dragend PC 2.2, Build 480):** System wählen, Spiel
suchen, auf Wunsch *Nur mit Anleitung*. *Anleitung öffnen* (oder ein Doppelklick)
holt die Anleitung vom MiSTer und zeigt sie im PDF-Programm des PCs. Es sind
dieselben wie am Fernseher (Abschnitt 8s-3), am einfachsten kommen sie über Update
All auf die Karte. Die geholten Dateien liegen im Temp-Ordner und verschwinden nach
sieben Tagen.
*Heft-Tests im Browser* öffnet das Spiel bei kultboy.com. Das geht im Browser und
nicht im Programm, weil die Seite Programme abweist (Abschnitt 8j-3).

**Bilder & Anleitungen laden (seit Dragend PC 2.7, Build 498):** der Knopf *Bilder &
PDFs …* auf den Seiten *Cover*, *ROMs* und *Anleitungen & Tests*. Cover, Screenshots,
Titelbilder und Spielanleitungen kommen aus denselben Sammlungen wie bei Update All
([chipster6502](https://github.com/chipster6502) und
[ajgowans](https://github.com/ajgowans)), nur wählst du hier selbst aus.
- **Für ein einzelnes Spiel:** links das Spiel anklicken. Rechts steht der Vorschlag mit
  Vorschau. Passt er nicht, suchst du unter *Anderen Eintrag suchen* selbst. *Nur das
  laden* holt die gewählte Art, *Alles für dieses Spiel* alle vier. War das Spiel auf der
  Seite schon markiert, ist es gleich gewählt.
- **Für mehrere Systeme (seit 2.8, Dragend ab Build 499):** *Alle Systeme* zeigt jedes
  System in einer Zeile, ähnlich wie *Extra Content* bei Update All. Du siehst, wie viele
  Spiele schon ein Cover, einen Screenshot, ein Titelbild oder eine Anleitung haben, und in
  Klammern, wie viele dazukommen können. Kreuze an, was du möchtest. Ein Klick auf den
  Namen nimmt die ganze Zeile, einer auf die Überschrift alle Systeme. Darunter stehen
  *Vorher* und *Nachher* samt freiem Platz auf der Karte, dann *Angekreuztes laden*.
- **Für ein System:** unten ankreuzen, was du möchtest, dann *Fehlendes laden*. *Meine
  Spiele* holt nur, was zu deinen Spielen passt, *Ganze Sammlung* alles. Vorher steht da,
  wie viele Dateien es sind und wie viel Platz sie belegen. Auf der Karte ist das deutlich
  mehr als die Dateien selbst, weil jedes kleine Bild einen ganzen Block belegt.

In der Liste heißt ✓ vorhanden, ↓ ladbar und – nicht im Angebot. Geladen wird nach
`/media/fat/docs`, an dieselbe Stelle wie bei Update All. Es kommt nur dazu, was fehlt:
Vorhandene Dateien werden nie überschrieben, gelöscht oder umbenannt. *Anhalten* geht
jederzeit, ein neuer Lauf macht weiter. Die Anleitungen kommen von archive.org und
brauchen oft 10 Sekunden und mehr je Stück. Nichts gibt es dort für Nintendo DS, C64,
Amiga, Amstrad CPC und DOS, Anleitungen auch nicht für Arcade. Ausschalten am MiSTer: die
leere Datei `/media/fat/frontend/pc_dateien_aus`, sie sperrt auch *Dateien auf dem
MiSTer*.

**Miniaturen gleich mit (seit Dragend PC 2.8, Build 499):** Lädst du Cover nach, tauschst
eines aus oder holst es hier, rechnet der PC die Miniaturen dazu sofort. Am Fernseher ist
das neue Bild dann ohne Wartezeit da. Das gilt für die Größen, die Dragend am Fernseher
gerade benutzt. Der große Lauf auf der Seite *Miniaturen* bleibt für die ganze Sammlung.

**Auswahllisten mit dem Mausrad (seit Dragend PC 2.8):** Lange Listen, etwa die der
Systeme, blätterst du mit dem Mausrad. Ein Buchstabe springt zum ersten passenden Eintrag.

**Gemerkte Listen (seit Dragend PC 2.3):** *Cover*, *ROMs* und *Anleitungen &
Tests* lesen jedes System nur einmal vom MiSTer. Danach steht die Liste sofort da,
auch beim nächsten Start des Programms. Neben *Neu einlesen* steht, von wann sie
ist. Hochladen, Löschen, neue Cover und Änderungen unter *Dateien auf dem MiSTer*
übernimmt das Programm selbst. Nach einem Update All im Programm, nach einem neuen
Build und wenn eine Platte dazukommt, liest es neu. Kommen Spiele auf anderem Weg
auf den MiSTer, hilft *Neu einlesen*.

**Sprache:** Beim ersten Start gilt die Sprache von Windows. Beim Verbinden
übernimmt das Programm die Sprache, die in Dragend eingestellt ist, zu sehen ab dem
nächsten Start.

**ROMs patchen (seit Dragend PC 2.0):** auf der Seite *ROMs* der Knopf *ROM
patchen …*. Eigenes Spiel und Patch wählen (IPS, UPS oder BPS, auch in einer
ZIP), *Patch anwenden*. Heraus kommt eine neue Datei, das Original bleibt. Bei UPS
und BPS prüft das Programm, ob Spiel und Patch zusammengehören, bei IPS geht das
nicht. *Weiter zum Hochladen* schickt das Ergebnis auf den MiSTer.

**ROMs:** links stehen die ROMs des gewählten Systems (seit Build 394)
– mit Suchfeld; *▶ Am Fernseher* (oder Doppelklick) startet das Spiel
am MiSTer, *In den Papierkorb* legt es mit Rückfrage in den Papierkorb
des Laufwerks (wiederherstellen im Browser, Reiter *Papierkorb*).
ZIP-Dateien startet man am Fernseher aus der Liste. Rechts das
Hinzufügen: System und Zielordner wählen, auf Wunsch einen
Unterordner. Dateien oder ganze Ordner auf das Feld ziehen – die
Unterordner bleiben erhalten (aus `Sammlung/A-E/x.sfc` wird
`<Ziel>/<Unterordner>/A-E/x.sfc`). Nur die Endungen des Systems (samt
`.zip`, die Liste kommt vom MiSTer); der Rest wird gezählt und bleibt draußen. Was am MiSTer schon
liegt, wird gar nicht erst gesendet – außer *Vorhandene ersetzen* ist
angehakt, dann kommt die alte Datei in den Papierkorb.

**Statistik:** Kacheln (Spielzeit, Starts, Spiele, Systeme), ein
Balken je Tag der letzten 30 Tage, am längsten gespielt, am häufigsten
gestartet, Spielzeit je System.

**Bewertungen:** deine eigenen Wertungen (Abschnitt Wertungen) im
Heft-Stil – vorne eine kleine Miniatur des Covers (seit Build 394; ohne
Cover bleibt das Feld leer), dann der Kasten mit dem Spielspaß (rot:
Hit, lila: Klassiker, grün: Gurke), dazu System, Spielzeit, Kurzfazit und die Einzelwerte.
Sortieren nach Wertung, Name, System oder Spielzeit. Nur ansehen –
gewertet wird weiter am Fernseher. Sind die Wertungen am MiSTer
ausgeschaltet, steht das dort.

**Schließen während eines Laufs:** das Programm fragt – *Ja* rechnet
minimiert weiter, am Ende blinkt es in der Taskleiste und meldet
„Fertig“; *Nein* hält an und beendet.

**Frontend zu alt?** Das Programm fragt den MiSTer nach seinem Build.
Ist das Frontend dort älter als das Programm, steht unten in der Leiste
„Frontend am MiSTer bitte aktualisieren“, und Bereiche, die es noch
nicht kennt, sagen das – dann am MiSTer *Scripts → Frontend Install*
noch einmal ausführen (Einstellungen bleiben).

Gespeichert werden nur Adresse, Sprache und (falls gesetzt) die PIN, in
`%APPDATA%\Dragend-PC\einstellungen.json` (Linux/Mac:
`~/.config/dragend-pc/`).

## 14. Bekannte Grenzen

- Die ROM-Suche geht beliebig tief. Ob sich etwas geändert hat, prüft
  Dragend aus Tempogründen aber nur in der obersten Ordnerebene je System
  und in den Ordnern, die du geöffnet hast (Abschnitt 8h-9). Hast du nur
  etwas tief in einem Unterordner geändert, dann einmal *System → Spiele & Cores →
  Spieleliste neu einlesen*.
- Arcade zeigt Infos aus den MRA-Dateien; Boxart geht ebenfalls (siehe
  Abschnitt 6, mister_boxart.py lädt sie automatisch mit).
- Menü nur auf einem Video-Ausgang gleichzeitig sichtbar (technische
  Grenze des MiSTer-Scalers, keine Frontend-Einschränkung).
- Pads an **SNAC** sieht Linux nicht. Dort bringt Start+Select+L+R nicht
  zurück ins Frontend; es bleiben F1 oder Esc an der Tastatur und MiSTers
  eigenes Menü (Abschnitt 4).
- Die eigene Tastenbelegung erfasst nur diskrete Tasten (Tastatur-
  Tasten und Gamepad-Buttons); ein D-Pad, das als Analogachse
  ankommt, funktioniert bereits nativ und wird beim Assistenten
  automatisch übersprungen statt umbelegt.
- Die geheimen Cheat-Codes (Abschnitt 8n) funktionieren bewusst
  nur per angeschlossener Tastatur, nicht per Gamepad - im Hauptmenü
  haben "OK"/"Zurück" auf einem Pad immer eine echte Wirkung
  (Kategorie betreten bzw. Beenden-Dialog), ein Code könnte dadurch
  nie vollständig eingegeben werden.

---

## 15. Startoptionen

Das Frontend wird normalerweise ohne Optionen gestartet (Autostart oder
`Scripts -> Frontend`). Für Diagnose und Vorführung gibt es vier:

| Option | Was sie tut |
|---|---|
| `--show` | Sagt, **was drin ist, wie es eingestellt ist und wie schnell es läuft** — als Datei in `/tmp/dragend_show.txt` und auf der Konsole; seit Build 345 läuft danach auf dem Bildschirm die **Vorführung** (siehe `--demo`), mit den eben gemessenen Zahlen. Der schnellste Weg, einen Zustand zu melden, ohne per SSH zu suchen |
| `--bench` | Eine **feste, wiederholbare Messung** über alle Zeichenwege; Bericht auf dem Bildschirm und in `/tmp/dragend_bench.txt`. Seit Build 308 **drückt der Bench auch selbst** (Abschnitt M): 5 bis 8 Tastendrücke hoch/runter im Wechsel, über denselben Eingabeweg wie ein echtes Pad — damit steht schwarz auf weiß, was beim schnellen Tippen passiert. Seit Build 319 misst er **jede Ansicht** (sechs auf der Hauptseite, vier in der Spieleliste) und nennt je Ansicht neben dem Mittelwert auch **Median, langsamsten Schritt und die Zahl der Vollbild-Flips** — ein einzelner Hänger verschwindet damit nicht mehr im Durchschnitt. Seit Build 320 nennt Abschnitt L jedes Eingabegerät **beim Namen** (samt der übersprungenen Bewegungssensoren), Abschnitt N misst die **Speicherbereinigung** und Abschnitt O die **Listenansicht mit Cover bei gehaltener Taste** — vorher gegen jetzt. Seit Build 321 misst Abschnitt P die **Vorarbeit nach dem Start** (wie lange ein Druck hineinfallend höchstens wartet), und Abschnitt L zählt, wie oft der Kernel Eingaben **verworfen** hat. Seit Build 323 misst Abschnitt Q das **Durchblättern der Hauptseite**, wenn das Fenster mitwandert. Seit Build 343: Abschnitt R misst das **Öffnen der größten Kategorie**, Abschnitt S die **Rückkehr aus einem Spiel** und Abschnitt T den **Speicher** (nach dem Start, Spitze, während eines Spiels). Die Rückkehr misst das Frontend bei jedem echten Spiel selbst und merkt sich die letzten 20 in `/media/fat/frontend/rueckkehr_zeiten.json`; im Log steht je Rückkehr eine Zeile `RUECKKEHR:`. Seit Build 344 läuft die Nacharbeit nach dem Spiel in der Pause, das erste Bild entsteht während der F9-Frist, beim Spielstart gibt das Frontend den größten Teil des Cover-Speichers frei (Logzeile `SPIEL:`), und Abschnitt P schlüsselt seinen längsten Happen auf (Dateisystem gegen Python, die langsamsten Aufrufe). Seit Build 356 nennt Abschnitt P unter 2c **jeden Zugriff außerhalb der SD-Karte** (USB, Netz) über alle Systeme, mit den fünf langsamsten. Seit Build 358 misst Abschnitt U die **Spieleliste, wenn das Fenster mitwandert** (Taste über den Listenrand gehalten) – mit Vollbildern und MB je Schritt. Seit Build 359 misst Abschnitt V **Raster, Galerie und Coverflow mit und ohne Vorlesen** (Arbeitsspeicher leer, Taste gehalten), Abschnitt B misst dafür ohne Vorlesen, und Abschnitt S zeigt die Rückkehr seit Build 359 getrennt – Musik und Overlay kommen dort erst nach dem ersten Bild. Seit Build 360 rechnet Abschnitt V die Miniaturen für den Vergleich selbst und nennt, wie viele auf der Karte liegen. Seit Build 371 misst Abschnitt W den **Weihnachts-Schnee**: ein Schneebild und einen Tastendruck mit liegendem Schnee. Seit Build 408 trennt Abschnitt A das Merken der Laufwerke und ROM-Ordner, die Spieleliste und das Anmelden beim ROM-Wächter und nennt unter **CORE-ORDNER** den Arcade-Baum und die übrigen _-Ordner getrennt. Seit Build 445 vergleicht Abschnitt X für jede Ansicht den Zeichenschritt **einzeln** (wie früher) und **in einem Zug** (wie jetzt); die Abschnitte J und K messen zum Aufteilen weiter einzeln. Seit Build 446 misst Abschnitt P in Teil 4 die Vorarbeit noch einmal mit dem **zweiten Prozessorkern** – neu gebaut und aus dem Gemerkten. Seit Build 448 hält Abschnitt U die Taste wirklich gedrückt (die frühere Messung steht in der Spalte „einzeln“). Seit Build 450 zeigt Abschnitt A auch die **Aufteilung des letzten Starts vom Einschalten** (seit Build 452 auch die Teile bis zum ersten Menübild) – die übrigen Startzeiten stammen vom Bench-Start selbst, mit warmem Speicher. Der Bench selbst fasst bewusst **nichts** auf der SD-Karte an |
| `--demo` | **Die Vorführung** (seit Build 345, vorher vier Minuten Stationen ohne Erklärung): Dragend in **neun Kapiteln** (bis Build 426: sieben) — Willkommen, deine Spielesammlung, **ein Spiel von der Liste und zurück** (seit Build 367: durch die SNES-Liste bis Super Mario World – seit Build 368 auch, wenn es in einem Unterordner liegt; die Vorführung geht dann wie mit dem Pad in den Ordner hinein –, das Spiel 25 Sekunden lang (bis Build 373: 12) – danach geht es von selbst zurück, Spielzeit und Erfolge werden dabei nicht gezählt –, die Anleitung mit Blättern, der Heft-Test, sofern seine Kultboy-Seite schon bekannt ist, und eine Reise mit der Zeitmaschine, sofern sie vorbereitet ist; fehlt etwas davon, wird dieser Teil übersprungen und nie ein anderes Spiel gestartet), Gestaltung und Einstellungen, wie schnell ist Dragend?, dein Dragend, das Ergebnis. Jedes Kapitel hat gestaltete Seiten in den Farben deines Schemas (Fortschrittsbalken „5 / 9“) und dazu das **echte Frontend** live: Hauptseite und Spieleliste in ihren Ansichten, Suche, Kontextmenü, Zufalls-Zock, die Farbschemata nacheinander, das Systemmenü, Hilfe, Trophäenraum, Meilensteine, Top 10, Jahresrückblick und Tagebuch. Kapitel 5 **misst** jede Ansicht sichtbar und zeigt als Balken, wie viele Zeilen je Sekunde beim Halten einer Taste kommen — gemessen, keine Bewertung. Die Einstellungen stehen in sechs Gruppen (Darstellung, Navigation, Spielebibliothek, Performance, Bedienung, System) mit ihren aktuellen Werten, die Farbschemata als kleine Beispieloberflächen. Bedienung: **rechts/A** weiter, **links/B** zurück, **hoch/runter** blättern, **Select** von vorn, **B eine Sekunde halten** oder **Esc** beendet; ohne Taste läuft alles von selbst, die erste Taste schaltet auf Handbetrieb. Auch ohne SSH: **System → Info → Vorführung**. Danach steht alles wie vorher; Farbschema und Ansichten werden nur gezeigt, nie gespeichert. **Seit Build 420:** die Spieleliste-Stationen und die Messung laufen durch **SNES oder Mega Drive** (zufällig, sonst wie bisher die längste Liste); in Kapitel 3 startet ein **zufälliges SNES-Spiel** statt Super Mario World – bevorzugt eins mit Anleitung, bekanntem Kultboy-Test und eigener Wertung –, danach Anleitung, Heft-Test und neu **dein eigener Test** (der Wertungskasten des Spiels oder deiner besten Wertung; die Vorführung blättert nur und schließt mit B, gespeichert wird nichts); Kapitel 6 zeigt am Ende **Dragend Town**: das Town-Menü und – mit Town-Bot – Tafel und Town-Fenster (nur ansehen, es wird nichts gesendet). **Seit Build 427: neun Kapitel.** Neu **Kapitel 7 – Zusammen spielen: Town und Netplay**: eine Seite mit dem, was Town und Netplay können, und wie es bei dir steht (Town eingerichtet? Netplay installiert, an, wie viele Räume offen? wie richtest du es ein?), dann Town-Menü, Tafel, Town-Fenster und die **Netplay-Räume** live (fehlt noch etwas, zeigt der Bildschirm, was). Neu **Kapitel 8 – Alles, was Dragend kann**: eine Übersicht mit deinen echten Werten (RetroAchievements, Attract-Modus, Bibliothek, Hefte und Wertungen, Streamen, Sicherung und Pflege, Geheimnisse, Verwaltung im Browser und Dragend PC), dann **jede Gruppe des Systemmenüs** live (alle Gruppen außer Aussehen und Dragend Town, die in den Kapiteln 4 und 7 vorkommen), **Erste Hilfe, Speicherplatz, Netzwerk & Bluetooth, Geheimnisse** und das **CRT-Testbild**. Auch dort nur ansehen: die Vorführung blättert hoch und runter und schließt mit B, sie drückt nie A – es wird nichts beigetreten, eingerichtet oder gespeichert; „Netplay einrichten“ steht nur auf der Seite. Das Ergebnis (Kapitel 9) nennt dazu Town und Netplay. **Seit Build 466** läuft sie auch ohne angeschlossene Tastatur durch; vorher blieb sie dann in Kapitel 3 in der Anleitung stehen. Kommt mittendrin eine Kategorie dazu, findet sie die Gruppen des Systemmenüs trotzdem. |
| `--help` | Diese Liste. Die Prüfung steht **vor** allem anderen: wer sich vertippt, bekommt drei Zeilen und sonst nichts — kein halber Start, keine Sperre, die liegenbleibt |

Zum Messen gibt es außerdem einen Schalter ohne Option: liegt die Datei
`/media/fat/frontend/profile`, schreibt das Frontend `PERF`-Zeilen in
`/tmp/frontend.log`.

```bash
touch /media/fat/frontend/profile     # an
# ... normal benutzen, das Problem nachstellen ...
grep PERF /tmp/frontend.log           # ansehen
rm /media/fat/frontend/profile        # wieder aus
```

Der Schalter liegt im kurzlebigen Zwischenspeicher: ausgerechnet der
Schalter, mit dem man die Geschwindigkeit *misst*, kostete früher bei
jedem Bild einen Zugriff auf die SD-Karte — auch dann, wenn er aus war.

---

## 16. Das Systemmenü von A bis Z

**Jeder Punkt mit Erklärung zum Ausdrucken:**
[Das Systemmenü erklärt (PDF)](Dragend_System_erklaert.pdf) – je
Menüpunkt eine Karte mit dem Bildschirmausschnitt, was er tut, der
Vorgabe und ob er sofort oder erst nach einem Neustart wirkt.

Alles, was das Frontend kann, an einer Stelle — in der Reihenfolge der
Gruppen, wie sie im Menü stehen. Die Spalte *Aktion* nennt den internen
Namen; der ist nützlich, wenn du etwas melden willst („bei `masken`
passiert …"), und er ändert sich nicht mit der Sprache.

### Aussehen

| Menüpunkt | Aktion |
|---|---|
| Layout-Pakete (seit Build 491, Abschnitt 8g-3) | `pakete` |
| Farbschema | `theme` |
| Eigenes Farbschema bearbeiten | `theme_eigen_bearbeiten` |
| Hintergrundbild | `hintergrund` |
| Schrift | `schrift` |
| Feinheiten: AN/AUS (Scrollbalken, Akzentbalken, Trennlinie) | `feinheiten` |
| Markierungs-Schimmer: AN/AUS | `pulse_effect` |
| Zeitmaschine: AN/AUS | `zeitmaschine_an` |
| Reise-Effekt: AN/AUS (Blitz, Wirbel, Ton) | `zeitreise_effekt_an` |
| Weihnachts-Deko: automatisch / immer an / aus | `weihnachten` |
| Ladebildschirm: AN / NUR BILD / AUS (seit Build 383, Abschnitt 8r-7) | `ladebild` |
| *Erweitert →* Farben als eigenes Schema speichern | `theme_eigen_speichern` |
| *Erweitert →* Boot-Logo: Dragend / Cirdan / Zufall / neutral (seit Build 326 zum Durchschalten) | `dragend_logo` |
| *Erweitert →* MiSTer-Hintergrund: Dragend / Bootlogo / MiSTers eigener / dein Bild (seit Build 362, Bootlogo seit Build 372, ab dem nächsten Start) | `menu_bild` |
| *Erweitert →* Lochmaske | `masken` |

### Listen & Hauptseite

| Menüpunkt | Aktion |
|---|---|
| Ansicht Spieleliste (Liste / Raster / Galerie / Coverflow) | `ansicht` |
| Ansicht Hauptseite (Liste / Raster / Galerie / Kachelwand / Dashboard / Karussell) | `ansicht_haupt` |
| Kategorien sortieren und ausblenden | `hauptseite` |
| Ausgeblendete Einträge zeigen | `versteckt` |
| Ordner: zuerst / hinter den Spielen | `ordner_zuerst` |
| Favoriten zuerst: AN/AUS | `favoriten_zuerst` |
| Ein Eintrag je Titel: AN/AUS (Regionen und Versionen zusammen, seit Build 360) | `versionen` |
| Mehrteilige Spiele bündeln: AN/AUS | `multidisc` |
| Scrolltempo (0,5x bis 4x) | `scroll_tempo` |
| Tastenlegende: AN/AUS | `tastenlegende` |
| *Erweitert →* Spielzahl am Ordner: AN/AUS | `ordner_zahlen` |
| *Erweitert →* Ordner mit einem Spiel: als Spiel / als Ordner | `einzelordner` |
| *Erweitert →* Nur bekannte Spiele (Datenbank): AN/AUS | `curated` |
| *Erweitert →* Beta, Demo, Nur-Japan ausblenden: AN/AUS | `rom_filter` |
| *Erweitert →* Cover beim Scrollen: AN/AUS | `cover_sofort` |
| *Erweitert →* Schnelles Scrollen: AN/AUS | `fast_scroll` |

### Bild & Röhre

| Menüpunkt | Aktion |
|---|---|
| Menü-Video: CRT / HDMI (Neustart) | `crtmenu` |
| Rand seitlich / oben-unten | `overscan_x`, `overscan_y` |
| Röhren-Testbild | `crt_test` |
| Menü-Auflösung zurück auf voll (nur, wenn früher halb oder viertel gewählt war) | `fb_size` |

### Musik & Ton

| Menüpunkt | Aktion |
|---|---|
| Musik: an/aus, Quelle, Lautstärke | `music`, `music_source`, `volume` |
| Navigationstöne: AN/AUS | `sfx` |
| Musiktitel als Laufschrift: AN/AUS | `track_marquee` |
| Equalizer-Balken: AN/AUS | `eq_effect` |

### Cover & Spieldaten

| Menüpunkt | Aktion |
|---|---|
| Cover nachladen (braucht Netz) | `boxart_download` |
| Spieldaten nachladen (braucht Netz) | `gameinfo_download` |
| Miniaturen vorbereiten (einmalig) | `thumb_prewarm` |
| Miniaturen prüfen (je Kategorie) | `thumb_pruefen` |
| Fremdes Artwork: AN/AUS | `fremdquellen` |
| Cover vom Basis-Spiel: AN/AUS | `cover_basis` |
| Heft-Tests (Kultboy): AN/AUS | `kultboy_an` |
| *Erweitert →* Cover verkleinern: scharf / weich | `scharf_verkleinern` |
| *Erweitert →* JPEG-Arbeitskopien: AN/AUS | `arbeitskopien` |
| *Erweitert →* Miniaturen-Auftrag für den PC | `thumb_auftrag` |
| *Erweitert →* Miniaturen leeren (CRT / HDMI) | `thumb_clear` |

### Spiele & Cores

| Menüpunkt | Aktion |
|---|---|
| Nur Geändertes nachlesen — nur nach einer Speicher-Änderung | `nachscan` |
| Spieleliste neu einlesen | `rescan` |
| ROM-Ordner suchen (andere Namen oder Orte, seit Build 437) | `rom_suche` |
| ROM-Wächter: AN/AUS | `romwacht` |
| Core je System wählen | `cores` |
| Core-Übersicht (was liegt drauf, wie alt) | `core_uebersicht` |
| Core-Updates: was ist neu (N) — nur wenn es einen Bericht gibt | `core_neu` |
| Arcade-Prüfung: Core, ROM-Dateien und Prüfsummen aller Arcade-Spiele, Bericht in `frontend/arcade_pruefung.txt` (seit Build 359, Abschnitt 8k) | `arcade_check` |
| Computer-Check (C64, Amiga, CPC, DOS): was da ist und was fehlt (seit Build 330) | `computer_check` |
| Spiele löschen: AUS/ERLAUBT (seit Build 451, Abschnitt 13f) | `rom_loeschen_an` |
| Papierkorb: N Spiele, Größe (seit Build 451, erscheint mit dem Schalter oder wenn etwas darin liegt) | `rom_papierkorb` |
| *Erweitert →* Stelle im Spiel merken: AN/AUS (seit Build 470, Abschnitt 8r-2) | `stelle_an` |
| *Erweitert →* Spiele mit eigenen Einstellungen (N) (seit Build 469, Abschnitt 8r-2) | `eigen_liste` |
| *Erweitert →* Änderungen automatisch nachlesen: AN/AUS | `romwacht_auto` |
| *Erweitert →* NES/SNES über RA-Core: AUTOMATISCH/AUS | `ra_umgehung` |
| *Erweitert →* Zaparoo (NFC-Tags) | `zaparoo` |

### Attract & Zufall

| Menüpunkt | Aktion |
|---|---|
| Attract-Modus: AN/AUS, Attract startet nach | `attract`, `attract_delay` |
| Attract zeigt: nur Cover / Cover + Gameplay / nur Gameplay; Gameplay je Spiel — nur bei Gameplay | `attract_art`, `attract_spielzeit` |
| Attract-Systeme (je System an/aus) | `attract_systeme` |
| Zufalls-Zock-Systeme (je System an/aus) | `zufall_systeme` |
| Ziehung Spannung (Zufalls-Zock mit Ton) | `ziehung_spannung` |

### Eingabe & Sprache

| Menüpunkt | Aktion |
|---|---|
| Sprache: Deutsch / Englisch | `language` |
| Tastenbelegung anpassen | `remap` |
| Standardbelegung zurückholen | `remap_reset` |
| Controller-Test: zeigt jede gedrückte Taste (seit Build 335) | `padtest` |
| Pad-Tasten wie im OSD: automatisch / AN / AUS (seit Build 434) | `pad_wie_osd` |
| Bestätigen/Abbrechen tauschen: AN/AUS | `swap_ok_back` |
| Y-Taste in Listen: Musik / Favorit | `y_favorit` |
| Ausstieg am Pad: automatisch / L+R+Select+Start / L+R+L2+R2 (seit Build 396) | `pad_ausstieg` |

### Netzwerk & Stream

| Menüpunkt | Aktion |
|---|---|
| Netzwerk & Bluetooth (seit Build 386, Abschnitt 13i) | `netzwerk` |
| Verwaltung im Browser: AN – Adresse / AUS (seit Build 387, Abschnitt 13j) | `verwaltung` |
| Browser-PIN: vier Ziffern / AUS (seit Build 387) | `verwaltung_pin` |
| Handy-Seite: Spiele suchen und starten (seit Build 490, Abschnitt 13j-2) | `handy` |
| Stream-Overlay: AN/AUS (Neustart) | `stream_overlay` |

### Start & Updates

| Menüpunkt | Aktion |
|---|---|
| Autostart: AN/AUS | `autostart` |
| Auf NAS warten: AN/AUS | `network_wait` |
| Zeitzone | `timezone` |
| Dragend-OSD (Beta): AN/AUS (seit Build 478, Abschnitt 3b) | `osd_beta` |
| Auf Updates prüfen: AN/AUS (angeboten wird nur ein neuerer Build, jeder einmal) | `update_check` |
| update_all: letzter Lauf (Cores und Firmware) | `update_all` |
| Vorige Version zurückholen (seit Build 357, Abschnitt 13d) | `rueckfall` |
| Einrichtung erneut starten | `setup_wizard` |

Läuft die Beta, stehen hier oben noch zwei Schalter des Dragend-OSD, die
Bildschalter dazu unter *Bild & Röhre* (Abschnitt 3b).

### Sicherung & Hilfe

| Menüpunkt | Aktion |
|---|---|
| Erste Hilfe: liegt alles am richtigen Platz? (seit Build 377, Abschnitt 13g) | `erste_hilfe` |
| Sicherung & Umzug: sichern und zurückspielen, automatisch jede Woche und vor Updates (seit Build 356/357, Abschnitt 13c) | `sicherung` |
| Spielstände sichern: `saves/` und `savestates/` auf USB oder NAS, wahlweise jede Woche, einzeln zurückspielen (seit Build 369, Abschnitt 13e) | `spielstaende` |
| Speicherplatz: frei auf Karte, USB und NAS, Platz je System (seit Build 369, Abschnitt 13f) | `speicherplatz` |
| Aufräumen: Cover und Miniaturen ohne Spiel, mit Papierkorb (seit Build 442, Abschnitt 13f) | `aufraeumen` |
| Fehler melden: Bericht als ZIP, geschwärzt (seit Build 356, Abschnitt 13) | `fehlerbericht` |
| Anzeige neu aufbauen | `redraw` |

### RetroAchievements

| Menüpunkt | Aktion |
|---|---|
| RetroAchievements: eingerichtet als … (neu laden) bzw. *nicht eingerichtet* | `ra_status`, `ra_setup` |
| Erfolge anzeigen: AN/AUS | `ra_toggle` |
| RA-Profil (Punkte, Rang, zuletzt) - seit Build 327 | `ra_profil` |
| Popups & Anzeige (MiSTer-RA-Einstellungen) | `ra_settings` |

Die letzte Zeile stellt die Popups ein, die **MiSTer selbst** anzeigt,
und hängt deshalb an MiSTers eigener Datei — nicht an unseren
Web-API-Zugangsdaten. Wer RA in MiSTer eingerichtet hat, aber bei uns
keinen Schlüssel hinterlegt hat, kann sie trotzdem benutzen (und
umgekehrt läuft niemand in ein Menü, das nichts bewirken kann).

**Ton & Modus (seit Build 397):** Kennt dein RA-Programm die Einstellungen
(z. B. Sutes RA-Fassung ab v1.17), stehen dort zusätzlich **Ton bei einem
Erfolg** (eingebaut → AUS → eigene Töne aus
`/media/fat/achievement_sounds`, `.wav`) und **Hardcore-Modus** (AN/AUS).
Ob es sie kennt, sieht das Frontend im Programm selbst nach
(`/media/fat/MiSTer` und jedes Programm, das die `MiSTer.ini` mit `main=`
nennt, z. B. `MiSTer_RA`). Ältere Fassungen zeigen die Gruppe nicht – ein
Schalter, der nichts bewirkt, wäre schlimmer als keiner. Ein Schalter, der
MiSTers eigenes Erfolgs-Popup oder die Startbox abschaltet, gibt es im
RA-Programm bisher nicht.

### Dragend Town (Discord) — seit Build 399

| Menüpunkt | Aktion |
|---|---|
| Bei der Town anmelden bzw. *Mein Zugang (Name)* (seit Build 477, mit Town-Bot ab 2.4) | `town_anmelden` |
| Testnachricht senden (als …) bzw. *Einrichten: im Browser* | `town_test` |
| Verlauf & Nachrichten (seit Build 405, mit Town-Bot) | `town_fenster` |
| Post (seit Build 405, mit Town-Bot) | `town_post` |
| Wer ist am MiSTer (seit Build 400, mit Town-Bot) | `town_tafel` |
| Retro-Quiz des Tages (seit Build 413, auch ohne Town) | `town_quiz` |
| Geschmack vergleichen (seit Build 411, nur beim Teilen) | `town_vergleich` |
| Netplay-Räume: N offen (seit Build 424, nur mit Netplay-Cores, auch ohne Town) | `netplay_raeume` |
| Netplay einrichten (von der Town) (seit Build 426, mit Town-Bot ab 2.1) | `netplay_einrichten` |
| *Erweitert →* „Spielt gerade“ melden: AN/AUS | `town_spielt` |
| *Erweitert →* RA-Erfolge melden: AN/AUS | `town_erfolge` |
| *Erweitert →* Netplay-Suche im Kontextmenü: AN/AUS | `town_netplay_an` |
| *Erweitert →* Mich auf der Tafel zeigen: AN/AUS (seit Build 400, mit Town-Bot) | `town_tafel_an` |
| *Erweitert →* Ticker auf der Hauptseite: AN/AUS (seit Build 413, mit Town-Bot) | `town_ticker_an` |
| *Erweitert →* Nachrichten empfangen: AN/AUS (seit Build 405) | `town_post_an` |
| *Erweitert →* Auch als Discord-Nachricht: AN/AUS (seit Build 405, nur mit Freundesnachrichten AN) | `town_dm_an` |
| *Erweitert →* Wertungen teilen: AN/AUS (seit Build 411, mit Town-Bot ab 1.7) | `town_wertungen_an` |

Die drei Schalter erscheinen erst, wenn Town im Browser eingerichtet ist
(siehe 8l-2), die beiden Tafel-Punkte nur mit dem Town-Bot (8l-3).

### Statistiken & Erfolge

| Menüpunkt | Aktion |
|---|---|
| Top 10: meistgespielt | `top10_time` |
| Top 10: meistgestartet | `top10_launches` |
| Meine Erfolge | `milestones` |
| Mein Trophäenraum | `trophy_room` |
| Jahresrückblick | `year_review` |
| Spieltagebuch | `diary` |
| Wertungen: AN/AUS | `wertungen` |
| Monatsheft ansehen | `wertung_monatsheft` |
| *Wertungen einstellen →* Nach dem Spielen fragen: AN/AUS | `wertung_fragen` |
| *Wertungen einstellen →* Fragen ab: 5/10/20 Minuten Spielzeit | `wertung_fragen_ab` |
| *Wertungen einstellen →* Wertung in Listen: AN/AUS | `wertung_liste` |
| *Wertungen einstellen →* Wertungs-Kategorien: alle / nur Spielspaß | `wertung_kategorien` |
| *Wertungen einstellen →* Wertungs-Stempel: AN/AUS | `wertung_stempel` |
| *Wertungen einstellen →* Zweitmeinung: AN/AUS | `wertung_zweit` |
| *Wertungen einstellen →* Monatsheft: AN/AUS | `wertung_heft` |
| *Wertungen einstellen →* Testarchiv speichern (CSV) | `wertung_csv` |

### Info

| Menüpunkt | Aktion |
|---|---|
| Hilfe / Übersicht | `help` |
| Vorführung: Dragend in neun Kapiteln | `vorfuehrung` |
| Dragend v… - Build … (seit Build 449): was auf der Karte liegt und was neu ist | `version` |
| Geheimnisse | `secrets` |
| Mitwirkende | `credits` |
| Invade-a-Load (C64) - nur wenn Datei und C64-Core da sind (seit Build 329) | `invade_a_load` |

### Direkt unter System

| Menüpunkt | Aktion |
|---|---|
| Weniger Einstellungen zeigen / Alle Einstellungen zeigen (seit Build 492) | `menue_einfach` |
| MiSTer-OSD öffnen | `osd` |
| MiSTer neu starten | `reboot` |
| Dragend beenden | `quit` |

Einige Punkte erscheinen **nur unter Bedingungen**, und das ist
Absicht: `fb_size` nur auf HDMI und nur, solange eine kleinere
Auflösung eingestellt ist, `core_neu` nur, wenn ein Bericht vorliegt, `nachscan`
nur nach einer gemeldeten Speicher-Änderung, und bei Zaparoo nennt die
Beschriftung den Stand (nicht installiert / Dienst nicht eingetragen /
läuft nicht / läuft) statt eines Punktes, der ins Leere führt.

---

## Technik-Kurzfassung

Python 3 (nur Standardbibliothek) zeichnet direkt in den Framebuffer
`/dev/fb0` (mmap), liest Eingaben roh aus `/dev/input/event*` (mit
exklusivem Grab und Event-Injection für F9/F12), startet Cores und
Spiele über `/dev/MiSTer_cmd` bzw. generierte MGL-Dateien (Parameter
aus der mrext-Systemdatenbank) und erkennt die Rückkehr ins Menü über
`/tmp/CORENAME`. Bilder liegen im eigenen `.art`-Format
(zlib-komprimierte BGRA-Rohpixel), das ohne Bildbibliothek direkt
geblittet werden kann; der Boxart-Downloader dekodiert PNGs dafür mit
einem eigenen, in reinem Python geschriebenen Dekoder. Hintergrundmusik
läuft über das externe `mpg123`-Kommandozeilenprogramm im Hintergrund
(subprocess), Sprachumschaltung über ein zentrales Übersetzungs-
Wörterbuch, eigene Tastenbelegung über eine editierbare
Codes-zu-Aktionen-Zuordnung, die beim Start geladen und mit der
Standardbelegung zusammengeführt wird.

---

Erstellt von **Dragrem2K**, mit Beiträgen von **TheRealSuTefan**
und **Dfense**. Lizenziert unter der GNU General Public License,
Version 3 oder neuer (GPL-3.0-or-later, siehe `LICENSE`) - frei nutzbar,
veränderbar und weitergebbar; wer Dragend verändert weitergibt oder
darauf aufbaut, muss das ebenfalls unter der GPL und mit Quelltext tun.
Bis einschließlich Build 350 stand Dragend unter der MIT-Lizenz; diese
Fassungen und die bis dahin eingebrachten Beiträge behalten sie (siehe
`LICENSE_MIT_bis_Build_350.txt`). `Scripts/MiSTer_RA.sh` stammt von
sage2050 und steht weiter unter MIT. Der Zeitreise-Sound
`frontend/sfx/zeitreise.mp3` stammt von AudioPapkin (pixabay.com) und
steht unter der Pixabay-Inhaltslizenz, nicht unter der GPL (siehe
`frontend/sfx/QUELLEN.txt`). Was sich
zwischen den Versionen getan hat: siehe `CHANGELOG.md`.
