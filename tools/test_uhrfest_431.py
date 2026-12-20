#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Warten, das einen Uhrsprung uebersteht - und die Uhr ohne Sprung
stellen (Build 431).

BEFUND (Messung mit Build 430 beim Nutzer): kurz nach dem Start sprang
die Uhr eine Stunde zurueck (13:04:17 -> 12:04:18): Dragend stellte
UTC+2, der MiSTer danach selbst die richtige Winterzeit. Ab da fehlten
die Proben - auf Python 3.9 wartet Event.wait(t) bis zu einem Zeitpunkt
der Wanduhr, nach dem Sprung also eine Stunde.

GEPRUEFT WIRD:
  1. ruhen(): wie Event.wait(t), aber ohne Event.wait (simuliert: ein
     wait() mit Frist, das "eine Stunde" haengt) und auch bei stehender
     monotoner Uhr (Pruefstand).
  2. Probenehmer, Eingabe-Waechter und RA-Abfrage laufen weiter, wenn
     Event.wait mit Frist haengt.
  3. SprungMelder erkennt -1 h einmal, kleines Nachstellen nicht; der
     Waechter schreibt eine UHR-SPRUNG-Zeile.
  4. Hat Linux eine Zeitzone, stellt NTP die Uhr in UTC (date -u) ohne
     eigenen Versatz; ohne Zone bleibt es wie bisher. Menue und
     Einrichtung zeigen die geltende Zone.

Ausfuehren:
    python3 tools/test_uhrfest_431.py
"""
import os
import re
import sys
import threading
import time
import types

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, _HIER)
import fe.uhrfest as U                                   # noqa: E402
import fe.ruckel as R                                    # noqa: E402
import fe.input as FI                                    # noqa: E402
import fe.timekeeping as TK                              # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def quelle(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


def ohne_kommentare(text):
    """Nur Code - die Kommentare duerfen den alten Aufruf erwaehnen."""
    return "\n".join(z.split("#", 1)[0] for z in text.splitlines())


_ECHT_WAIT = threading.Event.wait


def _haengendes_wait(self, timeout=None):
    """So verhaelt sich Event.wait(t) auf Python 3.9 nach einem
    Uhrsprung zurueck: die Frist liegt eine Stunde in der Zukunft. Ohne
    Frist (oder wenn schon gesetzt) wie immer."""
    if timeout is None or self.is_set():
        return _ECHT_WAIT(self, timeout)
    return _ECHT_WAIT(self, 3600.0)


# ---------------------------------------------------------------------
print("Test 1: ruhen()")
# ---------------------------------------------------------------------
e = threading.Event()
t0 = time.monotonic()
r = U.ruhen(e, 0.25)
d = time.monotonic() - t0
check("ohne Ereignis: False nach der Frist", r is False and 0.2 <= d < 1.0,
      "%.3f s" % d)
e.set()
t0 = time.monotonic()
check("gesetzt: sofort True", U.ruhen(e, 30.0) is True
      and time.monotonic() - t0 < 0.05)

threading.Event.wait = _haengendes_wait
try:
    e2 = threading.Event()
    t0 = time.monotonic()
    check("haengendes Event.wait: ruhen endet trotzdem",
          U.ruhen(e2, 0.2) is False and time.monotonic() - t0 < 1.0)
    e3 = threading.Event()
    # kein threading.Timer - der wartet selbst mit Event.wait(t)
    threading.Thread(target=lambda: (time.sleep(0.15), e3.set()),
                     daemon=True).start()
    t0 = time.monotonic()
    r = U.ruhen(e3, 20.0)
    d = time.monotonic() - t0
    check("gesetzt waehrend des Ruhens: binnen eines Schritts bemerkt",
          r is True and d < 0.5, "%.3f s" % d)
finally:
    threading.Event.wait = _ECHT_WAIT

_mono = time.monotonic
time.monotonic = lambda: 1000.0
try:
    t0 = _mono()
    check("stehende monotone Uhr (Pruefstand): ruhen endet",
          U.ruhen(threading.Event(), 0.2) is False and _mono() - t0 < 1.0)
finally:
    time.monotonic = _mono

# ---------------------------------------------------------------------
print("Test 2: die drei Faeden laufen trotz haengendem wait() weiter")
# ---------------------------------------------------------------------
threading.Event.wait = _haengendes_wait
try:
    # Probenehmer: nimmt weiter Proben
    p = R.Protokoll(an_datei="/nirgends")
    p.fenster_offen = True
    pn = R.Probenehmer(p)
    pn.start()
    time.sleep(0.3)
    proben = sum(p._proben.values())
    pn.halt.set()
    pn.join(1.0)
    check("Probenehmer nimmt Proben", proben >= 5, proben)
    check("Probenehmer endet nach halt", not pn.is_alive())

    # Eingabe-Waechter: holt weiter ab
    geholt = []
    fake = types.SimpleNamespace(
        _wache_takt=0.05, _wache_ende=threading.Event(),
        _lese_lock=threading.RLock(), _zuletzt_gelesen=-1e9,
        wache_laeufe=0, wache_geholt=0)
    fake.abholen = lambda: geholt.append(1) or 1
    th = threading.Thread(target=FI.InputManager._wache_schleife,
                          args=(fake,), daemon=True)
    th.start()
    time.sleep(0.4)
    n = len(geholt)
    fake._wache_ende.set()
    th.join(1.0)
    check("Eingabe-Waechter holt ab", n >= 3, n)
    check("Eingabe-Waechter endet", not th.is_alive())
finally:
    threading.Event.wait = _ECHT_WAIT

FE = quelle("frontend/frontend.py")
ra = re.search(r"def _watch_ra_achievements_during_play\(.*?\n    def ",
               FE, re.S).group(0)
check("RA-Abfrage wartet mit UHRFEST.ruhen",
      "UHRFEST.ruhen(stop_event, self.RA_WATCH_POLL_INTERVAL)" in ra)
check("RA-Abfrage: kein stop_event.wait mit Frist mehr",
      "stop_event.wait(" not in ohne_kommentare(ra))
check("frontend importiert fe.uhrfest", "import fe.uhrfest as UHRFEST" in FE)
RU = quelle("frontend/fe/ruckel.py")
check("Probenehmer: kein halt.wait mehr",
      "halt.wait(" not in ohne_kommentare(RU))
IN = quelle("frontend/fe/input.py")
ws = re.search(r"def _wache_schleife\(self\):.*?\n    def ", IN, re.S).group(0)
check("Waechter: kein _wache_ende.wait mehr",
      "_wache_ende.wait(" not in ohne_kommentare(ws))

# ---------------------------------------------------------------------
print("Test 3: SprungMelder und UHR-SPRUNG-Zeile")
# ---------------------------------------------------------------------
wand = [5000.0]
mono = [100.0]
m = U.SprungMelder(wand=lambda: wand[0], mono=lambda: mono[0])
wand[0] += 1.0
mono[0] += 1.0
check("gleichmaessig: kein Sprung", m.pruefen() is None)
wand[0] += 0.5
check("0,5 s nachgestellt: kein Sprung", m.pruefen() is None)
wand[0] -= 3600.0
s = m.pruefen()
check("eine Stunde zurueck erkannt", s is not None and abs(s + 3600.0) < 1.0, s)
check("nur einmal gemeldet", m.pruefen() is None)
check("sprung_text -1:00:00", U.sprung_text(-3600.0) == "-1:00:00",
      U.sprung_text(-3600.0))
check("sprung_text +12:04:03", U.sprung_text(43443) == "+12:04:03",
      U.sprung_text(43443))


class _EinSprung(object):
    def __init__(self):
        self.n = 0

    def pruefen(self):
        self.n += 1
        return -3600.0 if self.n == 2 else None


zeilen = []
_log, _melder = FI.LOG, U.SprungMelder
FI.LOG = zeilen.append
U.SprungMelder = _EinSprung
try:
    fake = types.SimpleNamespace(
        _wache_takt=0.03, _wache_ende=threading.Event(),
        _lese_lock=threading.RLock(), _zuletzt_gelesen=-1e9,
        wache_laeufe=0, wache_geholt=0, abholen=lambda: 0)
    th = threading.Thread(target=FI.InputManager._wache_schleife,
                          args=(fake,), daemon=True)
    th.start()
    time.sleep(0.3)
    fake._wache_ende.set()
    th.join(1.0)
finally:
    FI.LOG, U.SprungMelder = _log, _melder
sz = [z for z in zeilen if z.startswith("UHR-SPRUNG")]
check("Waechter schreibt genau eine UHR-SPRUNG-Zeile",
      len(sz) == 1 and "-1:00:00" in sz[0], sz)

# ---------------------------------------------------------------------
print("Test 4: Uhr stellen mit und ohne Zeitzone")
# ---------------------------------------------------------------------
aufrufe = []
logs = []
_run, _tlog = TK.subprocess.run, TK.LOG
_tz, _dl, _lto = time.timezone, time.daylight, TK.load_timezone_offset
TK.subprocess.run = lambda args, **kw: aufrufe.append(list(args))
TK.LOG = logs.append
UTC = 1797764651.0          # 2026-12-20 11:04:11 UTC
try:
    TK.load_timezone_offset = lambda: 2.0
    # ohne Zone: wie bisher (Ortszeit = UTC + eigener Versatz)
    time.timezone, time.daylight = 0, 0
    check("ohne Zone: system_zeitzone() None", TK.system_zeitzone() is None)
    check("ohne Zone: Menue zeigt eigenen Versatz",
          TK.zeitzone_text() == "UTC+2", TK.zeitzone_text())
    aufrufe[:] = []
    TK._apply_ntp_result(UTC)
    check("ohne Zone: date -s Ortszeit 13:04:11",
          aufrufe == [["date", "-s", "2026-12-20 13:04:11"]], aufrufe)
    check("ohne Zone: Logzeile wie bisher",
          any("13:04:11 gesetzt (UTC+2)" in z for z in logs), logs[-1:])
    # mit Zone (Berlin, Winter)
    time.timezone, time.daylight = -3600, 1
    z = TK.system_zeitzone()
    check("mit Zone: system_zeitzone() ist eine Zahl", isinstance(z, float), z)
    check("mit Zone: Menue mit Vermerk (MiSTer)",
          TK.zeitzone_text().endswith("(MiSTer)"), TK.zeitzone_text())
    aufrufe[:] = []
    TK._apply_ntp_result(UTC)
    check("mit Zone: date -u -s UTC 11:04:11, kein eigener Versatz",
          aufrufe == [["date", "-u", "-s", "2026-12-20 11:04:11"]], aufrufe)
    check("mit Zone: Logzeile nennt UTC und die Zone",
          "UTC gesetzt (Zeitzone vom MiSTer" in logs[-1], logs[-1])
    check("mit Zone: NTP_SYNC_OK", TK.get_ntp_sync_ok() is True)
    # London: Versatz 0 im Winter, aber Sommerzeit -> Zone
    time.timezone, time.daylight = 0, 1
    check("London (Versatz 0, Sommerzeit) gilt als Zone",
          TK.system_zeitzone() is not None)
finally:
    TK.subprocess.run, TK.LOG = _run, _tlog
    time.timezone, time.daylight = _tz, _dl
    TK.load_timezone_offset = _lto

MENU = quelle("frontend/fe/menu.py")
check("Systemmenue zeigt zeitzone_text()",
      't("sys_timezone", zeitzone_text())' in MENU)
check("Einrichtung zeigt zeitzone_text()",
      "tz_label = zeitzone_text()" in FE
      and "tz_label = format_timezone_offset(load_timezone_offset())" not in FE)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alles gruen.")
