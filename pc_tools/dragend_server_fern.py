#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Server: der Teil, der AUF dem Linux-Server laeuft.

Er wird nicht installiert. Das Windows-Programm schickt diese Datei bei jeder
Anfrage ueber SSH mit und laesst sie einmal laufen. So passen beide Seiten
immer zusammen, und auf dem Server bleibt nichts zurueck.

GESPRAECH (stdin/stdout, siehe dragend_server_netz.py):
  hinein   eine Zeile JSON mit "was", danach je nach Anfrage Dateien
  heraus   MARKE, dann Zeilen JSON. Steht "laenge" darin, folgen so viele
           Bytes. Die letzte Zeile hat "ende": true und "ok" oder "fehler".

REGELN
  * Kein sudo mit Passwort. Erlaubt sind nur die wenigen systemctl-Befehle,
    die beim Einrichten freigegeben wurden.
  * Token und Schluessel gehen nie heraus. Ausnahmen: der neue Schluessel
    eines Spielers und die volle Sicherung, beides nur auf Knopfdruck.
  * Auf der USB-Platte bleibt jeder Weg unter ihrem Einhaengepunkt. Der
    Ordner dragend-town dort ist nur zu lesen. Haengt die Platte nicht,
    wird nichts geschrieben - es landete sonst auf dem Server selbst.
"""
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request

MARKE = b"\x02DRAGEND-FERN 1\n"
HEIM = os.path.expanduser("~")
MNT = "/mnt/dragend-usb"
EIGEN = "dragend-town"             # der Ordner des Bots auf der Platte
KORB = "Papierkorb"
VERSTECKT = ("$RECYCLE.BIN", "System Volume Information", "lost+found")
DIENSTE = {"bot": "dragend-town-bot", "netplay": "netplay-server"}
HAPPEN = 256 * 1024
RESERVE = 64 * 1024 * 1024
LISTE_MAX = 5000
PAKET_MAX = 20 * 1024 * 1024
WARTEN = 25.0                      # so lange darf der Bot zum Starten haben
TAG = re.compile(r"town_\d{4}-\d{2}-\d{2}\.db")
VOR = re.compile(r"vor_(?:update|zurueck)_[\w.\-]+\.db")
VOLL = re.compile(r"dragend-server-[\w\-]+\.tar\.gz")
VOR_BEHALTEN = 5
PAKET_NAME = re.compile(r"[A-Za-z0-9_\-]+\.(?:py|sh|txt|md)")


class Fehler(Exception):
    def __init__(self, grund, text=""):
        Exception.__init__(self, grund)
        self.grund = grund
        self.text = text


def town():
    return os.path.join(HEIM, "dragend-town")


# ------------------------------------------------------------ Gespraech
class Leitung(object):
    def __init__(self, ein, aus):
        self.ein, self.aus = ein, aus
        # True: Reisst die Verbindung ab, wird trotzdem zu Ende gemacht.
        # Ein halbes Update waere schlimmer als eins, das keiner sieht.
        self.zu_ende = False

    def zeile(self):
        roh = self.ein.readline(1 << 20)
        if not roh:
            raise Fehler("abgebrochen")
        return json.loads(roh.decode("utf-8"))

    def bytes_in(self, laenge, schreiben):
        rest = laenge
        while rest:
            b = self.ein.read(min(rest, HAPPEN))
            if not b:
                raise Fehler("abgebrochen")
            schreiben(b)
            rest -= len(b)

    def sende(self, d):
        try:
            self.aus.write(json.dumps(d).encode("ascii") + b"\n")
            self.aus.flush()
        except (OSError, ValueError):
            if not self.zu_ende:
                raise BrokenPipeError()

    def datei(self, pfad, **angaben):
        """Eine Datei schicken. Die Laenge steht vorn: Wird sie waehrenddessen
        kuerzer, kommen Nullen nach, und die naechste Zeile sagt es."""
        with open(pfad, "rb") as f:
            st = os.fstat(f.fileno())
            self.sende(dict(angaben, laenge=st.st_size, zeit=st.st_mtime))
            rest = st.st_size
            while rest:
                b = f.read(min(rest, HAPPEN))
                if not b:
                    break
                self.aus.write(b)
                rest -= len(b)
            kurz = rest
            while rest:
                n = min(rest, HAPPEN)
                self.aus.write(b"\0" * n)
                rest -= n
        self.sende({"geschickt": angaben.get("datei"), "kaputt": bool(kurz)})


# ------------------------------------------------------------- Helfer
def lauf(befehl, zeit=20, zeile=None):
    """-> (Ende, Ausgabe). Fehlt das Programm: (127, "")."""
    try:
        p = subprocess.Popen(befehl, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError:
        return 127, ""
    if zeile is None:
        try:
            aus, _ = p.communicate(timeout=zeit)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            return 124, ""
        return p.returncode, aus.decode("utf-8", "replace")
    alles = []
    for roh in iter(p.stdout.readline, b""):
        t = roh.decode("utf-8", "replace").rstrip()
        alles.append(t)
        zeile(t)
    return p.wait(), "\n".join(alles)


def config():
    try:
        with open(os.path.join(town(), "town_bot.json"),
                  encoding="utf-8-sig") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def lesen(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def bot_module():
    """Die Programmdateien des Bots, der dort wirklich laeuft."""
    if not os.path.isfile(os.path.join(town(), "town_verwalten.py")):
        raise Fehler("alter_bot")
    if town() not in sys.path:
        sys.path.insert(0, town())
    sys.dont_write_bytecode = True
    import town_kern
    import town_sicherung
    return town_kern, town_sicherung


def daten():
    K, _ = bot_module()
    pfad = os.path.join(town(), "town.db")
    if not os.path.isfile(pfad):
        raise Fehler("keine_town")
    return K.Daten(pfad)


def bot_version():
    m = re.search(r'^VERSION = "([\w.]+)"', lesen(
        os.path.join(town(), "town_kern.py")), re.M)
    return m.group(1) if m else ""


def platz(pfad):
    try:
        d = shutil.disk_usage(pfad)
        return {"gesamt": d.total, "frei": d.free}
    except OSError:
        return None


# ------------------------------------------------------------- Dienste
def systemctl(*was, sudo=False):
    if sudo:
        pfad = "/usr/bin/systemctl"
        if not os.path.exists(pfad) and os.path.exists("/bin/systemctl"):
            pfad = "/bin/systemctl"
        return lauf(["sudo", "-n", pfad] + list(was), 60)
    return lauf(["systemctl"] + list(was))


def rechte():
    """Ist die Freigabe da? "is-active" endet mit 0, 3 oder 4 - fragt sudo
    nach dem Passwort, ist es 1."""
    return systemctl("is-active", DIENSTE["bot"] + ".service",
                     sudo=True)[0] in (0, 3, 4)


def antwort(url):
    """-> dict, {} (antwortet, aber nicht mit JSON) oder None."""
    try:
        with urllib.request.urlopen(url, timeout=4) as r:
            roh = r.read(4000)
    except urllib.error.HTTPError:
        return {}
    except (OSError, ValueError):
        return None
    try:
        d = json.loads(roh.decode("utf-8"))
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def bot_antwort():
    try:
        port = int(config().get("port") or 8091)
    except (TypeError, ValueError):
        port = 8091
    return antwort("http://127.0.0.1:%d/" % port)


def netplay_antwort():
    m = re.search(r":(\d{2,5})/?$", str(config().get("netplay_adresse")
                                        or ""))
    return antwort("http://127.0.0.1:%s/version"
                   % (m.group(1) if m else 7845))


def dienst_stand(name):
    _e, aus = systemctl("show", DIENSTE[name] + ".service", "-p",
                        "ActiveState,SubState,LoadState,"
                        "ActiveEnterTimestampMonotonic,NRestarts")
    d = dict(z.split("=", 1) for z in aus.splitlines() if "=" in z)
    seit = None
    try:
        laeuft = float(lesen("/proc/uptime").split()[0])
        seit = int(laeuft - int(d["ActiveEnterTimestampMonotonic"]) / 1e6)
    except (KeyError, ValueError, IndexError):
        pass
    return {"da": d.get("LoadState") == "loaded",
            "an": d.get("ActiveState") == "active",
            "zustand": d.get("ActiveState") or "unbekannt",
            "seit": seit if seit is not None and seit >= 0 else None}


def warten_auf(name, an=True, version=None):
    """Nach Start oder Halt nachsehen, ob es stimmt."""
    ende = time.monotonic() + WARTEN
    while True:
        st = dienst_stand(name)
        if not an:
            if not st["an"]:
                return True
        elif st["an"]:
            a = bot_antwort() if name == "bot" else netplay_antwort()
            if a is not None and (version is None
                                  or a.get("version") == version):
                return True
        if time.monotonic() > ende:
            return False
        time.sleep(0.7)


def schalten(name, was):
    ende, aus = systemctl(was, DIENSTE[name] + ".service", sudo=True)
    if ende:
        raise Fehler("dienst" if rechte() else "rechte", aus[-400:])


def m_dienst(an, _l):
    name, was = an.get("dienst"), an.get("tat")
    if name not in DIENSTE or was not in ("start", "stop", "restart"):
        raise Fehler("unbekannt")
    schalten(name, was)
    if not warten_auf(name, was != "stop"):
        raise Fehler("startet_nicht", protokoll(name, 15))
    return {}


def m_neustart(_an, _l):
    ende, aus = systemctl("reboot", sudo=True)
    # Der Rechner kann schneller weg sein als die Antwort: 143 = beendet
    if ende not in (0, 143, -15, 124):
        raise Fehler("rechte", aus[-300:])
    return {}


def protokoll(name, n=200):
    _e, aus = lauf(["journalctl", "-u", DIENSTE[name], "-n", str(n),
                    "--no-pager", "-o", "short-iso"])
    return verdecken(aus)


def geheimnisse():
    """Werte aus town_bot.json, die in keinem Protokoll stehen sollen."""
    return [w for k, w in config().items() if isinstance(w, str)
            and len(w) >= 6 and re.search(r"(?i)token|key|schluessel", k)]


def verdecken(text):
    """Der Netplay-Server schreibt beim Start den Schluessel aller Spieler
    ins Protokoll. Das zeigt man schnell einmal her."""
    for w in geheimnisse():
        text = text.replace(w, "(verdeckt)")
    return re.sub(r"(?i)\b(\w*(?:key|token|passwor[dt])=)(?!<)\S+",
                  r"\1(verdeckt)", text)


def m_protokoll(an, _l):
    if an.get("dienst") not in DIENSTE:
        raise Fehler("unbekannt")
    return {"text": protokoll(an["dienst"],
                              max(10, min(3000, int(an.get("n") or 200))))}


# --------------------------------------------------------------- Stand
def rechner():
    d = {"name": lauf(["hostname"])[1].strip()[:60]}
    m = re.search(r'^PRETTY_NAME="?([^"\n]*)', lesen("/etc/os-release"), re.M)
    d["system"] = m.group(1) if m else ""
    try:
        d["laeuft"] = int(float(lesen("/proc/uptime").split()[0]))
        d["last"] = float(lesen("/proc/loadavg").split()[0])
    except (ValueError, IndexError):
        pass
    mem = {k: int(v) * 1024 for k, v in re.findall(
        r"^(\w+):\s+(\d+) kB", lesen("/proc/meminfo"), re.M)}
    if mem.get("MemTotal"):
        d["ram"] = {"gesamt": mem["MemTotal"],
                    "frei": mem.get("MemAvailable", 0)}
    grad = []
    basis = "/sys/class/thermal"
    for z in os.listdir(basis) if os.path.isdir(basis) else []:
        t = lesen(os.path.join(basis, z, "temp")).strip()
        if t.isdigit() and 0 < int(t) < 150000:
            grad.append(int(t) / 1000.0)
    d["grad"] = max(grad) if grad else None
    d["platz"] = platz("/")
    d["neustart_noetig"] = os.path.exists("/var/run/reboot-required")
    m = re.search(r"^(\d+) ", lesen(
        "/var/lib/update-notifier/updates-available"), re.M)
    d["updates"] = int(m.group(1)) if m else None
    return d


def m_stand(_an, _l):
    d = {"rechner": rechner(), "version": bot_version(), "rechte": rechte(),
         "bot": dienst_stand("bot"), "netplay": dienst_stand("netplay")}
    a = bot_antwort() if d["bot"]["an"] else None
    d["bot"]["antwortet"] = a is not None
    d["bot"]["version"] = (a or {}).get("version") or ""
    d["discord"] = (a or {}).get("discord") or ""
    d["netplay"]["antwortet"] = bool(d["netplay"]["an"]) and \
        netplay_antwort() is not None
    ende, aus = lauf(["tailscale", "funnel", "status"], 6)
    m = re.search(r"https://[^\s/]+", aus) if ende == 0 else None
    d["aussen"] = m.group(0) if m else ""
    try:
        da = daten()
        jetzt = time.time()
        d["online"] = da.online(jetzt)
        d["spieler"] = da.anzahl_spieler()
        d["anmelden"] = da.anmelden_offen()
    except Fehler as e:
        d["town"] = e.grund
    d["sicherung"] = {"lokal": tage(lokal())[:1], "usb": tage(usb())[:1],
                      "eingerichtet": bool(usb())}
    d["platte"] = platte_stand()
    return d


# ------------------------------------------------------ Spieler und Chat
def m_spieler(_an, _l):
    d = daten()
    return {"liste": d.spieler_liste(), "anmelden": d.anmelden_offen()}


def m_spieler_tat(an, _l):
    d, tat = daten(), an.get("tat")
    e = [x for x in d.spieler_liste() if x["id"] == an.get("id")
         and x["name"] == an.get("name")]
    if not e:
        raise Fehler("weg")
    e = e[0]
    if tat in ("sperren", "entsperren"):
        d.sperren(e["id"], tat == "sperren")
    elif tat in ("netplay_an", "netplay_aus"):
        if e["discord"]:
            raise Fehler("discord")
        d.netplay_erlauben(e["id"], tat == "netplay_an")
    elif tat == "schluessel":
        return {"schluessel": d.neuer_schluessel_fuer(e["id"])}
    elif tat == "loeschen":
        if e["gesperrt"]:
            raise Fehler("gesperrt")
        d.spieler_loeschen(e["id"])
    elif tat == "chat":
        return {"anzahl": d.chat_loeschen(sid=e["id"])}
    else:
        raise Fehler("unbekannt")
    return {}


def m_chat(_an, _l):
    K, _ = bot_module()
    return {"liste": [x for x in daten().verlauf(K.VERLAUF_MAX)
                      if x["art"] in ("nachricht", "discord")]}


def m_chat_weg(an, _l):
    if not isinstance(an.get("id"), int):
        raise Fehler("unbekannt")
    return {"anzahl": daten().chat_loeschen(eid=an["id"])}


def m_anmelden(an, _l):
    daten().anmelden_offen_setzen(an.get("an") is True)
    return {}


# --------------------------------------------------------- Sicherungen
def lokal():
    return os.path.join(town(), "sicherung")


def usb():
    o = config().get("sicherung_usb")
    return o if isinstance(o, str) and o.startswith("/") else ""


def voll():
    return os.path.join(HEIM, "dragend-sicherung")


def _eintraege(ordner, muster):
    raus = []
    try:
        namen = os.listdir(ordner) if ordner else []
    except OSError:
        namen = []
    for n in namen:
        if any(m.fullmatch(n) for m in muster):
            try:
                st = os.stat(os.path.join(ordner, n))
            except OSError:
                continue
            raus.append({"name": n, "groesse": st.st_size,
                         "zeit": st.st_mtime})
    return raus


def tage(ordner):
    return sorted(_eintraege(ordner, (TAG,)), key=lambda e: e["name"],
                  reverse=True)


def m_sicherungen(_an, _l):
    def neu(ordner, *m):
        return sorted(_eintraege(ordner, m), key=lambda e: e["zeit"],
                      reverse=True)
    return {"lokal": neu(lokal(), TAG, VOR), "usb": neu(usb(), TAG),
            "usb_da": bool(usb()) and os.path.isdir(usb()),
            "usb_an": bool(usb()), "voll": neu(voll(), VOLL),
            "voll_geht": os.path.isfile(os.path.join(
                HEIM, "dragend_server_linux", "sicherung.sh"))}


def sicherung_pfad(ort, name):
    ordner, muster = {"lokal": (lokal(), (TAG, VOR)), "usb": (usb(), (TAG,)),
                      "voll": (voll(), (VOLL,))}.get(ort, ("", ()))
    if not ordner or not isinstance(name, str) \
            or not any(m.fullmatch(name) for m in muster):
        raise Fehler("unbekannt")
    pfad = os.path.join(ordner, name)
    if not os.path.isfile(pfad):
        raise Fehler("weg")
    return pfad


def _kopie(ziel):
    """town.db sauber kopieren, auch im Betrieb, und nachsehen, ob sie sich
    lesen laesst."""
    _K, TS = bot_module()
    os.makedirs(os.path.dirname(ziel), mode=0o700, exist_ok=True)
    tmp = ziel + ".tmp"
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
        d = daten()
        try:
            d.sichern(tmp)
        finally:
            d.db.close()
        if not TS.ganz(tmp):
            raise Fehler("kopie")
        os.replace(tmp, ziel)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def _vorher(was):
    name = "vor_%s_%s.db" % (was, time.strftime("%Y-%m-%d_%H%M%S"))
    ziel = os.path.join(lokal(), name)
    _kopie(ziel)
    alte = sorted(n["name"] for n in _eintraege(lokal(), (VOR,))
                  if n["name"].startswith("vor_%s_" % was))
    for n in alte[:-VOR_BEHALTEN]:
        os.remove(os.path.join(lokal(), n))
    return ziel


def m_sichern(_an, _l):
    name = "town_%s.db" % time.strftime("%Y-%m-%d")
    ziel = os.path.join(lokal(), name)
    _kopie(ziel)
    d = {"name": name, "usb": None}
    if usb():
        d["usb"] = False
        if os.path.isdir(usb()):
            tmp = os.path.join(usb(), name + ".tmp")
            try:
                shutil.copyfile(ziel, tmp)
                if bot_module()[1].ganz(tmp):
                    os.replace(tmp, os.path.join(usb(), name))
                    d["usb"] = True
            except OSError:
                pass
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
    return d


def _inhalt(pfad):
    """Was steckt in dieser Sicherung? Nur lesen."""
    _K, TS = bot_module()
    if not TS.ganz(pfad):
        raise Fehler("kaputt")
    db = sqlite3.connect(pfad)
    try:
        s = db.execute("SELECT COUNT(*) FROM spieler").fetchone()[0]
        v = db.execute("SELECT COUNT(*), MAX(zeit) FROM verlauf").fetchone()
        return {"spieler": s, "verlauf": v[0], "zuletzt": v[1]}
    except sqlite3.Error:
        raise Fehler("kaputt")
    finally:
        db.close()


def _besorgen(an, leitung, ordner):
    """Die gemeinte Sicherung als Arbeitskopie: vom Server oder vom PC."""
    tmp = os.path.join(ordner, "town.db")
    if an.get("ort") == "pc":
        n = an.get("laenge")
        if not isinstance(n, int) or not 0 < n <= 2 << 30:
            raise Fehler("unbekannt")
        with open(tmp, "wb") as f:
            leitung.bytes_in(n, f.write)
    else:
        shutil.copyfile(sicherung_pfad(an.get("ort"), an.get("name")), tmp)
    return tmp


def m_ansehen(an, leitung):
    with tempfile.TemporaryDirectory(prefix="dragend_") as o:
        d = _inhalt(_besorgen(an, leitung, o))
    da = daten()
    d["jetzt"] = da.anzahl_spieler()
    return d


def m_zurueck(an, leitung):
    """Eine Sicherung einspielen. Der jetzige Stand wird vorher gesichert;
    startet der Bot danach nicht, kommt er von selbst zurueck."""
    if not rechte():
        raise Fehler("rechte")
    ziel = os.path.join(town(), "town.db")
    # im Bot-Ordner: os.replace geht nur auf demselben Laufwerk
    with tempfile.TemporaryDirectory(prefix=".zurueck_", dir=town()) as o:
        neu = _besorgen(an, leitung, o)
        _inhalt(neu)
        os.chmod(neu, 0o600)
        leitung.zu_ende = True
        leitung.sende({"zeile": "Halte den Bot an ..."})
        lief = dienst_stand("bot")["an"]
        schalten("bot", "stop")
        try:
            if not warten_auf("bot", False):
                raise Fehler("haelt_nicht")
            vorher = _vorher("zurueck")
            _tauschen(neu, ziel)
        except BaseException:
            if lief:
                systemctl("start", DIENSTE["bot"] + ".service", sudo=True)
            raise
        leitung.sende({"zeile": "Starte den Bot ..."})
        try:
            schalten("bot", "start")
            gut = warten_auf("bot")
        except Fehler:
            gut = False
        if not gut:
            systemctl("stop", DIENSTE["bot"] + ".service", sudo=True)
            warten_auf("bot", False)
            shutil.copyfile(vorher, neu)
            os.chmod(neu, 0o600)
            _tauschen(neu, ziel)
            systemctl("start", DIENSTE["bot"] + ".service", sudo=True)
            raise Fehler("zurueckgenommen")
    return {"vorher": os.path.basename(vorher)}


def _tauschen(neu, ziel):
    for e in ("-wal", "-shm", "-journal"):
        if os.path.exists(ziel + e):
            os.remove(ziel + e)
    os.replace(neu, ziel)


# ---------------------------------------------------------- Bot-Update
def _auspacken(roh, ordner):
    """Nur die flachen Dateien des Pakets, sonst nichts."""
    namen = []
    try:
        with tarfile.open(roh, "r:gz") as t:
            for m in t:
                teile = m.name.strip("/").split("/")
                if teile[0] == ".":
                    teile = teile[1:]
                if m.isdir():
                    continue
                if not m.isfile() or len(teile) != 2 or m.size > PAKET_MAX \
                        or not PAKET_NAME.fullmatch(teile[1]):
                    raise Fehler("kein_paket")
                with t.extractfile(m) as q, open(
                        os.path.join(ordner, teile[1]), "wb") as z:
                    shutil.copyfileobj(q, z)
                namen.append(teile[1])
    except (tarfile.TarError, EOFError, OSError, ValueError):
        raise Fehler("kein_paket")
    if "installieren.sh" not in namen or "town_kern.py" not in namen \
            or "dragend_town_bot.py" not in namen:
        raise Fehler("kein_paket")
    for n in namen:
        if n.endswith(".py"):
            try:
                with open(os.path.join(ordner, n), "rb") as f:
                    compile(f.read(), n, "exec")
            except (SyntaxError, ValueError):
                raise Fehler("kein_paket")
    m = re.search(r'^VERSION = "([\w.]+)"', lesen(
        os.path.join(ordner, "town_kern.py")), re.M)
    if not m:
        raise Fehler("kein_paket")
    return namen, m.group(1)


def m_update(an, leitung):
    """Paket pruefen, Spieler sichern, installieren, neu starten, nachsehen.
    Laeuft der neue Bot nicht, kommt der alte zurueck."""
    n = an.get("laenge")
    if not isinstance(n, int) or not 0 < n <= PAKET_MAX:
        raise Fehler("kein_paket")
    with tempfile.TemporaryDirectory(prefix="dragend_") as o:
        roh = os.path.join(o, "paket.tar.gz")
        with open(roh, "wb") as f:
            leitung.bytes_in(n, f.write)
        paket, alt = os.path.join(o, "paket"), os.path.join(o, "alt")
        os.mkdir(paket)
        os.mkdir(alt)
        namen, version = _auspacken(roh, paket)
        if not rechte():
            raise Fehler("rechte")
        if not os.path.isfile(os.path.join(town(), "town_kern.py")):
            raise Fehler("kein_bot")
        if os.path.isfile(os.path.join(town(), "town.db")):
            leitung.sende({"zeile": "Sichere Spieler und Chat ..."})
            _vorher("update")
        leitung.zu_ende = True
        # Merken, was es vorher gab
        gab = [x for x in namen if os.path.isfile(os.path.join(town(), x))]
        for x in gab:
            shutil.copy2(os.path.join(town(), x), os.path.join(alt, x))
        leitung.sende({"zeile": "Installiere Bot %s ..." % version})
        ende, _aus = lauf(["bash", os.path.join(paket, "installieren.sh"),
                           town()],
                          zeile=lambda t: leitung.sende({"zeile": t}))
        grund = "installieren" if ende else ""
        if not grund:
            leitung.sende({"zeile": "Starte den Bot neu ..."})
            try:
                schalten("bot", "restart")
                if not warten_auf("bot", version=version):
                    grund = "startet_nicht"
            except Fehler as e:
                grund = e.grund
        if grund:
            text = protokoll("bot", 15) if grund != "installieren" else ""
            leitung.sende({"zeile": "Das ging nicht. Hole den alten Bot "
                                    "zurueck ..."})
            for x in namen:
                ziel = os.path.join(town(), x)
                if x in gab:
                    shutil.copy2(os.path.join(alt, x), ziel)
                elif os.path.exists(ziel):
                    os.remove(ziel)
            systemctl("restart", DIENSTE["bot"] + ".service", sudo=True)
            raise Fehler("alter_laeuft" if warten_auf("bot")
                         else "beide_kaputt", text)
    return {"version": version}


# ---------------------------------------------------------- USB-Platte
def platte_da():
    return os.path.ismount(MNT)


def platte_stand():
    d = {"da": platte_da(), "eingerichtet": bool(usb())}
    if d["da"]:
        d.update(platz(MNT) or {})
    return d


def _pfad(rel, schreiben=False):
    if not platte_da():
        raise Fehler("keine_platte")
    if not isinstance(rel, str) or "\0" in rel or "\\" in rel:
        raise Fehler("unbekannt")
    teile = [t for t in rel.split("/") if t]
    if any(t in (".", "..") for t in teile):
        raise Fehler("unbekannt")
    if schreiben and teile and teile[0].lower() == EIGEN:
        raise Fehler("geschuetzt")
    pfad = os.path.join(MNT, *teile)
    wurzel = os.path.realpath(MNT)
    echt = os.path.realpath(pfad)
    if echt != wurzel and not echt.startswith(wurzel.rstrip(os.sep)
                                              + os.sep):
        raise Fehler("unbekannt")
    if schreiben and echt != wurzel and os.path.relpath(
            echt, wurzel).split(os.sep)[0].lower() == EIGEN:
        raise Fehler("geschuetzt")
    return pfad


def m_ordner(an, _l):
    pfad = _pfad(an.get("pfad") or "")
    raus, mehr = [], False
    try:
        with os.scandir(pfad) as it:
            for e in it:
                if e.name in VERSTECKT and not (an.get("pfad") or ""):
                    continue
                if len(raus) >= LISTE_MAX:
                    mehr = True
                    break
                try:
                    st = e.stat()
                    raus.append({"name": e.name, "ordner": e.is_dir(),
                                 "groesse": st.st_size,
                                 "zeit": st.st_mtime})
                except OSError:
                    continue
    except NotADirectoryError:
        raise Fehler("unbekannt")
    except OSError:
        raise Fehler("weg")
    raus.sort(key=lambda e: (not e["ordner"], e["name"].lower()))
    return dict(platte_stand(), liste=raus, mehr=mehr)


def _alle(pfad, name):
    """[(Pfad, Name fuer den PC)] - Ordner mit allem darin."""
    if not os.path.isdir(pfad):
        return [(pfad, name)]
    raus = []
    for o, ds, fs in os.walk(pfad):
        ds.sort()
        rel = os.path.relpath(o, pfad).replace(os.sep, "/")
        for f in sorted(fs):
            p = os.path.join(o, f)
            if os.path.isfile(p) and not os.path.islink(p):
                raus.append((p, "/".join(
                    [name] + ([] if rel == "." else [rel]) + [f])))
    return raus


def m_holen(an, leitung):
    """Dateien zum PC. Von der Platte: "pfade", eine Sicherung: "ort" und
    "name"."""
    if an.get("ort"):
        alle = [(sicherung_pfad(an["ort"], an.get("name")), an["name"])]
    else:
        alle = []
        for rel in an.get("pfade") or []:
            pfad = _pfad(rel)
            if not os.path.lexists(pfad) or pfad == MNT:
                raise Fehler("weg")
            alle += _alle(pfad, os.path.basename(pfad))
    gesamt = 0
    for p, _n in alle:
        gesamt += os.path.getsize(p)
    leitung.sende({"anzahl": len(alle), "gesamt": gesamt})
    fehler = 0
    for p, n in alle:
        try:
            leitung.datei(p, datei=n)
        except PermissionError:
            fehler += 1
            leitung.sende({"uebersprungen": n})
    return {"fehler": fehler}


def m_gibt_es(an, _l):
    ordner = _pfad(an.get("ziel") or "")
    return {"da": [n for n in an.get("namen") or [] if isinstance(n, str)
                   and "/" not in n and n not in ("", ".", "..")
                   and os.path.lexists(os.path.join(ordner, n))]}


def m_hoch(an, leitung):
    """Dateien vom PC auf die Platte. Halbe Dateien bleiben nie liegen."""
    ziel = an.get("ziel") or ""
    ordner = _pfad(ziel, True)
    if not os.path.isdir(ordner):
        raise Fehler("weg")
    frei = platz(ordner)
    if frei and frei["frei"] < int(an.get("gesamt") or 0) + RESERVE:
        raise Fehler("platz")
    n = 0
    while True:
        d = leitung.zeile()
        if d.get("schluss"):
            return {"anzahl": n}
        rel = "%s/%s" % (ziel, d.get("datei") or "")
        if not (d.get("datei") or "").strip("/"):
            raise Fehler("unbekannt")
        pfad = _pfad(rel, True)
        if d.get("ordner"):
            os.makedirs(pfad, exist_ok=True)
            continue
        if not isinstance(d.get("laenge"), int) or d["laenge"] < 0:
            raise Fehler("unbekannt")
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        if os.path.isdir(pfad):
            raise Fehler("ist_ordner")
        tmp = pfad + ".teil"
        try:
            with open(tmp, "wb") as f:
                leitung.bytes_in(d["laenge"], f.write)
            if isinstance(d.get("zeit"), (int, float)):
                os.utime(tmp, (d["zeit"], d["zeit"]))
            os.replace(tmp, pfad)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        n += 1
        leitung.sende({"fertig": d["datei"]})


def m_neuer_ordner(an, _l):
    name = an.get("name")
    if not isinstance(name, str) or not name.strip() or "/" in name:
        raise Fehler("unbekannt")
    pfad = _pfad("%s/%s" % (an.get("pfad") or "", name.strip()), True)
    try:
        os.mkdir(pfad)
    except FileExistsError:
        raise Fehler("gibt_es")
    return {}


def m_loeschen(an, _l):
    """In den Papierkorb der Platte. Was dort schon liegt, wird endgueltig
    geloescht."""
    pfade = an.get("pfade") or []
    n = 0
    for rel in pfade:
        pfad = _pfad(rel, True)
        teile = [t for t in rel.split("/") if t]
        if not teile or not os.path.lexists(pfad):
            raise Fehler("weg")
        if teile[0] == KORB:
            if an.get("endgueltig") is not True:
                raise Fehler("unbekannt")
            if os.path.isdir(pfad) and not os.path.islink(pfad):
                if len(teile) == 1:           # der Papierkorb selbst: leeren
                    for x in os.listdir(pfad):
                        y = os.path.join(pfad, x)
                        if os.path.isdir(y) and not os.path.islink(y):
                            shutil.rmtree(y)
                        else:
                            os.remove(y)
                else:
                    shutil.rmtree(pfad)
            else:
                os.remove(pfad)
        else:
            korb = os.path.join(MNT, KORB)
            os.makedirs(korb, exist_ok=True)
            name, i = teile[-1], 1
            while os.path.lexists(os.path.join(korb, name)):
                i += 1
                kopf, punkt, endung = teile[-1].rpartition(".")
                name = "%s (%d).%s" % (kopf, i, endung) if kopf \
                    else "%s (%d)" % (teile[-1], i)
            os.rename(pfad, os.path.join(korb, name))
        n += 1
    return {"anzahl": n}


# --------------------------------------------------------------- Start
def haupt(ein=None, aus=None):
    os.umask(0o077)
    if ein is None:
        ein, aus = sys.stdin.buffer, sys.stdout.buffer
        sys.stdout = sys.stderr       # nichts darf dazwischenreden
    leitung = Leitung(ein, aus)
    aus.write(MARKE)
    aus.flush()
    try:
        an = leitung.zeile()
        tat = globals().get("m_" + str(an.get("was")))
        if tat is None:
            raise Fehler("unbekannt")
        d = dict(tat(an, leitung) or {}, ok=True)
    except Fehler as e:
        d = {"fehler": e.grund, "text": e.text}
    except BrokenPipeError:
        return
    except Exception as e:                               # noqa: BLE001
        d = {"fehler": "unerwartet",
             "text": "%s: %s" % (type(e).__name__, e)}
    d["ende"] = True
    try:
        leitung.sende(d)
    except BrokenPipeError:
        pass


if __name__ == "__main__":
    haupt()
