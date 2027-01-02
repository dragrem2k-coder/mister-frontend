#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 492: die einfache Ansicht des Systemmenues.

  1. Nur die abgenickten 36 Punkte, in sechs Ordnern.
  2. Umschalten in der Hauptschleife, auch aus der Suche heraus.
  3. Die Suche findet weiter jeden Punkt und nennt den Ort.
  4. Hinweise nennen den Weg, den es in dieser Ansicht gibt.
  5. Neue Karte an, sonst alles wie bisher; Vorfuehrung zeigt alles.
  6. Die Zeilen des Dragend-OSD.

    PYTHONPATH=<Attrappen unter Windows> python3 tools/test_einfach_492.py
    EINFACH_BILD=<Ordner>   legt die Bildschirmbilder ab
"""
import os
import re
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path[:0] = [HIER, os.path.join(WURZEL, "frontend")]

import _harness as H                                       # noqa: E402
import fe.menu as MENU                                     # noqa: E402
import fe.menue_ordnung as O                               # noqa: E402
import fe.settings as SE                                   # noqa: E402
import fe.system_texte as ST                               # noqa: E402
import fe.system_texte_en as EN                            # noqa: E402
import fe.translations as TR                               # noqa: E402

fm, t = H.fm, TR.t
fails = []


def check(name, ok, hinweis=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %r" % (hinweis,)))
    if not ok:
        fails.append(name)


TMP = tempfile.mkdtemp(prefix="einfach492_")
SE.MENUE_EINFACH_FLAG = os.path.join(TMP, "menue_einfach")
SE.OVERSCAN_FILE = os.path.join(TMP, "overscan")
SE.menue_einfach_setzen(False)
BILD = os.environ.get("EINFACH_BILD")
SPRACHE = TR.CURRENT_LANG


def kinds(knoten):
    return [e[1] for e in knoten["items"]]


def tief(knoten):
    """Alle Punkte ausser denen der Suche."""
    raus = kinds(knoten)
    for k in knoten["folders"].values():
        if not k.get("suche"):
            raus += tief(k)
    return raus


# ---------------------------------------------------------------------------
print("Test 1: der Baum")
# ---------------------------------------------------------------------------
SOLL = {
    "Aussehen": 6, "Bild, Ton & Tasten": 7, "Spiele & Cover": 5,
    "Netzwerk & Handy": 3, "Town & Erfolge": 7, "System & Hilfe": 8}
TR.CURRENT_LANG = "de"
check("sechs Ordner, 36 Punkte, der Bildrand als einer",
      dict((t(g), len(p)) for g, p in O.EINFACH) == SOLL
      and sum(SOLL.values()) == 36)
check("genau die abgenickten", [p for _g, p in O.EINFACH] == [
    ("pakete", "theme", "hintergrund", "ansicht_haupt", "ansicht",
     "hauptseite"),
    ("crtmenu", "music", "volume", "remap", "padtest", "language",
     ("sys_einf_rand", ("overscan_x", "overscan_y"))),
    ("boxart_download", "gameinfo_download", "rescan", "cores", "attract"),
    ("netzwerk", "handy", "verwaltung"),
    ("town_anmelden", "town_fenster", "town_tafel", "netplay_raeume",
     "ra_status", "top10_time", "milestones"),
    ("autostart", "update_all", "setup_wizard", "erste_hilfe", "sicherung",
     "speicherplatz", "help", "version")])
flach = [x for _g, p in O.EINFACH for k in p
         for x in (k[1] if isinstance(k, tuple) else (k,))]
in_voll = [k for _g, v, m in O.GRUPPEN for k in v + m]
check("keiner doppelt, jeden gibt es auch in der vollen Ansicht",
      len(flach) == len(set(flach)) and not set(flach) - set(in_voll),
      set(flach) - set(in_voll))
check("ab Werk ist alles wie bisher", not SE.menue_einfach()
      and len(tief(MENU.system_items())) > 100
      and "voll" not in MENU.system_items())
for lang in ("de", "en"):
    TR.CURRENT_LANG = lang
    voll = MENU.system_items(einfach=False)
    b = MENU.system_items(einfach=True, cores_subcats=[("A", [("x", "core",
                          "y")])], scripts_items=[("s", "script", "s")])
    da = set(tief(voll))
    check("%s: die Suche, dann die sechs Ordner, sonst keiner" % lang,
          list(b["folders"]) == b["folge"]
          == [t(O.SUCHE)] + [t(g) for g, _p in O.EINFACH], b["folge"])
    check("%s: darunter Schalter, OSD, Neustart und Beenden" % lang,
          kinds(b) == ["menue_einfach", "osd", "reboot", "quit"]
          and b["items"][0][0] == t("sys_einf_aus")
          and dict((e[1], e[0]) for e in voll["items"])["menue_einfach"]
          == t("sys_einf_an"))
    check("%s: genau die Punkte von der Liste" % lang,
          sorted(tief(b)) == sorted([k for k in flach if k in da]
                                    + list(O.DIREKT)))
    rand = b["folders"][t("sys_einf_picture")]["folders"]
    check("%s: beide Bildraender in einem Ordner" % lang,
          list(rand) == [t("sys_einf_rand")]
          and kinds(rand[t("sys_einf_rand")]) == ["overscan_x",
                                                  "overscan_y"])
    check("%s: dieselben Zeilen wie in der vollen Ansicht" % lang, all(
        e in [x for k in voll["folders"].values() if not k.get("suche")
              for u in [k] + list(k["folders"].values())
              for x in u["items"]]
        for g, _p in O.EINFACH for e in b["folders"][t(g)]["items"]))
    such, such_v = (x["folders"][t(O.SUCHE)]["items"] for x in (b, voll))
    check("%s: die Suche kennt jeden Punkt genau einmal (%d)"
          % (lang, len(such)), sorted(kinds({"items": such}))
          == sorted(kinds({"items": such_v})) and len(such) > 100)
    ort = dict((e[1], e[0]) for e in such)
    check("%s: und sagt, wo er steht" % lang,
          ort["volume"].endswith("  (%s)" % t("sys_einf_picture"))
          and ort["overscan_x"].endswith("  (%s)" % t("sys_einf_picture"))
          and ort["schrift"].endswith("  (%s)" % t(
              "sys_einf_ort", t("sys_group_look")))
          and ort["quit"] == t("sys_quit"), ort["schrift"])
    texte = ST.in_sprache(lang)
    check("%s: jeder Ordner hat seine Erklaerung" % lang, all(
        (texte.gruppe_zu(g) or ("",))[0] == t(g) and texte.gruppe_zu(g)[1]
        for g, _p in O.EINFACH))
check("dieselben Ordner in den Erklaerungen",
      ST.ordner(True) == [g for g, _p in O.EINFACH]
      and ST.ordner(False) == [g[0] for g in ST.GRUPPEN])
TR.CURRENT_LANG = "de"

# ---------------------------------------------------------------------------
print("\nTest 2: in der Hauptschleife")
# ---------------------------------------------------------------------------


class _Ende(BaseException):
    pass


class Taub:
    def __init__(self, echt):
        self.__dict__["_echt"] = echt

    def __getattr__(self, n):
        return getattr(self._echt, n)

    def read_action(self, timeout=None):
        return None

    def wache_starten(self, *a, **k):
        return None


def fahren(folge, schirm=(1920, 1080), einfach=True, bild=None):
    SE.menue_einfach_setzen(einfach)
    H.set_screen(*schirm)
    f_ = H.make_frontend(page=1)
    f_.cats = [("System", MENU.system_items(), None)]
    f_.cat_i, f_.nav_path, f_.item_i = 0, [], 0
    f_._weihnacht_an = False
    f_._beenden = f_.play_boot_animation = lambda *a, **k: None
    f_._show_max_level_boot_effect = lambda *a, **k: None
    f_.inp = Taub(f_.inp)
    rest, stand = list(folge), []

    def naechste():
        H.NOW[0] += 1.0
        L = f_._display_items()
        stand.append(dict(nav=list(f_.nav_path), wahl=L[f_.item_i][1],
                          text=L[f_.item_i][0], n=len(L), i=f_.item_i,
                          cats=id(f_.cats), alle=[e[0] for e in L],
                          stapel=len(f_._nav_position_stack)))
        if not rest:
            if BILD and bild:
                from PIL import Image
                f_.draw()
                Image.frombytes("RGBA", schirm, bytes(f_.fb.buf), "raw",
                                "BGRA").convert("RGB").save(
                    os.path.join(BILD, bild))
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


def auf(kind):
    """Den Balken auf diesen Punkt stellen, danach OK."""
    def tun(f_):
        f_.item_i = [e[1] if e[1] != "folder" else e[2]
                     for e in f_._display_items()].index(kind)
        return "ok"
    return tun


def fertig(f_):
    f_._picker_i = [a for a, _w in f_.PICKER_FELDER].index("done")
    return "ok"


for schirm in ((1920, 1080), (320, 240)):
    wo = "%dx%d: " % schirm
    for z_, was in enumerate(((), (auf(t("sys_einf_picture")),),
                              (auf("menue_einfach"),))):
        if BILD:
            fahren(was, schirm, bild="einfach_%d_%d.png" % (schirm[0], z_))
    st, f = fahren([auf("menue_einfach"), "ok"], schirm)
    echt_oz, lage = fm.ordner_zuerst, []
    for zuerst in (True, False):
        fm.ordner_zuerst = lambda z=zuerst: z
        try:
            s_, f = fahren([auf(t("sys_einf_picture"))], schirm)
        finally:
            fm.ordner_zuerst = echt_oz
        lage.append((s_[0]["alle"][0], s_[1]["alle"][-1]))
    check(wo + "Ordner oben, der Bildrand unten - egal wie die Spiele stehen",
          lage == [(t(O.SUCHE) + "/", t("sys_einf_rand") + "/")] * 2, lage)
    check(wo + "vorher elf Zeilen", st[0]["n"] == 11, st[0]["n"])
    check(wo + "'Alle Einstellungen zeigen': fuenfzehn Gruppen dazu, man "
          "bleibt auf dem Schalter", st[1]["n"] == 20
          and st[1]["wahl"] == "menue_einfach"
          and st[1]["text"] == "Weniger Einstellungen zeigen", st[1])
    check(wo + "noch einmal: wieder einfach", st[2]["n"] == 11
          and st[2]["wahl"] == "menue_einfach" and SE.menue_einfach(), st[2])
    check(wo + "das zweite Bild auf der Roehre merkt es",
          len(set(s["cats"] for s in st[:2])) == 2)
    st, f = fahren([auf(t("sys_einf_picture")), auf(t("sys_einf_rand")),
                    "ok", "back", "back"], schirm)
    check(wo + "Bildrand: hinein, verstellen und wieder heraus",
          st[2]["n"] == 2 and st[2]["wahl"] == "overscan_x"
          and st[3]["text"] != st[2]["text"] and st[3]["nav"] == st[2]["nav"]
          and st[4]["nav"] == [t("sys_einf_picture")]
          and st[5]["nav"] == [], st[2:])
    SE.overscan_schreiben(7, 5)
    fm.Frontend._overscan_anwenden()
st, f = fahren(["ok"] + ["letter:" + c for c in "weniger einst"]
               + [fertig, "ok"])
check("aus der Suche heraus umschalten: zurueck ins Systemmenue",
      st[-2]["wahl"] == "menue_einfach" and st[-1]["nav"] == []
      and st[-1]["stapel"] == 0 and st[-1]["wahl"] == "menue_einfach"
      and st[-1]["n"] == 20 and not SE.menue_einfach(), st[-2:])
st, f = fahren(["ok"] + ["letter:" + c for c in "tastenleg"] + [fertig, "ok"])
check("ein ausgeblendeter Schalter geht aus der Suche, man bleibt dort",
      st[-1]["wahl"] == "tastenlegende" and st[-1]["nav"] == [t(O.SUCHE)]
      and st[-1]["text"] != st[-2]["text"]
      and st[-1]["text"].endswith("(Alle: Listen & Hauptseite)"), st[-2:])
SE.toggle_tastenlegende()
for einfach, nr in ((True, 0), (False, 1)):
    SE.menue_einfach_setzen(einfach)
    f = H.make_frontend(page=1)
    f.cats, f.cat_i, f.nav_path = [("System", MENU.system_items(), None)], 0, []
    erkl = [f._erklaerung_zum_eintrag(e) for e in f._display_items()[1:]]
    check("jede Zeile hat eine Erklaerung (%s)" % ("einfach" if einfach
                                                   else "alle"), all(erkl))
    check("'Aussehen' erklaert sich passend", erkl[0][1][0]
          == (ST.EINFACH[0][2] if einfach else ST.GRUPPEN[0][2]), erkl[0])

# ---------------------------------------------------------------------------
print("\nTest 3: die Wege in den Hinweisen")
# ---------------------------------------------------------------------------
SE.menue_einfach_setzen(False)
MENU.system_items()
mit_weg = sorted(k for k, v in TR.TRANSLATIONS.items()
                 if any(re.search(r"System\s*(->|→|>)", s)
                        for s in v.values()))
check("jeder Text mit einem Weg steht in WEGE (%d)" % len(mit_weg),
      mit_weg == sorted(O.WEGE), set(mit_weg) ^ set(O.WEGE))
vorher = dict((k, dict(TR.TRANSLATIONS[k])) for k in O.WEGE)
MENU.system_items(einfach=True)
einmal = dict((k, dict(TR.TRANSLATIONS[k])) for k in O.WEGE)
MENU.system_items(einfach=True)
check("zweimal hintereinander aendert nichts mehr",
      einmal == dict((k, dict(TR.TRANSLATIONS[k])) for k in O.WEGE))


def name(k, l_):
    return TR.TRANSLATIONS[k][l_]


falsch = []
for k, ziel in O.WEGE.items():
    for l_, s in einmal[k].items():
        m = re.search(r"System\s*(?:->|→|>)\s*(.*)", s)
        if ziel == "":
            gut = not m and "%s -> Post" % name("town_cat", l_) in s
        else:
            soll = ziel[0] if isinstance(ziel, tuple) else \
                ziel or "sys_einf_aus"
            gut = bool(m) and m.group(1).startswith(name(soll, l_))
            # was danach kommt, gibt es dort auch
            if gut and isinstance(ziel, str):
                gut = not any(m.group(1)[len(name(soll, l_)):].lstrip(
                    " ->→").startswith(name(g, l_))
                    for g, _v, _m in O.GRUPPEN)
        if not gut or s.count("%") != vorher[k][l_].count("%"):
            falsch.append((k, l_, s))
check("einfach: jeder Weg fuehrt zu einem Ordner, den es gibt", not falsch,
      falsch)
check("Spieleliste neu einlesen", "System → Spiele & Cover → Spieleliste neu "
      "einlesen" in einmal["pl_name"]["de"], einmal["pl_name"]["de"])
check("was es nur in der vollen Ansicht gibt, sagt den Schalter dazu",
      "System > Alle Einstellungen zeigen > Attract & Zufall > "
      in einmal["zz_keine_spiele"]["de"], einmal["zz_keine_spiele"]["de"])
MENU.system_items(einfach=False)
check("zurueck: alle Texte wie vorher", vorher == dict(
    (k, dict(TR.TRANSLATIONS[k])) for k in O.WEGE))

# ---------------------------------------------------------------------------
print("\nTest 4: neue Karte und Vorfuehrung")
# ---------------------------------------------------------------------------
with open(os.path.join(WURZEL, "frontend", "frontend.py"),
          encoding="utf-8") as d:
    QUELLE = d.read()
i = QUELLE.index("if HS.neu_einrichten((")
check("nur auf einer neuen Karte und vor dem ersten Aufbau",
      QUELLE.count("menue_einfach_setzen(True)") == 1
      and i < QUELLE.index("menue_einfach_setzen(True)")
      < QUELLE.index("self.build_categories()", i))
import fe.art, fe.bench, fe.masken, fe.schriften           # noqa: E401,E402,F401
import fe.vorfuehrung as VF                                # noqa: E402
echt_lauf = VF.lauf
sys.modules.setdefault(fm.Frontend.__module__, fm)
for einfach in (True, False):
    for bruch in (False, True):
        SE.menue_einfach_setzen(einfach)
        f = H.make_frontend(page=1)
        f.cats = [("System", MENU.system_items(), None)]
        f.cat_i, gesehen, meldung = 0, [], []

        def lauf(fe, *a, **k):
            gesehen.append(len(fe.cats[0][1]["folders"]))
            if bruch:
                raise RuntimeError("probe")
            return True
        VF.lauf = lauf
        alte = f.cats
        fm.LOG, echt_log = lambda z: meldung.append(z), fm.LOG
        try:
            f._vorfuehrung_zeigen()
        finally:
            VF.lauf, fm.LOG = echt_lauf, echt_log
        check("Vorfuehrung zeigt alle Gruppen, danach wie vorher (%s%s)"
              % ("einfach" if einfach else "alle", ", Fehler" * bruch),
              gesehen and gesehen[0] >= 16 and ("voll" in f.cats[0][1]) == einfach
              and not f._menue_voll and SE.menue_einfach() == einfach
              and (f.cats is alte) == (not einfach), (gesehen, meldung))

# ---------------------------------------------------------------------------
print("\nTest 5: das Dragend-OSD")
# ---------------------------------------------------------------------------
SE.menue_einfach_setzen(True)
b = MENU.system_items()
MENU.system_items(einfach=True)
O.einordnen(b, [("Menue-Video: HDMI + CRT", "crtmenu", None),
                ("Roehre fein: AN", "dosd_fein", None)], t)
bild = b["folders"][t("sys_einf_picture")]
check("seine Zeile ersetzt die von Dragend, am selben Platz",
      bild["items"][0][:2] == ("Menue-Video: HDMI + CRT", "crtmenu")
      and kinds(bild).count("crtmenu") == 1)
check("seine eigenen stehen nur in der Suche",
      "dosd_fein" not in tief(b) and [
          e[0] for e in b["folders"][t(O.SUCHE)]["items"]
          if e[1] == "dosd_fein"]
      == ["Roehre fein: AN  (Alle: %s)" % t("sys_group_picture")])
check("die Ordner bleiben in ihrer Reihenfolge",
      list(b["folders"]) == b["folge"])

SE.menue_einfach_setzen(False)
MENU.system_items()
TR.CURRENT_LANG = SPRACHE
shutil.rmtree(TMP, ignore_errors=True)
print()
print("ALLES OK" if not fails else "FEHLER: %s" % fails)
sys.exit(1 if fails else 0)
