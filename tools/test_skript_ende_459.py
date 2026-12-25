#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Am Ende eines Skripts eine lesbare Tafel; und kein Haenger mehr, wenn
ein Skript aus MiSTers Menue laeuft (Build 459).

NUTZER: "aus dragend raus bleibe ich wieder im schwarzen bildschirm haengen
dann hab ich oben in der linken ecke ganz schwach gesehen bitte taste
druecken dann geht es wieder in dragend".

WAS HIER GEPRUEFT WIRD

  1. Ein echtes Skript ueber den echten Aufruf (bash): solange es laeuft,
     zeichnet Dragend nichts. Danach steht die Tafel da, und erst eine Taste
     beendet das Warten. Der Code des Skripts stimmt.
  2. Auf den Schirm geht nur die Tafel, die Ausgabe des Skripts bleibt.
  3. Sie passt auf jede Aufloesung, in beiden Sprachen, und jeder
     Buchstabe liegt darin.
  4. Wischt die Konsole sie weg, kommt sie wieder.
  5. Danach wird Dragends Seite voll neu gezeichnet - kein Rest.
  6. Das Pad wird dafuer nicht gegriffen (anders als bei Anleitungen).
  7. open_osd(): tty1 ist im Textmodus, solange MiSTers Menue offen ist,
     und danach wieder im Grafikmodus - in dieser Reihenfolge.

Ausfuehren:
    python3 tools/test_skript_ende_459.py
"""
import os
import subprocess
import sys
import tempfile
import threading
import time as ZEIT

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="skript459_")
fm.Frontend.SKRIPT_FERTIG = os.path.join(TMP, "fertig")
fm.Frontend.SKRIPT_TAFEL_TAKT = 0.02
echte_uhr = ZEIT.perf_counter


def mit_echter_uhr(f):
    alt = fm.time.monotonic
    fm.time.monotonic = echte_uhr
    try:
        return f()
    finally:
        fm.time.monotonic = alt


def aufruf(fe, pfad):
    """Was run_script() an _auf_konsole() uebergibt."""
    raus = {}
    fe._rueckkehr_wache_stoppen = lambda: None
    fe._auf_konsole = lambda w, r, name="", **k: raus.update(
        k, wrapped=w, raw=r)
    fe.run_script(pfad)
    del fe._auf_konsole
    return raus


def skript(text):
    pfad = os.path.join(TMP, "s.sh")
    with open(pfad, "w") as f:
        f.write(text)
    return pfad


H.set_screen(1920, 1080)
FE = H.make_frontend(page=0)
FE.draw()

print("Test 1: das echte Skript, der echte Aufruf")
KONSOLE = b"\x2a\x55\x7f\x00"


def ein_lauf(text, code):
    """-> (gemalt waehrend es lief, danach, Rueckgabe, Ausgabe)"""
    ruf = aufruf(FE, skript(text))
    check("die Meldung vom letzten Mal ist weg",
          not os.path.exists(FE.SKRIPT_FERTIG))
    FE.fb.mm[:] = KONSOLE * (len(FE.fb.mm) // 4)
    gemalt = []
    echt = FE._skript_tafel
    FE._skript_tafel = lambda c: (gemalt.append((echte_uhr(), c)),
                                  echt(c))[1]
    p = subprocess.Popen(ruf["wrapped"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    t0 = echte_uhr()
    raus = []

    def taste():
        ZEIT.sleep(1.1)
        raus.append(bytes(FE.fb.mm))
        FE.fb.mm[:] = KONSOLE * (len(FE.fb.mm) // 4)     # Konsole neu
        ZEIT.sleep(0.3)
        raus.append(bytes(FE.fb.mm))
        raus.append(p.poll())
        p.stdin.write(b"x")
        p.stdin.flush()
    th = threading.Thread(target=taste)
    th.start()
    rc = mit_echter_uhr(lambda: FE._warten_auf(p, 0, "probe", ruf["wache"]))
    th.join()
    del FE._skript_tafel
    aus = p.stdout.read()
    check("waehrend es laeuft, kein Bild von Dragend",
          gemalt and gemalt[0][0] - t0 >= 0.5,
          gemalt and "%.2f s" % (gemalt[0][0] - t0))
    check("der Code stimmt (%s)" % code,
          gemalt and set(c for _t, c in gemalt) == {code})
    check("gewartet wird auf die Taste", raus[2] is None and rc == 0,
          (raus[2], rc))
    check("der Text des Skripts kommt an, danach der Hinweis",
          b"Hallo" in aus and aus.index(b"Hallo") < aus.index(b"Script be"))
    check("davor die Farbe zurueckgesetzt",
          b"\x1b[0;1m" in aus[aus.index(b"Hallo"):aus.index(b"Script be")])
    return ruf, raus


ruf, bilder = ein_lauf('echo Hallo; printf "\\033[2;30m"; sleep 0.5', "0")
check("das Pad bleibt frei: kein Puls, nur die Wache",
      ruf.get("puls") is None and callable(ruf.get("wache")))

print()
print("Test 2: nur die Tafel geht auf den Schirm")


def rahmen(mm, fb):
    """Rechteck dessen, was nicht mehr Konsole ist."""
    S, leer = fb.stride, KONSOLE * fb.width
    ys = [y for y in range(fb.height)
          if mm[y * S:y * S + fb.width * 4] != leer]
    if not ys:
        return None
    x0, x1 = fb.width, 0
    for y in ys:
        z = mm[y * S:y * S + fb.width * 4]
        px = [i for i in range(fb.width) if z[i * 4:i * 4 + 4] != KONSOLE]
        x0, x1 = min(x0, px[0]), max(x1, px[-1] + 1)
    return x0, ys[0], x1 - x0, ys[-1] + 1 - ys[0]


r1 = rahmen(bilder[0], FE.fb)
check("unten in der Mitte, hoechstens ein Achtel der Hoehe",
      r1 and r1[1] > 1080 * 0.75 and r1[3] < 1080 / 8
      and abs(r1[0] + r1[2] / 2 - 960) <= 2, r1)
check("Test 4: weggewischt kommt sie wieder", rahmen(bilder[1], FE.fb) == r1)

print()
print("Test 5: danach baut Dragend seine Seite voll auf")
ZEIT.sleep(0)
FE._last_input_time = fm.time.monotonic() - 100
FE.draw()
a = bytes(FE.fb.mm)
FE.fb.full_redraw_gen += 1
FE._force_full_redraw = True
FE.draw()
check("kein Rest der Tafel", a == bytes(FE.fb.mm))
S = FE.fb.stride
mitte = (r1[1] + r1[3] // 2) * S + (r1[0] + 4) * 4
check("und auch nicht auf dem Schirm",
      a[mitte:mitte + 4] != bilder[0][mitte:mitte + 4])

print()
print("Test 1b: ein Skript mit Fehler")
ein_lauf('echo Hallo; sleep 0.5; exit 3', "3")

print()
print("Test 3: jede Aufloesung, beide Sprachen")
schlecht = []
lang = TR.CURRENT_LANG
for sprache in ("de", "en"):
    TR.CURRENT_LANG = sprache
    for w, h in ((1920, 1080), (1280, 720), (640, 480), (320, 240),
                 (320, 224), (1080, 1920)):
        H.set_screen(w, h)
        f = H.make_frontend(page=0)
        for code in ("0", "127"):
            f.fb.mm[:] = KONSOLE * (len(f.fb.mm) // 4)
            texte = []
            echt_text = f.fb.text
            f.fb.text = lambda x, y, s, sk, *a, **k: (
                texte.append((x, y, len(s) * 8 * sk, 8 * sk, s)),
                echt_text(x, y, s, sk, *a, **k))[1]
            f._skript_tafel(code)
            del f.fb.text
            r = rahmen(bytes(f.fb.mm), f.fb)
            if r is None or r[0] < 0 or r[0] + r[2] > w or r[1] + r[3] > h:
                schlecht.append((sprache, w, h, code, r))
                continue
            for x, y, b, hh, s in texte:
                if x < r[0] or y < r[1] or x + b > r[0] + r[2] \
                        or y + hh > r[1] + r[3] or "~" in s:
                    schlecht.append((sprache, w, h, code, s))
            ganz = " ".join(e[4] for e in texte)
            if ("127" in ganz) != (code == "127"):
                schlecht.append((sprache, w, h, code, ganz))
TR.CURRENT_LANG = lang
check("alles im Bild, nichts abgeschnitten", not schlecht, schlecht[:3])

print()
print("Test 6: _auf_konsole() greift das Pad fuer die Wache nicht")
koerper = H.nur_code(H.koerper(open(
    os.path.join(_HIER, "..", "frontend", "frontend.py"),
    encoding="utf-8").read(), "_auf_konsole"))
check("die Wache kommt erst nach dem Griff dazu",
      koerper.index("pad_an = True") < koerper.index("puls = wache")
      < koerper.index("self._warten_auf("))

print()
print("Test 7: open_osd() und die Textkonsole")
H.set_screen(1920, 1080)
for war in (True, False):
    f = H.make_frontend(page=0)
    ablauf = []
    f._anzeige_messen = lambda: 100.0
    f.inp.inject = lambda *a, **k: ablauf.append("F12")
    f.inp.flush = lambda: None
    f.inp.grab = lambda on, ausser=None: None
    f.music.pause_for_core = f.music.resume_after_core = lambda: None
    f.back_to_frontend = lambda *a, **k: ablauf.append("zurueck")
    f.draw = lambda *a, **k: None
    f._rueckkehr_wache_stoppen = lambda: None
    f._skript_laeuft = lambda sofort=False: False
    folge = [None, "back"]
    f.inp.read_action = lambda timeout=None, **k: (
        ablauf.append("menue"), folge.pop(0))[1]
    alt_kd = fm.Frontend._kdsetmode
    fm.Frontend._kdsetmode = classmethod(
        lambda cls, m: ablauf.append("text" if m == cls.KD_TEXT
                                     else "grafik"))
    fm.Frontend._tty1_grafik = war
    _sl = fm.time.sleep
    fm.time.sleep = lambda d: None
    try:
        f.open_osd()
    finally:
        fm.time.sleep = _sl
        fm.Frontend._kdsetmode = alt_kd
    erwartet = ["F12", "text", "menue", "menue", "grafik", "zurueck"] \
        if war else ["F12", "menue", "menue", "zurueck"]
    check("Grafikmodus vorher %s" % ("an" if war else "aus"),
          ablauf == erwartet, ablauf)
    check("  danach wieder wie vorher", fm.Frontend._tty1_grafik is war)
fm.Frontend._tty1_grafik = False

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLE TESTS ERFOLGREICH")
