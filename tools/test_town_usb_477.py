#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""usb_platte.sh und verwalten.sh (Build 477, Bot 2.4) - town_bot/linux/.

NUTZER: "ich wuerde die usb festplatte mit dran anschliessen, wer weis wofuer
die mal noch genutzt wird" - die Platte bleibt also fuer anderes frei: nie
formatieren, nur ein eigener Ordner.

lsblk, mount, sudo ... sind hier Ersatz-Skripte, die mitschreiben. Ein echtes
Einhaengen prueft das nicht.

Ausfuehren:
    python3 tools/test_town_usb_477.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LINUX = os.path.join(REPO, "town_bot", "linux")
SKRIPT = os.path.join(LINUX, "usb_platte.sh")
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import town_kern as K                                          # noqa: E402

fehler = []
# Unter Windows startet "bash" allein das (oft leere) WSL statt Git Bash.
BASH = shutil.which("bash") or "bash"


def check(was, ok, info=""):
    print(("  OK   " if ok else "  FEHL ") + was
          + ("" if ok else "  %s" % (info,)))
    if not ok:
        fehler.append(was)


def p(*teile):
    return os.path.join(*teile).replace("\\", "/")


# (Ohne realpath: ein Leerzeichen im Pfad vertraegt die fstab nicht, der
# echte Einhaengepunkt hat keins.)
TMP = p(tempfile.mkdtemp(prefix="usb477_"))
STUB, ZIEL, MNT = p(TMP, "stub"), p(TMP, "town"), p(TMP, "mnt")
FSTAB, LOG = p(TMP, "fstab"), p(TMP, "log.txt")

LSBLK = r'''#!/bin/bash
# Ersatz: liest die Tabelle $TMPX/platten (Name|Art|TRAN|FSTYPE|...)
spalte="${@: -2:1}"; ziel="${@: -1}"
feld() { awk -F'|' -v n="$1" -v f="$2" '$1==n {print $f}' "$TMPX/platten"; }
case "$*" in
  "-dnrpo NAME,TRAN") awk -F'|' '$2=="disk"{print $1, $3}' "$TMPX/platten" ;;
  "-nrpo NAME "*) awk -F'|' -v p="$ziel" 'index($1,p)==1{print $1}' "$TMPX/platten" ;;
  "-nro MOUNTPOINT "*) awk -F'|' -v p="$ziel" 'index($1,p)==1{print $8}' "$TMPX/platten" ;;
  "-dno FSTYPE "*) feld "$ziel" 4 ;;
  "-dno SIZE "*) feld "$ziel" 5 ;;
  "-dno LABEL "*) feld "$ziel" 6 ;;
  "-dno UUID "*) feld "$ziel" 7 ;;
  "-dno PARTLABEL "*) feld "$ziel" 9 ;;
  *) echo "lsblk: $*" >&2; exit 9 ;;
esac
'''
STUBS = {
    "lsblk": LSBLK,
    "sudo": '#!/bin/bash\n[ "$1" = "-v" ] && exit 0\n'
            'echo "sudo $*" >>"$TMPX/log.txt"\nexec "$@"\n',
    "mount": '#!/bin/bash\necho "mount $*" >>"$TMPX/log.txt"\n'
             '[ ! -e "$TMPX/mount_kaputt" ] || { echo "geht nicht" >&2; '
             'exit 32; }\n: >"$TMPX/haengt"\n',
    "umount": '#!/bin/bash\necho "umount $*" >>"$TMPX/log.txt"\n'
              'rm -f "$TMPX/haengt"\n',
    "findmnt": '#!/bin/bash\n[ "$3" = "$DRAGEND_USB_MNT" ] && '
               '[ -e "$TMPX/haengt" ] && { echo "$3"; exit 0; }\n'
               '[ -e "$TMPX/woanders" ] && [ "$3" != "$DRAGEND_USB_MNT" ] '
               '&& { cat "$TMPX/woanders"; exit 0; }\nexit 1\n',
    "modprobe": "#!/bin/bash\nexit 0\n",
    "ntfs-3g": "#!/bin/bash\nexit 0\n",
    "chown": '#!/bin/bash\necho "chown $*" >>"$TMPX/log.txt"\n',
    "systemctl": "#!/bin/bash\nexit 0\n",
    "python3": '#!/bin/bash\nexec "%s" "$@"\n' % p(sys.executable),
}
for verboten in ("mkfs", "mkfs.ext4", "parted", "fdisk", "wipefs", "dd"):
    STUBS[verboten] = ('#!/bin/bash\necho "VERBOTEN %s" >>"$TMPX/log.txt"\n'
                       % verboten)

SYSTEM = ["/dev/sda|disk|sata||8G||||", "/dev/sda1|part||ext4|8G||A-1|/|"]
WD = ["/dev/sdb|disk|usb||1T||||",
      "/dev/sdb1|part||vfat|200M|EFI|E-1||EFI system partition",
      "/dev/sdb2|part||%s|1T|Meine Platte|%s||"]


def platten(*zeilen):
    open(TMP + "/platten", "w", newline="\n").write("\n".join(zeilen) + "\n")


def lauf(eingabe="", *arg):
    env = dict(os.environ, TMPX=TMP, DRAGEND_TOWN=ZIEL, DRAGEND_USB_MNT=MNT,
               DRAGEND_FSTAB=FSTAB, PYTHONDONTWRITEBYTECODE="1",
               PYTHONIOENCODING="utf-8")
    r = subprocess.run(
        [BASH, "-c", 'cd "$TMPX/stub" && PATH="$PWD:$PATH" && '
         'exec bash "$0" "$@"', p(SKRIPT)] + list(arg),
        input=eingabe.encode(), env=env, capture_output=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def cfg():
    return json.loads(lies(ZIEL + "/town_bot.json") or "{}")


def frisch():
    for n in ("haengt", "mount_kaputt", "woanders", "log.txt"):
        if os.path.exists(p(TMP, n)):
            os.remove(p(TMP, n))
    shutil.rmtree(MNT, ignore_errors=True)
    os.makedirs(MNT)
    open(FSTAB, "w", newline="\n").write(ALT)
    if os.path.exists(FSTAB + ".vor-dragend"):
        os.remove(FSTAB + ".vor-dragend")
    with open(ZIEL + "/town_bot.json", "w") as f:
        json.dump({"token": "geheim"}, f)


ALT = ("# /etc/fstab\nUUID=A-1 / ext4 defaults 0 1\n"
       "# /dev/x %s auto\n/swap.img none swap sw 0 0\n" % MNT)
try:
    os.makedirs(STUB)
    os.makedirs(ZIEL)
    for n, roh in STUBS.items():
        with open(p(STUB, n), "w", newline="\n") as f:
            f.write(roh)
        os.chmod(p(STUB, n), 0o755)
    for n in ("town_kern.py", "town_sicherung.py", "town_verwalten.py"):
        shutil.copy(os.path.join(REPO, "town_bot", n), ZIEL)
    d = K.Daten(ZIEL + "/town.db")
    d.selbst_anmelden("Paul", "A" * 32, 1)
    d.db.close()

    print("Test 1: die Skripte selbst")
    for n in ("usb_platte.sh", "verwalten.sh"):
        roh = open(os.path.join(LINUX, n), "rb").read()
        check(n + ": Syntax, keine Windows-Zeilen", b"\r" not in roh
              and subprocess.run([BASH, "-n", p(LINUX, n)]).returncode == 0)
    Q = "\n".join(z for z in lies(SKRIPT).split("\n")
                  if not z.strip().startswith("#"))
    check("nichts, was eine Platte loescht oder formatiert", not re.search(
        r"\b(mkfs\S*|parted|fdisk|wipefs|dd)\b|rm -r", Q))

    print("Test 2: exFAT-Platte einrichten")
    if os.name == "posix" and os.geteuid() == 0:
        print("  (als root nicht pruefbar: das Skript lehnt root ab)")
        check("als root abgelehnt", lauf()[0] == 1)
        raise SystemExit(1 if fehler else 0)
    frisch()
    platten(*SYSTEM, *[z % ("exfat", "1234-ABCD") if "%s" in z else z
                       for z in WD])
    rc, aus = lauf("1\n")
    check("fertig", rc == 0 and "Fertig." in aus, aus)
    check("die Systemplatte und die EFI-Partition stehen nicht zur Wahl",
          "/dev/sda" not in aus and "/dev/sdb1" not in aus
          and "Meine Platte" in aus and "/dev/sdb2" in aus, aus)
    z = [x for x in lies(FSTAB).split("\n") if "1234-ABCD" in x]
    check("fstab: Kennung statt Laufwerksname, startet auch ohne Platte, "
          "nur fuer diesen Benutzer", len(z) == 1
          and z[0].startswith("UUID=1234-ABCD %s exfat nofail," % MNT)
          and "uid=" in z[0] and "umask=077" in z[0]
          and "device-timeout" in z[0], z)
    check("die uebrige fstab ist unveraendert, mit Sicherung",
          lies(FSTAB).startswith(ALT) and lies(FSTAB + ".vor-dragend") == ALT)
    check("eingetragen, der Token bleibt", cfg() == {
        "token": "geheim", "sicherung_usb": MNT + "/dragend-town"}, cfg())
    da = os.listdir(MNT + "/dragend-town")
    check("gleich einmal gesichert", len(da) == 1 and da[0].endswith(".db"),
          da)
    k = K.Daten(p(MNT, "dragend-town", da[0]))
    check("und die Sicherung ist brauchbar",
          k.spieler("A" * 32) is not None)
    k.db.close()
    check("nichts formatiert", "VERBOTEN" not in lies(LOG))
    rc, aus = lauf("1\n")
    check("ein zweites Mal: kein doppelter Eintrag", rc == 0
          and lies(FSTAB).count("1234-ABCD") == 1, aus)

    print("Test 3: andere Dateisysteme")
    frisch()
    platten(*SYSTEM, *[z % ("ext4", "aa-bb-cc") if "%s" in z else z
                       for z in WD])
    rc, aus = lauf("1\n")
    check("ext4: ohne uid/umask, der Ordner gehoert dem Benutzer", rc == 0
          and "ext4 nofail" in lies(FSTAB) and "uid=" not in lies(FSTAB)
          and "chown" in lies(LOG) and MNT + "/dragend-town" in lies(LOG),
          aus)
    frisch()
    platten(*SYSTEM, *[z % ("ntfs", "AB12CD") if "%s" in z else z
                       for z in WD])
    rc, aus = lauf("1\n")
    check("NTFS", rc == 0 and re.search(r" ntfs(3|-3g) nofail",
                                        lies(FSTAB)), aus)
    # am echten Server: mit sudo angelegt gehoerte der Ordner root
    check("NTFS: Ordner als Benutzer angelegt, nicht mit sudo",
          os.path.isdir(MNT + "/dragend-town")
          and "sudo mkdir %s/dragend-town" % MNT not in lies(LOG), lies(LOG))

    print("Test 4: was schiefgehen kann")

    def unveraendert():
        return lies(FSTAB) == ALT and cfg() == {"token": "geheim"}
    frisch()
    rc, aus = lauf("\n")
    check("Enter: nichts geaendert", rc == 0 and unveraendert(), aus)
    for falsch in ("7", "0", "x", "1; reboot"):
        rc, aus = lauf(falsch + "\n")
        check("falsche Nummer %r: nichts geaendert" % falsch,
              rc == 1 and unveraendert(), aus)
    open(TMP + "/mount_kaputt", "w").close()
    rc, aus = lauf("1\n")
    check("Einhaengen scheitert: fstab wie vorher, nichts eingetragen",
          rc == 1 and unveraendert() and "wie vorher" in aus, aus)
    frisch()
    with open(TMP + "/woanders", "w", newline="\n") as f:
        f.write("/media/x\n")
    rc, aus = lauf("1\n")
    check("haengt schon woanders: gesagt, nichts geaendert",
          rc == 1 and "/media/x" in aus and unveraendert(), aus)
    frisch()
    platten(*SYSTEM)
    rc, aus = lauf("1\n")
    check("keine USB-Platte: gesagt", rc == 1 and "keine USB-Platte" in aus
          and unveraendert(), aus)
    platten(*SYSTEM, "/dev/sdc|disk|usb||1T||||")
    rc, aus = lauf("1\n")
    check("leere Platte: nicht angefasst", rc == 1 and "formatiert nichts"
          in aus and unveraendert() and "VERBOTEN" not in lies(LOG), aus)
    platten("/dev/sdd|disk|usb||32G||||",
            "/dev/sdd1|part||ext4|32G||S-1|/|")
    rc, aus = lauf("1\n")
    check("laeuft das System von USB: diese Platte nie", rc == 1
          and "/dev/sdd" not in aus, aus)

    print("Test 5: abmelden")
    frisch()
    platten(*SYSTEM, *[z % ("exfat", "1234-ABCD") if "%s" in z else z
                       for z in WD])
    lauf("1\n")
    rc, aus = lauf("", "--entfernen")
    check("ausgehaengt, fstab und Einstellung wie vorher", rc == 0
          and unveraendert() and "umount " + MNT in lies(LOG), aus)
    check("die Sicherung liegt noch auf der Platte",
          len(os.listdir(MNT + "/dragend-town")) == 1)

    print("Test 6: verwalten.sh")
    env = dict(os.environ, TMPX=TMP, DRAGEND_TOWN=ZIEL,
               PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(
        [BASH, "-c", 'cd "$TMPX/stub" && PATH="$PWD:$PATH" && exec bash '
         '"$0"', p(LINUX, "verwalten.sh")], input=b"1\n0\n", env=env,
        capture_output=True, timeout=60)
    t = r.stdout.decode("utf-8", "replace")
    check("startet das Menue mit der echten Datenbank", r.returncode == 0
          and "Paul" in t and "Spieler sperren" in t,
          t + r.stderr.decode("utf-8", "replace"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLGESCHLAGEN: %s" % (len(fehler), fehler))
    sys.exit(1)
print("Alle Pruefungen bestanden.")
