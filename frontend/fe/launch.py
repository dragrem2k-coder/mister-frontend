#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Core-Start-Hilfsfunktionen: MGL-Startdatei erzeugen (write_mgl),
Scripts-Ordner auflisten (scan_scripts), aktuell laufenden Core
abfragen/wechseln (current_core/launch_core). Ausgelagert aus
frontend.py (Modularisierung, Git-Branch 'modular-refactor').

SCRIPTS_DIR hier bewusst noch einmal definiert (nicht importiert) -
wird auch von der Frontend-Klasse selbst gebraucht (run_script()-
Aufrufe), ein Ruecksfall-Import haette einen Zirkelbezug ausgeloest
(frontend.py laeuft als Hauptskript, nicht als benanntes,
importierbares Modul). Fester Pfad, kein Synchronisierungsrisiko.
"""
import os, glob

def _log(text):
    try:
        from fe.log import LOG
        LOG(text)
    except Exception:                                    # noqa: BLE001
        pass


SCRIPTS_DIR = "/media/fat/Scripts"
MGL_TMP     = "/tmp/frontend_launch.mgl"
CORENAME    = "/tmp/CORENAME"
MISTER_CMD  = "/dev/MiSTer_cmd"

# ---------------------------------------------------------------------------
# DER INDEX AUS DER SYSTEMTABELLE (Build 385)
#
# Seit dem MiSTer-Hauptprogramm vom 2./3.12.2026 muss index= genau zum
# Ladeeintrag des Cores passen (siehe den Kommentar ueber GAME_SYSTEMS in
# fe/systems.py). Die Systemtabelle ist korrigiert - aber die Startwerte
# stehen auch GEMERKT herum: in "Zuletzt gespielt", im Zufalls-Zock-Topf,
# in Sammlungen. Die tragen noch die alten Ziffern. Deshalb gilt beim
# Schreiben der MGL immer die Tabelle, wenn sie Core und Endung kennt.
# ---------------------------------------------------------------------------
import re as _re

_DATUM = _re.compile(r"_\d{8}.*$")
_TABELLE = []


def _core_kopf(rbf):
    """"_Console/SNES_20260823" -> "snes"; "_Console/SNES" -> "snes"."""
    return _DATUM.sub("", os.path.basename(str(rbf or ""))).lower()


def _index_tabelle():
    if not _TABELLE:
        tab = {}
        try:
            from fe.systems import GAME_SYSTEMS, OPTIONAL_GAME_SYSTEMS
            for e in list(GAME_SYSTEMS) + list(OPTIONAL_GAME_SYSTEMS):
                kopf = _core_kopf(e[3])
                for endung, (_dl, ft, ix) in e[4].items():
                    k = (kopf, endung.lower())
                    if k in tab and tab[k] != (ft, ix):
                        tab[k] = None        # zwei Systeme, zwei Werte
                    else:
                        tab[k] = (ft, ix)
        except Exception as e:                           # noqa: BLE001
            _log("write_mgl: Systemtabelle nicht lesbar: %s" % e)
        _TABELLE.append(tab)
    return _TABELLE[0]


def index_aus_system(rbf, rom_path, ftype, index):
    """(ftype, index) so, wie die Systemtabelle sie fuer diesen Core und
    diese Endung nennt; kennt sie das Paar nicht (oder nennen zwei
    Systeme Verschiedenes), bleibt es bei den uebergebenen Werten."""
    if ftype not in ("f", "s"):
        return ftype, index
    endung = os.path.splitext(str(rom_path or ""))[1].lower()
    wert = _index_tabelle().get((_core_kopf(rbf), endung))
    return wert if wert else (ftype, index)


# Build 470: was write_mgl() zuletzt geschrieben hat - fe/stelle.py muss
# wissen, welches Spiel mit welchem Core gleich laeuft.
_START = [None]


def start_holen(pfad):
    """{"rom", "rbf", "setname"} des Starts, der jetzt mit dieser
    Startdatei beginnt - einmal. None bei Arcade, Computern, fertigen MGLs
    und in der Vorfuehrung (merken=False)."""
    start, _START[0] = _START[0], None
    return start if pfad == MGL_TMP else None


def write_mgl(rbf, rom_path, delay, ftype, index, setname=None,
              merken=True):
    """MGL-Startdatei erzeugen (Pfad-Konvention wie in mrext).
    setname (optional): fuer RA-Cores noetig (siehe find_ra_core()) -
    <setname same_dir="1">...</setname> zwischen <rbf> und <file>,
    exakt wie in einer echten .mgl-Datei von sage2050s Werkzeug
    verifiziert.
    merken=False (Build 469): Vorfuehrung und Attract-Modus - dann wird
    fuer eigene Einstellungen nichts angelegt, siehe fe/eigen.py."""
    # Build 330: die Computer-Systeme (C64, Amiga, Amstrad, ao486) haben
    # Sonderfaelle - siehe mgl_inhalt() in fe/computer.py. Eine fertige
    # MGL einer Sammlung (0MHz-DOS) wird unveraendert gestartet.
    _START[0] = None
    if ftype == "mgl":
        return rom_path
    # Build 385: der Index, den das MiSTer-Hauptprogramm jetzt verlangt.
    _neu = index_aus_system(rbf, rom_path, ftype, index)
    if _neu != (ftype, index):
        _log("write_mgl: type/index %s/%s -> %s/%s (%s)"
             % (ftype, index, _neu[0], _neu[1], _core_kopf(rbf)))
        ftype, index = _neu
    # Build 378: NES/SNES ueber den RA-Core, solange das MiSTer-
    # Hauptprogramm sie aus einer MGL nicht laedt - siehe
    # fe/ra_umgehung.py.
    try:
        from fe.ra_umgehung import umleiten
        _ra = umleiten(rbf, setname)
        if _ra:
            _log("write_mgl: UMGEHUNG - %s ueber den RA-Core %s gestartet "
                 "(MiSTer-Hauptprogramm laedt NES/SNES aus einer MGL "
                 "nicht)" % (rbf, _ra[0]))
            rbf, setname = _ra
    except Exception as e:                               # noqa: BLE001
        _log("write_mgl: Umgehung nicht geprueft (%s): %s" % (rbf, e))
    # Build 377: der genaue Dateiname statt eines Praefixes, auf das
    # auch die Netplay-Fassung passt - siehe genau() in fe/cores.py.
    try:
        from fe.cores import genau
        _vorher = rbf
        rbf = genau(rbf)
        if rbf != _vorher:
            _log("write_mgl: Core %s -> %s" % (_vorher, rbf))
    except Exception as e:                               # noqa: BLE001
        _log("write_mgl: genauer Core-Name nicht ermittelt (%s): %s"
             % (rbf, e))
    try:
        from fe.computer import mgl_inhalt
        sonder = mgl_inhalt(rbf, rom_path, delay, ftype, index, setname)
    except Exception as e:                               # noqa: BLE001
        # Build 331: nicht mehr still. Ein Fehler hier fiel bisher auf
        # die gewoehnliche MGL zurueck - fuer einen AmigaVision-Eintrag
        # mit type="ags", also einen Minimig ohne Einstellung, der beim
        # Kickstart-Bild stehen bleibt.
        _log("write_mgl: Sonderfall fehlgeschlagen (%s): %s" % (rom_path, e))
        sonder = None
        if ftype == "ags":
            sonder = ('<mistergamedescription>\n\t<rbf>%s</rbf>\n'
                      '\t<setname>Amiga</setname>\n'
                      '</mistergamedescription>\n' % rbf)
    if sonder:
        with open(MGL_TMP, "w") as f:
            f.write(sonder)
        # Was genau gestartet wird, steht im Protokoll - die Computer
        # sind die Faelle, bei denen man das nachsehen will.
        _log("write_mgl: " + " ".join(sonder.split()))
        return MGL_TMP
    if merken and ftype in ("f", "s"):
        _START[0] = {"rom": rom_path, "rbf": rbf, "setname": setname or ""}
    # Build 469: eigene Tasten und Einstellungen fuer dieses Spiel. Hier und
    # nicht bei den sieben Aufrufern, damit kein Startweg sie vergisst.
    try:
        from fe.eigen import setname_fuer
        setname = setname_fuer(rom_path, rbf, ftype, setname, merken)
    except Exception as e:                               # noqa: BLE001
        _log("write_mgl: eigene Einstellungen nicht geprueft (%s): %s"
             % (rom_path, e))
    setname_xml = ('\t<setname same_dir="1">%s</setname>\n' % setname) \
        if setname else ""
    xml = ('<mistergamedescription>\n'
           '\t<rbf>%s</rbf>\n'
           '%s'
           '\t<file delay="%d" type="%s" index="%d" '
           'path="../../../../..%s"/>\n'
           '</mistergamedescription>\n'
           % (rbf, setname_xml, delay, ftype, index, rom_path))
    with open(MGL_TMP, "w") as f:
        f.write(xml)
    return MGL_TMP

def scan_scripts():
    items = []
    for f in sorted(glob.glob(os.path.join(SCRIPTS_DIR, "*.sh"))):
        name = os.path.splitext(os.path.basename(f))[0].replace("_", " ")
        items.append((name, "script", f))
    return items

def current_core():
    try:
        return open(CORENAME).read().strip("\x00 \n\r\t")
    except OSError:
        return ""

def launch_core(path):
    with open(MISTER_CMD, "w") as f:
        f.write("load_core " + path)


# ---------------------------------------------------------------------------
# MEHRTEILIGE SPIELE (Build 259)
# ---------------------------------------------------------------------------
def disc_geschwister(rom_pfad):
    """Alle Teile eines mehrteiligen Spiels - [(Marker, Pfad), ...],
    nach Disc-Nummer sortiert. Leere Liste, wenn es nur einen gibt.

    GESUCHT WIRD ERST BEIM STARTEN und nicht beim Einlesen. Das ist
    Absicht und spart die groesste Klippe: der Scan-Cache muesste
    sonst eine zusaetzliche Struktur mittragen, und bei einem
    zwischengespeicherten System waere sie nicht da. So kostet es
    EINEN os.listdir() - und nur bei einem Spiel, dessen Name
    ueberhaupt einen Disc-Marker traegt.

    KEIN SONDERFALL FUER ARCHIVE, und das ist der Grund, warum hier
    kein einziges Mal "Archiv" steht: ein Pfad, der durch eine
    Archivdatei laeuft, hat kein Verzeichnis zum Auflisten - os.listdir
    scheitert, und der Griff unten liefert eine leere Liste. Derselbe
    Griff deckt auch den Ordner ab, den gerade jemand weggezogen hat.
    Der ganze Startweg kommt ohne Archiv-Sonderbehandlung aus (ein Test
    besteht darauf, dass in dieser Datei das Wort fuer die Archivendung
    nirgends vorkommt), und das soll so bleiben. Zusammengefasst werden
    Teile in einem Archiv ohnehin nicht - siehe _discs_buendeln() in
    fe/scan.py."""
    from fe.naming import disc_basis, disc_marker, disc_rang
    if not rom_pfad:
        return []
    name = os.path.basename(rom_pfad)
    stamm, endung = os.path.splitext(name)
    if not disc_marker(stamm):
        return []
    ordner = os.path.dirname(rom_pfad)
    basis = disc_basis(stamm).lower()
    try:
        eintraege = os.listdir(ordner)
    except OSError:
        return []
    raus = []
    for e in eintraege:
        st, en = os.path.splitext(e)
        if en.lower() != endung.lower():
            continue
        if not disc_marker(st) or disc_basis(st).lower() != basis:
            continue
        raus.append((disc_marker(st), os.path.join(ordner, e), st))
    if len(raus) < 2:
        return []
    raus.sort(key=lambda t: disc_rang(t[2]))
    return [(m, p) for m, p, _st in raus]
