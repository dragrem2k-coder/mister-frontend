#!/bin/bash
# Wie /media/fat/frontend/frontend_boot.sh, nur mit dem zweiten Bild.
# Wartet, bis das Menue mit der eigenen menu.rbf bereit ist.
D=/media/fat/dragend_osd
F=/media/fat/frontend
# Netplay-Cores bekommen das Netplay-Programm (Test 20). Laeuft schon eine
# Wache, beendet sich die zweite gleich wieder.
if [ -z "$DOSD_ORIGINAL" ] && [ -f $D/netplay_wache.sh ]; then
    setsid bash $D/netplay_wache.sh < /dev/null > /dev/null 2>&1 &
fi
if [ -e $F/disable ]; then
    echo "Dragend ist abgeschaltet: $F/disable liegt da" >> /tmp/dragend_osd_wechsel.log
    exit 0
fi
if [ ! -f $F/dragend_frontend.py ]; then exec bash $F/frontend_boot.sh; fi

menue_abwarten() {
    i=0
    while [ "$i" -lt 100 ]; do
        KERN=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
        if [ "$KERN" = "MENU" ]; then
            # ohne die Roehre bleibt der vorhandene Kern geladen
            [ -z "$DOSD_ORIGINAL" ] && [ -e $D/crt_an ] && [ -f $D/menu.rbf ] || break
            [ -f /tmp/dragend_kern ] && [ /tmp/CORENAME -nt /tmp/dragend_kern ] && break
        fi
        sleep 0.2
        i=$((i + 1))
    done
    cut -d' ' -f1 /proc/uptime > /tmp/dragend_menu_bereit 2>/dev/null
    printf '\033[2J\033[H' > /dev/tty1 2>/dev/null
}
FRUEH=/tmp/dragend_frueh
if [ -n "$DOSD_VORLADEN" ]; then
    # Python laedt schon, was auf der Karte liegt. Weiter geht es dort erst
    # mit "bereit": wenn wechsel.sh "los" sagt und das Menue da ist.
    (
        i=0
        while [ ! -e $FRUEH/los ] && [ "$i" -lt 1200 ]; do sleep 0.1; i=$((i + 1)); done
        menue_abwarten
        : > $FRUEH/bereit
    ) < /dev/null > /dev/null 2>&1 &
else
    menue_abwarten
fi
export DRAGEND_FRUEH_F9=1
# Unter dem originalen Hauptprogramm nur die Schalter im Menue
[ -n "$DOSD_ORIGINAL" ] && export DRAGEND_OHNE_ROEHRE=1
# Dragends eigener Bench oder seine Vorfuehrung (Test 23): laeuft einmal durch
# und beendet sich. Was es dabei sagt, will das Skript nachher zeigen.
case "$DOSD_OPTION" in
--bench|--demo|--show)
    export -n DOSD_OPTION
    exec /usr/bin/python3 $D/zwei_frontend.py "$DOSD_OPTION" > /tmp/dragend_option.txt 2>&1 ;;
esac
exec /usr/bin/python3 $D/zwei_frontend.py >> /tmp/frontend.log 2>&1
