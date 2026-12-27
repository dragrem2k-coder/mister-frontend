#!/bin/bash
# Dragend-OSD ein- und ausschalten, bis zum naechsten Ausschalten.
# Einmal starten: neues Menue. Noch einmal starten: wieder das Original.
# (Switch the Dragend OSD on and off until the next power-off.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
if [ ! -f "$D/wechsel.sh" ] || [ ! -f "$D/MiSTer" ]; then
    t "Der Ordner $D ist nicht vollstaendig." "The folder $D is incomplete."
    exit 1
fi
KERN=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
if [ "$KERN" != "MENU" ]; then
    t "Bitte im Hauptmenue starten, nicht im Spiel." "Please start this from the main menu, not from a game."
    exit 1
fi
if bash "$D/wechsel.sh" laeuft; then
    ZIEL=original
    t "Zurueck zum normalen MiSTer-Menue ..." "Back to the normal MiSTer menu ..."
else
    ZIEL=test
    t "Dragend-OSD wird gestartet ..." "Starting the Dragend OSD ..."
fi
t "Der Bildschirm wird kurz schwarz." "The screen goes black for a moment."
setsid nohup bash "$D/wechsel.sh" "$ZIEL" >> /tmp/dragend_osd_wechsel.log 2>&1 < /dev/null &
sleep 1
exit 0
