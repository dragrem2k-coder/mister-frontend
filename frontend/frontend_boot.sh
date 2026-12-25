#!/bin/bash
# ============================================================
# MiSTer Frontend - Autostart-Wrapper
# Wird von /media/fat/linux/user-startup.sh beim Booten gerufen.
#
# Not-Aus: Datei /media/fat/frontend/disable anlegen,
# dann startet das Frontend beim naechsten Boot NICHT.
# (z.B. per SSH:  touch /media/fat/frontend/disable )
# ============================================================

# Deaktivierungs-Schalter pruefen
[ -e /media/fat/frontend/disable ] && exit 0

# BUILD 460: NICHT BEIM HERUNTERFAHREN.
#
# /etc/init.d/S99user ruft user-startup.sh auch beim Ausschalten und beim
# Neustart auf, dann mit "stop". Die Autostart-Zeile unterscheidet das nicht
# - Dragend lief also mitten im Herunterfahren noch einmal an. Zu erkennen
# ist es am Aufrufer oder an rcK, das die Dienste der Reihe nach beendet.
_PROC=${DRAGEND_PROC:-/proc}
case " $(cat "$_PROC/$PPID/cmdline" 2>/dev/null | tr '\0' ' ') " in
    *"user-startup.sh stop "*|*"user-startup.sh restart "*) exit 0 ;;
esac
for _p in $(grep -las '/etc/init\.d/rcK' "$_PROC"/[0-9]*/cmdline); do
    case "$(cat "$_p" 2>/dev/null | tr '\0' ' ')" in
        "/etc/init.d/rcK "|"/bin/sh /etc/init.d/rcK "|"sh /etc/init.d/rcK "|"/bin/bash /etc/init.d/rcK ") exit 0 ;;
    esac
done

# NEU (Nutzer-Rueckmeldung: "nach einem Update-Neustart steht da
# 'Welcome to MiSTer ... login:', da muss ich wieder Enter druecken,
# das nervt - kann man das nicht umgehen?"): direkte Folge des neuen
# Hardresets nach einer Update-Installation (siehe Frontend_Update.sh) -
# der fuehrt jetzt durch einen ECHTEN Linux-Neustart, und ganz am
# Anfang JEDES Boots steht kurz die rohe Konsole (Login-Prompt) auf
# dem Bildschirm, bevor irgendein Programm eigene Pixel in den
# Framebuffer schreibt - das gab es bei jedem MiSTer-Boot schon immer,
# nur loeste "Update installieren" vorher nie einen echten Neustart
# aus (nur einen Prozess-Ersatz), diese Phase war beim Updaten also
# bisher nie sichtbar.
#
# Loescht die sichtbare Konsolenausgabe hier ganz am Anfang AKTIV -
# noch VOR der Wartezeit auf MiSTers eigenes Menue weiter unten - statt
# einfach abzuwarten, bis unser eigenes Zeichnen (kann laut Warte-
# schleife unten im Ausnahmefall bis zu 120s dauern) das von selbst
# ueberdeckt. Reine ANSI-Escape-Sequenz (Bildschirm loeschen + Cursor
# an den Anfang) direkt auf die Konsole geschrieben - kein zusaetzliches
# Tool wie "setterm" noetig, das auf MiSTers schlankem Linux moeglicher-
# weise fehlt. Ein Schreibfehler (z.B. falls /dev/tty1 aus irgendeinem
# Grund gerade nicht beschreibbar ist) wird bewusst stillschweigend
# ignoriert - das darf den eigentlichen Start niemals verhindern.
# ERGAENZT (Build 158): zusaetzlich den Textcursor ausblenden (ESC[?25l).
# Im Bildschirmvideo eines Nutzers blitzte beim Scrollen ein kleiner
# Strich links oben auf - ausserhalb unseres Layouts. Das ist der Cursor
# der Textkonsole, der im selben Bildspeicher liegt wie wir. Der bisher
# dafuer zustaendige Schalter (cursor_blink) schaltet nur das BLINKEN
# ab, nicht den Cursor selbst.
# ERGAENZT (Build 160): zusaetzlich die Bildschirmschonung der
# Konsole abschalten (ESC[9;0] und ESC[14;0]). Der Kernel dunkelt
# eine Textkonsole nach einigen Minuten ohne Eingabe ab und
# ZEICHNET IHREN INHALT beim naechsten Tastendruck neu - ihr
# Inhalt ist der Login-Gruss, und der landet in demselben
# Bildspeicher wie unser Bild. Das ist die beste Erklaerung
# dafuer, dass 'Welcome to MiSTer ... login:' an voellig
# verschiedenen Stellen auftaucht, ohne dass dort irgendetwas
# auf die Konsole schreibt. Siehe konsole_ruhig_stellen() in
# frontend.py fuer die ausfuehrliche Begruendung.
#
# ZURUECKGENOMMEN (Build 167, auf Wunsch des Nutzers: "build 145 lief
# noch alles super das starten das beenden, das boot logo auch ...
# stell das wieder her"). Hier stand seit Build 158/160 zusaetzlich
# ESC[?25l (Cursor aus), ESC[9;0] und ESC[14;0] (Bildschirmschonung
# aus). Das Bildschirmloeschen selbst ist aelter als Build 145 und
# bleibt - die drei Zusaetze nicht. Wer sie zurueck will, schaltet
# die ganze Mechanik wieder ein:
#
#     touch /media/fat/frontend/konsole_mechanik_an
#
# Dann setzt frontend.py sie beim Start selbst (konsole_cursor_aus()
# und konsole_ruhig_stellen()), eine Sekunde spaeter als hier - das
# ist der einzige Unterschied, und er faellt in eine Phase, in der
# ohnehin noch MiSTers eigenes Bild steht.
printf '\033[2J\033[H' > /dev/tty1 2>/dev/null || true

# Sicherheitsnetz: falls die Log-Datei durch rohe Fehlerausgaben
# (Python-Tracebacks ueber stderr, ausserhalb der eigenen LOG()-
# Kuerzung) trotzdem zu gross geworden ist, hier zusaetzlich kappen.
# LOG() selbst kuerzt waehrend des Betriebs bereits automatisch -
# das hier faengt nur den Fall ab, dass der Prozess vorher abgestuerzt
# ist und dabei viel rohen Text ueber stderr geschrieben hat.
LOGFILE="/tmp/frontend.log"
if [ -f "$LOGFILE" ]; then
    SIZE=$(wc -c < "$LOGFILE" 2>/dev/null || echo 0)
    if [ "$SIZE" -gt 1048576 ]; then
        tail -c 262144 "$LOGFILE" > "$LOGFILE.tmp" 2>/dev/null \
            && mv "$LOGFILE.tmp" "$LOGFILE"
    fi
fi

# BUILD 450: DAS PROGRAMM SCHON HOLEN, WAEHREND MISTER HOCHFAEHRT.
# Nach dem Einschalten ist nichts im Speicher, jedes Modul kommt einzeln
# von der Karte. Im Hintergrund einmal gelesen, liegt alles bereit, wenn
# Python gleich danach fragt. Nur Lesen, und es haelt niemanden auf.
# Dazu der Moment, in dem Linux dieses Skript erreicht (fuer den Bench).
cut -d' ' -f1 /proc/uptime > /tmp/dragend_skript_start 2>/dev/null || true
(
    cd /media/fat/frontend || exit 0
    cat __pycache__/frontend.*.pyc fe/__pycache__/*.pyc libdragend.so \
        startbild.bin games_cache.pkl arcade_tree_cache.pkl
    # Build 453: die vielen kleinen Einstellungs- und Merkdateien, und die
    # Logos der ersten Seite (startliste.txt schreibt das Frontend).
    find . -maxdepth 1 -type f -size -200k -exec cat {} +
    ls -l sysart sysart_foto
    [ -f startliste.txt ] && tr '\n' '\0' < startliste.txt | xargs -0 cat
) > /dev/null 2>&1 &

# Warten, bis MiSTer hochgefahren und im Menue ist (max. 120 s).
# Alle 0.2s statt jede volle Sekunde pruefen, damit wir nicht bis zu
# fast einer ganzen Sekunde unnoetig verlieren, sobald MENU bereit ist.
#
# BUGFIX (Nutzer-Rueckmeldung: "1 von 10 Faellen startet nicht richtig,
# bleibt im OSD"): die Obergrenze war bisher 60s (300 Schritte). Auf
# Systemen, deren Boot-Zeit knapp UM diese Marke schwankt (langsamere
# SD-Karte, grosse ROM-Sammlung, die MiSTer's eigenes Menue laenger
# indizieren laesst), lief das Warten manchmal in den Timeout, WORAUFHIN
# das Skript trotzdem blind weitermachte - ohne zu wissen, ob MiSTer
# tatsaechlich fertig war. Startete dann der Framebuffer, waehrend
# MiSTer selbst noch mitten im Uebergang vom OSD steckte, stuerzte das
# Frontend beim Start ab (sauber geloggt, aber eben abgestuerzt) - das
# alte OSD blieb einfach stehen, siehe Frontend._draw_scan_progress()-
# Kopfkommentar/CRASH-Log-Eintrag fuer die Absturz-Seite dieses Bugs.
#
# Fix, Teil 1 (dieser hier): Obergrenze auf 120s verdoppelt. WICHTIG:
# das verlangsamt den Start fuer NIEMANDEN, der schon vorher zuverlaessig
# funktioniert hat - die Schleife bricht IMMER sofort ab, sobald CORE
# tatsaechlich "MENU" meldet (siehe break unten), unabhaengig von der
# Obergrenze. Die Obergrenze wird nur in genau dem Ausnahmefall
# ausgeschoepft, den wir hier beheben wollen - und selbst dann ist ein
# spaeterer, aber ZUVERLAESSIGER Start besser als ein schneller, aber
# unzuverlaessiger. Fix, Teil 2: siehe frontend.py (Neuversuch beim
# Framebuffer-Oeffnen, falls MiSTer trotzdem noch nicht ganz bereit ist).
i=0
while [ "$i" -lt 600 ]; do
    # Genauso robust lesen wie current_core() im Frontend selbst
    # (strip \x00, Leerzeichen, \n, \r, \t) - sonst matcht "MENU" bei
    # Firmware, die zusaetzlich ein Leerzeichen/CR anhaengt, NIE, und es
    # wird sinnlos bis zum Limit gewartet.
    CORE=$(tr -d '\000\r\n\t ' < /tmp/CORENAME 2>/dev/null)
    if [ "$CORE" = "MENU" ]; then
        # Build 362: den Moment festhalten, ab dem MiSTers Menue (und
        # damit sein OSD) auf dem Schirm steht - in Sekunden seit dem
        # Einschalten, dieselbe Uhr wie CLOCK_BOOTTIME im Frontend. Das
        # Frontend rechnet daraus, wie lange das OSD zu sehen war (Log
        # "STARTWEG", Bench Abschnitt A). Nur /tmp, nichts auf der Karte.
        cut -d' ' -f1 /proc/uptime > /tmp/dragend_menu_bereit 2>/dev/null || true
        break
    fi
    sleep 0.2
    i=$((i + 1))
done
if [ "$i" -ge 600 ]; then
    # Diagnose-Hinweis fuer genau diesen Bug - falls jemand nach einem
    # fehlgeschlagenen Start /tmp/frontend.log ansieht, soll sofort
    # erkennbar sein, dass MiSTer laenger als 120s zum Booten brauchte,
    # statt raetseln zu muessen.
    echo "WARNUNG: MiSTer-Menue nach 120s immer noch nicht bereit (letzter CORENAME-Wert: '$CORE') - starte trotzdem." \
        >> /tmp/frontend.log
fi

# Kurzer Puffer, damit MiSTer's Hauptprogramm den Menue-Wechsel wirklich
# abgeschlossen hat (vorher pauschal 2s - 1s reicht in der Praxis und
# spart eine Sekunde beim Start).
# BUILD 364: eine halbe Sekunde statt einer. Das F9 schickt jetzt der
# Schnellstart gleich nach dem Start von Python (dragend_frontend.py,
# frueh_f9()). Kommt es zu frueh und MiSTer nimmt es nicht an, misst der
# Konstruktor das (MiSTer zeichnet weiter sein OSD) und drueckt wie bisher
# - schlimmstenfalls ist es also wie vorher.
# BUILD 450: mit dem Schnellstart keine Pause mehr hier - er haelt den
# Abstand selbst ein, aber nur vor dem F9 (ruhe_rest()), und laedt derweil.
[ -f /media/fat/frontend/dragend_frontend.py ] || sleep 0.5

# Build 362: ueber den Schnellstart (dragend_frontend.py). Er laedt
# frontend.py aus Pythons Zwischenspeicher fuer uebersetzten Code, statt
# die ueber 1,6 MB Quelltext bei jedem Einschalten neu zu uebersetzen -
# das waren Sekunden, in denen noch MiSTers OSD zu sehen war. Fehlt er
# (von Hand eingespieltes Teil-ZIP), geht es wie bisher direkt.
START=/media/fat/frontend/frontend.py
[ -f /media/fat/frontend/dragend_frontend.py ] && START=/media/fat/frontend/dragend_frontend.py
# Build 364: nur beim Einschalten darf der Schnellstart F9 selbst schicken.
export DRAGEND_FRUEH_F9=1
exec /usr/bin/python3 "$START" \
    >> /tmp/frontend.log 2>&1
