#!/usr/bin/env bash
# Dragend Town Bot als systemd-Dienst einrichten (Build 422).
#
#   sudo ./dienst_einrichten.sh             einrichten und starten
#   sudo ./dienst_einrichten.sh --entfernen Dienst stoppen und entfernen
#
# Der Dienst laeuft als der Benutzer, dem dieser Ordner gehoert - nie als
# root. town_bot.json und town.db bleiben, wo sie sind.
set -euo pipefail

NAME="dragend-town-bot"
DIENST="/etc/systemd/system/$NAME.service"
ORDNER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fehler() { echo "FEHLER: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fehler "bitte mit sudo starten: sudo $0 $*"
command -v systemctl >/dev/null 2>&1 || fehler "kein systemd auf diesem System."

if [ "${1:-}" = "--entfernen" ]; then
    systemctl disable --now "$NAME" 2>/dev/null || true
    rm -f "$DIENST"
    systemctl daemon-reload
    echo "Dienst entfernt. Der Ordner $ORDNER mit Token und Daten bleibt."
    exit 0
fi

BENUTZER="$(stat -c %U "$ORDNER")"
[ "$BENUTZER" != "root" ] || fehler "der Ordner gehoert root - bitte ./installieren.sh als normaler Benutzer ausfuehren."
[ -x "$ORDNER/.venv/bin/python" ] || fehler "erst ./installieren.sh ausfuehren."
case "$ORDNER" in
    *" "*) fehler "der Ordner darf keine Leerzeichen enthalten." ;;
esac
# Ohne Token wuerde der Dienst nur scheitern (er kann nicht nachfragen) -
# ausser, er soll ohne Discord laufen (Bot 2.4).
"$ORDNER/.venv/bin/python" - "$ORDNER/town_bot.json" <<'PRUEFEN' \
    || fehler "noch kein Token - erst einmal $ORDNER/start.sh von Hand starten."
import json, sys
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except (OSError, ValueError):
    sys.exit(1)
sys.exit(0 if isinstance(d, dict) and (
    d.get("token") or d.get("ohne_discord") is True) else 1)
PRUEFEN

# Nach einem Stromausfall ist der Rechner schneller da als der Router: der
# Bot versucht es dann alle 90 s weiter, ohne Obergrenze (90 s, weil Discord
# hoechstens 1000 Anmeldungen am Tag erlaubt). Ende 2 heisst "kein Token" -
# das heilt kein Neustart, da bleibt er stehen. Ein falscher Token beendet
# ihn seit Bot 2.4 nicht mehr: Die Town laeuft dann ohne Discord.
cat > "$DIENST" <<DIENSTDATEI
[Unit]
Description=Dragend Town Bot
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=0

[Service]
Type=simple
User=$BENUTZER
WorkingDirectory=$ORDNER
ExecStart=$ORDNER/.venv/bin/python $ORDNER/dragend_town_bot.py --ordner $ORDNER
Environment=PYTHONUNBUFFERED=1
UMask=0077
Restart=on-failure
RestartPreventExitStatus=2
RestartSec=90
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
DIENSTDATEI

systemctl daemon-reload
systemctl enable --now "$NAME"
sleep 3
systemctl --no-pager --lines=15 status "$NAME" || true
cat <<FERTIG

Der Bot laeuft jetzt als Dienst "$NAME" (Benutzer $BENUTZER) und startet
nach jedem Neustart von selbst.
  Protokoll:   journalctl -u $NAME -f
  Neustart:    sudo systemctl restart $NAME
  Stoppen:     sudo systemctl stop $NAME
  Entfernen:   sudo $ORDNER/dienst_einrichten.sh --entfernen
Nach einem Update (./installieren.sh): sudo systemctl restart $NAME
FERTIG
