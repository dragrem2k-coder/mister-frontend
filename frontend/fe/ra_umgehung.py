#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NES und SNES ueber den RA-Core - eine Umgehung (Build 378).

DER FEHLER (mit dem Nutzer per SSH eingegrenzt, siehe Build 377 und
tools/README.md): seit dem MiSTer-Hauptprogramm vom 3.12.2026 laedt eine
Startdatei (MGL) bei NES und SNES zwar den Core, aber nicht das Spiel -
laeuft nebenher ein Programm wie Dragend, startet der MiSTer teils neu.
Das OSD geht, andere Systeme gehen, und der RA-Core geht: der laeuft mit
seinem eigenen Hauptprogramm (/media/fat/MiSTer_RA, ueber
"[RA_*] main=MiSTer_RA" in der MiSTer.ini). Die Netplay-Fassungen von
NES und SNES laufen mit dem normalen Hauptprogramm und sind ebenfalls
betroffen (Rueckmeldung des Nutzers).

NUTZER: "Solange das nicht behoben ist, kannst du nicht auch, wenn man
im Frontend den Standard-Core waehlt, dafuer einfach den RA-Core
starten?"

WAS HIER PASSIERT: write_mgl() fragt umleiten(). Ist die Umgehung an,
ist das Hauptprogramm betroffen und gibt es einen RA-Core fuer das
System, wird statt des normalen (oder Netplay-)Cores der RA-Core in die
Startdatei geschrieben - mit seinem Setnamen, genau wie bei einer
ausdruecklichen RA-Wahl. Gewaehlt bleibt, was gewaehlt war; nur der
Start weicht aus.

WANN SIE GREIFT:
  * Schalter "AUTOMATISCH" (Vorgabe) - AUS ueber ra_umgehung_aus.
  * Das Hauptprogramm traegt eine Fassung ab ERSTE_FEHLERHAFTE
    ("$VER:261203" im Programm), oder seine Fassung ist nicht zu lesen.
    Ob MiSTer den Fehler behoben hat, kann das Frontend nicht wissen -
    dann den Schalter auf AUS stellen.
  * Nur NES und SNES (auch SMW-Hacks, die den SNES-Core nutzen), nie der
    SNES-Tracker (eigener Core, dafuer gibt es keinen RA-Core).

DIE URSACHE, GEFUNDEN IN BUILD 385: nicht NES und SNES an sich, sondern
der index= in der MGL. Das neue Hauptprogramm verlangt GENAU die Ziffer
des Ladeeintrags aus dem CONF_STR des Cores (NES "FS," -> 0, SNES "FS1,"
-> 1); vorher fiel es bei einer falschen Ziffer auf den ersten Eintrag
zurueck. Dragend schrieb NES 1 und SNES 0 (so stand es in der
MiSTer-Dokumentation). Mit den richtigen Ziffern (fe/systems.py) laden
NES und SNES wieder ueber den normalen Core - die Umgehung steht deshalb
seit Build 385 auf AUS und schaltet sich nur noch ein, wer AN_FLAG
anlegt (Menue: AUTOMATISCH). Der RA-Core lief, weil MiSTer_RA ein
aelteres Hauptprogramm ist.

Nur Standardbibliothek; Python 3.9.
"""
import os
import re

MISTER_BIN = "/media/fat/MiSTer"
AUS_FLAG = "/media/fat/frontend/ra_umgehung_aus"   # bis Build 384
AN_FLAG = "/media/fat/frontend/ra_umgehung_an"     # ab Build 385

# Die Aenderung, mit der es zeitlich zusammenfaellt, ist vom 2.12.2026
# ("mgl: start every item with submenu = -1"); das Programm beim Nutzer
# ist vom 3.12.
ERSTE_FEHLERHAFTE = 261202

# Kopf des Core-Namens -> Systemschluessel fuer find_ra_core().
SYSTEME = {"NES": "NES", "SNES": "SNES"}

# "$VER:261203" - manche Bauten schreiben das Jahr vierstellig
# ("$VER:20261203"); beides wird zu 261203.
_VER = re.compile(br"\$VER:(\d{8}|\d{6})(?!\d)")
_cache = {}


def an():
    """Build 385: Vorgabe AUS (die Ursache ist behoben, siehe oben). Ein
    altes AUS_FLAG spielt keine Rolle mehr."""
    return os.path.exists(AN_FLAG)


def toggle_an():
    """Umschalten; liefert den neuen Stand (True = automatisch)."""
    if an():
        try:
            os.remove(AN_FLAG)
        except OSError:
            pass
    else:
        try:
            os.makedirs(os.path.dirname(AN_FLAG), exist_ok=True)
            open(AN_FLAG, "w").close()
        except OSError:
            pass
    return an()


def main_version(pfad=None):
    """Die Fassung des MiSTer-Hauptprogramms als Zahl (261203) - oder
    None, wenn sie nicht zu lesen ist. Einmal je Datei gelesen (Groesse
    und Aenderungszeit), es sind gut 1,4 MB."""
    pfad = pfad or MISTER_BIN
    try:
        st = os.stat(pfad)
    except OSError:
        return None
    merk = (pfad, st.st_size, st.st_mtime)
    if merk in _cache:
        return _cache[merk]
    ver = None
    try:
        with open(pfad, "rb") as f:
            m = _VER.search(f.read())
        if m:
            ziffern = m.group(1).decode("ascii")
            ver = int(ziffern[2:] if len(ziffern) == 8 else ziffern)
    except (OSError, ValueError):
        ver = None
    _cache.clear()
    _cache[merk] = ver
    return ver


def betroffen(pfad=None):
    """Laeuft ein Hauptprogramm mit dem Fehler? Unbekannte Fassung zaehlt
    als betroffen - der RA-Core startet auf jeden Fall, der normale
    eben nicht."""
    v = main_version(pfad)
    return v is None or v >= ERSTE_FEHLERHAFTE


def system_zu(rbf):
    """"_Console/SNES_20260823" -> "SNES"; der Tracker und alles andere
    -> None."""
    name = os.path.basename(str(rbf or ""))
    if "tracker" in name.lower():
        return None
    return SYSTEME.get(name.split("_")[0])


def umleiten(rbf, setname=None, finder=None, pfad=None):
    """(rbf, setname) des RA-Cores, wenn umgeleitet werden soll - sonst
    None."""
    if setname and str(setname).startswith("RA_"):
        return None                       # ist schon der RA-Core
    sk = system_zu(rbf)
    if not sk or not an() or not betroffen(pfad):
        return None
    if finder is None:
        from fe.ra_core import find_ra_core as finder
    try:
        ra = finder(sk)
    except Exception:                                    # noqa: BLE001
        return None
    return tuple(ra) if ra else None
