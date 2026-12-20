# -*- coding: utf-8 -*-
"""Das Ruckel-Protokoll: WER hat waehrend eines Rucklers gerechnet?
(Build 429)

NUTZER: "einige Sachen, die im Hintergrund laufen oder nachgerechnet
werden, fallen immer wieder ab und zu durch ein wenig Lag oder Stocken
auf" - "falls du noch einen Bench brauchst oder Daten, gib mir die
Befehle".

Die Hauptschleife misst seit langem jede Runde und schreibt eine
RUCKLER-Zeile, wenn Verarbeiten + Zeichnen einer Eingabe laenger als
RUCKLER_SCHWELLE dauert (mit Aufteilung, wohin die Zeit IM ZEICHNEN ging,
und den Sammlungen der Speicherbereinigung). Was dort fehlt: ob in
diesem Moment ein ANDERER Faden oder ein anderes Programm die CPU hatte.
Genau das ist der Verdacht - Python laesst je Programm nur einen Faden
gleichzeitig rechnen, und auf dem MiSTer gibt es zwei Kerne.

WIE: am Ende jeder Runde ein Abzug der CPU-Zeiten (je Faden aus
/proc/self/task/<tid>/stat, das ganze System aus /proc/stat); kommt eine
RUCKLER-Zeile, steht darunter eine RUCKEL-Zeile mit dem Unterschied:

  RUCKEL: 182 ms | System 2 Kerne: 165 % (Warten auf Karte/USB 12 %) |
  Dragend 150 ms: Haupt 60, titelzahl 80, metadaten 10 | andere
  Programme ~30 ms | Faeden: titelzahl, metadaten, miniatur-lader

Die Namen der Faeden kommen aus Python (threading): gesetzte Namen wie
"titelzahl", sonst der Name der Funktion, die der Faden ausfuehrt.

NUR MIT SCHALTER - die Datei /media/fat/frontend/ruckel_protokoll.
Ohne sie kostet das hier nichts (ein os.path.exists alle 5 s). Mit ihr
je Eingabe ein paar Dateien aus /proc (im Speicher, nicht auf der
Karte). Die Uhr von /proc zaehlt in Hundertstelsekunden - genau genug
fuer Ruckler ab 80 ms.
"""
import os
import threading
import time

AN_DATEI = "/media/fat/frontend/ruckel_protokoll"
PRUEF_ABSTAND = 5.0
PROC = "/proc"


def _tick():
    try:
        return float(os.sysconf("SC_CLK_TCK")) or 100.0
    except (ValueError, OSError, AttributeError):
        return 100.0


TICK = _tick()


def _stat_felder(text):
    """Die Felder nach dem Programmnamen in (...) - der darf Leerzeichen
    und Klammern enthalten, deshalb ab der LETZTEN ')'."""
    i = text.rfind(")")
    if i < 0:
        return None
    return text[i + 2:].split()


def faden_cpu(proc=PROC):
    """{tid: CPU-Ticks (Nutzer + System)} aller Faeden dieses Programms."""
    raus = {}
    basis = os.path.join(proc, "self", "task")
    try:
        tids = os.listdir(basis)
    except OSError:
        return raus
    for tid in tids:
        try:
            with open(os.path.join(basis, tid, "stat")) as f:
                felder = _stat_felder(f.read())
        except OSError:
            continue
        # nach ")": state(0) ppid(1) ... utime(11) stime(12)
        if felder and len(felder) > 12:
            try:
                raus[int(tid)] = int(felder[11]) + int(felder[12])
            except ValueError:
                pass
    return raus


def system_cpu(proc=PROC):
    """(belegt, iowait, gesamt) in Ticks ueber alle Kerne, und die Zahl
    der Kerne - aus /proc/stat."""
    try:
        with open(os.path.join(proc, "stat")) as f:
            zeilen = f.read().splitlines()
    except OSError:
        return None, 0
    kerne = sum(1 for z in zeilen if z.startswith("cpu") and z[3:4].isdigit())
    for z in zeilen:
        if z.startswith("cpu "):
            werte = [int(x) for x in z.split()[1:] if x.isdigit()]
            if len(werte) < 5:
                return None, kerne
            leer, warten = werte[3], werte[4]
            gesamt = sum(werte[:8])
            return (gesamt - leer - warten, warten, gesamt), kerne
    return None, kerne


def faden_namen():
    """{native_id: Name} der Python-Faeden - gesetzter Name, sonst die
    Funktion, die er ausfuehrt."""
    raus = {}
    haupt = threading.main_thread()
    for th in threading.enumerate():
        nid = getattr(th, "native_id", None)
        if nid is None:
            continue
        if th is haupt:
            raus[nid] = "Haupt"
            continue
        name = th.name or ""
        if name.startswith("Thread-") or not name:
            ziel = getattr(th, "_target", None)
            fn = getattr(ziel, "__name__", None)
            if fn:
                name = fn
        raus[nid] = name or "?"
    return raus


class Protokoll(object):
    """Siehe Modulkommentar. merken() wenn die Verarbeitung einer Eingabe
    beginnt, schluss() wenn ihr Bild fertig ist (VOR dem Warten auf die
    naechste Taste - sonst zaehlte die Leerlaufzeit mit), zeile(busy)
    beim Ruckler."""

    def __init__(self, an_datei=AN_DATEI, proc=PROC, uhr=time.monotonic):
        self.an_datei = an_datei
        self.proc = proc
        self.uhr = uhr
        self._an = False
        self._geprueft = -1e9
        self._start = None
        self._ende = None

    def an(self):
        jetzt = self.uhr()
        if jetzt - self._geprueft >= PRUEF_ABSTAND:
            self._geprueft = jetzt
            self._an = os.path.exists(self.an_datei)
            if not self._an:
                self._start = self._ende = None
        return self._an

    def _abzug(self):
        sysw, kerne = system_cpu(self.proc)
        return (self.uhr(), faden_cpu(self.proc), sysw, kerne)

    def merken(self):
        if self.an():
            self._start = self._abzug()
            self._ende = None

    def schluss(self):
        if self._an and self._start is not None:
            self._ende = self._abzug()

    def zeile(self, busy):
        """Die RUCKEL-Zeile fuer einen Ruckler von busy Sekunden - oder
        None (aus, oder kein vollstaendiger Abzug)."""
        if not self._an or self._start is None or self._ende is None:
            return None
        t0, faeden0, sys0, _k0 = self._start
        t1, faeden1, sys1, kerne = self._ende
        dauer = max(1e-3, t1 - t0)
        namen = faden_namen()
        ms = 1000.0 / TICK
        nach_name = {}
        summe = 0
        for tid, ticks in faeden1.items():
            d = ticks - faeden0[tid] if tid in faeden0 else ticks
            if d > 0:
                summe += d
                n = namen.get(tid, "beendet")
                nach_name[n] = nach_name.get(n, 0) + d
        je = sorted(((d, n) for n, d in nach_name.items()),
                    key=lambda x: (-x[0], x[1]))
        teile = ["RUCKEL: %.0f ms" % (busy * 1000.0)]
        teile.append("Dragend %.0f ms: %s" % (
            summe * ms, ", ".join("%s %.0f" % (n, d * ms)
                                  for d, n in je[:6]) or "-"))
        if sys0 and sys1:
            k = kerne or 1
            belegt = sys1[0] - sys0[0]
            warten = sys1[1] - sys0[1]
            gesamt = max(1, sys1[2] - sys0[2])
            teile.insert(1, "System %d Kerne: %.0f %% (Warten auf Karte/USB "
                         "%.0f %%)" % (k, 100.0 * belegt * k / gesamt,
                                       100.0 * warten * k / gesamt))
            teile.append("andere Programme ~%.0f ms"
                         % (max(0, belegt - summe) * ms))
        aktiv = sorted(set(n for n in namen.values() if n != "Haupt"))
        teile.append("Faeden: %s" % (", ".join(aktiv) or "-"))
        teile.append("gemessen %.0f ms" % (dauer * 1000.0))
        return " | ".join(teile)
