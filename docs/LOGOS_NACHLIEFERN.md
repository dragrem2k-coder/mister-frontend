# Kategorie-Logos für die neuen Systeme

Mit Build 79 kennt das Frontend 48 Spielesysteme. Build 80 bringt neun
weitere Logos mit, damit sind es **33 von 48**. Die restlichen **15**
zeigen bis auf Weiteres den dezenten Platzhalter. Das ist kein Fehler
und stört nichts; die Kategorie funktioniert vollständig.

Acht Logos, die schon länger im Repo lagen
(`frontend/sysart/_weitere_systeme_noch_nicht_unterstuetzt/`), sind
bereits mit Build 79 an ihren Platz gerückt: Atari 5200/7800, Jaguar,
ColecoVision, CD-i, Sega 32X, Super Game Boy und TurboGrafx-CD.

## Mit Build 80 dazugekommen

3DO, Atari 2600, Atari Lynx, Famicom Disk System, Gamate,
Intellivision, Neo Geo CD, Vectrex, WonderSwan.

Sie liegen fest im Repo unter `frontend/sysart/` und kommen deshalb bei
jeder Installation und jedem Update automatisch mit — es muss nichts
von Hand kopiert werden.

## Format

| | |
|---|---|
| Breite | **900 Pixel** |
| Höhe | **höchstens 450 Pixel** — bei hochkantem Motiv entscheidet die Höhe, die Breite fällt dann kleiner aus (das 3DO-Logo ist so 234x450 statt 900x1729) |
| Hintergrund | **RGB 28, 32, 44** — dieselbe Farbe wie die Karte, sonst hebt sich das Logo als heller oder schwarzer Kasten ab |
| Rand | randlos auf das Motiv zugeschnitten |
| Format | `.art` (ART1) |

## Umwandeln

Dafür gibt es seit Build 80 ein eigenes Werkzeug —
`PC-Tools/art_convert.py` ist für **Boxart** da und skaliert auf die
kleinen Kästen, das passt hier nicht:

```bash
# Logo mit echter Transparenz - einfachster Fall:
python PC-Tools/sysart_convert.py logo.png frontend/sysart/SG1000.art

# Logo auf schwarzem oder weissem Grund:
python PC-Tools/sysart_convert.py logo.webp frontend/sysart/SG1000.art --fluten

# Schwarze Schrift auf hellem Grund (wäre auf der dunklen Karte unsichtbar):
python PC-Tools/sysart_convert.py logo.png frontend/sysart/SG1000.art \
    --fluten --aufhellen

# Vorlage, bei der das Transparenz-Schachbrett ins Bild gemalt ist:
python PC-Tools/sysart_convert.py logo.png frontend/sysart/SG1000.art --karo

# Zum Ansehen, bevor es ins Repo geht:
python PC-Tools/sysart_convert.py logo.png /tmp/probe.art --vorschau /tmp/probe.png
```

Die Optionen im Klartext:

| Option | Wofür |
|---|---|
| `--fluten` | entfernt einen einfarbigen Hintergrund vom Bildrand her. Konturen mitten im Logo bleiben stehen, weil die Flutfüllung dort nicht hinkommt. |
| `--karo` | entfernt helle, farblose Flächen im **ganzen** Bild — für Vorlagen, bei denen das graue Schachbrettmuster als echte Pixel drinsteht (Atari 2600 und Famicom Disk System lagen so vor). |
| `--aufhellen` | dreht schwarze Schrift in Weiß. Farbige Teile bleiben unangetastet, weil sie Sättigung haben. |
| `--toleranz` | Farbtoleranz der Flutfüllung, Standard 40. Bei JPEG-Vorlagen höher (60 hat beim Lynx-Logo gereicht). |

**Der Dateiname muss exakt der Systemschlüssel sein** — die Liste steht
unten. `python3 tools/test_sysart_logos.py` prüft danach Größe,
Hintergrundfarbe und ob der Name überhaupt zu einem System gehört.

## Was noch fehlt

| System | Dateiname |
|---|---|
| Adventure Vision | `ADVENTUREVISION.art` |
| Arcadia 2001 | `ARCADIA.art` |
| Astrocade | `ASTROCADE.art` |
| Casio PV-1000 | `CASIOPV1000.art` |
| Channel F | `CHANNELF.art` |
| CreatiVision | `CREATIVISION.art` |
| Game & Watch | `GAMENWATCH.art` |
| Game Gear | `GAMEGEAR.art` |
| Mega Duck | `MEGADUCK.art` |
| Odyssey 2 | `ODYSSEY2.art` |
| Pocket Challenge V2 | `POCKETCHALLENGEV2.art` |
| Pokemon Mini | `POKEMONMINI.art` |
| SG-1000 | `SG1000.art` |
| VC 4000 | `VC4000.art` |
| WonderSwan Color | `WONDERSWANCOLOR.art` |

Der Reihe nach ist völlig in Ordnung — jede Datei wirkt sofort, ohne
dass am Code etwas geändert werden muss. Eine Akzentfarbe hat jedes
dieser Systeme bereits (siehe `SYSTEM_ACCENT` in `frontend.py`); sie
umrahmt das Logo und färbt die Auswahl in der Liste.

## Kein eigenes Logo nötig

**SuperGrafx** braucht keins: `.sgx`-Dateien laufen auf dem
TurboGrafx16-Core und erscheinen deshalb in der Kategorie
**TurboGrafx16** (siehe `fe/systems.py`) — eine eigene Kategorie gibt es
dafür nicht.

## Gerätefotos statt Abzeichen (Build 314)

Die drei neuen Hauptseiten — **Kachelwand**, **Dashboard** und
**Karussell**, umschaltbar unter *System → Listen & Hauptseite →
„Kategorien sortieren und ausblenden"* — holen ihr Kategoriebild **zuerst** aus

```
/media/fat/frontend/sysart_foto/<Systemkey>.art
```

und erst dann aus `sysart/`. Mitgeliefert werden 24 freigestellte
Gerätefotos (seit Build 331 auch C64, Amiga, Amstrad CPC und 486er-PC); alles andere fällt automatisch auf das Abzeichen
zurück, und die drei klassischen Ansichten (Liste, Raster, Galerie)
bleiben ganz bei den Abzeichen.

### Eigene Fotos nachliefern

```
python3 PC-Tools/sysart_foto_convert.py \
    NES=fotos/nes.jpg SNES=fotos/snes.jpg \
    --ziel frontend/sysart_foto --vorschau /tmp/kontakt.png
```

Der Name links vom `=` ist derselbe Systemkey wie bei den Abzeichen
(die Tabelle weiter oben). Das Werkzeug nimmt den Studiohintergrund
weg, stellt das Gerät frei und setzt es mittig in eine Kachel von
**420×320** Punkten mit dem Grund **C_PANEL (28,32,44)**.

Drei Dinge, die man wissen sollte:

- **Quer, nicht hochkant.** Die Abzeichen sind 320×420, die Fotos
  420×320 — eine Konsole mit Controller daneben liegt quer, und im
  Kachelfeld der Kachelwand füllt eine 4:3-Kachel 239 statt 139
  Punkte Breite. Hochkantige Vorlagen (Game Boy, Automat) stehen
  einfach mit Luft links und rechts; die ist C_PANEL und damit auf
  der Karte unsichtbar.
- **Kein Alphakanal.** Das Frontend blittet `.art` undurchsichtig und
  sieht Transparenz gar nicht an. Was im Bild steht, steht auf dem
  Schirm — deshalb der feste Grund.
- **Weiss auf weissem Grund.** Die Flutfüllung kommt nur vom Bildrand
  her; Weiss, das vom Motiv eingeschlossen ist (ein Controllerkabel,
  das eine Schleife bildet), bleibt sonst als Fleck stehen. Dafür
  gibt es die Lochsuche. Bleibt bei einem eigenen Foto trotzdem etwas
  stehen oder wird zu viel entfernt, hilft `--loecher-anteil`
  (Vorgabe 0.0045) oder `--toleranz` (Vorgabe 52).

### Nachbearbeitung (seit Build 331)

Drei Schalter für Fotos, bei denen die Freistellung allein nicht reicht:

| Schalter | Wofür | Gebraucht bei |
|---|---|---|
| `--saum N` (mit `--saum-hell`) | N Punktreihen hellen, farblosen Saum am Geräterand abtragen | Amstrad: grauer Schattenkranz um das schwarze Gehäuse (`--saum 60 --saum-hell 140`) |
| `--inseln A` | abgetrennte Reste kleiner als A × die größte Fläche entfernen | 486er: Schattenstriche neben dem Turm |
| `--weg X,Y` | einen eingeschlossenen Hintergrundrest an dieser Stelle des Originals entfernen (mehrfach) | Amstrad: Tischfläche zwischen Monitorfuß, Kabeln und Tastatur |

Die vier Computerfotos sind so entstanden:

```
python3 PC-Tools/sysart_foto_convert.py AMIGA=Amiga500.jpg C64=Commodore64.jpg \
    --inseln 0.01 --loecher-anteil 0.02
python3 PC-Tools/sysart_foto_convert.py AMSTRAD=Amstrad_CPC_6128.jpg \
    --saum 60 --saum-hell 140 --inseln 0.01 --weg 550,515 --weg 290,510 \
    --weg 291,536 --weg 329,549 --weg 414,529 --weg 458,542
python3 PC-Tools/sysart_foto_convert.py AO486=486_pc.jpg --neutral --toleranz 20 \
    --inseln 0.02
```

`--loecher-anteil 0.02` bei Amiga und C64: sonst gilt das weiße
Zifferblatt auf dem Workbench-Bildschirm bzw. das Diskettenetikett als
eingeschlossener Hintergrund und verschwindet.

## Abzeichen aus einem Kartenblatt (Build 331)

`PC-Tools/sysart_karten.py` macht aus einem Blatt mit Pixel-Karten
(Gerät auf weißer Karte, farbiger Rand, Schriftband) Abzeichen in der
Form aller anderen: beiges Oval mit Treppenkante, Gerät oben, Name in
dunkler schmaler Schrift darunter, 320×420 auf C_PANEL. Der Name wird
neu gesetzt (Tabelle `KARTEN` im Werkzeug) — aus „HOME COMPUTER" auf
dem Blatt wurde so „AMSTRAD CPC".

```
python3 PC-Tools/sysart_karten.py blatt.png --ziel frontend/sysart \
    --vorschau /tmp/karten.png
```

## Bildquellen der Computerfotos

Die Herkunft der vom Nutzer geschickten Fotos ist von hier aus nicht
nachprüfbar. Amiga 500 und Commodore 64 entsprechen den bekannten
Wikimedia-Commons-Fotos von Bill Bertram (CC BY-SA 2.5) — wer das
Repository weitergibt, nennt ihn dabei. Der 486er ist ein 3D-Rendering
unbekannter Herkunft, das Amstrad-Foto ebenfalls; vor einer
Veröffentlichung klären.

