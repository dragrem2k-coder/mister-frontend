# Dragend Town Bot unter Linux

> Bot **und** Netplay-Server zusammen auf einen Rechner mit Ubuntu Server
> (Intel/AMD), eingerichtet von Windows 11 aus: dafür gibt es das
> Komplettpaket, siehe `docs/Dragend_Server_Linux.pdf`.

Für einen kleinen Linux-Rechner, der rund um die Uhr läuft – etwa einen
Raspberry Pi (ab Pi 2B), einen alten PC oder einen Server. Unter Windows
gibt es stattdessen die EXE (Handbuch, Kapitel 8l-3).

## Was du brauchst

- Linux mit systemd und Python ab 3.8 – zum Beispiel **Raspberry Pi OS
  Lite**. Auf dem Pi: Netzwerkkabel an die Fritzbox, ordentliches Netzteil,
  gute SD-Karte.
- Python mit venv:

      sudo apt update
      sudo apt install python3 python3-venv

- Den Bot-Token aus dem Discord-Entwicklerportal (wie bei der EXE, siehe
  Handbuch 8l-3, „Den Bot einrichten“). Ohne Discord brauchst du keinen.

## Installieren

Das Paket auf den Linux-Rechner kopieren (z. B. mit `scp` oder WinSCP),
dann dort:

    tar xzf Dragend_Town_Bot_Linux.tar.gz
    cd dragend_town_bot_linux
    ./installieren.sh

Kommt „Keine Berechtigung“ (etwa nach dem Kopieren von Windows aus), geht
es genauso mit `bash installieren.sh`.

Ohne Angabe landet alles in `~/dragend-town`; ein anderer Ordner geht mit
`./installieren.sh /pfad/zum/ordner` (ohne Leerzeichen). **Nicht mit sudo
starten** – der Bot läuft als dein normaler Benutzer.

Beim ersten Mal lädt das Skript discord.py in eine eigene Python-Umgebung
(`.venv` im Ordner). Auf einem Raspberry Pi kann das ein paar Minuten
dauern.

## Erster Start (Token eingeben)

    ~/dragend-town/start.sh

Er fragt einmal nach dem Bot-Token (Einfügen im Terminal: Strg+Umschalt+V
oder Rechtsklick), dem Port (Enter = 8091) und der Adresse (Enter =
automatisch im Heimnetz). Ohne Token fragt er, ob die Town ohne Discord
laufen soll. Steht da „Dragend Town Bot 2.4“ und „Town-Server
für Dragend: http://…“, läuft er. Mit **Strg+C** beenden.

Der Token liegt danach nur in `~/dragend-town/town_bot.json`, lesbar nur
für deinen Benutzer.

## Als Dienst (startet von selbst)

    sudo ~/dragend-town/dienst_einrichten.sh

Ab jetzt startet der Bot nach jedem Neustart von selbst und nach einem
Absturz oder ohne Internet nach 90 Sekunden neu.

| Was | Befehl |
|---|---|
| Was macht er gerade? | `journalctl -u dragend-town-bot -f` |
| Neu starten | `sudo systemctl restart dragend-town-bot` |
| Anhalten | `sudo systemctl stop dragend-town-bot` |
| Dienst entfernen | `sudo ~/dragend-town/dienst_einrichten.sh --entfernen` |

## Aktualisieren

Neues Paket auspacken, wieder `./installieren.sh` (derselbe Zielordner),
dann `sudo systemctl restart dragend-town-bot`. Token, Spieler und
Bestenlisten (`town_bot.json`, `town.db`) bleiben.

## Verwalten (ab Bot 2.4)

    ~/dragend-town/verwalten.sh

Spieler anzeigen, sperren und löschen, neue Schlüssel vergeben, Nachrichten
löschen, Netplay erlauben, das Anmelden ohne Discord ein- oder ausschalten.
Der Bot läuft dabei weiter.

**Netplay:** Wer sich ohne Discord anmeldet, bekommt den Netplay-Zugang erst,
wenn du ihn erlaubst (Punkt 6, oder in Discord `/town-netplay`).

## Sicherung und USB-Platte (ab Bot 2.4)

Einmal am Tag legt der Bot eine Kopie von `town.db` nach
`~/dragend-town/sicherung`, die letzten sieben Tage bleiben. Mit einer
USB-Platte dazu die letzten 30 Tage:

    ~/dragend-town/usb_platte.sh

Das Skript zeigt die angesteckten Platten, du suchst eine aus. Es formatiert
nichts und löscht nichts, dazu kommt nur der Ordner `dragend-town`. Die Platte
hängt danach unter `/mnt/dragend-usb`, der übrige Platz ist frei für anderes.
Abmelden: `~/dragend-town/usb_platte.sh --entfernen`.

Der Token ist in dieser Sicherung nicht dabei.

**Zurückspielen:** Bot anhalten, die gewünschte Datei als `town.db` nach
`~/dragend-town` kopieren, Bot starten.

## Dragend verbinden

Ohne Discord (ab Bot 2.4 und Dragend Build 477): am MiSTer *System → Dragend
Town → Bei der Town anmelden*, dort die Adresse des Linux-Rechners eingeben,
z. B. `192.168.178.50:8091`.

Mit Discord wie bei der EXE: in Discord `/anmelden`, die Antwort (Town-Server und
Schlüssel) in Dragend eintragen. Der Town-Server ist die Adresse des
Linux-Rechners im Heimnetz, z. B. `http://192.168.178.50:8091`.

- **Feste Adresse:** In der Fritzbox unter *Heimnetz → Netzwerk* beim Pi
  „Diesem Netzwerkgerät immer die gleiche IPv4-Adresse zuweisen“
  anhaken – sonst stimmt die Adresse nach einem Neustart vielleicht
  nicht mehr.
- **Firewall:** Raspberry Pi OS hat keine eingeschaltet. Läuft `ufw`:
  `sudo ufw allow 8091/tcp`.
- **Mitspieler von außen:** wie im Handbuch (Tailscale Funnel und
  `/town-adresse`) – oder eine Portfreigabe in der Fritzbox auf den Pi
  (*Internet → Freigaben*). Der Bot erzwingt dabei kein HTTPS; mit
  Tailscale Funnel bekommst du es ohne eigenes Zertifikat.

## Netplay (misternetplay, ab Bot 2.0)

Läuft auf demselben Rechner ein Netplay-Server von misternetplay, meldet
der Bot dessen offene Räume (Kanal, Town-Fenster, Tafel, `/netplay`).
Der Installer von misternetplay legt `netplay-server.ini` nach
`/opt/netplay-server`, lesbar nur für den Benutzer `netplay` – der Bot
kann den Schlüssel dort nicht lesen. Trage ihn deshalb in
`town_bot.json` ein (die Datei ist nur für dich lesbar):

```
"netplay_schluessel": "<key aus netplay-server.ini>"
```

Damit Dragend den Zugang selbst holen kann (Bot 2.1): in Discord
`/netplay-adresse <deine Adresse>:7845`.

Läuft der Server auf einem anderen Rechner, zusätzlich
`"netplay_adresse": "<Adresse>:7845"`. Abschalten:
`"netplay_melden": false`. Mehr im Handbuch, Abschnitt 8l-6.

## Wenn etwas nicht geht

- **„python3-venv fehlt“**: `sudo apt install python3-venv`, dann noch
  einmal `./installieren.sh`.
- **„noch kein Token“** beim Dienst: erst einmal `start.sh` von Hand.
- **„Discord lehnt den Token ab“**: in `town_bot.json` den Eintrag
  `token` löschen und `start.sh` neu starten.
- **Dragend erreicht den Bot nicht**: läuft der Dienst
  (`systemctl status dragend-town-bot`)? Stimmt die Adresse (feste IP)?
  Erscheint bei der Testnachricht aus Dragend im Protokoll keine Zeile
  „Verbunden: …“, blockt etwas den Port.
