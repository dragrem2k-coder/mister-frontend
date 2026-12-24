# -*- coding: utf-8 -*-
"""Netplay-Raeume am Fernseher (Build 424).

NUTZER: "kann man das [misternetplay] mit einbauen in Dragend Town?" -
"bitte bauen und fehlerfrei".

WOHER DIE RAEUME KOMMEN. Mit misternetplay (ab v0.8) haelt das
Netplay-Hauptprogramm des MiSTer (MiSTer_online, eingeschaltet mit
Scripts -> netplay_on) im Hauptmenue einen RAM-Ordner aktuell:

    <Karte>/_Netplay/_Join/<Gastgeber> - <Spiel> (<System>).mgl

eine Startdatei je wartendem Raum (NES, SNES, Game Boy 2P), alle drei
Sekunden vom Server geholt. Startet man so eine Datei, tritt MiSTer dem
Raum bei - genau wie im MiSTer-Menue unter Netplay -> Join. Dragend
liest nur diesen Ordner und startet die Datei; es braucht dafuer weder
den Schluessel noch eine eigene Verbindung zum Server. (Quelle: SPEC.md
von misternetplay, "The menu's Host and Join".)

WAS DRAGEND NICHT TUT: den Ordner _Host (die Spiele, die ein Server
verteilt) - Dragend verteilt keine Spiele. Und netplay.ini wird nur
gelesen (ob server= gesetzt ist); der Schluessel darin wird nie gelesen
oder gezeigt.

GELESEN WIRD NUR, nie geschrieben.
"""
import os
import re

WURZELN = ("/media/fat",)          # dazu /media/usbN (Speicher: USB)
USB_MUSTER = "/media"
NETPLAY_INI = "netplay.ini"
MISTER = "/media/fat/MiSTer"
MOUNTS = "/proc/mounts"
MGL_MAX = 4096
# "<host> - <game> (<system>)" und bei gleichen Namen " (2)" dahinter
_NAME = re.compile(r"^(?P<host>.+?) - (?P<spiel>.+?) \((?P<system>[^()]+)\)"
                   r"(?: \((?P<nr>\d{1,2})\))?$")
_RAUM = re.compile(r'<netplay\s+kind="room"\s+id="([0-9a-fA-F]{8})"')
_RBF = re.compile(r"<rbf>\s*([^<]+?)\s*</rbf>")
# System im Dateinamen -> Dragend-Systemschluessel (fuer Spielzeit, Cover)
SYSKEY = {"NES": "NES", "SNES": "SNES", "Game Boy 2P": "GAMEBOY"}

# Zustaende
KEIN_NETPLAY = "kein_netplay"     # keine Netplay-Cores auf der Karte
AUS = "aus"                       # Cores da, aber das normale MiSTer
KEIN_SERVER = "kein_server"       # netplay.ini ohne server=
NICHT_BEREIT = "nicht_bereit"     # Ordner (noch) nicht da
BEREIT = "bereit"


def wurzeln(media=USB_MUSTER):
    """Die Karte und jedes /media/usbN - MiSTer legt _Netplay in seinen
    Spieleordner (getRootDir(), bei "Speicher: USB" auf dem Stick)."""
    raus = list(WURZELN)
    try:
        for n in sorted(os.listdir(media)):
            if re.fullmatch(r"usb\d", n):
                raus.append(os.path.join(media, n))
    except OSError:
        pass
    return raus


def kerne_da(wurzel_liste=None):
    """Liegen Netplay-Cores auf der Karte (_Netplay/_Cores oder
    _Netplay)?"""
    for w in wurzel_liste or wurzeln():
        for ordner in ("_Netplay/_Cores", "_Netplay"):
            try:
                namen = os.listdir(os.path.join(w, ordner))
            except OSError:
                continue
            if any(n.lower().endswith(".rbf") and "netplay" in n.lower()
                   for n in namen):
                return True
    return False


_binaer_merk = {}


def netplay_an(pfad=MISTER):
    """Laeuft das Netplay-Hauptprogramm? Wie netplay_on.sh es prueft: es
    traegt "netplay.ini" in sich, das normale nicht. Gemerkt je Groesse
    und Zeit der Datei (gut 3 MB lesen nur einmal)."""
    try:
        st = os.stat(pfad)
    except OSError:
        return False
    k = (pfad, st.st_size, st.st_mtime_ns)
    if k in _binaer_merk:
        return _binaer_merk[k]
    gefunden = False
    try:
        with open(pfad, "rb") as f:
            rest = b""
            while True:
                stueck = f.read(1 << 20)
                if not stueck:
                    break
                if b"netplay.ini" in rest + stueck:
                    gefunden = True
                    break
                rest = stueck[-16:]
    except OSError:
        return False
    _binaer_merk.clear()
    _binaer_merk[k] = gefunden
    return gefunden


def server_eingetragen(wurzel_liste=None):
    """Steht in netplay.ini ein server=? (nur diese Zeile zaehlt; der
    Schluessel wird nicht gelesen)."""
    for w in wurzel_liste or wurzeln():
        try:
            with open(os.path.join(w, NETPLAY_INI), encoding="utf-8",
                      errors="replace") as f:
                for z in f:
                    z = z.strip()
                    if z[:7].lower() == "server=":
                        wert = re.split(r"\s[;#]", z[7:], 1)[0].strip()
                        if wert:
                            return True
        except OSError:
            continue
    return False


def join_ordner(wurzel_liste=None, mounts=MOUNTS):
    """Der RAM-Ordner _Netplay/_Join - der eingehaengte zuerst, sonst
    einer, den es gibt, sonst None."""
    eingehaengt = set()
    try:
        with open(mounts, encoding="utf-8", errors="replace") as f:
            for z in f:
                teile = z.split()
                if len(teile) > 1:
                    eingehaengt.add(teile[1].replace("\\040", " "))
    except OSError:
        pass
    da = None
    for w in wurzel_liste or wurzeln():
        p = os.path.join(w, "_Netplay", "_Join")
        if p in eingehaengt:
            return p
        if da is None and os.path.isdir(p):
            da = p
    return da


def raum_lesen(pfad):
    """(raum_id, rbf) aus einer Startdatei des Join-Ordners - oder None,
    wenn es keine Raum-Datei ist (etwa "+ Notices on.mgl")."""
    try:
        with open(pfad, "rb") as f:
            text = f.read(MGL_MAX).decode("utf-8", "replace")
    except OSError:
        return None
    m = _RAUM.search(text)
    r = _RBF.search(text)
    if not m or not r:
        return None
    return m.group(1).lower(), r.group(1)


def raeume(ordner):
    """[dict(pfad, host, spiel, system, syskey, id)] - die neuesten
    zuerst. Nur echte Raum-Dateien."""
    if not ordner:
        return []
    try:
        eintraege = list(os.scandir(ordner))
    except OSError:
        return []
    raus = []
    for e in eintraege:
        if not e.name.lower().endswith(".mgl") or e.name.startswith("+"):
            continue
        try:
            if not e.is_file():
                continue
            zeit = e.stat().st_mtime
        except OSError:
            continue
        gelesen = raum_lesen(e.path)
        if gelesen is None:
            continue
        m = _NAME.match(e.name[:-4])
        if m:
            host, spiel, system = (m.group("host"), m.group("spiel"),
                                   m.group("system"))
        else:
            host, spiel, system = "", e.name[:-4], ""
        raus.append({"pfad": e.path, "host": host, "spiel": spiel,
                     "system": system, "syskey": SYSKEY.get(system),
                     "id": gelesen[0], "zeit": zeit})
    raus.sort(key=lambda r: (-r["zeit"], r["spiel"].lower()))
    return raus


def zustand(wurzel_liste=None, mister=MISTER, mounts=MOUNTS):
    """(Zustand, Join-Ordner oder None) - siehe die Konstanten oben."""
    wl = wurzel_liste or wurzeln()
    if not kerne_da(wl):
        return KEIN_NETPLAY, None
    if not netplay_an(mister):
        return AUS, None
    if not server_eingetragen(wl):
        return KEIN_SERVER, None
    ordner = join_ordner(wl, mounts)
    if ordner is None:
        return NICHT_BEREIT, None
    return BEREIT, ordner


# ----------------------------------------------------------------------
# Build 449: der Join-Ordner UND die Town
# ----------------------------------------------------------------------
def _gleich(a, b):
    """Derselbe Raum, einmal als Startdatei, einmal vom Bot? Ohne Endung
    und Sonderzeichen verglichen (der Ordner saeubert die Namen)."""
    def k(r):
        spiel = re.sub(r"\.[A-Za-z0-9]{1,4}$", "", r.get("spiel") or "")
        return tuple(re.sub(r"[\W_]+", "", x).lower()
                     for x in (r.get("host") or "", spiel))
    return k(a) == k(b)


def nur_town(liste, town_liste):
    """Die Raeume, die nur der Bot kennt: misternetplay legt Startdateien
    nur fuer NES, SNES und Game Boy 2P an - GBA, Neo Geo, Arcade und PC
    fehlen im Join-Ordner immer."""
    return [r for r in town_liste or ()
            if not any(_gleich(r, e) for e in liste)]


def menue_text(t, town_liste=None):
    """Die Beschriftung im Systemmenue - mit Zahl, sobald eine der beiden
    Quellen etwas weiss."""
    zust, ordner = zustand()
    liste = raeume(ordner) if zust == BEREIT else []
    if zust != BEREIT and town_liste is None:
        return t("sys_netplay_raeume_aus")
    return t("sys_netplay_raeume",
             len(liste) + len(nur_town(liste, town_liste)))
