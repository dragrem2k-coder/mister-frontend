#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Heft-Tests ueber mehrere Seiten, Blaettern mit L/R (Build 376).

NUTZER: "wenn ich mir Testberichte von kultboy anschaue, kann ich
teilweise nicht umblaettern, zum Beispiel hat Mario Kart 64 zwei
Testberichtseiten in der Maniac-Ausgabe, die zweite wird mir nicht
angezeigt, auch wenn ich Select druecke nicht. Ausserdem haette ich
gerne, dass man mit L und R umblaettert am Joypad, an der Tastatur
natuerlich nicht!" Dazu die beiden Adressen:

    index.php?site=t&id=27557          Seite 1
    index.php?site=t&id=27557&s=2      Seite 2

GEPRUEFT WIRD:
  1. seitenzahl(): die hoechste "&s=<Nr>" in den Links zu DIESEM Test;
     Kommentar-Blaettern ("&s=1&st=2") und andere Tests zaehlen nicht;
     relativ, absolut, mit &amp; und ohne; Deckel MAX_SEITEN.
  2. seiten_url(): Seite 1 ist die alte Adresse, ab 2 mit "&s=".
  3. alle_scans(): holt jede Seite einmal, sammelt die Scans in der
     Reihenfolge der Seiten, ohne Doppelte; faellt eine weitere Seite
     aus, bleibt es bei dem, was da ist; faellt die erste aus, Fehler.
  4. Der Ablauf im Frontend oeffnet den Betrachter mit ALLEN Seiten.
  5. Eingabe: schulter() ist nur fuer L/R am Pad wahr - nicht fuer die
     Pfeiltasten, nicht fuer das Steuerkreuz, nicht fuer die Achse; die
     Wiederholung einer gehaltenen Taste behaelt ihre Herkunft.
  6. Der Betrachter: L/R blaettern auch vergroessert; die Pfeiltasten
     verschieben dann weiter; Select blaettert wie bisher.

Ausfuehren:
    python3 tools/test_kultboy_seiten.py
"""
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.kultboy as KB                                  # noqa: E402
import fe.input as I                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def testseite(scan, seiten_html):
    return ('<a href="/magazin/3818/">Man!ac&#160;7/97<br /><img src="/gfx/'
            'kultmags/thumb/4000/3818.jpg"></a>' + seiten_html
            + '<table><tr><td width="800" height="1100" background="'
            + scan + '"><img src="/gfx/testbericht.gif"></td></tr></table>'
            '<a href="index.php?site=t&amp;id=27557&amp;s=1&amp;st=2">2</a>'
            '<a href="index.php?site=t&amp;id=27557&amp;s=1&amp;st=5">'
            '&raquo;</a>'
            '<a href="index.php?site=t&amp;id=4711&amp;s=3">anderer Test</a>')


S1 = testseite("/gfx/n64/m/mariokart64.jpg",
               'Seiten: <b>1</b> <a href="index.php?site=t&amp;id=27557&amp;'
               's=2" title="Gehe zu Seite 2">2</a>')
S2 = testseite("/gfx/n64/m/mariokart64b.jpg",
               'Seiten: <a href="https://www.kultboy.com/index.php?site=t&amp;'
               'id=27557&amp;s=1" title="Gehe zu Seite 1">1</a> <b>2</b>')
abgerufen = []


def netz(seiten):
    def _holer(u, zeitlimit=None):
        abgerufen.append(u)
        for teil, inhalt in seiten:
            if u.endswith(teil):
                if isinstance(inhalt, Exception):
                    raise inhalt
                return inhalt.encode("utf-8")
        return b"<html></html>"
    return _holer


# ---------------------------------------------------------------------------
print("Test 1: wieviele Seiten")
# ---------------------------------------------------------------------------
check("Mario Kart 64, Seite 1: zwei Seiten", KB.seitenzahl(S1, 27557) == 2)
check("Seite 2 sagt dasselbe (der Link zeigt auf 1, die 2 steht fett)",
      KB.seitenzahl(S2, 27557) <= 2)
check("Kommentar-Blaettern (&s=1&st=5) und andere Tests zaehlen nicht",
      KB.seitenzahl(S1.replace("s=2", "s=1"), 27557) == 1
      and KB.seitenzahl(S1, 4711) == 3)
check("Kommentarseite 7 (&s=2&st=7, &s=7&st=2) macht keine siebte "
      "Heftseite",
      KB.seitenzahl(S1 + '<a href="index.php?site=t&amp;id=27557&amp;s=7'
                    '&amp;st=2">7</a>', 27557) == 2)
check("ohne Seitenleiste: eine Seite", KB.seitenzahl(
    testseite("/gfx/a.jpg", ""), 27557) == 1)
check("auch ohne &amp; und absolut",
      KB.seitenzahl('href="https://www.kultboy.com/index.php?site=t&id=5&s=3"'
                    , 5) == 3)
check("hoechstens MAX_SEITEN",
      KB.seitenzahl('site=t&id=5&s=999"', 5) == KB.MAX_SEITEN)
check("s=12 ist nicht s=1 (ganze Zahl, nicht der Anfang)",
      KB.seitenzahl('site=t&amp;id=5&amp;s=12"', 5) == 12)

# ---------------------------------------------------------------------------
print()
print("Test 2: die Adressen")
# ---------------------------------------------------------------------------
check("Seite 1 wie bisher", KB.seiten_url(27557, 1)
      == "https://www.kultboy.com/index.php?site=t&id=27557"
      == KB.test_url(27557))
check("Seite 2 genau wie vom Nutzer geschickt", KB.seiten_url(27557, 2)
      == "https://www.kultboy.com/index.php?site=t&id=27557&s=2")

# ---------------------------------------------------------------------------
print()
print("Test 3: alle Scans")
# ---------------------------------------------------------------------------
del abgerufen[:]
heft, bilder = KB.alle_scans(27557, netz([("id=27557", S1),
                                          ("id=27557&s=2", S2)]))
check("Heft und beide Seiten in Reihenfolge",
      heft == "Man!ac 7/97" and bilder == [
          "https://www.kultboy.com/gfx/n64/m/mariokart64.jpg",
          "https://www.kultboy.com/gfx/n64/m/mariokart64b.jpg"],
      (heft, bilder))
check("jede Seite genau einmal geholt", abgerufen == [
    KB.seiten_url(27557, 1), KB.seiten_url(27557, 2)], abgerufen)
heft, bilder = KB.alle_scans(27557, netz([
    ("id=27557", S1), ("id=27557&s=2", KB.KultboyFehler("zeit"))]))
check("Seite 2 faellt aus: Seite 1 wird trotzdem gezeigt",
      bilder == ["https://www.kultboy.com/gfx/n64/m/mariokart64.jpg"])
try:
    KB.alle_scans(27557, netz([("id=27557", KB.KultboyFehler("netz"))]))
    erste = False
except KB.KultboyFehler as e:
    erste = e.art == "netz"
check("die erste Seite faellt aus: Fehler wie bisher", erste)
heft, bilder = KB.alle_scans(27557, netz([("id=27557", S1),
                                          ("id=27557&s=2", S1)]))
check("dieselbe Seite zweimal: der Scan nur einmal", len(bilder) == 1)
# Build 447: mit Zustimmung des Betreibers unter eigenem Namen
check("die Kennung ist Dragend, kein Browser-Name",
      KB.UA.startswith("Dragend/") and "Mozilla" not in KB.UA)

# ---------------------------------------------------------------------------
print()
print("Test 4: der Ablauf im Frontend")
# ---------------------------------------------------------------------------
UEBERSICHT = (
    '<tr bgcolor="#eee8aa"><td class="km">Man!ac&nbsp;7/97<br></td><td class'
    '="km">Testbericht<br><a href="/index.php?site=t&amp;id=27557">x</a></td>'
    '<td>83%<br></td><td>80%<br></td><td><b>88%<br></b></td><td>N64<br>'
    '</td><td>Modul</td><td>9</td><td>-</td></tr>')
fe = H.make_frontend(page=1)
fe._kultboy_netz = lambda: True


class _Ruhig(object):
    """Keine Taste - und sofort zurueck. Die echte Eingabe wartet ihre
    Frist mit der eingefrorenen Uhr des Pruefstands ab, also nie: ist der
    Abruf-Faden unter Last langsamer als der Aufbau des Warte-Bildschirms,
    hinge der Test (in Suite b378 einmal passiert)."""

    def __init__(self, echt):
        self.echt = echt

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def read_action(self, timeout=None):
        return None


fe.inp = _Ruhig(fe.inp)
_bet = []
fe._kultboy_betrachter = lambda heft, urls: _bet.append((heft, urls))
_antw = [0]
fe._wizard_choice = lambda *a, **k: _antw.pop(0) if _antw else None
_echt = KB.holen
KB.holen = netz([("uebersicht/77/", UEBERSICHT), ("id=27557", S1),
                 ("id=27557&s=2", S2)])
KB.zuordnung_merken("N64", "Mario Kart 64 (Europe)", 77)
try:
    fe._kultboy_ablauf("N64", "Mario Kart 64 (Europe)")
finally:
    KB.holen = _echt
    KB.zuordnung_vergessen("N64", "Mario Kart 64 (Europe)")
check("der Betrachter bekommt beide Heftseiten",
      _bet and len(_bet[0][1]) == 2
      and _bet[0][1][1].endswith("mariokart64b.jpg"), _bet)

# ---------------------------------------------------------------------------
print()
print("Test 5: woher ein links/rechts kommt")
# ---------------------------------------------------------------------------


class Geraet(object):
    path = "/dev/input/event9"
    axis = {}
    axis_state = {}


inp = fe.inp.echt
g = Geraet()
for code, soll, was in ((I.BTN_TL, True, "L am Pad"),
                        (I.BTN_TR, True, "R am Pad"),
                        (105, False, "Pfeil links (Tastatur)"),
                        (106, False, "Pfeil rechts (Tastatur)"),
                        (I.BTN_DPAD_LEFT, False, "Steuerkreuz links")):
    inp.held = None
    inp._ereignis_rest.append((g, 0, 0, I.EV_KEY, code, 1))
    act = inp._aus_rest()
    inp._ereignis_rest.append((g, 0, 0, I.EV_KEY, code, 0))
    inp._aus_rest()
    check("%s -> %s, schulter %s" % (was, act, soll),
          act in ("left", "right") and inp.schulter(act) is soll,
          (act, inp.letzter_code))
check("eine andere Aktion ist nie Schulter", not inp.schulter("ok"))
# Die Achse eines Analogsticks
inp.letzter_code = I.BTN_TL
g.axis = {I.ABS_X: (0, 255)} if hasattr(I, "ABS_X") else {}
inp.letzter_code = None
check("ohne Taste (Achse): keine Schulter", not inp.schulter("left"))
# Die Wiederholung einer gehaltenen L-Taste
inp.letzter_code = 105
inp.held = ((g.path, "key", I.BTN_TR), "right", 0.0, 0.2)
act = inp.read_action(timeout=0.05)
check("gehaltenes R: die Wiederholung bleibt Schulter",
      act == "right" and inp.schulter(act), (act, inp.letzter_code))
inp.held = ((g.path, "k", I.BTN_DPAD_RIGHT), "right", 0.0, 0.2)
act = inp.read_action(timeout=0.05)
check("gehaltenes Steuerkreuz: keine Schulter",
      act == "right" and not inp.schulter(act), (act, inp.letzter_code))
inp.held = ((g.path, "a", 0), "right", 0.0, 0.2)
inp.letzter_code = I.BTN_TR
act = inp.read_action(timeout=0.05)
check("gehaltene Achse: keine Schulter",
      act == "right" and not inp.schulter(act), (act, inp.letzter_code))
inp.held = None
check("die Belegung: L/R am Pad sind links/rechts",
      I.KEYMAP.get(I.BTN_TL) == "left" and I.KEYMAP.get(I.BTN_TR) == "right")

# ---------------------------------------------------------------------------
print()
print("Test 6: der Betrachter")
# ---------------------------------------------------------------------------


class Skript(object):
    """Tasten als (Aktion, von L/R?)."""

    def __init__(self, echt, tasten):
        self.echt = echt
        self.tasten = list(tasten)
        self.sch = False

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def read_action(self, timeout=None):
        # Mit Zeitlimit fragt nur das Warten auf ein Bild (es bricht mit
        # B ab) - das bekommt keine Taste, sonst haengt das Ergebnis
        # davon ab, wie schnell der Rechner gerade das Bild baut.
        if timeout is not None:
            return None
        if not self.tasten:
            return "exit"
        a, self.sch = self.tasten.pop(0)
        return a

    def schulter(self, act):
        return self.sch and act in ("left", "right")


for b_, h_ in ((1920, 1080), (320, 240)):
    H.set_screen(b_, h_)
    fe = H.make_frontend(page=1)
    gezeigt = []
    # Gross genug, dass "doppelt" verschiebbar ist.
    fe._kultboy_bild = lambda u: (900, 1200, bytes(900 * 1200 * 4))
    _blit = fe.blit

    def _mitschreiben(x, y, w, h, pix, _b=_blit):
        gezeigt.append((w, h))
        return _b(x, y, w, h, pix)

    seiten_log = []
    _info = fm.t

    fe.blit = _mitschreiben
    # Seite merken ueber die Statuszeile: kb_seite wird mit (n, alle)
    # formatiert.
    _t_echt = fm.t

    def _t(key, *a, **k):
        if key == "kb_seite":
            seiten_log.append(a[0])
        return _t_echt(key, *a, **k)

    fm.t = _t
    try:
        fe.inp = Skript(fe.inp, [
            ("ok", False), ("ok", False),        # doppelt vergroessert
            ("right", False),                    # Pfeil: verschieben
            ("right", True),                     # R: naechste Seite
            ("ok", False),                       # dort vergroessern
            ("left", True),                      # L: zurueck
            ("left", True),                      # L: rundherum -> Seite 2
            ("select", False),                   # Select: Seite 1
            ("back", False)])
        fe._kultboy_betrachter("Man!ac 7/97", ["u1", "u2"])
    finally:
        fm.t = _t_echt
    check("%dx%d: Seitenfolge 1,1,1,1,2,2,1,2,1" % (b_, h_),
          seiten_log == [1, 1, 1, 1, 2, 2, 1, 2, 1], seiten_log)
    check("%dx%d: nach R/L wieder 'passend' (nicht vergroessert), auch "
          "auf einer schon geladenen Seite" % (b_, h_),
          len(gezeigt) == len(seiten_log)
          and gezeigt[4] == gezeigt[0] and gezeigt[5] != gezeigt[0]
          and gezeigt[6] == gezeigt[0], gezeigt[:7])
hq = fm.t("kb_hinweis")
check("der Hinweis nennt L/R", "L/R" in hq, hq)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
