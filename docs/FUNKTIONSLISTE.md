# Dragend - was das Frontend alles kann

Vollstaendige Liste aller Funktionen und Einstellungen.

**Diese Datei ist erzeugt, nicht geschrieben.** Das Systemmenue
unten kommt aus `fe.menu.system_items()` - also aus genau dem
Code, der die Eintraege im Betrieb baut. Tasten, Schalterdateien
und Aufruf-Optionen sind aus dem Quelltext gelesen. Zum Schluss
laeuft eine Gegenprobe in beide Richtungen: fehlt ein Eintrag
oder steht einer zuviel darin, wird die Datei nicht geschrieben.

Neu erzeugen: `python3 tools/liste_erzeugen.py`

---

## 1. Die Ansichten

Die Spieleliste hat vier Ansichten, die Hauptseite sechs;
umgeschaltet wird mit **F10** (am Pad Select+Y) oder ueber das
Kontextmenue (*Ansicht wechseln*).

| Ansicht | Was man sieht |
|---|---|
| **Liste** | eine Zeile je Eintrag, rechts die Boxart des markierten Spiels |
| **Raster** | Kacheln mit Cover, mehrere Spalten |
| **Galerie** | grosse Cover, eines im Mittelpunkt |
| **Coverflow** | nur Spieleliste, HDMI: das Cover in der Mitte, die Nachbarn kleiner daneben |
| **Kachelwand**, **Dashboard**, **Karussell** | nur Hauptseite, HDMI |

Dazu zwei Seiten: die **Hauptseite** mit den Kategorien und die
**Spieleliste** innerhalb einer Kategorie. Beide haben ihre
eigene Ansichts-Einstellung.

---

## 2. Das Systemmenue, Gruppe fuer Gruppe

Die Eintraege stehen in der Reihenfolge, in der sie im Menue
erscheinen. Texte mit `->` sagen, was ein Druck darauf tut;
Texte mit Zahlen oder Namen zeigen den aktuellen Stand und
schalten weiter.

### Aussehen (10 Eintraege)

- `Layout-Pakete: fertiges Aussehen wählen`
- `Farbschema: Dunkel (Standard)`
- `Hintergrundbild: keines gewählt`
- `Schrift: eigene`
- `Feinheiten: AN`
- `Markierungs-Schimmer: AN`
- `Zeitmaschine: AN`
- `Reise-Effekt: AN`
- `Weihnachts-Deko: automatisch (1.12. - 6.1.)`
- `Ladebildschirm: AN`

### Aussehen → Erweitert (5 Eintraege)

- `Farben als eigenes Schema speichern`
- `Eigenes Farbschema bearbeiten`
- `Boot-Logo: Dragend`
- `MiSTer-Hintergrund: MiSTers eigener`
- `Lochmaske: keine gewählt`

### Listen & Hauptseite (10 Eintraege)

- `Ansicht Spieleliste: Liste`
- `Ansicht Hauptseite: Liste`
- `Kategorien sortieren und ausblenden`
- `Ausgeblendete Einträge: 0`
- `Ordner: zuerst`
- `Favoriten zuerst: AUS`
- `Ein Eintrag je Titel: AN`
- `Mehrteilige Spiele bündeln: AN`
- `Scrolltempo: 1x`
- `Tastenlegende: AN`

### Listen & Hauptseite → Erweitert (6 Eintraege)

- `Spielzahl am Ordner: AN`
- `Ordner mit einem Spiel: als Spiel`
- `Nur bekannte Spiele (Datenbank): AUS`
- `Beta, Demo, Nur-Japan ausblenden: AUS`
- `Cover beim Scrollen: AUS`
- `Schnelles Scrollen: AUS`

### Bild & Röhre (4 Eintraege)

- `Menü-Video: HDMI (Neustart)`
- `Rand seitlich: 7 %`
- `Rand oben/unten: 5 %`
- `Röhren-Testbild`

### Musik & Ton (6 Eintraege)

- `Musik: AN`
- `Musik-Quelle: MP3`
- `Lautstärke: 100 %`
- `Navigationstöne: AN`
- `Musiktitel als Laufschrift: AN`
- `Equalizer-Balken: AN`

### Cover & Spieldaten (7 Eintraege)

- `Cover nachladen`
- `Spieldaten nachladen`
- `Miniaturen vorbereiten`
- `Miniaturen prüfen`
- `Fremdes Artwork: AN`
- `Cover vom Basis-Spiel: AN`
- `Heft-Tests (Kultboy): AUS`

### Cover & Spieldaten → Erweitert (4 Eintraege)

- `Cover verkleinern: weich`
- `JPEG-Arbeitskopien: AUS`
- `Miniaturen-Auftrag für den PC`
- `Miniaturen leeren`

### Spiele & Cores (8 Eintraege)

- `Spieleliste neu einlesen`
- `ROM-Ordner suchen`
- `ROM-Wächter: AN`
- `Core je System wählen`
- `Core-Übersicht`
- `Arcade-Prüfung`
- `Computer-Check`
- `Spiele löschen: AUS`

### Spiele & Cores → Erweitert (5 Eintraege)

- `Stelle im Spiel merken: AN`
- `Spiele mit eigenen Einstellungen (0)`
- `Änderungen automatisch nachlesen: AN`
- `NES/SNES über RA-Core: AUS`
- `Zaparoo (NFC-Tags): nicht installiert`

### Attract & Zufall (6 Eintraege)

- `Attract-Modus: AN`
- `Attract startet nach: 1.5min`
- `Attract zeigt: nur Cover`
- `Attract-Systeme: alle`
- `Zufalls-Zock-Systeme: alle`
- `Ziehung Spannung: 2.0s`

### Eingabe & Sprache (8 Eintraege)

- `Sprache: Deutsch`
- `Tastenbelegung anpassen`
- `Standardbelegung zurückholen`
- `Controller-Test`
- `Pad-Tasten wie im OSD: automatisch (an)`
- `Bestätigen/Abbrechen tauschen: AUS`
- `Y-Taste in Listen: Musik`
- `Ausstieg am Pad: automatisch`

### Netzwerk & Stream (5 Eintraege)

- `Netzwerk & Bluetooth`
- `Verwaltung im Browser: AUS`
- `Browser-PIN: AUS`
- `Handy-Seite: Spiele suchen und starten`
- `Stream-Overlay: AUS`

### Start & Updates (8 Eintraege)

- `Autostart: AUS`
- `Dragend-OSD (Beta): AUS`
- `Auf NAS warten: AUS (automatisch erkannt)`
- `Zeitzone: UTC+1 (MiSTer)`
- `Auf Updates prüfen: AN`
- `update_all: nicht installiert`
- `Vorige Version zurückholen`
- `Einrichtung erneut starten`

### Sicherung & Hilfe (7 Eintraege)

- `Erste Hilfe`
- `Sicherung & Umzug`
- `Spielstände sichern`
- `Speicherplatz`
- `Aufräumen (Cover ohne Spiel)`
- `Fehler melden`
- `Anzeige neu aufbauen`

### RetroAchievements (2 Eintraege)

- `RetroAchievements: nicht eingerichtet`
- `Popups & Anzeige: nicht eingerichtet`

Ist RetroAchievements eingerichtet, stehen hier
zusaetzlich:

- `RetroAchievements: <Benutzername>`
- `Erfolge anzeigen: AN`
- `RA-Profil`
- `Popups & Anzeige`

Und in **MiSTer selbst** (nicht im Frontend) muessen
Benutzername und Passwort in
`/media/fat/retroachievements.cfg` stehen - das
Frontend liest diese Datei, legt sie aber nie an und
aendert darin hoechstens die eine Zeile, um die es
gerade geht.

### Dragend Town (3 Eintraege)

- `Bei der Town anmelden`
- `Einrichten: im Browser`
- `Retro-Quiz des Tages`

### Statistiken & Erfolge (7 Eintraege)

- `Top 10: meistgespielt`
- `Top 10: meistgestartet`
- `Meine Erfolge`
- `Mein Trophäenraum`
- `Jahresrückblick`
- `Spieltagebuch`
- `Wertungen: AUS`

### Info (5 Eintraege)

- `Hilfe / Übersicht`
- `Vorführung`
- `Dragend v5.5 - Build 499`
- `Geheimnisse`
- `Mitwirkende`

### Direkt unter System (4 Eintraege)

- `Weniger Einstellungen zeigen`
- `MiSTer-OSD öffnen`
- `MiSTer neu starten`
- `Dragend beenden`

### Dazu drei Gruppen, die vom Geraet abhaengen

Sie stehen nicht oben, weil ihr Inhalt von der SD-Karte kommt
und nicht vom Frontend:

- **Cores** - alle gefundenen FPGA-Kerne, nach Art gruppiert
- **Standalone** - eigenstaendige Programme, nach ihren Ordnern
- **Scripts** - alles aus `/media/fat/Scripts`

---

## 3. Das Kontextmenue

Oeffnet sich mit **X** am Pad oder **F1** auf einem Eintrag.
Was darin steht, haengt davon ab, worauf man steht - ein Spiel,
ein Ordner oder eine Kategorie.

- Was macht das?
- Spiel-Infos
- Anleitung anzeigen
- Erfolge (RetroAchievements)
- Version wählen…
- Core-Fassung fuer dieses Spiel...
- Gemerkte Stelle löschen...
- Eigene Einstellungen: AN...
- Favorit entfernen
- Als Favorit merken
- Nicht mehr durchgespielt
- Als durchgespielt merken
- Bewerten...
- Town-Meinungen
- Heft-Tests (Kultboy)
- Ähnliche Spiele
- Mitspieler suchen (Discord)
- Arcade-Spiel prüfen
- Diesen Eintrag ausblenden
- Spiel löschen ...
- Suchen
- Filter
- Zu Buchstabe springen
- Dragend Town (Verlauf & Nachrichten)
- Ansicht wechseln
- Zufälliges Spiel
- Zufälliger Favorit
- Diese Kategorie ausblenden

---

## 4. Die Tastenbelegung

Das ist die Belegung, wie sie im Quelltext steht. Jede davon
laesst sich im Menue unter *Eingabe & Sprache* -> 
*Tastenbelegung anpassen* aendern.

| Taste | Aktion | Was sie tut |
|---|---|---|
| `KEY_F10` | ansicht | Ansicht wechseln (Liste / Raster / Galerie) |
| `BTN_B` | back | zurueck |
| `KEY_F1` | back_fe | Kontextmenue; waehrend ein Spiel laeuft: zurueck zum Frontend |
| `BTN_X` | back_fe | Kontextmenue; waehrend ein Spiel laeuft: zurueck zum Frontend |
| `BTN_TR2` | bildart | Bild wechseln: Cover, Bildschirmfoto, Titelbild (nur vorhandene) |
| `AXIS_R2` | bildart | Bild wechseln: Cover, Bildschirmfoto, Titelbild (nur vorhandene) |
| `KEY_F7` | completed | als durchgespielt markieren |
| `KEY_DOWN` | down | eine Zeile nach unten |
| `BTN_DPAD_DOWN` | down | eine Zeile nach unten |
| `KEY_ESC` | exit | zurueck (Esc) |
| `KEY_F8` | favorite | als Favorit markieren |
| `BTN_TL2` | favorite | als Favorit markieren |
| `AXIS_L2` | favorite | als Favorit markieren |
| `KEY_TAB` | filter | Filter |
| `KEY_LEFT` | left | eine Seite zurueck (im Hauptmenue: Kategorie zurueck) |
| `BTN_TL` | left | eine Seite zurueck (im Hauptmenue: Kategorie zurueck) |
| `BTN_DPAD_LEFT` | left | eine Seite zurueck (im Hauptmenue: Kategorie zurueck) |
| `KEY_F4` | list_end | an das Ende der Liste |
| `KEY_F3` | list_start | an den Anfang der Liste |
| `BTN_Y` | music_next | naechster Titel |
| `KEY_F5` | music_next | naechster Titel |
| `KEY_NEXTSONG` | music_next | naechster Titel |
| `KEY_ENTER` | ok | oeffnen / starten / bestaetigen |
| `BTN_A` | ok | oeffnen / starten / bestaetigen |
| `BTN_START` | ok | oeffnen / starten / bestaetigen |
| `KEY_F12` | osd | MiSTers eigenes OSD oeffnen |
| `BTN_MODE` | osd | MiSTers eigenes OSD oeffnen |
| `KEY_F6` | ra_showcase | die Erfolge zum Spiel zeigen |
| `KEY_F11` | random | zufaelliges Spiel |
| `KEY_RIGHT` | right | eine Seite vor (im Hauptmenue: Kategorie vor) |
| `BTN_TR` | right | eine Seite vor (im Hauptmenue: Kategorie vor) |
| `BTN_DPAD_RIGHT` | right | eine Seite vor (im Hauptmenue: Kategorie vor) |
| `KEY_SLASH` | search | Suche |
| `KEY_F2` | search | Suche |
| `KEY_BACKSPACE` | search_backspace | in der Suche ein Zeichen zurueck |
| `BTN_SELECT` | select | Select (allein: zurueck; gehalten: Kombinationen) |
| `KEY_UP` | up | eine Zeile nach oben |
| `BTN_DPAD_UP` | up | eine Zeile nach oben |
| `A - Z, Leertaste` | letter:... | springt zum Buchstaben; in der Suche wird getippt (27 Tasten) |

### Select gehalten

| Kombination | Aktion |
|---|---|
| Select + back_fe | ra_showcase |
| Select + bildart | filter |
| Select + favorite | filter |
| Select + Links | list_start |
| Select + music_next | ansicht |
| Select + ok | search_pad |
| Select + Rechts | list_end |

---

## 5. Schalterdateien

Diese Schalter legt man von Hand an oder loescht sie wieder -
sie stehen in keinem Menue. Genau dafuer sind sie da: der Fall,
in dem man sie braucht, ist meist der, in dem man nicht ins
Menue kommt.

```
touch   /media/fat/frontend/<name>     # anlegen = einschalten
rm      /media/fat/frontend/<name>     # loeschen = ausschalten
```

- `anleitung_textmodus`
- `anleitung_tty1`
- `arbeitskopien_enabled`
- `artbox_aufschub_aus`
- `attract_disabled`
- `cover_basis_aus`
- `cover_sofort_enabled`
- `crt_menu_by_frontend`
- `crt_menu_pending_confirm`
- `curated_only`
- `dragend_logo_disabled`
- `einzelordner_aus`
- `eq_effect_disabled`
- `fast_scroll_enabled`
- `favoriten_zuerst`
- `feinheiten_aus`
- `flaechen_c_aus`
- `fremdquellen_aus`
- `hintergrund_aus`
- `konsole_mechanik_an`
- `konsole_mechanik_aus`
- `maske_aus`
- `menue_einfach`
- `menue_liste`
- `multidisc_aus`
- `ordner_hinten`
- `ordner_zahlen_aus`
- `profile`
- `pulse_effect_disabled`
- `raster_klein`
- `raster_vorbau_aus`
- `rechteck_flip_aus`
- `rom_filter`
- `romwacht_aus`
- `romwacht_auto_aus`
- `setup_wizard_done`
- `skript_vorn_aus`
- `stream_enabled`
- `systemmenue_spaeter_aus`
- `tastenlegende_aus`
- `textkonsole_grafik_aus`
- `track_marquee_disabled`
- `verkleinern_scharf`
- `versionen_aus`
- `y_favorit`

Namen auf `_aus` schalten etwas AB, wenn die Datei existiert.

### Und diese Dateien halten einen Wert oder Inhalt

Sie werden vom Menue geschrieben und stehen hier nur zur
Vollstaendigkeit. Von Hand anzulegen bringt nichts - eine leere
Datei ist ein Zustand, den das Menue nie herstellt. Loeschen
setzt die Einstellung dagegen gefahrlos auf die Vorgabe zurueck.

- `ansicht`
- `ansicht_haupt`
- `ansichten_benutzt`
- `attract_delay`
- `boot_logo_wahl`
- `bootanim`
- `flip_haeppchen`
- `flip_rueckleser`
- `hintergrund`
- `hintergrund_dim`
- `maske`
- `overscan`
- `schrift`
- `scroll_tempo`
- `theme`
- `weihnachten`
- `ziehung_spannung`

---

## 6. Aufruf-Optionen

```
python3 /media/fat/frontend/frontend.py <option>
```

- `--bench`
- `--demo`
- `--help`
- `--show`

---

## 7. Die eingebaute Uebersicht

Das Frontend bringt seine eigene Hilfe mit, unter
*System -> Info -> Hilfe / Uebersicht*. Was dort steht:

- **/ oder F2 (Tastatur), Select+A (Pad)** - Spieleliste durchsuchen, springt zum ersten Treffer. Hoch/runter blättert durch die Treffer, der Balken zählt sie mit (3/17). Vom Pad aus erscheint ein Buchstabenraster auf dem Bildschirm (A wählt, B zurück, das Feld OK beendet)
- **Buchstabentaste (Tastatur)** - Springt zum nächsten Eintrag mit diesem Buchstaben
- **Einstellung suchen** - Oberster Ordner im Systemmenü: ein paar Buchstaben tippen, zum Beispiel für Cover nachladen oder neu einlesen
- **Esc (Tastatur, ca. 0,6s halten)** - Ebenfalls zurück ins Menü - Esc behält die Haltezeit, weil viele Spiele Esc selbst für ihr eigenes Pausenmenü benutzen
- **F1 (Tastatur)** - Sofort zurück ins Menü
- **F10 / Select+Y (Pad)** - Ansicht wechseln: Liste, Raster, Galerie, Coverflow (Hauptseite: sechs Ansichten)
- **F11 (nur Tastatur)** - Zufälliges Spiel über alle Systeme starten
- **F12 / Mode-Taste (Pad)** - MiSTer-OSD öffnen (Joystick-Definition, Einstellungen)
- **F3 / F4 (Tastatur), Select+L / Select+R (Pad)** - An den Anfang / ans Ende der Liste springen
- **F5 (Tastatur)** - Laufenden Core zurücksetzen, ohne ihn neu zu laden (experimentell, RA-Fortschritt bleibt erhalten)
- **F6 (Tastatur), Select+X (Pad)** - RA-Erfolge zum markierten Spiel, auch im Menü auf X
- **F7 (nur Tastatur)** - Durchgespielt-Status umschalten
- **F8 / L2** - Favorit umschalten
- **Geheimnisse** - Verstecktes, das du selbst entdecken kannst
- **Mitwirkende** - Wer das gebaut hat
- **OK / A** - Auswählen, Kategorie/Ordner betreten
- **Pfeiltasten** - Bewegen
- **R2 (Pad)** - Bild wechseln: Cover, Bildschirmfoto, Titelbild (nur was vorhanden ist)
- **RA-Erfolgsjäger** - Offene Erfolge in deiner Bibliothek
- **Sammlungen** - Automatische Gruppierungen
- **Select (Pad)** - Zeigt die Kombinationen an; GEHALTEN ist Select der Umschalter für Select+A, Select+X und Select+L/R (zurück geht B)
- **Start+Select+L+R (Pad, kurz halten)** - L+R+Start+Select geht mit jedem Pad, auch wenn MiSTer es sperrt. Pads im PlayStation-Classic-Modus nehmen L+R+L2+R2 - einstellbar unter System → Eingabe & Sprache → Ausstieg am Pad.
- **Statistiken & Erfolge** - Top-10-Listen, Trophäenraum, Jahresrückblick, Spieltagebuch
- **Weiterspielen** - Dein zuletzt offenes Spiel
- **Y (Pad) / F5 (Tastatur)** - Nächster Musiktitel (nur im Menü)
- **Zurück / B** - Eine Ebene zurück, ganz oben: Beenden-Dialog

---

## 8. Die grossen Funktionen, einzeln benannt

Das Systemmenue oben zeigt die SCHALTER. Was dahinter steckt,
steht hier - jeweils in den Worten, mit denen die Funktion im
Quelltext selbst beschrieben ist.

- **achievements** - Eigenes Erfolgssystem ("Easter Egg System"): versteckte, ereignis- basierte Erfolge (Nachteule, Marathon, Wochenend-Krieger, Comeback, Vielseitig), Profil-Statistiken, Frontend-Level, geheime Codes (Konami-artige Tastenfolgen ...
- **aehnlich** - Aehnliche Spiele - ohne Netz (Build 412)
- **anleitung** - Die Spielanleitung zum markierten Eintrag (Build 263)
- **arcade** - Die Arcade-Pruefung (Build 359): startet dieses Arcade-Spiel, und wenn nicht - warum nicht? NUTZERWUNSCH, nach dem Blick auf andere Oberflaechen fuer den MiSTer: ein Arcade-Spiel, das nicht startet, sagt auf dem MiSTer nichts dazu
- **atomar** - Eine Datei ganz oder gar nicht schreiben (Build 423)
- **attract_spiel** - Attract-Modus mit Gameplay (Build 419)
- **audio** - Audio: Lautstaerke-Verwaltung, Navigations-Soundeffekte (selbst erzeugte WAVs), MusicPlayer (MP3 + Rainwave-Internetradio)
- **aufraeumen** - Aufraeumen: Cover und Miniaturen ohne Spiel (Build 442)
- **computer** - Die Computer-Systeme mit Spielen (Build 330): Commodore 64, Amiga, Amstrad CPC und DOS (ao486)
- **cores** - Core-Verwaltung: welcher Core startet ein System? (Build 174)
- **corestand** - Was hat update_all geaendert? (Build 250) Idee aus dem Vergleich mit Degauss: dort sieht man nach einem Update, was neu ist
- **cover_laden** - Cover im Hintergrund laden (Build 435)
- **eigen** - Eigene Tasten und Einstellungen fuer ein einzelnes Spiel (Build 469)
- **ersatzbild** - Ein Bild fuer alles, was kein Cover hat (Build 444)
- **faul** - Module erst laden, wenn sie gebraucht werden (Build 408)
- **fehlerbericht** - Fehler melden (Build 356)
- **fern_update** - update_all vom PC aus starten und dabei zusehen (Build 478)
- **filter** - Listenfilter nach Genre, Jahr, Spielerzahl und Entwickler (Build 142)
- **game_state** - Persistenter Spielstatus pro Nutzer: Durchgespielt-Markierung, "Zuletzt gespielt", Favoriten, zuletzt tatsaechlich verwendete Core- Wahl pro Spiel
- **gimmick** - Das Gimmick unter System -> Info: Invade-a-Load auf dem C64-Core (Build 329)
- **glas** - Durchsichtige Flaechen und Schrift auf dem eigenen Hintergrundbild (Build 499)
- **handy** - Die Handy-Seite: suchen und am Fernseher starten (Build 490). http://<MiSTer>:8090/handy, ein Teil der Verwaltung im Browser (fe/verwaltung.py)
- **hauptseite** - Die Hauptseite selbst bestimmen - Reihenfolge und Sichtbarkeit der Kategorien (Build 250)
- **hintergrund** - Ein eigenes Hintergrundbild statt der einfarbigen Flaeche (Build 235)
- **hybride** - Die Kategorie "Hybrid & Ports" (Build 483)
- **index_helfer** - Namensverzeichnisse auf dem zweiten Kern - die Seite des Frontends (Build 446)
- **index_worker** - Der zweite Kern fuer die Namensverzeichnisse (Build 446)
- **kacheln** - Gleich grosse Kacheln und freigestellte Geraetefotos fuer die Hauptseite (Build 499)
- **kultboy** - Heft-Tests von kultboy.com (Build 350)
- **ladebild** - Ladebildschirme je System (Build 383)
- **ladeszene** - Ladebildschirme im Stil des Systems (Build 472)
- **masken** - MiSTers eigene Shadow Masks - gelesen, nicht mitgeliefert (Build 226)
- **menu_bild** - MiSTers Hintergrundbild in Dragend-Optik (Build 362)
- **menue_ordnung** - Welcher Punkt des Systemmenues in welcher Gruppe steht (Build 468)
- **messwerte** - Messwerte aus dem echten Betrieb (Build 343)
- **mini_neu** - Miniaturen nur fuer ein paar Spiele, fuer Dragend PC (Build 499)
- **miniaturen_hg** - Miniaturen im Hintergrund vorbereiten (Build 436)
- **miniaturen_jpg** - Alte Miniaturen einmal auf JPG umstellen (Build 439)
- **mister_favs** - MiSTers
- **namensindex** - Namensverzeichnisse der Cover-Ordner: bauen, merken, laden (Build 446)
- **netplay_einrichten** - Netplay auf dem MiSTer einrichten - in einem Rutsch (Build 425)
- **netplay_raeume** - Netplay-Raeume am Fernseher (Build 424)
- **netzabruf** - Downloads der Skripte auf dem MiSTer - robust und ehrlich (Build 415)
- **netzstatus** - Netzwerk & Bluetooth: der Stand auf einen Blick (Build 386)
- **obs_websocket** - Minimaler OBS-WebSocket-v5-Client (reine Python-Standardbibliothek, kein "websockets"-Paket verfuegbar auf dem MiSTer) - fuer genau
- **osd_belegung** - Die Pad-Belegung aus MiSTers OSD ("Define joypad buttons") lesen - Build 395
- **osd_paket** - Das Dragend-OSD (Beta) einrichten, aktualisieren und entfernen (Build 467)
- **padtest** - Der Controller-Test unter System -> Eingabe & Sprache (Build 335)
- **pakete** - Layout-Pakete: fertige Zusammenstellungen zum Aussuchen (Build 491)
- **pc_dateien** - Dateien auf SD-Karte, USB-Platte und Netzlaufwerk, fuer Dragend PC (Build 478)
- **pc_docs** - Bilder und Anleitungen aus dem Netz, fuer Dragend PC (Build 498)
- **pc_erfolge** - RetroAchievements fuer Dragend PC (Build 480)
- **pc_lesen** - Spielanleitungen und Heft-Tests fuer Dragend PC (Build 480). liste() die Spiele eines Systems, je mit der Art ihrer Anleitung spiel() Groesse der Anleitung und die Adresse bei kultboy.com teil() ein Stueck der Anleitung Welche ...
- **pc_zugriff** - Was Dragend PC ueber das Netz am MiSTer liest und schreibt (Build 477)
- **playtime** - Spielzeit-Tracking, Tagebuch, Jahresrueckblick, Meilensteine
- **prewarm** - Cover-Miniaturen im Leerlauf vorberechnen
- **problemloeser** - Erste Hilfe: der Problemloeser (Build 377)
- **qr** - Ein QR-Code fuer kurze Texte (Build 490), nur Standardbibliothek
- **quiz** - Das Retro-Quiz des Tages (Build 413)
- **ra_settings** - RetroAchievements-Einstellungen der MiSTer-Hauptanwendung lesen und schreiben (Build 95)
- **ra_umgehung** - NES und
- **reiseeffekt** - Der Reise-Effekt der Zeitmaschine (Build 352)
- **reset_trigger** - Reset im laufenden Core ueber F5 - Nutzerwunsch, gilt fuer
- **retroachievements** - RetroAchievements-Integration (optional - komplett unsichtbar, solange nicht eingerichtet): Konfiguration, Fortschritts-/Erfolgs-Abruf per RA-Web-API, Erfolgs-Cache, Name/System-Zuordnung zwischen unseren Spielenamen und RAs ...
- **rom_loeschen** - Spiele am MiSTer loeschen (Build 451)
- **rom_orte** - ROM-Ordner finden, die anders heissen oder woanders liegen (Build 437)
- **romwacht** - Der ROM-Waechter (Build 258)
- **ruckel** - Das Ruckel-Protokoll: WER hat waehrend eines Rucklers gerechnet? (Build 429) NUTZER: "einige Sachen, die im Hintergrund laufen oder nachgerechnet werden, fallen immer wieder ab und zu durch ein wenig Lag oder Stocken auf" - ...
- **rueckfall** - Update mit Rueckfall: die vorige Programmfassung zurueckholen (Build 357)
- **rueckkehr_wache** - Die Wache nach der Rueckkehr ins Frontend (Build 363)
- **schriften** - MiSTers eigene OSD-Schriften, in Ordnern durchblaettert (Build 228)
- **seasonal** - Saisonale Deko (Easter Egg): kleine, rein optische Jahreszeiten- Anzeige am 24.12./31.12
- **sicherung** - Sicherung & Umzug (Build 356)
- **skript_schutz** - Fremde Programme in /media/fat/Scripts in Ruhe lassen (Build 456)
- **skript_wache** - Laeuft gerade ein Skript, das MiSTer gestartet hat? - Build 398
- **skripte** - Der aufgeraeumte Ordner Scripts (Build 493)
- **snac** - Beta: die Tasten eines SNAC-Pads fuer die Tasten-Anzeige
- **speicherplatz** - Speicherplatz-Uebersicht (Build 369)
- **spielstaende** - Spielstaende sichern (Build 369)
- **startbild** - Das Bootlogo, sofort (Build 450)
- **startweg** - Der Startweg beim Einschalten: wie lange war MiSTers OSD zu sehen? (Build 362) NUTZERWUNSCH: "gibt es irgendeine Moeglichkeit, dass wenn ich den MiSTer starte, man nicht erst das normale OSD-Menue sieht, sondern unser Frontend ...
- **stelle** - Sofort weiterspielen (Build 470): die Stelle merken, an der man aufhoert
- **streamer** - Für Streamer: Tasten-Anzeige, Timer, Todeszähler und Chat-Abstimmung
- **symbole** - Die kleinen Pixelbilder auf den Kacheln des Menues auf X (Build 499)
- **system_texte** - Die Texte fuer "Das Systemmenue erklaert" (Build 357)
- **system_texte_en** - Die englischen Texte fuer "Was macht das?" im Systemmenue (Build 462)
- **town** - Dragend Town - Dragend schreibt in einen Discord-Kanal (Build 399)
- **town_anmelden** - Bei der Dragend Town anmelden, ohne Discord (Build 477, Bot ab 2.4)
- **town_wertung** - Gemeinsame Wertungen ueber Dragend Town (Build 411)
- **uhrfest** - Warten, das einen Uhrsprung uebersteht (Build 431)
- **versionen** - Regionen und Versionen unter
- **versteckt** - Ausgeblendete Eintraege (Build 256)
- **verwaltung** - Die Verwaltung im Browser (Build 387)
- **virtuelle_tastatur** - Eine eigene virtuelle Tastatur fuer das F9 - Build 395
- **vorfuehrung** - Die Vorfuehrung: Dragend in neun Kapiteln (Build 345, Kapitel 3 seit Build 367: ein Spiel - von der Liste und zurueck; Kapitel 7 und 8 seit Build 427: Town und Netplay, alles im Systemmenue)
- **weihnacht_bilder** - Bilder der Weihnachts-Deko (Build 342) - ERZEUGT, nicht von Hand bearbeiten
- **weihnachten** - Die Weihnachts-Deko (Build 342)
- **wertungen** - Eigene Wertungen im Heft-Stil (Build 346)
- **zaparoo** - Zaparoo (NFC-Tags) - erkennen, starten, und den ZapScript-Befehl nennen (Build 251)
- **zeitmaschine** - Die Zeitmaschine (Build 351, ueberarbeitet in Build 353)
- **zufallsauswahl** - Aus welchen Systemen zieht der Zufalls-Zock? (Build 354) NUTZERWUNSCH: "Zufalls-Zock sollte man sich noch aussuchen koennen, aus welchen Kategorien man Spiele dort auswaehlt! Wenn jemand zum Beispiel nur von SNES, Mega Drive, ...
- **stream_server** - Web-Overlay und Einstellungs-Hintergrund fuer OBS

### Das Overlay fuer OBS und den Browser

Ist *Stream-Overlay* eingeschaltet, laeuft im Frontend ein
kleiner Webserver. Vom gleichen Netz aus erreichbar unter
`http://<IP-des-MiSTer>:8080` - in OBS als **Browserquelle**
einzutragen, nicht als Fenster-Aufnahme.

| Pfad | Wofuer |
|---|---|
| `/` | dasselbe wie /overlay |
| `/overlay` | die Einblendung fuer OBS (Cover, Titel, Erfolge) |
| `/admin` | die Bedienseite - hier wird eingestellt, welche Felder erscheinen |
| `/steuern` | Timer und Todeszaehler bedienen, am Handy oder im Browser |
| `/state` | der aktuelle Stand als JSON (fuer eigene Basteleien) |
| `/config` | die Einstellungen des Overlays, lesen und schreiben |
| `/art` | das Cover des markierten oder laufenden Spiels |
| `/badge` | ein Erfolgs-Abzeichen als Bild |
| `/events` | laufende Meldungen, damit die Seite sich ohne Neuladen aktualisiert |

Dazu kommt der **OBS-Szenenwechsel** (`obs_websocket`): das
Frontend kann OBS per WebSocket sagen, wann es von der
Frontend-Szene auf die Capture-Karten-Szene umschalten soll -
also beim Start eines Spiels und beim Zurueckkehren. Das weiss
nur das Frontend zuverlaessig.

### Und das Innenleben

Diese Module haben keine eigene Einstellung - sie stehen hier,
damit die Liste vollstaendig ist und niemand sie vergeblich im
Menue sucht.

- `art` - Boxart-Verwaltung: eigener PNG-Decoder (fuer RA-Erfolgs-Icons), ArtCache (Cover/Logos im eigenen .art-Format), Metadaten-Cache
- `bench` - Bench-Modus (Build 177): eine feste, wiederholbare Messung. python3 /media/fat/frontend/frontend.py --bench
- `bildlib` - Bilder dekodieren ueber die Systembibliotheken des MiSTer
- `dateibaum` - Einen Ordner Ebene fuer Ebene durchblaettern (Build 228)
- `demo` - --demo: drei Minuten, die alles einmal zeigen (Build 233)
- `framebuffer` - Framebuffer - reine Zeichen-Grundfunktionen, ausgelagert aus frontend.py (Modularisierung, Git-Branch 'modular-refactor')
- `hidraw` - Notausstieg waehrend eines laufenden Cores (F1 sofort oder Esc laenger halten, ueber die rohe HID-Ebene): MiSTer sperrt die normale evdev-Ebene exklusiv, sobald ein Core laeuft - die rohe HID-Ebene (/dev/hidrawX) bleibt bei ...
- `input` - Eingabe: Tastatur + Gamepads parallel, mit Hotplug und exklusivem Grab
- `launch` - Core-Start-Hilfsfunktionen: MGL-Startdatei erzeugen (write_mgl), Scripts-Ordner auflisten (scan_scripts), aktuell laufenden Core abfragen/wechseln (current_core/launch_core)
- `log` - Logging - ausgelagert aus frontend.py (Modularisierung, Git-Branch 'modular-refactor')
- `menu` - Aufbau der 'System'-Kategorie als Baumknoten mit thematischen Unterordnern (system_items())
- `mister_system` - MiSTer-Systemnahes: update_all und der Speicher-Wächter (Build 213)
- `nachladen` - Fertige Miniaturen von der Karte in den Arbeitsspeicher holen
- `naming` - Namens-/Anzeige-Hilfsfunktionen fuer den Scan: Klammer-Tags entfernen (display_name), Regions-/Dedupe-Schluessel (region_rank/canonical_key), Junk-/Japan-only-/Boot-Datei-Erkennung, freundliche Ordnernamen
- `paths` - GAMES_BASES als eigenstaendiges Modul - vermeidet einen Zirkelbezug zwischen frontend.py und fe/zufallszock.py bzw. fe/scan.py (Modularisierung, Git-Branch 'modular-refactor')
- `prewarm_worker` - Arbeitsprozess fuer den Cover-Vorauslader (Build 102)
- `ra_core` - RA-Core-Erkennung (sage2050s "MiSTer_RetroAchievements"-Werkzeug - legt RA-faehige Core-Varianten in einen separaten Ordner an)
- `scan` - Kern des ROM-Scans: Cores durchsuchen, Ordnerbaeume aufbauen, Cache-Verwaltung (Pickle), USB-/Netzwerk-Bereitschaft abwarten
- `search` - Direktsprung/Volltextsuche in Listen: einzelner Anfangsbuchstabe (jump_to_letter, klassischer Dateibrowser-Stil) und echte Volltext- suche irgendwo im Namen (Nutzerwunsch: "bei vielen ROMs ist das besser")
- `settings` - Verstreute kleine Ein/Aus-Einstellungen: eigenes Boot-Logo, Setup- Assistent-Erledigt-Markierung, CRT-Menue-Modus (MiSTer.ini), kuratierte Filterung (nur Spiele mit Metadaten anzeigen), Attract-Modus (Verzoegerung/Ein-Aus)
- `show` - --show: was drin ist, wie es eingestellt ist, wie schnell es laeuft
- `single_instance` - Single-Instance-Lock: verhindert, dass zwei Instanzen gleichzeitig /dev/fb0 mappen und die Eingabegeraete grabben
- `systems` - Spielesystem-Definitionen: GAME_SYSTEMS/OPTIONAL_GAME_SYSTEMS (Anzeige- name, Systemkey, ROM-Ordner, Core-RBF, Dateiendungen-Zuordnung) sowie system_display_name()
- `timekeeping` - NTP-Zeitsynchronisierung beim Start (MiSTers eigene Uhr steht beim Booten nahe Null) + Zeitzonen-Verschiebung fuer die Anzeige
- `translations` - Uebersetzungen (Deutsch/Englisch) - ausgelagert aus frontend.py als ersten Schritt der schrittweisen Modularisierung (siehe Git-Branch 'modular-refactor')
- `update_check` - Update-Benachrichtigung: prueft die VERSION-Datei auf GitHub, haelt den Ein/Aus-Zustand und den zuletzt gemeldeten Stand fest
- `zwischenspeicher` - Kurzlebiger Zwischenspeicher fuer Einstellungen (Build 135)

---

## Was in dieser Liste NICHT steht

Damit auch das klar ist:

- **Was auf der Karte liegt** - Cores, Scripts, Standalone-
  Programme, Spiele, Cover. Das Frontend zeigt, was es findet.
- **Die Einstellungen von MiSTer selbst** (`MiSTer.ini`,
  Tastenbelegung der Kerne, Video). Das Frontend fasst dort
  genau eine Stelle an: den `[Menu]`-Block fuer den CRT-Modus,
  und das nur, wenn man es im Menue verlangt.
- **Was im Hintergrund laeuft** und keine Einstellung hat -
  Miniaturen, Vorauslader, der ROM-Waechter.
