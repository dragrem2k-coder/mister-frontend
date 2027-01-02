#!/bin/bash
# ============================================================
# MiSTer Custom Frontend - automatische Installation
#
# Fuer Leute ohne Vorkenntnisse: laedt den kompletten Build direkt
# von GitHub, kopiert alles an die richtige Stelle und richtet den
# Autostart ein - EIN Befehl statt vieler manueller WinSCP-Schritte.
#
# Aufruf (per SSH auf dem MiSTer):
#
#   curl -Ls https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install_Remote.sh | bash
#
# oder, falls curl nicht vorhanden ist:
#
#   wget -qO- https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install_Remote.sh | bash
#
# Kann jederzeit erneut ausgefuehrt werden (z.B. fuer ein Update) -
# vorhandene eigene Daten (Musik, heruntergeladene Boxart, Einstell-
# ungen) werden NICHT angetastet, nur die Programmdateien ersetzt.
#
# NEU: diese Datei hiess bis einschliesslich Build 2026-08-24-5
# "install.sh" - jetzt umbenannt, siehe Kopfkommentar in
# Frontend_Install.sh fuer die Begruendung (einheitliches
# "Frontend_"-Praefix fuer alle eigenen Scripts).
# ============================================================

set -e

REPO_ZIP="https://github.com/dragrem2k-coder/mister-frontend/archive/refs/heads/main.zip"
FRONTEND_DIR="/media/fat/frontend"
SCRIPTS_DIR="/media/fat/Scripts"
TMP_DIR="/tmp/frontend_install_$$"
LOCKFILE="/tmp/frontend.lock"

echo "=== MiSTer Custom Frontend - Installation ==="
echo ""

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

# --- Download-Werkzeug pruefen ---
if command -v curl >/dev/null 2>&1; then
    TOOL=curl
elif command -v wget >/dev/null 2>&1; then
    TOOL=wget
else
    echo "FEHLER: Weder curl noch wget gefunden."
    echo "Bitte die Dateien stattdessen manuell per WinSCP kopieren -"
    echo "siehe README_DE.md, Abschnitt Installieren."
    echo "ERROR: neither curl nor wget found - see README.md, section Install."
    exit 1
fi

# --- Laufende Instanz sauber beenden (falls vorhanden) ---
# BUGFIX (siehe Scripts/Frontend_Install.sh fuer die ausfuehrliche
# Begruendung - identisches Problem, UND identische Korrektur noetig):
# run_script() im Frontend startet nicht direkt dieses Skript, sondern
# eine "Wrapper-Bash" (Bildschirm-Reset, danach Exit-Code-Anzeige +
# "Taste druecken"), die ERST DANACH per "bash \"\$0\" \"\$@\"" eine
# ZWEITE, innere Bash startet, die dieses Skript ausfuehrt. $PPID zeigt
# deshalb auf die WRAPPER-Bash, nicht auf das Frontend selbst - ein
# einfacher Vergleich gegen $PPID allein reicht nicht. Der GROSSVATER-
# Prozess (Elternteil der Wrapper-Bash) ist das eigentliche Frontend -
# ueber /proc/$PPID/stat ermittelt (Feld 4 = PPID jenes Prozesses).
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
cd "$TMP_DIR"
echo "Lade aktuellen Build herunter..."

# BUGFIX (siehe Scripts/Frontend_Install.sh fuer die ausfuehrliche
# Begruendung - identisches Risiko: keiner der Download-Versuche hatte
# bislang ein Zeitlimit, ein haengendes Netzwerk wuerde das Skript
# unbegrenzt warten lassen)
download_ok=0
if dragend_laden "$REPO_ZIP" build.zip; then
    download_ok=1
fi

if [ "$download_ok" != "1" ]; then
    echo ""
    echo "FEHLER: Download auch im zweiten Versuch fehlgeschlagen."
    if [ -f dl_err2.txt ]; then
        echo "----------------------------------------"
        cat dl_err2.txt
        echo "----------------------------------------"
    fi
    echo ""
    echo "Naechste Schritte zum Selbst-Pruefen:"
    echo "  1. Internetzugang testen:   ping -c 2 github.com"
    echo "  2. Direkter Testaufruf:     $TOOL -v \"$REPO_ZIP\""
    echo "  3. Falls beides fehlschlaegt: Dateien stattdessen manuell"
    echo "     per WinSCP kopieren, siehe README_DE.md (Installieren)."
    echo "  (English: copy the files by hand, see README.md, Install.)"
    rm -rf "$TMP_DIR"
    exit 1
fi
echo "Download erfolgreich."

echo "Entpacke..."
if command -v unzip >/dev/null 2>&1; then
    unzip -q build.zip
else
    echo "FEHLER: unzip nicht gefunden - kann das Archiv nicht entpacken."
    rm -rf "$TMP_DIR"
    exit 1
fi

SRC_DIR=$(find . -maxdepth 1 -type d -name "mister-frontend-*" | head -1)
if [ -z "$SRC_DIR" ] || [ ! -d "$SRC_DIR/frontend" ]; then
    echo "FEHLER: Entpackte Struktur sieht nicht wie erwartet aus."
    rm -rf "$TMP_DIR"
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
    python3 "$OSD_PAKET" frage --quelle "$SRC_DIR" --wurzel "/media/fat" < /dev/null || true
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
    # (z.B. fuer ein Update) wieder auf die Standard-Bilder aus dem
    # Repo zurueckgesetzt.
    mkdir -p "$FRONTEND_DIR/sysart"
    cp -rn "$SRC_DIR/frontend/sysart/." "$FRONTEND_DIR/sysart/" 2>/dev/null || true
    # BUGFIX (Nutzer-Rueckmeldung: "immer noch das alte Zufalls-Zock-
    # Bild, auch nach Update UND Install") - gleicher Fix wie in
    # Frontend_Install.sh, siehe dortiger ausfuehrlicher Kommentar:
    # das "nicht ueberschreiben"-Prinzip direkt oberhalb verhinderte,
    # dass ein neues mitgeliefertes Standardbild jemals ankam, wenn
    # unter demselben Namen schon irgendeine (auch eine sehr alte)
    # Datei vorlag. Kurze, bewusst gepflegte Ausnahmeliste, die
    # trotzdem ueberschrieben wird - EHRLICH DOKUMENTIERTE
    # EINSCHRAENKUNG: geht bei einer zwischenzeitlich selbst ersetzten
    # Datei aus dieser Liste beim naechsten Update verloren, siehe
    # Frontend_Install.sh fuer die volle Begruendung. Der Schutz fuer
    # alle anderen sysart-Dateien bleibt unveraendert bestehen.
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
# Build 499: die Geraetefotos fehlten hier bisher, dazu die eckigen Kacheln der
# Hauptseite. Die Kacheln MIT Ueberschreiben, eigene Abzeichen liegen in
# sysart/ und gehen vor (fe/kacheln.py).
if [ -d "$SRC_DIR/frontend/sysart_foto" ]; then
    mkdir -p "$FRONTEND_DIR/sysart_foto"
    cp -rn "$SRC_DIR/frontend/sysart_foto/." "$FRONTEND_DIR/sysart_foto/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/sysart/eckig" ]; then
    mkdir -p "$FRONTEND_DIR/sysart/eckig"
    cp -f "$SRC_DIR"/frontend/sysart/eckig/* "$FRONTEND_DIR/sysart/eckig/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/sfx_source" ]; then
    # Quelldatei(en) fuer echte (statt prozedural erzeugte) SFX-Klaenge
    # (z.B. achievement.wav) - gleiches "nicht ueberschreiben"-Prinzip
    # wie bei sysart oben, falls jemand eine eigene Datei eingesetzt hat.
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
    # NEU (Nutzerwunsch: eigene MP3-Sounds je Geheimnis/Theme statt der
    # prozedural erzeugten Ersatztoene) - direkt abspielbereite Klaenge
    # fuer play_sfx()/_play_ducked_sfx() (SFX_DIR = .../frontend/sfx).
    # Gleiches "nicht ueberschreiben"-Prinzip wie bei sysart/sfx_source
    # oben, falls jemand eine eigene Sound-Datei mit demselben Namen
    # hinterlegt hat.
    mkdir -p "$FRONTEND_DIR/sfx"
    cp -rn "$SRC_DIR/frontend/sfx/." "$FRONTEND_DIR/sfx/" 2>/dev/null || true
fi
if [ -d "$SRC_DIR/frontend/boot_logo" ]; then
    # Boot-Logo (dragend_logo.art) - gleiches Prinzip, eigene Datei
    # wird nicht ueberschrieben.
    mkdir -p "$FRONTEND_DIR/boot_logo"
    cp -rn "$SRC_DIR/frontend/boot_logo/." "$FRONTEND_DIR/boot_logo/" 2>/dev/null || true
fi
# fe/-Paket (modulare Logik, nur bei der modularen Variante vorhanden) -
# komplettes Verzeichnis, MIT Ueberschreiben (Code-Update, nicht
# nutzer-anpassbar wie sysart/). Fehlt es bei einer modularen
# Installation, bricht der Start mit "ModuleNotFoundError: No module
# named 'fe'" ab - genau das Problem, das ohne diesen Block hier
# entstehen wuerde.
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
    python3 "$OSD_PAKET" anwenden --quelle "$SRC_DIR" --wurzel "/media/fat" < /dev/null || true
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
rm -f "$FRONTEND_DIR/f4_hotkey.py" "$FRONTEND_DIR/f4_hotkey.sh" "$FRONTEND_DIR/f4_hotkey"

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

# BUGFIX (gleiche Ursache wie in Frontend_Install.sh, siehe dortiger
# ausfuehrlicher Kommentar): "cd $TMP_DIR" ganz oben laesst die Shell in
# genau dem Ordner stehen, der hier geloescht wird - ohne ein "cd" davor
# koennte ein spaeter noch hinzugefuegter Folgebefehl (neuer Bash-
# Prozess, siehe dort) mit "shell-init: error retrieving current
# directory" scheitern. Hier aktuell noch harmlos (kein weiterer
# Prozess-Start danach), aber aus Konsistenz-/Sicherheitsgruenden
# genauso behoben.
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
echo "=== Fertig! ==="
echo ""
echo "Das Frontend startet automatisch beim naechsten MiSTer-Neustart."
echo "Jetzt sofort testen, ohne neu zu starten:"
echo "  python3 $FRONTEND_DIR/frontend.py"
echo ""
echo "Boxart und Musik sind noch leer - siehe README_DE.md auf"
echo "https://github.com/dragrem2k-coder/mister-frontend fuer die"
echo "naechsten Schritte (Boxart laden, Musik hinzufuegen usw.)."
