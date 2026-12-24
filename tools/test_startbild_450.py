#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 450: vom Einschalten bis Dragend.

BEFUND (Bench 34): Menue bereit -> Python 979 ms, OSD weg nach 2,1 s, erstes
eigenes Bild nach 9,0 s. Dazwischen schwarz, danach noch das Intro.

  1  fe/startbild.py: schreiben, lesen, was nicht passt
  2  der Maler: Bildspeicher und Geometrie wie auf dem Geraet
  3  das fruehe F9: nicht vor der Ruhezeit, Logo davor und danach
  4  der Konstruktor uebernimmt es - Bildpunkt fuer Bildpunkt wie das Intro
  5  kein Intro mehr, und das Menue danach ohne Reste
  6  vorbereiten fuers naechste Einschalten
  7  der Startweg im Einzelnen
  8  frontend_boot.sh: vorauslesen, keine Pause vor dem Laden
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import dragend_frontend as DF                                   # noqa: E402
import fe.startbild as SB                                       # noqa: E402
import fe.startweg as SW                                        # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


TMP = tempfile.mkdtemp()
SB.DATEI = os.path.join(TMP, "startbild.bin")
SB.WAHL_DATEI = os.path.join(TMP, "wahl")
SB.WAHL_AUS = os.path.join(TMP, "aus")
LOGO = os.path.join(REPO, "frontend", "boot_logo", "dragend_logo.art")
CIRDAN = os.path.join(REPO, "frontend", "boot_logo", "cirdan_logo.art")
try:
    print("Test 1: die Datei")
    pix = bytes(range(256)) * 6                       # 16 x 24
    SB.speichern((100, 80), 10, 20, 16, 24, pix, ["x"])
    k, p = SB.laden((100, 80))
    check("hin und zurueck", p == pix and (k["x"], k["y"], k["w"], k["h"])
          == (10, 20, 16, 24) and k["fuer"] == ["x"])
    check("keine .tmp bleibt liegen", os.listdir(TMP) == ["startbild.bin"])
    check("anderer Schirm: nein", SB.laden((80, 100)) is None)
    with open(SB.WAHL_DATEI, "w") as f:
        f.write("cirdan\n")
    check("andere Logo-Wahl: nein", SB.laden((100, 80)) is None)
    os.remove(SB.WAHL_DATEI)
    open(SB.WAHL_AUS, "w").close()
    check("altes 'neutral' gesetzt: nein", SB.laden((100, 80)) is None)
    os.remove(SB.WAHL_AUS)
    gut = open(SB.DATEI, "rb").read()
    zeile = gut[len(SB.KENN):gut.index(b"\n", len(SB.KENN))]
    daten = gut[len(SB.KENN) + len(zeile) + 1:]
    for was, roh in (
            ("leer", b""), ("fremd", b"PNG" + gut), ("abgeschnitten",
                                                      gut[:-40]),
            ("Kopf kaputt", SB.KENN + b"{kaputt\n" + daten),
            ("Kopf ohne Angaben", SB.KENN + b"{}\n" + daten),
            ("Kopf ist eine Liste", SB.KENN + b"[1]\n" + daten),
            ("ragt hinaus", gut.replace(b'"x": 10', b'"x": 90')),
            ("negativ", gut.replace(b'"y": 20', b'"y": -2')),
            ("zu viele Daten", SB.KENN + zeile + b"\n"
             + zlib.compress(b"\0" * 9000000)),
            ("zu wenige Daten", SB.KENN + zeile + b"\n"
             + zlib.compress(pix[:-4]))):
        with open(SB.DATEI, "wb") as f:
            f.write(roh)
        check("%s: kein Bild, kein Absturz" % was,
              SB.laden((100, 80)) is None)
    try:
        SB.speichern((100, 80), 0, 0, 16, 25, pix, [])
        check("zu kurze Bildpunkte werden nicht gespeichert", False)
    except ValueError:
        check("zu kurze Bildpunkte werden nicht gespeichert", True)
    check("entfernen", SB.entfernen() and not SB.entfernen()
          and SB.kopf_lesen() is None)

    print("Test 2: der Maler")
    sysfs = os.path.join(TMP, "sys")
    os.makedirs(sysfs)
    fbd = os.path.join(TMP, "fb0")

    def schirm(w=100, h=80, bpp=32, stride=416):
        for n, v in (("virtual_size", "%d,%d" % (w, h)),
                     ("bits_per_pixel", bpp), ("stride", stride)):
            with open(os.path.join(sysfs, n), "w") as f:
                f.write("%s\n" % v)
        with open(fbd, "wb") as f:
            f.write(b"\x55" * (stride * h))
    schirm()
    SB.speichern((100, 80), 10, 20, 16, 24, pix, ["x"])
    m = SB.Maler(sysfs=sysfs, geraet=fbd)
    check("malt", m(schwarz=True) and m.gemalt == 1)
    soll = bytearray(416 * 80)
    for r in range(24):
        soll[(20 + r) * 416 + 40:(20 + r) * 416 + 104] = pix[r * 64:r * 64
                                                             + 64]
    check("Logo an seiner Stelle, sonst schwarz (Zeilen mit Rand)",
          open(fbd, "rb").read() == bytes(soll))
    with open(fbd, "r+b") as f:
        f.write(b"\x77" * 100)
    os.remove(SB.DATEI)
    check("beim zweiten Mal ohne Karte und ohne Wischen", m()
          and open(fbd, "rb").read()[:100] == b"\x77" * 100)
    SB.speichern((100, 80), 10, 20, 16, 24, pix, ["x"])
    for was, kw in (("16 Bit", {"bpp": 16}), ("anderer Schirm", {"w": 90}),
                    ("unsinnige Zeile", {"stride": 300})):
        schirm(**kw)
        vor = open(fbd, "rb").read()
        check("%s: nichts gemalt" % was, not SB.Maler(
            sysfs=sysfs, geraet=fbd)(True) and open(fbd, "rb").read() == vor)
    schirm()
    check("kein Bildspeicher: kein Absturz", not SB.Maler(
        sysfs=sysfs, geraet=os.path.join(TMP, "nix"))())
    check("kein sysfs: kein Absturz", not SB.Maler(
        sysfs=os.path.join(TMP, "nix"), geraet=fbd)())

    print("Test 3: das fruehe F9")
    md = os.path.join(TMP, "menu")
    check("ohne Menue-Moment: eine halbe Sekunde",
          DF.ruhe_rest(md, 50.0) == 0.5)
    for inhalt, jetzt, erw in (("49.9 1", 50.0, 0.9), ("40.0", 50.0, 0.0),
                               ("60.0", 50.0, DF.MENU_RUHE), ("x", 50., .5),
                               ("", 50.0, 0.5)):
        with open(md, "w") as f:
            f.write(inhalt)
        check("Menue-Moment %r, jetzt %s -> %s" % (inhalt, jetzt, erw),
              abs(DF.ruhe_rest(md, jetzt) - erw) < 1e-6,
              DF.ruhe_rest(md, jetzt))
    proc = os.path.join(TMP, "proc")
    os.makedirs(os.path.join(proc, "7", "fd"))
    os.symlink("/dev/input/event5", os.path.join(proc, "7", "fd", "3"))

    def lauf(ruhe=0.0, bild=None, last=2.0, sitzt_ab=1):
        welt = {"t": 100.0, "cpu": 0.0, "f9": 0}
        spur = []

        def stat():
            with open(os.path.join(proc, "7", "stat"), "w") as f:
                f.write("7 (MiSTer) S 1 1 1 1 1 1 1 1 1 1 %d 0 0 0\n"
                        % int(welt["cpu"] * os.sysconf("SC_CLK_TCK")))

        def schlaf(d):
            la = last if welt["f9"] >= sitzt_ab else 100.0
            welt["cpu"] += la / 100.0 * d
            welt["t"] += d
            stat()

        def druck(_z):
            welt["f9"] += 1
            spur.append(("F9", round(welt["t"] - 100.0, 2)))

        def malen(schwarz=False):
            spur.append(("bild", schwarz))
            return bild
        stat()
        ff = DF.FruehF9("7", "/dev/input/event5", proc=proc, schreiben=druck,
                        uhr=lambda: welt["t"], schlaf=schlaf, ruhe=ruhe,
                        bild=malen if bild is not None else None)
        ff.lauf()
        return ff, spur
    ff, spur = lauf(ruhe=0.7, bild=True)
    check("Logo, dann F9, dann noch einmal Logo (ohne zu wischen)",
          [s[0] for s in spur] == ["bild", "F9", "bild"]
          and spur[0][1] is True and spur[2][1] is False, spur)
    check("F9 nicht vor der Ruhezeit, aber gleich danach",
          0.7 <= spur[1][1] <= 0.9, spur)
    check("merkt sich, seit wann es zu sehen ist", ff.sitzt and ff.bild_seit
          and ff.bild_seit[0] > 100.7 and ff.bild_seit[1])
    ff, spur = lauf()
    check("ohne Ruhezeit und ohne Logo wie bisher", spur == [("F9", 0.1)]
          and ff.sitzt and ff.bild_seit is None, spur)
    ff, spur = lauf(bild=False)
    check("kein passendes Logo: einmal versucht, sonst wie bisher",
          spur == [("bild", True), ("F9", 0.1)] and ff.bild_seit is None,
          spur)
    ff, spur = lauf(bild=True, sitzt_ab=99)
    check("F9 sitzt nie: es gilt nicht als gezeigt",
          ff.bild_seit is None and spur.count(("bild", False)) == 0)
    _env = os.environ.pop(DF.FRUEH_ENV, None)
    check("von Hand gestartet: kein Maler", DF._bild_maler() is None)
    os.environ[DF.FRUEH_ENV] = "1"
    check("beim Einschalten: der Maler", isinstance(DF._bild_maler(),
                                                     SB.Maler))
    del os.environ[DF.FRUEH_ENV]

    print("Test 4: der Konstruktor uebernimmt das Logo")
    fm.BOOTANIM_PLAYED_MARKER = os.path.join(TMP, "gespielt")
    fm.BOOTANIM_DIR = os.path.join(TMP, "bootanim")
    fm.boot_logo_datei = lambda *a: LOGO
    # wartet auf MiSTers CPU-Last - die Uhr steht hier still
    fm.Frontend._auf_eigenes_bild_warten = lambda self: None

    def marke_weg():
        if os.path.exists(fm.BOOTANIM_PLAYED_MARKER):
            os.remove(fm.BOOTANIM_PLAYED_MARKER)

    def bauen(vorher=True):
        """Ein Frontend, wie es nach dem Einschalten entsteht; dazu das Bild
        am Ende der Konsolenuebernahme."""
        flips = []
        echt = fm.Frontend._startweg_festhalten

        def fest(self):
            flips.append(bytes(self.fb.buf))
            return echt(self)
        fm.Frontend._startweg_festhalten = fest
        try:
            f = H.make_frontend(page=0)
        finally:
            fm.Frontend._startweg_festhalten = echt
        return f, flips[0]

    for b, h in ((1920, 1080), (640, 480), (320, 240)):
        H.set_screen(b, h)
        marke_weg()
        SB.entfernen()
        fe, ohne = bauen()
        check("%dx%d ohne Datei: wie bisher" % (b, h),
              fe._startbild_seit is None and fe._startbild_pruefen(False))
        fe.inp.read_action = lambda timeout=None: None
        fe._draw_dragend_logo_boot(LOGO)
        intro = bytes(fe.fb.buf)
        fe, bild = bauen()
        check("  mit Datei: genau das volle Bild des Intros",
              fe._startbild_seit is not None and bild == intro
              and bild != ohne,
              sum(1 for x, y in zip(bild, intro) if x != y))
    H.set_screen(1920, 1080)
    fe, _b = bauen()
    fe._startbild_pruefen(False)
    for was, an, aus in (
            ("schon gestartet seit dem Einschalten",
             lambda: open(fm.BOOTANIM_PLAYED_MARKER, "w").close(), marke_weg),
            ("--bench", lambda: sys.argv.append("--bench"),
             lambda: sys.argv.pop()),
            ("eigene Bildfolge",
             lambda: (os.makedirs(fm.BOOTANIM_DIR + "_hdmi"),
                      open(os.path.join(fm.BOOTANIM_DIR + "_hdmi",
                                        "frame_0001.art"), "w").close()),
             lambda: shutil.rmtree(fm.BOOTANIM_DIR + "_hdmi"))):
        an()
        fe, _b = bauen()
        check("%s: kein Startbild" % was, fe._startbild_seit is None)
        aus()

    print("Test 5: kein Intro, keine Reste")
    fe, _b = bauen()
    fe.draw()
    mit = bytes(fe.fb.buf)
    H.NOW[0] += 5
    intros = []
    fe._draw_dragend_logo_boot = lambda *a: intros.append(1)
    warten = []
    fe.inp.read_action = lambda timeout=None: warten.append(timeout)
    fe._startbild_seit = H.NOW[0] - 3.0
    fe.play_boot_animation()
    check("stand 3 s: kein Intro, nichts gewartet, Marke gesetzt",
          not intros and not warten
          and os.path.exists(fm.BOOTANIM_PLAYED_MARKER))
    marke_weg()
    fe._startbild_seit = H.NOW[0] - 0.5
    fe.play_boot_animation()
    check("stand 0,5 s: nur der Rest der Mindestzeit", not intros
          and len(warten) == 1 and abs(warten[0] - 0.7) < 1e-6, warten)
    marke_weg()
    fe.play_boot_animation()
    check("ohne Startbild: das Intro wie bisher", intros == [1])
    marke_weg()
    SB.entfernen()
    fe2, _b = bauen()
    fe2.draw()
    check("das Menue danach ist dasselbe wie ohne Startbild",
          mit == bytes(fe2.fb.buf),
          sum(1 for x, y in zip(mit, bytes(fe2.fb.buf)) if x != y))
    fe._startbild_seit = None
    ff.bild_seit = (12.5, 30.0)
    sys._dragend_schnellstart = {"python": 28.0, "frueh_f9": ff}
    fe._frueh_f9_genutzt = True
    check("gezeigt seit dem Schnellstart", fe._startbild_vom_schnellstart()
          == (12.5, 30.0))
    fe._frueh_f9_genutzt = False
    check("  aber nur, wenn dessen F9 gesessen hat",
          fe._startbild_vom_schnellstart() == (None, None))
    del sys._dragend_schnellstart

    print("Test 6: vorbereiten")
    fe._startbild_pruefen(False)
    zeit = os.stat(SB.DATEI).st_mtime_ns
    check("passt schon: nichts geschrieben",
          fe._startbild_pruefen(False) is None
          and os.stat(SB.DATEI).st_mtime_ns == zeit)
    fm.boot_logo_datei = lambda *a: CIRDAN
    check("anderes Logo: neu", fe._startbild_pruefen(False)
          and SB.kopf_lesen()["fuer"][2] == "cirdan_logo.art")
    with open(SB.WAHL_DATEI, "w") as f:
        f.write("zufall")
    check("andere Wahl, gleiches Logo: neu (sonst gilt es nicht)",
          fe._startbild_pruefen(False) and SB.laden((1920, 1080)))
    H.set_screen(640, 480)
    fe3 = H.make_frontend(page=0)
    check("andere Aufloesung: neu", fe3._startbild_pruefen(False)
          and SB.laden((640, 480)))
    th = fe._startbild_pruefen()
    th.join(20)
    check("im Faden", not th.is_alive() and SB.laden((1920, 1080)))
    fm.boot_logo_datei = lambda *a: None
    fe._startbild_pruefen(False)
    check("neutral: weg damit", not os.path.exists(SB.DATEI))
    _sp = SB.speichern
    SB.speichern = lambda *a: (_ for _ in ()).throw(OSError("voll"))
    fm.boot_logo_datei = lambda *a: LOGO
    check("Karte voll: kein Absturz", fe._startbild_pruefen(False))
    SB.speichern = _sp
    quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
    na = H.koerper(quelle, "next_action", "Frontend")
    i = na.index("self._startbild_pruefen()")
    check("im Leerlauf, einmal je Sitzung",
          "_startbild_geprueft" in na[i - 400:i]
          and "STARTBILD_RUHE" in na[i - 400:i])

    print("Test 7: der Startweg im Einzelnen")
    SW.WEG_DATEI = os.path.join(TMP, "weg.json")
    SW.SKRIPT_DATEI = os.path.join(TMP, "skript")
    with open(SW.SKRIPT_DATEI, "w") as f:
        f.write("8.0\n")
    weg = SW.berechnen(menu=10.0, python=10.5, modul=11.9, f9=14.0,
                       bild=15.0, frueh=11.2, logo=11.5)
    check("das Logo ist das erste eigene Bild",
          abs(weg["gesamt"] - 1.5) < 1e-9 and weg["logo"])
    check("ohne Logo wie bisher", abs(SW.berechnen(
        menu=10.0, python=10.5, modul=11.9, f9=14.0, bild=15.0)["gesamt"]
        - 5.0) < 1e-9)
    check("ohne gespeicherten Start: nichts",
          not SW.ergaenzen([("a", 1.0)], 20.0))
    SW.speichern(weg)
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    sys._dragend_schnellstart = {"python": 10.5}
    alt = fm._T_MODUL_BOOT, fm._T_MODULE_DA
    fm._T_MODUL_BOOT, fm._T_MODULE_DA = 11.9, 13.0
    fe._start_boot = {"Konstruktor": 13.4}
    fe._startposten_fertig = [("Spieleliste eingelesen", 1.6),
                              ("winzig", 0.01), ("klein", 0.02)]
    _j = SW.jetzt
    SW.jetzt = lambda: 16.0
    fe._startweg_neu = False
    check("nicht der erste Start: nichts nachgetragen",
          not fe._startweg_ergaenzen())
    fe._startweg_neu = True
    check("nachgetragen", fe._startweg_ergaenzen())
    g = SW.laden()
    d = dict((n, x) for n, x in g["posten"])
    check("die Teile ergeben zusammen den ganzen Weg",
          abs(sum(d.values()) - (16.0 - 11.9)) < 1e-6
          and abs(d["Module geladen"] - 1.1) < 1e-6
          and abs(d["bis zum Konstruktor"] - 0.4) < 1e-6
          and abs(g["bis_menue"] - 6.0) < 1e-6
          and abs(g["gewartet"] - 2.0) < 1e-6, g)
    check("nur einmal", not SW.ergaenzen([("a", 1.0)], 99.0)
          and SW.laden() == g)
    SW.jetzt = _j
    fm._T_MODUL_BOOT, fm._T_MODULE_DA = alt
    del sys._dragend_schnellstart
    z = "\n".join(SW.bench_zeilen(g))
    check("der Bench nennt sie", "DIESER START IM EINZELNEN" in z
          and "Spieleliste eingelesen" in z and "winzig" not in z
          and z.split("alles andere zusammen")[1].split()[0] == "30"
          and "Dragend bedienbar" in z and "Bootlogo vom Schnellstart" in z,
          z)
    check("eine alte Datei ohne Posten geht weiter",
          "IM EINZELNEN" not in "\n".join(SW.bench_zeilen(weg)))

    print("Test 8: frontend_boot.sh")
    boot = open(os.path.join(REPO, "frontend", "frontend_boot.sh"),
                encoding="utf-8").read()
    o = os.path.join(TMP, "boot")
    os.makedirs(os.path.join(o, "fe", "__pycache__"))
    with open(os.path.join(o, "CORENAME"), "w") as f:
        f.write("MENU")
    skript = (boot.replace("/tmp/", o + "/")
              .replace("/media/fat/frontend", o)
              .replace("/dev/tty1", "/dev/null")
              .replace("sleep 0.5", "echo PAUSE >> %s/spur" % o)
              .replace("    cat __pycache__", "    echo LESEN >> %s/spur; "
                       "cat __pycache__" % o)
              .replace("exec /usr/bin/python3 ", "echo START "))
    pfad = os.path.join(o, "b.sh")
    with open(pfad, "w") as f:
        f.write(skript)

    def bootlauf():
        for n in ("spur", "frontend.log", "dragend_skript_start"):
            if os.path.exists(os.path.join(o, n)):
                os.remove(os.path.join(o, n))
        r = subprocess.run(["bash", pfad], timeout=60, capture_output=True)
        for _ in range(100):
            if os.path.exists(os.path.join(o, "spur")):
                break
            time.sleep(0.05)
        time.sleep(0.1)
        return r, open(os.path.join(o, "spur")).read().split(), \
            open(os.path.join(o, "frontend.log")).read()
    r, spur, log = bootlauf()
    check("ohne Schnellstart: die Pause bleibt", sorted(spur)
          == ["LESEN", "PAUSE"] and log.strip().endswith("frontend.py"),
          (spur, log))
    open(os.path.join(o, "dragend_frontend.py"), "w").close()
    r, spur, log = bootlauf()
    check("mit Schnellstart: vorausgelesen, keine Pause", spur == ["LESEN"]
          and "dragend_frontend.py" in log, (spur, log))
    check("  fehlende Dateien stoeren nicht", r.returncode == 0
          and not r.stderr and not r.stdout, r)
    check("der Beginn des Skripts ist festgehalten",
          SW.menu_bereit_lesen(os.path.join(o, "dragend_skript_start"))
          is not None)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
