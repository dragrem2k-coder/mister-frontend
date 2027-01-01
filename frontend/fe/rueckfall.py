#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update mit Rueckfall: die vorige Programmfassung zurueckholen (Build 357).

NUTZERWUNSCH (aus den Vorschlaegen nach Build 356, Punkt 3): "Laeuft ein
neuer Build nicht, kommt mit einem Menuepunkt der vorige zurueck."

WAS GESICHERT WIRD: genau das, was die Installer ersetzen - die
Programmdateien, nicht die Daten des Nutzers:

    frontend/*.py, *.sh, *.html, LATEST_BUILD.json, libdragend*.so
    frontend/fe/*.py
    Scripts/<die Skripte des Pakets>   (sonst Scripts/Frontend_*.sh)

Bilder, Klaenge und Logos legen die Installer nur dazu (cp -n); eine
aeltere Fassung stoert sich an zusaetzlichen Bildern nicht. Wertungen,
Favoriten und Einstellungen sichert fe/sicherung.py - die bleiben beim
Zurueckholen, wie sie sind.

WANN GESICHERT WIRD:
    - vor jedem Update, vom Installer aus ("vor-update", siehe unten) -
      mit dem Code des NEUEN Pakets, damit es schon beim ersten Update
      greift,
    - und einmal je Fassung von Dragend selbst, kurz nach dem Start im
      Leerlauf (fuer jeden anderen Weg aufs Geraet: WinSCP, Offline-
      Paket, ein alter Installer).
    Je Build eine ZIP-Datei in /media/fat/frontend/rueckfall/, die
    letzten BEHALTEN bleiben.

ZURUECKHOLEN: aus dem Menue (System -> Start & Updates) oder - wenn die neue
Fassung gar nicht mehr startet - im MiSTer-Menue ueber
Scripts -> Frontend_Rueckfall. Beide rufen zurueckholen() hier:
erst alles lesen und pruefen, dann die jetzige Fassung sichern, dann
jede Datei ueber .tmp und os.replace() (ein laufendes Skript liest
seine alte Datei unbeschadet zu Ende, siehe Build 187), danach die
__pycache__-Ordner weg. Ein Neustart gehoert dazu; den macht der
Aufrufer.

Nur Standardbibliothek. Laeuft auf dem MiSTer (Python 3.9) und auch als
eigenes Skript - ohne das Paket fe, ohne frontend.py. Genau das macht
den Notweg moeglich.
"""
import glob
import json
import os
import re
import shutil
import stat
import sys
import time
# Build 408: hier BEWUSST sofort und nicht ueber fe/faul.py - dieses
# Modul laeuft auch allein (Frontend_Install*.sh: "python3
# .../fe/rueckfall.py vor-update"), und dort gibt es das Paket fe nicht.
import zipfile

ORDNER = "/media/fat/frontend"
SCRIPTS = "/media/fat/Scripts"
ZIEL = os.path.join(ORDNER, "rueckfall")
PRAEFIX = "Dragend_Programm_"
MANIFEST = "dragend_programm.json"
ART = "dragend-programm"
FASSUNG = 1
BEHALTEN = 3
MAX_DATEI = 16 * 1024 * 1024
MAX_GESAMT = 64 * 1024 * 1024

_NAME = r"[A-Za-z0-9][A-Za-z0-9_.\-]{0,95}"
_ERLAUBT = (
    re.compile(r"^frontend/%s\.(py|sh|html|so)$" % _NAME),
    re.compile(r"^frontend/LATEST_BUILD\.json$"),
    re.compile(r"^frontend/fe/%s\.py$" % _NAME),
    re.compile(r"^Scripts/%s\.sh$" % _NAME),
)


class RueckfallFehler(Exception):
    """Mit einem Text, der so auf den Bildschirm darf."""


def gueltig(arcname):
    return isinstance(arcname, str) and ".." not in arcname \
        and any(m.match(arcname) for m in _ERLAUBT)


def installiert(ordner=None):
    """Die build_id der installierten Fassung - oder "?"."""
    try:
        with open(os.path.join(ordner or ORDNER, "LATEST_BUILD.json"),
                  encoding="utf-8") as f:
            b = json.load(f).get("build_id")
        return str(b) if b else "?"
    except (OSError, ValueError, AttributeError):
        return "?"


def _regulaer(pfad):
    try:
        st = os.lstat(pfad)
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and st.st_size <= MAX_DATEI


def programmdateien(ordner=None, scripts=None, script_namen=None):
    """[(arcname, pfad)] der installierten Programmdateien, sortiert.
    script_namen: die Skripte des Pakets; ohne sie Frontend_*.sh."""
    ordner = ordner or ORDNER
    scripts = scripts or SCRIPTS
    raus = []
    for muster in ("*.py", "*.sh", "*.html", "libdragend*.so",
                   "LATEST_BUILD.json"):
        for p in glob.glob(os.path.join(ordner, muster)):
            raus.append(("frontend/" + os.path.basename(p), p))
    for p in glob.glob(os.path.join(ordner, "fe", "*.py")):
        raus.append(("frontend/fe/" + os.path.basename(p), p))
    if script_namen is None:
        kandidaten = glob.glob(os.path.join(scripts, "Frontend_*.sh"))
    else:
        kandidaten = [os.path.join(scripts, n) for n in script_namen]
    # Build 493: Die selten gebrauchten liegen in frontend/skripte/
    # (fe/skripte.py). Gesichert werden sie wie bisher als Scripts/...,
    # dann findet sie auch eine aeltere Fassung wieder.
    ablage = os.path.join(ordner, "skripte")
    da = set(os.path.basename(p) for p in kandidaten if os.path.isfile(p))
    kandidaten = [p for p in kandidaten if os.path.basename(p) in da]
    for p in glob.glob(os.path.join(ablage, "*.sh")):
        n = os.path.basename(p)
        if n not in da and (script_namen is None or n in script_namen):
            kandidaten.append(p)
    for p in kandidaten:
        raus.append(("Scripts/" + os.path.basename(p), p))
    return sorted(set((a, p) for a, p in raus
                      if gueltig(a) and _regulaer(p)))


def _sicherer_name(build):
    return re.sub(r"[^A-Za-z0-9_.\-]", "_", build) or "unbekannt"


def liste(ziel=None):
    """Die gesicherten Fassungen, neueste zuerst:
    [{pfad, datei, build, erstellt, anzahl}]. Kaputte fehlen."""
    ziel = ziel or ZIEL
    raus = []
    try:
        namen = os.listdir(ziel)
    except OSError:
        return raus
    for name in namen:
        if not (name.startswith(PRAEFIX) and name.endswith(".zip")):
            continue
        pfad = os.path.join(ziel, name)
        try:
            m = pruefen(pfad)
            mtime = os.path.getmtime(pfad)
        except (RueckfallFehler, OSError):
            continue
        raus.append({"pfad": pfad, "datei": name,
                     "build": str(m.get("build", "?")),
                     "erstellt": str(m.get("erstellt", "?")),
                     "anzahl": len(m["dateien"]), "_mtime": mtime})
    raus.sort(key=lambda e: (e["_mtime"], e["datei"]), reverse=True)
    return raus


def gesichert(build, ziel=None):
    return any(e["build"] == build for e in liste(ziel))


def sichern(ordner=None, scripts=None, ziel=None, script_namen=None,
            jetzt=None, schonen=None):
    """Die installierte Fassung sichern - einmal je Build.
    schonen: eine Sicherung, die beim Aufraeumen bleiben muss (die, die
    gerade zurueckgeholt wird). -> (pfad oder None, Grund)."""
    ordner = ordner or ORDNER
    ziel = ziel or os.path.join(ordner, "rueckfall")
    jetzt = time.time() if jetzt is None else jetzt
    if not os.path.isfile(os.path.join(ordner, "frontend.py")):
        return None, "nichts installiert"
    build = installiert(ordner)
    if build != "?" and gesichert(build, ziel):
        return None, "schon gesichert"
    dateien = programmdateien(ordner, scripts, script_namen)
    os.makedirs(ziel, exist_ok=True)
    pfad = os.path.join(ziel, "%s%s.zip" % (
        PRAEFIX, _sicherer_name(build) if build != "?" else
        "unbekannt_" + time.strftime("%Y%m%d_%H%M%S",
                                     time.localtime(jetzt))))
    tmp = pfad + ".tmp"
    inhalt, gesamt = {}, 0
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED,
                             compresslevel=1) as z:
            for arc, p in dateien:
                try:
                    with open(p, "rb") as f:
                        daten = f.read(MAX_DATEI + 1)
                except OSError:
                    continue
                if len(daten) > MAX_DATEI or gesamt + len(daten) > MAX_GESAMT:
                    continue
                gesamt += len(daten)
                z.writestr(arc, daten)
                inhalt[arc] = len(daten)
            z.writestr(MANIFEST, json.dumps({
                "art": ART, "fassung": FASSUNG, "build": build,
                "erstellt": time.strftime("%Y-%m-%d %H:%M",
                                          time.localtime(jetzt)),
                "dateien": inhalt}, ensure_ascii=False, indent=1))
        os.replace(tmp, pfad)
        os.utime(pfad, (jetzt, jetzt))
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    aufraeumen(ziel, schonen=schonen)
    return pfad, "gesichert"


def aufraeumen(ziel=None, behalten=BEHALTEN, schonen=None):
    """Nur die neuesten behalten - schonen zaehlt mit und bleibt."""
    alle = liste(ziel)
    andere = [e for e in alle if e["pfad"] != schonen]
    platz = behalten - (1 if len(andere) < len(alle) else 0)
    for e in andere[max(0, platz):]:
        try:
            os.remove(e["pfad"])
        except OSError:
            pass


def pruefen(pfad):
    """Das Verzeichnis lesen und pruefen. -> dict. Wirft RueckfallFehler."""
    try:
        with zipfile.ZipFile(pfad) as z:
            try:
                roh = z.read(MANIFEST)
            except KeyError:
                raise RueckfallFehler("keine Dragend-Programmsicherung")
    except (OSError, zipfile.BadZipFile):
        raise RueckfallFehler("Datei nicht lesbar")
    try:
        m = json.loads(roh.decode("utf-8"))
    except ValueError:
        raise RueckfallFehler("Verzeichnis beschaedigt")
    if not isinstance(m, dict) or m.get("art") != ART \
            or not isinstance(m.get("dateien"), dict):
        raise RueckfallFehler("keine Dragend-Programmsicherung")
    if not isinstance(m.get("fassung"), int) or m["fassung"] > FASSUNG:
        raise RueckfallFehler("aus einer neueren Dragend-Fassung")
    if "frontend/frontend.py" not in m["dateien"]:
        raise RueckfallFehler("unvollstaendig (frontend.py fehlt)")
    return m


def _lesen(pfad):
    """Alle gueltigen Dateien: {arcname: bytes}. Liest ALLES, bevor
    geschrieben wird; ein fremder Name bricht ab."""
    pruefen(pfad)
    inhalt, gesamt = {}, 0
    try:
        with zipfile.ZipFile(pfad) as z:
            for info in z.infolist():
                name = info.filename
                if name == MANIFEST:
                    continue
                if not gueltig(name) or info.file_size > MAX_DATEI:
                    raise RueckfallFehler("fremder Inhalt: %s" % name[:40])
                daten = z.read(info)
                gesamt += len(daten)
                if gesamt > MAX_GESAMT:
                    raise RueckfallFehler("Sicherung zu gross")
                inhalt[name] = daten
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError):
        raise RueckfallFehler("Datei nicht lesbar")
    if "frontend/frontend.py" not in inhalt:
        raise RueckfallFehler("unvollstaendig (frontend.py fehlt)")
    return inhalt


def kandidat(ordner=None, ziel=None):
    """Die neueste gesicherte Fassung, die NICHT die installierte ist -
    das ist "die vorige". -> Eintrag aus liste() oder None."""
    jetzt_build = installiert(ordner)
    for e in liste(ziel or os.path.join(ordner or ORDNER, "rueckfall")):
        if e["build"] != jetzt_build:
            return e
    return None


def zurueckholen(pfad, ordner=None, scripts=None, ziel=None, jetzt=None):
    """Die Fassung aus pfad herstellen.
    -> {geschrieben, build, vorher}. Wirft RueckfallFehler, bevor
    irgendetwas geaendert ist; ein Schreibfehler danach als OSError."""
    ordner = ordner or ORDNER
    scripts = scripts or SCRIPTS
    ziel = ziel or os.path.join(ordner, "rueckfall")
    m = pruefen(pfad)
    inhalt = _lesen(pfad)
    # Die jetzige Fassung zuerst sichern - auch ein Irrtum soll sich
    # zurueckholen lassen. Ist sie schon gesichert, kostet das nichts.
    vorher, _g = sichern(ordner, scripts, ziel, jetzt=jetzt, schonen=pfad)
    geschrieben = 0
    for arc in sorted(inhalt):
        teil, rest = arc.split("/", 1)
        basis = ordner if teil == "frontend" else scripts
        ziel_datei = os.path.join(basis, *rest.split("/"))
        os.makedirs(os.path.dirname(ziel_datei), exist_ok=True)
        if os.path.islink(ziel_datei) or os.path.isdir(ziel_datei):
            continue
        tmp = ziel_datei + ".__rueckfall__"
        with open(tmp, "wb") as f:
            f.write(inhalt[arc])
        if arc.endswith(".sh"):
            os.chmod(tmp, 0o755)
        os.replace(tmp, ziel_datei)
        geschrieben += 1
    for cache in (os.path.join(ordner, "__pycache__"),
                  os.path.join(ordner, "fe", "__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    # Die zurueckgeholte Fassung ist jetzt die installierte - sie wird
    # die neueste in der Liste, damit "die vorige" danach die ist, von
    # der man gekommen ist.
    try:
        os.utime(pfad, None)
    except OSError:
        pass
    return {"geschrieben": geschrieben, "build": str(m.get("build", "?")),
            "vorher": vorher}


# ======================================================================
# AUFRUF VON AUSSEN (Installer, Notweg)
# ======================================================================
def _args(argv):
    a = {"befehl": argv[0] if argv else "", "frontend": ORDNER,
         "scripts": SCRIPTS, "quelle": None, "datei": None,
         "nur-eigene": "--nur-eigene" in argv}
    i = 1
    while i < len(argv):
        k = argv[i]
        if k in ("--frontend", "--scripts", "--quelle", "--datei") \
                and i + 1 < len(argv):
            a[k[2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    return a


def main(argv=None):
    """Rueckgabe: 0 gut, 3 nichts zu tun, 2 Fehler."""
    a = _args(sys.argv[1:] if argv is None else argv)
    ordner, scripts = a["frontend"], a["scripts"]
    ziel = os.path.join(ordner, "rueckfall")
    if a["befehl"] == "vor-update":
        namen = None
        if a["quelle"]:
            namen = sorted(os.path.basename(p) for p in glob.glob(
                os.path.join(a["quelle"], "Scripts", "*.sh")))
        # Build 456: der Installer, der uns ruft, ist noch einer der alten
        # (er kennt --nur-eigene nicht) - fremde Programme vor ihm
        # schuetzen, siehe fe/skript_schutz.py.
        if namen and not a["nur-eigene"]:
            try:
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import skript_schutz as _P               # noqa: E402
                fremd = _P.schuetzen(scripts, set(namen))
                if fremd:
                    print("Andere Programme in Scripts werden geschuetzt "
                          "(%d). Die Zeilen \"Is a directory\" gleich sind "
                          "gewollt.\nProtecting other programs in Scripts "
                          "(%d). The \"Is a directory\" lines below are "
                          "intended." % (len(fremd), len(fremd)))
            except Exception as e:                       # noqa: BLE001
                print("Andere Programme nicht geschuetzt: %s" % e)
        try:
            pfad, grund = sichern(ordner, scripts, ziel, namen)
            print("Programm (Build %s): %s"
                  % (installiert(ordner), pfad or grund))
        except Exception as e:                           # noqa: BLE001
            print("Programm nicht gesichert: %s" % e)
        # Die Daten des Nutzers - mit fe/sicherung.py aus demselben
        # Ordner wie diese Datei (im Installer: das neue Paket).
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import sicherung as _S                       # noqa: E402
            p2 = _S.vor_update(ordner)
            print("Einstellungen: %s" % (p2 or "nicht gesichert "
                                         "(automatische Sicherung aus)"))
        except Exception as e:                           # noqa: BLE001
            print("Einstellungen nicht gesichert: %s" % e)
        return 0
    if a["befehl"] in ("zeigen", "zurueck"):
        if a["datei"]:
            e = next((x for x in liste(ziel) if x["datei"] == a["datei"]),
                     None)
        else:
            e = kandidat(ordner, ziel)
        print("Installiert:   Build %s" % installiert(ordner))
        if e is None:
            print("Zurueckholen:  keine fruehere Fassung gesichert")
            return 3
        print("Zurueckholen:  Build %s (gesichert %s)"
              % (e["build"], e["erstellt"]))
        if a["befehl"] == "zeigen":
            return 0
        try:
            erg = zurueckholen(e["pfad"], ordner, scripts, ziel)
        except RueckfallFehler as f:
            print("Abgebrochen: %s - nichts geaendert." % f)
            return 2
        except OSError as f:
            print("Schreibfehler: %s" % f)
            return 2
        print("Fertig: %d Dateien, Build %s ist zurueck."
              % (erg["geschrieben"], erg["build"]))
        return 0
    print("Aufruf: rueckfall.py vor-update|zeigen|zurueck "
          "[--frontend D] [--scripts D] [--quelle D] [--datei NAME]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
