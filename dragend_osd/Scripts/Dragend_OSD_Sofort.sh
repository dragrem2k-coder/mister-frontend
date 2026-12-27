#!/bin/bash
# Beim Einschalten ohne das Original-Menue gleich in Dragend: einmal starten
# an, noch einmal aus. Ab Werk aus.
# Traegt einen Block in die MiSTer.ini ein ([MENU] main=...) und nimmt ihn
# wieder heraus. MiSTer und menu.rbf bleiben, wie sie sind.
# (Skip the original menu at power-on: run once for on, again for off.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
if [ ! -f "$D/wechsel.sh" ] || [ ! -f "$D/MiSTer" ] || [ ! -f "$D/starter" ] || [ ! -f "$D/ini_zeile.py" ]; then
    t "Der Ordner $D ist nicht vollstaendig." "The folder $D is incomplete."
    exit 1
fi
if python3 "$D/ini_zeile.py" stand > /dev/null 2>&1; then
    python3 "$D/ini_zeile.py" aus || exit 1
    rm -f "$D/start/MiSTer" "$D/start/ruht"
    sync
    t "Sofortstart ist AUS. Beim Einschalten erscheint wieder kurz" "Instant start is OFF. At power-on the normal menu appears"
    t "das normale Menue." "for a moment again."
else
    # Erst pruefen, ob sich beides hier ausfuehren laesst
    mkdir -p "$D/start"
    cp -f "$D/starter" "$D/start/neu" && chmod +x "$D/start/neu" && sync
    if [ "$("$D/start/neu" --probe 2>/dev/null)" != "dragend-starter 1" ]; then
        rm -f "$D/start/neu"
        t "Der Starter laesst sich nicht ausfuehren. Nichts geaendert." "The starter cannot be run. Nothing changed."
        exit 1
    fi
    if [ ! -e "$D/autostart" ]; then
        DOSD_STILL=1 bash "$W/Scripts/Dragend_OSD_Autostart.sh"
        [ -e "$D/autostart" ] || { rm -f "$D/start/neu"; exit 1; }
    fi
    if ! python3 "$D/ini_zeile.py" an; then rm -f "$D/start/neu"; exit 1; fi
    rm -f "$D/start_laeuft" "$D/start_fehler"
    rm -f "$D/start/ruht"
    mv -f "$D/start/neu" "$D/start/MiSTer"
    sync
    t "Sofortstart ist AN. Ab dem naechsten Einschalten kommt Dragend" "Instant start is ON. From the next power-on Dragend appears"
    t "ohne das normale Menue davor. Klappt es einmal nicht, startet" "without the normal menu before it. If that fails once, the"
    t "beim naechsten Mal von selbst das Original." "original starts by itself the next time."
fi
warten
exit 0
