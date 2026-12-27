#!/bin/bash
# ============================================================
# Das Dragend-OSD (Beta) einrichten oder wieder entfernen (Build 467)
#
# Im MiSTer-Menue: Scripts -> Frontend_OSD_Beta. Ist es nicht da, richtet
# dieses Skript es ein: dafuer laeuft die normale Installation einmal
# durch. Ist es da, nimmt es alles wieder zurueck, dann ist es der Weg zum
# Original. Gefragt wird vorher immer, Vorgabe ist "nichts aendern".
#
# (Sets up the Dragend OSD beta, or removes it again. It always asks first.)
#
# Die Arbeit macht fe/osd_paket.py.
# ============================================================
FRONTEND_DIR="/media/fat/frontend"
SCRIPTS_DIR="/media/fat/Scripts"
MODUL="$FRONTEND_DIR/fe/osd_paket.py"

warte() {
    echo ""
    read -n 1 -s -r -p "Taste druecken ... / Press any key ..."
    echo ""
}

echo "=== Dragend-OSD (Beta) ==="
echo ""
if ! command -v python3 >/dev/null 2>&1 || [ ! -f "$MODUL" ]; then
    echo "Es fehlt $MODUL."
    echo "Bitte einmal Scripts -> Frontend_Install ausfuehren."
    echo "Please run Scripts -> Frontend_Install once."
    warte
    exit 1
fi

python3 "$MODUL" verwalten
case "$?" in
    10) if [ ! -f "$SCRIPTS_DIR/Frontend_Install.sh" ]; then
            echo "Es fehlt $SCRIPTS_DIR/Frontend_Install.sh (missing)."
            warte
            exit 1
        fi
        exec bash "$SCRIPTS_DIR/Frontend_Install.sh" ;;
    11) echo ""
        echo "Der MiSTer startet jetzt neu ... / The MiSTer restarts now ..."
        sleep 3
        sync
        reboot
        exit 0 ;;
esac
warte
