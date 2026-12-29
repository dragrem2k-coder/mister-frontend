#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Server: die Verbindung (SSH) und alles ohne Oberflaeche.

Benutzt das ssh.exe, das in Windows 11 steckt, und einen eigenen Schluessel
(~/.ssh/dragend_server). Ein Passwort sieht dieses Programm nie: Wo eins
noetig ist, geht ein normales Konsolenfenster auf, und ssh oder sudo fragen
dort selbst.

Auf dem Server laeuft bei jeder Anfrage dragend_server_fern.py, mitgeschickt
und danach wieder weg. Das Gespraech steht dort beschrieben.
"""
import base64
import hashlib
import io
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.request

HIER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
FERN = os.path.join(HIER, "dragend_server_fern.py")
MARKE = b"\x02DRAGEND-FERN 1\n"
# Der Rest steht in stdin: erst die Laenge, dann das Programm
START = ("python3 -c 'import sys;b=sys.stdin.buffer;"
         "exec(b.read(int(b.readline())))'")
HAPPEN = 256 * 1024
REPO = "dragrem2k-coder/mister-frontend"
KENNUNG = "Dragend-Server"
_NAME = re.compile(r"[a-z_][a-z0-9_.\-]{0,31}")
_RECHNER = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.\-]{0,250}[A-Za-z0-9])?")
OHNE_FENSTER = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NEUES_FENSTER = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)


class ServerFehler(Exception):
    def __init__(self, grund, text=""):
        Exception.__init__(self, grund)
        self.grund = grund
        self.text = text


# -------------------------------------------------------- Einstellungen
def einst_pfad():
    return os.path.join(os.environ.get("APPDATA")
                        or os.path.expanduser("~"),
                        "Dragend-Server", "einstellungen.json")


def einst_lesen(pfad=None):
    d = {"rechner": "", "name": "", "ordner": ""}
    try:
        with open(pfad or einst_pfad(), encoding="utf-8") as f:
            g = json.load(f)
        d.update({k: g[k] for k in d if isinstance(g.get(k), str)})
    except (OSError, ValueError, AttributeError):
        pass
    if not ziel_gut(d["name"], d["rechner"]):
        d["name"] = d["rechner"] = ""
    return d


def einst_schreiben(d, pfad=None):
    pfad = pfad or einst_pfad()
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(pfad + ".tmp", pfad)


def ziel_gut(name, rechner):
    """Beides landet in einer Befehlszeile: nur, was dort harmlos ist."""
    return bool(isinstance(name, str) and isinstance(rechner, str)
                and _NAME.fullmatch(name) and _RECHNER.fullmatch(rechner))


# ------------------------------------------------------------ Programme
def programm(name):
    """ssh.exe aus Windows, nicht irgendeins aus dem Suchpfad."""
    p = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     "System32", "OpenSSH", name + ".exe")
    return p if os.path.isfile(p) else (shutil.which(name) or name)


def schluessel_pfad():
    return os.path.join(os.path.expanduser("~"), ".ssh", "dragend_server")


def schluessel_anlegen(pfad=None):
    """-> die oeffentliche Zeile. Ein vorhandener bleibt."""
    pfad = pfad or schluessel_pfad()
    os.makedirs(os.path.dirname(pfad), mode=0o700, exist_ok=True)
    if not os.path.isfile(pfad):
        r = subprocess.run([programm("ssh-keygen"), "-q", "-t", "ed25519",
                            "-N", "", "-C", KENNUNG, "-f", pfad],
                           stdin=subprocess.DEVNULL, capture_output=True,
                           creationflags=OHNE_FENSTER)
        if r.returncode or not os.path.isfile(pfad):
            raise ServerFehler("schluessel_anlegen",
                               r.stderr.decode("utf-8", "replace")[-300:])
    if not os.path.isfile(pfad + ".pub"):
        r = subprocess.run([programm("ssh-keygen"), "-y", "-f", pfad],
                           stdin=subprocess.DEVNULL, capture_output=True,
                           creationflags=OHNE_FENSTER)
        if r.returncode:
            raise ServerFehler("schluessel_anlegen")
        with open(pfad + ".pub", "wb") as f:
            f.write(b" ".join(r.stdout.split()[:2]
                              + [KENNUNG.encode()]) + b"\n")
    with open(pfad + ".pub", encoding="ascii") as f:
        zeile = f.read().strip()
    if not re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/=]+( [\w.@\-]+)?", zeile):
        raise ServerFehler("schluessel_anlegen")
    return zeile


# Was "Zugang einrichten" auf dem Server macht. Laeuft im Konsolenfenster.
# Die Freigabe liegt erst unter einem Namen mit Punkt: Solche Dateien
# uebergeht sudo. Erst wenn visudo sie gut findet, bekommt sie ihren Namen.
EINRICHTEN = r'''set -u
umask 077
K='@SCHLUESSEL@'
A="$HOME/.ssh/authorized_keys"
mkdir -p "$HOME/.ssh"; chmod 700 "$HOME/.ssh"; touch "$A"; chmod 600 "$A"
if ! grep -qxF "$K" "$A"; then
  if [ -s "$A" ] && [ -n "$(tail -c1 "$A")" ]; then echo >>"$A"; fi
  printf '%s\n' "$K" >>"$A"
fi
echo
echo "1. Schluessel ist eingetragen."
echo
echo "2. Freigabe: Dragend-Server darf ohne Passwort nur dies:"
echo "   Town-Bot und Netplay-Server starten, anhalten, neu starten"
echo "   und den Rechner neu starten. Dafuer fragt Linux dein Passwort."
echo
S=/usr/bin/systemctl; [ -x "$S" ] || S=/bin/systemctl
R="$(id -un) ALL=(root) NOPASSWD: $S reboot, $S is-active dragend-town-bot.service"
for d in dragend-town-bot netplay-server; do
  for t in start stop restart; do R="$R, $S $t $d.service"; done
done
D=/etc/sudoers.d/dragend-server
T="$(mktemp)"
printf '%s\n' "$R" >"$T"
if sudo install -o root -g root -m 0440 "$T" "$D.neu" && sudo visudo -c -f "$D.neu" >/dev/null && sudo mv "$D.neu" "$D"; then
  sudo -k
  sudo -n "$S" is-active dragend-town-bot.service >/dev/null 2>&1
  case $? in 0|3|4) echo; echo "FERTIG. Dieses Fenster kann zu." ;;
  *) echo; echo "Die Freigabe wirkt nicht. Ansehen geht, neu starten nicht." ;; esac
else
  sudo rm -f "$D.neu"
  echo; echo "Ohne Freigabe: Ansehen geht, neu starten nicht."
fi
rm -f "$T"
'''

ENTFERNEN = r'''set -u
umask 077
K='@SCHLUESSEL@'
A="$HOME/.ssh/authorized_keys"
echo "Die Freigabe wird entfernt, dafuer fragt Linux dein Passwort."
sudo rm -f /etc/sudoers.d/dragend-server || { echo "Nicht entfernt."; exit 1; }
if [ -f "$A" ]; then
  T="$(mktemp "$HOME/.ssh/neu.XXXXXX")"
  grep -vxF "$K" "$A" >"$T"
  if [ $? -le 1 ]; then chmod 600 "$T"; mv "$T" "$A"; else rm -f "$T"; fi
fi
echo; echo "FERTIG. Zugang und Freigabe sind weg."
'''

# Alles, was selbst nachfragt, laeuft sichtbar im Fenster
KONSOLE = {
    "ubuntu": 'sudo apt update && sudo apt upgrade && sudo apt clean\n'
              '[ ! -e /var/run/reboot-required ] || '
              'echo "Ubuntu moechte danach neu starten."\n',
    "usb": 'bash "$HOME/dragend-town/usb_platte.sh"\n',
    "usb_ab": 'bash "$HOME/dragend-town/usb_platte.sh" --entfernen\n',
    "voll": 'bash "$HOME/dragend_server_linux/sicherung.sh"\n',
    "anmelden": 'echo "Mit exit geht es wieder hinaus."\nbash -l\n'}


class Server(object):
    def __init__(self, name, rechner, ssh=None, schluessel=None):
        if not ziel_gut(name, rechner):
            raise ServerFehler("adresse")
        self.ziel = "%s@%s" % (name, rechner)
        self.ssh = ssh or [programm("ssh")]
        self.schluessel = schluessel or schluessel_pfad()
        with open(FERN, "rb") as f:
            self.fern = f.read().replace(b"\r\n", b"\n")

    # --------------------------------------------------- stille Anfragen
    def _befehl(self):
        return self.ssh + [
            "-T", "-i", self.schluessel, "-o", "IdentitiesOnly=yes",
            "-o", "BatchMode=yes", "-o", "ConnectTimeout=7",
            "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=3",
            self.ziel, START]

    def ruf(self, was, zeit=60, sende=None, zeile=None, datei=None,
            stopp=None, **angaben):
        """Eine Anfrage. -> das letzte dict, oder ServerFehler.

        sende   Erzeuger von bytes, die nach der Anfrage hinausgehen
        zeile   fn(dict) fuer jede Zwischenzeile
        datei   fn(dict) -> (schreiben, zu(gut)) fuer Dateien vom Server
        zeit    so lange darf STILLE herrschen, nicht die ganze Anfrage
        stopp   threading.Event: abbrechen"""
        try:
            p = subprocess.Popen(self._befehl(), stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE,
                                 creationflags=OHNE_FENSTER)
        except OSError as e:
            raise ServerFehler("kein_ssh", str(e))
        zustand = {"um": time.monotonic(), "warum": None}
        zu_ende, err, schreibfehler = threading.Event(), [], []

        def schreiben():
            try:
                kopf = json.dumps(dict(angaben, was=was)).encode("ascii")
                p.stdin.write(b"%d\n" % len(self.fern) + self.fern
                              + kopf + b"\n")
                p.stdin.flush()
                for b in sende or ():
                    p.stdin.write(b)
                    zustand["um"] = time.monotonic()
                p.stdin.flush()
            except (OSError, ValueError):
                pass                      # der Leser sieht, warum
            except Exception as e:                       # noqa: BLE001
                # z.B. eine Datei auf dem PC, die sich nicht lesen laesst
                schreibfehler.append(e)
                p.kill()

        def wache():
            while not zu_ende.wait(0.2):
                if stopp is not None and stopp.is_set():
                    zustand["warum"] = "angehalten"
                elif time.monotonic() - zustand["um"] > zeit:
                    zustand["warum"] = "zeit"
                else:
                    continue
                p.kill()
                return
        faeden = [threading.Thread(target=f, daemon=True) for f in (
            schreiben, wache, lambda: err.append(p.stderr.read()))]
        for f in faeden:
            f.start()
        try:
            letzte = self._lesen(p, zustand, zeile, datei)
        finally:
            zu_ende.set()
            if p.poll() is None:
                try:
                    p.wait(3)
                except subprocess.TimeoutExpired:
                    p.kill()
            p.wait()
            faeden[2].join(3)
            faeden[0].join(3)
            for s in (p.stdin, p.stdout, p.stderr):
                try:
                    s.close()
                except OSError:
                    pass
        if schreibfehler:
            raise ServerFehler("pc_datei", str(schreibfehler[0]))
        if letzte is None:
            if zustand["warum"]:
                raise ServerFehler(zustand["warum"])
            raise self._warum((err or [b""])[0].decode("utf-8", "replace"))
        if letzte.get("fehler"):
            raise ServerFehler(letzte["fehler"], letzte.get("text") or "")
        return letzte

    @staticmethod
    def _lesen(p, zustand, zeile, datei):
        """-> die letzte Zeile, oder None, wenn das Gespraech abriss."""
        aus = p.stdout
        while True:                       # was ~/.bashrc vorher sagt
            roh = aus.readline(65536)
            if not roh:
                return None
            if roh == MARKE:
                break
        while True:
            roh = aus.readline()
            zustand["um"] = time.monotonic()
            if not roh.endswith(b"\n"):
                return None
            try:
                d = json.loads(roh.decode("utf-8"))
            except ValueError:
                return None
            if d.get("ende"):
                return d
            if "laenge" not in d:
                if zeile:
                    zeile(d)
                continue
            schreiben, zu = datei(d) if datei else (lambda b: None,
                                                    lambda gut: None)
            rest, gut = d["laenge"], False
            try:
                while rest:
                    b = aus.read1(min(rest, HAPPEN))
                    if not b:
                        return None
                    zustand["um"] = time.monotonic()
                    schreiben(b)
                    rest -= len(b)
                schluss = json.loads(aus.readline().decode("utf-8") or "{}")
                gut = schluss.get("kaputt") is False
            except ValueError:
                return None
            finally:
                zu(gut)

    @staticmethod
    def _warum(text):
        t = text.lower()
        if "remote host identification has changed" in t:
            return ServerFehler("ausweis_neu", text[-400:])
        if "host key verification failed" in t:
            return ServerFehler("ausweis", text[-400:])
        if "permission denied" in t or "no such identity" in t:
            return ServerFehler("zugang", text[-400:])
        if "python3" in t and "not found" in t:
            return ServerFehler("kein_python")
        if re.search(r"timed out|could not resolve|refused|no route|"
                     r"unreachable|closed by|reset|lost", t):
            return ServerFehler("weg", text[-400:])
        return ServerFehler("abgerissen", text[-400:])

    # ----------------------------------------------- sichtbare Konsole
    def konsole_zeile(self, skript, mit_schluessel=True):
        """Die Befehlszeile fuer das Fenster. Das Skript reist als Base64
        mit: Darin gibt es kein Zeichen, das cmd oder die Shell verstuende.
        Eingaben kommen von /dev/tty, denn stdin ist das Skript."""
        b64 = base64.b64encode(skript.encode("utf-8")).decode("ascii")
        fern = ("F=$(mktemp) && echo %s | base64 -d >$F && bash $F </dev/tty"
                "; rm -f $F" % b64)
        ssh = subprocess.list2cmdline(self.ssh)
        if not ssh.startswith('"'):
            ssh = '"%s"' % ssh if len(self.ssh) == 1 else ssh
        schluessel = '-i "%s" -o IdentitiesOnly=yes ' % self.schluessel \
            if mit_schluessel else ""
        zeile = ('cmd.exe /d /c "title Dragend-Server & %s -t %s%s "%s" '
                 '& echo. & pause"' % (ssh, schluessel, self.ziel, fern))
        if len(zeile) > 8000:
            raise ServerFehler("zu_lang")
        return zeile

    def konsole(self, was):
        """Ein Fenster oeffnen. -> Popen, damit man das Ende merkt."""
        if was in ("einrichten", "entfernen"):
            s = {"einrichten": EINRICHTEN, "entfernen": ENTFERNEN}[was]
            zeile = self.konsole_zeile(
                s.replace("@SCHLUESSEL@",
                          schluessel_anlegen(self.schluessel)),
                was == "entfernen")
        else:
            zeile = self.konsole_zeile(KONSOLE[was])
        return subprocess.Popen(zeile, creationflags=NEUES_FENSTER)

    # ------------------------------------------------------- Dateien
    def holen(self, ordner, fortschritt=None, stopp=None, **angaben):
        """Vom Server auf den PC. Vorhandenes wird nie ersetzt: Dann heisst
        die neue Datei "Name (2)". -> (Pfade ganz oben, Dateien, kaputt)."""
        z = {"n": 0, "bytes": 0, "gesamt": 0, "kaputt": 0}
        oben, neu = {}, []

        def zeile(d):
            z["gesamt"] = d.get("gesamt", z["gesamt"])

        def datei(d):
            teile = [name_fuer_windows(t) for t in d["datei"].split("/")]
            if teile[0] not in oben:
                oben[teile[0]] = freier_name(ordner, teile[0])
                neu.append(os.path.join(ordner, oben[teile[0]]))
            teile[0] = oben[teile[0]]
            pfad = os.path.join(ordner, *teile)
            os.makedirs(lang(os.path.dirname(pfad)), exist_ok=True)
            if os.path.lexists(lang(pfad)):     # a?.txt und a*.txt
                pfad = os.path.join(os.path.dirname(pfad), freier_name(
                    os.path.dirname(pfad), os.path.basename(pfad)))
            f = open(lang(pfad + ".teil"), "wb")

            def schreiben(b):
                f.write(b)
                z["bytes"] += len(b)
                if fortschritt:
                    fortschritt(z["bytes"], z["gesamt"], z["n"])

            def zu(gut):
                f.close()
                if not gut:
                    z["kaputt"] += 1
                    os.remove(lang(pfad + ".teil"))
                    return
                if d.get("zeit"):
                    try:
                        os.utime(lang(pfad + ".teil"),
                                 (d["zeit"], d["zeit"]))
                    except (OSError, OverflowError):
                        pass
                os.replace(lang(pfad + ".teil"), lang(pfad))
                z["n"] += 1
            return schreiben, zu
        try:
            erg = self.ruf("holen", 90, zeile=zeile, datei=datei,
                           stopp=stopp, **angaben)
        except OSError as e:
            raise ServerFehler("pc_datei", str(e))
        return neu, z["n"], z["kaputt"] + erg.get("fehler", 0)

    def hoch(self, pfade, ziel, fortschritt=None, stopp=None):
        """Dateien und Ordner auf die USB-Platte."""
        alle, gesamt = sammeln(pfade)
        z = {"bytes": 0}

        def stuecke():
            for rel, pfad, groesse, zeit in alle:
                if pfad is None:
                    yield _zeile({"datei": rel, "ordner": True})
                    continue
                with open(lang(pfad), "rb") as f:
                    yield _zeile({"datei": rel, "laenge": groesse,
                                  "zeit": zeit})
                    rest = groesse
                    while rest:
                        b = f.read(min(rest, HAPPEN))
                        if not b:
                            raise OSError("%s wurde kuerzer" % pfad)
                        yield b
                        rest -= len(b)
                        z["bytes"] += len(b)
                        if fortschritt:
                            fortschritt(z["bytes"], gesamt, 0)
            yield _zeile({"schluss": True})
        return self.ruf("hoch", 90, sende=stuecke(), stopp=stopp, ziel=ziel,
                        gesamt=gesamt)["anzahl"]

    def mit_datei(self, was, roh, zeit=60, **angaben):
        """Eine Anfrage, der ein Block Bytes folgt (Paket, Sicherung)."""
        return self.ruf(was, zeit, sende=(roh[i:i + HAPPEN] for i in
                                          range(0, len(roh), HAPPEN)),
                        laenge=len(roh), **angaben)


def _zeile(d):
    return json.dumps(d).encode("ascii") + b"\n"


def lang(pfad):
    """Windows: auch Wege mit mehr als 260 Zeichen."""
    if os.name != "nt" or len(pfad) < 240 or pfad.startswith("\\\\?\\"):
        return pfad
    pfad = os.path.abspath(pfad)
    return "\\\\?\\UNC" + pfad[1:] if pfad.startswith("\\\\") \
        else "\\\\?\\" + pfad


def name_fuer_windows(name):
    """Ein Name vom Server, der auf dem PC keinen Schaden anrichtet."""
    n = re.sub(r'[<>:"/\\|?*\x00-\x1f\ud800-\udfff]', "_", name)
    n = n.rstrip(". ") or "_"
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", n):
        n = "_" + n
    return n


def freier_name(ordner, name):
    kopf, endung = os.path.splitext(name)
    if kopf.endswith(".tar"):
        kopf, endung = kopf[:-4], ".tar" + endung
    raus, i = name, 1
    while os.path.lexists(lang(os.path.join(ordner, raus))):
        i += 1
        raus = "%s (%d)%s" % (kopf, i, endung)
    return raus


def sammeln(pfade):
    """-> ([(Name dort, Pfad hier oder None, Groesse, Zeit)], Bytes)."""
    raus, gesamt = [], 0

    def dazu(rel, p):
        nonlocal gesamt
        st = os.stat(lang(p))
        raus.append((rel, p, st.st_size, st.st_mtime))
        gesamt += st.st_size
    for p in pfade:
        name = os.path.basename(os.path.normpath(p))
        if os.path.isdir(p):
            raus.append((name, None, 0, 0))
            for o, ds, fs in os.walk(p):
                ds.sort()
                rel = os.path.relpath(o, p).replace(os.sep, "/")
                vorn = name if rel == "." else name + "/" + rel
                if rel != ".":
                    raus.append((vorn, None, 0, 0))
                for f in sorted(fs):
                    dazu(vorn + "/" + f, os.path.join(o, f))
        else:
            dazu(name, p)
    return raus, gesamt


# ----------------------------------------------------- Bot von GitHub
def _web(url, zeit=15):
    req = urllib.request.Request(url, headers={"User-Agent": KENNUNG})
    try:
        with urllib.request.urlopen(req, timeout=zeit) as r:
            return r.read(8 << 20)
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise ServerFehler("internet", str(e))


def version_in(text):
    m = re.search(r'^VERSION = "([\w.]+)"', text, re.M)
    return m.group(1) if m else ""


def github_version(web=_web):
    return version_in(web("https://raw.githubusercontent.com/%s/main/"
                          "town_bot/town_kern.py" % REPO).decode("utf-8"))


def github_paket(web=_web, melden=None):
    """Das Linux-Paket des Bots aus dem Repo bauen, ohne die 70 MB des
    ganzen Projekts. Jede Datei wird mit ihrer Pruefsumme verglichen.
    -> (Bytes, Version)."""
    try:
        stand = json.loads(web("https://api.github.com/repos/%s/commits/main"
                               % REPO).decode("utf-8"))["sha"]
        baum = json.loads(web("https://api.github.com/repos/%s/git/trees/%s"
                              "?recursive=1" % (REPO, stand)
                              ).decode("utf-8"))["tree"]
    except (ValueError, KeyError, TypeError):
        raise ServerFehler("internet", "unerwartete Antwort")
    wahl = {}
    for e in baum:
        m = re.fullmatch(r"town_bot/(?:([\w\-]+\.py)|linux/"
                         r"([\w\-]+\.(?:sh|txt|md)))", e.get("path") or "")
        if m and e.get("type") == "blob":
            wahl[m.group(1) or m.group(2)] = e
    if "installieren.sh" not in wahl or "town_kern.py" not in wahl:
        raise ServerFehler("kein_paket")
    dateien = {}
    for i, (name, e) in enumerate(sorted(wahl.items()), 1):
        if melden:
            melden("Lade %s (%d von %d) ..." % (name, i, len(wahl)))
        roh = web("https://raw.githubusercontent.com/%s/%s/%s"
                  % (REPO, stand, e["path"]))
        if hashlib.sha1(b"blob %d\0" % len(roh) + roh).hexdigest() \
                != e.get("sha"):
            raise ServerFehler("internet", "Pruefsumme von %s" % name)
        dateien[name] = roh
    return packen(dateien), version_in(
        dateien["town_kern.py"].decode("utf-8"))


def packen(dateien):
    puffer = io.BytesIO()
    with tarfile.open(fileobj=puffer, mode="w:gz") as t:
        for name in sorted(dateien):
            info = tarfile.TarInfo("dragend_town_bot_linux/" + name)
            info.size = len(dateien[name])
            info.mode = 0o755 if name.endswith(".sh") else 0o644
            info.mtime = int(time.time())
            t.addfile(info, io.BytesIO(dateien[name]))
    return puffer.getvalue()


def paket_lesen(pfad):
    """Ein Paket von der Festplatte. -> (Bytes, Version)."""
    try:
        with open(pfad, "rb") as f:
            roh = f.read(20 << 20)
        with tarfile.open(fileobj=io.BytesIO(roh), mode="r:gz") as t:
            v = version_in(t.extractfile(
                "dragend_town_bot_linux/town_kern.py").read()
                .decode("utf-8"))
    except (OSError, tarfile.TarError, KeyError, EOFError, ValueError,
            AttributeError):
        raise ServerFehler("kein_paket")
    if not v:
        raise ServerFehler("kein_paket")
    return roh, v


def neuer(a, b):
    """Ist Fassung a neuer als b?"""
    def z(v):
        return [int(x) for x in re.findall(r"\d+", v or "")]
    return bool(z(a)) and z(a) > z(b)


# ----------------------------------------------------------- Anzeige
def groesse(n):
    if n is None:
        return "?"
    for e in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or e == "TB":
            return ("%d %s" % (n, e) if e in ("B", "KB")
                    else ("%.1f %s" % (n, e)).replace(".", ","))
        n /= 1024.0


def dauer(s):
    if s is None:
        return "?"
    s = int(s)
    if s < 60:
        return "%d s" % s
    if s < 3600:
        return "%d min" % (s // 60)
    if s < 86400:
        return "%d h %02d min" % (s // 3600, s % 3600 // 60)
    t = s // 86400
    return "%d Tag%s %d h" % (t, "" if t == 1 else "en", s % 86400 // 3600)


class Post(object):
    """Ergebnisse aus Faeden in den Faden der Oberflaeche."""

    def __init__(self):
        self.q = queue.Queue()

    def arbeit(self, fn, fertig=None, fehler=None):
        def lauf():
            try:
                erg = fn()
            except Exception as e:                       # noqa: BLE001
                self.q.put((fehler, e))
                return
            self.q.put((fertig, erg))
        threading.Thread(target=lauf, daemon=True).start()
