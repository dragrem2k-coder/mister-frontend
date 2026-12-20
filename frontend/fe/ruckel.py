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

BUILD 430 - WO GENAU. Die erste Messung beim Nutzer (1080p, 41.410 Spiele)
hat gezeigt: fast immer rechnet der HAUPTFADEN selbst (Raster ~250 ms je
Schritt, Liste ~90 ms), und beim Start lag eine Taste bis 1,8 s beim
Kernel, ohne dass ein Ruckler gemessen wurde. Deshalb jetzt zusaetzlich
ein Probenehmer (eigener Faden, alle 10 ms):

  - waehrend der Hauptfaden an einer Eingabe arbeitet, merkt er sich, in
    welcher Funktion er gerade steckt (die innersten drei Aufrufe). Die
    RUCKEL-Zeile nennt die drei haeufigsten: "Haupt bei: _scale@art.py:812
    < _kachel_zeichnen@frontend.py:13410 (14 x 10 ms), ...";
  - wacht er selbst mehr als STAU_SCHWELLE zu spaet auf, hat jemand die
    GIL so lange festgehalten (ein langer C-Aufruf - json, sort, re ...).
    Dann schreibt er sofort eine GIL-STAU-Zeile mit den Stellen, an denen
    die anderen Faeden gerade stehen.

NUR MIT SCHALTER - die Datei /media/fat/frontend/ruckel_protokoll.
Ohne sie kostet das hier nichts (ein os.path.exists alle 5 s). Mit ihr
je Eingabe ein paar Dateien aus /proc (im Speicher, nicht auf der
Karte). Die Uhr von /proc zaehlt in Hundertstelsekunden - genau genug
fuer Ruckler ab 80 ms.
"""
import os
import sys
import threading
import time

from fe.uhrfest import ruhen   # Build 431

AN_DATEI = "/media/fat/frontend/ruckel_protokoll"
PRUEF_ABSTAND = 5.0
PROC = "/proc"
# Build 430: der Probenehmer
PROBE_TAKT = 0.01
STAU_SCHWELLE = 0.15
PROBE_TIEFE = 3
PROBEN_NAME = "ruckel-proben"
# Wo ein Faden nur wartet (dann steht er nicht in der GIL-STAU-Zeile)
WARTEND = frozenset(("wait", "sleep", "select", "poll", "read_action",
                     "_wait_for_tstate_lock", "get", "accept", "recv",
                     "readinto", "read", "_schleife_warten", "epoll"))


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


def stelle(frame, tiefe=PROBE_TIEFE):
    """"innen@datei:zeile < aufrufer@datei:zeile < ..." - die innersten
    `tiefe` Aufrufe eines Rahmens."""
    teile = []
    while frame is not None and len(teile) < tiefe:
        co = frame.f_code
        teile.append("%s@%s:%d" % (co.co_name,
                                   os.path.basename(co.co_filename),
                                   frame.f_lineno))
        frame = frame.f_back
    return " < ".join(teile)


def wartet(frame):
    return frame is not None and frame.f_code.co_name in WARTEND


class Probenehmer(threading.Thread):
    """Alle PROBE_TAKT Sekunden: wo steht der Hauptfaden (nur, solange
    das Protokoll ein Arbeitsfenster offen hat) - und kam ich zu spaet
    dran (GIL-STAU)?"""

    def __init__(self, protokoll, log=None, uhr=time.monotonic):
        threading.Thread.__init__(self, name=PROBEN_NAME, daemon=True)
        self.protokoll = protokoll
        self.log = log or (lambda text: None)
        self.uhr = uhr
        self.halt = threading.Event()
        self.haupt = threading.main_thread().ident
        self.staus = 0

    def run(self):
        zuletzt = self.uhr()
        # Build 431: ruhen() statt halt.wait() - siehe fe/uhrfest.py
        # (nach einem Uhrsprung zurueck stand der Probenehmer sonst still).
        while not ruhen(self.halt, PROBE_TAKT):
            jetzt = self.uhr()
            spaet = jetzt - zuletzt - PROBE_TAKT
            zuletzt = jetzt
            try:
                rahmen = sys._current_frames()
            except Exception:                            # noqa: BLE001
                continue
            if spaet >= STAU_SCHWELLE:
                self.staus += 1
                self.log(self.stau_zeile(spaet, rahmen))
            if self.protokoll.fenster_offen:
                f = rahmen.get(self.haupt)
                if f is not None:
                    self.protokoll.probe(stelle(f))
            del rahmen

    def stau_zeile(self, spaet, rahmen):
        namen = {}
        for th in threading.enumerate():
            n = th.name or ""
            if n.startswith("Thread-") or not n:
                ziel = getattr(th, "_target", None)
                n = getattr(ziel, "__name__", None) or n or "?"
            namen[th.ident] = "Haupt" if th.ident == self.haupt else n
        teile = []
        for ident, f in rahmen.items():
            if ident == threading.get_ident() or wartet(f):
                continue
            teile.append("%s bei %s" % (namen.get(ident, "?"), stelle(f)))
        return ("GIL-STAU: %.0f ms blockiert | rechnend: %s"
                % (spaet * 1000.0, "; ".join(teile) or "-"))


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
        # Build 430
        self.fenster_offen = False
        self._proben = {}
        self._probenehmer = None
        self.log = None              # wird vom Frontend gesetzt (LOG)
        self.probenehmer_erlaubt = True

    def an(self):
        jetzt = self.uhr()
        if jetzt - self._geprueft >= PRUEF_ABSTAND:
            self._geprueft = jetzt
            self._an = os.path.exists(self.an_datei)
            if not self._an:
                self._start = self._ende = None
                self.fenster_offen = False
                self._probenehmer_aus()
            elif self.probenehmer_erlaubt and self._probenehmer is None:
                self._probenehmer = Probenehmer(self, self.log)
                self._probenehmer.start()
        return self._an

    def _probenehmer_aus(self):
        p, self._probenehmer = self._probenehmer, None
        if p is not None:
            p.halt.set()

    def probe(self, wo):
        """Vom Probenehmer: der Hauptfaden steht gerade bei `wo`."""
        self._proben[wo] = self._proben.get(wo, 0) + 1

    def _abzug(self):
        sysw, kerne = system_cpu(self.proc)
        return (self.uhr(), faden_cpu(self.proc), sysw, kerne)

    def merken(self):
        if self.an():
            self._start = self._abzug()
            self._ende = None
            self._proben = {}
            self.fenster_offen = True

    def schluss(self):
        self.fenster_offen = False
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
        if self._proben:
            oben = sorted(self._proben.items(), key=lambda x: (-x[1], x[0]))
            teile.append("Haupt bei: %s" % ", ".join(
                "%s (%d x %.0f ms)" % (wo, n, PROBE_TAKT * 1000.0)
                for wo, n in oben[:3]))
        aktiv = sorted(set(n for n in namen.values()
                           if n not in ("Haupt", PROBEN_NAME)))
        teile.append("Faeden: %s" % (", ".join(aktiv) or "-"))
        teile.append("gemessen %.0f ms" % (dauer * 1000.0))
        return " | ".join(teile)
