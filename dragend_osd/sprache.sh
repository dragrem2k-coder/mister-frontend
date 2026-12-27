# Gemeinsam fuer die Skripte Dragend_OSD_*.sh: Pfade und Sprache.
# t "deutsch" "englisch" schreibt den Text in der Sprache von Dragend.
W=${DOSD_WURZEL:-/media/fat}
D=$W/dragend_osd
export DOSD_INI=${DOSD_INI:-$W/MiSTer.ini}
DOSD_SPRACHE=$(tr -d '\000\r\n\t ' < "$W/frontend/language" 2>/dev/null)
t() { if [ "$DOSD_SPRACHE" = de ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }
warten() { [ -n "$DOSD_STILL" ] || sleep "${1:-3}"; }
