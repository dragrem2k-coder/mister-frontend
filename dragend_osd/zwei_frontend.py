#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Startet das vorhandene Dragend mit dem zweiten Bild fuer die Roehre und
den Schaltern im Systemmenue. Das MiSTer-Menue liegt als Tafel darueber.

An /media/fat/frontend wird nichts geaendert: hier wird nur eingehaengt, was
in diesem Ordner liegt, und dann Dragends eigener Schnellstart gerufen.
Scheitert etwas davon, startet Dragend trotzdem ganz normal.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
FRONTEND = "/media/fat/frontend"

# VORLADEN (Test 14)
#
# Beim Einschalten dauert es, bis alle Laufwerke da sind, und so lange darf
# Dragend nicht beginnen. Seine Programmteile liegen aber auf der Karte, die
# ist sofort da. Die werden in dieser Zeit schon geladen; gewartet wird dann
# auf die Datei LOS, die start_frontend.sh anlegt.
#
# Nur Laden, nichts tun: beim Laden lesen Dragends Module ein paar
# Einstellungen von der Karte, mehr nicht (nachgemessen). Die eine Ausnahme
# ist fe.paths, das sich die Spiele-Ordner aller Laufwerke merkt - das wird
# hinterher noch einmal gemacht. Scheitert ein Modul, laedt Dragend es spaeter
# wie gewohnt selbst.
#
# Die Reihenfolge ist die, in der Dragend sie laedt.
# SANFT (Test 15): Linux faehrt daneben noch hoch. Bis "los" nimmt das Laden
# nur die Rechenzeit, die sonst keiner braucht.
LOS = "/tmp/dragend_frueh/bereit"
EILIG = "/tmp/dragend_frueh/los"
GELADEN = "/tmp/dragend_frueh/geladen"
HOECHSTENS = 120.0
MODULE = """
threading subprocess json random csv unicodedata wave pickle queue hashlib
ctypes shutil zipfile html tempfile ipaddress socket termios audioop
fe fe.log fe.atomar fe.zwischenspeicher fe.single_instance fe.obs_websocket
fe.faul stream_server fe.game_state fe.translations fe.namensindex fe.bildlib
fe.art fe.retroachievements fe.playtime fe.achievements fe.hidraw rainwave
fe.audio fe.settings fe.naming fe.rom_orte fe.systems fe.cores fe.gimmick
fe.computer fe.arcade fe.zufallsauswahl fe.attract_spiel fe.netplay_raeume
fe.netplay_einrichten fe.uhrfest fe.ruckel fe.cover_laden fe.miniaturen_hg
fe.miniaturen_jpg fe.versionen fe.index_helfer fe.ersatzbild fe.mister_favs
fe.mister_system fe.ra_settings fe.skript_wache fe.town_wertung fe.town
fe.filter fe.aehnlich fe.quiz fe.framebuffer fe.paths fe.ra_core fe.seasonal
fe.weihnachten fe.messwerte fe.dateibaum fe.masken fe.wertungen fe.kultboy
fe.zeitmaschine fe.reiseeffekt fe.sicherung fe.fehlerbericht fe.rueckfall
fe.schriften fe.hintergrund fe.launch fe.reset_trigger fe.osd_belegung
fe.virtuelle_tastatur fe.input fe.hauptseite fe.versteckt fe.romwacht
fe.startweg fe.startbild fe.menu_bild fe.rueckkehr_wache fe.spielstaende
fe.speicherplatz fe.aufraeumen fe.rom_loeschen fe.skript_schutz fe.scan
fe.problemloeser fe.ra_umgehung fe.ladebild fe.netzstatus fe.verwaltung
fe.system_texte fe.corestand fe.zaparoo fe.prewarm fe.nachladen fe.anleitung
fe.update_check fe.timekeeping fe.search fe.menu
""".split()


def uhr():
    """Sekunden seit dem Einschalten"""
    try:
        return time.clock_gettime(time.CLOCK_BOOTTIME)
    except (AttributeError, OSError):
        return time.monotonic()


def _stand(pfad):
    try:
        st = os.stat(pfad)
        return st.st_mtime_ns, st.st_size
    except OSError:
        return None


def vorrang(wert):
    """19: allen anderen den Vortritt lassen, 0: wie gewohnt"""
    try:
        os.setpriority(os.PRIO_PROCESS, 0, wert)
    except (AttributeError, OSError):
        pass


def vorladen():
    """Alles laden, was nicht von einem Laufwerk abhaengt. -> was dazu gesagt
    werden kann"""
    import gc
    import importlib
    # wie dragend_frontend.starten(): beim Laden gibt es nichts aufzuraeumen
    gc.disable()
    t0 = uhr()
    fehlt = []
    sanft = True
    vorrang(19)
    for name in MODULE:
        if sanft and os.path.exists(EILIG):
            sanft = False
            vorrang(0)
        try:
            importlib.import_module(name)
        except Exception as e:                           # noqa: BLE001
            fehlt.append("%s (%s)" % (name, type(e).__name__))
    # Der dicke Brocken: das Hauptprogramm, fertig uebersetzt. Ausgefuehrt
    # wird es erst nachher.
    try:
        import dragend_frontend as DF
        quelle, stand = DF.QUELLE, _stand(DF.QUELLE)
        fertig = [DF.code_holen(quelle)]
        echt = DF.code_holen

        def code_holen(pfad=quelle):
            if pfad == quelle and fertig and _stand(quelle) == stand:
                return fertig.pop()
            return echt(pfad)
        DF.code_holen = code_holen
    except Exception as e:                               # noqa: BLE001
        fehlt.append("frontend (%s)" % type(e).__name__)
    try:
        open(GELADEN, "w").close()
    except OSError:
        pass
    return "Vorgeladen von %.1f bis %.1f s%s" % (
        t0, uhr(), ", ohne " + ", ".join(fehlt) if fehlt else "")


def abwarten(los=None, hoechstens=None):
    """Warten, bis alle Laufwerke und das Menue bereit sind."""
    ende = uhr() + (HOECHSTENS if hoechstens is None else hoechstens)
    while not os.path.exists(los or LOS) and uhr() < ende:
        time.sleep(0.02)


def nachholen():
    """Was beim Laden von den Laufwerken abhing, jetzt noch einmal."""
    P = sys.modules.get("fe.paths")
    if P is not None:
        P.GAMES_BASES = P._discover_games_bases()
    DF = sys.modules.get("dragend_frontend")
    if DF is not None and getattr(DF, "_T_PYTHON", None) is not None:
        # Dragends Startzeile rechnet ab hier
        DF._T_PYTHON = uhr()


# DIE BIBLIOTHEK AUS DEM ARBEITSSPEICHER (Test 18)
#
# Kopiert jemand eine neue Fassung auf die Karte, waehrend Dragend laeuft,
# wird libzwei.so unter dem laufenden Programm ausgetauscht. Danach stuerzte
# die Roehre ab, HDMI haette es beim weichen Einblenden ebenso treffen
# koennen. Deshalb wird sie bei jedem Start nach /tmp kopiert und von dort
# geladen. Geht das nicht, dann wie bisher von der Karte.
BIBLIOTHEK = "/tmp/dragend_libzwei.so"


def bibliothek_sichern(quelle=None, ziel=None):
    """-> True, wenn zweitbild.py und weich.py die Kopie nehmen"""
    ziel = ziel or BIBLIOTHEK
    if os.environ.get("DRAGEND_ZWEI_LIB") not in (None, "", ziel):
        return False                    # jemand will eine bestimmte
    neu = "%s.%d" % (ziel, os.getpid())
    try:
        import ctypes
        with open(quelle or os.path.join(HIER, "libzwei.so"), "rb") as f:
            daten = f.read()
        with open(neu, "wb") as f:
            f.write(daten)
        # nie hineinschreiben: ein anderer koennte sie noch benutzen
        os.replace(neu, ziel)
        ctypes.CDLL(ziel).zwei_zeigen
        os.environ["DRAGEND_ZWEI_LIB"] = ziel
        return True
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("libzwei.so nach /tmp: %s\n" % e)
        os.environ.pop("DRAGEND_ZWEI_LIB", None)
        try:
            os.remove(neu)
        except OSError:
            pass
        return False


def einhaengen(erst=lambda: None):
    zwei = [None]
    brett = None
    try:
        import zweitbild
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("zweites Bild: %s\n" % e)
        zweitbild = None
    sagen = getattr(zweitbild, "protokoll", lambda t: None)
    try:
        import menue_dazu
        menue_dazu.start()              # vor Dragends Modulen
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("Schalter: %s\n" % e)
        menue_dazu = None
    was = erst()
    if was:
        sagen(was)
    sagen("Dragend startet")
    # Der Bench drueckt die Tasten: er liegt ganz innen
    bench, modus = None, os.environ.pop("DOSD_BENCH", None)
    if modus:
        try:
            import bench_beide
            import fe.framebuffer
            import fe.input
            bench = bench_beide.Bench(
                fe.framebuffer.Framebuffer, fe.input.InputManager, sagen,
                kurz=modus == "kurz")
        except Exception as e:                           # noqa: BLE001
            sagen("Bench: %r" % e)
    # Direkt darueber das weiche Einblenden. Der Bench misst ohne: bis er
    # fertig ist, bleibt es ausgeschaltet (Test 19, vorher fehlte es danach
    # bis zum naechsten Start).
    if not os.environ.get("DRAGEND_OHNE_ROEHRE"):
        try:
            import fe.framebuffer
            import fe.input
            import weich
            einer = weich.start(fe.framebuffer.Framebuffer,
                                fe.input.InputManager, sagen)
            if bench is not None and einer.an:
                einer.schalten(False)
                bench.danach = lambda: einer.schalten(True)
        except Exception as e:                           # noqa: BLE001
            sys.modules.pop("weich", None)
            sagen("Weiche Cover gehen nicht: %r" % e)
    # Zuerst die Schalter, darueber das zweite Bild: das sucht sich in der
    # Aufrufliste, wer auf die Taste wartet
    if menue_dazu is not None:
        try:
            import fe.input
            menue_dazu.taste_abfangen(fe.input.InputManager,
                                      lambda: zwei[0])
        except Exception as e:                           # noqa: BLE001
            sys.stderr.write("Schalter: %s\n" % e)
    try:
        import fe.input
        import tafel
        brett = tafel.start(fe.input.InputManager)
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("Tafel: %s\n" % e)
    try:
        import fe.input
        import flott
        flott.start(fe.input.InputManager, sagen)
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("Flott: %s\n" % e)
    try:
        import fe.input
        import vorfuehr
        vorfuehr.start(fe.input.InputManager, sagen)
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("Vorfuehrung: %s\n" % e)
    try:
        import fe.input
        import effekte
        effekte.start(fe.input.InputManager,
                      lambda wort: brett and brett.draht.frage(wort, 0.5),
                      sagen)
    except Exception as e:                               # noqa: BLE001
        sys.stderr.write("Effekte: %s\n" % e)
    if zweitbild is not None and not os.environ.get("DRAGEND_OHNE_ROEHRE"):
        try:
            zwei[0] = zweitbild.start()
            if bench is not None:
                bench.start_mit(zwei[0])
        except Exception as e:                           # noqa: BLE001
            sys.stderr.write("zweites Bild: %s\n" % e)


if __name__ == "__main__":
    sys.path.insert(0, FRONTEND)
    sys.path.append(HIER)
    bibliothek_sichern()                # vor zweitbild und weich
    if os.environ.pop("DOSD_VORLADEN", None):
        def erst():
            for name in ("tafel", "flott", "vorfuehr", "effekte",
                         "weich", "roehre_fein"):
                try:
                    __import__(name)
                except Exception:                        # noqa: BLE001
                    pass
            try:
                was = vorladen()
                abwarten()
            finally:
                vorrang(0)
            nachholen()
            return "%s, los bei %.1f s" % (was, uhr())
        einhaengen(erst)
    else:
        einhaengen()
    import dragend_frontend
    dragend_frontend.starten()
