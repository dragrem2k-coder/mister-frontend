# Dragend PC – das Zusatzprogramm für Windows und Linux

**Fertig zum Herunterladen: [Dragend-PC.exe im eigenen Release pc-v2.9](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9)** – getrennt vom Release von Dragend selbst; unter *Releases* das mit „pc-v“ im Namen. Für Linux liegt dort `Dragend-PC-Linux.tar.gz` (Beta, seit 2.9).

Dragend auf die SD-Karte eines fertigen MiSTer bringen, Cover und Miniaturen
direkt auf der Karte rechnen, Spielstände auf den PC sichern (alles seit 1.7),
Miniaturen auf dem PC rechnen – seit 1.3 auch in einem Durchgang mit dem
Laden der fehlenden Cover –, Cover-Ordner zuordnen und hochladen, ROMs
(auch ganze Ordner mit Unterordnern) aufs MiSTer laden, Statistik. Findet
den MiSTer im Heimnetz von selbst. Verbindet sich über die *Verwaltung im
Browser* des Frontends (am MiSTer: System → Netzwerk & Stream → Verwaltung im
Browser) – kein SSH, kein Passwort. Anleitung:
[Dragend mit dem PC einrichten (PDF)](../docs/Dragend_mit_dem_PC.pdf), ausführlich
im Handbuch, Abschnitt 13k.

| Datei | Zweck |
|---|---|
| `dragend_pc.py` | Das Programm (Oberfläche: CustomTkinter 5.2.2 auf tkinter, dunkel in den Logo-Farben; Ziehen und Ablegen mit tkinterdnd2) |
| `dragend_pc_netz.py` | Verbindung zum MiSTer (Port 8090), Suche im Heimnetz |
| `dragend_pc_arbeit.py` | Miniaturen-, Cover- und ROM-Läufe, seit 1.3 der Komplettlauf (Cover holen + Miniaturen) – ohne Oberfläche |
| `dragend_pc_cover.py` | Fehlende Cover am PC holen, erst vom Webhost, dann Libretro, dann GitHub – Zuordnung wortgleich aus `mister_boxart.py` (seit 1.3) |
| `dragend_pc_karte.py` | Dragend auf die SD-Karte bringen – dieselben Regeln wie `Frontend_Install_Offline.sh` (seit 1.7) |
| `dragend_pc_kartenmini.py` | Cover und Miniaturen auf der SD-Karte: der Komplettlauf ohne MiSTer (seit 1.7) |
| `dragend_pc_mister.py` | Lässt Dragends eigenen Code am PC die Karte ansehen und den Miniaturen-Auftrag schreiben, in einem eigenen Prozess (seit 1.7) |
| `dragend_pc_sicherung.py` | Spielstände und Einstellungen sichern, Spielstände zurückbringen (seit 1.7), auch übers Netz (seit 1.9) |
| `dragend_pc_town.py` | Bei der Dragend Town anmelden, das Town-Fenster öffnen (seit 1.9) |
| `dragend_pc_pruefen.py` | „Karte prüfen“, liest nur (seit 1.9) |
| `dragend_pc_seiten.py` | Die Seiten von 1.9: Mein MiSTer, Dragend Town, Cover-Fenster (seit 1.9) |
| `dragend_pc_fenster.py` | Die Fenster „Neue Karte vorbereiten“ und „ROM patchen“ (seit 2.0) |
| `dragend_pc_fusion.py` | Mr. Fusion laden, prüfen und auf die Karte schreiben, nur Windows (seit 2.0) |
| `dragend_pc_patch.py` | IPS, UPS und BPS anwenden (seit 2.0) |
| `dragend_pc_dateien.py` | Dateien auf dem MiSTer und update_all, ab Build 478 (seit 2.0) |
| `dragend_pc_erfolge.py` | Seite „Erfolge“: RetroAchievements, ab Build 480 (seit 2.2) |
| `dragend_pc_lesen.py` | Seite „Anleitungen & Tests“, ab Build 480 (seit 2.2) |
| `dragend_pc_merken.py` | Gemerkte Listen und der Knopf „Neu einlesen“ (seit 2.3) |
| `dragend_pc_laden.py` | Das Fenster „Bilder & Anleitungen laden“: aus den Sammlungen von update_all, je System oder Spiel, ab Build 498 (seit 2.7) |
| `dragend_pc_uebersicht.py` | In diesem Fenster die Übersicht über alle Systeme, mit Kreuzen und Vorher/Nachher (seit 2.8) |
| `dragend_pc_auswahl.py` | Die Auswahlliste mit Mausrad, überall im Programm (seit 2.8) |
| `dragend_pc_linux.py` | Was unter Linux anders ist: Mausrad, Umgebung für fremde Programme (seit 2.9) |
| `dragend_pc_stream.py` | Die Seite „Streamer“: Schalter, Timer und Todeszähler des Stream-Overlays, ab Build 473 (seit 2.1) |
| `dragend_pc_update.py` | Hinweis auf neue Fassungen (seit 1.7) |
| `dragend_kern.py` | Der Rechenkern – Kopien aus `fe/art.py`, Byte für Byte geprüft |
| `dragend.ico`, `dragend.png` | Das Programmsymbol – das Drachen-Emblem aus dem Dragend-Logo (`tools/pc_icon_erzeugen.py`) |
| `RELEASE.md` | Der Text des Release auf GitHub, Englisch zuerst |
| `bauen_pc.bat` | Die EXE selbst bauen (sonst baut sie GitHub) |
| `starten_pc.bat` | Ohne EXE mit Python starten |
| `bauen_linux.sh` | Das Programm für Linux selbst bauen (sonst baut es GitHub) |
| `LINUX.txt` | Liegt dem Linux-Paket bei |

**Wie die EXE auf GitHub entsteht:** `.github/workflows/dragend_pc.yml`
baut sie auf einem Windows-Rechner von GitHub, prüft den Rechenkern und
legt bei einem Tag `pc-v…` ein Release mit `Dragend-PC.exe` an. Danach baut ein
zweiter Auftrag die Linux-Fassung und legt sie dazu (seit 2.9):

```
git tag pc-v1.0
git push origin pc-v1.0
```

Ohne Tag („Run workflow“ unter *Actions*) liegt die EXE als Artefakt am
Lauf. Geprüft wird das Programm in `tools/test_dragend_pc.py` (mit der
echten Oberfläche unter einem virtuellen Bildschirm), die Seite *Einrichten*
in `tools/test_dragend_pc_karte.py` gegen den echten Offline-Installer, die
Seite *SD-Karte* in `tools/test_dragend_pc_kartenmini.py` mit dem echten Dragend.

---

# Dragend-Town am PC – wer ist gerade online?

Ein kleines Fenster zeigt, wer gerade am MiSTer ist, was er spielt und seit
wann, dazu offene Netplay-Räume und die letzten Meldungen. Es fragt alle
15 Sekunden den Town-Bot und liest nur: Es schreibt nichts in den Kanal und
macht einen selbst nicht „online“. Der Bot braucht dafür keine Änderung.

1. `starten_town.bat` startet das Programm mit Python. `bauen_town.bat` baut
   daraus `dist\Dragend-Town.exe`, die ohne Python läuft.
2. Beim ersten Start Adresse und Town-Schlüssel eintragen, dieselben wie in
   Dragend. Oder *Aus town.json übernehmen …* und die Datei
   `/media/fat/frontend/town.json` des MiSTer wählen. **Nicht neu
   `/anmelden`:** Dann gilt der Schlüssel am MiSTer nicht mehr.
3. Auf Wunsch: *Fenster immer im Vordergrund* und *Bescheid sagen, wenn
   jemand kommt*.

Zu sehen ist nur, wer in Dragend die Town-Tafel eingeschaltet hat, und das
Spiel nur, wenn er auch das zeigt. Der Schlüssel ist geheim. Er liegt in
`%APPDATA%\Dragend-Town\town.json`, diese Datei nicht weitergeben.

| Datei | Zweck |
|---|---|
| `dragend_town_pc.py` | Das Programm, nur Standardbibliothek (tkinter), deutsch und englisch |
| `starten_town.bat` | Mit Python starten |
| `bauen_town.bat` | Die EXE bauen |

Geprüft wird es in `tools/test_town_pc.py`, gegen den echten Code des Bots.

---

# Dragend-Server – nur für den, der eine Town betreibt

Bedient den Linux-Rechner mit Town-Bot und Netplay-Server von Windows aus.
**Mitspieler brauchen es nicht**, für sie gibt es Dragend PC.

- *Übersicht*: Läuft alles, wer ist da, Dienste und Rechner neu starten
- *Protokoll*, *Spieler* (sperren, Netplay freigeben, neuer Schlüssel,
  löschen) und *Chat*
- *Sicherungen*: jetzt sichern, ansehen, auf den PC holen, zurückspielen
- *USB-Platte*: Dateien ansehen, holen, hinaufschicken. Gelöschtes kommt in
  einen Papierkorb auf der Platte, der Ordner des Bots ist geschützt
- *Bot-Update* von GitHub oder aus einem Paket. Vorher wird gesichert, und
  startet der neue Bot nicht, kommt der alte zurück

1. `bauen_server.bat` baut `dist\Dragend-Server.exe`.
2. Unter *Verbindung* Adresse und Linux-Benutzer eintragen und *Zugang
   einrichten* drücken. In dem Fenster, das aufgeht, fragt Linux selbst nach
   dem Passwort. Das Programm sieht es nicht.

Benutzt wird das `ssh.exe` von Windows mit einem eigenen Schlüssel
(`.ssh\dragend_server`). Ohne Passwort darf es auf dem Server nur die beiden
Dienste starten und anhalten und den Rechner neu starten. Installiert wird dort
nichts. *Zugang entfernen* nimmt Schlüssel und Freigabe wieder weg.

| Datei | Zweck |
|---|---|
| `dragend_server_pc.py` | Das Programm (Oberfläche) |
| `dragend_server_netz.py` | Verbindung über SSH, Paket von GitHub |
| `dragend_server_fern.py` | Läuft auf dem Server, wird bei jeder Anfrage mitgeschickt |
| `bauen_server.bat` | Die EXE bauen |

Geprüft wird es in `tools/test_dragend_server.py` gegen einen nachgebauten
Server mit dem echten Code des Bots, mit `--fenster` auch die Oberfläche.

---

# Älter: Dragend – Miniaturen am PC (über SSH)

Abgelöst durch Dragend PC oben. Bleibt für alle, die es so gewohnt sind.


Das Verkleinern der Cover ist auf dem MiSTer der mit Abstand teuerste
Posten: ein voller Durchlauf von *Miniaturen vorbereiten* dauert je nach
Sammlung Stunden. Derselbe Bestand ist auf einem PC in Minuten durch.

Dieses Werkzeug nimmt dem MiSTer genau diesen Teil ab.

## In drei Schritten

**1. Auf dem MiSTer:**
System → Cover & Spieldaten → Erweitert → **„Miniaturen-Auftrag für den PC schreiben"**

Das Frontend schreibt `/media/fat/frontend/miniatur_auftrag.json` und
meldet, wie viele Miniaturen darin stehen. Gerechnet wird dabei nichts.

**2. Am PC:**
`Dragend-Miniaturen.exe` starten (oder `starten.bat`), Name oder IP des
MiSTer eintragen, **Start**.

Vorgabe ist `MiSTer` / Benutzer `root` / Passwort `1234` — die
Standardwerte eines MiSTer. Wer sie geändert hat, trägt seine eigenen
ein. Das Passwort wird **nicht** gespeichert.

**3. Fertig.** Beim nächsten Frontend-Start liegen die Miniaturen da.

## Die EXE bauen

`bauen.bat` doppelklicken. Das Skript holt Python-Pakete und legt
`dist\Dragend-Miniaturen.exe` an — eine einzelne Datei, die danach ohne
Python auf jedem Windows-Rechner läuft.

Voraussetzung ist einmalig Python von <https://www.python.org/downloads/>,
beim Installieren **„Add python.exe to PATH"** ankreuzen.

Wer kein eigenständiges Programm braucht: `starten.bat` startet das
Skript direkt.

## Warum der Umweg über eine Auftragsdatei

Naheliegend wäre, das Programm einfach auf den Cover-Ordner der
SD-Karte loszulassen. Das geht schief, und zwar leise.

Der Schlüssel, unter dem eine Miniatur abgelegt wird, ist

```
sha1(Pfad | Kastenbreite | Kastenhöhe | Dateigröße | Änderungszeit | Verfahrensnummer)
```

Drei dieser sechs Bestandteile sind vom PC aus nicht zuverlässig zu
bekommen:

| Bestandteil | Das Problem |
|---|---|
| **Pfad** | Über eine Freigabe heißt er `E:\...`, auf dem MiSTer `/media/fat/...`. Umlaute können anders kodiert sein. |
| **Änderungszeit** | FAT32 kennt nur Zwei-Sekunden-Schritte, dazu kommen Zeitzonen-Versätze. Eine Sekunde daneben genügt. |
| **Kastengrößen** | Sie hängen am Layout (Liste/Raster/Galerie, CRT gegen HDMI, Bildrand, Kastenstufen) — eine nachgebaute Rechnung läuft irgendwann auseinander. |

Stimmt davon etwas nicht, legt der PC fleißig Miniaturen ab, die der
MiSTer nie findet — und man merkt es erst, wenn nach Stunden nichts
schneller geworden ist.

Deshalb kommen Schlüssel **und** Kastengrößen fertig aus dem Frontend,
aus genau dem Code, der sie im Betrieb benutzt. Dieses Programm trifft
keine einzige eigene Annahme darüber.

## Was hier bewusst anders ist als auf dem MiSTer

JPEG-Cover werden am PC in voller Auflösung dekodiert. Der MiSTer lässt
TurboJPEG verkleinert dekodieren (1/2, 1/4, 1/8), weil ihm sonst die
Rechenzeit davonläuft.

Die **Zielgröße** ist in beiden Fällen dieselbe — sie kommt aus
`zielmass()` und den echten Dateimaßen. Nur die Bildpunkte, über die
gemittelt wird, sind am PC die feineren. Das Ergebnis ist also nicht
schlechter, sondern minimal besser; es ist nur nicht bitgleich. Auf den
Cache-Schlüssel hat das keinen Einfluss.

Bei PNG-Covern — der Normalfall — ist das Ergebnis **bitgenau
identisch**. `tools/test_pc_kern.py` weist das über Zufallsbilder nach.

## „Scharf verkleinern“ (seit Build 390)

Wer am MiSTer *scharf verkleinern* eingeschaltet hat, bekommt Miniaturen
unter einem anderen Schlüssel. Bis Build 389 stand das nicht im Auftrag,
und das Werkzeug rechnete immer weich – solche Miniaturen passten dann
nicht zum Schlüssel. Jetzt steht `"scharf"` im Auftrag, und das Werkzeug
rechnet entsprechend (`verkleinern_nearest()` in `dragend_kern.py`).
**Eine ältere EXE bitte neu bauen.**

Ohne Installation geht es inzwischen auch im Browser: Verwaltung im
Browser → Reiter *Miniaturen* (Handbuch 13j).

## Dateien

| Datei | Zweck |
|---|---|
| `dragend_miniaturen.py` | Das Programm: Oberfläche, SSH/SFTP, Arbeitsverteilung |
| `dragend_kern.py` | Der Rechenkern — Kopien der Skalierroutinen aus `fe/art.py` |
| `bauen.bat` | Baut die EXE |
| `starten.bat` | Startet das Skript direkt |

`dragend_kern.py` enthält **Kopien**. Kopien laufen auseinander, und
hier fiele es nicht auf. Deshalb vergleicht `tools/test_pc_kern.py` bei
jedem Testlauf Byte für Byte gegen das Original, und
`tools/test_pc_durchstich.py` schickt einen echten Auftrag durch die
ganze Kette bis zurück zu `thumb_cache_has()`.

## Kommandozeile

Für Skripte und den Linux-/Mac-Einsatz:

```
python3 dragend_miniaturen.py --cli --host 192.168.178.160 --passwort 1234
```

## Wenn etwas nicht klappt

**„Keine Auftragsdatei gefunden"** – Schritt 1 auf dem MiSTer fehlt.

**„Das Frontend benutzt Verfahren X, dieses Programm kennt Y"** – EXE und
Frontend stammen aus verschiedenen Builds. Das Werkzeug bricht bewusst
ab, statt unauffindbare Miniaturen anzulegen. Beide auf denselben Stand
bringen.

**Verbindung schlägt fehl** – Läuft der MiSTer? Antwortet er auf `ping`?
SSH ist auf dem MiSTer ab Werk an; wurde das Passwort geändert, muss das
neue eingetragen werden.
