#!/bin/bash
# Dragend-OSD beim Einschalten starten: einmal starten an, noch einmal aus.
# Traegt eine einzige Zeile in user-startup.sh ein und nimmt sie wieder
# heraus. MiSTer und menu.rbf bleiben, wie sie sind.
# (Start the Dragend OSD at power-on: run once for on, again for off.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
S=$W/linux/user-startup.sh
MARKE=dragend_osd/wechsel.sh
ZEILE='[ -f /media/fat/dragend_osd/wechsel.sh ] && bash /media/fat/dragend_osd/wechsel.sh start "$1" >> /tmp/dragend_osd_wechsel.log 2>&1 &'

if [ ! -f "$D/wechsel.sh" ] || [ ! -f "$D/MiSTer" ]; then
    t "Der Ordner $D ist nicht vollstaendig." "The folder $D is incomplete."
    exit 1
fi
ohne() { grep -vF "$MARKE" "$1"; }
schreiben() {   # $1: neuer Inhalt liegt in $S.neu
    # alles andere muss unveraendert drinstehen
    if [ -f "$S" ] && [ "$(ohne "$S")" != "$(ohne "$S.neu")" ]; then
        rm -f "$S.neu"
        t "Da stimmt etwas nicht, $S bleibt unveraendert." \
          "Something is wrong, $S stays unchanged."
        exit 1
    fi
    [ -f "$S" ] && [ ! -f "$S.dragend_osd_sicherung" ] && cp -p "$S" "$S.dragend_osd_sicherung"
    mv -f "$S.neu" "$S" && sync
}

if [ -e "$D/autostart" ]; then
    # Der Sofortstart setzt auf dem Autostart auf
    if python3 "$D/ini_zeile.py" stand > /dev/null 2>&1; then
        python3 "$D/ini_zeile.py" aus || exit 1
        rm -f "$D/start/MiSTer" "$D/start/ruht"
        t "Der Sofortstart ist damit auch AUS." "The instant start is OFF as well."
    fi
    if [ -f "$S" ] && grep -qF "$MARKE" "$S"; then
        ohne "$S" > "$S.neu"
        schreiben
    fi
    rm -f "$D/autostart" "$D/start_laeuft" "$D/start_fehler"
    sync
    t "Autostart ist AUS. Beim naechsten Einschalten kommt wieder" "Autostart is OFF. At the next power-on the normal MiSTer menu"
    t "das normale MiSTer-Menue und danach Dragend wie bisher." "comes back, followed by Dragend as before."
else
    if [ ! -f "$S" ] || ! grep -qF "$MARKE" "$S"; then
        if [ -f "$S" ]; then
            # nach vorn, gleich hinter die erste Zeile (#!/bin/sh)
            case "$(head -n 1 "$S")" in
                '#!'*) { head -n 1 "$S"; echo "$ZEILE"; tail -n +2 "$S"; } > "$S.neu" ;;
                *) { echo "$ZEILE"; cat "$S"; } > "$S.neu" ;;
            esac
        else
            mkdir -p "$(dirname "$S")"
            printf '#!/bin/sh\n%s\n' "$ZEILE" > "$S.neu"
        fi
        schreiben
        chmod +x "$S" 2>/dev/null
    fi
    rm -f "$D/start_laeuft" "$D/start_fehler"
    : > "$D/autostart"
    sync
    t "Autostart ist AN. Ab dem naechsten Einschalten startet MiSTer" "Autostart is ON. From the next power-on the MiSTer starts"
    t "gleich in Dragend. Kommt es einmal nicht hoch, startet beim" "right into Dragend. If that fails once, the original starts"
    t "naechsten Mal von selbst wieder das Original." "by itself the next time."
fi
warten
exit 0
