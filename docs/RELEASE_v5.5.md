# Release-Text für Dragend v5.5

Zum Einfügen in GitHub unter *Releases → Draft a new release*:
Tag **`Dragend_v5.5`** (auf `main`), Titel **„Dragend v5.5 – sofort
weiterspielen, eigene Tasten je Spiel, neues Systemmenü, Dragend-OSD“**.
Alles ab der Linie unten in das Beschreibungsfeld kopieren. Keine Dateien
anhängen – installiert und aktualisiert wird wie immer über
`Frontend_Install.sh` bzw. das Update im Frontend.

---

## Dragend v5.5

Siebzehn Builds seit v5.4 (456–472).

- **Sofort weiterspielen:** Dragend merkt sich beim Verlassen eines Spiels die
  Stelle samt Bild. Beim nächsten Start geht es genau dort weiter, auch wenn
  der MiSTer dazwischen aus war. Für NES, SNES, PlayStation, Game Boy, Game
  Boy Advance und Master System. Eigene Savestates bleiben unangetastet.
- **Eigene Tasten und Einstellungen für ein einzelnes Spiel:** einschalten im
  Kontextmenü (X am Pad, F1). Spielstände und Erfolge bleiben dieselben.
- **Neue Ladebildschirme:** zehn kleine Szenen im Stil des Systems, mit dem
  Cover des Spiels.
- **Neues Systemmenü:** 15 Gruppen mit klaren Namen, keine länger als zwölf
  Zeilen, dazu „Einstellung suchen“. „Was macht das?“ gibt es jetzt auch auf
  Englisch, ebenso alle PDF-Anleitungen.
- **Dragend-OSD (Beta):** Dragend ersetzt auf Wunsch das Menü des MiSTer, ist
  nach dem Einschalten gleich da und zeigt HDMI und Röhre gleichzeitig. Der
  Installer fragt danach, Vorgabe bleibt die normale Variante. Einrichten und
  entfernen geht auch später mit *Scripts → Frontend_OSD_Beta*. Es ist neu und
  auf wenigen Geräten geprüft, Rückmeldungen sind willkommen.
- **Schneller:** Das Menü steht nach dem Einschalten früher. Im Raster kommt
  ein Schritt beim Halten der Taste im Schnitt nach 77 statt 93 ms (gemessen
  auf einem DE10-Nano unter dem Dragend-OSD).
- **Miniaturen in einem Durchgang:** Mit dem Dragend-OSD und „HDMI + CRT“
  entstehen beide Größen zusammen.
- **Dragend-Town übersichtlicher:** Chat und das, was passiert, stehen
  getrennt, mehrere Erfolge in einer Zeile.
- **Dragend-Town am PC:** ein kleines Fenster zeigt, wer online ist und was er
  macht (Ordner `pc_tools/`, braucht Python).
- **Behoben:** Der Installer beschädigte fremde Programme im Ordner `Scripts`
  (Danke an dgoosse). Ein Skript aus dem MiSTer-Menü konnte den MiSTer
  blockieren. Mit RetroAchievements reagierte das Pad kurz nach dem Start bis
  zu acht Sekunden nicht. Die Vorführung blieb ohne Tastatur stehen.
- **Entfallen:** der Bildschirmspiegel (`:8080/mirror`). Fürs Streamen eine
  Capture-Karte am HDMI-Ausgang nehmen und die alte Browserquelle in OBS
  löschen. Das Stream-Overlay bleibt.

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

Am Bot ändert sich nichts, es bleibt beim **Town-Bot 2.2**. Anleitungen:
[Einrichtung (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Town_Einrichtung.pdf),
[Bot und Netplay-Server auf einem Linux-Rechner (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Server_Linux.pdf),
[für Mitspieler (PDF)](https://github.com/dragrem2k-coder/mister-frontend/blob/main/docs/Dragend_Town_Mitspieler.pdf).

---

### English

Seventeen builds since v5.4:

- **Continue right where you stopped:** when you leave a game, Dragend
  remembers the spot and a picture. The next start continues exactly there,
  even if the MiSTer was switched off in between. For NES, SNES, PlayStation,
  Game Boy, Game Boy Advance and Master System. Your own savestates are left
  alone.
- **Own buttons and settings for a single game:** switch them on in the context
  menu (X on the pad, F1). Save games and achievements stay the same.
- **New loading screens:** ten small scenes in the style of the system, with the
  cover of the game.
- **New system menu:** 15 groups with clear names, none longer than twelve
  lines, plus “Find a setting”. “What does this do?” and all PDF guides are now
  available in English too.
- **Dragend OSD (beta):** if you like, Dragend replaces the MiSTer menu, is
  there right after power-on and shows HDMI and CRT at the same time. The
  installer asks, the default stays the normal variant. You can also set it up
  or remove it later with *Scripts → Frontend_OSD_Beta*. It is new and tested
  on few devices, feedback is welcome.
- **Faster:** the menu appears sooner after power-on. While holding a button in
  the grid, a step takes 77 instead of 93 ms on average (measured on a
  DE10-Nano under Dragend OSD).
- **Thumbnails in one go:** with the Dragend OSD and “HDMI + CRT” both sizes are
  made together.
- **Dragend Town easier to read:** chat and what is happening are separate,
  several achievements share one line.
- **Dragend Town on the PC:** a small window shows who is online and what they
  are doing (folder `pc_tools/`, needs Python).
- **Fixed:** the installer damaged other programs in the `Scripts` folder
  (thanks to dgoosse). A script started from the MiSTer menu could block the
  MiSTer. With RetroAchievements the pad did not respond for up to eight seconds
  shortly after the start. The presentation got stuck without a keyboard.
- **Removed:** the screen mirror (`:8080/mirror`). For streaming use a capture
  card on the HDMI output and delete the old browser source in OBS. The stream
  overlay stays.

Details:
[CHANGELOG_EN.md](https://github.com/dragrem2k-coder/mister-frontend/blob/main/CHANGELOG_EN.md).
Install or update: copy
[`Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)
to `/media/fat/Scripts/` and run it.

**Dragend PC is a separate download** – it is not attached to this
release: [Dragend PC pc-v1.4](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v1.4).
