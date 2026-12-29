#!/usr/bin/env bash
# Dragend Town Bot fuer Linux installieren oder aktualisieren (Build 422).
#
#   ./installieren.sh                  -> nach ~/dragend-town
#   ./installieren.sh /pfad/zum/ordner -> dorthin
#
# Als normaler Benutzer ausfuehren, NICHT mit sudo. Legt im Zielordner eine
# eigene Python-Umgebung (.venv) mit discord.py an und kopiert die
# Programmdateien hinein. Ein zweiter Aufruf aktualisiert nur das Programm:
# town_bot.json (Token) und town.db (Spieler, Bestenlisten) bleiben.
set -euo pipefail

QUELLE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$QUELLE/dragend_town_bot.py" ]; then
    PROGRAMM="$QUELLE"                 # ausgepacktes Paket
else
    PROGRAMM="$(cd "$QUELLE/.." && pwd)"   # town_bot/linux im Repo
fi
ZIEL="${1:-$HOME/dragend-town}"
DATEIEN="dragend_town_bot.py town_kern.py town_netplay.py town_server.py town_sicherung.py town_verwalten.py"

fehler() { echo "FEHLER: $*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || fehler "bitte ohne sudo starten (der Bot soll nicht als root laufen)."
case "$ZIEL" in
    *" "*) fehler "der Zielordner darf keine Leerzeichen enthalten: $ZIEL" ;;
esac
for f in $DATEIEN; do
    [ -f "$PROGRAMM/$f" ] || fehler "$f fehlt in $PROGRAMM"
done

command -v python3 >/dev/null 2>&1 \
    || fehler "python3 fehlt: sudo apt install python3 python3-venv"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' \
    || fehler "Python 3.8 oder neuer noetig (gefunden: $(python3 -V 2>&1))"
python3 -c 'import sqlite3' 2>/dev/null \
    || fehler "Python ohne sqlite3: sudo apt install python3"

mkdir -p "$ZIEL"
ZIEL="$(cd "$ZIEL" && pwd)"
echo "Installiere nach $ZIEL"

# Programm (Daten bleiben unberuehrt)
for f in $DATEIEN; do
    cp "$PROGRAMM/$f" "$ZIEL/$f"
done
cp "$QUELLE/requirements.txt" "$ZIEL/requirements.txt"
for f in dienst_einrichten.sh usb_platte.sh verwalten.sh; do
    cp "$QUELLE/$f" "$ZIEL/$f"
    chmod 755 "$ZIEL/$f"
done
if [ -f "$QUELLE/LIESMICH.md" ]; then
    cp "$QUELLE/LIESMICH.md" "$ZIEL/LIESMICH.md"
fi

# Eigene Python-Umgebung
if [ ! -x "$ZIEL/.venv/bin/python" ]; then
    python3 -m venv "$ZIEL/.venv" 2>/dev/null || {
        rm -rf "$ZIEL/.venv"
        fehler "python3-venv fehlt: sudo apt install python3-venv - danach noch einmal ./installieren.sh"
    }
fi
echo "Lade discord.py (beim ersten Mal auf einem Raspberry Pi ein paar Minuten) ..."
"$ZIEL/.venv/bin/python" -m pip install --quiet --upgrade pip
"$ZIEL/.venv/bin/python" -m pip install --quiet -r "$ZIEL/requirements.txt"

# Startskript
cat > "$ZIEL/start.sh" <<STARTEN
#!/usr/bin/env bash
# Dragend Town Bot von Hand starten (Strg+C beendet ihn).
umask 077
cd "$ZIEL"
exec "$ZIEL/.venv/bin/python" "$ZIEL/dragend_town_bot.py" --ordner "$ZIEL" "\$@"
STARTEN
chmod 755 "$ZIEL/start.sh"

# Pruefen
(cd "$ZIEL" && "$ZIEL/.venv/bin/python" -c \
    'import discord, town_kern, town_netplay, town_server, town_sicherung, town_verwalten; print("Bot", town_kern.VERSION, "- discord.py", discord.__version__)') \
    || fehler "Pruefung fehlgeschlagen - siehe Meldung oben."
# Token und Spielerdaten nur fuer den Besitzer
for f in town_bot.json town.db; do
    if [ -f "$ZIEL/$f" ] && ! chmod 600 "$ZIEL/$f" 2>/dev/null; then
        echo "Hinweis: $ZIEL/$f gehoert nicht dir - bitte: sudo chown $(id -un) $ZIEL/$f"
    fi
done

cat <<FERTIG

Fertig. So geht es weiter:

  1. Einmal von Hand starten und den Bot-Token eingeben:
       $ZIEL/start.sh
     (Ohne Discord: nur Enter druecken.)
     Laeuft er ("Dragend Town Bot ..."), mit Strg+C beenden.
  2. Als Dienst einrichten (startet ab jetzt von selbst, auch nach
     einem Neustart):
       sudo $ZIEL/dienst_einrichten.sh
  3. Was er tut:   journalctl -u dragend-town-bot -f
  4. Spieler und Chat verwalten:         $ZIEL/verwalten.sh
  5. Taeglich auf eine USB-Platte sichern:  $ZIEL/usb_platte.sh
FERTIG
