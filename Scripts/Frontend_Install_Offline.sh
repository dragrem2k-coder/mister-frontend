#!/bin/bash
# ============================================================
# MiSTer Custom Frontend - Installation OHNE Internet
#
# Installiert aus dem bereits heruntergeladenen Paket heraus.
# Gegenstueck zu Frontend_Install_Remote.sh, das den Build frisch von
# GitHub laedt:
#
#   Frontend_Install_Remote.sh   braucht Internet auf dem MiSTer, holt
#                                 immer die neueste Fassung von GitHub
#   Frontend_Install_Offline.sh  braucht KEIN Internet, nimmt genau
#                                 die Dateien aus diesem Paket (dieser
#                                 Ordner)
#
# Sinnvoll, wenn der MiSTer nicht am Netz haengt, wenn eine
# bestimmte (z.B. getestete) Fassung installiert werden soll oder
# wenn der Download an alten SSL-Zertifikaten scheitert.
#
# Aufruf: das Paket per WinSCP auf den MiSTer kopieren, dann
# per SSH oder aus dem OSD unter "Scripts":
#
#     ./Frontend_Install_Offline.sh
#
# Ohne Rueckfragen:
#     ./Frontend_Install_Offline.sh --yes                # Autostart an, Overlay aus
#     ./Frontend_Install_Offline.sh --yes --stream       # zusaetzlich Overlay an
#     ./Frontend_Install_Offline.sh --yes --no-autostart # ohne Autostart
#     ./Frontend_Install_Offline.sh --yes --osd          # mit dem Dragend-OSD (Beta)
#
# Eine IP-Adresse wird NICHT gebraucht - das Skript laeuft auf dem
# MiSTer selbst und arbeitet nur mit lokalen Pfaden. Die IP fuer OBS
# zeigt es am Ende an.
#
# Erneutes Ausfuehren ist gefahrlos: eigene Boxart, Metadaten, Musik,
# selbst ersetzte System-Logos und Einstellungen bleiben unangetastet,
# die bisherigen Programmdateien werden vorher gesichert.
#
# NEU: diese Datei hiess bis einschliesslich Build 2026-08-24-5
# "install_offline.sh" - jetzt umbenannt, siehe Kopfkommentar in
# Frontend_Install.sh fuer die Begruendung.
# ============================================================

set -u

# Zielpfade (fuer Tests ueberschreibbar)
: "${MISTER_ROOT:=/media/fat}"
FRONTEND_DIR="$MISTER_ROOT/frontend"
SCRIPTS_DIR="$MISTER_ROOT/Scripts"
STARTUP="$MISTER_ROOT/linux/user-startup.sh"
LOCKFILE="/tmp/frontend.lock"

SELF_DIR="$(cd "$(dirname "$0")" && pwd)"

# Ein Paket-Ordner enthaelt sowohl frontend/frontend.py als auch dieses
# Frontend_Install_Offline.sh daneben - daran laesst er sich zuverlaessig
# vom bereits INSTALLIERTEN Frontend unterscheiden (/media/fat/frontend
# hat kein Frontend_Install_Offline.sh daneben liegen, nur die
# Programmdateien selbst). Erkennt zusaetzlich noch den alten Dateinamen
# "install_offline.sh" (vor dem "Frontend_"-Praefix-Umzug) - so bleibt
# ein bereits vorhandener, noch nicht durchgaengig aktualisierter
# Paketordner ebenfalls zuverlaessig erkennbar.
#
# BUGFIX (Build 140, gemeldet von SuTe): der Marker wurde bisher NUR
# direkt im Paketordner gesucht - im Paket liegt dieses Skript aber in
# Scripts/. Wer es dort startete, wo es liegt
# (MiSTer_Frontend/Scripts/Frontend_Install_Offline.sh), bekam
# "Das Frontend-Paket wurde nicht gefunden" und musste es erst eine
# Ebene hoeher kopieren. _find_src() prueft die Ebene ueber Scripts/
# durchaus - nur hielt _is_pkg() sie nicht fuer ein Paket.
#
# Der Marker zaehlt deshalb jetzt auch in Scripts/. Das allein waere
# aber ein schlimmerer Fehler als der behobene: sobald der Installer
# wie vorgesehen nach /media/fat/Scripts/ kopiert ist (OSD-Aufruf),
# haette MISTER_ROOT SELBST beide Merkmale - frontend/frontend.py (die
# Installation) und Scripts/Frontend_Install_Offline.sh. _find_src()
# testet "$SELF_DIR/.." vor dem echten Paketordner, beim OSD-Start
# also genau /media/fat. Ergebnis waere gewesen: das Skript kopiert die
# vorhandene Installation ueber sich selbst, meldet "Fertig." und
# aktualisiert nichts. Nachgestellt und bestaetigt, siehe
# tools/test_offline_installer.sh.
#
# Deshalb die Ausnahme zuerst: der Zielort ist nie das Paket.
_is_pkg() {
    case "$(cd "$1" 2>/dev/null && pwd)" in
        "$MISTER_ROOT") return 1 ;;
    esac
    [ -f "$1/frontend/frontend.py" ] || return 1
    [ -f "$1/Frontend_Install_Offline.sh" ] || [ -f "$1/install_offline.sh" ] \
        || [ -f "$1/Scripts/Frontend_Install_Offline.sh" ] \
        || [ -f "$1/Scripts/install_offline.sh" ]
}

# Quellpaket robust finden - egal ob dieses Skript aus dem Paketordner
# selbst, aus dessen Scripts/-Unterordner oder als Kopie in
# /media/fat/Scripts/ (OSD-Aufruf) gestartet wurde:
_find_src() {
    local d
    for d in "$SELF_DIR" "$SELF_DIR/.." \
             "$MISTER_ROOT"/MiSTer_Frontend* \
             "$MISTER_ROOT"/mister-frontend* \
             "$MISTER_ROOT"/*[Ff]rontend*; do
        [ -d "$d" ] || continue
        if _is_pkg "$d"; then (cd "$d" && pwd); return 0; fi
    done
    return 1
}
SRC="$(_find_src)" || SRC=""

WANT_AUTOSTART=1
WANT_STREAM=0
WANT_OSD=0
ASSUME_YES=0

for arg in "$@"; do
    case "$arg" in
        --yes|-y)        ASSUME_YES=1 ;;
        --stream)        WANT_STREAM=1 ;;
        --no-stream)     WANT_STREAM=0 ;;
        --autostart)     WANT_AUTOSTART=1 ;;
        --no-autostart)  WANT_AUTOSTART=0 ;;
        --osd)           WANT_OSD=1 ;;
        --help|-h)
            sed -n '2,43p' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *) echo "Unbekannte Option: $arg (--help fuer Hilfe)"; exit 1 ;;
    esac
done

say()  { echo "$*"; }
step() { echo; echo "--- $* ---"; }

# ------------------------------------------------------------
# 0. Vorpruefungen
# ------------------------------------------------------------
say "============================================"
say " MiSTer Custom Frontend - Installation"
say " (offline, aus diesem Paket)"
say "============================================"

if [ -z "$SRC" ]; then
    echo "FEHLER: Das Frontend-Paket wurde nicht gefunden (gesucht wird ein"
    echo "Ordner mit 'frontend/frontend.py' UND 'Frontend_Install_Offline.sh' darin)."
    echo
    echo "Bitte den ENTPACKTEN Paketordner als Ganzes auf die SD-Karte"
    echo "kopieren - z.B. nach /media/fat/MiSTer_Frontend/ - und dieses"
    echo "Skript daraus starten (per SSH oder aus dem OSD unter Scripts)."
    exit 1
fi

if [ ! -d "$MISTER_ROOT" ]; then
    echo "FEHLER: '$MISTER_ROOT' existiert nicht."
    echo "Laeuft dieses Skript wirklich auf dem MiSTer?"
    exit 1
fi

PYBIN=""
for c in /usr/bin/python3 python3; do
    if command -v "$c" >/dev/null 2>&1; then PYBIN="$c"; break; fi
done
if [ -z "$PYBIN" ]; then
    echo "FEHLER: python3 nicht gefunden - das Frontend braucht es."
    exit 1
fi
say "Python gefunden:  $($PYBIN --version 2>&1)"

if command -v mpg123 >/dev/null 2>&1; then
    say "mpg123 gefunden:  Hintergrundmusik ist nutzbar"
else
    say "mpg123 fehlt:     Frontend laeuft normal, nur ohne Musik"
    say "                  mpg123 gehoert eigentlich zur MiSTer-Firmware"
    say "                  selbst (kein separates Paket) - falls es fehlt,"
    say "                  hilft meist ein einmaliges 'Update All' im"
    say "                  MiSTer-OSD (komplette Firmware auf den"
    say "                  neuesten Stand bringen). Danach per SSH"
    say "                  pruefen:  which mpg123"
fi

MODE="Neuinstallation"
[ -f "$FRONTEND_DIR/frontend.py" ] && MODE="Aktualisierung"
say "Modus:            $MODE"

# ------------------------------------------------------------
# 1. Rueckfragen (nur wenn eine Eingabe moeglich ist)
# ------------------------------------------------------------
if [ "$ASSUME_YES" -eq 0 ] && [ -t 0 ]; then
    echo
    read -r -p "Frontend automatisch beim Booten starten? [J/n] " a
    case "$a" in [nN]*) WANT_AUTOSTART=0 ;; esac
    read -r -p "Stream-Overlay fuer OBS mitinstallieren? [j/N] " b
    case "$b" in [jJyY]*) WANT_STREAM=1 ;; esac
fi

# ------------------------------------------------------------
# 2. Laufende Instanz beenden
# BUGFIX (siehe Frontend_Install.sh fuer die ausfuehrliche Begruendung):
# run_script() im Frontend startet nicht direkt dieses Skript, sondern
# eine "Wrapper-Bash", die ERST DANACH eine ZWEITE, innere Bash startet,
# die dieses Skript ausfuehrt. $PPID zeigt deshalb auf die WRAPPER-Bash,
# nicht auf das Frontend selbst - der GROSSVATER-Prozess (Elternteil
# der Wrapper-Bash) ist das eigentliche Frontend.
# ------------------------------------------------------------
# Build 495: laeuft das Skript AUS Dragend, bleibt die Sperrdatei liegen. Sie
# ist Dragends Lebenszeichen: Fehlte sie, hielt das Hauptprogramm des
# Dragend-OSD Dragend in der ersten Minute fuer beendet, blendete sein Menue
# ein, und statt des Updates stand der Login des MiSTer da.
if [ -f "$LOCKFILE" ]; then
    AUS_DRAGEND=0
    step "Laufende Instanz"
    OLD_PID="$(cat "$LOCKFILE" 2>/dev/null)"
    GRANDPARENT_PID=$(cut -d' ' -f4 /proc/$PPID/stat 2>/dev/null)
    if [ -n "$OLD_PID" ] && { [ "$OLD_PID" = "$PPID" ] || [ "$OLD_PID" = "$GRANDPARENT_PID" ]; }; then
        AUS_DRAGEND=1
        say "  Aus dem Frontend-Menue selbst gestartet - ueberspringe"
        say "  das Beenden der 'laufenden Instanz' (waere sie selbst)."
    elif [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
        say "  Beende laufende Instanz (PID $OLD_PID)..."
        kill "$OLD_PID" 2>/dev/null
        i=0
        while [ "$i" -lt 5 ]; do
            kill -0 "$OLD_PID" 2>/dev/null || break
            sleep 1
            i=$((i + 1))
        done
        kill -9 "$OLD_PID" 2>/dev/null
    fi
    [ "$AUS_DRAGEND" = "1" ] || rm -f "$LOCKFILE"
fi

# ------------------------------------------------------------
# 3. Sicherung der bisherigen Programmdateien
# ------------------------------------------------------------
if [ "$MODE" = "Aktualisierung" ]; then
    step "Sicherung der bisherigen Version"
    BACKUP="$FRONTEND_DIR/backup_$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP"
    for f in "$FRONTEND_DIR"/*.py "$FRONTEND_DIR"/*.sh "$FRONTEND_DIR"/*.html; do
        [ -e "$f" ] && cp -p "$f" "$BACKUP/" 2>/dev/null
    done
    [ -d "$FRONTEND_DIR/fe" ] && cp -rp "$FRONTEND_DIR/fe" "$BACKUP/" 2>/dev/null
    say "Gesichert nach: $BACKUP"
fi

# --- Build 357: vor dem Update sichern (Update mit Rueckfall) ---
# Die installierte Programmfassung (fuer System -> Start & Updates -> "Vorige
# Version zurueckholen" bzw. Scripts -> Frontend_Rueckfall) und, wenn
# die automatische Sicherung an ist, die Einstellungen. Mit dem Code des
# NEUEN Pakets - so greift es schon beim ersten Update. Klappt es nicht,
# geht die Installation trotzdem weiter: Sichern darf nie das Update
# verhindern.
if [ -f "$FRONTEND_DIR/frontend.py" ] && [ -f "$SRC/frontend/fe/rueckfall.py" ] \
   && command -v python3 >/dev/null 2>&1; then
    echo "Sichere die bisherige Fassung ..."
    python3 "$SRC/frontend/fe/rueckfall.py" vor-update \
        --frontend "$FRONTEND_DIR" --scripts "$SCRIPTS_DIR" \
        --quelle "$SRC" --nur-eigene || echo "Hinweis: Sicherung nicht vollstaendig - Installation geht weiter."
fi

# --- Build 467: Dragend normal oder als Dragend-OSD (Beta)? ---
# Gefragt wird nur, wer sich noch nicht entschieden hat. Vorgabe ist die
# normale Variante, sie gilt auch, wenn eine Minute lang keine Taste kommt.
# Alles Weitere macht fe/osd_paket.py aus dem NEUEN Paket. Klappt etwas
# nicht, geht die Installation von Dragend trotzdem weiter.
OSD_PAKET="$SRC/frontend/fe/osd_paket.py"
if [ "$WANT_OSD" -eq 1 ]; then
    mkdir -p "$FRONTEND_DIR" && echo osd > "$FRONTEND_DIR/osd_wahl"
elif [ "$ASSUME_YES" -eq 0 ] && [ -f "$OSD_PAKET" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$OSD_PAKET" frage --quelle "$SRC" --wurzel "$MISTER_ROOT" || true
fi

# ------------------------------------------------------------
# 4. Programmdateien kopieren
# ------------------------------------------------------------
step "Programmdateien nach $FRONTEND_DIR"
mkdir -p "$FRONTEND_DIR" || { echo "FEHLER: kann $FRONTEND_DIR nicht anlegen"; exit 1; }

COPIED=0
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
for f in "$SRC"/frontend/*.py "$SRC"/frontend/*.sh "$SRC"/frontend/*.html \
         "$SRC"/frontend/LATEST_BUILD.json; do
    [ -e "$f" ] || continue
    cp -f "$f" "$FRONTEND_DIR/" && COPIED=$((COPIED+1))
    say "  kopiert: $(basename "$f")"
done
say "$COPIED Datei(en) kopiert."

# System-Logos: nur fehlende ergaenzen, selbst ersetzte behalten
#
# BUGFIX (Nutzer-Rueckmeldung: "immer noch das alte Zufalls-Zock-Bild,
# auch nach Update UND Install"): das "vorhandene behalten"-Prinzip
# hier war die Ursache - ZUFALLSZOCK.art existierte schon lange (altes
# Platzhalterbild), ein neues mitgeliefertes Bild kam dadurch NIE an.
# FORCE_OVERWRITE_SYSART listet Dateien, die trotzdem ueberschrieben
# werden - EHRLICH DOKUMENTIERTE EINSCHRAENKUNG: hat ein Nutzer genau
# eine davon zwischenzeitlich SELBST ersetzt, geht das beim naechsten
# Lauf wieder verloren (kein zuverlaessiger Weg, "noch Standard" von
# "bewusst ersetzt" zu unterscheiden). Bewusst kurz gehalten - fuer
# alle anderen sysart-Dateien gilt weiterhin "vorhandene behalten".
FORCE_OVERWRITE_SYSART="ZUFALLSZOCK.art"
if [ -d "$SRC/frontend/sysart" ]; then
    step "System-Logos (sysart)"
    mkdir -p "$FRONTEND_DIR/sysart"
    NEW=0; KEPT=0; REPLACED=0
    # NEU (Build 100, Nutzerfrage: "muss ich die alten haendisch
    # loeschen, oder werden die alten ueberschrieben?"). Die Antwort war
    # NEIN - und das war ein Fehler: mit Build 99/100 wurden ALLE 57
    # Kategorie-Logos auf den neuen Abzeichen-Stil umgestellt, und 42
    # davon waeren nie angekommen, weil unter demselben Namen schon ein
    # altes Logo lag. Dieselbe Falle wie damals bei ZUFALLSZOCK.art, nur
    # 42-fach.
    #
    # Deshalb EINMALIG den kompletten Satz ersetzen. Fehlt die Marke,
    # gilt fuer diesen einen Lauf "alles ueberschreiben"; danach wieder
    # "vorhandene behalten", damit eigenes Artwork erhalten bleibt.
    ABZEICHEN_MARKE="$FRONTEND_DIR/sysart/.abzeichen_v1"
    ALLE_ERSETZEN=0
    [ -f "$ABZEICHEN_MARKE" ] || ALLE_ERSETZEN=1
    # *.jpg: die beiden Ersatzbilder fuer Spiele ohne Cover (Build 444).
    for f in "$SRC/frontend/sysart/"*.art "$SRC/frontend/sysart/"*.jpg; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        if [ -f "$FRONTEND_DIR/sysart/$base" ]; then
            if [ "$ALLE_ERSETZEN" = "1" ]; then
                cp -f "$f" "$FRONTEND_DIR/sysart/" && REPLACED=$((REPLACED+1))
                continue
            fi
            case " $FORCE_OVERWRITE_SYSART " in
                *" $base "*)
                    cp -f "$f" "$FRONTEND_DIR/sysart/" && REPLACED=$((REPLACED+1))
                    ;;
                *)
                    KEPT=$((KEPT+1))
                    ;;
            esac
        else
            cp -f "$f" "$FRONTEND_DIR/sysart/" && NEW=$((NEW+1))
        fi
    done
    if [ "$ALLE_ERSETZEN" = "1" ]; then
        # Vier Dateien, die kein Codepfad mehr laedt: Ueberbleibsel der
        # Vollbild-Hintergruende, die mit Build 87 entfallen sind
        # (zusammen 1,7 MB). Ein Kopiervorgang kann sie nicht entfernen.
        rm -f "$FRONTEND_DIR/sysart/SMW_HACKS_1920x1080.art" \
              "$FRONTEND_DIR/sysart/SMW_HACKS_320x240.art" \
              "$FRONTEND_DIR/sysart/SNES_ALTTP_TRACKER_1920x1080.art" \
              "$FRONTEND_DIR/sysart/SNES_ALTTP_TRACKER_320x240.art" 2>/dev/null
        : > "$ABZEICHEN_MARKE" 2>/dev/null || true
    fi
    extra="$SRC/frontend/sysart/_weitere_systeme_noch_nicht_unterstuetzt"
    if [ -d "$extra" ]; then
        mkdir -p "$FRONTEND_DIR/sysart/_weitere_systeme_noch_nicht_unterstuetzt"
        cp -f "$extra/"*.art \
              "$FRONTEND_DIR/sysart/_weitere_systeme_noch_nicht_unterstuetzt/" \
              2>/dev/null
    fi
    say "  $NEW neu, $REPLACED aktualisiert, $KEPT vorhandene behalten"
fi

# BUILD 314: der zweite Satz Kategoriebilder - Geraetefotos statt
# Abzeichen, benutzt von den drei neuen Hauptseiten (Kachelwand,
# Dashboard, Karussell).
#
# EIGENER ORDNER UND EIGENER SCHRITT, bewusst OHNE die einmalige
# Komplett-Ersetzung von oben: der Ordner ist neu, es kann dort also
# gar nichts Altes liegen, das ueberschrieben werden muesste. Damit
# gilt von Anfang an die Regel, die bei sysart erst muehsam
# nachgereicht werden musste - "nur fehlende ergaenzen", eigene
# Bilder bleiben.
if [ -d "$SRC/frontend/sysart_foto" ]; then
    step "Geraetefotos (sysart_foto)"
    mkdir -p "$FRONTEND_DIR/sysart_foto"
    NEW=0; KEPT=0
    for f in "$SRC/frontend/sysart_foto/"*.art; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        if [ -f "$FRONTEND_DIR/sysart_foto/$base" ]; then
            KEPT=$((KEPT+1))
        else
            cp -f "$f" "$FRONTEND_DIR/sysart_foto/" && NEW=$((NEW+1))
        fi
    done
    say "  $NEW neu, $KEPT vorhandene behalten"
fi

# Build 499: die eckigen Kacheln der Hauptseite. MIT Ueberschreiben, eigene
# Abzeichen liegen in sysart/ und gehen vor (fe/kacheln.py).
if [ -d "$SRC/frontend/sysart/eckig" ]; then
    mkdir -p "$FRONTEND_DIR/sysart/eckig"
    cp -f "$SRC"/frontend/sysart/eckig/* "$FRONTEND_DIR/sysart/eckig/" 2>/dev/null || true
fi
# Build 472: die Ladebildschirme im Stil des Systems. MIT Ueberschreiben:
# sie gehoeren zum Programm (fe/ladeszene.py liest genau diese Fassung).
if [ -d "$SRC/frontend/ladeszenen" ]; then
    mkdir -p "$FRONTEND_DIR/ladeszenen"
    cp -f "$SRC"/frontend/ladeszenen/*.bin "$FRONTEND_DIR/ladeszenen/" 2>/dev/null || true
fi
# SFX-Quelldateien (echte Klaenge statt prozedural erzeugter Toene,
# z.B. achievement.wav): gleiches "nur fehlende ergaenzen"-Prinzip.
if [ -d "$SRC/frontend/sfx_source" ]; then
    step "SFX-Quelldateien (sfx_source)"
    mkdir -p "$FRONTEND_DIR/sfx_source"
    NEW=0; KEPT=0
    for f in "$SRC/frontend/sfx_source/"*.wav; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        if [ -f "$FRONTEND_DIR/sfx_source/$base" ]; then
            KEPT=$((KEPT+1))
        else
            cp -f "$f" "$FRONTEND_DIR/sfx_source/" && NEW=$((NEW+1))
        fi
    done
    say "  $NEW neu, $KEPT vorhandene behalten"
fi

# NEU (Nutzerwunsch: eigene MP3-Sounds je Geheimnis/Theme statt der
# prozedural erzeugten Ersatztoene) - direkt abspielbereite Klaenge fuer
# play_sfx()/_play_ducked_sfx() (SFX_DIR = .../frontend/sfx). Gleiches
# "nur fehlende ergaenzen"-Prinzip wie bei sysart/sfx_source oben, damit
# eine eigene, per Hand ersetzte Sound-Datei nicht wieder ueberschrieben
# wird.
if [ -d "$SRC/frontend/sfx" ]; then
    step "SFX-Klaenge (sfx)"
    mkdir -p "$FRONTEND_DIR/sfx"
    NEW=0; KEPT=0
    for f in "$SRC/frontend/sfx/"*.mp3; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        if [ -f "$FRONTEND_DIR/sfx/$base" ]; then
            KEPT=$((KEPT+1))
        else
            cp -f "$f" "$FRONTEND_DIR/sfx/" && NEW=$((NEW+1))
        fi
    done
    say "  $NEW neu, $KEPT vorhandene behalten"
fi

# Boot-Logo (dragend_logo.art): gleiches Prinzip.
if [ -d "$SRC/frontend/boot_logo" ]; then
    step "Boot-Logo (boot_logo)"
    mkdir -p "$FRONTEND_DIR/boot_logo"
    NEW=0; KEPT=0
    for f in "$SRC/frontend/boot_logo/"*.art; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        if [ -f "$FRONTEND_DIR/boot_logo/$base" ]; then
            KEPT=$((KEPT+1))
        else
            cp -f "$f" "$FRONTEND_DIR/boot_logo/" && NEW=$((NEW+1))
        fi
    done
    say "  $NEW neu, $KEPT vorhandene behalten"
fi

# fe/-Paket (modulare Logik, nur bei der modularen Variante vorhanden) -
# komplettes Verzeichnis, MIT Ueberschreiben (Code-Update, nicht
# nutzer-anpassbar wie sysart/). Fehlt es bei einer modularen
# Installation, bricht der Start mit "ModuleNotFoundError: No module
# named 'fe'" ab - genau das Problem, das ohne diesen Block hier
# entstehen wuerde.
if [ -d "$SRC/frontend/fe" ]; then
    step "Modul-Paket (fe/)"
    mkdir -p "$FRONTEND_DIR/fe"
    FE=0
    for f in "$SRC/frontend/fe/"*.py; do
        [ -e "$f" ] || continue
        cp -f "$f" "$FRONTEND_DIR/fe/" && FE=$((FE+1))
    done
    say "  $FE Modul(e) kopiert."
fi
# Build 362: frontend.py einmal vorab uebersetzen. Der Schnellstart
# (dragend_frontend.py) laedt es dann schon beim ersten Einschalten nach
# der Installation aus dem Zwischenspeicher. Schlaegt es fehl, uebersetzt
# Python beim Start selbst - wie bisher. Nie ein Abbruch.
if [ -f "$FRONTEND_DIR/frontend.py" ]; then
    say "Uebersetze frontend.py vorab (bis zu einer halben Minute) ..."
    "$PYBIN" -c "import py_compile,sys; py_compile.compile(sys.argv[1], doraise=True)" \
        "$FRONTEND_DIR/frontend.py" >/dev/null 2>&1 || true
    # Build 453: auch die Module in fe/. Das Kopieren macht ihren
    # Zwischenspeicher ungueltig, und bisher uebersetzte sie erst der erste
    # Start nach dem Update - auf dem Geraet gemessen: 7,5 statt 1,1 s.
    "$PYBIN" -m compileall -q "$FRONTEND_DIR/fe" >/dev/null 2>&1 || true
fi
# BUILD 358: die C-Bibliothek - wie in Frontend_Install.sh und
# Frontend_Install_Remote.sh seit Build 153. Hier fehlte sie: wer offline
# installierte, bekam ein Frontend, das alles in Python rechnet - bei
# Flaechen, Text und Verkleinern um ein Vielfaches langsamer (Bench,
# Abschnitt C: Faktor 100 und mehr). Ohne Abbruch, wenn sie im Paket
# fehlt: dann rechnet das Frontend wie bisher in Python weiter.
if [ -f "$SRC/frontend/libdragend.so" ]; then
    step "C-Bibliothek (libdragend.so)"
    if cp -f "$SRC/frontend/libdragend.so" "$FRONTEND_DIR/"; then
        say "  kopiert - Zeichnen und Verkleinern laufen in C."
    else
        say "  FEHLER beim Kopieren - das Frontend rechnet dann in Python."
    fi
fi
# ------------------------------------------------------------
step "Hilfsskripte nach $SCRIPTS_DIR"
mkdir -p "$SCRIPTS_DIR"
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
for f in "$SRC/Scripts/"*.sh; do
    [ -e "$f" ] || continue
    _ziel="$SCRIPTS_DIR/$(basename "$f")"
    if cp -f "$f" "$_ziel.__neu__" 2>/dev/null \
            && mv -f "$_ziel.__neu__" "$_ziel" 2>/dev/null; then
        say "  kopiert: $(basename "$f")"
    else
        rm -f "$_ziel.__neu__" 2>/dev/null
    fi
done

# ------------------------------------------------------------
# 6. Ordner fuer eigene Inhalte (nur anlegen, nie leeren)
# ------------------------------------------------------------
step "Ordner fuer eigene Inhalte"
for d in art art_hd meta music bootanim; do
    if [ -d "$FRONTEND_DIR/$d" ]; then
        say "  vorhanden (unveraendert): $d/"
    else
        mkdir -p "$FRONTEND_DIR/$d" && say "  angelegt: $d/"
    fi
done
# Hinweistext fuer den Musikordner mitliefern, falls vorhanden
[ -f "$SRC/music/LIESMICH.txt" ] && \
    cp -f "$SRC/music/LIESMICH.txt" "$FRONTEND_DIR/music/" 2>/dev/null

# Sicherheitsnetz gegen Windows-Zeilenenden (CRLF): sonst scheitert bash
# mit "syntax error near unexpected token" an den \r.
#
# NUR UNSERE EIGENEN DATEIEN (Build 456, GitHub Issue 2). Bis Build 455
# lief das ueber JEDE .sh in Scripts/. Dort liegen aber auch uebersetzte
# Programme anderer, die nur so heissen (gamesmenu.sh, remote.sh,
# zaparoo.sh) - ohne ihre 0x0D-Bytes waren sie zerstoert.
for _q in "$SRC"/frontend/*.sh "$SRC"/Scripts/*.sh; do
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

# ------------------------------------------------------------
# 7. Autostart
# ------------------------------------------------------------
step "Autostart"
BOOTLINE="$FRONTEND_DIR/frontend_boot.sh &"
if [ "$WANT_AUTOSTART" -eq 1 ]; then
    mkdir -p "$(dirname "$STARTUP")"
    if [ ! -f "$STARTUP" ]; then
        printf '#!/bin/bash\n' > "$STARTUP"
        chmod +x "$STARTUP" 2>/dev/null
        say "  $STARTUP neu angelegt."
    fi
    if grep -qF "frontend_boot.sh" "$STARTUP" 2>/dev/null; then
        say "  Eintrag ist bereits vorhanden - nichts geaendert."
    else
        printf '%s\n' "$BOOTLINE" >> "$STARTUP"
        say "  Eintrag ergaenzt in $STARTUP"
    fi
    rm -f "$FRONTEND_DIR/disable"
    say "  Frontend startet ab dem naechsten Boot automatisch."
else
    say "  Uebersprungen (kein Autostart gewuenscht)."
    say "  Manuell starten: OSD -> Scripts -> Frontend_Start"
fi

# --- Build 467: das Dragend-OSD einrichten oder aktualisieren ---
# Nur wenn es gewaehlt wurde oder schon da ist, sonst passiert hier nichts.
if [ -f "$OSD_PAKET" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$OSD_PAKET" anwenden --quelle "$SRC" --wurzel "$MISTER_ROOT" || true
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
if [ -f "$STARTUP" ] && grep -qF "f4_hotkey.sh" "$STARTUP"; then
    grep -v "f4_hotkey.sh" "$STARTUP" > "$STARTUP.tmp" 2>/dev/null \
        && mv "$STARTUP.tmp" "$STARTUP"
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

# ------------------------------------------------------------
# 8. Stream-Overlay
# ------------------------------------------------------------
step "Stream-Overlay fuer OBS"
if [ "$WANT_STREAM" -eq 1 ]; then
    touch "$FRONTEND_DIR/stream_enabled"
    say "  Aktiviert (wirkt ab dem naechsten Frontend-Start)."
else
    say "  Nicht aktiviert."
    say "  Spaeter einschalten: in Dragend unter System -> Netzwerk & Stream"
fi

# ------------------------------------------------------------
# 9. Abschluss
# ------------------------------------------------------------
IP="$(ip -4 addr show scope global 2>/dev/null \
      | awk '/inet /{sub(/\/.*/,"",$2); print $2; exit}')"
[ -z "$IP" ] && IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
[ -z "$IP" ] && IP="$(ifconfig 2>/dev/null \
      | awk '/inet /{print $2}' | sed 's/addr://' \
      | grep -v '^127\.' | head -1)"
[ -z "$IP" ] && IP="<MiSTer-IP>"

echo
say "============================================"
say " Fertig."
say "============================================"
say "Installiert nach: $FRONTEND_DIR"
if [ "$WANT_AUTOSTART" -eq 1 ]; then
    say "Naechster Schritt: MiSTer neu starten."
else
    say "Naechster Schritt: OSD -> Scripts -> Frontend_Start"
fi
say "Sofort testen ohne Neustart:  $PYBIN $FRONTEND_DIR/frontend.py"
if [ "$WANT_STREAM" -eq 1 ]; then
    echo
    say "Fuer OBS (sobald das Frontend laeuft):"
    say "  Browser-Quelle:  http://$IP:8080/"
    say "  Einstellungen:   http://$IP:8080/admin"
    say "  IP des MiSTers:  $IP"
fi
echo
say "Log bei Problemen:  /tmp/frontend.log"
