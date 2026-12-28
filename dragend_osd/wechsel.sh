#!/bin/bash
# wechsel.sh laeuft|test|original|start|frueh|roehre|bench|messen|vorfuehren
# - wechselt das Hauptprogramm
# bis zum naechsten Neustart. Es wird keine Datei des MiSTer geaendert.
#   start   beim Einschalten, aus user-startup.sh (nur wenn eingerichtet)
#   frueh   beim Einschalten, vom Hauptprogramm gerufen
#   roehre  die Roehre wurde zu- oder abgeschaltet: Dragend neu starten
#   bench   Dragend neu starten und messen lassen, was die Roehre kostet
#   messen      Dragends eigener Bench, danach auf Wunsch der fuer die Roehre
#   vorfuehren  Dragends Vorfuehrung (mit "bericht": davor der Textbericht)
D=/media/fat/dragend_osd
ORIGINAL=/media/fat/MiSTer
NEU=$D/MiSTer
SPERRE=/tmp/frontend.lock
WACHE=/tmp/dragend_osd_wache.pid
DIREKT=/tmp/dragend_direkt      # Hauptprogramm: gleich auf Dragends Bild
AUTO=$D/autostart               # da: beim Einschalten starten
LAEUFT=$D/start_laeuft          # liegt nur waehrend des Einschaltens da
FEHLER=$D/start_fehler          # wie oft das hintereinander schiefging
STARTER=$D/start/MiSTer         # Sofortstart: den nennt die MiSTer.ini
RUHT=$D/start/ruht              # so heisst er, solange das Original laufen soll
GEBRAUCHT=$D/start_braucht      # was beim letzten Mal eingehaengt war
FRUEH=/tmp/dragend_frueh        # gibt es, sobald der fruehe Start dran war
NETPLAY_LAUF=/tmp/dragend_netplay_lauf  # ein Netplay-Core laeuft (Test 20)
OPTION=/tmp/dragend_option.pid  # Bench oder Vorfuehrung laeuft (Test 23)
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/media/fat:$PATH

programme() { ls -l /proc/[0-9]*/exe 2>/dev/null | sed -n 's/^.*-> //p'; }
neu_laeuft() { programme | grep -q "^$NEU"; }
startnummer() { cat /proc/sys/kernel/random/boot_id 2>/dev/null; }

# Sofortstart: solange der Starter da liegt, wechselt das Original von selbst
# zu uns. Soll das Original laufen, muss er so lange aus dem Weg.
ruhen() { [ -e "$STARTER" ] && mv -f "$STARTER" "$RUHT" && sync; return 0; }
wecken() { [ -e "$RUHT" ] && [ ! -e "$STARTER" ] && mv -f "$RUHT" "$STARTER" && sync; return 0; }
sofort_an() { [ -e "$STARTER" ]; }
# Das Original kann keine Konsole umschalten, die im Grafikmodus steht
konsole_frei() { python3 -c 'import fcntl; fcntl.ioctl(open("/dev/tty1"), 0x4B3A, 0)' 2>/dev/null; return 0; }
original_laeuft() { programme | grep -q "^$ORIGINAL\( (deleted)\)\?$"; }
# auch ein anderes Hauptprogramm zaehlt, etwa MiSTer_RA
irgendeins_laeuft() { programme | grep -q "^/media/fat/\(dragend_osd/\)\?MiSTer"; }
sag() { echo "$(date '+%H:%M:%S') $*"; }

starten() {
    # saubere Umgebung, wie beim Einschalten. Nach aussen heisst das
    # Programm immer /media/fat/MiSTer, danach sucht auch Dragend.
    local aus=/dev/ttyS0
    [ -c "$aus" ] || aus=/dev/null
    [ "$1" = "$ORIGINAL" ] && { ruhen; konsole_frei; }
    ( cd / && exec setsid env -i HOME=/ TERM=linux PATH="$PATH" \
        bash -c 'exec -a /media/fat/MiSTer "$0"' "$1" < /dev/null > "$aus" 2>&1 ) &
}

beenden() {
    local i=0
    killall MiSTer 2>/dev/null
    while [ "$i" -lt 5 ] && irgendeins_laeuft; do sleep 1; i=$((i + 1)); done
    if irgendeins_laeuft; then killall -9 MiSTer 2>/dev/null; sleep 1; fi
    ! irgendeins_laeuft
}

# Laufende Dragend-Prozesse: nicht nur ueber die Sperrdatei, sondern
# ueber die Prozessliste. Zwei davon wuerden sich um das Bild streiten.
frontend_nummern() {
    local d
    for d in $(grep -las 'frontend\.py' /proc/[0-9]*/cmdline); do
        d=${d%/cmdline}
        case "$(readlink "$d/exe" 2>/dev/null)" in */python*) echo "${d#/proc/}" ;; esac
    done
}

frontend_beenden() {
    MIT_FRONTEND=0
    local p i alle
    alle=$(frontend_nummern)
    for p in $alle; do
        MIT_FRONTEND=1
        sag "Beende Dragend (PID $p)"
        kill "$p" 2>/dev/null
    done
    # Alle zusammen, hoechstens 8 s. Bis Test 23 kam der Prozess fuer die
    # Roehre erst danach dran, und gezaehlt wurde in ganzen Sekunden.
    i=0; MIT_REST=0
    while [ "$i" -lt 80 ]; do
        MIT_REST=0
        for p in $alle; do kill -0 "$p" 2>/dev/null && MIT_REST=1; done
        [ "$MIT_REST" = 0 ] && break
        sleep 0.1; i=$((i + 1))
    done
    [ "$MIT_REST" = 0 ] ||
        for p in $alle; do kill -9 "$p" 2>/dev/null; done
    # eine offene Anleitung bliebe sonst fuer immer stehen
    [ "$MIT_FRONTEND" = 1 ] && killall pdfviewer 2>/dev/null
    rm -f "$SPERRE"
}

# FRUEHER STARTEN (Test 13)
#
# Linux ruft user-startup.sh erst auf, wenn alles andere laeuft, beim Nutzer
# nach 10,6 s. Unser Hauptprogramm ist da schon seit fuenf Sekunden bereit und
# ruft dieses Skript mit "frueh" auf. Dragend darf aber nicht vor seinen
# Laufwerken da sein: eine langsame Platte oder ein NAS braucht laenger.
#
# Deshalb steht in $GEBRAUCHT, was beim letzten Mal eingehaengt war. Erst wenn
# ALLES davon wieder da ist, geht es los. Fehlt etwas, bleibt es beim
# gewohnten Start - also nie frueher als die langsamste Platte, und nie
# spaeter als bisher.
#
# Seit Test 14 laedt Dragend in der Wartezeit schon seine Programmteile von
# der Karte (zwei_frontend.py, "Vorladen"). Es beginnt aber erst, wenn die
# Datei $FRUEH/los da ist: entweder von hier, sobald alles eingehaengt ist,
# oder von "start", wenn Linux fertig hochgefahren ist.
#
# Alles davon laeuft, waehrend Linux noch hochfaehrt, und nimmt ihm Zeit weg:
# mit Test 14 kam die USB-Platte dadurch anderthalb Sekunden spaeter. Deshalb
# startet die Suche nach den Laufwerken jetzt keine Hilfsprogramme mehr, und
# das Laden nimmt nur, was sonst keiner braucht. Ganz ohne Vorladen: leere
# Datei dragend_osd/ohne_vorladen anlegen.
eingehaengt() {
    while read -r was wo art rest; do
        case "$wo" in /media/usb*) echo "$wo"; continue ;; esac
        case "$art" in cifs|smb3|smbfs|nfs|nfs4|fuse.sshfs) echo "$wo" ;; esac
    done < /proc/mounts | sort -u
    ls /dev/snd 2>/dev/null | grep -q '^pcm' && echo ton
    echo ende
}
gebraucht_merken() {
    local neu
    neu=$(eingehaengt)
    [ "$neu" = "$(cat "$GEBRAUCHT" 2>/dev/null)" ] && return 0
    echo "$neu" > "$GEBRAUCHT.neu" && mv -f "$GEBRAUCHT.neu" "$GEBRAUCHT" && sync
}
# FEHLT: was noch fehlt. Leer: alles da. Fragt dasselbe wie eingehaengt(),
# aber ohne ein einziges Programm zu starten.
es_fehlt() {
    local da=" " was wo art rest z
    while read -r was wo art rest; do da="$da$wo "; done < /proc/mounts
    FEHLT=
    while read -r z; do
        case "$z" in
            ''|ende) ;;
            ton) set -- /dev/snd/pcm*; [ -e "$1" ] || FEHLT="$FEHLT$z " ;;
            *) case "$da" in *" $z "*) ;; *) FEHLT="$FEHLT$z " ;; esac ;;
        esac
    done < "$GEBRAUCHT"
    [ -n "$FEHLT" ]
}

# Zwei koennten Dragend starten: "frueh" und "start". Wer den Ordner anlegt,
# tut es, der andere nicht.
ich_starte() { mkdir -p "$FRUEH" && mkdir "$FRUEH/start" 2>/dev/null; }

los() { [ -e "$FRUEH/los" ] || : > "$FRUEH/los"; }

hoch() { cut -d' ' -f1 /proc/uptime 2>/dev/null; }

# user-startup.sh laeuft auch beim HERUNTERFAHREN, dann mit "stop". Bis
# Test 11 begann dabei ein neuer Start, sein Merker blieb liegen, und beim
# naechsten Einschalten hiess es, das letzte sei schiefgegangen.
herunterfahren() {
    local p=$PPID i=0 z s
    while [ "${p:-0}" -gt 1 ] && [ "$i" -lt 8 ]; do
        z=" $(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null) "
        case "$z" in
            *"user-startup.sh stop "*|*"user-startup.sh restart "*|*"S99user stop "*|*"S99user restart "*|*"/rcK "*) return 0 ;;
        esac
        p=$(sed -n 's/^PPid:[^0-9]*//p' "/proc/$p/status" 2>/dev/null); i=$((i + 1))
    done
    # Der Aufrufer kann schon fertig sein. Beim Herunterfahren laeuft aber
    # noch rcK, das die Dienste der Reihe nach beendet.
    for p in $(grep -las '/etc/init\.d/rcK' /proc/[0-9]*/cmdline); do
        z=$(cat "$p" 2>/dev/null | tr '\0' ' ')
        case "$z" in "/etc/init.d/rcK "|"/bin/sh /etc/init.d/rcK "|"sh /etc/init.d/rcK "|"/bin/bash /etc/init.d/rcK ") return 0 ;; esac
    done
    # Aelter als drei Minuten ist kein Einschalten mehr
    s=$(hoch); s=${s%%.*}
    [ "${s:-0}" -gt 180 ]
}

# Nur wenn Dragend auch wirklich kommt, darf sein Bild sofort stehen
direkt_an() {
    rm -f "$DIREKT"
    [ -f /media/fat/frontend/dragend_frontend.py ] || return 0
    [ -f "$D/zwei_frontend.py" ] || return 0
    [ -e /media/fat/frontend/disable ] && return 0
    : > "$DIREKT"
}

# Dragends eigener Autostart kommt beim Einschalten zugleich mit uns
eigenstart_weg() {
    local d p weg=1
    for d in $(grep -las '/media/fat/frontend/\(frontend_boot\.sh\|dragend_frontend\.py\)' /proc/[0-9]*/cmdline); do
        d=${d%/cmdline}; p=${d#/proc/}
        [ "$p" = "$$" ] && continue
        kill -9 "$p" 2>/dev/null && weg=0
    done
    return "$weg"
}

# Laeuft Dragend? Die Sperrdatei nennt seine Nummer.
dragend_da() {
    local p
    p=$(cat "$SPERRE" 2>/dev/null)
    [ -n "$p" ] && grep -aqs 'zwei_frontend\.py' "/proc/$p/cmdline"
}

# Laeuft Dragend, oder das Skript, das es gleich startet?
dragend_unterwegs() {
    dragend_da || grep -qas 'dragend_osd/\(start_frontend\.sh\|zwei_frontend\.py\)' /proc/[0-9]*/cmdline
}

# Alles Wichtige schon einmal lesen, waehrend das Hauptprogramm startet
vorlesen() {
    (
        [ "$1" = sanft ] && renice -n 19 -p "$BASHPID"
        cd /media/fat/frontend || exit 0
        cat __pycache__/frontend.*.pyc fe/__pycache__/*.pyc libdragend*.so \
            startbild.bin games_cache.pkl arcade_tree_cache.pkl
        find . -maxdepth 1 -type f -size -200k -exec cat {} +
        ls -l sysart sysart_foto
        [ -f startliste.txt ] && tr '\n' '\0' < startliste.txt | xargs -0 cat
    ) > /dev/null 2>&1 &
}

frontend_starten() {
    local start=/media/fat/frontend/frontend_boot.sh
    [ -f "$start" ] || { sag "Dragend ist nicht installiert"; return 0; }
    if [ "$1" = test ]; then
        # im Test immer: nur so bekommt die Roehre ihr eigenes Bild, auch
        # wenn Dragend vorher beendet war und das Skript aus dem OSD kam
        [ -f "$D/start_frontend.sh" ] && start=$D/start_frontend.sh
    elif [ "$MIT_FRONTEND" != 1 ]; then
        sag "Dragend lief vorher nicht und bleibt aus"
        return 0
    elif [ "$1" = original ] && [ -f "$D/start_frontend.sh" ]; then
        # auch hier mit den Schaltern im Menue, sonst fuehrt von dort kein
        # Weg zurueck
        start=$D/start_frontend.sh
        export DOSD_ORIGINAL=1
    fi
    sag "Dragend wird gestartet: $start"
    setsid nohup bash "$start" < /dev/null > /dev/null 2>&1 &
}

wache_beenden() {
    local p
    p=$(cat "$WACHE" 2>/dev/null)
    [ -n "$p" ] && grep -q "wechsel.sh" "/proc/$p/cmdline" 2>/dev/null && kill "$p" 2>/dev/null
    rm -f "$WACHE"
}

# Stuerzt das Testprogramm ab, startet hier von selbst das Original.
bewachen() {
    echo $$ > "$WACHE"
    local fehlt=0 runden=0
    while sleep 4; do
        # Nach zwei Minuten ist auch ein langsames NAS da
        runden=$((runden + 1))
        [ "$runden" = 30 ] && [ -e "$AUTO" ] && gebraucht_merken
        # Netplay-Cores laufen mit dem Original (netplay_wache.sh), danach
        # geht es hier weiter
        if [ -e "$NETPLAY_LAUF" ] && original_laeuft; then fehlt=0; continue; fi
        if original_laeuft; then sag "Das Original laeuft wieder, Wache Ende"; break; fi
        if irgendeins_laeuft; then fehlt=0; continue; fi
        fehlt=$((fehlt + 1))
        [ "$fehlt" -lt 3 ] && continue
        sag "Das Testprogramm laeuft nicht mehr, das Original wird gestartet"
        cp -f /tmp/dragend_osd.log "$D/absturz.log" 2>/dev/null
        starten "$ORIGINAL"
        break
    done
    rm -f "$WACHE"
}

# Ist Dragend da, wird die Datei nicht mehr gebraucht. Kommt es nicht, gibt
# das Hauptprogramm das Menue frei, sobald sie weg ist.
direkt_aufraeumen() {
    local i=0
    while [ "$i" -lt 40 ] && ! dragend_da; do sleep 1; i=$((i + 1)); done
    rm -f "$DIREKT"
}

# Wer waehrend Bench oder Vorfuehrung etwas anderes will, bekommt es: sonst
# startete der Erste danach Dragend ein zweites Mal.
option_beenden() {
    local p
    p=$(cat "$OPTION" 2>/dev/null)
    [ -n "$p" ] && [ "$p" != "$$" ] && grep -q "wechsel.sh" "/proc/$p/cmdline" 2>/dev/null && kill "$p" 2>/dev/null
    rm -f "$OPTION"
}

# Dragend laeuft mit --bench oder --demo: warten, bis es sich beendet hat.
# Kommt es nicht hoch, nach 40 Sekunden weiter. Haengt es, nach einer halben
# Stunde: so lange dauert beides nie.
durchgelaufen() {
    local i=0
    while [ "$i" -lt 40 ] && ! dragend_da; do
        [ "$i" -ge 5 ] && ! dragend_unterwegs && break
        sleep 1; i=$((i + 1))
    done
    rm -f "$DIREKT"
    i=0
    while [ "$i" -lt 1800 ] && dragend_unterwegs; do sleep 1; i=$((i + 1)); done
    MIT_FRONTEND=0
    frontend_beenden
}

case "$1" in
laeuft)
    neu_laeuft; exit $? ;;
test|original)
    sleep 2   # die Meldung des Skripts soll noch zu lesen sein
    rm -f "$DIREKT"
    if [ "$1" = test ]; then P=$NEU; else P=$ORIGINAL; fi
    EIGENER_KERN=0; [ -f /tmp/dragend_kern ] && EIGENER_KERN=1
    [ -f "$P" ] || { sag "$P fehlt"; exit 1; }
    wache_beenden; option_beenden
    MIT_FRONTEND=0
    frontend_beenden
    if ! beenden; then sag "Das laufende Programm laesst sich nicht beenden"; frontend_starten; exit 1; fi
    rm -f /tmp/CORENAME /tmp/dragend_kern /tmp/dragend_crt "$NETPLAY_LAUF"
    [ "$1" = test ] && { wecken; ich_starte; direkt_an; }
    sag "Start: $P"
    starten "$P"
    sleep 5
    # beim Laden der eigenen menu.rbf startet es sich einmal selbst neu
    irgendeins_laeuft || sleep 3
    if ! irgendeins_laeuft; then
        sag "$P ist nicht angelaufen, das Original wird gestartet"
        rm -f "$DIREKT"
        starten "$ORIGINAL"
        frontend_starten
        exit 1
    fi
    if [ "$1" = original ] && [ "$EIGENER_KERN" = 1 ] && [ -e /dev/MiSTer_cmd ]; then
        sag "Lade die originale menu.rbf"
        rm -f /tmp/CORENAME
        echo "load_core /media/fat/menu.rbf" > /dev/MiSTer_cmd
        sleep 3
    fi
    frontend_starten "$1"
    if [ "$1" = test ]; then direkt_aufraeumen & bewachen; fi
    exit 0 ;;
start)
    [ -e "$AUTO" ] || exit 0
    if [ "$2" = stop ] || [ "$2" = restart ] || herunterfahren; then
        # Sauber beendet: ein Start, der noch lief, zaehlt nicht als Fehler,
        # und beim naechsten Mal geht es wieder ohne Umweg
        if [ -e "$LAEUFT" ] && [ "$(cat "$LAEUFT")" = "$(startnummer)" ] \
                && neu_laeuft && [ -S /tmp/dragend_osd.sock ]; then
            rm -f "$LAEUFT"
        fi
        [ -e "$LAEUFT" ] || wecken
        # Jetzt ist noch alles eingehaengt. Nur wenn lange genug an, sonst
        # fehlt womoeglich das NAS in der Liste.
        s=$(hoch); [ "${s%%.*}" -ge 120 ] && gebraucht_merken
        sync
        exit 0
    fi
    sag "Einschalten: $(hoch) s"
    # Beim Sofortstart hat der Starter die Datei fuer dieses Einschalten schon
    # angelegt. Nur eine von frueher heisst: damals ging etwas schief.
    if [ -e "$LAEUFT" ] && [ "$(cat "$LAEUFT" 2>/dev/null)" != "$(startnummer)" ]; then
        n=$(cat "$FEHLER" 2>/dev/null); n=$((${n:-0} + 1))
        rm -f "$LAEUFT"
        if [ "$n" -ge 3 ]; then
            rm -f "$AUTO" "$FEHLER"
            python3 "$D/ini_zeile.py" aus && rm -f "$STARTER" "$RUHT"
            sag "Dreimal hintereinander nicht hochgekommen, der Autostart ist aus"
        else
            echo "$n" > "$FEHLER"
            sag "Das letzte Einschalten kam nicht zu Ende ($n), diesmal das Original"
        fi
        cp -f /tmp/dragend_osd_wechsel.log "$D/start_letzter.log" 2>/dev/null
        sync
        exit 0
    fi
    [ -s "$NEU" ] || { sag "$NEU fehlt"; exit 0; }
    neu_laeuft || wecken
    # warten, bis ein Hauptprogramm im Menue steht: vorher nicht dazwischengehen
    i=0; stand=0; ohne=0; SOFORT=0
    while [ "$i" -lt 600 ]; do
        K=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
        [ -n "$K" ] && [ "$K" != MENU ] && { sag "Es startet $K, nichts zu tun"; rm -f "$LAEUFT" "$DIREKT"; dragend_da || frontend_beenden; exit 0; }
        # die Leitung legt es erst an, wenn sein Menue wirklich laeuft
        if [ "$K" = MENU ] && neu_laeuft && [ -S /tmp/dragend_osd.sock ]; then SOFORT=1; break; fi
        if [ "$K" = MENU ] && original_laeuft; then
            # beim Sofortstart gibt es gleich von selbst ab
            sofort_an || break
            stand=$((stand + 1)); [ "$stand" -ge 20 ] && break
        fi
        # Der Starter war dran, und jetzt laeuft gar nichts mehr oder das
        # Dragend-OSD haengt: dann das Original
        if irgendeins_laeuft; then ohne=0; else ohne=$((ohne + 1)); fi
        if { [ "$ohne" -ge 40 ] && [ -e "$LAEUFT" ]; } || { [ "$i" -ge 250 ] && neu_laeuft; }; then
            sag "Das Dragend-OSD kommt nicht ins Menue, das Original wird gestartet"
            cp -f /tmp/dragend_osd.log "$D/absturz.log" 2>/dev/null
            rm -f "$DIREKT" /tmp/CORENAME /tmp/dragend_kern /tmp/dragend_crt
            beenden; frontend_beenden; starten "$ORIGINAL"
            eigenstart_weg
            MIT_FRONTEND=1; frontend_starten notfall
            exit 1                      # LAEUFT bleibt liegen: zaehlt als Fehler
        fi
        sleep 0.1; i=$((i + 1))
    done
    [ "$i" -ge 600 ] && { sag "Kein Hauptprogramm kam ins Menue"; exit 0; }
    startnummer > "$LAEUFT"; sync
    [ -d "$FRUEH" ] || vorlesen
    eigenstart_weg
    if [ "$SOFORT" = 1 ]; then
        [ -e "$DIREKT" ] || direkt_an
        sag "Das Dragend-OSD laeuft schon, ohne das normale Menue davor ($(hoch) s)"
        if ich_starte; then
            rm -f "$SPERRE"
        else
            # spaeter als jetzt wird nicht mehr auf Laufwerke gewartet
            los
            sag "Dragend ist schon unterwegs"
            SOFORT=2
        fi
    else
        killall MiSTer 2>/dev/null
        i=0
        while [ "$i" -lt 30 ] && irgendeins_laeuft; do sleep 0.1; i=$((i + 1)); done
        if irgendeins_laeuft; then killall -9 MiSTer 2>/dev/null; sleep 0.3; fi
        rm -f /tmp/CORENAME /tmp/dragend_kern /tmp/dragend_crt "$SPERRE"
        # ein frueher Start gehoerte zum Hauptprogramm, das gerade beendet wurde
        frontend_beenden
        ich_starte
        direkt_an
        sag "Start: $NEU ($(hoch) s)"
        starten "$NEU"
    fi
    [ "$SOFORT" = 2 ] || frontend_starten test
    # Ist beides da und bleibt es acht Sekunden, war der Start gut
    i=0; gut=0; fehlt=0; ohne=0; [ -e "$DIREKT" ] || ohne=1
    while [ "$i" -lt 300 ]; do
        sleep 0.3; i=$((i + 1))
        eigenstart_weg && sag "Dragends eigener Autostart angehalten"
        # Der fruehe Start ist unterwegs verloren gegangen: noch einmal
        if [ "$SOFORT" = 2 ] && [ "$i" = 10 ] && ! dragend_unterwegs; then
            SOFORT=1
            sag "Vom fruehen Start ist nichts zu sehen, noch einmal"
            rm -f "$SPERRE"
            frontend_starten test
        fi
        # nach 40 Sekunden nicht laenger auf ein schwarzes Bild schauen
        [ "$i" = 130 ] && [ "$gut" = 0 ] && rm -f "$DIREKT"
        if irgendeins_laeuft; then fehlt=0; else fehlt=$((fehlt + 1)); fi
        if [ "$fehlt" -ge 25 ]; then
            sag "Das Testprogramm laeuft nicht, das Original wird gestartet"
            rm -f "$DIREKT"; starten "$ORIGINAL"; frontend_beenden
            MIT_FRONTEND=1; frontend_starten notfall
            exit 1                      # LAEUFT bleibt liegen: zaehlt als Fehler
        fi
        if [ "$fehlt" = 0 ] && { [ "$ohne" = 1 ] || dragend_da; }; then
            [ "$gut" = 0 ] && { dragend_da && sag "Dragend laeuft ($(hoch) s)" || sag "Menue bereit, ohne Dragend"; }
            gut=$((gut + 1))
            [ "$gut" -ge 27 ] && break
        else
            gut=0
        fi
    done
    rm -f "$DIREKT"
    if [ "$gut" -ge 27 ]; then
        rm -f "$LAEUFT" "$FEHLER"; sync
        sag "Einschalten war in Ordnung"
    else
        sag "Dragend ist nicht gekommen, das Menue bleibt bedienbar"
        cp -f /tmp/frontend.log "$D/start_letzter.log" 2>/dev/null
    fi
    bewachen
    exit 0 ;;
frueh)
    [ -e "$AUTO" ] && [ -e "$DIREKT" ] || exit 0
    # nur einmal je Einschalten, und nicht mehr, wenn "start" schon dran war
    mkdir "$FRUEH" 2>/dev/null || exit 0
    vor=1; [ -e "$D/ohne_vorladen" ] && vor=0
    if [ "$vor" = 1 ]; then
        # Laden kann es schon, beginnen erst mit "los"
        ich_starte || exit 0
        rm -f "$SPERRE"
        sag "Frueher Start ($(hoch) s): Dragend wird geladen"
        DOSD_VORLADEN=1 frontend_starten test
    fi
    if [ ! -s "$GEBRAUCHT" ]; then
        sag "Noch nicht bekannt, welche Laufwerke es gibt"
        vorlesen sanft
        exit 0
    fi
    es_fehlt && sag "Frueher Start ($(hoch) s): warte auf $FEHLT"
    gelesen=0
    while es_fehlt; do
        # Linux ist fertig hochgefahren, "start" hat uebernommen
        [ -e "$FRUEH/los" ] && exit 0
        [ "$vor" = 0 ] && [ -d "$FRUEH/start" ] && exit 0
        read -r s rest < /proc/uptime; [ "${s%%.*}" -ge 40 ] && exit 0
        # eins nach dem anderen: erst wenn Python geladen hat
        if [ "$gelesen" = 0 ] && [ -e "$FRUEH/geladen" ]; then
            gelesen=1
            sag "Frueher Start ($s s): Dragend ist geladen"
            vorlesen sanft
        fi
        sleep 0.2
    done
    if [ "$vor" = 1 ]; then
        los
        sag "Frueher Start ($(hoch) s): alles da"
    else
        ich_starte || exit 0
        rm -f "$SPERRE"
        sag "Frueher Start ($(hoch) s): alles da, ohne Vorladen"
        frontend_starten test
    fi
    [ "$gelesen" = 0 ] && vorlesen
    exit 0 ;;
roehre)
    sleep 2
    neu_laeuft || exit 0
    option_beenden
    frontend_beenden
    rm -f /tmp/dragend_crt
    direkt_an
    if [ -e "$D/crt_an" ] && [ ! -e /tmp/dragend_kern ] && [ -f "$D/menu.rbf" ] && [ -e /dev/MiSTer_cmd ]; then
        sag "Roehre an: die eigene menu.rbf wird geladen"
        rm -f /tmp/CORENAME
        echo "load_core /media/fat/menu.rbf" > /dev/MiSTer_cmd
    else
        sag "Roehre $([ -e "$D/crt_an" ] && echo an || echo aus)"
    fi
    frontend_starten test
    direkt_aufraeumen
    exit 0 ;;
bench)
    # Dragend neu starten, es misst sich dann selbst (bench_beide.py)
    neu_laeuft || exit 1
    rm -f /tmp/dragend_bench_fertig /tmp/dragend_bench_stand
    sleep 1
    option_beenden
    frontend_beenden
    rm -f /tmp/dragend_crt
    direkt_an
    sag "Bench: HDMI und Roehre zugleich"
    DOSD_BENCH=${2:-alles} frontend_starten test
    direkt_aufraeumen
    exit 0 ;;
messen|vorfuehren)
    # Dragend kann das selbst: --bench, --demo und --show. Es laeuft dann
    # einmal durch und beendet sich, danach startet es wieder wie gewohnt.
    neu_laeuft || exit 1
    rm -f /tmp/dragend_bench_fertig /tmp/dragend_bench_stand /tmp/dragend_option.txt
    option_beenden
    echo $$ > "$OPTION"
    sleep 1
    frontend_beenden
    rm -f /tmp/dragend_crt
    direkt_an
    if [ "$1" = messen ]; then
        sag "Bench: Dragend auf HDMI"
        echo "Teil 1: Dragend auf HDMI" > /tmp/dragend_bench_stand
        # Ohne die Roehre und ohne das weiche Einblenden, sonst waeren die
        # Zahlen nicht mit denen ohne das OSD zu vergleichen
        DRAGEND_OHNE_ROEHRE=1 DOSD_OPTION=--bench frontend_starten test
    elif [ "$2" = bericht ]; then
        sag "Vorfuehrung mit Textbericht"
        DOSD_OPTION=--show frontend_starten test
    else
        sag "Vorfuehrung"
        DOSD_OPTION=--demo frontend_starten test
    fi
    durchgelaufen
    rm -f "$OPTION"
    direkt_an
    if [ "$1" = messen ] && [ -n "$2" ]; then
        sag "Bench: HDMI und Roehre zugleich"
        DOSD_BENCH=$2 frontend_starten test
    else
        : > /tmp/dragend_bench_fertig
        sag "Dragend startet wieder"
        frontend_starten test
    fi
    direkt_aufraeumen
    exit 0 ;;
*)
    echo "Aufruf: $0 laeuft|test|original|start|frueh|roehre|bench|messen|vorfuehren"; exit 2 ;;
esac
