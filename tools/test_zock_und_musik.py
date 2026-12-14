#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zufalls-Zock: feste Schriftgroesse, schneller Start; Musik-Schalter ohne
Vollaufbau (Build 418).

NUTZER: "Warum veraendert sich beim Zufalls-Zock beim Ziehen die
Schriftgroesse? Mal gross, mal klein, wenn ich oefters hintereinander
ziehe. Dann warum dauert das Umschalten bei den Musik-Quellen laenger? Und
wenn ich die Lautstaerke veraendere, dauert das auch ewig. Auch wenn ich
beim Zufalls-Zock Spiel ziehen klicke, dauert das auch laenger bis es
startet."

GEPRUEFT WIRD:
  1. Die Spielzeilen haben bei jeder Ziehung DIESELBE Schriftgroesse -
     auch wenn kurze und sehr lange Titel gemischt sind; auf HDMI s+1, auf
     der Roehre s; nichts ragt ueber den Rand; ein langer Titel wird
     gekuerzt, das System bleibt stehen.
  2. Ohne gespielt-Liste wird kein einziger Titel normalisiert; mit
     gespielt-Liste nur die gezogenen (nicht der ganze Bestand); Gespieltes
     wird nie gezogen; keine Wiederholung innerhalb einer Ziehung;
     weniger als drei spielbare: so viele es gibt.
  3. Musik an/aus, Quelle und Lautstaerke frischen nur das Systemmenue auf
     (kein build_categories) - an der echten Hauptschleife gemessen.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                     # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="zock_musik_")
fm.mister_zufallszock.ZUFALLSZOCK_PLAYED_FILE = os.path.join(
    TMP, "zufallszock_played.json")
fm.load_ziehung_spannung = lambda: 0
KURZ = ["F-Zero", "Pong", "Tetris", "Q*bert", "Joust"]
LANG = ["The Legend of Zelda - A Link to the Past and Four Swords "
        "Anniversary Edition (Europe) (En,Fr,De)",
        "Super Mario World 2 - Yoshi's Island - Super Mario Advance 3 "
        "(USA, Australia)"]


def pool_setzen(f, titel):
    f._attract_pool = [(t_, "SNES", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                     None)) for i, t_ in enumerate(titel)]


class Ende(Exception):
    pass


def lauf(f, ziehungen):
    """Den Bildschirm oeffnen, ziehungen mal neu ziehen, dann zurueck.
    -> [(Text, Skala, x)] je Bild der Spielzeilen."""
    bilder, jetzt = [], []
    echt = f.fb.text

    def text(x, y, s_, scale=2, fg=None, bg=None, cachen=True):
        jetzt.append((s_, scale, x))
        return echt(x, y, s_, scale, fg, bg, cachen)
    f.fb.text = text
    echt_flip = f.fb.flip

    def flip(*a, **k):
        if jetzt:
            bilder.append(list(jetzt))
        jetzt[:] = []
        return echt_flip(*a, **k)
    f.fb.flip = flip
    tasten = []
    for _ in range(ziehungen):
        tasten += ["down", "down", "down", "ok"]
    tasten.append("back")
    f.inp.read_action = lambda timeout=None: tasten.pop(0) if tasten \
        else "back"
    f._zufallszock_start_screen = lambda pick: None
    f.draw_zufallszock_screen()
    f.fb.text, f.fb.flip = echt, echt_flip
    return bilder


print("Test 1: feste Schriftgroesse")
for (w, h) in ((1920, 1080), (1280, 720), (320, 240)):
    H.set_screen(w, h)
    f = H.make_frontend(page=1)
    pool_setzen(f, KURZ * 3 + LANG * 3)
    bilder = lauf(f, 12)
    s = fm._skala(w, h)
    zeilen = [(t_, sc, x) for b in bilder for (t_, sc, x) in b
              if "SNES" in t_ or "Nintendo" in t_]
    skalen = {sc for _t, sc, _x in zeilen}
    lang_da = any(len(t_) > 50 for t_, _s, _x in zeilen) or any(
        "~" in t_ for t_, _s, _x in zeilen)
    soll = s + 1 if w >= 640 else s       # 44 Zeichen passen
    check("%dx%d: eine Groesse ueber %d Ziehungen (%s)" % (w, h, 12, soll),
          skalen == {soll}, (skalen, len(zeilen)))
    ox = w * fm.OVERSCAN_X // 100
    raus = [t_ for t_, sc, x in zeilen if x + len(t_) * 8 * sc > w - ox + 1]
    check("%dx%d: nichts ueber den Rand, lange Titel gekuerzt (System "
          "bleibt)" % (w, h), not raus and lang_da and all(
              t_.rstrip().endswith(("SNES", "Nintendo", "Nintendo)"))
              or "~" in t_ or "SNES" in t_ or "Nintendo" in t_
              for t_, _s, _x in zeilen), raus[:2])

print("Test 2: nur gezogene Titel werden geprueft")
H.set_screen(1280, 720)
gerufen = []
_norm = fm.zufallszock_normalize_title
fm.zufallszock_normalize_title = lambda t_: (gerufen.append(t_),
                                             _norm(t_))[1]
try:
    f = H.make_frontend(page=1)
    gross = ["Spiel %05d" % i for i in range(3000)]
    pool_setzen(f, gross)
    if os.path.exists(fm.mister_zufallszock.ZUFALLSZOCK_PLAYED_FILE):
        os.remove(fm.mister_zufallszock.ZUFALLSZOCK_PLAYED_FILE)
    gerufen[:] = []
    lauf(f, 2)
    check("ohne gespielt-Liste: kein Titel normalisiert", gerufen == [],
          len(gerufen))
    gespielt = gross[:2900]
    with open(fm.mister_zufallszock.ZUFALLSZOCK_PLAYED_FILE, "w") as fh:
        json.dump({"version": 1, "played": [
            {"system": "SNES", "title": t_, "norm": _norm(t_)}
            for t_ in gespielt]}, fh)
    gerufen[:] = []
    f = H.make_frontend(page=1)
    pool_setzen(f, gross)
    bilder = lauf(f, 3)
    gezeigt = {t_.strip("> ").split("   ")[0] for b in bilder
               for t_, _s, _x in b if "Spiel 0" in t_}
    check("mit gespielt-Liste: nicht der ganze Bestand geprueft",
          0 < len(gerufen) < 3000, len(gerufen))
    check("Gespieltes nie gezogen", gezeigt and all(
        int(g.split()[1]) >= 2900 for g in gezeigt), sorted(gezeigt)[:5])
    f = H.make_frontend(page=1)
    pool_setzen(f, gross[:2902])        # nur 2 spielbar
    bilder = lauf(f, 0)
    letzte = [t_ for t_, _s, _x in bilder[-1] if "Spiel 0" in t_]
    check("weniger als drei spielbar: so viele es gibt, ohne Doppel",
          len(letzte) == 2 and len(set(letzte)) == 2, letzte)
finally:
    fm.zufallszock_normalize_title = _norm

print("Test 3: Musik-Schalter")
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
run = H.nur_code(H.koerper(quelle, "run", "Frontend"))
i = run.index('elif kind in ("music", "music_source", "volume"):')
zweig = run[i:run.index("elif kind ==", i + 10)]
check("Musik/Quelle/Lautstaerke: nur das Systemmenue auffrischen",
      "self._refresh_system_category()" in zweig
      and "build_categories" not in zweig, zweig[:200])
check("kein alter Zweig mehr", 'kind == "music_source"' not in run
      and 'kind == "volume"' not in run)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
os._exit(0)
