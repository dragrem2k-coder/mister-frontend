#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 491: Layout-Pakete (fe/pakete.py) und fuenf neue Farbschemata.

  1. Die Pakete selbst: alles darin gibt es, auf der Roehre auch.
  2. Die Farben sind lesbar, und alle Stellen kennen sie.
  3. Anprobieren schreibt nichts, B stellt alles zurueck.
  4. A nimmt das Paket, das eigene Aussehen bleibt in der Auswahl.
  5. Der Kasten steht unten, und heller Grund ist einfarbig.

    PYTHONPATH=<Attrappen unter Windows> python3 tools/test_pakete_491.py
    PAKETE_BILD=<Ordner>   legt die Bildschirmbilder ab
"""
import json
import os
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path[:0] = [HIER, os.path.join(WURZEL, "frontend")]

import _harness as H                                       # noqa: E402
import fe.menu as MENU                                     # noqa: E402
import fe.menue_ordnung as MO                              # noqa: E402
import fe.pakete as P                                      # noqa: E402
import fe.settings as SE                                   # noqa: E402
import fe.translations as TR                               # noqa: E402

fm = H.fm
fails = []


def check(name, ok, hinweis=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %r" % (hinweis,)))
    if not ok:
        fails.append(name)


TMP = tempfile.mkdtemp(prefix="pakete491_")
DATEIEN = {"THEME_FILE": [fm, MENU], "ANSICHT_FILE": [SE],
           "ANSICHT_HAUPT_FILE": [SE], "ANSICHTEN_BENUTZT_FILE": [SE],
           "EIGENES_FILE": [P]}
for _name, _wo in DATEIEN.items():
    for _m in _wo:
        check("%s kennt %s" % (_m.__name__, _name), hasattr(_m, _name))
        setattr(_m, _name, os.path.join(TMP, _name.lower()))
FEIN_DATEI = [n for n in dir(SE) if n.startswith("FEIN") and "F" in n
              and isinstance(getattr(SE, n), str)]
for _n in FEIN_DATEI:
    setattr(SE, _n, os.path.join(TMP, _n.lower()))
check("auch die Feinheiten liegen im Testordner", FEIN_DATEI)


def ablage():
    """Was auf der Karte steht: {Datei: Inhalt}."""
    raus = {}
    for n in sorted(os.listdir(TMP)):
        with open(os.path.join(TMP, n), "rb") as f:
            raus[n] = f.read()
    return raus


def hell(rgb):
    def k(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (k(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontrast(a, b):
    x, y = sorted((hell(a), hell(b)))
    return (y + 0.05) / (x + 0.05)


print("Test 1: die Pakete")
namen = [n for n, _s in P.PAKETE]
check("sieben, jedes nur einmal und jedes anders",
      len(namen) == len(set(namen)) == 7
      and len({s for _n, s in P.PAKETE}) == 7, namen)
check("alles darin gibt es", all(
    s[0] in fm.THEMES and s[1] in SE.ANSICHTEN_HAUPT and s[2] in SE.ANSICHTEN
    and isinstance(s[3], bool) for _n, s in P.PAKETE))
check("kein geheimes Farbschema dabei",
      all(s[0] in fm.THEME_ORDER for _n, s in P.PAKETE))
check("auf der Roehre nur Ansichten, die es dort gibt", all(
    P.fuer_schirm(s, False)[1] not in SE.ANSICHTEN_HAUPT_NUR_HD
    and P.fuer_schirm(s, False)[2] not in SE.ANSICHTEN_NUR_HD
    and P.fuer_schirm(s, True) == s for _n, s in P.PAKETE))
check("auch dort sieht jedes anders aus",
      len({P.fuer_schirm(s, False) for _n, s in P.PAKETE}) == 7)
check("jedes wird wiedererkannt, auf beiden Schirmen", all(
    P.welches(s) == n and P.welches(P.fuer_schirm(s, False)) == n
    for n, s in P.PAKETE))
check("ab Werk ist es das klassische",
      P.welches((fm.current_theme_name(), SE.ansicht_haupt_lesen(),
                 SE.ansicht_lesen(), SE.feinheiten_an())) == "klassisch")
check("jedes hat einen Namen in beiden Sprachen", all(
    TR.TRANSLATIONS["paket_" + n][s] for n in namen + [P.EIGENES]
    for s in ("de", "en")))

print("Test 2: die Farben")
NEU = ("nacht", "kino", "neon", "papier", "bernstein")
for n in NEU:
    th = fm.THEMES[n]
    w = [round(kontrast(th[a], th[b]), 1) for a, b in (
        ("C_TEXT", "C_BG"), ("C_TEXT", "C_PANEL"), ("C_TITLE", "C_BG"),
        ("C_DIM", "C_BG"), ("C_DIM", "C_PANEL"), ("C_ACCENT", "C_BG"))]
    check("%s ist lesbar" % n, min(w[:3]) >= 7 and min(w[3:]) >= 3, w)
check("in der Auswahl, frontend.py und fe/menu.py nennen sie gleich", all(
    n in fm.THEME_ORDER and n in MENU._VALID_THEME_NAMES
    and fm.THEME_NAMES_DE[n] == MENU.THEME_NAMES_DE[n]
    and fm.THEME_NAMES_EN[n] == MENU.THEME_NAMES_EN[n] for n in NEU))
check("der Menuepunkt steht oben im Aussehen",
      MO.GRUPPEN[0][0] == "sys_group_look"
      and MO.GRUPPEN[0][1][0] == "pakete")


def knoten(n):
    return {"folders": {}, "items": [
        ("Spiel %d" % i, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                  None)) for i in range(n)]}


KATS = (("SNES", 1454, "SNES"), ("Mega Drive", 900, "MEGADRIVE"),
        ("NES", 1100, "NES"), ("Game Boy", 700, "GAMEBOY"),
        ("PlayStation", 300, "PSX"), ("Arcade", 2000, "ARCADE"))


def bau(b, h):
    H.set_screen(b, h)
    f = H.make_frontend(page=0)
    f.cats = [(n, knoten(z), k) for n, z, k in KATS]
    f.cat_i, f.item_i = 1, 7
    f.page, f.nav_path = 1, ["Ordner"]
    f.PAKETE_BILDER = 1
    return f


def spielen(f, tasten, je=None):
    """Die Tasten druecken und mitschreiben, was dabei zu sehen war."""
    tasten, gesehen = list(tasten), []

    def lesen(timeout=None, **_k):
        if timeout is not None:
            return None                  # erst die Bilder laden lassen
        gesehen.append((fm.C_BG, f.aktuelle_ansicht_haupt(), fm.FEIN, f.page,
                        f._prominent_message, ablage()))
        if je:
            je(len(gesehen) - 1)
        return tasten.pop(0)
    f.inp.read_action = lesen
    return f.pakete_bildschirm(), gesehen


print("Test 3: anprobieren")
TR.CURRENT_LANG = "de"
bilder = os.environ.get("PAKETE_BILD")
for b, h in ((1920, 1080), (320, 240)):
    f = bau(b, h)
    f._ansicht_haupt, f._ansicht_je_kat = "galerie", {"SNES": "raster"}
    vorher = ablage()

    def bild(i):
        if bilder:
            from PIL import Image
            Image.frombytes("RGBA", (b, h), bytes(f.fb.buf), "raw", "BGRA"
                            ).convert("RGB").save(os.path.join(
                                bilder, "paket_%d_%d.png" % (b, i)))
    r, g = spielen(f, ["right"] * 7 + ["left", "back"], bild)
    soll = [P.fuer_schirm(s, h >= 720) for _n, s in P.PAKETE]
    check("%dx%d: jedes Paket war zu sehen, danach wieder das erste" % (b, h),
          [(x[0], x[1], x[2]) for x in g[:8]]
          == [(fm.THEMES[s[0]]["C_BG"], s[1], s[3])
              for s in soll + soll[:1]], [x[:3] for x in g])
    check("%dx%d: zurueck geht auch" % (b, h), g[8][0] == g[6][0])
    check("%dx%d: auf der Hauptseite, mit Name und Ansicht" % (b, h),
          all(x[3] == 0 for x in g) and "Kino" in g[2][4]
          and ("Coverflow" if h >= 720 else "Galerie") in g[2][4]
          and "HDMI" not in g[2][4], g[2][4])
    check("%dx%d: geschrieben wurde nichts" % (b, h),
          all(x[5] == vorher for x in g) and ablage() == vorher, ablage())
    check("%dx%d: B stellt alles zurueck" % (b, h),
          r is None and fm.C_BG == fm.THEMES["dark"]["C_BG"] and fm.FEIN
          and f._ansicht_haupt == "galerie"
          and f._ansicht_je_kat == {"SNES": "raster"}
          and (f.page, f.cat_i, f.item_i, f.nav_path)
          == (1, 1, 7, ["Ordner"])
          and f._prominent_message is None and not f._prominent_unten)

print("Test 4: nehmen")
f = bau(1920, 1080)
r, g = spielen(f, ["right", "right", "ok"])
kino = dict(P.PAKETE)["kino"]
check("A nimmt das Paket", r == "kino" and f._aussehen() == kino
      and fm.C_BG == fm.THEMES["kino"]["C_BG"], (r, f._aussehen()))
check("es gilt sofort, ohne Merker der Sitzung",
      f._ansicht_haupt is None and f._ansicht_je_kat == {}
      and f.aktuelle_ansicht_haupt() == "karussell")
check("nur die genommene HD-Ansicht gilt als benutzt",
      SE.ansichten_benutzt() == {"coverflow"}, SE.ansichten_benutzt())
check("vom klassischen aus gibt es nichts zu merken",
      not os.path.exists(P.EIGENES_FILE))
r, g = spielen(f, ["back"])
check("beim naechsten Mal steht das aktuelle vorn", "3/7 Kino" in g[0][4],
      g[0][4])

eigen = ("light", "dashboard", "raster", False)
f._aussehen_zeigen(eigen, merken=True)
r, g = spielen(f, ["right", "ok"])
check("ein eigenes Aussehen steht an erster Stelle",
      "1/8 Mein Aussehen" in g[0][4] and r == "klassisch", (g[0][4], r))
check("und bleibt danach in der Auswahl",
      P.eigenes_lesen(fm.THEMES) == eigen
      and P.auswahl(f._aussehen(), fm.THEMES)[0] == (P.EIGENES, eigen))
r, g = spielen(f, ["right", "right", "ok"])
check("ein weiteres Paket ueberschreibt es nicht",
      r == "kino" and P.eigenes_lesen(fm.THEMES) == eigen, r)
r, g = spielen(bau(320, 240), ["right"] * 5 + ["ok"])
f = bau(320, 240)
r, g = spielen(f, ["left"] * 0 + ["back"])
stelle = int(g[0][4].split("/")[0])
r, g = spielen(f, ["left"] * (stelle - 1) + ["select"])
check("auf der Roehre genommen, kommt es ganz zurueck",
      r == P.EIGENES and f._aussehen() == eigen, (r, f._aussehen()))

for was, inhalt in (("kaputt", "{"), ("leer", "[]"), ("fremde Farbe", json.dumps(
        {"thema": "gibtsnicht", "haupt": "liste", "liste": "liste",
         "fein": True})), ("fremde Ansicht", json.dumps(
        {"thema": "dark", "haupt": "gibtsnicht", "liste": "liste",
         "fein": True}))):
    with open(P.EIGENES_FILE, "w") as fh:
        fh.write(inhalt)
    check("gemerktes Aussehen %s: wird ausgelassen" % was,
          P.eigenes_lesen(fm.THEMES) is None)
os.remove(P.EIGENES_FILE)
merk = P.EIGENES_FILE
P.EIGENES_FILE = os.path.join(TMP, "theme_file", "geht", "nicht")
check("laesst es sich nicht merken, geht es trotzdem weiter",
      P.eigenes_merken(eigen) is False)
P.EIGENES_FILE = merk


def kracht(*_a, **_k):
    raise RuntimeError("Absicht")


f = bau(1920, 1080)
vorher = f._aussehen()
f.inp.read_action = kracht
try:
    f.pakete_bildschirm()
    ok = False
except RuntimeError:
    ok = True
check("auch nach einem Fehler ist alles wie vorher",
      ok and f._aussehen() == vorher and f.page == 1
      and fm.C_BG == fm.THEMES[vorher[0]]["C_BG"]
      and not f._prominent_unten)
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
check("der Menuepunkt ist verdrahtet",
      'elif kind == "pakete":' in quelle
      and quelle.count("self.pakete_bildschirm()") == 1)

print("Test 5: das Bild")
for b, h in ((1920, 1080), (320, 240)):
    f = bau(b, h)
    f.page, f.nav_path = 0, []
    kaesten = []
    echt = f.fb.rect_rounded
    f.fb.rect_rounded = lambda x, y, w, hh, farbe, *a, **k: (
        kaesten.append((y, hh)), echt(x, y, w, hh, farbe, *a, **k))[1]
    for unten in (False, True):
        del kaesten[:]
        f._prominent_unten = unten
        f._prominent_message = "eins\nzwei"
        f._draw_prominent_message()
        y, hh = kaesten[0]
        check("%dx%d: Kasten %s" % (b, h, "unten" if unten else "oben"),
              (y > h // 2) == unten and y + hh <= h, (y, hh))
    zeilen = []
    f.fb.text = lambda x, y, s, *a, **k: zeilen.append(s)
    f._draw_prominent_message()
    check("%dx%d: feste Zeilen bleiben Zeilen" % (b, h),
          zeilen == ["eins", "zwei"], zeilen)
    del f.fb.text
    for sprache in ("de", "en"):
        TR.CURRENT_LANG = sprache
        del zeilen[:]
        f.fb.text = lambda x, y, s, *a, **k: zeilen.append(s)
        for n in namen + [P.EIGENES]:
            for a in SE.ANSICHTEN:
                del zeilen[:]
                f._prominent_message = TR.t(
                    "pakete_zeile", 8, 8, TR.t("paket_" + n),
                    TR.t("ansicht_" + a).split(" (")[0])
                f._draw_prominent_message()
                ganz = " ".join(zeilen)
                if not ganz.endswith("B: " + ("zurück" if sprache == "de"
                                              else "back")) or "~" in ganz:
                    check("%dx%d %s %s: passt" % (b, h, sprache, n), False,
                          zeilen)
        del f.fb.text
    TR.CURRENT_LANG = "de"
    f._prominent_message = None
    for n, flach in (("papier", True), ("light", True), ("dark", False)):
        f.fb._rowcache.clear()
        f.fb.clear(fm.THEMES[n]["C_BG"])
        if hasattr(f.fb, "auftraege_raus"):
            f.fb.auftraege_raus()
        oben = bytes(f.fb.buf[:3])
        mitte = h // 2 * f.fb.stride
        check("%dx%d %s: Grund %s" % (b, h, n, "einfarbig" if flach
                                      else "mit Verlauf wie bisher"),
              (oben == bytes(f.fb.buf[mitte:mitte + 3])) == flach)

shutil.rmtree(TMP, ignore_errors=True)
print("\n%s" % ("ALLES OK" if not fails else "FEHLER: %d" % len(fails)))
sys.exit(1 if fails else 0)
