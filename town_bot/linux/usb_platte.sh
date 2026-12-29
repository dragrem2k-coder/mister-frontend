#!/usr/bin/env bash
# Eine USB-Platte fuer die taegliche Sicherung der Town anschliessen
# (Bot 2.4).
#
#   ./usb_platte.sh              Platte aussuchen und einrichten
#   ./usb_platte.sh --entfernen  wieder abmelden (auf der Platte bleibt alles)
#
# Die Platte wird NIE formatiert und nichts darauf geloescht: Es kommt nur
# der Ordner dragend-town dazu. Der Rest bleibt fuer anderes frei. Sie haengt
# danach unter /mnt/dragend-usb, auch nach einem Neustart; fehlt sie, startet
# der Rechner trotzdem ("nofail").
#
# Als normaler Benutzer starten, NICHT mit sudo: das Skript fragt selbst.
set -euo pipefail

HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="${DRAGEND_TOWN:-$HOME/dragend-town}"
MNT="${DRAGEND_USB_MNT:-/mnt/dragend-usb}"
FSTAB="${DRAGEND_FSTAB:-/etc/fstab}"

fehler() { echo; echo "FEHLER: $*" >&2; exit 1; }
eigenschaft() { lsblk -dno "$1" "$2" 2>/dev/null | head -1 | sed 's/^ *//;s/ *$//'; }

[ "$(id -u)" -ne 0 ] || fehler "bitte ohne sudo starten: ./usb_platte.sh"
if [ ! -f "$ZIEL/town_sicherung.py" ] && [ -f "$HIER/town_sicherung.py" ]; then ZIEL="$HIER"; fi
[ -f "$ZIEL/town_sicherung.py" ] || fehler "erst den Bot 2.4 installieren (./installieren.sh)."
for b in lsblk findmnt mount python3 sudo; do
    command -v "$b" >/dev/null 2>&1 || fehler "$b fehlt auf diesem System."
done

eintragen() {        # eintragen ORDNER ("" = austragen) - in town_bot.json
    python3 - "$ZIEL/town_bot.json" "$1" <<'JSON'
import json, os, sys
pfad, ordner = sys.argv[1:3]
try:
    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)
except FileNotFoundError:
    d = {}
if ordner:
    d["sicherung_usb"] = ordner
else:
    d.pop("sicherung_usb", None)
tmp = pfad + ".tmp"
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
os.replace(tmp, pfad)
JSON
}

ohne_unsere() {      # die fstab ohne die Zeile fuer $MNT
    awk -v m="$MNT" '!($1 !~ /^#/ && $2 == m)' "$FSTAB"
}

fstab_setzen() {     # fstab_setzen ZEILE ("" = nur austragen)
    local neu
    neu="$(mktemp)"
    ohne_unsere >"$neu"
    if [ -n "$1" ]; then printf '%s\n' "$1" >>"$neu"; fi
    if ! sudo test -e "$FSTAB.vor-dragend"; then sudo cp -p "$FSTAB" "$FSTAB.vor-dragend"; fi
    sudo cp "$neu" "$FSTAB.neu"
    sudo chmod 644 "$FSTAB.neu"
    sudo mv "$FSTAB.neu" "$FSTAB"
    rm -f "$neu"
    sudo systemctl daemon-reload 2>/dev/null || true
}

if [ "${1:-}" = "--entfernen" ]; then
    eintragen ""
    if findmnt -rno TARGET "$MNT" >/dev/null 2>&1; then
        sudo umount "$MNT" || fehler "die Platte wird gerade benutzt - gleich noch einmal versuchen."
    fi
    fstab_setzen ""
    echo "Abgemeldet. Du kannst die Platte abziehen, die Sicherungen bleiben darauf."
    exit 0
fi

# ------------------------------------------------- Welche Platte?
TEILE=()
LEER=""
while read -r platte weg; do
    [ "$weg" = "usb" ] || continue
    # Laeuft das System selbst von USB, ist diese Platte tabu.
    # (Erst merken, dann suchen: mit "grep -q" in der Leitung bricht lsblk
    # ab, und pipefail machte aus dem Treffer ein Nein.)
    orte="$(lsblk -nro MOUNTPOINT "$platte")"
    if grep -qxE '/|/boot|/boot/efi|\[SWAP\]' <<<"$orte"; then continue; fi
    gefunden=0
    while read -r teil; do
        art="$(eigenschaft FSTYPE "$teil")"
        case "$art" in
            ext2|ext3|ext4|xfs|btrfs|ntfs|exfat|vfat)
                # die winzige EFI-Partition vorn ist nicht gemeint
                if [ "$(eigenschaft PARTLABEL "$teil")" = "EFI system partition" ]; then continue; fi
                TEILE+=("$teil"); gefunden=1 ;;
        esac
    done < <(lsblk -nrpo NAME "$platte")
    [ "$gefunden" = 1 ] || LEER="$platte"
done < <(lsblk -dnrpo NAME,TRAN)

if [ "${#TEILE[@]}" -eq 0 ]; then
    [ -z "$LEER" ] || fehler "auf der USB-Platte ist kein Dateisystem, das Linux lesen kann.
Dieses Skript formatiert nichts. Formatiere sie am Windows-PC mit exFAT oder NTFS - dabei geht verloren, was darauf ist - und starte dann noch einmal."
    fehler "keine USB-Platte gefunden. Steckt sie, und hat sie genug Strom? Ein paar Sekunden warten, dann noch einmal."
fi
echo "Gefundene USB-Platten:"
i=0
for t in "${TEILE[@]}"; do
    i=$((i + 1))
    echo "  $i)  $(eigenschaft SIZE "$t")  $(eigenschaft FSTYPE "$t")  Name: $(eigenschaft LABEL "$t")  ($t)"
done
wahl=""
read -r -p "Welche Nummer? (Enter = abbrechen) " wahl || true
[ -n "$wahl" ] || { echo "Nichts geaendert."; exit 0; }
[[ "$wahl" =~ ^[0-9]{1,3}$ ]] && [ "$wahl" -ge 1 ] && [ "$wahl" -le "$i" ] || fehler "diese Nummer gibt es nicht."
TEIL="${TEILE[$((wahl - 1))]}"
ART="$(eigenschaft FSTYPE "$TEIL")"
UUID="$(eigenschaft UUID "$TEIL")"
[[ "$UUID" =~ ^[A-Za-z0-9-]+$ ]] || fehler "die Platte hat keine Kennung (UUID)."

# ------------------------------------------------- Einhaengen
sudo -v || fehler "ohne sudo-Rechte geht es nicht."
RECHTE="uid=$(id -u),gid=$(id -g),umask=077"
OPT="nofail,noatime,x-systemd.device-timeout=10s"
case "$ART" in
    ntfs)
        # im Kernel ab 5.15; sonst mit dem Paket ntfs-3g
        sudo modprobe ntfs3 2>/dev/null || true
        if grep -qw ntfs3 /proc/filesystems 2>/dev/null; then TYP=ntfs3
        elif command -v ntfs-3g >/dev/null 2>&1; then TYP=ntfs-3g
        else fehler "fuer NTFS fehlt etwas: sudo apt install ntfs-3g - danach noch einmal."; fi
        OPT="$OPT,$RECHTE" ;;
    exfat|vfat) TYP="$ART"; OPT="$OPT,$RECHTE" ;;
    *) TYP="$ART" ;;
esac
haengt="$(findmnt -rno TARGET "$TEIL" 2>/dev/null | head -1 || true)"
if [ -n "$haengt" ] && [ "$haengt" != "$MNT" ]; then
    fehler "die Platte haengt schon unter $haengt. Erst dort loesen: sudo umount $haengt"
fi
if findmnt -rno TARGET "$MNT" >/dev/null 2>&1; then sudo umount "$MNT"; fi
sudo mkdir -p "$MNT"
VORHER="$(mktemp)"
trap 'rm -f "$VORHER"' EXIT
cp "$FSTAB" "$VORHER"
fstab_setzen "UUID=$UUID $MNT $TYP $OPT 0 0"
if ! sudo mount "$MNT"; then
    # die alte fstab zurueck: ein Eintrag, der nicht geht, bleibt nicht stehen
    sudo cp "$VORHER" "$FSTAB"
    sudo systemctl daemon-reload 2>/dev/null || true
    [ "$ART" != ntfs ] || echo "Bei NTFS: am Windows-PC anstecken und dort ueber \"Hardware sicher entfernen\" abmelden." >&2
    fehler "die Platte liess sich nicht einhaengen (siehe oben). Es ist alles wie vorher."
fi
ABLAGE="$MNT/dragend-town"
# Bei NTFS gehoert ein mit sudo angelegter Ordner root, trotz uid= beim
# Einhaengen (am echten Server gesehen, 29.12.2026). Deshalb erst als
# normaler Benutzer. Ein leerer Ordner von einem frueheren Versuch wird
# ersetzt; rmdir nimmt nur leere.
if [ ! -d "$ABLAGE" ]; then
    mkdir "$ABLAGE" 2>/dev/null || sudo mkdir "$ABLAGE"
fi
case "$ART" in
    ntfs|exfat|vfat)
        if [ ! -w "$ABLAGE" ] && sudo rmdir "$ABLAGE" 2>/dev/null; then
            mkdir "$ABLAGE" || fehler "der Ordner auf der Platte laesst sich nicht anlegen."
        fi ;;
    *) sudo chown "$(id -u):$(id -g)" "$ABLAGE"; sudo chmod 700 "$ABLAGE" ;;
esac
probe="$ABLAGE/.probe"
if ! (: >"$probe") 2>/dev/null; then fehler "auf die Platte laesst sich nicht schreiben."; fi
rm -f "$probe"
eintragen "$ABLAGE"

# ------------------------------------------------- Gleich einmal sichern
if [ -f "$ZIEL/town.db" ]; then
    (umask 077; cd "$ZIEL"; python3 - "$ZIEL" "$ABLAGE" <<'SICHERN'
import sys
sys.path.insert(0, sys.argv[1])
import town_kern, town_sicherung
s = town_sicherung.Sicherung(town_kern.Daten(sys.argv[1] + "/town.db"),
                             sys.argv[1],
                             lambda: {"sicherung_usb": sys.argv[2]}, print)
s.lauf()
sys.exit(0 if town_sicherung.vorhandene(sys.argv[2]) else 1)
SICHERN
    ) || fehler "die erste Sicherung ist fehlgeschlagen (siehe oben)."
fi
echo
echo "Fertig. Der Bot sichert die Town ab jetzt jeden Tag nach"
echo "  $ABLAGE  (die letzten 30 Tage)"
echo "Frei auf der Platte: $(df -Ph "$MNT" | awk 'NR==2 {print $4 " von " $2}')"
echo "Vor dem Abziehen: ./usb_platte.sh --entfernen"
