#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""ini_zeile.py stand|an|aus - ein Block in /media/fat/MiSTer.ini.

    [MENU]
    ; Dragend-OSD ...
    main=dragend_osd/start/MiSTer

Damit startet das Original beim Einschalten gleich den Starter, statt erst
sein eigenes Menue zu zeigen. "aus" nimmt genau diesen Block wieder heraus.
Alles andere in der Datei bleibt Byte fuer Byte, wie es ist. Vor der ersten
Aenderung entsteht MiSTer.ini.dragend_osd_sicherung.

[MENU] in Grossbuchstaben: der MiSTer unterscheidet das nicht. Dragend
selbst sucht nach "[Menu]" und haelt so einen Block fuer seinen
Roehren-Modus - mit dem darf dieser hier nicht verwechselt werden.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import os
import re
import sys

INI = os.environ.get("DOSD_INI", "/media/fat/MiSTer.ini")
SICHERUNG = INI + ".dragend_osd_sicherung"
WERT = b"dragend_osd/start/MiSTer"
KERN = (b"[MENU]",
        b"; Dragend-OSD: ohne das Original-Menue starten."
        b" Ausschalten: Dragend_OSD_Sofort",
        b"main=" + WERT)
ZEILE_FEHLTE = b" (+)"      # am Kommentar: davor fehlte ein Zeilenende
BLOCK = re.compile(
    rb"\r?\n?" + re.escape(KERN[0]) + rb"\r?\n" + re.escape(KERN[1])
    + rb"( \(\+\))?\r?\n" + re.escape(KERN[2]) + rb"(\r?\n|\Z)")


class Fehler(Exception):
    """Deutsch und englisch, gezeigt wird die Sprache von Dragend"""

    def __init__(self, de, en):
        super().__init__(de if deutsch() else en)


def deutsch():
    try:
        with open(os.path.join(os.path.dirname(INI),
                               "frontend", "language")) as f:
            return f.read().strip() == "de"
    except OSError:
        return False


def lesen():
    try:
        with open(INI, "rb") as f:
            return f.read()
    except OSError as e:
        raise Fehler("MiSTer.ini laesst sich nicht lesen: %s" % e,
                     "MiSTer.ini cannot be read: %s" % e)


def gesetzt(d):
    return BLOCK.search(d) is not None


def fremdes_main(d):
    """Steht fuer das Menue schon ein anderes Hauptprogramm drin?"""
    im_menue = False
    for z in d.splitlines():
        z = z.split(b";")[0].strip()
        if z.startswith(b"["):
            im_menue = z[1:].split(b"]")[0].strip().lower() == b"menu"
        elif im_menue:
            m = re.match(rb"(?i)main\s*=\s*(.*)$", z)
            if m and m.group(1).strip() != WERT:
                return m.group(1).strip().decode("latin-1")
    return None


def ohne(d):
    """Der Block weg, davor alles wie vorher."""
    while True:
        m = BLOCK.search(d)
        if m is None:
            return d
        roh = m.group(0)
        if m.group(1):              # das Zeilenende davor war von uns
            ab = m.start()
        else:
            ab = m.start() + roh.index(KERN[0])
        d = d[:ab] + d[m.end():]


def mit(d):
    nl = b"\r\n" if b"\r\n" in d else b"\n"
    fehlt = bool(d) and not d.endswith(b"\n")
    k = list(KERN)
    if fehlt:
        k[1] += ZEILE_FEHLTE
    return d + (nl if fehlt else b"") + nl.join(k) + nl


def schreiben(alt, neu):
    if not os.path.exists(SICHERUNG):
        ablegen(SICHERUNG, alt)
    ablegen(INI, neu)


def ablegen(pfad, d):
    tmp = pfad + ".dosd_tmp"
    try:
        with open(tmp, "wb") as f:
            f.write(d)
            f.flush()
            os.fsync(f.fileno())
        with open(tmp, "rb") as f:
            if f.read() != d:
                raise OSError("Rueck-Lesen stimmt nicht")
        os.replace(tmp, pfad)
        os.sync()
    except OSError as e:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise Fehler("%s laesst sich nicht schreiben: %s"
                     % (os.path.basename(pfad), e),
                     "%s cannot be written: %s"
                     % (os.path.basename(pfad), e))


def main(was):
    d = lesen()
    if was == "stand":
        return 0 if gesetzt(d) else 1
    if was == "aus":
        neu = ohne(d)
        if neu != d:
            schreiben(d, neu)
        return 0
    if was == "an":
        if gesetzt(d):
            return 0
        fremd = fremdes_main(d)
        if fremd:
            raise Fehler("In der MiSTer.ini steht fuer das Menue schon "
                         "main=%s" % fremd,
                         "MiSTer.ini already has main=%s for the menu"
                         % fremd)
        neu = mit(d)
        if ohne(neu) != d or not gesetzt(neu):
            raise Fehler("Pruefung der MiSTer.ini fehlgeschlagen",
                         "Checking MiSTer.ini failed")
        schreiben(d, neu)
        return 0
    raise Fehler(*["ini_zeile.py stand|an|aus"] * 2)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
    except Fehler as e:
        print(e)
        sys.exit(2)
