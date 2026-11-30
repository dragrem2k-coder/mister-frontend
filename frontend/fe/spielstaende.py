# -*- coding: utf-8 -*-
"""Spielstaende sichern (Build 369).

VORSCHLAG, VOM NUTZER GEWAEHLT: "'Sicherung & Umzug' sichert heute
Einstellungen und Nutzerdaten, aber nicht saves/ und savestates/.
Ausgerechnet das ist unersetzlich. Eine Kopie auf USB oder NAS, wahlweise
automatisch einmal pro Woche; Zurueckspielen nur einzeln und mit
Rueckfrage, damit nie ein neuerer Spielstand ueberschrieben wird."

DER AUFBAU AUF DEM ZIEL (USB-Stick, USB-Platte oder NAS):

    <Ziel>/Dragend_Spielstaende/aktuell/saves/...       der Spiegel
    <Ziel>/Dragend_Spielstaende/aktuell/savestates/...
    <Ziel>/Dragend_Spielstaende/alt/<Zeitpunkt>/...     fruehere Fassungen

DIE REGELN, und jede hat einen Grund:
  * KOPIERT WIRD NUR, WAS SICH GEAENDERT HAT (Groesse oder Zeitstempel).
    Spielstaende sind klein, Savestates nicht - eine volle Kopie jede
    Woche waere unnoetig langsam.
  * IM SPIEGEL WIRD NIE GELOESCHT. Ist ein Spielstand auf der Karte weg,
    bleibt er auf dem Ziel - genau dafuer ist es da.
  * NICHTS GEHT VERLOREN: wird eine Datei im Spiegel ersetzt, wandert die
    alte vorher nach alt/<Zeitpunkt>/. Ein kaputter Spielstand, der sich
    eine Woche spaeter auf die Sicherung kopiert, ueberschreibt also nicht
    die letzte gute Fassung. Von alt/ bleiben die letzten ALT_BEHALTEN.
  * ZURUECKGESPIELT WIRD EINZELN, mit Rueckfrage; ist der Spielstand auf
    der Karte NEUER als der gesicherte, sagt das eine zweite Rueckfrage.
    Der Stand auf der Karte wird vorher auf das Ziel nach alt/ gelegt.
  * ATOMAR: jede Datei ueber .tmp und os.replace().
  * VOR DEM SPIEL WIRD ABGEBROCHEN (abbrechen()): eine automatische
    Sicherung, die noch laeuft, wenn ein Spiel startet, hoert zwischen
    zwei Dateien auf - ein Spiel schreibt gleich seine eigenen Staende.

Nur Standardbibliothek; Python 3.9.
"""
import json
import os
import shutil
import threading
import time

MISTER = "/media/fat"
QUELLEN = ("saves", "savestates")
ORDNER = "Dragend_Spielstaende"
AKTUELL = "aktuell"
ALT = "alt"
ALT_BEHALTEN = 10
WOCHE = 7 * 24 * 3600
EINSTELLUNGEN = "/media/fat/frontend/spielstaende.json"
# Wie viel Platz auf dem Ziel frei bleiben muss, zusaetzlich zur Kopie.
RESERVE = 32 * 1024 * 1024
NETZ_TYPEN = ("cifs", "smb3", "nfs", "nfs4", "sshfs", "fuse.sshfs")

_stop = threading.Event()
_laeuft = threading.Lock()


class SpielstandFehler(Exception):
    """Mit einem Text, der so auf den Bildschirm darf."""


# ---------------------------------------------------------------- Ziele
def _mounts(pfad="/proc/mounts"):
    try:
        with open(pfad, "r") as f:
            zeilen = f.read().splitlines()
    except OSError:
        return []
    raus = []
    for z in zeilen:
        teile = z.split()
        if len(teile) >= 3:
            raus.append((teile[1].replace("\\040", " "), teile[2]))
    return raus


def ziele(mounts=None, usb_wurzel="/media"):
    """[(Pfad, Art)] - Art "usb" oder "netz". MiSTers eigene Karte nie."""
    mounts = _mounts() if mounts is None else mounts
    raus, gesehen = [], set()
    for punkt, typ in mounts:
        if punkt in gesehen or punkt == MISTER or punkt == "/":
            continue
        if typ in NETZ_TYPEN and punkt.startswith("/media/"):
            raus.append((punkt, "netz"))
            gesehen.add(punkt)
        elif (punkt.startswith(usb_wurzel.rstrip("/") + "/usb")
              and typ not in ("tmpfs", "devtmpfs")):
            raus.append((punkt, "usb"))
            gesehen.add(punkt)
    raus.sort(key=lambda e: (e[1] != "usb", e[0]))
    return raus


# --------------------------------------------------------- Einstellungen
def einstellungen_laden(pfad=None):
    try:
        with open(pfad or EINSTELLUNGEN, "r", encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    if not isinstance(d, dict):
        d = {}
    d.setdefault("ziel", None)
    d.setdefault("auto", False)
    d.setdefault("zuletzt", 0)
    return d


def einstellungen_speichern(d, pfad=None):
    pfad = pfad or EINSTELLUNGEN
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)


def faellig(d, verfuegbar, jetzt=None):
    """Ist die woechentliche Sicherung faellig? Nur mit eingeschaltetem
    Automatik-Schalter, gewaehltem und eingestecktem Ziel."""
    jetzt = time.time() if jetzt is None else jetzt
    if not d.get("auto") or not d.get("ziel"):
        return False
    if d["ziel"] not in [p for p, _a in verfuegbar]:
        return False
    return jetzt - float(d.get("zuletzt") or 0) >= WOCHE


# ---------------------------------------------------------------- Sichern
def _dateien(wurzel):
    """Alle Dateien unter wurzel, als relative Pfade (sortiert)."""
    raus = []
    for ordner, unter, dateien in os.walk(wurzel):
        unter.sort()
        for d in sorted(dateien):
            if d.endswith(".tmp") or d.startswith("."):
                continue
            raus.append(os.path.relpath(os.path.join(ordner, d), wurzel))
    return raus


def _gleich(a, b):
    try:
        sa, sb = os.stat(a), os.stat(b)
    except OSError:
        return False
    # Auf FAT/exFAT haben Zeitstempel 2 s Raster - daher die Toleranz.
    return sa.st_size == sb.st_size and abs(sa.st_mtime - sb.st_mtime) < 2.1


def _kopieren(quelle, ziel):
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    tmp = ziel + ".tmp"
    try:
        shutil.copyfile(quelle, tmp)
        st = os.stat(quelle)
        try:
            os.utime(tmp, (st.st_atime, st.st_mtime))
        except OSError:
            pass
        os.replace(tmp, ziel)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _verschieben(quelle, ziel):
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    try:
        os.replace(quelle, ziel)
    except OSError:
        _kopieren(quelle, ziel)
        os.remove(quelle)


def _stempel(jetzt=None):
    return time.strftime("%Y-%m-%d_%H%M%S",
                         time.localtime(time.time() if jetzt is None
                                        else jetzt))


def _frei(pfad):
    try:
        st = os.statvfs(pfad)
        return st.f_bavail * st.f_frsize
    except OSError:
        return None


def abbrechen():
    """Eine laufende Sicherung zwischen zwei Dateien beenden."""
    _stop.set()


def sichern(ziel_wurzel, mister=None, fortschritt=None, jetzt=None):
    """Spiegelt saves/ und savestates/ nach <ziel>/Dragend_Spielstaende.
    Liefert {"neu", "geaendert", "gleich", "bytes", "abgebrochen"}."""
    mister = mister or MISTER
    if not ziel_wurzel or not os.path.isdir(ziel_wurzel):
        raise SpielstandFehler("Ziel nicht da: %s" % ziel_wurzel)
    if not _laeuft.acquire(False):
        raise SpielstandFehler("Es sichert schon")
    _stop.clear()
    try:
        basis = os.path.join(ziel_wurzel, ORDNER)
        stempel = _stempel(jetzt)
        plan = []
        for q in QUELLEN:
            qw = os.path.join(mister, q)
            if not os.path.isdir(qw):
                continue
            for rel in _dateien(qw):
                src = os.path.join(qw, rel)
                dst = os.path.join(basis, AKTUELL, q, rel)
                if os.path.exists(dst) and _gleich(src, dst):
                    plan.append((src, dst, q, rel, False))
                else:
                    plan.append((src, dst, q, rel, True))
        noetig = 0
        for src, dst, _q, _r, kopieren in plan:
            if kopieren:
                try:
                    noetig += os.path.getsize(src)
                except OSError:
                    pass
        frei = _frei(ziel_wurzel)
        if frei is not None and frei < noetig + RESERVE:
            raise SpielstandFehler(
                "Zu wenig Platz auf dem Ziel (%d MB frei, %d MB noetig)"
                % (frei // 1048576, (noetig + RESERVE) // 1048576))
        erg = {"neu": 0, "geaendert": 0, "gleich": 0, "bytes": 0,
               "abgebrochen": False}
        for i, (src, dst, q, rel, kopieren) in enumerate(plan):
            if _stop.is_set():
                erg["abgebrochen"] = True
                break
            if fortschritt:
                try:
                    fortschritt(i, len(plan))
                except Exception:                        # noqa: BLE001
                    pass
            if not kopieren:
                erg["gleich"] += 1
                continue
            if os.path.exists(dst):
                _verschieben(dst, os.path.join(basis, ALT, stempel, q, rel))
                erg["geaendert"] += 1
            else:
                erg["neu"] += 1
            _kopieren(src, dst)
            try:
                erg["bytes"] += os.path.getsize(dst)
            except OSError:
                pass
        _alt_aufraeumen(basis)
        return erg
    finally:
        _laeuft.release()


def _alt_aufraeumen(basis, behalten=None):
    behalten = ALT_BEHALTEN if behalten is None else behalten
    alt = os.path.join(basis, ALT)
    try:
        stempel = sorted(n for n in os.listdir(alt)
                         if os.path.isdir(os.path.join(alt, n)))
    except OSError:
        return
    for n in stempel[:-behalten] if behalten > 0 else stempel:
        shutil.rmtree(os.path.join(alt, n), ignore_errors=True)


# -------------------------------------------------------- Zurueckspielen
def gesichert(ziel_wurzel):
    """{System: [(quelle, rel, groesse, mtime)]} - was auf dem Ziel liegt.
    System ist der erste Ordner unter saves/ bzw. savestates/."""
    raus = {}
    basis = os.path.join(ziel_wurzel or "", ORDNER, AKTUELL)
    for q in QUELLEN:
        qw = os.path.join(basis, q)
        if not os.path.isdir(qw):
            continue
        for rel in _dateien(qw):
            p = os.path.join(qw, rel)
            try:
                st = os.stat(p)
            except OSError:
                continue
            system = rel.split(os.sep, 1)[0] if os.sep in rel else "-"
            raus.setdefault(system, []).append((q, rel, st.st_size,
                                                st.st_mtime))
    for liste in raus.values():
        liste.sort(key=lambda e: (e[1].lower(), e[0]))
    return raus


def vergleich(ziel_wurzel, quelle, rel, mister=None):
    """"fehlt" (auf der Karte nicht da), "gleich", "aelter" (die Karte
    hat einen aelteren Stand) oder "neuer" (die Karte ist NEUER)."""
    mister = mister or MISTER
    lokal = os.path.join(mister, quelle, rel)
    gs = os.path.join(ziel_wurzel, ORDNER, AKTUELL, quelle, rel)
    if not os.path.exists(lokal):
        return "fehlt"
    if _gleich(lokal, gs):
        return "gleich"
    try:
        return "neuer" if os.stat(lokal).st_mtime > os.stat(gs).st_mtime \
            else "aelter"
    except OSError:
        return "fehlt"


def zurueckspielen(ziel_wurzel, quelle, rel, mister=None, jetzt=None):
    """Den gesicherten Stand auf die Karte legen. Der Stand auf der Karte
    wandert vorher nach <ziel>/Dragend_Spielstaende/alt/<Zeitpunkt>_
    vor_zurueckspielen/ - auch ein Irrtum laesst sich zurueckholen."""
    mister = mister or MISTER
    if quelle not in QUELLEN or rel.startswith("..") or os.path.isabs(rel):
        raise SpielstandFehler("Ungueltiger Pfad")
    basis = os.path.join(ziel_wurzel, ORDNER)
    gs = os.path.join(basis, AKTUELL, quelle, rel)
    if not os.path.isfile(gs):
        raise SpielstandFehler("Auf dem Ziel nicht gefunden: %s" % rel)
    lokal = os.path.join(mister, quelle, rel)
    vorher = None
    if os.path.exists(lokal):
        vorher = os.path.join(basis, ALT, _stempel(jetzt)
                              + "_vor_zurueckspielen", quelle, rel)
        _kopieren(lokal, vorher)
    _kopieren(gs, lokal)
    return vorher
