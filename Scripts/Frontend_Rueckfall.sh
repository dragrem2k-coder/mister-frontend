#!/bin/bash
# ============================================================
# Dragend - die vorige Fassung zurueckholen (Build 357)
#
# Der Notweg, wenn ein neuer Build gar nicht mehr startet: im
# MiSTer-Menue Scripts -> Frontend_Rueckfall.
#
# Holt die neueste gesicherte Fassung zurueck, die NICHT die gerade
# installierte ist. Gesichert wird von selbst - vor jedem Update vom
# Installer und einmal je Fassung von Dragend selbst (Ordner
# /media/fat/frontend/rueckfall, die letzten drei).
#
# Die Arbeit macht fe/rueckfall.py - nur Standard-Python, ohne
# frontend.py. Wertungen, Favoriten und Einstellungen bleiben, wie sie
# sind; zurueck kommen nur die Programmdateien. Danach startet der
# MiSTer neu.
#
# Zum Pruefen ohne Geraet: DRAGEND_FRONTEND_DIR, DRAGEND_SCRIPTS_DIR,
# DRAGEND_KEIN_NEUSTART=1 und DRAGEND_ANTWORT=j.
# ============================================================
FRONTEND_DIR="${DRAGEND_FRONTEND_DIR:-/media/fat/frontend}"
SCRIPTS_DIR="${DRAGEND_SCRIPTS_DIR:-/media/fat/Scripts}"
RF="$FRONTEND_DIR/fe/rueckfall.py"

warte() {
    echo ""
    if [ -n "$DRAGEND_ANTWORT" ]; then
        return 0
    fi
    read -n 1 -s -r -p "${1:-Taste druecken ...}"
    echo ""
}

echo "=== Dragend: vorige Fassung zurueckholen ==="
echo ""

if ! command -v python3 >/dev/null 2>&1 || [ ! -f "$RF" ]; then
    echo "Fehlt: python3 oder $RF"
    echo "Ohne diese Datei geht es nur von Hand: die ZIP aus"
    echo "$FRONTEND_DIR/rueckfall am PC entpacken und den Inhalt von"
    echo "'frontend' nach $FRONTEND_DIR, 'Scripts' nach $SCRIPTS_DIR kopieren."
    warte
    exit 1
fi

python3 "$RF" zeigen --frontend "$FRONTEND_DIR" --scripts "$SCRIPTS_DIR"
rc=$?
if [ "$rc" = "3" ]; then
    echo ""
    echo "Es gibt noch keine fruehere Fassung. Dragend sichert sie ab"
    echo "jetzt vor jedem Update von selbst."
    warte
    exit 0
fi
if [ "$rc" != "0" ]; then
    echo ""
    echo "Die Sicherungen liessen sich nicht lesen (Fehler $rc)."
    warte
    exit 1
fi

echo ""
echo "Wertungen, Favoriten und Einstellungen bleiben, wie sie sind."
echo "Danach startet der MiSTer neu."
echo ""
if [ -n "$DRAGEND_ANTWORT" ]; then
    antwort="$DRAGEND_ANTWORT"
else
    read -n 1 -s -r -p "J oder Enter: zurueckholen - jede andere Taste: abbrechen " antwort
    echo ""
fi
# Je nach Konsole kommt Enter als "\r" - das zaehlt wie Enter (siehe
# die Begruendung in Frontend_Uninstall.sh).
antwort=$(printf '%s' "$antwort" | tr -d '\r\n')
case "$antwort" in
    j|J|"") ;;
    *) echo "Abgebrochen - nichts geaendert."; warte; exit 0 ;;
esac

python3 "$RF" zurueck --frontend "$FRONTEND_DIR" --scripts "$SCRIPTS_DIR"
rc=$?
if [ "$rc" != "0" ]; then
    echo ""
    echo "Nicht zurueckgeholt (Fehler $rc) - siehe oben."
    warte
    exit 1
fi

if [ -n "$DRAGEND_KEIN_NEUSTART" ]; then
    echo "(Pruefstand: kein Neustart)"
    exit 0
fi
echo ""
echo "MiSTer startet jetzt neu ..."
sync
reboot
