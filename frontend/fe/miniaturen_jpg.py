"""Alte Miniaturen einmal auf JPG umstellen (Build 439).

GEMESSEN AUF DEM GERAET (Ruckel-Protokoll des Nutzers, Raster, Galerie
und Coverflow): in fast jedem langsamen Schritt stand der Hauptfaden in
_thumb_cache_get() - beim Oeffnen und Lesen der Datei (art.py, "open"
und "f.read()") und beim Auspacken mit zlib ("zlib.decompress"). Das
JPEG-Auspacken (decode_jpeg) kam dagegen nur zweimal vor.

DER GRUND: eine Miniatur der alten Fassung ("ART1") ist zlib-gepackt -
bei einem grossen Cover rund ein Megabyte, das von der Karte gelesen
und entpackt werden muss. Seit Build 201 werden Miniaturen als JPG
geschrieben ("JPG1", ein Bruchteil davon), die alten aber nur einzeln
nachgezogen: hoechstens eine alle zwei Sekunden, nur im Stillstand und
nur die, die gerade angezeigt wird (_thumb_als_jpg_nachziehen() in
fe/art.py - "bei 97.000 Eintraegen ... eine Sache von Wochen"). Wer
seine Miniaturen vor Build 201 vorbereitet hat, liest deshalb noch
heute fast nur alte Dateien.

HIER: EIN EIGENER PROZESS geht EINMAL durch den Zwischenspeicher und
schreibt jede alte Miniatur nach derselben Regel wie _thumb_cache_put()
neu - JPG nur, wenn das gepackte Bild mindestens THUMB_JPEG_AB_BYTES
hat und das JPG hoechstens halb so gross wird; sonst bleibt sie, wie
sie ist. Mit niedrigster Prioritaet (nice/ionice), einer Pause nach
jeder umgeschriebenen Datei, angehalten waehrend eines Spiels.

WAS DABEI NICHT KAPUTTGEHEN DARF:

  - Der Name bleibt (der Schluessel haengt am Cover und an der
    Kastengroesse, nicht am Format) - das Frontend liest beide Formate.
  - Geschrieben wird ueber eine eigene .tmp-Datei und os.replace(), und
    zwar nur, wenn die Datei in der Zwischenzeit unveraendert ist
    (Groesse und Aenderungszeit). Hat das Frontend sie inzwischen selbst
    neu geschrieben oder verdraengt, bleibt seine Fassung.
  - Zugriffs- und Aenderungszeit bleiben: nach ihnen verdraengt
    fe/art.py die am laengsten unbenutzten Miniaturen.
  - Eine Datei, die nicht gelesen oder entpackt werden kann, bleibt
    unangetastet ("f") - das Frontend rechnet sie bei Bedarf neu.

Am Ende eines VOLLSTAENDIGEN Laufs liegt die Marke FERTIG_MARKE im
Zwischenspeicher; danach startet das Frontend ihn nicht mehr. Ein
abgebrochener Lauf faengt beim naechsten Mal von vorn an und
ueberspringt, was schon JPG ist (nur vier Byte gelesen).
"""
import os
import shutil
import signal
import struct
import subprocess
import sys
import time
import zlib

KOPF_ART = b"ART1"
KOPF_JPG = b"JPG1"
FERTIG_MARKE = ".jpg_umgestellt"
PAUSE = 0.05             # nach jeder umgeschriebenen Datei
EINTRAEGE_JE_PAUSE = 25  # und nach so vielen uebersprungenen (Build 441)
FASSUNG = "1"

ERGEBNISSE = ("j", "s", "k", "b", "f")


def _bildlib():
    from fe import bildlib
    return bildlib


def umwandeln(datei, ab_bytes, guete, packen=None):
    """Eine Datei. Rueckgabe:
    j  umgeschrieben auf JPG
    s  schon JPG (oder keine Miniatur, etwa die Marke "Original passt")
    k  klein - unter ab_bytes gepackt, JPG holt dort nichts
    b  bleibt - das JPG waere nicht hoechstens halb so gross
    f  nicht lesbar/entpackbar, oder in der Zwischenzeit veraendert"""
    try:
        st = os.stat(datei)
        with open(datei, "rb") as f:
            kopf = f.read(8)
            if len(kopf) < 8 or kopf[:4] != KOPF_ART:
                return "s"
            gepackt = f.read()
    except OSError:
        return "f"
    if len(gepackt) < ab_bytes:
        return "k"
    try:
        tw, th = struct.unpack("<HH", kopf[4:8])
        pix = zlib.decompress(gepackt)
    except (struct.error, zlib.error, ValueError):
        return "f"
    if not tw or not th or len(pix) != tw * th * 4:
        return "f"
    if packen is None:
        packen = _bildlib().encode_jpeg
    try:
        jpg = packen(tw, th, pix, guete)
    except Exception:                                    # noqa: BLE001
        jpg = None
    if not jpg or len(jpg) * 2 > len(gepackt):
        return "b"
    tmp = datei + ".tmpjpg%d" % os.getpid()
    try:
        with open(tmp, "wb") as f:
            f.write(KOPF_JPG + struct.pack("<HH", tw, th) + jpg)
        os.utime(tmp, ns=(st.st_atime_ns, st.st_mtime_ns))
        jetzt = os.stat(datei)
        if (jetzt.st_size, jetzt.st_mtime_ns) != (st.st_size,
                                                   st.st_mtime_ns):
            raise OSError("in der Zwischenzeit veraendert")
        os.replace(tmp, datei)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return "f"
    return "j"


def dateien(wurzel):
    """Alle Miniaturen unter wurzel (hd/ und sd/, je 256 Unterordner)."""
    for modus in ("hd", "sd"):
        basis = os.path.join(wurzel, modus)
        try:
            unter = sorted(os.listdir(basis))
        except OSError:
            continue
        for u in unter:
            ordner = os.path.join(basis, u)
            try:
                namen = os.listdir(ordner)
            except OSError:
                continue
            for n in namen:
                if n.endswith(".art"):
                    yield os.path.join(ordner, n)
                elif ".art.tmpjpg" in n and _leiche(n):
                    try:
                        os.remove(os.path.join(ordner, n))
                    except OSError:
                        pass


def _leiche(name):
    """Build 441: eine .tmpjpg<pid> aus einem Lauf, den es nicht mehr
    gibt (beim Schreiben beendet oder ausgeschaltet)? Lebt der Prozess
    noch, ist es seine Datei."""
    try:
        pid = int(name.rsplit(".tmpjpg", 1)[1])
    except (IndexError, ValueError):
        return False
    return not os.path.exists("/proc/%d" % pid)


def lauf(wurzel, ab_bytes, guete, packen=None, pause=PAUSE,
         schlafen=time.sleep, melden=None):
    """Einmal durch. Rueckgabe: {"j": n, ..., "gespart": Byte}."""
    zahl = dict((e, 0) for e in ERGEBNISSE)
    zahl["gespart"] = 0
    ohne_pause = 0
    for datei in dateien(wurzel):
        try:
            vorher = os.path.getsize(datei)
        except OSError:
            vorher = 0
        erg = umwandeln(datei, ab_bytes, guete, packen)
        zahl[erg] += 1
        if erg == "j":
            try:
                zahl["gespart"] += max(0, vorher - os.path.getsize(datei))
            except OSError:
                pass
        # Build 441: auch nach einem vergeblichen Packen ("b") und alle
        # EINTRAEGE_JE_PAUSE uebersprungenen Dateien Luft lassen - sonst
        # liest ein zweiter Lauf zehntausende Dateien ohne Pause an.
        ohne_pause = 0 if erg in ("j", "b") else ohne_pause + 1
        if pause and (erg in ("j", "b") or ohne_pause >= EINTRAEGE_JE_PAUSE):
            ohne_pause = 0
            schlafen(pause)
        if melden is not None:
            melden(zahl)
    return zahl


def zusammenfassung(zahl):
    return ("j=%d s=%d k=%d b=%d f=%d gespart=%d"
            % (zahl["j"], zahl["s"], zahl["k"], zahl["b"], zahl["f"],
               zahl["gespart"]))


def marke(wurzel):
    return os.path.join(wurzel, FERTIG_MARKE)


def ist_fertig(wurzel):
    try:
        with open(marke(wurzel)) as f:
            return f.read().strip() == FASSUNG
    except OSError:
        return False


def marke_setzen(wurzel):
    pfad = marke(wurzel)
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w") as f:
            f.write(FASSUNG + "\n")
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def haupt(argv):
    """python -m-artig: miniaturen_jpg.py <wurzel>. Eine Zeile auf die
    Standardausgabe am Ende: "FERTIG <zusammenfassung>" oder
    "KEIN_JPEG" (dieses Geraet kann kein JPEG schreiben)."""
    wurzel = argv[1]
    # Wie fe/prewarm_worker.py: der eigene Ordner ist fe/, eine Ebene
    # darueber liegt frontend/ - von dort ist "fe.art" importierbar.
    oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if oben not in sys.path:
        sys.path.insert(0, oben)
    try:
        from fe import art as _art
        ab_bytes, guete = _art.THUMB_JPEG_AB_BYTES, _art.THUMB_JPEG_GUETE
    except Exception:                                    # noqa: BLE001
        ab_bytes, guete = 64 * 1024, 97
    try:
        kann = _bildlib().schreiben_verfuegbar()
    except Exception:                                    # noqa: BLE001
        kann = False
    if not kann:
        sys.stdout.write("KEIN_JPEG\n")
        sys.stdout.flush()
        return 0
    zahl = lauf(wurzel, ab_bytes, guete)
    marke_setzen(wurzel)
    sys.stdout.write("FERTIG %s\n" % zusammenfassung(zahl))
    sys.stdout.flush()
    return 0


class Umstellung(object):
    """Den Prozess fuehren - starten, anhalten, weiter, abbrechen."""

    def __init__(self, popen=subprocess.Popen, kill=os.kill, python=None,
                 programm=None):
        self._popen = popen
        self._kill = kill
        self.python = python or sys.executable or "/usr/bin/python3"
        self.programm = programm or os.path.abspath(__file__)
        self.proc = None
        self.angehalten = False
        self.ergebnis = None

    def befehl(self, wurzel):
        teile = []
        if shutil.which("ionice"):
            teile += ["ionice", "-c3"]
        if shutil.which("nice"):
            teile += ["nice", "-n", "19"]
        return teile + [self.python, self.programm, wurzel]

    def laeuft(self):
        return self.proc is not None

    def starten(self, wurzel):
        if self.proc is not None:
            return False
        try:
            self.proc = self._popen(self.befehl(wurzel),
                                    stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL,
                                    close_fds=True)
        except OSError:
            self.proc = None
            return False
        self.ergebnis = None
        return True

    def _signal(self, sig):
        if self.proc is None:
            return False
        try:
            self._kill(self.proc.pid, sig)
            return True
        except (OSError, ProcessLookupError):
            return False

    def anhalten(self):
        if (self.proc is not None and not self.angehalten
                and self.proc.poll() is None
                and self._signal(signal.SIGSTOP)):
            self.angehalten = True
            return True
        return False

    def weiter(self):
        if self.angehalten:
            self._signal(signal.SIGCONT)
            self.angehalten = False
            return True
        return False

    def abbrechen(self):
        p, self.proc = self.proc, None
        if p is None:
            return False
        if self.angehalten:
            try:
                self._kill(p.pid, signal.SIGCONT)
            except (OSError, ProcessLookupError):
                pass
            self.angehalten = False
        try:
            p.terminate()
            p.wait(timeout=2)
        except Exception:                                # noqa: BLE001
            pass
        return True

    def pruefen(self):
        """Im Leerlauf. Rueckgabe: die Schlusszeile, sobald der Prozess
        zu Ende ist (einmal), sonst None."""
        p = self.proc
        if p is None or self.angehalten or p.poll() is None:
            return None
        self.proc = None
        try:
            aus = p.stdout.read() if p.stdout else b""
        except (OSError, ValueError):
            aus = b""
        zeile = aus.decode("utf-8", "replace").strip().splitlines()
        self.ergebnis = zeile[-1] if zeile else "ENDE ohne Meldung"
        return self.ergebnis


if __name__ == "__main__":
    sys.exit(haupt(sys.argv))
