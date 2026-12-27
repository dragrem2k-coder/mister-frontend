# -*- coding: utf-8 -*-
"""Spieleliste: der Balken zuerst, das Cover gleich danach. Zum Testen.

Ein Schritt in der Spieleliste besteht aus zwei Zeilen Text (schnell) und der
Cover-Spalte (langsam). Dragend zeigt beides erst, wenn alles fertig ist. Hier
kommt der Text sofort auf den Schirm und das Cover, sobald es gemalt ist.
Wartet dann schon der naechste Tastendruck, geht der vor.

An Dragends Dateien wird nichts geaendert. Abschalten: eine leere Datei
/media/fat/dragend_osd/flott_aus anlegen und Dragend neu starten.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import os
import sys

AUS = "/media/fat/dragend_osd/flott_aus"


class Flott(object):
    def __init__(self):
        self.zuerst = 0         # so oft kam der Text vor dem Cover
        self.gespart = 0        # so oft ging die naechste Taste vor

    def anpassen(self):
        klasse = getattr(sys.modules.get("__main__"), "Frontend", None)
        if klasse is None or "_dosd_art_panel" in vars(klasse) \
                or os.path.exists(AUS):
            return
        alt = klasse._art_panel_aktualisieren
        welt = alt.__globals__
        flott, original = self, os.getpid()

        def _art_panel_aktualisieren(fe, *a, **k):
            spuren = fe._flip_spuren
            if not spuren or fe.page != 1 or os.getpid() != original \
                    or fe.fb.height < 480 or fe.fb.height > fe.fb.width \
                    or not welt["rechteck_flip_enabled"]():
                return alt(fe, *a, **k)
            fe.fb.flip_rechtecke(list(spuren), skip_vsync=True)
            flott.zuerst += 1
            if fe._eingabe_wartet():
                # Bleibt es dabei, holt Dragend das Cover in der naechsten
                # Pause nach, wie beim gehaltenen Blaettern
                welt["ART"]._deferred_something = True
                flott.gespart += 1
                return None, None
            return alt(fe, *a, **k)
        _art_panel_aktualisieren.__doc__ = alt.__doc__
        klasse._dosd_art_panel = alt
        klasse._art_panel_aktualisieren = _art_panel_aktualisieren


def start(klasse, protokoll=lambda t: None):
    """In Dragends InputManager einhaengen: wird er gebaut, gibt es auch
    Dragends Klasse."""
    flott, echt = Flott(), klasse.__init__

    def __init__(inp, *a, **k):
        try:
            flott.anpassen()
        except Exception as e:                           # noqa: BLE001
            protokoll("Flott geht nicht: %r" % e)
        return echt(inp, *a, **k)
    klasse.__init__ = __init__
    return flott
