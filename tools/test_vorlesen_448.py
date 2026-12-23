#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 448: das Vorlesen kommt bei gehaltener Taste in Fuehrung.

NUTZER: "dein vorschlag" - lange Listen fluessiger. BEFUND aus Bench 34,
Abschnitt V: im Coverflow half das Vorlesen nichts (51,0 ms ohne, 49,6 mit).
Faden und Zeichenweg lasen dieselben Cover, und jede Tastenwiederholung warf
die Liste des Fadens weg.

  1  der Nachlade-Faden: warten, schon da, eilig
  2  die Reihenfolge
  3  der Zeichenweg fragt erst den Faden, dann die Karte
  4  gehaltene Taste mit langsamer Karte (nachgestellt), vor und zurueck
  5  wer die Liste abbricht und wer nicht
  6  der Bench haelt die Taste wirklich
"""
import os
import sys
import threading
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.art as A                                              # noqa: E402
import fe.bench as B                                            # noqa: E402
import fe.nachladen as NL                                       # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


def bis(frage, sekunden=5.0):
    ende = time.perf_counter() + sekunden
    while not frage() and time.perf_counter() < ende:
        time.sleep(0.002)
    return frage()


print("Test 1: der Nachlade-Faden")
los = threading.Event()
gelesen = []


def lesen(p, w, h):
    gelesen.append(p)
    if p == "langsam":
        los.wait(5)
    return (w, h, b"")


da = {"schon"}
L = NL.MiniaturLader(lesen, schon_da=lambda p, w, h: p in da)
L.start()
L.uebergeben([("schon", 1, 1), ("a", 1, 1), ("langsam", 1, 1)], eilig=True)
check("eilig: kurze Pause", L._pause == L.PAUSE_EILIG < L.PAUSE)
bis(lambda: L.in_arbeit == ("langsam", 1, 1))
check("was schon da ist, liest er nicht noch einmal",
      gelesen == ["a", "langsam"], gelesen)
t0 = time.perf_counter()
check("warten auf etwas anderes: sofort False",
      L.warten(("a", 1, 1)) is False and time.perf_counter() - t0 < 0.05)
t0 = time.perf_counter()
r = L.warten(("langsam", 1, 1), hoechstens=0.1)
check("warten hat eine Frist", r is False
      and 0.08 < time.perf_counter() - t0 < 1.0)
threading.Timer(0.05, los.set).start()
t0 = time.perf_counter()
r = L.warten(("langsam", 1, 1), hoechstens=3)
check("warten endet, sobald er fertig ist, und das Bild liegt da",
      r is True and time.perf_counter() - t0 < 1.5 and [x[0] for x in L.abholen()] == ["a", "langsam"])
L.uebergeben([])
check("ohne eilig: die uebliche Pause", L._pause == L.PAUSE)
L.beenden()

print("Test 2: die Reihenfolge")
f = H.make_frontend(page=1, titles=["Spiel %02d" % i for i in range(60)])


class Ruhig(object):
    letzte_dauer = 0.018
    PAUSE_EILIG = 0.002


f.lader = Ruhig()


def folge(luft, richtung=1):
    f._vk_luft, f._last_scroll_dir = luft, richtung
    return "".join(f._kachel_reihenfolge(list("abc"), list("XY")))


check("viel Zeit zwischen den Schritten: das Naechste zuerst",
      folge(0.2) == "abcXY", folge(0.2))
check("keine Luft: das Uebernaechste zuerst, der Rest von hinten",
      folge(0.005) == "XYcba", folge(0.005))
check("etwas Luft: so viele, wie hineinpassen", folge(0.025) == "aXYcb",
      folge(0.025))
check("rueckwaerts steht die Seite schon von hinten",
      folge(0.005, -1) == "XYabc", folge(0.005, -1))
check("erster Schritt oder lange Pause: das Naechste zuerst",
      folge(0.0) == folge(3.0) == "abcXY")

H.set_screen(1920, 1080)
f = H.make_frontend(page=1, titles=["Spiel %03d" % i for i in range(200)])
Lay = f.layout_items(True)
f.item_i, f._last_scroll_dir = 50, 1
z = f._kachel_ziele("coverflow", 200, Lay)
check("Coverflow: fuenf fuer den naechsten Schritt, drei Schritte weit",
      # 14 statt 15: eines rueckt in derselben Groesse zweimal
      f._vk_sofort == 5 and len(z) == 14 and max(i for i, _b, _h in z) == 55,
      (f._vk_sofort, len(z)))
f._kachel_ziele("galerie", 200, Lay)
check("Galerie: eines", f._vk_sofort == 1)
g = f.raster_geometrie(Lay)
pro = g["spalten"] * g["zeilen"]
f._vk_vorher = f.item_i = pro
f._kachel_ziele("raster", 200, Lay)
check("Raster mitten auf der Seite: noch keines", f._vk_sofort == 0)
f._vk_vorher = f.item_i = 2 * pro - 1
z = f._kachel_ziele("raster", 200, Lay)
check("am Seitenende: die ganze naechste Seite", f._vk_sofort == len(z) > 0)
f.item_i = 2 * pro - 2
f._vk_vorher = f.item_i - g["spalten"]
f._kachel_ziele("raster", 200, Lay)
check("zeilenweise nach unten: schon die Zeile davor", f._vk_sofort > 0)

print("Test 3: erst der Faden, dann die Karte")
ART = fm.ART
f._haupt_faden = threading.get_ident()
karte = []
_echt = A._thumb_cache_get
A._thumb_cache_get = lambda p, w, h, *a, **k: karte.append(p) or None
los.clear()


def _bringen(p, w, h):
    if p == "/x/a":
        los.wait(5)
    return (w, h, bytes(w * h * 4))


f.lader = NL.MiniaturLader(_bringen, schon_da=ART.im_ram)
f.logo_lader = None
ART.lader_frage = f._lader_fragen
try:
    ART.ram_leeren()
    ART._defer_uncached = True
    f.lader.start()
    f.lader.uebergeben([("/x/b", 40, 60), ("/x/a", 40, 60)])
    bis(lambda: f.lader.in_arbeit == ("/x/a", 40, 60))
    r = ART.get_scaled("/x/b", 40, 60, auslagern_ok=True)
    check("fertig, aber noch nicht eingetragen: kommt vom Faden",
          r is not None and karte == [], karte)
    threading.Timer(0.05, los.set).start()
    r = ART.get_scaled("/x/a", 40, 60, auslagern_ok=True)
    check("wird gerade gelesen: darauf gewartet", r is not None
          and karte == [], karte)
    ART.get_scaled("/x/c", 40, 60, auslagern_ok=True)
    check("sonst wie bisher von der Karte", karte == ["/x/c"], karte)
    anders = []
    t = threading.Thread(target=lambda: anders.append(
        f._lader_fragen("/x/a", 40, 60)))
    ART.ram_leeren()
    f.lader.fertig.put(("/x/a", 40, 60, (40, 60, b"")))
    t.start()
    t.join()
    check("ein anderer Faden traegt nichts ein", anders == [False]
          and not ART.im_ram("/x/a", 40, 60))
finally:
    f.lader.beenden()
    A._thumb_cache_get = _echt
    ART.lader_frage = None

print("Test 4: gehaltene Taste, langsame Karte")
HAUPT = threading.get_ident()


def halten(ansicht, richtung, vorlesen, n=30):
    """n Schritte im Takt der Wiederholung. Rueckgabe: wie viele Cover der
    Zeichenweg selbst von der Karte las."""
    fe = H.make_frontend(page=1, titles=["Spiel %03d" % i
                                         for i in range(120)])
    fe._haupt_faden = HAUPT
    fe.cover_pfad_und_kasten = lambda it, sk, geo: (
        "/k/%s.jpg" % it[0], geo[1], geo[2])
    fe._ansicht_cover = lambda it, sk, bb, hh, *a, **k: (
        ART.get_scaled("/k/%s.jpg" % it[0], bb, hh, auslagern_ok=True), False)
    fe.logo_lader = None
    selbst = [0]

    def langsam(p, w, h, *a, **k):
        if p.startswith("/k/"):
            time.sleep(0.004 + w * h / 295000.0 * 0.012)
            if threading.get_ident() == HAUPT:
                selbst[0] += 1
            return (w, h, bytes(w * h * 4))
        return _echt(p, w, h, *a, **k)
    A._thumb_cache_get = langsam
    fe.lader = NL.MiniaturLader(A.thumb_cache_lesen, schon_da=ART.im_ram)
    ART.lader_frage = fe._lader_fragen if vorlesen else None
    if not vorlesen:
        fe._vorauslesen_kacheln = lambda *a, **k: []
    try:
        ART.ram_leeren()
        fe.ansicht_setzen(ansicht)
        fe.item_i = 20 if richtung > 0 else 100
        fe._force_full_redraw = True
        fe.draw()
        selbst[0] = 0
        for _ in range(n):
            H.NOW[0] = 1000.0 + time.perf_counter()
            fe._last_scroll_dir = richtung
            fe._last_input_time = fe.inp._last_repeat_time = H.NOW[0]
            fe.item_i += richtung
            fe.draw()
            time.sleep(0.025)         # was das Zeichnen auf dem Geraet kostet
            H.NOW[0] = 1000.0 + time.perf_counter()
        return selbst[0]
    finally:
        fe.lader.beenden()
        ART.lader_frage = None
        A._thumb_cache_get = _echt


for ansicht in ("coverflow", "galerie"):
    for richtung in (1, -1):
        ohne = halten(ansicht, richtung, False)
        mit = halten(ansicht, richtung, True)
        check("%s %s: hoechstens ein Fuenftel selbst gelesen (%d statt %d)"
              % (ansicht, "vor" if richtung > 0 else "zurueck", mit, ohne),
              ohne >= 25 and mit * 5 <= ohne, (mit, ohne))

print("Test 5: wer die Liste abbricht")
q = H.nur_code(open(fm.__file__, encoding="utf-8").read())
i = q.index("PREWARMER.abbrechen()\n                if not (act in")
stueck = q[i:i + 260]
check("gehaltene Richtungstaste in der Spieleliste: die Liste bleibt",
      'act in ("up", "down", "left", "right")' in stueck
      and "self.page == 1" in stueck
      and "self._scroll_serie_aktiv()" in stueck
      and stueck.index("self._scroll_serie_aktiv()")
      < stueck.index("self.lader.abbrechen()"))
check("im Betrieb eingebunden",
      "MiniaturLader(thumb_cache_lesen, schon_da=ART.im_ram)" in q
      and "ART.lader_frage = self._lader_fragen" in q)
gesagt = []
fe = H.make_frontend(page=1, titles=["Spiel %03d" % i for i in range(60)])


class Merkt(object):
    in_arbeit = None

    def start(self):
        pass

    def uebergeben(self, a, eilig=False):
        gesagt.append(eilig)

    def abholen(self, n=8):
        return []


fe.lader = Merkt()
fe.cover_pfad_und_kasten = lambda it, sk, geo: ("/k/" + it[0], 9, 9)
ART.ram_leeren()
for an in (False, True):
    B.taste_halten(fe, an)
    fe._vorauslesen_kacheln("coverflow", fe._display_items(), "SNES",
                            fe.layout_items(True))
check("eilig nur bei gehaltener Taste", gesagt == [False, True], gesagt)

print("Test 6: der Bench")
check("Fassung 35", B.BENCH_VERSION >= 35)
B.taste_halten(fe, True)
check("taste_halten: das Frontend sieht eine gehaltene Taste",
      fe._scroll_serie_aktiv())
B.taste_halten(fe, False)
check("und danach keine mehr", not fe._scroll_serie_aktiv())
fe = H.make_frontend(page=1, titles=["Spiel %03d" % i for i in range(150)])
fe._last_input_time, fe.inp._last_repeat_time = 7.0, 8.0
fe.lader = None
marken = []
_draw = fe.draw
fe.draw = lambda *a, **k: (marken.append(fe._scroll_serie_aktiv()),
                           _draw(*a, **k))[1]
_nav = fe._draw_navigate_items
fe._draw_navigate_items = lambda alt: (
    marken.append(fe._scroll_serie_aktiv()), _nav(alt))[1]
zeilen = []
import fe.settings as S                                         # noqa: E402
B._abschnitt_u(zeilen.append, fe, S, A, fm)
text = "\n".join(zeilen)
check("U nennt alle vier Ansichten, gehalten und einzeln",
      all(("   %-12s" % a) in text for a in ("liste", "raster", "galerie",
                                             "coverflow"))
      and "einzeln" in text, text)
check("U misst mit und ohne gehaltene Taste",
      marken.count(True) >= 160 and marken.count(False) >= 160,
      (marken.count(True), marken.count(False)))
check("U stellt danach alles wieder her", fe._last_input_time == 7.0
      and fe.inp._last_repeat_time == 8.0)

print()
if fehler:
    print("ROT: %d" % len(fehler))
    for x in fehler:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
