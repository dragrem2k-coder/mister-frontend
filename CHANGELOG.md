# Changelog

Kurz gehalten: je Version ein Block mit dem, was man merkt.

Wer die Details will — welche Messung wozu geführt hat, welcher Versuch
danebenging, was ein Test gefunden hat — findet sie im
[ausführlichen Archiv](docs/CHANGELOG_ARCHIV.md) (jeder Build von v1.1
bis v4.4) — und ab v4.5 gleich hier, in den Blöcken weiter unten.

English: [`CHANGELOG_EN.md`](CHANGELOG_EN.md)

---

## Nach v5.5 — noch nicht veröffentlicht

- **Dragend PC 2.9: fehlende Cover am PC laden.** Auf der Seite *Cover* holt *Fehlende
  laden* sie für ein System, *Alle Systeme* für die ganze Sammlung. Die Miniaturen rechnet
  der PC gleich mit (Build 500).
- **Dragend PC 2.9 gibt es auch für Linux, als Beta.** Im selben Release liegt
  `Dragend-PC-Linux.tar.gz`: entpacken, starten. *Neue Karte vorbereiten* fehlt dort
  (Build 500, Wunsch eines Nutzers).
- **Cover kommen zuerst vom Webhost von Dragend**, dann von Libretro, dann von GitHub, am
  MiSTer und am PC (Build 500).
- **Nachgeladene Cover sind sofort zu sehen.** Bisher fehlten sie bis zum Neustart, wenn ein
  System vorher noch keinen Cover-Ordner hatte, zum Beispiel Nintendo DS (Build 500).
- **„Markierungs-Schimmer: AUS“ gilt auch in den Spielelisten.** Dort steht jetzt eine ruhige
  Fläche mit einem Strich in der Systemfarbe (Build 500, von einem Nutzer gemeldet).
- **Das Menü auf X sind jetzt Kacheln.** Oben das Spiel mit Cover, Spielzeit und Erfolgen,
  darunter für jeden Punkt ein Bild mit kurzem Namen. Lieber die Liste? Leere Datei
  `/media/fat/frontend/menue_liste` anlegen (Build 499).
- **Erfolge als Abzeichen.** Alle Erfolge eines Spiels stehen als Icons auf einer Seite,
  unten steht zum markierten, was zu tun ist. OK zeigt alle, nur geschaffte oder nur offene
  (Build 499).
- **Die Hauptseite hat gleich große, eckige Kacheln.** Eigene Abzeichen bleiben. Die runden
  kommen mit der leeren Datei `/media/fat/frontend/abzeichen_rund` zurück (Build 499, Wunsch
  eines Nutzers).
- **Dein Hintergrundbild ist besser zu sehen.** Hinter der Schrift liegt kein schwarzer
  Kasten mehr, und die Karten sind durchsichtig. Deckend wie früher: leere Datei
  `/media/fat/frontend/glas_aus` (Build 499, Wunsch eines Nutzers).
- **Dragend PC 2.8: Bilder und Anleitungen für alle Systeme auf einmal.** Eine Übersicht
  zeigt je System, was da ist und was dazukommen kann. Du kreuzt an und siehst vorher, wie es
  danach aussieht. Das Fenster ist größer (Build 499).
- **Dragend PC 2.8: Miniaturen gleich mit.** Zu jedem nachgeladenen oder getauschten Cover
  rechnet der PC sofort die Miniaturen. Lange Auswahllisten blätterst du mit dem Mausrad
  (Build 499).
- **Bilder und Anleitungen gezielt laden, mit Dragend PC 2.7.** Cover, Screenshots,
  Titelbilder und Spielanleitungen aus den Sammlungen von update_all: für ein ganzes System
  oder nur für das eine Spiel, das neu dazugekommen ist, mit Vorschau und eigener Auswahl.
  Es kommt nur dazu, was fehlt, vorhandene Dateien bleiben (Build 498).
- **Mehr Anleitungen werden gefunden.** Für TurboGrafx-CD und Neo Geo CD lagen die
  Anleitungen von update_all im Ordner des Nachbarsystems, dort sieht Dragend jetzt auch
  nach (Build 498).
- **Sofort weiterspielen geht jetzt auch beim Nintendo DS.** Beim Verlassen merkt sich
  Dragend die Stelle samt Bild, beim nächsten Start machst du dort weiter. Nötig ist der
  offizielle Core ab `NDS_20270101.rbf`, den update_all mitbringt. Die ältere Fassung
  NDS4MiSTer hat nur einen Speicherplatz, dort merkt sich Dragend nichts (Build 497).
- **Die Tastenleiste steht in der Mitte.** Auf der Hauptseite und in den Listen. Ein langer
  Songtitel links davon bekommt dafür etwas weniger Platz und läuft weiter durch
  (Build 497, Wunsch eines Nutzers).
- **„Einfache Ansicht“ heißt jetzt „Weniger Einstellungen zeigen“**, denn genau das tut sie
  (Build 497, Hinweis eines Nutzers).
- **Nintendo DS ist dabei.** Liegen der Core (`_Console/NDS_….rbf`) und Spiele
  (`games/NDS`, Endung `.nds`) auf deinem MiSTer, erscheint die Kategorie von selbst: mit
  Covern, Spieldaten, eigenem Abzeichen und Ladebildschirm. Der Core braucht ein
  SDRAM-Modul mit 32 MB, für DSi-Spiele 64 MB. Erfolge gibt es dort noch nicht (Build 496).
- **F10 auf der Hauptseite wird gemerkt.** Wählst du dort mit F10 (am Pad Select+Y) etwa das
  Dashboard, ist es auch nach dem Beenden und Neustarten noch da. In den Spielelisten gilt
  F10 weiter nur für das offene System (Build 496, Hinweis eines Nutzers).
- **Ein Update unter dem Dragend-OSD bleibt auf dem Schirm.** Bisher erschien nach wenigen
  Sekunden der Anmelde-Bildschirm des MiSTer (`login:`), und das Update lief dahinter
  unsichtbar weiter. Beim Update von einem älteren Stand auf diesen kann er anfangs noch
  kurz zu sehen sein (Build 495).
- **Anleitung „Netplay für Mitspieler“.** Vier Seiten: einrichten mit und ohne Town, einen
  Raum öffnen, beitreten und was die Meldungen bedeuten, auf
  [Deutsch](docs/Dragend_Netplay_Mitspieler.pdf) und
  [Englisch](docs/Dragend_Netplay_Players_EN.pdf) (Build 495).
- **Die Erfolge eines Spiels stehen jetzt im Menü auf X.** *Erfolge (RetroAchievements)*
  zeigt die ganze Liste, auch wenn du in dem Spiel noch keinen Erfolg geholt hast. Vorher
  gab es sie nur mit Select + X und nur für schon begonnene Spiele. Der Punkt erscheint,
  wenn RetroAchievements das Spiel kennt (Build 494).
- **Mehr Spiele werden erkannt.** „Simpsons, The“ und „The Simpsons“ gelten jetzt als
  derselbe Titel, ebenso Dateien mit zwei Titeln im Namen. Für Neo Geo sucht Dragend im
  richtigen Verzeichnis. Das gilt auch für den Fortschritt am Cover (Build 494).
- **Die Erfolgsliste steht sofort da.** Fehlende Icons kommen nach. Bei einem Spiel mit
  105 Erfolgen stand vorher beim ersten Mal rund 26 Sekunden nur „Erfolge werden geladen“ (Build 494).
- **Kurzanleitung auf zwei Seiten.** Einrichten, Spiele dazulegen, Tasten, Einstellungen
  und was hilft, wenn etwas nicht klappt:
  [Kurzanleitung (PDF)](docs/Dragend_Kurzanleitung.pdf), auch auf
  [Englisch](docs/Dragend_Quick_Guide_EN.pdf) (Build 493).
- **Der Ordner Scripts ist aufgeräumt.** Im MiSTer-Menü stehen von Dragend nur noch
  sieben Skripte statt fünfzehn. Die übrigen liegen jetzt in `frontend/skripte` und laufen
  weiter wie bisher. Skripte anderer Projekte bleiben, wo sie sind. Mit der Datei
  `frontend/skripte_alle` kommen alle zurück (Build 493).
- **Die Einrichtung nennt die richtigen Wege.** Bei den Covern, den Spieldaten und den
  Wertungen stand ein Ort, den es in der einfachen Ansicht nicht gibt (Build 493).
- **Dragend PC 2.6:** *Karte prüfen* kennt den neuen Ordner. Version 2.5 meldet die
  aufgeräumten Skripte ab Build 493 als fehlend, das ist dann ein Fehlalarm.
- **Das Systemmenü hat eine einfache Ansicht.** Sie zeigt nur die 36 wichtigsten Punkte
  in sechs Ordnern. *Alle Einstellungen zeigen* bringt den Rest zurück, *Einfache
  Ansicht* ganz unten unter *System* blendet ihn wieder aus. Ausgeblendete Einstellungen
  wirken weiter, und *Einstellung suchen* findet immer alles. Auf neuen Karten ist sie
  an. Wer Dragend schon benutzt, sieht weiter alles (Build 492).
- **Layout-Pakete: sieben fertige Zusammenstellungen aus Farben und Ansichten.**
  *System → Aussehen → Layout-Pakete* zeigt sie direkt auf deiner Hauptseite: Links und
  Rechts wechselt, A nimmt, B stellt alles zurück. Dein bisheriges Aussehen wird gemerkt
  und steht danach mit in der Auswahl (Build 491).
- **Fünf neue Farbschemata:** Nachtblau, Kino, Neon, Papier und Bernstein. Sie lassen
  sich auch einzeln wählen (Build 491).
- **Helle Farbschemata sehen sauberer aus.** Hinter der Schrift standen sichtbare
  Kästchen, auch beim Schema „Hell“ (Build 491).
- **Spiele am Handy suchen und am Fernseher starten.** *System → Netzwerk & Stream →
  Handy-Seite* zeigt einen QR-Code. Die Seite dahinter sucht in allen Spielen, auch in
  Arcade und in gezippten ROMs, und zeigt Favoriten, Zuletzt gespielt und Cover. Läuft
  schon ein Spiel, beendet sie es auf Wunsch. Core, Disc und *Weiterspielen* wählst du
  am Handy. Sie gehört zur Verwaltung im Browser: gleicher Schalter, gleiche PIN, nur im
  Heimnetz (Build 490).
- **Y kann in den Listen den Favoriten setzen.** Der neue Schalter *Y-Taste in Listen*
  steht unter *Eingabe & Sprache*. L2 wechselt dort dann den Musiktitel. Tastenlegende
  und Hilfe zeigen es an. Ab Werk bleibt es bei der Musik (Build 489).
- **Auf einer neuen Karte stehen Arcade und Sammlungen vor den Konsolen.** Wer Dragend
  schon benutzt, behält seine Reihenfolge (Build 489).
- **Der Zufalls-Zock heißt auf Englisch „Random Pick“.** Auf Deutsch bleibt der Name
  (Build 489).
- **Favoriten gibt es auch in Arcade.** L2 und das Menü auf X taten dort nichts. Jetzt
  stehen Arcade-Spiele mit in der Kategorie *Favoriten*, mit Stern und Cover, und
  *Zufälliger Favorit* zieht sie mit. Ein gleichnamiges Konsolenspiel bleibt davon
  unberührt (Build 488).
- **Die Tastenlegende steht auch in den Listen.** Unten rechts neben der Zahl, auf HDMI:
  „L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik“. Auf einem Ordner heißt A *Öffnen*,
  im Systemmenü *Wählen*. Läuft Musik, behält der Titel seinen Platz. Der Schalter
  *Tastenlegende* gilt für beides (Build 488).
- **Der ROM-Wächter sieht `ZELDA_MSU` und `SMW_HACKS` ganz.** Neue MSU-Spiele,
  Randomizer-Seeds und Hacks in Unterordnern blieben unbemerkt, bis man die
  Spieleliste komplett neu einlas. Jetzt erscheinen sie von selbst, auch wenn sie
  kopiert wurden, während Dragend nicht lief (Build 487).
- **Ein neuer Ordner wird bei allen Systemen sofort mit beobachtet.** Kopierprogramme
  legen erst den leeren Ordner an, und Dragend las manchmal nach, bevor das Spiel
  darin lag (Build 487).
- **Die Icons der RA-Erfolge haben die richtigen Farben.** In der Liste hinter
  Select + X waren Rot und Blau vertauscht (Build 487).
- **Cover nachladen nennt hinter jedem Cover die Quelle:** Libretro, Webhost oder
  GitHub. Bisher sah es so aus, als käme alles von Libretro (Build 487).
- **Ein Update bleibt unter dem Dragend-OSD nicht mehr verdeckt stehen.** Mit der
  Menü-Taste legte sich das Menü über den Installer, und der wartete dahinter auf eine
  Taste. Dragend holt ihn jetzt wieder nach vorn, und vor dem Neustart wartet er
  höchstens 20 Sekunden. Beides wirkt ab dem Update nach diesem (Build 486).
- **Das Abzeichen *Hybrid & Ports* kommt auch bei einem Update an.** Bisher blieb dort
  das alte Schild „Custom Cores“ liegen, nur Neuinstallationen hatten das richtige.
  Dragend tauscht es beim ersten Start aus. Ein eigenes Bild bleibt (Build 485).
- **Cover nachladen findet wieder alles.** Libretro führt viele Cover in seiner Liste,
  liefert sie dann aber nicht aus, darunter bekannte Spiele wie Super Mario World und
  EarthBound. Bei einer Stichprobe war es jedes vierte. Diese Cover kommen jetzt vom
  Webhost von Dragend, erst danach von GitHub. Hast du schon geladen, starte es
  einfach noch einmal: Geholt wird nur, was fehlt (Build 484).
- **Cover, die bei GitHub nur ein Verweis sind, werden geladen.** Dort kam statt des
  Bildes der Name eines anderen Covers, und das Spiel blieb leer (Build 484).
- **Dragend PC 2.5:** *Cover laden und Miniaturen rechnen* nutzt dieselben drei
  Quellen.
- **Neue Kategorie *Hybrid & Ports*.** Sie ist aus *Custom Cores* entstanden und zeigt
  dazu die Spiele, die halb auf dem FPGA und halb auf dem ARM laufen: Quake, Duke
  Nukem 3D, Blood, Sonic Mania, Maldita Castilla und weitere aus `_Other`, dazu alles
  aus `_Pinedra Collection`. Bisher blendete Dragend `_Other` ganz aus. Zu sehen ist
  nur, was auf der Karte liegt, eingerichtet wird es weiter mit update_all
  (Build 483).
- **Miniaturen am PC: keine Dateifehler mehr bei Spielen ohne Cover.** Der Auftrag
  nannte bisher auch Cover, die es gar nicht gibt, und sein Erstellen konnte den MiSTer
  Minuten lang aufhalten. *Miniaturen prüfen* zählt solche Spiele auch nicht mehr als
  „fehlen“ (Build 483).
- **Stream-Overlay: Das Cover kommt erst, wenn du kurz stehen bleibst.** Vorher holte
  OBS bei jedem Schritt das ganze Bild vom MiSTer und bremste ihn beim Blättern. Wer
  das Overlay als lokale Datei eingebunden hat, legt sie dafür einmal neu an
  (Build 483).
- **Tasten-Anzeige: *Nur ein Pad zeigen*.** Sind mehrere Pads am MiSTer, steht im
  Stream nur das, auf dem zuletzt gedrückt wurde. Schalter unter `/admin`, ab Werk
  aus, damit bei zwei Spielern weiter beide zu sehen sind (Build 482).
- **SNAC-Pads (Beta) auch neben einem zweiten Pad.** Drückte jemand gleichzeitig auf
  einem Funk- oder USB-Pad oder stand dessen Stick nicht genau in der Mitte, konnte
  das SNAC-Pad aus der Anzeige verschwinden (Build 482).
- **Die Einstellseite des Overlays (`/admin`) schickt nur noch, was du dort änderst.**
  Stand sie irgendwo noch offen, drehte sie bisher zurück, was Dragend PC inzwischen
  umgestellt hatte (Build 482).
- **Dragend PC 2.4:** Die Seite *Streamer* hat jetzt auch die Schalter *Nur ein Pad
  zeigen* und *SNAC-Pads (Beta)*.
- **Beta: Die Tasten-Anzeige zeigt auch SNAC-Pads.** Dragend liest die Tasten dafür
  aus dem Speicher des laufenden Spiels. Das geht mit den RA-Cores, bei N64 und
  Saturn auch mit den normalen. PlayStation und N64 erkennt es von selbst, die
  übrigen lernst du unter `/steuern` einmal je Spiel an. Eigener Schalter unter
  `/admin`, ab Werk aus. In Spielen mit Erfolgen im Hardcore-Modus bleibt die
  Anzeige aus. Am Gerät geprüft ist bisher nur die PlayStation (Build 481).
- **Dragend PC 2.3: Es merkt sich die Listen vom MiSTer.** ROMs, Cover und
  Anleitungen stehen sofort da, auch nach einem Neustart des Programms. *Neu
  einlesen* liest das gewählte System frisch, daneben steht der Stand. Was du mit
  dem Programm änderst, trägt es selbst nach.
- **Dragend PC 2.2: neue Seite *Erfolge*.** Alle Spiele, die du mit
  RetroAchievements gespielt hast, und je Spiel alle Erfolge mit Icon. Umschalten
  zwischen Softcore und Hardcore, zwischen geschafft und nicht geschafft. Dazu
  suchen und sortieren.
- **Dragend PC 2.2: neue Seite *Anleitungen & Tests*.** Holt die Anleitung eines
  Spiels vom MiSTer und öffnet sie am PC. Die Tests aus alten Heften öffnet sie bei
  kultboy.com im Browser. Beide Seiten brauchen Build 480 auf dem MiSTer.
- **Dragend PC 2.2: Spielelisten kurz nach dem Einschalten.** Das Programm wartet
  jetzt, bis der MiSTer große Ordner gelesen hat. Bisher gab es nach einer Minute auf.
- **Das Stream-Overlay gibt das OBS-Passwort nicht mehr heraus.** Bisher konnte es
  jedes Gerät im Heimnetz abfragen. Es bleibt gespeichert, die Seite zum Einstellen
  sagt nur noch, dass eines da ist. Ein leeres Feld lässt es, wie es ist.
- **Neue Anleitung: [Dragend mit dem PC einrichten](docs/Dragend_mit_dem_PC.pdf).**
  Von der leeren SD-Karte bis zum fertigen MiSTer, mit Bildern, deutsch und
  englisch. Sie ersetzt die Kurzanleitung, die Einsteiger-Anleitung und
  „Installation & Update“. Neu geschrieben ist auch die Anleitung für OBS.
- **update_all vom PC: Die Pfeiltasten wirken jetzt auch beim Countdown.** Mit ↑
  kommt man in die Einstellungen von update_all. Bisher ging der Druck verloren.
- **Dragend PC 2.1: neue Seite *Streamer*.** Tasten-Anzeige, Timer, Todeszähler und
  den Twitch-Kanal für die Abstimmung am PC einstellen, Timer und Tode dort
  bedienen, die Adresse für OBS kopieren. Das Stream-Overlay muss am MiSTer an
  sein (*System → Netzwerk & Stream*).
- **Dragend-OSD (Beta) mit einem Schalter.** *System → Start & Updates →
  Dragend-OSD (Beta)* schaltet es ein und wieder aus. Beim ersten Mal richtet
  Dragend es ein, dafür braucht der MiSTer Internet.
- **Dragend PC 2.0:**
  - **Neue Karte vorbereiten.** Macht aus einer SD-Karte eine MiSTer-Karte, mit
    Mr. Fusion. Das löscht die ganze Karte. Liegen Spielstände darauf, sichert
    das Programm sie auf Wunsch direkt davor.
  - **Dateien auf dem MiSTer.** SD-Karte, USB-Platte und Netzlaufwerk ansehen,
    Dateien und Ordner holen und hinaufschicken, umbenennen und neue Ordner
    anlegen. Gelöschtes kommt in den Papierkorb. Systemdateien und Dateien mit
    Zugangsdaten sind gesperrt.
  - **update_all vom PC.** Starten, am PC mitlesen und bedienen.
  - **ROMs patchen.** Übersetzungen und andere Patches (IPS, UPS, BPS) auf ein
    eigenes Spiel anwenden. Das Original bleibt.
  - Dateien und update_all brauchen Build 478 auf dem MiSTer.
- **Dragend Town ohne Discord.** Zum Mitmachen genügen die Adresse der Town und
  ein Spitzname. Anmelden geht am MiSTer mit dem Pad (*System → Dragend Town*),
  im Browser oder mit Dragend PC. Der Weg über Discord bleibt. Auf dem Server
  muss der Town-Bot 2.4 laufen.
- **Dragend Town auf der Hauptseite.** Wer angemeldet ist, findet dort Chat, Post
  und die Tafel als eigene Kategorie. Schreiben geht jetzt auch mit dem Pad
  über eine Bildschirmtastatur.
- **Town-Bot 2.4:**
  - Die Town läuft weiter, wenn Discord nicht erreichbar ist, auf Wunsch auch
    ganz ohne Discord.
  - Jeden Tag eine Sicherung, auch auf eine USB-Platte (`usb_platte.sh`).
  - Spieler sperren, Nachrichten löschen und Netplay erlauben: `verwalten.sh`
    oder Befehle in Discord.
  - `usb_platte.sh` kommt jetzt auch mit NTFS-Platten zurecht. Vorher
    meldete es dort, die Platte lasse sich nicht beschreiben.
- **Dragend-Server 1.1**, nur für Betreiber einer Town: Bot-Update, Neustart,
  Protokoll, Spieler, Sicherungen und die USB-Platte von Windows aus, über
  SSH. Selbst bauen mit `pc_tools/bauen_server.bat`.
- **Dragend PC 1.9:**
  - *Mein MiSTer* zeigt übers Netz, wie viel Platz auf SD-Karte und USB-Platte
    ist und wie viele Spiele und Cover je System daliegen.
  - Die Sicherung auf den PC geht jetzt auch übers Netz.
  - Vor dem Einrichten einer Karte bietet das Programm an, die Spielstände zu
    sichern.
  - *Karte prüfen* findet fehlende oder beschädigte Dateien, zu wenig Platz und
    fehlende Cover.
  - Vorhandene Cover ansehen und gegen ein anderes Bild tauschen.
  - Bei der Dragend Town anmelden und das Town-Fenster öffnen. Dort kann man
    jetzt auch schreiben.
  - Den Fehlerbericht vom MiSTer holen.
  - Sicherung übers Netz, Laufwerke und Fehlerbericht brauchen Build 477 auf
    dem MiSTer.
- **Neu für Streamer** (alles ab Werk aus, eingeschaltet wird es auf der
  Einstellseite des Stream-Overlays, `http://<MiSTer-IP>:8080/admin`):
  - **Tasten-Anzeige.** Im Stream erscheint ein Pad im Stil des Systems und
    zeigt, was du gerade drückst, bei Arcade-Spielen mit den Namen der Tasten.
    Die Belegung liest Dragend aus den Einstellungen des MiSTer. Pads an einem
    SNAC-Adapter gehen nicht: Sie hängen direkt am FPGA, Dragend sieht sie
    nicht.
  - **Timer und Todeszähler.** Der Todeszähler merkt sich den Stand je Spiel.
    Bedient werden beide am Handy oder im Browser unter `/steuern`, auf Wunsch
    auch am Pad: Select halten und eine Richtung dazu.
  - **Der Chat entscheidet.** Im Zufalls-Zock stimmt dein Twitch-Chat mit 1, 2
    oder 3 ab, welches Spiel startet. Es genügt der Kanalname, eine Anmeldung
    braucht Dragend nicht.
- **Dragend-OSD, Beta 4:**
  - Auf der Röhre gleitet die Auswahl zum nächsten Eintrag, statt zu springen.
    Beim schnellen Blättern springt sie wie bisher. Abschalten unter *System →
    Bild & Röhre → Röhre: Auswahl gleitet*.
  - Dragend ist in rund anderthalb Sekunden beendet, vorher waren es fünf bis
    neun.
- **Weg: Menü-Auflösung halb und viertel.** Dragend zeigt sein Menü auf HDMI
  immer in voller Auflösung. Hattest du halb oder viertel eingestellt, steht
  unter *System → Bild & Röhre* einmal *Menü-Auflösung zurück auf voll*.
- **Update-Hinweis:** Dragend bietet nur noch Builds an, die neuer sind als der
  eigene. Vorher konnte es auch einen älteren oder genau den schon
  installierten Build anbieten.
- **Miniaturen vom PC:** Dragend nimmt sie auch übers Netz in der kleinen Fassung
  an, in der es sie selbst ablegt. Dazu braucht es Dragend PC 1.8.
- **Leiser:** Zeitmaschine und Zufalls-Zock.
- **Beenden geht schneller,** wenn der Town-Bot nicht erreichbar ist.
- **Röhre:** Der Dialog „Miniaturen werden vorbereitet“ zeigt seine Erklärung jetzt
  auch bei 320x240.
- **Dragend PC 1.8:**
  - Miniaturen brauchen im Schnitt nur noch 139 statt 344 KB und laden am
    MiSTer in 31 statt 42 ms (gemessen an 60 großen Miniaturen). Das Programm
    legt sie jetzt so ab, wie der MiSTer es selbst tut: auf der SD-Karte
    immer, übers Netz ab Build 476.
  - Cover mit einem beschädigten Farbprofil zählen nicht mehr als Fehler. Das
    Programm rechnet ihre Miniaturen wie alle anderen.
- **Dragend PC 1.7: Cover und Miniaturen direkt auf der SD-Karte.** Neue Seite
  *SD-Karte*: Die Karte steckt im PC, das Programm lädt die fehlenden Cover und
  rechnet die Miniaturen für alle Spiele darauf. Spiele auf einer USB-Platte
  gehen auch. Vorhandenes wird nie ersetzt.
- **Dragend PC 1.7: Sicherung auf den PC.** Spielstände, Savestates, Tasten und
  Einstellungen in einer ZIP, ohne Zugangsdaten. Zurück auf eine Karte kommen
  nur Spielstände, die dort fehlen.
- **Dragend PC 1.7: Dragend vom PC aus auf die SD-Karte bringen.** Neue Seite
  *Einrichten*: die Karte eines fertigen MiSTer in den PC stecken, Sprache,
  Uhrzeit und Verwaltung wählen, fertig. Beim nächsten Einschalten startet
  Dragend. Kein WinSCP, kein Skript. Formatiert wird nie, und ein vorhandenes
  Dragend fasst das Programm nicht an.
- **Dragend PC sagt Bescheid,** wenn es eine neuere Fassung von sich selbst oder
  von Dragend gibt. Abschalten auf derselben Seite.
- **Dragend PC 1.5 und Town-Bot 2.3** nennen die neuen Menüwege.
  `bauen_pc.bat` und `starten_pc.bat` laufen auch, wenn es auf dem PC nur `py`
  gibt.

## v5.5 — Sofort weiterspielen, eigene Tasten je Spiel, neues Systemmenü und Dragend-OSD

- **Version 5.5.** Builds 456–472. README, Handbuch, Bilder und die
  betroffenen PDFs auf dem neuen Stand. Die Installationsanleitung erklärt
  jetzt die Frage nach dem Dragend-OSD. Der Text fürs GitHub-Release steht in
  `docs/RELEASE_v5.5.md`.
- **Neu: Dragend-Town am PC.** Ein kleines Fenster für Windows zeigt, wer in
  der Town gerade online ist und was er macht, dazu auf Wunsch die letzten
  Nachrichten. Es liest nur mit und schreibt nichts nach Discord. Zu finden in
  `pc_tools/`, gestartet wird mit `starten_town.bat` (braucht Python).
- **Neu: sofort weiterspielen.** Verlässt du ein Spiel mit der
  Pad-Kombination oder Esc, merkt sich Dragend genau diese Stelle, samt
  letztem Bild. Beim nächsten Start wählst du *Weiterspielen* oder *Neu
  starten*, auch wenn der MiSTer dazwischen aus war. Auf der Hauptseite
  zeigt *Weiterspielen* alle gemerkten Spiele mit ihrem Bild. Geht bei NES,
  SNES, PlayStation, Game Boy, Game Boy Advance und Master System. Dragend
  nutzt dafür Savestate-Platz 4 und nur, wenn er frei ist: Liegt dort einer
  von dir, bleibt er unangetastet. Mit RetroAchievements im Hardcore-Modus
  geht es nur ohne Erfolge weiter, das steht dann auch so da. Abschalten
  unter *System → Spiele & Cores → Erweitert → Stelle im Spiel merken*.
- **Neu: eigene Tasten und Einstellungen für ein einzelnes Spiel.** Im
  Kontextmenü (X am Pad, F1) *Eigene Einstellungen* einschalten. Was du
  danach im Spiel im MiSTer-Menü einstellst und speicherst, gilt nur noch
  dort: Tasten, Filter, Bildformat, Optionen des Cores. Die bisherigen
  Einstellungen des Cores sind die Vorlage, nur Tasten legst du einmal neu
  fest. Spielstände, Savestates und RetroAchievements bleiben dieselben. Alle
  so eingestellten Spiele stehen unter *System → Spiele & Cores →
  Erweitert*. Nicht bei Arcade, Amiga, DOS und Netplay.
- **Neue Ladebildschirme.** Beim Start eines Spiels läuft jetzt eine kleine
  Szene im Stil des Systems, mit dem Cover des Spiels in dessen Farben: Das
  Modul fällt in die Konsole, die CD dreht sich neben ihrer Hülle, beim C64
  baut sich das Bild aus dem Speicher auf, am Automaten fällt die Münze. Zehn
  Szenen, auch DOS hat jetzt eine. Der Start dauert so lange wie vorher, beim
  Blättern kosten sie nichts. Die alten Bilder bringt eine leere Datei
  `/media/fat/frontend/ladebild_alt` zurück.
- **Town: „Verlauf & Nachrichten“ ist übersichtlicher.** Links steht nur noch
  der Chat, rechts, was passiert, oben, wer online ist. Mehrere Erfolge im
  selben Spiel stehen in einer Zeile. Links/Rechts wechselt, auch zu einer
  Liste nur mit den Erfolgen. Auf der Röhre gibt es dafür die Reiter *Chat*,
  *Spielt* und *Erfolge*.
- **Das Systemmenü ist neu geordnet.** Statt acht Gruppen, von denen drei
  über zwanzig Zeilen lang waren, gibt es jetzt 15 mit klaren Namen, etwa
  *Aussehen*, *Bild & Röhre*, *Cover & Spieldaten*, *Spiele & Cores* und
  *Sicherung & Hilfe*. Keine ist länger als zwölf Zeilen, Seltenes steht
  darin unter *Erweitert*. *MiSTer-OSD öffnen*, *MiSTer neu starten* und
  *Dragend beenden* stehen direkt unter *System*. Jede Einstellung behält
  ihren Wert.
- **Neu: „Einstellung suchen“.** Der oberste Ordner im Systemmenü fragt nach
  ein paar Buchstaben und zeigt die passenden Einstellungen mit ihrer Gruppe.
  Gefunden wird auch, was nur in der Erklärung steht: „wlan“ führt zu
  *Netzwerk & Bluetooth*. Die Treffer lassen sich gleich dort schalten.
- **Kürzere Zeilen.** Die Zeilen nennen nur noch den Punkt und seinen Stand,
  ohne „-> einschalten“ dahinter. Auf der Röhre passen dadurch mehr davon ganz
  ins Bild. Was erst nach einem Neustart wirkt, sagt eine Meldung beim
  Umschalten.
- **Farbschema wechseln:** Auf HDMI blieb der Hintergrund bis zum nächsten
  Bild in der alten Farbe stehen. Jetzt wechselt alles auf einmal.
- **Suche mit dem Pad auf der Röhre:** Die Laufschrift langer Zeilen malt
  nicht mehr über den Buchstabenwähler.
- **Dragend-OSD, Beta 3.** Seine Schalter stehen jetzt unter *Start &
  Updates*, die für das Bild unter *Bild & Röhre*. „Miniaturen vorbereiten“
  macht mit „HDMI + CRT“ beide Größen in einem Durchgang: Zwei Prozesse teilen
  sich jetzt die ganze Sammlung. Bisher rechnete der zweite nur die kleinen
  Bilder für die Röhre und hatte danach nichts mehr zu tun.
- **Behoben: leere Textseiten auf der Röhre.** Unter dem Dragend-OSD zeigte die
  Röhre Seiten wie „Fehler melden“ oder Hinweise der Town nicht an, nur HDMI.
- **Entfallen: der Bildschirmspiegel** (`:8080/mirror`). Fürs Streamen nimmst
  du eine Capture-Karte am HDMI-Ausgang, mit dem Dragend-OSD auch dann, wenn du
  auf der Röhre spielst. Steht die Adresse noch als Browserquelle in OBS,
  kannst du sie dort löschen. Wer ohne Dragend-OSD nur auf der Röhre spielt und
  keine Capture-Karte hat, kann das Menü damit nicht mehr zeigen. Stream-Overlay
  und Szenenwechsel bleiben.
- **Neu als Beta: das Dragend-OSD.** Dragend ersetzt damit das Menü des MiSTer:
  Nach dem Einschalten kommt gleich Dragend, das MiSTer-Menü hat Dragends
  Aussehen, und auf Wunsch laufen HDMI und Röhre gleichzeitig. Der Installer
  fragt danach, Vorgabe bleibt die normale Variante. Wer Dragend schon hat:
  *Scripts → Frontend_OSD_Beta*, dasselbe Skript entfernt es auch wieder. Das
  Original bleibt auf der Karte und springt ein, wenn etwas schiefgeht. Es ist
  neu und auf wenigen Geräten geprüft (Handbuch, Abschnitt 3b).
- **Die Vorführung läuft jetzt auch ohne Tastatur durch.** Bisher blieb sie
  in Kapitel 3 bis zu einer Viertelstunde in der Anleitung stehen, wenn am
  MiSTer keine Tastatur steckte. Jetzt blättert sie dort und geht weiter, und
  jede Taste am Pad bricht auch dort ab. Außerdem zeigt sie die Gruppen des
  Systemmenüs wieder: Kam kurz nach dem Start der RA-Erfolgsjäger dazu, ließ
  sie alle aus.
- **Nach dem Einschalten ist das Menü früher da.** Dragend zeigt jetzt zuerst
  die Hauptseite und stellt das Systemmenü gleich danach zusammen. Auch die
  gemerkte Spieleliste und die Core-Ordner sind schneller gelesen. In einer
  Messung stand das Menü rund 0,6 Sekunden früher.
- **Das Raster blättert beim Halten schneller.** Die nächste Seite wird jetzt
  in den kurzen Pausen zwischen zwei Schritten vorbereitet, und beim Wechsel
  baut Dragend nicht mehr das ganze Bild neu auf. In einer Messung kam ein
  Schritt im Schnitt nach 77 statt 93 Millisekunden. Cover, die noch nicht
  geladen sind, brauchen wie bisher einen Moment.
- **Weniger kleine Hänger.** Einmal je Sekunde sieht Dragend nach, ob ein
  MiSTer-Skript läuft. Das dauerte rund 40 Millisekunden, jetzt sind es etwa 4,
  und beim schnellen Blättern wartet es.
- **Arcade-Cover werden vorbereitet wie die anderen.** Durch einen Fehler blieb
  Arcade dabei bisher außen vor.
- **Umschalter im Systemmenü reagieren schneller.** Bisher las Dragend dabei
  jedes Mal alle Core-Ordner neu ein, jetzt nur, wenn sich dort etwas geändert
  hat.
- **Seitenweises Blättern hält am Anfang und am Ende der Liste an.** Bisher
  sprang es über das Ende hinweg an eine Stelle weiter vorn. Dabei wurden
  Einträge übersprungen, und in der Kategorienliste ging es scheinbar rückwärts
  oder an „System“ vorbei. Das gilt für alle Ansichten, im Raster und in der
  Kachelwand auch für hoch/runter. Schritt für Schritt geht es weiter herum:
  vom ersten Eintrag mit „hoch“ zum letzten.
- **„Was macht das?“ jetzt auch auf Englisch.** Steht Dragend auf Englisch,
  erscheinen die Erklärungen zu allen Punkten des Systemmenüs auf Englisch,
  mit Vorgabe und Hinweisen. Bisher gab es sie nur auf Deutsch. Auf der Röhre
  fehlte bei zwei Erklärungen die letzte Zeile, auch das ist behoben.
- **Alle PDF-Anleitungen jetzt auch auf Englisch.** Neu sind das erklärte
  Systemmenü, die Funktionsliste, Dragend Town für Betreiber und Mitspieler,
  der Server unter Linux, SNES-Tracker und SMW-Hacks und die Hinweise zu den
  Geheimcodes. Beide READMEs haben eine Übersicht.
- **Die Spieleliste ist beim Start sofort da.** Bisher fragte Dragend erst
  jeden Spieleordner, ob sich etwas geändert hat, und zeigte dann das Menü.
  Nach dem Einschalten dauerte das in einer Messung gut 1,5 Sekunden. Jetzt
  erscheint gleich die gemerkte Liste, geprüft wird nebenher. Hat sich etwas
  geändert, wird es nachgelesen, sobald du kurz nichts drückst. Fehlt die
  USB-Platte oder das NAS noch, wartet Dragend wie bisher.
- **Dashboard blättert etwas leichter.** Wandert die Liste beim Halten mit,
  wird sie in einem Zug gezeichnet statt Zeile für Zeile.
- **Menü nach dem Einschalten früher da.** Vor dem ersten Bild sah Dragend
  für jedes Kategoriebild einzeln auf der Karte nach. Direkt nach dem
  Einschalten kostete das in einer Messung 2,7 Sekunden. Das läuft jetzt
  nebenher.
- **Kein Start beim Herunterfahren mehr.** Der MiSTer ruft die Autostart-Datei
  auch beim Ausschalten und beim Neustart auf. Dragend lief dabei noch einmal
  an. Das erkennt es jetzt.
- **Nach einem Script sieht man, dass es weitergeht.** War ein Script fertig
  (z. B. *WLAN einrichten*), blieb der Schirm fast schwarz, und „Taste
  drücken“ stand klein und dunkel oben links. Jetzt erscheint unten eine gut
  lesbare Tafel „Skript fertig – Taste drücken“, bei einem Fehler in Rot und
  mit dem Code. Die Ausgabe des Scripts bleibt darüber stehen.
- **Script aus dem MiSTer-Menü konnte den MiSTer blockieren – behoben.** Wer
  bei laufendem Dragend das MiSTer-Menü öffnete und dort ein Script startete,
  konnte hängen bleiben, bis der Strom gezogen wurde.
- **Aussetzer kurz nach dem Start behoben.** Wer RetroAchievements
  eingerichtet hat: Sobald die Erfolge aus dem Netz da waren, baute Dragend
  das ganze Menü neu auf und fragte dafür jeden Spieleordner ab. Mit einer
  USB-Platte reagierte das Pad bis zu 8 Sekunden nicht, danach kamen alle
  Eingaben auf einmal. Jetzt wird nur noch die Kategorie *RA-Erfolgsjäger*
  berechnet, und zwar im Hintergrund.
- **Zufalls-Zock auf der Röhre aufgeräumt.** Der Hinweis unten bricht dort
  auf zwei Zeilen um und lag auf „Zurück“. Behoben, bei jedem eingestellten
  Rand. Auf der Startseite bleibt das Cover jetzt über dem Hinweis, und
  lange Titel werden umgebrochen, statt unter dem Cover zu verschwinden. Auf
  HDMI ändert sich nichts.
- **Installer zerstörte fremde Programme – behoben.** Beim Installieren und
  bei jedem Update nahm er aus allen `.sh`-Dateien in `Scripts` die
  Windows-Zeilenenden heraus. Manche davon sind aber fertige Programme, zum
  Beispiel `gamesmenu.sh` und `remote.sh` (mrext) oder `zaparoo.sh`. Sie
  starteten danach nicht mehr („Bus error“). Jetzt fasst er nur noch eigene
  Dateien an, und schon das Update auf diesen Build schützt sie. Beschädigte
  Programme nennt *System → Sicherung & Hilfe → Erste Hilfe*; sie müssen einmal neu
  heruntergeladen werden. Danke an dgoosse für den genauen Bericht (Issue 2).

## v5.4 — Schneller Start, Spiele löschen, Netplay und gemeinsame Wertungen

- **Version 5.4.** Builds 411–455. README, Handbuch, alle PDFs und Bilder
  auf dem neuen Stand; die Einsteiger-Anleitung erklärt jetzt auch die
  Punkte, die seit v5.1 dazugekommen sind. Veraltete Angaben berichtigt,
  zum Beispiel: Start+Select+L+R geht mit jedem Pad, nicht nur mit
  Nintendo-Pads. Der Text fürs GitHub-Release steht in
  `docs/RELEASE_v5.4.md`.
- **Festtagsgruß auf der Röhre.** Am 24. und 31.12. lief er quer durch den
  Titel. Behoben.
- **Spiele löschen geht jetzt fast sofort.** Dragend nimmt das Spiel aus der
  Liste, statt danach alles neu einzulesen. Bei Arcade merkt es sich, welches
  Spiel welche ZIP braucht, und liest nicht mehr jedes Mal alle Dateien.
- **Der erste Start nach einem Update ist nicht mehr so zäh.** Das Update
  bereitet jetzt alle Programmteile vor; das dauert dort bis zu einer halben
  Minute. Dazu kommt das Menü nach dem Einschalten früher, weil Dragend nur
  noch die Logos prüft, die gleich zu sehen sind.
- **Schneller bedienbar nach dem Einschalten.** Zuerst kommt das Menü.
  RetroAchievements, Town, Verwaltung im Browser und Stream-Overlay starten
  jetzt erst danach, eins nach dem anderen.
- **Spiele am MiSTer löschen**, auch Arcade. Erst unter *System → Wartung*
  erlauben, dann X auf dem Spiel. Es kommt in einen Papierkorb und lässt
  sich zurückholen. Spielstände bleiben, ebenso ZIP-Dateien, die ein
  anderes Arcade-Spiel braucht.
- **Kein schwarzer Schirm mehr nach dem Einschalten.** Das Bootlogo steht
  schon da, während Dragend lädt. Das Intro danach entfällt, es geht gleich
  ins Menü. Wirkt ab dem zweiten Einschalten.
- **Früher fertig.** Die Programmdateien werden schon gelesen, während
  MiSTer hochfährt, und die halbe Sekunde Pause vor dem Laden ist weg. Der
  Bench zeigt jetzt, wo beim Einschalten die Zeit bleibt.
- **Version und Build auf einen Blick.** Sie stehen klein auf der
  Hauptseite und unter *System → Info*. A zeigt dort, was neu ist.
- **Neue Freundesnachricht.** Die Hauptseite meldet sie einmal groß mit
  Absender. Danach bleibt unten rechts ein Umschlag mit der Zahl, bis du
  die Post gelesen hast.
- **Netplay-Räume.** Die Zahl im Menü ist jetzt aktuell, bisher blieb sie
  oft auf 0 stehen. Mit Town-Bot 2.2 zählen auch GBA, Neo Geo, Arcade und
  PC mit.
- **Fußzeile.** Verschwand „2 online“, blieb ein Stück der Tastenlegende
  stehen. Behoben.
- **Coverflow und Galerie flüssiger.** Hältst du die Taste, liest der
  zweite Prozessorkern die nächsten Cover jetzt rechtzeitig voraus. Bisher
  kam er zu spät, und das Blättern wartete auf die SD-Karte.
- **Aktuelle Messwerte** in der README und in `docs/MESSUNG.md`.
- **Heft-Tests von kultboy.com.** Der Betreiber ist einverstanden. Dragend
  meldet sich dort jetzt mit eigenem Namen statt als Browser. Lehnt die
  Seite den Zugriff ab, steht das auch so da, und die gemerkte Zuordnung
  des Spiels geht dabei nicht mehr verloren.
- **Server-Paket für Linux** (nur für Betreiber einer Town). Town-Bot und
  Netplay-Server ziehen zusammen auf einen kleinen Linux-Rechner um,
  eingerichtet von Windows 11 aus. Ohne Internet versucht es der Bot-Dienst
  jetzt weiter, statt nach fünf Versuchen aufzugeben.
- **Ruhigerer Start.** Die Verzeichnisse, mit denen Dragend zu jedem
  Spiel das Cover findet, entstehen jetzt auf dem zweiten Prozessorkern
  und bleiben auf der Karte gemerkt. Neu gebaut wird nur, was sich in
  einem Ordner geändert hat.
- **Schnee bremst weniger.** Das Prüfen des Bildes nach jedem
  Schneeschritt war unnötig aufwendig.
- **Schneller zeichnen.** Ein Schritt beim Blättern wird jetzt gesammelt
  und in einem Zug gezeichnet, statt in rund zwanzig einzelnen
  Aufrufen. Jeder Bildpunkt wird dabei nur noch einmal geschrieben. Das
  Bild ist genau dasselbe wie vorher.
- **Ein Bild für Spiele ohne Cover.** Statt „kein Artwork“ steht dort
  jetzt eine alte Spieleschachtel mit dem Namen des Spiels, für Ordner
  ein Ordner im gleichen Stil. Die Bilder bleiben im Speicher und sind
  auch beim schnellen Blättern sofort da. Ebenen aus lauter Ordnern
  zeigen damit auch Raster, Galerie und Coverflow.
- **Arcade öffnet schneller.** Bisher ordnete Dragend bei jedem Öffnen
  alle Fassungen aus `_alternatives` neu, bei großen Sammlungen fast
  zwei Sekunden lang. Jetzt wird das im Leerlauf vorbereitet und gemerkt.
- **Code aufgeräumt.** Funktionen, Texte und Dateien, die niemand mehr
  benutzt, sind weg – darunter der alte Spiele-Katalog des Zufalls-Zock
  (samt seiner Cache-Datei auf der Karte) und 30 MB Bau-Dateien im Repo.
  An der Bedienung ändert sich nichts. Ein Test meldet neue Reste.
- **Aufräumen.** Neuer Punkt *System → Wartung → „Aufräumen“*: findet
  Cover und Miniaturen von Spielen, die es nicht mehr gibt, mit Anzahl
  und Größe je System. Cover kommen erst in einen Papierkorb und lassen
  sich zurückholen. Fehlt ein USB-Laufwerk oder NAS, bleibt alles davon
  liegen. Von selbst wird nichts gelöscht – sind Spiele verschwunden,
  kommt nur ein Hinweis.
- **Schneller blättern.** Ohne Musik startete jeder Tastendruck für den
  Tastenton ein Programm, und das hielt Dragend jedes Mal kurz auf –
  in den Kachelansichten rund die Hälfte der Rechenzeit je Schritt. Der
  Start kostet jetzt fast nichts mehr. Dazu weniger Fragen an die Karte,
  ein schneller Seitenwechsel in der Galerie, und in der Liste liest der
  zweite Kern das nächste Cover auch beim Antippen voraus.
- **Hintergrund macht Pause.** Cover-Download, Miniaturen und
  JPG-Umstellung stehen, solange geblättert wird, und laufen zwei
  Sekunden nach der letzten Taste weiter.
- **Fehler behoben.** In Galerie und Coverflow fehlten manchmal die
  unteren Textzeilen; auf der Hauptseite blieb der Rand der alten Karte
  stehen; im Karussell waren bei 720p Buchstaben unten abgeschnitten;
  Dashboard im Hochformat und lange Meldungen auf der Röhre liefen über
  den Rand. Der Cover-Download ließ sich nach einem Start beim
  Einschalten nicht abbrechen. Bei manchen Pads galten L2/R2 als
  gedrückt, ohne dass sie jemand berührte.
- **Ansichtswechsel ohne Aufploppen.** Seit Build 432 brach jeder
  Seitenaufbau ab, sobald eine Taste wartete – beim Wechsel per
  Tastenkombination schon durch das Loslassen: ein Bild stand, die
  anderen kamen erst beim Scrollen. Jetzt darf nur noch das Nachzeichnen
  im Leerlauf abbrechen, und es kommt danach wieder. Außerdem sammeln
  sich die Kategoriebilder früherer Ansichten nicht mehr im Speicher an
  (seit Build 433): geschützt sind nur die der aktuellen Ansicht, und
  höchstens die Hälfte des Bildspeichers.
- **Flüssigere Kachelansichten.** Das Ruckel-Protokoll zeigte in Raster,
  Galerie und Coverflow vor allem zwei Posten: alte Miniaturen (vor
  Build 201, zlib, rund 1 MB je großem Cover) von der Karte lesen und
  entpacken, und je Kachel zwei Kartenfragen beim Vorauslesen. Die
  Kartenfragen erledigt jetzt der Nachlade-Faden. Die alten Miniaturen
  stellt Dragend einmal im Hintergrund auf JPG um (niedrigste Priorität,
  angehalten im Spiel, Zeiten und Namen bleiben).
- **Kein zweites Laden der Spieleliste.** Kommen kurz nach dem Start die
  RetroAchievements-Daten an (oder wird aus einem anderen Grund neu
  aufgebaut), las Dragend die ganze Spieleliste noch einmal aus der
  Datei – gemessen 770 ms bei 41.000 Spielen. Jetzt bleibt sie im
  Speicher, solange sich weder Ordner noch Cache-Datei geändert haben.
  Das Protokoll nennt bei jedem Neuaufbau den Anlass und die Dauer.
- **ROM-Ordner selbst finden.** Neuer Punkt *System → Wartung → „ROM-Ordner
  suchen“*, der auch am Ende der Einrichtung läuft. Er findet Ordner, die
  anders heißen („Super Nintendo“, „SFC“, „Sega Genesis“) oder woanders
  liegen (z. B. `/media/usb0/ROMs/snes`), am Namen oder an den Dateien.
  Jeder Fund wird einzeln bestätigt, danach stehen die Spiele in der
  richtigen Kategorie. Verschoben wird nichts.

- **Miniaturen im Hintergrund vorbereiten.** „Miniaturen vorbereiten“
  bietet zuerst „Im Hintergrund“ an: Das Frontend bleibt bedienbar, die
  Miniaturen entstehen mit niedrigster Priorität, im Spiel pausiert es.
  „Jetzt hier“ ist der bisherige, schnellere Weg. Nach dem Cover-Download
  im Hintergrund kommen die Miniaturen von selbst dazu: eine Einrichtung,
  ein Klick.

- **Boxarts im Hintergrund laden.** „Boxarts nachladen“ und der
  Boxart-Schritt der Einrichtung bieten zuerst „Im Hintergrund laden“ an:
  Das Frontend bleibt bedienbar, die Cover erscheinen nach und nach, am
  Ende kommt eine Meldung. Während ein Spiel läuft, pausiert der
  Download. Läuft er schon, zeigt der Menüpunkt den Stand und bietet das
  Abbrechen an. Wer neu ist, muss bei der Einrichtung nicht mehr zusehen,
  bis tausende Cover da sind.

- **Pad-Tasten wie im OSD.** Jedes Pad, das im MiSTer-OSD unter „Define
  joypad buttons“ eingerichtet ist, liegt jetzt auch im Frontend so: Bei
  einem 8BitDo bestätigt die rechte Taste (A), die untere (B) geht
  zurück. X, Y, L2/R2 und das Steuerkreuz kommen ebenfalls aus der
  Belegung, auch wenn sie dort auf Tasten oder einer ungewöhnlichen Achse
  liegen. Neuer Schalter unter *System → Eingabe & Sprache*:
  automatisch, AN oder AUS. „Automatisch“ lässt alles beim Alten, wenn du
  im Frontend schon selbst getauscht oder eigene Pad-Tasten gespeichert
  hast. Die Belegungsdatei wird nur gelesen.

- **Hauptseite blättert schneller.** In der Galerie kostete jeder
  Seitenwechsel der Leiste 110–130 ms statt 30–50 ms, weil dafür das ganze
  Bild neu entstand. Jetzt werden nur die Leiste, das große Bild und der
  Text neu gezeichnet. Die Weihnachtsdeko wird nur noch gemalt, wenn sich
  darunter etwas geändert hat. Die Kategoriebilder der gewählten Ansicht
  holt ein eigener Lader im Hintergrund, der beim Blättern nicht abbricht.
  Im Karussell kommt damit nicht mehr jedes Foto beim ersten Umlauf von
  der Karte.

- **Kein Warten mehr auf Bilder, wenn du drückst.** Gemessen am Gerät: nach
  dem Wechsel ins Raster lud das Nachzeichnen 1,9 s lang Kategoriebilder
  von der Karte, und ein Druck nach rechts wartete 3,4 s. Jetzt hört ein
  Seitenaufbau mit dem Laden auf, sobald eine Taste wartet. Die Bilder
  kommen im nächsten ruhigen Moment. Außerdem pausiert das Vorbereiten
  der Bildverzeichnisse im Hintergrund, solange gezeichnet wird.

- **Uhr ohne Sprung, Warten ohne Uhr.** Hat der MiSTer selbst eine
  Zeitzone, stellt Dragend die Uhr jetzt in UTC und rechnet keinen
  eigenen Versatz mehr dazu. Vorher sprang die Uhr kurz nach dem Start
  eine Stunde zurück. Auf dem Python des MiSTer legte so ein Sprung
  jedes Warten mit Frist eine Stunde lang still: den Probenehmer des
  Ruckel-Protokolls, den Eingabe-Wächter und die RetroAchievements-Abfrage
  im Spiel. Diese drei warten jetzt sprungfest, und das Protokoll
  vermerkt einen Sprung als `UHR-SPRUNG:`.

- **Ruckel-Protokoll: wo genau.** Zu jedem Ruckler steht jetzt auch die
  Stelle im Programm, an der Dragend gerade rechnete, und blockiert etwas
  länger als 150 ms alles andere, nennt eine eigene Zeile den
  Verursacher. Damit lassen sich Raster, Galerie und die Startphase
  gezielt beschleunigen.
- **Ruckel-Protokoll.** Mit der Datei `/media/fat/frontend/ruckel_protokoll`
  schreibt Dragend zu jedem Ruckler, wer in diesem Moment gerechnet hat:
  jede Hintergrund-Aufgabe von Dragend einzeln, das System mit beiden
  Kernen, das Warten auf Karte oder USB und andere Programme. Ohne die
  Datei kostet es nichts. Grundlage, um das gelegentliche Stocken gezielt
  zu beheben.
- **GitHub auf Englisch, Installer als eine Datei.** Die Startseite auf
  GitHub (`README.md`) ist jetzt englisch, die deutsche Fassung liegt in
  `README_DE.md` – oben in beiden der Wechsel zur anderen Sprache. Ganz
  oben steht „In drei Schritten installiert“ mit einem festen Download:
  *Releases → Dragend Installer* (`Frontend_Install.sh`), den ein eigener
  Workflow aktuell hält. Die Datei nach `/media/fat/Scripts/` kopieren,
  am MiSTer *Scripts → Frontend Install* – sie lädt und installiert alles
  selbst. Die wichtigsten Meldungen des Installers jetzt auch auf
  Englisch.
- **Die Vorführung zeigt jetzt alles – in neun Kapiteln.** Neu Kapitel 7
  *Zusammen spielen: Town und Netplay* (was Town und Netplay können und
  wie es bei dir steht, dann Town-Menü, Tafel, Town-Fenster und die
  Netplay-Räume live) und Kapitel 8 *Alles, was Dragend kann* (eine
  Übersicht mit deinen echten Werten – RetroAchievements, Attract-Modus,
  Bibliothek, Hefte und Wertungen, Streamen, Sicherung, Geheimnisse,
  Verwaltung im Browser, Dragend PC –, dann jede Gruppe des Systemmenüs
  live, Erste Hilfe, Speicherplatz, Netzwerk & Bluetooth, Geheimnisse
  und das CRT-Testbild). Nur ansehen: die Vorführung drückt nie A, tritt
  keinem Raum bei und speichert nichts.
- **Netplay von der Town einrichten – mit dem Pad (Town-Bot 2.1).** Der
  Betreiber hinterlegt einmal in Discord `/netplay-adresse <Adresse>:7845`;
  danach holt Dragend unter *System → Dragend Town → Netplay einrichten
  (von der Town)* Adresse und Schlüssel selbst beim Town-Bot, schlägt den
  Town-Namen vor, lädt und prüft misternetplay und schaltet mit A
  Netplay ein – ohne Tastatur, ohne Abtippen, nichts davon im Repo. Der
  Bot gibt den Zugang nur angemeldeten Mitspielern und nur verschlüsselt
  (Heimnetz, Tailscale, Funnel); den Schlüssel liest er immer frisch aus
  `netplay-server.ini`. Das Script fragt bei eingerichteter Town zuerst
  dort nach; ohne Town bleibt alles wie bisher.
- **Netplay in einem Rutsch einrichten.** Neues Script *Scripts →
  Frontend Netplay Einrichten* (auch in Dragend unter *System →
  Scripts*, braucht eine Tastatur): fragt Adresse, Schlüssel und Namen,
  prüft den Server, lädt misternetplay v0.8 (oder nimmt die ZIP von der
  Karte), prüft jede Datei gegen ihre Prüfsumme, spielt sie auf, trägt
  die drei Zeilen in `netplay.ini` ein und schaltet auf Wunsch Netplay
  ein. Der Town-Bot liest `key=` jetzt wie der Netplay-Server (ab `;`
  oder `#` ist Kommentar).
- **Netplay mit misternetplay (Town-Bot 2.0).** Läuft der Netplay-Server
  von misternetplay (ab v0.8) auf demselben Rechner wie der Town-Bot – am
  einfachsten die Bot-EXE in den Ordner „Server“ neben
  `netplay-server.ini` legen –, meldet der Bot offene Räume und Beitritte
  im Town-Kanal (höchstens drei je Spieler in zehn Minuten), schreibt sie
  ins Town-Fenster und den Ticker, zeigt sie auf der Tafel und mit
  `/netplay`. Der Schlüssel wird nie ausgegeben, Spiele verteilt der Bot
  nicht. In Dragend neu: *System → Dragend Town → Netplay-Räume* – die
  offenen Räume, die das Netplay-Hauptprogramm des MiSTer holt, A tritt
  bei; erscheint nur mit Netplay-Cores und sagt, was noch fehlt
  (netplay_on, `server=` in netplay.ini). Handbuch 8l-6; unter Linux den
  Schlüssel als `netplay_schluessel` in `town_bot.json`.
- **Durchsicht: nichts geht mehr bei voller Karte verloren.** Spielzeit,
  Tagebuch, Favoriten, Zuletzt gespielt, Erfolge, Geheimnisse und alle
  Einstellungen (Ansichten, Schrift, Hintergrund, Lautstärke, Sprache,
  Zeitzone, Ziehung Spannung, Attract-Verzögerung, Tastenbelegung …)
  werden jetzt ganz oder gar nicht geschrieben – bei voller SD-Karte oder
  Stromausfall bleibt der alte Stand, statt einer leeren Datei. Ebenso die
  Sicherungen von MiSTer.ini und user-startup.sh und die Cover von
  *Boxarts nachladen*. Dazu: das Zählen der Titel nach einem Start und die
  Spielelisten der Verwaltung im Browser geben zwischendurch Rechenzeit ab
  (weniger Ruckler), und der Attract-Modus schützt Spielstände auch auf
  USB (OSD „Speicher: USB“).
- **Town-Bot für Linux (Bot 1.9).** Neben der Windows-EXE gibt es jetzt
  ein Linux-Paket (`tools/town_bot_linux_paket.py` →
  `Dragend_Town_Bot_Linux.tar.gz`) für einen Raspberry Pi ab 2B, einen alten
  PC oder einen Server: `installieren.sh` legt eine eigene Python-Umgebung
  an, `start.sh` fragt einmal nach dem Token, `dienst_einrichten.sh` macht
  daraus einen systemd-Dienst, der von selbst startet. Token und
  Spielerdaten sind dort nur für den eigenen Benutzer lesbar.
- **Attract-Modus: Systeme wählen.** Unter *System → Optionen →
  „Attract-Modus: Systeme“* lässt sich jedes System einzeln an- und
  ausschalten (etwa nur SNES und NES) – für Cover und Gameplay, Arcade
  inklusive. Keines gewählt heißt: alle, auch künftige.
- **Lautstärke durchklicken ohne Hänger.** Jeder Druck auf *Anzeige &
  Sound → Lautstärke* hat alle Menü-Töne gelöscht und in Python neu
  gerechnet – auf dem MiSTer Sekunden, in denen das Frontend hing. Jetzt
  werden die Töne einmal je Start gerechnet und danach nur noch in C
  umskaliert (wenige Millisekunden), ohne Lücke.
- **Vorführung mit SNES/Mega Drive, zufälligem Spiel, eigenem Test und
  Dragend Town.** Die Spieleliste-Stationen und die Messung laufen durch
  SNES oder Mega Drive statt durch die längste Liste (oft Arcade oder
  C64). Kapitel 3 startet ein zufälliges SNES-Spiel – bevorzugt eins mit
  Anleitung, bekanntem Kultboy-Test und eigener Wertung – und zeigt danach
  Anleitung, Heft-Test und neu den eigenen Wertungskasten (nur ansehen).
  Kapitel 6 endet mit Dragend Town: Town-Menü, Tafel und Town-Fenster
  (mit Town-Bot; es wird nichts gesendet).
- **Attract-Modus mit Gameplay.** Unter *System → Optionen →
  „Attract-Modus zeigt“*: nur Cover (wie bisher, Vorgabe), Cover + Gameplay
  (30 Sekunden Cover, dann läuft das gezeigte Spiel) oder nur Gameplay;
  darunter *„Attract-Gameplay je Spiel“* von 30 Sekunden bis 3 Minuten.
  Gespielt wird nur auf Arcade und Modul-Konsolen, die ohne BIOS und ohne
  Eingabe anlaufen. Jede Taste beendet, auch mitten im Spiel. Nichts wird
  gemerkt (Spielzeit, Erfolge, Zuletzt gespielt), und Spielstände bleiben,
  wie sie waren: Neues wird danach entfernt, ein veränderter Stand
  zurückgeschrieben.
- **Zufalls-Zock und Musik-Schalter schneller.** Musik an/aus,
  Musik-Quelle und Lautstärke bauten bei jedem Druck alle Kategorien neu
  auf (bei großen Sammlungen Sekunden) – jetzt wird nur die Beschriftung
  im Systemmenü aufgefrischt. Der Zufalls-Zock prüft vor dem ersten Bild
  nicht mehr jeden Titel gegen die gespielt-Liste, nur noch die gezogenen,
  und die drei Spielzeilen haben bei jeder Ziehung dieselbe Schriftgröße
  (lange Titel werden gekürzt, das System bleibt stehen; nichts ragt mehr
  über den Rand).
- **Komplettlauf ohne Hänger (Dragend PC 1.4).** Der Komplettlauf fragte
  je System alle Spiele ohne Cover auf einmal ab; bei einem großen System
  dauerte das länger als 30 Sekunden („nicht erreichbar: timed out“), und
  so lange stand das Frontend am Fernseher fast still. Jetzt wird in
  kurzen Teilen gesucht (`/api/cover_fehlend`, 400 Spiele je Anfrage, mit
  Pause dazwischen), Systeme ohne Boxart-Download werden gar nicht erst
  durchsucht, und der MiSTer gibt beim Suchen alle 20 Spiele kurz Rechenzeit
  ab – auch auf der Cover-Seite und im Browser. Braucht Build 417 und
  Dragend PC 1.4 (Release pc-v1.4).
- **Dragend PC 1.3: Cover laden und Miniaturen in einem Durchgang.** Auf
  der Seite *Miniaturen* holt **Cover laden und Miniaturen rechnen** die
  fehlenden Cover am PC selbst (dieselbe Quelle und Zuordnung wie
  *Boxarts nachladen* am MiSTer), legt sie als JPEG nur im Cover-Ordner
  der jetzigen Betriebsart ab (der MiSTer legt PNG und JPEG ab), lässt den
  Auftrag erstellen und rechnet gleich die Miniaturen – der MiSTer rechnet
  nichts. Am MiSTer selbst bleibt alles wie bisher. Braucht Dragend ab
  Build 416; Dragend PC als neues Release pc-v1.3.
- **Downloads mit Zertifikat, über IPv4 und mit echtem Grund.** Der
  Installer lädt zuerst mit Zertifikatsprüfung (mit den Zertifikaten, die
  MiSTer bzw. Update All mitbringen) und nur über IPv4 – die Meldung
  „Erster Versuch fehlgeschlagen … OHNE SSL-Zertifikatsprüfung“ bei jedem
  Update ist damit weg. Scheitert es, steht der Grund da (DNS, keine
  Verbindung, Zeitüberschreitung, Zertifikat samt falscher Uhr); ohne
  Prüfung nur noch bei einem Zertifikatsproblem. *Spieledaten nachladen*
  und der Boxart-Download fragen nur IPv4 an (statt „Errno 97 Address
  family not supported“), nennen den echten Fehler (z. B. von einem
  DNS-/Werbeblocker gesperrt), laden notfalls über curl, und ist GitHub
  nicht erreichbar, steht das einmal da statt hunderter Zeilen.
- **Spieledaten mit Entwickler, ruhigerer Start.** *Spieledaten
  nachladen* holt aus der libretro-Datenbank jetzt auch **Entwickler,
  Publisher und Spielreihe** (bisher nur Gattung, Jahr, Spielerzahl). Der
  Entwickler steht in der Info-Zeile und füllt Filter, „Ähnliche Spiele“
  und das Retro-Quiz. Ein zweiter Lauf lädt nur die neuen Datenbanken.
  Bei voller SD-Karte bleibt die alte Datei ganz (Meldung statt halber
  Datei), eine abgeschnittene Datenbank im Zwischenspeicher wird neu
  geholt. Nach dem Start rechnet der Sammlungs-Index der gemeinsamen
  Wertungen nicht mehr neben der Bedienung (er wartet, solange du
  drückst, und merkt sich die Schlüssel), und Wertungen und Ticker holt
  der Town-Herzschlag erst eine Minute nach dem Start.
- **Town-Ticker, Retro-Quiz des Tages und Miniaturen in Paketen.** Der
  **Town-Ticker** zeigt unten auf der Hauptseite, was in der Town
  passiert (wer was spielt, Erfolge, Wertungen, Quiz, Nachrichten) – alle
  8 Sekunden die nächste Meldung der letzten 12 Stunden, nur ab 640
  Punkten Breite, Vorgabe AUS (*System → Dragend Town* oder im Browser).
  Das **Retro-Quiz des Tages** (*System → Dragend Town*, geht auch ohne
  Town) stellt zehn Fragen aus Entwickler, Jahr und Gattung der eigenen
  Spiele – 100 Punkte je richtige Antwort plus bis zu 50 Tempo-Bonus, auf
  HDMI mit vier Antwortkästen, auf der Röhre als Liste. Es zählt der erste
  Versuch des Tages; er geht in den Kanal, ins Town-Fenster und in die
  Tagesliste (Discord: `/quiz`, **Town-Bot 1.8** – die EXE einmal neu
  bauen lassen). Im Browser gehen fertige Miniaturen jetzt **in Paketen**
  (bis 48 Stück bzw. 4 MB je Anfrage, zwei gleichzeitig) über eine offen
  gehaltene Verbindung zum MiSTer, der den Auftrag nur noch einmal je
  Paket liest.
- **Ähnliche Spiele, Filter „nie gespielt“ und das Farbschema im
  Browser.** Im Kontextmenü eines Spiels sucht **Ähnliche Spiele** ohne
  Netz bis zu 20 passende Spiele desselben Systems – nach Gattung,
  Entwickler, Jahr und Spielerzahl – und öffnet sie als eigene Liste
  „Ähnlich wie …“; B führt genau zum Ausgangsspiel zurück. Der Filter hat
  eine fünfte Zeile **Gespielt** (*gespielt* / *nie gespielt*, aus der
  eigenen Spielzeit); als Kategorie gemerkt baut er sich nach jedem Spiel
  neu. In der Verwaltung im Browser gibt es den Reiter **Farben**: das
  eigene Farbschema mit Farbwählern, Vorschau, Kontrast-Warnung,
  „Speichern und einschalten“ sowie Export und Import als Datei. Der
  Filterdialog passt mit fünf Zeilen auch auf die Röhre.
- **Gemeinsame Wertungen über Dragend Town.** Wer seine Wertungen mit der
  Town teilt (*System → Dragend Town → Wertungen mit der Town teilen* oder
  im Browser, Vorgabe AUS), sieht auch die der anderen – und aus allen
  entsteht eine **Town-Wertung** (der Schnitt ab 2 Wertungen, ab 3 mit
  Stempel TOWN HIT). Sie steht im **Steckbrief**; im Kontextmenü öffnet
  **Town-Meinungen** den **Meinungskasten** (jeder Tester mit Prozent,
  Pegel und Kurzfazit); **Geschmack mit Mitspieler vergleichen** zeigt,
  wie gleich ihr wertet, eure größten Streitfälle und was er mag, das du
  noch nicht kennst; im **Testarchiv** gibt es den Ordner *Dragend Town*
  mit Town-Hits, Streitfällen, „Nur du liebst es“ und „Von der Town
  empfohlen“ (nur Spiele aus deiner Sammlung). Eine neue Wertung steht im
  Kanal und im Town-Fenster, die Tafel zeigt das **Spiel der Woche**, in
  Discord gibt es `/wertung` und `/town-hits`. Dasselbe Spiel erkennt
  Dragend an System und Namen ohne Region und Version („Turrican II
  (Europe)“ = „Turrican 2“), Hacks bleiben eigene Spiele. Geschickt werden
  nur Spielname, System, Prozente und Kurzfazit; wer nicht teilt, sieht
  keine fremden Wertungen, Ausschalten löscht die eigenen beim Bot.
  Braucht den **Town-Bot 1.7** (die EXE einmal neu bauen lassen).

## v5.3 — Dragend Town, die Verwaltung im Browser und Dragend PC

- **Version 5.3.** Neue Bilder im README und im Handbuch – alle direkt aus
  Dragend erzeugt, mit Platzhalter-Covers –, alle Anleitungen als PDF neu.
  **Dragend PC** liegt als eigenes Release auf GitHub (*Dragend PC pc-v…*);
  die Links in README und Anleitungen zeigen jetzt direkt dorthin statt auf
  „das neueste Release“, das ab 5.3 Dragend selbst ist. Die Bilder im
  Handbuch werden auf GitHub wieder angezeigt (falscher Pfad). Neu dabei:
  die Weihnachts-Deko, die Town-Tafel und das Town-Fenster im README und
  in der Mitspieler-Anleitung. Der Text fürs GitHub-Release steht in
  `docs/RELEASE_v5.3.md`.

- **Town-Tafel und Town-Fenster neu gestaltet.** Die Tafel ist jetzt eine
  Anzeigetafel im Stil des Wertungskastens: wer gerade am MiSTer ist als
  farbige Streifen je System, die Spielzeit der Woche mit Gold/Silber/Bronze
  und Pegel, die RA-Erfolge und der Stempel „Wochensieger“. Das Town-Fenster
  ist ein Chat: Ereignisse mit eigenen Symbolen, Nachrichten als Blasen (die
  eigenen rechts), Tagestrenner, rechts wer online ist und die Post. Auf der
  Röhre bleibt es bei den Textseiten.
- **Start wieder schneller.** Der RetroAchievements-Abruf startet erst, wenn
  die Kategorien stehen – mit Build 408 lud er seine Netz-Bibliotheken genau
  während des Aufbaus und bremste ihn.
- **Schnellerer Start.** Dragend lädt Netz- und Server-Bibliotheken erst,
  wenn sie gebraucht werden (meist im Hintergrund nach dem ersten Bild) – am
  PC gemessen lädt das Programm dadurch rund ein Viertel schneller. Die
  Sammlungen („Dieses Jahr entdeckt“, „Kurzweilige Spiele“) suchen beim Start
  nur noch ihre paar Spiele, statt die ganze Sammlung durchzugehen – gleiches
  Ergebnis, etwa dreimal so schnell. Der Bench (Abschnitt A) zeigt den Start
  jetzt feiner aufgeteilt.
- **Dragend Town von überall, mit Anleitung für Mitspieler.** Der Town-Bot
  (1.6) lässt sich über **Tailscale Funnel** kostenlos und verschlüsselt
  (`https`) aus dem Internet erreichen, ohne Freigabe im Router. Die Adresse,
  die `/anmelden` verschickt, stellt der Admin in Discord mit
  **`/town-adresse`** ein. Hinter Funnel sperrt der Bot nach Fehlversuchen nur
  den, der falsch klopft, nicht alle. Neu: **`Dragend_Town_Mitspieler.pdf`**
  – alles für Mitspieler Schritt für Schritt mit echten Bildern – und die
  überarbeitete **`Dragend_Town_Einrichtung.pdf`** für den Betreiber. Mit
  `https`-Adresse nennt „nicht erreichbar“ keine Firewall mehr. Behoben: im
  Browser trug der Knopf „Town-Bot entfernen“ den Text einer Fehlermeldung.
- **Schnee pausiert beim Blättern, Spieleliste schneller beim Halten.**
  Solange du blätterst, fällt kein Weihnachts-Schnee; nach etwa einer
  Sekunde Ruhe setzt er an denselben Stellen wieder ein (liegender Schnee
  kostete am Gerät rund 19 ms je Tastendruck). Hältst du in einer langen
  Spieleliste die Taste, zeichnet die Liste die Namen und Randbalken der
  übrigen Zeilen jetzt in einem Rutsch statt Zeile für Zeile – Bild für
  Bild genau dasselbe, nur mit weniger Aufwand.
- **Town-Fenster und Freundesnachrichten.** Mit dem Town-Bot (ab 1.5) gibt es
  am MiSTer ein eigenes **Town-Fenster** – der Verlauf wie im Discord-Kanal,
  auch mit dem, was direkt in Discord geschrieben wird – und man kann von dort
  in den Kanal schreiben: mit angeschlossener Tastatur (Groß/klein, Umlaute,
  Satzzeichen) oder per **Schnellnachricht** mit dem Pad. Dazu **Post**:
  Freundesnachrichten von Spieler zu Spieler mit Antworten, Löschen,
  Blockieren und auf Wunsch zusätzlich als Discord-Direktnachricht. Neue Post
  zeigt die Hauptseite unten als „Post: 1“. Alles aus, bis man es einschaltet;
  die Nachrichten laufen über den Bot (kein verschlüsselter Messenger).
- **Town-Bot 1.4: Testnachricht sichtbar, Fehler mit Grund.** Die
  Testnachricht aus Dragend steht jetzt auch im Town-Kanal („👋 … ist mit der
  Dragend Town verbunden.“), und das Bot-Fenster zeigt jede Verbindung und
  jede Abweisung mit Uhrzeit sowie den Town-Kanal. Geht es nicht, sagt
  Dragend am Fernseher und im Browser, woran es liegt: Bot nicht erreichbar
  (Fenster, Adresse, Windows-Firewall), Schlüssel unbekannt oder zu viele
  Fehlversuche. Das Handbuch erklärt die Firewall-Freigabe Schritt für Schritt.
- **„2 online“ auf der Hauptseite.** Mit dem Town-Bot (ab Version 1.3) steht
  unten rechts neben Uhr und Netzwerksymbol, wie viele andere gerade am
  MiSTer sind – mit grünem Punkt. Die Zahl kommt einmal pro Minute im
  Hintergrund; beim Zeichnen wird nichts geladen, und neu gezeichnet wird
  nur, wenn sich die Zahl ändert und gerade niemand bedient.
- **Town-Bot 1.2: Token beim Einfügen bereinigt.** Beim ersten Start unter
  Windows konnte beim Einfügen ein unsichtbares Steuerzeichen in den Token
  geraten; der Bot brach dann mit „Forbidden control character detected in
  headers“ ab. Der Bot entfernt solche Zeichen jetzt, prüft die Form des
  Tokens (drei Teile mit Punkten) und fragt bei Unsinn neu. Ein schon
  gespeicherter Token wird beim nächsten Start von selbst bereinigt. Andere
  Fehler beim Start zeigt er verständlich an, statt abzustürzen.
- **Town-Bot 1.1: Windows-Bau repariert.** Der Bau der `Dragend-Town-Bot.exe`
  brach bei GitHub schon in der Prüfung ab: Windows gibt dort Text in
  cp1252 aus, und Emoji bzw. das unsichtbare Leerzeichen, mit dem der Bot
  Erwähnungen entschärft, ließen sich nicht ausgeben. Der Bot selbst
  ersetzt solche Zeichen jetzt in seiner Ausgabe, statt sich zu beenden –
  wichtig für Server- und Nutzernamen mit Emoji. Die EXE gibt es nicht mehr
  unter *Releases*: Der Bot ist nur für den Server-Admin, er baut ihn bei
  Bedarf von Hand (*Actions* → „Dragend Town Bot“ → *Run workflow*).
- **Dragend Town mit eigenem Bot.** Der neue *Dragend Town Bot* (zum
  Testen als `Dragend-Town-Bot.exe` für Windows) hält im Discord eine
  angepinnte **Live-Tafel** aktuell – wer gerade am MiSTer ist, was gespielt
  wird, Spielzeit und RA-Erfolge der Woche – und beantwortet `/wer`,
  `/bestenliste` und `/spiel`. Mitspieler holen sich mit `/anmelden` einen
  persönlichen Schlüssel und tragen ihn im Browser (Reiter *Town*) ein. Die
  Tafel gibt es auch **am Fernseher** unter *System → Dragend Town*.
  „Mich auf der Tafel zeigen“ ist ein eigener Schalter, aus, bis man ihn
  einschaltet.
- **Dragend Town: Discord.** Dragend schreibt auf Wunsch in einen Kanal
  des Dragend-Discord-Servers: wer gerade was spielt, neue
  RetroAchievements-Erfolge und „Mitspieler suchen“ fürs Netplay (aus dem
  Kontextmenü eines Spiels) – mit eigenem Spitznamen, alles einzeln
  schaltbar und aus, bis man es einschaltet. Eingerichtet wird im Browser
  (Verwaltung, Reiter *Town*), geschaltet am Fernseher unter *System →
  Dragend Town*. Die Webhook-Adresse bleibt geheim: nur gekürzt angezeigt,
  nicht in Sicherungen, im Fehlerbericht geschwärzt.
- **Update All aus dem MiSTer-OSD: Dragend wartet.** Läuft ein Skript aus
  dem MiSTer-Menü (*Scripts*), zeichnet Dragend nichts, sucht keine
  Ordner, schaltet die Musik aus und lässt die Tasten beim Skript – auch B
  oder Esc holen es nicht mehr mittendrin zurück. Danach kommt Dragend
  wie nach einem Spiel zurück.
- **RetroAchievements vorbereitet:** Schalter für das MiSTer-eigene
  Erfolgs-Popup und die Startbox erscheinen, sobald ein RA-Programm sie
  kennt (heute noch keins).

- **RetroAchievements: Ton und Hardcore.** Unter *Popups & Anzeige* gibt
  es die neue Gruppe **Ton & Modus**: der Ton bei einem Erfolg (eingebaut,
  aus oder ein eigener aus `/media/fat/achievement_sounds`) und der
  Hardcore-Modus. Sie erscheint nur, wenn dein RA-Programm diese
  Einstellungen kennt (z. B. Sutes RA-Fassung ab v1.17).

- **Ausstieg am Pad: L+R+L2+R2.** Ein 8BitDo-Empfänger im
  PlayStation-Classic-Modus meldet sich bei Select-Kombinationen selbst ab
  und neu an. Solche Pads nehmen jetzt automatisch **L + R + L2 + R2**
  (kurz halten). Einstellbar unter *System → Eingabe & Sprache →
  Ausstieg am Pad* (automatisch / L+R+Select+Start / L+R+L2+R2). Alle
  anderen Pads bleiben bei L+R+Select+Start.

- **Pads nach der OSD-Belegung.** Das Frontend liest jetzt mit, wie du
  ein Pad im MiSTer-OSD unter *Define joypad buttons* belegt hast. Pads
  ohne die üblichen Select/Start-Nummern (z. B. ein Empfänger im
  PlayStation-Classic-Modus) funktionieren damit im Menü und beim
  Ausstieg. Liegt dein OSD auf Select+Start, gilt an diesem Pad
  **L + R + Select, eine Sekunde halten** – sonst ginge das OSD mit auf.
  Alle anderen Pads bleiben wie bisher.
- **Ohne Tastatur nicht mehr im OSD hängen.** Das F9 für den Bildwechsel
  geht nur noch an ein Gerät, das F9 senden kann – notfalls an eine
  eigene virtuelle Tastatur. Nach der Rückkehr aus einem Spiel wird es
  wie beim Start nachgedrückt, solange MiSTer noch sein Menü zeigt.

- **Dragend PC: ROMs sehen, Cover-Miniaturen, Namen kopieren.** Unter
  *ROMs* steht links die Liste der ROMs des Systems – mit Suche, *Am
  Fernseher* starten und *In den Papierkorb*. Unter *Bewertungen* steht
  vor jeder Wertung eine kleine Miniatur des Covers. Die Spiele *Ohne
  Cover* lassen sich markieren und mit Strg+C oder der rechten
  Maustaste kopieren (Name oder Dateiname, eine Zeile je Spiel). Ist das Frontend auf dem MiSTer älter als das Programm,
  sagt es das jetzt (statt „Fehler: unbekannt“) – dann am MiSTer
  *Frontend Install* noch einmal ausführen.

- **Dragend PC, neu gestaltet.** Dunkel in den Farben des Dragend-Logos,
  Leiste links, Kacheln rechts, das Drachen-Emblem als Programmsymbol.
  Unter *Cover* stehen jetzt die Spiele **ohne Cover** – Bild wählen oder
  direkt auf die Zeile ziehen. Neu: **Arcade** bei den Cover-Systemen
  und der Bereich **Bewertungen** mit den eigenen Wertungen im Heft-Stil.
- **Auftrag für PC/Browser hängt nicht mehr scheinbar.** Die letzte
  Phase (was liegt schon da?) hat jetzt eine Anzeige und ist deutlich
  schneller.
- **Cover im Browser:** auch Arcade; ein eben gesetztes Cover zählt
  sofort mit.

- **Dragend PC: der Bau auf GitHub läuft durch.** Eine Prüfung verglich
  Pfade mit „/“ – unter Windows, wo GitHub die EXE baut, stehen dort „\“.
  Am Programm selbst ändert sich nichts.

- **Dragend PC – das Zusatzprogramm für Windows.** Eine EXE zum
  Herunterladen (GitHub, *Releases*): Miniaturen auf allen Kernen des PCs
  rechnen, Cover-Ordner draufziehen und zuordnen lassen, ROMs samt
  Unterordnern hochladen, Statistik. Findet den MiSTer selbst, zeigt den
  Fortschritt in der Taskleiste, rechnet auf Wunsch minimiert weiter.
  Kein SSH, kein Passwort.

- **Miniaturen im Browser rechnen.** Neuer Reiter *Miniaturen* in der
  Verwaltung: Auftrag am MiSTer erstellen, Start – PC, Tablet oder Handy
  rechnen die fehlenden Miniaturen (bei PNG bitgenau wie der MiSTer) und
  legen sie ab. Statt Stunden am MiSTer meist Minuten; Anhalten verliert
  nichts. Berichtigt: mit „scharf verkleinern“ rechnete das PC-Werkzeug
  weich – passte nicht zum Schlüssel.

- **Verwaltung im Browser: Cover-Abgleich und Statistik.** Reiter
  *Cover*: je System, wie viele Cover da sind und welche fehlen; viele
  Bilder auf einmal hineinziehen – zugeordnet über den Dateinamen, auch
  ähnliche Namen; fehlende per Knopf am MiSTer laden lassen. Reiter
  *Statistik*: Spielzeit, Starts, die letzten 30 Tage, Bestenlisten.
  Berichtigt: wer das System schnell umschaltete, sah manchmal die
  Liste des vorigen.

- **Verwaltung im Browser, Stufe 2.** Ein Klick auf ein Spiel: eigenes
  Cover hochladen (JPG/PNG, das alte wird nur beiseitegelegt),
  Anzeigenamen berichtigen, Favorit setzen – das Frontend zeichnet sofort
  neu. Favoriten gehen auch direkt mit dem Stern in der Liste.

- **Verwaltung im Browser.** Unter System → Wartung einschalten, dann im
  Heimnetz `http://<IP>:8090` öffnen: ROMs je System ansehen und suchen,
  am Fernseher starten, hochladen und löschen. Gelöschtes landet im
  Papierkorb des Laufwerks und lässt sich wiederherstellen. Nur aus dem
  Heimnetz, PIN auf Wunsch, Vorgabe AUS.

- **Netzwerk & Bluetooth.** Unter System → Wartung: LAN und WLAN mit
  IP-Adresse, Netz und Signal, und ob ein Bluetooth-Stick da ist. Von dort
  startet MiSTers eigenes wifi.sh zum WLAN-Einrichten und btpair zum
  Koppeln eines Pads.

- **NES, SNES, GBA, 32X laden wieder – die Ursache gefunden.** Das
  MiSTer-Hauptprogramm vom 3.12. verlangt in der Startdatei genau die
  Ladenummer, die der Core vergibt; Dragend schrieb (wie die
  MiSTer-Doku) für NES, SNES, GBA, 32X und einige andere eine andere.
  Jetzt aus den Cores nachgelesen und berichtigt – auch für gemerkte
  Einträge. Die RA-Core-Notlösung steht damit auf AUS.
- **Hauptseite ohne Ruckeln nach dem Spiel.** Die Titelzahlen je
  Kategorie werden gemerkt und nach einem Spiel oder Neustart nicht mehr
  neu gezählt – nur, wenn sich in einer Kategorie die Dateizahl ändert.

- **Nach dem Spiel kein Rest des Ladebildschirms mehr.** Zurück im
  Frontend stand er bei jedem System noch hinter der Liste; jetzt wird
  die Seite danach ganz neu gezeichnet.

- **Ladebildschirm je System.** Vor jedem Start gut anderthalb Sekunden
  Animation mit Klang: Datasetten-Streifen und SID-Ladermusik beim C64,
  klackerndes Diskettenlaufwerk beim Amiga, Modul oder CD mit Systemname,
  „INSERT COIN“ mit Münze bei Arcade, eigener Pling beim Game Boy,
  FM-Fanfare beim Neo Geo. Jeder Knopf startet sofort; *System → Anzeige
  & Sound → Ladebildschirm*: AN / NUR BILD / AUS. Alles selbst gezeichnet und
  selbst erzeugt.

- **Erste Hilfe kennt SMW-Hacks und Zelda-Randomizer.** Sie meldet
  `SMW_HACKS` und `ZELDA_MSU`, wenn sie neben statt in `games/SNES`
  liegen oder anders heißen („SMW Hacks“, „Zelda Randomizer“) – und mit
  SNES_Tracker-Core auch Randomizer-ROMs, die lose in `games/SNES` liegen.
  Wie immer nur nachsehen: verschoben wird nichts.

- **Die Hauptseite zählt Spiele, nicht Dateien.** Bei Arcade, C64 und
  allen anderen Systemen steht jetzt die Zahl der Titel – jedes Spiel
  einmal, egal in wie vielen Fassungen und Ordnern es liegt. Gezählt wird
  im Hintergrund, die Hauptseite zeichnet danach von selbst neu.

- **L+R+Start+Select führt wieder zurück – jetzt mit jedem Pad.** Seit
  dem MiSTer-Update vom 3.12. kam die Kombination nicht mehr an. Das
  Frontend liest sie jetzt über den Tastenzustand der Geräte, den MiSTers
  Sperre im Spiel nicht betrifft: Xbox-Modus, D-Input, Switch-Modus, per
  Kabel, Empfänger oder Bluetooth. Nur Pads an SNAC sieht Linux nicht.

- **Arcade: eine Zeile je Spiel, die Version beim Start.** „Street
  Fighter II (World …)" und „(USA …)" stehen einmal in der Liste, die
  Fassungen aus `_Arcade/_alternatives/` gehören dazu. Beim Start fragt
  das Frontend, welche Version – die zuletzt gewählte ist vorgewählt und
  wird gemerkt. Spiele mit nur einer Fassung starten wie bisher sofort.

- **NES und SNES starten wieder aus dem Frontend – über den RA-Core.**
  Solange das MiSTer-Hauptprogramm vom 3.12. NES/SNES aus einer
  Startdatei nicht lädt (Standard- und Netplay-Core), startet das
  Frontend sie automatisch mit dem RA-Core, der sein eigenes
  Hauptprogramm hat. Schalter: *System → Optionen → NES/SNES über
  RA-Core (MiSTer-Fehler): AUTOMATISCH/AUS* – auf AUS stellen, sobald
  MiSTer den Fehler behoben hat. Die Erste Hilfe zeigt den Stand.

- **Erste Hilfe** (*System → Wartung*, ganz oben): sieht nach, ob alles am
  richtigen Platz liegt – Spiele in `games/`, Spiele in fremden Ordnern
  wie `roms`, falsch benannte Systemordner, Arcade-ROMs, Cover,
  Speicherplatz, Internet, Pad – und sagt zu jedem Punkt in einfachen
  Worten, was zu tun ist. Verändert wird nichts.

- **Pad im Xbox-Modus:** Seit dem MiSTer-Linux vom 3.12. laufen manche
  Pads (z. B. 8BitDo) über den Xbox-Treiber – dann kann kein Programm
  L+R+Start+Select im Spiel sehen. Das Frontend erkennt das und sagt es
  einmal je Pad, mit dem Weg zurück (D-Input/Switch-Modus, OSD, F1).

- **Update All im Frontend:** *Boxarts nachladen*, Schritt 4 der
  Einrichtung und *Miniaturen prüfen* (bei Kategorien ohne Cover) nennen
  den Tipp, Boxarts, Screenshots und Anleitungen am besten über Update
  All zu holen.

- **Anführungszeichen, Gedankenstriche, Pfeile** erscheinen auf dem
  Schirm als `"`, `-`, `>` statt als Fragezeichen.

- **Die Startdatei nennt den genauen Core.** Liegen neben
  `SNES_20260823.rbf` auch Netplay-Fassungen (`SNES_netplay_20261105.rbf`),
  passte der bisherige Name `_Console/SNES` auf beide, und MiSTer wählte
  selbst. Jetzt steht dort die neueste normale Fassung
  (`_Console/SNES_20260823`) – für alle Systeme. **Hinweis:** Dass NES und
  SNES seit dem MiSTer-Update vom 3.12. das Spiel aus einer Startdatei nicht
  laden (oder den MiSTer neu starten), liegt am neuen MiSTer-Hauptprogramm,
  nicht daran; über den RA-Core läuft es.

- **Kultboy: Tests über mehrere Heftseiten, Blättern mit L/R.** Geht ein
  Test über zwei Seiten (etwa Mario Kart 64 in der Man!ac 7/97), holt das
  Frontend jetzt jede Seite („Seiten: 1 2“) und zeigt sie nacheinander.
  **L/R am Pad** blättern – auch vergrößert; die Tastatur verschiebt wie
  bisher, Select blättert weiter.

- **Miniaturen bleiben beim Wechsel CRT ↔ HDMI liegen – und lassen sich
  je Kategorie prüfen.** Die Nummer des USB-Laufwerks (`usb0`/`usb1`)
  steht nicht mehr im Schlüssel; schon Vorbereitetes wird umbenannt statt
  neu gerechnet. Die Grenze des Zwischenspeichers wächst mit der Sammlung
  (mit Coverflow bis zu sieben Miniaturen je Cover). Neu unter *System →
  Optionen*: **„Miniaturen prüfen (je Kategorie)“** – Cover, fertig,
  fehlend; A bereitet das Fehlende vor.

- **Empfehlung in allen Anleitungen: Boxarts, Screenshots und
  Anleitungen am besten über Update All** (*Settings → Extra Content*:
  Game Artwork DBs und Anleitungen). Sie liegen genau dort, wo das
  Frontend sucht. Steht jetzt in der README, im Handbuch, in den PDFs
  (Installation, Einsteiger, Kurzanleitung) und in der Erklärung zu
  *Boxarts nachladen*.

- **Der Schnee rechnet in C und flackert beim Halten nicht mehr.** Ein
  Schneebild kostete am MiSTer 34 ms – den ganzen Takt. Jetzt zeichnet
  ihn libdragend in drei Zügen; wird ein Bild trotzdem zu teuer, fallen
  Flocken weg statt Zeit für die Bedienung. Beim Gedrückthalten kam er
  zwischen zwei Wiederholungen kurz wieder – jetzt bleibt er weg, bis du
  loslässt.

- **Markierungsbalken mit Hintergrundbild nur so breit wie die
  Schrift** – vorher verdeckte er über die ganze Listenbreite das Bild.

- **Vorführung:** Super Mario World läuft 25 statt 12 Sekunden, danach
  2 Sekunden mehr Pause vor der Anleitung, und der Heft-Test steht
  2 Sekunden länger.

- **Der Schnee stockt nicht mehr alle paar Sekunden.** Der ROM-Wächter
  sieht alle 4 s auf Karte, USB und NAS nach neuen ROMs; über USB oder
  das Netz dauerte das bis zu einer halben Sekunde, und so lange stand
  das Frontend. Jetzt misst er in einem eigenen Hintergrund-Faden –
  neue ROMs erkennt er genauso schnell wie vorher.

- **Der Schnee bleibt jetzt wirklich beim Drücken liegen.** Ein normaler
  Tastendruck zählte bisher schon als „gehalten“, und beim Blättern mit
  Hoch/Runter wurde der Schnee nicht wieder eingesetzt. Jetzt
  verschwindet er erst, wenn eine Taste länger als 0,4 s gehalten wird
  (die Wiederholung läuft). Und es schneit jetzt auch im Attract-Modus.

- **MiSTer-Hintergrund: Bootlogo.** Dritte Stellung unter Anzeige &
  Sound: MiSTer zeigt beim Einschalten schon das gewählte Bootlogo, groß
  und mittig wie im Intro – der Übergang zu Dragend ist nicht zu sehen,
  das Intro flackert dann nicht mehr aus dem Schwarzen. Braucht bei
  MiSTer den Hintergrund „Bild“ (F1 im MiSTer-Menü).

- **Der Weihnachts-Schnee fällt flüssiger und bleibt beim Bedienen
  liegen.** 30 statt 20 Bilder je Sekunde, jede Flocke rückt in
  gleichmäßigen Schritten (vorher abwechselnd 1 und 2 Bildpunkte – das
  sah nach Ruckeln aus). Bei einzelnen Tastendrücken verschwindet er
  nicht mehr, nur beim Halten einer Taste (schnelles Blättern) ist er
  kurz weg. Neuer Bench-Abschnitt W misst, was ein Schneebild und ein
  Tastendruck mit Schnee kosten.

## v5.2 — Spielstände in Sicherheit, die Zeitmaschine, und schneller vom OSD ins Frontend

- **Version 5.2.** Die Einsteiger-Anleitung (deutsch und englisch) nennt
  jetzt auch *Spielstände sichern* und *Speicherplatz* (Build 370).

- **Spielstände sichern.** System → Wartung → *Spielstände sichern*
  kopiert `saves/` und `savestates/` auf USB-Stick, USB-Platte oder NAS –
  nur, was sich geändert hat, auf Wunsch automatisch einmal pro Woche
  (Vorgabe AUS). Auf dem Ziel wird nie gelöscht, ersetzte Fassungen
  wandern nach `alt/`. Zurückgespielt wird einzeln und mit Rückfrage
  („Nein" zuerst); ist der Stand auf der Karte neuer, fragt Dragend ein
  zweites Mal und legt ihn vorher auf dem Ziel ab.

- **Speicherplatz.** System → Wartung → *Speicherplatz*: frei auf Karte,
  USB und NAS (rot, wenn fast voll) und wie viel jedes System belegt.

- **„Was macht das?" im Systemmenü.** Das Kontextmenü (X am Pad, F1)
  zeigt zum markierten Punkt die Erklärung aus der System-PDF, auf einem
  Gruppenordner deren Einleitung.

- Im Protokoll steht beim frühen F9 jetzt das echte Messfenster (0,2 s).

- **Vorführung findet Super Mario World auch im Unterordner.** Build 367
  suchte nur in der obersten Ebene der SNES-Liste – lag das Spiel in
  einem Ordner, fielen Spiel, Anleitung und Heft-Test aus. Jetzt geht
  die Vorführung wie mit dem Pad in den Ordner hinein; danach stehen
  Ordnerpfad und Rückweg wieder wie vorher.

- **Die Vorführung spielt jetzt auch.** Neues Kapitel 3 „Ein Spiel – von
  der Liste und zurück“: durch die SNES-Liste bis Super Mario World, das
  Spiel 12 Sekunden lang und von selbst zurück ins Frontend (ohne
  Spielzeit oder Erfolge zu zählen), die Anleitung mit Blättern, der
  Heft-Test und eine Reise mit der Zeitmaschine. Fehlt etwas (kein SMW,
  keine Anleitung, Kultboy-Seite noch unbekannt, Zeitmaschine nicht
  vorbereitet), wird dieser Teil übersprungen.
- **Das frühe F9 trifft schneller.** Es misst jetzt in 0,2- statt
  0,4-Sekunden-Schritten nach und drückt höchstens sechsmal – gemessen
  waren 2,4 s OSD, der Rest hängt daran, wann MiSTer bereit ist.

- **Das frühe F9 fasst nach.** MiSTer hatte die Tastatur offen, das F9
  kam an und saß trotzdem nicht. Jetzt misst der Schnellstart nach jedem
  F9, ob MiSTer weiter sein OSD zeichnet, und drückt dann noch einmal
  (höchstens viermal) – auf demselben Gerät wie das Frontend. Das
  Protokoll zeigt jeden Druck und jede Messung.

- **Das frühe F9 kommt jetzt im richtigen Moment.** In Build 364 kam es
  zu früh („sitzt nicht, MiSTer bei 103 %“): MiSTer meldet „Menü bereit“,
  bevor er die Tastatur öffnet. Jetzt wartet der Schnellstart, bis
  MiSTer sie wirklich geöffnet hat, und drückt dann – das Programm lädt
  währenddessen weiter.

- **Das OSD beim Einschalten deutlich kürzer.** Gemessen waren 3,7 s:
  das F9, das MiSTers OSD wegschaltet, kam erst, als das ganze Programm
  geladen war. Jetzt schickt es der Schnellstart sofort, und das
  Startskript wartet nur noch 0,5 s – erwartet etwa 1 s OSD, danach
  kurz schwarz bis zum Dragend-Bild. Saß das frühe F9 nicht (MiSTer
  zeichnet weiter sein OSD), drückt das Frontend wie bisher.

- **Nicht mehr im OSD hängen nach dem Spiel.** Zurück ins Frontend geht
  es mit einem F9 – kam das mitten in MiSTers Neustart nach dem Spiel,
  ging es verloren, und man saß im OSD fest (Pad und Tastatur hält das
  Frontend). Jetzt sieht nach jeder Rückkehr eine Wache nach: steht das
  OSD zwei Sekunden lang (MiSTer auf Anschlag), schiebt sie F9 nach,
  höchstens dreimal.
- **Blättern ohne Zwischenstopp.** Der ROM-Wächter sah seit Build 361
  alle 4 Sekunden nach – auch zwischen zwei Schritten einer gehaltenen
  Taste. Jetzt erst nach einer Sekunde ohne Eingabe.
- **Startweg-Messung richtig.** Ein Bench in den ersten zwei Minuten
  nach dem Einschalten hat die Messung überschrieben („OSD 40 s“ war der
  Bench selbst). Jetzt zählt nur der erste Start über den Schnellstart.

- **Schneller weg vom OSD beim Einschalten.** Dragend startet jetzt über
  einen Schnellstart (`dragend_frontend.py`), der das Programm aus
  Pythons Zwischenspeicher lädt, statt die über 1,6 MB Quelltext bei
  jedem Einschalten neu zu übersetzen – das waren Sekunden, in denen noch
  MiSTers OSD zu sehen war. Die Installer übersetzen nach einem Update
  vorab. Wie lange das OSD wirklich zu sehen war, steht jetzt im
  Protokoll und im Bench (Abschnitt A, „Startweg“). Ganz ohne OSD geht
  es nicht: MiSTer zeigt es, bevor Linux unser Startskript erreicht.
- **MiSTer-Hintergrund: Dragend** (System → Anzeige & Sound): das Bild
  hinter MiSTers OSD in Dragend-Optik, Logo unten rechts. Nur, wenn du
  kein eigenes `menu.png`/`menu.jpg` hast; deine Wallpaper bleiben
  liegen. Zu sehen ab dem nächsten Einschalten.

- **ROM-Wächter, flott.** Neue ROMs stehen etwa 2–3 Sekunden nach dem
  Kopieren in der Liste (Karte, USB) statt nach bis zu 45 Sekunden –
  Linux meldet jede neue Datei selbst (inotify), auf Netzlaufwerken
  wird alle 4 statt 20 Sekunden nachgesehen. Das geht jetzt auch, wenn
  du gerade in der Liste stehst (bisher nur auf der Hauptseite), und du
  bleibst auf demselben Spiel. Auch ein ROM im geöffneten Unterordner
  wird jetzt wirklich nachgelesen (bisher erkannt, aber aus dem
  Zwischenspeicher geholt). Gelesen wird erst, wenn nichts mehr
  geschrieben wird, und nur das geänderte System – ohne
  Fortschrittsbildschirm.

- **Ein Eintrag je Titel – mit Versionswahl.** Liegt ein Spiel in
  mehreren Fassungen vor („Soul Blade (USA)“ und „(Europe)“, „Rev 1“,
  eine Übersetzung), steht es nur noch einmal in der Liste. Kontextmenü →
  „Version wählen… (n)“ zeigt alle Fassungen; die gewählte startet sofort
  und steht beim nächsten Mal vorn. Hacks, Randomizer und einzelne Discs
  bleiben eigene Einträge. Abschaltbar unter System → „Ein Eintrag je
  Titel“, wirkt sofort.

- **Reste nach der Rückkehr aus dem Spiel behoben.** Nach der Frage
  „Wie war's?“ blieben unter der Liste Teile davon stehen, mit Musiktitel
  und Listenzeile darüber. Ein verlangter voller Bildaufbau räumt jetzt
  wirklich frei – auch auf der Hauptseite.

- **Bench 31:** Abschnitt V rechnet die Miniaturen für den Vergleich
  mit und ohne Vorlesen selbst und nennt, wie viele auf der Karte
  liegen (in Bench 30 lagen sie meist noch nicht da – der Vergleich
  zeigte nur die Kosten). Der Bericht der Arcade-Prüfung kommt nicht
  mehr mit in die Sicherung.

- **Schneller zurück aus dem Spiel.** Das Bild des Frontends kommt jetzt
  vor Musik und Overlay – die kosteten auf dem Gerät im Median 0,77 s,
  und so lange sah man vorher noch das MiSTer-Menü. Die Pause für MiSTer
  bleibt unverändert. Dabei gefunden: das Radio holte den laufenden
  Titel alle 15 Sekunden direkt aus dem Netz, mitten in der
  Hauptschleife – ein kurzer Hänger beim Scrollen, alle 15 Sekunden.
  Der Abruf läuft jetzt nebenher.

- **Raster, Galerie und Coverflow lesen in Laufrichtung vor.** Beim
  Blättern holt ein Faden die Cover der nächsten Schritte schon von der
  Karte in den Speicher – im Raster die nächste Seite, in der Galerie
  die nächsten großen Cover und die nächste Leiste, im Coverflow jedes
  Cover in der Größe des Platzes, auf den es rückt. Liegt ein Cover nur
  auf der Karte, war ein Schritt bisher etwa doppelt so teuer. Bench 30
  misst es in Abschnitt V (mit und ohne).

- **Arcade-Prüfung.** Startet ein Arcade-Spiel nicht, sagt sie warum:
  Core da, ROM-Datei da, jedes Teil mit passender Prüfsumme (CRC).
  Ergebnis „sollte starten“, „startet vielleicht“ (anderer Stand des
  ROM-Sets) oder „startet so nicht“ mit dem Grund. Ein Spiel:
  Kontextmenü → Arcade-Spiel prüfen. Alle: System → Wartung →
  Arcade-Prüfung, Bericht in `frontend/arcade_pruefung.txt`. Ändert
  nichts auf der Karte.

- **Offline-Installer mit C-Bibliothek.** `Frontend_Install_Offline.sh`
  kopiert jetzt `libdragend.so` mit – wie die beiden anderen Installer.
  Wer offline installiert hatte, bekam bisher ein Frontend, das alles in
  Python rechnet.

- **Spieleliste: Halten über den Listenrand ohne Vollbild.** Wandert
  beim Halten der Taste das Fenster mit, gehen nur noch Kopf,
  Listenblock, Fußzeile und das Panel auf den Schirm statt des ganzen
  Bildes; wird das Panel beim schnellen Scrollen ausgelassen, ist es
  weniger als die Hälfte. Dabei zwei kleine Reste behoben: hochkant
  blieben oben 6 Bildzeilen der Karte, und während einer Meldung der
  Kartenschatten in der Fußzeile im Puffer stehen. Bench 29 misst das
  Wandern in Abschnitt U.

- **Vorige Version zurückholen.** Läuft ein neuer Build nicht rund,
  holt System → Wartung → „Vorige Version zurückholen“ die vorige
  Fassung zurück (zweimal A, dann Neustart); Wertungen und
  Einstellungen bleiben. Gesichert wird vor jedem Update vom Installer
  und einmal je Fassung von Dragend selbst, die letzten drei bleiben.
  Startet Dragend gar nicht mehr: MiSTer-Menü → Scripts →
  Frontend_Rueckfall.

- **Automatische Sicherung.** „Sicherung & Umzug“ läuft jetzt von
  selbst jede Woche (in Ruhe, nie während eines Spiels) und vor jedem
  Update; abschaltbar in derselben Liste. Von Hand Gesichertes wird nie
  gelöscht.

- **Das Systemmenü erklärt (PDF).** Jeder Menüpunkt unter System auf
  einer Karte – Bildschirmausschnitt, was er tut, Vorgabe, ob er sofort
  oder nach einem Neustart wirkt: `docs/Dragend_System_erklaert.pdf`.

- **Sicherung & Umzug.** Unter System → Wartung sichert „Jetzt
  sichern“ Wertungen, Favoriten, Sammlungen, Spielzeiten, Merker und alle
  Einstellungen in eine ZIP-Datei (`frontend/sicherung/`). Zurückspielen
  mit Rückfrage stellt genau den damaligen Stand her; vorher wird der
  jetzige selbst gesichert. Zugangsdaten bleiben draußen. Für den Umzug
  die ZIP auf die neue Karte in denselben Ordner kopieren.

- **Fehler melden.** System → Wartung packt Protokoll,
  Absturzprotokoll, den letzten Bench und einen Steckbrief des Geräts in
  eine ZIP-Datei (`frontend/fehlerbericht/`) – RA-Name, Schlüssel und
  Passwörter vorher geschwärzt. Kein SSH mehr nötig.

- **HD-Bilder auch für Favoriten und RA-Erfolgsjäger** (goldener Stern
  mit Herz, Pokal vor einem Zielkreis).

- **USB-Zugriff nachgemessen.** Der langsame Zugriff aus Bench 26 (0,4 s
  für einen Bildordner neben den ROMs auf USB) ist seit Build 347
  behoben, Bench 27 bestätigt es: längster Happen 434 → 128 ms. Der
  Bench nennt jetzt in Abschnitt P alle Zugriffe außerhalb der SD-Karte,
  und der Start hat eine Zeile mehr statt „nicht zugeordnet“.

- **HD-Bilder für die Sonderkategorien.** In Kachelwand, Dashboard und
  Karussell haben jetzt auch Weiterspielen, Zuletzt gespielt, Custom
  Cores, Sammlungen, Testarchiv, Zeitmaschine, Zufalls-Zock und System
  ein Bild im Look der Gerätefotos statt des beigen Abzeichens. Liste,
  Raster und Galerie bleiben bei den Abzeichen.

- **Behoben: das Frontend beendete sich beim Scrollen in der
  Zeitmaschine.** In einer Liste, die Arcade-Spiele (.mra) mit anderen
  Systemen mischt („Neu in 1993“ bzw. „Alle Spiele aus 1993“), fragte
  die Spielanzeige nach den Spieldaten eines Systems, das es nicht gab,
  und stürzte ab. Ein .mra gilt jetzt überall als Arcade.

- **Zufalls-Zock: Systeme auswählen.** Unter System → Optionen →
  „Zufalls-Zock: Systeme“ schaltest du jedes System an oder aus – wer
  nur SNES, Mega Drive, NES und Game Boy will, zieht nur noch daraus.
  Vorgabe: alle.

- **Die Musik läuft beim Lesen einer Anleitung weiter.** Der
  Betrachter ist stumm, also bleibt die Musik an; Skripte halten sie wie
  bisher an.

- **Zeitmaschine: nur das gewählte Jahr, einmal lesen.** Auf der Reise
  stehen jetzt nur noch die Spiele, die in genau diesem Jahr erschienen
  sind – „Alle Spiele aus 1991“, je System ein Ordner, deine Wertungen
  aus diesem Jahr. Das Drehrad überspringt Jahre ohne Spiele. Die Jahre
  werden nur noch einmal gelesen und gemerkt
  (`zeitmaschine_jahre.json`), auch über einen Neustart; danach nur
  Neues oder ein System mit geänderten Spieledaten. Ein Neuaufbau der
  Kategorien im Hintergrund beendet keine Reise mehr. Der Reise-Effekt
  läuft so lange wie der ganze Sound (gut sechs Sekunden).

- **Abzeichen für Testarchiv und Zeitmaschine**, rechts neben der
  Kategorienliste wie bei allen anderen; dazu das Gerätefoto für das
  Famicom Disk System in den Hauptseiten-Stilen.

- **Die Zeitreise mit Effekt.** Beim Reisen mit der Zeitmaschine blitzt
  es, ein Wirbel dreht sich, die Jahreszahl rattert bis zum Ziel, es
  blitzt noch einmal – mit eigenem Zeitreise-Sound, die Musik wird dabei
  leiser. Gut sechs Sekunden (seit Build 353), jede Taste überspringt. Den Wirbel rechnet
  das C-Modul (neue Fassung 9); ohne C-Modul ein Tunnel aus farbigen
  Ringen. Schalter unter System → Statistiken & Erfolge, Vorgabe AN.
  Der Sound stammt von AudioPapkin (pixabay.com, Pixabay-Lizenz, siehe
  `frontend/sfx/QUELLEN.txt`).

- **Die Zeitmaschine.** Eine neue Kategorie auf der Hauptseite: Jahr am
  Drehrad wählen (Links/Rechts ein Jahr, Hoch/Runter zehn, A reist), und
  Dragend zeigt die Spiele aus diesem Jahr und deine Wertungen von
  damals. „Zurück in die Gegenwart“ ganz oben oder mit B. Kostet nichts,
  solange man nicht reist: die Jahre werden erst bei der ersten Reise
  gelesen (B bricht ab) und gemerkt. Ausblendbar wie jede Kategorie,
  Schalter unter System → Statistiken & Erfolge, Vorgabe AN.

- **Neue Lizenz: GPL-3.0-or-later** statt MIT. Dragend bleibt frei
  nutzbar, veränderbar und weitergebbar – wer es verändert weitergibt
  oder darauf aufbaut, muss das ebenfalls unter der GPL und mit Quelltext
  tun. Versionen bis Build 350 bleiben MIT
  (`LICENSE_MIT_bis_Build_350.txt`).

- **Heft-Tests von kultboy.com.** Im Kontextmenü eines Spiels:
  „Heft-Tests (Kultboy)“. Dragend sucht das Spiel bei Kultboy, zeigt die
  Tests mit Heft, Ausgabe und Wertung (die zum eigenen System zuerst) und
  auf Wunsch die gescannte Heftseite – mit Zoom (passend, 1:1, doppelt),
  Verschieben und Blättern. Geladen wird nur auf Knopfdruck, während des
  Ladens bricht B ab; gespeichert wird nur, welche Kultboy-Seite zu
  welchem Spiel gehört. Schalter unter System → Statistiken & Erfolge,
  Vorgabe AUS (kultboy.com schließt den Bilder-Ordner in der robots.txt
  für Programme aus – einschalten, wenn Kultboy einverstanden ist).

- **Kurzfazit „Old but Gold“** statt „Hat gut gealtert“. Schon
  gespeicherte Wertungen zeigen den neuen Text von selbst.

- **Der Wertungskasten im Heft-Stil.** Nach deiner Wahl aus drei
  Entwürfen: ein Testkasten wie im Heft mit Kopfband in der Systemfarbe,
  links das Cover und darunter der Spielspaß groß in einem farbigen Feld,
  rechts die Werte als Pegel aus Segmenten (rot, gelb, grün je Stufe),
  unten rechts der Stempel als roter Stempelrahmen. Auf der Röhre bleibt
  der Kasten schmal und lesbar (Segmente, Stempel als Schrift).

- **Wertungen, zweite Stufe.** Im Wertungskasten ein **Kurzfazit** aus
  einer festen Liste (Pflicht!, Für Fans, Nur zu zweit, Old but Gold,
  Nostalgie pur, Zu schwer, Finger weg), auf Wunsch eine
  **Zweitmeinung** mit eigenem Fazit (der Steckbrief zeigt den Schnitt),
  und **damals – heute**: hat sich der Spielspaß geändert, steht der
  erste neben dem jetzigen Wert. Neu im Systemmenü: das **Monatsheft**
  (Spiel des Monats, neu und nachgetestet, Hits, Gurke, deine Charts –
  links/rechts blättert durch die Ausgaben) und **Testarchiv als CSV
  speichern** (`/media/fat/frontend/bewertungen.csv`, Semikolon, mit
  Umlauten für Excel). Zweitmeinung und Monatsheft sind einzeln
  abschaltbar; der Steckbrief zeigt die Kategorien jetzt je in einer
  eigenen Zeile. Im Wertungskasten ist die gewählte Zeile jetzt
  deutlich markiert (Band in der Akzentfarbe mit Markierung links).
- **Schnellerer Start mit USB-Platte.** Bench 26 hatte einen einzigen
  Blick nach einem Bilderordner `Artwork` neben den ROMs gemessen, den es
  gar nicht gibt: 0,4 Sekunden, weil die Platte dafür den ganzen
  ROM-Ordner liest. Fehlende und bilderlose Ordner werden jetzt gemerkt
  (`/media/fat/frontend/art_leer.json`) und beim nächsten Start nicht
  mehr gefragt; ändert sich der Ordner darüber, wird wieder gefragt, und
  etwa 20 Sekunden nach dem Start sieht Dragend im Hintergrund noch
  einmal nach (Windows vermerkt auf FAT-Sticks keine Änderung).
  „Spieleliste neu einlesen“ vergisst die Merker. Bench 27 zeigt in
  Abschnitt P, wie viele Ordner übersprungen wurden.

- **Eigene Wertungen im Heft-Stil.** Spielspaß in Prozent als
  Hauptzahl – kein Durchschnitt, sondern dein Urteil –, auf Wunsch dazu
  Grafik, Sound und Steuerung (Konsole), Grafik, Musik und Soundeffekte
  (Computer) oder Grafik, Sound und „Nur noch ein Credit“ (Arcade),
  Schwierigkeit und Spielerzahl. Stempel: ab 85 % „Dragend-Hit“, ab
  90 % mit mehr als 10 Stunden „Dragend-Klassiker“, unter 30 % „Gurke“.
  Nach mindestens 5 Minuten (einstellbar) fragt eine schmale Leiste
  „Wie war's?“ – vorbelegt mit einem Vorschlag aus deiner Spielzeit,
  A speichert, B heißt später, Select öffnet den ganzen Kasten, nach
  6 Sekunden geht sie von selbst. Bewerten jederzeit über das
  Kontextmenü, die Wertung steht vor dem Namen in der Liste und im
  Steckbrief, das neue **Testarchiv** sammelt alles je System und alle
  Hits. Alles unter System → Statistiken & Erfolge **abschaltbar**;
  nach einem Update ist es aus, bei einer neuen Installation fragt der
  Assistent. Die Wertungen liegen in `/media/fat/frontend/bewertungen.json`.

- **Die Vorführung: Dragend in sechs Kapiteln.** `--show` und `--demo`
  sind jetzt eine Präsentation: Willkommen, Deine Spielesammlung,
  Gestaltung und Einstellungen, Wie schnell ist Dragend?, Dein Dragend,
  Das Ergebnis. Präsentationsseiten wechseln mit den echten Bildschirmen
  (Listen, Suche, Kontextmenü, Zufalls-Zock, Ansichten, Hilfe,
  Trophäenraum, Top 10 …). Alle verfügbaren Farbschemata erscheinen als
  Mini-Oberfläche, das aktive markiert; die Einstellungen stehen in sechs
  Gruppen mit Anzahl und aktuellem Wert. Die Geschwindigkeit wird **am
  Gerät gemessen** – Millisekunden je Schritt, mögliche Schritte pro
  Sekunde und Zeilen pro Sekunde beim Halten, mit denselben Rechnungen
  wie die echte Bedienung, ohne pauschale Note. Bedienung: rechts/A
  weiter, links/B zurück, hoch/runter blättern, Select von vorn, B
  halten oder Esc beendet; die erste Taste schaltet von Automatik auf
  Handbetrieb. Start über System → Info → Vorführung. Es wird nichts auf
  der Karte geändert – Farbschema und Ansichten stehen danach wie vorher.
  `--show` schreibt zusätzlich weiter den Textbericht nach `/tmp`.

- **Schneller zurück aus dem Spiel.** Bench 25 hatte 2,0 s vom Menü bis
  zum ersten Bild gemessen. Jetzt läuft das Speichern von Spielzeit und
  Listen in der Pause, die MiSTer nach dem Core bekommt, statt davor;
  das erste Bild wird gerechnet, während MiSTer auf die Konsole
  umschaltet; und das Frontend bemerkt das Menü schneller (alle 0,2 s
  statt 0,7 s, nach der Ausstiegs-Taste alle 0,1 s). Die Sekunde für
  MiSTer selbst bleibt (Build 344).
- **Schlanker während des Spiels.** 131 MB hatte das Frontend belegt,
  während ein Spiel lief — von 491 MB, die Linux auf dem MiSTer hat.
  Beim Spielstart gibt es jetzt den größten Teil des Cover-Speichers
  frei; die Seite, auf die man zurückkommt, bleibt im Speicher (Build 344).
- **Bench 26:** Abschnitt P zeigt, woran der längste Happen der
  Vorarbeit hängt — Dateisystem oder Python, mit den langsamsten
  Aufrufen (Build 344).
- **Gemessen statt behauptet.** Die README nennt jetzt eigene Zahlen vom
  DE10-Nano mit 41 401 Spielen: 0,73 s bis zum ersten Bild, 1,87 s bis
  die Kategorien stehen, ein Scrollschritt 19 bis 39 ms. Neu im Bench
  (Nummer 25): **R** misst das Öffnen der größten Kategorie, **S** die
  Rückkehr aus einem Spiel und **T** den Speicher. Die Rückkehr misst
  das Frontend bei jedem echten Spiel selbst und schreibt sie ins Log
  (`RUECKKEHR:`) — mit allen Abschnitten bis zum ersten Bild (Build 343).
- **Neu: die Weihnachts-Deko.** Vom 1. Dezember bis zum 6. Januar fällt
  im Leerlauf Schnee über Hauptseite und Listen, über dem Titel hängt
  eine warmweiße Lichterkette, am „M" von „MiSTer" eine
  Weihnachtsmütze, und aus Zufalls-Zock wird Wichtel-Zock. Der Schnee
  verschwindet mit der ersten Taste und kostet beim Bedienen nichts.
  Unter *System → Anzeige & Sound → Weihnachts-Deko*: automatisch,
  immer an oder aus (Build 342).
- **Neu: die Einsteiger-Anleitung auf Englisch** —
  `docs/Dragend_Beginners_EN.pdf`,
  dieselben elf Seiten wie die deutsche (Build 342).
- **Kürzere Pausen in der Vorarbeit nach dem Start.** Auch das Lesen
  eines großen Cover-Ordners geschieht jetzt in Häppchen; dazwischen
  wird das Pad abgeholt. Der Bench hatte bis zu 450 ms am Stück
  gemessen (Build 342).
- **Schneller: das erste Einlesen über ein NAS.** Über das Netz wartet
  jeder Zugriff auf eine Antwort des NAS, und das Frontend hat bisher
  System für System nacheinander gelesen. Jetzt liest es mehrere Systeme
  gleichzeitig (sechs, sobald eine Netzfreigabe eingehängt ist), und von
  gezippten ROMs merkt es sich das Inhaltsverzeichnis — ein Zip wird nur
  noch einmal geöffnet und danach erst wieder, wenn es sich geändert
  hat. Im Log steht je System, wie lange es gedauert hat (Build 341).
- **Aufgeräumt: zwei Namen kommen nirgends mehr vor.** Ein Mitwirkender
  ist komplett entfernt — Bootlogo, Eintrag bei den Mitwirkenden und alle
  Nennungen in Doku, Changelogs und Programm. Wer sein Logo als Bootlogo
  gewählt hatte, bekommt wieder das Dragend-Logo. Und der alte Name des
  Zufalls-Zocks ist überall durch **Zufalls-Zock** ersetzt, auch in
  Dateinamen. Deine gespielt-Liste, eigene Einstellungen und die
  Reihenfolge auf der Hauptseite bleiben dabei erhalten; das Frontend
  benennt die alten Dateien beim ersten Start einmal um (Build 340).
- **Repariert: ein Umlaut in der MiSTer.ini ließ das Frontend beim Start
  abstürzen** — es blieb beim Login-Gruß „Welcome to MiSTer … login:"
  stehen. Ursache war ein „ä" im Windows-Format in einem Kommentar. Der
  MiSTer selbst verträgt das, das Frontend jetzt auch: MiSTer.ini wird
  Byte für Byte gelesen und — an der einen Stelle, die sie ändert —
  genauso zurückgeschrieben, die Sicherungskopie ist eine exakte Kopie.
  Dasselbe gilt für `retroachievements.cfg`: dort wäre ein Sonderzeichen
  im Passwort beim Umschalten einer RA-Einstellung beschädigt worden
  (Build 339).
## v5.1 — die Computer mit Spielen, ein Pad, das zurückführt, und ein Start in unter zwei Sekunden

- **Behoben: nach dem Umschalten im Systemmenü landete man ab und zu
  auf „Zufalls-Zock / Anzeige & Sound" mit 0 Einträgen.** Schalter wie
  Musik-Quelle oder Lautstärke bauen die Hauptseite neu auf. Kam dabei
  eine Kategorie dazu (etwa der RA-Erfolgsjäger, sobald seine Daten im
  Hintergrund angekommen sind), zeigte die Auswahl eine Kategorie zu
  früh. Jetzt wird die Kategorie über ihren Namen wiedergefunden, und
  vom Ordnerpfad bleibt, was es noch gibt (Build 338).
- **„Miniaturen vorbereiten" vergisst den Coverflow nicht mehr.** Er
  wurde nur mitgerechnet, wenn er die Vorgabe war oder in derselben
  Sitzung eingeschaltet wurde. Wer ihn per Taste nutzt und nach einem
  Neustart vorbereitet, bekam seine drei Covergrößen nie. Das Frontend
  merkt sich jetzt, dass du ihn benutzt hast. Die Computer-Kategorien
  (C64, Amiga, Amstrad, DOS) werden geprüft mit vorbereitet (Build 338).
- **Hilfe aktualisiert:** „Ansicht wechseln" nennt den Coverflow, und
  der Pad-Ausstieg heißt Start+Select+L+R wie seit Build 326 (Build 338).
- **Neu: Einsteiger-Anleitung** (`docs/Dragend_Einsteiger.pdf`): was das
  Frontend alles kann und was jede Einstellung im Systemmenü macht —
  für alle, die nicht jeden Tag mit dem MiSTer basteln (Build 338).
- **Neu: Scrollgeschwindigkeit 3x und 4x** (System → Anzeige & Sound).
  Auf 2x scrollt die Liste meist schon so oft, wie dein MiSTer zeichnen
  kann. Die neuen Stufen machen es über die Weite schneller: hältst du
  hoch/runter, springt jeder Schritt nach dem kurzen Anlauf mehrere
  Zeilen (bis zu vier). Der erste Druck bleibt eine Zeile, am Listenende
  hält der Sprung auf dem letzten Eintrag an (Build 337).
- **Repariert: erster Start auf einer frischen Karte zeigte zwei Minuten
  lang nichts.** Beim ersten Start liest das Frontend den Arcade-Ordner
  ein — bei dir dauerte das 106 s, und so lange blieb MiSTers eigenes
  Menü stehen. Jetzt liest es den Ordner ohne eine Einzelabfrage je
  Datei (deutlich schneller auf der exFAT-Karte), zeigt dabei
  „Arcade-Ordner wird eingelesen …" mit Zahlen und holt sich den
  Bildschirm schon während des Einlesens (Build 336).
- **Geändert: Boxart-Download ohne die Mirror-Quelle.** Die Abfrage bei
  dem früheren Spiegel ist raus. Bevor etwas geladen wird, schaut der
  Download nach, was Update All (Game Artwork DBs) schon auf die Karte
  gelegt hat, und sagt es am Anfang; diese Cover werden nie geladen,
  auch nicht im Modus „neu". Der Rest kommt wie bisher von libretro
  (Build 336).
- **Repariert: Start dauerte 18 Sekunden (Fehler aus Build 334).** Dein
  Bench 24 zeigte es: „Sammlungen" bauen kostete 15,6 s, 86 % des
  Starts. Ursache war die Cover-Prüfung für den Attract-Modus — sie lief
  über alle 41.379 Spiele, bei jedem Start, und galt versehentlich auch
  für Sammlungen, Zufalls-Zock und den Zufallsstart (F11). Jetzt prüft
  der Attract-Modus nur die Spiele, die er tatsächlich zieht, und alles
  andere sieht wieder die ganze Sammlung (Build 335).
- **Neu: Attract-Modus bedienbar.** OK startet das gezeigte Spiel,
  Links/Rechts wechselt das System (Systeme ohne Cover werden
  übersprungen); jede andere Taste weckt wie bisher nur auf (Build 335).
- **Neu: Controller-Test** unter System → Eingabe & Sprache: zeigt je
  Gerät die gerade gedrückten Tasten (auch mehrere zugleich), was das
  Frontend daraus macht, und die Richtung von Steuerkreuz und Stick.
  Zurück: eine Taste zwei Sekunden halten oder Esc (Build 335).

- **Geändert: „Amiga 500" statt AmigaVision-Spieleliste.** Auf der
  Hauptseite steht die Kategorie „Amiga 500". Beim Betreten fragt sie,
  wenn AmigaVision installiert ist: „AmigaVision starten" (startet
  AmigaVision mit seiner eigenen MGL, das Spiel wählst du dort) oder
  „ADF-Disketten (Spieleliste)". Ohne ADF startet AmigaVision gleich,
  ohne AmigaVision geht es direkt in die ADF-Liste. Der Direktstart
  einzelner AmigaVision-Spiele (Builds 330–333) entfällt — mit der
  Ausgabe 2026.04.26 ließ er sich nicht zuverlässig machen (Build 334).
- **Attract-Modus nur mit Cover.** Gezeigt werden nur noch Spiele, zu
  denen ein Cover da ist — auf HDMI aus `art_hd/`, auf der Röhre aus
  `art/` oder `art_hd/`, genau wie beim Bild selbst (Build 334).

- **AmigaVision 2026.04.26: Direktstart über die Startnamen des Amiga.**
  Gemessen an deiner Karte: AmigaVision hat `ags_boot` gelesen, fand den
  Namen aber nicht — `games.txt` enthält in dieser Ausgabe nur
  Anzeigenamen („1000 Miglia"), gestartet wird über „1000 Miglia
  (OCS)[en]". Einmalig zwei Shell-Befehle auf dem Amiga schreiben die
  echten Startnamen nach `MiSTer:`; liegen sie dort, startet das
  Frontend damit. Solange nicht, zeigt es vor dem Start genau diese
  Befehle, und der Computer-Check warnt (Build 333).

- **Repariert: AmigaVision-Spiele landeten im AmigaVision-Menü statt im
  Spiel.** AmigaVision liest die Startanweisung `ags_boot` vom
  Amiga-Laufwerk `MiSTer:`. Welcher Ordner das ist, entscheidet MiSTer:
  `shared_folder` aus `MiSTer.ini`, sonst der Ordner `shared` im
  Heimatordner — und der wird zuerst auf USB, dann auf dem NAS, zuletzt
  auf der Karte gesucht. Das Frontend schrieb die Datei bisher immer
  neben `AmigaVision.hdf`; liegt auf USB oder dem NAS ein `games/Amiga`,
  sah der Amiga sie nie. Jetzt wird der Ordner genauso bestimmt wie von
  MiSTer. Der Computer-Check zeigt ihn an und meldet, wenn
  `AmigaVision.hdf` nicht als Festplatte eingetragen ist (Build 332).

- **Repariert: Amiga-Spiele blieben beim Kickstart-Bild stehen.** Der
  Minimig liest Kickstart und Festplatte aus `config/<Setname>.cfg`; fehlt
  die passende Datei, startet er mit Vorgaben und findet keinen
  Kickstart. AmigaVision-Einträge starten jetzt genau wie AmigaVisions
  eigene MGL in `_Computer` (deren Setname und Einstellungsdatei werden
  nachgesehen, nicht angenommen); ADF-Disketten starten mit deiner
  `Minimig.cfg`, sonst mit „Amiga500" bzw. der AmigaVision-Einstellung —
  jeweils nur, wenn deren Kickstart auch da ist. Der Computer-Check zeigt
  jetzt Einstellungsdatei, Kickstart und Festplatte (Build 331).
- **0MHz: fehlende Spieldateien werden gemeldet.** Die Sammlung kommt als
  ZIP je Spiel und muss entpackt sein. Fehlen die Abbilder einer MGL,
  sagt das Frontend vor dem Start, welcher Pfad fehlt (Build 331).
- **Neu: Abzeichen und Gerätefotos für C64, Amiga, Amstrad CPC und DOS**
  — die Abzeichen aus deinem Pixel-Art-Blatt in der Form aller anderen,
  die Fotos für Kachelwand, Dashboard und Karussell (Build 331).

- **Neu: die Computer mit Spielen — C64, Amiga, Amstrad CPC, DOS.**
  Vier neue Kategorien, sobald der Core auf der Karte liegt; gelesen
  wird wie überall in `games/`, auf USB und auf dem NAS. C64: Module
  (OneLoad64), PRG und T64 laufen von selbst los, bei Disketten zeigt
  das Frontend vorher `LOAD"*",8,1`. Amiga: jedes Spiel aus der
  **AmigaVision**-Liste ist ein eigener Eintrag und bootet direkt hinein.
  DOS: die **0MHz**-MGLs aus `/media/fat/_DOS Games` stehen oben, ihre
  Abbilder nicht doppelt. Amstrad: bei einer Diskette steht vorher der
  passende `RUN"NAME` da. Dazu **Computer-Check** unter System →
  Wartung: was fehlt (Core, Ordner, AmigaVision, Boot-ROMs) (Build 330).

- **Neu: Gimmick unter System → Wartung — Invade-a-Load.** Der
  C64-Kassettenlader von 1987, in dem man Space Invaders spielt, startet
  auf dem C64-Core. Die Datei bringst du selbst mit (`.T64` oder `.PRG`
  in `/media/fat/games/C64/` oder `/media/fat/frontend/gimmick/`); aus
  einer T64 holt das Frontend das Programm heraus. Der Menüpunkt steht
  nur da, wenn Datei und C64-Core vorhanden sind (Build 329).

- **Schneller: Seitenwechsel in Raster und Kachelwand.** Dein Bench 24
  zeigt: beim Blättern hat das Raster in 6 und die Kachelwand in 4 von
  58 Schritten den ganzen Bildschirm neu gezeichnet — das sind die
  Seitenwechsel, die langsamsten Schritte mit 217 und 260 ms. Jetzt
  werden dabei nur die Kacheln neu gezeichnet und hinausgeschickt;
  Hintergrund, Kopf und Fußzeile bleiben stehen. Geprüft Bildpunkt für
  Bildpunkt gegen einen vollen Aufbau (Build 328).

- **Neu: RA-Auszeichnungen in der Liste und am Cover.** Vor dem Namen
  steht „M " für gemeistert (alle Erfolge) und „B " für beendet (RA:
  durchgespielt); auf dem Cover ein Abzeichen MEISTER, 100% oder
  BEENDET; in der Infozeile z.B. „RA: 40/40 - gemeistert". Dabei
  gefunden: der Abgleich holte bisher nur deine ersten 100 Spiele —
  jetzt alle (Build 327).
- **Neu: Sitzungsbilanz nach dem Spiel.** Hast du mit dem RA-Core
  Erfolge freigeschaltet, zeigt das Frontend nach der Rückkehr kurz
  „+3 Erfolge +25 Punkte", den neuen Stand mit Balken und die Namen.
  Ohne neue Erfolge kommt nichts (Build 327).
- **Neu: RA-Profil.** Unter System → RetroAchievements: Punkte, Rang,
  Mitglied seit, Motto, zuletzt freigeschaltete Erfolge und wie viele
  Spiele deiner Sammlung gemeistert, abgeschlossen, beendet oder
  angefangen sind (Build 327).
- **Behoben: Kontextmenü zeigt nicht alle Einträge.** Mit X in der
  Spieleliste standen unter „Zu Buchstaben springen" noch Einträge
  außerhalb des Bildes. Die Liste scrollt jetzt mit; ^ und v am Rand
  zeigen, dass oben oder unten noch etwas kommt (Build 327).

- **Neu: per Pad aus dem Spiel zurück.** **Start + Select + L + R**
  zusammen kurz halten bringt dich zurück ins Frontend, genau wie F1.
  Warum das bisher nicht ging: Sobald ein Spiel läuft, sperrt MiSTer
  die normale Pad-Ebene, unsere alte Abfrage hat dort nie etwas
  bekommen. F1 läuft über die rohe HID-Ebene, und dort liefert dein
  Pro Controller seine Tasten ebenfalls. Geht mit Pro Controller,
  Joy-Con und Pads im Switch-Modus (z.B. 8BitDo); Start ist dort „+",
  Select „−" (Build 326).
- **Neu: Bootlogo zum Aussuchen.** Unter System → Anzeige & Sound
  schaltest du durch: Dragend, **Cirdan**, Zufall
  (bei jedem Start ein anderes) oder neutral (Build 326).
- **Ehrlichere RUCKLER-Zeile.** Was das Frontend zwischen zwei
  Tastendrücken zeichnet, stand bisher bei der vorigen Aktion mit drin
  — daher Zeilen wie „flip=20 (davon vsync=138)" oder „zeichnen=230"
  bei 206 ms. Jetzt gehören die Zahlen nur noch zur Aktion selbst
  (Build 326).

- **Behoben: beim Betreten einer Kategorie hängt das Pad.** Dein Log:
  „RUCKLER: 956 ms … stream=224 … vorige Aktion=ok". `stream=` ist die
  Meldung ans Web-Overlay: sie hat beim ersten Spiel der neuen Liste
  nach Genre und Jahr gefragt und dafür einmalig die Spieledaten des
  ganzen Systems geladen — 224 ms, in denen kein Druck gelesen wurde.
  Jetzt lädt das ein Hintergrundfaden, sobald du nicht bedienst; Genre
  und Jahr erscheinen im Overlay einen Augenblick später. Und wartet
  schon eine Eingabe, hat sie Vorrang vor dem Overlay (Build 325).
- **Ehrlichere Messung: Warten im Dialog ist kein Ruckler.** Wartet
  während einer Aktion ein Dialog auf dich — etwa die Core-Auswahl beim
  Betreten einer Kategorie —, stand diese Zeit bisher als „Arbeit" in
  der RUCKLER-Zeile (in `rest=`) und in der Latenz. Jetzt wird sie
  herausgerechnet und als „im Dialog gewartet=…" getrennt genannt.
  Außerdem war „vorige Aktion: ok 4 ms" in der EINGABE-STAU-Zeile
  falsch gemessen (die Zeit fürs Loggen statt für die Verarbeitung) —
  dort steht jetzt die echte Dauer (Build 325).

- **Schneller: das Dashboard beim Blättern.** Dein Bench 24 (Abschnitt
  Q) zeigt: in 24 von 58 Schritten hat das Dashboard den ganzen
  Bildschirm neu gezeichnet — jedes Mal, wenn die Liste links
  mitscrollt. Dein Log dazu: 80–147 ms je Schritt beim Halten. Jetzt
  werden in diesem Fall nur die Zeilen der Liste neu geschrieben; die
  Tafel rechts nimmt ihren schnellen Weg. Geprüft Bildpunkt für
  Bildpunkt gegen einen vollen Aufbau (Build 324).
- **Behoben: die Hauptseite hängt nach jeder Pause kurz.** Dein Log:
  „up lag 757 ms … Vorauslader 705 ms". Der Vorauslader hat auf der
  Hauptseite nach jedem Loslassen die komplette Liste aller
  Kategoriebilder neu durchgerechnet — rund dreißig Kategorien mal vier
  Ansichten mal bis zu drei Größen, jedes mit einem Blick auf die
  Karte. Jetzt merkt er sich die Liste und was schon auf der Karte
  liegt; nach dem ersten Durchgang fragt er nur noch nach dem, was
  fehlt, und hört auf, sobald du drückst (Build 324).
- **Der Vorauslader baut keine Cover-Verzeichnisse mehr nebenbei.**
  Fehlte das Verzeichnis eines Systems noch, hat er es beim Bestimmen
  des Cover-Pfads gleich mitgebaut — auf der Hauptschleife und am
  Stück (ARCADE laut Bench 2,2 s). Solche Einträge überspringt er jetzt;
  das Verzeichnis baut der Hintergrundfaden aus Build 323 (Build 324).

- **Behoben: 2,6 Sekunden Stillstand kurz nach dem Start.** Dein Log
  nach Build 322: kein einziges „SYN_DROPPED" mehr — der Wächter hält
  die Eingaben fest. Aber: „down lag 2622 ms ungelesen … Warmlauf
  2601 ms", 9,8 Sekunden nach dem Start. Das Vorbereiten der
  Cover-Verzeichnisse lief im Leerlauf auf der Hauptschleife, und ein
  einzelnes Verzeichnis-Lesen von der SD-Karte lässt sich nicht
  zerteilen — direkt nach dem Einschalten ist es kalt und langsam.
  Jetzt läuft diese Arbeit in einem eigenen Faden: das Warten auf die
  Karte kostet die Bedienung nichts mehr, und der Rechenteil hält an,
  solange du drückst (Build 323).
- **Neu im Log: die Ansicht in der RUCKLER-Zeile.** Deine 32
  RUCKLER-Zeilen beim Halten von „hoch" auf der Hauptseite (80–110 ms)
  sagten „Seite=0" — welche der sechs Ansichten es war, stand nicht
  dabei. Jetzt steht „Ansicht=…" am Ende (Build 323).
- **Bench 24: Abschnitt Q.** Abschnitt J misst die Hauptseite mit
  Absicht nur innerhalb des sichtbaren Fensters. Wer die Taste hält,
  läuft über den Rand, und dann wandert das Fenster mit — diesen
  Schritt misst jetzt Q, je Ansicht, mit Mittel, Median, langsamstem
  Schritt und Zahl der Vollbilder (Build 323).

- **Behoben: das Pad verliert keine Eingaben mehr — auch nicht, wenn
  das Frontend gerade beschäftigt ist.** Dein Log vom 14.11. hat es
  bestätigt: der Kernel hat in 67 Sekunden sechsmal Eingaben des Pro
  Controllers weggeworfen („SYN_DROPPED"), weil die Hauptschleife zu
  lange nicht hingesehen hat — beim Zeichnen, beim Betreten einer
  Kategorie, beim Vorauslader. Jetzt sieht ein eigener Wächter alle
  0,1 s nach und holt das Pad in den Puffer, sobald die Hauptschleife
  es 0,1 s lang nicht gelesen hat. Ausgewertet wird weiter nur in der
  Hauptschleife, in derselben Reihenfolge. Während ein Spiel läuft,
  ruht er (Build 322).
- **Weniger Rauschen vom Pad.** Bench 22 zeigt, woraus die 162
  Ereignisse je Sekunde des Pro Controllers in Ruhe bestehen: je ein
  Viertel X, Y, RX und RY. RX/RY ist der rechte Stick, und den wertet
  das Frontend nicht aus. Er wird beim Kernel jetzt für das Frontend
  abbestellt (MiSTer selbst bekommt ihn weiter) — rund 40 % weniger
  Ereignisse (Build 322).
- **Schneller: der Vorauslader auf dem Hauptfaden.** Er hat jeden
  Eintrag je Kastengröße zweimal angesehen (einmal für das Fehlende,
  einmal für das Nachladen) — im Coverflow sechs Durchgänge. Dein Log:
  „Vorauslader 462 ms". Jetzt einmal, und er hört auf, sobald du
  drückst (Build 322).
- **„Miniaturen vorbereiten" nimmt den Coverflow mit, wenn du ihn
  benutzt.** Deine Frage war berechtigt: bisher nur, wenn er im Menü
  als Vorgabe eingestellt war — wer ihn per Taste für eine Kategorie
  einschaltete, bekam ihn nicht vorbereitet. Jetzt reicht es, ihn in
  dieser Sitzung benutzt zu haben (Build 322).

- **Behoben: in den ersten Sekunden nach dem Start verschluckte
  Tastendrücke.** Nach dem Start bereitet das Frontend die
  Cover-Verzeichnisse aller Systeme vor — im Leerlauf und in einem
  Hintergrundfaden. Ein begonnenes Stück lief bisher durch (laut
  eigener Messung drei Verzeichnisse zu rund 167 ms), und in dieser
  Zeit las niemand das Pad. Läuft dabei die Warteschlange des Pads im
  Kernel über, wirft der Kernel *alles* Ungelesene weg — Drücken und
  Loslassen. Ging nur das Loslassen einer Richtung verloren, ergab
  derselbe Druck danach gar nichts mehr, bis man einmal losließ: das
  „wie eingefroren". Drei Dinge dagegen: die Vorarbeit hält alle 128
  Namen inne und bricht ab, sobald du drückst; das Pad wird beim Start
  und während langer Arbeiten weiter abgeholt; und verwirft der Kernel
  trotzdem etwas (SYN_DROPPED), gleicht das Frontend den wirklichen
  Stand von Tasten, Steuerkreuz und Select neu ab (Build 321).
- **Neu im Log: wie lange ein Druck warten musste.** Die Zeitstempel
  des Pads laufen jetzt auf derselben Uhr wie das Frontend. Damit steht
  fest, wie lange ein Druck ungelesen beim Kernel lag — diese Zeit
  fehlte bisher in jeder Messung. Ab 150 ms gibt es eine Zeile
  „EINGABE-STAU" mit Sekunden seit dem Start und der längsten Arbeit
  davor. *Die LATENZ-Zahlen im Log enthalten diese Wartezeit ab jetzt
  und sind mit älteren Logs nicht vergleichbar* (Build 321).
- **Kleiner: der Namensvergleich der Cover.** Die Funktion, die
  „(U) [!]" und „(USA)" auf denselben Namen bringt, lief Zeichen für
  Zeichen in Python — beim Aufbau eines Verzeichnisses für jede Datei.
  Jetzt mit regulären Ausdrücken; geprüft an 400.000 Namen gegen die
  alte Fassung, Ergebnis Zeichen für Zeichen gleich (Build 321).
- **Bench 22: zwei Messfehler behoben, ein Abschnitt dazu.** L.1b hat
  die Ereignisse mit der Größe eines 64-Bit-Rechners gezählt (24 statt
  16 Byte) — ein Drittel zu wenig; jetzt richtig, eine Sekunde lang und
  aufgeteilt nach Art (welche Achse rauscht?). L.4 hat eine Pause des
  Schreibfadens erst an ihrem *Ende* gezählt und mitten in der Pause
  abgelesen — daher die „0 Pausen" in deinem Bericht vom 14.11.
  Neu: **P** misst die Vorarbeit nach dem Start je System und wie lange
  ein Druck jetzt höchstens wartet; L zählt SYN_DROPPED (Build 321).

- **Behoben: das Pad reagiert träge — der Bewegungssensor wurde
  mitgelesen.** Viele Pads melden sich am MiSTer als *zwei* Geräte:
  das Pad selbst und sein Bewegungssensor. Dein Bench vom 13.11. zeigt
  genau das: ein Gerät mit 320 Meldungen je Sekunde, eines mit
  **5150**. Das Frontend hat beide geöffnet und jede einzelne Meldung
  gelesen und ausgewertet — auf demselben Faden, der zeichnet. Ein
  Gerät ohne eine einzige Taste wird jetzt gar nicht erst geöffnet;
  eine Tastatur bleibt in jedem Fall. Was übersprungen wurde, steht
  einmal im Log und im Bench (Abschnitt L, mit Namen). *Dass es der
  Sensor ist, ist aus der Rate geschlossen — der nächste Bench nennt
  den Namen* (Build 320).
- **Schneller: die Listenansicht mit „Cover beim Scrollen".** Das
  Cover der Liste ist auf 1080p 2,7 MB groß, und es wurde bei jedem
  Schritt im Zeichenweg von der Karte geholt — auf deinem Gerät
  gemessen 87 ms, in denen nichts auf Tasten reagiert (159 statt
  72 ms je Schritt). Jetzt liest der zweite Prozessorkern die Cover
  der *nächsten* Einträge im Voraus, in Scrollrichtung, und der
  Zeichenweg nimmt nur noch, was schon im Speicher liegt. Beim Tippen
  ist jedes Cover da; bei voll gehaltener Taste schafft der zweite
  Kern nicht jedes — dann bleibt die Spalte für einzelne Einträge
  leer, bis du langsamer wirst oder loslässt. Wie viele es auf deinem
  Gerät sind, misst der neue Abschnitt O im Bench (Build 320).
- **Behoben: der Schreibfaden hat beim Scrollen nie pausiert.** Seit
  Build 301 soll er anhalten, solange eine Taste gehalten wird. Dein
  Bench sagt in Abschnitt L.4: 69 Aufträge, **0 Pausen**. Der Grund:
  die beiden leichten Zeichenwege — genau die, die beim Scrollen
  laufen — haben dem Bildspeicher nie gesagt, dass gerade navigiert
  wird. Er hat es nur im Leerlauf und beim vollen Seitenaufbau
  erfahren (Build 320).
- **Schneller: die Kachelwand.** Jede der achtzehn Kacheln ist eine
  Karte mit Schatten, und für jede wurde eine eigene Vorlage gebaut —
  in einem Speicher mit vier Plätzen. Die Kachelwand hat ihre
  Vorlagen also bei jedem Schritt verdrängt und neu gebaut (voller
  Aufbau 244 ms, das Raster 78 ms). Jetzt
  teilen sich die Kacheln einer Reihe eine Vorlage: drei statt
  achtzehn, und im Schritt wird keine mehr neu gebaut (Build 320).
- **Schneller: das Dashboard.** Bei jedem Schritt wurden 3,4 MB
  Hintergrund geholt und sofort wieder übermalt — nur, damit das
  Rechteck für den Bildwechsel in einer Liste stand. Und das ganze
  Bildfeld wurde geleert, obwohl das Foto darin höchstens ein Viertel
  davon belegt. Beides entfällt (Build 320).
- **Vorsorge gegen Hänger: die Speicherbereinigung.** Pythons
  Speicherbereinigung geht in ihrer größten Stufe jedes verwaltete
  Objekt des Programms ab, mitten in irgendeinem Schritt. Der
  stehende Bestand — Spielebaum, Indizes, das Programm selbst — wird
  jetzt nach dem Start eingefroren und danach nicht mehr abgelaufen.
  *Ehrlich dazu: dass deine Hänger daher kommen, ist nicht gemessen.*
  Es ist die eine Ursache, die zu „egal in welche Richtung" passt und
  die der Bench bisher nicht ausschließen konnte. Abschnitt N misst
  es jetzt, und die RUCKLER-Zeile im Log nennt die Sammlungen
  (Build 320).
- **Bench: zwei neue Abschnitte, und die Geräte beim Namen.**
  **N** misst die Speicherbereinigung ohne und mit Einfrieren, samt
  jeder einzelnen Sammlung in 120 Scrollschritten. **O** hält die
  Taste in der Listenansicht mit Cover und stellt drei Läufe
  nebeneinander: wie bisher, jetzt, und jetzt im alten Tempo — mit
  der Zahl der Schritte, in denen das Cover noch nicht da war.
  Abschnitt L nennt jedes offene Eingabegerät beim Namen und listet
  die übersprungenen (Build 320).
- **Kleiner: Cover als JPEG werden sparsamer ausgepackt.** Beim
  Auspacken wurde das fertige Bild dreimal zusätzlich durch den
  Speicher geschoben — beim Cover der Listenansicht jedes Mal 2,7 MB.
  Jetzt einmal. Das Ergebnis ist Byte für Byte dasselbe (Build 320).
- **Schneller: der Coverflow bekommt seine Cover vorbereitet.** Jedes
  Cover erscheint dort nacheinander in **drei Größen** — ferner
  Nachbar, naher Nachbar, Mitte. Keine davon stand bisher in einer
  Vorbereitungsliste: der Vorauslader kannte die Ansicht nicht und hat
  stattdessen den Kasten der *Liste* gerechnet, nach dem im Coverflow
  nie jemand fragt. Jetzt werden in jeder Ruhepause die nächsten
  zwanzig Cover in allen drei Größen bereitgelegt (Build 319).
- **Schneller: Kachelwand, Dashboard und Karussell.** Die drei neuen
  Hauptseiten kamen im Vorauslader gar nicht vor — jedes Bild war beim
  ersten Blick kalt, im Karussell bis zu drei je Schritt. Auf deinem
  Gerät kostet ein kaltes Bild gemessen 11 ms Lesen plus Entpacken.
  Dazu die Leiste der **Galerie** auf der Hauptseite, die seit Build
  124 in keiner Liste stand. Vorbereitet werden weiter die drei
  klassischen Ansichten und zusätzlich die, in der du stehst
  (Build 319).
- **Schneller: jeder Scrollschritt in jeder Ansicht mit Karte.** Für
  jeden Sprung in die C-Bibliothek braucht das Frontend die Adresse
  des Puffers und merkt sie sich — in einem Speicher mit sechs
  Plätzen, der bei Überlauf *ganz* geleert wurde. Seit die Karte aus
  einer Vorlage kopiert wird, braucht sie allein vier davon.
  Nachgezählt: der Speicher wurde in **jedem** Schritt mindestens
  einmal geleert, 7 bis 13 Zeiger je Schritt neu gebaut. Jetzt: null
  (Build 319).
- **Schneller: der Name eines Spiels wird je Schritt einmal
  umgerechnet statt bis zu achtmal.** Findet sich ein Cover nicht
  unter dem exakten Namen, wird ein Vergleichsname gebildet — für
  Cover, Bildschirmfoto, Metadaten, Beschreibung und Anleitung jedes
  Mal neu. Auf deinem Gerät kostet das gemessen 0,45 ms je Aufruf
  (Build 319).
- **Bench: jede Ansicht wird gemessen — und keine unter falschem
  Namen.** Kachelwand, Dashboard, Karussell und Coverflow fehlten
  bisher. Schlimmer: seit Build 318 hätte der Bericht eine Zeile
  „Haupt coverflow" gezeigt, mit den Zahlen der *Liste*. Auf der Röhre
  steht bei HD-Ansichten jetzt „nicht zu haben" statt einer Zahl
  (Build 319).
- **Bench: die Hänger bekommen eine eigene Zeile.** Bisher stand je
  Ansicht ein Mittelwert, und ein Hänger ist genau das, was ein
  Mittelwert wegrechnet. Jetzt: Median, schnellster und langsamster
  Schritt, die Zahl der **Vollbild-Flips** und der neu gebauten
  Zeiger. Die neue Zeile hat beim ersten Lauf gleich einen Fehler des
  Bench selbst gezeigt: seit Build 219 war in jeder Zeile der
  Spieleliste **ein voller Aufbau von dreißig Schritten** im
  Mittelwert — rund drei Millisekunden, die kein Scrollschritt je
  gekostet hat (Build 319).
- **Bench: „Rest in Python" wird gemessen statt abgezogen.** Die Zeile
  hieß so, war aber eine Differenz gegen ein Rechenmodell — die Zeit
  im Kopierer selbst hat nie jemand genommen. Und zu „mit Aussparung
  gerufen 16 von 20" steht jetzt der Grund daneben, gezählt: hat der
  Cover-Kasten die Größe gewechselt, oder wurde der Puffer für
  ungültig erklärt (Build 319).
- **Handbuch:** der Verweis in Abschnitt 12.1 zeigte für die
  Scaler-Grenze auf eine Notiz, in der dazu nichts steht — er zeigt
  jetzt auf Abschnitt 8.

## v5.0 — sechs Ansichten auf der Hauptseite, Gerätefotos, Core-Verwaltung und ein Bench, der selbst drückt

- **Neu: der Coverflow ist eine eigene Ansicht der Spieleliste.** Er
  hing bisher an einem zweiten Schalter (*Galerie-Stil*) — jetzt
  stehen **Liste, Raster, Galerie und Coverflow** gleichberechtigt an
  einem Schalter, und die klassische Galerie ist damit ganz normal
  wieder erreichbar. Auf einer Röhre überspringt die Taste den
  Coverflow; eine in Build 313 gesetzte Einstellung wird beim ersten
  Start einmalig übernommen (Build 318).
- **Behoben: links/rechts war in den neuen Ansichten gedeckelt.** Die
  Wiederholrate kennt einen langsamen Boden für Seitensprünge (vier
  Schritte je Sekunde). Kachelwand, Dashboard und Karussell fehlten in
  der Tabelle, die sagt, welche Richtung eine Seite bewegt — also
  galten sie als Seitensprung, obwohl links/rechts dort die billigste
  Bewegung überhaupt ist. Die Tabelle gibt es jetzt nur noch **einmal**
  (Build 318).

- **Behoben: die neuen Hauptseiten ließen sich wie eine Liste
  steuern.** Kachelwand, Dashboard und Karussell fehlten in der
  Zuordnung der Richtungstasten und fielen in den Rückfall. Jetzt
  folgt die Steuerung der Form: die **Kachelwand** wie das Raster
  (hoch/runter eine ganze Reihe, links/rechts ein Nachbar), das
  **Karussell** wie die Galerie (links/rechts ein Nachbar), das
  **Dashboard** wie die Liste (Build 317).
- **Behoben: „0 Einträge" bei Kategorien mit Unterordnern.** Gezählt
  wurden nur die Einträge direkt im Knoten — wer seine ROMs in
  Unterordnern liegen hat, bekam eine Null. Jetzt wird rekursiv
  gezählt, mit derselben Zahl, die auch der Einrichtungsassistent
  nennt (Build 317).
- **Behoben: Hänger beim Scrollen auf der Kachelwand.** Gezählt wurde
  je Kategorie beim ersten Sichtbarwerden, also mitten im
  Tastendruck. Jetzt einmal für alle in einem Zug — und das ist
  nachgemessen **neunmal billiger** als vorher: 0,041 ms statt 0,365
  ms für eine Sammlung von 32.500 Einträgen (Build 317).

- **Behoben: beim Scrollen auf der Hauptseite mischten sich zwei
  Ansichten.** Gemeldet als *„beide ansichten überschneiden sich"* und
  genauer *„wenn ich in der Listenansicht nach unten durchscrolle und
  es oben wieder anfängt"*. Der leichte Zeichenweg der klassischen
  Kategorienliste fragte nur nach der **Ansicht**, nicht nach dem
  **Stil** aus Build 314 — bei Ansicht „Liste" und Stil „Kachelwand"
  hielt er sich für zuständig, malte zwei Listenzeilen mitten in die
  Kachelwand und meldete „erledigt". Der neue Test läuft jetzt mit
  echten Tastenschritten einmal rundherum durch alle vier Stile und
  vergleicht jedes Bild (Build 315).
- **Neu: der Netplay-Core als dritte Möglichkeit.** Dort, wo bisher
  zwischen Standard-Core und RetroAchievements-Core gewählt wurde,
  steht jetzt auch die Netplay-Fassung — sofern eine auf der Karte
  liegt. Der Bildschirm erscheint auch, wenn es *nur* eine
  Netplay-Fassung und gar keinen RA-Core gibt. Erkannt werden
  `SNES_netplay.rbf`, `SNES_Netplay_20260220.rbf`,
  `SNES_20260110_netplay.rbf` und dasselbe in einem eigenen Ordner mit
  „netplay" im Namen (Build 315).
- **Neu: drei weitere Gerätefotos** — 32X, Virtual Boy und ein
  Computer. Damit sind es 20 (Build 315).
- **Behoben: der Game-Boy-Netplay-Core tauchte nicht auf.** Der
  Vergleich war buchstabengenau, der Core heißt in der Systemtabelle
  `Gameboy` und die Datei auf der Karte `gameboy_netplay` — bei NES
  oder SNES fiel das nicht auf, weil beide Schreibweisen dort
  übereinstimmen (Build 316).
- **Neu: die Hauptseite hat sechs Ansichten statt drei.** An **einem**
  Schalter (*System → Anzeige & Sound → „Ansicht Hauptseite"*, oder
  F10): Liste, Raster, Galerie — und neu **Kachelwand**, **Dashboard**
  und **Karussell**. Die drei neuen brauchen ein HDMI-Bild; auf einer
  Röhre überspringt die Taste sie (Builds 314/316).
  - **Kachelwand** — alle Kategorien als beschriftete Karten, 6×3 auf
    1080p. Unter jedem Bild der Name, die Eintragszahl und ein Balken,
    der zeigt, wie groß die Kategorie im Verhältnis zur größten ist.
  - **Dashboard** — links die Kategorienliste mit Zahlen, rechts eine
    Tafel zur markierten Kategorie: das Gerät groß, der Name, drei
    Zahlenkästen (Einträge, Ordner, Favoriten) und derselbe Balken.
  - **Karussell** — die gewählte Kategorie groß in der Mitte, die
    Nachbarn links und rechts kleiner, umlaufend wie die Tasten.
- **Behoben: ein Schalter zu viel.** Build 314 hatte die drei neuen
  Ansichten als eigenen Punkt *über* die Ansicht gesetzt — zwei
  Schalter, von denen einer den anderen stumm aussticht. Das ergab
  zwei gemeldete Fehler: „beide Ansichten überschneiden sich" und
  „bleibt in der Listenansicht, aber die Steuerung ist wie beim
  Raster". Jetzt sind es sechs Werte an einem Schalter; eine in
  Build 314/315 gesetzte Einstellung wird beim ersten Start einmalig
  übernommen (Build 316).
- **Neu: Gerätefotos als Kategoriebild.** 17 freigestellte
  Konsolenfotos unter `frontend/sysart_foto`, benutzt von den drei
  neuen Ansichten. Kategorien ohne Foto — Favoriten, Weiterspielen,
  Game Gear … — behalten ihr Abzeichen; Liste, Raster und Galerie
  bleiben unverändert bei den Abzeichen. Eigene Fotos liefert
  `PC-Tools/sysart_foto_convert.py` nach (Build 314).
- **Behoben: ein hauchdünner Strich am Coverflow.** Der Bildvergleich,
  den der Test des neuen Karussells mitbringt, fand im Coverflow aus
  Build 313 **5.014** stehengebliebene Bildpunkte: der rechte Nachbar
  und die Textspalte räumten nach der großen Karte frei und reichten
  dabei in ihren Schlagschatten. Jetzt wird erst alles freigeräumt und
  dann gezeichnet, die große Karte zuletzt (Build 314).
- **Neu: die Galerie im Coverflow (Entwurf 6), nur HDMI.** Das
  gewählte Cover groß in der Mitte, die beiden Nachbarn links und
  rechts kleiner, Titel, Daten und Beschreibung mittig darunter — die
  erste Datenzeile in der Systemfarbe. Umschaltbar im Systemmenü unter
  *Galerie-Stil*; auf einer Röhre bleibt die klassische Galerie, auch
  wenn der Schalter steht (Build 313).
- **Warum es ein Schalter ist und keine Ablösung.** Die klassische
  Galerie blättert ihre Nachbarleiste, sie steht also die meiste Zeit
  still und ein Schritt zeichnet **ein** Bild neu (Build 125). Ein
  Coverflow kann das nicht: dort rückt jedes Cover eine Stelle weiter
  und wechselt die Größe — **fünf** Bilder statt einem. Was das auf
  dem Gerät kostet, misst der Bench; bis dahin bleibt die Vorgabe
  „klassisch". Ehrlich geschätzt: statt 45,8 ms eher 55–65 ms je
  Schritt, und die Wiederholrate zieht seit Build 302 von selbst nach
  (Build 313).

- **Die Core-Auswahl zeigt jetzt alles — und lässt sich filtern.**
  Bisher standen dort nur Systeme mit *mehreren* Fassungen; wer wissen
  wollte, zu welchem System überhaupt **kein Core** auf der Karte
  liegt, erfuhr es nicht. Jetzt schaltet die **Filtertaste** zwischen
  drei Listen um: *alle*, *mehrere Fassungen* (die alte Liste) und
  *ohne Core*. Die Fußzeile zählt mit: „48 von 48 Systemen — 7 mit
  mehreren Fassungen, 12 ohne Core" (Build 312).
- **Und was in der Zeile dazugekommen ist.** Eine Lücke heißt jetzt
  **„kein Core auf der Karte"** statt „automatisch" — das wäre die
  Zusage, dass schon irgendetwas startet. Hinter Systemen mit einer
  RetroAchievements-Fassung steht **[RA]**. Bei genau einer Fassung
  steht deren Dateiname statt „automatisch", und die Pfeile `< >`
  erscheinen nur dort, wo es wirklich etwas zu blättern gibt
  (Build 312).

- **Neu: der Steckbrief — eine eigene Infoseite je Spiel.** Im
  Kontextmenü (X am Pad, F1) steht sie ganz oben: links das Cover
  groß, rechts Titel, System, Jahr, Genre und Spielerzahl in der
  Systemfarbe und darunter die Beschreibung; unten Entwickler,
  Spielzeit, Starts, die Core-Fassung, die dieses Spiel startet, und
  ob es eine Anleitung gibt. Eine beliebige Taste geht zurück.
  **Keine einzige neue Quelle** — alles davon war längst da und stand
  nur nie zusammen auf einer Seite (Build 311).
- **Und was dort nicht steht.** Was es zu einem Spiel nicht gibt,
  bekommt auch keine Zeile: „Entwickler: unbekannt" ist schlechter als
  gar nichts. Die Seite lädt nichts nach und schreibt nichts — sie
  liest nur, was ohnehin im Speicher liegt (Build 311).

- **Neu: eine Core-Fassung für *genau ein* Spiel.** Im Kontextmenü (X
  am Pad, F1) steht jetzt ganz oben „Core-Fassung für dieses Spiel…",
  sobald mehr als eine Fassung des Cores auf der Karte liegt. Damit
  startet ein einzelnes Spiel mit einer anderen Fassung, **ohne das
  ganze System umzustellen** — genau der Fall, aus dem die Core-Wahl
  ursprünglich entstanden ist: beim NeXT-Core liegen vier Fassungen
  nebeneinander, mit Namen wie `scsi_dma_csr_fix`. Die erste Zeile ist
  immer „automatisch" und nennt, was dann gelten würde; ein `*` zeigt,
  was gerade gilt (Build 310).
- **Und die Sicherheitsregel gilt auch hier.** Eine gemerkte Fassung
  gilt nur, solange ihre Datei da ist — räumt `update_all` sie weg,
  fällt der Start sauber auf die Systemwahl zurück, statt ins Leere zu
  zeigen. Die Wahl bleibt dabei **gemerkt**: kommt die Datei wieder,
  gilt sie wieder. Gemerkt wird am ROM-Pfad, nicht am Anzeigenamen —
  zwei Spiele können gleich heißen, aber nicht am selben Pfad liegen
  (Build 310).

- **Neu: Core-Übersicht im Systemmenü — was liegt drauf, und wie alt
  ist es?** Eine Leseseite mit *allen* installierten Cores, ihrer
  Fassung und ihrem Alter in Tagen, sortierbar nach Alter, Name oder
  Ordner (OK wechselt). Alles, was älter als ein Jahr ist, wird farbig
  hervorgehoben — denn das ist die Frage, mit der man diese Seite
  öffnet. Sie steht direkt unter der Core-Wahl: dort wählt man eine
  Fassung, hier sieht man, welche man überhaupt hat (Build 309).
- **Und was dabei bewusst *nicht* gebaut wurde.** „Updates verfügbar"
  anzuzeigen hieße, die Datenbanken des MiSTer-Downloaders auszuwerten
  und ihre Versionslogik nachzubauen — genau die zweite Quelle der
  Wahrheit, die das Frontend seit Build 174 ausschließt. Eine Anzeige,
  die „Update verfügbar" sagt und daneben liegt, ist schlechter als
  keine. Die Übersicht liest deshalb **nur die Dateinamen auf der
  eigenen Karte** und sagt das auf der Seite auch dazu (Build 309).
- **Bench 20 hat Build 307 am Gerät bestätigt.** Der neue Abschnitt M
  hat beim ersten Lauf geliefert: beim Richtungswechsel im Stoß
  dauerte es vorher bis zu **424 ms**, bis die andere Richtung wirkte
  — jetzt **81 ms**. Sechs Runden mit 39 Tastendrücken: vorher 39
  Zeichenschritte in 1394,6 ms, jetzt **8 in 296,7 ms**. Und in allen
  18 Durchgängen stimmte der zurückgelegte Weg auf den Eintrag genau:
  **kein einziger Tastendruck ist verlorengegangen** (Build 308,
  gemessen mit Bench 20).

- **Der Bench drückt jetzt selbst — und misst, wo die Hänger
  herkommen.** Nutzerwunsch: *„ich möchte das du in bench
  tastendrücke mit einbaust und damit die listenansicht durchscrollst
  5-8 mal runter 5-8 mal hoch im wechsel."* Der neue **Abschnitt M**
  tut genau das. Entscheidend ist dabei, *wie*: die Tastendrücke gehen
  durch eine Röhre, die sich für das Frontend wie ein echtes
  Eingabegerät verhält — `select()`, das Bündel-Lesen, die Übersetzung
  und das Zusammenfassen laufen **unverändert**. Gemessen wird dadurch
  das Frontend und nicht eine Attrappe. Jeder Durchgang läuft zweimal,
  einmal mit und einmal ohne das Zusammenfassen aus Build 307 — damit
  steht auf seinem Gerät ein **A/B-Vergleich** statt einer Behauptung
  (Build 308).
- **Und eine Bilanz, die vor jeder Geschwindigkeit kommt.** Abschnitt M
  rechnet nach jedem Stoß nach, ob der Zeiger genau so weit gewandert
  ist, wie Tasten gedrückt wurden, ob der Puffer leer ist und ob noch
  etwas vorliegt. Ein verschluckter Tastendruck wäre ein schlimmerer
  Fehler als der, den Build 307 behoben hat — und im Alltag kaum zu
  bemerken, weil man nicht mitzählt (Build 308).

- **Behoben: zehn kurze Drücker werden jetzt zu einem Sprung.**
  Nutzerbefund: *„wenn ich 10 mal kurz hintereinander hoch drücke und
  dann wieder nach unten drücke bleibt er auch ab und zu hängen."* Ein
  Listenschritt kostet gemessen **46,57 ms** — zehn Drücker in wenigen
  Zehntelsekunden kommen also schneller an, als sie gezeichnet werden.
  Sie sammelten sich und wurden danach **einzeln** abgearbeitet: rund
  eine halbe Sekunde Nachlauf, in der die Liste von selbst
  weiterwandert — und die andere Richtung lag *hinter* den restlichen
  neun. **Zusammenfassen ist dabei kein Wegwerfen:** wer zehnmal
  drückt, will zehn Einträge weiter und bekommt sie, nur in *einem*
  Schritt. Statt elf Zeichenschritten bis zur anderen Richtung sind es
  **zwei** (Build 307).
- **Und was dabei nicht passieren darf.** Liegt hinter den gleichen
  Schritten etwas anderes — die andere Richtung, ein OK, ein Zurück —,
  wird es **zurückgelegt** und beim nächsten Mal als *Erstes*
  geliefert, vor jeder fälligen Wiederholung. Zwei OKs hintereinander
  sind **zwei Entscheidungen** und werden nie zusammengefasst. Und ohne
  Stau kostet die Prüfung nichts: gelesen wird nur aus dem schon
  vorhandenen Puffer — kein Gerätezugriff, keine Wartezeit. Dass die
  Endposition dieselbe bleibt, ist nachgerechnet: für Listen bis 31.199
  Einträge, alle Schrittweiten, beide Richtungen (Build 307).
- **Der Verdacht aus Build 306 ist ausgeräumt — und das war die
  Messung wert.** Der neue Teil 1b meldet für alle drei Geräte **0
  Ereignisse je Sekunde**: sie schweigen, wenn niemand drückt. Es gibt
  keinen Dauerstrom, und der eigene Lesefaden für die Eingabe ist
  damit *nicht* die Antwort. Er wäre der größte Eingriff in das
  fragilste Stück des Projekts gewesen — und zwar für nichts. *Eine
  Messung, die eine Vermutung widerlegt, ist genauso wertvoll wie eine,
  die sie bestätigt* (Build 307).
- **Die seit drei Builds offenen 7 ms sind benannt.** Der Haken aus
  Build 305 hat beim ersten Lauf geliefert: von den 7,84 ms der großen
  Karte erklären die Bytes 3,65 ms, die Vorlage wird **nie** neu gebaut
  (0,09 ms), das Zerteilen kostet 0,16 ms — und **3,95 ms liegen in
  Python um die Kopien herum**. Nicht die Fläche, nicht die
  Speicherbandbreite, nicht der Zwischenspeicher: die *Vorbereitung*.
  Das ist der nächste Hebel (Build 307).

- **Behoben: die Eingabe wird jetzt bündelweise gelesen.** Bis hierher
  holte das Frontend **genau ein Ereignis je Systemaufruf**. Eine
  gehaltene Taste liefert aber Bündel, und ein Pad mit Lagesensoren
  sendet dauernd — im Quelltext steht das seit Build 280 sogar
  wörtlich: *„Die Lagesensoren senden dauernd, und keines ihrer
  Ereignisse ist eine Aktion."* Jedes davon kostete einen eigenen
  Systemaufruf, **und zwar auf dem Faden, der auch zeichnet**: nach
  einem Schritt von 55 ms liegt ein ganzer Stapel vor, und der musste
  Stück für Stück abgeholt werden, bevor der echte Tastendruck dahinter
  sichtbar wurde. Jetzt holt ein Aufruf bis zu 64 Ereignisse —
  gemessen: **ein** Systemaufruf für elf Ereignisse statt elf. Das ist
  genau das Verfahren, das `flush()` an anderer Stelle seit langem
  benutzt (Build 306).
- **Und was dabei nicht verloren gehen darf.** Wird mitten im Bündel
  eine Aktion gefunden, bleibt der **Rest aufgehoben** und wird beim
  nächsten Mal *zuerst* angesehen — vor jedem Warten und vor jeder
  fälligen Wiederholung. Sonst fiele ein Loslassen hinter einem
  Tastendruck weg, und das ist wortgleich der Fehler aus Build 276:
  *„wenn ich nach unten gedrückt halte und dann nach 2-3 Sekunden
  loslasse, scrollt er von alleine weiter."* Drei Zusagen hängen daran,
  alle drei geprüft — der Rest bleibt stehen, er kommt vor dem
  Nachsehen, und ein `flush()` leert ihn mit (Build 306).
- **Zwei eigene Messungen haben seit Monaten gelogen — behoben.**
  - `Offene Eingabegeräte 0` stand in **jedem** Bericht. Der Bench las
    ein Feld, das es nie gegeben hat (`devs` statt `devices`), und
    `getattr()` liefert dann brav die leere Vorgabe. Schlimmer als die
    falsche Zahl: Teil 1 desselben Abschnitts misst „ein Blick ohne
    Warten" — und ohne Gerät nimmt der Code den Zweig für *gar kein*
    Gerät. Gemessen wurde also der leere Weg, nicht der Preis, auf die
    Pads zu sehen. In genau dem Abschnitt, der die Eingabe-Verzögerung
    erklären soll.
  - Der Haken aus Build 305 war **toter Code**: alles vorhanden, nur
    nie eingehängt — mein Bauskript hatte ein `str.replace()` auf ein
    Muster angewendet, das es nicht mehr gab, und das tut
    stillschweigend nichts. Deshalb fehlte die Aufschlüsselung der
    7,08 ms. Jetzt prüft `test_bench.py`, dass **jeder** Haken auch
    zugewiesen wird — fünfzehn geprüft (Build 306).
- **Neu im Bench (19): wie gesprächig sind die Geräte?** Teil 1b zählt,
  wie viele rohe Ereignisse je Sekunde ankommen, **ohne** dass jemand
  drückt — je Gerät und zusammen, plus die Umrechnung „bei einem
  Schritt von 55 ms liegen im Schnitt N vor". **Das ist die Zahl, die
  über den nächsten Schritt entscheidet:** ist sie null, kommt die
  Verzögerung allein aus der Schrittdauer; ist sie groß, reißt der
  Ereignisstrom nicht ab, und dann braucht die Eingabe einen **eigenen
  Faden**. Der ist bewusst *noch nicht* gebaut — er ist der größte
  Eingriff in das fragilste Stück des Projekts, und die Zahl, die ihn
  begründen müsste, gab es bis heute nicht (Build 306).

- **Behoben: die Galerie hat die Cover-Aussparung nie benutzt — null
  von zwanzig Schritten.** Abschnitt K lief in Bench 18 zum ersten Mal
  vollständig und sagt es wörtlich: *„mit Aussparung gerufen 0 von 20
  mal"*. Und die Ursache ist kein Grund, sondern eine **Reihenfolge**:
  die Karte wurde gezeichnet, und *danach* wurde das Cover geholt. Wer
  noch nicht weiß, wo das Cover hinkommt, kann seine Fläche nicht
  aussparen. Genau diesen Tausch hat **Build 234** für die
  Boxart-Spalte schon gemacht — in der Galerie blieb er aus, und weil
  die Aussparung dort nie griff, ist auch nie aufgefallen, dass sie
  fehlt. Jetzt in beiden Galerien (Spiele und Kategorien) behoben:
  gemessen **0,51 MB weniger je Karte = 1,31 ms** auf seinem Gerät, und
  die Ersparnis ist genau die Cover-Fläche — nicht mehr. **Das Bild ist
  bitgenau dasselbe**, verglichen über 8.294.400 Byte, nicht behauptet
  (Build 305).
- **Richtigstellung zu Build 303.** Dort stand, die Karte hänge an der
  Speicherbandbreite und es gäbe nur einen Hebel: weniger Byte. Für die
  **Listenansicht** ist das falsch. Dort greift die Aussparung in
  *jedem* Schritt (20 von 20), und dann erklären die Bytes nur **38 %**
  der Kosten: 9,63 ms gemessen gegen 3,65 ms, die die 1,06 MB erklären.
  Richtig war die Vermutung nur für den Fall ohne Aussparung — und den
  hat derselbe Abschnitt gleich daneben gefunden (Build 305).
- **Bench 19.** Abschnitt K zerlegt die fehlenden 6 ms mit demselben
  Werkzeug, mit dem Build 270 schon einmal eine solche Lücke geklärt
  hat: Zeit im Anlegen der Kartenvorlage (und **wie oft** sie neu
  gebaut statt gefunden wird), Zeit im Zerteilen, und der Rest in
  Python. Der erste Verdächtige ist das Zerteilen — es wird nach der
  Cover-Größe zwischengespeichert, und die wechselt von Spiel zu Spiel.
  **Nicht geraten, nicht gebaut**: der nächste Bericht sagt, welcher
  der drei es ist (Build 305).
- **Und zwei Prüfungen gegen den Fehler aus Build 304.** Dass der Bench
  einen Abschnitt verliert, ist verkraftbar — so ist er gebaut. Dass er
  dabei das Messobjekt beschädigt, ist es nicht, und genau das sieht man
  am Bericht nicht: die folgenden Abschnitte melden nur „übersprungen".
  Geprüft wird jetzt **am Objekt statt am Text** — nach dem Lauf muss
  jede eingehängte Hilfsfunktion wieder die Originalfunktion sein, und
  eine Karte muss sich noch zeichnen lassen. Gegenprobe gelaufen: mit
  dem wieder eingebauten Fehler wird die Prüfung rot (Build 305).

- **Behoben: ein Fehler von mir hat zwei Mess-Abschnitte des Benchs
  umgeworfen.** Im Bericht stand `ABSCHNITT K ABGEBROCHEN: TypeError:
  'staticmethod' object is not callable` — und weil der
  Wiederherstell-Zweig denselben Fehler machte, blieb die Zeichenfläche
  für den **Rest des Laufs** kaputt: vier von sechs Ansichten in
  Abschnitt L fielen mit aus, und Teil 4 — der Beweis, um den es in
  Build 303 ging — meldete „nicht abfragbar". Ursache: ich habe eine
  Hilfsfunktion als `staticmethod` auf eine **Instanz** gesetzt statt
  blank; das Protokoll, das daraus wieder eine Funktion macht, läuft
  nur über die Klasse. Behoben, und das Zurückstellen nimmt den
  Eintrag jetzt **weg** statt ihn zu überschreiben (Build 304).
- **Und warum mein Test das nicht gefunden hat.** `test_bench.py`
  enthält die richtige Prüfung („kein Abschnitt ist abgebrochen") und
  war **grün**. Der Grund liegt nicht im Test: das Gerät rechnet mit
  **Python 3.9.6**, der Entwicklungscontainer mit **3.13** — und ab
  3.10 ist so ein Objekt aufrufbar. *Ein Test ist nur so gut wie die
  Maschine, auf der er läuft.* Dagegen gibt es jetzt ein Tor: jede der
  254 Python-Dateien wird gegen die Sprachfassung **3.9** gelesen, kein
  `staticmethod` darf auf etwas anderes als eine Klasse gesetzt werden,
  und eine kurze benannte Liste von Funktionen, die es in 3.9 noch
  nicht gab, ist gesperrt. Die Gegenprobe ist gelaufen — mit dem
  wieder eingebauten Fehler wird der Test rot und nennt Datei und
  Zeile (Build 304).
- **Noch ein eigener Fehler, beim Nachdenken gefunden.** Die neue
  Byte-Zeile nannte für die Listenansicht `karten 2,94 MB` — und daraus
  war die Frage, um die es ging, *nicht* zu beantworten: gezählt wurde
  die Fläche, die die Karte einnimmt, und die ist dieselbe, ob gespart
  wird oder nicht. Eine Zahl, die bei beiden Antworten gleich aussieht,
  beantwortet die Frage nicht. Jetzt stehen Fläche **und** die wirklich
  bewegten Bytes da, und der Bericht unterscheidet drei Fälle — denn
  die erste Fassung hat bei 0 bewegten Bytes „100 % gespart"
  geschrieben, und gespart war da nichts (Build 304).
- **Der Start ist messbar schneller geworden.** Zur Kontrolle, aus
  seinem Bericht: **1825 → 1498 ms** (−18 %), und der Vorlauf sagt es
  selbst: *„Vorlauf gelaufen 533 ms, davon der Start noch abgewartet
  0 ms — 533 der 533 ms hat die F9-Frist getragen (100 %)"*. Das
  Einlesen der Spieleliste fiel von 538 auf 185 ms (Build 303,
  bestätigt am Gerät).

- **Der Start ist schneller: das Einlesen läuft jetzt während einer
  Wartezeit, in der vorher nichts geschah.** Aus dem Bericht eines
  Nutzers: `F9 eingespeist 218 ms` und `Restfrist für MiSTer
  abgewartet 247 ms` — **465 ms reines Schlafen**, und gleich daneben
  `davon scan_games() 538 ms`, der größte Einzelposten des ganzen
  Starts (1825 ms). Dasselbe Muster wie Build 292, eine Etage höher:
  *die Zeit bleibt, die Untätigkeit nicht.* Das Einlesen wird jetzt
  angestoßen, **bevor** das F9 rausgeht, und läuft in diesen 465 ms
  mit — Schlafen gibt die Sperre frei, und das Gerät hat zwei Kerne.
  **Die ganze Vorsicht steckt in einer Einschränkung:** der Vorlauf
  nimmt nur den schnellen Weg (Fingerabdruck passt → Liste aus dem
  Zwischenspeicher) und gibt beim ersten Zweifel auf. Das Warten auf
  USB oder eine Netzwerkfreigabe und der Fortschrittsbalken bleiben
  beim normalen Weg, denn die **zeichnen** — und aus einem Faden zu
  zeichnen, während gerade die Konsole übernommen wird und das erste
  Bild noch nicht steht, wäre die Sorte Fehler, die man nicht mehr
  findet. Der Bericht nennt, wie viel die Wartezeit wirklich getragen
  hat; steht dort eine große Restzeit, hat es *nicht* funktioniert
  (Build 303).
- **Zwei eigene Messungen haben nichts gemessen — behoben.** Das ist
  der ehrliche Teil dieses Builds:
  - `Pausen des Schreib-Arbeiters 0` stand in zwei Berichten
    hintereinander, und der Text darunter sagte selbst, warum: beim
    Messen hält niemand eine Taste. Zwei Builds lang war damit
    unbekannt, ob die Pause aus Build 301 im Betrieb etwas tut. Jetzt
    wird der Hergang nachgestellt — erst langsam blättern (der Arbeiter
    bekommt Aufträge), dann die Taste halten — und der Bericht deutet
    das Ergebnis in drei Fällen, weil „0 Pausen" dreierlei heißen kann.
  - `KEIN C-Aufruf — das Füllen läuft hier in Python` stand beim
    größten Posten eines Listen-Schritts, und das war **falsch**, nicht
    leer: die Messung hing am C-Füller, die Karte wird seit Build 299
    aber aus einer Vorlage **kopiert**, also durch den Zeilenkopierer —
    und der war nicht eingehängt. Nachgezählt greift die Vorlage in 7
    von 7 Fällen. Eine Messung, die die Hälfte der Wege nicht kennt,
    liefert keinen leeren Wert, sondern eine falsche Auskunft
    (Build 303).
- **Was dabei herauskam, und was bewusst *nicht* gebaut wurde.** Die
  Karte der Listenansicht bewegt **2,83 MB je Schritt**; mit seinem
  eigenen Wert (2,55 ms je MB) sind das 7,28 ms vorhergesagt gegen
  7,85 gemessen — **sie hängt an der Speicherbandbreite**, nicht an
  einem langsamen Weg. Damit gibt es genau einen Hebel: weniger Byte.
  Die Aussparung aus Build 234/244 entscheidet **60 bis 82 Prozent**
  davon. Ob sie beim Scrollen mitgegeben wird, ist im Container nicht
  zu entscheiden — der Prüfstand hat keine Cover. Und weil die richtige
  Abhilfe mit genau dieser Zahl in beide Richtungen kippt (bei voller
  Karte spart Füllen ~2,4 ms, bei greifender Aussparung ist Kopieren
  0,6 ms besser), wird hier **nicht geraten**. Der Bericht nennt sie
  jetzt; danach wird gebaut (Build 303).
- **Bench 18.** Abschnitt J nennt die **Bytes** je Schritt für
  restore, blit, karten und flip — bisher standen dort Zeilen für die
  einen und Megabyte für die anderen, drei Posten in zwei Maßeinheiten
  und ohne Summe. Jetzt in einer Einheit, mit dem Preis des Geräts
  daneben und mit „= x Bildschirme je Schritt". Dazu eine neue
  Konstante, die der Grund ist, warum die Rechnung vorher nicht
  aufging: Füllen schreibt N Byte (2,1 ms/MB), Kopieren liest N *und*
  schreibt N (2,55 ms/MB) (Build 303).

- **Behoben: die Scrollgeschwindigkeit war über weite Strecken ohne
  Wirkung.** Unter der gemessenen Zeit lag eine starre Untergrenze von
  40 ms, und die hat jede Stufe über 1,0 überall dort wieder
  eingesammelt, wo ein Schritt billiger als 40 ms ist. Aus dem Bericht
  eines Nutzers mit Stufe **2,0**, Abschnitt L: *Liste raster — Schritt
  20,32 ms, nötig 23,37 ms, **Boden 40,00 ms***; im Hauptmenü dasselbe
  Bild. **25 Schritte je Sekunde, wo 43 lieferbar waren.** Besonders
  bitter: je billiger ein Schritt über die Builds wurde, desto mehr
  verschwand hinter dieser Grenze — die Verbesserungen der Builds 296
  bis 301 waren messbar da und beim Scrollen trotzdem nicht zu spüren.
  Jetzt ist die gemessene Zeit (plus Reserve) die Untergrenze, nach
  unten begrenzt nur noch die Bildrate. Auf seinem Gerät im Raster
  **+71 % Schritte je Sekunde**, im Hauptmenü +63 %. **Bei Stufe 1,0
  ändert sich nichts**, und links/rechts in der Liste bleibt bei
  250 ms — dort ist nicht das Gerät die Grenze, sondern das Lesen
  (Build 302).
- **Behoben: ein einzelner teurer Schritt hat den Takt für eine halbe
  Sekunde verrissen.** Maßgeblich war ein gleitender Mittelwert — und
  ein Mittelwert ist hier die falsche Größe: gesucht ist nicht der
  Durchschnitt, sondern die Frist, in der ein Schritt *fast immer*
  fertig ist. Ein Durchschnitt ist per Definition in der Hälfte der
  Fälle zu knapp; die 15 % Reserve darauf sollten das ausbügeln, aber
  seine Spanne ist Faktor drei (Mittel 20,32 ms, größtes 60,43 ms).
  Dazu zog seit Build 297 ein **einzelner** Ausreißer das Mittel um
  die halbe Strecke mit: nachgerechnet **23,37 → 46,43 ms (+99 %) und
  30 billige Schritte zurück**. Jetzt zählt der zweitgrößte der
  letzten acht Messungen. Ein Ausreißer bewegt damit **gar nichts**
  mehr (vorher +99 %), zwei bewegen sehr wohl, und eine anhaltende
  Verlangsamung ist nach **zwei** Schritten erfasst statt nach drei
  (Build 297) oder acht (Build 93). **Beide Zusagen zugleich waren mit
  einem Mittelwert nicht zu haben** — dort sind „reagiert schnell" und
  „lässt sich nicht kapern" dieselbe Schraube in zwei Richtungen
  (Build 302).
- **Hinweis zur Ehrlichkeit:** die beiden Punkte gehören zusammen, und
  zwar zwingend. Je näher der Boden an der echten Lieferzeit liegt,
  desto mehr fällt ein Pendeln auf — der erste Punkt allein hätte das
  Scrollen **ungleichmäßiger** gemacht, nicht besser. Und was dieser
  Build *nicht* behauptet: dass ein Schritt billiger geworden wäre. Er
  ist es nicht; er war auch vorher nicht teurer als früher (Build 216:
  67 ms je Rasterschritt, jetzt 20 ms). Es ging die ganze Zeit um die
  Frage, wann gefragt wird — nicht wie lange gezeichnet wird
  (Build 302).
- **Bench 17.** Abschnitt L speist jetzt die **echten** gemessenen
  Lücken in die Rechnung, nicht achtmal den Mittelwert — ein achtmal
  wiederholter Mittelwert hat per Bauart keine Streuung und hätte
  genau die Größe verschwiegen, um die es geht. Neue Spalte **Frist**
  neben **Mittel**: liegen sie zusammen, läuft es ruhig; ist die Frist
  viel größer, ist mindestens jeder vierte Schritt teuer, und das
  kommt dann von etwas, das nebenher läuft (Build 302).

- **Behoben: das Frontend hat während des Scrollens wirklich
  nachgerechnet.** Der Arbeitsfaden, der Cover-Miniaturen packt und auf
  die Karte schreibt, hat **nie geprüft, ob du gerade scrollst**. Eine
  Miniatur kostet auf dem Gerät bis zu **709 ms**, und der MiSTer hat
  zwei Kerne, die sich eine Speicherbandbreite teilen. Ergebnis laut
  Bench: im Raster dauert ein Seitwärtsschritt **im Mittel 22,67 ms,
  im schlechtesten Fall aber 68,08 ms** — dreifach. Nicht langsam,
  sondern **ungleichmäßig**, und genau so fühlt es sich an. Jetzt
  pausiert der Arbeiter, solange eine Taste gehalten wird, und arbeitet
  beim Loslassen weiter. Das kostet nichts: während des Scrollens
  werden noch nicht gerechnete Cover ohnehin übersprungen — er arbeitet
  für später (Build 301).
- **Behoben: die Wiederholrate fragte genau im Takt des Durchschnitts.**
  Bei einer Scrollgeschwindigkeit über 1,0 wurde die
  Sicherheitsreserve von 15 % weggeworfen: aus „gemessen 46,32 ms"
  wurde ein Boden von ebenfalls 46,32 ms. Da die Hälfte aller Schritte
  langsamer als der Durchschnitt ist, staute sich jeder davon. Die
  Reserve gilt jetzt immer (Build 301).
- **Und damit erklärt sich „vor einigen Builds war es besser".** Build
  297 hatte eingebaut, dass eine Verlangsamung schon nach zwei statt
  acht Schritten zählt — gut gemeint. Zusammen mit den Ausreißern des
  Arbeiters bedeutete das: ein einzelner 68-ms-Schritt hob den Boden
  von 40 auf 52 ms, und es brauchte **sechs** billige Schritte bis
  zurück. Bei mehreren Ausreißern pro Sekunde pendelte der Boden
  dauernd. Behoben wurde die **Ursache** (die Ausreißer), nicht die
  Reaktion (Build 301).
- **Bench-Abschnitt L ist jetzt nachrechenbar.** Vorher stand bei allen
  sechs Ansichten 40,00 ms — ein Wert, der aus zwei verschiedenen
  Gründen entstehen kann. Jetzt stehen Scrollgeschwindigkeit, Reserve,
  alle Böden, je Ansicht Schritt/nötig/Boden/reicht/größtes und die
  Pausen des Arbeiters da (Build 301).

- **Behoben: beim Scrollen durch die Galerie wurde die Spielbeschreibung
  bei jedem Schritt neu gesetzt.** Sie ist der Grund, warum die
  Textspalte in voller Höhe freigeräumt werden musste — rund 650 der
  1201 Bildzeilen eines Schritts. Jetzt bleibt sie **während des
  Scrollens weg** und erscheint, sobald man loslässt. Gemessen am
  Mechanismus: **1,96 MB weniger Kopierarbeit je Schritt** (53 %), auf
  dem Gerät also rund 5 ms, plus die 3 ms fürs Zeichnen. Gleiches
  Verfahren wie bei den Covern seit Build 244 — gleicher Schalter,
  gleicher Nachlader, kein zweiter Mechanismus (Build 300).
- **Richtigstellung zu Build 299.** Die dort genannte Beschleunigung der
  Karten-Vorlage (Faktor 2,2–3,7) war **im Container gemessen** und gilt
  auf dem MiSTer so nicht: in der Galerie bringt sie etwas, in der Liste
  nichts. Der DE10-Nano ist bandbreitengebunden, der Container nicht.
  Die Vorlage bleibt — sie macht den weichen Schatten erst möglich —,
  aber die Tempo-Zusage war für die Liste falsch (Build 300).
- **Behoben: Build 299 hat den ersten Aufbau der Galerie verlangsamt**
  (131 → 249 ms im Mittel, bester Lauf aber nur 100 → 119: ein
  Einmalposten). Ursache war der weiche Schatten mit bis zu zwölf
  Stufen beim Vorrechnen. Jetzt vier — sichtbar genauso weich, ein
  Viertel der Baukosten (Build 300).
- **Neu im Bench: Abschnitt L — „Wie lange wartet ein Tastendruck?"**
  Gemessen wird das Fenster zwischen zwei Blicken auf die
  Eingabegeräte, der Preis eines Blicks, die offenen Geräte mit Art und
  Achsenzahl, und ob die angeforderte Wiederholrate zu dem passt, was
  gezeichnet werden kann. Damit ist das Joypad-Thema messbar statt
  gefühlt (Build 300).

- **Behoben: seitwärts scrollen in Raster und Galerie ruckelte.** In
  diesen beiden Ansichten bewegt links/rechts um **einen** Eintrag —
  und genau dieser Schritt kostete laut Bench 32 ms (Raster) bzw. 50 ms
  (Galerie). Ein Bild dauert 16,6 ms, ein Schritt passte also nicht in
  eines hinein. In der Galerie fällt es am meisten auf, weil
  links/rechts dort die einzige feine Bewegung ist. Der größte
  beeinflussbare Posten war die **Karte unter dem Cover**: sie wurde bei
  jedem Schritt aus **47 Rechtecken** neu zusammengesetzt, obwohl sie
  immer gleich aussieht. Jetzt wird sie **einmal je Größe vorgerechnet**
  und danach nur noch kopiert — im Container gemessen Faktor 2,2 (Liste)
  bis 3,7 (Galerie) (Build 299).
- **Neu: der Schatten der Karten ist ein weicher Verlauf.** Vorher eine
  Fläche mit harter Kante. Das ist **die Kehrseite derselben
  Änderung**: ein Verlauf kostet im Scrollweg nichts mehr als eine
  Fläche, weil beides einmal gerechnet und danach nur kopiert wird.
  Vorher wäre er undenkbar gewesen — er hätte die 47 Rechtecke
  vervielfacht (Build 299).
- **Behoben (alt und unsichtbar): bei Radius 0 hat die Karte die
  Aussparung ignoriert**, also den Bereich unter dem Cover gefüllt und
  sofort wieder übermalt. Zu sehen war das nie (dieselbe Farbe),
  bezahlt wurde es trotzdem. Gefunden beim byteweisen Vergleich der
  beiden Zeichenwege (Build 299).

- **Behoben: das Scrollen hakte an Spielen ohne Boxart — und zwar immer
  wieder an denselben.** Das Frontend merkt sich seit Build 222, welche
  Cover es *nicht* gibt, sonst fragt jeder Scrollschritt dieselben
  fehlenden Dateien erneut. Dieser Merker wurde aber **alle 30 Sekunden
  blind weggeworfen** — ohne dass sich an einer Datei etwas geändert
  haben musste. Danach kostete jeder Eintrag ohne Cover wieder drei
  Dateizugriffe. Jetzt wird erst **nachgesehen, ob sich in den
  Artwork-Ordnern wirklich etwas getan hat** (Änderungszeit der
  Ordner), und nur dann geräumt. Ein nachträglich hinkopiertes Cover
  taucht weiterhin von allein auf — inzwischen sogar zuverlässiger als
  vorher, weil jetzt auch die Namensverzeichnisse neu gelesen werden
  (Build 298).
- **Behoben: ein zweites Leck an derselben Stelle.** Die Notbremse des
  Cover-Zwischenspeichers hat bei 6000 Einträgen **alles** verworfen,
  Treffer eingeschlossen. Bei 30.965 Spielen heißt das: beim
  Durchscrollen eines großen Systems wurde regelmäßig der ganze
  Zwischenspeicher geleert und danach war jeder Eintrag wieder kalt.
  Jetzt liegt die Grenze bei 16.000 (gemessen 3,3 MB) und es fliegt nur
  noch das **älteste Viertel** (Build 298).
- **Neu: Hacks ohne eigenes Cover zeigen das Cover des Originalspiels.**
  Für „Brutal Mario" gibt es in keiner Datenbank eine Verpackung, für
  Super Mario World schon. Ein System darf deshalb ein **Basis-Spiel**
  benennen — mitgeliefert für *SMW Hacks* und den *SNES ALTTP Tracker*,
  erweiterbar über `/media/fat/frontend/cover_basis.txt`. Es wird nur
  dort geerbt, wo ein Eintrag steht: ein normales SNES-Spiel ohne Cover
  bekommt **nie** das Bild eines anderen Spiels. Ein eigenes Cover
  gewinnt immer. Abschaltbar im Systemmenü direkt unter den
  Fremdquellen. Nebeneffekt: alle Hacks teilen einen Cover-Pfad, also
  wird für den ganzen Ordner **eine** Miniatur gerechnet statt keiner —
  der Hack-Ordner scrollt dadurch schneller als vorher (Build 298).

- **Behoben: schnell hoch und dann schnell runter scrollen hakte und
  zog nach.** Die Wiederholrate ist an die gemessene Zeichendauer
  gekoppelt — nur teilten **hoch und runter sich einen Messwert**,
  obwohl sie systematisch unterschiedlich teuer sind: hoch geht in
  schon Gesehenes (Cover warm, ~69 ms), runter in neues Gebiet (Cover
  kalt, ~284 ms). Nach schnellem Hochscrollen fragte das Frontend
  weiter alle ~80 ms, während ein Schritt nach unten wirklich 284 ms
  brauchte — rund viermal mehr Aufträge als lieferbar, die sich
  stauten. Jetzt wird **je Richtung getrennt gemessen** (Build 297).
- **Und eine Verlangsamung wird schneller bemerkt.** Der gleitende
  Mittelwert brauchte acht Schritte, um zu merken, dass es teurer
  geworden ist — genau diese acht Schritte waren die Überlastung. Wird
  es langsamer, zählt der neue Wert jetzt vierfach stärker; wird es
  schneller, bleibt es gemächlich wie bisher. Begründung: zu langsam
  zu fragen merkt niemand, zu schnell zu fragen war der Fehler. Ein
  einzelner Ausreißer nagelt den Takt trotzdem nicht fest — er bewegt
  ihn um die halbe Strecke und wird von den nächsten Schritten wieder
  eingesammelt (Build 297).

- **Neu: neu kopierte ROMs werden von selbst nachgelesen.** Der
  ROM-Wächter hat bisher nur Bescheid gesagt — nachlesen musste man im
  Systemmenü selbst. Jetzt macht er es automatisch, und zwar nur dann,
  wenn es gefahrlos ist: **erst wenn sich nichts mehr ändert** (wer
  über das Netz kopiert, verändert den Ordner ja noch — sonst würde in
  einen halb fertigen Ordner gelesen), bei ruhiger Eingabe, nur auf der
  Hauptseite, und **ohne die Position zu verlieren**. Gelesen wird nur
  das geänderte System, nicht die ganze Sammlung. Abschaltbar im
  Systemmenü direkt unter dem Wächter (Build 296).
- **Das Pad wird nach einem Kaltstart schneller gefunden.** Ein
  Funk-Pad braucht länger zum Anmelden als das Frontend zum Starten;
  tauchte es danach auf, sah es erst der nächste Blick — bis zu drei
  Sekunden später. Solange noch **kein** Pad da ist, wird jetzt alle
  0,4 s nachgesehen; sobald eines da ist, wieder im normalen Takt. Der
  Blick selbst ist ein einzelner Dateisystem-Aufruf (Build 296).
- **Behoben: eine Prüfung im Prüfstand war seit Build 275 rot.** Sie
  verbot pauschal jeden Aufruf mit „konsole_" nach dem Beenden-Signal
  und traf damit ab Build 281 auch das Zurückschalten der Konsole —
  also genau das, was seit Build 288 dafür sorgt, dass MiSTer aus
  seinem OSD wieder Scripts startet. Verboten sind jetzt die
  *schreibenden* Aufrufe, einzeln benannt (Build 296).

- **Behoben: in den ersten Sekunden nach dem Start hakte die
  Pad-Eingabe.** Die Vorarbeit, die das Frontend im Stillstand macht
  (Bilderordner einlesen), hat seit Build 294 drei Verzeichnisse auf
  einmal gelesen statt einem — auf der SD-Karte eine halbe Sekunde, und
  ein begonnener Durchgang läuft durch. Dazu kam: gelesen wurde pro
  System erst alles, bevor das nächste System dran war — dabei hält nur
  der **Cover**-Index das Zeichnen auf, Bildschirmfoto und Titelbild
  braucht allein der kleine `R2 1/3`-Vermerk, der später kommen darf.
  Jetzt sind erst alle Cover dran, die Extras danach und einzeln. Ein
  Durchgang kostet wieder so wenig wie vor Build 294 (Build 295).
- **Die Vorarbeit schreibt jetzt ins Protokoll, was sie tut.** Vorher
  stand dort gar nichts — eine Suche im Log nach „Warmlauf" kam leer
  zurück, und damit war nicht zu sehen, ob sie überhaupt lief
  (Build 295).
- **Neu: Bildschirmfotos und Titelbilder, mit R2 durchwechseln.**
  MiSTers `update_all` bietet unter *Settings → Extra Content → Game
  Artwork DBs* nicht nur Cover, sondern auch Screenshots und Title
  Screens. Beim markierten Spiel wechselt **R2** zwischen diesen
  Bildern durch — nur zwischen denen, die es für dieses Spiel wirklich
  gibt. Unten links auf dem Cover steht dann ein kleiner Vermerk wie
  `R2 1/3`; gibt es nur ein Bild, erscheint er nicht und R2 sagt das
  auch. Ein Bildschirmfoto landet **nie von selbst** an der Stelle
  eines Covers, und die Umschaltung hält absichtlich nicht über einen
  Neustart — sie ist ein Hinsehen, keine Einstellung. Eigenes Artwork
  behält überall Vorrang (Build 294).
- **R2 ist dafür nicht mehr der Favoritenschalter — L2 ist es
  weiterhin.** Das kostet nichts: L2 und R2 taten vorher genau
  dasselbe, R2 war nur ein Zwilling. F8 auf der Tastatur bleibt
  ebenfalls der Favorit, und Select+L2 wie Select+R2 öffnen weiter den
  Filter (Build 294).
- **Beim Scrollen wird jetzt das Cover zuerst weggeschrieben, das du
  gerade gesehen hast.** Bisher arbeitete das Frontend die
  Schreib-Warteschlange von vorn ab — also das Cover von vor zwanzig
  Schritten, während das vom letzten Schritt hinten wartete und oft
  wieder herausfiel, bevor es dran war. Es wird weiter verworfen, wenn
  schneller gescrollt als geschrieben wird (das kann die SD-Karte
  nicht schneller), aber jetzt bleiben die Cover in der Nähe dessen,
  wo du gerade stehst — und die sind beim Zurückscrollen sofort da
  (Build 293).
- **Dasselbe Cover wird nicht mehr zweimal gepackt.** Wer hin- und
  herscrollt, sah dasselbe Bild zweimal, und es wurde zweimal
  gerechnet und geschrieben. Jetzt fasst das Frontend
  gleichlautende Aufträge zusammen (Build 293).
- **Der Start nutzt die Wartezeit auf MiSTer, statt sie abzusitzen.**
  Nach dem Umschalten in den Konsolenmodus (F9) muss MiSTer die Taste
  erst entgegennehmen — dafür wird 0,4 s gewartet, und das bleibt so.
  Nur wurde in dieser Zeit bisher gar nichts getan. Jetzt rechnet das
  Frontend währenddessen seinen Hintergrund (gemessene 182 ms), so dass
  von der Wartezeit nur noch der Rest übrig ist. Die Zusage gegenüber
  MiSTer ändert sich nicht: die vollen 0,4 s laufen weiter ab, bevor
  die Eingabegeräte wieder übernommen werden (Build 292).
- **Schwarz wird nur noch vorgewärmt, wenn gleich eine Boot-Animation
  läuft.** Das kostete rund 180 ms bei jedem Start und belegte dauerhaft
  7,9 MB — für eine Farbe, die ohne Animation niemand benutzt. Die
  Animation läuft einmal je MiSTer-Start; bei jedem späteren Start des
  Frontends war das verschenkt (Build 292).
- **Der Startbericht lässt nichts mehr übrig.** Die Gegenprobe meldete
  104 ms „nicht zugeordnet". Die liegen vor dem eigentlichen Start und
  haben jetzt eine eigene Zeile, statt als Rest zu erscheinen
  (Build 292).
- **Der Start wartet nicht mehr auf die Musik.** Bisher war der letzte
  Schritt vor dem ersten Bild der Musikstart — gemessene 942 ms, der
  größte Einzelposten des ganzen Starts, und bei Radio als Quelle
  hängt daran eine Netzabfrage. Der Bildschirm blieb knapp eine
  Sekunde dunkel für etwas, das man nicht sieht. Der Musikstart läuft
  jetzt nebenher: die Musik beginnt zum gleichen Zeitpunkt wie vorher,
  nur das Menü ist eher da (Build 291).
- **Der Start wartet auch nicht mehr auf alte Musikprozesse.** Beim
  Start wird ein übriggebliebener `mpg123` abgeschossen — und darauf
  wurde bis zu 1,1 Sekunden gewartet, bevor überhaupt etwas zu sehen
  war. Übriggebliebene Prozesse gibt es ausgerechnet nach einem
  Neustart des Frontends, also im häufigsten Fall. Gewartet wird jetzt
  erst unmittelbar vor dem eigenen Musikstart, und ohne den Rest
  anzuhalten. Der Schutz gegen doppelte Musik bleibt unverändert
  (Build 291).
- **Der Startbericht im Prüfstand sagt jetzt, wohin die Zeit geht.**
  Zwischen zwei Marken lagen 220 Zeilen ohne eine einzige weitere —
  ein Posten von 820 ms trug damit Zeit, die ihm nicht gehörte. Vier
  neue Marken (Wächter, Konsole, erstes Bild, Musikspieler) teilen das
  auf. Behebt nichts, zeigt aber, was als Nächstes dran ist
  (Build 291).
- **Behoben: in `update_all` (und anderen Skripten mit Menü) kam keine
  Taste an.** Das Menü war sichtbar, die Tasten ohne Wirkung — und das
  ist genau das Symptom, das die Anleitung in v4.9 hatte: auf tty1
  liest ein Login-Prozess mit und frisst die Tasten. Skripte bekommen
  jetzt dieselbe eigene Konsole wie die Anleitung. Wer damit Probleme
  hat, kommt mit `/media/fat/frontend/anleitung_tty1` zurück auf tty1
  — der Schalter gilt für beides (Build 290).
- **Anleitungen werden jetzt in allen Ordnern eines Systems gesucht,
  nicht nur in einem.** Die Mega Drive heißt intern `Genesis`, ihr
  ROM-Ordner aber `MegaDrive` — wer seine Anleitungen unter
  `docs/megadrive/` ablegt, bekam bisher keine. Gesucht wird jetzt in
  allen Namen, die ein System hat (sie stehen schon in der
  Systemtabelle), groß/klein egal; der Ordner mit dem internen Namen
  behält den Vortritt. Betrifft 30 Systeme (Build 289).
- **Behoben: nach einer geöffneten Anleitung blieb die Konsole auf
  tty3 stehen.** Der Kernel lehnt einen Konsolenwechsel ausdrücklich
  ab, wenn die vorne liegende Konsole **gleichzeitig** im Grafikmodus
  und auf selbsttätigem Umschalten steht — und genau das lag vor: der
  Grafikmodus für den Betrachter wurde über unseren eigenen
  Dateizeiger zurückgestellt, und der war mit dem Betrachter
  aufgelegt worden (`Errno 5`). Jetzt wird die Konsole nach dem
  Schließen **frisch geöffnet** und dort *beides* zurückgestellt —
  Textmodus und Umschaltverhalten —, und erst dann gewechselt, über
  zwei verschiedene Wege (Build 286–288). Der Betrachter (jfbview) übernimmt den
  Konsolenwechsel, und solange diese Betriebsart nicht zurückgesetzt
  ist, fragt der Kernel vor jedem Wechsel einen längst beendeten
  Prozess um Erlaubnis — und bekommt keine. Zurücksetzen geht
  allerdings nicht über unseren eigenen Dateizeiger: der war das
  steuernde Terminal des Betrachters und ist mit ihm aufgelegt worden
  (`Errno 5`). Jetzt wird die Konsole nach dem Schließen **frisch
  geöffnet**, die Betriebsart dort zurückgesetzt, und erst dann
  umgeschaltet — über zwei verschiedene Wege, falls einer verweigert
  (Build 286/287). Und zwar ab dem ersten Augenblick — nicht erst beim
  Beenden, und nicht wegen MiSTer. Der Betrachter (jfbview) übernimmt
  den Konsolenwechsel, und der Kernel gibt diese Betriebsart erst
  wieder her, wenn der *letzte* Dateizeiger auf die Konsole zugeht —
  den hielten wir aber noch, also fragte der Kernel einen längst
  beendeten Prozess um Erlaubnis. Jetzt wird die Betriebsart
  zurückgestellt, dann der Dateizeiger geschlossen, **dann**
  umgeschaltet (Build 286).
- **Die Anleitungs-Konsole wird jetzt sofort wieder abgegeben.** Das
  Protokoll hat gezeigt, dass der Wechsel zurück auf tty1 beim Beenden
  **verweigert** wird — und zwar genau nachdem MiSTer seinen Menü-Core
  neu geladen hat. Gegen eine Verweigerung kommt kein weiterer Versuch
  an, also wird der Konsole die Gelegenheit genommen: sie wird
  freigegeben, sobald die Anleitung zu ist, und beim Beenden **vor**
  dem Umschalten auf MiSTer. Eine Konsole, die es nicht gibt, kann
  niemand nach vorne holen (Build 285).
- **Die Funktionsliste nennt jetzt auch die Funktionen selbst, nicht
  nur die Schalter.** Ein Menüpunkt ist nicht dasselbe wie eine
  Funktion: „Stream-Overlay: an" sagt nicht, was das Overlay ist. Neu
  dazu: alle 23 Funktionen in den Worten, mit denen sie im Quelltext
  beschrieben sind, das Innenleben getrennt davon, und ein eigener
  Abschnitt zum **OBS-Overlay** samt Port und allen zehn Adressen —
  aus dem Quelltext gelesen, nicht abgeschrieben. Jetzt 10 Seiten
  (Build 284).
- **Neu: eine vollständige Liste aller Funktionen und
  Einstellungen** — `docs/FUNKTIONSLISTE.md` und
  `docs/Dragend_Funktionsliste.pdf` (8 Seiten). Sie ist **erzeugt, nicht
  geschrieben**: das Systemmenü kommt aus genau dem Code, der die
  Einträge im Betrieb baut, Tasten, Schalterdateien und
  Aufruf-Optionen sind aus dem Quelltext gelesen. Eine Gegenprobe in
  beide Richtungen stellt sicher, dass kein Eintrag fehlt und keiner
  darin steht, den es nicht gibt — und sie läuft in der Testsuite mit,
  damit die Liste nicht lautlos veraltet (Build 283).
- **Die Konsole wird beim Beenden jetzt als Letztes zurückgestellt.**
  Die neue Bilanz hat gezeigt, dass tty3 am *Ende* des Ausstiegs immer
  noch vorne lag — obwohl sie ganz oben zurückgestellt wird.
  Dazwischen liegen das Schließen des Bildspeichers, das F12 und das
  Beenden der Hintergrundprozesse. Jetzt ist der Konsolenwechsel die
  letzte Handlung, und danach wird die Anleitungs-Konsole freigegeben
  (Build 282).
- **Der Ausstieg sagt jetzt, was er hinterlässt.** Eine Zeile
  `EXIT-BILANZ` im Protokoll nennt die aktive Konsole, den Modus von
  tty1, ob noch ein Griff auf den Eingaben liegt, ob der Vorauslader
  beendet ist und ob der Bildspeicher zu ist — dazu, wie sie zu lesen
  ist. Hintergrund: dass MiSTer nach dem Beenden manchmal keine
  Scripts startet, hatte in Build 278 eine Ursache, aber nicht nur
  die eine (Build 281).
- **Behoben: nach Build 278 ließ sich die Anleitung nicht mehr
  schließen.** Der neue Rückweg auf tty1 benutzte `VT_WAITACTIVE` —
  einen Aufruf, der *unbegrenzt* wartet, bis die Konsole vorne liegt.
  Verweigert der Besitzer der alten Konsole den Wechsel, und ein
  Programm im Grafikmodus darf das, kommt er nie zurück: das Frontend
  stand mitten im Aufräumen. Gewartet wird jetzt selbst, mit einer
  harten Grenze von einer Sekunde (Build 280).
- **Der Login-Gruß kann nicht mehr ins Bild schreiben.** Bisher waren
  alle Gegenmittel Bitten an die Textkonsole: nicht abdunkeln, nicht
  blinken, keinen Cursor zeigen — und hinterher ein Rückleser, der
  nachsah, ob sie sich daran gehalten hat. Jetzt liegt tty1 im
  Grafikmodus, solange das Frontend das Bild malt; dort zeichnet die
  Textkonsole gar nichts mehr. Genau das macht der
  Anleitungs-Betrachter seit v4.9 schon — für den eigenen Bildschirm
  war es nie gemacht. Bei der Übergabe an ein Script geht der
  Grafikmodus aus (ein Script muss man sehen können) und danach wieder
  an; zurückgestellt wird an drei Stellen, und es gibt einen Schalter
  (`/media/fat/frontend/textkonsole_grafik_aus`) für den Fall, dass
  der Bildschirm schwarz bleibt (Build 279).
- **Behoben: nach dem Beenden startete MiSTer keine Scripts mehr.**
  Nach einer geöffneten Spielanleitung blieb die Anleitungs-Konsole
  (tty3) vorne, statt auf tty1 zurückzuschalten — und MiSTers Scripts
  laufen auf tty1. Sie starteten also, aber niemand sah oder bediente
  sie; von außen sah das aus wie „nichts passiert mehr", und es half
  nur ein Kaltstart. Der Rückwechsel sieht jetzt nach, ob er gegriffen
  hat, nimmt sonst einen zweiten Weg — und der Ausstieg stellt die
  Konsole in jedem Fall zurück (Build 278).
- **Behoben: die Liste scrollte nach dem Loslassen von alleine weiter.**
  Ein Fehler aus Build 276 — dort kam der fällige Schritt durch, sobald
  *ein* Ereignis gelesen war, und jede Runde liest nur eines je Gerät.
  Eine gehaltene Taste liefert aber Bündel, und das Loslassen steht
  hinten darin. Jetzt wird die Warteschlange erst vollständig geleert
  und dann die Wiederholung bedient (Build 277).
- **Scrollen bei gehaltener Taste: die Ursache ist gefunden.** Lief ein
  Schritt länger als 150 ms, galt der Abstand zum nächsten als
  *Stillstand* — und dann liefen Nachlader, Warmlauf, Laufschrift und
  Puls genau zwischen zwei Schritten. Der nächste Schritt kam dadurch
  noch später, der Abstand wurde größer, und die Sache trieb sich
  selbst. Gemessen waren 291 ms je Schritt im Mittel (schlechtester
  1157 ms), und das Sichtbare daran war das Nachziehen der Sysart beim
  Halten von links/rechts. Solange eine Taste gedrückt ist, ist jetzt
  kein Stillstand (Build 276).
- **Die Startaufteilung war falsch gerechnet.** Build 275 hat „davon …"
  als Unterposten behandelt, also als in der Zeile darüber enthalten —
  das ist es nicht, jede Marke ist ein eigenes Stück Zeit. Dazu zwei
  echte Funde, die dabei herauskamen: 815 ms standen auf dem falschen
  Namen (die Reihenfolge zweier Marken war vertauscht), und der
  Musikstart lief ganz ohne Marke (Build 276).
- **Der Bench sagt jetzt, wohin die drei Sekunden des Starts gehen.**
  Abschnitt A nannte eine einzige Zahl („Start bis Kategorien bereit
  2998 ms"), und damit ist die Frage „kann der Start schneller werden?"
  nicht zu beantworten. Die Aufteilung gab es längst — fünfzehn
  Zwischenzeiten liegen seit v3.x im Startweg —, sie landete nur im
  Protokoll und nicht im Bericht. Jetzt steht sie im Bericht, mit
  Prozentanteil, eingerückten Unterposten und einer Gegenprobe, die
  anzeigt, wenn eine Marke fehlt (Build 275).

---

## v4.9 — die Spielanleitung im Frontend, mehrteilige Spiele, und Scrollen nach Zahlen

Neunzehn Einträge seit v4.8 (nachgezählt), Builds 256 bis 274. Was man
davon merkt, in sechs Zeilen:

- **Die Anleitung zum Spiel, direkt aus der Liste.** Liegt unter
  `/media/fat/docs` eine PDF- oder Textanleitung, zeigt das
  Kontextmenü **Anleitung anzeigen** — gelesen wird mit MiSTers eigenem
  Betrachter, auf einer **eigenen Konsole**, mit dem **Pad** (L/R
  blättert) und einem Ausstieg, der auch dann funktioniert, wenn der
  Betrachter nicht mehr will.
- **Mehrteilige Spiele stehen als ein Eintrag in der Liste** — „Disc 1,
  2, 3" wird ein Spiel, und beim Starten fragt das Frontend, welcher
  Teil es sein soll.
- **Das OBS-Overlay wird ruhiger:** das **Cover des laufenden Spiels**
  neben der Erfolgswand, ein **leerer Kasten verschwindet ganz** statt
  als Fleck stehenzubleiben, und jedes Feld lässt sich einzeln
  abschalten.
- **Scrollen, nach Zahlen und nicht nach Gefühl:** die Form einer Karte
  wird nur noch **einmal** gerechnet (statt in jedem Schritt), die
  **Hausarbeit** ist aus dem Zeichenweg heraus, und der
  Kategorie-Neubau (gemessen 1,6 bis 5 Sekunden!) wartet jetzt auf
  Ruhe.
- **Der ROM-Wächter:** neue ROMs fallen im laufenden Betrieb auf, ohne
  dass irgendetwas von selbst nachgelesen wird.
- **Die Vorführung (`--demo`) zeigt die echten Bildschirme**, vier
  Minuten lang — und unten rechts steht jetzt eine **Tastenlegende**.

**Was dabei über das Messen gelernt wurde**, weil es diese
Veröffentlichung geprägt hat: eine Zahl ohne Richtung kostet einen
Münzwurf (Build 270), ein Messpunkt, der heute nichts findet, ist nicht
umsonst (273), und ein Bench, der gegen ein beschäftigtes MiSTer läuft,
misst etwas anderes als einer, der die Maschine für sich hat (272). Drei
eigene Behauptungen über den neuen Kernel sind daran gestorben.


**Behoben: 1,6 Sekunden Stillstand mitten im Scrollen — der Neubau der Kategorien.**

- **Die Zeile aus Build 273 hat geliefert**, direkt vom Gerät:

  ```
  HAUSARBEIT: 1630 ms - ra_kategorien=1627, mount=3 (6 x ausgelassen, weil eine Taste gehalten wurde)
  ```

  **1627 von 1630 Millisekunden sind der Neubau der Kategorien** — nicht die Netzabfrage, nicht die Uhr, nicht die Laufwerkssuche. Der Neubau läuft über 31.000 Spiele in 25 Kategorien, und er lief **mitten im Zeichenweg**: genau dann, wenn jemand auf das nächste Bild wartet.
- **Warum er überhaupt läuft:** die RA-Daten kommen im Hintergrund an, und danach stimmen die Kategorien („RA-Erfolgsjäger") nicht mehr — also werden sie nachgebaut. Das ist richtig, nur der Zeitpunkt war falsch.
- **Jetzt verlangt er Ruhe:** erst wenn **eine Sekunde** nichts gedrückt wurde. Ob die Kategorien eine Sekunde später stimmen, merkt niemand; dass das Bild 1,6 Sekunden steht, merkt jeder. Dieselbe Linie wie beim Vorauslader seit Build 73 („sobald wieder bedient wird, lässt er seine Liste augenblicklich fallen").
- **Verloren geht nichts:** das Flag bleibt stehen, bis der Neubau wirklich gelaufen ist — garantiert beim nächsten ruhigen Moment. Und in einer Kategorie (Seite 1) wird weiterhin nicht neu gebaut, das war schon vorher so.

**Behoben: beim GEHALTENEN Tastendruck stockte das Scrollen — und es war nicht das Zeichnen.**

- **Gefragt:** „wenn ich schnell hintereinander hoch oder runter drücke, geht das Scrollen eigentlich. Wenn ich aber gedrückt halte, scrollt der ganz laggig und stockend. Warum ist das so?"
- **Die Antwort stand in zwei Zeilen deines Protokolls:**

  ```
  RUCKLER: 1646 ms busy (stream=1 haus=1572 zeichnen=71 rest=3)
  LATENZ-JE-AKTION: down/S0 133x Mittel 166 (max 2889)
  ```

  **1572 von 1646 Millisekunden in der „Hausarbeit"** — bei 71 ms Zeichnen. Im Mittel 166 ms je Schritt statt der gut 40, die ein Schritt kostet.
- **Und das erklärt auch, warum nur beim Halten:** die Hausarbeit (RA-Daten einarbeiten, Netzabfrage wiederholen, Uhr abgleichen, Kategorien neu bauen, spät eingehängte Laufwerke suchen) läuft **vor jedem Bild**. Drückst du einzeln, fällt sie in die Pause zwischen zwei Tastendrücken und niemand wartet auf sie. Hältst du die Taste, sitzt sie zwischen je zwei Schritten.
- **Jetzt fällt sie aus, solange eine Taste gehalten wird** — mit einer Obergrenze von **zwei Sekunden**, damit sie ausfällt und nicht verschwindet. Alle fünf Aufgaben prüfen ohnehin ihre eigene Uhr; ein paar hundert Millisekunden später ist bei keiner ein Problem.
- **Die Laufschrift des Musiktitels läuft weiter** — sie ist das einzige Sichtbare an der Hausarbeit, und ein Titel, der beim Scrollen stehenbleibt, wäre ein neuer Fehler anstelle des alten.
- **Und jeder der fünf Posten wird jetzt einzeln gemessen:** war eine Runde teurer als 80 ms, schreibt sie ihre Aufteilung ins Protokoll (`HAUSARBEIT: 1572 ms - mount=1500, uhr=60 …`). „haus=1572" sagte bisher nicht, **welche** der fünf — und das sind vier sehr verschiedene Verdächtige. **Diese Zeile brauche ich beim nächsten Mal**, dann wird die teure Aufgabe selbst billiger gemacht.


**`--bench` holt sich erst den Bildschirm — und sagt, gegen wen gemessen wurde.**

- **Gemeldet:** „wenn ich das Frontend beende und dann per PowerShell die Bench starte, bleibt das Bild im OSD-Menü. Beim alten Kernel habe ich den Bench immer mitlaufen sehen."
- **Der Grund stand seit Build 184/185 im eigenen Code:** ein einzelnes F9 *sitzt* auf Kernel 6.18 nicht. Was es sitzen lässt, sind die Nachfasser in der **Hauptschleife** — und die erreicht der Bench nie, weil er direkt nach dem Start läuft und danach beendet.
- **Und das ist kein Schönheitsfehler, sondern ein Messfehler.** Zeichnet MiSTer sein eigenes Menü, läuft es mit **90–100 % Last**; liegt unser Bild oben, schläft es bei **1–2 %**. Auf einem Gerät mit **zwei** Kernen ist das der Unterschied zwischen „die Maschine für sich" und „die Hälfte davon". Genau dieser Unterschied steckt möglicherweise in den 15 %, die zwischen den Berichten vom alten und vom neuen Kernel lagen — auf 5.15 saß das erste F9, auf 6.18 nicht.
- **Jetzt holt der Bench sich den Bildschirm zuerst** (mit derselben Funktion wie die Boot-Animation, kein zweiter Weg) — man sieht ihn also wieder mitlaufen — **und misst MiSTers Last**. Der Berichtskopf sagt danach ausdrücklich „MiSTer schläft (1 %)" oder „MiSTer BESCHÄFTIGT (98 %) — alle Zahlen unten sind dagegen gemessen und nicht mit einem ruhigen Lauf vergleichbar".
- Klappt das Holen nicht, läuft der Bench trotzdem: eine Messung, die wegen des Bildschirms gar nicht stattfindet, wäre schlimmer als eine unsichtbare. Bench-Nummer 10 → **11**.


**Schneller scrollen: die Form einer Karte wird nur noch einmal gerechnet.**

- **Die Messung aus Build 270 hat die Richtung vorgegeben**, und sie war eindeutig: von den 13,04 ms, die `karte_mit_schatten` in der Listenansicht kostet, liegen **5,83 ms im C-Füller und 7,21 ms davor in Python**. Die 7,2 ms sind die Zeilenschleifen über die Eckenzeilen — bei Radius 96 rund 300 Durchläufe je Karte, und zwar **zweimal** (Schatten und Karte) —, das Bündeln und der Bau des Tupels für C.
- **Diese Form hängt nicht an der Position.** Sie hängt an Breite, Höhe, Radius, Versatz und der ausgesparten Spanne — und das sind beim Scrollen immer dieselben. Gemerkt wird jetzt die gebündelte Streifenliste **relativ zur linken obveren Ecke**; der Aufrufer rechnet seine Position dazu (eine Listenkomprehension über rund 50 Tupel statt 300 Schleifendurchläufe).
- **Gezählt, was das spart:** zwanzig Karten kosten jetzt **zwei** Formaufbauten statt vierzig.
- **Bitgenau nachgewiesen, nicht überlegt** (`tools/test_form_cache.py`): 44 Formen × 3 Varianten, jede zweimal gezeichnet — einmal mit Cache, einmal ohne — und Byte für Byte verglichen, **mit und ohne C**. Darunter ausdrücklich alle vier Bildränder, halb aus dem Bild hängende Karten, Radius 0 und 1, und dieselbe Form an **verschiedenen** Stellen (der eigentliche Fallstrick: würde die Position mitgemerkt, zeichnete die zweite Karte an der Stelle der ersten).
- **Auf dem Entwicklungsrechner 1,30×** (0,279 → 0,215 ms je Karte). Dort ist der Python-Anteil klein; auf dem Gerät sind es 55 % der Zeit, deshalb sollte es dort deutlich mehr sein — und **genau das sagt der nächste `--bench`**: die Zeile „davor in Python" aus Build 270 ist die Zahl, die fallen muss.
- **Ein Schalter ist nicht nötig, aber vorhanden:** wer `self._formcache` auf `None` setzt, rechnet wie vorher — so vergleicht der Test beide Wege.


**Am Messwerkzeug: der größte unbenannte Posten bekommt eine Richtung.**

- **Nichts, was man beim Spielen merkt** — aber die Voraussetzung dafür, dass das nächste Mal etwas schneller wird, statt nur anders.
- **Die Lage:** `karte_mit_schatten` steht in der Listenansicht mit 12,15 ms (alter Kernel) bzw. 12,55 ms (neuer), das Kostenmodell erklärt davon **3,64 ms**. Rund **8,5 ms sind unbenannt, in jedem Scrollschritt, auf beiden Kerneln** — und das unverändert seit dem Bericht vom 04.10.
- **„Ungeklärt" sagt aber nicht, WO**, und die zwei Möglichkeiten führen zu **entgegengesetzten** Abhilfen: steckt die Zeit in der Vorbereitung in Python (die Zeilenschleife über die Eckenzeilen, das Bündeln, der Tupelbau), hilft nur weniger Vorbereiten; steckt sie im C-Aufruf bei einigen hundert Streifen von je einer Zeile, hilft Zusammenfassen. Eine Zahl, die beides offenlässt, kann man nicht benutzen.
- **`--bench` teilt sie jetzt auf:** Zeit **im C-Füller selbst**, Zahl der Rechtecke, **je Rechteck**, und „davor in Python" als **Differenz** zur gemessenen Gesamtzeit — keine zweite Messstelle, also auch kein zweiter Weg zum selben Wert.
- Gemessen wird an der Stelle, an der es entsteht: der C-Füller war für Zeilen und Punkte **ohnehin schon eingehakt**, er nimmt jetzt zusätzlich Zeit und Anzahl.
- **Ehrlich dazu:** der Haken kostet je C-Aufruf zwei Uhrabfragen. Bei drei Aufrufen je Schritt ist das nichts, bei dreihundert wäre es der Messwert — deshalb steht die Zahl der Aufrufe im Bericht direkt daneben. Bench-Nummer 9 → **10**.


**Schneller: ein Blättern in der Anleitung kostet keine Zehntelsekunde mehr.**

- **Gemeldet:** „L und R Taste funktioniert doch, aber alles sehr langsam unter dem neuen Kernel" — und dann der entscheidende Nachtrag: **„mit der Tastatur hab ich gerade getestet, da läuft es besser."**
- **Das ist die Messung, die es entscheidet.** Die Tastatur geht *direkt* an den Betrachter, das Pad über unseren Weg. Ist die Tastatur schnell und das Pad nicht, dann ist nicht der Betrachter langsam und nicht der Kernel — **dann sind wir es.**
- **Und es ist bezifferbar, gezählt statt geschätzt:** eine eingespeiste Taste wurde zweimal 0,05 s gehalten (nach dem Drücken und nach dem Loslassen), also **0,1 s je Blättern**, dazu bis zu 0,05 s Wartezeit, bis unser Blick aufs Pad überhaupt kam.
- **Die 0,05 s sind für F9 richtig und bleiben dort:** MiSTers Main muss die Taste in seiner *eigenen* Abfrage sehen — das war die Fehlersuche der Builds 146–152. Für eine Taste, die an ein Linux-Programm geht, braucht es das nicht; der Kernel liest das Ereignis sofort.
- **Jetzt: 4 ms je Richtung statt 50.** Gespart **92 ms je Seite**, dazu der Blick aufs Pad alle 20 ms statt alle 50. Geprüft wird das **durch Zählen**, nicht mit einer Stoppuhr — der Prüfstand friert die Uhr ein, und ein Zeittest an einer stehenden Uhr prüft das Gegenteil dessen, was er behauptet.
- **Was bleibt:** der Betrachter selbst rechnet eine eingescannte Seite auf 1920×1080, und das ist auf dem neuen Kernel gemessen 14–17 % teurer. Daran ändert das nichts.


**Berichtigt, dritter Anlauf — diesmal mit Messwerten vom Gerät: die Anleitung bekommt eine eigene Konsole, und das Pad eine eigene Hand.**

- **Gemeldet:** „läuft ein wenig besser … wenn ich dann durchscrolle durch die Anleitung reagiert nach ein paar Sekunden nicht mehr, wirkt wie eingefroren, abgestürzt … ich kann erst mit dem Joypad blättern wenn ich einmal auf der Tastatur die Leertaste gedrückt habe."
- **Die Messwerte widerlegen meine Ursache aus Build 267.** `free -m`: 492 MB gesamt, 272 benutzt, **208 verfügbar**. `dmesg`: letzter Eintrag bei Sekunde 174. Also **kein** OOM-Killer, **kein** Treiberereignis — es war kein Speichermangel. (`--cache_size=1` bleibt trotzdem drin: es steht so in der Hilfe des Programms und kostet nichts.)
- **Was wirklich dahintersteckt:** auf `/dev/tty1` sitzt ein Login-Prozess. Dass er dort sitzt, ist seit Build 150 belegt — „jedes eingespeiste F9 weckt den Login-Prozess". Build 266 hat ihn *unsichtbar* gemacht, aber nicht stumm: er **liest weiter von derselben Konsole wie der Betrachter**. Zwei Leser teilen sich die Tastendrücke; wer welchen bekommt, ist Zufall. Genau so sieht die Meldung aus — nach ein paar Sekunden (wenn der Gruß kommt) kommen die Tasten nicht mehr an, und das Bild steht, weil der Betrachter nicht abgestürzt ist, sondern wartet.
- **Jetzt bekommt die Anleitung eine eigene virtuelle Konsole** (`tty3`), auf der kein Login-Prozess sitzt — dieselbe Lösung, die jeder Fenster-Server benutzt. Hin vor dem eingespeisten F9, zurück in jedem Fall, und wenn irgendetwas davon nicht geht, läuft alles wie bisher auf `tty1`. Notausgang: `/media/fat/frontend/anleitung_tty1` anlegen.
- **Und das Pad gehört jetzt uns.** MiSTers eigene Dokumentation zum Betrachter zeigt, dass das Pad dort gar nicht gelesen wird: MiSTer übersetzt die Knöpfe in **Tasten** („btn1 - enter", „btn2 - escape", „L - pageup", „R - pagedn"). Wann MiSTer das anschaltet, haben wir nicht in der Hand — *das* ist die Leertaste in deiner Meldung. Also macht es das Frontend selbst: Pad gegriffen, Tasten eingespeist. **L/R oder links/rechts blättert, hoch/runter scrollt, A blättert vor, Tab zeigt das Inhaltsverzeichnis.** Die Tastatur bleibt frei und wirkt wie immer direkt.
- **Der wichtigste Teil ist der Ausstieg:** **B** (oder Esc) schickt Escape an den Betrachter — reagiert der nicht, beenden **wir** ihn nach drei Sekunden, ein zweiter Druck sofort. Niemand muss mehr das Gerät neu starten, um aus einer Anleitung herauszukommen.
- **Ehrlich dazu:** dass der Login-Prozess die Tasten wegnimmt, ist gut begründet, aber nicht gemessen. Der Ausstieg funktioniert unabhängig davon — und genau dafür ist er da.


**Berichtigt: beim Blättern blieb der Betrachter nach ein paar Seiten stehen — und das Frontend mit ihm.**

- **Gemeldet:** „wenn ich jetzt durch eine Anleitung blättere, hängt sich das Frontend nach ein paar Seiten auf, keine Eingabe reagiert mehr."
- **Das Protokoll war eindeutig:** letzte Zeile ist der Start des Betrachters, danach **nichts** — kein Rückgabewert, kein Fehler. Das Frontend war also nicht abgestürzt, es **wartete ohne Ende**: der Aufruf kommt erst zurück, wenn das Programm fertig ist.
- **„Nach ein paar Seiten" ist der entscheidende Hinweis.** Das Einzige, was mit jeder Seite *wächst*, ist der Seitenspeicher des Betrachters. Jfbviews eigene Hilfe sagt dazu: *„Cache at most N pages. If you have an older machine with limited RAM, or if you are loading huge documents … you might want to set this to a smaller number."* Ein DE10-Nano mit 1 GB und eingescannten Anleitungen auf 1920×1080 ist genau diese Maschine. Der Betrachter bekommt jetzt **`--cache_size=1`**.
- **Dazu ein Sicherheitsnetz, unabhängig von der Ursache:** das Frontend wartet höchstens **15 Minuten**, dann beendet es den Betrachter — erst freundlich, dann bestimmt — und baut die Seite neu auf. Für **Skripte** gilt die Grenze ausdrücklich nicht; die sollen zu Ende laufen dürfen.
- **Ehrlich dazu:** dass es *der Speicher* ist, ist noch nicht gemessen. Die Einstellung ist aber unabhängig davon richtig, und die Grenze ist es ohnehin.


**Berichtigt, zweiter Anlauf: der Login-Gruß kam MITTEN im Lesen.**

- **Gemeldet, mit Build 264 und 265 bereits drauf:** „nach ein paar Sekunden, wenn ich mir die Anleitung ansehe, kommt der Login-Prompt."
- **Damit war meine Behebung aus 264 nachweislich am falschen Ende.** Die räumt auf, *nachdem* der Betrachter beendet ist — hier erscheint der Gruß aber *während* des Lesens. Aufräumen konnte das nie treffen.
- **Was wirklich passiert:** das eingespeiste F9 weckt den Login-Prozess (bekannt seit Build 150). Der schreibt nach `/dev/tty1`, und die Textkonsole malt ihn in **denselben Bildspeicher**, in den der Betrachter sein PDF zeichnet. Wegwischen geht nicht — man würde das PDF mitwischen.
- **Jetzt schweigt die Konsole, solange gelesen wird:** sie wird in den **Grafikmodus** geschaltet, dieselbe Mechanik, die X11 seit jeher benutzt. Der Kernel malt dann gar keinen Text mehr in den Bildspeicher; der Gruß landet im Textpuffer und bleibt unsichtbar. Der Betrachter schreibt ohnehin direkt in den Bildspeicher und merkt davon nichts.
- **Nur für Bildprogramme, nicht für Skripte** — ein Skript *soll* seine Ausgabe zeigen, im Grafikmodus wäre der Bildschirm schwarz.
- **Zurück geht es in jedem Fall**, auch wenn der Betrachter abstürzt: eine Konsole, die im Grafikmodus hängenbleibt, wäre schlimmer als das Problem. Notausgang, falls es auf einem Gerät Ärger macht: `/media/fat/frontend/anleitung_textmodus` anlegen.


**Im OBS-Overlay: ein leerer Kasten verschwindet jetzt ganz — und zwei Schalter mehr.**

- **Dein Wunsch:** „wenn ich nix beim Overlay sehen will, soll auch kein Kasten mehr angezeigt werden."
- **Genau das.** Ist in der Karte nichts mehr zu sehen, verschwindet sie samt Rahmen, Schatten und Farbkante. Ein Kasten ohne Inhalt ist im Stream ein Fleck ohne Aussage.
- **Entschieden wird nach dem, was WIRKLICH sichtbar ist**, nicht danach, wie die Schalter stehen: ein Feld kann auch deshalb leer sein, weil es zu diesem Spiel keine Angabe gibt (kein Cover, kein Genre, keine Spielzeit). Nur so stimmt die Antwort auch bei halb gesetzten Schaltern.
- **Zwei neue Schalter:** die **Überschrift** lässt sich abschalten, und das **Jahr** hat jetzt einen eigenen — vorher hing es am Genre, wer nur das Jahr wollte, hatte Pech.
- **Die Anleitung meldet sich sofort.** „Anleitung wird geöffnet …" steht auf dem Schirm, bevor der Betrachter lädt. Schneller geht es nicht — nach dem eingespeisten F9 wartet das Frontend bewusst 0,4 Sekunden, und danach muss der Betrachter erst das PDF aufschlagen. Was fehlte, war keine Geschwindigkeit, sondern eine Rückmeldung.


**Berichtigt: nach dem Lesen einer Anleitung blieb der Login-Gruß stehen.**

- **Gemeldet:** „wenn ich dann eine Anleitung öffne, bleib ich ab und zu im Login-Prompt hängen" — geholfen hat **F10**, also ein voller Neuaufbau.
- **Das Log hat den Fall entschieden, und zwar gegen zwei naheliegende Vermutungen:** der Betrachter endete sauber (Rücksprungwert 0), das Frontend kehrte zurück, **zeichnete** (`draw_page_items: 59 ms`) und nahm die nächsten Tastendrücke an. Es war weder abgestürzt noch blockiert — der Gruß stand nur im Bild und blieb dort.
- **Warum das vorhandene Nachfassen ihn nicht fand:** es vergleicht die **obersten 40 Bildzeilen**. Nach einem Konsolenprogramm steht der Cursor aber nicht mehr oben links; der Gruß landet irgendwo in der Mitte — und dort sieht niemand hin. Diese enge Prüfung ist seit Build 157 Absicht, sonst käme das Flackern aus Build 151 zurück.
- **Jetzt wird nach einem Konsolenprogramm ohne Nachsehen gewischt.** Die Abwägung ist dort eine andere: wir *wissen*, dass gerade ein fremdes Programm auf der Konsole war. Nachsehen hieße, eine sichere Antwort durch eine unvollständige Messung zu ersetzen. Der Preis ist ein einziger Neuaufbau nach dem Lesen — den sieht niemand als Flackern.
- **Und etwas später als sonst** (2,5 statt 1,2 Sekunden): ein Skript endet in einer Shell, die weiterläuft; ein Betrachter gibt die Konsole zurück, und *erst danach* meldet sich der Login-Prozess.
- **Für alle anderen Fälle bleibt die alte Prüfung unverändert** — beim F9 beim Start und beim F9 des Nutzers steht ja gar nicht fest, ob jemand geschrieben hat.


**Die Anleitung zum Spiel — direkt aus der Liste.**

- **Dein Wunsch:** „wenn man im Frontend durch die Spiele scrollt und per Tastendruck sich die Anleitung dazu ansehen könnte."
- **Jetzt im Kontextmenü** (X am Pad): ganz oben *Anleitung anzeigen* — aber **nur, wenn es für dieses Spiel wirklich eine gibt** und der Betrachter installiert ist. Ein Punkt, der bei neun von zehn Spielen nichts tut, wäre schlimmer als keiner.
- **Wir bringen keinen eigenen PDF-Betrachter mit.** Angezeigt wird mit dem Programm, das MiSTers eigene Help-Funktion benutzt (`/media/fat/linux/pdfviewer`, ein jfbview; für Text und Markdown `glow`). Beide zeichnen in denselben Linux-Framebuffer wie wir, beide kommen mit `update_all`.
- **Vor dem Bauen auf dem Gerät geprüft**, und das hat drei Irrtümer verhindert: dass der Betrachter da ist, dass er mit dem Kernel zurechtkommt — und dass die Anleitungen **in einem Unterordner** liegen (`/media/fat/docs/SMS/SMS Manuals/…`) statt direkt im Core-Ordner. Flach nachgesehen hätte das Frontend bei jedem Spiel „keine Anleitung" gesagt.
- **Der Artwork-Ordner wird beim Suchen ausgelassen** — dort liegen tausende Bilder und keine Anleitung. Gesucht wird einmal je System, danach gemerkt; nach einem Neueinlesen wieder.
- **Der Name muss nicht genau stimmen:** „Ace of Aces.pdf" wird auch zu „Ace of Aces (Europe).sms" gefunden, mit demselben unscharfen Vergleich wie bei den Covern.
- **In `/media/fat/docs` wird nichts geschrieben** — der Ordner gehört uns nicht.
- **Über das laufende Spiel geht es nicht.** Während ein Core läuft, kommt das Bild vom FPGA, und unser Framebuffer ist gar nicht zu sehen; dafür bleibt F12 → Help. Dass das Bild beim Probelauf nach einer Sekunde verschwand, war unser eigenes Frontend — genau dagegen gibt der neue Weg den Bildschirm sauber ab und holt ihn zurück.


**Die Vorführung zeigt jetzt die echten Bildschirme — vier Minuten.**

- **Dein Wunsch:** „einmal durch das Frontend scrollen, Ansichten zeigen und alle Features einmal zeigen — nicht nur per Text einblenden."
- **Genau das war der Mangel.** Zufalls-Zock, Trophäenraum, Meilensteine, Top 10, Jahresrückblick, Tagebuch, Hilfe, CRT-Testbild, Kontextmenü und die Suche kamen bisher nur als **Wort auf einer Titelkarte** vor. Jetzt laufen sie wirklich: zehn Stationen mehr, insgesamt 23 in vier Minuten.
- **Das Hindernis war, dass diese Bildschirme Warteschleifen sind** — sie zeichnen und warten auf einen Menschen. Statt zwölf erprobte Bildschirme aufzuschneiden, legt die Vorführung eine **Hand ans Pad**: ein Eingabe-Objekt, das die Tasten liefert, die ein Vorführender drücken würde. **An den Bildschirmen ändert sich keine Zeile** — sie wissen nicht einmal, dass sie vorgeführt werden.
- **Jede Taste bricht weiter ab.** Die echte Eingabe wird die ganze Zeit mitgelesen; diese Zusage darf nicht ausgerechnet dort aufhören, wo eine Hand am Pad liegt.
- **Die Suche tippt sich selbst**, Buchstabe für Buchstabe, mit dem Buchstabenwähler.
- **Nicht dabei, mit Absicht:** die RA-Erfolgsvitrine. Sie holt ihre Daten bei jedem Aufruf live von retroachievements.org — in einer Vorführung wäre das im besten Fall Warten und im schlechtesten ein leerer Bildschirm. RetroAchievements kommt stattdessen dort vor, wo die Daten schon auf der Karte liegen: Trophäenraum und Meilensteine.


**Nachgereicht: Cover auch aus „Zuletzt gespielt", „Weiterspielen", Zufalls-Zock, RA-Erfolgsjäger und Sammlungen.**

- **Der gemeldete Fall:** „aus den Kategorien geht es jetzt super, wenn ich die Spiele aber aus Zuletzt gespielt, Weiterspielen, Zufalls-Zock, RA-Erfolgsjäger, Sammlungen starte, werden keine Covers mit angezeigt."
- **Zweite Ursache, nicht dieselbe.** Build 260 war die Cover-*Suche* (der Server fand die Datei nicht). Hier geht es darum, dass dem Server gar nicht gesagt wurde, in **welchem System** er suchen soll: diese fünf Kategorien mischen Systeme und haben selbst keinen Systemschlüssel — und genau den hat das Overlay gemeldet, also einen leeren.
- **Jetzt kommt der Schlüssel vom Eintrag**, der ihn ohnehin mitträgt. Benutzt wird dafür `_item_syskey()`, also **dieselbe** Funktion, mit der auch der Zeichenweg im Frontend das Cover eines gemischten Eintrags findet — keine zweite Regel, dieselbe Lehre wie in Build 260.
- **Mit zurück kommen Genre, Jahr und der RA-Fortschritt**, die dort aus demselben Grund gefehlt haben.
- **Gegengeprüft:** der neue Test ist gegen die ausgelieferte v4.8 rot und meldet dort genau das leere Feld.


**Berichtigt: die Cover im OBS-Overlay waren weg, wenn sie nicht `.art` heißen.**

- **Der gemeldete Fall:** „das Cover wird nicht angezeigt, egal welche ROM ich starte" — Raster da, Rahmen da, Bild leer. Deine eigene Vermutung war die richtige: *„oder liegt es daran, dass wir die Covers alle von .art weg in C-Modul als PNG und JPG geändert haben?"*
- **Genau daran lag es.** Der Stream-Server hatte eine **zweite, nachgebaute Cover-Suche**, und die kannte nur `.art`. Das Frontend liest längst auch JPEG und PNG (dazu `gamelist.xml` und die fremde Datenbank). Wer umgestellt hatte, bekam `no art` — kein großes Cover und, seit Build 259, ein leerer Rahmen an der Erfolgswand. **Der Fehler ist älter als Build 259; die Wand hat ihn nur sichtbar gemacht.**
- **Jetzt fragt der Server dieselbe Stelle wie das Frontend.** Eine zweite Suche gibt es nicht mehr — sie ist ja genau deshalb auseinandergegangen.
- **JPEG und PNG gehen unverändert raus.** Der Browser kann beides selbst; sie zu entpacken und als PNG neu zu verpacken wäre Arbeit für nichts, auf dem DE10-Nano spürbare. Nur unser `.art` wird gewandelt.
- **Gegengeprüft, und das ist der Teil, der die Probe wertvoll macht:** derselbe Test läuft gegen die ausgelieferte v4.8 und ist dort rot — JPEG und PNG kommen als 404 zurück, `.art` als Bild. Genau dein Fehlerbild.


**Mehrteilige Spiele stehen als ein Eintrag in der Liste.**

- „Final Fantasy VII (Disc 1)", „(Disc 2)", „(Disc 3)" sind jetzt **eine Zeile: „Final Fantasy VII"**. Beim Starten fragt das Frontend **„Welche Disc?"** — dieselbe Auswahl wie bei der Core-Frage, und sie kommt davor.
- **Zusammengefasst wird nur, was zusammengehört:** mindestens zwei Teile, derselbe Ordner, derselbe Restname. „Spiel (USA) (Disc 1)" und „Spiel (Europe) (Disc 1)" bleiben zwei Einträge — das sind zwei Fassungen, keine zwei Discs. Und ein alleinstehendes „Spiel (Disc 1)" behält seinen Namen, denn die Beschriftung entscheidet, welches Cover gefunden wird.
- **Die Reihenfolge stimmt auch jenseits von neun:** Disc 2 steht vor Disc 10.
- **Keine `.m3u`-Playlisten — weil MiSTer sie nicht unterstützt.** Eine MGL verweist immer auf genau eine Datei; im MiSTer-Forum nennt ein Core-Entwickler eine m3u-Umsetzung selbst „fairly awkward given how things work now". Zusammenfassen und beim Start fragen ist deshalb nicht der zweitbeste Weg, sondern der einzige.
- **Ein Nebeneffekt, der ein Gewinn ist:** ein Ordner, in dem nur die Discs *eines* Spiels liegen (bei PSX die Regel), enthält nach dem Bündeln ein Spiel — und **löst sich jetzt mit auf**. Statt eines Ordners, in den man erst hineingehen muss, steht das Spiel direkt in der Liste, mit Cover. Genau der Fall, aus dem Build 156 entstanden ist. Ordner mit zwei *verschiedenen* Spielen bleiben Ordner.
- **Mitten im Spiel wechselt weiterhin der Core** über MiSTers eigenes OSD; daran kann ein Frontend nichts ändern.
- Abschaltbar unter *Wartung → Mehrteilige Spiele bündeln* (Vorgabe an). Die Einstellung steckt im Fingerabdruck der Spieleliste, wirkt also beim nächsten Einlesen.

**Im OBS-Overlay: das Cover des laufenden Spiels neben der Erfolgswand.**

- Im Backend neu: **Wand-Cover** mit der Auswahl *aus / oben / unten / links / rechts*. Das Bild ist dasselbe, das die Spieleliste zeigt, und sitzt in der gewählten Richtung an der Kachelwand.
- **Es blinkt nicht.** Die Erfolgsabfrage läuft alle 25 Sekunden und zeichnet die Wand jedes Mal neu — das Bild wird aber nur dann neu geladen, wenn sich die **Adresse** geändert hat, also beim Spielwechsel.
- Gespeichert wird es wie alle Overlay-Einstellungen in `stream_config.json`, bleibt also über einen Neustart hinweg stehen.


**Der ROM-Wächter: neue ROMs fallen jetzt im laufenden Betrieb auf.**

- **Das Problem:** du legst per WinSCP oder MiSTer Companion ein ROM dazu — und das Frontend merkt nichts davon, bis du die ganze Spieleliste neu einliest.
- **Jetzt sagt es Bescheid.** Im Ruhemoment sieht es alle 20 Sekunden nach; hat sich etwas geändert, steht im Systemmenü „Nur das Geänderte nachlesen (SNES)“ — genau der Punkt, den der Speicher-Wächter schon benutzt. **Einen zweiten Weg zum Nachlesen gibt es bewusst nicht.**
- **Es liest nichts von selbst nach.** Bei einer großen Sammlung dauert das Minuten, mitten im Scrollen wäre es ein sichtbarer Hänger — und es ist deine Entscheidung.
- **Was es kostet, ist gezählt und nicht geschätzt:** *ein* `getmtime()` je System, bei 34 Systemen also 34 Zugriffe, alle 20 Sekunden und nur im Leerlauf. Der Test hält diese Obergrenze fest — und zwar gegen einen Fehler, den dieses Projekt schon gemacht hat: v1.32 hat denselben Fingerabdruck **rekursiv** gebaut und musste zurückgerollt werden, weil jeder *Start* dadurch minutenlang dauerte.
- **Deshalb sieht er nur die oberste Ebene** — plus den Ordner, den du gerade ansiehst. Der kostet genau einen Zugriff mehr und ist die Stelle, an der du eine Änderung auch wirklich erwartest. Ein ROM, das in einem Unterordner landet, den du gerade nicht offen hast, fällt erst beim Öffnen auf.
- Abschaltbar unter *Wartung → ROM-Wächter*.

**Die Tastenlegende unten rechts.**

- Neben Netzwerksymbol und Uhr steht jetzt **„A:Öffnen  B:Zurück  X:Menü  Y:Musik"**. Abschaltbar im Systemmenü, Vorgabe an.
- **Nur auf HDMI** — auf einer Röhre ist die Zeile 320 Punkte breit, davon gehen Uhr und Symbol ab. Geprüft wird dabei nicht die Betriebsart, sondern der **tatsächlich freie Platz**: eine feste HDMI-Abfrage wäre bei halber Menü-Auflösung schon wieder falsch.
- **Sie weicht jeder Meldung.** Steht unten eine Statusmeldung, verschwindet die Legende und kommt danach von allein zurück — zwei Texte übereinander sind zwei unlesbare Texte.
- **Und sie steht nicht in der Spieleliste**, obwohl sie dort nützlich wäre: diese Zeile trägt dort schon die Songtitel-Laufschrift *und* die Statusmeldungen, und die beiden sind sich bereits einmal in die Quere gekommen (die Laufschrift überschrieb eine Erfolgsmeldung bis zu zwölfmal je Sekunde). Ein dritter Schreiber auf derselben Zeile wäre derselbe Fehler noch einmal.

**Ein Knopf, der zeigt, was gerade geht — und vier Kleinigkeiten an der
Liste.**

- **Das Kontextmenü**: **F1** auf der Tastatur, **X** am Pad. Favorit,
  durchgespielt, ausblenden, suchen, filtern, zu Buchstabe springen,
  Ansicht wechseln, Zufallsspiel, zufälliger Favorit. **Nichts davon ist
  neu** — es war nur über F6, F7, F8, F10, F11, Tab und vier
  Select-Kombinationen verteilt. Wer ein Pad in der Hand hat und keine
  Anleitung gelesen hat, fand davon fast nichts.
- **Warum gerade diese zwei Tasten:** beide tun im *Spiel* längst
  dasselbe — zurück ins Frontend —, und *im* Frontend waren beide ohne
  Funktion. Die Regel passt damit in einen Satz: **im Spiel zurück ins
  Frontend, im Frontend das Menü.** An deinem Rückweg aus einem
  laufenden Spiel ändert sich nichts; das prüft der Test ausdrücklich.
- **Der Inhalt richtet sich nach dem, was markiert ist.** Bei einem
  Ordner steht kein „Als Favorit merken", auf der Hauptseite kein
  Filter, und ohne Favoriten kein „Zufälliger Favorit". Ein Menü, das
  die Hälfte seiner Zeilen nur zum Ausgrauen zeigt, ist eine
  Enttäuschung pro Zeile.
- **Einträge ausblenden**: einzelne Spiele, ganze Ordner, auf der
  Hauptseite auch eine Kategorie. **Auf der Karte wird nichts
  angefasst** — es entsteht eine Datei, und eine Übersicht im
  Systemmenü holt alles zurück. Für Kategorien schreibt es in *dieselbe*
  Einstellung wie „Hauptseite einrichten", nicht in eine zweite.
- **Scrollgeschwindigkeit als Zahl** (0,5x bis 2x). Der Wert ist ein
  **Faktor** auf das, was gemessen wird, keine feste Schrittzahl:
  langsamer geht immer, **schneller nur bis zu dem, was dein Gerät
  wirklich zeichnen kann**. Das ist kein Vorbehalt, sondern die Lehre
  aus Build 93 — fordert man mehr Wiederholungen an, als das Bild
  hergibt, wird die Liste nicht schneller, der Überschuss staut sich
  und sie läuft nach dem Loslassen weiter.
- **Ordner vor oder hinter den Spielen**, **Favoriten zuerst**, und die
  **Spielzahl am Ordner** („Hacks [412]", durch alle Unterordner
  gezählt). Die Zahl steht nur in der Listenansicht — im Raster steht
  ohnehin nur *ein* Name unter dem Bild.
- Die Ideen für diese Runde kommen aus einem Blick auf **Degauss**. Der
  Code nicht: das Projekt steht unter einer unfreien Lizenz, und
  abgeschrieben wird hier nichts.

Und eine Lehre, die inzwischen zum sechsten Mal dieselbe ist: **drei
Prüfungen in diesem Build fanden im Kommentar, was sie im Code suchten.**
Eine zählte einen frischen Kommentar als vierte Core-Auflösung mit, eine
stolperte über die Begründung, warum dort *kein* Spiel gestartet wird,
und eine hing an einer Schreibweise statt an der Zusage. Dafür gibt es
seit Build 211 `nur_code()` — der Hinweis steht jetzt auch dort.

---

## v4.8 — die Hauptseite nach deiner Ordnung, RetroAchievements im Stream, und viel gemessene Geschwindigkeit

Der längste Abstand zwischen zwei Veröffentlichungen in diesem Projekt —
über siebzig Einträge stehen darunter. Was man davon merkt, in sechs
Zeilen:

- **Die Hauptseite gehört dir.** Reihenfolge und Sichtbarkeit der
  Kategorien bestimmst du selbst, Filter dürfen einen **eigenen Namen**
  tragen, und „System" bleibt immer, zuletzt.
- **Scrollen ist spürbar flüssiger**, und zwar nicht geschätzt: ein
  Fünftel der Bytes auf den Schirm, Flächen, Rahmen, Text und Cover nach
  C verlagert, der Spitzenverbrauch beim Neueinlesen von 55 auf 24 MB.
  Jede Zahl auf dem Gerät nachgemessen.
- **Das Stream-Overlay ist erwachsen geworden:** die
  **Erfolgs-Einblendung** ist ein Moment statt einer Benachrichtigung
  (Warteschlange, zählende Punkte, freie Ecke), und daneben steht die
  **Erfolgs-Wand** — alle Erfolge des laufenden Spiels als Raster, und
  die frisch freigeschaltete Kachel blitzt auf.
- **MiSTer wird mitbenutzt statt nachgebaut:** seine eigenen Favoriten,
  seine `.pf`-Schriften, seine Lochmasken, `update_all` aus dem Menü,
  der Core-Bericht „was ist neu", NFC-Tags über Zaparoo.
- **Sichtbare Politur:** eigene Hintergrundbilder, Hochkant (TATE),
  Theme-Editor, die Ziehung mit Ton, `--demo` als Vorführung und
  `--show` als Bericht auf dem Fernseher.
- **Und der Bildwächter** holt das Bild zurück, wenn MiSTer unter Kernel
  6.18 den Bildspeicher neu einrichtet.

Zwei Zeilen Selbstkritik, weil sie dazugehören: mein eigenes
**Messwerkzeug** hat in dieser Reihe zweimal gelogen (Build 193 und
wieder 251) und mich dabei an die falsche Stelle geschickt; eine
Scroll-Diagnose hat vier Vermutungen gekostet, bis die Daten zeigten,
dass es von Anfang an das Cover war. Und mehrere dieser Builds haben
Fehler behoben, die ich zuvor selbst eingebaut hatte — fast immer, weil
ich auf dem Entwicklungsrechner gemessen habe statt auf dem MiSTer.
Beides steht unten ausführlich: ein Werkzeug, das plausibel aussieht und
nicht stimmt, ist schlimmer als keines.

**MiSTers eigene Favoriten, `update_all` aus dem Menü, und ein Blick auf
den Speicher.**

- **MiSTer-Favoriten**: was du im MiSTer-OSD als Favorit markiert hast,
  steht jetzt **mit in deiner Favoriten-Kategorie** — eine Liste, zwei
  Quellen. Deine eigenen zuerst, MiSTers dahinter, Doppelte nur einmal. Die
  Einträge verhalten sich wie jedes andere Spiel: Boxart, Beschreibung,
  Spielzeit, RetroAchievements, alles greift. In deine Favoritendatei wird
  dabei **nichts** geschrieben: entfernst du einen Favoriten im MiSTer-OSD,
  ist er auch hier weg.
- **`update_all` starten**: ein Menüpunkt neben der Core-Wahl, mit dem
  letzten Lauf in der Beschriftung („vor 23 Tagen"). Gestartet wird das
  vorhandene Skript — nachgebaut wird nichts. Eine Netzabfrage „gibt es
  Updates?" gibt es bewusst *nicht*: dafür müsste das Frontend die
  Datenbanken des MiSTer-Downloaders nachbauen, und das wäre eine zweite
  Quelle der Wahrheit für die wichtigsten Dateien auf der Karte.
- **Speicher-Wächter**: steckst du im Betrieb einen USB-Stick ein, sagt das
  Frontend Bescheid. Es liest **nicht** von selbst neu ein — das dauert bei
  30.000 Spielen Minuten und bleibt deine Entscheidung.

Zwei Dinge, die ich beim Hinsehen an mir selbst korrigieren musste: die
Core-Verwaltung aus Build 174 ist entgegen meiner ersten Behauptung
vollständig angeschlossen, und der **Core Browser existiert längst** —
Systemmenü → *Cores*, dort wählst du je System die Core-Fassung, mit
links/rechts, inklusive Warnung, wenn die gewählte Datei von `update_all`
gelöscht wurde. Beides habe ich vor dem Bauen geprüft, und genau deshalb
steht hier kein doppelt gebautes Feature.

**Schnelles Scrollen wirkt wieder — und eine Zahl, die vorher fehlte.**

- **Kachelansicht**: „Schnelles Scrollen" hatte seit den großen Kacheln
  (v4.7) im Raster keine Wirkung mehr. Grund war eine einzelne Grenze: bis
  zu einem Viertel der Bildhöhe durfte eine Kopie das Warten auf den
  Bildwechsel auslassen — ein Band mit den großen Kacheln ist aber ein
  gutes Drittel hoch. Die Grenze liegt jetzt bei 40 %, gemessen über alle
  acht Auflösungen; der volle Seitenaufbau (84 %) wartet weiterhin, dort
  entsteht der sichtbare Bildriss. Wer den Schalter aus hat, merkt nichts:
  ohne ihn wird nach wie vor überall gewartet.
  Die **Galerie** kopiert bei jedem Schritt das ganze Bild und wartet
  deshalb weiter — das ist eine eigene Baustelle, keine Zahl.
- **Ruckler-Zeile**: `flip=` war zweierlei in einer Zahl, Kopieren *und*
  Warten. Jetzt steht „davon vsync=" daneben. Das hat mich zweimal an die
  falsche Stelle geschickt; künftig steht es in der Zeile.
- **Bench**: neuer Abschnitt H, die Übertragungs-Matrix — was eine Kopie in
  den Bildspeicher je Größe und je Aufruf kostet, und was daraus für das
  Zusammenfassen benachbarter Bänder folgt. Auf einem PC sagt er
  ausdrücklich „nicht messbar", statt eine Zahl zu erfinden.

**Scrollen: ein Fünftel der Bytes auf den Schirm.**

- **Rechtecke statt Bänder.** Bisher ging jede Teilkopie über die *volle
  Breite*, auch wenn sich nur zwei Kacheln geändert hatten — `flip_rows()`
  kennt keine Spalten. Gemessen auf 1080p je Scrollschritt:

  | | vorher | jetzt |
  |---|---|---|
  | Kachelansicht links/rechts | 3,74 MB | **1,19 MB** |
  | Kachelansicht hoch/runter | 6,50 MB | **1,19 MB** |
  | Galerie | 7,91 MB (Vollbild!) | **3,71 MB** |

  Die **Galerie** kopierte seit v4.2 bei *jedem* Schritt den ganzen Schirm,
  obwohl sie längst nur Cover, Text und zwei Leistenkacheln neu zeichnet.
  Das ist der Grund, warum „schnelles Scrollen" dort nie etwas gebracht hat.
  Sie wartet auch jetzt noch auf den Bildwechsel — 3,71 MB sind 47 % des
  Bildes, und ein Riss quer durch Cover und Text wäre sichtbar. Die
  Kachelansicht darf mit 15 % auslassen.
- Gerechnet wird in C (dieselbe Funktion, die seit v4.6 den Hintergrund
  wiederherstellt); ohne `libdragend` läuft ein Python-Weg, der bitgenau
  dasselbe schreibt. Sollten kurze Zeilen auf deiner Karte je Byte zu teuer
  sein, genügt ein `touch /media/fat/frontend/rechteck_flip_aus` — kein
  Update. Die Zahl dazu liefert der neue **Bench-Abschnitt I**.
  *Nachgemessen auf dem DE10-Nano: kurze Zeilen kosten in C nur das
  1,2-fache, ein Scrollschritt 3,46 statt 18,55 ms — Faktor 5,4.*

**Freiräumen in C — die vergessene Hälfte von v4.6.**

- Vor jedem Zeichnen wird der Hintergrund freigeräumt, Zeile für Zeile. Für
  die Boxart-Spalte lief das seit v4.6 in C, für **alles andere** weiter in
  Python — und ausgerechnet das fällt bei jedem Scrollschritt an: 815
  Bildzeilen in der Kachelansicht, 1541 in der Galerie. Jetzt laufen beide
  über dieselbe C-Funktion. Auf dem Gerät kostet eine kurze Zeile in Python
  2,6-mal so viel wie in C (gemessen, Bench-Abschnitt I), und das
  Freiräumen ist knapp ein Drittel eines Schritts.
- **Bench-Abschnitt J** ist neu und sagt, woraus ein Schritt *besteht*:
  restore, blit, flip und Rest, je Schritt, mit Aufrufen und Zeilen. Bisher
  stand im Bench nur, was ein Schritt kostet — nicht, wohin die Zeit geht.
- **Korrektur an Abschnitt E**: er verglich das Scroll-Blitting im Hauptmenü
  gegen den *vollen* Seitenaufbau (83 ms). Beim Scrollen läuft aber der
  schnelle Pfad, und der stand im selben Bericht mit 60 ms. Die Ersparnis
  war um 23 ms zu groß angegeben. E misst den schnellen Pfad jetzt selbst.

**Die Galerie wartet nicht mehr auf den Bildwechsel.**

- Die Textspalte rechts wurde bei jedem Schritt auf ihrer **ganzen Höhe**
  freigeräumt — 1268×495 Punkte, also 2,39 der 3,71 MB eines Schritts. Platz
  gemacht wurde damit für die Beschreibung, die beim Scrollen seit v4.6
  absichtlich *gar nicht gezeichnet* wird. Jetzt wird nur so hoch geräumt,
  wie beim letzten Schritt wirklich Text stand: **1,74 statt 3,71 MB**.
- Damit liegt ein Galerieschritt bei 22 % des Bildes statt 47 % — unter der
  Grenze, ab der auf den Bildwechsel gewartet wird. Mit „schnelles Scrollen"
  an spart das auf dem Gerät weitere **12–16 ms je Schritt**. Die Grenze
  selbst ist unverändert: ein Riss quer durch Cover und Text wäre sichtbar,
  also wurde die Fläche kleiner gemacht und nicht die Regel weicher.
- **Zwei Defekte im Bench behoben**, beide in Abschnitten, die ich selbst
  gebaut habe: Abschnitt E starb mit `IndexError` (er zeichnete die Seite,
  die der vorige Abschnitt zufällig eingestellt hatte) und das Ergebnis war
  weg; Abschnitt J maß auf der Spieleliste dreimal dasselbe, weil er die
  Kategorie nicht wählte. Und J teilt den „Rest" jetzt auf: Text, Karten,
  Beschreibung, Hausarbeit.

**Auch die Listenansicht kopiert nur noch, was sich geändert hat.**

- Ein Navigationsschritt in der Liste ändert zwei Textzeilen links und die
  Boxart-Spalte rechts. Weil eine Teilkopie bisher nur *Zeilen* kannte,
  umfasste sie alles dazwischen — auf 1080p **86 % des Bildes für zwei
  Zeilen und eine Spalte**. Jetzt gehen beide Bereiche als Rechtecke auf den
  Schirm:

  | | vorher | jetzt |
  |---|---|---|
  | Spieleliste, ein Schritt | 6,83 MB | **3,12 MB** |
  | Hauptseite, ein Schritt | 5,89 MB | **1,30 MB** |

- Verwendet werden die Rechtecke nur, wenn sie **jede Zeile** des bisherigen
  Streifens abdecken — sonst bleibt es beim alten Weg. Diese Prüfung hat beim
  Bauen zweimal angeschlagen und jeweils einen stehengebliebenen Rest
  verhindert, bevor er entstehen konnte.
- **Abschnitt J des Benchs misst jetzt den echten Schritt.** Bisher rief er
  `draw()`, und das ist für die Liste der *volle* Neuaufbau — ihr leichter
  Pfad wird von dort nie gerufen. Im Bericht stand deshalb 132 ms für einen
  Schritt, den es so nicht gibt. Abschnitt B behält seine Zahlenreihe
  (vergleichbar seit v4.2) und sagt jetzt dazu, dass es der volle Aufbau ist.

**Flächen füllen in C — und eine Falle beim Teil-Update entschärft.**

- Auf dem Gerät war „karten" der größte benannte Posten eines Scrollschritts:
  **47 ms** in der Spieleliste, 35 in der Galerie, 28 auf der Hauptseite — das
  sind gefüllte und abgerundete Rechtecke samt Schatten, alles Schleifen über
  Bildzeilen. Die dicken Flächen füllt jetzt `libdragend` (Version 5).
- **Erst ab 256 Zeilen**, und das ist gemessen: der Sprung nach C kostet
  selbst etwas, und bei kleinen Flächen ist er teurer als die gesparten
  Zuweisungen (700×900 wird 2× schneller, 60×40 dagegen dreimal langsamer).
  Die großen Karten liegen alle darüber, die vielen kleinen Rahmen darunter.
  Der neue Bench-Abschnitt I/3 zeigt beides nebeneinander.
- **Eine alte `libdragend.so` bremst jetzt nicht mehr alles aus.** Bisher
  wurde jede Fassung verworfen, deren Nummer nicht genau passte — wer nur
  `frontend.py` aktualisierte, hatte damit *überhaupt kein* C mehr, auch nicht
  beim Verkleinern (Faktor 124 auf dem Gerät). Jetzt gilt eine Spanne: eine
  4er-Fassung wird weiter voll genutzt, nur die neue Funktion fehlt dann.
- Notausgang, falls es auf deiner Karte nicht lohnt:
  `touch /media/fat/frontend/flaechen_c_aus` — wirkt nach einem Neustart.
- **Bench-Korrekturen**: Abschnitt J pendelt jetzt im sichtbaren Fenster,
  sonst lief die Hälfte der Schritte als voller Aufbau und der Mittelwert war
  keine von beiden Zahlen. Und Abschnitt E vergleicht endlich Gleiches mit
  Gleichem: der leichte Pfad *ohne* Flip gegen das Blitten *ohne* Flip. Sein
  „Faktor 2,9" aus dem letzten Bericht war dadurch zustande gekommen, dass
  auf der einen Seite ein Vollbild-Flip und die Hausarbeit mitgezählt wurden.

**Die Rahmen — der Posten, den die Flächenschwelle übersehen hat.**

- Ein Mitschnitt *eines* Scrollschritts zeigte, welche Flächen nach Build 219
  noch in Python liefen, und es waren fast nur **Rahmen**: die Markierung um
  die Kachel, der Platzhalter „kein Artwork". Ein solcher Balken ist
  3 Punkte breit und 771 hoch — winzige Fläche, und trotzdem 771 Zuweisungen.
  Genau das hatte eine Schwelle in *Flächen* übersehen, so wie die vorige in
  *Zeilen* die breiten flachen Flächen übersehen hatte.
- Jetzt **zwei Schwellen mit ODER**: viele Zeilen lohnen, viel Fläche lohnt,
  wenig von beidem bleibt in Python. Und ein Rahmen geht als **ein** Aufruf
  weg statt als vier. Gemessen: 3×771 ist 14× schneller, ein Kachelrahmen
  14×, der Platzhalterrahmen 22×.
- Gezählt statt geschätzt — Python-Zeilen je Scrollschritt auf 1080p:

  | | vorher | jetzt |
  |---|---|---|
  | Spieleliste | 1557 | **9** |
  | Kachelansicht | 740 | **0** |
  | Galerie | 1415 | **9** |

  Auf dem Gerät kostet eine solche Zeile rund 0,009 ms; die Rechnung sagt
  also gut 13 ms je Schritt in der Liste und 12 in der Galerie. Was davon
  ankommt, sagt der Bench — nicht ich.
- **Die Eckenrundung besteht aus zwei Stufen, nicht aus zweihundert Zeilen.**
  Beim Nachmessen fiel auf, dass die Einzugstabelle einer Rundung nur zwei
  verschiedene Werte hat: die 192 Eckenzeilen der Boxart-Karte sind in
  Wahrheit vier Rechtecke. Senkrecht aneinandergrenzende Zeilen gleicher
  Breite werden jetzt zusammengefasst, bevor sie nach C gehen — das Aufbauen
  der Liste war danach teurer als das Zeichnen selbst.
- Ein leichter Scrollschritt auf dem Entwicklungsrechner: **Liste 1,4–1,9×,
  Galerie 1,2–1,5×** schneller; die Kachelansicht liegt hier im Rauschen,
  hat aber als einzige gar keine Python-Zeile mehr übrig.

**Die eigentliche Bremse: der Sprung nach C kostet auf dem Gerät eine
Millisekunde.**

- Aus deinem Bericht vom 29.09. lässt sich beides ausrechnen:

      C      = 1,00 ms + 0,0000057 × Punkte
      Python = 0,25 ms + Zeilen × (0,0080 + 0,000012 × Breite)

  Geprüft an allen sieben gemessenen Formen. Die erste Zahl ist die
  wichtige: **ein C-Aufruf kostet auf dem DE10-Nano rund eine
  Millisekunde**, auf dem Entwicklungsrechner 0,007. Ein Scrollschritt
  macht acht bis fünfzehn davon — das läuft auf, bevor irgendetwas
  gezeichnet ist.
- **Adressen und ctypes-Felder werden jetzt wiederverwendet.** Vor jedem
  Aufruf wurde die Speicheradresse neu ermittelt und die Rechteckliste neu
  in ein C-Feld geschrieben — obwohl es immer dieselben Puffer sind und
  beim Scrollen dieselben Rechtecke an derselben Stelle. Nachgezählt im
  echten Zeichenpfad: 8 (Liste), 11 (Raster), 15 (Galerie) Adressabfragen
  und 2–5 Felder je Schritt, **alle aus dem Zwischenspeicher, kein
  einziger Fehltreffer**.
- **Die Schwelle aus Build 220 war zu niedrig**, und dein Bericht hat es
  schwarz auf weiß gezeigt: `60x40 … 0,6x — genutzt: ja`. Eine Fläche, die
  durch die Schwelle kam und in C langsamer ist. Die Zahlen stammen jetzt
  vom Gerät (96 Zeilen bzw. 65536 Punkte statt 32/16384). Damit bleibt
  auch `853x21` in Python — das ist die **Zeilenmarkierung der Liste**,
  zweimal je Schritt, und sie hat in C je Aufruf rund 0,5 ms verloren.
- **Neu in Abschnitt J: `cover`.** Der REST liegt bei 38–79 ms je Schritt
  und ist überall der größte Posten. Gemessen wird jetzt die Coversuche
  samt Zugriffen auf die Karte (`os.stat`, `open`) — Abschnitt G hat
  vorher schon gezeigt, dass ein `os.stat` dort 0,20 ms kostet. Bleibt der
  REST danach groß, fehlt der nächste Posten, und dann ist *das* die
  Aufgabe.
- Auf dem Entwicklungsrechner ist von alldem nichts zu sehen (drei Läufe:
  −3 % bis +21 %, also Rauschen) — dort kostet der Sprung eben 0,007 ms.
  **Die Vorhersage steht im Build und ist prüfbar**: die Zeile `3x771` in
  Abschnitt I/3 ist fast reiner Grundaufwand und muss fallen, `60x40` muss
  „genutzt: nein" zeigen. Tut sie es nicht, war die Überlegung falsch.

**Und die Ecken sind jetzt wirklich rund.**

- Die Abbruchbedingung für die Eckenrundung war seit v1.x umgedreht: sie
  konnte nur „ganz eingerückt" oder „gar nicht" ergeben, nie etwas
  dazwischen. Die Karten hatten deshalb **rechteckig ausgeschnittene
  Ecken**. Aufgefallen ist es erst, als Build 220 die Eckenzeilen
  zusammenfasste — die Tabelle hatte nur zwei Stufen.
- **Es kostet nichts**: die Boxart-Karte braucht 0,304 statt 0,322 ms, weil
  die Eckenzeilen eines Viertelkreises im Mittel schmaler sind als die der
  Kerbe. Sie gehen weiterhin in einem einzigen C-Aufruf weg.

**Ein Spiel ohne Cover fragte bei jedem Scrollschritt erneut die Karte.**

- Der neue Posten aus Build 221 hat es gezeigt: in der Spieleliste
  **20 Zugriffe auf die SD-Karte je Schritt, 13,44 ms** — und daneben
  „cover 0,00". Die Zugriffe liefen also an der Messung vorbei, mitten
  durch den REST.
- Nachgestellt und gezählt: ein Eintrag **ohne** Cover kostete drei
  Zugriffe, und zwar bei jedem Schritt wieder — auch beim zehnten Mal auf
  denselben Eintrag. Gemerkt wurde bisher nur ein *Treffer*; ein **Nein**
  wurde nie gemerkt, und bei 30273 Spielen hat nicht jedes ein Cover.
  Dazu fragte eine zweite Stelle dieselbe Datei gleich noch einmal ab.
- Jetzt wird das Nein genauso gemerkt wie das Ja. Gezählt beim Hoch- und
  Runterscrollen: **2,00 → 0,00 Zugriffe je Schritt**; beim Vorwärtslaufen
  durch lauter neue Einträge 3 → 2 (der doppelte ist weg, der erste bleibt
  nötig).
- **Und das Nein bleibt nicht stehen.** Während du blätterst, rechnet der
  Arbeitsprozess Miniaturen auf die Karte — bliebe unser Nein darüber
  bestehen, tauchte das Cover nie auf. Sobald du die Taste loslässt, wird
  es weggeräumt und einmal richtig nachgesehen: einmal je Loslassen, nicht
  je Schritt. Wer während des Betriebs Artwork auf die Karte kopiert, sieht
  es damit nach dem Loslassen statt erst nach einem Neustart.
- **Abschnitt J nennt jetzt die Rufer**: unter der cover-Zeile stehen die
  drei häufigsten Aufrufer mit ihrer Zahl je Schritt. „Zwanzig Zugriffe"
  allein sagt nicht, welche.

**MiSTers eigene Schriften — als zweite Wahl.**

- Du wolltest eine andere Schrift, und dein eigener Einwand war der
  bessere Weg: **MiSTer bringt seine OSD-Schriften mit**, und was auf deiner
  Karte liegt, steht jetzt auch hier zur Wahl. Systemmenü → *Schrift*, direkt
  neben scharf/weich: die eigene (Vorgabe), **„wie im MiSTer-OSD"** (liest
  `font=` aus deiner MiSTer.ini) oder jede einzelne Datei aus
  `/media/fat/font`.
- **Mitgeliefert wird keine einzige.** Die verlinkte Schrift von der
  Download-Seite ist eine Digitalisierung der deutschen
  Kfz-Kennzeichenschrift; der Staat hat nie eine digitale Fassung
  veröffentlicht, die kursierenden Dateien sind Nachbauten mit unklarer
  Lizenz — und dieses Paket liegt öffentlich. Gelesen wird deshalb nur, was
  auf *deiner* Karte ohnehin liegt. Dieselbe Haltung wie bei der fremden
  Artwork-Datenbank.
- Das Format passte ohne Umweg: eine `.pf` ist 768 Byte, 96 Zeichen zu je
  8 Byte ab Leerzeichen — also genau unsere 8×8-Tabelle, nur mit
  umgekehrter Bitfolge.
- **Deine MiSTer.ini wird dabei nur gelesen**, nie geschrieben. Der Test
  prüft die Datei danach Byte für Byte.
- **Umlaute bleiben aus der eigenen Schrift.** Eine `.pf` endet beim „z";
  käme der Rest auch von dort, stünde „König der Löwen" voller Fragezeichen
  da.
- Ehrlich dazu: nicht jede `.pf` ist eine Textschrift. Ein paar (etwa aus
  Trackern) haben an den Buchstabenplätzen Symbole — das sieht man sofort
  und schaltet weiter.

**Die Update-Info kam seit neunzehn Builds nicht mehr an.**

- In deinem Log stand bei jedem Start `Build-Check fehlgeschlagen:
  Unterminated string`, und in deiner `update_check_state.json` stand als
  letzter gemeldeter Build **`2026-09-27-204`**. Beides zusammen war die
  Diagnose: die Antwort von GitHub wurde mit `read(2000)` gelesen — und das
  Feld mit der ausführlichen Build-Beschreibung ist seit Build 205 mehrere
  Kilobyte lang. Gelesen wurden also 2000 Byte **mitten aus einem Text**,
  und das Ergebnis war kein gültiges JSON mehr.
- Tückisch war, dass der Versions-Check daneben weiterlief (die
  VERSION-Datei ist vier Byte groß) und die Logzeile nach kaputtem JSON
  aussah statt nach einer zu kleinen Grenze. Die Grenze liegt jetzt bei
  256 kB, und bei einem Lesefehler nennt das Log die gelesene Länge **und**
  die Grenze.
- Ein Test prüft jetzt die **echte Datei im Paket** gegen die Grenze, mit
  mindestens dem Vierfachen Luft. Genau diese Prüfung hat gefehlt — sie
  wäre bei Build 205 angeschlagen.

**Und drei Dauerfrager aus dem Zeichenweg.**

- Zuerst der Grund, warum sie überhaupt sichtbar wurden: auf deinem Gerät
  lag noch die Datei `/media/fat/frontend/profile` aus einer früheren
  Fehlersuche. Damit lief um **jeden** Seitenaufbau ein vollständiges
  cProfile. Nach dem Löschen halbierten sich die Zahlen: Spieleliste 97,7 →
  **47,2 ms** je Schritt, Hauptseite-Galerie 106,7 → **58,3**, Hauptseite
  Liste 68,3 → **28,9**. Der Bench **warnt jetzt im Kopf**, wenn die
  Profilierung an ist — mit dem Befehl zum Abstellen daneben. Ein Messgerät,
  das seinen eigenen Zustand verschweigt, ist ein schlechtes Messgerät.
- `_games_signature` fragte mit **20,9 Zugriffen je Schritt** nach den
  ROM-Ordnern. Die Funktion sperrt sich jetzt selbst für acht Sekunden —
  unabhängig davon, ob der Aufrufer richtig zählt.
- `eq_effect_enabled` las einmal je Schritt von der Karte, nur um einen
  Schalter zu erfahren, den beim Blättern niemand umlegt. Jetzt aus dem
  Zwischenspeicher.
- Die PERF-Logzeile schrieb bei **jedem** Schritt ins Log, weil ein Schritt
  über ihrer 20-ms-Schwelle liegt — und jede Zeile ist ein Dateizugriff.
  Sie kommt jetzt höchstens einmal pro Sekunde und sagt dazu, wie viele sie
  verschluckt hat.

**Die Hauptseiten-Galerie war der letzte blinde Fleck.**

- Sie ist die **einzige** Ansicht, an der die Umbauten aus v4.7 nie
  vorbeigekommen sind: bei jedem Schritt ging das **ganze Bild** auf den
  Schirm, 7,9 MB und 14,8 ms, während die Spielelisten-Galerie daneben mit
  2,5 MB auskommt. Die Spuren wurden dort längst gesammelt — nur nie
  benutzt. Jetzt **3,92 statt 7,91 MB**.
- **Und ein Werkzeug, das die Frage mechanisch beantwortet**, an der ich in
  v4.7 schon einmal gescheitert bin: deckt der Rechteck-Flip wirklich alles
  ab, was sich geändert hat? Es vergleicht die *geänderten* Bildpunkte eines
  Schritts mit den *gemeldeten* Rechtecken; die Differenz sind Reste, die
  auf dem Schirm stehenbleiben, während der Puffer richtig aussieht. Damals
  waren das 210.600 Punkte, und gefunden wurden sie durch Zufall. Heute:
  alle sechs Ansichten, beide Auflösungen, **null ungedeckte Punkte**.

**Cover kopieren jetzt in C.**

- Für Cover und Textstreifen fehlte eine C-Funktion mit **zwei**
  Schrittweiten: ein dekodiertes Cover liegt dicht gepackt, das Ziel hat die
  Schrittweite des Bildschirms — die bisherige C-Kopie kann nur gleiche
  Raster. Beide liefen deshalb als Python-Schleife über die Bildzeilen, und
  im Bericht steht `blit` mit 6–12 ms je Schritt in **jeder** Ansicht.
- Gemessen am einzelnen Cover: Galerie 0,31 → **0,06 ms** (4,8×), Liste 0,64
  → **0,24 ms** (2,7×). Am Scrollschritt ist das hier nicht zu messen, und
  der Grund ist eindeutig: der Prüfstand hat gar keine Cover, `blit` läuft
  dort nie (nachgezählt: 0,0 Aufrufe je Schritt). Was ankommt, sagt dein
  Bench.
- Der Text folgt im nächsten Build — er braucht dieselbe Funktion, aber eine
  Umstellung am Textspeicher, und die will sorgfältig gemacht werden.

**Die Aussparung aus Build 234 hat nie gegriffen — drei Punkte zu hoch.**

- `karten` stand in deinem Bericht nach Build 234 unverändert bei 14,4 ms. Das
  war **kein Messfehler**: die Aussparung wurde verworfen, sobald sie auch nur
  einen Punkt über die geraden Mittelzeilen der Karte hinausragte — und genau
  das ist in der Listenansicht **immer** der Fall. Die Karte liegt bei y=36,
  das gerade Band beginnt bei y=57, die Oberkante des Covers bei **y=54**.
  Drei Punkte, und die ganze Ersparnis fiel weg.
- Jetzt wird **beschnitten statt abgewiesen**. Das ist genauso sicher: was
  übrigbleibt, ist eine *Teilmenge* dessen, was der Aufrufer als „wird gleich
  übermalt" zugesagt hat — weniger auszusparen ist immer erlaubt, mehr nie.
  Auf 1080p bleiben **76 % der Karte** ausgespart statt 0 %.
- Der Test prüft jetzt genau diese Zusage statt der alten Ablehnung: er malt
  **genau das Rechteck**, das er mitgegeben hat, und vergleicht Byte für Byte.

**Abschnitt J nennt die Boxart-Karte der Liste jetzt beim Namen.**

- Der Posten `cover` hatte nur den Weg von Raster und Galerie am Haken. In der
  Listenansicht kommt das Cover über `draw_art_panel()` — dessen Arbeit stand
  namenlos im `REST`. Dort steht `karten 14,4` und `REST 9,8 ms`, und genau
  dort habe ich drei Builds lang an der Stelle vorbeigemessen, die im Alltag
  ständig läuft.
- Neu: **`panel`**, mit dem *eigenen* Anteil (Karten, Kopien und Text darin
  haben ihre eigenen Posten und würden sonst doppelt zählen), und vom `REST`
  abgezogen. Bench-Nummer auf 6.

**Die Galerie räumte bei jedem Schritt eine ganze Textspalte frei — für
ein paar Zeilen Text.**

- Dein Bericht nennt `restore` in der Hauptseite/Galerie mit **12,99 ms** als
  größten Einzelposten überhaupt (5 Aufrufe, 1595 Zeilen). Ein neuer Messlauf
  (`tools/diag_restore_flip.py`) sagt, woher: **1259×507 Punkte, in jedem
  Schritt** — die komplette Textspalte neben dem Kategoriebild. Beschrieben
  sind davon ein Titel und ein paar Infozeilen.
- Freigeräumt wird jetzt genau das, was **zuletzt** dort stand, nicht die
  Spalte, in der es stehen könnte. Auf 1080p: **507 → 138 Zeilen**.
- **Und damit fällt auch der Flip**: die Spuren für den Bildspeicher entstehen
  aus dem Freiräumen, also wird weniger kopiert — **3,92 → 2,81 MB je
  Schritt** (−28 %). Der Bildspeicher ist laut Abschnitt H das Teuerste, was
  es hier gibt.
- **Die Deckungsprüfung hat mich dabei erwischt, und zwar zu Recht.** Ist die
  neue Beschriftung höher als die alte, lagen ihre unteren Zeilen außerhalb
  der freigeräumten Fläche — im Puffer richtig, auf dem Schirm nie:
  **5184 ungedeckte Punkte**. Der tatsächlich beschriebene Bereich wird jetzt
  von Hand als Spur eingetragen, wie es `draw_list_row()` auch tut. Danach:
  0 ungedeckte Punkte, Lightpath bitgenau, und ein Test wechselt eigens von
  einer langen auf eine kurze Beschriftung und vergleicht gegen den vollen
  Aufbau.

**Die vier Verschönerungen — drei neue, eine gab es längst.**

- **Scrollbalken rechts.** Bei 21.203 Einträgen in Arcade sagt er das, was
  sonst niemand sagt: wo du bist. Dünne Bahn, Läufer in Textfarbe.
- **Akzentbalken an den Zeilen.** Ein 3 Punkte breiter Streifen in der Farbe
  des Systems — an **jeder** Zeile, nicht nur an der markierten. Das ist
  nicht Geschmack: der Hintergrund der markierten Zeile *ist* bereits die
  Systemfarbe, ein Balken darauf wäre unsichtbar. An den übrigen Zeilen sagt
  er dir in gemischten Listen (Favoriten, Suche, Sammlungen) auf einen Blick,
  wozu ein Eintrag gehört.
- **Haarlinie zwischen Liste und Coverspalte.** Ein Punkt breit, gedämpfte
  Farbe — der Unterschied zwischen „zwei Spalten" und „ein Durcheinander".
- **Rahmen und Schatten am Cover gibt es längst** — seit Build 98 am Panel,
  seit Build 124 an den Kacheln. Ein zweiter Rahmen darüber wäre kein
  Gewinn, sondern ein Doppelrahmen. Ich habe es stattdessen mit einem Test
  festgehalten, damit es nicht still verschwindet.
- **Gemessen, wie du es verlangt hast** (`tools/diag_feinheiten.py`, jedes
  Element einzeln an und aus, abwechselnd gemessen und als mittlerer Lauf):
  Im Scrollschritt **+0,04 bis +0,06 ms** in den Listenansichten, in Raster
  und Galerie **nichts** (dort werden sie gar nicht gezeichnet). Der Grund:
  Scrollbalken und Haarlinie hängen am **Fenster**, nicht am Zeiger — beim
  leichten Scrollschritt ändert sich das Fenster per Definition nicht, sie
  werden also nur beim Seitenaufbau gezeichnet. Übrig bleibt der
  Akzentbalken mit zwei kleinen Rechtecken je Schritt.
- **Ein Schalter für alle drei**: Systemmenü → Anzeige & Sound →
  **Feinheiten**. Er wirkt sofort und kostet beim Zeichnen nichts — er steht
  als Modulvariable da, nicht als Dateiabfrage je Zeile. Wenn dein Bench
  einen echten Verlust zeigt, schalte ihn ab und sag Bescheid; dann fliegt
  der Akzentbalken wieder raus.

**Dein eigenes Hintergrundbild — und es kostet beim Zeichnen nichts.**

- Systemmenü → Anzeige & Sound → **Hintergrundbild**. Eigene Seite mit
  Ordnern, genau wie bei Maske und Schrift. Lege deine `.png` oder `.jpg` in
  **`/media/fat/frontend/backgrounds`** (Unterordner werden angezeigt). Das
  Bild wirkt **sofort beim Durchgehen** — die Seite, auf der du stehst, *ist*
  die Vorschau. Links/rechts schaltet an und aus, ohne die Auswahl zu
  verlieren.
- **Zur Performance-Frage, und die Antwort ist besser als gedacht: es kostet
  nichts.** `fb.clear()` kopiert schon heute einen **Vollbildpuffer** — die
  „einfarbige" Fläche ist nämlich gar nicht einfarbig, sie trägt die Vignette.
  Dasselbe gilt für die Teilwiederherstellung beim Scrollen. Was in dieser
  Vorlage steht, ist dem Kopieren egal. Nachgemessen: **0,680 ms mit
  Farbvorlage, 0,667 ms mit Bildvorlage.** Ein Test prüft genau das und wird
  rot, wenn es je auseinandergeht.
- Zugeschnitten wird **füllend** (keine Balken, Überstand fällt mittig weg),
  und es gibt eine **Abdunklung** in fünf Stufen — Text auf einem Foto ist
  sonst schwer zu lesen. Auch sie kostet nichts: sie wird **einmal beim
  Laden** ins Bild gerechnet, nicht bei jedem Bildaufbau.
- **Mitgeliefert wird kein Bild.** Dieselbe Haltung wie bei Masken und
  Schriften — und ein Test geht das ganze Paket durch und meldet jedes, das
  sich einschleicht.

**Die Listenansicht mit Covern: drei Viertel einer Fläche fielen weg, die
sofort wieder übermalt wurde.**

- Dein Wunsch war *„wenn noch was zu holen ist in der listenansicht das man
  mit eingeschalteten cover scrollen es noch schneller läuft"*. In deinem
  Bericht ist `karten` mit **13,75 ms** der größte Posten eines
  Scrollschritts dort — bei nur 5 Aufrufen. Ein neuer Messlauf
  (`tools/diag_kartenkosten.py`) sagt, woher: **eine einzige Karte, 769×945
  Punkte, in JEDEM Schritt.** Und direkt darauf landet das Cover.
- **Rund drei Viertel dieser Fläche wurden also gefüllt und sofort wieder
  übermalt.** Die Karte spart dieses Rechteck jetzt aus. Genau derselbe Fund
  wie damals in Build 97 beim Schatten — der alte Kommentar dort passt
  wieder: *„er war nur die falsche Frage"*.
- **Ausgespart wird nur, was sicher verdeckt wird.** Das Cover muss schon im
  Speicher liegen, groß genug sein und genau dorthin kommen; sonst wird voll
  gefüllt wie bisher. Ohne Cover ändert sich gar nichts.
- **Dass das Bild dasselbe bleibt, wird verglichen, nicht behauptet**:
  `tools/diag_karte_aussparen.py` zeichnet dieselbe Karte 35-mal mit und ohne
  Aussparung, über fünf Kartengrößen und sieben Cover-Seitenverhältnisse,
  und hält die Puffer Byte für Byte gegeneinander. Hier auf dem PC: 0,343 →
  **0,151 ms**. Was auf dem DE10-Nano ankommt, sagt dein Bench — dort kostet
  Füllen laut Abschnitt I rund 4,1 ms für 700×900.

**`--demo`: drei Minuten, die alles einmal zeigen.**

    python3 /media/fat/frontend/frontend.py --demo

- Neun Stationen: Hauptseite in **Liste, Raster und Galerie**, dann die
  größte Kategorie in allen drei Ansichten — mit Covern, so wie du scrollst
  —, dann das **Systemmenü**, und zum Schluss eine Abschlusskarte. Vor jeder
  Station eine kurze Titelkarte, die sagt, was gleich kommt.
- **Es läuft das echte Frontend.** Kein eigener Zeichenweg, keine
  nachgebauten Bildschirme: dieselben Seitenaufbauten, dieselbe Schrift,
  dieselbe Maske, deine Kategorien, deine Cover. Bewegt wird nur der Zeiger —
  mit genau der Schrittfunktion, die auch der Bench benutzt. Ein Demo-Modus,
  der sein eigenes Bild malt, zeigt am Ende etwas, das es gar nicht gibt.
- **Die Einblendung steht zwischen den Stationen, nicht darüber.** Eine
  dauerhafte Überlagerung müsste bei jedem Schritt neu gezeichnet werden und
  würde genau das verfälschen, was sie zeigen soll: die Geschwindigkeit.
- **Jede Taste bricht ab**, und danach steht alles wieder, wo es war —
  Seite, Kategorie, Eintrag, Ordnerpfad, beide Ansichten. Auch beim Abbruch
  mittendrin.
- Die Länge ist **eine Zahl**: die Stationen teilen sich die Gesamtzeit nach
  Gewicht.

**`--show`: der Absturz ist weg, und jetzt steht es auch auf dem Fernseher.**

- **Der Absturz.** `--show` ist bei dir in der zweiten Überschrift gestorben:
  `ValueError: too many values to unpack (expected 2)`. Ein Kategorieeintrag
  hat **drei** Felder (Name, Baum, Systemkey), ich habe zwei ausgepackt. Auf
  meinem Prüfstand war die Kategorieliste **leer** — die Schleife lief dort
  nie, und der Test meldete grün. Das war der eigentliche Fehler: ein Test
  mit einer leeren Liste prüft die Schleife nicht. Jetzt steht dort eine
  Kategorieliste, die der echten gleicht.
- **„ich dachte bei show sieht man was auf dem bildschirm" — stimmt.** Der
  Bericht läuft jetzt auch **auf dem Fernseher**, Seite für Seite, im
  eingestellten Farbschema. Es blättert von selbst weiter (eine Vorführung
  soll laufen), jede Taste geht sofort weiter, **Zurück bricht ab**. Auf der
  Konsole steht er weiterhin — zum Mitschicken taugt eine Textdatei besser
  als ein Foto vom Bildschirm.

**`--show`: der Bericht statt des Messgeräts.**

    python3 /media/fat/frontend/frontend.py --show

- Fünf Abschnitte, zum Vorlesen gebaut: **deine Sammlung** (Spiele,
  Kategorien, die zehn größten), **wie es aussehen kann** (Farbschemata,
  Ansichten, wie viele Lochmasken und Schriften auf deiner Karte liegen,
  die vier Maskenmodi), **was sich einstellen lässt** — und zwar mit den
  Werten, die gerade gelten —, **wie schnell es scrollt** (ms je Schritt
  und Schritte pro Sekunde, je Ansicht) und **wo was liegt**.
- **Keine von Hand gepflegte Funktionsliste.** So eine Liste ist nach drei
  Builds falsch, und zwar still. Alles kommt aus dem, was das Frontend
  ohnehin weiß: die Einstellungen sind **genau die Liste aus deinem
  Systemmenü**, die Masken und Schriften werden auf der Karte gezählt, der
  Bestand kommt aus dem laufenden Frontend.
- **Gemessen wird mit derselben Schrittfunktion wie im Bench.** Zwei
  Fassungen desselben Scrollschritts wären zwei Gelegenheiten
  auseinanderzulaufen — genau daran ist Abschnitt J in Build 218 schon
  einmal gescheitert (gemessen wurde der volle Neuaufbau statt des leichten
  Pfads). Der Bericht landet zusätzlich in `/tmp/dragend_show.txt`.
- Und: `--help` holt jetzt **nicht mehr die Einzelinstanz-Sperre**. In 230
  kam die Meldung erst hinter „Keine andere Instanz aktiv — starte
  Framebuffer/Eingaben …", für ein bloßes `--help` lief also der halbe
  Start. Jetzt steht die Prüfung vor allem anderen.

**`--show` gab es noch nicht — jetzt sagt das Frontend das auch.**

- Du hast `frontend.py --show` probiert und es startete einfach normal. Das
  lag an mir: die Option **gibt es noch nicht** (sie steht als Nächstes an),
  und alles außer `--bench` wurde bisher stillschweigend ignoriert. Jetzt
  meldet sich das Frontend bei einer unbekannten Option, zeigt die Liste
  dessen, was es kennt, und startet **nicht**. `--help` tut dasselbe ohne
  Fehler.

**Nachgemessen: nebenher war nicht genug — jetzt wird gar nicht mehr gesucht.**

- Dein Bench mit 229 zeigt beides. **Gut:** REST in der Galerie von
  **14,04 auf 6,83 ms** — der Zeichenweg wartet wirklich nicht mehr.
  **Schlecht:** `cover 1.91 (davon Karte 19.68 in 22 Zugriffen)`, vorher
  **2,83 ms** für dieselben Zugriffe. Die Arbeit war nicht weg, sie lag
  **nebenan** — und stritt sich mit dem Zeichenweg um dieselbe SD-Karte.
  `20.8/Schritt _games_signature > getmtime` stand unverändert da.
- Also in die Funktion geschaut statt noch einmal zu verlagern — und dort
  steht der eigentliche Fehler: die Frage lautet *„ist ein Ordner
  dazugekommen"*, verglichen werden nur die **Namen** — und trotzdem holte
  die Funktion für **jeden** Systemordner **jedes** Basispfads einen
  Zeitstempel. Rund 630 Dateiabfragen je Durchgang, deren Ergebnis danach
  weggeworfen wird.
- Ein neuer Name kann nur auftauchen, wenn sich an einem **Basispfad** etwas
  getan hat: entweder ist einer aufgetaucht (die spät angelaufene
  USB-Platte, um die es geht), oder in einem ist etwas angelegt worden — und
  das steht in seinem eigenen Zeitstempel. Das sind **13 Abfragen statt 630**,
  und nur wenn sich dort etwas gerührt hat, läuft überhaupt noch ein
  Durchgang. Im Normalfall: **gar keiner.**

**Zwei Hänger, die du gemeldet hast — beide gefunden und beide behoben.**

- *„ab und an wenn ich ordner und kategorien wechseln hab ich manchmal denn
  eindruck das es kleine hänger gibt"* — **den gab es wirklich.** In deinem
  Bericht steht `20.9/Schritt _games_signature > getmtime`. Über 30 Schritte
  sind das rund 630 Dateiabfragen, und bei 0,18 ms je warmem `os.stat`
  (Abschnitt G) sind das **rund 110 ms — in einem einzigen Schritt**. Es ist
  der Fingerabdruck der ROM-Ordner, mit dem das Frontend eine spät
  angelaufene USB-Platte erkennt. Er wird aufgeschoben, solange du eine Taste
  **hältst** — lief also genau dann, wenn du aufhörst zu scrollen oder die
  Kategorie wechselst. Jetzt läuft er **nebenher in einem eigenen Faden**;
  der Zeichenweg bekommt sofort die zuletzt bekannte Antwort. Die ist
  höchstens acht Sekunden alt, und das war schon immer in Ordnung — es geht
  um ein Laufwerk, das ohnehin erst irgendwann auftaucht.
- *„die roms die keine boxarts haben ploppen immer etwas später auf oder
  werden nachgerechnet"* — **auch das stimmte.** Das gemerkte „da ist nichts"
  aus Build 222 wurde bei **jedem** Stillstand weggeworfen, also jedesmal,
  wenn du aufhörst zu scrollen — und damit genau in dem Moment, in dem du
  hinsiehst. Für jeden Eintrag ohne Artwork wurden dann wieder drei
  Dateizugriffe fällig (im Bericht: `cover 1.91, davon Karte 2.83 in 23
  Zugriffen`). Jetzt hält das Nein **höchstens 30 Sekunden**, statt bei jedem
  Anhalten zu verfallen. Legst du neue Artwork auf die Karte, ist sie
  spätestens eine halbe Minute später da — und wenn der Arbeitsprozess eine
  Miniatur fertig rechnet, räumt er sein eigenes Nein weiterhin **sofort**
  weg, daran ändert sich nichts.

**Die Schrift bekommt dieselbe Seite wie die Lochmaske — und die Maske
die vier Modi vom MiSTer.**

- **Schrift**: Systemmenü → *Schrift* öffnet jetzt eine eigene Seite mit
  **Ordnern**, genau wie bei den Masken. Oben stehen die eigene Schrift des
  Frontends und „wie im OSD" (die aus deiner MiSTer.ini), darunter der
  Ordnerbaum aus `/media/fat/font`. Die Schrift wechselt **sofort beim
  Durchgehen** — Titel, Liste und eine Probezeile (`0O 1lI 8B 5S …`) stehen
  schon in der Schrift, auf der der Balken steht. Das Durchschalten mit
  links/rechts ist entfallen.
- **Die vier Maskenmodi**: `1x`, `2x`, `1x gedreht`, `2x gedreht` — dieselben
  vier wie im MiSTer-OSD. Eigene Zeile oben in der Maskenauswahl,
  links/rechts dreht sie durch, und die Vorschau daneben zeigt sofort den
  Unterschied. Auf 1080p ist eine 1×-Maske so fein, dass man sie kaum sieht;
  **2× ist meist das, was man will**. „Gedreht" kippt das Muster um 90° —
  aus senkrechten Streifen werden waagerechte.
- **Das kostet beim Zeichnen nichts.** Beides ist eine Umformung der
  Mustertabelle **beim Laden**, nicht je Bildpunkt. Danach rechnet C genau
  wie vorher. Eine 16×16-Maske wird in 2× zu 32×32; die C-Fassung nimmt bis
  64×64.
- Unter der Haube: das Blättern durch Ordner steht jetzt **einmal** da
  (`fe/dateibaum.py`) und wird von beiden benutzt. Zwei Stellen mit
  derselben Aufgabe laufen sonst auseinander.

**Der Textzeichner läuft jetzt in C.**

- Der letzte große Posten aus deinem Bericht vom 02.10.: `text` mit 15,57 ms
  je Scrollschritt in der Galerie, 31 % des ganzen Schritts. Mehrere Zeilen
  gehen jetzt als **ein Bund** nach C statt als acht einzelne
  Python-Schleifen — die Datenzeilen unter dem Cover und die Beschreibung
  sind die beiden Aufrufer.
- **Die Schwelle ist aus Gerätezahlen gerechnet**, nicht geraten: ein
  C-Aufruf kostet auf dem DE10-Nano rund 1 ms (Build 221), ein Streifen zu
  bauen rund 3 ms für 1248×16 Punkte. Umschlagpunkt bei ~5700 Punkten,
  gewählt 6000. Auf der Röhre bleibt damit fast alles in Python, und das ist
  richtig so — dort sind die Streifen klein.
- **Neu dabei: ein Text wird erst beim zweiten Auftritt gemerkt.** Beim
  Scrollen kommt jeder Titel genau einmal vor; Menüpunkte und Kopfzeilen
  kommen bei jedem Bild wieder. Vorher verdrängten die Einmaligen genau die,
  die getroffen worden wären.
- Was ankommt, sagt dein Bench — hier auf dem PC ist Text ohnehin billig.
  Bewiesen ist die Richtigkeit: derselbe Text, beide Wege, Byte für Byte
  verglichen über den ganzen ASCII- und Latin-1-Bereich, alle Schriftgrößen
  und die Ränder.

**Die Lochmasken stehen jetzt in Ordnern — und MiSTers Presets sind dabei.**

- Du hattest recht: eine Liste aus 1207 Zeilen ist keine Auswahl. Die Seite
  zeigt jetzt **die Ordnerstruktur, wie die Sammlung selbst sie anlegt** —
  hoch/runter wählt, **OK öffnet einen Ordner oder nimmt eine Maske**,
  Zurück geht **eine Ebene hoch** und erst an der Wurzel aus der Seite
  heraus. Hinter jedem Ordner steht, wie viele Masken darin liegen; wo du
  herkommst, steht unter dem Titel; und der Cursor landet beim Zurückgehen
  wieder auf dem Ordner, aus dem du kommst. Ordner ohne eine einzige Maske
  werden weggelassen.
- Öffnest du die Seite, startest du **dort, wo deine aktuelle Maske liegt** —
  nicht wieder ganz oben.
- **In `/media/fat/Presets` lag tatsächlich etwas für uns.** Ein Preset ist
  eine winzige INI mit einem ganzen Satz Videoeinstellungen, und eine ihrer
  Zeilen heißt `mask=` — die nennt genau eine Datei aus deinem
  `Shadow_Masks`. Ganz oben in der Liste steht deshalb jetzt
  **MiSTer-Presets (Empfehlungen)**: fertige, benannte Vorschläge von
  Leuten, die die Masken kennen. Presets ohne Maske und solche, deren Maske
  nicht auf der Karte liegt, fallen weg — ein Eintrag, der beim Drücken
  nichts tut, ist schlimmer als keiner.
- **`/media/fat/Filters` geht nicht**, und das ist keine Faulheit: das sind
  Koeffizienten für MiSTers **Scaler** (vier Abgriffe, sechzehn Phasen,
  −128…128). Sie bedeuten nur etwas, während ein Bild *skaliert* wird.
  Dragend malt direkt in der Auflösung des Bildschirms — es gibt bei uns
  keine Skalierstufe, in die man sie einhängen könnte. Scanlines in Dragend
  sind dagegen schlicht eine 1×2-Maske, und die hat die Sammlung bereits.

**MiSTers Lochmasken liegen jetzt auf Dragends Bild.**

- Systemmenü → **Lochmaske**. Eigene Seite, denn MiSTers Sammlung hat über
  tausend Masken — mit links/rechts durchzuschalten wäre keine Auswahl,
  sondern eine Strafe. Hoch/runter wählt, **links/rechts schaltet den Effekt
  an und aus, ohne die Auswahl zu verlieren**, OK übernimmt.
- Die Maske wirkt **sofort auf dieser Seite**, samt Graukeil und drei
  Farbbalken als Vorschau. Eine Maske nach Dateinamen auszuwählen und erst
  danach zu sehen, wäre Raten.
- **Mitgeliefert wird keine einzige.** Gelesen wird, was in
  `/media/fat/Shadow_Masks` liegt — MiSTers eigene Sammlung, auf deiner
  Karte. Ein Test geht das ganze Paket durch und meldet jede Maskendatei,
  die sich einschleicht.
- Beim Lesen gab es eine Überraschung: eine Datei kann **mehrere Muster** für
  verschiedene Bildhöhen enthalten. Der erste Entwurf kannte nur das erste
  und warf 106 von 1207 Dateien weg — ausgerechnet die aufwendigsten (Sony
  PVM, Commodore 1084). Jetzt werden **1207 von 1207** gelesen.
- **Was es kostet, steht hier und ist gemessen.** Der erste Entwurf
  multiplizierte je Bildpunkt — Faktor neun gegenüber einer bloßen Kopie.
  Mit einer Tabelle statt Multiplikation und einem eigenen Weg für
  gleichförmige Musterzeilen (bei Scanlines ist jede zweite Zeile neutral,
  also eine normale Kopie) kostet ein Scrollschritt hier **+0,7 bis +1,6 ms**
  mit einem feinen Muster und **+0,2 bis +0,4 ms** mit Scanlines. Auf dem
  DE10-Nano ist Rechnen je Bildpunkt teurer — dafür ist der Schalter da.

**Gemischte Kategorien hängen nicht mehr beim Betreten.**

- Die Meldung war ungewöhnlich präzise, weil sie fünf Kategorien nannte und
  keine sechste: Weiterspielen, RA-Erfolgsjäger, Sammlung, 2026 entdeckt,
  Kurzweilige Spiele. **Kein** Systemordner — obwohl die bei 30278 Spielen
  die größeren sind. Mehr Einträge konnten es also nicht sein.
- Was diese fünf unterscheidet, ist eine einzige Eigenschaft: ihre Einträge
  kommen aus **verschiedenen Systemen**. Und die beiden Namensverzeichnisse,
  über die ein Cover gefunden wird, werden **je System** gebaut — bei einer
  gemischten Kategorie also alle in dem einen Moment, in dem die Seite zum
  ersten Mal gezeichnet wird. Gezählt im Raster: ein System = **1**
  Verzeichnisdurchlauf, zwölf Systeme = **10**. Auf dem DE10-Nano kostet ein
  Durchlauf über einen Cover-Ordner rund 167 ms. Das war die Wartezeit, und
  sie steckte nicht im Zeichnen.
- Jetzt wird **im Ruhemoment vorgearbeitet**: während der Zeiger auf einer
  Kategorie steht, wird je Leerlauf-Tick **ein** System vorbereitet. Nach dem
  Ruhemoment kostet das Betreten **null** Durchläufe — in Raster und Galerie
  gemessen, in der Listenansicht gab es das Problem nie (dort hängt genau ein
  Cover am Panel, also genau ein System).
- **Ein System je Ruhemoment, kein Hintergrund-Thread, der alles durchläuft.**
  Der Aufbau ist nur zum Teil Warten auf die Karte; der andere Teil ist eine
  Schleife über jeden Dateinamen, und die hält durchgehend die GIL. Genau
  daran ist Build 107 schon einmal hängengeblieben („warum ist nach einem
  Neustart das Hauptmenü so träge?"). Der Warmlauf bricht sofort ab, sobald
  wieder eine Taste kommt.
- **Ehrlich dazu:** wer eine gemischte Kategorie *sofort* betritt, ohne einen
  Moment auf ihr zu stehen, wartet weiter — nur eben nicht mehr für alle
  Systeme. Wer sie aussucht, wartet gar nicht mehr.

**Der Demo-Modus zeigt jetzt wirklich etwas.**

- Gemeldet wurde: „zuckt in der Listenansicht nur in den ersten drei Zeilen
  rum, System-Menü und Einstellungen werden gar nicht gezeigt, dann öffnet er
  nur Zufalls-Zock und bleibt dort stehen". Alle drei Punkte hatten je eine
  eigene Ursache, und zwei davon waren derselbe Denkfehler.
- **Das Zucken in den ersten drei Zeilen**: wie viele Zeilen ins Fenster
  passen, wird **während** des Zeichnens festgelegt. Die Demo hat danach
  gefragt, **bevor** in der neuen Ansicht einmal gezeichnet wurde — und bekam
  den Startwert 5, also ein Fenster von drei Zeilen. Jetzt wird erst
  gezeichnet, dann gefragt: 13 Zeilen statt 3.
- **Das System-Menü**: die Station stand auf der obersten Ebene, und die hat
  bei wenigen Einträgen nichts zu zeigen. Jetzt steigt sie in den
  vollsten Unterordner ab, wenn dort mindestens vier Einträge liegen.

**Hintergrundbilder erscheinen jetzt sofort.**

- Gemeldet: „wenn ich mehrere background bilder in denn ordner packe und
  diese dann durchklicke dauert das immer sehr lang bis es angezeigt wird.
  **werden diese noch vorbereitet? und jedesmal neu?**" — beide Fragen waren
  richtig gestellt.
- Der Weg wurde zerlegt, und **ein einziger Posten war 90 bis 98 Prozent**:
  das Abdunkeln. Skalieren 0–26 ms, Zuschneiden 2–5 ms, **Abdunkeln
  214–233 ms**. Und es war nicht die Idee, sondern die Schreibweise — dort
  stand eine **Python-Schleife über jedes Byte**, bei 1920×1080 also über 8,3
  Millionen. Dieselbe Arbeit in C erledigt: **14,6-mal schneller, bitgenau
  dasselbe Bild** (214 → 15 ms). Auf dem MiSTer ist Rechnen je Bildpunkt ein
  Vielfaches teurer; dort waren das die Sekunden.
- **Was NICHT eingebaut wurde, obwohl es fertig war:** die fertigen Vorlagen
  auf der Karte ablegen — der eigene Vorschlag aus der Meldung. Das war
  gebaut, mit zwölf grünen Tests. Dann kam die Messung: **der warme Weg war
  teurer als der kalte** (ein 1080p-JPEG zu dekodieren kostet 33,9 ms, das PNG
  neu zu lesen 19,0 ms). Also ist es wieder herausgeflogen, **bevor** es
  ausgeliefert wurde. Statt dessen stehen jetzt die **Teilzeiten im Log**, eine
  Zeile je Bildwechsel: nach der Änderung ist der größte Posten das
  Dekodieren, und das hängt am Format und an der Karte — die Zahl vom Gerät
  entscheidet, ob noch etwas zu tun ist.

**Die Vorführung dreht sich jetzt um die Einstellungen.**

- Gemeldet: „ich sehe am ende immer noch zufalls zock anstatt dass dort unter
  der kategorie ein paar einstellungs sachen gezeigt werden. finde ich blöd!"
- **Die Ursache war die Heuristik aus dem letzten Build.** Die Station stieg
  in den Unterordner mit dem *meisten Inhalt* ab. Auf dem Prüfstand ist das
  „Anzeige & Sound" mit 27 Einträgen — deshalb war der Test grün. Auf einer
  echten Karte zählen aber **Scripts und die Standalone-Cores** mit, und
  45 Skripte schlagen 27 Einstellungen. Die Vorführung zeigte Skriptnamen.
- **Jetzt stehen fünf Einstellungsgruppen namentlich da** — Anzeige & Sound,
  Optionen, Statistiken & Erfolge, Eingabe & Sprache, Wartung — jede mit einer
  Titelkarte, die sagt, was man dort machen kann. Fehlt eine Gruppe auf dem
  Gerät, wird ihre Station **übersprungen**; ersetzt wird nichts. Eine
  Vorführung, die etwas anderes zeigt als angekündigt, ist schlimmer als eine,
  die eine Station weglässt.
- **Die Zeit ist umverteilt**, genau wie gewünscht: Ansichten von 7,8 auf
  **4,6**, Einstellungen von 1,4 auf **6,2**.
- **Jede Station schreibt ins Log, was sie wirklich zeigt** (Seite, Ansicht,
  Kategorie, Zahl der Einträge, Ordnerpfad). Zweimal hintereinander hat die
  Vorführung etwas anderes gezeigt als angekündigt, und beide Male war das von
  außen nicht feststellbar — es hing an Dingen, die nur auf dem eigenen Gerät
  so sind. Eine Zeile je Station beantwortet das beim nächsten Bericht.
- Und eine **Korrektur zum letzten Build**: „öffnet nur Zufalls-Zock" wurde
  dort dem Attract-Modus zugeschrieben. Das war falsch — `--demo` beendet das
  Frontend direkt nach der Vorführung, der Leerlauf kommt nie mehr dran. Die
  Zeile von damals bleibt als Aufräumzeile stehen und ist jetzt auch so
  benannt.

**Scrollen mit Cover: drei Füllaufrufe weniger je Schritt.**

- Gefragt: „wenn ich in arcade ordner gehe mit cover wechsel anzeigen und nach
  unten gedrückt scrolle, kann man da noch was an anzeigezeit bzw
  geschwindigkeit rausholen?"
- **Der Prüfstand war an dieser Stelle blind.** Er hat keine Cover-Dateien —
  damit bleibt `art` leer, und der Rahmen um das Cover wird gar nicht
  gezeichnet. Vier Einzelaufrufe, die es auf dem MiSTer in *jedem* Schritt
  gibt, tauchten in keiner Messung auf. Die Diagnose **schiebt jetzt ein
  Cover unter**, und damit läuft derselbe Weg wie auf dem Gerät.
- Der Rahmen ist jetzt **ein** Aufruf statt vier: in der Listenansicht
  **8 → 5** Füllaufrufe je Schritt. Dass das etwas bringt, steht im eigenen
  Bench, Abschnitt I.3: eine 60×40-Fläche kostet in C 0,489 ms, eine 697×3
  0,318 ms — beides *winzige* Flächen. Das ist nicht die Fläche, das ist der
  Aufruf. Drei Aufrufe weniger sind auf dem Gerät rund **1,2 ms je Schritt**.
  Gezeichnet wird bitgenau dasselbe, über fünf Geometrien Byte für Byte
  geprüft.
- Es ist genau der Griff aus Build 220 — dort wurden der Kachelrahmen und der
  *Platzhalter*-Rahmen zusammengefasst. Der Rahmen um das *tatsächliche* Cover
  war dabei übersehen worden und ist seit zwanzig Builds mitgelaufen.

**Der Bench bekommt einen Abschnitt K — und zwei Berichtsfehler weniger.**

- **Was noch nicht erklärt ist, steht jetzt auch so da.** Nach dem
  Kostenmodell müsste `karten` in der Listenansicht rund 3 ms kosten; im
  Bericht stehen 13,81. Zehn Millisekunden ohne Namen, in jedem Schritt — und
  auf dem Entwicklungsrechner nicht nachstellbar, weil derselbe Schritt hier
  1,4 statt 39 ms braucht. Abschnitt K misst deshalb **auf dem Gerät**, mit
  untergeschobenem Cover, je Ansicht die Zahl der Aufrufe und die **ms je
  Aufruf**.
- **`(davon Karte 3.35 in 0 Zugriffen)`** war kein Widerspruch im Frontend,
  sondern `%d` auf 0,7. Steht jetzt mit Dezimalstelle da.
- **`0.6/Schritt _basen_merkmal > getmtime`** sah nach einem Posten aus. 0,6
  Zugriffe × 0,18 ms sind **0,1 ms je Schritt** — ein einziger Durchlauf über
  die Spielewurzeln, über 30 Schritte verteilt; die Selbstsperre von Build 229
  greift also. **Hier war nichts zu beheben**, und ohne die Zeit daneben war
  das nicht zu sehen. Die Zeilen nennen jetzt die Zeit und sind nach Zeit
  sortiert.

**Drei Dinge, die der erste Bericht mit Abschnitt K über den Bench selbst
gesagt hat — zwei davon eigene Fehler.**

- **Abschnitt K lief lautlos ins Leere.** Im Bericht stand „kein
  Bild-Zwischenspeicher — übersprungen": die Funktion, die das Cover liefert,
  sitzt auf dem Bild-Zwischenspeicher selbst, das Bench bekommt aber
  absichtlich das Modul übergeben. Der ganze Abschnitt sprang ab — mit einer
  Zeile, die wie eine Geräte-Eigenschaft klingt statt wie ein
  Programmierfehler. Jetzt werden beide Fälle bedient.
- **Der Posten `karten` wurde kleiner, weil ich weggesehen habe.** Build 241
  hat vier Aufrufe zu einem zusammengefasst; `karten` fiel von 13,81 auf
  13,02 ms — aber der neue Aufruf stand in **keinem** Zähler. Ein Teil der
  Ersparnis war also keine, sondern Blindheit. *Ein Posten, der kleiner wird,
  weil man wegsieht, ist schlimmer als ein großer.*
- **Abschnitt E hat sein Urteil umgedreht.** Zwei Läufe, dasselbe Gerät, zwei
  Tage auseinander: einmal „knapp besser (7,9 ms)", einmal „es lohnt NICHT".
  Nichts hatte sich geändert — beide Seiten streuen um rund 15 Prozent, und
  die Schwelle war scharf. Jetzt wird **abwechselnd** gemessen, der Median
  über mehrere Runden genommen und die **Streuung mit ausgegeben**; liegt der
  Unterschied nicht über ihr, sagt der Abschnitt „ZU KNAPP" statt zu urteilen.
  Das ist die ehrliche Antwort und zugleich die nützlichere: was im Rauschen
  liegt, merkt beim Scrollen niemand.

**Und eine echte Lücke: woraus besteht der kalte Fall?**

- `Spieleliste liste je Schritt kalt 296,82 ms` ist der größte Einzelwert des
  ganzen Berichts, und was darin steckt, stand nirgends. Aus zwei anderen
  Abschnitten zusammengerechnet kam ich auf 180 ms — die restlichen **116
  waren geraten**. Davon hängt ab, ob die nächste Arbeit am Dekodierer oder am
  Verkleinerer ansetzt.
- Abschnitt B **zerlegt den kalten Durchlauf jetzt selbst**, an den echten
  Dateien des Geräts in den echten Kastengrößen: dekodieren, verkleinern,
  Rest — jeweils mit der Zahl der Aufrufe. Die Zähler werden direkt danach
  wieder gelöst; blieben sie stehen, würden alle folgenden Abschnitte durch
  sie hindurch messen, und das wäre ein Messfehler, der nach einem Befund
  aussieht.

**Vier Verschönerungen — und was sie kosten, steht dabei.**

Alle vier hängen am **Feinheiten-Schalter** (System → Anzeige & Sound), den
du dir ausdrücklich gewünscht hast.

- **Die Systemfarbe in den feinen Elementen**: der Läufer des Scrollbalkens
  und die Haarlinie zwischen Liste und Coverspalte nehmen jetzt den Ton des
  Systems an, gedämpft statt pur. Das **kostet nichts** — es ist eine Farbe,
  und die Elemente werden ohnehin gezeichnet.
- **Ein dünner Akzentstrich unter der Kopfzeile**, in derselben Farbe: er
  sagt auf einen Blick, in welchem System du bist. Kostet **einmal je
  Seitenaufbau** und je Scrollschritt nichts.
- **Abgerundete Cover-Ecken**: Rahmen und Cover bekommen eine gemeinsame
  Rundung. Gemessen **ein** Füllaufruf mit 16 Rechtecken, auf dem MiSTer rund
  **0,71 ms** — und nur dann, wenn ein Cover da ist; beim schnellen Scrollen
  wird die Boxart ohnehin ausgelassen. In allen drei Ansichten liegt der
  Unterschied im Rauschen.
- **Der Anfangsbuchstabe beim Schnellscrollen**, groß in der Coverspalte. Bei
  1041 Einträgen in Arcade sagt er, wo du gerade bist — und er steht genau an
  der Stelle, an der die Karte beim Scrollen **ohnehin leer** ist: kein
  zusätzliches Freiräumen, kein zusätzlicher Flip. Beim Loslassen zeichnet
  das echte Cover darüber.

**Scrollen mit Cover: die Karte spart den Cover-Kasten aus.**

- Abschnitt K hat geliefert, wofür er gebaut wurde — den größten Einzelposten
  eines Scrollschritts, mit Namen und Zahl: **die Cover-Karte, 8,295 ms**, bei
  einem Schritt von 39,42 ms.
- **Was dabei passierte:** hältst du die Taste gedrückt und ist „Cover sofort"
  an, wird das Cover übersprungen — die Karte aber **jeden Schritt** komplett
  neu gefüllt. Dabei sieht der Cover-Kasten genauso aus wie im Schritt davor:
  derselbe leere Kasten, derselbe Anfangsbuchstabe. Nur der **Text** darunter
  wechselt.
- Jetzt wird die Karte weiter gezeichnet — Ecken, Schatten, Rand, Textbereich
  —, aber die **Fläche des Cover-Kastens ausgespart**. Den Mechanismus dafür
  gibt es seit Build 234/238. Gemessen: gefüllte Bytes **2,71 → 0,66 MB**.
  Nach dem Kostenmodell aus dem Bench sind das auf dem MiSTer **6,73 → 2,89
  ms** je Schritt.
- Es greift nur **ohne** Cover: mit Cover wechselt das Bild ohnehin jeden
  Schritt, da gibt es nichts zu sparen.

**Und etwas, das fertig und schneller war — und trotzdem nicht ausgeliefert
wird.**

- Der erste Entwurf ließ die Karte **ganz** weg und malte nur den Textblock.
  Gemessen war er besser: gefüllt 2,71 → 0,44 MB, geflippt 3,62 → **1,13 MB**.
  Dafür waren zusätzlich der Flip umgebaut (getrennte Bänder statt einer
  Spanne) und eine Rückmeldung aus dem Panel eingebaut. Beides war fertig und
  grün.
- **Dann hat ein byte-genauer Test es überführt:** 69 Bytes Unterschied
  zwischen Puffer und Bildschirm, an der unteren rechten Kartenecke — ein
  Dreieck von 17 Bildpunkten. Die Umgebung der Eckenrundung wird nämlich
  *nicht* von der Karte gefüllt; ohne den Kartenaufruf blieb dort, was der
  vorige Schritt hinterlassen hatte. Genau die Sorte Rest, die dieses Projekt
  fünfmal gejagt hat.
- Die Aussparung ist der kleinere, aber **erklärbare** Gewinn. Der Flip-Umbau
  ist wieder **ausgebaut** — er war für einen Entwurf gebaut, den es nicht
  mehr gibt, und unbenutzte Maschinerie im Flip-Pfad ist genau dort, wo man
  sie nicht haben will.
- **Ein Fehler, vor dem Ausliefern gefunden:** die Kennung des Covers stand
  erst als Speicheradresse da. Python gibt die Adresse eines aufgeräumten
  Objekts wieder aus — zwei verschiedene Cover gleicher Größe hätten dieselbe
  Kennung bekommen, und dann wäre das Cover des vorigen Spiels stehen
  geblieben. Jetzt entscheidet der Pfad.

**Der Bericht hat das letzte Build nicht gesehen — und das war der Befund.**

- Nach Build 244 lief wieder ein `--bench` auf dem Gerät. `karte_mit_schatten`
  stand darin mit **8,840 ms** — minimal *über* den 8,295 ms davor, obwohl
  dieselbe Messung am PC für denselben Schritt 2,71 → **0,66 MB** gefüllte
  Bytes zeigt.
- **Der Grund ist der Prüfstand, nicht das Build.** Der Abschnitt, der die
  Füllaufrufe zählt, schiebt bei *jedem* Aufruf ein Cover unter — und die
  Aussparung aus Build 244 greift ausdrücklich nur, wenn **keines** da ist.
  Gemessen wurde also zweimal derselbe Weg, und der Unterschied war Rauschen.
  Dasselbe Muster wie schon zweimal vorher: **der Prüfstand ist blind, wo er
  keine Cover hat.**
- Jetzt läuft jede Ansicht **zweimal**: einmal mit Cover, einmal mit
  übersprungenem Cover — so, wie es sich beim Schnellscrollen verhält. Die
  Kontrolle hängt dabei an keiner Uhr: greift die Aussparung, zählt die Karte
  rund **174.000** gefüllte Punkte; greift sie nicht, rund **678.000**.

**Drei Zahlen, die der Bericht bisher nicht hergab.**

- **Der größte Posten steht jetzt neben dem, was seine Fläche erklärt.** Für
  die Cover-Karte sind das 2.587 Zeilen und 0,70 MB — nach dem Kostenmodell
  des Geräts knapp 3 ms, gemessen 8,84. **Die Lücke ist größer als alles, was
  Build 244 herausgeholt hat**, und sie steht da, bevor jemand sie
  wegoptimiert.
- **Die Zeilenhervorhebung** (`853x39`, 2,146 ms in *jedem* Schritt) liegt
  unter beiden Schwellen, ab denen das Füllen nach C geht — bleibt also in
  Python. Diese Entscheidung war nie gemessen: geprüft waren 2.400 Punkte
  (gleich teuer) und 16.384 (C klar besser, aber aus einem anderen Grund).
  Dazwischen stand nichts. Jetzt werden die Maße der echten Aufrufer
  gemessen, und **danach** wird die Schwelle gesetzt.
- **Der kalte Fall** stand mit 309 ms, davon 89 dekodieren, 47 verkleinern —
  und **173,6 ms „Rest"**, mehr als die beiden benannten zusammen. Dass die
  Miniaturen in einem eigenen Thread *je Cover* gepackt und geschrieben
  werden, während daneben gezeichnet wird, erklärt genau so einen Rest. Beides
  wird jetzt gezählt und getrennt ausgewiesen — das Wegschreiben
  ausdrücklich **nicht** abgezogen, denn es läuft parallel.

Dieses Build macht keinen Zeichenweg schneller. Es macht drei Stellen
messbar, an denen bisher geraten werden musste.

**Scrollen: der größte Posten des Flips fiel für nichts an — 3,21 → 1,91 MB.**

- Ein Scrollschritt in der Liste kopierte **3,21 MB** auf den Schirm, und
  **2,69 MB davon waren die Boxart-Spalte als ein einziges Rechteck** — 84 %.
  Eingetragen wurde sie, *bevor* das Panel gezeichnet war: vorher weiß
  niemand, was es anfassen wird.
- **Seit Build 244 stimmt das nicht mehr.** Dort wird beim Schnellscrollen die
  Fläche des Cover-Kastens ausgespart — 697×729, rund 2,0 MB — weil dort schon
  das Richtige steht. Mitkopiert wurde sie trotzdem, jeden Schritt.
- Jetzt sagt das Panel selbst, was es beschrieben hat: die vier Streifen um
  den Kasten herum statt der ganzen Spalte. Gemessen **3,21 → 1,91 MB** je
  Schritt (−40 %), nach dem Kostenmodell des Geräts rund **2,6 ms** von
  einem 47,7-ms-Schritt.
- **Der Anfangsbuchstabe gehört dazu**, und das ist die Stelle, an der es
  schiefgehen konnte: er liegt mitten im ausgesparten Kasten und wird seit
  Build 247 mitgezeichnet. Fände seine Zelle sich nicht in der Meldung,
  bliebe auf dem Schirm der alte Buchstabe stehen, während im Puffer der neue
  steht — genau die Sorte Rest, die dieses Projekt fünfmal gejagt hat.
- Mit Cover bleibt es bei der ganzen Spalte: dort kommt das Bild hinein, und
  das wechselt ohnehin. Und meldet das Panel nichts, bleibt es ebenfalls bei
  der ganzen Spalte — **ein unbekannter Bereich muss immer der ganze sein.**

**Die Vsync-Zahl hat sich selbst widersprochen.**

- Im Bericht standen zwei Werte für dieselbe Sache: Abschnitt B sagte „das
  Warten kostet 16,7 ms", Abschnitt H.3 nannte 3,26 ms. **Beide waren richtig
  gemessen** — und beide sind Artefakte dessen, was *davor* lief.
- Das Warten ist, was vom Bild noch übrig ist: zwischen 0 und einer ganzen
  Bildperiode. Abschnitt B kopiert vorher 7,9 MB, und das dauert fast genau
  ein Bild → danach wird fast ein ganzes Bild gewartet, der **schlechteste**
  Fall. H.3 hat nur gewartet, ohne etwas dazwischen → zwei Wartevorgänge
  liegen genau ein Bild auseinander, der zweite kehrt sofort zurück, der
  **beste** Fall.
- H.3 misst jetzt mit **verteilter Phase** (24 Proben, wechselnde Vorarbeit)
  und nennt kleinsten, mittleren und größten Wert — und aus dem größten die
  **Bildperiode**, denn länger als ein Bild kann niemand warten. Das ist
  zugleich die Probe auf die Messung selbst. Abschnitt B sagt jetzt
  ausdrücklich „schlechtester Fall" und verweist auf H.3.

**Und die Frage, welche Funktionen überhaupt kein Test anfässt.**

- Zweimal in zwei Tagen hat dieselbe Lücke zugeschlagen: `scan_games()` war
  halb umgebaut und hätte einen Absturz geworfen, und die Ziehung blieb
  stehen, weil ein Aufruf blockiert. **Beide hätte eine Liste gefunden.**
- Der erste Entwurf dieser Liste hat **beide Anlassfälle durchgelassen**: er
  suchte die Namen im Text der Tests, und dort stehen sie reichlich — nur
  gerufen wurde die echte Funktion nie (einmal nur beschrieben, einmal durch
  eine Attrappe ersetzt). Gemessen wird jetzt, **was wirklich läuft**: jede
  Testdatei läuft unter einem Profiler, aufgeschrieben wird jede betretene
  Funktion.
- Das Ergebnis: **1279 Funktionen im Programm, 754 von der Suite betreten —
  59 %.** Und oben auf der Liste der ungeprüften stand
  `_refresh_system_category` mit **35 Aufrufstellen** — die Funktion, die nach
  *jedem* Umschalter im Systemmenü die Beschriftungen neu baut. Sie hat dort
  schon einmal versagt (v1.73 traf die falsche Kategorie). Dafür gibt es
  jetzt einen Test.
- Auch die Gewichtung war erst falsch: global gezählt stand `sagen` aus einem
  Diagnoseskript mit 96 oben. Gezählt wird jetzt je Datei.

**Die Erfolgs-Einblendung darf jetzt hin, wo du sie willst.**

- Sie stand fest **oben rechts**. Jetzt steht im Backend direkt unter
  ihrem Schalter eine eigene **Ecke** — vier zur Wahl, Vorgabe bleibt
  oben rechts, wer den Schalter nie anfasst merkt nichts.
- Legst du sie **links** hin, kommt sie auch von links herein und trägt
  den Farbbalken an der linken Kante. Eine Karte, die nach rechts
  zeigt und von links kommt, sieht man sofort als falsch, auch wenn man
  nicht sagen kann, woran es liegt.
- Sie hat eine **eigene** Ecke, unabhängig von Auswahl-Karte und
  Erfolgs-Wand. Wer sie bewusst auf die Karte legt, darf das — **eine**
  Ausnahme bleibt: liegt sie in derselben Ecke wie die *Wand*, weicht
  sie ihr aus. Die Wand ist hoch, und die Einblendung mitten darauf
  wäre unlesbar. Bis Build 254 galt dieses Ausweichen pauschal; jetzt
  nur noch bei gleicher Paarung, sonst nähme eine Regel dir die Wahl
  wieder weg.

**Die sichtbaren Zeilen der Erfolgs-Wand gehen beim Spielwechsel nicht
mehr verloren.**

- **Was es für dich hieß:** du stellst die Wand ein — Größe, Kacheln je
  Zeile, sichtbare Zeilen —, wechselst im laufenden Frontend das Spiel,
  und die Begrenzung ist weg: die Wand steht wieder in voller Höhe da und
  läuft nicht. Es sah aus, als würde das Backend nichts speichern.
  **Gespeichert war es immer** — es wurde nur nicht angewendet.
- **Die Ursache ist eine Reihenfolge, nicht eine Einstellung.** Die Höhe
  des Fensters wird aus der tatsächlichen Höhe einer Kachel gerechnet.
  Gemessen wurde sie aber, **während die Wand noch ausgeblendet war** —
  und ein ausgeblendetes Element hat keine Größe, da kommt 0 zurück. Also
  griff der Zweig „keine Begrenzung". Beim Verlassen eines Spiels wird
  die Wand geleert, also ausgeblendet; beim nächsten Spiel wurde im
  ausgeblendeten Zustand gemessen. Verstellte man den Regler dagegen bei
  *laufendem* Spiel, wirkte er sofort — die Wand war ja schon sichtbar.
  Genau diese Mischung ließ es nach einem Speicherfehler aussehen.
- **Jede einzelne Zeile war richtig, nur ihre Reihenfolge nicht** — und
  eine Textsuche hätte das nie gefunden. Der Test lädt deshalb das echte
  Overlay-Skript und schickt die Ereignisse in derselben Folge hinein wie
  der Server, mit **einer** nachgebildeten Browser-Regel: ausgeblendet
  heißt Größe 0. Gegengeprüft an der **ausgelieferten Datei aus Build
  254**, auf der er rot ist — ein Test, der auch auf dem kaputten Stand
  grün wäre, prüft nichts.

**Die Erfolgs-Wand ist jetzt gleich beim Spielstart da — und läuft auf
Wunsch durch.**

- **Der Fehler, und er lag nicht im Overlay:** bei einem Spiel, in dem du
  **noch keinen Erfolg** hast, erschien die Wand überhaupt nicht — und
  beim nächsten Start dann doch. Der Wächter, der die Erfolge beobachtet,
  startete nur, wenn er die RA-Spielnummer **schon kannte**, und die kam
  allein aus der Liste der Spiele, mit denen du *schon einmal zu tun
  hattest*. Ein völlig neues Spiel steht da nicht drin. Sobald ein Erfolg
  fiel, stand es drin — daher das „erst beim nächsten Start".
- **Behoben an der Wurzel:** der Wächter startet jetzt, sobald
  RetroAchievements eingerichtet ist, und **sucht die Nummer selbst** —
  erst in der Fortschrittsliste (liegt ohnehin vor), dann im RA-Katalog
  des Systems. Der Katalog wird **dauerhaft gemerkt**, ein Abruf je
  System statt je Spielstart: die RA-Doku sagt dazu ausdrücklich „cache
  aggressively". Gesucht wird **im Hintergrundfaden** — ein Spielstart
  wartet darauf nicht.
- **Sichtbare Zeilen:** bei 98 Erfolgen und 12 Kacheln je Zeile sind das
  9 Zeilen, auf 1080p eine halbe Bildschirmhöhe. Neuer Regler im Backend:
  auf 0 bleibt alles wie bisher, auf 2 bis 20 ist nur dieser Ausschnitt
  zu sehen und die Wand **läuft langsam von oben nach unten durch**, hält
  oben und unten kurz an und kehrt um.
- **Der Fall, auf den es dabei ankommt:** schaltest du während des
  Durchlaufs einen Erfolg frei, liegt die Kachel womöglich gerade
  *außerhalb* des Ausschnitts — und genau das Aufblitzen ist der Reiz der
  Wand. Sie **fährt deshalb zu der Kachel und bleibt drei Sekunden dort**,
  bevor es weitergeht.
- **Der Spieltitel lässt sich abschalten**, Schalter im Backend. Aus heißt:
  die ganze Titelzeile weg, Stern und Spielzeit inbegriffen — nur den Text
  zu leeren ließe eine Lücke und einen einsamen Stern stehen.

**Die Erfolgs-Wand: alle Erfolge des laufenden Spiels als Raster.**

- Nach einem Screenshot gebaut: rechts im Bild eine Wand aus
  RA-Erfolgs-Icons, die freigeschalteten in Farbe, die übrigen ausgegraut,
  darüber **„74 / 98"**, die Punkte und ein Fortschrittsbalken. Im Backend
  einzuschalten, mit eigener Ecke und Kacheln-je-Zeile. **Vorgabe aus** —
  sie belegt Platz.
- **Und das ist der eigentliche Reiz:** schaltest du einen Erfolg frei,
  **blitzt genau die eine Kachel auf** und schlägt von grau auf Farbe um.
  Man sieht, welche es war. Sonst wäre die Wand nur eine Tabelle.
- **Die Daten waren schon da.** Der Abruf, der die neuen Erfolge erkennt,
  holt ohnehin die *komplette* Liste des Spiels — er wurde bisher nur für
  die Differenz benutzt. Hinzu kommt eine Weitergabe, **kein zweiter
  Netzzugriff**. Geschickt wird nur, wenn sich wirklich etwas geändert hat.
- **Ausgegraut wird mit einem Filter, nicht mit zweiten Bildern.**
  RetroAchievements hat zwar eigene „lock"-Icons, aber derselbe farbige
  Icon plus `grayscale()` gibt denselben Look — ohne eine zweite
  Download-Sorte und ohne Abhängigkeit von einer Namenskonvention, die ich
  nicht nachgeprüft habe.
- **Der eine echte Haken, und er ist gedrosselt:** beim allerersten Mal
  müssen ~98 Icons von RetroAchievements geholt werden. Das läuft in einem
  **eigenen Faden**, zwei auf einmal, mit einer halben Sekunde Pause — rund
  25 Sekunden im Hintergrund, und der Abruf, der die neuen Erfolge erkennt,
  hängt dabei nicht. Danach liegen die Icons dauerhaft auf der Karte.
- Drei Fälle, die leicht vergessen werden und abgesichert sind: ein Overlay,
  das sich **mitten im Spiel neu verbindet**, bekommt die volle Wand sofort
  (sie geht im Begrüßungspaket mit); nach der Rückkehr ins Menü wird sie
  **geleert**, statt als hängengebliebenes Bild stehenzubleiben; und beim
  ersten Anzeigen blitzen **nicht** alle 74 schon freigeschalteten Kacheln
  nacheinander auf.

**Die Erfolgs-Einblendung im OBS-Overlay ist jetzt ein Moment.**

- **Mehrere Erfolge hintereinander gehen nicht mehr verloren.** Bisher
  überschrieb der zweite Toast den ersten und setzte den Timer neu — bei
  einem Schub sah man *einen* davon. Jetzt werden sie nacheinander gezeigt,
  und daneben steht, wie viele noch warten („+3 weitere").
- **Die Punkte zählen hoch**, von 0 auf den Wert in 600 ms und am Ende
  langsamer werdend. Die Zahl stand schon immer im Ereignis — sie
  heraufzuzählen zieht das Auge dorthin, wo sie steht.
- **Der Einblend-Moment selbst:** die Karte federt zurück statt linear
  anzukommen, das Badge dreht sich einmal aus der Tiefe herein, und ein
  Lichtstreifen läuft quer darüber. Wer im System „weniger Bewegung"
  eingestellt hat, bekommt den schlichten Weg von vorher.
- **Und der Fehler, der dabei fast passiert wäre:** beim zweiten Erfolg
  wäre gar keine Animation gelaufen, weil die CSS-Klasse schon dran ist.
  Dasselbe Problem hat die Hauptkarte mit ihrer `flash`-Klasse schon
  einmal gelöst — derselbe Weg, und der Test hält ihn fest.
- **Keine Änderung an der Datenleitung.** Dasselbe Ereignis, dieselben vier
  Felder, derselbe Badge-Zwischenspeicher. Das Overlay läuft unverändert
  mit jedem bestehenden Frontend, und man kann es im Browser ansehen, ohne
  das Frontend neu zu starten.

**Das Messwerkzeug hat sich selbst in die Irre geführt.**

- Aus dem Log zwei Zeilen zu **demselben** Zeichenschritt:

  ```
  PERF split: bg=0 restore=3 rows=9(17) art=107 flip=16 ms
  RUCKLER:   142 ms busy (... restore=0 rows=9 art=0 flip=16 ...)
  ```

  **107 gegen 0, und 3 gegen 0.** `draw_page_items()` hat am Ende zwei
  Zähler auf null gesetzt — nachdem die PERF-Zeile sie benutzt hatte, aber
  *bevor* die Ruckler-Zeile sie liest. Der größte Posten des Schritts stand
  damit als **0** da und versteckte sich in `zeichnen=142`.
- **Was das gekostet hat:** ich habe aus „art=0" geschlossen, die
  Coverarbeit könne es nicht sein, und bin über vier Vermutungen gelaufen —
  Rückkopplung beim Überspringen, falscher Cache-Schlüssel, fehlende
  JPEG-Miniaturen. Dann meldete die Bilanzzeile **100 % Treffer** und die
  PERF-Zeile daneben 107 ms Coverarbeit. Es war von Anfang an das Cover.
- **Und es ist eine Wiederholung.** Build 193 hat genau diese Klasse Fehler
  schon behoben, damals andersherum: die Posten behielten einen *alten*
  Wert. Im Docstring steht seitdem der Satz, der auch jetzt gilt — *„Ein
  Messwerkzeug, das plausibel aussieht und nicht stimmt, ist schlimmer als
  keines."*
- Genullt wird jetzt an **einer** Stelle, und die Posten **summieren** sich
  innerhalb einer Aktion. Damit ist auch die zweite Unmöglichkeit weg:
  `flip=16 (davon vsync=53)` — das Warten kam als Summe über den Schritt,
  `flip` war der letzte Aufruf.

**`gamelist.xml` gab es schon — dafür drei echte Lücken.**

- Die Quelle liest das Frontend seit Build 188. **Hier wird nichts doppelt
  gebaut**; gefunden habe ich beim Nachsehen aber einen Fehler, der seit
  damals drin war:
- **Der Entwickler-Filter war für halbe Sammlungen blind.** Die Quellen
  benutzen zwei Namen für dieselbe Sache — `gameinfo.tsv` schreibt
  `developer`, `gamelist.xml` und die `.mra`-Dateien schreiben
  `manufacturer`. Gefiltert wurde nur nach `developer`. Wer seine Metadaten
  aus einer gamelist bezieht, hatte den Filter **dauerhaft leer**, und in
  **Arcade** ebenfalls — angezeigt wurde der Hersteller die ganze Zeit. Das
  sieht nach „keine Daten" aus und nicht nach einem Fehler, und genau
  deshalb hat es nie jemand gemeldet.
- **Entity-Bomben werden abgewiesen.** Der XML-Leser der Standardbibliothek
  holt keine fremden Dateien nach, expandiert aber *interne* Entities: zehn
  verschachtelte werden beim Einlesen zu einem Gigabyte Text. Auf einem
  Gerät mit 1 GB RAM ist das Frontend dann weg. Niemand baut so eine Datei
  versehentlich — aber eine `gamelist.xml` kommt aus dem Verzeichnis des
  Nutzers, und der ganze Rest des Lesers ist genau darauf gebaut.

**NFC-Tags: Zaparoo wird erkannt, gestartet, und sagt dir den Befehl.**

- Neuer Punkt im Systemmenü, und die **Beschriftung nennt den Stand** —
  installiert, Dienst eingetragen, läuft. Dazu ein Bildschirm, der die
  zuletzt gespielten Spiele zeigt und für das gewählte den einen Befehl
  nennt, den du in der Zaparoo-App auf einen Tag schreibst:
  `**launch:/media/fat/games/SNES/Mario.sfc`
- **Gestartet wird über den vorhandenen Skript-Weg**, nicht über einen
  eigenen — dasselbe wie bei `update_all`.
- **Geschrieben wird nichts.** Nicht in `/media/fat/zaparoo` (dort liegen
  Konfiguration und Zuordnungen eines fremden Programms — dieselbe Haltung
  wie bei `/media/fat/docs` und MiSTers Favoritendatei), und Zaparoos
  Protokoll wird nicht ausgewertet. Tags beschreibt man mit der App am
  Telefon; dort fehlt nur die eine Zeile, und die steht jetzt hier.
- Der alte Name **TapTo** zählt mit — wer von damals kommt, hat das Skript
  noch so liegen.

**Und nach einem eingesteckten Stick wird nur noch das Geänderte gelesen.**

- Seit Build 213 meldet das Frontend eine Speicher-Änderung — einmal, und
  dann war die Meldung weg. Wer sie verpasst hatte, musste „Spieleliste neu
  einlesen" nehmen: den vollen Scan über **alle** Systeme, bei 30.000
  Spielen Minuten, für eine Änderung an **einem** Ordner.
- **Die Mechanik dafür lag seit Build 248 fertig da und hat nie jemand
  benutzt.** `scan_games()` vergleicht die Signatur je System und liest
  alles Unveränderte aus dem Cache — aber jeder Rescan-Weg im Frontend
  setzt `force=True`, und das schaltet genau diesen Zweig ab.
- Jetzt merkt sich das Frontend den Grund, und im Systemmenü erscheint
  **dann** ein zweiter Punkt direkt über dem vollen Neueinlesen: *„Nur das
  Geänderte nachlesen (USB: +usb0)"*. Er arbeitet ohne `force`. Beide Wege
  bleiben — der eine schnell, der andere gründlich.
- Die Meldung sagt außerdem, **was** dazukam (USB, Netzlaufwerk, Speicher)
  statt nur „usb0". Zu **physischen Discs**: MiSTer unterstützt keine
  optischen Laufwerke. Ein USB-Laufwerk mit CD erscheint wie jeder andere
  USB-Datenträger, und eine Spiele-CD liegt ohnehin als Abbild auf der
  Karte — da gibt es nichts eigenes zu erkennen, und mehr zu behaupten wäre
  erfunden.

**Die Hauptseite ist jetzt deine.**

- **Systemmenü → Verhalten & Optionen → „Hauptseite: Kategorien
  sortieren und ausblenden".** Links/Rechts blendet eine Kategorie ein
  oder aus, Enter nimmt einen Eintrag auf — dann verschiebt Hoch/Runter
  ihn, und man sieht ihn wandern. Die Nummer links sagt, wie weit man
  gekommen ist.
- **„System" steht nicht in der Liste**, und das ist Absicht: es bleibt
  immer sichtbar und immer zuletzt. Wer es ausblenden könnte, käme an
  die Einstellungen nicht mehr heran — und um die Datei von Hand zu
  löschen, bräuchte man SSH. Auch eine von Hand verstellte Datei kann es
  nicht.
- **Eine neu hinzugekommene Kategorie bleibt sichtbar** und landet am
  Ende, vor „System". Sie verschwindet nicht, nur weil sie in der
  gespeicherten Reihenfolge noch nicht steht.
- Angewendet wird das an **einer** Stelle, am Ende des
  Kategorienaufbaus. Die Reihenfolge entsteht dort an zehn verteilten
  `insert()`/`append()`-Stellen; die einzeln umzubauen wäre zehnmal
  dieselbe Fehlergelegenheit gewesen.
- **Und die Stelle, an der es still kaputtgegangen wäre:** nach jedem
  Favoriten-Druck und nach jedem Spiel setzen zwei Auffrisch-Funktionen
  „Favoriten", „Zuletzt gespielt" und „Weiterspielen" mit einem harten
  `insert(0, …)` zurück an den Anfang — ausdrücklich, um nicht alles neu
  bauen zu müssen. Ohne einen Aufruf dort hätte die Einstellung weiter
  in der Datei gestanden und wäre auf dem Schirm nach dem ersten Toggle
  verschwunden.

**Gemerkte Filter dürfen jetzt heißen, wie du willst.**

- Die Zeile aus Build 143 bleibt **ein** Tastendruck, Name automatisch
  („SNES / Platform / 1990-1994"). Darunter steht neu **„…oder mit
  eigenem Namen merken"** — und bei einer schon gemerkten Kategorie
  **„Diese Kategorie umbenennen"**.
- Getippt wird mit dem **Buchstabenwähler aus der Suche**, vorbelegt mit
  dem automatischen Namen: zweimal drücken behält ihn. Hier habe ich
  mich selbst korrigiert — im Kopf der Filterdatei stand seit Build 143,
  ein Namenswähler wäre „drei Bildschirme für etwas, das sich von selbst
  ergibt". Der erste Teil stimmt weiter. Der zweite war falsch: der
  Wähler existiert seit Build 88, samt Zeichnen für Röhre *und* HDMI.
  Herausgezogen statt neu gebaut sind es rund zwanzig Zeilen.
- **Umbenennen ändert nur den Namen** — Bedingung und Quellkategorie
  bleiben, die Kategorie zeigt weiter dieselben Spiele und bleibt
  aktuell. Ein vergebener Name wird abgewiesen *und gemeldet*: der Name
  ist der Schlüssel, über den das Frontend die Kategorie wiederfindet.

**`update_all` sagt jetzt, was es geändert hat.**

- Vor dem Start wird aufgeschrieben, welche `.rbf`-Dateien in den
  Core-Ordnern liegen, danach wird nachgesehen. Der Unterschied erscheint
  sofort in drei Gruppen: **Neu**, **Weg**, **Aktualisiert**
  (`20260603 -> 20260915`). Danach bleibt der Bericht als Menüpunkt
  erreichbar; gibt es keinen, erscheint der Punkt gar nicht.
- **„Weg" steht direkt nach „Neu" und nicht am Ende.** `update_all`
  räumt alte Cores weg, und ein verschwundener Core ist genau das, was
  man wissen will, wenn ein Spiel danach nicht mehr startet.
- **Gelesen wird kein Protokoll von `update_all`.** Verglichen wird die
  Karte mit sich selbst. Ein Logleser hinge am Zeilenformat einer
  fremden Datei — dieselbe zweite Quelle der Wahrheit, die die
  Core-Verwaltung ausschließt. Eine Netzabfrage „gibt es Updates?" gibt
  es weiterhin bewusst nicht.
- Hat sich nichts geändert, sagt das Frontend auch das. Ohne diese
  Auskunft steht man vor dem alten Bild und weiß nicht, ob der Lauf
  durch ist.

**Und die Buchstaben beim Schnellscrollen sind raus.**

- Auf Wunsch, wörtlich: „nimm bitte die Buchstaben in der listen ansicht
  raus ich finde das blöd das die angezeigt werden wenn ich nach unten
  mit gedrückter taste mit angezeigt werden!"
- Sie waren Build 243, und die Begründung damals war nicht falsch, aber
  sie war **meine**: beim Scrollen steht der Titel ohnehin in der
  markierten Zeile, und wer die Liste bedient, liest dort. Ein großes
  Zeichen, das bei jedem Schritt wechselt, ist dann Unruhe und kein
  Hinweis.
- **Kein Schalter, sondern weg** — ein abschaltbarer Buchstabe hätte
  drei Dinge behalten müssen, die auch jeden kosten, der ihn aus hat:
  ein Zeichen je Scrollschritt, ein zusätzliches Rechteck im Flip
  (Build 249 musste seine Zelle gerade erst eintragen, weil sie mitten
  in der ausgesparten Kastenfläche liegt), und einen Menüpunkt für
  etwas, das niemand sucht.
- Gemessen: der Flip in der Listenansicht geht von **1,91 auf 1,79 MB**
  je Scrollschritt, und in der Boxart-Spalte wird beim Schnellscrollen
  jetzt **gar nichts** mehr geschrieben.

**Und ein Test, der sein Urteil unter Last gewechselt hat.**

- `test_cover_panel.py` prüfte mit einer **Stoppuhr**, dass zwei
  Zeichenwege schneller sind als ihre Vorgänger. Im Suite-Durchlauf
  wurde er rot („getrennt 0,640 ms, zusammen 0,760 ms") — allein
  gelaufen grün, auch mit sechzig Vorläufern. Dieselbe Zusage war
  schon **zweimal** nachgebessert worden (Minimum statt Mittelwert,
  dann 15 Runden statt 5); eine dritte Nachbesserung wäre nur ein
  Aufschub gewesen.
- Gezählt wird jetzt, **was die Optimierung wirklich tut**: Zeilen und
  Bytes am Bildpuffer, ganze Zahlen, auf jedem Gerät dieselben. Dass
  weniger Zeilen schneller sind, behauptet der Test nicht mehr — das
  hat das Gerät gemessen (0,000576 ms je Zeile, 2,1 ms/MB).
- **Und das Zählen hat sofort etwas aufgedeckt**, was die Stoppuhr
  verdeckt hatte: beim verkürzten Schatten ist die Zeilen**zahl**
  gleich (945 gegen 945), gespart wird die Zeilen**länge** — 60 gegen
  2838 kB. Beim Zusammenfassen von Karte und Schatten ist es genau
  umgekehrt: die Bytes bleiben gleich, 912 Schleifendurchläufe fallen
  weg. Zwei verschiedene Ersparnisse, und die Uhr hatte beide zu
  „schneller" verrechnet.
- **`VORSCHAU.md`** stand noch auf v3.2 und ist jetzt ein schlanker
  Verweis auf README, Handbuch und Changelog. Die Datei bleibt, damit
  alte Verweise aus Foren nicht ins Leere laufen.

**Die Speicherspitze beim Rescan: 55 → 24 MB bei 50.000 Spielen.**

- Gemessen war das schon lange, nur nie angegangen: im Betrieb kostet ein
  Spiel rund **500 Byte** — 50.000 ROMs sind 24 MB, auf einem Gerät mit 1 GB
  nichts. Beim **Rescan** waren es aber **1158 Byte je Spiel**, weil der alte
  Baum noch im Speicher lag, während der neue entstand, und obendrauf kam der
  Pickle-Puffer zum Wegschreiben.
- **Zwei Änderungen, beide klein:** der alte Baum wird freigegeben, *bevor*
  der neue gebaut wird (das sind 36 %), und der Cache wird **je System**
  geschrieben statt in einem Stück (zusammen **57 %**).

| 50.000 Spiele | Spitze | je Eintrag |
|---|---|---|
| bisher | 55,2 MB | 1158 B |
| nur die Freigabe | 35,6 MB | 746 B |
| **dazu je System geschrieben** | **23,8 MB** | **498 B** |

- Hochgerechnet: bei 250.000 Spielen **124 statt 290 MB**. Das verschiebt die
  Obergrenze für den größten denkbaren Bestand, und zwar genau dort, wo sie
  wirklich lag — nicht im Ruhezustand, sondern in der Spitze.
- Die Cache-Datei kann jetzt **einzelne Systeme** lesen. Beim inkrementellen
  Rescan (ein System geändert, die anderen nicht) werden nur die
  **unveränderten** aus der Datei geholt; die geänderten sind gerade frisch
  von der Platte gelesen worden und müssen nicht doppelt im Speicher liegen.
- **Deine alte Cache-Datei wird weiter gelesen.** Ohne diesen Rückfall hätte
  jeder nach dem Update einen vollen Scan — bei 30.000 Spielen Minuten, für
  nichts. Beim ersten Schreiben stellt sie sich von selbst um.

**Und etwas Unangenehmes, das dabei herauskam.**

- Die Funktion, die die **ganze Spieleliste** baut, war **halb umgebaut und
  kaputt**: drei Cache-Helfer wurden gerufen, aber nie geschrieben. Der erste
  Aufruf hätte einen `NameError` geworfen — also ein Frontend ohne
  Spieleliste.
- Es ist nie ausgeliefert worden (seit Build 230 war `fe/scan.py` in keinem
  ZIP), dein Gerät und dein Repo waren nie betroffen. Aber **gefunden hat es
  niemand**, und der Grund ist der eigentliche Befund: **kein einziger Test
  hat `scan_games()` jemals aufgerufen.** Die 124 Prüfungen der Suite gingen
  an der zentralsten Funktion des Programms vorbei.
- Der erste Test der neuen Datei ist deshalb der billigste: *läuft sie
  überhaupt durch?* Dazu kommen Hin-und-zurück, das teilweise Lesen, die alte
  Dateifassung, fünf Sorten beschädigte Datei und ein abgebrochener
  Schreibvorgang — der darf weder eine `.tmp`-Leiche noch eine halbe
  Cache-Datei hinterlassen.

**Die Ziehung läuft wirklich — Build 246 war kaputt, und zwar an einer
einzigen Zeile.**

Gemeldet wurde: „bei zufallszock höre ich den sound nicht" und „die titel
laufen auch nicht über ein rad oder ähnlichen". **Beides war derselbe
Fehler.** Die Ziehung hat ein Bild gezeichnet und dann *gestanden*, bis man
eine Taste drückte — woraufhin sie als „übersprungen" endete und der Ton
mit ihr. Ursache: `read_action()` ist **ohne Zeitangabe blockierend**, es
wartet auf die nächste Eingabe, egal wie lange. Ich hatte es in der
Warteschleife ohne Zeitangabe gerufen.

- Jetzt wird **gewartet und zugehört in einem Aufruf** — `read_action` mit
  der Restzeit des Bildes als Zeitangabe. Das Rad läuft, und eine Taste
  überspringt weiterhin.
- Dazu eine **Tastensperre von 0,35 s** am Anfang: man kommt auf diesen
  Bildschirm, indem man OK drückt, und dieselbe Taste ist beim ersten Blick
  in die Eingabe noch da. Ohne die Sperre hätte sie die Ziehung sofort
  wieder beendet.
- **Der Prüfstand konnte das nicht sehen**, weil der Test `read_action`
  durch eine nicht-blockierende Attrappe ersetzt hatte. Die Attrappe wirft
  jetzt, wenn sie ohne Zeitangabe gerufen wird — derselbe Fehler kann nicht
  zurückkommen, ohne dass ein Test rot wird.
- **Und ein zweiter, unabhängiger Grund für Stille:** ich hatte den
  Ziehungssound zusätzlich an den Schalter „Navigations-Soundeffekte"
  gehängt. Wer die Klicktöne beim Scrollen abgeschaltet hat — und das tun
  viele — hatte damit auch die Ziehung stumm. Das war meine Zutat und
  falsch: es gibt jetzt **einen** Schalter für das ganze Feature, die Dauer
  der Spannungsphase.
- `_play_ducked_sfx` kehrte bisher **stillschweigend** zurück, wenn gar keine
  Klangdatei da war. Jetzt steht eine Zeile mit beiden gesuchten Pfaden im
  Log. Dazu eine Probe, die die ganze Kette durchgeht und am Ende einmal
  abspielt: `python3 /media/fat/frontend/sound_probe.py`.

**Das Wegschreiben der Miniaturen belegte beide Kerne.**

- Abschnitt B des Bench sagt es in einer Zeile: **590 ms Packen und Schreiben
  je Scrollschritt**, bei einem Schritt von 294 ms. Über 60 Schritte sind das
  35 Sekunden Hintergrundarbeit in knapp 18 Sekunden Messzeit — auf einem
  Gerät mit **zwei** Kernen. Damit ist der unbenannte „Rest" von 156,9 ms
  erklärt: es ist die Rechenzeit, die der Zeichenschleife fehlt.
- Grund war **ein eigener Thread je Cover**. Die Begründung im Quelltext
  lautete, das passiere „ohnehin nur bei einem echten Fehltreffer, nicht bei
  jedem Scrollschritt" — die Zahl widerlegt das: **44 Schreibvorgänge in 60
  Schritten.**
- Jetzt gibt es **eine Warteschlange und einen Arbeitsfaden**. Damit belegt
  das Wegschreiben höchstens einen Kern und lässt den anderen dem Zeichnen.
  Die Schlange ist nach **Bytes** begrenzt (24 MB), und läuft sie über, fällt
  der **älteste** Eintrag heraus — erlaubt, weil der Festplatten-Cache reine
  Optimierung ist: ein verworfener Eintrag heißt nur, dass dieses Cover beim
  nächsten Vorbeiscrollen noch einmal gerechnet wird.
- „Miniaturen vorbereiten" geht **nicht** über die Schlange, sondern weiter
  direkt und synchron. Dort darf nichts verworfen werden — das ist der Zweck
  des Durchlaufs.

**Die Eckenrundung war der ungeklärte Rest.**

- Abschnitt K wies bei *jedem* Kartenaufruf rund **5 ms** aus, die die Fläche
  nicht erklärt — und zwar **unabhängig von der Kartengröße** (Liste 5,40 ms,
  Galerie 4,93 ms, bei dreifach verschiedener Fläche). Ein fester Preis je
  Aufruf also, kein Flächenproblem.
- Die Spur stand im selben Bericht: dasselbe Maß kostet als `rect_rounded`
  2,036 ms und als `rect` nur 0,860 — **die Rundung allein 1,18 ms.** Ein
  Kartenaufruf sammelt rund 21 schmale Streifen für die vier Ecken, und die
  liefen alle in Python: 33 Zeilen, ein paar tausend Punkte — unter **beiden**
  Schwellen, ab denen das Füllen nach C geht.
- Es gibt jetzt eine **dritte Schwelle: die Zahl der Rechtecke.** Auch die
  ist gemessen und nicht geschätzt — Abschnitt I.3 sagt seit Build 220:
  „Rahmen aus 4 Balken: Python 6,441 ms, C 0,764 ms, 8,4x". Vier Streifen, von
  denen einzeln keiner eine Schwelle erreicht, und C ist achtmal schneller.
  Ab vier Rechtecken geht ein Bund deshalb nach C. Gemessen am Prüfstand:
  **21 Python-Streifen je Kartenaufruf → null.**

**Der kurze Weg griff nur in einem Drittel der Schritte.**

- Die Kontrollzahl aus Build 245 hat beim ersten Lauf geliefert: 531.383
  gefüllte Punkte, wo 174.240 (greift) oder 710.410 (greift nicht) zu
  erwarten waren. Über Punkte **und** Zeilen gerechnet unabhängig dasselbe:
  **33,4 % bzw. 33,3 %.**
- Grund war der **Anfangsbuchstabe**: er stand im Vergleich, und in einer
  echten Arcade-Liste wechselt er oft („1942", „1943", „Aero Fighters",
  „Alien Syndrome"). Auf dem Prüfstand hießen alle Einträge „Spiel
  000…059" — dort war er immer derselbe, und deshalb sah die Messung
  perfekt aus. **Dieselbe Blindheit wie zuvor, nur eine Ebene höher: die
  Testdaten waren zu gleichmäßig.**
- Jetzt gehört der Buchstabe nicht mehr in den Vergleich — er wird auf dem
  kurzen Weg **mitgezeichnet**. Das darf er, weil Text mit Hintergrundfarbe
  seine eigene Zelle mitmalt und die Zelle für jeden Buchstaben dieselbe
  ist. Kosten: **ein Zeichen** statt der ganzen Karte.
- Gemessen im härtesten Fall (Buchstabe wechselt in *jedem* Schritt):
  gefüllte Bytes **2,86 → 0,82 MB**, also derselbe Wert wie bei
  gleichbleibendem Buchstaben. Der kurze Weg greift jetzt in jedem Schritt.

**Zufalls-Zock: die Ziehung läuft jetzt, mit Ton.**

- Beim Ziehen laufen die Titel wie auf einem **Rad** über den Schirm — immer
  langsamer werdend — und dazu läuft ein **Ziehungssound**. Danach stehen die
  drei Spiele da. Einstellbar unter *System → Verhalten & Optionen → „Ziehung
  Spannung“*: `aus / 1,0s / 2,0s / 3,0s / 5,0s`, Standard 2 Sekunden.
- **Warum das eine Einstellung ist und kein fester Wert:** das Ziehen selbst
  dauert nichts — drei Spiele aus einer gemischten Liste zu nehmen ist eine
  Listenoperation. Zeit brauchen nur die drei Cover, und die liegen bei warmem
  Zwischenspeicher in Millisekunden da. Ein Sound „bis die Spiele erscheinen“
  wäre nach einem Wimpernschlag abgebrochen. Die Spannungsphase ist deshalb
  **bewusst Wartezeit** — und `aus` stellt genau das Verhalten von vorher
  wieder her.
- Die Cover werden **während** der Phase geladen, nicht danach. Sie kostet
  also nur, was über die Ladezeit hinausgeht.
- **Jede Taste überspringt** die Ziehung — und wird dabei verbraucht, damit
  ein gehaltener OK-Knopf nicht gleich ein Spiel startet.
- Der Klang kommt aus `sfx/zufall_ziehung.mp3` und lässt sich durch eine
  eigene MP3 unter demselben Namen ersetzen. Fehlt die Datei, erzeugt das
  Frontend einen Ersatzklang — stumm bleibt die Ziehung nie. Steht
  „Navigations-Soundeffekte“ auf AUS, läuft sie ohne Ton.

**Zwei Dinge, die beim Bauen aufgefallen sind.**

- **Der Sound hätte in den Auswahlbildschirm hineingespielt.** Die MP3 ist 7,9
  Sekunden lang, die Phase dauert eine bis fünf. Die bisherigen Wege spielen
  einen Klang immer **bis zum Ende** — es gab gar keine Möglichkeit, einen
  abzubrechen. Jetzt gibt es sie, und sie muss den Fall abfangen, dass
  abgebrochen wird, **bevor** der Klang überhaupt angefangen hat: er läuft in
  einem eigenen Faden, und bei warmen Covern ist die Ziehung regelmäßig vorbei,
  bevor das Abspielprogramm hochgefahren ist. Ohne diese Vorkehrung fängt der
  Ton genau dann an, wenn er aufhören sollte.
- **Eine Schleife, aus der keine Taste herausführt.** Die Ziehung läuft, bis
  die Uhr abgelaufen ist. Stünde die Uhr still, liefe sie endlos. Gefunden hat
  das der Prüfstand, denn dort **steht** die Uhr still — der Test lief zehn
  Minuten, bis er abgebrochen wurde. Jetzt steht eine Obergrenze für die Zahl
  der Bilder daneben.

**Das Wasserzeichen gibt es nicht — und der Grund gehört dazu.**

Gewünscht war das System-Logo dezent *hinter der Liste*. Dort liegt der
Hintergrund, und den holt der Scrollweg aus seinem Zeilenspeicher zurück —
ein Logo müsste also **in** der Vollbildvorlage stehen, eine je Kategorie,
**8,3 MB das Stück**. Genau diesen Posten hat Build 235 herausgenommen. Das
Systemlogo gibt es außerdem schon dort, wo Platz dafür ist: auf der
Kategorienseite, neben der Liste. Statt dessen der Akzentstrich oben.

**Und ein Fund über das eigene Werkzeug.**

Der Akzentstrich hat **drei Anläufe** gebraucht, und jeder sah beim Hinsehen
richtig aus: einmal lag er im Band der ersten Listenzeile (2617 abweichende
Bildpunkte), einmal richtig — aber er *wanderte*, weil die Listenposition vom
markierten Eintrag abhängt (2737), einmal passte er auf 1080p und lag bei
320×240 zwei Punkte zu tief (160). Gefunden hat alle drei dasselbe Werkzeug,
das jeden leichten Zeichenweg gegen einen vollen Neuaufbau vergleicht.
**Dabei kam heraus, dass der Scrollbalken-Läufer dieselbe Eigenschaft hat** —
mit der alten grauen Farbe fiel das nie auf. Jetzt wird es für alle vier
Auflösungen geprüft.
- **„öffnet nur Zufalls-Zock und bleibt dort stehen"** war kein Fehler der
  Vorführung, sondern ihre **Folge** — und der überraschendste Befund des
  Builds. Der Attract-Modus heißt im Menü „Zufalls-Zock — Spiel ziehen" und
  startet nach voreingestellt 90 Sekunden ohne Eingabe. Die Vorführung läuft
  180 Sekunden und hat ihre eigene Schleife: die Eingabe-Uhr stand danach
  drei Minuten in der Vergangenheit, und der **erste** Leerlauf-Tick nach der
  Vorführung erfüllte die Bedingung sofort. Jetzt wird die Uhr am Ende
  nachgestellt — an einer Stelle, die auch beim Abbruch durch eine Taste
  läuft.

**Und etwas Unangenehmes über die eigene Arbeit.**

- Die Testsuite lief die ganze Zeit **ohne die C-Bibliothek** — also auf
  einem Weg, den der MiSTer nie geht. Die mitgelieferte `libdragend.so` ist
  die ARM-Fassung für das Gerät und lädt auf einem PC gar nicht. **Vier
  Tests** sind daran gescheitert, ohne dass am Frontend etwas falsch war, und
  sie haben es sogar wörtlich gesagt („ohne sie prüft dieser Test nichts") —
  nur hat niemand die Zeile als Befund gelesen. Der Prüfstand nimmt jetzt die
  zur Architektur passende Fassung. **Das ändert am Frontend nichts** und
  gehört hier nur deshalb hin, weil der vorige Build mit vier roten Tests
  ausgeliefert wurde.






---

## v4.7 — der Login-Prompt, große Kacheln, und was Messungen widerlegt haben

Achtzehn Builds seit v4.6. Was man davon merkt, in vier Zeilen:

- Der **Login-Prompt**, der seit Kernel 6.18 immer wieder ins Bild platzte,
  ist gefunden und weg — der Wächter hatte acht einzelne Bildpunkte
  angesehen statt ganzer Zeilen.
- Die **Rasteransicht** zeigt jetzt große Boxart: zehn Kacheln à 270×361
  statt einundzwanzig à 176×235.
- **Frontend beenden** landet nicht mehr blind auf der Konsole, sondern
  übergibt über MiSTers eigenen Befehlskanal — und sagt dir, was zu tun
  ist, falls auch das nicht greift.
- **Schneller** an mehreren Stellen, jede einzelne auf echter Hardware
  nachgemessen: Teilbilder um Faktor 3,3, Miniaturen als JPEG, zwei
  Rechenwege nach C.

Und eine Zeile Selbstkritik, weil sie dazugehört: mehrere dieser Builds
haben Fehler behoben, die ich zuvor selbst eingebaut hatte, weil ich auf
dem Entwicklungsrechner gemessen habe statt auf dem MiSTer. Die
Unterschiede sind dort keine Nuancen — der Bildspeicher des MiSTer ist
beim Lesen etwa hundertmal teurer als normaler Arbeitsspeicher. Der Bench
(`--bench`) misst deshalb inzwischen auch genau diese Stellen.

**Wichtig nach dem Update:** einmal „Miniaturen vorbereiten" laufen
lassen. Die großen Rasterkacheln haben eine neue Größe, und ohne
Vorbereitung lädt das Raster beim ersten Durchblättern nach.


**MiSTers Befehlstabelle löst zwei alte Rätsel auf einmal.**

Sie steht im Programm auf der Karte, und damit ist endlich belegt, was
MiSTer über seinen Befehlskanal annimmt: `fb_cmd`, `video_mode`,
`load_core`, `screenshot`, `scaled`, `volume`, `mute`, `unmute`. **Einen
`menu`-Befehl gibt es nicht** — das OSD lässt sich über diesen Weg also
gar nicht aufklappen. Damit ist geklärt, warum der Menüpunkt „OSD öffnen"
auf diesem Gerät nie zuverlässig sein konnte. `load_core` gibt es aber,
und damit lässt sich das Menü-Core laden — *das* ist MiSTers Menü. Genau so
kommt das Frontend seit langem aus einem laufenden Spiel zurück; es ist
kein neuer Mechanismus, sondern der vorhandene an einer zweiten Stelle.

**Beenden versucht jetzt diesen Weg.** Das Exit-Log zeigte dreimal
eingespeistes F12 und dreimal MiSTers Last bei 6–7 % — die
Tastatur-Einspeisung kommt nicht an, während F12 auf der Tastatur das Menü
sehr wohl öffnet. Nach den drei F12-Versuchen wird deshalb das Menü-Core
geladen und nachgesehen, ob MiSTers Last hochgeht. Kommt das Menü, ist
Schluss; kommt es nicht, bleibt der Hinweis auf der Konsole.

Ausdrücklich ein *Versuch*, keine Lösung mit Ansage: dass `load_core` auch
dann das Menü holt, wenn gar kein Spiel läuft, ist noch nicht gemessen — ich
hatte es schon behauptet und mich dabei auf eine Antwort gestützt, die sich
auf etwas anderes bezog. Schlechter als vorher kann es nicht werden, und
die Log-Zeilen sagen beim nächsten Mal, welcher Fall es war.

**Und „OSD öffnen" kann nicht mehr einfrieren.** Gemeldet: „hört die Musik
auf und das Frontend-Bild bleibt stehen, kein OSD kommt, dann hab ich auf
alle Tasten nacheinander gedrückt und plötzlich öffnet sich das OSD."

Dort stand ein `while True` **ohne jedes Zeitlimit**. Kommt das
eingespeiste F12 nicht an, gibt es kein OSD — und der Prozess wartet für
immer auf eine Rückkehrtaste, mit pausierter Musik und stehendem Bild. Das
„plötzlich" war die erste Taste, die zufällig als Rückkehr zählt. Jetzt
wird *vorher* gemessen, ob das OSD überhaupt kam: kam es nicht, ist das
Frontend sofort zurück und sagt, dass F12 auf der Tastatur hilft. Und die
Warteschleife selbst hat ein Zeitlimit, damit auch ohne Messsignal niemand
mehr festsitzt.

**Die großen Rasterkacheln sind jetzt der Standard** — auf Wunsch fest
übernommen. Bei 1080p sind das 10 Kacheln à 270×361, also 79 % der
Galerie-Größe. Zurück zum alten 7×3-Raster geht es mit
`touch /media/fat/frontend/raster_klein`. Nach dem Umstieg einmal
„Miniaturen vorbereiten" laufen lassen.

---

**Ich habe auf dem falschen Rechner gemessen — das wird hier korrigiert,
und der Bench misst es künftig auf dem Gerät.**

Build 209 hat den Bildwächter von acht Bildpunkten auf zwanzig ganze
Zeilen umgestellt. Die Kosten habe ich auf dem Entwicklungsrechner
ermittelt: 0,013 ms für 150 kB. Im Profillauf auf dem echten Gerät stand
dann **2 Millisekunden je Blick**, zweimal je Scrollschritt. Der
Unterschied ist nicht die CPU, sondern *welcher Speicher*: auf dem PC ist
das ein Feld im normalen Arbeitsspeicher, auf dem Gerät der Bildspeicher —
ungecacht, über den Bus, beim Lesen noch unangenehmer als beim Schreiben.

Abhilfe, ohne an der Erkennung zu sparen: je Blick werden nur vier der
zwanzig Proben angesehen, im Ringverfahren. Jede Probe ist nach fünf
Blicken dran — beim Scrollen also mehrmals pro Sekunde, und der Login-Gruß
steht ja, bis ihn jemand wegwischt. Aus 150 kB je Blick werden 30 kB.

Damit sich das nicht wiederholt, gibt es **Bench-Abschnitt F**: er liest
dieselbe Byte-Menge einmal aus dem Arbeitsspeicher und einmal aus dem
Bildspeicher, nennt den Faktor dazwischen und dann die Kosten eines echten
Wächter-Blicks. Die Zahl, an der ich mich verschätzt habe, kommt ab jetzt
vom Gerät.

**Das Raster kann große Kacheln zeigen.** Gewünscht war „die Boxart-Größe
wie die großen in der Galerie, vielleicht acht auf einen Schirm".
Nachgerechnet: die Rasterfläche ist bei 1080p 1652×741 Punkte, und von
342×456 passt darin nur *eine* Reihe. Bei zwei Reihen wird die Kachel
270×361 — 79 % der Galerie-Größe — und davon passen zehn hinein:

```
klein   7x3 = 21 Kacheln,  Cover 176x235
groß    5x2 = 10 Kacheln,  Cover 270x361      (Galerie: 342x456)
```

Also zehn statt der erhofften acht. Gerechnet wird wie hochkant seit Build
176: nicht die *Zahl* der Kacheln steht fest, sondern ihre *Größe*. Auf
720p werden es 180×241, auf der Röhre 53×71, hochkant 298×397.

Der Preis, ehrlich benannt: 270×361 ist eine neue Kastengröße, und der
Miniaturen-Speicher merkt sich die Größe. Beim ersten Einschalten einmal
„Miniaturen vorbereiten" laufen lassen. Standard aus:

```
touch /media/fat/frontend/raster_gross     # an
rm    /media/fat/frontend/raster_gross     # aus
```

**Die Galerie aus der Rasterkachel ist wieder weg** — Urteil am Fernseher:
„sieht blöd aus". Samt Hochskalierer und allen Verzweigungen; ein toter
Schalter ist schlimmer als keiner.

**Beim Beenden ist jetzt belegt, woran es liegt.** Dreimal eingespeistes
F12, dreimal MiSTer bei 6–7 % Last, dreimal „das OSD ist NICHT gekommen".
Das Messinstrument aus Build 166 arbeitet also korrekt — was nicht
funktioniert, ist die *Einspeisung*, während F12 auf der Tastatur das Menü
sehr wohl öffnet. Die richtige Abhilfe läuft über MiSTers eigenen
Befehlskanal, dessen Formate jetzt bekannt sind; welcher davon das Menü
holt, ist noch nicht belegt und wird deshalb nicht gebaut. Was dieser
Build tut: aus der Sackgasse wird eine Anleitung. Schlägt die Übergabe
endgültig fehl, steht auf der Konsole, dass F12 zu drücken ist.

---

**Der Bildwächter hat den Login-Prompt nie gefunden, weil er acht
einzelne Bildpunkte angesehen hat.**

Das ist die ganze Erklärung für ein Ärgernis, das sich über Builds 198
bis 208 gezogen hat. Der Wächter vergleicht seit Build 198 richtig — gegen
das, was wir zuletzt selbst geschrieben haben, weshalb er keine
Fehlalarme kennt. Er sah dabei nur *acht Bildpunkte* an. Ein ganz
weggeschaltetes Bild findet er damit sofort (beim Nutzer waren 15 von 15
Proben fremd). Echter Text besteht aber aus dünnen Strichen, und dass
einer von acht Punkten genau auf einem liegt, ist fast ausgeschlossen.

Jetzt sind die Proben **ganze Zeilen**: bis Bildzeile 96 alle acht Zeilen
— eine Konsolen-Textzeile ist sechzehn Bildpunkte hoch und kann also
nicht mehr hindurchpassen — und darunter gestreut über die ganze Höhe.
Statt 32 Byte werden 150 kB angesehen, 4800-mal so viel Bild, und ein
Blick kostet gemessen 0,013 ms. Der Test macht die Probe mit 200 Prompts
an zufälliger Stelle:

```
von 200 Prompts gefunden:  Zeilen-Wächter 200,  acht Punkte 0
```

**Ein Irrweg steht dokumentiert statt versteckt.** Ich hatte den Wächter
zuerst nach C geholt — 150 kB je Blick sehen teuer aus. Die Messung sagt
das Gegenteil: 0,0158 ms in C gegen 0,0126 ms in Python. Python ist sogar
minimal schneller, weil ein Schnittvergleich auf einem Bytefeld *bereits*
ein `memcmp` ist; der Python-Aufwand fällt je Probe an, nicht je Byte. Der
C-Teil ist deshalb wieder rausgeflogen, samt Bindungen und Rückfall — der
Wächter hat jetzt eine Fassung, die nicht auseinanderlaufen kann. Die
Zahlen stehen im Quelltext, damit das niemand erneut „optimiert".

**Was wirklich nach C gehörte,** sind die zwei Stellen, die Python je
*Bildpunkt* beziehungsweise je *Bildzeile* anfassen muss:

| | vorher | jetzt | |
|---|---|---|---|
| Fremdausgabe zählen | 0,813 ms | 0,027 ms | 31× |
| Bereich freiräumen (340×792) | 0,276 ms | 0,070 ms | 7× |

Das Zählen lief seit Build 208 auch mitten im Scrollen — 48 Zeilen mal 512
Spalten sind 24576 Vergleiche. Das Freiräumen ist der Posten, der im Log
als `bg=11` von 85 ms je Scrollschritt sichtbar war. Beide behalten ihre
Python-Fassung als Rückfall und als bitgenaues Vergleichsmaß im Test.

`libdragend` ist damit Fassung 4. Eine alte Datei meldet 3, wird mit einer
Log-Zeile verworfen, und es wird in Python gerechnet — ein halbes Update
macht also nichts kaputt, nur langsamer.

---

**Der Login-Prompt beim gehaltenen Scrollen: die Wache war an genau dieser
Stelle nie aktiv.**

Gemeldet: „ploppt das Login-Prompt wieder auf, wenn ich zum Beispiel in der
Listenansicht nach unten scrolle bei gedrückter Taste."

Die Ursache stand seit Build 199 halb in unserem eigenen Kommentar: der
Leerlaufzweig der Hauptschleife wird übersprungen, solange eine Eingabe
anliegt. Beim *Halten* einer Taste war deshalb alles abwesend, was gegen
den Prompt gebaut wurde. Build 199 hat daraus nur **eine** Abhilfe
mitgenommen — das regelmäßige Neuschreiben der obersten Zeilen. Und genau
das reicht nicht: der Gruß des Login-Prozesses ist höher als diese Zeilen.
Die Wache, die den Prompt *überall* im Bild erkennt, blieb im
Leerlaufzweig stehen. Sie läuft jetzt auch einmal je Aktion, mit ihrer
eigenen Drosselung — gemessen eine Prüfung bei zwanzig Tastenschritten in
einer Sekunde.

Der empfindliche Punkt dabei ist die *Reihenfolge*, und die ist im
Quelltext begründet: die Wache vergleicht Schirm und gezeichnetes Bild,
und beim Scrollen laufen die beiden außerhalb des kopierten Streifens
auseinander. Vorher geprüft, hätte sie eigene, noch nicht kopierte Zeilen
für fremden Text gehalten — das wäre das Flackern aus Build 151 zurück.
Sie prüft deshalb *nach* dem Auffrischen der Kopfzeilen, die genau den
Bereich frisch kopiert haben, den sie ansieht.

**Und der F9-Befund ist eindeutig: es ist nicht unser Bild.** Fünfmal
„0 Bildpunkte, Schwelle 120". Unser Bild steht unversehrt in unserem
Bildspeicher; MiSTer zeigt schlicht eine andere Anzeige-Ebene. Damit ist
klar, dass weder die Wache noch der Bildwächter das je reparieren können —
beide kennen nur unseren eigenen Speicher. Das Umschalten muss über MiSTer
selbst laufen. Welcher Weg das ist, wird nicht geraten; dafür sind
Messungen auf dem Gerät unterwegs.

---

**Das F9 auf der Tastatur wird jetzt bemerkt — und der Attract-Modus hört
auf, sich eigene Miniaturen zu bauen.**

Gemeldet: „mit F12 komme ich ins OSD, das klappt noch, drücke ich dann F9,
sollte das Frontend ja wieder kommen, ich bleibe dann aber im Login-Prompt
hängen" — und dazu der entscheidende Nachtrag: „drücke ich im Login-Prompt
nochmal F12, bin ich wieder im Frontend."

Der eigene Quelltext sagt zu diesem Prompt seit Build 150, was ihn
auslöst: *jedes* F9 weckt den Login-Prozess auf tty1, und der schreibt
sein „Welcome to MiSTer … login:" in denselben Bildspeicher, in den das
Frontend zeichnet. Für sein **eigenes** F9 beim Start räumt das Frontend
darum hinterher auf. Beim F9 **des Nutzers** ist das nie passiert, und
zwar aus einem einfachen Grund: F9 ist in der Tastenbelegung absichtlich
auf *nichts* gelegt, weil MiSTer die Taste für den Anzeigewechsel braucht
— der Tastendruck erreichte das Frontend also überhaupt nicht. Jetzt wird
er vermerkt (wirkungslos bleibt er weiterhin) und dasselbe, seit Build 150
bewährte Aufräumen angesetzt.

Ob das reicht, ist damit noch nicht behauptet. In seinem Log steht während
der ganzen F12/F9-Folge **keine einzige** Zeile — weder von der
Dauerwache noch vom Bildwächter. Das lässt zwei Möglichkeiten offen: der
Prompt steht in unserem Bildspeicher und die Wache zählt zu wenige
Bildpunkte, oder er steht dort *gar nicht* und MiSTer zeigt schlicht eine
andere Anzeige-Ebene, unser Bild unversehrt darunter. Dass F12 zurück ins
Frontend führt statt ins OSD, passt zur zweiten. Bei genau dieser
Fehlersuche bin ich in den Builds 146–149 viermal falsch abgebogen, weil
aus einer Beobachtung eine Ursache wurde — deshalb wird hier nicht
geraten: der Build schreibt die Zahl der gefundenen Bildpunkte ins Log.
Die nächste Log-Zeile entscheidet.

**Der Attract-Modus nimmt den Cover-Kasten der Spieleliste.** Bisher hatte
er einen eigenen — 50 % der Breite, 72 % der Höhe, bei 1080p also
960×777. Der Miniaturen-Cache trägt die Kastengröße im Schlüssel, und
deshalb hat der Bildschirmschoner für *jedes* gezeigte Spiel eine eigene,
sonst von niemandem gebrauchte Miniatur gerechnet und auf die Karte
geschrieben. Die Cover-Spalte liefert 697×771 — fast dieselbe Höhe, und
die begrenzt bei hochkantigen Covern ohnehin. Sichtbar ändert sich also
kaum etwas, nur greift er ab jetzt auf die Datei, die die Spieleliste
längst hat. Die Abzeichen der Hauptseite bleiben unverändert.

**Neu zum Ausprobieren: die Galerie aus der Raster-Kachel.** Galerie-groß
(342×456) und Raster-Kachel (176×235) liegen nah beieinander, Faktor 1,94.
Nimmt die Galerie dieselbe Kachel und zeigt sie nur größer, fällt je Spiel
eine zweite Datei weg und der Wechsel zwischen beiden Ansichten ist sofort
warm. Der Preis ist Nearest-Neighbor-Vergrößerung, also ein sichtbar
gröberes Bild — das kann nur das Auge am Fernseher entscheiden. Deshalb
ein Schalter, standardmäßig **aus**:

```
touch /media/fat/frontend/galerie_kachelquelle     # an
rm    /media/fat/frontend/galerie_kachelquelle     # aus
```

Ohne die Datei ist alles Zeile für Zeile der Stand von Build 206.

---

**Ein halb eingespieltes Update lässt das Frontend nicht mehr mit einem
Traceback stehen — und der Fehler lag an meiner Auslieferung.**

Bei einem Freund des Nutzers startete nach einem Update gar nichts mehr:

```
Traceback (most recent call last):
  File "/media/fat/frontend/frontend.py", line 218, in <module>
    from fe.settings import (
ImportError: cannot import name 'artbox_aufschub_aus' from 'fe.settings'
FEHLER: Frontend startet auch im zweiten Versuch sofort wieder ab.
```

Seine `frontend.py` kannte den Namen, seine `fe/settings.py` nicht. Der
Name kam in einem Build in **beide** Dateien gleichzeitig — und meine
Build-Pakete enthalten immer nur die *geänderten* Dateien. Ein Paket, das
`frontend.py` mitbringt, aber die passende `fe/settings.py` nicht, ist
deshalb nur dann sicher, wenn alle vorherigen Pakete schon drauf sind.
Wer eines überspringt, bekommt genau diesen Absturz. Das ist kein
Bedienfehler, das ist ein Verpackungsfehler von mir.

Zwei Dinge dagegen:

**Der Absturz ist jetzt eine Anleitung.** Es gab bereits eine Vorsorge —
das Frontend vergleicht seit längerem namentlich, ob die Teile
zusammenpassen, und druckt statt eines Absturzes, was zu tun ist. Sie kam
nur nie zum Zug: ein fehlender Name in einem Import stirbt, *bevor* eine
einzige Zeile eigener Code läuft. Ein Haken ganz oben in der Datei — vor
dem ersten Import — schließt die Lücke jetzt für alle über dreißig
Importe auf einmal:

```
ACHTUNG: frontend.py und das fe/-Paket passen nicht zusammen.
  cannot import name 'artbox_aufschub_aus' from 'fe.settings'
Behoben mit einer VOLLSTÄNDIGEN Installation:
  /media/fat/Scripts/Frontend_Update.sh
```

Wichtig dabei: **alles andere wird unverändert durchgereicht.** Ein
echter Programmfehler sieht weiterhin aus wie einer — ein Haken, der zu
viel abfängt, macht aus jedem künftigen Fehler eine irreführende
Update-Anleitung, und dann sucht man tagelang an der falschen Stelle.
Geprüft wird das an einem echten, nachgebauten Mischstand auf der Platte,
nicht nur an der Funktion.

**Und es gibt wieder ein vollständiges Paket.** Für alle, die nicht jeden
Zwischenstand mitgemacht haben, ist ein Komplettpaket der sichere Weg —
inkrementelle Pakete sind etwas für den, der lückenlos dabei war.

**Die Umstellung auf JPEG hat das Scrollen erst langsamer gemacht — das
ist behoben, und der Fehler war meiner.**

Nach der Umstellung waren die gemessenen Zahlen schlechter als davor:

```
vorher   down/S1  69x Mittel  72 ms (max  192)
danach   down/S1   7x Mittel 492 ms (max  750)
         right/S1 59x Mittel 265 ms (max 1831)
```

Das Lesen war nicht das Problem, das Nachziehen war es. Alte Miniaturen
werden beim Lesen auf JPEG umgeschrieben, und das geht über eine
Hilfsfunktion, die dafür **einen eigenen Thread pro Aufruf** startet.
In deren Beschreibung steht ausdrücklich, dass das nur deshalb in Ordnung
ist, weil es „nur beim Wegschreiben einer frisch berechneten Miniatur
passiert (nicht bei jedem Scrollschritt)". Genau diese Annahme hatte ich
gebrochen: beim Scrollen wurde je Schritt ein Thread gestartet, der
packte, JPEG kodierte und dabei auch noch einen Verzeichnisdurchlauf
mitzog. Auf zwei schwachen Kernen konkurriert das direkt mit dem
Zeichnen — und um dieselbe SD-Karte.

Ich hatte diese Beschreibung beim Bauen gelesen und bin trotzdem
hineingelaufen.

Jetzt zwei Bremsen:

- **Nur im Stillstand.** Während geblättert wird, wird nichts
  umgeschrieben. Umgezogen wird, wenn ohnehin Luft ist.
- **Höchstens eine Umstellung alle zwei Sekunden.** Auch im Leerlauf soll
  daraus kein Sturm werden.

Bei 97.000 Einträgen wird die Umstellung damit eine Sache der normalen
Nutzung über Wochen — und soll sich gar nicht anfühlen. Das Lesen selbst
ist unverändert schnell; gedrosselt ist nur das Umschreiben.

**Der Bench beantwortet jetzt eine Frage, die auf dem Entwicklungsrechner
schon einmal falsch beantwortet wurde.**

Rollt beim Scrollen im Hauptmenü die Liste weiter, gibt es keinen
leichten Zeichenweg — es läuft ein voller Aufbau, im Log des Nutzers
`rows=77`. Die naheliegende Abhilfe wäre, den gezeichneten Block im
Speicher um eine Zeile zu verschieben und nur die neue Zeile zu setzen.

Genau das gab es schon (Build 96) und wurde wieder entfernt (Build 102),
mit Messwerten — und mit einem Kommentar, der ausdrücklich dasteht,
„damit niemand (ich eingeschlossen) dieselbe Idee in einem halben Jahr
ein zweites Mal baut". Ich hatte sie gerade zum zweiten Mal
vorgeschlagen; der Kommentar hat funktioniert.

Eine Zahl darin ist aber verdächtig: **2,04 ms für einen vollen
Seitenaufbau**. Auf dem Gerät des Nutzers kostet derselbe Aufbau 77 ms.
Das sind Werte vom Entwicklungsrechner, und dort ist das Verhältnis
zwischen Schrift setzen und Speicher schieben umgekehrt — Text ist
billig, die Kopie teuer. Auf einer schwachen ARM-CPU ist es andersherum.
Nachgerechnet mit den Gerätezahlen: **8,5 ms Kopie + 13 ms für zwei
Zeilen gegen 77 ms** voller Aufbau.

Gebaut wurde deshalb *nicht* das Feature, sondern die Messung: ein neuer
Bench-Abschnitt misst die drei **Zutaten** einzeln — voller Aufbau,
Verschieben des Blocks, eine Kategoriezeile — und schreibt die Rechnung
offen hin. Jede Einzelmessung ist so simpel, dass an ihrer Richtigkeit
nichts zu deuten ist, und die Entscheidung folgt aus der Rechnung statt
aus einer Vermutung. Gezeichnet wird nur in den Puffer, nie auf den
Schirm.

Lokal reproduziert er Build 102 sauber: das Verschieben allein kostet
0,855 ms und ist damit **teurer als der ganze volle Aufbau** (0,479 ms).
Ob das auf dem Gerät auch gilt, sagt der Bench dort.

*Zwei Fehler, die mir dabei selbst unterlaufen sind, beide von Tests
gefangen:* der Abschnitt hat bei stehender Uhr — der Prüfstand friert sie
ein — aus drei Nullen ein „es lohnt NICHT" gemacht, also ein Urteil aus
fehlenden Daten. Und er hat bei einem unlesbaren Kategoriebaum
*abgebrochen*, statt „übersprungen" zu melden und den Rest des Berichts
stehen zu lassen. Beides ist behoben und beides jetzt geprüft.

**Ordner öffnen war zu 80 % das Cover — und die Ursache war eine
Annahme, die richtig gemessen und dann still falsch geworden ist.**

Gemeldet wurde ein Hänger beim Öffnen: im Mittel 476 ms, im Spitzenfall
1769 ms. Ein Profillauf auf dem Gerät hat es aufgeschlüsselt:

```
_draw_page_items_impl        241 ms
  draw_art_panel             197 ms
    get_scaled               136 ms
      _thumb_cache_get       132 ms
        3x read()             66 ms   ← von der Karte lesen
        zlib.decompress       64 ms   ← auspacken
```

Das ganze Öffnen war das Cover. Und im Kommentar an genau dieser Stelle
stand die Annahme, die das jahrelang gedeckt hat: eine Cache-Datei zu
lesen kostet **5,9 ms**. Das war damals korrekt gemessen — bei der
damaligen Kastengröße. Auf 1080p sind daraus 132 ms geworden,
zweiundzwanzigmal so viel. Niemand hat etwas falsch gemacht; die Zahl
ist mit den größeren Covern aus dem Rahmen gewachsen, und weil sie als
Kommentar dastand, hat sie weiter beruhigt.

Miniaturen werden deshalb jetzt als **JPEG** abgelegt statt als
zlib-gepackte Rohpixel — die Datei wird dreimal kleiner, und das
Auspacken macht libjpeg in C statt zlib gegen einen halben Megabyte.

Drei Dinge, die dabei absichtlich *nicht* pauschal gemacht werden, alle
drei an echtem Material nachgemessen (320×420, HDMI-Kastengröße):

| Bild | roh | zlib | JPEG 97 |
|---|---|---|---|
| echtes Abzeichen `3DO.art` | 525 KB | 111 KB / 2,06 ms | 38 KB / 1,3 ms |
| glattes, gemaltes Cover | 525 KB | 42 KB / 1,03 ms | 12 KB / 1,0 ms |
| Rauschen (Grenzfall) | 525 KB | 363 KB / 3,10 ms | 360 KB / 3,3 ms |

- **Kleine Bilder bleiben verlustfrei.** Unter 64 KB gepackt gibt es
  nichts zu holen.
- **Und es muss sich lohnen.** Die letzte Zeile ist der Grund: dort
  spart JPEG 3 von 363 KB und packt langsamer aus. Wer nicht mindestens
  die Hälfte spart, bleibt bei der verlustfreien Fassung. Beide Größen
  liegen beim Schreiben ohnehin vor, die Entscheidung ist gratis.
- **Güte 97, nicht 92.** Gemessen an den eigenen Abzeichen, weil die das
  Schwerste sind, was hier durch JPEG geht — große Flächen, harte Kanten,
  Schrift. Bei 92 stehen einzelne Randpunkte um bis zu 31 von 255
  daneben, ein schwacher Ring, den man finden *kann*. Bei 97 sind es
  höchstens 12 und im Mittel 0,37 — unterhalb von allem, was ein
  Bildschirm zeigt. Kostet 14 KB je Bild und ist es wert.

**Nichts muss neu aufgebaut werden.** Beide Formate stehen in derselben
Datei, der Kopf entscheidet — wie schon bei der Marke „Original passt".
Alte Dateien werden weiter gelesen, und wer groß genug ist, wird
*nebenher* als JPEG nachgezogen. Jeder Eintrag zahlt die alten Kosten
genau einmal; bei 97.000 Einträgen ist das der Unterschied zwischen
einem Umstellungslauf und gar keinem.

Dazu: die Cache-Datei wird in **einem** `read()` gelesen statt in drei —
im Profil standen dafür 66 ms.

*Was ich mir dabei selbst korrigieren musste:* mein erstes Testbild war
ein erzeugtes Muster, also hochfrequentes Rauschen — der schlechteste
Fall für JPEG, und etwas, das kein Cover der Welt so aussieht. Der Test
meldete „Faktor 1,1", und das wäre die falsche Schlussfolgerung aus
einem falschen Bild gewesen. Mit echtem Material aus dem Repo sind es
111 → 38 KB. Und meine erste Schätzung „132 → 30 ms" war zu optimistisch;
realistisch ist etwa die Hälfte, nicht ein Viertel.

**Eine Symlink-Schleife kann das Einlesen nicht mehr aufhängen.** Der
Anstoß kam von Degauss, das in v0.9.0 dasselbe reparieren musste — beim
Nachsehen stand es bei uns aber schlechter, und *das* ist der Fund. Die
obere Ebene war seit langem abgesichert, der rekursive Abstieg gar
nicht: `os.path.isdir()` folgt Symlinks, also genügte ein Link, der nach
oben zeigt (`games/SNES/alles -> /media/fat/games`), und das Einlesen
kreiste, bis Python abbricht. Bei 97.000 Einträgen trifft das den
unangenehmsten Moment überhaupt — den Neuaufbau der Bibliothek.

Geprüft wird jetzt gegen die **Vorfahren** des aktuellen Weges, nicht
gegen „schon mal gesehen". Der Unterschied ist wichtig: eine globale
Merkliste hätte auch einen Ordner übersprungen, der völlig legitim ein
zweites Mal auftaucht (zwei Links auf dieselbe Sammlung), und damit
still Spiele verschluckt. Nur was auf dem Weg *hierher* schon vorkam,
ist eine Schleife. Dazu ein Tiefendeckel von 24 als zweiter Gürtel, und
jede übersprungene Stelle steht einmal im Log — ein stillschweigend
weggelassener Ordner ist genau die Sorte Fehler, die man erst bemerkt,
wenn Spiele fehlen.

Und es kostet praktisch nichts: `realpath()` ist teuer, wird aber nur
für **Symlinks** gebraucht. Ein gewöhnlicher Unterordner kann keine
Schleife bauen, sein echter Pfad ist der des Vaters plus Name — das
rechnet man ohne einen einzigen Systemaufruf aus. Im Test: bei zwölf
Unterordnern genau **ein** `realpath()`, für den Startordner. Geprüft
wird das an einer echten Schleife auf der Platte, nicht an einer
Attrappe.

**Und im Systemmenü kam er trotzdem noch — weil es zwei verschiedene
Fehlerbilder sind.** Gemeldet: „in System und dann in Anzeigen/Sounds
wenn ich dort runterscrolle kommt der login prompt noch". Der Unterschied
ist nachgemessen:

- **Übernahme** — MiSTer richtet den Bildspeicher neu ein, *jeder*
  Bildpunkt ändert sich. Das findet der Bildwächter mit acht Proben
  sicher.
- **Text** — der Login-Gruß sind nur ein paar Zeilen Buchstaben. Im
  Versuch mit 2669 gesetzten Bildpunkten in den Zeilen 8–48 hat der
  Wächter ihn **nicht** gefunden: die Proben liegen zwischen den
  Glyphen. Mit mehr Proben ist das nicht zu heilen, es bliebe Glück.

Für den Textfall gibt es die richtige Abhilfe schon lange — die obersten
Zeilen einfach regelmäßig neu hinschreiben, ohne irgendetwas zu erkennen.
Sie stand nur im Leerlaufzweig der Hauptschleife, und der wird
übersprungen, sobald eine Eingabe anliegt. Genau deshalb kam der Gruß
beim **gehaltenen** Scrollen durch und sonst nie. Jetzt läuft sie
zusätzlich einmal je Aktion; gedrosselt wird in der Methode selbst
(viermal je Sekunde, 0,8 ms), häufigeres Rufen kostet also nichts.

*Der Test dazu* prüft jetzt die echte Blockausdehnung im Quelltext statt
„nächstes `if` davor plus Einrückung" — die alte Technik hätte den neuen
Aufruf fälschlich als Teil eines längst beendeten Zweigs gemeldet. Damit
hat diese eine Prüfung dreimal nachgeschärft werden müssen, jedes Mal aus
demselben Grund: sie hat geschätzt, wo sie rechnen konnte.

**Der Login-Gruß beim Scrollen ist ein viel älterer Fehler, als er
aussah — und jetzt holt sich das Frontend sein Bild selbst zurück.**

Gemeldet wurde er, nachdem das Hauptmenü schneller geworden war. Ich
hatte drei Erklärungen, alle falsch; entschieden hat es wieder eine
Messung. Der Rückleser prüft nach jedem Bild, ob im Bildspeicher noch
steht, was wir hingeschrieben haben:

```
RUECKLESER: nach 26.9 s steht in 15 von 15 Proben-Zeilen fremder
Inhalt (Zeilen 0,16,32,48,90,180,270,360) - 2 Treffer bei 109 Bildern
```

**Fünfzehn von fünfzehn.** Das ist etwas völlig anderes als der Befund,
der zur letzten Reparatur geführt hat (damals zwei Zeilen oben,
dauernd). Hier schreibt niemand Text hinein — hier ist das *ganze Bild*
nicht mehr unseres: selten, rund einmal je hundert Bilder, aber
vollständig. Und wer `fb_terminal=1` gesetzt hat, bei dem ist die
**Linux-Konsole die Ebene darunter** — deshalb erscheint ausgerechnet
der Login-Gruß und nicht irgendetwas anderes.

> *Nachtrag, nachgemessen:* als Ursache stand hier zuerst, MiSTer richte
> den Bildspeicher im Betrieb mehrfach neu ein. **Das war falsch.** Das
> `dmesg` des Nutzers zeigt `MiSTer_fb`-Zeilen nur beim Start (12:47:54
> und 12:48:12), die Reparaturen des Wächters lagen aber bei 12:49:09,
> 12:50:39 und 12:59:34 — keine einzige Neueinrichtung dazu. Die
> wirkliche Ursache steht in der `inittab`:
> `console::respawn:/sbin/agetty --nohostname -L tty1 linux`. Der agetty
> auf `tty1` hatte im Log PID **2725**, der auf `console` 1126 — er war
> also neu gestartet, und ein frischer agetty **löscht den Schirm** und
> schreibt seinen Gruß hin. Ein Konsolen-Löschen erzeugt keine
> `dmesg`-Zeile, erklärt aber genau, warum alle fünfzehn Proben-Zeilen
> fremd waren. Der Wächter ist trotzdem richtig und nützlich — er holt
> das Bild zurück, egal wer es weggenommen hat. Nur die Begründung war
> geraten, und das gehört korrigiert und nicht stillschweigend ersetzt.

Damit ist auch klar, was die Beschleunigung des Hauptmenüs wirklich
getan hat: vorher kopierte jeder Scrollschritt 804 von 1080 Bildzeilen,
ein solcher Ausfall war binnen 80 ms zu drei Vierteln übermalt und fiel
nicht auf. Jetzt sind es 120 Zeilen, und der Rest bleibt stehen, solange
die Taste gehalten wird. **Der Fehler ist älter**, er war nur zufällig
verdeckt — mit 85 ms pro Scrollschritt als unfreiwilligem Preis dafür.

Die Abhilfe nutzt aus, dass unser Puffer dabei unversehrt bleibt: es ist
nichts neu zu zeichnen, es muss nur einmal alles kopiert werden. Nach
jedem Teil-Flip werden acht Bildpunkte auf dem Schirm gegen **das
zuletzt Geschriebene** geprüft — nicht gegen den Puffer, denn der läuft
dem Schirm völlig legitim voraus, und dieser Unterschied ist der ganze
Grund, warum es keine Fehlalarme gibt. Stimmt ein Punkt nicht, war ein
Fremder am Werk, und das Bild wird komplett neu kopiert. Zwei der acht
Punkte liegen in den obersten Zeilen, wo der Gruß steht.

Gemessen kostet die Prüfung **0,001 ms pro Bild** (0,8 %). Die Reparatur
selbst fällt nur im Ernstfall an und ist auf fünfmal je Sekunde
begrenzt — wischt MiSTer dauerhaft, wäre sonst jeder Teil-Flip eine
Vollbildkopie und das Scrollen langsamer als vorher. Wie oft es
passiert, steht als `BILDWAECHTER:` im Log.

Damit kann die Notbremse wieder weg:

```
rm /media/fat/frontend/artbox_aufschub_aus
```

Abschalten lässt sich der Wächter mit
`touch /media/fat/frontend/bildwaechter_aus`.

**Die Latenz-Bilanz nennt jetzt jede Aktion einzeln.** Vorher stand dort
ein Mittel über alles:

```
LATENZ-BILANZ: 125 Schritte, Mittel 126 ms, schlechtester 205 ms (right)
```

Diese Zeile beantwortet keine Frage. Sie mischt einen 6-ms-Scrollschritt
im Hauptmenü mit einem Ansichtswechsel, der eine ganze Seite neu baut —
und deshalb ließ sich an ihr nicht einmal ablesen, ob die Änderung
darunter überhaupt gegriffen hat. Jetzt kommt eine zweite Zeile dazu:

```
LATENZ-JE-AKTION: ok/S1 1x Mittel 400 (max 400) | right/S1 4x Mittel 150
                  (max 150) | down/S0 21x Mittel 6 (max 6)
```

Je Aktion **und Seite**, weil dieselbe Taste auf der Hauptseite und in
der Spieleliste völlig verschiedene Arbeit auslöst. Sortiert nach dem
Mittel, nicht nach dem Ausreißer — gesucht ist, was ständig zu lange
braucht. Die Schrittzahl steht dabei, denn ein Mittel über zwei Schritte
ist keine Aussage.

Das ist heute die vierte Messung, die ich nachschärfen musste, und alle
vier hatten dieselbe Ursache: sie fassten zusammen, was man einzeln
braucht.

**Dazu ein einzelner Schalter für den Aufschub darunter.** Gemeldet
wurde, dass beim gehaltenen Scrollen wieder der Login-Gruß aufblitzt.
Ob das am Aufschub hängt, ließe sich mit „Cover sofort" nicht messen —
der schaltet zwei Dinge gleichzeitig um. Deshalb:

```
touch /media/fat/frontend/artbox_aufschub_aus
```

Damit steht im Hauptmenü wieder genau das Verhalten vor der Änderung,
und nichts sonst. Ohne die Datei bleibt es beim Aufschub.

**Das Hauptmenü scrollt jetzt deutlich flüssiger — und dieselbe Zeile,
die das gemessen hat, hat einen Plan von mir beerdigt.** Das
Messwerkzeug aus v4.6 hat im Hauptmenü achtmal hintereinander bei
gehaltener Richtungstaste das hier geliefert:

```
RUCKLER: 85 ms busy (zeichnen=82 rest=3
         | davon bg=11 rows=4 art=17 flip=50)
```

`rest=3` heißt: es wird nicht gewartet, nicht gerechnet und nicht
verwaltet — es wird gemalt. Damit war die geplante Entkopplung von
Eingabe und Zeichnen erledigt, **bevor** sie gebaut wurde. Sie hätte
hier nichts gebracht.

Die Aufteilung zeigt, dass alle drei großen Posten *eine* Ursache
haben: die Logo-Spalte rechts. Sie wird bei jedem einzelnen
Scrollschritt freigeräumt (11 ms) und neu gezeichnet (17 ms) — und weil
der Bildspeicher nur in ganzen Bildzeilen kopiert werden kann, muss der
kopierte Streifen alles zwischen den zwei geänderten Textzeilen links
und der Spalte rechts umfassen. Aus 120 Bildzeilen werden so 804, und
diese Kopie ist zu groß, um noch in einen Bildwechsel zu passen: sie
wartet auf den nächsten (50 ms). Die zwei Zeilen, um die es beim
Scrollen überhaupt geht, kosten 4 ms.

Bei **gehaltener** Taste bleibt das Logo deshalb jetzt stehen und wird
nachgezogen, sobald der Cursor stehenbleibt — genau so macht es die
Spieleliste seit Build 96. Der kopierte Streifen schrumpft damit von
804 auf 120 Bildzeilen und fällt unter die Grenze, ab der auf den
Bildwechsel gar nicht mehr gewartet werden muss. Ein **einzelner**
Tastendruck ist nicht betroffen: dort steht das Logo sofort da, wie
bisher. Wer „Cover sofort" eingeschaltet hat, behält ebenfalls das alte
Verhalten.

*Was dabei fast schiefging:* der schnelle Seitenaufbau räumt die
Logo-Spalte nicht frei — er darf das, weil alle Abzeichen exakt gleich
groß sind und das neue das alte vollständig abdeckt. Nur gilt das nicht
für eine Kategorie **ohne** Abzeichen: dort steht statt eines Bildes
ein schmalerer Platzhalter, und der Rand der alten Karte wäre
stehengeblieben. Bisher konnte das nicht passieren, weil das
Freiräumen bei jedem Schritt lief. Der Test rechnet nach: 58 131
Bildpunkte hätten falsch gestanden.

---

## v4.6 — Kernel 6.18, und sechs Erklärungen, die eine Messung überlebt haben

Ein Release, in dem fast nichts geraten wurde. Der Kernel-Sprung auf
6.18 hat drei Fehler ans Licht geholt, ein gemeldetes Zucken hat sechs
Erklärungen verbraucht, bis die richtige übrig blieb, und zwei der
gefundenen Fehler standen seit Monaten im eigenen Quelltext — sichtbar
geworden sind sie erst, als jemand nachgemessen hat.


**Der Login-Gruß, der beim Scrollen aufblitzt, ist weg — und diesmal
weiß ich auch, warum.** Gemeldet nach dem Kernel-Update: nach 50–60
Sekunden blitzt kurz der Login-Gruß durch, danach unregelmäßig immer
wieder. Drei Verdachtsrunden gingen an die falsche Stelle. Entschieden
hat es eine Messung — das Frontend prüft auf Wunsch nach jedem Bild,
ob im Bildspeicher noch steht, was es hingeschrieben hat:

```
RUECKLESER: nach 104.6 s steht in 2 von 7 Proben-Zeilen fremder
Inhalt (Zeilen 0,32) - 10 Treffer bei 21 Bildern
```

Zehn Treffer bei einundzwanzig Bildern, **ausschließlich in den
Zeilen 0 und 32** — die übrigen fünf Proben blieben sauber. Es
schreibt also jemand hinein, aber nur ganz oben: die Textkonsole, die
MiSTer selbst darstellt. Unsere eigene Konsolen-Mechanik ist damit
entlastet, sie kam auch abgeschaltet.

Die Abhilfe ist die einfachste denkbare: die obersten 64 Bildzeilen
werden viermal je Sekunde einfach wieder hingeschrieben. Das sind auf
1080p 491 KB, rund 0,8 ms — und es hängt **nicht** am Mechanik-
Schalter, denn die Ursache liegt nicht bei uns.

**Und dann habe ich aufgehört, Pfad für Pfad nachzurüsten.** Erst
fehlte die Hauptseite, dann Raster und Galerie — jedes Mal stand der
Rest auf der vollen Zeit, jedes Mal kam ein weiterer vermessener Pfad
dazu. Dabei gibt es eine Stelle, durch die **alle** Zeichenwege laufen,
und dort wurde ohnehin schon gemessen. Die Zeile hat jetzt
`zeichnen=` als Oberposten — vollständig, egal welche Ansicht — und
die Einzelposten sind dessen Aufteilung. Damit beantwortet eine
einzige Zeile die Frage, um die es geht: steckt die Zeit überhaupt im
Zeichnen, oder außerhalb?

**Und sie hat sofort die nächste Lücke gefunden — im Hauptmenü.** Mit
dem neuen Rest-Posten stand im Log elfmal hintereinander
`82 ms busy (bg=0 restore=0 rows=0 art=0 flip=0 rest=82)`: der
gesamte Aufwand unbekannt. Die Hauptseite war als einzige überhaupt
nicht vermessen — weder ihr schneller Navigationspfad noch ihr voller
Aufbau. Genau dafür ist der Rest da: er meldet die Lücke selbst, statt
sie hinter plausiblen Zahlen zu verstecken. Beide Pfade zählen jetzt
mit.

**Die Aufschlüsselung der Ruckler stimmte nicht — ausgerechnet dort,
wo gescrollt wird.** Im Log stand vierzehnmal hintereinander
`202 ms busy (… bg=20 restore=6 rows=36 art=0 flip=22)`. Die genannten
Posten ergeben zusammen 85 ms; wo die übrigen 117 waren, stand
nirgends. Und drei der Zahlen waren in allen vierzehn Zeilen
buchstabengleich, während die gemessene Zeit schwankte — sie wurden nur
beim vollen Seitenaufbau gesetzt und auf dem schnellen Pfad als Altlast
weitergeschrieben. Die Zeile sah plausibel aus und hat prompt an die
falsche Stelle geführt. Jetzt gehen alle Posten vor jeder Aktion auf
null, der schnelle Pfad trägt seine eigenen ein, und die Zeile weist
einen **Rest** aus: ist der groß, sagt das Werkzeug es selbst.

**Das Frontend misst jetzt, was man tatsächlich spürt.** Es gab zwei
Zahlen — wie lange ein Zeichenvorgang dauert und wie lange
Verarbeitung plus Zeichnen zusammen brauchen. Keine davon beantwortet
die Frage, um die es geht: *Taste gedrückt — wann steht das Bild?* Die
steht jetzt im Log, samt einer Bilanz alle 30 Sekunden, auch wenn
nichts auffällig war. Bei einer **gehaltenen** Taste zählt dabei der
Fälligkeitstermin der Wiederholung, nicht der Augenblick: man drückt
dort nicht neu, man hält — und was man spürt, ist der Abstand zwischen
zwei Schritten. Das ist die Vorarbeit für das Entkoppeln von Eingabe
und Zeichnen; der Umbau folgt, gezielt nach diesen Zahlen statt nach
einer Vermutung.

**Auch die Cover aus der `gamelist.xml` werden benutzt.** Dort stehen
nicht nur Jahr und Genre, sondern auch die Bildpfade — und die zeigen
auf Dateien, die Skraper bereits heruntergeladen **und über die
Prüfsumme der ROM-Datei zugeordnet** hat. Genau daran arbeitet unser
unscharfer Namensvergleich seit jeher; für ein gepflegtes Verzeichnis
entfällt er damit komplett. Die Rangfolge bleibt: eigenes Artwork
gewinnt, dann die `gamelist.xml`, dann die fremde Datenbank. Zeigt ein
Eintrag ins Leere, wird er übergangen statt für ein Cover gehalten.

**`gamelist.xml` wird mitgelesen.** Wer sein ROM-Verzeichnis mit
Skraper, ScreenScraper oder einem ähnlichen Werkzeug gepflegt hat, hat
dort eine `gamelist.xml` im EmulationStation-Format liegen — mit Jahr,
Genre, Spielerzahl, Hersteller und einer Beschreibung. Genau das, was
das Frontend sonst über die eigene Tabelle und die fremde Datenbank
zusammensucht. Liegt sie da, wird sie benutzt; liegt sie nicht da,
ändert sich nichts. Kein Werkzeug, kein Download, kein Vorbereiten.
Die Rangfolge ist mit Absicht so: eigene Daten schlagen die
`gamelist.xml`, die schlägt die fremde Datenbank — und gefüllt werden
nur Lücken, ersetzt wird nie. Gelesen wird die Datei häppchenweise;
eine Liste mit 10.000 Einträgen ist schnell 20 MB groß, und die gehört
auf einem Gerät mit 1 GB RAM nicht am Stück in den Speicher.
Abschalten geht mit `touch /media/fat/frontend/gamelist_aus`.

**Der Bench kennt jetzt drei Zustände statt zwei.** Zwischen „kalt"
(die Miniatur muss erst gerechnet werden) und „warm" (sie liegt im
RAM) fehlte ausgerechnet der Fall, der beim Scrollen durch eine große
Sammlung der häufigste ist: **die Miniatur liegt auf der Karte, aber
nicht mehr im Speicher** — verdrängt, oder das Frontend wurde neu
gestartet. Lesen, Entpacken, Eintragen. Diese Zahl stand bisher
nirgends, dabei entscheidet gerade sie, wie sich das Gerät im Alltag
anfühlt.

**Der Installer hat sich selbst überschrieben.** Gemeldet von einem
Nutzer beim Installieren: `syntax error near unexpected token 'fi'`,
mitten im Lauf. Die Datei war in Ordnung — der Fehler entstand erst
beim Ausführen. In `/media/fat/Scripts` liegt das Skript, das gerade
läuft; Bash liest es häppchenweise und merkt sich seine Position darin.
Ein `cp` schreibt in *dieselbe* Datei, und damit steht unter der
gemerkten Stelle plötzlich anderer Inhalt. Dass es nur manchmal
auftrat, passt dazu: es hing daran, ob sich die Datei an genau dieser
Stelle unterschied. Alle drei Installer schreiben jetzt daneben und
benennen um — ein Umbenennen tauscht nur den Verzeichniseintrag, das
laufende Skript bleibt unberührt.

**Der RetroAchievements-Abruf lief beim Start zweimal.** Im Quelltext
steht seit Längerem ein ausführlicher Kommentar, warum dieser Abruf in
einen Hintergrund-Thread verlegt wurde: er hielt den Start um bis zu
3,5 Sekunden an, und der Bildschirm blieb dunkel. Nur stand die alte,
blockierende Fassung vierzig Zeilen darüber weiterhin da. Beide liefen.
Die Verbesserung, die der Kommentar beschreibt, hat nie stattgefunden.
Aufgefallen ist es beim Vermessen, nicht beim Lesen. Jetzt ist es
wirklich so, wie es dort steht.

**Das Frontend merkt jetzt selbst, wenn seine Teile nicht
zusammenpassen.** Auf einem Gerät lag `frontend.py` aus Build 184 neben
einem `fe/art.py`, das älter war als Build 180 — von Hand eingespielt,
nur die eine Datei. Der Absturz kam nicht beim Start, sondern beim
ersten Druck auf eine Pfeiltaste, und sah auf dem Bildschirm aus wie
*„das Frontend beendet sich und ich lande im OSD"*, also wie ein
Kernel- oder Anzeigeproblem. Das hat eine Stunde Fehlersuche an der
völlig falschen Stelle gekostet. Beim Start wird jetzt einmal
nachgesehen, ob `frontend.py` und das `fe/`-Paket zueinander passen;
fehlt etwas, steht im Klartext da, **was** fehlt, **seit wann** es
dazugehört und **wie** man es behebt. Abgebrochen wird nicht — ein
Frontend, das wegen dieser Prüfung gar nicht mehr startet, wäre
schlimmer als das Problem.

**Das Bootlogo ist auf Kernel 6.18 wieder da.** Gemeldet als *„ich
sehe etwas länger das OSD, dann kurz den Login-Prompt, dann das
Frontend — das Bootlogo kommt gar nicht mehr"*. Der Fehler war nicht
das Logo, sondern die Reihenfolge: das Frontend wartet vor der
Boot-Animation darauf, dass MiSTer den Bildschirm übergibt — ein Logo
in einen Bildspeicher zu malen, den niemand sieht, ist verlorene Zeit.
Ausgelöst wird diese Übergabe aber von den F9-Nachfassern, und die
laufen aus der Hauptschleife, die erst *nach* der Boot-Animation
beginnt. Wir haben also darauf gewartet, dass jemand klopft, und dabei
selbst die Hand stillgehalten. Auf 5.15 fiel das nie auf, weil dort
schon das erste F9 saß. Die Warteschleife fasst jetzt selbst nach, und
ihre Obergrenze steigt von 6 auf 12 Sekunden. Wer eine Taste drückt,
wartet gar nicht; wer die Übergabe sofort bekommt, merkt nichts.

**Kernel 6.18: der Start hält sich jetzt selbst fest.** Nach dem
MiSTer-Linux-Update kam die alte Meldung *„ich hänge im OSD und höre
die Musik vom Frontend"* zurück, dazu ein Login-Gruß, der nach 20–30
Sekunden Ruhe wieder auftauchte und bis zum nächsten Tastendruck
stehen blieb. Ursache ist dieselbe wie beim Beenden: **ein einzelnes
F9 sitzt auf diesem Kernel nicht mehr zuverlässig** — MiSTer richtet
den Bildspeicher mehrfach neu ein, und wer vorher klopft, klopft an
eine Tür, die es noch nicht gibt. Das Frontend schaltet deshalb **auf
Kernel 6 und neuer von selbst** die Konsolen-Mechanik ein: das F9 wird
wiederholt, eine Wache räumt fremde Ausgabe weg, die Bildschirmschonung
der Textkonsole bleibt aus. Auf 5.15.1 ändert sich nichts. Erzwingen
lässt sich beides mit `konsole_mechanik_an` bzw. `konsole_mechanik_aus`,
und welcher Weg genommen wurde, steht im Log.

**Das Zucken bei voller Auflösung ist mit demselben Kernel-Update
verschwunden.** Es lag nie am Frontend. Sechs Erklärungen waren vorher
durchgemessen und verworfen worden — Eingabe-Leck, übersprungenes
Vsync, Speicherdurchsatz, der Cover-Weg, ein zweiter Bildspeicher und
fremde Schreibzugriffe; die letzte Messung zeigte über 294 Sekunden,
dass sich in unserem Bildspeicher **kein einziges Byte** änderte,
während es sichtbar zuckte. Die dafür gebauten Messwerkzeuge bleiben
erhalten (`flip_haeppchen`, `flip_rueckleser`, `fb_wacht.py`), alle
standardmäßig aus.

**Die Suche nach dem Zucken: vier Erklärungen ausgeschlossen.** Bei
voller Auflösung blitzt achtmal je Minute MiSTers eigenes Menübild für
ein bis zwei Bilder durch, immer dicht an einem Scrollschritt, bei
halber Auflösung nie. Vier Vermutungen sind inzwischen **gemessen und
widerlegt**, jede davon wäre plausibel gewesen:

* *Unsere Eingaben erreichen MiSTer und wecken ihn.* Er wacht beim
  Scrollen nicht öfter auf als im Leerlauf.
* *Übersprungenes Vsync.* Vollbilder warten seit v2.2 ausnahmslos.
* *Der Speicherbus ist dicht, weil 7,9 MB am Stück geschrieben werden.*
  Mit dem Schalter `flip_haeppchen` (16 Stücke, 500 µs Pause) brauchte
  der Bildtransport 34 ms statt 12,6 — dreimal so entzerrt, und das
  Zucken blieb unverändert.
* *Es hängt an den Covern.* Es zuckt auch in Kategorien ohne ein
  einziges Cover.

Übrig bleiben zwei Möglichkeiten, die einander ausschließen: jemand
**schreibt** in den Bildspeicher hinein, oder die Anzeige-Ebene wird
**weggeschaltet**. Dafür gibt es zwei Werkzeuge, beide **standardmäßig
aus** und beide ohne jede Wirkung auf das Bild:

* `flip_rueckleser` — das Frontend merkt sich beim Schreiben acht
  Zeilen und sieht beim nächsten Bild nach, ob sie noch dastehen.
  Abweichung heißt *geschrieben*; keine Abweichung bei sichtbarem
  Zucken heißt *weggeschaltet*. Alle 30 Sekunden schreibt er eine
  Bilanz ins Log, auch wenn nichts war — sonst ließe sich aus seinem
  Schweigen nicht ablesen, ob er nichts gefunden hat oder gar nicht
  lief, und ein Werkzeug, das nur bei Erfolg redet, kann eine
  Vermutung nur bestätigen und nie widerlegen.
* `fb_wacht.py` — dieselbe Frage ohne laufendes Frontend, mit einem
  Prüfmuster im Bildspeicher. Es rechnet nebenbei aus, ob dort Platz
  für eine zweite Bildseite ist; auf dem DE10-Nano ist er das nicht,
  womit auch ein Umschalten zwischen zwei Seiten ausscheidet.

Der Bildtransport in Häppchen bleibt als Schalter erhalten, damit sich
die Messung nachvollziehen lässt: 56 Kombinationen aus Größen und
Stückzahlen sind bitgleich zum bisherigen Weg.

---

## v4.5 — CD-Spiele in Ordnern, C-Modul, Werkzeug für den PC

**Cover im Raster kamen bei 1080p nicht nach.** Gefunden über ein Video
von SuTe: das Raster blieb fast leer, ein Cover erschien nur auf der
Kachel, auf der man stehen blieb, nach einem Seitenwechsel war wieder
alles leer, und in der Galerie fehlte oft das große Cover. Sein
`--bench` zeigte, dass sein Gerät nicht langsamer ist — die Bildkette
liegt auf 1–2 % bei den Werten eines zweiten Geräts. Es waren drei
Fehler im Ablauf: das Nachzeichnen im Leerlauf malte im Raster nur
zwei Kacheln, fertige Cover für die übrigen lagen auf der Karte und
wurden nie gezeigt; eine Taste brach die Aufträge an den
Arbeitsprozess ab, ließ aber deren Wartevermerke stehen, worauf die
Hauptschleife im Leerlauf endlos nachzeichnete; und die Notbremse hielt
den Arbeitsprozess nach zwei Sekunden für hängend, obwohl er 21
Kacheln abzuarbeiten hatte — dann rechnete der Zeichenweg selbst, und
100–500 ms je Kachel reagierte nichts. Bei halber Auflösung sind die
Cover so klein, dass keiner dieser Fehler zum Tragen kam.
*Nachtrag:* in einer früheren Fassung stand hier, das sei das Zucken
gewesen. Das war falsch — die drei Fehler sind echt und behoben, aber
das Zucken tritt auch in Kategorien ohne ein einziges Cover auf.

**Das Frontend vermisst sich selbst: `--bench`.** Jede Zahl in diesem
Projekt seit Build 73 war Handarbeit — Profilschalter setzen,
scrollen, `grep PERF`, abtippen. Das ergibt Zahlen für genau dieses
Gerät an genau diesem Tag; zwischen zwei Geräten ließ sich damit
nichts vergleichen. `python3 frontend.py --bench` fährt jetzt einen
festen Ablauf: Startdauer (auch **je Spiel**, damit 2 000 und 97 000
Spiele vergleichbar bleiben), voller Seitenaufbau und Zeit je
Scrollschritt in allen drei Ansichten auf beiden Seiten, der reine
Bildtransport, und die ganze Bildkette — Verkleinern in C gegen
Python, Miniatur packen, schreiben, lesen, PNG dekodieren. Der Kniff
steckt im Testbild: es wird **erzeugt** statt von der Karte gelesen,
und die Maße stehen fest — zwei Geräte messen damit wirklich
dasselbe. Was sich prinzipiell nicht vergleichen lässt, nämlich eine
echte Cover-Datei, steht in einem eigenen Abschnitt mit genau diesem
Hinweis daneben. Der Lauf **schreibt nichts auf die SD-Karte**; was
er zum Messen schreiben muss, landet in einem temporären Ordner, der
danach verschwindet. Bericht auf der Konsole und in
`/tmp/dragend_bench.txt`.

**Der erste Bench-Lauf auf echter Hardware hat als Erstes den Bench
selbst überführt.** Fünf Fehler, alle im Messgerät, keiner im
Frontend — der schlimmste: der Lauf **schrieb doch auf die Karte**.
Zeichnen rechnet Cover, und ein gerechnetes Cover wird als Miniatur
weggeschrieben; die Zusage im Bericht stimmte also nicht. Der
Miniaturen-Cache zeigt während des Laufs jetzt in einen temporären
Ordner — damit gilt die Zusage wieder, und jedes Gerät fängt beim
kalten Durchgang wirklich kalt an. Dazu: das Packen einer Miniatur
war mit Stufe 6 gemessen, das Frontend packt seit Build 154 mit
Stufe 1 (gemeldet wurden 1 176 ms für etwas, das halb so lange
dauert); die Cover-Suche erwartete eine Liste, wo ein
Ordnerbaum steht, und meldete deshalb bei 30 064 Spielen „kein Cover
gefunden"; das Testbild brauchte 25,5 Sekunden, zwei Drittel der
ganzen Laufzeit, für reine Vorbereitung — jetzt rund eine Sekunde;
und der Schrittwert warf Zeichnen und Cover-Rechnen in eine Zahl.
**Kalt und warm stehen jetzt getrennt**, mit der ehrlichen Anmerkung
daneben, dass kalt die Obergrenze ist und nicht der Alltag: beim
echten Scrollen lässt das Frontend die Boxart-Spalte aus.

**Und der zweite Lauf fand den größten Fehler — am Bildschirm, nicht
in der Datei.** „Der Bench landet immer im Super Game Boy, dann
passiert nichts mehr, es werden keine Cover gescrollt." Genau so war
es: **welche Kategorie gemessen wird, war Zufall.** Der Zeiger blieb
stehen, wo die Schleife über die Hauptseite ihn liegen gelassen
hatte — im ersten Lauf PlayStation, im zweiten Super Game Boy mit
einem einzigen Eintrag. Dort bleibt die Auswahl auf demselben Spiel
stehen, das Bild ändert sich nie, und gemessen wird ein Standbild.
Damit erklären sich auch die drei Werte 52,98 / 52,97 / 52,99 aus
jenem Lauf: drei völlig verschiedene Zeichenwege, identisch auf die
Hundertstel, weil keiner etwas zu tun hatte. Jetzt wird die größte
Kategorie **bewusst** gewählt, ihr Name und ihre Eintragszahl stehen
im Bericht, und bei einer zu kurzen Liste warnt er. Dazu zwei
weitere Funde: in jedem Schrittwert steckte das **Vsync-Warten**
(50,0 ms sind bei 60 Hz exakt drei Bildperioden — gemessen wurde die
Bildwiederholrate), es fällt jetzt aus der Messung heraus und steht
einmal separat da; und die Cache-Umleitung wirkte nur im
Elternprozess, weil der Vorauslader seit Build 102 ein **eigener
Prozess** ist — er schrieb weiter auf die Karte, während der
Elternprozess im temporären Ordner nie etwas fand. Für die Messung
rechnet der Zeichenweg jetzt selbst.

**Ordner mit nur einem Spiel werden aufgelöst.** Bei PSX, Mega CD und
Saturn liegt meist jedes Spiel in einem eigenen Ordner, weil eine `.cue`
mehrere `.bin` mitbringt. Die Liste bestand dort deshalb nur aus
Ordnern — und damit gab es weder Cover noch Raster oder Galerie. Jetzt
steht das Spiel direkt in der Liste. Mehrteilige Spiele (zwei `.cue` im
selben Ordner) bleiben Ordner, dort muss man ja auswählen. Abschaltbar
unter *System → Optionen*.

**Ein C-Modul für die beiden teuersten Bildrechnungen.** Cover
verkleinern und vergrößern laufen jetzt in `libdragend.so`. Gemessen auf
dem Gerät: **102- bis 143-mal schneller** (1888 → 18 ms). Das Nachladen
beim Scrollen fällt damit praktisch weg. Fehlt die Bibliothek, rechnet
das Frontend wie bisher in Python weiter — sie ist eine Option, keine
Pflicht.

**Ein Windows-Werkzeug, das die Miniaturen am PC vorbereitet.** Verbindet
sich über das Netzwerk mit dem MiSTer, rechnet die Cover auf allen Kernen
des PCs und legt sie zurück. Aus sechs Stunden auf dem MiSTer werden
Minuten. Liegt unter `pc_tools/`.

**Der Kaltstart landete manchmal im OSD.** Zwei Tage Fehlersuche mit vier
Sackgassen. Das Frontend hatte keine Möglichkeit zu erkennen, ob sein Bild
überhaupt sichtbar ist — bis sich zeigte, dass MiSTers CPU-Last genau das
verrät: 100 % im OSD, 1,4 % in der Konsole. Danach war es ein Dreizeiler.

**Der Login-Prompt bleibt weg.** „Welcome to MiSTer / login:" konnte
mitten im Betrieb oben im Bild auftauchen — beim Neueinlesen der
Spieleliste und manchmal einfach so im Menü. Der Login-Prozess auf
`tty1` schreibt in denselben Bildspeicher wie das Frontend; weggewischt
wurde das bisher nur im Startfenster. Dazu kommt, dass im Ruhezustand
meist nur einzelne Bildzeilen übertragen werden (Laufschrift, Uhr) —
die obersten fasst dabei niemand an, und genau dort steht der Prompt.
Jetzt sieht eine Wache jede Sekunde nach und räumt innerhalb von zwei
Sekunden auf.

**Ein Wettlauf, der Miniaturen verschwinden liess.** Das Aufräumen im
Zwischenspeicher hat liegengebliebene Zwischendateien gelöscht — auch
solche, in die gerade ein anderer Thread schrieb. Die frisch gerechnete
Miniatur war danach weg, „Miniaturen vorbereiten" meldete trotzdem
*fertig*, und das Cover lud beim Scrollen weiter nach. Ein Test hat das
seit Build 119 zweimal gemeldet und liess sich nie wiederholen;
sichtbar wurde es erst, als das C-Modul die beiden Fäden schnell genug
gemacht hat, dass sie sich zuverlässig überholen.

**Beenden führte nicht mehr ins OSD.** Zwei Tage lang blieb nach
*Frontend beenden* ein schwarzes Bild mit blinkendem Cursor stehen, kurz
darauf der Login-Gruß. Selbst verursacht: beim Umbau des Beenden-Ablaufs
wanderte das F12 nach vorn, das Leeren und Schließen des Bildspeichers
blieb aber hinten stehen — wir haben MiSTers gerade aufgebautes OSD
sofort wieder schwarz übermalt. Jetzt gehört der Bildschirm ab dem F12
MiSTer; ein Test hält die Reihenfolge fest.

**Cover scharf verkleinern — für die Röhre.** Bisher wurde immer
gemittelt: auf HDMI das bessere Bild, auf einer Röhre oft nicht, weil
Pixelkunst zu weichem Brei wird. *System → Anzeige & Sound* schaltet
jetzt auf Nearest-Neighbor um — in C gerechnet und dabei viermal
billiger als das Mitteln. Der Modus hängt im Schlüssel des
Miniaturen-Caches, sonst bliebe nach dem Umschalten die alte Miniatur
stehen; beide Fassungen liegen nebeneinander, zurückschalten geht
deshalb sofort.

**Core-Verwaltung.** Liegen von einem Core mehrere Fassungen auf der
Karte — beim NeXT-Core sind es schnell vier, mit sprechenden Namen wie
`scsi_dma_csr_fix` — lässt sich unter *System → Optionen → Cores*
wählen, welche ein System startet. Vorher schrieb das Frontend immer
den Namen ohne Datum, und MiSTer entschied allein. Eine gewählte
Fassung gilt nur, solange ihre Datei existiert: `update_all` löscht bei
jedem Lauf alte Cores, und ein Spiel, das sich danach still nicht mehr
starten lässt, wäre der schlechteste Tausch. Heruntergeladen wird hier
nichts — das bleibt `update_all`.

**Hochkant montierte Bildschirme (TATE), erster Schritt.** Das
Frontend stürzte dort nie ab — es war unbrauchbar, weil die
Vergrößerung des Layouts allein an der Höhe hing. Bei 1080×1920 blieben
dadurch **23 Zeichen je Zeile** übrig statt der 68, auf die alles
ausgelegt ist: jeder Spieltitel auf ein Drittel abgeschnitten. Quer
rechnet weiter die Höhe, hochkant jetzt die Breite — die knappe Seite.
Macht 38 statt 23 Zeichen.

**Hochkant, zweiter Schritt: die Aufteilung der Fläche.** Nach dem
ersten Schritt war das Frontend hochkant benutzbar, die Aufteilung
aber weiter für 16:9 gedacht. Nachgemessen bei 1080×1920: im
**Kachelraster** blieben **993 von 1497 Bildpunkten Höhe leer** — zwei
Drittel der Fläche, für die die Ansicht da ist —, und die Kachel war
mit 117×156 so groß wie quer auf 720p. In der **Galerie** hatte die
Datenspalte neben dem großen Cover **sieben Zeichen** statt 52, weil
das Cover aus der Höhe gerechnet wird und die hochkant riesig ist. Und
die **Boxart-Karte** auf der Liste war zu **68 %** leer (quer 11 %),
während die Liste daneben auf 20 Zeichen abschnitt. Jetzt rechnet das
Raster seine Aufteilung aus der Kachelgröße statt sie festzulegen
(4×5 statt 7×3, Kachel 213×285, Höhe voll genutzt), die Galerie setzt
die Daten hochkant **unter** das Cover — 38 Zeichen statt 7 —, und die
Listenspalte bekommt 62 statt 52 % der Breite: 24 Zeichen, und das
Cover ist damit anteilig so groß wie quer statt größer. Quer ändert
sich kein einziger Bildpunkt; die alten Meßwerte stehen als feste
Zahlen im Test.

**Ein Farbschema-Editor.** *System → Anzeige & Sound → Eigenes
Farbschema bearbeiten*: sechs Farben und der Monochrom-Schalter, am Pad
einstellbar, mit einer Vorschau darunter, die genau die Elemente zeigt,
in denen jede Farbe vorkommt. Hoch/Runter wählt die Zeile,
Links/Rechts ändert, Enter schaltet zwischen R, G und B, ESC geht ohne
Speichern zurück. Rundungen und Schriftgrößen bleiben bewusst außen
vor.

**Ein eigenes Farbschema.** *System → Anzeige & Sound → Aktuelle Farben
als eigenes Schema speichern* legt die gerade aktiven Farben in
`frontend/theme_eigen.json` ab und schaltet sofort darauf um. Danach
steht *Eigenes* in der normalen Durchschalt-Reihenfolge; die Datei kann
man von Hand feiner einstellen. Eine kaputte Datei heißt schlicht „kein
eigenes Schema" und hält den Start nie auf.

**Der Cover-Zwischenspeicher hatte keine Speichergrenze.** Er hielt
60 Bilder — eine *Stückzahl*. Seit v4.4 werden Cover im Original
geladen, und ein 1200×1600-Scan sind 7,7 MB: 60 davon wären 460 MB auf
einem Gerät mit rund 1 GB. Jetzt zusätzlich ein Budget von 48 MB,
gebaut wie die bewährte Verdrängung des skalierten Caches. Bei kleinen
Covern ändert sich nichts.

**Auf Kernel 6.18 kommt das erste F12 beim Beenden nicht an.** Das ist
der Kern der ganzen Sache, und er ist gemessen, nicht vermutet — auf
einem zweiten Gerät mit 6.18.38 steht im Log: *„MiSTer bei 1 % — das OSD
ist NICHT gekommen, fasse nach"*, und eine Sekunde später *„MiSTer bei
100 % — das OSD ist da"*. Das Frontend prüft deshalb nach dem F12 an
MiSTers CPU-Last, ob das OSD wirklich da ist, und fasst bis zu dreimal
nach. Auf dem alten Kernel kostet das nichts: dort meldet die erste
Messung sofort 100 %.

**Das MiSTer-Linux-Update vom 07.09.2026 (Kernel 6.18) bricht
Frontends — auch dieses.** Der Rückbau auf Kernel 5.15.1 hat alle
gemeldeten Probleme sofort behoben, ohne eine Zeile am Frontend zu
ändern. Erkennbar an `fb0: sys_fillrect: framebuffer is not in virtual
address space` im `dmesg`. Degauss, das Zaparoo-Frontend und Console
Mode mussten dafür ebenfalls gepatcht werden. Dragend blendet den
Bildspeicher jetzt ersatzweise über `/dev/mem` ein, wenn `/dev/fb0` es
nicht mehr hergibt. Und `frontend/kernel_probe.py` misst auf einem
betroffenen Gerät in zwei Minuten, woran es liegt — genau damit wurde
die Sache oben aufgeklärt. Siehe den Abschnitt in der README.

**Beim Start ist die Mechanik aus Build 146–166 wieder abgeschaltet.**
Elf Builds hatten sich dort angesammelt; jede Änderung hatte einen
Grund, zusammen haben sie mehr gestört als geholfen. Standard ist
wieder: **ein** F9 beim Start, keine Dauerwache, kein Anfassen von
Cursor und Bildschirmschonung, Boot-Logo sofort. Nur der Ausstieg misst
nach — weil dort nachgewiesen ist, dass ein F12 nicht reicht.

**Gelöscht ist nichts.** Die Mechanik aus den Builds 146–166 kommt mit
einer Datei zurück: `touch /media/fat/frontend/konsole_mechanik_an`.
Ihre Gründe waren echt und gemessen — allen voran „bin im OSD und höre
die Musik vom Frontend". Kommt das wieder, ist die Antwort ein Befehl
statt ein Build.

**Alles, was auf die Textkonsole schreibt, läuft durch eine einzige
Stelle** (Cursor, Bildschirmschonung, die Wache gegen den Login-Prompt).
Vorher waren es sechs verstreute — dadurch ließ sich weder ansehen noch
abschalten, was dort passiert.

**Das Boot-Logo wartet, bis es jemand sehen kann.** Es wurde vollständig
gezeichnet — nur lag unser Bildspeicher zu dem Zeitpunkt noch gar nicht
auf dem Schirm. Jetzt startet es erst, wenn MiSTer nachweislich schläft.

**Der Start ist wieder schnell, auch mit gemerkten Filtern.** Ein
einziger gemerkter Filter kostete gemessene 2,2 Sekunden — nicht durch
das Filtern selbst (nachgemessen: 8 ms für 1800 Spiele), sondern durch
die Tabellen, die dabei zum ersten Mal von der Karte gelesen werden.
Das passiert jetzt im Hintergrund, während die Spieleliste eingelesen
wird.

**Und sonst:** Listenfilter nach Genre, Jahr, Spielerzahl und Entwickler
(Tab oder Select+L2/R2); Spielbeschreibungen in der Galerie; elf deutsche
Hinweiszeilen waren auf CRT unsichtbar; Miniaturen schreiben sich doppelt
so schnell; Scrollen fasst die SD-Karte nicht mehr bei jedem Schritt an.

## v4.4 — Ansichten, Boxart-Quellen, Geschwindigkeit

**Drei Ansichten, überall.** Spieleliste *und* Hauptseite lassen sich
zwischen Liste, Raster und Galerie umschalten — per Menü dauerhaft, per
F10 oder Select+Y nur für die offene Kategorie.

**ROMs in ZIP-Archiven** werden gefunden und gestartet, ohne dass je
etwas entpackt wird.

**Zweite Cover-Quelle:** liegt die Artwork-Datenbank unter
`/media/fat/docs`, wird sie mitbenutzt. Eigenes Artwork behält Vorrang.
Cover werden im Original geladen statt auf eine Kastengröße
zurechtgestutzt.

**Deutlich flüssiger.** Aus einem echten Profillauf auf dem Gerät kamen
vier Bremsen: die Spielbeschreibung kostete 159 von 259 ms je Aufbau, das
Raster kopierte bei jedem Schritt den ganzen Bildschirm, jeder
Scrollschritt las fünfmal von der SD-Karte, und das Verkleinern eines
Covers brauchte doppelt so lange wie nötig.

**Reparaturen, die man sieht:** Rot und Blau waren in allen Miniaturen
vertauscht; bei halbierter Menü-Auflösung verschwanden alle Boxarts;
Erfolgs-Popups waren in Raster und Galerie unsichtbar; der Offline-
Installer fand sein eigenes Paket nicht.

## v4.3 — großes Sammel-Release

Rainwave-Internetradio als zweite Musikquelle, Lautstärke-Regler,
Ersteinrichtungs-Assistent in acht Schritten, SNES Tracker und SMW Hacks
als eigene Kategorien, Update-Benachrichtigung über GitHub, „Zufalls-Zock"
als Zufallsauswahl, mehr versteckte Erfolge und saisonale
Dekorationen.

Dazu ein Dutzend Reparaturen — darunter: `(Unl)`/`(Pirate)`-ROMs wurden
fälschlich aussortiert, ein veralteter Scan-Cache überlebte Änderungen
an der Filterlogik, und die Uhrzeit blieb dauerhaft falsch, wenn die
erste Synchronisierung fehlschlug und kein RetroAchievements
eingerichtet war.

## v4.2 — Uhrzeit blieb bei manchen dauerhaft falsch

Der Neuversuch für eine fehlgeschlagene Zeit-Synchronisierung lief nur
über den RetroAchievements-Mechanismus — wer RA nicht eingerichtet
hatte, bekam überhaupt keinen zweiten Versuch. Jetzt gibt es einen
davon unabhängigen Weg.

## v4.1 — Lautstärke-Regler

Für Musik und Menü-Sounds gemeinsam (0/20/40/60/80/100 %), neuer
Menüpunkt unter *Anzeige & Sound*. Gilt für MP3 und Rainwave-Radio.
Beitrag von TheRealSutefan, auf echter Hardware getestet.

## v4.0 — Sammel-Rückmeldung

F11 startet jetzt wirklich ein zufälliges Spiel statt nur die Auswahl zu
bewegen. Titel schneiden auf CRT nicht mehr ab, sondern verkleinern
sich. Die Attract-Modus-Verzögerung ist einstellbar (30 s bis 15 min).
System-Menü umsortiert.

## v3.9 — Sammel-Rückmeldung

Spiele außerhalb von `/media/fat/games` werden dynamisch gefunden
(Netzlaufwerke, USB-Nummern über 5). ROM-Hacks und Randomizer gelten
nicht mehr als Müll. Mehrere Regionsversionen desselben Spiels bleiben
alle wählbar. F10 zum Verlassen eines Spiels funktioniert zuverlässig.

## v3.8 — Rainwave-Internetradio

Zweite Musikquelle neben den lokalen MP3s, fünf Sender, Titelanzeige
über die öffentliche Schnittstelle. Läuft auch im Stream-Overlay mit.

## v3.3 bis v3.7 — der Esc-Ausstieg, in vier Anläufen

Der Ausstieg aus einem Spiel funktionierte bei manchen Tastaturen gar
nicht. Drei Reparaturversuche gingen daneben, weil sie auf Vermutungen
statt auf Daten beruhten. Die echte Ursache fand erst eine Log-Datei
vom betroffenen Gerät: eine mechanische Tastatur legt drei
HID-Schnittstellen mit identischem Namen an, und die Tasten liefen über
eine andere als die überwachte. Jetzt werden alle gleichzeitig
überwacht.

## v3.2 — konsolidiert

Standard-Boot-Animation, Textabschneide- und Scroll-Reparaturen über
neun Info-Bildschirme (mit echten CRT-Fotos gefunden), Trophäenraum
umgebaut, RA-Erfolgs-Vitrine beschleunigt.

## v1.1 bis v3.1

Die Aufbauphase — vom ersten Spielebrowser über Boxart, Musik,
Joypad-Bedienung, RetroAchievements, Spielzeit-Tracker und
Trophäenraum bis zum CRT-Modus. Im
[Archiv](docs/CHANGELOG_ARCHIV.md) einzeln aufgeführt.
