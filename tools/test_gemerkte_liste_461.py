#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Beim Start erst die gemerkte Spieleliste zeigen, dann pruefen
(Build 461).

Mit echten Ordnern und der echten Cache-Datei. Der Fingerabdruck wird an
einer Schranke angehalten, so ist "er laeuft noch" kein Zufall.

  1. Die Liste ist da, waehrend der Fingerabdruck noch laeuft, und sie ist
     dieselbe wie ohne diesen Weg. Der Hauptfaden bildet keinen eigenen.
  2. Stimmt sie: nichts weiter. Stimmt sie nicht: das wird gemerkt, und das
     naechste Einlesen bringt die richtige.
  3. Nicht vorab gezeigt wird sie, wenn ein Laufwerk fehlt, nach einem
     Update des Einlesens, nach einem umgelegten Schalter und bei "neu
     einlesen".
  4. Wer waehrenddessen einliest oder loescht, wartet auf die Pruefung.
  5. Frontend: der ROM-Waechter wird erst danach angemeldet, nachgelesen
     wird auf der Hauptseite und in Ruhe.

Ausfuehren:
    python3 tools/test_gemerkte_liste_461.py
"""
import os
import shutil
import sys
import tempfile
import threading
import time as ZEIT

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402
import fe.paths                                          # noqa: E402
import fe.scan as S                                      # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="liste461_")
USB = os.path.join(TMP, "media", "usb0", "games")
if "/media/usb" not in USB:
    raise SystemExit("Testordner")
FAT = os.path.join(TMP, "fat", "games")
S.GAMES_CACHE = os.path.join(TMP, "cache.pkl")
fe.paths.GAMES_BASES = [USB, FAT]
fe.paths._discover_games_bases = lambda: [USB, FAT]

echt_sig = S._games_signature
schranke = threading.Event()
wer = []


def sig():
    wer.append(threading.current_thread().name)
    if threading.current_thread().name == "scan-vorladen":
        if not schranke.wait(20):
            raise SystemExit("Schranke")
    return echt_sig()


def rom(base, system, name):
    os.makedirs(os.path.join(base, system), exist_ok=True)
    open(os.path.join(base, system, name), "w").close()
    # eine eigene Zeit, sonst liegt sie in derselben Sekunde
    rom.zeit += 10
    os.utime(os.path.join(base, system), (rom.zeit, rom.zeit))


rom.zeit = 1000000


def namen(cats):
    return sorted((sk, it[0]) for _d, node, sk in cats
                  for it in node["items"])


def neustart():
    """Der Zustand direkt nach dem Programmstart."""
    S.pruefung_abwarten()
    S.spieleliste_vergessen()
    S._VORLADEN.update(faden=None, ergebnis=None, gemerkt=None)
    S._PRUEFUNG.update(faden=None, sig=None, passt=None)
    S._LETZTER_ABDRUCK[0] = None
    schranke.clear()
    wer[:] = []


def im_faden(f):
    """f() nebenher; -> (Faden, Ergebnisliste)"""
    raus = []
    t = threading.Thread(target=lambda: raus.append(f()), name="aufrufer")
    t.start()
    return t, raus


try:
    rom(USB, "SNES", "Alpha (Europe).sfc")
    rom(USB, "SNES", "Beta (Europe).sfc")
    rom(FAT, "NES", "Gamma (Europe).nes")
    S._games_signature = sig
    schranke.set()
    soll = namen(S.scan_games(force=True))
    check("Ausgangslage: drei Spiele", len(soll) == 3, soll)

    print()
    print("Test 1: die Liste ist da, bevor geprueft ist")
    neustart()
    S.scan_games_vorladen()
    cats = S.scan_games()
    check("dieselbe Liste", namen(cats) == soll)
    check("der Fingerabdruck laeuft noch", S.vorlauf_laeuft()
          and S.vorlauf_geprueft() is None and not S.vorlauf_veraltet())
    check("der Hauptfaden bildet keinen eigenen", wer == ["scan-vorladen"],
          wer)
    check("der Abdruck je System liegt bereit",
          {"NES", "SNES"} <= set(S.letzter_abdruck() or ()))
    check("welche Ordner da waren, ist gemerkt",
          {"usb:SNES", "fat:NES"} <= S.ordner_zuletzt())
    schranke.set()
    S.pruefung_abwarten()
    check("danach: sie stimmt", S.vorlauf_geprueft() is True
          and not S.vorlauf_veraltet() and not S.vorlauf_laeuft())
    check("und liegt im Speicher", namen(S.scan_games()) == soll)

    print()
    print("Test 2: inzwischen hat sich etwas geaendert")
    rom(USB, "SNES", "Delta (Europe).sfc")
    neustart()
    S.scan_games_vorladen()
    check("gezeigt wird die gemerkte", namen(S.scan_games()) == soll)
    schranke.set()
    while S.vorlauf_laeuft():
        ZEIT.sleep(0.001)
    check("die Pruefung merkt es", S.vorlauf_geprueft() is False
          and S.vorlauf_veraltet())
    gelesen = []
    _disk = S._scan_games_disk
    S._scan_games_disk = lambda *a, **k: (gelesen.append((a, k)),
                                          _disk(*a, **k))[1]
    neu = namen(S.scan_games())
    S._scan_games_disk = _disk
    check("das naechste Einlesen bringt die richtige",
          len(neu) == 4 and set(soll) < set(neu), neu)
    check("danach gilt sie als aktuell", not S.vorlauf_veraltet())
    soll = neu

    print()
    print("Test 3: wann sie NICHT vorab gezeigt wird")

    def wartet(label, vorher=lambda: None, nachher=lambda: None, **k):
        neustart()
        vorher()
        S.scan_games_vorladen()
        t, raus = im_faden(lambda: S.scan_games(**k))
        t.join(0.3)
        check(label, t.is_alive() and raus == [])
        if k:
            check("  und nur einer bildet den Fingerabdruck",
                  wer == ["scan-vorladen"], wer)
        schranke.set()
        t.join(20)
        nachher()
        return raus[0] if raus else None
    usb_gewartet = []
    _usb = S._wait_for_usb_stable

    def weg():
        os.rename(os.path.join(TMP, "media"), os.path.join(TMP, "weg"))
        S._wait_for_usb_stable = lambda *a, **k: (
            usb_gewartet.append(1),
            os.path.isdir(os.path.join(TMP, "weg")) and os.rename(
                os.path.join(TMP, "weg"), os.path.join(TMP, "media")),
            True)[2]
    r = wartet("die USB-Platte fehlt noch", weg)
    S._wait_for_usb_stable = _usb
    check("  dann wird wie bisher auf sie gewartet",
          len(usb_gewartet) == 1 and namen(r) == soll, len(usb_gewartet))
    _v = S.SCAN_LOGIC_VERSION
    r = wartet("nach einem Update des Einlesens",
               lambda: setattr(S, "SCAN_LOGIC_VERSION", _v + 1))
    check("  und es wird neu gelesen", namen(r) == soll)
    S.SCAN_LOGIC_VERSION = _v
    schranke.set()
    S.scan_games(force=True)
    _f = S.rom_filter_enabled
    wartet("nach einem umgelegten Schalter",
           lambda: setattr(S, "rom_filter_enabled", lambda: not _f()),
           lambda: setattr(S, "rom_filter_enabled", _f))
    schranke.set()
    S.scan_games(force=True)
    r = wartet("bei \"neu einlesen\"", force=True)
    check("  auch dann stimmt sie", namen(r) == soll)
    os.remove(S.GAMES_CACHE)
    r = wartet("ohne Cache-Datei")
    check("  dann wird alles gelesen", namen(r) == soll)

    print()
    print("Test 3b: eine Liste mit Netzlaufwerk")
    _netz = S._netz_mountpunkte
    S._netz_mountpunkte = lambda: [os.path.join(TMP, "fat")]
    schranke.set()
    S.scan_games(force=True)
    neustart()
    S._LETZTE_SIGNATUR_MIT_NAS = False
    S.scan_games_vorladen()
    r = S.scan_games()
    check("ist es da: sofort", S.vorlauf_laeuft() and namen(r) == soll)
    check("  und das Frontend weiss, dass es dabei ist",
          S.letzter_scan_hatte_nas())
    schranke.set()
    S.pruefung_abwarten()
    S._netz_mountpunkte = lambda: []
    _nas = S._wait_for_nas_mount
    S._wait_for_nas_mount = lambda *a, **k: setattr(
        S, "_netz_mountpunkte", lambda: [os.path.join(TMP, "fat")])
    r = wartet("fehlt es noch: warten wie bisher")
    check("  danach stimmt sie", namen(r) == soll)
    S._wait_for_nas_mount, S._netz_mountpunkte = _nas, _netz
    schranke.set()
    S.scan_games(force=True)

    print()
    print("Test 4: wer waehrenddessen einliest oder loescht, wartet")
    for label, f in (("scan_games()", S.scan_games),
                     ("weg_vorbereiten()", lambda: S.weg_vorbereiten(
                         [os.path.join(USB, "SNES", "Beta (Europe).sfc")]))):
        neustart()
        S.scan_games_vorladen()
        S.scan_games()
        t, raus = im_faden(f)
        t.join(0.3)
        check(label + " wartet", t.is_alive())
        schranke.set()
        t.join(20)
        check("  und kommt danach durch", raus and raus[0] is not None)

    print()
    print("Test 5: die Pruefung scheitert")
    neustart()
    _s = S._games_signature

    def kaputt():
        schranke.wait(20)
        raise OSError("Platte weg")
    S._games_signature = kaputt
    S.scan_games_vorladen()
    check("die Liste steht trotzdem", namen(S.scan_games()) == soll)
    schranke.set()
    S.pruefung_abwarten()
    check("kein Haenger, keine falsche Meldung",
          S.vorlauf_geprueft() is None and not S.vorlauf_veraltet())
    S._games_signature = _s

    print()
    print("Test 6: das Frontend")
    H.set_screen(1920, 1080)
    _sg = fm.scan_games
    angemeldet, gebaut = [], []
    _mel = fm.Frontend._rom_melder_starten
    fm.Frontend._rom_melder_starten = lambda self: angemeldet.append(
        S.vorlauf_laeuft())
    neustart()
    S.scan_games_vorladen()
    f = H.make_frontend(page=0)
    check("beim Start nicht angemeldet, solange geprueft wird",
          angemeldet == [] and f._vorlauf_offen is True, angemeldet)
    f._nav_active = lambda: False
    f._maybe_rescan_for_late_mount()
    check("laeuft die Pruefung, passiert nichts", angemeldet == []
          and f._vorlauf_offen)
    schranke.set()
    S.pruefung_abwarten()
    f._nav_active = lambda: True
    f._maybe_rescan_for_late_mount()
    check("wird geblaettert, auch nicht", angemeldet == [])
    f._nav_active = lambda: False
    bau = f._rebuild_categories_preserving_selection
    f._rebuild_categories_preserving_selection = lambda *a, **k: (
        gebaut.append(1), bau(*a, **k))[1]
    f._maybe_rescan_for_late_mount()
    f._maybe_rescan_for_late_mount()
    check("danach: einmal anmelden, nichts nachlesen",
          angemeldet == [False] and gebaut == [] and not f._vorlauf_offen)

    rom(FAT, "NES", "Epsilon (Europe).nes")
    del angemeldet[:]
    neustart()
    S.scan_games_vorladen()
    f = H.make_frontend(page=0)
    f._nav_active = lambda: False
    bau2 = f._rebuild_categories_preserving_selection
    f._rebuild_categories_preserving_selection = lambda *a, **k: (
        gebaut.append(1), bau2(*a, **k))[1]
    schranke.set()
    while S.vorlauf_laeuft():
        ZEIT.sleep(0.001)
    f.page = 1
    f._maybe_rescan_for_late_mount()
    check("geaendert, aber mitten in einer Liste: warten", gebaut == []
          and f._vorlauf_offen)
    f.page = 0
    f._maybe_rescan_for_late_mount()
    nes = [n for n in f.cats if n[2] == "NES"][0]
    check("auf der Hauptseite: nachgelesen",
          gebaut == [1] and len(nes[1]["items"]) == 2
          and not f._vorlauf_offen, gebaut)
    check("  und der Waechter ist angemeldet", angemeldet == [False],
          angemeldet)
    f._maybe_rescan_for_late_mount()
    check("  nur einmal", gebaut == [1])

    del angemeldet[:]
    neustart()
    schranke.set()
    S.scan_games_vorladen()
    S._VORLADEN["faden"].join()
    f = H.make_frontend(page=0)
    check("war die Pruefung schon fertig: gleich angemeldet",
          angemeldet == [False] and not f._vorlauf_offen, angemeldet)
    fm.Frontend._rom_melder_starten = _mel
finally:
    schranke.set()
    S._games_signature = echt_sig
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLE TESTS ERFOLGREICH")
