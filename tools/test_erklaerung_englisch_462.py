#!/usr/bin/env python3
# -*- coding: utf-8 -*-
""""Was macht das?" folgt der Menuesprache (Build 462).

  1. Jede Aktion des deutschen Textes hat einen englischen: derselbe Satz an
     Aktionen, dieselben Marken, kein Text noch deutsch.
  2. Auf Englisch kommen Titel, Text, Vorgabe, Marken und Bedingung auf
     Englisch, auch zu den Gruppenordnern; auf Deutsch bleibt alles wie es
     war. Umschalten wirkt sofort.
  3. Fehlt eine Uebersetzung oder das ganze Modul, erscheint der deutsche
     Text mit dem Hinweis.
  4. Jede Erklaerung passt in beiden Sprachen ganz auf den Schirm, auch auf
     die Roehre mit 320x240, und jedes Zeichen gibt es in der Schrift.
  5. Die englischen Texte werden erst beim ersten Aufruf geladen.

Ausfuehren:
    python3 tools/test_erklaerung_englisch_462.py
"""
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.framebuffer as FB                              # noqa: E402
import fe.system_texte as ST                             # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra and not cond else ""))
    if not cond:
        fails.append(label)


print("Test 5: erst beim ersten Aufruf")
check("nach dem Laden des Frontends noch nicht da",
      "fe.system_texte_en" not in sys.modules)
check("Deutsch braucht sie nie", ST.in_sprache("de") is ST
      and "fe.system_texte_en" not in sys.modules)
EN = ST.in_sprache("en")
check("Englisch laedt sie", EN is sys.modules.get("fe.system_texte_en"))
import system_erklaert_en as SEE                         # noqa: E402
check("tools/system_erklaert_en.py liest dieselben",
      SEE.TEXTE is EN.TEXTE and SEE.gruppen is EN.gruppen)

print("Test 1: vollstaendig")
alle = list(ST.alle_eintraege())
kinds = [k for _s, _n, x in alle for k in x["kinds"]]
ohne = [k for k in kinds if not EN.erklaerung_zu(k)]
check("jede Aktion hat einen englischen Text", len(kinds) > 140 and not ohne,
      ohne)
check("keiner zu viel und jeder passend", len(EN.gruppen()) == len(ST.GRUPPEN))
gleich = [k for k in kinds if EN.erklaerung_zu(k)[1]["text"]
          == ST.erklaerung_zu(k)[1]["text"]]
check("keiner ist noch deutsch", not gleich, gleich)
check("dieselben Marken", all(
    EN.erklaerung_zu(k)[1].get("marken") == ST.erklaerung_zu(k)[1].get(
        "marken") for k in kinds) and set(EN.MARKEN) == set(ST.MARKEN))
check("die deutschen Eintraege sind unveraendert",
      ST.erklaerung_zu("speicherplatz")[1]["titel"] == "Speicherplatz")
check("eine unbekannte Aktion: nichts", EN.erklaerung_zu("gibtsnicht") is None)

print("Test 2: im Menue")
fe = H.make_frontend(page=0)
fe.page, fe.nav_path = 1, []
fe.cat_i = [i for i, c in enumerate(fe.cats) if c[0] == "System"][0]


def zeig(kind, arg=None):
    return fe._erklaerung_zum_eintrag(("x", kind, arg))


def sprache(lang):
    TR.CURRENT_LANG = lang


def erwartet(quelle, kind, vorgabe, erscheint):
    x = quelle.erklaerung_zu(kind)[1]
    z = [x["text"]]
    if x.get("vorgabe"):
        z.append(vorgabe % x["vorgabe"])
    if x.get("marken"):
        z.append(" - ".join(quelle.MARKEN[m][0] for m in x["marken"]))
    if x.get("bedingt"):
        z.append(erscheint % x["bedingt"])
    return x["titel"], z


sprache("en")
falsch = [k for k in kinds
          if zeig(k) != erwartet(EN, k, "Default: %s", "Shown: %s")]
check("Englisch: alle %d Aktionen" % len(kinds), not falsch, falsch[:5])
check("ohne den Hinweis 'nur auf Deutsch'",
      not any(TR.t("erkl_nur_de") in zeig(k)[1] for k in kinds))
check("ein Beispiel im Wortlaut", zeig("ra_toggle") == (
    "RetroAchievements: on/off",
    ["Pauses progress, badges and RA lists in Dragend. Games with an "
     "RA-capable core still start as usual.", "Default: ON"]
    + [" - ".join(EN.MARKEN[m][0] for m in ST.erklaerung_zu(
        "ra_toggle")[1]["marken"]),
       "Shown: if an RA account is set up"]), zeig("ra_toggle"))
for lang, quelle in (("en", EN), ("de", ST)):
    sprache(lang)
    check("Gruppenordner auf %s" % lang, all(
        zeig("folder", TR.t(s)) == (quelle.gruppe_zu(s)[0],
                                    [quelle.gruppe_zu(s)[1]])
        for s, _n, _i, _e in ST.GRUPPEN))
check("Gruppentexte englisch und nicht die deutschen", all(
    EN.gruppe_zu(s) == EN.GRUPPEN[s] and EN.gruppe_zu(s)[1] != i
    for s, _n, i, _e in ST.GRUPPEN))
falsch = [k for k in kinds
          if zeig(k) != erwartet(ST, k, "Vorgabe: %s", "Erscheint: %s")]
check("Deutsch: alles wie bisher", not falsch, falsch[:5])
fe.cat_i, merk = 0 if fe.cat_i else 1, fe.cat_i
sprache("en")
check("ausserhalb des Systemmenues: nichts", zeig("speicherplatz") is None)
fe.cat_i = merk
check("unbekannt: nichts", zeig("gibtsnicht") is None)

print("Test 3: fehlt etwas")
gezeigt = []
fe._textseite = lambda titel, zeilen, hint=None: gezeigt.append(
    (titel, zeilen))
fe.inp = type("I", (), {"read_action": lambda s, timeout=None: "ok"})()
fe.draw = lambda *a, **k: None
fe._display_items = lambda: [("Speicherplatz", "speicherplatz", None)]
fe.item_i = 0
check("Seite auf Englisch", fe.erklaerung_zeigen() is True
      and gezeigt[-1][0] == EN.erklaerung_zu("speicherplatz")[1]["titel"]
      and all(f == fm.C_TEXT for _z, f in gezeigt[-1][1]), gezeigt)
stueck = EN.TEXTE.pop("speicherplatz")
EN._NACH_KIND = None
de = ST.erklaerung_zu("speicherplatz")[1]
z = zeig("speicherplatz")
check("ohne Uebersetzung: der deutsche mit Hinweis",
      z[0] == de["titel"] and z[1][0] == de["text"]
      and z[1][-1] == TR.t("erkl_nur_de"), z)
fe.erklaerung_zeigen()
check("der Hinweis gedimmt, der Text nicht",
      [f == fm.C_DIM for _z, f in gezeigt[-1][1]]
      == [False] * (len(gezeigt[-1][1]) - 1) + [True], gezeigt[-1])
check("die anderen bleiben englisch", zeig("ra_toggle")[0]
      == "RetroAchievements: on/off")
sprache("de")
check("auf Deutsch ohne Hinweis", zeig("speicherplatz")[1][-1]
      != TR.TRANSLATIONS["erkl_nur_de"]["en"])
EN.TEXTE["speicherplatz"] = stueck[:2] + ("falsch", None) \
    if stueck[2] is None else stueck[:2] + (None, None)
EN._NACH_KIND = None
sprache("en")
check("unpassende Uebersetzung: lieber der deutsche",
      zeig("speicherplatz")[1][0] == de["text"])
EN.TEXTE["speicherplatz"] = stueck
EN._NACH_KIND = None
sys.modules["fe.system_texte_en"] = None        # laesst sich nicht laden
paket = sys.modules["fe"]
del paket.system_texte_en
z = zeig("speicherplatz")
check("ganzes Modul fehlt: deutsch, kein Absturz", z and z[0] == de["titel"],
      z)
sys.modules["fe.system_texte_en"] = paket.system_texte_en = EN

print("Test 4: alles auf dem Schirm")
fehlt = sorted({c for q in (ST, EN) for k in kinds
                for x in [q.erklaerung_zu(k)[1]]
                for c in x["titel"] + x["text"] + (x.get("vorgabe") or "")
                + (x.get("bedingt") or "")
                if ord(FB.ERSATZ.get(c, c)) > 0xff})
check("jedes Zeichen gibt es in der Schrift", not fehlt, fehlt)
for b, h in ((320, 240), (640, 480), (1920, 1080)):
    H.set_screen(b, h)
    f = H.make_frontend(page=0)
    gemalt = []
    f.fb.text = lambda x, y, s, *a, **k: gemalt.append(s)
    f.fb.flip = lambda *a, **k: None
    f._hinweis_unten = lambda *a, **k: None
    f.page, f.nav_path = 1, []
    f.cat_i = [i for i, c in enumerate(f.cats) if c[0] == "System"][0]
    for lang in ("en", "de"):
        sprache(lang)
        zu_lang = []
        for k in kinds:
            titel, zeilen = f._erklaerung_zum_eintrag(("x", k, None))
            del gemalt[:]
            f._textseite(titel, [(z, fm.C_TEXT) for z in zeilen])
            # ohne Leerzeichen: lange Pfade werden mitten im Wort umgebrochen
            if "".join("".join(gemalt[1:]).split()) \
                    != "".join("".join(zeilen).split()):
                zu_lang.append(k)
        check("%dx%d, %s: jede Erklaerung ganz zu sehen" % (b, h, lang),
              not zu_lang, zu_lang)

H.set_screen(320, 240)
f = H.make_frontend(page=0)
f.fb.flip = lambda *a, **k: None
f._hinweis_unten = lambda *a, **k: None
orte = []
f.fb.text = lambda x, y, s, *a, **k: orte.append(y)


def abstaende(n, luecke=False):
    del orte[:]
    z = [("Zeile", fm.C_TEXT)] * n
    f._textseite("T", z[:2] + [("", None)] + z[2:] if luecke else z)
    return [b - a for a, b in zip(orte[1:], orte[2:])]


check("was passt, steht wie bisher (11 je Zeile, Luecke 6 mehr)",
      set(abstaende(12)) == {11} and abstaende(4, True) == [11, 17, 11],
      abstaende(4, True))
voll = max(n for n in range(1, 40) if set(abstaende(n)) <= {11}
           and len(abstaende(n)) == n - 1)
check("eine mehr: enger, aber alle da",
      len(abstaende(voll + 1)) == voll and set(abstaende(voll + 1)) == {10},
      abstaende(voll + 1))
check("nie enger als 9 und nie ueber den Hinweis",
      set(abstaende(60)) == {9} and orte[-1] + 10 <= 240 - 12, orte[-1])

print()
if fails:
    print("FEHLER: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alles in Ordnung.")
