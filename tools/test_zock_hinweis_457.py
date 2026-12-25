#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 457: beim Zufalls-Zock lag auf der Roehre der Hinweis auf "Zurueck".

Der Hinweis unten bricht auf 320x240 auf zwei Zeilen um, der Platz darueber
war mit einer gerechnet. Geprueft wird mit den echten Zeichenaufrufen: keine
Zeile liegt auf einer anderen, alles ist im Bild - bei jedem Rand, in beiden
Sprachen, in der Auswahl und auf der Startseite. Und auf HDMI aendert sich
nichts.

Ausfuehren:
    python3 tools/test_zock_hinweis_457.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                        # noqa: E402
import fe.translations as TR                                # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


class Ende(BaseException):
    pass


POOL = [("Ein ziemlich langer Spieltitel Nummer %d" % i, "SNES",
         ("/f/%d.sfc" % i, ".sfc", "SNES", None, None)) for i in range(9)]


def texte(breite, hoehe, sprache, rand, seite):
    """Alles, was die Seite beim letzten Bild geschrieben hat."""
    H.set_screen(breite, hoehe)
    f = H.make_frontend(1)
    TR.CURRENT_LANG = sprache     # nicht set_language(): das schreibt
    fm.OVERSCAN_X, fm.OVERSCAN_Y = rand
    f._attract_games_pool = lambda: list(POOL)
    # ein Cover, das seinen Kasten ganz fuellt - der engste Fall
    f.cover_quelle = lambda *a, **k: "cover"
    fm.ART.get_scaled = lambda p, w, h, *a, **k: (w, h, None)
    f.blit = lambda x, y, w, h, pix: bild.append((x, y, w, h, "<cover>"))
    fm.load_ziehung_spannung = lambda: 0
    fm.zufallszock_load_played = lambda: (set(), None)
    fm.ZA.laden = lambda *a, **k: None
    bild, echt_text, echt_clear = [], f.fb.text, f.fb.clear

    def text(x, y, s, scale=1, *a, **k):
        bild.append((x, y, len(s) * 8 * scale, 8 * scale, s))
        return echt_text(x, y, s, scale, *a, **k)

    def clear(*a, **k):
        del bild[:]
        return echt_clear(*a, **k)

    def lesen(timeout=None):
        raise Ende()
    f.fb.text, f.fb.clear, f.inp.read_action = text, clear, lesen
    try:
        if seite == "auswahl":
            f.draw_zufallszock_screen()
        else:
            f._zufallszock_start_screen(
                ("SNES", "Ein ziemlich langer Spieltitel",
                 "Action, Adventure und Rollenspiel", "123",
                 "/f/1.sfc", 1.0))
    except Ende:
        pass
    return list(bild), f


def ueberlappt(bild):
    raus = []
    for i, (x, y, w, h, s) in enumerate(bild):
        for (x2, y2, w2, h2, s2) in bild[i + 1:]:
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h:
                raus.append((s, s2))
    return raus


# Der Titel steht ganz da, auch wenn er umbrochen wird
bild, f = texte(320, 240, "de", (6, 6), "start")
alles = " ".join(s for *_r, s in bild)
check("Roehre: der umbrochene Titel ist vollstaendig",
      "Ein ziemlich langer Spieltitel" in alles.replace("  ", " "), alles[:90])

RAENDER = [(r, r) for r in range(0, 11)] + [(5, 8), (8, 3)]
for sprache in ("de", "en"):
    for seite in ("auswahl", "start"):
        for (b, h) in ((320, 240), (640, 480), (1280, 720), (1920, 1080)):
            schlecht, draussen, fehlt = [], [], []
            for rand in RAENDER:
                bild, f = texte(b, h, sprache, rand, seite)
                zurueck = fm.t("zufallszock_option_back")
                if ueberlappt(bild):
                    schlecht.append((rand, ueberlappt(bild)[0]))
                if any(y + hh > h or y < 0 or (s == "<cover>" and x + ww > b)
                       for x, y, ww, hh, s in bild):
                    draussen.append(rand)
                if not any(s.strip("> ") == zurueck for *_r, s in bild):
                    fehlt.append(rand)
            wo = "%s %s %dx%d" % (sprache, seite, b, h)
            check(wo + ": keine Zeile auf einer anderen", not schlecht,
                  str(schlecht[:2]) if schlecht else "")
            check(wo + ": alles im Bild", not draussen, str(draussen or ""))
            check(wo + ": Zurueck steht da", not fehlt, str(fehlt or ""))

# Eine Zeile Hinweis: genau die Grenze von frueher
H.set_screen(1920, 1080)
f = H.make_frontend(1)
for sprache in ("de", "en"):
    TR.CURRENT_LANG = sprache     # nicht set_language(): das schreibt
    check("HDMI %s: Hinweis einzeilig" % sprache,
          len(f._hinweis_zeilen(fm.t("zufallszock_hint"), 2)) == 1
          and len(f._hinweis_zeilen(fm.t("zufallszock_drawing"), 2)) == 1)
    check("HDMI %s: Grenze unveraendert" % sprache,
          f._zock_unten(1080, 54, 3, 2) == 1080 - 54 - 8 * 2 - 6 * 3)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("ALLES GRUEN")
