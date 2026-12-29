#!/usr/bin/env bash
# Dragend Town verwalten: Spieler sperren, Chat-Nachrichten loeschen,
# Netplay-Zugang erlauben ... (Bot 2.4). Der Bot darf dabei weiterlaufen.
#
#   ./verwalten.sh
#
# Als normaler Benutzer starten, NICHT mit sudo.
set -euo pipefail
umask 077
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="${DRAGEND_TOWN:-$HOME/dragend-town}"
if [ ! -f "$ZIEL/town_verwalten.py" ] && [ -f "$HIER/town_verwalten.py" ]; then ZIEL="$HIER"; fi
[ "$(id -u)" -ne 0 ] || { echo "Bitte ohne sudo starten." >&2; exit 1; }
[ -f "$ZIEL/town_verwalten.py" ] || { echo "Erst den Bot 2.4 installieren (./installieren.sh)." >&2; exit 1; }
exec python3 "$ZIEL/town_verwalten.py" "$ZIEL"
