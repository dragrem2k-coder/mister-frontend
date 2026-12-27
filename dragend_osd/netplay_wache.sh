#!/bin/bash
# netplay_wache.sh - Netplay-Cores laufen mit dem Netplay-Programm (Test 20).
#
# Netplay steckt im Hauptprogramm, das Scripts -> netplay_on eingerichtet hat
# (/media/fat/MiSTer), nicht in dem des Dragend-OSD. Startete man hier einen
# Netplay-Core, lief er deshalb ohne Netplay, und kein Raum ging auf.
#
# Ueber die MiSTer.ini (main=...) geht es nicht: die Netplay-Cores melden sich
# als NES, SNES, ... genau wie die normalen. Unterscheiden laesst sie nur der
# Dateiname, und der steht in der Befehlszeile des Hauptprogramms:
#     /media/fat/MiSTer <Core-Datei> <mgl oder mra>
# Steht dort ein Netplay-Core und laeuft unser Programm, wird es beendet und
# das Netplay-Programm mit denselben Angaben gestartet. So wechselt der MiSTer
# auch selbst. Zurueck ins Menue geht es wie nach einem RA-Core. Solange liegt
# $LAUF da: die Wache in wechsel.sh soll das Original nicht fuer einen Wechsel
# zurueck halten.
#
# Abschalten: leere Datei dragend_osd/netplay_aus anlegen.
# Startet keine Hilfsprogramme, solange nichts zu tun ist.
#
# Copyright (C) 2026 Dragrem2K. SPDX-License-Identifier: GPL-3.0-or-later
WURZEL=${DOSD_WURZEL:-/media/fat}
PROC=${DOSD_PROC:-/proc}
TMPD=${DOSD_TMP:-/tmp}
D=$WURZEL/dragend_osd
NEU=$D/MiSTer
ORIGINAL=$WURZEL/MiSTer
AUS=$D/netplay_aus
LAUF=$TMPD/dragend_netplay_lauf
PROTOKOLL=$TMPD/dragend_osd_wechsel.log
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

sag() { printf '%(%H:%M:%S)T Netplay: %s\n' -1 "$*" >> "$PROTOKOLL"; }

# Warten ohne ein Programm zu starten
leitung() {
    local f=$TMPD/dragend_netplay_leitung.$$
    rm -f "$f"
    mkfifo "$f" || return 1
    exec 9<>"$f"
    rm -f "$f"
}
warte() { read -r -t "$1" -u 9; return 0; }

# Wer laeuft als Hauptprogramm? -> PID, KERN (Core-Datei), DATEI (mgl, mra)
suchen() {
    local f a
    PID= KERN= DATEI=
    for f in "$PROC"/[0-9]*/cmdline; do
        a=()
        { mapfile -d '' -t a < "$f"; } 2>/dev/null
        case "${a[0]}" in "$WURZEL"/MiSTer*|"$D"/MiSTer) ;; *) continue ;; esac
        f=${f%/cmdline}; PID=${f##*/}; KERN=${a[1]}; DATEI=${a[2]}
        return 0
    done
    return 1
}
unseres() { [ "$PROC/$1/exe" -ef "$NEU" ]; }

ist_netplay() {
    local n=${1##*/}
    case "${n,,}" in *netplay*.rbf) return 0 ;; esac
    return 1
}

# Kann das Original Netplay? Dann traegt es "netplay.ini" in sich, das normale
# nicht (so prueft es auch netplay_on.sh). MiSTer_online hilft nicht: es gibt
# von selbst an /media/fat/MiSTer weiter.
mit_netplay() { [ -x "$ORIGINAL" ] && grep -q -F netplay.ini "$ORIGINAL"; }

# Wie starten() in wechsel.sh, dazu Core und Datei. Der Umweg ueber zwei
# Klammern: es soll nicht unser Kind sein.
starten() {
    local aus=/dev/ttyS0
    [ -c "$aus" ] || aus=/dev/null
    ( ( cd / && exec setsid env -i HOME=/ TERM=linux PATH="$PATH:/media/fat" \
        bash -c 'p=$1; shift; exec -a "$0" "$p" "$@"' "$ORIGINAL" "$@" \
        < /dev/null > "$aus" 2>&1 8>&- 9>&- ) & )
}

beendet() {
    local i=0
    kill "$1" 2>/dev/null
    while [ "$i" -lt 40 ] && [ -d "$PROC/$1" ]; do
        [ "$i" = 30 ] && kill -9 "$1" 2>/dev/null
        warte 0.05; i=$((i + 1))
    done
    [ ! -d "$PROC/$1" ]
}

uebergeben() {
    local alt=$PID kern=$KERN datei=$DATEI i=0
    if ! mit_netplay; then
        sag "${kern##*/} braucht das Netplay-Programm, das ist nicht eingeschaltet (Scripts -> netplay_on)"
        return 1
    fi
    # noch derselbe Core? Bis hierher vergeht ein Augenblick
    suchen && [ "$PID" = "$alt" ] && [ "$KERN" = "$kern" ] && unseres "$alt" || return 1
    : > "$LAUF"
    if ! beendet "$alt"; then rm -f "$LAUF"; sag "das laufende Programm laesst sich nicht beenden"; return 1; fi
    sag "${kern##*/} laeuft jetzt mit dem Netplay-Programm"
    if [ -n "$datei" ]; then starten "$ORIGINAL" "$kern" "$datei"; else starten "$ORIGINAL" "$kern"; fi
    while [ "$i" -lt 30 ]; do
        warte 0.1; i=$((i + 1))
        [ "$i" -ge 10 ] && suchen && return 0
    done
    sag "das Netplay-Programm laeuft nicht an, weiter ohne"
    KAPUTT=1
    rm -f "$LAUF"
    if [ -n "$datei" ]; then starten "$NEU" "$kern" "$datei"; else starten "$NEU" "$kern"; fi
    warte 1
    return 1
}

# Ein Blick: hat das Hauptprogramm gewechselt? Der MiSTer startet es bei jedem
# Core neu, die Nummer aendert sich also jedes Mal.
blick() {
    local jetzt=0
    if [ -z "$PID" ] || [ ! -d "$PROC/$PID" ]; then suchen || { ZULETZT=; return 0; }; fi
    unseres "$PID" && jetzt=1
    [ "$PID $jetzt" = "$ZULETZT" ] && return 0
    # Der Starter wird zu unserem Programm, ohne die Nummer zu wechseln
    suchen || { ZULETZT=; return 0; }
    jetzt=0; unseres "$PID" && jetzt=1
    ZULETZT="$PID $jetzt"
    # wieder bei uns oder im Menue: der Ausflug ist vorbei
    if [ -e "$LAUF" ]; then
        case "$jetzt ${KERN##*/}" in 1*|"0 "|"0 menu.rbf") rm -f "$LAUF" ;; esac
    fi
    [ "$jetzt" = 1 ] && [ "$KAPUTT" = 0 ] && ist_netplay "$KERN" && [ ! -e "$AUS" ] || return 0
    uebergeben
    ZULETZT=
    # nicht zweimal am selben Core versuchen
    suchen && { jetzt=0; unseres "$PID" && jetzt=1; ZULETZT="$PID $jetzt"; }
    return 0
}

PID= KERN= DATEI= ZULETZT= KAPUTT=0
[ -n "$DOSD_NUR_LADEN" ] && return 0 2>/dev/null

# nur eine Wache
exec 8> "$TMPD/dragend_netplay_wache.sperre"
flock -n 8 || exit 0
leitung || exit 1
while :; do
    blick
    warte 0.3
done
