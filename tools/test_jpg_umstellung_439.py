"""Alte Miniaturen auf JPG, und keine Kartenfragen im Hauptfaden (Build 439).

Das Ruckel-Protokoll des Nutzers zeigte in den Kachelansichten zwei
Posten in fast jedem Schritt: das Lesen und Entpacken alter
ART1-Miniaturen (zlib, rund ein Megabyte je grossem Cover) und die
Nachfrage "liegt die Miniatur auf der Karte?" im Vorauslesen.

  1. umwandeln(): dieselbe Regel wie _thumb_cache_put(), und nichts
     geht kaputt (Zeiten bleiben, fremde Fassung gewinnt, keine .tmp).
  2. Echt: eine umgestellte Miniatur liest fe/art.py als JPG zurueck.
  3. lauf(): ueber hd/ und sd/, Zaehler, Pause nur nach Umschreiben.
  4. Der Prozess selbst: Schlusszeile und Marke.
  5. Umstellung: starten, pruefen, anhalten, weiter, abbrechen.
  6. Am Frontend: wann gestartet wird und wann nicht; Spiel und Ende.
  7. Das Vorauslesen fragt die Karte nicht mehr.

Ausfuehren:
    python3 tools/test_jpg_umstellung_439.py
"""
import os
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                        # noqa: E402

import fe.miniaturen_jpg as J                               # noqa: E402
import fe.art as A                                          # noqa: E402
from fe import bildlib as BL                                # noqa: E402

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FE = os.path.join(_REPO, "frontend", "frontend.py")
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


AB = 64 * 1024


def _pix(tw, th, muster=True):
    """BGRA-Bildpunkte. muster=True: kaum packbar (Rauschen), damit das
    gepackte Bild ueber der Schwelle liegt."""
    if not muster:
        return b"\x10\x20\x30\xff" * (tw * th)
    import random
    r = random.Random(tw * 7 + th)
    return bytes(r.getrandbits(8) if i % 4 != 3 else 255
                 for i in range(tw * th * 4))


def _art1(pfad, tw, th, pix):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(J.KOPF_ART + struct.pack("<HH", tw, th)
                + zlib.compress(pix, 1))
    # Alte Zeiten, wie bei einer lange liegenden Miniatur.
    os.utime(pfad, ns=(1_600_000_000_000_000_000, 1_500_000_000_000_000_000))


def _inhalt(pfad):
    with open(pfad, "rb") as f:
        return f.read()


def _tmp_reste(ordner):
    raus = []
    for wurzel, _d, namen in os.walk(ordner):
        raus += [n for n in namen if ".tmp" in n]
    return raus


D = tempfile.mkdtemp(prefix="jpg439_")
try:
    # -----------------------------------------------------------------------
    print("Test 1: umwandeln()")
    # -----------------------------------------------------------------------
    gross = _pix(200, 120)
    klein_jpg = b"\xff\xd8" + b"J" * 1000

    p = os.path.join(D, "a", "gross.art")
    _art1(p, 200, 120, gross)
    st0 = os.stat(p)
    erg = J.umwandeln(p, AB, 97, packen=lambda w, h, px, q: klein_jpg)
    st1 = os.stat(p)          # vor dem Lesen - das setzt die Zugriffszeit
    neu = _inhalt(p)
    check("eine grosse ART1-Miniatur wird umgeschrieben", erg == "j", erg)
    check("mit JPG1-Kopf und denselben Massen",
          neu[:4] == J.KOPF_JPG and struct.unpack("<HH", neu[4:8])
          == (200, 120), neu[:8])
    check("und genau dem JPG dahinter", neu[8:] == klein_jpg)
    check("Zugriffs- und Aenderungszeit bleiben (Verdraengung)",
          (st1.st_atime_ns, st1.st_mtime_ns)
          == (st0.st_atime_ns, st0.st_mtime_ns),
          (st1.st_atime_ns, st1.st_mtime_ns))
    check("ein zweites Mal: schon JPG",
          J.umwandeln(p, AB, 97, packen=lambda *a: 1 / 0) == "s")

    p = os.path.join(D, "a", "marke.art")
    with open(p, "wb") as f:
        f.write(b"ARTO" + b"\0" * 4)
    check("die Marke 'Original passt' bleibt", J.umwandeln(p, AB, 97) == "s"
          and _inhalt(p) == b"ARTO\0\0\0\0")

    p = os.path.join(D, "a", "flach.art")
    _art1(p, 200, 120, _pix(200, 120, muster=False))
    vorher = _inhalt(p)
    check("klein gepackt (flaechig): bleibt",
          J.umwandeln(p, AB, 97, packen=lambda *a: klein_jpg) == "k"
          and _inhalt(p) == vorher)

    p = os.path.join(D, "a", "lohnt.art")
    _art1(p, 200, 120, gross)
    vorher = _inhalt(p)
    zu_gross = b"J" * (len(vorher) // 2 + 10)
    check("ein JPG, das nicht hoechstens halb so gross ist: bleibt",
          J.umwandeln(p, AB, 97, packen=lambda *a: zu_gross) == "b"
          and _inhalt(p) == vorher)
    check("kann nicht gepackt werden (None): bleibt",
          J.umwandeln(p, AB, 97, packen=lambda *a: None) == "b"
          and _inhalt(p) == vorher)

    def _wirft(*a):
        raise RuntimeError("Bibliothek weg")
    check("Ausnahme beim Packen: bleibt",
          J.umwandeln(p, AB, 97, packen=_wirft) == "b"
          and _inhalt(p) == vorher)

    p = os.path.join(D, "a", "kaputt.art")
    with open(p, "wb") as f:
        f.write(J.KOPF_ART + struct.pack("<HH", 200, 120) + b"x" * (AB + 5))
    vorher = _inhalt(p)
    check("kaputt gepackt: 'f' und unangetastet",
          J.umwandeln(p, AB, 97, packen=lambda *a: klein_jpg) == "f"
          and _inhalt(p) == vorher)

    p = os.path.join(D, "a", "masse.art")
    _art1(p, 200, 120, gross)
    with open(p, "r+b") as f:
        f.seek(4)
        f.write(struct.pack("<HH", 201, 120))
    vorher = _inhalt(p)
    check("Masse passen nicht zum Inhalt: 'f' und unangetastet",
          J.umwandeln(p, AB, 97, packen=lambda *a: klein_jpg) == "f"
          and _inhalt(p) == vorher)

    # Das Frontend schreibt dieselbe Datei waehrenddessen neu.
    p = os.path.join(D, "a", "fremd.art")
    _art1(p, 200, 120, gross)
    fremd = J.KOPF_JPG + struct.pack("<HH", 200, 120) + b"FRONTEND"

    def _frontend_schreibt(*a):
        with open(p, "wb") as f:
            f.write(fremd)
        return klein_jpg
    erg = J.umwandeln(p, AB, 97, packen=_frontend_schreibt)
    check("in der Zwischenzeit neu geschrieben: die Fassung des Frontends "
          "gewinnt", erg == "f" and _inhalt(p) == fremd, erg)

    p = os.path.join(D, "a", "weg.art")
    _art1(p, 200, 120, gross)

    def _verdraengt(*a):
        os.remove(p)
        return klein_jpg
    erg = J.umwandeln(p, AB, 97, packen=_verdraengt)
    check("in der Zwischenzeit verdraengt: bleibt weg",
          erg == "f" and not os.path.exists(p), erg)
    check("nirgends eine .tmp-Leiche", _tmp_reste(D) == [], _tmp_reste(D))
    check("eine fehlende Datei: 'f'",
          J.umwandeln(os.path.join(D, "nix.art"), AB, 97) == "f")

    # -----------------------------------------------------------------------
    print()
    print("Test 2: echt - fe/art.py liest die umgestellte Miniatur")
    # -----------------------------------------------------------------------
    if BL.schreiben_verfuegbar():
        _alt_dir = A.THUMB_CACHE_DIR
        A.THUMB_CACHE_DIR = os.path.join(D, "echt", "hd")
        try:
            quelle = os.path.join(D, "cover.png")
            with open(quelle, "wb") as f:
                f.write(b"irgendwas")
            # Ein weiches Bild (wie ein Cover), damit JPG sich lohnt.
            tw, th = 300, 400
            pix = bytearray()
            for y in range(th):
                for x in range(tw):
                    pix += bytes(((x * 255) // tw, (y * 255) // th,
                                  ((x + y) * 3) & 255, 255))
            pix = bytes(pix)
            cpath = A._thumb_cache_path(A._thumb_cache_key(quelle, 320, 420))
            os.makedirs(os.path.dirname(cpath), exist_ok=True)
            with open(cpath, "wb") as f:
                f.write(J.KOPF_ART + struct.pack("<HH", tw, th)
                        + zlib.compress(pix, 1))
            alt = os.path.getsize(cpath)
            vorher = A._thumb_cache_get(quelle, 320, 420, False)
            erg = J.umwandeln(cpath, A.THUMB_JPEG_AB_BYTES,
                              A.THUMB_JPEG_GUETE)
            check("umgeschrieben", erg == "j", erg)
            check("die Datei ist viel kleiner",
                  os.path.getsize(cpath) * 2 <= alt,
                  "%d -> %d Byte" % (alt, os.path.getsize(cpath)))
            A._thumb_fehlt.clear()
            nachher = A._thumb_cache_get(quelle, 320, 420, False)
            check("fe/art.py liest sie als JPG zurueck",
                  nachher is not None and nachher[:2] == (tw, th)
                  and _inhalt(cpath)[:4] == J.KOPF_JPG,
                  None if nachher is None else nachher[:2])
            abw = max(abs(a - b) for a, b in
                      zip(vorher[2][:40000], nachher[2][:40000]))
            check("und das Bild ist dasselbe (JPEG-Guete %d)"
                  % A.THUMB_JPEG_GUETE, abw <= 24, "groesste Abweichung %d"
                  % abw)
        finally:
            A.THUMB_CACHE_DIR = _alt_dir
    else:
        print("  --   (kein TurboJPEG auf diesem Rechner - Test 2 entfaellt)")

    # -----------------------------------------------------------------------
    print()
    print("Test 3: lauf() ueber den ganzen Zwischenspeicher")
    # -----------------------------------------------------------------------
    W = os.path.join(D, "cache")
    _art1(os.path.join(W, "hd", "0a", "eins.art"), 200, 120, gross)
    _art1(os.path.join(W, "hd", "ff", "zwei.art"), 200, 120, gross)
    _art1(os.path.join(W, "sd", "12", "drei.art"), 200, 120, gross)
    _art1(os.path.join(W, "sd", "12", "flach.art"), 200, 120,
          _pix(200, 120, muster=False))
    with open(os.path.join(W, "hd", "0a", "schon.art"), "wb") as f:
        f.write(J.KOPF_JPG + b"\0\0\0\0" + b"x" * 10)
    with open(os.path.join(W, "hd", "0a", "liegt.art.tmp99_1"), "wb") as f:
        f.write(b"halb")
    with open(os.path.join(W, "lose.art"), "wb") as f:
        f.write(b"ART1")
    pausen = []
    zahl = J.lauf(W, AB, 97, packen=lambda *a: klein_jpg, pause=0.01,
                  schlafen=pausen.append)
    check("drei umgeschrieben, eine schon JPG, eine klein",
          (zahl["j"], zahl["s"], zahl["k"], zahl["b"], zahl["f"])
          == (3, 1, 1, 0, 0), J.zusammenfassung(zahl))
    check("gespart wird gezaehlt", zahl["gespart"] > 3 * AB, zahl["gespart"])
    check("eine Pause je umgeschriebener Datei", pausen == [0.01] * 3,
          pausen)
    check(".tmp-Dateien und lose Dateien oben bleiben unberuehrt",
          _inhalt(os.path.join(W, "hd", "0a", "liegt.art.tmp99_1"))
          == b"halb" and _inhalt(os.path.join(W, "lose.art")) == b"ART1")
    zahl = J.lauf(W, AB, 97, packen=lambda *a: 1 / 0, pause=0.01,
                  schlafen=pausen.append)
    check("ein zweiter Lauf hat nichts mehr zu tun",
          zahl["j"] == 0 and zahl["s"] == 4, J.zusammenfassung(zahl))
    check("ohne Ordner: nichts, kein Absturz",
          J.lauf(os.path.join(D, "gibtsnicht"), AB, 97)["j"] == 0)

    # -----------------------------------------------------------------------
    print()
    print("Test 4: der Prozess")
    # -----------------------------------------------------------------------
    W2 = os.path.join(D, "cache2")
    _art1(os.path.join(W2, "hd", "01", "x.art"), 200, 120, gross)
    erg = subprocess.run([sys.executable, J.__file__, W2],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         timeout=120)
    aus = erg.stdout.decode().strip()
    if BL.schreiben_verfuegbar():
        check("Schlusszeile FERTIG", aus.startswith("FERTIG j="), aus
              or erg.stderr.decode()[-300:])
        check("die Marke liegt", J.ist_fertig(W2))
    else:
        check("ohne JPEG: KEIN_JPEG und keine Marke",
              aus == "KEIN_JPEG" and not J.ist_fertig(W2), aus)
    check("rc 0", erg.returncode == 0, erg.returncode)
    # Und der Fall ohne JPEG-Bibliothek, unabhaengig von diesem Rechner.
    import io as _io
    W5 = os.path.join(D, "cache5")
    os.makedirs(W5)
    _alt_sv, _alt_out = BL.schreiben_verfuegbar, sys.stdout
    BL.schreiben_verfuegbar = lambda: False
    sys.stdout = _puffer = _io.StringIO()
    try:
        J.haupt(["x", W5])
    finally:
        BL.schreiben_verfuegbar, sys.stdout = _alt_sv, _alt_out
    check("ohne JPEG-Bibliothek: KEIN_JPEG und KEINE Marke (beim naechsten "
          "Start, etwa nach einem Update, wird es wieder versucht)",
          _puffer.getvalue().strip() == "KEIN_JPEG"
          and not J.ist_fertig(W5), _puffer.getvalue())
    check("ist_fertig ohne Marke: nein", not J.ist_fertig(W))
    J.marke_setzen(W)
    check("marke_setzen / ist_fertig", J.ist_fertig(W))
    with open(J.marke(W), "w") as f:
        f.write("0\n")
    check("eine fremde Fassung der Marke gilt nicht", not J.ist_fertig(W))

    # -----------------------------------------------------------------------
    print()
    print("Test 5: Umstellung")
    # -----------------------------------------------------------------------
    U = J.Umstellung()
    bef = U.befehl("/w")
    check("Befehl endet mit Programm und Ordner",
          bef[-3:] == [U.python, J.__file__, "/w"], bef)
    if shutil.which("nice"):
        check("mit niedrigster Prioritaet", "nice" in bef and "19" in bef)
    W3 = os.path.join(D, "cache3")
    os.makedirs(W3)
    check("startet", U.starten(W3) and U.laeuft())
    check("ein zweiter Start nicht", not U.starten(W3))
    zeile = None
    for _ in range(600):
        zeile = U.pruefen()
        if zeile is not None:
            break
        time.sleep(0.05)
    check("pruefen liefert die Schlusszeile", zeile is not None and (
        zeile.startswith("FERTIG") or zeile == "KEIN_JPEG"), zeile)
    check("danach laeuft nichts mehr", not U.laeuft()
          and U.pruefen() is None)

    class _P(object):
        pid = 4242
        stdout = None

        def __init__(self):
            self.lebt = True
            self.beendet = False

        def poll(self):
            return None if self.lebt else 0

        def terminate(self):
            self.beendet = True
            self.lebt = False

        def wait(self, timeout=None):
            return 0

    signale = []
    procs = []
    U = J.Umstellung(popen=lambda *a, **k: procs.append(_P()) or procs[-1],
                     kill=lambda pid, sig: signale.append((pid, sig)))
    U.starten("/w")
    check("anhalten: SIGSTOP", U.anhalten()
          and signale == [(4242, signal.SIGSTOP)], signale)
    check("angehalten wird nicht geprueft", U.pruefen() is None)
    check("weiter: SIGCONT", U.weiter()
          and signale[-1] == (4242, signal.SIGCONT), signale)
    U.anhalten()
    check("abbrechen aus dem Anhalten: erst SIGCONT, dann Ende",
          U.abbrechen() and signale[-1] == (4242, signal.SIGCONT)
          and procs[0].beendet and not U.laeuft(), signale)
    check("abbrechen ohne Prozess: nichts", not U.abbrechen())
    U2 = J.Umstellung(popen=lambda *a, **k: (_ for _ in ()).throw(
        OSError("kein python")))
    check("Start scheitert sauber", not U2.starten("/w") and not U2.laeuft())

    # -----------------------------------------------------------------------
    print()
    print("Test 6: am Frontend")
    # -----------------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    check("im Pruefstand startet nichts von selbst",
          fe._jpg_umstellung_ab > H.NOW[0] + 1e9)

    class _U(object):
        def __init__(self):
            self.gestartet = []
            self.zeile = None
            self.l = False

        def laeuft(self):
            return self.l

        def starten(self, w):
            self.gestartet.append(w)
            self.l = True
            return True

        def pruefen(self):
            if self.zeile is None:
                return None
            self.l = False
            z, self.zeile = self.zeile, None
            return z

    _alt_base = H.fm.THUMB_CACHE_BASE
    W4 = os.path.join(D, "cache4")
    os.makedirs(W4)
    H.fm.THUMB_CACHE_BASE = W4
    log = []
    _alt_log = H.fm.LOG
    H.fm.LOG = lambda m: log.append(m)
    try:
        u = fe.jpg_umstellung = _U()
        fe._jpg_umstellung_erledigt = None
        fe._jpg_umstellung_ab = 1000.0
        check("vor der Frist: nichts", not fe._jpg_umstellung_tick(jetzt=999.0)
              and u.gestartet == [])

        class _CL(object):
            proc = object()
        _alt_cl = fe.cover_laden
        fe.cover_laden = _CL()
        check("neben dem Cover-Download: nicht, und spaeter noch einmal",
              not fe._jpg_umstellung_tick(jetzt=1000.0)
              and u.gestartet == [] and fe._jpg_umstellung_ab == 1060.0)
        fe.cover_laden = _alt_cl
        _alt_akt = fe.miniaturen_hg.aktiv
        fe.miniaturen_hg.aktiv = lambda: True
        check("neben den Miniaturen im Hintergrund: nicht",
              not fe._jpg_umstellung_tick(jetzt=1100.0)
              and u.gestartet == [])
        fe.miniaturen_hg.aktiv = _alt_akt
        J.marke_setzen(W4)
        check("mit Marke: nicht, und danach nie wieder gefragt",
              not fe._jpg_umstellung_tick(jetzt=1300.0)
              and u.gestartet == [] and fe._jpg_umstellung_erledigt)
        os.remove(J.marke(W4))
        fe._jpg_umstellung_erledigt = None
        check("sonst: gestartet, mit dem Zwischenspeicher-Ordner",
              fe._jpg_umstellung_tick(jetzt=1300.0)
              and u.gestartet == [W4], u.gestartet)
        check("laeuft: kein zweiter Start",
              not fe._jpg_umstellung_tick(jetzt=1400.0)
              and u.gestartet == [W4])
        u.zeile = "FERTIG j=5 s=1 k=0 b=0 f=0 gespart=123"
        check("die Schlusszeile kommt ins Protokoll",
              fe._jpg_umstellung_tick(jetzt=1500.0)
              and any("FERTIG j=5" in m for m in log), log)
        check("und danach startet in dieser Sitzung nichts mehr",
              not fe._jpg_umstellung_tick(jetzt=99999.0)
              and u.gestartet == [W4])
        # Ein Start, der scheitert, wird nicht in jedem Leerlauf neu
        # versucht - das waere ein Prozessstart je Bild.
        class _UKaputt(_U):
            def starten(self, w):
                self.gestartet.append(w)
                return False
        u = fe.jpg_umstellung = _UKaputt()
        fe._jpg_umstellung_erledigt = None
        fe._jpg_umstellung_tick(jetzt=99999.0)
        fe._jpg_umstellung_tick(jetzt=99999.5)
        check("ein gescheiterter Start wird nicht wiederholt",
              u.gestartet == [W4], u.gestartet)
    finally:
        H.fm.LOG = _alt_log
        H.fm.THUMB_CACHE_BASE = _alt_base

    quelle = open(_FE, encoding="utf-8").read()
    rc = H.nur_code(H.koerper(quelle, "run_core"))
    check("vor dem Spiel angehalten, vor dem Abraeumen der Lader",
          "self.jpg_umstellung.anhalten()" in rc
          and rc.index("self.jpg_umstellung.anhalten()")
          < rc.index("PREWARMER.beenden()"))
    check("nach dem Spiel weiter",
          "_ju.weiter()" in H.nur_code(H.koerper(quelle, "back_to_frontend")))
    check("beim Beenden abgebrochen",
          "self.jpg_umstellung.abbrechen()" in quelle)
    check("der Leerlauf ruft den Tick", "self._jpg_umstellung_tick()"
          in quelle)

    # -----------------------------------------------------------------------
    print()
    print("Test 7: das Vorauslesen fragt die Karte nicht")
    # -----------------------------------------------------------------------
    for name in ("_vorauslesen", "_vorauslesen_kacheln"):
        koerper = H.nur_code(H.koerper(quelle, name))
        check("%s: kein thumb_cache_has()" % name,
              "thumb_cache_has(" not in koerper)
    gefragt = []
    _alt_has = H.fm.thumb_cache_has
    _alt_art_has = A.thumb_cache_has
    H.fm.thumb_cache_has = lambda *a: gefragt.append(a) or True
    A.thumb_cache_has = H.fm.thumb_cache_has
    try:
        fe2 = H.make_frontend(page=1)
        del gefragt[:]        # was der Aufbau des Frontends fragt, zaehlt nicht
        fe2.cover_pfad_und_kasten = (
            lambda it, sk, geo: ("/c/%s.png" % it[0], 100, 140))

        class _L(object):
            in_arbeit = None
            letzte_dauer = 0.1
            PAUSE = 0.0

            def __init__(self):
                self.listen = []

            def start(self):
                pass

            def uebergeben(self, a, eilig=False):
                self.listen.append(list(a))

            def abholen(self, hoechstens=8):
                return []
        fe2.lader = _L()
        _alt_kz = fe2._kachel_ziele
        fe2._kachel_ziele = lambda ansicht, n, L: [(1, 100, 140),
                                                   (2, 100, 140)]
        items = fe2._display_items()
        auf = fe2._vorauslesen_kacheln("raster", items, "SNES", {"s": 1})
        fe2._kachel_ziele = _alt_kz
        check("die Kacheln gehen an den Faden", len(auf) == 2, auf)
        check("ohne eine einzige Kartenfrage im Hauptfaden", gefragt == [],
              gefragt)
    finally:
        H.fm.thumb_cache_has = _alt_has
        A.thumb_cache_has = _alt_art_has
finally:
    shutil.rmtree(D, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
