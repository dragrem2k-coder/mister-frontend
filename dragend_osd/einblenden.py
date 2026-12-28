# -*- coding: utf-8 -*-
"""Die Roehre blendet weich ins naechste Bild. Teil des Testprojekts.

Das Mischen macht das FPGA (rtl/console_out.sv in der eigenen menu.rbf), der
Prozessor rechnet dafuer nichts. Ablauf:

  1. das neue Bild kommt in den zweiten Bildspeicher B, dort sieht es noch
     niemand
  2. ein Steuerwort startet das Ueberblenden, das FPGA erhoeht je Bild selbst
  3. ist es durch, kommt das Bild auch nach A, und das Wort geht aus

BLAETTERN GEHT VOR: geblendet wird nur, wenn es vorher RUHE lang still war.
Kommt waehrenddessen ein Schritt, steht das alte Bild sofort fertig da und das
neue erscheint ohne Blende.

STUERZT ETWAS MITTENDRIN AB, geht das FPGA nach rund einer Sekunde von allein
zurueck auf A. Wird ein Prozess mitten in der Blende beendet, raeumt der
naechste auf, sobald sein Bild in A steht.

GESCHRIEBEN WIRD NUR, solange das Menue laeuft (zweitbild.zeigen() fragt vor
jedem Bild): in einem Spiel gehoert der Speicher dem Core.

Abschalten: im Menue, oder die leere Datei dragend_osd/blende_aus anlegen.
Ohne passende menu.rbf (die Pruefsumme steht in menu.rbf.kann), bei 31 kHz und
bei menu_pal=1 bleibt es von selbst aus.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import ctypes
import mmap
import os
import struct
import time
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
AUS = HIER + "/blende_aus"
KERN = HIER + "/menu.rbf"
KANN = HIER + "/menu.rbf.kann"
INI = "/media/fat/MiSTer.ini"

STEUER = 0x23896000             # steht so in der menu.rbf, gleich hinter A
BILD_B = 0x23900000
GROESSE = 640 * 240 * 4
SCHLUESSEL = 0x44524731

DAUER = 0.17                    # so lange dauert eine Blende
RESERVE = 0.06                  # bis sie sicher durch ist (auch bei 50 Hz)
RUHE = 0.30                     # so lange muss es vorher still gewesen sein

EINER = None                    # fuer den Schalter im Menue


def schritt_fuer(dauer):
    """Wie viel je Bild dazukommt (von 256), bei 60 Bildern je Sekunde"""
    return max(1, min(255, int(round(256 / (dauer * 60)))))


def wort(nummer, schritt, an):
    """8 Byte, wie sie im Speicher stehen"""
    hoch = (nummer & 255) << 24 | (schritt & 255) << 16 | (1 if an else 0)
    return struct.pack("<II", hoch ^ SCHLUESSEL, hoch)


def kern_kann(kern=KERN, kann=KANN):
    """Ist das die menu.rbf, die blenden kann? CRC statt MD5: das hier laeuft
    beim Einschalten."""
    try:
        with open(kann) as f:
            soll = f.read().split()[0].lower()
        with open(kern, "rb") as f:
            return "%08x" % zlib.crc32(f.read()) == soll
    except (OSError, IndexError, ValueError):
        return False


def bild_geht(ini=INI):
    """31 kHz: dort blendet das FPGA nicht. PAL: noch nicht geprueft."""
    try:
        with open(ini, encoding="latin-1") as f:
            for z in f:
                z = z.split(";")[0].replace(" ", "").replace("\t", "").lower()
                name, _, wert = z.strip().partition("=")
                if name in ("forced_scandoubler", "menu_pal") \
                        and wert not in ("", "0"):
                    return False
    except OSError:
        pass
    return True


def oeffnen(pfad="/dev/mem"):
    """-> (Steuerwort, zweites Bild). Das Wort nimmt den alten, geraden Weg:
    dort bleibt nichts unterwegs liegen."""
    import schnell
    fd = os.open(pfad, os.O_RDWR | os.O_SYNC)
    try:
        steuer = mmap.mmap(fd, 4096, mmap.MAP_SHARED,
                           mmap.PROT_READ | mmap.PROT_WRITE, offset=STEUER)
    finally:
        os.close(fd)
    return steuer, schnell.oeffnen(BILD_B, GROESSE, pfad)


class Blende(object):
    """Entsteht einmal im Original, jede Kopie bekommt sie mit."""

    def __init__(self, speicher, uhr=time.monotonic, an=None):
        self.uhr = uhr
        self.steuer, self.b = speicher
        self.c_b = ctypes.c_char.from_buffer(self.b)
        self.ort_b = ctypes.addressof(self.c_b)
        self.an = not os.path.exists(AUS) if an is None else an
        self.bis = None             # so lange laeuft unsere Blende
        self.orte = None            # A und was darin steht (schatten)
        self.gleich = False         # B steht schon so da wie A
        self.auftrag_seit = -1e9
        self.ruhig = True
        self.zahl = 0
        self.startet = 0            # mit diesem Schritt, sobald B fertig ist
        self.nach_a = False
        # Nennt dem FPGA nur die Nummer, die naechste startet dann etwas
        self.aus()

    # -- Das Steuerwort --------------------------------------------------------
    def lesen(self):
        """-> (Nummer, an). Was andere Kopien geschrieben haben, zaehlt mit."""
        tief, hoch = struct.unpack("<II", self.steuer[0:8])
        if tief != hoch ^ SCHLUESSEL or hoch & 0xFFFE:
            return 0, False
        return hoch >> 24, bool(hoch & 1)

    def aus(self):
        # Ein halb geschriebenes Wort passt nicht zum Schluessel: das FPGA
        # uebergeht es und liest beim naechsten Bild neu.
        self.steuer[0:8] = wort(self.lesen()[0], 0, False)

    # -- Aus der Schleife ------------------------------------------------------
    def auftrag(self):
        """Es kam etwas Neues vom Original."""
        t = self.uhr()
        self.ruhig = not 0 <= t - self.auftrag_seit < RUHE
        self.auftrag_seit = t

    def rest(self):
        """Sekunden, bis weiter() gerufen werden will. None: nichts laeuft."""
        if self.bis is None:
            return None
        # springt die Uhr zurueck, nicht laenger warten als eine Blende
        return min(max(0.0, self.bis - self.uhr()), 1.0)

    def weiter(self, menue=True):
        """-> True, wenn die Blende gerade zu Ende ging"""
        if self.bis is None or self.uhr() < self.bis:
            return False
        self.fertig(menue)
        return True

    def fertig(self, menue=True):
        """Das Bild nach A, dann erst zurueckschalten: kein Sprung"""
        if self.bis is None:
            return
        self.bis = None
        if menue:
            ctypes.memmove(self.orte[0], self.orte[1], GROESSE)
            self.aus()
            self.gleich = True

    def mitnehmen(self, feld):
        """Was sich waehrend der Blende bewegt, auch im alten Bild bewegen
        (gleiten.py): sonst stuende dort eine zweite Auswahl. feld: (x0, y0,
        x1, y1) in 320x240, der Rand fuer das Glaetten kommt dazu."""
        if self.bis is None:
            return
        x0, x1 = max(0, feld[0] - 2) * 8, min(320, feld[2] + 2) * 8
        nach, von = self.orte
        for y in range(max(0, feld[1] - 1), min(240, feld[3] + 1)):
            ctypes.memmove(nach + y * 2560 + x0, von + y * 2560 + x0, x1 - x0)

    def vergessen(self):
        """Das Menue ist weg, der Speicher gehoert jemand anderem."""
        self.bis, self.gleich = None, False

    # -- Um jedes Bild herum -----------------------------------------------------
    def ziel(self, a, schatten, alles, weich, dauer=None):
        """Wohin das Bild soll. weich: False, True (nur nach etwas Ruhe) oder
        "immer". alles: es wird ganz gemalt, nicht nur der Unterschied."""
        self.startet, self.nach_a = 0, False
        if self.bis is not None:
            if not weich and not alles:
                return self.ort_b       # es geht im laufenden Bild mit auf
            self.fertig()
            self.nach_a = True
            return a
        if not weich or not self.an or not (self.ruhig or weich == "immer") \
                or self.lesen()[1]:
            # auch, wenn eine beendete Kopie noch etwas laufen hat
            self.nach_a = True
            return a
        if not alles and not self.gleich:
            ctypes.memmove(self.ort_b, schatten, GROESSE)
            self.gleich = True
        self.orte = a, schatten
        self.dauer = dauer or DAUER
        self.startet = schritt_fuer(self.dauer)
        return self.ort_b

    def gezeigt(self):
        """Das Bild steht dort, wohin es sollte."""
        if self.startet:
            nummer = self.lesen()[0] + 1
            self.steuer[0:8] = wort(nummer, self.startet, True)
            self.bis = self.uhr() + self.dauer + RESERVE
            self.zahl += 1
            self.startet = 0
        elif self.nach_a:
            self.gleich = False
            if self.lesen()[1]:
                self.aus()


def bauen(speicher=None, kern=KERN, kann=KANN, ini=INI):
    """-> Blende oder None, wenn es hier nicht geht"""
    global EINER
    EINER = None
    if kern_kann(kern, kann) and bild_geht(ini):
        EINER = Blende(speicher or oeffnen())
    return EINER
