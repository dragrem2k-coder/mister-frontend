# Release-Text für Dragend v5.4

Zum Einfügen in GitHub unter *Releases → Draft a new release*:
Tag **`Dragend_v5.4`** (auf `main`), Titel **„Dragend v5.4 – schneller
Start, Spiele löschen, Netplay, gemeinsame Wertungen“**. Alles ab der
Linie unten in das Beschreibungsfeld kopieren. Keine Dateien anhängen –
installiert und aktualisiert wird wie immer über `Frontend_Install.sh`
bzw. das Update im Frontend.

---

## Dragend v5.4

Fünfundvierzig Builds seit v5.3 (411–455).

- **Schneller da:** Bootlogo statt schwarzem Schirm, das Menü kommt zuerst.
  Gemessen: 7,2 s vom fertigen MiSTer-Menü bis zur Bedienung, bei 40 183
  Spielen. Raster, Galerie, Coverflow und Arcade laufen flüssiger.
- **Aufräumen am MiSTer:** Spiele löschen (auch Arcade, mit Papierkorb, ab
  Werk aus), Cover ohne Spiel finden, ROM-Ordner mit anderem Namen suchen.
- **Einrichten ohne Warten:** Boxarts und Miniaturen laden im Hintergrund.
  Pads sind so belegt wie im MiSTer-OSD.
- **Netplay** mit misternetplay: einrichten mit dem Pad, offene Räume sehen
  und beitreten (NES, SNES, Game Boy). Spiele werden nicht verteilt.
- **Dragend Town:** gemeinsame Wertungen, Ticker, Retro-Quiz des Tages.
- **Attract-Modus mit echtem Gameplay**, auch nur aus gewählten Systemen.
- **Außerdem:** ein Bild für Spiele ohne Cover, Ähnliche Spiele, Filter
  „nie gespielt“, die Vorführung in neun Kapiteln. Die Heft-Tests von
  kultboy.com laufen jetzt mit dem Einverständnis des Betreibers; lehnt die
  Seite den Zugriff ab, sagt Dragend das.

Alles Weitere: [CHANGELOG.md](https://github.com/dragrem2k-coder/mister-frontend/blob/main/CHANGELOG.md)

### Installieren / aktualisieren

Wer Dragend schon hat: das Frontend meldet das Update von selbst
(Einstellung *Auf Updates prüfen*, ab Werk an), dann *Scripts → Frontend
Install* noch einmal ausführen. Neu installieren:
[`Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)
nach `/media/fat/Scripts/` kopieren und ausführen. Mehr dazu:
[Installation und Update (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Installation_und_Update.pdf),
[Für Einsteiger (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Einsteiger.pdf).

### Dragend PC – eigener Download

**Dragend-PC.exe hängt nicht an diesem Release.** Das Windows-Programm
hat ein eigenes Release:
**[Dragend PC pc-v1.4](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v1.4)**
– dort die `Dragend-PC.exe` herunterladen. Für Dragend selbst braucht man
es nicht.

### Dragend-Town-Bot – nur für Betreiber einer Town

Für alles Neue braucht der Betreiber den **Town-Bot 2.2**; Mitspieler
brauchen nichts davon. Anleitungen:
[Einrichtung (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Town_Einrichtung.pdf),
[Bot und Netplay-Server auf einem Linux-Rechner (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Server_Linux.pdf),
[für Mitspieler (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Town_Mitspieler.pdf).

---

### English

Forty-five builds since v5.3:

- **Ready sooner:** boot logo instead of a black screen, the menu comes
  first. Measured: 7.2 s from the finished MiSTer menu to ready, with 40,183
  games.
- **Tidying up on the MiSTer:** delete games (arcade too, with a bin, off by
  default), find covers without a game, find ROM folders with another name.
- **Setup without waiting:** box art and thumbnails load in the background.
  Pads are mapped as in the MiSTer OSD.
- **Netplay** with misternetplay: set up with the pad, see and join open rooms
  (NES, SNES, Game Boy). No games are distributed.
- **Dragend Town:** shared ratings, ticker, retro quiz of the day.
- **Attract mode with real gameplay**, a picture for games without a cover,
  similar games, and a presentation in nine chapters.

Details:
[CHANGELOG_EN.md](https://github.com/dragrem2k-coder/mister-frontend/blob/main/CHANGELOG_EN.md).
Install or update: copy
[`Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)
to `/media/fat/Scripts/` and run it.

**Dragend PC is a separate download** – it is not attached to this
release: [Dragend PC pc-v1.4](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v1.4).
