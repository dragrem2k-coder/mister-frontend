#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dateien auf SD-Karte, USB-Platte und Netzlaufwerk, fuer Dragend PC
(Build 478).

NUTZER: "2 und 3 faende ich super" (3 = Dateien am PC ansehen) und "schoen
waere es ja auch die USB-Platte am MiSTer zu sehen und zu bearbeiten".

Ansehen, holen, hinaufschicken, umbenennen, neuer Ordner, loeschen. Loeschen
heisst: in den Papierkorb von fe/rom_loeschen.py, endgueltig weg ist es erst
beim Leeren am Fernseher. Ersetzt wird nur auf Wunsch, und auch dann kommt
die alte Datei vorher in den Papierkorb.

DAS SCHLOSS, siehe schloss():
  "zu"      weder lesen noch aendern: alles mit Zugangsdaten, versteckte
            Ordner, linux/, Scripts/, die Dateien direkt in frontend/
  "lesen"   ansehen und holen, aber nicht aendern: was MiSTer, die Cores
            und Dragend zum Laufen brauchen
  ""        frei
Es gilt fuer den Weg, der dasteht, UND fuer den Ort, zu dem er wirklich
fuehrt (Verknuepfungen). Ein vorhandener Name muss genau so im Ordner stehen:
Karten mit FAT finden eine Datei sonst auch unter "TOWN~1.JSO" oder mit einem
Punkt am Ende.

Erreichbar nur ueber fe/verwaltung.py. Aus mit frontend/pc_dateien_aus.
"""
import os
import re
import threading
import time

import fe.pc_zugriff as PCZ
import fe.rom_loeschen as RL

AUS = "/media/fat/frontend/pc_dateien_aus"
SEITE = 400                          # Eintraege je Anfrage
ORDNER_MAX = 500                     # Dateien, die auf einmal loeschbar sind
GEHEIM = frozenset((
    "town.json", "stream_config.json", "cifs_mount.ini", "user-startup.sh",
    "_user-startup.sh", "rclone.conf", "id_rsa", "id_ed25519",
    "authorized_keys"))
UEBERALL_ZU = frozenset((RL.KORB_NAME, "$recycle.bin",
                         "system volume information"))
SD_ZU = frozenset(("linux", "scripts"))
SD_LESEN = frozenset(("frontend", "dragend_osd", "config", "docs",
                      "zaparoo"))
# Ganz oben auf einem Laufwerk: diese Ordner selbst bleiben, wo sie sind.
# Umbenannt faende MiSTer darin nichts mehr.
HAUPT = frozenset(("games", "saves", "savestates"))
_NAME_SCHLECHT = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]')
_sperre = threading.Lock()
_geprueft = {}


def an():
    return not os.path.exists(AUS)


# ---------------------------------------------------------- das Schloss
def schloss(karte, teile, ordner=False):
    """karte: liegt es auf der SD-Karte? teile: der Weg ab dem Laufwerk."""
    t = [x.lower() for x in teile]
    if not t:
        return "lesen" if karte else ""
    if t[0] in UEBERALL_ZU or any(x.startswith(".") for x in t):
        return "zu"
    if any(x in GEHEIM or x.endswith((".patreonkey", ".pem", ".key"))
           or PCZ.geheim(x) for x in t):
        return "zu"
    if not karte:
        return ""
    if t[0] in SD_ZU or (t[0] == "frontend" and len(t) == 2 and not ordner):
        return "zu"
    if t[0] in SD_LESEN or t[0].startswith("_") or (
            len(t) == 1 and not ordner):
        return "lesen"
    return ""


def _strenger(a, b):
    return "zu" if "zu" in (a, b) else a or b


_lw = [-99, []]


def laufwerke():
    """Hoechstens alle 2 s neu gefragt: Ein Ordner mit vielen Eintraegen
    fragt sonst jedes Mal alle Laufwerke nach ihrem Platz."""
    if time.monotonic() - _lw[0] > 2:
        _lw[:] = [time.monotonic(), [w for w in PCZ.laufwerke()
                                     if RL._da(w["pfad"])]]
    return _lw[1]


def _wurzel(lw):
    for w in laufwerke():
        if w["pfad"] == lw:
            return w
    raise ValueError("Laufwerk nicht da")


def _teile(pfad):
    if not isinstance(pfad, str) or len(pfad) > 1024 or "\x00" in pfad \
            or "\\" in pfad:
        raise ValueError("nicht erlaubt")
    teile = pfad.split("/") if pfad else []
    if any(x in ("", ".", "..") for x in teile):
        raise ValueError("nicht erlaubt")
    return teile


def _steht_da(ordner, name):
    """Gibt es den Eintrag unter genau diesem Namen?"""
    p = os.path.join(ordner, name)
    if time.monotonic() - _geprueft.get(p, -99) < 30:
        return
    try:
        da = name in os.listdir(ordner)
    except OSError:
        da = False
    if not da:
        raise ValueError("nicht da")
    if len(_geprueft) > 200:
        _geprueft.clear()
    _geprueft[p] = time.monotonic()


def _ort(pfad):
    """(liegt auf der Karte, Teile ab dem Laufwerk) fuer den wirklichen Ort
    - oder ValueError ausserhalb aller Laufwerke."""
    echt = os.path.realpath(pfad)
    beste = None
    for w in laufwerke():
        b = os.path.realpath(w["pfad"]).rstrip("/")
        if (echt == b or echt.startswith(b + "/")) and (
                beste is None or len(b) > len(beste[0])):
            beste = (b, w["art"] == "sd")
    if beste is None:
        raise ValueError("nicht erlaubt")
    rest = echt[len(beste[0]):].strip("/")
    return beste[1], rest.split("/") if rest else []


def _schloss(w, pfad, teile):
    ordner = os.path.isdir(pfad)
    karte, echt = _ort(pfad)
    # Ein Netzlaufwerk unter /media/fat/cifs gehoert nicht zur Karte
    a = schloss(w["art"] == "sd", teile, ordner) \
        if w["art"] != "sd" or karte or os.path.islink(pfad) else ""
    return _strenger(a, schloss(karte, echt, ordner))


def _vorhanden(lw, pfad, aendern=False):
    """Der Weg zu etwas, das es gibt und das man lesen (aendern) darf."""
    if not an():
        raise ValueError("ausgeschaltet")
    w, teile = _wurzel(lw), _teile(pfad)
    p = w["pfad"]
    for x in teile:
        _steht_da(p, x)
        p = os.path.join(p, x)
    s = _schloss(w, p, teile)
    if s == "zu" or (aendern and (s or not teile)):
        raise ValueError("gesperrt")
    if aendern:
        # Kein Ordner, in dem ein anderes Laufwerk haengt (cifs)
        echt = os.path.realpath(p)
        if len(teile) == 1 and teile[0].lower() in HAUPT or any((os.path.realpath(x["pfad"]) + "/").startswith(echt + "/")
               for x in laufwerke()):
            raise ValueError("gesperrt")
    return p


def _neu(lw, ordner, name):
    """Der Weg zu etwas Neuem in einem vorhandenen, freien Ordner."""
    o = _vorhanden(lw, ordner)
    if not isinstance(name, str) or not name or len(
            name.encode("utf-8")) > 240 or _NAME_SCHLECHT.search(name) \
            or name != name.strip() or name.endswith("."):
        raise ValueError("Name nicht erlaubt")
    if not os.path.isdir(o):
        raise ValueError("nicht da")
    karte, echt = _ort(o)
    for datei in (True, False):
        # auch der Ordner selbst muss frei sein
        if schloss(karte, echt + [name], not datei) or (
                echt and schloss(karte, echt, True)):
            raise ValueError("gesperrt")
    return os.path.join(o, name)


# ------------------------------------------------------------- ansehen
def auflisten(lw, pfad, von):
    """Ordner zuerst, dann Dateien: [Name, Ordner?, Groesse, Zeit,
    Schloss]. In Stuecken, denn ein Ordner kann Tausende haben."""
    if not isinstance(von, int) or von < 0:
        raise ValueError("Bereich ungueltig")
    o = _vorhanden(lw, pfad)
    w, teile = _wurzel(lw), _teile(pfad)
    alle = []
    try:
        with os.scandir(o) as it:
            for e in it:
                try:
                    e.name.encode("utf-8")
                    alle.append((not e.is_dir(), e.name.lower(), e.name))
                except (UnicodeEncodeError, OSError):
                    continue
    except NotADirectoryError:
        raise ValueError("nicht da")
    alle.sort()
    karte, echt = _ort(o)
    raus = []
    for n, (datei, _k, name) in enumerate(alle[von:von + SEITE], 1):
        if n % 100 == 0:
            time.sleep(PCZ.PAUSE)
        p = os.path.join(o, name)
        try:
            st = os.stat(p)
            t = teile + [name]
            # Der wirkliche Ort nur, wo er anders sein kann: Verknuepfungen
            # und die oberste Ebene (dort haengen Netzlaufwerke)
            s = _schloss(w, p, t) if len(t) <= 2 or os.path.islink(p) \
                else _strenger(schloss(w["art"] == "sd" and karte, t,
                                       not datei),
                               schloss(karte, echt + [name], not datei))
        except (OSError, ValueError):
            continue                     # tote Verknuepfung
        raus.append([name, not datei, 0 if not datei else st.st_size,
                     int(st.st_mtime), s])
    # darf hier etwas Neues hinein?
    try:
        _neu(lw, pfad, "x")
        frei = True
    except ValueError:
        frei = False
    return {"von": von, "gesamt": len(alle), "eintraege": raus,
            "frei": frei, "bis": von + len(alle[von:von + SEITE])}


def teil(lw, pfad, von):
    """Hoechstens TEIL_MAX Bytes ab von. Leer heisst: zu Ende."""
    p = _vorhanden(lw, pfad)
    if not isinstance(von, int) or von < 0 or not os.path.isfile(p):
        raise ValueError("nicht da")
    with open(p, "rb") as f:
        f.seek(von)
        return f.read(PCZ.TEIL_MAX)


# ------------------------------------------------------------- aendern
def hinauf(lw, ordner, name, lesen, groesse, zeit=None, ersetzen=False):
    """Eine Datei annehmen. -> "neu" oder "ersetzt"."""
    ziel = _neu(lw, ordner, name)
    if not isinstance(groesse, int) or groesse < 0:
        raise ValueError("Angaben ungueltig")
    alt = os.path.lexists(ziel)
    if alt and (not ersetzen or os.path.isdir(ziel)):
        raise ValueError("gibt es schon")
    # erst ganz da, dann die alte weg: nie ohne beide
    zwischen = ziel + ".dragend_neu"
    try:
        PCZ._schreiben(zwischen, lesen, groesse, zeit if isinstance(
            zeit, int) and zeit > 0 else None)
        with _sperre:
            if os.path.lexists(ziel):
                if not ersetzen:
                    raise ValueError("gibt es schon")
                _in_den_korb([ziel], name)
            os.rename(zwischen, ziel)
    finally:
        if os.path.lexists(zwischen):
            os.remove(zwischen)
    return "ersetzt" if alt else "neu"


def umbenennen(lw, pfad, name):
    alt = _vorhanden(lw, pfad, aendern=True)
    ziel = _neu(lw, "/".join(_teile(pfad)[:-1]), name)
    with _sperre:
        # Nur Gross und klein anders: Auf der Karte ist das derselbe Name
        if os.path.lexists(ziel) and not (
                name.lower() == os.path.basename(alt).lower()
                and name != os.path.basename(alt)
                and name not in os.listdir(os.path.dirname(alt))):
            raise ValueError("gibt es schon")
        os.rename(alt, ziel)
        _geprueft.clear()


def neuer_ordner(lw, ordner, name):
    ziel = _neu(lw, ordner, name)
    if os.path.lexists(ziel):
        raise ValueError("gibt es schon")
    os.mkdir(ziel)


def _in_den_korb(dateien, titel, wurzel=None):
    plan = RL.Plan(titel)
    for d in dateien:
        plan.dazu(d)
    eintrag, grund = RL.verschieben(
        plan, "PC", extra={"pc": True}, wurzeln=(wurzel,) if wurzel else ())
    if eintrag is None:
        raise ValueError("Papierkorb: %s" % grund)
    return eintrag["id"]


def loeschen(lw, pfad):
    """In den Papierkorb. Ein leerer Ordner geht einfach weg. -> Kennung
    oder "" (leerer Ordner)."""
    p = _vorhanden(lw, pfad, aendern=True)
    if os.path.islink(p):
        raise ValueError("Verknuepfung")
    if os.path.ismount(p):
        raise ValueError("gesperrt")
    with _sperre:
        _geprueft.clear()
        if not os.path.isdir(p):
            return _in_den_korb([p], os.path.basename(p))
        w, dateien, ordner = _wurzel(lw), [], []
        karte, echt = _ort(p)
        for o, ds, fs in os.walk(p):
            ordner.append(o)
            hier = echt + [x for x in os.path.relpath(o, p).split("/")
                           if x != "."]
            for n in ds + fs:
                q = os.path.join(o, n)
                if os.path.islink(q) or os.path.ismount(q):
                    raise ValueError("Verknuepfung")
                if schloss(karte or w["art"] == "sd", hier + [n], n in ds):
                    raise ValueError("gesperrt")
            dateien += [os.path.join(o, n) for n in fs]
            if len(dateien) > ORDNER_MAX:
                raise ValueError("zu viele")
        kennung = _in_den_korb(sorted(dateien), os.path.basename(p)) \
            if dateien else ""
        for o in reversed(ordner):
            try:
                os.rmdir(o)              # nimmt nur leere
            except OSError:
                pass
        return kennung


# ----------------------------------------------------------- Papierkorb
def korb():
    """Was von hier aus geloescht wurde, neueste zuerst."""
    return [{"id": e["id"], "titel": e["titel"],
             "dateien": len(e["teile"]), "von": e["teile"][0]["von"],
             "groesse": sum(t["g"] for t in e["teile"])}
            for e in RL.laden() if (e.get("extra") or {}).get("pc")]


def zurueck(kennung):
    if not an():
        raise ValueError("ausgeschaltet")
    with _sperre:
        if not any(e["id"] == kennung for e in korb()):
            raise ValueError("nicht da")
        _e, wie = RL.zurueck(kennung)
        _geprueft.clear()
    if wie != "ok":
        raise ValueError({"besetzt": "gibt es schon"}.get(
            wie, "Papierkorb: " + wie))
