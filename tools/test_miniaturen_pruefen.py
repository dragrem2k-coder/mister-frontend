#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen ueber CRT/HDMI hinweg und je Kategorie geprueft (Build 376).

NUTZER: "wenn ich zwischen CRT-Modus und HDMI-Modus wechsle, kann es
sein, dass die vorbereiteten Covers neu gemacht werden muessen? ...
das sollte schon auf der SD-Karte gespeichert werden, ausserdem habe
ich den Eindruck, dass nicht alle Kategorien beruecksichtigt werden -
das sollten wir einmal kontrollieren!"

GEPRUEFT WIRD:
  1. Der Schluessel haengt nicht mehr an der Nummer des USB-Laufwerks
     (usb0 und usb1 ergeben denselben), aber weiter an Groesse und
     Aenderungszeit. Andere Pfade behalten ihren Schluessel bitgenau.
  2. Was unter dem alten Schluessel liegt, wird umbenannt, nicht neu
     gerechnet - genau einmal, und eine vorhandene neue Datei bleibt.
  3. Die Grenze waechst mit dem Bedarf (bedarf.txt je Modus), mit 15 %
     Luft, nie unter THUMB_CACHE_MAX_FILES, nie ueber dem Deckel; die
     Verdraengung haelt sich daran.
  4. Beide Modi haben getrennte Ordner, und das Umschalten loescht
     nichts.
  5. miniaturen_bilanz(): je Kategorie Eintraege, Cover, fertig,
     fehlend - mit denselben Kaesten wie "Miniaturen vorbereiten".
     Nach einem Durchlauf fehlt nichts mehr, in KEINER Kategorie.
  6. Der Bildschirm: zeichnet in 320x240 und 1920x1080, B geht zurueck,
     A startet bei Fehlendem das Vorbereiten; Menuepunkt und Erklaerung
     sind da.

Ausfuehren:
    python3 tools/test_miniaturen_pruefen.py
"""
import hashlib
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.art as A                                       # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="mini_pruefen_")
_alt_base, _alt_dir = A.THUMB_CACHE_BASE, A.THUMB_CACHE_DIR
A.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")


def alt_schluessel(path, w, h):
    """Der Schluessel, wie ihn Build 375 gebildet hat."""
    st = A._quelldaten(path)
    if st is None:
        sig = "%s|%d|%d|%s%s" % (path, w, h, A.THUMB_ALGO_VERSION,
                                 A.verkleinern_modus_kuerzel())
    else:
        sig = "%s|%d|%d|%d|%.6f|%s%s" % (path, w, h, st[0], st[1],
                                         A.THUMB_ALGO_VERSION,
                                         A.verkleinern_modus_kuerzel())
    return hashlib.sha1(sig.encode("utf-8", "surrogateescape")).hexdigest()[:24]


def ablegen(key, inhalt=b"x"):
    p = A._thumb_cache_path(key)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


try:
    # -----------------------------------------------------------------
    print("Test 1: der Schluessel ohne Laufwerksnummer")
    # -----------------------------------------------------------------
    check("usb0 und usb3 werden gleich geschrieben",
          A._schluessel_pfad("/media/usb0/games/SNES/a.png")
          == A._schluessel_pfad("/media/usb3/games/SNES/a.png")
          == "/media/usb*/games/SNES/a.png")
    check("nur der Anfang: ein Ordner namens usb7 weiter hinten bleibt",
          A._schluessel_pfad("/media/fat/x/media/usb7/a.png")
          == "/media/fat/x/media/usb7/a.png"
          and A._schluessel_pfad("/media/usb12/x/usb1/a")
          == "/media/usb*/x/usb1/a"
          and A._schluessel_pfad("/media/usb0/media/usb7/a")
          == "/media/usb*/media/usb7/a")
    check("die SD-Karte und das NAS bleiben unveraendert",
          A._schluessel_pfad("/media/fat/games/SNES/a.png")
          == "/media/fat/games/SNES/a.png"
          and A._schluessel_pfad("/media/fat/cifs/games/a.png")
          == "/media/fat/cifs/games/a.png")
    A.quelldaten_vergessen()
    p_sd = "/media/fat/gibt/es/nicht.png"
    check("Pfade auf der Karte: Schluessel bitgenau wie bisher",
          A._thumb_cache_key(p_sd, 100, 120) == alt_schluessel(p_sd, 100, 120))
    A._quell_stat["/media/usb0/g/a.png"] = (1234, 100.5)
    A._quell_stat["/media/usb1/g/a.png"] = (1234, 100.5)
    A._quell_stat["/media/usb1/g/b.png"] = (999, 100.5)
    k0 = A._thumb_cache_key("/media/usb0/g/a.png", 80, 90)
    k1 = A._thumb_cache_key("/media/usb1/g/a.png", 80, 90)
    check("dasselbe Bild auf usb0 und usb1: derselbe Schluessel", k0 == k1)
    check("ein anderes Bild (andere Groesse) bleibt unterscheidbar",
          A._thumb_cache_key("/media/usb1/g/b.png", 80, 90) != k1)
    check("die Kastengroesse zaehlt weiter",
          A._thumb_cache_key("/media/usb0/g/a.png", 81, 90) != k0)

    # -----------------------------------------------------------------
    print()
    print("Test 2: alte Dateien werden umbenannt, nicht neu gerechnet")
    # -----------------------------------------------------------------
    A._umzug_gesehen.clear()
    A._quell_stat["/media/usb0/g/c.png"] = (555, 7.25)
    alt_k = alt_schluessel("/media/usb0/g/c.png", 50, 60)
    alt_p = ablegen(alt_k, b"MINIATUR")
    neu_k = A._thumb_cache_key("/media/usb0/g/c.png", 50, 60)
    neu_p = A._thumb_cache_path(neu_k)
    check("die alte Datei liegt jetzt unter dem neuen Schluessel",
          os.path.exists(neu_p) and not os.path.exists(alt_p)
          and open(neu_p, "rb").read() == b"MINIATUR")
    # Vorhandenes Neues wird nie ueberschrieben.
    A._umzug_gesehen.clear()
    A._quell_stat["/media/usb0/g/d.png"] = (556, 7.25)
    alt2 = ablegen(alt_schluessel("/media/usb0/g/d.png", 50, 60), b"ALT")
    neu2 = ablegen(A._schluessel_pfad("/media/usb0/g/d.png") and
                   hashlib.sha1(("/media/usb*/g/d.png|50|60|556|7.250000|%s%s"
                                 % (A.THUMB_ALGO_VERSION,
                                    A.verkleinern_modus_kuerzel())
                                 ).encode()).hexdigest()[:24], b"NEU")
    A._thumb_cache_key("/media/usb0/g/d.png", 50, 60)
    check("eine schon vorhandene neue Datei bleibt, die alte auch",
          open(neu2, "rb").read() == b"NEU" and os.path.exists(alt2))
    # Nur einmal je Sitzung nachsehen.
    zaehler = [0]
    _echt_exists = A.os.path.exists

    def _zaehlen(p):
        zaehler[0] += 1
        return _echt_exists(p)

    A.os.path.exists = _zaehlen
    try:
        for _ in range(5):
            A._thumb_cache_key("/media/usb0/g/d.png", 50, 60)
    finally:
        A.os.path.exists = _echt_exists
    check("im Zeichenweg nur einmal je Bild nachgesehen", zaehler[0] == 0,
          zaehler[0])

    # -----------------------------------------------------------------
    print()
    print("Test 3: die Grenze waechst mit der Sammlung")
    # -----------------------------------------------------------------
    A._bedarf_je_ordner.clear()
    check("ohne Bedarf: die feste Grenze",
          A.thumb_cache_grenze() == A.THUMB_CACHE_MAX_FILES)
    g = A.thumb_cache_bedarf_setzen(196000)
    check("Bedarf 196000 (28000 Cover x 7 Kaesten): Grenze 225400",
          g == 225400 and A.thumb_cache_grenze() == 225400, g)
    A._bedarf_je_ordner.clear()
    check("bedarf.txt liegt im Ordner und wird wieder gelesen",
          A.thumb_cache_grenze() == 225400
          and open(os.path.join(A.THUMB_CACHE_DIR, "bedarf.txt")).read()
          == "196000\n")
    check("kleiner Bedarf: nie unter der festen Grenze",
          A.thumb_cache_bedarf_setzen(1000) == A.THUMB_CACHE_MAX_FILES)
    check("riesiger Bedarf: nie ueber dem Deckel",
          A.thumb_cache_bedarf_setzen(10 ** 7) == A.THUMB_CACHE_DECKEL)
    check("der Stand meldet die gewachsene Grenze",
          A.thumb_cache_stand()[1] == A.THUMB_CACHE_DECKEL)
    # Verdraengung gegen die gewachsene Grenze
    _max = A.THUMB_CACHE_MAX_FILES
    A.THUMB_CACHE_MAX_FILES = 8
    A.thumb_cache_bedarf_setzen(20)            # -> Grenze 23
    shutil.rmtree(A.THUMB_CACHE_DIR)
    for i in range(20):
        ablegen("%024x" % (i * 7919 + 1))
    A._thumb_cache_anzahl = None
    A._thumb_cache_evict_if_needed()
    check("20 Dateien bei Grenze 23: nichts verdraengt",
          len(A.thumb_cache_namen()) == 20)
    A.thumb_cache_bedarf_setzen(0)             # -> wieder 8
    A._thumb_cache_anzahl = None
    A._thumb_cache_evict_if_needed()
    check("ohne Bedarf wieder die feste Grenze: auf 90 % verdraengt",
          len(A.thumb_cache_namen()) == int(8 * 0.9),
          len(A.thumb_cache_namen()))
    A.THUMB_CACHE_MAX_FILES = _max
    A._bedarf_je_ordner.clear()
    try:
        os.remove(os.path.join(A.THUMB_CACHE_DIR, "bedarf.txt"))
    except OSError:
        pass
    check("das Leeren eines Modus laesst bedarf.txt stehen (nur .art)",
          "bedarf.txt" not in open(A.__file__, encoding="utf-8").read()
          .split("def thumb_cache_leeren")[1].split("def ")[0])

    # -----------------------------------------------------------------
    print()
    print("Test 4: CRT und HDMI liegen getrennt, Umschalten loescht nichts")
    # -----------------------------------------------------------------
    shutil.rmtree(A.THUMB_CACHE_BASE, ignore_errors=True)
    A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")
    ablegen("a" * 24)
    A.thumb_cache_modus_setzen(False)
    ablegen("b" * 24)
    A.thumb_cache_modus_setzen(True)
    hd = A.thumb_cache_namen()
    A.thumb_cache_modus_setzen(False)
    sd = A.thumb_cache_namen()
    A.thumb_cache_modus_setzen(True)
    check("HDMI und CRT je mit ihrer Datei, nach zweimal Umschalten",
          hd == {"a" * 24} and sd == {"b" * 24}, (hd, sd))

    # -----------------------------------------------------------------
    print()
    print("Test 5: die Bilanz je Kategorie")
    # -----------------------------------------------------------------
    for b_, h_ in ((1920, 1080), (320, 240)):
        H.set_screen(b_, h_)
        A.thumb_cache_modus_setzen(h_ >= 720)
        shutil.rmtree(A.THUMB_CACHE_DIR, ignore_errors=True)
        fe = H.make_frontend(page=0)
        # Drei Kategorien: eine mit Covern (auch im Unterordner), eine
        # ohne, und das System-Menue, das nicht mitzaehlt.
        sk0 = fe.cats[0][2]
        n_mit = {"items": [("Alpha", "game", ("/r/a", ".x", sk0, None,
                                              None)),
                           ("Beta", "game", ("/r/b", ".x", sk0, None, None))],
                 "folders": {"Ordner": {"items": [
                     ("Gamma", "game", ("/r/c", ".x", sk0, None, None))],
                     "folders": {}}}}
        n_ohne = {"items": [("Delta", "game", ("/r/d", ".x", "NES", None,
                                               None))], "folders": {}}
        fe.cats = [("Mit Covern (3)", n_mit, sk0),
                   ("Ohne", n_ohne, "NES"),
                   ("System", {"items": [("X", "sys", None)],
                               "folders": {}}, None)]

        def _cover(it, sk, geo, _fe=fe):
            if sk != sk0:
                return None
            name = it[2] if it[1] == "folder" else it[0]
            if name.startswith("Ordner"):
                return None
            return ("/cover/%s.png" % name,) + tuple(geo[1:3] if geo[0]
                                                    == "fest" else geo[:2])

        fe.cover_pfad_und_kasten = _cover
        # Build 483: gefragt wird vorher, ob es das Cover gibt
        fe.cover_quelle = lambda sk, name: "/cover/%s.png" % name
        kaesten = len(set(
            (g[1:3] if g[0] == "fest" else g[:2])
            for g in fe.vorbereitungs_kaesten(fe._vorbereitung_geo())))
        z = fe.miniaturen_bilanz()
        check("%dx%d: zwei Kategorien, System zaehlt nicht" % (b_, h_),
              z is not None and [r[0] for r in z] == ["Mit Covern", "Ohne"],
              z)
        if z:
            check("%dx%d: Eintraege mit Ordnerzeile, Cover, alle fehlen"
                  % (b_, h_),
                  z[0][1:] == (4, 3, 0, 3 * kaesten)
                  and z[1][1:] == (1, 0, 0, 0), (z, kaesten))
        # Einen Teil ablegen - die Bilanz sieht genau den.
        ablegen(fm._thumb_cache_key("/cover/Alpha.png",
                                    *(_cover(("Alpha", "game"), sk0,
                                             fe._vorbereitung_geo())[1:])))
        z2 = fe.miniaturen_bilanz()
        check("%dx%d: eine abgelegte Miniatur zaehlt als fertig" % (b_, h_),
              z2[0][3] == 1 and z2[0][4] == 3 * kaesten - 1, z2[0])
        # Abbruch ueber den Fortschritt
        check("%dx%d: Abbruch liefert None" % (b_, h_),
              fe.miniaturen_bilanz(lambda k, n, name: True) is None)

    # Der echte Durchlauf und die Bilanz zaehlen dasselbe: nach
    # "Miniaturen vorbereiten" fehlt in keiner Kategorie etwas.
    H.set_screen(1920, 1080)
    A.thumb_cache_modus_setzen(True)
    shutil.rmtree(A.THUMB_CACHE_DIR, ignore_errors=True)
    fe = H.make_frontend(page=0)
    fe.cats = [("Mit Covern", n_mit, sk0), ("Ohne", n_ohne, "NES")]
    fe.cover_pfad_und_kasten = _cover
    fe.cover_quelle = lambda sk, name: "/cover/%s.png" % name
    gerechnet = []

    def _mehrfach(pfad, kaesten_):
        for bw, bh in kaesten_:
            ablegen(fm._thumb_cache_key(pfad, bw, bh))
            gerechnet.append((pfad, bw, bh))
            yield "fertig"

    class _EinKern(object):
        def start(self):
            return False

        def frei(self):
            return True

        def beenden(self):
            pass

    _alt_m, _alt_k = fm.prewarm_thumb_mehrfach, fm.Doppelkern
    fm.prewarm_thumb_mehrfach = _mehrfach
    fm.Doppelkern = _EinKern
    fe.kategorie_logo_auftraege = lambda: []
    fe.build_categories = lambda *a, **k: None
    try:
        fe._thumb_prewarm_durchlauf()
    finally:
        fm.prewarm_thumb_mehrfach, fm.Doppelkern = _alt_m, _alt_k
    z3 = fe.miniaturen_bilanz()
    check("nach dem Vorbereiten fehlt in keiner Kategorie etwas",
          gerechnet and all(r[4] == 0 for r in z3)
          and z3[0][3] == len(gerechnet), (z3, len(gerechnet)))
    check("der Durchlauf hat den Bedarf vermerkt",
          A._bedarf_lesen(A.THUMB_CACHE_DIR) == len(gerechnet))

    # -----------------------------------------------------------------
    print()
    print("Test 6: der Bildschirm")
    # -----------------------------------------------------------------

    class Skript(object):
        def __init__(self, echt, tasten):
            self.echt = echt
            self.tasten = list(tasten)

        def __getattr__(self, n):
            return getattr(self.echt, n)

        def read_action(self, timeout=None):
            if timeout == 0:
                return None
            return self.tasten.pop(0) if self.tasten else "back"

    for b_, h_ in ((320, 240), (1920, 1080)):
        H.set_screen(b_, h_)
        A.thumb_cache_modus_setzen(h_ >= 720)
        shutil.rmtree(A.THUMB_CACHE_DIR, ignore_errors=True)
        fe = H.make_frontend(page=0)
        fe.cats = [("Mit Covern", n_mit, sk0), ("Ohne", n_ohne, "NES")]
        fe.cover_pfad_und_kasten = _cover
        fe.cover_quelle = lambda sk, name: "/cover/%s.png" % name
        laeufe = []
        fe.run_thumb_prewarm_all = lambda: laeufe.append(1)
        fe.inp = Skript(fe.inp, ["down", "up", "ok", "back"])
        try:
            fe.miniaturen_pruefen_bildschirm()
            ok_ = True
        except Exception as e_:                          # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok_ = e_
        check("%dx%d: zeichnet, blaettert, A bereitet vor, B zurueck"
              % (b_, h_), ok_ is True and laeufe == [1], (ok_, laeufe))
    import fe.menu as M
    import fe.system_texte as ST
    mq = open(M.__file__, encoding="utf-8").read()
    check("Menuepunkt direkt unter 'Miniaturen vorbereiten'",
          mq.index('"thumb_pruefen"') > mq.index('"thumb_prewarm"')
          and mq.index('"thumb_pruefen"') < mq.index('"thumb_auftrag"'))
    e = ST.erklaerung_zu("thumb_pruefen")
    check("mit Erklaerung (40-420 Zeichen)",
          e and 40 <= len(e[1]["text"]) <= 420)
    check("im Frontend angebunden",
          'kind == "thumb_pruefen"' in open(H.FRONTEND_PY,
                                            encoding="utf-8").read())
finally:
    shutil.rmtree(TMP, ignore_errors=True)
    A.THUMB_CACHE_BASE, A.THUMB_CACHE_DIR = _alt_base, _alt_dir

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
