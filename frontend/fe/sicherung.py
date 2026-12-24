#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sicherung & Umzug (Build 356).

NUTZERWUNSCH: "Sicherung und Umzug" - Wertungen, Favoriten, Sammlungen,
Merker und Einstellungen in EINE Datei auf der Karte, und von dort
zurueck. Fuer den Fall, dass die Karte stirbt, und fuer den Umzug auf
eine neue Karte oder einen zweiten MiSTer.

WAS HINEINGEHT, ENTSCHEIDET EINE REGEL, KEINE LISTE. Alles, was Dragend
sich merkt, liegt als kleine Datei direkt in /media/fat/frontend:
Favoriten, Spielzeiten, Wertungen, Sammlungen, Filter, ausgeblendete
Eintraege - und die Schalter, die nur durch ihr Dasein wirken
("music_enabled", "zeitmaschine_aus", ...). Eine Liste der Namen waere
beim naechsten neuen Schalter schon veraltet. Die Regel:

    - nur Dateien direkt im Ordner, keine Unterordner (dort liegen
      Cover, Miniaturen, Hintergruende - gross und neu ladbar),
    - nur ohne Endung, .json oder .txt,
    - hoechstens MAX_DATEI gross,
    - nichts mit "cache" im Namen,
    - und nichts aus DRAUSSEN.

DRAUSSEN BLEIBT, und zwar beim Sichern UND beim Zurueckspielen:

    - Zugangsdaten. retroachievements.cfg (RA-Name und API-Schluessel)
      und stream_config.json (OBS-Passwort), seit Build 399 auch
      town.json (Discord-Webhook von Dragend Town). Eine Sicherung ist eine
      Datei, die man herumtraegt und verschickt - ein Schluessel hat
      darin nichts zu suchen. Nach einem Umzug traegt man ihn einmal
      neu ein. /media/fat/retroachievements.cfg (MiSTers eigene, mit
      Passwort) liegt ohnehin nicht in diesem Ordner und wird nie
      angefasst.
    - cover_basis.txt: wird nur gelesen und nie angelegt.
    - was zu DIESER Karte gehoert: der CRT-Merker (gehoert zur
      MiSTer.ini dieser Karte), die gesehenen Cores, "Ersteinrichtung
      erledigt" - auf einer neuen Karte soll die Einrichtung laufen.
    - Zwischenspeicher, die Dragend jederzeit neu baut.

ZURUECKSPIELEN HEISST: DANACH IST ES WIE DAMALS. Auch ein Schalter, der
heute an ist und damals aus war, ist danach wieder aus - sonst waere es
eine Mischung. Geloescht wird dabei nur, was die Regel oben zulaesst;
alles andere bleibt unberuehrt. Vorher wird der jetzige Stand selbst
gesichert ("vor dem Zurueckspielen"), damit sich auch ein Irrtum
zurueckholen laesst; davon bleiben die letzten VORHER_BEHALTEN.

GELESEN WIRD ERST ALLES, GESCHRIEBEN DANACH. Eine kaputte oder fremde
Datei bricht ab, bevor auch nur eine Datei ersetzt ist. Jede Datei geht
ueber .tmp und os.replace() - ein Stromausfall mitten im Schreiben
hinterlaesst die alte oder die neue Fassung, nie eine halbe.

Nur Standardbibliothek; laeuft auf dem MiSTer (Python 3.9).
"""
import json
import os
import re
import stat
import time
# Build 408: zipfile hier BEWUSST sofort und nicht ueber fe/faul.py -
# fe/rueckfall.py laeuft allein (vor dem Update) und holt dieses Modul
# als "import sicherung", ohne das Paket fe. zipfile laedt ohnehin
# fe/rueckfall.py beim Start.
import zipfile

ORDNER = "/media/fat/frontend"
ZIEL = os.path.join(ORDNER, "sicherung")
MANIFEST = "dragend_sicherung.json"
ART = "dragend-sicherung"
FASSUNG = 1
PRAEFIX = "Dragend_Sicherung_"
PRAEFIX_VORHER = "Dragend_vor_Zurueckspielen_"
# Build 357: die automatischen Sicherungen - einmal je Woche und vor
# jedem Update. Eigene Namen, eigene Grenzen: von Hand Gesichertes wird
# NIE von selbst geloescht, von den automatischen bleiben die letzten.
PRAEFIX_AUTO = "Dragend_Auto_"
PRAEFIX_UPDATE = "Dragend_vor_Update_"
MAX_DATEI = 2 * 1024 * 1024
MAX_GESAMT = 32 * 1024 * 1024
VORHER_BEHALTEN = 5
AUTO_BEHALTEN = 4
UPDATE_BEHALTEN = 3
AUTO_ABSTAND = 7 * 24 * 3600
# MiSTer hat keine Uhr mit Batterie: vor dem Zeitabgleich steht sie
# nahe 1970. Davor wird nichts "faellig" - sonst entstuende bei jedem
# Start ohne Netz eine Sicherung mit falschem Datum.
UHR_GUELTIG_AB = 1735689600          # 01.01.2025
AUTO_AUS = "sicherung_auto_aus"
ENDUNGEN = ("", ".json", ".txt")

DRAUSSEN = frozenset((
    # Zugangsdaten
    "retroachievements.cfg", "stream_config.json",
    # Build 399: die Discord-Webhook-Adresse von Dragend Town - wer sie
    # kennt, kann in den Kanal schreiben
    "town.json",
    # nur lesen, nie anlegen
    "cover_basis.txt",
    # gehoert zu dieser einen Karte ("disable" schaltet Dragend ab -
    # auf eine neue Karte mitgenommen, startete es dort nicht)
    "crt_menu_by_frontend", "crt_menu_pending_confirm", "core_neu.json",
    "core_stand.json", "setup_wizard_done", "disable",
    # baut Dragend selbst neu
    "games_cache.json", "art_leer.json", "zeitmaschine_jahre.json",
    "ra_achievements_cache.json", "ra_progress_summary.json",
    "ra_spielnummern.json", "update_check_state.json",
    "miniatur_auftrag.json", "rueckkehr_zeiten.json",
    # Build 360: der Bericht der Arcade-Pruefung (Build 359) - ein
    # Ergebnis, das jede Pruefung neu schreibt, und auf einer anderen
    # Karte stimmt er nicht.
    "arcade_pruefung.txt",
    # Build 453: welche Bilder die Startseite braucht (fuers Vorauslesen)
    "startliste.txt",
    # Build 456: gehoert zu den Programmen auf DIESER Karte
    "skripte_gemeldet.json",
    # Build 362: der Merker fuer MiSTers Hintergrundbild (fe/menu_bild.py)
    # beschreibt die menu.png DIESER Karte - zurueckgespielt auf eine
    # andere, waere er dort falsch (geschuetzt waere sie trotzdem: es
    # zaehlt die Pruefsumme).
    "menu_bild.json",
    # Build 442: welche Laufwerke und wie viele Spiele DIESE Karte hatte
    "aufraeumen.json",
    # gehoert zum Programm, nicht zum Nutzer
    "LATEST_BUILD.json", "VERSION", "package.json", "package-lock.json",
    "zufallszock_aliases_sample.json",
))

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{0,95}$")


class SicherungsFehler(Exception):
    """Mit einem Text, der so auf den Bildschirm darf."""


def gehoert_hinein(name):
    """Die Regel (siehe oben) - nur am Namen."""
    if not isinstance(name, str) or not _NAME.match(name):
        return False
    if name in DRAUSSEN or "cache" in name.lower():
        return False
    endung = os.path.splitext(name)[1].lower()
    return endung in ENDUNGEN


def dateien(ordner=None):
    """[(name, groesse)] - was jetzt gesichert wuerde, sortiert.
    Symbolische Verweise zaehlen nicht (lstat)."""
    ordner = ordner or ORDNER
    raus = []
    try:
        namen = os.listdir(ordner)
    except OSError:
        return raus
    for name in namen:
        if not gehoert_hinein(name):
            continue
        try:
            st = os.lstat(os.path.join(ordner, name))
        except OSError:
            continue
        if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_DATEI:
            continue
        raus.append((name, st.st_size))
    raus.sort()
    return raus


def _build():
    try:
        p = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "LATEST_BUILD.json")
        with open(p, encoding="utf-8") as f:
            return str(json.load(f).get("build_id", "?"))
    except Exception:                                    # noqa: BLE001
        return "?"


def _freier_name(ziel, praefix, jetzt):
    stempel = time.strftime("%Y-%m-%d_%H%M", time.localtime(jetzt))
    pfad = os.path.join(ziel, "%s%s.zip" % (praefix, stempel))
    n = 2
    while os.path.exists(pfad):
        pfad = os.path.join(ziel, "%s%s_%d.zip" % (praefix, stempel, n))
        n += 1
    return pfad


def sichern(ordner=None, ziel=None, praefix=PRAEFIX, jetzt=None):
    """Den jetzigen Stand in eine ZIP-Datei. -> (pfad, anzahl)."""
    ordner = ordner or ORDNER
    ziel = ziel or ZIEL
    jetzt = time.time() if jetzt is None else jetzt
    liste = dateien(ordner)
    os.makedirs(ziel, exist_ok=True)
    pfad = _freier_name(ziel, praefix, jetzt)
    tmp = pfad + ".tmp"
    inhalt = {}
    gesamt = 0
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for name, _groesse in liste:
                try:
                    with open(os.path.join(ordner, name), "rb") as f:
                        daten = f.read(MAX_DATEI + 1)
                except OSError:
                    continue
                if len(daten) > MAX_DATEI or gesamt + len(daten) > MAX_GESAMT:
                    continue
                gesamt += len(daten)
                z.writestr(name, daten)
                inhalt[name] = len(daten)
            z.writestr(MANIFEST, json.dumps({
                "art": ART, "fassung": FASSUNG, "build": _build(),
                "erstellt": time.strftime("%Y-%m-%d %H:%M",
                                          time.localtime(jetzt)),
                "dateien": inhalt}, ensure_ascii=False, indent=1))
        os.replace(tmp, pfad)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    return pfad, len(inhalt)


def pruefen(pfad):
    """Das Verzeichnis der Sicherung lesen und pruefen. -> dict.
    Wirft SicherungsFehler mit einem anzeigbaren Grund."""
    try:
        with zipfile.ZipFile(pfad) as z:
            try:
                roh = z.read(MANIFEST)
            except KeyError:
                raise SicherungsFehler("keine Dragend-Sicherung")
    except (OSError, zipfile.BadZipFile):
        raise SicherungsFehler("Datei nicht lesbar")
    try:
        m = json.loads(roh.decode("utf-8"))
    except ValueError:
        raise SicherungsFehler("Verzeichnis beschaedigt")
    if not isinstance(m, dict) or m.get("art") != ART \
            or not isinstance(m.get("dateien"), dict):
        raise SicherungsFehler("keine Dragend-Sicherung")
    if not isinstance(m.get("fassung"), int) or m["fassung"] > FASSUNG:
        raise SicherungsFehler("aus einer neueren Dragend-Fassung")
    return m


def liste(ziel=None):
    """Die Sicherungen im Ordner, neueste zuerst:
    [{pfad, datei, erstellt, anzahl, build, vorher}]. Kaputte fehlen."""
    ziel = ziel or ZIEL
    raus = []
    try:
        namen = os.listdir(ziel)
    except OSError:
        return raus
    for name in namen:
        if not name.lower().endswith(".zip"):
            continue
        pfad = os.path.join(ziel, name)
        try:
            m = pruefen(pfad)
            mtime = os.path.getmtime(pfad)
        except (SicherungsFehler, OSError):
            continue
        raus.append({"pfad": pfad, "datei": name,
                     "erstellt": str(m.get("erstellt", "?")),
                     "anzahl": len(m["dateien"]),
                     "build": str(m.get("build", "?")),
                     "vorher": name.startswith(PRAEFIX_VORHER),
                     "art": art(name),
                     "_mtime": mtime})
    raus.sort(key=lambda e: (e["erstellt"], e["_mtime"], e["datei"]),
              reverse=True)
    return raus


def _lesen(pfad):
    """Alle Dateien der Sicherung, die die Regel zulaesst: {name: bytes}
    und die Zahl der uebergangenen. Liest ALLES, bevor geschrieben
    wird."""
    pruefen(pfad)
    inhalt, uebergangen, gesamt = {}, 0, 0
    try:
        with zipfile.ZipFile(pfad) as z:
            for info in z.infolist():
                name = info.filename
                if name == MANIFEST:
                    continue
                if not gehoert_hinein(name) or info.file_size > MAX_DATEI:
                    uebergangen += 1
                    continue
                daten = z.read(info)
                if len(daten) > MAX_DATEI:
                    uebergangen += 1
                    continue
                gesamt += len(daten)
                if gesamt > MAX_GESAMT:
                    raise SicherungsFehler("Sicherung zu gross")
                inhalt[name] = daten
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError):
        raise SicherungsFehler("Datei nicht lesbar")
    return inhalt, uebergangen


def art(datei):
    """Woher eine Sicherung stammt: hand, auto, update oder vorher."""
    for praefix, a in ((PRAEFIX_VORHER, "vorher"), (PRAEFIX_AUTO, "auto"),
                       (PRAEFIX_UPDATE, "update")):
        if datei.startswith(praefix):
            return a
    return "hand"


def _aufraeumen(ziel, welche="vorher", behalten=None):
    """Von einer Art nur die neuesten behalten. "hand" nie."""
    if welche == "hand":
        return
    if behalten is None:
        behalten = {"vorher": VORHER_BEHALTEN, "auto": AUTO_BEHALTEN,
                    "update": UPDATE_BEHALTEN}[welche]
    alte = [e for e in liste(ziel) if e["art"] == welche]
    for e in alte[behalten:]:
        try:
            os.remove(e["pfad"])
        except OSError:
            pass


# ======================================================================
# BUILD 357: AUTOMATISCH - JEDE WOCHE UND VOR JEDEM UPDATE
# ======================================================================
def _ziel_fuer(ordner, ziel):
    """Der Sicherungsordner zu einem Frontend-Ordner: der eingestellte
    fuer den eingestellten, sonst <ordner>/sicherung (Installer)."""
    if ziel:
        return ziel
    if ordner == ORDNER:
        return ZIEL
    return os.path.join(ordner, "sicherung")


def auto_an(ordner=None):
    """Vorgabe AN. Der Schalter ist eine Datei, die mitgesichert wird."""
    return not os.path.exists(os.path.join(ordner or ORDNER, AUTO_AUS))


def auto_umschalten(ordner=None):
    """-> neuer Stand (True = an)."""
    flag = os.path.join(ordner or ORDNER, AUTO_AUS)
    try:
        if auto_an(ordner):
            os.makedirs(os.path.dirname(flag), exist_ok=True)
            open(flag, "w").close()
        else:
            os.remove(flag)
    except OSError:
        pass
    return auto_an(ordner)


def woechentlich_faellig(ziel=None, jetzt=None):
    """Ist eine Wochen-Sicherung faellig? Nicht, wenn die Uhr noch nicht
    gestellt ist, und nicht, wenn die letzte in der Zukunft liegt (Uhr
    zurueckgesprungen) - lieber eine Woche Pause als jeden Start eine."""
    jetzt = time.time() if jetzt is None else jetzt
    if jetzt < UHR_GUELTIG_AB:
        return False
    letzte = None
    for e in liste(ziel or ZIEL):
        if e["art"] == "auto":
            letzte = e["_mtime"] if letzte is None else max(letzte,
                                                            e["_mtime"])
    if letzte is None:
        return True
    return letzte <= jetzt and jetzt - letzte >= AUTO_ABSTAND


def woechentlich(ordner=None, ziel=None, jetzt=None):
    """Die Wochen-Sicherung, wenn sie an und faellig ist. -> Pfad/None."""
    ordner = ordner or ORDNER
    ziel = _ziel_fuer(ordner, ziel)
    if not auto_an(ordner) or not dateien(ordner) \
            or not woechentlich_faellig(ziel, jetzt):
        return None
    pfad, _n = sichern(ordner, ziel, PRAEFIX_AUTO, jetzt)
    if jetzt is not None:
        # Mit vorgegebener Zeit (Pruefstand): die Datei bekommt genau
        # diese - woechentlich_faellig() liest das Datum der Datei.
        try:
            os.utime(pfad, (jetzt, jetzt))
        except OSError:
            pass
    _aufraeumen(ziel, "auto")
    return pfad


def vor_update(ordner=None, ziel=None, jetzt=None):
    """Vor einem Update (aus dem Installer). -> Pfad/None."""
    ordner = ordner or ORDNER
    ziel = _ziel_fuer(ordner, ziel)
    if not auto_an(ordner) or not dateien(ordner):
        return None
    pfad, _n = sichern(ordner, ziel, PRAEFIX_UPDATE, jetzt)
    _aufraeumen(ziel, "update")
    return pfad


def zurueckspielen(pfad, ordner=None, ziel=None, jetzt=None):
    """Den Stand aus der Sicherung herstellen.
    -> {geschrieben, entfernt, uebergangen, vorher}."""
    ordner = ordner or ORDNER
    ziel = ziel or ZIEL
    inhalt, uebergangen = _lesen(pfad)
    vorher, _n = sichern(ordner, ziel, PRAEFIX_VORHER, jetzt)
    geschrieben = 0
    for name in sorted(inhalt):
        ziel_datei = os.path.join(ordner, name)
        if os.path.islink(ziel_datei) or os.path.isdir(ziel_datei):
            uebergangen += 1
            continue
        tmp = ziel_datei + ".tmp"
        with open(tmp, "wb") as f:
            f.write(inhalt[name])
        os.replace(tmp, ziel_datei)
        geschrieben += 1
    entfernt = 0
    for name, _g in dateien(ordner):
        if name not in inhalt:
            try:
                os.remove(os.path.join(ordner, name))
                entfernt += 1
            except OSError:
                pass
    _aufraeumen(ziel, "vorher")
    return {"geschrieben": geschrieben, "entfernt": entfernt,
            "uebergangen": uebergangen, "vorher": vorher}
