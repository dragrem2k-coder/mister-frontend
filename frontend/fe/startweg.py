# -*- coding: utf-8 -*-
"""Der Startweg beim Einschalten: wie lange war MiSTers OSD zu sehen?
(Build 362)

NUTZERWUNSCH: "gibt es irgendeine Moeglichkeit, dass wenn ich den
MiSTer starte, man nicht erst das normale OSD-Menue sieht, sondern
unser Frontend gleich gezeigt wird?"

Ganz ohne geht es nicht: MiSTers Hauptprogramm laedt das Menue-Core
und zeigt das OSD, bevor Linux unser Startskript erreicht. Im Menue-Core
verschwindet das OSD nur nach osd_timeout (mindestens 5 s) oder per F9
- und F9 speisen wir ein (MiSTer-Quelltext, menu.cpp, HandleUI). Die
Zeit dazwischen laesst sich aber kuerzen, und dafuer muss man sie
kennen.

DIE MESSPUNKTE, alle auf derselben Uhr (Sekunden seit dem Einschalten,
/proc/uptime bzw. CLOCK_BOOTTIME):
  menu    frontend_boot.sh sieht /tmp/CORENAME = MENU - ab hier steht
          das OSD (Datei /tmp/dragend_menu_bereit)
  python  die erste Zeile des Schnellstarts (dragend_frontend.py)
  modul   die erste Zeile von frontend.py nach dem Laden
  f9      F9 ist eingespeist - das OSD geht weg
  bild    unser erstes Bild steht auf dem Schirm

Gespeichert wird nur in /tmp (gilt bis zum naechsten Ausschalten), nie
auf der Karte. Nur Standardbibliothek; Python 3.9.
"""
import json
import os
import time

MENU_DATEI = "/tmp/dragend_menu_bereit"
WEG_DATEI = "/tmp/dragend_startweg.json"
SKRIPT_DATEI = "/tmp/dragend_skript_start"     # Build 450

# So viel Zeit darf zwischen "Menue bereit" und dem Start von Python
# liegen, damit es als Start beim Einschalten zaehlt: eine Sekunde Pause
# im Startskript plus der Start des Interpreters - grosszuegig, damit
# eine langsame Karte nicht herausfaellt. Ein spaeterer Start von Hand
# (Skript-Menue, SSH) liegt weit dahinter und ueberschreibt nichts.
VOM_BOOT_HOECHSTENS = 120.0


def jetzt():
    """Sekunden seit dem Einschalten, oder None."""
    try:
        return time.clock_gettime(time.CLOCK_BOOTTIME)
    except (AttributeError, OSError):
        return None


def menu_bereit_lesen(pfad=None):
    """Der Zeitpunkt aus frontend_boot.sh, oder None."""
    try:
        with open(pfad or MENU_DATEI, "r") as f:
            wert = float(f.read().strip().split()[0])
    except (OSError, ValueError, IndexError):
        return None
    return wert if wert > 0 else None


def _d(a, b):
    if a is None or b is None:
        return None
    return b - a


def berechnen(menu=None, python=None, modul=None, f9=None, bild=None,
              passte=None, frueh=None, logo=None):
    """Die Abschnitte des Startwegs in Sekunden (None, wo ein Messpunkt
    fehlt). vom_boot sagt, ob es ein Start beim Einschalten war.

    frueh (Build 364): der Zeitpunkt des fruehen F9 aus dem Schnellstart,
    wenn es gesessen hat - dann endet das OSD dort, nicht beim F9 des
    Konstruktors (das es dann nicht gibt)."""
    # Build 450: das Logo aus dem Schnellstart ist das erste eigene Bild.
    if logo is not None:
        bild = logo
    if frueh is not None:
        f9 = frueh
    erster = python if python is not None else modul
    vom_boot = (menu is not None and erster is not None
                and 0.0 <= erster - menu <= VOM_BOOT_HOECHSTENS)
    if not vom_boot:
        menu = None
    return {
        "vom_boot": bool(vom_boot),
        "pause": _d(menu, python),
        "laden": _d(python, modul),
        "bis_f9": None if frueh is not None else _d(modul, f9),
        "frueh": frueh is not None,
        "python_f9": _d(python, frueh) if frueh is not None else None,
        "f9_bild": _d(f9, bild),
        "osd": _d(menu, f9),
        "gesamt": _d(menu, bild),
        "passte": passte,
        "logo": logo is not None,
        "menu": menu,
        "zeit": time.time(),
    }


def _s(wert):
    return "?" if wert is None else "%.2f s" % wert


def logzeile(weg):
    """Eine Zeile fuers Protokoll."""
    zs = {True: "ja", False: "nein (neu uebersetzt)"}.get(
        weg.get("passte"), "unbekannt")
    teile = []
    if weg.get("vom_boot"):
        teile.append("Menue bereit -> Python %s" % _s(weg.get("pause")))
    teile.append("Programm geladen %s (Zwischenspeicher: %s)"
                 % (_s(weg.get("laden")), zs))
    if weg.get("frueh"):
        teile.append("F9 schon vom Schnellstart (nach %s)"
                     % _s(weg.get("python_f9")))
    else:
        teile.append("bis F9 %s" % _s(weg.get("bis_f9")))
    teile.append("F9 -> erstes Bild %s" % _s(weg.get("f9_bild")))
    if weg.get("vom_boot"):
        teile.append("OSD zu sehen ca. %s" % _s(weg.get("osd")))
    return "STARTWEG: " + ", ".join(teile)


def speichern(weg, pfad=None, schnellstart=True):
    """Nur ein Start beim Einschalten wird gespeichert - ein spaeterer
    Start (Bench, Skript-Menue) ueberschreibt ihn nicht.

    BUILD 363, DER FEHLER AUS BUILD 362: im ersten Bench vom Geraet
    stand "OSD zu sehen 40468 ms". Das war nicht der Start beim
    Einschalten, sondern der Bench selbst - per SSH 40 s nach dem
    Einschalten gestartet, also innerhalb der 120 s, und damit als
    "vom Einschalten" gezaehlt; er hat die echte Messung ueberschrieben.
    Deshalb jetzt drei Bedingungen: gestartet ueber den Schnellstart
    (so startet nur frontend_boot.sh und das Skript-Menue; ein Bench
    ruft frontend.py direkt), innerhalb der 120 s, und fuer DIESES
    Einschalten steht noch keine Messung da (der erste Start gewinnt)."""
    if not weg.get("vom_boot") or not schnellstart:
        return False
    pfad = pfad or WEG_DATEI
    alt = laden(pfad)
    if (alt and weg.get("menu") is not None
            and alt.get("menu") == weg.get("menu")):
        return False
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w") as f:
            json.dump(weg, f)
        os.replace(tmp, pfad)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def laden(pfad=None):
    try:
        with open(pfad or WEG_DATEI, "r") as f:
            weg = json.load(f)
    except (OSError, ValueError):
        return None
    return weg if isinstance(weg, dict) else None


def ergaenzen(posten, menue, pfad=None):
    """Build 450: die Aufteilung DIESES Starts nachtragen, sobald das Menue
    zu sehen ist. posten: [(Name, Sekunden)]. Bis Build 449 stand im Bench
    nur die Aufteilung des Bench-Starts selbst - mit warmem Speicher, also
    nicht die vom Einschalten."""
    weg = laden(pfad)
    if weg is None or weg.get("posten"):
        return False
    weg["posten"] = [[str(n), round(float(d), 4)] for n, d in posten]
    weg["bis_menue"] = _d(weg.get("menu"), menue)
    skript = menu_bereit_lesen(SKRIPT_DATEI)
    weg["skript"] = skript
    weg["gewartet"] = _d(skript, weg.get("menu"))
    pfad = pfad or WEG_DATEI
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w") as f:
            json.dump(weg, f)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def bench_zeilen(weg):
    """Die Zeilen fuer Abschnitt A des Bench."""
    z = ["", "   STARTWEG BEIM LETZTEN EINSCHALTEN (Build 362/364)"]
    if not weg:
        z.append("   -- noch keine Messung: sie entsteht beim naechsten "
                 "Einschalten")
        z.append("      (mit dem Schnellstart, ab Build 362)")
        return z
    zs = {True: "aus dem Zwischenspeicher",
          False: "neu uebersetzt"}.get(weg.get("passte"), "")
    reihen = (
        ("MiSTer-Menue bereit -> Python laeuft", weg.get("pause"),
         "seit Build 450 ohne Pause"),
        ("F9 vom Schnellstart, nach", weg.get("python_f9"),
         "vor dem Laden (Build 364)"),
        ("Programm geladen", weg.get("laden"), zs),
        ("bis F9 (Module, Bildspeicher, Eingaben)", weg.get("bis_f9"), ""),
        ("F9 -> erstes eigenes Bild", weg.get("f9_bild"), ""),
        ("OSD zu sehen (Menue bereit -> F9)", weg.get("osd"), ""),
        ("Menue bereit -> erstes eigenes Bild", weg.get("gesamt"),
         "das Bootlogo vom Schnellstart" if weg.get("logo") else ""),
        ("Menue bereit -> Dragend bedienbar", weg.get("bis_menue"), ""),
        ("Einschalten -> Startskript", weg.get("skript"), ""),
        ("Startskript wartet auf MiSTers Menue", weg.get("gewartet"), ""),
    )
    for name, wert, zusatz in reihen:
        if wert is None:
            continue
        z.append("   %-38s %8.0f ms%s" % (name, wert * 1000.0,
                                          ("   " + zusatz) if zusatz else ""))
    posten = weg.get("posten") or []
    if posten:
        z.append("")
        z.append("   DIESER START IM EINZELNEN (kalt, ab Programm geladen; "
                 "ab 50 ms)")
        klein = 0.0
        for name, d in posten:
            if d < 0.05:
                klein += d
                continue
            z.append("   %-38s %8.0f ms" % (name[:38], d * 1000.0))
        z.append("   %-38s %8.0f ms" % ("alles andere zusammen",
                                        klein * 1000.0))
    return z
