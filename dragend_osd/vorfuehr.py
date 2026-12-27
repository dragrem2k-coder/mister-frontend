# -*- coding: utf-8 -*-
"""Die Vorfuehrung ohne Tastatur. Teil des Testprojekts, seit Test 23.

In Kapitel 3 blaettert die Vorfuehrung in einer Anleitung. Die zeigt ein
fremdes Programm, und Dragend gibt ihm die Tasten ueber eine angeschlossene
Tastatur weiter. Steckt keine, bekam es nie eine: die Vorfuehrung blieb dort
stehen, bis jemand den MiSTer neu startete.

Hier bekommt das Programm die Tasten des Drehbuchs direkt in seine Konsole
gelegt, und am Ende der Station wird es beendet. Das gilt nur, solange die
Vorfuehrung die Tasten drueckt und keine Tastatur da ist. Wer selbst eine
Anleitung oeffnet, merkt davon nichts.

An Dragends Dateien wird nichts geaendert.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import fcntl
import os
import sys
import termios

# was eine Linux-Konsole fuer diese Tasten liefert
TASTEN = {"up": b"\033[A", "down": b"\033[B", "left": b"\033[5~",
          "right": b"\033[6~", "ok": b"\r", "filter": b"\t"}
RAUS = ("back", "exit", "back_fe")


def drehbuch(inp):
    """Drueckt gerade die Vorfuehrung die Tasten (fe/demo.py, _Hand)?"""
    return "_echt" in getattr(inp, "__dict__", ())


def tastatur_da(inp):
    """Dieselbe Frage wie in Dragends _auf_konsole()"""
    try:
        ziel = inp.inject_ziel()
    except Exception:                                    # noqa: BLE001
        return False
    return ziel is not None and "keyboard" in (ziel.name or "").lower()


def in_die_konsole(pid, zeichen):
    """Zeichen so ablegen, als haette sie jemand getippt"""
    fd = os.open("/proc/%d/fd/0" % pid, os.O_RDWR | os.O_NOCTTY)
    try:
        for i in range(len(zeichen)):
            fcntl.ioctl(fd, termios.TIOCSTI, zeichen[i:i + 1])
    finally:
        os.close(fd)


def puls_dazu(inp, puls, tippen=in_die_konsole, sagen=lambda t: None):
    """Ein Puls fuer _warten_auf(): True heisst, das Programm beenden."""
    geht = [True]

    def neu(proc):
        if puls is not None and puls(proc):
            return True
        a = inp.read_action(timeout=0)
        if a in RAUS:
            return True
        if a in TASTEN and geht[0]:
            try:
                tippen(proc.pid, TASTEN[a])
            except (OSError, termios.error) as e:
                geht[0] = False         # dann steht sie, aber sie endet
                sagen("Vorfuehrung: Tasten kommen nicht an: %s" % e)
        return False
    return neu


def anpassen(klasse, sagen=lambda t: None):
    if "_dosd_warten_auf" in vars(klasse):
        return
    alt = klasse._warten_auf

    def _warten_auf(fe, proc, grenze, name="", puls=None):
        inp = fe.inp
        if drehbuch(inp) and not tastatur_da(inp):
            puls = puls_dazu(inp, puls, sagen=sagen)
        return alt(fe, proc, grenze, name, puls)
    _warten_auf.__doc__ = alt.__doc__
    klasse._dosd_warten_auf = alt
    klasse._warten_auf = _warten_auf


def start(klasse, sagen=lambda t: None):
    """In Dragends InputManager einhaengen: wird er gebaut, gibt es auch
    Dragends Klasse."""
    echt = klasse.__init__

    def __init__(inp, *a, **k):
        try:
            fe = getattr(sys.modules.get("__main__"), "Frontend", None)
            if fe is not None:
                anpassen(fe, sagen)
        except Exception as e:                           # noqa: BLE001
            sagen("Vorfuehrung ohne Tastatur geht nicht: %r" % e)
        return echt(inp, *a, **k)
    klasse.__init__ = __init__
