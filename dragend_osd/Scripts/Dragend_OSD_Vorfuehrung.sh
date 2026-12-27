#!/bin/bash
# Dragends Vorfuehrung unter dem Dragend-OSD, auf HDMI und auf der Roehre.
# Dieselbe gibt es in Dragend unter System > Info > Vorfuehrung.
# Rechts: weiter, Links: zurueck, B eine Sekunde halten: Ende.
#   Dragend_OSD_Vorfuehrung.sh bericht   davor misst Dragend und schreibt auf,
#                                        was drin ist (/tmp/dragend_show.txt)
# (Dragend's presentation under the Dragend OSD.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
if ! bash "$D/wechsel.sh" laeuft; then
    t "Das geht nur, solange das Dragend-OSD laeuft." "This only works while the Dragend OSD is running."
    sleep 3; exit 1
fi
KERN=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
if [ "$KERN" != MENU ]; then
    t "Bitte zuerst das Spiel beenden." "Please quit the game first."
    sleep 3; exit 1
fi
[ "$1" = bericht ] || set --
setsid nohup bash "$D/wechsel.sh" vorfuehren $1 >> /tmp/dragend_osd_wechsel.log 2>&1 < /dev/null &
t "Gleich beginnt die Vorfuehrung." "The presentation starts now."
sleep 1
