#!/bin/bash
# Misst Dragend unter dem Dragend-OSD. Dragend startet dafuer neu und drueckt
# seine Tasten selbst. Bitte so lange nichts druecken: jede Taste bricht ab.
#   Teil 1  Dragends eigener Bench, derselbe wie ohne das OSD (nur HDMI)
#   Teil 2  was die Roehre HDMI kostet, nur wenn sie dazugeschaltet ist
# Aufruf:
#   Dragend_OSD_Bench.sh          beide Teile
#   Dragend_OSD_Bench.sh hdmi     nur Teil 1
#   Dragend_OSD_Bench.sh roehre   nur Teil 2, rund sieben Minuten
#   Dragend_OSD_Bench.sh kurz     nur Teil 2, die eingestellten Ansichten
# (Measures Dragend under the Dragend OSD. Do not press anything meanwhile.)
. "${DOSD_WURZEL:-/media/fat}/dragend_osd/sprache.sh" 2>/dev/null || {
    echo "/media/fat/dragend_osd fehlt oder ist nicht vollstaendig."
    echo "/media/fat/dragend_osd is missing or incomplete."
    exit 1
}
EINS=/tmp/dragend_bench.txt
ZWEI=$D/bench_beide.txt
FERTIG=/tmp/dragend_bench_fertig
if [ ! -f "$D/bench_beide.py" ] || ! bash "$D/wechsel.sh" laeuft; then
    t "Das geht nur, solange das Dragend-OSD laeuft." "This only works while the Dragend OSD is running."
    sleep 3; exit 1
fi
KERN=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
if [ "$KERN" != MENU ]; then
    t "Bitte zuerst das Spiel beenden." "Please quit the game first."
    sleep 3; exit 1
fi
ROEHRE=0; [ -e "$D/crt_an" ] && [ -e /tmp/dragend_kern ] && ROEHRE=1
case "$1" in
roehre|kurz)
    if [ "$ROEHRE" = 0 ]; then
        t "Die Roehre ist nicht dazugeschaltet. Bitte zuerst unter" "The CRT is not switched on. Please choose HDMI + CRT first"
        t "System > Anzeige & Sound > Menue-Video auf HDMI + CRT stellen." "under System > Display & sound > Menu video."
        sleep 4; exit 1
    fi
    WAS="bench"; ART=alles; [ "$1" = kurz ] && ART=kurz; EINS= ;;
hdmi)
    WAS="messen"; ART=; ZWEI= ;;
*)
    WAS="messen"; ART=; if [ "$ROEHRE" = 1 ]; then ART=alles; else ZWEI=; fi ;;
esac
rm -f "$FERTIG"
[ -n "$EINS" ] && rm -f "$EINS"
setsid nohup bash "$D/wechsel.sh" $WAS $ART >> /tmp/dragend_osd_wechsel.log 2>&1 < /dev/null &
t "Gleich misst Dragend von allein. Bitte nichts druecken." "Dragend measures by itself now. Please do not press anything."
case "$(tty)" in
    /dev/pts/*) ;;
    *)  t "Das Ergebnis liegt danach in" "Afterwards the result is in"
        for f in $EINS $ZWEI; do echo "  $f"; done
        sleep 2; exit 0 ;;
esac
i=0; war=
sleep 2
while [ ! -e "$FERTIG" ] && [ "$i" -lt 2700 ]; do
    S=$(cat /tmp/dragend_bench_stand 2>/dev/null)
    [ -n "$S" ] && [ "$S" != "$war" ] && { echo "  $S"; war=$S; }
    sleep 1; i=$((i + 1))
done
[ -e "$FERTIG" ] || { t "Es kam kein Ergebnis." "There was no result."; exit 1; }
for f in $EINS $ZWEI; do
    echo
    if [ -s "$f" ]; then cat "$f"; else t "$f fehlt, siehe /tmp/dragend_option.txt" "$f is missing, see /tmp/dragend_option.txt"; fi
done
