#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 455: der Gruss am 24. und 31.12. ueberdeckt nichts.

BEFUND: auf der Roehre (320x240) lief "* Frohe Weihnachten! *" quer durch
das Wort "MiSTer". Aufgefallen beim Erzeugen der Bilder fuer 5.4 - am 24.12.
"""
import os
import sys
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.seasonal as SA                                        # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


def kopf(b, h, gruss):
    """Alle Texte im Kopf der Hauptseite als {Text: Rechteck}."""
    H.set_screen(b, h)
    fm.seasonal_decoration = lambda: (gruss, (210, 70, 70)) if gruss \
        else None
    fe = H.make_frontend(page=0)
    fe.ansicht_haupt_setzen("liste")
    fe._force_full_redraw = True
    raus = {}
    echt = type(fe.fb).text

    def text(self, x, y, s, scale=1, *a, **k):
        if str(s).strip():
            raus[str(s)] = (x, y, x + len(str(s)) * 8 * scale,
                            y + 8 * scale)
        return echt(self, x, y, s, scale, *a, **k)
    type(fe.fb).text = text
    try:
        fe.draw()
    finally:
        type(fe.fb).text = echt
    unten = fe.layout_cats()["y0"]
    return dict((s, r) for s, r in raus.items() if r[1] < unten), b


def ueberdeckt(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


GRUESSE = [fm.t("seasonal_xmas"), fm.t("seasonal_nye"),
           "* Merry Christmas! *"]
GROESSEN = ((320, 240), (352, 240), (640, 240), (640, 480), (720, 480),
            (1280, 720), (1920, 1080), (1080, 1920))
gezeigt = {}
for b, h in GROESSEN:
    schlecht = []
    for g in GRUESSE:
        texte, breite = kopf(b, h, g)
        r = texte.get(g)
        gezeigt[(b, h)] = r is not None
        if r is None:
            continue
        if r[0] < 0 or r[2] > breite:
            schlecht.append((g, "ausserhalb"))
        schlecht += [(g, s) for s, q in texte.items()
                     if s != g and ueberdeckt(r, q)]
    check("%dx%d: ueberdeckt nichts" % (b, h), not schlecht, schlecht)
check("Roehre und Full HD zeigen ihn auch",
      gezeigt[(320, 240)] and gezeigt[(1920, 1080)], gezeigt)
_lt = time.localtime
tage = {}
for monat, tag in ((12, 24), (12, 31), (12, 25), (6, 24)):
    SA.time.localtime = lambda *a: time.struct_time(
        (2026, monat, tag, 12, 0, 0, 0, 1, 0))
    tage[(monat, tag)] = SA.seasonal_decoration() is not None
SA.time.localtime = _lt
check("nur am 24. und 31.12.", tage == {
    (12, 24): True, (12, 31): True, (12, 25): False, (6, 24): False}, tage)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
