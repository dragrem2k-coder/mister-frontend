# -*- coding: utf-8 -*-
"""Der schnelle Weg in den Bildspeicher der Roehre. Teil des Testprojekts.

  Ueber /dev/mem schreibt der Prozessor dort jedes Wort einzeln: rund
  105 MB/s, ein ganzes Bild 6 ms. Mit gesammeltem Schreiben (write-combining)
  sind es rund 700 MB/s, das Bild ist in 0,9 ms da (am MiSTer gemessen,
  Kernel 6.18.38).

  Der Kernel legt die Art nach der ERSTEN Seite fest: gehoert sie noch zum
  Arbeitsspeicher, gibt er mit O_SYNC das gesammelte Schreiben (drivers/char/
  mem.c, arch/arm/mm/mmu.c). Deshalb beginnt die Einblendung kurz vor dem Ende
  des Arbeitsspeichers und reicht bis hinter das Bild. Alles vor dem Bild wird
  sofort wieder losgelassen. GELESEN ODER GESCHRIEBEN WIRD DORT NICHTS.

  Rechnet ein anderer Kernel anders, kommt einfach der langsame Weg heraus.

Abschalten: die leere Datei dragend_osd/speicher_langsam anlegen und Dragend
neu starten.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import ctypes
import mmap
import os

AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "speicher_langsam")
VORN = 0x1FF00000       # mem=511M: die letzte Seite, die der Kernel noch kennt
FEHLER = (None, 0, ctypes.c_void_p(-1).value)


def bibliothek():
    c = ctypes.CDLL(None, use_errno=True)
    c.mmap.restype = ctypes.c_void_p
    c.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int,
                       ctypes.c_int, ctypes.c_int, ctypes.c_long]
    c.munmap.restype = ctypes.c_int
    c.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    return c


def schnell(fd, adresse, groesse, c=None):
    """-> memoryview oder None. Bleibt bis zum Ende des Prozesses."""
    if os.path.exists(AUS) or adresse <= VORN:
        return None
    try:
        c = c or bibliothek()
        vorn = adresse - VORN
        ort = c.mmap(None, vorn + groesse, 3, 1, fd, VORN)  # lesen+schreiben,
        if ort in FEHLER:                                   # geteilt
            return None
        if c.munmap(ort, vorn):
            c.munmap(ort, vorn + groesse)
            return None
        return memoryview((ctypes.c_ubyte * groesse).from_address(
            ort + vorn)).cast("B")
    except (OSError, AttributeError, TypeError, ValueError, OverflowError):
        return None


def oeffnen(adresse, groesse, pfad="/dev/mem"):
    fd = os.open(pfad, os.O_RDWR | os.O_SYNC)
    try:
        bild = schnell(fd, adresse, groesse)
        if bild is not None:
            return bild
        return mmap.mmap(fd, groesse, mmap.MAP_SHARED,
                         mmap.PROT_READ | mmap.PROT_WRITE, offset=adresse)
    finally:
        os.close(fd)
