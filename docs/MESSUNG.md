# Messergebnisse

Gemessen mit dem eingebauten Bench (`python3 frontend.py --bench`, siehe
[README](../README_DE.md#selbst-nachmessen---bench)).

English: [MEASUREMENTS.md](MEASUREMENTS.md)

## Builds 464 und 465 (26.12.2026)

Derselbe DE10-Nano, gemessen unter dem Dragend-OSD, Test 22. Je Build drei
oder vier Läufe.

| | vorher | nachher |
|---|---|---|
| Raster halten, Abstand der Schritte im Schnitt (Build 464) | 92 bis 94 ms | **76 bis 78 ms** |
| dasselbe, Mitte | 86 bis 88 ms | 65 bis 69 ms |
| Nachsehen, ob ein Skript läuft (einmal je Sekunde) | 39 bis 44 ms | 4 ms |
| Einschalten: Dragends Anteil bis zum ersten Menübild (Build 465) | 3,03 s | **2,41 s** |

Nach dem ersten Menübild baut Dragend noch 0,6 bis 0,7 s das Systemmenü. Seiten
im Raster, deren Cover noch nicht geladen sind, brauchen weiter 100 bis 260 ms.
Die Galerie ist gleich schnell geblieben.

## Einschalten, Build 453 (24.12.2026)

Bench 36, derselbe DE10-Nano, 40 183 Spiele in 29 Kategorien. Gezählt ab
dem Moment, in dem MiSTers Menü fertig ist. Je ein Einschalten:

| | Build 451 | Build 453 |
|---|---|---|
| Bootlogo von Dragend steht | 1,9 s | 2,4 s |
| Dragend bedienbar | 10,5 s | **7,2 s** |

| Wo die Zeit bleibt (Build 453, kalt) | |
|---|---|
| Module laden | 1 021 ms |
| Spieleliste (`scan_games`) | 948 ms |
| Erstes Menübild | 1 098 ms |
| Logos zum Laden vormerken | 404 ms |

Der erste Start nach dem Update auf Build 452 brauchte 15,3 s, davon 7,5 s
für die Module. Seit Build 453 übersetzt sie das Update selbst.

Start aus dem laufenden System, alles im Speicher: 2 083 ms bis die
Kategorien bereitstehen (0,052 ms je Spiel; Build 447: 3 040 ms). Coverflow
bei gehaltener Taste, Cover von der Karte: 39,6 ms je Schritt (Build 451;
Build 447: 49,6 ms).

## Stand Build 447 (23.12.2026)

DE10-Nano, Linux 6.18.38-MiSTer, Python 3.9.6, 1920×1080, libdragend
Version 10, 40 183 Spiele in 29 Kategorien (Bench 34, ein Lauf).

| Zwischen Geräten vergleichbar (erzeugtes Bild 1200×1600) | |
|---|---|
| Verkleinern auf 578×770, Flächenmittel (C) | 126,1 ms |
| Verkleinern auf 578×770, Nearest (C) | 20,6 ms |
| Verkleinern auf 176×235, Flächenmittel (C) | 42,6 ms |
| Verkleinern auf 176×235, Nearest (C) | 4,0 ms |
| **C gegenüber Python** | **×135** |
| Miniatur 578×770 packen und schreiben / lesen und entpacken | 730 ms / 94 ms |
| PNG 1200×1600 lesen und dekodieren | 276 ms |
| Ganzes Bild kopieren (7,9 MB) | 13,8 ms |

| Hängt von der Sammlung ab | |
|---|---|
| Start bis Kategorien bereit | 3 040 ms (0,076 ms je Spiel) |
| Vorarbeit nach dem Start (Cover-Verzeichnisse, 56 588 Einträge) | 1,1 s, davon 0,5 s im Hauptprozess; beim ersten Mal 6,7 s |
| Kategorie mit 1 259 Einträgen öffnen | 231 ms, danach 123 ms |
| Rückkehr aus einem Spiel ab der Ausstiegs-Taste (Median aus 20) | 2 549 ms |

| Scrollschritt, Cover im Speicher (Median) | Hauptseite | Spieleliste |
|---|---|---|
| Liste | 9,0 ms | 28,3 ms |
| Raster | 11,2 ms | 13,2 ms |
| Galerie | 19,6 ms | 24,2 ms |
| Kachelwand / Coverflow | 15,6 ms | 23,5 ms |
| Dashboard | 19,0 ms | – |
| Karussell | 30,4 ms | – |

Alles darunter ist die erste Messung vom September. Sie bleibt zum
Vergleich stehen.

## Gerät (erste Messung, Build 179)

| | |
|---|---|
| Hardware | DE10-Nano |
| System | Linux 5.15.1-MiSTer (armv7l), Python 3.9.6 |
| Anzeige | 1920×1080 |
| C-Modul | libdragend Version 3 |
| Bestand | 30 064 Spiele in 22 Kategorien |
| Stand | Build 179, 21.09.2026 |

## Bildkette — zwischen Geräten vergleichbar

Gerechnet an einem **erzeugten** Testbild von 1200×1600 Bildpunkten,
unabhängig davon, was auf der Karte liegt. Drei Läufe:

| | Lauf 1 | Lauf 2 | Lauf 3 |
|---|---|---|---|
| Verkleinern auf 578×770, Flächenmittel (C) | 114,50 ms | 111,70 ms | 112,13 ms |
| Verkleinern auf 578×770, Nearest (C) | 26,65 ms | 26,13 ms | 26,21 ms |
| Verkleinern auf 176×235, Flächenmittel (C) | 45,98 ms | 44,28 ms | 44,56 ms |
| Verkleinern auf 176×235, Nearest (C) | 3,89 ms | 3,81 ms | 3,93 ms |
| **C gegenüber Python** | **×121** | **×123** | **×124** |

Die drei Läufe liegen innerhalb von **2 %** beieinander.

578×770 ist der Kasten der Boxart-Spalte auf 1080p, 176×235 eine
Rasterkachel. „Nearest" ist das scharfe Verkleinern für Röhren
(*System → Cover & Spieldaten → Erweitert*) — am großen Kasten 4,3-mal, an der Kachel
11-mal billiger als das weiche Mitteln.

| Miniatur-Cache (Lauf 3) | |
|---|---|
| Miniatur 578×770 packen und schreiben | 694 ms |
| Miniatur 578×770 lesen und entpacken | 90 ms |
| PNG 1200×1600 lesen und dekodieren | 259 ms |

## Start

| | Lauf 1 | Lauf 2 | Lauf 3 |
|---|---|---|---|
| Start bis Kategorien bereit | 3 411 ms | 3 525 ms | 3 482 ms |
| **je Spiel** | **0,114 ms** | **0,117 ms** | **0,116 ms** |

Hängt vom Bestand ab, deshalb auch je Spiel angegeben.

## Scrollen

Lauf 3, gemessen in der Kategorie Arcade (1027 Einträge), je Schritt,
**ohne** das Warten auf den Bildaufbau:

| Spieleliste | Cover muss erst gerechnet werden | Cover liegt im Speicher |
|---|---|---|
| Liste | 264 ms | 79 ms |
| Raster | 72 ms | 50 ms |
| Galerie | 183 ms | 104 ms |

| Hauptseite | kalt | warm |
|---|---|---|
| Liste | 50 ms | 32 ms |
| Raster | 44 ms | 42 ms |
| Galerie | 77 ms | 74 ms |

**Wichtig beim Lesen:** „Cover muss erst gerechnet werden" ist die
Obergrenze. Beim echten Scrollen lässt das Frontend die Boxart-Spalte
aus, solange schnell geblättert wird, und rechnet erst beim
Stehenbleiben. Nach *Miniaturen vorbereiten* liegt der Alltag zwischen
beiden Spalten.

| Bildtransport | |
|---|---|
| Ganzes Bild kopieren (7,9 MB) | 12,6 ms |
| Warten auf den Bildaufbau (60 Hz) | +13,0 ms |

## Wie die Zahlen entstanden sind

Die ersten beiden Läufe haben vor allem Fehler **im Messwerkzeug**
gefunden — unter anderem hat der Bench anfangs zufällig in einer
Kategorie mit einem einzigen Eintrag gemessen, also ein Standbild. Die
Scroll-Zahlen oben stammen deshalb nur aus Lauf 3. Die Bildkette war
davon nie betroffen, weil sie nicht vom Bestand abhängt — daher dort
alle drei Läufe.

Eigene Messungen auf anderen Geräten, Auflösungen oder Bestandsgrößen
sind willkommen: `--bench` laufen lassen und `/tmp/dragend_bench.txt`
schicken.
