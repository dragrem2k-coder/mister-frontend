#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die naechste Rasterseite wird in den Pausen gemalt (Build 464).

  1. Das Bild ist Punkt fuer Punkt dasselbe wie bei einem vollen Aufbau, ob
     die Seite ganz, halb oder gar nicht vorbereitet war.
  2. Beim Wechsel werden vorbereitete Kacheln nicht noch einmal gemalt.
  3. Gemalt wird nur, was im Arbeitsspeicher liegt.
  4. Eine Taste oder die faellige Wiederholung beendet die Vorarbeit.
  5. Was nicht mehr passt, wird nicht benutzt.
  6. Der sichtbare Puffer und der Schirm bleiben dabei unberuehrt.
  7. Die Hauptschleife malt in den Pausen, und nur kurz.

Ausfuehren:
    python3 tools/test_rastervorbau_464.py
"""
import copy
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _rasterseite import (                               # noqa: E402
    A, FB, H, S, TITEL, TMP, aufraeumen, check, ende, fm, frontend, sammler,
    schritt, speicher_leeren, voll, wege)

S.RASTER_VORBAU_AUS_FLAG = os.path.join(TMP, "vorbau_aus")
N = len(TITEL)


class Eingabe(object):
    """held und eingabe_anstehend() von Hand, der Rest wie im Pruefstand"""

    def __init__(self, echt):
        self.echt, self.held, self.nach = echt, None, 10 ** 9

    def eingabe_anstehend(self):
        self.nach -= 1
        return self.nach < 0

    def __getattr__(self, name):
        return getattr(self.echt, name)


def bereit(*a, **k):
    """Frontend, dessen Cover alle im Arbeitsspeicher liegen"""
    f = frontend(*a, **k)
    f.inp = Eingabe(f.inp)
    A.ART._deferred_something = False
    for i in range(0, N, f.items_visible):
        schritt(f, i)
    schritt(f, 0)
    f._last_scroll_dir = 1
    return f


def zaehlen(f):
    raus, echt = [], f._kachel_zeichnen

    def neu(geo, platz, *a):
        raus.append(platz)
        return echt(geo, platz, *a)
    f._kachel_zeichnen = neu
    return raus


try:
    print("Test 1: dasselbe Bild")
    for b, h, gross, wie in ((1920, 1080, False, "HDMI klein"),
                             (1920, 1080, True, "HDMI gross"),
                             (320, 240, False, "Roehre")):
        for an in (True, False):
            sammler(an)
            f = bereit(b, h, gross)
            was = "%s, Sammler %s: " % (wie, "an" if an else "aus")
            abw, genutzt, holen = [], [0], f._raster_vorbau_holen

            def zaehl(block):
                r = holen(block)
                genutzt[0] += bool(r)
                return r
            f._raster_vorbau_holen = zaehl
            for nr, i in enumerate(wege(f)):
                f._last_scroll_dir = 1 if i >= f.item_i else -1
                f.inp.nach = (10 ** 9, 3, 1)[nr % 3]    # ganz, 3, 1 Kachel
                f._raster_vorbauen()
                f.inp.nach = 10 ** 9
                schritt(f, i)
                ist = bytes(f.fb.buf), bytes(f.fb.mm)
                if voll(f) != ist:
                    abw.append(i)
            check(was + "Punkt fuer Punkt gleich", not abw, abw[:6] or "")
            check(was + "    und die Vorarbeit wurde benutzt",
                  genutzt[0] >= 3, genutzt[0])
    # Ohne vollen Aufbau dazwischen: der Puffer traegt noch die Kacheln von
    # frueher, und die letzte Seite ist nicht voll.
    for an in (True, False):
        sammler(an)
        f, soll = bereit(gross=True), {}
        pro = f.items_visible
        z = random.Random(464)
        gang, i = [], 0
        for _ in range(60):
            i = min(N - 1, max(0, i + z.choice((-pro, -1, 1, pro, pro + 1))
                               * (1 if i < N - 1 else -1)))
            gang.append(i)
        g = bereit(gross=True)
        for i in sorted(set(gang)):
            schritt(g, i)
            soll[i] = voll(g)[0]
        abw, genutzt = [], 0
        for i in gang:
            f._last_scroll_dir = 1 if i >= f.item_i else -1
            f.inp.nach = z.choice((1, 4, 10 ** 9))
            genutzt += f._raster_vorbauen() > 0
            f.inp.nach = 10 ** 9
            vorher = f.fb.full_redraw_gen
            schritt(f, i)
            if bytes(f.fb.buf) != soll[i] or bytes(f.fb.mm) != soll[i] \
                    or f.fb.full_redraw_gen != vorher:
                abw.append(i)
        check("60 Schritte am Stueck, Sammler %s" % ("an" if an else "aus"),
              not abw and genutzt > 15, (abw[:6], genutzt))
    sammler(True)

    print("Test 2: weniger Arbeit beim Wechsel")
    f = bereit()
    pro = f.items_visible
    k = f._raster_vorbauen()
    check("ohne Stoerung wird die Seite fertig", k == min(pro, N - pro), k)
    f._last_input_time = fm.time.monotonic()
    check("    und danach ist nichts mehr zu tun",
          f._raster_vorbauen() == 0 and not f._raster_vorbau_offen())
    gemalt = zaehlen(f)
    schritt(f, pro)
    check("beim Wechsel nur noch die markierte Kachel", gemalt == [0],
          gemalt)
    f = bereit()
    gemalt = zaehlen(f)
    schritt(f, pro)
    check("GEGENPROBE: ohne Vorarbeit alle", len(gemalt) == min(pro, N - pro),
          len(gemalt))
    f = bereit()
    gesehen, echt = [], f.fb.flip_rechtecke
    f.fb.flip_rechtecke = lambda r, **k: gesehen.append(list(r)) or echt(
        r, **k)
    f._raster_vorbauen()
    check("Vorarbeit bringt nichts auf den Schirm", gesehen == [])
    schritt(f, pro)
    check("der Block geht genau einmal hinaus", len(gesehen) == 1
          and sum(1 for r in gesehen[0] if r[3] > 500) == 1
          and len(gesehen[0]) <= 4, gesehen)

    f = bereit(gross=True)
    pro_g = f.items_visible
    check("der Kopf kennt das System", f._raster_kopf_stand.syskey == "SNES")
    raeumt, echt_r = [], f._restore_row_bg
    f._restore_row_bg = lambda *a: raeumt.append(a) or echt_r(*a)
    f._raster_vorbauen()
    gross_1 = [a for a in raeumt if a[3] > 500]
    schritt(f, pro_g)
    f._last_scroll_dir = 1
    del raeumt[:]
    f._raster_vorbauen()
    check("nur beim ersten Mal wird der ganze Block geleert",
          len(gross_1) == 1 and [a for a in raeumt if a[3] > 500] == []
          and len(raeumt) == pro_g, len(raeumt))
    schritt(f, 2 * pro_g)
    f._last_scroll_dir = 1
    f.fb.full_redraw_gen += 1
    f._raster_fast_gen += 1
    del raeumt[:]
    f._raster_vorbauen()
    check("    und nach einem vollen Aufbau wieder",
          len([a for a in raeumt if a[3] > 500]) == 1)
    f._raster_kopf_stand = copy.copy(f._raster_kopf_stand)
    del raeumt[:]
    f._raster_vorbauen()
    check("    ebenso mit neuem Kopf",
          len([a for a in raeumt if a[3] > 500]) == 1)
    check("Merker fuer den Schirm nach der Vorarbeit wie vorher",
          f._flip_spuren is None)
    f._flip_spuren = merker = []
    f._last_scroll_dir = -1
    f._raster_vorbauen()
    check("    auch wenn gerade gesammelt wird",
          f._flip_spuren is merker and merker == [])
    f._flip_spuren = None

    print("Test 3: nur, was im Arbeitsspeicher liegt")
    f = bereit()
    speicher_leeren()
    geladen, echt_g = [], A.ART.get_scaled
    A.ART.get_scaled = lambda *a, **k: geladen.append(a[0]) or echt_g(*a, **k)
    try:
        k = f._raster_vorbauen()
    finally:
        del A.ART.get_scaled
    ohne = sum(1 for i in range(pro, min(2 * pro, N)) if i % 6 == 4)
    check("kein Cover geladen, nur die ohne Cover gemalt",
          not [p for p in geladen if "Spiel" in p] and k == ohne > 0,
          (k, ohne, geladen[:2]))
    f = bereit()
    f._ersatz_bild = lambda *a: (None, True)
    k = f._raster_vorbauen()
    check("kommt das Ersatzbild erst spaeter, bleibt die Kachel offen",
          k == min(pro, N - pro) - ohne, k)
    f = bereit()
    speicher_leeren()
    f._raster_vorbauen()
    f._last_input_time = fm.time.monotonic()
    check("    und die Seite gilt als offen", f._raster_vorbau_offen())
    f._last_input_time = fm.time.monotonic() - 100
    check("    aber nicht fuer immer", not f._raster_vorbau_offen())
    schritt(f, pro)
    ist = bytes(f.fb.buf), bytes(f.fb.mm)
    check("    das Bild stimmt trotzdem", voll(f) == ist)

    print("Test 4: Tasten gehen vor")
    f = bereit()
    f.inp.nach = 4
    check("Taste nach vier Kacheln: Schluss", f._raster_vorbauen() == 4)
    f.inp.nach = 10 ** 9
    check("    danach geht es dort weiter",
          f._raster_vorbauen() == min(pro, N - pro) - 4)
    f = bereit()
    f.inp.held = ("k", "down", fm.time.monotonic() - 0.001, 0.08)
    check("Wiederholung faellig: nichts anfangen", f._raster_vorbauen() == 0)
    f.inp.held = ("k", "down", fm.time.monotonic() + 100, 0.08)
    check("noch Zeit: malen", f._raster_vorbauen() > 0)
    f = bereit()
    A.ART._deferred_something = True
    check("sichtbare Seite unfertig und nichts gehalten: sie geht vor",
          f._raster_vorbauen() == 0)
    f.inp.held = ("k", "down", fm.time.monotonic() + 100, 0.08)
    check("    beim Halten wird vorbereitet", f._raster_vorbauen() > 0)
    A.ART._deferred_something = False

    print("Test 5: was nicht passt, wird nicht benutzt")

    def geholt(f, i):
        raus, echt = [], f._raster_vorbau_holen
        f._raster_vorbau_holen = lambda b: raus.append(echt(b)) or raus[-1]
        schritt(f, i)
        ist = bytes(f.fb.buf), bytes(f.fb.mm)
        return bool(raus and raus[-1]), voll(f) == ist

    f = bereit()
    f._raster_vorbauen()
    check("GEGENPROBE: passt", geholt(f, pro) == (True, True))
    f = bereit()
    schritt(f, pro)
    f._raster_vorbauen()
    check("andere Richtung", geholt(f, 0) == (False, True))
    f = bereit()
    f._raster_vorbauen()
    voll(f)
    check("dazwischen ein voller Aufbau", geholt(f, pro) == (False, True))
    f = bereit()
    f._raster_vorbauen()
    ziel = f._raster_vorbau_ziel()[0]
    gen, stand = f.fb.full_redraw_gen, f._raster_kopf_stand
    check("GEGENPROBE: gilt", f._raster_vorbau_gilt(ziel))
    f.fb.full_redraw_gen = gen + 1
    check("    nach einem vollen Aufbau nicht",
          not f._raster_vorbau_gilt(ziel))
    f.fb.full_redraw_gen = gen
    f._raster_kopf_stand = object()
    check("    mit anderem Kopf nicht", not f._raster_vorbau_gilt(ziel))
    f._raster_kopf_stand = stand
    f = bereit()
    f._raster_vorbauen()
    knoten = f.cats[f.cat_i][1]
    knoten["items"] = list(reversed(knoten["items"]))
    knoten.pop("_display_items_cache", None)
    check("andere Liste gleicher Laenge", geholt(f, pro) == (False, True))
    f = bereit()
    for name, tu in (("Suche", lambda: setattr(f, "_search_mode", True)),
                     ("Hauptseite", lambda: setattr(f, "page", 0)),
                     ("andere Kategorie",
                      lambda: setattr(f, "cat_i", f.cat_i + 1)),
                     ("Neuaufbau verlangt",
                      lambda: setattr(f, "_force_full_redraw", True))):
        merk = dict(f.__dict__)
        tu()
        check("%s: nichts vorbereiten" % name, f._raster_vorbauen() == 0
              and not f._raster_vorbau_offen())
        f.__dict__.clear()
        f.__dict__.update(merk)
    schritt(f, N - 1)
    f._last_scroll_dir = 1
    check("hinter der letzten Seite ist nichts", f._raster_vorbauen() == 0
          and f._raster_vorbau_ziel() is None)
    schritt(f, 0)
    f._last_scroll_dir = -1
    check("vor der ersten auch nicht", f._raster_vorbauen() == 0)
    open(S.RASTER_VORBAU_AUS_FLAG, "w").close()
    H._zwischenspeicher_leeren()
    f._last_scroll_dir = 1
    check("abgeschaltet", f._raster_vorbauen() == 0
          and not f._raster_vorbau_offen())
    os.remove(S.RASTER_VORBAU_AUS_FLAG)
    H._zwischenspeicher_leeren()
    check("    und wieder an", f._raster_vorbauen() > 0)

    print("Test 6: der sichtbare Puffer bleibt unberuehrt")
    for an in (True, False):
        sammler(an)
        f = bereit()
        vorher = f.fb.buf, bytes(f.fb.buf), bytes(f.fb.mm), f.fb.flip_gen
        fehler, echt_log = [], fm.LOG
        fm.LOG = lambda t: fehler.append(t)
        schritt(f, pro * ((N - 1) // pro - 1))
        vorher = f.fb.buf, bytes(f.fb.buf), bytes(f.fb.mm), f.fb.flip_gen
        k = f._raster_vorbauen()
        fm.LOG = echt_log
        check("halbe letzte Seite ohne Fehler", k == (N - 1) % pro + 1
              and not [t for t in fehler if "Rasterseite" in t], (k, fehler))
        check("Sammler %s" % ("an" if an else "aus"),
              f.fb.buf is vorher[0] and bytes(f.fb.buf) == vorher[1]
              and bytes(f.fb.mm) == vorher[2] and f.fb.flip_gen == vorher[3]
              and f._flip_spuren is None)
        f = bereit()
        vorher = f.fb.buf, bytes(f.fb.buf)

        def kaputt(*a):
            raise RuntimeError("x")
        f._kachel_zeichnen = kaputt
        check("    auch bei einem Fehler", f._raster_vorbauen() == 0
              and f.fb.buf is vorher[0] and bytes(f.fb.buf) == vorher[1]
              and f._raster_vorbau is None)
    sammler(True)

    print("Test 7: in der Hauptschleife")

    class Ende(Exception):
        pass

    def schleife(f, held, runden=4):
        warten = []

        def lesen(timeout=None, *a, **k):
            warten.append(timeout)
            if len(warten) > runden:
                raise Ende()
            return None
        f.inp.read_action = lesen
        f.inp.held = held
        f._last_input_time = fm.time.monotonic()
        try:
            f.next_action()
        except Ende:
            pass
        return warten
    f = bereit()
    w = schleife(f, ("k", "down", fm.time.monotonic() + 100, 0.08))
    check("gehalten: schnell wieder da", w[0] <= f.RASTER_VORBAU_TAKT, w)
    check("    und die Seite ist gemalt",
          len(f._raster_vorbau.fertig) == min(pro, N - pro))
    check("    danach wieder normal warten",
          w[2] is None or w[2] > f.RASTER_VORBAU_TAKT, w)
    f = bereit()
    schleife(f, None)
    check("nach einem einzelnen Druck auch",
          f._raster_vorbau is not None
          and len(f._raster_vorbau.fertig) == min(pro, N - pro))
finally:
    aufraeumen()

ende()
