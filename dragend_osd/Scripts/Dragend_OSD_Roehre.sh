#!/bin/bash
# Dragends eigenes Bild auf der Roehre dazuschalten - und wieder aus.
# Ab Werk ist es aus: dann laeuft Dragend nur auf HDMI und ohne Zusatzlast.
# (Switch Dragend's own picture on the CRT on and off.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
if [ ! -f "$D/wechsel.sh" ] || [ ! -f "$D/menu.rbf" ]; then
    t "Der Ordner $D ist nicht vollstaendig." "The folder $D is incomplete."
    exit 1
fi
if [ ! -e "$D/crt_an" ] && grep -q '^\[Menu\]' "$W/MiSTer.ini" 2>/dev/null \
        && [ -e "$W/frontend/crt_menu_by_frontend" ]; then
    t "Dragend steht auf \"Nur CRT\". Bitte im Menue unter" "Dragend is set to \"CRT only\". Please choose \"HDMI + CRT\""
    t "System > Anzeige & Sound auf \"HDMI + CRT\" stellen." "in the menu under System > Display & sound."
    warten
    exit 1
fi
if [ -e "$D/crt_an" ]; then
    rm -f "$D/crt_an"
    t "Roehre ist AUS. Dragend laeuft nur noch auf HDMI." "CRT is OFF. Dragend runs on HDMI only."
else
    : > "$D/crt_an"
    t "Roehre ist AN. Dragend erscheint auf HDMI und auf der Roehre." "CRT is ON. Dragend appears on HDMI and on the CRT."
fi
sync
KERN=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
if bash "$D/wechsel.sh" laeuft && [ "$KERN" = MENU ]; then
    t "Dragend startet dafuer kurz neu." "Dragend restarts for this."
    setsid nohup bash "$D/wechsel.sh" roehre >> /tmp/dragend_osd_wechsel.log 2>&1 < /dev/null &
    sleep 1
else
    t "Das gilt, sobald das Dragend-OSD laeuft." "This applies as soon as the Dragend OSD is running."
    warten
fi
exit 0
