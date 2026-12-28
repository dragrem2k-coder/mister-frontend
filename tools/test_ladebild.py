#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ladebildschirme je System (Build 383).

NUTZER: Idee "Ladebildschirm je System", nach zwei Vorschauen (Bild und
Klang): "ok machen".

GEPRUEFT WIRD:
  1. Der Modus: Vorgabe AN; AN -> NUR BILD -> AUS -> AN; Unsinn in der
     Datei gilt als AN; geschrieben ueber .tmp (keine bleibt liegen).
  2. Welches System: C64, Amiga, Kassette (Amstrad), Modul, CD, Game
     Boy, Neo Geo, Arcade (am .mra); DOS und Unbekanntes: keiner. Jede
     Art hat einen Zeichner und einen Klang.
  3. Zeichnen: jede Art, jedes Bild, auf 320x240, 1280x720 und
     1920x1080 ohne Fehler; die Bilder unterscheiden sich (es bewegt
     sich); C64- und Kassetten-Streifen reichen bis an den Schirmrand;
     der CD-Ring hat die Flaeche eines Rings.
  4. Der Ablauf (eigene Uhr): laeuft DAUER lang, hoechstens ein Bild je
     Zeitschritt; ein Knopf in der Ruhezeit zaehlt nicht, danach bricht
     er ab; steht die Uhr, greift die Notbremse.
  5. Die Klaenge: neun Quellen in frontend/sfx_source (16 Bit, mono,
     22050 Hz, so lang wie der Ladebildschirm, nicht stumm, nicht
     uebersteuert); fe/audio.py macht daraus abspielbereite Dateien mit
     der Lautstaerke - ohne vorhandene zu ueberschreiben, ohne .tmp.
     Das Werkzeug tools/ladebild_klaenge.py erzeugt sie bytegleich.
  6. Im Frontend: AUS und unbekannte Systeme zeigen nichts; AN spielt
     den Klang der Art und stoppt ihn am Ende; NUR BILD ohne Klang; ein
     Fehler im Ladebildschirm haelt den Start nicht auf. run_core():
     nach der Musikpause, vor launch_core(), nie in der Vorfuehrung.
  7. Menue: "Ladebildschirm" bei den Effekten direkt nach der
     Weihnachts-Deko, Beschriftung folgt dem Modus, der Schalter dreht
     weiter; Systemtext und Uebersetzungen da.

Ausfuehren:
    python3 tools/test_ladebild.py
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import wave

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
# Seit Build 472 kommen zuerst die Szenen (tools/test_ladeszene_472.py).
# Hier geht es um die alten Ladebilder, die bleiben der Rueckfall.
import fe.ladeszene as LS                                # noqa: E402
LS.ALT_DATEI = os.path.abspath(__file__)
import fe.ladebild as LB                                 # noqa: E402
import fe.audio as AU                                    # noqa: E402
import fe.translations as TR                             # noqa: E402
import fe.system_texte as ST                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="ladebild_")
QUELLE = os.path.join(os.path.dirname(H.FRONTEND_PY), "sfx_source")
ARTEN = sorted(LB.ZEICHNER)

try:
    # -----------------------------------------------------------------
    print("Test 1: der Modus")
    # -----------------------------------------------------------------
    m = os.path.join(TMP, "ladebild")
    ersetzt = []
    _rep = LB.os.replace

    def _merke_replace(a, b):
        ersetzt.append((os.path.basename(a), os.path.basename(b)))
        return _rep(a, b)
    LB.os.replace = _merke_replace
    try:
        folge = [LB.modus(m)] + [LB.weiter(m) for _ in range(3)]
    finally:
        LB.os.replace = _rep
    check("Vorgabe AN, dann NUR BILD, AUS, wieder AN",
          folge == ["an", "bild", "aus", "an"], folge)
    check("geschrieben ueber .tmp und os.replace(), keine bleibt liegen",
          os.listdir(TMP) == ["ladebild"]
          and ersetzt == [("ladebild.tmp", "ladebild")] * 3,
          (os.listdir(TMP), ersetzt))
    open(m, "w").write("quatsch")
    check("Unsinn gilt als AN", LB.modus(m) == "an")
    open(m, "w").write("BILD\n")
    check("Gross/Klein und Zeilenende egal", LB.modus(m) == "bild")
    os.remove(m)

    # -----------------------------------------------------------------
    print()
    print("Test 2: welches System")
    # -----------------------------------------------------------------
    soll = {("C64", None): "c64", ("AMIGA", None): "amiga",
            ("AMSTRAD", None): "band", ("SNES", None): "modul",
            ("Genesis", None): "modul", ("TGFX16", None): "modul",
            ("SMW_HACKS", None): "modul", ("PSX", None): "cd",
            ("Saturn", None): "cd", ("MegaCD", None): "cd",
            ("GAMEBOY", None): "gameboy", ("GBC", None): "gameboy",
            ("NEOGEO", None): "mega",
            (None, "/media/fat/_Arcade/Pac-Man.mra"): "arcade",
            (None, "/media/fat/_Arcade/X.MRA"): "arcade",
            ("AO486", None): None, (None, "/media/fat/menu.rbf"): None,
            ("GIBTSNICHT", None): None}
    ist = {k: LB.art_fuer(*k) for k in soll}
    check("die Zuordnung", ist == soll,
          {k: v for k, v in ist.items() if soll[k] != v})
    alle = [e[1] for e in list(fm.GAME_SYSTEMS)
            + list(fm.OPTIONAL_GAME_SYSTEMS)]
    ohne = [k for k in alle if LB.art_fuer(k) is None]
    check("ohne Ladebildschirm nur DOS und Game & Watch",
          sorted(ohne) == ["AO486", "GAMENWATCH"], ohne)
    check("jede Art hat einen Zeichner und einen Klang",
          set(LB.ZEICHNER) == set(AU.LADE_KLAENGE) - {"dos"}
          == set(LB.ART.values()) | {"modul", "arcade"},
          (sorted(LB.ZEICHNER), sorted(AU.LADE_KLAENGE)))
    check("die Schlitzformen gibt es", set(LB.FORM.values())
          <= {"schmal", "breit", "karte"})

    # -----------------------------------------------------------------
    print()
    print("Test 3: zeichnen")
    # -----------------------------------------------------------------
    fehler = []
    bewegt = {}
    rand = {}
    for w, h in ((320, 240), (1280, 720), (1920, 1080)):
        H.set_screen(w, h)
        fe = H.make_frontend(page=0)
        fb = fe.fb
        L = LB.Leinwand(fb)
        for art in ARTEN:
            for form in (("schmal", "breit", "karte") if art == "modul"
                         else ("schmal",)):
                hashes = set()
                for i in range(LB.BILDER):
                    try:
                        LB.zeichnen(L, art, i, "TurboGrafx16 CD",
                                    (240, 150, 50), form)
                    except Exception as e:               # noqa: BLE001
                        fehler.append((w, art, form, i, repr(e)))
                        break
                    hashes.add(hashlib.md5(bytes(fb.buf)).hexdigest())
                bewegt[(w, art, form)] = len(hashes)
                if art in ("c64", "band") and w == 1920:
                    # die Streifen: Pixel ganz links oben und unten rechts
                    def px(x, y):
                        o = y * fb.stride + x * 4
                        return tuple(fb.buf[o:o + 3])
                    rand[art] = (px(0, 0), px(fb.width - 1, fb.height - 1))
        if w == 1920:
            L = LB.Leinwand(fb)
            check("1920x1080: vierfach, mittig",
                  (L.p, L.ox, L.oy) == (4, 320, 60), (L.p, L.ox, L.oy))
    check("jede Art, jedes Bild, drei Aufloesungen: ohne Fehler",
          not fehler, fehler[:3])
    wenig = {k: v for k, v in bewegt.items() if v < 8}
    check("es bewegt sich (mindestens 8 verschiedene Bilder je Art)",
          not wenig, wenig)
    check("C64- und Kassetten-Streifen reichen an den Schirmrand",
          all(a != (0, 0, 0) or b != (0, 0, 0) for a, b in rand.values())
          and len(rand) == 2, rand)

    class Merker(object):
        def __init__(self):
            self.flaechen = {}

        def viele(self, liste, rgb):
            self.flaechen[rgb] = self.flaechen.get(rgb, 0) + sum(
                w * h for _x, _y, w, h in liste)
    mk = Merker()
    mk.ring = lambda *a, **k: LB.Leinwand.ring(mk, *a, **k)
    import math

    def ff(w):
        return (1, 1, 1) if w < 180 else (2, 2, 2)
    ff.grenzen = [0, 180]
    mk.ring(160, 112, 78, 18, ff)
    soll_f = math.pi * (78 ** 2 - 18 ** 2)
    ist_f = sum(mk.flaechen.values())
    check("CD-Ring: Flaeche eines Rings (auf 3 %)",
          abs(ist_f - soll_f) / soll_f < 0.03, (round(ist_f), round(soll_f)))
    halb = mk.flaechen.get((1, 1, 1), 0) / float(ist_f)
    check("... und die Winkelstuecke teilen ihn richtig (oben/unten)",
          0.47 < halb < 0.53, round(halb, 3))
    # Vier gedrehte Viertel (Grenzen 30, 120, 210, 300 Grad): jedes muss
    # ein Viertel der Flaeche haben - das geht nur, wenn die Zeilen an
    # den Grenzen geteilt werden, und zwar auf der richtigen Seite.
    mk.flaechen = {}

    def viertel(w):
        return (int(((w - 30) % 360) // 90),) * 3
    viertel.grenzen = [30, 120, 210, 300]
    mk.ring(160, 112, 78, 18, viertel)
    gesamt = float(sum(mk.flaechen.values()))
    anteile = sorted(round(v / gesamt, 3) for v in mk.flaechen.values())
    check("... auch schraeg: vier gedrehte Viertel je 25 % (auf 2 %)",
          len(anteile) == 4 and all(abs(a - .25) < .02 for a in anteile),
          anteile)
    # Drei Drittel (30, 150, 270): hier liegt keiner Grenze eine zweite
    # gegenueber - eine Grenze darf nur die Zeilen auf IHRER Seite des
    # Mittelpunkts teilen.
    mk.flaechen = {}

    def drittel(w):
        return (0 if 30 <= w < 150 else 1 if 150 <= w < 270 else 2,) * 3
    drittel.grenzen = [30, 150, 270]
    mk.ring(160, 112, 78, 18, drittel)
    gesamt = float(sum(mk.flaechen.values()))
    anteile = sorted(round(v / gesamt, 3) for v in mk.flaechen.values())
    check("... und drei Drittel je ein Drittel (auf 2 %)",
          len(anteile) == 3 and all(abs(a - 1 / 3.0) < .02 for a in anteile),
          anteile)

    # -----------------------------------------------------------------
    print()
    print("Test 4: der Ablauf")
    # -----------------------------------------------------------------
    class Fb(object):
        width, height, stride = 320, 240, 1280

        def __init__(self):
            self.flips = 0

        def rect(self, *a, **k):
            pass

        def rect_viele(self, *a, **k):
            pass

        def text(self, *a, **k):
            pass

        def flip(self, *a, **k):
            self.flips += 1

    uhr = [0.0]

    def warten(schritt, knopf_ab=None):
        def _w(rest):
            uhr[0] += max(rest, schritt)
            return knopf_ab is not None and uhr[0] >= knopf_ab
        return _w

    fb2 = Fb()
    erg = LB.zeigen(fb2, "c64", "C64", (1, 2, 3),
                    abbruch=warten(0.0), jetzt=lambda: uhr[0])
    check("ohne Knopf: fertig nach DAUER, ein Bild je Zeitschritt",
          erg[0] == "fertig" and uhr[0] >= LB.DAUER
          and erg[1] == fb2.flips == LB.BILDER, (erg, fb2.flips, uhr[0]))
    uhr[0] = 0.0
    erg = LB.zeigen(Fb(), "amiga", "Amiga", (1, 2, 3),
                    abbruch=warten(0.0, knopf_ab=0.0), jetzt=lambda: uhr[0])
    check("Knopf schon in der Ruhezeit: erst danach abgebrochen",
          erg[0] == "abgebrochen" and LB.RUHE <= uhr[0] < LB.RUHE + 0.1,
          (erg, uhr[0]))
    uhr[0] = 0.0
    erg = LB.zeigen(Fb(), "cd", "PSX", (1, 2, 3),
                    abbruch=warten(0.0, knopf_ab=0.8), jetzt=lambda: uhr[0])
    check("Knopf nach 0,8 s: abgebrochen", erg[0] == "abgebrochen"
          and 0.8 <= uhr[0] < 0.9, (erg, uhr[0]))
    fb3 = Fb()
    runden = [0]

    def gezaehlt(rest):
        runden[0] += 1
        if runden[0] > LB.RUNDEN_MAX:
            raise RuntimeError("keine Notbremse")
        return False
    try:
        erg = LB.zeigen(fb3, "mega", "Neo Geo", (1, 2, 3),
                        abbruch=gezaehlt, jetzt=lambda: 5.0)
    except RuntimeError as e:
        erg = (repr(e), 0)
    check("stehende Uhr: die Notbremse greift (nach RUNDEN_MAX Runden)",
          erg[0] == "fertig" and fb3.flips == 1
          and runden[0] == LB.RUNDEN_MAX, (erg, fb3.flips, runden))
    uhr[0] = 0.0
    fb4 = Fb()
    erg = LB.zeigen(fb4, "arcade", "Arcade", (1, 2, 3),
                    abbruch=warten(0.13), jetzt=lambda: uhr[0])
    check("langsamer Schirm: Bilder werden ausgelassen, die Dauer bleibt",
          erg[0] == "fertig" and fb4.flips < LB.BILDER
          and LB.DAUER <= uhr[0] < LB.DAUER + 0.2, (erg, uhr[0]))

    # -----------------------------------------------------------------
    print()
    print("Test 5: die Klaenge")
    # -----------------------------------------------------------------
    probleme = []
    for name in AU.LADE_KLAENGE:
        p = os.path.join(QUELLE, "lade_%s.wav" % name)
        try:
            with wave.open(p, "rb") as wf:
                kopf = (wf.getnchannels(), wf.getsampwidth(),
                        wf.getframerate())
                n = wf.getnframes()
                roh = wf.readframes(n)
        except Exception as e:                           # noqa: BLE001
            probleme.append((name, repr(e)))
            continue
        import array
        a = array.array("h")
        a.frombytes(roh)
        spitze = max(abs(v) for v in a)
        if kopf != (1, 2, 22050) or n < int(LB.DAUER * 22050 * 0.99) \
                or not 20000 < spitze <= 26300:
            probleme.append((name, kopf, n, spitze))
    check("neun Quellen: 16 Bit mono 22050 Hz, so lang wie der "
          "Ladebildschirm, laut genug, nicht uebersteuert",
          not probleme and len(AU.LADE_KLAENGE) == 9, probleme)
    ziel = os.path.join(TMP, "sfx")
    os.makedirs(ziel)
    da = AU.lade_klaenge_sicherstellen(QUELLE, ziel, lautstaerke=50)
    check("alle neun abspielbereit erzeugt", sorted(da) ==
          sorted(AU.LADE_KLAENGE), da)
    with wave.open(os.path.join(QUELLE, "lade_c64.wav"), "rb") as wf:
        q = array.array("h")
        q.frombytes(wf.readframes(wf.getnframes()))
    with wave.open(os.path.join(ziel, "lade_c64.wav"), "rb") as wf:
        z = array.array("h")
        z.frombytes(wf.readframes(wf.getnframes()))
    # Build 420: skaliert wird ueber audioop (abgerundet wie dort) - der
    # Unterschied zu int() ist hoechstens 1 bei negativen Werten.
    import math as _math
    erwartet = [max(-32768, min(32767, int(_math.floor(
        v * AU.LADE_PEGEL * 0.5)))) for v in q]
    check("mit der Lautstaerke skaliert (50 %: Pegel x 0,5)",
          list(z) == erwartet, (max(z), max(erwartet)))
    vorher = os.path.getmtime(os.path.join(ziel, "lade_c64.wav"))
    open(os.path.join(ziel, "lade_cd.wav"), "wb").write(b"eigen")
    AU.lade_klaenge_sicherstellen(QUELLE, ziel, lautstaerke=100)
    check("vorhandene bleiben, wie sie sind",
          open(os.path.join(ziel, "lade_cd.wav"), "rb").read() == b"eigen"
          and os.path.getmtime(os.path.join(ziel, "lade_c64.wav"))
          == vorher)
    check("keine .tmp bleibt liegen",
          not [f for f in os.listdir(ziel) if f.endswith(".tmp")])
    leer = os.path.join(TMP, "leer")
    os.makedirs(leer)
    check("ohne Quellen: nichts, kein Fehler",
          AU.lade_klaenge_sicherstellen(os.path.join(TMP, "fehlt"), leer)
          == [] and os.listdir(leer) == [])
    q_audio = open(AU.__file__, encoding="utf-8").read()
    check("beim Start und nach jeder Lautstaerke-Aenderung (ueber "
          "_ensure_sfx_files)", "lade_klaenge_sicherstellen()" in
          q_audio.split("def _ensure_sfx_files")[1].split(
              "class SoundGriff")[0])
    try:
        import numpy  # noqa: F401
        neu = os.path.join(TMP, "neu")
        r = subprocess.run([sys.executable, os.path.join(
            _HIER, "ladebild_klaenge.py"), neu], capture_output=True,
            text=True, timeout=120)
        gleich = r.returncode == 0 and all(
            open(os.path.join(neu, f), "rb").read()
            == open(os.path.join(QUELLE, f), "rb").read()
            for f in os.listdir(neu))
        check("das Werkzeug erzeugt die Quellen bytegleich", gleich
              and len(os.listdir(neu)) == 9, r.stderr[-300:])
    except ImportError:
        print("  --   ohne numpy: Werkzeug nicht geprueft")

    # -----------------------------------------------------------------
    print()
    print("Test 6: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(640, 480)
    fe = H.make_frontend(page=0)
    gespielt = []
    fe._play_ducked_sfx = lambda name, griff=None: gespielt.append(
        (name, griff))

    def knopf(timeout=None):
        H.NOW[0] += max(timeout or 0.0, 0.01)
        return None
    fe.inp.read_action = knopf
    _modus = LB.MODUS_DATEI
    LB.MODUS_DATEI = os.path.join(TMP, "modus_fe")
    try:
        open(LB.MODUS_DATEI, "w").write("aus")
        check("AUS: nichts", fe.ladebild_zeigen("/x.mgl", "C64") is None
              and not gespielt)
        open(LB.MODUS_DATEI, "w").write("an")
        check("unbekanntes System: nichts",
              fe.ladebild_zeigen("/x.mgl", "AO486") is None
              and not gespielt)
        erg = fe.ladebild_zeigen("/x.mgl", "C64")
        check("AN: gezeigt, Klang der Art", erg == "fertig"
              and [g[0] for g in gespielt] == ["lade_c64"], (erg, gespielt))
        check("... und am Ende gestoppt",
              gespielt and gespielt[0][1] is not None
              and gespielt[0][1].abgebrochen())
        del gespielt[:]
        fe.ladebild_zeigen("/media/fat/_Arcade/Galaga.mra", None)
        check("Arcade am .mra", [g[0] for g in gespielt] == ["lade_arcade"])
        del gespielt[:]
        open(LB.MODUS_DATEI, "w").write("bild")
        erg = fe.ladebild_zeigen("/x.mgl", "PSX")
        check("NUR BILD: gezeigt, kein Klang", erg == "fertig"
              and not gespielt, (erg, gespielt))
        open(LB.MODUS_DATEI, "w").write("an")
        _z = LB.zeigen

        def kaputt(*a, **k):
            raise RuntimeError("Testfehler")
        LB.zeigen = kaputt
        try:
            del gespielt[:]
            erg = fe.ladebild_zeigen("/x.mgl", "SNES")
            check("ein Fehler haelt den Start nicht auf, der Klang wird "
                  "gestoppt", erg is None and gespielt
                  and gespielt[0][1].abgebrochen())
        finally:
            LB.zeigen = _z
    finally:
        LB.MODUS_DATEI = _modus
    # Build 384 (Foto des Nutzers: nach dem Spiel stand der Rest des
    # Ladebildschirms hinter der Spieleliste): danach wird die Seite
    # ganz neu gezeichnet - kein Punkt des Ladebildschirms bleibt.
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    fe._play_ducked_sfx = lambda name, griff=None: None
    fe.inp.read_action = knopf
    fe.draw()
    LB.MODUS_DATEI = os.path.join(TMP, "modus_fe2")
    try:
        open(LB.MODUS_DATEI, "w").write("bild")
        fe.ladebild_zeigen("/x.mgl", "GAMEBOY")
    finally:
        LB.MODUS_DATEI = _modus
    gruen = bytes((15, 188, 155))           # (155, 188, 15) als BGR
    vorher = bytes(fe.fb.buf).count(gruen)
    fe.draw()
    nachher = bytes(fe.fb.buf).count(gruen)
    check("nach dem Ladebildschirm: die Seite ganz neu, nichts bleibt "
          "stehen", vorher > 100000 and nachher == 0, (vorher, nachher))
    q = open(H.FRONTEND_PY, encoding="utf-8").read()
    rc = q.split("    def run_core(self, path")[1].split("\n    def ")[0]
    check("run_core(): nach der Musikpause, vor launch_core(), nie in der "
          "Vorfuehrung",
          rc.index("self.music.pause_for_core()")
          < rc.index("self.ladebild_zeigen(path, syskey, label)")
          < rc.index("launch_core(path)")
          and "if vorfuehrung is None:\n            self.ladebild_zeigen"
          in rc)

    # -----------------------------------------------------------------
    print()
    print("Test 7: Menue und Texte")
    # -----------------------------------------------------------------
    qm = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "fe", "menu.py"),
              encoding="utf-8").read()
    teil = qm.split('(weihnacht_label, "weihnachten", None),')[1]
    naechste = [z.strip() for z in teil.split("\n")
                if z.strip() and not z.strip().startswith("#")][0]
    check("bei den Effekten direkt nach der Weihnachts-Deko",
          naechste == '(t("sys_ladebild_" + LB.modus()), "ladebild", None),',
          naechste)
    check("der Schalter dreht weiter",
          'elif kind == "ladebild":\n' in q and "LB.weiter()" in
          q.split('elif kind == "ladebild":')[1][:300])
    keys = ("sys_ladebild_an", "sys_ladebild_bild", "sys_ladebild_aus")
    check("Beschriftungen de/en", all(
        TR.TRANSLATIONS.get(k, {}).get("de")
        and TR.TRANSLATIONS.get(k, {}).get("en") for k in keys))
    qst = open(ST.__file__, encoding="utf-8").read()
    check("Systemtext da, Vorgabe AN",
          'kinds=("ladebild",)' in qst and 'vorgabe="AN"' in
          qst.split('kinds=("ladebild",)')[1][:900])
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
