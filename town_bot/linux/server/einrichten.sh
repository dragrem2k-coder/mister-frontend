#!/usr/bin/env bash
# Dragend-Server einrichten: Netplay-Server (misternetplay) und Town-Bot auf
# EINEM Linux-Rechner (Ubuntu/Debian mit systemd, Intel/AMD 64 Bit).
#
#   ./einrichten.sh        einrichten - und spaeter genauso aktualisieren
#
# Als normaler Benutzer starten, NICHT mit sudo: das Skript fragt selbst
# nach dem Passwort, wo es noetig ist.
#
# UMZUG vom alten Rechner: vorher in den Ordner umzug/ legen, was es gibt -
#   town_bot.json, town.db              aus dem Ordner des Town-Bots
#   netplay-server.ini, Ordner data     aus dem Ordner des Netplay-Servers
#   (data enthaelt das Zertifikat: die MiSTer merken es sich und lehnen
#   den Server ohne genau dieses ab)
# Was hier schon eingerichtet ist, wird davon nie ueberschrieben.
set -euo pipefail

HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UMZUG="$HIER/umzug"
ZIEL="$HOME/dragend-town"
NP_ORDNER="/opt/netplay-server"
NP_DATEI="netplay-server-linux-amd64"
# misternetplay v0.8, wie auf den MiSTern
NP_SHA256="0eff77a25ef43c1e9cdbb4f8ebc8372474106aa05b8e8ee5b1dba5e9d0a7344c"
PLATZ_MB=600

fehler() { echo; echo "FEHLER: $*" >&2; exit 1; }
schritt() { echo; echo "=== $* ==="; }
frage() {            # frage "Text" -> 0 bei j/J
    local a=""
    read -r -p "$1 [j/N] " a || true
    [ "$a" = "j" ] || [ "$a" = "J" ]
}

# ---------------------------------------------------------------- Vorher
[ "$(id -u)" -ne 0 ] || fehler "bitte ohne sudo starten: ./einrichten.sh"
[ "$(uname -m)" = "x86_64" ] || fehler "dieses Paket ist fuer Intel/AMD mit 64 Bit, hier laeuft $(uname -m)."
command -v systemctl >/dev/null 2>&1 || fehler "kein systemd auf diesem System."
command -v apt-get >/dev/null 2>&1 || fehler "kein apt - das Paket ist fuer Ubuntu und Debian."
command -v sudo >/dev/null 2>&1 || fehler "sudo fehlt."
for f in bot/installieren.sh bot/dragend_town_bot.py netplay/install-linux.sh "netplay/$NP_DATEI" umzug.py; do
    [ -f "$HIER/$f" ] || fehler "$f fehlt - bitte das Paket noch einmal vollstaendig auspacken."
done
echo "$NP_SHA256  $HIER/netplay/$NP_DATEI" | sha256sum -c --status \
    || fehler "der Netplay-Server im Paket ist beschaedigt - bitte noch einmal kopieren."
for ort in / "$HOME"; do
    frei="$(df -Pm "$ort" | awk 'NR==2 {print $4}')"
    [ "$frei" -ge "$PLATZ_MB" ] || fehler "nur noch $frei MB frei auf $ort, noetig sind $PLATZ_MB (Anleitung: 'Der Platz wird knapp')."
done

# Darin liegen Token und Schluessel: nur fuer dich lesbar.
if [ -d "$UMZUG" ]; then chmod -R u+rwX,go-rwx "$UMZUG"; fi
UMZUG_DA=0
if python3 "$HIER/umzug.py" vorhanden "$UMZUG"; then
    UMZUG_DA=1
    echo
    echo "Umzug: der alte Bot und der alte Netplay-Server muessen jetzt BEENDET sein."
    echo "Sonst meldet sich der Bot doppelt, und die kopierten Daten sind nicht aktuell."
    frage "Sind beide auf dem alten Rechner beendet?" \
        || fehler "erst dort beenden, die Dateien frisch nach umzug/ kopieren, dann noch einmal."
    python3 "$HIER/umzug.py" pruefen "$UMZUG" || fehler "bitte die genannte Datei noch einmal kopieren."
    if ! python3 "$HIER/umzug.py" ausweis "$UMZUG"; then
        frage "Trotzdem ohne den Ordner data weitermachen?" \
            || fehler "den Ordner data vom alten Netplay-Server nach umzug/ kopieren, dann noch einmal."
    fi
fi
sudo -v || fehler "ohne sudo-Rechte geht es nicht."

# ---------------------------------------------------------------- 1
schritt "1/5  Ubuntu vorbereiten"
fehlt=""
for p in python3 python3-venv ca-certificates; do
    stand="$(dpkg-query -W -f='${Status}' "$p" 2>/dev/null || true)"
    [ "$stand" = "install ok installed" ] || fehlt="$fehlt $p"
done
if [ -n "$fehlt" ]; then
    echo "Installiere:$fehlt"
    sudo apt-get update -qq
    # shellcheck disable=SC2086
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $fehlt
fi
# Kleine SSD: das Protokoll des Systems darf hoechstens 200 MB belegen.
sudo mkdir -p /etc/systemd/journald.conf.d
printf '[Journal]\nSystemMaxUse=200M\n' \
    | sudo tee /etc/systemd/journald.conf.d/dragend.conf >/dev/null
sudo chmod 644 /etc/systemd/journald.conf.d/dragend.conf
sudo systemctl restart systemd-journald || true
# Ubuntu Server steht nach der Installation oft auf UTC.
zone="$(timedatectl show -p Timezone --value 2>/dev/null || true)"
case "$zone" in
    Etc/UTC|UTC|"")
        if frage "Die Uhr steht auf Weltzeit (UTC). Auf deutsche Zeit stellen?"; then
            sudo timedatectl set-timezone Europe/Berlin
        fi ;;
esac
echo "Uhrzeit: $(date '+%d.%m.%Y %H:%M')"

# ---------------------------------------------------------------- 2
schritt "2/5  Netplay-Server"
ARBEIT="$(mktemp -d)"
trap 'rm -rf "$ARBEIT"' EXIT
cp "$HIER/netplay/install-linux.sh" "$HIER/netplay/$NP_DATEI" "$ARBEIT/"
if sudo test -f "$NP_ORDNER/netplay-server.ini"; then
    echo "Schon eingerichtet - Schluessel und Einstellungen bleiben."
    if [ -f "$UMZUG/netplay-server.ini" ] && ! sudo cat "$NP_ORDNER/netplay-server.ini" \
            | python3 "$HIER/umzug.py" gleich "$UMZUG/netplay-server.ini"; then
        fehler "hier laeuft schon ein Netplay-Server mit einem ANDEREN Schluessel als dem in umzug/.
Soll der alte uebernommen werden, erst den hiesigen beiseitestellen und dann noch einmal ./einrichten.sh:
  sudo sh $HIER/netplay/install-linux.sh remove
  sudo mv $NP_ORDNER $NP_ORDNER.beiseite"
    fi
else
    python3 "$HIER/umzug.py" ini "$UMZUG/netplay-server.ini" "$ARBEIT/netplay-server.ini"
fi
for d in data bsx; do
    if [ -d "$UMZUG/$d" ]; then
        cp -R "$UMZUG/$d" "$ARBEIT/$d"
        chmod -R u+rwX,go-rwx "$ARBEIT/$d"
    fi
done
# Die Ausgabe enthaelt den Schluessel - sie bleibt in der Arbeitsdatei.
# shellcheck disable=SC2024
if ! sudo sh "$ARBEIT/install-linux.sh" >"$ARBEIT/ausgabe.txt" 2>&1; then
    sed -E 's/key=[^ ]+/key=****/g' "$ARBEIT/ausgabe.txt" >&2
    fehler "der Netplay-Server liess sich nicht installieren (siehe oben)."
fi
sudo chmod 600 "$NP_ORDNER/netplay-server.ini"
echo "Laeuft als Dienst netplay-server (Ordner $NP_ORDNER)."

# ---------------------------------------------------------------- 3
schritt "3/5  Town-Bot"
sudo systemctl stop dragend-town-bot 2>/dev/null || true
"$HIER/bot/installieren.sh" "$ZIEL" >"$ARBEIT/bot.txt" 2>&1 \
    || { cat "$ARBEIT/bot.txt" >&2; fehler "der Bot liess sich nicht installieren (siehe oben)."; }
python3 "$HIER/umzug.py" bot "$UMZUG" "$ZIEL"
if ! python3 "$HIER/umzug.py" token "$ZIEL"; then
    # dieselben Fragen wie beim ersten Start, nur ohne gleich loszulaufen
    (umask 077; cd "$ZIEL"; "$ZIEL/.venv/bin/python" -c '
import os, sys
sys.path.insert(0, sys.argv[1])
import dragend_town_bot as B
p = os.path.join(sys.argv[1], B.CONFIG)
B.ersteinrichtung(p, B.config_laden(p))' "$ZIEL")
fi

# ---------------------------------------------------------------- 4
schritt "4/5  Bot und Netplay-Server verbinden"
# Die Einstellungen des Netplay-Servers darf nur er selbst lesen; der Bot
# bekommt den Schluessel deshalb in seine (ebenso geschuetzte) Datei.
sudo cat "$NP_ORDNER/netplay-server.ini" | python3 "$HIER/umzug.py" schluessel "$ZIEL"
firewall=""
if command -v ufw >/dev/null 2>&1; then firewall="$(sudo LC_ALL=C ufw status 2>/dev/null || true)"; fi
if [[ "$firewall" == "Status: active"* ]]; then
    port="$(sudo cat "$NP_ORDNER/netplay-server.ini" | python3 "$HIER/umzug.py" port)"
    sudo ufw allow "$port/tcp" >/dev/null
    sudo ufw allow "$port/udp" >/dev/null
    sudo ufw allow "$(python3 "$HIER/umzug.py" botport "$ZIEL")/tcp" >/dev/null
    echo "Firewall ufw: die Ports sind freigegeben."
fi

# ---------------------------------------------------------------- 5
schritt "5/5  Bot als Dienst starten"
# shellcheck disable=SC2024
sudo "$ZIEL/dienst_einrichten.sh" >"$ARBEIT/dienst.txt" 2>&1 \
    || { cat "$ARBEIT/dienst.txt" >&2; fehler "der Dienst liess sich nicht einrichten (siehe oben)."; }
echo "Laeuft als Dienst dragend-town-bot (Ordner $ZIEL)."
if [ "$UMZUG_DA" = 1 ]; then
    # uebernommen - beim naechsten Aufruf (Update) nicht noch einmal fragen
    mv "$UMZUG" "$HIER/umzug-erledigt-$(date +%Y%m%d-%H%M%S)"
    mkdir -m 700 "$UMZUG"
fi
sleep 5
echo
bash "$HIER/status.sh" || true
cat <<FERTIG

Fertig. Beide starten ab jetzt nach jedem Neustart von selbst.
Weiter in der Anleitung: Fritzbox (Port 7845) und Tailscale.
Den Zustand zeigt jederzeit:  $HIER/status.sh
FERTIG
