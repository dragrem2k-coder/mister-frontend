#!/usr/bin/env bash
# Laeuft alles? Zeigt Netplay-Server, Town-Bot, Adresse und Platz.
# Aendert nichts und zeigt nie Schluessel oder Token.
set -u
ZIEL="$HOME/dragend-town"
schlecht=0
zeile() { printf '  %-18s %s\n' "$1" "$2"; }

BOTPORT="$(python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/umzug.py" botport "$ZIEL" 2>/dev/null || echo 8091)"
NPPORT="$(python3 - "$ZIEL/town_bot.json" <<'PORT' 2>/dev/null || echo 7845
import json, sys, urllib.parse
a = json.load(open(sys.argv[1], encoding="utf-8")).get("netplay_adresse") or ""
print(urllib.parse.urlsplit(a).port or 7845)
PORT
)"

antwortet() {        # antwortet URL -> 0, wenn ein Webserver antwortet
    python3 - "$1" <<'FRAGE'
import sys, urllib.error, urllib.request
try:
    urllib.request.urlopen(sys.argv[1], timeout=4).read(200)
except urllib.error.HTTPError:
    pass                      # 401 ohne Schluessel heisst: er ist da
except Exception:
    sys.exit(1)
FRAGE
}

pruefe() {           # pruefe Name Dienst URL
    local stand
    stand="$(systemctl is-active "$2" 2>/dev/null || true)"
    if [ "$stand" != "active" ]; then
        zeile "$1" "LAEUFT NICHT ($stand) - Grund:  journalctl -u $2 -n 30"
        schlecht=1
    elif antwortet "$3"; then
        zeile "$1" "laeuft"
    else
        zeile "$1" "gestartet, antwortet aber nicht - journalctl -u $2 -n 30"
        schlecht=1
    fi
}

echo "Dragend-Server"
pruefe "Netplay-Server" netplay-server "http://127.0.0.1:$NPPORT/version"
pruefe "Town-Bot" dragend-town-bot "http://127.0.0.1:$BOTPORT/api/tafel"
ip="$(hostname -I 2>/dev/null | awk '{print $1}')"
zeile "Adresse" "${ip:-unbekannt}  (Town: Port $BOTPORT, Netplay: Port $NPPORT)"
if command -v tailscale >/dev/null 2>&1; then
    funnel="$(tailscale funnel status 2>/dev/null | grep -o 'https://[^ ]*' | head -1 || true)"
    zeile "Von aussen (Town)" "${funnel:-Tailscale ist da, Funnel ist aus}"
else
    zeile "Von aussen (Town)" "Tailscale ist nicht installiert"
fi
zeile "Freier Platz" "$(df -Ph / | awk 'NR==2 {print $4 " von " $2}')"
zeile "Laeuft seit" "$(uptime -p 2>/dev/null | sed 's/^up //')"
exit "$schlecht"
