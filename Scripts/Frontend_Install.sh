#!/bin/bash
# ============================================================
# MiSTer Custom Frontend - Installation direkt aus dem MiSTer-Menue
#
# Diese EINE Datei einmalig per WinSCP nach /media/fat/Scripts/
# kopieren. Danach im MiSTer-OSD: Scripts -> "Frontend_Install"
# antippen - der komplette Rest (Herunterladen, Einrichten,
# Autostart, NEUSTART) laeuft von selbst, ganz ohne SSH/Terminal.
#
# Kann jederzeit erneut ausgefuehrt werden (z.B. fuer ein Update) -
# vorhandene eigene Daten (Musik, heruntergeladene Boxart, Einstell-
# ungen) werden NICHT angetastet, nur die Programmdateien ersetzt.
#
# NEU (Nutzerwunsch: "Die Script-Benamungen sind nicht 'intuitiv' -
# entweder ein einheitliches Praefix oder einen eigenen Ordner, sonst
# sucht man sich nen Wolf" - Recherche ergab: MiSTers Scripts-Menue
# unterstuetzt zwar Unterordner, in der Community ist aber ein
# gemeinsames Namens-Praefix ueblicher und kostet keinen zusaetzlichen
# Menue-Klick): diese Datei hiess bis einschliesslich Build
# 2026-08-24-5 "install_frontend.sh" - jetzt "Frontend_Install.sh",
# zusammen mit allen anderen eigenen Scripts unter einem gemeinsamen
# "Frontend_"-Praefix (nur das externe MiSTer_RA.sh bleibt bewusst
# unveraendert). Wer diese Datei noch unter dem alten Namen im
# Scripts-Menue liegen hat: einfach ein letztes Mal antippen - das
# Ergebnis ist identisch, inklusive automatischem Neustart, und ab
# diesem Lauf steht die neu benannte Fassung bereit. Siehe
# Frontend_Update.sh fuer das automatische Aufraeumen der alten
# Dateinamen.
#
# NEU (Nutzer-Rueckmeldung: "Fixes wurden installiert, wirken aber
# nicht" - Ursache geklaert: dieses Skript kopierte bisher nur die
# Dateien auf die SD-Karte, der zu diesem Zeitpunkt BEREITS laufende
# Frontend-Prozess hatte seinen alten Code aber schon laengst in den
# Speicher geladen und liest ihn nie von selbst neu ein. Wurde dieses
# Skript aus dem Frontend-Menue selbst heraus gestartet (System ->
# Scripts -> Frontend_Install), kehrte man danach ueber
# back_to_frontend() einfach in genau diese ALTE, unveraenderte
# Instanz zurueck - ohne einen kompletten MiSTer-Neustart blieben die
# frisch installierten Fixes dadurch bis zum naechsten Booten
# unsichtbar, obwohl auf der SD-Karte laengst alles aktuell war): am
# Ende jetzt EXEC in Frontend_Update.sh statt nur "fertig" zu melden -
# das beendet den alten Frontend-Prozess zuverlaessig (dessen bereits
# bewaehrte, extra dafuer geschriebene Kill-Logik, siehe dortiger
# Kommentar, warum das dort - anders als am SKRIPTANFANG hier drueber -
# bewusst auch beim eigenen aufrufenden Elternprozess sicher
# funktioniert). Kein manueller Neustart mehr noetig, weder beim
# Erstinstall noch bei einem Update.
#
# GEAENDERT: Frontend_Update.sh startet danach nicht mehr nur den
# Frontend-PROZESS neu, sondern fuehrt einen kompletten MiSTer-Neustart
# (Hardreset) aus, damit wirklich JEDE installierte Aenderung greift,
# nicht nur der Python-Code - siehe ausfuehrliche Begruendung dort.
# ============================================================

REPO_ZIP="https://github.com/dragrem2k-coder/mister-frontend/archive/refs/heads/main.zip"
FRONTEND_DIR="/media/fat/frontend"
SCRIPTS_DIR="/media/fat/Scripts"
TMP_DIR="/tmp/frontend_install_$$"
LOCKFILE="/tmp/frontend.lock"

pause_before_exit() {
    # Im MiSTer-OSD verschwindet die Ausgabe sonst sofort wieder,
    # sobald das Skript endet - hier auf einen Tastendruck warten,
    # damit die Meldung tatsaechlich gelesen werden kann.
    #
    # GEAENDERT: nimmt jetzt optional einen eigenen Prompt-Text entgegen
    # (Standard weiterhin "...zurueck ins Menue..." fuer die echten
    # Fehler-/Abbruch-Faelle unten, die tatsaechlich ins Menue
    # zurueckkehren) - noetig geworden, weil der Erfolgsfall am Ende
    # dieses Skripts inzwischen NICHT mehr ins Menue zurueckkehrt,
    # sondern in einen kompletten MiSTer-Neustart uebergeht (siehe dort).
    #
    # Build 486: der zweite Wert sagt, nach wie vielen Sekunden es auch ohne
    # Taste weitergeht. Ohne ihn wird gewartet, bis eine kommt.
    local prompt_text="${1:-Taste druecken, um zurueck ins Menue zu gehen...}"
    echo ""
    if [ -n "$2" ]; then
        read -n 1 -s -r -t "$2" -p "$prompt_text"
    else
        read -n 1 -s -r -p "$prompt_text"
    fi
    echo ""
}

echo "=== MiSTer Custom Frontend - Installation ==="
# Build 428: die Seite auf GitHub ist jetzt englisch - die wichtigsten
# Zeilen deshalb auch auf Englisch.
echo "    (Dragend installer - downloads and installs everything by itself)"
echo ""

# --- Download-Werkzeug pruefen ---
if command -v curl >/dev/null 2>&1; then
    TOOL=curl
elif command -v wget >/dev/null 2>&1; then
    TOOL=wget
else
    echo "FEHLER: Weder curl noch wget gefunden."
    echo "Bitte die Dateien stattdessen manuell per WinSCP kopieren -"
    echo "siehe README_DE.md, Abschnitt Installieren."
    echo "ERROR: neither curl nor wget found - copy the files by hand,"
    echo "see README.md, section Install."
    pause_before_exit
    exit 1
fi

# >>> dragend_laden (Build 415) - in Frontend_Install.sh und
# Frontend_Install_Remote.sh WORTGLEICH (tools/test_installer_laden.py).
#
# NUTZER: "Warum immer noch SSL Fehler, was hat das zu bedeuten, ist ja
# schon ewig so". Der erste Versuch scheiterte bei jedem Update: curl
# findet auf dem MiSTer die Stammzertifikate nicht von allein, und erst
# der zweite Versuch OHNE Pruefung (-k) kam durch. Jetzt:
#   - zuerst MIT Pruefung, mit den Zertifikaten, die MiSTer bzw. Update
#     All mitbringen (--cacert bzw. --capath),
#   - nur IPv4 (-4) - der MiSTer-Kernel kann kein IPv6,
#   - klappt es nicht, steht der GRUND da (DNS, keine Verbindung,
#     Zeitueberschreitung, Zertifikat - samt Uhrzeit des MiSTer),
#   - ohne Pruefung nur noch, wenn es am Zertifikat lag.
dragend_ca() {
    for c in /etc/ssl/certs/cacert.pem /etc/ssl/certs/ca-certificates.crt \
             /etc/ssl/cert.pem /etc/pki/tls/certs/ca-bundle.crt; do
        if [ -s "$c" ]; then
            echo "--cacert $c"
            return 0
        fi
    done
    if ls /etc/ssl/certs/*.0 >/dev/null 2>&1; then
        echo "--capath /etc/ssl/certs"
    fi
    return 0
}

dragend_ssl_fehler() {
    case "$1" in
        35|51|53|54|58|59|60|64|66|77|80|82|83|90|91) return 0 ;;
    esac
    return 1
}

dragend_grund() {
    case "$1" in
        6)  echo "github.com laesst sich nicht aufloesen (DNS) - Router/Netz pruefen" ;;
        7)  echo "keine Verbindung zu GitHub (kein Netz, Firewall oder Sperre)" ;;
        22) echo "GitHub lehnt die Anfrage ab (HTTP-Fehler)" ;;
        28) echo "Zeitueberschreitung - Verbindung zu langsam oder unterbrochen" ;;
        *)  if dragend_ssl_fehler "$1"; then
                echo "Zertifikat konnte nicht geprueft werden (curl $1)"
            else
                echo "curl-Fehler $1"
            fi ;;
    esac
}

# dragend_laden <Adresse> <Zieldatei>  -> 0 = geladen
dragend_laden() {
    local url="$1" ziel="$2" rc=0 ca jahr
    if [ "$TOOL" != "curl" ]; then
        wget --timeout=30 --tries=2 -O "$ziel" "$url" 2>dl_err.txt \
            && return 0
        echo ""
        echo "Erster Versuch (wget) fehlgeschlagen - zweiter OHNE"
        echo "Zertifikatspruefung ..."
        wget --no-check-certificate --timeout=30 --tries=2 \
            -O "$ziel" "$url" 2>dl_err2.txt && return 0
        return 1
    fi
    ca="$(dragend_ca)"
    # $ca bewusst ohne Anfuehrungszeichen: "--cacert /pfad" sind zwei
    # Woerter (die Pfade oben enthalten keine Leerzeichen)
    curl -4 -L --fail --show-error --connect-timeout 15 --max-time 180 \
        $ca -o "$ziel" "$url" 2>dl_err.txt || rc=$?
    if [ "$rc" = "0" ]; then
        return 0
    fi
    echo ""
    echo "Erster Versuch fehlgeschlagen: $(dragend_grund "$rc")."
    if dragend_ssl_fehler "$rc"; then
        if [ -z "$ca" ]; then
            echo "Auf diesem MiSTer liegen keine Stammzertifikate"
            echo "(z. B. /etc/ssl/certs/cacert.pem)."
        fi
        jahr="$(date +%Y 2>/dev/null)"
        if [ -n "$jahr" ] && [ "$jahr" -lt 2025 ] 2>/dev/null; then
            echo "Die Uhr des MiSTer steht auf $(date '+%d.%m.%Y %H:%M') -"
            echo "mit falscher Uhrzeit gilt jedes Zertifikat als ungueltig."
        fi
        echo "Zweiter Versuch OHNE Zertifikatspruefung ..."
        rc=0
        curl -4 -L --fail --show-error -k --connect-timeout 15 \
            --max-time 180 -o "$ziel" "$url" 2>dl_err2.txt || rc=$?
    else
        echo "Zweiter Versuch ..."
        sleep 3
        rc=0
        curl -4 -L --fail --show-error --connect-timeout 15 --max-time 180 \
            $ca -o "$ziel" "$url" 2>dl_err2.txt || rc=$?
    fi
    if [ "$rc" = "0" ]; then
        return 0
    fi
    echo "Auch der zweite Versuch: $(dragend_grund "$rc")."
    return 1
}
# <<< dragend_laden

# --- Laufende Instanz sauber beenden (falls vorhanden) ---
# BUGFIX (Nutzer-Rueckmeldung: "Skript startet nicht sichtbar, Frontend
# haengt danach fest" - per Log bestaetigt: subprocess.call() im
# Frontend kehrte NIE zurueck): dieses Skript funktioniert normal aus
# MiSTers eigenem OSD gestartet (dort ist die "laufende Instanz" ein
# GENUIN unabhaengiger Hintergrundprozess) - aber startet man es aus
# dem Frontend-Menue SELBST (System -> Scripts), ist die im Lockfile
# hinterlegte PID das EIGENE Elternprogramm, das gerade blockierend
# (subprocess.call()) auf genau dieses Skript wartet. Der bisherige
# Kill toetete es dabei mitten im Warten - Deadlock.
#
# KORREKTUR (per echtem "Signal 15 empfangen" im Frontend-Log bestaetigt,
# dass der erste Anlauf NICHT griff): run_script() im Frontend startet
# NICHT direkt dieses Skript, sondern eine "Wrapper-Bash" (druckt den
# Bildschirm-Reset, zeigt hinterher den Exit-Code + "Taste druecken"),
# die ERST DANACH per "bash \"\$0\" \"\$@\"" eine ZWEITE, innere Bash
# startet, die dieses Skript tatsaechlich ausfuehrt. $PPID zeigt hier
# deshalb auf die WRAPPER-Bash, nicht auf das Frontend selbst - der
# einfache Vergleich von vorhin griff nie. Der GROSSVATER-Prozess (der
# Elternteil der Wrapper-Bash) ist das eigentliche Frontend - ueber
# /proc/$PPID/stat ermittelt (Feld 4 = PPID jenes Prozesses), direkt
# mit der echten verschachtelten Struktur nachgebaut und bestaetigt.
# Build 495: laeuft das Skript AUS Dragend, bleibt die Sperrdatei liegen. Sie
# ist Dragends Lebenszeichen: Fehlte sie, hielt das Hauptprogramm des
# Dragend-OSD Dragend in der ersten Minute fuer beendet, blendete sein Menue
# ein, und statt des Updates stand der Login des MiSTer da.
if [ -f "$LOCKFILE" ]; then
    AUS_DRAGEND=0
    OLD_PID=$(cat "$LOCKFILE" 2>/dev/null)
    GRANDPARENT_PID=$(cut -d' ' -f4 /proc/$PPID/stat 2>/dev/null)
    if [ -n "$OLD_PID" ] && { [ "$OLD_PID" = "$PPID" ] || [ "$OLD_PID" = "$GRANDPARENT_PID" ]; }; then
        AUS_DRAGEND=1
        echo "Aus dem Frontend-Menue selbst gestartet - ueberspringe"
        echo "das Beenden der 'laufenden Instanz' (waere sie selbst)."
        echo "Das Frontend kehrt nach diesem Skript automatisch zurueck."
    elif [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
        echo "Beende laufende Instanz (PID $OLD_PID)..."
        kill "$OLD_PID" 2>/dev/null
        i=0
        while [ "$i" -lt 5 ]; do
            kill -0 "$OLD_PID" 2>/dev/null || break
            sleep 1
            i=$((i + 1))
        done
        kill -9 "$OLD_PID" 2>/dev/null || true
    fi
    [ "$AUS_DRAGEND" = "1" ] || rm -f "$LOCKFILE"
fi

# --- Herunterladen ---
mkdir -p "$TMP_DIR"
cd "$TMP_DIR" || exit 1
echo "Lade aktuellen Build herunter..."
echo "(kann je nach Internetverbindung eine Weile dauern - bitte warten)"
echo "Downloading the current build - please wait ..."

# BUGFIX (Nutzer-Rueckmeldung: "Skript aus dem Frontend-Menue gestartet,
# geht in den Konsolenmodus und dann passiert nichts weiter" - der
# Selbstmord-Deadlock beim Beenden der laufenden Instanz war die ERSTE
# gefundene Ursache und ist behoben, aber das Problem trat auch DANACH
# noch auf): keiner der vier Download-Versuche unten hatte bislang ein
# Zeitlimit - haengt die Verbindung zu GitHub (DNS-Problem, instabiles
# Netz, o.ae.), wartet das Skript UNBEGRENZT, exakt passend zum
# gemeldeten Symptom. --connect-timeout/--max-time (curl) bzw.
# --timeout/--tries (wget) sorgen jetzt dafuer, dass ein haengender
# Download nach spaetestens 3 Minuten mit einer klaren Fehlermeldung
# abbricht, statt fuer immer zu warten - 3 Minuten sind grosszuegig
# genug fuer eine echte, nur langsame Verbindung. Seit Build 415 steht
# das alles in dragend_laden() oben.
download_ok=0
if dragend_laden "$REPO_ZIP" build.zip; then
    download_ok=1
fi

if [ "$download_ok" != "1" ]; then
    echo ""
    echo "FEHLER: Download fehlgeschlagen. Pruefe, ob der MiSTer"
    echo "gerade Internetzugang hat (WLAN/LAN-Kabel), und versuch es"
    echo "danach nochmal. Falls es weiterhin nicht klappt: per SSH"
    echo "'ping -c 2 github.com' testen, oder die Dateien manuell per"
    echo "WinSCP kopieren (README_DE.md, Abschnitt Installieren)."
    echo "ERROR: download failed - check the MiSTer's internet connection"
    echo "(WiFi/LAN) and try again, or copy the files by hand (README.md)."
    rm -rf "$TMP_DIR"
    pause_before_exit
    exit 1
fi
echo "Download erfolgreich."

echo "Entpacke..."
if command -v unzip >/dev/null 2>&1; then
    unzip -q build.zip
else
    echo "FEHLER: unzip nicht gefunden - kann das Archiv nicht entpacken."
    rm -rf "$TMP_DIR"
    pause_before_exit
    exit 1
fi

SRC_DIR=$(find . -maxdepth 1 -type d -name "mister-frontend-*" | head -1)
if [ -z "$SRC_DIR" ] || [ ! -d "$SRC_DIR/frontend" ]; then
    echo "FEHLER: Entpackte Struktur sieht nicht wie erwartet aus."
    rm -rf "$TMP_DIR"
    pause_before_exit
    exit 1
fi

# --- Build 357: vor dem Update sichern (Update mit Rueckfall) ---
# Die installierte Programmfassung (fuer System -> Start & Updates -> "Vorige
# Version zurueckholen" bzw. Scripts -> Frontend_Rueckfall) und, wenn
# die automatische Sicherung an ist, die Einstellungen. Mit dem Code des
# NEUEN Pakets - so greift es schon beim ersten Update. Klappt es nicht,
# geht die Installation trotzdem weiter: Sichern darf nie das Update
# verhindern.
if [ -f "$FRONTEND_DIR/frontend.py" ] && [ -f "$SRC_DIR/frontend/fe/rueckfall.py" ] \
   && command -v python3 >/dev/null 2>&1; then
    echo "Sichere die bisherige Fassung ..."
    python3 "$SRC_DIR/frontend/fe/rueckfall.py" vor-update \
        --frontend "$FRONTEND_DIR" --scripts "$SCRIPTS_DIR" \
        --quelle "$SRC_DIR" --nur-eigene || echo "Hinweis: Sicherung nicht vollstaendig - Installation geht weiter."
fi

# --- Build 467: Dragend normal oder als Dragend-OSD (Beta)? ---
# Gefragt wird nur, wer sich noch nicht entschieden hat. Vorgabe ist die
# normale Variante, sie gilt auch, wenn eine Minute lang keine Taste kommt.
# Alles Weitere macht fe/osd_paket.py aus dem NEUEN Paket. Klappt etwas
# nicht, geht die Installation von Dragend trotzdem weiter.
OSD_PAKET="$SRC_DIR/frontend/fe/osd_paket.py"
if [ -f "$OSD_PAKET" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$OSD_PAKET" frage --quelle "$SRC_DIR" --wurzel "/media/fat" || true
fi

# --- Installieren ---
echo "Installiere nach $FRONTEND_DIR und $SCRIPTS_DIR..."
mkdir -p "$FRONTEND_DIR" "$SCRIPTS_DIR" "$FRONTEND_DIR/music"

cp -f "$SRC_DIR"/frontend/*.py "$FRONTEND_DIR/" 2>/dev/null || true
cp -f "$SRC_DIR"/frontend/*.sh "$FRONTEND_DIR/" 2>/dev/null || true
cp -f "$SRC_DIR"/frontend/*.html "$FRONTEND_DIR/" 2>/dev/null || true
# ERGAENZT (Build 161): LATEST_BUILD.json GEZIELT mitkopieren.
#
# Die Kopierzeilen darueber nehmen *.py, *.sh und *.html - JSON war
# nie dabei. Auf dem Geraet des Nutzers stand deshalb monatelang die
# Build-Nummer 153, waehrend laengst Build 159 lief. Das hat bei
# einer Fehlersuche eine komplette Rueckfrage-Runde gekostet: die
# Datei sah aus wie eine Auskunft ueber den installierten Stand und
# war keine.
#
# BEWUSST NUR DIESE EINE DATEI, kein "*.json": im selben Ordner
# liegen zur Laufzeit erzeugte JSON-Dateien des Nutzers
# (games_cache.json, stream_config.json, keymap_custom.json). Ein
# pauschales Muster wuerde die eines Tages mit ueberschreiben, wenn
# jemand eine gleichnamige Datei ins Repo legt.
#
# Rein informativ - der Update-Hinweis im Frontend vergleicht gegen
# eine eigene Zustandsdatei, nicht gegen diese hier. Sie soll nur
# ehrlich sagen, was installiert ist.
cp -f "$SRC_DIR/frontend/LATEST_BUILD.json" "$FRONTEND_DIR/" 2>/dev/null || true
if [ -d "$SRC_DIR/frontend/sysart" ]; then
    # NUR fehlende Dateien ergaenzen (kein Ueberschreiben!) - sonst
    # wuerden eigene, per Hand ersetzte Logos bei jedem erneuten Lauf
    # wieder auf die Standard-Bilder aus dem Repo zurueckgesetzt.
    mkdir -p "$FRONTEND_DIR/sysart"
    cp -rn "$SRC_DIR/frontend/sysart/." "$FRONTEND_DIR/sysart/" 2>/dev/null || true
    # BUGFIX (Nutzer-Rueckmeldung: "immer noch das alte Zufalls-Zock-
    # Bild, auch nach Update UND Install"): genau das "nicht
    # ueberschreiben"-Prinzip direkt oberhalb war die Ursache -
    # ZUFALLSZOCK.art existierte schon lange (altes Platzhalterbild), ein neues
    # mitgeliefertes Bild kam dadurch NIE an, egal wie oft
    # Update/Install liefen. Fuer eine kurze, bewusst gepflegte Liste
    # von Dateien wird deshalb HIER gezielt trotzdem ueberschrieben.
    # EHRLICH DOKUMENTIERTE EINSCHRAENKUNG: hat ein Nutzer genau eine
    # dieser Dateien zwischenzeitlich SELBST durch eigenes Artwork
    # ersetzt, geht das bei einem zukuenftigen Update wieder verloren -
    # es gibt keinen zuverlaessigen Weg, "noch der alte Standard" von
    # "bewusst vom Nutzer ersetzt" zu unterscheiden, ohne dafuer einen
    # eigenen Fingerabdruck pro Datei zu speichern. Deshalb bewusst nur
    # eine sehr kurze, namentlich genannte Liste, kein genereller
    # Rueckfall auf "immer ueberschreiben" - der Schutz fuer ALLE
    # ANDEREN sysart-Dateien (echte Nutzer-Anpassungen) bleibt
    # unveraendert bestehen.
    # NEU (Build 100, Nutzerfrage: "muss ich die alten haendisch
    # loeschen, oder werden die alten ueberschrieben?").
    #
    # DIE ANTWORT WAR: NEIN, sie wurden NICHT ueberschrieben - und genau
    # das war ein Fehler. Das "cp -rn" direkt darueber ergaenzt nur
    # FEHLENDE Dateien, damit eigenes Artwork bei einem erneuten Lauf
    # nicht verlorengeht. Richtig gedacht fuer einzelne Bilder - aber
    # mit Build 99/100 wurden ALLE 57 Kategorie-Logos auf einen neuen,
    # einheitlichen Abzeichen-Stil umgestellt. Von denen waeren 42 nie
    # auf der Karte angekommen, weil unter demselben Namen schon ein
    # altes Logo lag. Dieselbe Falle, die es bei ZUFALLSZOCK.art schon einmal
    # gab ("immer noch das alte Zufalls-Zock-Bild, auch nach Update UND
    # Install") - nur diesmal 42-fach.
    #
    # Loesung: eine EINMALIGE, versionsgesteuerte Ersetzung. Fehlt die
    # Marke, wird der komplette Satz einmal ueberschrieben und die Marke
    # gesetzt. Ab dann gilt wieder "vorhandene behalten" - wer danach
    # ein Abzeichen durch eigenes Artwork ersetzt, behaelt es bei jedem
    # weiteren Lauf.
    _MARKE="$FRONTEND_DIR/sysart/.abzeichen_v1"
    if [ ! -f "$_MARKE" ]; then
        cp -f "$SRC_DIR/frontend/sysart/"*.art "$FRONTEND_DIR/sysart/" 2>/dev/null || true
        # Vier Dateien, die kein Codepfad mehr laedt: Ueberbleibsel der
        # Vollbild-Hintergruende, die mit Build 87 entfallen sind
        # (zusammen 1,7 MB). Ein Kopiervorgang kann sie nicht entfernen -
        # nur ein ausdrueckliches Loeschen.
        rm -f "$FRONTEND_DIR/sysart/SMW_HACKS_1920x1080.art" \
              "$FRONTEND_DIR/sysart/SMW_HACKS_320x240.art" \
              "$FRONTEND_DIR/sysart/SNES_ALTTP_TRACKER_1920x1080.art" \
              "$FRONTEND_DIR/sysart/SNES_ALTTP_TRACKER_320x240.art" 2>/dev/null
        : > "$_MARKE" 2>/dev/null || true
    fi
    for _f in ZUFALLSZOCK.art; do
        if [ -f "$SRC_DIR/frontend/sysart/$_f" ]; then
            cp -f "$SRC_DIR/frontend/sysart/$_f" "$FRONTEND_DIR/sysart/$_f" 2>/dev/null
        fi
    done
fi
# BUILD 314: der zweite Satz Kategoriebilder - Geraetefotos statt
# Abzeichen, benutzt von den drei neuen Hauptseiten (Kachelwand,
# Dashboard, Karussell).
#
# NUR FEHLENDE ERGAENZEN, und diesmal ohne die einmalige
# Komplett-Ersetzung daneben: der Ordner ist neu, es kann dort nichts
# Altes liegen, das ueberschrieben werden muesste. Die Falle von Build
# 100 (42 Logos kamen nie an, weil gleichnamige schon dalagen) kann
# hier also gar nicht erst zuschnappen - und wer eigene Fotos
# hineinlegt, behaelt sie ab dem ersten Lauf.
if [ -d "$SRC_DIR/frontend/sysart_foto" ]; then
    mkdir -p "$FRONTEND_DIR/sysart_foto"
    cp -rn "$SRC_DIR/frontend/sysart_foto/." "$FRONTEND_DIR/sysart_foto/" 2>/dev/null || true
fi
# Build 499: die eckigen Kacheln der Hauptseite. MIT Ueberschreiben, eigene
# Abzeichen liegen in sysart/ und gehen vor (fe/kacheln.py).
if [ -d "$SRC_DIR/frontend/sysart/eckig" ]; then
    mkdir -p "$FRONTEND_DIR/sysart/eckig"
    cp -f "$SRC_DIR"/frontend/sysart/eckig/* "$FRONTEND_DIR/sysart/eckig/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/sfx_source" ]; then
    mkdir -p "$FRONTEND_DIR/sfx_source"
    cp -rn "$SRC_DIR/frontend/sfx_source/." "$FRONTEND_DIR/sfx_source/" 2>/dev/null || true
fi
# Build 472: die Ladebildschirme im Stil des Systems. MIT Ueberschreiben:
# sie gehoeren zum Programm (fe/ladeszene.py liest genau diese Fassung).
if [ -d "$SRC_DIR/frontend/ladeszenen" ]; then
    mkdir -p "$FRONTEND_DIR/ladeszenen"
    cp -f "$SRC_DIR"/frontend/ladeszenen/*.bin "$FRONTEND_DIR/ladeszenen/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/sfx" ]; then
    # NEU (Nutzerwunsch: eigene MP3-Sounds je Geheimnis/Theme) - direkt
    # abspielbereite Klaenge fuer play_sfx()/_play_ducked_sfx(). Gleiches
    # "nicht ueberschreiben"-Prinzip wie bei sysart/sfx_source oben.
    mkdir -p "$FRONTEND_DIR/sfx"
    cp -rn "$SRC_DIR/frontend/sfx/." "$FRONTEND_DIR/sfx/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/boot_logo" ]; then
    mkdir -p "$FRONTEND_DIR/boot_logo"
    cp -rn "$SRC_DIR/frontend/boot_logo/." "$FRONTEND_DIR/boot_logo/" 2>/dev/null || true
fi
# fe/-Paket (modulare Logik, nur bei der modularen Variante vorhanden) -
# komplettes Verzeichnis, MIT Ueberschreiben (Code-Update). Fehlt es bei
# einer modularen Installation, bricht der Start mit "ModuleNotFoundError:
# No module named 'fe'" ab - genau das Problem, das ohne diesen Block
# hier entstehen wuerde.
if [ -d "$SRC_DIR/frontend/fe" ]; then
    mkdir -p "$FRONTEND_DIR/fe"
    cp -f "$SRC_DIR"/frontend/fe/*.py "$FRONTEND_DIR/fe/" 2>/dev/null || true
fi
# Build 362: frontend.py einmal vorab uebersetzen. Der Schnellstart
# (dragend_frontend.py) laedt es dann schon beim ersten Einschalten nach
# der Installation aus dem Zwischenspeicher. Schlaegt es fehl, uebersetzt
# Python beim Start selbst - wie bisher. Nie ein Abbruch.
if [ -f "$FRONTEND_DIR/frontend.py" ]; then
    echo "Uebersetze frontend.py vorab (bis zu einer halben Minute) ..."
    python3 -c "import py_compile,sys; py_compile.compile(sys.argv[1], doraise=True)" \
        "$FRONTEND_DIR/frontend.py" >/dev/null 2>&1 || true
    # Build 453: auch die Module in fe/. Das Kopieren macht ihren
    # Zwischenspeicher ungueltig, und bisher uebersetzte sie erst der erste
    # Start nach dem Update - auf dem Geraet gemessen: 7,5 statt 1,1 s.
    python3 -m compileall -q "$FRONTEND_DIR/fe" >/dev/null 2>&1 || true
fi
# NEU (Build 153): die C-Bibliothek, falls im Paket. Sie ist eine reine
# Beschleunigung - fehlt sie, rechnet das Frontend wie bisher in Python
# weiter (siehe _lib_laden() in fe/art.py). Deshalb bewusst OHNE
# Fehlerabbruch, wenn sie nicht da ist.
if [ -f "$SRC_DIR/frontend/libdragend.so" ]; then
    cp -f "$SRC_DIR/frontend/libdragend.so" "$FRONTEND_DIR/" 2>/dev/null || true
fi
# Die Hilfsskripte NICHT mit "cp" ueberschreiben, sondern daneben
# schreiben und umbenennen.
#
# WARUM (Build 187, gemeldet von einem Nutzer beim Installieren):
#
#     Frontend_Install.sh: line 302: syntax error near unexpected token `fi'
#
# In diesem Ordner liegt das Skript, das GERADE LAEUFT. Bash liest ein
# Skript nicht auf einmal ein, sondern haeppchenweise, und merkt sich
# dabei seine Byte-Position in der Datei. "cp -f" schreibt in DIESELBE
# Datei - derselbe Inode - und damit steht unter der gemerkten Position
# ploetzlich anderer Inhalt. Bash liest mitten in einen Befehl hinein
# und bricht mit einem Syntaxfehler ab, dessen Zeilennummer nichts
# bedeutet.
#
# Dass es nur manchmal auftritt, passt genau dazu: es haengt daran, ob
# sich die Datei an der gerade gelesenen Stelle ueberhaupt unterscheidet.
#
# "mv" tauscht dagegen nur den Verzeichniseintrag. Der laufende Bash
# behaelt seinen geoeffneten Inode und liest ihn unbeschadet zu Ende -
# er arbeitet mit der alten Fassung weiter, und das ist genau richtig:
# die neue gilt ab dem naechsten Aufruf.
for _s in "$SRC_DIR"/Scripts/*.sh; do
    [ -f "$_s" ] || continue
    _ziel="$SCRIPTS_DIR/$(basename "$_s")"
    cp -f "$_s" "$_ziel.__neu__" 2>/dev/null \
        && mv -f "$_ziel.__neu__" "$_ziel" 2>/dev/null \
        || rm -f "$_ziel.__neu__" 2>/dev/null
done
# Sicherheitsnetz gegen Windows-Zeilenenden (CRLF): sonst scheitert bash
# mit "syntax error near unexpected token" an den \r.
#
# NUR UNSERE EIGENEN DATEIEN (Build 456, GitHub Issue 2). Bis Build 455
# lief das ueber JEDE .sh in Scripts/. Dort liegen aber auch uebersetzte
# Programme anderer, die nur so heissen (gamesmenu.sh, remote.sh,
# zaparoo.sh) - ohne ihre 0x0D-Bytes waren sie zerstoert.
for _q in "$SRC_DIR"/frontend/*.sh "$SRC_DIR"/Scripts/*.sh; do
    [ -f "$_q" ] || continue
    case "$(basename "$(dirname "$_q")")" in
        Scripts) s="$SCRIPTS_DIR/$(basename "$_q")" ;;
        *)       s="$FRONTEND_DIR/$(basename "$_q")" ;;
    esac
    [ "$(head -c 2 "$s" 2>/dev/null)" = "#!" ] || continue
    tr -d '\r' < "$s" > "$s.__nl__" 2>/dev/null && mv "$s.__nl__" "$s" 2>/dev/null || true
    # Auf exFAT/FAT32 ohne Wirkung, das ist ok
    chmod +x "$s" 2>/dev/null || true
done

# --- Autostart einrichten (nur falls noch nicht vorhanden) ---
STARTUP_FILE="/media/fat/linux/user-startup.sh"
STARTUP_LINE="$FRONTEND_DIR/frontend_boot.sh &"
if [ -f "$STARTUP_FILE" ] && grep -qF "frontend_boot.sh" "$STARTUP_FILE"; then
    echo "Autostart bereits eingerichtet, wird nicht doppelt eingetragen."
else
    echo "$STARTUP_LINE" >> "$STARTUP_FILE"
    echo "Autostart eingerichtet."
fi

# --- Build 467: das Dragend-OSD einrichten oder aktualisieren ---
# Nur wenn es gewaehlt wurde oder schon da ist, sonst passiert hier nichts.
if [ -f "$OSD_PAKET" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$OSD_PAKET" anwenden --quelle "$SRC_DIR" --wurzel "/media/fat" || true
fi

# --- Reste des alten F4-Schnellstarts entfernen ---
# AUFRAEUMEN (Build 77, Nutzerwunsch: "F4 kann raus komplett, auch der
# Schalter unter System, weil die Funktion ja nicht geht"). Hier wurde
# frueher eine Startzeile fuer den F4-Waechter in user-startup.sh
# eingetragen. Den Waechter gibt es nicht mehr - bestehende
# Installationen muessen den Rest deshalb AKTIV loswerden, sonst
# versucht user-startup.sh bei jedem Boot eine Datei zu starten, die
# nicht mehr existiert.
if [ -f /tmp/f4_hotkey.lock ]; then
    F4_PID=$(cat /tmp/f4_hotkey.lock 2>/dev/null)
    if [ -n "$F4_PID" ] && kill -0 "$F4_PID" 2>/dev/null; then
        kill "$F4_PID" 2>/dev/null
        echo "Alten F4-Waechter beendet (PID $F4_PID)."
    fi
    rm -f /tmp/f4_hotkey.lock
fi
if [ -f "$STARTUP_FILE" ] && grep -qF "f4_hotkey.sh" "$STARTUP_FILE"; then
    grep -v "f4_hotkey.sh" "$STARTUP_FILE" > "$STARTUP_FILE.tmp" 2>/dev/null \
        && mv "$STARTUP_FILE.tmp" "$STARTUP_FILE"
    echo "Alten F4-Eintrag aus user-startup.sh entfernt."
fi
rm -f "$FRONTEND_DIR/f4_hotkey.py" "$FRONTEND_DIR/f4_hotkey.sh" \
      "$FRONTEND_DIR/f4_hotkey"

# BUILD 340: Dateien unter alten Namen entfernen (Nutzerwunsch: der alte
# Name des Zufalls-Zocks und ein entferntes Bootlogo sollen nirgends mehr
# auftauchen). Die Namen sind bewusst zusammengesetzt. Die gespielt-Liste
# benennt das Frontend selbst um (mister_zufallszock.py) - hier wird nur
# entfernt, was mitgeliefert war.
_ALT=$(printf '%s%s' w ot)
_ALT_GROSS=$(printf '%s%s' W OT)
rm -f "$FRONTEND_DIR/sysart/$_ALT_GROSS.art" \
      "$FRONTEND_DIR/mister_$_ALT.py" \
      "$FRONTEND_DIR/__pycache__/mister_$_ALT."*.pyc \
      "$FRONTEND_DIR/${_ALT}_games_sample.csv" \
      "$FRONTEND_DIR/${_ALT}_aliases_sample.json" \
      "$FRONTEND_DIR/boot_logo/$(printf '%s%s' denn sen86)_logo.art" 2>/dev/null

# BUGFIX (Nutzer-Rueckmeldung, Screenshot: "shell-init: error retrieving
# current directory: getcwd: cannot access parent directories: No such
# file or directory" erscheint einmal kurz vor "Frontend-Update wird
# angewendet..." - lief danach aber trotzdem normal weiter): dieses
# Skript wechselt ganz oben per "cd $TMP_DIR" in den Download-Ordner und
# bleibt seitdem dort - das "rm -rf $TMP_DIR" direkt hier drunter loescht
# also GENAU das Verzeichnis, in dem die Shell gerade selbst steht. Bash
# haelt das eigene Arbeitsverzeichnis danach noch fuer den Rest DIESES
# Skripts intern gecached (harmlos), aber der gleich folgende
# "exec bash $UPDATE_SCRIPT" startet einen NEUEN Bash-Prozess, dessen
# Start-Routine das (jetzt geloeschte) Arbeitsverzeichnis frisch per
# getcwd() ermitteln will - genau das schlaegt fehl und gibt die kurze,
# aber harmlose Fehlermeldung aus. Fix: VOR dem Loeschen zurueck in ein
# garantiert weiterhin existierendes Verzeichnis wechseln.
cd "$SCRIPTS_DIR" 2>/dev/null || cd / 2>/dev/null || true
rm -rf "$TMP_DIR"

echo ""
if command -v mpg123 >/dev/null 2>&1; then
    echo "mpg123 gefunden:  Hintergrundmusik ist nutzbar"
else
    echo "mpg123 fehlt:     Frontend laeuft normal, nur ohne Musik"
    echo "                  mpg123 gehoert eigentlich zur MiSTer-Firmware"
    echo "                  selbst (kein separates Paket) - falls es fehlt,"
    echo "                  hilft meist ein einmaliges 'Update All' im"
    echo "                  MiSTer-OSD (komplette Firmware auf den"
    echo "                  neuesten Stand bringen). Danach per SSH"
    echo "                  pruefen:  which mpg123"
fi

echo ""
echo "=== Installation abgeschlossen ==="
echo "=== Installation complete ==="
echo ""
echo "Boxart und Musik sind noch leer - sobald das Frontend laeuft,"
echo "im System-Menue \"Rescan\"/Boxart-Download nutzen, oder per SSH"
echo "siehe README_DE.md auf GitHub (dragrem2k-coder/mister-frontend)."
echo "Box art and music are still empty - once the frontend runs, use"
echo "System -> Covers & game data -> Download covers (README.md on GitHub)."
echo ""

UPDATE_SCRIPT="$SCRIPTS_DIR/Frontend_Update.sh"
if [ -x "$UPDATE_SCRIPT" ] || [ -f "$UPDATE_SCRIPT" ]; then
    # NEU (siehe ausfuehrliche Begruendung im Kopfkommentar): startet
    # den frisch installierten Code JETZT, ohne manuellen Eingriff -
    # exec statt Aufruf, damit diese Shell durch Frontend_Update.sh
    # ERSETZT wird (nicht als Kindprozess daneben haengen bleibt).
    #
    # GEAENDERT (Nutzer-Rueckmeldung: "sollten wir nach der Installation
    # einen Hardreset/kompletten Neustart machen lassen?" - bestaetigt,
    # gilt bewusst fuer diesen Weg genauso wie fuer den manuellen ueber
    # das Scripts-Menue): Frontend_Update.sh beendet hier nicht mehr nur
    # den alten Prozess und startet direkt einen neuen, sondern schliesst
    # danach mit einem kompletten MiSTer-Neustart ab (sync; reboot) -
    # diese Shell (und mit ihr das gesamte OSD-Skriptfenster) kehrt also
    # NICHT mehr zurueck, sondern der MiSTer bootet gleich frisch neu
    # hoch. pause_before_exit hier bewusst VOR dem exec, mit eigenem
    # Text, der das auch ankuendigt - eine Wartemeldung DANACH wuerde
    # nie mehr angezeigt.
    echo "Frontend wird jetzt installiert, danach startet der MiSTer"
    echo "automatisch komplett neu (Hardreset), damit alle Aenderungen"
    echo "sicher greifen..."
    echo "The frontend is being installed, then the MiSTer restarts by"
    echo "itself so that everything takes effect ..."
    # Build 486 (Nutzer: "auf einmal war ich im unseren osd und nix mehr
    # passierte"): Hier wartete der Installer ohne Ende auf eine Taste. Lag
    # etwas darueber, sah man das nicht. Alles ist kopiert, zu entscheiden
    # gibt es nichts mehr, also geht es nach 20 Sekunden von selbst weiter.
    echo "Weiter mit einer Taste, sonst in 20 Sekunden von selbst."
    pause_before_exit "Press any key, or wait 20 seconds ..." 20
    exec bash "$UPDATE_SCRIPT"
fi

# Fallback (sollte praktisch nie eintreten - Frontend_Update.sh gehoert
# seit Langem zum Repo und wurde oben gerade erst mit installiert):
# ohne diese Datei bleibt nur der bisherige Hinweis auf den naechsten
# manuellen Neustart, statt das Skript mit einem unklaren Fehler
# abbrechen zu lassen.
echo "Hinweis: Frontend_Update.sh wurde nicht gefunden - bitte den"
echo "MiSTer einmal manuell neu starten, damit die installierten"
echo "Aenderungen wirksam werden."
echo "Please restart the MiSTer once so that the installation takes effect."
pause_before_exit
