#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schneller beim ersten Menuebild, und kein Start beim Herunterfahren
(Build 460).

  1. Der Aufbau sieht nicht mehr je Kategoriebild nach, ob es auf der Karte
     liegt (2,7 s im Protokoll des Nutzers). Der Logo-Lader bekommt alle,
     die im Speicher fehlen, und was es gibt, ist danach da.
  2. Braucht der Zeichenweg genau das Bild, das der Logo-Lader gerade
     liest, wartet er darauf, statt es ein zweites Mal zu lesen.
  3. frontend_boot.sh startet beim Einschalten und von Hand, aber nicht,
     wenn user-startup.sh mit "stop" gerufen wird.

Ausfuehren:
    python3 tools/test_start_460.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time as ZEIT

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.art as A                                       # noqa: E402

fm = H.fm
REPO = os.path.join(_HIER, "..")
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="start460_")
try:
    print("Test 1: der Aufbau fragt die Karte nicht")
    H.set_screen(1920, 1080)
    fm.SYSART_BASE = os.path.join(REPO, "frontend", "sysart")
    fm.SYSART_FOTO_BASE = os.path.join(REPO, "frontend", "sysart_foto")
    kats = [(n, {"folders": {}, "items": [("A", "game", (
        "/x/A.sfc", ".sfc", n, "_Console/" + n, (2, "f", 1)))]}, n)
        for n in ("SNES", "NES", "Genesis", "PSX")]
    _scan, fm.scan_games = fm.scan_games, lambda **k: list(kats)
    gefragt, bekommen = [], []
    _has = A.thumb_cache_has
    haupt = threading.get_ident()

    def has(*a):
        if threading.get_ident() == haupt:
            gefragt.append(a)
        return _has(*a)
    A.thumb_cache_has = has
    _ueb = fm.MiniaturLader.uebergeben

    def uebergeben(self, auftraege, *a, **k):
        if self.name == "logo-lader":
            bekommen.append(list(auftraege))
        return _ueb(self, auftraege, *a, **k)
    fm.MiniaturLader.uebergeben = uebergeben
    _lies = fm.thumb_cache_lesen
    fehlend = []

    def lesen(pfad, b, h):
        # das letzte gibt es "nicht auf der Karte"
        if fehlend and (pfad, b, h) == fehlend[0]:
            return None
        return (1, 1, b"\0\0\0\0")
    fm.thumb_cache_lesen = lesen
    try:
        fe = H.make_frontend(page=0)
    finally:
        fm.thumb_cache_lesen = _lies
        fm.MiniaturLader.uebergeben = _ueb
        A.thumb_cache_has = _has
        fm.scan_games = _scan
    alle = fe.kategorie_logo_alle()
    check("Ausgangslage: es gibt Logos", len(alle) >= 4, len(alle))
    check("keine Frage je Logo an die Karte",
          not [a for a in gefragt if a in alle], len(gefragt))
    check("der Logo-Lader hat alle bekommen, die im Speicher fehlten",
          len(bekommen) == 1 and bekommen[0]
          and set(bekommen[0]) <= set(alle)
          and len(bekommen[0]) >= len(alle) - 2, len(bekommen))
    ende = ZEIT.time() + 5
    while ZEIT.time() < ende and not all(
            A.ART.im_ram(*a) for a in bekommen[0]):
        fe._lader_einsammeln()
        ZEIT.sleep(0.01)
    check("und sie kommen im Speicher an",
          all(A.ART.im_ram(*a) for a in bekommen[0]))

    print()
    print("Test 1b: ein fehlendes Bild stoert die anderen nicht")
    lader = fm.MiniaturLader(lesen, name="logo-lader")
    fehlend[:] = [alle[1]]
    lader.start()
    lader.uebergeben(alle)
    ende = ZEIT.time() + 5
    da = []
    while ZEIT.time() < ende and len(da) < len(alle) - 1:
        da += [x[:3] for x in lader.abholen()]
        ZEIT.sleep(0.01)
    lader.beenden()
    check("alle ausser diesem", da == [a for a in alle if a != alle[1]],
          (len(da), len(alle)))

    print()
    print("Test 2: warten statt doppelt lesen")
    ziel = ("/x/logo.art", 77, 55)
    weiter = threading.Event()
    gelesen = []

    def langsam(*a):
        gelesen.append(a)
        weiter.wait(5)
        return (1, 1, b"\0\0\0\0")
    for welcher in ("lader", "logo_lader"):
        gelesen[:] = []
        weiter.clear()
        A.ART.scaled.pop((ziel[0], "box", ziel[1], ziel[2]), None)
        alt = getattr(fe, welcher)
        neu = fm.MiniaturLader(langsam, name=welcher)
        setattr(fe, welcher, neu)
        neu.start()
        neu.uebergeben([ziel])
        while neu.in_arbeit != ziel:
            ZEIT.sleep(0.001)
        threading.Timer(0.03, weiter.set).start()
        t0 = ZEIT.perf_counter()
        r = fe._lader_fragen(*ziel)
        d = ZEIT.perf_counter() - t0
        check("%s: wartet kurz und hat es dann" % welcher,
              r is True and d >= 0.02 and len(gelesen) == 1,
              "%.0f ms" % (d * 1000))
        neu.beenden()
        setattr(fe, welcher, alt)
    t0 = ZEIT.perf_counter()
    check("liest es keiner, wird nicht gewartet",
          fe._lader_fragen("/x/anderes.art", 1, 1) is False
          and ZEIT.perf_counter() - t0 < 0.05)

    print()
    print("Test 3: frontend_boot.sh")
    boot = open(os.path.join(REPO, "frontend", "frontend_boot.sh"),
                encoding="utf-8").read()
    o = os.path.join(TMP, "boot")
    os.makedirs(os.path.join(o, "fe"))
    for alt, neu in (("/media/fat/frontend", os.path.join(o, "fe")),
                     ("/tmp/CORENAME", os.path.join(o, "CORENAME")),
                     ("/tmp/dragend_menu_bereit", os.path.join(o, "menu")),
                     ("/tmp/dragend_skript_start", os.path.join(o, "sk")),
                     ("/tmp/frontend.log", os.path.join(o, "log")),
                     ("/dev/tty1", "/dev/null"),
                     ("sleep 0.5\n", "sleep 0\n"),
                     ("exec /usr/bin/python3 ", "echo START= ")):
        boot = boot.replace(alt, neu)
    for name, text in (("fe/frontend_boot.sh", boot), ("CORENAME", "MENU"),
                       ("fe/frontend.py", ""),
                       ("user-startup.sh",
                        "#!/bin/sh\n%s/fe/frontend_boot.sh &\nwait\n" % o),
                       ("anderes.sh", "%s/fe/frontend_boot.sh\n" % o)):
        with open(os.path.join(o, name), "w") as f:
            f.write(text)
        os.chmod(os.path.join(o, name), 0o755)
    proc = os.path.join(TMP, "proc")
    os.makedirs(os.path.join(proc, "77"))

    def lief(*cmd, rck=None, echt=True):
        log = os.path.join(o, "log")
        if os.path.exists(log):
            os.remove(log)
        with open(os.path.join(proc, "77", "cmdline"), "wb") as f:
            f.write(rck or b"/bin/sh\0/etc/init.d/rcS\0")
        env = dict(os.environ)
        if not echt:
            env["DRAGEND_PROC"] = proc
        subprocess.run(list(cmd), timeout=60, env=env)
        return os.path.exists(log) and "START=" in open(log).read()
    us = os.path.join(o, "user-startup.sh")
    check("Einschalten: startet", lief("sh", us, "start"))
    check("ohne Angabe: startet", lief("sh", us))
    check("Herunterfahren: startet nicht", not lief("sh", us, "stop"))
    check("Neustart: startet nicht", not lief("sh", us, "restart"))
    check("von Hand: startet", lief("sh", os.path.join(o, "anderes.sh"),
                                    "stop"))
    direkt = os.path.join(o, "fe", "frontend_boot.sh")
    check("Aufrufer schon weg, rcK nur in einem anderen Text: startet",
          lief("bash", direkt, echt=False,
               rck=b"/bin/bash\0-c\0grep /etc/init.d/rcK\0"))
    check("Aufrufer schon weg, rcS laeuft: startet",
          lief("bash", direkt, echt=False))
    check("Aufrufer schon weg, rcK laeuft: startet nicht",
          not lief("bash", direkt, echt=False,
                   rck=b"/bin/sh\0/etc/init.d/rcK\0"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLE TESTS ERFOLGREICH")
