#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fehler melden (Build 356).

NUTZERWUNSCH: "Fehler melden" - ein Punkt im System-Menue, der alles,
was man fuer eine Fehlersuche braucht, in EINE Datei packt, die man
verschicken kann. Bisher hiess das: per SSH einloggen, /tmp/frontend.log
und /media/fat/frontend_crash.log einzeln abholen, und das Log in /tmp
ist nach einem Neustart weg.

IN DER ZIP-DATEI:
    info.txt              Fassung, Zeit, Python, Kernel, Speicher, freier
                          Platz, Laufwerke, Aufloesung, Bestand - und die
                          NAMEN der Einstellungsdateien (nicht ihr Inhalt)
    frontend.log          das Protokoll dieser Sitzung (/tmp)
    frontend_crash.log    das Absturzprotokoll (auf der Karte), das Ende
    dragend_bench.txt     der letzte Bench, falls einer in /tmp liegt

GESCHWAERZT WIRD VOR DEM PACKEN, nicht danach: die Datei ist zum
Weitergeben da. Ersetzt werden der RetroAchievements-Name und
-Schluessel aus /media/fat/frontend/retroachievements.cfg, das
OBS-Passwort aus stream_config.json und alles, was nach "passwort=",
"apikey: ...", "?y=..." und aehnlich aussieht. MiSTers eigene
/media/fat/retroachievements.cfg (mit Passwort) wird dafuer NICHT
geoeffnet - Dragend schreibt deren Inhalt nie ins Protokoll.

Geschrieben wird nach /media/fat/frontend/fehlerbericht, ueber .tmp und
os.replace(); die letzten BEHALTEN bleiben liegen. Nur
Standardbibliothek, laeuft auf dem MiSTer (Python 3.9).
"""
import json
import os
import platform
import re
import sys
import time
import zipfile

ORDNER = "/media/fat/frontend"
ZIEL = os.path.join(ORDNER, "fehlerbericht")
PRAEFIX = "Dragend_Fehlerbericht_"
BEHALTEN = 5
LOG = "/tmp/frontend.log"
CRASHLOG = "/media/fat/frontend_crash.log"
BENCH = "/tmp/dragend_bench.txt"
RA_CFG = os.path.join(ORDNER, "retroachievements.cfg")
STREAM_CFG = os.path.join(ORDNER, "stream_config.json")
TOWN_CFG = os.path.join(ORDNER, "town.json")
MAX_TEIL = 1024 * 1024          # je Datei hoechstens das ENDE davon

_SCHLUESSEL = re.compile(
    r"(?i)\b(pass(?:wor[dt])?|pwd|api[_-]?key|apikey|token|secret|"
    r"ssid|sspassword|devpassword|obs_password)\b(\"?\s*[=:]\s*\"?)"
    r"([^\s\"&,;]+)")
_URL = re.compile(
    r"(?i)([?&](?:y|z|u|p|key|apikey|token|password|ssid|sspassword)=)"
    r"[^&\s\"']+")
# Build 399: Discord-Webhooks (Dragend Town) - der Teil nach der Nummer
# ist der Schluessel. Auch wenn er nicht in town.json steht.
_WEBHOOK = re.compile(
    r"(?i)(discord(?:app)?\.com/api/webhooks/\d{0,4})\d*/[A-Za-z0-9_\-]+")


def _geheimnisse():
    """Werte, die woertlich ersetzt werden: (wert, ersatz)."""
    raus = []
    try:
        with open(RA_CFG, encoding="latin-1") as f:
            zeilen = [z.strip() for z in f.read().splitlines() if z.strip()]
        if zeilen:
            raus.append((zeilen[0], "<RA-Name>"))
        if len(zeilen) > 1:
            raus.append((zeilen[1], "<RA-Schluessel>"))
    except OSError:
        pass
    try:
        with open(STREAM_CFG, encoding="utf-8") as f:
            pw = json.load(f).get("obs_password") or ""
        if isinstance(pw, str) and pw:
            raus.append((pw, "<OBS-Passwort>"))
    except (OSError, ValueError, AttributeError):
        pass
    try:
        with open(TOWN_CFG, encoding="utf-8") as f:
            town = json.load(f)
        hook = town.get("webhook") or ""
        if isinstance(hook, str) and hook.strip():
            raus.append((hook.strip(), "<Discord-Webhook>"))
        # Build 400: der persoenliche Schluessel fuer den Town-Bot
        schl = town.get("schluessel") or ""
        if isinstance(schl, str) and schl.strip():
            raus.append((schl.strip(), "<Town-Schluessel>"))
    except (OSError, ValueError, AttributeError):
        pass
    # Kurze Werte nicht woertlich ersetzen: "a" oder "ab" wuerde den
    # ganzen Text zerhacken. Lange zuerst, damit ein Teilwort nicht
    # vor dem ganzen ersetzt wird.
    raus = [(w, e) for w, e in raus if len(w) >= 3]
    raus.sort(key=lambda p: -len(p[0]))
    return raus


def schwaerzen(text, geheim=None):
    if geheim is None:
        geheim = _geheimnisse()
    for wert, ersatz in geheim:
        text = text.replace(wert, ersatz)
    text = _SCHLUESSEL.sub(lambda m: m.group(1) + m.group(2) + "***", text)
    text = _WEBHOOK.sub(lambda m: m.group(1) + "…/****", text)
    return _URL.sub(lambda m: m.group(1) + "***", text)


def _ende(pfad):
    """Das Ende einer Datei als Text (hoechstens MAX_TEIL) oder None."""
    try:
        with open(pfad, "rb") as f:
            f.seek(0, os.SEEK_END)
            groesse = f.tell()
            f.seek(max(0, groesse - MAX_TEIL))
            roh = f.read()
    except OSError:
        return None
    text = roh.decode("utf-8", "replace")
    if groesse > MAX_TEIL:
        nl = text.find("\n")
        text = ("--- gekuerzt, nur die letzten %d KB ---\n"
                % (MAX_TEIL // 1024)) + text[nl + 1:]
    return text


def _lesen(pfad, n=4096):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            return f.read(n).strip()
    except OSError:
        return ""


def _build():
    try:
        p = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "LATEST_BUILD.json")
        with open(p, encoding="utf-8") as f:
            return str(json.load(f).get("build_id", "?"))
    except Exception:                                    # noqa: BLE001
        return "?"


def info_text(info=None, jetzt=None):
    """Der Steckbrief des Geraets, als Text."""
    jetzt = time.time() if jetzt is None else jetzt
    z = ["Dragend Fehlerbericht",
         "=" * 40,
         "Build        : %s" % _build(),
         "Erstellt     : %s" % time.strftime("%Y-%m-%d %H:%M:%S",
                                             time.localtime(jetzt)),
         "Python       : %s" % sys.version.split()[0],
         "Kernel       : %s" % platform.release()]
    up = _lesen("/proc/uptime").split()
    if up:
        try:
            z.append("Laeuft seit  : %.0f min" % (float(up[0]) / 60.0))
        except ValueError:
            pass
    mem = {}
    for zeile in _lesen("/proc/meminfo", 8192).splitlines():
        teile = zeile.split()
        if len(teile) >= 2 and teile[0] in ("MemTotal:", "MemAvailable:"):
            mem[teile[0]] = teile[1]
    if mem:
        z.append("Speicher     : %s kB frei von %s kB"
                 % (mem.get("MemAvailable:", "?"), mem.get("MemTotal:", "?")))
    last = _lesen("/proc/loadavg").split()
    if last:
        z.append("Last         : %s" % " ".join(last[:3]))
    try:
        st = os.statvfs("/media/fat")
        z.append("SD frei      : %.0f MB" % (st.f_bavail * st.f_frsize
                                              / 1048576.0))
    except OSError:
        pass
    laufwerke = [n for n in ("usb0", "usb1", "usb2", "usb3", "usb4", "usb5",
                             "network")
                 if os.path.isdir(os.path.join("/media", n))]
    if os.path.ismount("/media/fat/cifs"):
        laufwerke.append("cifs")
    z.append("Laufwerke    : %s" % (", ".join(laufwerke) or "nur SD"))
    for k, v in sorted((info or {}).items()):
        z.append("%-13s: %s" % (str(k)[:13], v))
    try:
        from fe import sicherung as _S
        namen = [n for n, _g in _S.dateien(ORDNER)]
    except Exception:                                    # noqa: BLE001
        namen = []
    z.append("")
    z.append("Einstellungsdateien (nur die Namen, %d):" % len(namen))
    for i in range(0, len(namen), 4):
        z.append("  " + "  ".join(namen[i:i + 4]))
    return "\n".join(z) + "\n"


def erstellen(info=None, ziel=None, jetzt=None):
    """Den Bericht packen. -> (pfad, [enthaltene Teile])."""
    ziel = ziel or ZIEL
    jetzt = time.time() if jetzt is None else jetzt
    geheim = _geheimnisse()
    teile = [("info.txt", schwaerzen(info_text(info, jetzt), geheim))]
    for name, pfad in (("frontend.log", LOG),
                       ("frontend_crash.log", CRASHLOG),
                       ("dragend_bench.txt", BENCH)):
        text = _ende(pfad)
        if text is not None:
            teile.append((name, schwaerzen(text, geheim)))
    os.makedirs(ziel, exist_ok=True)
    stempel = time.strftime("%Y-%m-%d_%H%M%S", time.localtime(jetzt))
    pfad = os.path.join(ziel, "%s%s.zip" % (PRAEFIX, stempel))
    tmp = pfad + ".tmp"
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for name, text in teile:
                z.writestr(name, text.encode("utf-8"))
        os.replace(tmp, pfad)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    _aufraeumen(ziel)
    return pfad, [n for n, _t in teile]


def _aufraeumen(ziel):
    try:
        alte = sorted(n for n in os.listdir(ziel)
                      if n.startswith(PRAEFIX) and n.endswith(".zip"))
    except OSError:
        return
    for n in alte[:-BEHALTEN] if len(alte) > BEHALTEN else ():
        try:
            os.remove(os.path.join(ziel, n))
        except OSError:
            pass
