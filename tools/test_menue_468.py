#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Systemmenue neu geordnet und "Einstellung suchen" (Build 468).

Nutzerwunsch: "wir sollten auch mal unter der kategorie system die ganzen
einstellungssachen gut sortieren ... da gibt es glaube mittlerweile zuviel".

  1. Jeder Punkt aus fe/menu.py steht genau einmal in fe/menue_ordnung.py.
  2. Hoechstens zwoelf Zeilen je Ordner, auch mit allen seltenen Punkten.
  3. Der Baum: Reihenfolge, "Erweitert" ganz unten, drei Zeilen ohne Ordner,
     kurze Zeilen ohne "-> ...".
  4. Suchen: Name, Umlaut, Stichwort, Erklaerung, nichts gefunden.
  5. In der Hauptschleife: oeffnen, tippen, uebernehmen, schalten, abbrechen,
     zurueck.
  6. Das Dragend-OSD reiht seine Zeilen ein, auch in ein aelteres Dragend.
  7. Der Suchordner wird nirgends doppelt gezaehlt.
  8. Kein Text und keine Anleitung nennt noch eine alte Gruppe.

Ausfuehren:
    python3 tools/test_menue_468.py
"""
import atexit
import glob
import io
import os
import re
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.menue_ordnung as O                             # noqa: E402
import fe.system_texte as ST                             # noqa: E402
import fe.system_texte_en as EN                          # noqa: E402
import fe.translations as TR                             # noqa: E402
from fe.search import _normalize_for_search as NORMAL    # noqa: E402

fm = H.fm
REPO = os.path.dirname(_HIER)
fails = []

# Test 5 schaltet wirklich. Geht dabei etwas schief, trifft er vielleicht
# eine andere Zeile - danach steht trotzdem alles wieder wie vorher, sonst
# laufen die naechsten Tests mit hellem Schema oder doppeltem Tempo.
EINST = os.path.dirname(fm.THEME_FILE)
GESCHALTET = ("theme", "scroll_tempo", "tastenlegende_aus")


def _stand():
    raus = {}
    for n in GESCHALTET:
        p = os.path.join(EINST, n)
        if os.path.isfile(p):
            with open(p, "rb") as f_:
                raus[n] = f_.read()
    return raus


def _zurueck(vorher):
    jetzt = _stand()
    for n in jetzt:
        if n not in vorher:
            os.remove(os.path.join(EINST, n))
    for n, inhalt in vorher.items():
        if jetzt.get(n) != inhalt:
            with open(os.path.join(EINST, n), "wb") as f_:
                f_.write(inhalt)


atexit.register(_zurueck, _stand())


def check(name, ok, extra=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %s" % (extra,)))
    if not ok:
        fails.append(name)


def text(*teile):
    return io.open(os.path.join(REPO, *teile), encoding="utf-8").read()


def sprache(l_):
    TR.CURRENT_LANG = l_


# ---------------------------------------------------------------------
print("Test 1: jeder Punkt hat seinen Platz")
# ---------------------------------------------------------------------
alle = [k for _g, v, m in O.GRUPPEN for k in v + m] + list(O.DIREKT)
doppelt = sorted(set(k for k in alle if alle.count(k) > 1))
check("keiner steht zweimal in der Ordnung", not doppelt, doppelt)
erklaert = [k for _s, _n, e in ST.alle_eintraege() for k in e["kinds"]]
dosd = [k for k in alle if k.startswith("dosd_")]
fehlt = sorted(set(erklaert) ^ (set(alle) - set(dosd)))
check("dieselben Punkte wie in den Erklaerungen (%d)" % len(erklaert),
      not fehlt, fehlt)
quelle = text("frontend", "fe", "menu.py")
im_menue = set(re.findall(r'"([a-z0-9_]+)",\s*None\)', quelle)) - {
    "standalone", "script"}
fremd = sorted(k for k in im_menue if k not in alle)
check("alles aus fe/menu.py ist zugeordnet (%d)" % len(im_menue),
      len(im_menue) > 100 and not fremd, fremd)
check("ein vergessener Punkt verschwindet nicht",
      O.platz("gibt_es_noch_nicht") == ("sys_group_help", False))

# ---------------------------------------------------------------------
print()
print("Test 2: hoechstens zwoelf Zeilen")
# ---------------------------------------------------------------------
# ra_settings und ra_settings_missing sind dieselbe Zeile
zuviel = [(g, len(v), len(m)) for g, v, m in O.GRUPPEN
          if len(set(v) - {"ra_settings_missing"}) + bool(m) > 12
          or len(m) > 12]
check("jede Gruppe und jeder Unterordner", not zuviel, zuviel)
check("fuenfzehn Gruppen", len(O.GRUPPEN) == 15)

# ---------------------------------------------------------------------
print()
print("Test 3: der Baum")
# ---------------------------------------------------------------------
for lang in ("de", "en"):
    sprache(lang)
    t = TR.t
    b = MENU.system_items(music_enabled=True, music_source="mp3")
    namen = [t(O.SUCHE)] + [t(g) for g, _v, _m in O.GRUPPEN]
    check("%s: die Suche oben, dann die Gruppen" % lang,
          b["folge"] == namen and all(n in b["folders"] for n in namen)
          and len(set(namen)) == len(namen))
    check("%s: die Zeilen ohne Ordner" % lang,
          [e[1] for e in b["items"]] == list(O.DIREKT))
    schief = []
    for g, vorn, mehr in O.GRUPPEN:
        k = b["folders"][t(g)]
        da = [e[1] for e in k["items"]]
        if da != [x for x in vorn if x in da] or not k["ordner_unten"]:
            schief.append(g)
        for name, u in k["folders"].items():
            da = [e[1] for e in u["items"]]
            if name != t(O.MEHR.get(g, "sys_mehr")) or not da \
                    or da != [x for x in mehr if x in da]:
                schief.append((g, name))
    check("%s: jede Gruppe in ihrer Reihenfolge" % lang, not schief, schief)
    zeilen = [e[0] for e in b["folders"][t(O.SUCHE)]["items"]]
    check("%s: keine Zeile sagt noch, was ein Druck tut" % lang,
          not [z for z in zeilen if "->" in z or "→" in z],
          [z for z in zeilen if "->" in z or "→" in z])
    flach = [e[1] for k in list(b["folders"].values()) if not k.get("suche")
             for u in [k] + list(k["folders"].values()) for e in u["items"]]
    flach += list(O.DIREKT)
    such = b["folders"][t(O.SUCHE)]["items"]
    check("%s: in der Suche steht jeder Punkt einmal, mit seiner Gruppe"
          % lang, sorted(e[1] for e in such) == sorted(flach)
          and all(e[0].endswith("(%s)" % t(O.platz(e[1])[0]))
                  for e in such if e[1] not in O.DIREKT))
    lang_ = [z for z in (e[0] for k in b["folders"].values()
                         if not k.get("suche")
                         for u in [k] + list(k["folders"].values())
                         for e in u["items"]) if len(z) > 48]
    check("%s: die Zeilen sind kurz (hoechstens 48 Zeichen)" % lang,
          not lang_, lang_)
sprache("de")
t = TR.t
f = H.make_frontend(page=1)
f.cats = [("System", MENU.system_items(), None)]
f.cat_i = 0
_oz = fm.ordner_zuerst
try:
    ergebnis = []
    for zuerst in (True, False):
        fm.ordner_zuerst = lambda z=zuerst: z
        for k in [f.cats[0][1]] + list(f.cats[0][1]["folders"].values()):
            k.pop("_display_items_cache", None)
        f.nav_path = []
        oben = [e[1] for e in f._display_items()]
        f.nav_path = [t("sys_group_look")]
        ergebnis.append((oben[:16] == ["folder"] * 16,
                         oben[-len(O.DIREKT):] == list(O.DIREKT),
                         [e[1] for e in f._display_items()][-1] == "folder"))
    check("Ordner oben, in der Gruppe unten - egal wie die Spiele stehen",
          ergebnis == [(True, True, True)] * 2, ergebnis)
finally:
    fm.ordner_zuerst = _oz

# ---------------------------------------------------------------------
print()
print("Test 4: suchen")
# ---------------------------------------------------------------------


def finde(was, lang="de"):
    sprache(lang)
    eintraege = MENU.system_items()["folders"][TR.t(O.SUCHE)]["items"]
    texte = ST if lang == "de" else EN
    aus = [e[1] for e in O.suchen(eintraege, was, NORMAL,
                                  texte.erklaerung_zu)]
    sprache("de")
    return aus


check("im Namen", finde("sprache")[0] == "language", finde("sprache"))
check("mehrere Worte, Reihenfolge egal",
      finde("vorbereiten miniaturen")[:1] == ["thumb_prewarm"])
check("Umlaut als oe, als o und richtig",
      all("crt_test" in finde(w) for w in ("roehre", "rohre", "Röhre")))
check("Umlaut auch ohne Stichwort", all(
    finde(w)[:1] == ["vorfuehrung"]
    for w in ("vorfuehrung", "vorfuhrung", "Vorführung")))
check("jedes Wort muss passen", finde("zeitzone xyzxyz") == [])
check("Stichwort, das sonst nirgends steht",
      finde("leiser")[:1] == ["volume"]
      and finde("bildschirmschoner")[:1] == ["attract"],
      (finde("leiser"), finde("bildschirmschoner")))
check("Gross und klein", finde("ZEITZONE") == finde("zeitzone")
      and finde("zeitzone")[0] == "timezone")
check("Stichwort: wlan fuehrt zu Netzwerk & Bluetooth",
      finde("wlan")[0] == "netzwerk", finde("wlan"))
check("englisch: wifi", finde("wifi", "en")[0] == "netzwerk")
check("nur in der Erklaerung", "attract_art" in finde("gameplay")
      and "rom_loeschen_an" in finde("papierkorb"))
check("die Gruppe selbst: alle ihre Punkte",
      set(finde("musik ton")) >= {"music", "volume", "sfx", "eq_effect"})
check("Name vor Erklaerung", finde("cover").index("boxart_download")
      < finde("cover").index("speicherplatz")
      if "speicherplatz" in finde("cover") else
      finde("cover")[0] in ("boxart_download", "fremdquellen",
                            "cover_basis", "cover_sofort",
                            "scharf_verkleinern"), finde("cover"))
check("nichts gefunden", finde("xyzxyz") == [])
check("leer: alles", len(finde("  ")) > 90)
check("jeder Punkt ist ueber seinen Namen zu finden", all(
    k in finde(e["titel"].split(" (")[0].replace("…", ""))
    for _s, _n, e in ST.alle_eintraege() for k in e["kinds"][:1]
    if k in [x[1] for x in MENU.system_items()["folders"][
        t(O.SUCHE)]["items"]] and k != "version"))

# ---------------------------------------------------------------------
print()
print("Test 5: in der Hauptschleife")
# ---------------------------------------------------------------------


class _Ende(BaseException):
    pass


class Taub:
    """Die echte Eingabe, aber es liegt nie etwas an"""

    def __init__(self, echt):
        self.__dict__["_echt"] = echt

    def __getattr__(self, n):
        return getattr(self._echt, n)

    def read_action(self, timeout=None):
        return None

    def wache_starten(self, *a, **k):
        return None


def fahren(folge, schirm=(1920, 1080), nav=()):
    """run() mit diesen Tasten. -> Stand vor jeder Taste und am Ende"""
    H.set_screen(*schirm)
    f_ = H.make_frontend(page=1)
    f_.cats = [("System", MENU.system_items(), None)]
    f_.cat_i, f_.nav_path, f_.item_i = 0, list(nav), 0
    f_._weihnacht_an = False
    f_._beenden = lambda *a, **k: None
    f_.play_boot_animation = lambda *a, **k: None
    f_._show_max_level_boot_effect = lambda *a, **k: None
    f_.inp = Taub(f_.inp)
    rest, stand = list(folge), []

    def naechste():
        H.NOW[0] += 1.0
        L = f_._display_items()
        stand.append(dict(nav=list(f_.nav_path), suche=f_._search_mode,
                          wahl=L[f_.item_i][1], text=L[f_.item_i][0],
                          n=len(L), i=f_.item_i, raster=f_._search_picker,
                          lauf=f_.marquee_needed()))
        if not rest:
            raise _Ende()
        a = rest.pop(0)
        return a(f_) if callable(a) else a
    f_.next_action = naechste
    alt = (fm.setup_wizard_done, fm.update_check_enabled,
           fm.crt_pending_confirm)
    fm.setup_wizard_done = lambda: True
    fm.update_check_enabled = fm.crt_pending_confirm = lambda: False
    try:
        f_.run()
    except _Ende:
        pass
    finally:
        (fm.setup_wizard_done, fm.update_check_enabled,
         fm.crt_pending_confirm) = alt
    return stand, f_


def tippe(w):
    return ["letter:" + c for c in w]


S = t(O.SUCHE)
for schirm in ((1920, 1080), (320, 240)):
    st, f = fahren(["ok"] + tippe("zeitz") + ["ok"], schirm)
    auf, ende = st[1], st[-1]
    wo = "%dx%d: " % schirm
    check(wo + "oeffnen: der Ordner ist offen und die Suche laeuft",
          auf["nav"] == [S] and auf["suche"] and auf["raster"], auf)
    check(wo + "wer tippt, dem steht das Raster nicht im Weg",
          not st[2]["raster"] and st[2]["suche"], st[2])
    check(wo + "alle Punkte, solange nichts getippt ist", auf["n"] > 90,
          auf["n"])
    check(wo + "getippt: nur noch die Treffer, der erste gewaehlt",
          st[-2]["n"] < 6 and st[-2]["i"] == 0
          and st[-2]["wahl"] == "timezone", st[-2])
st, f = fahren(["ok"] + tippe("roeh") + ["down", "down"] + tippe("r"))
check("runter: naechster Treffer, der naechste Buchstabe beginnt vorn",
      st[-2]["i"] == 2 and st[-1]["i"] == 0 and st[-1]["n"] > 2,
      (st[-2], st[-1]))
# Mit dem Pad: das Raster bleibt offen, "fertig" uebernimmt


def fertig(f_):
    f_._picker_i = [a for a, _w in f_.PICKER_FELDER].index("done")
    return "ok"


def pad(w):
    """Diese Buchstaben im Raster waehlen"""
    def einer(c):
        def tun(f_):
            f_._picker_i = f_.PICKER_FELDER.index(("letter", c.upper()))
            return "ok"
        return tun
    return [einer(c) for c in w]


for schirm in ((1920, 1080), (320, 240)):
    kasten = []
    echt = fm.Frontend._draw_letter_picker

    def merken(self, unter_y):
        alt = self.fb.rect_rounded

        def rr(x, y, w, h, *a, **k):
            kasten.append((x, y, w, h))
            return alt(x, y, w, h, *a, **k)
        self.fb.rect_rounded = rr
        try:
            return echt(self, unter_y)
        finally:
            del self.fb.rect_rounded
    fm.Frontend._draw_letter_picker = merken
    try:
        st, f = fahren(["ok"] + pad("roehre"), schirm)
    finally:
        fm.Frontend._draw_letter_picker = echt
    wo = "%dx%d, Pad: " % schirm
    x, y, w, h = max(kasten, key=lambda k: k[2] * k[3])
    v = f.view
    check(wo + "Raster und Suche bleiben offen, die Treffer sind da",
          st[-1]["raster"] and st[-1]["suche"] and 0 < st[-1]["n"] < 20,
          st[-1])
    check(wo + "keine Laufschrift hinter dem Raster",
          not any(z["lauf"] for z in st if z["raster"]))
    zeile = v["list_y"] + v["rowh"] - 2 * v["s"]
    check(wo + "das Raster laesst Treffer frei und bleibt im Bild",
          (x >= schirm[0] // 2 or y >= zeile)
          and x + w <= schirm[0] and y + h <= schirm[1],
          ((x, y, w, h), zeile))


st, f = fahren(["ok"] + pad("lautst") + [fertig])
check("'fertig' uebernimmt: Suche zu, Treffer bleiben",
      not st[-1]["suche"] and st[-1]["wahl"] == "volume"
      and st[-1]["n"] < 6, st[-1])
st, f = fahren(["ok"] + pad("xqxq") + [fertig, "ok"])
check("nichts gefunden: eine Zeile sagt es, OK tut nichts",
      st[-1]["n"] == 1 and st[-1]["wahl"] == "einst_nichts"
      and st[-1]["nav"] == [S], st[-1])
for tip in (tippe, pad):
    st, f = fahren(["ok"] + tip("lautst") + ["back"])
    check("Abbrechen: wieder alle Punkte", st[-1]["n"] > 90
          and not st[-1]["suche"] and st[-1]["nav"] == [S], st[-1])
st, f = fahren(["ok"] + tippe("lautst") + [fertig, "back"])
check("Zurueck aus dem Suchordner: im Systemmenue auf der Suche",
      st[-1]["nav"] == [] and st[-1]["i"] == 0, st[-1])
st, f = fahren(["ok"] + tippe("lautst") + [fertig, "back", "ok"])
check("Beim naechsten Mal faengt die Suche leer an", st[-1]["n"] > 90
      and st[-1]["suche"], st[-1])
vorher = [e[0] for e in MENU.system_items()["folders"][S]["items"]
          if e[1] == "tastenlegende"][0]
st, f = fahren(["ok"] + tippe("tastenlegende") + [fertig, "ok"])
check("Schalten aus den Treffern: neuer Stand, Treffer und Platz bleiben",
      st[-1]["wahl"] == "tastenlegende" and st[-1]["text"] != vorher
      and st[-1]["n"] == st[-2]["n"], (vorher, st[-1]))
fahren(["ok"] + tippe("tastenlegende") + [fertig, "ok"])      # zurueck
f.nav_path = [S]
knoten = f._current_node()
knoten["items"].insert(0, ("Netplay-Raeume  (Dragend Town)",
                           "netplay_raeume", None))
check("die Raumzahl schreibt die Suchzeile nicht um (ohne Gruppe)",
      not f._netplay_zahl_auffrischen()
      and knoten["items"][0][0].endswith("(Dragend Town)"))
check("das Ergebnis ist kein Tupel (ginge sonst an den Roehrenprozess)",
      isinstance(f._einst_merk, list))
st, f = fahren(["search"] + tippe("aus") + ["ok"], nav=())
check("die normale Suche im Systemmenue springt wie bisher",
      st[-1]["nav"] == [] and st[-1]["n"] == st[0]["n"], st[-1])

# ---------------------------------------------------------------------
print()
print("Test 6: die Zeilen des Dragend-OSD")
# ---------------------------------------------------------------------
sys.path.insert(0, os.path.join(REPO, "dragend_osd"))
import menue_dazu as M                                   # noqa: E402
M.zeilen = lambda: [("Dragend-OSD: AN", "dosd_osd", None),
                    ("Beim Einschalten: AN", "dosd_auto", None),
                    ("Original ueberspringen: AUS", "dosd_sofort", None)]
M.aussehen = lambda: [("Roehre schaerfer: AN", "dosd_fein", None),
                      ("Blende: AN", "dosd_blende", None),
                      ("Gleiten: AN", "dosd_gleiten", None),
                      ("Cover weich: AN", "dosd_weich", None)]
M.video_geht = lambda: True
M.video_stand = lambda: "beide"
if "beide" not in M.TEXTE["de"]:
    M.TEXTE["de"]["beide"] = "HDMI + CRT"
check("alle Aktionen des OSD haben einen Platz",
      set(M.ARTEN) <= set(alle) | set(O.UEBERHOLT)
      and set(dosd) <= set(M.ARTEN) | set(M.DATEIEN),
      (sorted(M.ARTEN), dosd))
check("fuer das OSD selbst hat Dragend seinen eigenen Schalter (478)",
      O.UEBERHOLT == ("dosd_osd",) and "osd_beta" in alle)
b = MENU.system_items()
M.einfuegen(b)
M.einfuegen(b)                                   # zweimal schadet nicht


def arten(name, baum=None):
    return [e[1] for e in (baum or b)["folders"][t(name)]["items"]]


check("und deshalb steht seine Zeile nirgends doppelt",
      "dosd_osd" not in [e[1] for k in b["folders"].values()
                         for e in k["items"]]
      and arten("sys_group_start").count("osd_beta") == 1)

check("Start & Updates: hinter dem Autostart",
      arten("sys_group_start")[:4] == ["autostart", "osd_beta", "dosd_auto",
                                       "dosd_sofort"],
      arten("sys_group_start"))
check("Bild & Roehre: hinter Menue-Video",
      arten("sys_group_picture")[:4] == ["crtmenu", "dosd_fein",
                                         "dosd_blende", "dosd_gleiten"])
check("Aussehen: Cover weich einblenden",
      "dosd_weich" in arten("sys_group_look"))
such = b["folders"][S]["items"]
check("die Suche kennt sie, jeden einmal",
      all([e[1] for e in such].count(k) == 1 for k in dosd + ["crtmenu"]))
check("Menue-Video neu beschriftet, auch in der Suche",
      sum("HDMI + CRT" in e[0] for e in such if e[1] == "crtmenu") == 1)
alt = {"folders": {"Optionen": {"folders": {}, "items": [("x", "y", None)]},
                   "Anzeige": {"folders": {}, "items": [
                       ("Video", "crtmenu", None), ("z", "z", None)]}},
       "items": []}


class AltesTR:
    @staticmethod
    def t(k):
        return {"sys_group_behavior": "Optionen"}[k]


M.einfuegen_467(alt, AltesTR)
check("zurueckgeholtes Dragend vor 468: vorn in Optionen, wie bisher",
      [e[1] for e in alt["folders"]["Optionen"]["items"]]
      == ["dosd_osd", "dosd_auto", "dosd_sofort", "y"]
      and [e[1] for e in alt["folders"]["Anzeige"]["items"]]
      == ["crtmenu", "dosd_fein", "dosd_blende", "dosd_gleiten",
          "dosd_weich", "z"], alt)

alt = {"folders": {TR.t("sys_group_info"): {"folders": {}, "items": [
    ("Video", "crtmenu", None)]}}, "items": []}
gemerkt, sys.modules["fe.menue_ordnung"] = O, None      # ImportError
import fe                                                # noqa: E402
del fe.menue_ordnung
try:
    M.einfuegen(alt)
finally:
    sys.modules["fe.menue_ordnung"] = fe.menue_ordnung = gemerkt
check("... und dort wird die Ordnung gar nicht erst gebraucht",
      [e[1] for e in alt["folders"][TR.t("sys_group_info")]["items"]]
      == ["crtmenu", "dosd_fein", "dosd_blende", "dosd_gleiten",
          "dosd_weich"], alt)

# ---------------------------------------------------------------------
print()
print("Test 7: nichts doppelt gezaehlt")
# ---------------------------------------------------------------------
import fe.scan as SCAN                                   # noqa: E402
import fe.show as SHOW                                   # noqa: E402
b = MENU.system_items()
echte = len(b["folders"][S]["items"])
check("Zahl an der Kategorie", SCAN._count_tree_items(b) == echte,
      (SCAN._count_tree_items(b), echte))
check("--show", SHOW._zaehlen(b) == echte)
check("die Spielzahl eines gewoehnlichen Ordners stimmt weiter",
      SCAN._count_tree_items({"items": [1, 2], "folders": {
          "a": {"items": [3], "folders": {}}}}) == 3)

# ---------------------------------------------------------------------
print()
print("Test 8: nirgends mehr eine alte Gruppe")
# ---------------------------------------------------------------------
ALT = re.compile(
    r"(?:System(?:-?[Mm]en[üu]e?| menu)?\s*(?:→|->|-&gt;|&rarr;|>)\s*|unter \*"
    r"|under \*)(?:\*\*)?(?:Wartung|Optionen|Verhalten|Anzeige (?:&|&amp;) "
    r"Sound|Maintenance|Options|Display (?:&|&amp;) [Ss]ound)\b")
dateien = ["README.md", "README_DE.md", "docs/HANDBUCH.md",
           "docs/MANUAL_EN.md", "frontend/verwaltung.html",
           "pc_tools/README.md", "docs/FUNKTIONSLISTE.md"]
for muster in ("docs/*source*.html", "docs/Dragend_System_*.html",
               "frontend/*.py", "frontend/fe/*.py", "pc_tools/*.py",
               "town_bot/*.py", "Scripts/*.sh", "dragend_osd/*.txt",
               "dragend_osd/Scripts/*.sh"):
    dateien += [os.path.relpath(p, REPO)
                for p in glob.glob(os.path.join(REPO, *muster.split("/")))]
reste = []
for d in dateien:
    q = re.sub(r"\s*\n[\s#>]*", " ", text(*re.split(r"[\\/]", d)))
    for m in ALT.finditer(q):
        reste.append("%s: %s" % (d, q[max(0, m.start() - 20):m.end() + 40]))
check("%d Dateien ohne alten Weg" % len(dateien), not reste,
      "\n        " + "\n        ".join(reste))
for lang, d in (("de", "FUNKTIONSLISTE"), ("en", "FEATURE_LIST_EN")):
    sprache(lang)
    for endung, marke in ((".md", "### "), (".html", "<h3>")):
        q = text("docs", d + endung)
        weg = [g for g, _v, _m in O.GRUPPEN
               if marke + TR.t(g).replace("&", "&amp;" if marke[0] == "<"
                                          else "&") + " (" not in q]
        check("%s%s: jede Gruppe, in der richtigen Sprache" % (d, endung),
              not weg, weg)
sprache("de")
check("die alten Texte sind weg", not [
    k for k in ("sys_group_display", "sys_group_behavior",
                "sys_group_maintenance") if k in TR.TRANSLATIONS])
fq = text("frontend", "frontend.py")
zweig = fq.split('elif kind == "theme":')[1].split("elif kind ==")[0]
check("Farbschema wechseln malt das ganze Bild neu",
      "self.fb.mark_full_redraw()" in zweig
      and "self._force_full_redraw = True" in zweig)
check("Neustart-Hinweis beim Umschalten des Overlays",
      fq.count('self.draw(message=t("sys_nach_neustart"))') == 1)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
