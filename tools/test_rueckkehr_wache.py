#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Wache nach der Rueckkehr ins Frontend (Build 363).

DER BEFUND: "manchmal bleibe ich, wenn ich aus dem Spiel zurueck ins
Frontend gehe, im OSD haengen" - ein einzelnes F9, das waehrend MiSTers
Neustart verloren geht, und danach hat niemand nachgesehen.

GEPRUEFT WIRD, mit kuenstlicher Uhr und kuenstlicher MiSTer-Last:
  1. Das OSD steht (100 %): nach zwei Fenstern F9, danach ruhig ->
     "nachgefasst", genau ein F9.
  2. Alles gut (1 %): kein F9.
  3. Eine einzelne Lastspitze loest KEIN F9 aus (F9 schaltet um!).
  4. Bleibt es stehen: hoechstens MAX_F9, dann aufgegeben.
  5. Ein Core startet / die Wache wird gestoppt / keine Messung: kein F9.
  6. MisterCPU liest /proc richtig und sucht neu, wenn der Prozess weg ist.
  7. Im Frontend: back_to_frontend() startet sie in einem Faden; alles,
     was das OSD absichtlich zeigt, stoppt sie zuerst; nach dem Stopp
     wird nichts mehr eingespeist; von Anfang bis Ende mit echtem Faden.
  8. Der ROM-Waechter sieht nicht mitten im Blaettern nach.

Ausfuehren:
    python3 tools/test_rueckkehr_wache.py
"""
import os
import shutil
import sys
import tempfile
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

import fe.rueckkehr_wache as RW                          # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


class Welt(object):
    """Kuenstliche Uhr und MiSTer: last(t) sagt, wie viel Prozent MiSTer
    zum Zeitpunkt t verbraucht; ein F9 kann die Last umschalten."""

    def __init__(self, last, nach_f9=None, core="MENU"):
        self.t = 0.0
        self.cpu = 0.0
        self.last = last
        self.nach_f9 = nach_f9
        self.core = core
        self.f9 = []

    def uhr(self):
        return self.t

    def schlaf(self, d):
        # in kleinen Schritten, damit die Last sich mitten im Fenster
        # aendern kann
        ende = self.t + d
        while self.t < ende - 1e-9:
            dt = min(0.05, ende - self.t)
            self.cpu += self.last(self.t) / 100.0 * dt
            self.t += dt

    def cpu_fn(self):
        return self.cpu

    def inject(self):
        self.f9.append(self.t)
        if self.nach_f9 is not None:
            self.last = self.nach_f9

    def wache(self, **kw):
        return RW.RueckkehrWache(cpu_fn=kw.pop("cpu_fn", self.cpu_fn),
                                 core_fn=lambda: self.core,
                                 inject_fn=self.inject,
                                 uhr=self.uhr, schlaf=self.schlaf, **kw)


# -----------------------------------------------------------------------
print("Test 1: das OSD steht")
# -----------------------------------------------------------------------
w = Welt(lambda t: 100.0, nach_f9=lambda t: 1.5)
log = []
erg = w.wache(log_fn=log.append).lauf()
check("ausgang: nachgefasst", erg == "nachgefasst", erg)
check("genau ein F9", len(w.f9) == 1, w.f9)
check("erst nach zwei Messfenstern (nicht sofort)",
      abs(w.f9[0] - 2 * RW.RueckkehrWache.FENSTER) < 0.11, w.f9)
check("im Log steht es", any("F9 nachgefasst (1/3)" in z for z in log)
      and any("liegt unser Bild oben" in z for z in log), log)

# -----------------------------------------------------------------------
print("Test 2: alles gut")
# -----------------------------------------------------------------------
w = Welt(lambda t: 1.4)
erg = w.wache().lauf()
check("ok, kein F9", erg == "ok" and w.f9 == [], (erg, w.f9))
check("nach zwei ruhigen Fenstern ist sie fertig (keine 15 s)",
      w.t < 2.2, w.t)

# -----------------------------------------------------------------------
print("Test 3: eine Lastspitze ist kein OSD")
# -----------------------------------------------------------------------
w = Welt(lambda t: 100.0 if t < 1.0 else 1.0)
erg = w.wache().lauf()
check("eine Sekunde Anschlag (MiSTer richtet sich ein): kein F9",
      erg == "ok" and w.f9 == [], (erg, w.f9))
w = Welt(lambda t: 100.0 if (t < 1.0 or 2.0 <= t < 3.0) else 1.0)
erg = w.wache().lauf()
check("hoch, ruhig, hoch: auch kein F9 (nur zwei HINTEREINANDER)",
      w.f9 == [], (erg, w.f9))

# -----------------------------------------------------------------------
print("Test 4: es bleibt stehen")
# -----------------------------------------------------------------------
w = Welt(lambda t: 100.0)
log = []
erg = w.wache(log_fn=log.append).lauf()
check("hoechstens MAX_F9, dann aufgegeben",
      erg == "aufgegeben" and len(w.f9) == RW.RueckkehrWache.MAX_F9,
      (erg, len(w.f9)))
check("zwischen zwei F9 liegen wieder zwei volle Messfenster",
      all(b - a >= 2 * RW.RueckkehrWache.FENSTER
          for a, b in zip(w.f9, w.f9[1:])), w.f9)
check("und alles innerhalb der DAUER", w.t <= RW.RueckkehrWache.DAUER + 1)

# -----------------------------------------------------------------------
print("Test 5: Core, Stopp, keine Messung")
# -----------------------------------------------------------------------
w = Welt(lambda t: 100.0, core="SNES")
check("ein Core laeuft: Schluss, kein F9",
      w.wache().lauf() == "core" and w.f9 == [])
w = Welt(lambda t: 100.0)
ev = threading.Event()
ev.set()
check("gestoppt: kein F9", w.wache(stop=ev).lauf() == "gestoppt"
      and w.f9 == [])
w = Welt(lambda t: 100.0)
check("keine Messung moeglich: kein F9, Ende nach DAUER",
      w.wache(cpu_fn=lambda: None).lauf() == "ohne_messung"
      and w.f9 == [] and w.t >= RW.RueckkehrWache.DAUER)


def kaputt():
    raise RuntimeError("weg")


w = Welt(lambda t: 1.0)
check("ein Fehler in der Messung beendet sie still",
      w.wache(cpu_fn=kaputt).lauf() == "fehler" and w.f9 == [])

# -----------------------------------------------------------------------
print("Test 6: MisterCPU")
# -----------------------------------------------------------------------
TMP = tempfile.mkdtemp(prefix="rk_wache_")
try:
    def prozess(pid, cmd, utime, stime):
        d = os.path.join(TMP, str(pid))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write(cmd)
        with open(os.path.join(d, "stat"), "w") as f:
            f.write("%d (Mi ST) er) S 1 2 3 4 5 6 7 8 9 10 %d %d 0 0\n"
                    % (pid, utime, stime))
    prozess(10, b"/usr/bin/python3\0/media/fat/MiSTer\0", 999, 999)
    prozess(42, b"/media/fat/MiSTer\0", 300, 100)
    os.makedirs(os.path.join(TMP, "self"))
    m = RW.MisterCPU(clk_tck=100, proc=TMP)
    check("gefunden wird genau das Programm (erstes Feld), nicht ein "
          "Aufruf mit dem Pfad", m.sekunden() == 4.0 and m.pid == "42",
          (m.pid,))
    prozess(42, b"/media/fat/MiSTer\0", 500, 100)
    check("die Zeit waechst mit", m.sekunden() == 6.0)
    shutil.rmtree(os.path.join(TMP, "42"))
    check("Prozess weg: None, und es wird neu gesucht",
          m.sekunden() is None and m.pid is None)
    prozess(43, b"/media/fat/MiSTer\0", 100, 0)
    check("... und der neue gefunden", m.sekunden() == 1.0 and m.pid == "43")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# -----------------------------------------------------------------------
print("Test 7: im Frontend")
# -----------------------------------------------------------------------
q = open(os.path.join(os.path.dirname(fm.__file__), "frontend.py"),
         encoding="utf-8").read()
btf = H.koerper(q, "back_to_frontend", "Frontend")
check("back_to_frontend() startet die Wache, ganz am Ende",
      btf.rstrip().endswith("self._rueckkehr_wache_starten()"))
for name in ("open_osd", "run_core", "run_script"):
    k = H.nur_code(H.koerper(q, name, "Frontend"))
    zeilen = [z.strip() for z in k.splitlines()[1:] if z.strip()]
    check("%s() stoppt sie zuerst (vor jedem F12, Core, Skript)" % name,
          "self._rueckkehr_wache_stoppen()" in zeilen[:3], zeilen[:3])
i = q.index('LOG("Exit: injiziere F12 (%d/%d)"')
check("das Beenden stoppt sie vor dem F12",
      "self._rueckkehr_wache_stoppen()" in q[i - 400:i])

f = H.make_frontend(page=0, titles=["Alpha", "Beta"])
gespeist = []
f.inp.inject = lambda key: gespeist.append(key)
alt_fenster = RW.RueckkehrWache.FENSTER
alt_nach = RW.RueckkehrWache.NACH_F9
alt_cpu = RW.MisterCPU
alt_core = fm.current_core
RW.RueckkehrWache.FENSTER = 0.05
RW.RueckkehrWache.NACH_F9 = 0.02
# Der Pruefstand friert time.monotonic() ein; die Wache selbst laeuft
# auf der echten Uhr (ihr Vorgabewert ist vor dem Einfrieren gebunden).
# Die falsche MiSTer-Last rechnet deshalb mit perf_counter().
zustand = {"last": 100.0, "cpu": 0.0, "t": time.perf_counter()}


class FalscheCPU(object):
    def __init__(self, *_a, **_k):
        pass

    def sekunden(self):
        jetzt = time.perf_counter()
        zustand["cpu"] += zustand["last"] / 100.0 * (jetzt - zustand["t"])
        zustand["t"] = jetzt
        return zustand["cpu"]


RW.MisterCPU = FalscheCPU
fm.current_core = lambda: "MENU"
_echt_inject = gespeist.append


def _inject(key):
    gespeist.append(key)
    zustand["last"] = 1.0           # das F9 hat gesessen
f.inp.inject = _inject
try:
    vorher = set(t.name for t in threading.enumerate())
    f._rueckkehr_wache_starten()
    faden = [t for t in threading.enumerate() if t.name == "rueckkehr-wache"]
    check("ein eigener Faden laeuft", len(faden) == 1)
    faden[0].join(5.0)
    check("das OSD stand: genau ein F9 eingespeist, dann fertig",
          gespeist == [fm.KEY_F9] and not faden[0].is_alive(), gespeist)
    check("und der Login-Gruss wird danach weggewischt (wie nach jedem F9)",
          f._f9_aufraeumen_ab is not None)
    # Gestoppt, bevor es so weit ist.
    gespeist[:] = []
    zustand["last"] = 100.0
    f._rueckkehr_wache_starten()
    f._rueckkehr_wache_stoppen()
    for t in threading.enumerate():
        if t.name == "rueckkehr-wache":
            t.join(5.0)
    check("gestoppt (z.B. F12 zum OSD): nichts eingespeist", gespeist == [],
          gespeist)
    f._rk_wache.inject_fn()
    check("auch ein spaeter Aufruf speist nach dem Stopp nichts mehr ein",
          gespeist == [])
    # Eine neue Rueckkehr loest die alte Wache ab.
    f._rueckkehr_wache_starten()
    alt_stop = f._rk_wache_stop
    f._rueckkehr_wache_starten()
    check("eine neue Rueckkehr stoppt die alte Wache",
          alt_stop.is_set() and not f._rk_wache_stop.is_set())
    f._rueckkehr_wache_stoppen()
finally:
    RW.RueckkehrWache.FENSTER = alt_fenster
    RW.RueckkehrWache.NACH_F9 = alt_nach
    RW.MisterCPU = alt_cpu
    fm.current_core = alt_core
    for t in threading.enumerate():
        if t.name == "rueckkehr-wache":
            t.join(5.0)

# -----------------------------------------------------------------------
print("Test 8: der ROM-Waechter blaettert nicht mit")
# -----------------------------------------------------------------------
i = q.index("_rw = self._rom_beobachten()")
kopf = q[q.rindex("if (romwacht_an()", 0, i):i]
check("nur, wenn nicht navigiert wird und die Eingabe ruht",
      "not nav_active" in kopf and "self.ROM_BLICK_RUHE" in kopf
      and "self._last_input_time" in kopf, kopf[:200])
check("die Ruhe: 1 s", fm.Frontend.ROM_BLICK_RUHE == 1.0)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
