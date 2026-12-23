#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Raster, Galerie und Coverflow lesen in Laufrichtung vor (Build 359).

NUTZERWUNSCH: "alles soll fluessig und gut laufen" - und aus Bench 29:
ein Cover, das auf der Karte liegt, aber nicht im Arbeitsspeicher,
macht einen Schritt im Coverflow doppelt so teuer (82 gegen 42 ms), in
der Galerie ebenso; im Raster braucht der Seitenwechsel bis zu 28 neue
Cover auf einmal (langsamster Schritt 259 ms). Fuer die Liste gibt es
den Vorausleser seit Build 320; die drei Kachelansichten hatten keinen.

DIE GEFAEHRLICHE STELLE ist der Kasten. Ein Cover, das unter einem
anderen Kasten in den Speicher kommt, als der Zeichenweg spaeter
anfragt, liegt dort, ohne dass es je jemand abfragt - die Falle aus
Build 124 und 319. Deshalb prueft dieser Test nicht die Rechnung,
sondern das Ergebnis: ALLES, was ein Schritt zum ersten Mal anfragt,
stand vorher auf der Liste des Vorlesens.

GEPRUEFT WIRD:
  1. Raster, Galerie, Coverflow; vorwaerts und rueckwaerts; 1080p,
     hochkant und die Roehre: jedes Cover, das ein Schritt neu anfragt,
     stand im Schritt davor auf der Liste - in genau diesem Kasten.
  2. Mit echtem Nachlade-Faden und echten Miniaturen auf der Karte:
     ist der Faden zwischen zwei Schritten fertig geworden, liest der
     Zeichenweg NICHTS mehr selbst von der Karte. Gegenprobe ohne
     Vorlesen: dann schon.
  3. Nicht auf der Hauptseite, nicht in der Liste, nie mehr als 40
     Auftraege; ein Fehler darin stoert das Zeichnen nicht.
  4. Der Bench: Abschnitt V misst mit und ohne, B misst ohne.

Ausfuehren:
    python3 tools/test_kacheln_vorlesen.py
"""
import os
import shutil
import struct
import sys
import tempfile
import threading
import time
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

if not os.environ.get("DRAGEND_LIB"):
    for _k in (os.path.join(_REPO, "frontend", "c", "libdragend_x86.so"),
               os.path.join(_REPO, "frontend", "libdragend_x86.so")):
        if os.path.exists(_k):
            os.environ["DRAGEND_LIB"] = _k
            break

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as A                                       # noqa: E402
import fe.bench as B                                     # noqa: E402
import fe.nachladen as NL                                # noqa: E402
import fe.settings as S                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="kacheln_vorlesen_")
BASIS = os.path.join(TMP, "art")
os.makedirs(os.path.join(BASIS, "SNES"))
TITEL = ["Spiel %03d" % i for i in range(75)]


def cover(pfad, w, h, nr):
    punkt = bytes(((nr * 37) % 256, (nr * 91) % 256, (nr * 53) % 256, 255))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h)
                + zlib.compress(punkt * (w * h), 1))


# Jedes fuenfte ohne Cover - dann steht ein Platzhalter da. GROESSER
# ALS JEDER KASTEN: ist das Original kleiner als der Kasten, legt
# fe/art.py statt einer Miniatur nur die Marke ORIGINAL_PASST ab, und
# der Zeichenweg dekodiert das Original selbst (Build 128) - das kann
# und soll kein Faden vorlesen.
for i, t in enumerate(TITEL):
    if i % 5:
        cover(os.path.join(BASIS, "SNES", t + ".art"), 900, 1200, i)

fm.ART_BASE = A.ART_BASE = BASIS
fm.ART_HD = A.ART_HD = BASIS
A._art_index_cache.clear()
A.THUMB_CACHE_DIR = os.path.join(TMP, "tc")
os.makedirs(A.THUMB_CACHE_DIR)
fm.SYSART_BASE = A.SYSART_BASE = os.path.join(_REPO, "frontend", "sysart")
S.PULSE_EFFECT_DISABLED_FLAG = os.path.join(TMP, "kein_puls")
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()


class Attrappe(object):
    """Ein Nachlade-Faden, der nur mitschreibt."""
    MAX_OFFEN = NL.MiniaturLader.MAX_OFFEN
    PAUSE = 0.0

    def __init__(self):
        self.listen = []
        self.in_arbeit = None
        self.letzte_dauer = 0.0

    def start(self):
        pass

    def uebergeben(self, auftraege, eilig=False):
        self.listen.append(list(auftraege))

    def abbrechen(self):
        pass

    def beenden(self):
        pass

    def abholen(self, hoechstens=8):
        return []


def spieleliste(breite, hoehe, ansicht):
    H._zwischenspeicher_leeren()
    H.set_screen(breite, hoehe)
    f = H.make_frontend(page=1)
    fm.ART.auslagern = None
    f.lader.beenden()
    f.lader = Attrappe()
    n_, node, _k = f.cats[f.cat_i]
    f.cats[f.cat_i] = (n_, node, "SNES")
    node["items"] = [(t, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                  None))
                     for i, t in enumerate(TITEL)]
    node.pop("_display_items_cache", None)
    f.ansicht_setzen(ansicht)
    f.item_i = 0
    f.scroll = 0
    f._force_full_redraw = True
    return f


class Mitschrift(object):
    """Was der Zeichenweg bei ART.get_scaled() anfragt, und was das
    Vorlesen danach fuer die naechsten Schritte vorsieht."""

    def __init__(self, f):
        self.f = f
        self.angefragt = []
        self.ziele = None
        self.aufrufe = 0
        self._echt_get = fm.ART.get_scaled
        self._echt_vl = f._vorauslesen_kacheln

    def __enter__(self):
        def get(pfad, w, h, *a, **k):
            self.angefragt.append((pfad, w, h))
            return self._echt_get(pfad, w, h, *a, **k)

        def vl(ansicht, items, syskey, L):
            self.aufrufe += 1
            s = L["s"]
            z = set()
            for idx, bb, hh in self.f._kachel_ziele(ansicht, len(items), L):
                pk = self.f.cover_pfad_und_kasten(items[idx], syskey,
                                                  ("fest", bb, hh, s))
                if pk and pk[0]:
                    z.add(pk)
            self.ziele = z
            return self._echt_vl(ansicht, items, syskey, L)
        fm.ART.get_scaled = get
        self.f._vorauslesen_kacheln = vl
        return self

    def __exit__(self, *a):
        fm.ART.get_scaled = self._echt_get
        del self.f._vorauslesen_kacheln


def gang(f, ziele):
    """Schritt fuer Schritt; zurueck: Liste der Verstoesse
    (Position, Anfrage, die vorher nicht auf der Liste stand), Zahl der
    neu angefragten Cover, groesste Liste."""
    verstoesse = []
    neu_gesamt = 0
    groesste = 0
    with Mitschrift(f) as m:
        f.draw()
        bisher = set(m.angefragt)
        vorgesehen = m.ziele or set()
        for z in ziele:
            f._last_scroll_dir = 1 if z > f.item_i else -1
            m.angefragt = []
            f.item_i = z
            f.draw()
            # Build 444: das Ersatzbild ist kein Cover - ein Bild fuer
            # alle, es wird einmal je Groesse geholt.
            neu = set(a for a in m.angefragt
                      if "ERSATZ_" not in a[0]) - bisher
            neu_gesamt += len(neu)
            for anfrage in neu:
                if anfrage not in vorgesehen:
                    verstoesse.append((z, anfrage[1:], os.path.basename(
                        anfrage[0])))
            bisher |= set(m.angefragt)
            vorgesehen = m.ziele or set()
            groesste = max(groesste, len(vorgesehen))
        aufrufe = m.aufrufe
    return verstoesse, neu_gesamt, groesste, aufrufe


N = len(TITEL)
try:
    # -------------------------------------------------------------------
    print("Test 1: alles, was ein Schritt neu anfragt, war vorgesehen")
    # -------------------------------------------------------------------
    for b, h in ((1920, 1080), (1080, 1920), (320, 240)):
        for ansicht in ("raster", "galerie", "coverflow"):
            f = spieleliste(b, h, ansicht)
            echt = f.aktuelle_ansicht()
            if echt != ansicht:
                print("    (%dx%d: %s faellt auf %s zurueck)"
                      % (b, h, ansicht, echt))
                continue
            for richtung, ziele in (("vorwaerts", list(range(1, N))),
                                    ("rueckwaerts",
                                     list(range(N - 2, -1, -1)))):
                if richtung == "rueckwaerts":
                    f.item_i = N - 1
                    f._last_scroll_dir = -1
                    f._force_full_redraw = True
                v, neu, gr, aufrufe = gang(f, ziele)
                check("%dx%d %-9s %-11s %3d neue Cover, alle vorgesehen"
                      % (b, h, ansicht, richtung, neu), not v and neu > 0,
                      v[:4])
                check("%dx%d %-9s %-11s je Schritt angemeldet, hoechstens "
                      "40" % (b, h, ansicht, richtung),
                      aufrufe >= len(ziele) and 0 < gr <= 40,
                      (aufrufe, gr))

    # -------------------------------------------------------------------
    print()
    print("Test 2: mit echtem Faden liest der Zeichenweg nichts mehr selbst")
    # -------------------------------------------------------------------
    def echter_lauf(ansicht, vorlesen, schritte):
        f = spieleliste(1920, 1080, ansicht)
        # Erst alle Miniaturen auf die Karte - im Stillstand, wie es
        # der Alltag vor dem ersten Scrollen auch tut.
        for i in range(N):
            f.item_i = i
            f._force_full_redraw = True
            f.draw()
        ende = time.time() + 20
        while A.thumb_schreib_stand()[0] > 0 and time.time() < ende:
            time.sleep(0.02)
        f.lader = NL.MiniaturLader(A.thumb_cache_lesen)
        fm.ART.ram_leeren()
        f._vk_merk = None
        f.item_i = 0
        f._force_full_redraw = True
        if not vorlesen:
            f._vorauslesen_kacheln = lambda *a, **k: []
        haupt = threading.current_thread()
        selbst = [0]
        _echt = A._thumb_cache_get

        def zaehlen(*a, **k):
            r = _echt(*a, **k)
            # Gezaehlt wird, was der Zeichenweg WIRKLICH von der Karte
            # holt - eine Nachfrage ohne Treffer (Spiel ohne Cover)
            # liest nichts, und vorlesen laesst sich dort nichts.
            if (threading.current_thread() is haupt and r is not None
                    and r is not A.ORIGINAL_PASST):
                selbst[0] += 1
            return r
        A._thumb_cache_get = zaehlen
        try:
            f.draw()
            selbst[0] = 0
            for i in range(1, schritte + 1):
                # Zeit fuer den Faden, wie zwischen zwei Tastenwiederholungen
                ende = time.time() + 3
                while ((f.lader._auftraege or f.lader.in_arbeit)
                       and time.time() < ende):
                    time.sleep(0.005)
                f._last_scroll_dir = 1
                f.item_i = i
                f.draw()
        finally:
            A._thumb_cache_get = _echt
            f.lader.beenden()
        return selbst[0]

    for ansicht, schritte in (("raster", 40), ("galerie", 30),
                              ("coverflow", 20)):
        ohne = echter_lauf(ansicht, False, schritte)
        mit = echter_lauf(ansicht, True, schritte)
        check("%-9s ohne Vorlesen liest der Zeichenweg selbst (%d Cover)"
              % (ansicht, ohne), ohne > 0)
        check("%-9s mit Vorlesen: kein einziges Mal" % ansicht, mit == 0,
              mit)

    # -------------------------------------------------------------------
    print()
    print("Test 2b: eine ganze Rasterseite kommt in EINEM Schritt an")
    # -------------------------------------------------------------------
    # Auf dem Geraet hat eine Rasterseite 28 Cover. Holte ein Schritt nur
    # die ueblichen 8 ab, laege der Rest beim Seitenwechsel fertig in der
    # Warteschlange - und der Zeichenweg laese ihn trotzdem selbst.
    class Warteschlange(Attrappe):
        def __init__(self, fertig):
            Attrappe.__init__(self)
            self.fertig_liste = list(fertig)

        def abholen(self, hoechstens=8):
            raus = self.fertig_liste[:hoechstens]
            del self.fertig_liste[:hoechstens]
            return raus
    f = spieleliste(1920, 1080, "raster")
    f.draw()
    fm.ART.ram_leeren()
    fertig = [("/x/w%02d.art" % k, 40, 50, (40, 50, b"\0" * (40 * 50 * 4)))
              for k in range(20)]
    f.lader = Warteschlange(fertig)
    f.item_i = 1
    f.draw()
    check("20 fertige Cover: alle in einem Schritt im Speicher",
          not f.lader.fertig_liste
          and all(fm.ART.im_ram(p_, w_, h_) for p_, w_, h_, _e in fertig),
          len(f.lader.fertig_liste))

    # -------------------------------------------------------------------
    print()
    print("Test 3: wo es nicht laeuft, und was ein Fehler darin anrichtet")
    # -------------------------------------------------------------------
    f = spieleliste(1920, 1080, "liste")
    f.draw()
    L = f.layout_items(True)
    items = f._display_items()
    # Build 441: die Liste selbst liest seither auch ohne "Cover sofort"
    # voraus (_vorauslesen()) - hier zaehlt nur der Aufruf darunter.
    del f.lader.listen[:]
    check("Liste: nichts", f._vorauslesen_kacheln("liste", items, "SNES", L)
          == [] and not f.lader.listen)
    f2 = spieleliste(1920, 1080, "raster")
    f2.draw()
    f2.page = 0
    check("Hauptseite: nichts",
          f2._vorauslesen_kacheln("raster", items, "SNES", L) == [])
    f3 = spieleliste(1920, 1080, "coverflow")
    meldungen = []
    _log = fm.LOG
    fm.LOG = meldungen.append

    def boom(*a, **k):
        raise RuntimeError("kaputt")
    f3._kachel_ziele = boom
    try:
        f3.draw()
        f3.item_i = 1
        f3.draw()
        ok = True
    except Exception:                                    # noqa: BLE001
        ok = False
    finally:
        fm.LOG = _log
    check("ein Fehler im Vorlesen: gezeichnet wird trotzdem, Meldung im Log",
          ok and bytes(f3.fb.mm) == bytes(f3.fb.buf)
          and any("Vorlesen Kacheln" in m for m in meldungen))
    q = H.nur_code(H.koerper(open(fm.__file__, encoding="utf-8").read(),
                             "_draw_items_kacheln"))
    check("eingesammelt wird VOR dem Zeichnen, angemeldet DANACH",
          q.find("self._lader_einsammeln(self.VORAUS_KACHELN_ABHOLEN)")
          < q.find("self._draw_items_galerie_flow(")
          < q.find("self._vorauslesen_kacheln("))

    # -------------------------------------------------------------------
    print()
    print("Test 4: der Bench")
    # -------------------------------------------------------------------
    check("Bench-Nummer 30", B.BENCH_VERSION >= 30, B.BENCH_VERSION)
    check("Bench-Nummer 31 (V rechnet selbst)", B.BENCH_VERSION >= 31,
          B.BENCH_VERSION)
    qv = open(B.__file__, encoding="utf-8").read()
    check("V rechnet die Miniaturen im Hauptfaden",
          "ART.auslagern = None" in qv and "ART.auslagern = _ausl" in qv)
    lauf = H.nur_code(H.koerper(open(B.__file__, encoding="utf-8").read(),
                                "lauf"))
    check("V laeuft nach U und vor R",
          lauf.find("_abschnitt_u(") < lauf.find("_abschnitt_v(")
          < lauf.find("_abschnitt_r("))
    check("B misst ohne Vorlesen",
          "_ohne_vorlesen(fe, _abschnitt_b, b, fe, S, spiele, A)" in lauf)
    f4 = spieleliste(1920, 1080, "raster")
    f4.draw()
    aufgerufen = []
    B._ohne_vorlesen(f4, lambda: aufgerufen.append(
        f4._vorauslesen_kacheln("raster", [], "SNES", {})))
    check("_ohne_vorlesen schaltet ab und danach wieder frei",
          aufgerufen == [[]] and "_vorauslesen_kacheln" not in f4.__dict__)
    f5 = spieleliste(1920, 1080, "liste")
    f5.lader.beenden()
    f5.lader = NL.MiniaturLader(A.thumb_cache_lesen)
    f5.draw()
    zeilen = []
    _ansicht_vorher = f5.aktuelle_ansicht()
    # Build 360: ein Vorauslader, der alles annimmt und nichts rechnet -
    # so wie der echte Prozess, wenn er noch nicht fertig ist. Beim
    # Herstellen der Miniaturen darf V ihn NICHT fragen.
    abgegeben = []
    beim_zaehlen = []
    _ausl = fm.ART.auslagern

    def annehmen(*a, **k):
        abgegeben.append(a)
        return True

    def mitschreiben(z):
        if "Miniaturen auf der Karte" in z:
            beim_zaehlen.append(len(abgegeben))
        zeilen.append(z)
    # Ein leerer Miniaturen-Ordner: sonst laege alles schon von den
    # Tests oben auf der Karte, und es gaebe nichts herzustellen.
    _tc = A.THUMB_CACHE_DIR
    A.THUMB_CACHE_DIR = os.path.join(TMP, "tc_v")
    os.makedirs(A.THUMB_CACHE_DIR)
    fm.ART.ram_leeren()
    fm.ART.auslagern = annehmen
    try:
        B._abschnitt_v(mitschreiben, f5, S, A, fm)
        zurueck = fm.ART.auslagern is annehmen
    finally:
        fm.ART.auslagern = _ausl
        A.THUMB_CACHE_DIR = _tc
    check("V rechnet die Miniaturen selbst und gibt den Vorauslader "
          "danach zurueck",
          beim_zaehlen and beim_zaehlen[0] == 0 and zurueck,
          (beim_zaehlen, zurueck))
    text = "\n".join(zeilen)
    check("V misst alle drei Ansichten, je drei Laeufe",
          all(sum(1 for z in zeilen if z.strip().startswith(a)
                  and "Miniaturen" not in z) == 3
              for a in ("raster", "galerie", "coverflow")), text)
    check("V nennt je Ansicht, wie viele Miniaturen auf der Karte liegen "
          "(Build 360)",
          all(any(z.strip().startswith(a) and "Miniaturen auf der Karte: "
                  in z and " von " in z for z in zeilen)
              for a in ("raster", "galerie", "coverflow")), text)
    check("V stellt die Ansicht wieder her",
          f5.aktuelle_ansicht() == _ansicht_vorher and f5.page == 1)
    check("V: mit Vorlesen nicht mehr ausgelassene Cover als ohne "
          "(im Tempo von ohne)",
          all(int(zz[-1].split("/")[0]) <= int(z0[-1].split("/")[0])
              for z0, zz in [
                  ([z for z in zeilen if z.strip().startswith(a)
                    and "ohne Vorlesen" in z][0].split(),
                   [z for z in zeilen if z.strip().startswith(a)
                    and "im Tempo" in z][0].split())
                  for a in ("raster", "galerie", "coverflow")]), text)
    f5.lader.beenden()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
