#!/usr/bin/env bash
# Alles sichern, was man nicht neu herunterladen kann: Bot-Token, Spieler,
# Bestenlisten, Netplay-Schluessel und Netplay-Mitglieder.
#
#   ./sicherung.sh     -> ~/dragend-sicherung/dragend-server-DATUM.tar.gz
#
# ZURUECKSPIELEN auf einem frischen Rechner: die Datei im Ordner umzug/
# auspacken (tar xzf ... -C umzug), dann ./einrichten.sh.
# Die Datei enthaelt Token und Schluessel: privat aufheben.
set -euo pipefail
umask 077
[ "$(id -u)" -ne 0 ] || { echo "Bitte ohne sudo starten." >&2; exit 1; }
QUELLE="$HOME/dragend-town"
NP="/opt/netplay-server"
ABLAGE="$HOME/dragend-sicherung"
BEHALTEN=10

ARBEIT="$(mktemp -d)"
trap 'rm -rf "$ARBEIT"' EXIT
mkdir -p "$ABLAGE" "$ARBEIT/s"
if [ -f "$QUELLE/town_bot.json" ]; then cp "$QUELLE/town_bot.json" "$ARBEIT/s/"; fi
if [ -f "$QUELLE/town.db" ]; then
    # sauber auch im laufenden Betrieb
    python3 - "$QUELLE/town.db" "$ARBEIT/s/town.db" <<'KOPIE'
import sqlite3, sys
a, b = sqlite3.connect(sys.argv[1]), sqlite3.connect(sys.argv[2])
a.backup(b)
b.close()
a.close()
KOPIE
fi
echo "Fuer die Daten des Netplay-Servers fragt Linux nach deinem Passwort."
for n in netplay-server.ini data bsx; do
    if sudo test -e "$NP/$n"; then sudo cp -R "$NP/$n" "$ARBEIT/s/"; fi
done
sudo chown -R "$(id -u):$(id -g)" "$ARBEIT/s"
[ -n "$(ls -A "$ARBEIT/s")" ] || { echo "Nichts zu sichern gefunden." >&2; exit 1; }
DATEI="$ABLAGE/dragend-server-$(date +%Y-%m-%d_%H%M%S).tar.gz"
tar czf "$ARBEIT/fertig.tar.gz" -C "$ARBEIT/s" .
mv "$ARBEIT/fertig.tar.gz" "$DATEI"
# nur die letzten zehn behalten
find "$ABLAGE" -maxdepth 1 -name 'dragend-server-*.tar.gz' | sort -r \
    | tail -n +$((BEHALTEN + 1)) | while read -r alt; do rm -f "$alt"; done
echo "Gesichert: $DATEI"
echo
echo "Auf deinen Windows-PC holen (dort in der PowerShell eingeben):"
echo "  scp $(id -un)@$(hostname -I | awk '{print $1}'):dragend-sicherung/$(basename "$DATEI") ."
