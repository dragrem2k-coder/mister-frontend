#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kapitel 3 der Vorfuehrung: ein Spiel - von der Liste und zurueck
(Build 367).

NUTZERWUNSCH: "ein wenig durch die SNES-Liste scrollen, Super Mario
World starten, wieder ins Frontend wechseln, mal die Anleitung oeffnen,
etwas blaettern und zurueck, und einen Testbericht oeffnen und wieder
schliessen" - und "Zeitmaschine eventuell auch?"

GEPRUEFT WIRD:
  1. Name, Suche und Blaetterweg: genau "Super Mario World", sonst einer,
     der so beginnt, sonst KEINS (kein anderes Spiel wird gestartet).
  2. Ablauf (das feste Drehbuch): jede Taste einmal, zur festen Zeit,
     auch fuer wer mit timeout=0 fragt; danach nichts, am Ende "back";
     eine echte Taste bricht ab.
  3. run_core(vorfuehrung=...): kommt von selbst zurueck und merkt sich
     NICHTS (Spielzeit, Tagebuch, Erfolge, Rueckkehr-Messung, "Wie
     war's?"); ohne vorfuehrung bleibt alles wie bisher.
  4. Die Stationen im echten Frontend: SNES-Liste bis zum Spiel, Start,
     Anleitung mit Blaettern, Heft-Test nur mit bekannter Zuordnung,
     Zeitmaschine mit Rad, Effekt, Liste und zurueck in die Gegenwart.
  5. Die Kapitel stimmen (sieben, Kapitel 3 an seinem Platz).

Ausfuehren:
    python3 tools/test_vorfuehrung_spiel.py
"""
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

import fe.vorfuehrung as V                               # noqa: E402
import fe.demo as DEMO                                   # noqa: E402
import fe.bench as BENCH                                 # noqa: E402
import fe.settings as S                                  # noqa: E402

fm = H.fm
fails = []

# Der Pruefstand friert time.monotonic() ein; Ablauf und die Stationen
# warten aber wirklich. Hier laeuft die Uhr.
_echte_uhr = time.perf_counter
fm.time.monotonic = _echte_uhr


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


# -----------------------------------------------------------------------
print("Test 1: Name, Suche, Blaetterweg")
# -----------------------------------------------------------------------
check("Klammerzusaetze weg, klein",
      V.grundname("Super Mario World (USA) [!]") == "super mario world"
      and V.grundname("  Zelda  (E)  ") == "zelda")


def _sp(n, i=0):
    return (n, "game", ("/g/%d.sfc" % i, ".sfc", "SNES", None, (0, 0, 0)))


liste = [_sp("Super Mario All-Stars"), ("Hacks", "folder", "Hacks"),
         _sp("Super Mario World 2 - Yoshi's Island (USA)"),
         _sp("Super Mario World (USA)"), _sp("Zelda")]
check("genau der Name gewinnt gegen einen, der so beginnt",
      V.spiel_finden(liste) == 3)
check("sonst einer, der so beginnt",
      V.spiel_finden(liste[:3]) == 2)
check("gar keiner: None (kein anderes Spiel)",
      V.spiel_finden([_sp("Zelda"), ("Super Mario World", "folder", "x")])
      is None)
# Build 368: beim Nutzer lag es in einem Unterordner.
baum = {"items": [_sp("Super Mario World 2 - Yoshi's Island")],
        "folders": {
            "Hacks": {"items": [_sp("Super Mario World - Kaizo")],
                      "folders": {}},
            "S": {"items": [_sp("Star Fox")], "folders": {
                "Super": {"items": [_sp("Super Mario World (USA)")],
                          "folders": {}}}}}}
check("Unterordner: genau der Name, auch tiefer, gewinnt gegen einen, der "
      "so beginnt", V.spiel_pfad_finden(baum) == ["S", "Super"],
      V.spiel_pfad_finden(baum))
check("oberste Ebene: leerer Pfad",
      V.spiel_pfad_finden({"items": [_sp("Super Mario World (USA)")]}) == [])
check("nur einer, der so beginnt: dessen Ordner",
      V.spiel_pfad_finden({"items": [], "folders": {"Hacks": {
          "items": [_sp("Super Mario World - Kaizo")]}}}) == ["Hacks"])
check("nirgends: None", V.spiel_pfad_finden(
    {"items": [_sp("Zelda")], "folders": {"X": {"items": []}}}) is None)
z = V.scroll_ziele(2800)
check("Blaetterweg: steigend, endet am Spiel, die letzten 8 einzeln, "
      "hoechstens 28 Bilder",
      z == sorted(z) and z[-1] == 2800 and z[-8:] == list(range(2793, 2801))
      and len(z) <= 28 and len(set(z)) == len(z), (len(z), z[:3], z[-9:]))
check("kurze Wege ganz einzeln", V.scroll_ziele(5) == [1, 2, 3, 4, 5])
check("schon da: nichts", V.scroll_ziele(0) == [])

# -----------------------------------------------------------------------
print("Test 2: Ablauf - das feste Drehbuch")
# -----------------------------------------------------------------------


class Still(object):
    def __init__(self):
        self.taste = None

    def read_action(self, timeout=None):
        if self.taste:
            t, self.taste = self.taste, None
            return t
        if timeout:
            time.sleep(min(timeout, 0.01))
        return None


echt = Still()
a = V.Ablauf(echt, ("right", "right", "down"), 0.1,
             time.monotonic() + 0.8, erster=0.15)
gesehen = []
t0 = time.monotonic()
while time.monotonic() - t0 < 1.0:
    k = a.read_action(timeout=0)
    if k is not None:
        gesehen.append((k, round(time.monotonic() - t0, 2)))
        if k == "back":
            break
    time.sleep(0.02)
namen = [k for k, _t in gesehen]
check("mit timeout=0: jede Taste genau einmal, dann am Ende 'back'",
      namen == ["right", "right", "down", "back"], gesehen)
check("die erste nach 'erster', die naechsten je 'pause'",
      0.13 <= gesehen[0][1] <= 0.6 and 0.08 <= gesehen[1][1] - gesehen[0][1]
      <= 0.45, gesehen)
echt.taste = "left"
a = V.Ablauf(echt, ("right",), 1.0, time.monotonic() + 5.0, erster=2.0)
k = a.read_action(timeout=0.2)
check("eine echte Taste bricht ab", k == "back" and a.abbruch
      and DEMO.LETZTE_TASTE[0] == "left")

# -----------------------------------------------------------------------
print("Test 3: run_core(vorfuehrung=...)")
# -----------------------------------------------------------------------
f = H.make_frontend(page=1, titles=["Alpha", "Super Mario World (USA)"])
f.inp.inject = lambda *a, **k: None
f._rueckkehr_wache_starten = lambda: None
protokoll = []
zustand = {"core": "MENU"}


def _launch(p):
    protokoll.append(("launch", p))
    zustand["core"] = "MENU" if p == fm.MENU_RBF else "SNES"


def _warten_spiel(bis=None):
    protokoll.append(("warten", bis))
    if bis is not None:
        return "vorfuehrung"
    zustand["core"] = "MENU"
    return "menu"


_merk = {}
for name in ("launch_core", "current_core", "record_playtime",
             "record_yearly_playtime", "record_diary_entry",
             "check_hidden_session_achievements"):
    _merk[name] = getattr(fm, name)
fm.launch_core = _launch
fm.current_core = lambda: zustand["core"]
for name in ("record_playtime", "record_yearly_playtime",
             "record_diary_entry", "check_hidden_session_achievements"):
    setattr(fm, name, (lambda n: lambda *a, **k: protokoll.append((n,))
                       )(name))
f.inp.wait_game_exit = _warten_spiel
for name in ("_rueckkehr_merken", "_wertung_nach_spiel",
             "_notify_new_achievements"):
    setattr(f, name, (lambda n: lambda *a, **k: protokoll.append((n,))
                      )(name))
f._speicher_fuer_spiel = lambda: 0
try:
    vorher = time.monotonic()
    f.run_core("/tmp/x.mgl", label="Super Mario World (USA)",
               syskey="SNES", vorfuehrung=12)
    arten = [p[0] for p in protokoll]
    check("das Spiel lief, mit Ende nach 12 s an die Wartefunktion",
          ("launch", "/tmp/x.mgl") in protokoll
          and any(p[0] == "warten" and p[1] is not None
                  and 11.5 <= p[1] - vorher <= 12.5 for p in protokoll),
          protokoll)
    check("von selbst zurueck ins Menue (wie die Pad-Kombination)",
          ("launch", fm.MENU_RBF) in protokoll)
    check("gemerkt wird NICHTS (Spielzeit, Tagebuch, Erfolge, Messung, "
          "Wertung)",
          not set(arten) & {"record_playtime", "record_yearly_playtime",
                            "record_diary_entry",
                            "check_hidden_session_achievements",
                            "_rueckkehr_merken", "_wertung_nach_spiel"},
          arten)
    protokoll[:] = []
    f.run_core("/tmp/y.mgl", label="Alpha", syskey="SNES")
    arten = [p[0] for p in protokoll]
    check("ohne Vorfuehrung: wie bisher (alles gemerkt, kein Zeitlimit)",
          {"record_playtime", "record_diary_entry", "_rueckkehr_merken",
           "_wertung_nach_spiel"} <= set(arten)
          and ("warten", None) in protokoll, arten)
finally:
    for name, w in _merk.items():
        setattr(fm, name, w)
q = open(os.path.join(os.path.dirname(fm.__file__), "fe", "input.py"),
         encoding="utf-8").read()
k = H.koerper(q, "wait_game_exit", "InputManager")
check("wait_game_exit(bis=...) liefert 'vorfuehrung', sonst unveraendert",
      "def wait_game_exit(self, bis=None, jede_taste=False):" in q
      and 'if bis is not None and now >= bis:\n                    return '
          '"vorfuehrung"' in k)

# Der Start selbst: Standard-Core, ohne Fragen.
f = H.make_frontend(page=1, titles=["Alpha"])
gestartet = []
f.run_core = lambda mgl, **kw: gestartet.append((mgl, kw))
_aufl, _mgl = fm.CORES.aufloesen_spiel, fm.write_mgl
fm.CORES.aufloesen_spiel = lambda rom, sk, rbf: "/media/fat/_Console/SNES.rbf"
fm.write_mgl = lambda rbf, rom, dl, ft, ix, setname=None: "/tmp/m.mgl"
try:
    ok = f.vorfuehrung_spiel_starten(
        ("Super Mario World (USA)", "game",
         ("/g/smw.sfc", ".sfc", "SNES", None, (1, "f", 0))), 12)
    check("vorfuehrung_spiel_starten: Standard-Core, 12 s",
          ok and gestartet == [("/tmp/m.mgl", {
              "label": "Super Mario World (USA)", "syskey": "SNES",
              "vorfuehrung": 12})], gestartet)
    check("ein Ordner wird nicht gestartet",
          f.vorfuehrung_spiel_starten(("Hacks", "folder", "Hacks"), 12)
          is False)
finally:
    fm.CORES.aufloesen_spiel, fm.write_mgl = _aufl, _mgl

# -----------------------------------------------------------------------
print("Test 4: die Stationen im Frontend")
# -----------------------------------------------------------------------
TITEL = ["Spiel %02d" % i for i in range(60)]
TITEL.insert(40, "Super Mario World (USA)")
f = H.make_frontend(page=0, titles=TITEL)
f.page = 1
f.cat_i = 0
n0, node, _sk = f.cats[0]
node["folders"] = {}
node["items"] = [(t_, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                               (0, 0, 0))) for i, t_ in enumerate(TITEL)]
node.pop("_display_items_cache", None)
f.cats[0] = (n0, node, "SNES")
f.page = 0
# Build 420: gestartet wird ein zufaelliges SNES-Spiel, bevorzugt eins mit
# bekanntem Kultboy-Test - hier hat nur Super Mario World einen.
import json as _json                                     # noqa: E402
import tempfile as _tempfile                             # noqa: E402
import fe.kultboy as _KB0                                # noqa: E402
_kb_merk = (_KB0.an, _KB0.ZUORDNUNG_FILE)
_KB0.ZUORDNUNG_FILE = os.path.join(_tempfile.mkdtemp(), "z.json")
with open(_KB0.ZUORDNUNG_FILE, "w", encoding="utf-8") as _f:
    _json.dump({"SNES|Super Mario World (USA)": 1234}, _f)
_KB0.an = lambda: True
v = V.Vorfuehrung(f, fm, S, BENCH, log=lambda t_: None)
t0 = time.monotonic()
akt = v._snes_live(3.0)
items = f._display_items()
check("SNES: Liste offen, Zeiger auf Super Mario World",
      akt is None and f.page == 1 and f.cat_i == 0
      and items[f.item_i][0] == "Super Mario World (USA)"
      and v._spiel == items[f.item_i], (f.page, f.item_i))
check("... und es ist auf dem Schirm (im Fenster)",
      f.scroll <= f.item_i < f.scroll + max(1, f.items_visible),
      (f.scroll, f.item_i, f.items_visible))
check("... in vertretbarer Zeit", time.monotonic() - t0 < 8.0)
# Build 368: dasselbe in einem Unterordner.
g = H.make_frontend(page=0, titles=["X"])
gn, gnode, _gs = g.cats[0]
gnode["items"] = [(t_, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                (0, 0, 0)))
                  for i, t_ in enumerate(["Spiel %02d" % i
                                          for i in range(30)])]
gnode["folders"] = {"Nintendo": {"items": [
    (t_, "game", ("/n/%d.sfc" % i, ".sfc", "SNES", None, (0, 0, 0)))
    for i, t_ in enumerate(["F-Zero (USA)", "Super Mario Kart (USA)",
                            "Super Mario World (USA)", "Zelda (USA)"])],
    "folders": {}}, "Hacks": {"items": [], "folders": {}}}
gnode.pop("_display_items_cache", None)
g.cats[0] = (gn, gnode, "SNES")
g.page = 0
vg = V.Vorfuehrung(g, fm, S, BENCH, log=lambda t_: None)
akt = vg._snes_live(4.0)
gi = g._display_items()
check("SNES im Unterordner: hineingegangen, Zeiger auf Super Mario World",
      akt is None and g.nav_path == ["Nintendo"]
      and gi[g.item_i][0] == "Super Mario World (USA)"
      and vg._spiel == gi[g.item_i], (g.nav_path, g.item_i))
check("... mit Rueckweg auf dem Stapel (wie mit dem Pad)",
      len(g._nav_position_stack) == 1)
_KB0.an, _KB0.ZUORDNUNG_FILE = _kb_merk
# Danach steht alles wie vorher - auch Ordnerpfad und Rueckweg.
g.page, g.nav_path, g._nav_position_stack = 1, [], [(3, 0)]
g.item_i = 2
vg2 = V.Vorfuehrung(g, fm, S, BENCH, log=lambda t_: None)
vg2.schritte = lambda: [V.Schritt(3, "live", "snes", 4.0,
                                  ausfuehren=vg2._snes_live)]
vg2.lauf()
check("nach der Vorfuehrung: Seite, Ordnerpfad, Rueckweg und Zeile wie "
      "vorher", g.page == 1 and g.nav_path == []
      and g._nav_position_stack == [(3, 0)] and g.item_i == 2,
      (g.page, g.nav_path, g._nav_position_stack, g.item_i))
gestartet = []
f.vorfuehrung_spiel_starten = lambda it, s: gestartet.append((it[0], s)) \
    or True
v._spiel_live(12.0)
check("Start: das gefundene Spiel, 12 s",
      gestartet == [("Super Mario World (USA)", 12.0)], gestartet)

# Anleitung: oeffnen, blaettern (mit timeout=0, wie der Betrachter fragt).
f._anleitung_zum_eintrag = lambda it: "/media/fat/docs/x.pdf"
getastet = []


def _betrachter():
    while True:
        k_ = f.inp.read_action(timeout=0)
        if k_ is not None:
            getastet.append(k_)
            if k_ == "back":
                return
        time.sleep(0.05)


f.anleitung_zeigen = _betrachter
_p = V.Ablauf.__init__


def _schnell(self, echt, schritte, pause, ende, erster=None):
    # In der Pruefung zehnmal so schnell.
    _p(self, echt, schritte, pause / 10.0,
       time.monotonic() + (ende - time.monotonic()) / 10.0,
       None if erster is None else erster / 10.0)


V.Ablauf.__init__ = _schnell
try:
    akt = v._anleitung_live(14.0)
    check("Anleitung: rechts, rechts, rechts, runter, runter, links, "
          "dann zu", getastet == ["right", "right", "right", "down",
                                  "down", "left", "back"], getastet)
    check("und danach wieder das echte Eingabegeraet",
          not isinstance(f.inp, V.Ablauf))
    f._anleitung_zum_eintrag = lambda it: None
    getastet[:] = []
    check("ohne Anleitung: uebersprungen", v._anleitung_live(14.0) is None
          and getastet == [])

    # Heft-Test: nur mit bekannter Zuordnung.
    import fe.kultboy as KB
    _kb = (KB.an, KB.zuordnung)
    geoeffnet = []
    f._kultboy_zeigen = lambda: geoeffnet.append(True)
    try:
        KB.an = lambda: True
        KB.zuordnung = lambda sk, label: None
        v._heft_live(18.0)
        check("Heft-Test ohne Zuordnung: nicht gesucht, nicht geoeffnet",
              geoeffnet == [])
        KB.zuordnung = lambda sk, label: 1234 if (
            sk == "SNES" and label == "Super Mario World (USA)") else None
        v._heft_live(18.0)
        check("mit Zuordnung: geoeffnet", geoeffnet == [True])
        KB.an = lambda: False
        geoeffnet[:] = []
        v._heft_live(18.0)
        check("Heft-Tests aus: nichts", geoeffnet == [])
    finally:
        KB.an, KB.zuordnung = _kb
finally:
    V.Ablauf.__init__ = _p

# Zeitmaschine.
import fe.zeitmaschine as ZM                             # noqa: E402
vz = ZM.Verzeichnis()
for j in (1985, 1987, 1990, 1991, 1993, 2001, 2015):
    vz.aufnehmen("SNES", "Spiel %d" % j, "game", None, j)
merk_seite = (f.page, f.cat_i, f.item_i)
f._zm_moeglich = lambda: True
f._zm_vz = vz
f._zm_veraltet = False
f._zm_vorbereiten = lambda: True
rad, effekt, ersetzt, gegenwart = [], [], [], []
f._zm_rad_zeichnen = lambda j, von, bis: rad.append(j)
f._zm_effekt = lambda von, nach: effekt.append(
    (von, nach, isinstance(f.inp, V.Ablauf) and f.inp.read_action(
        timeout=0) is None))
f._zm_ersetzen = lambda oeffnen=False: ersetzt.append(oeffnen)
f._zm_gegenwart = lambda meldung=True: gegenwart.append(meldung)
f._zm_jahr = None
_w = v._warten
v._warten = lambda s: None
try:
    v._zeitreise_live(16.0)
finally:
    v._warten = _w
check("Zeitmaschine: das Rad dreht vom Startjahr bis 1991",
      rad and rad[-1] == 1991 and rad[0] == vz.weiter(vz.startjahr(), 0)
      and all(j in vz.jahre for j in rad), rad)
check("der Effekt laeuft ganz (die Hand drueckt nichts)",
      effekt and effekt[0][1] == 1991 and effekt[0][2] is True, effekt)
check("danach die Spiele des Jahres, dann zurueck in die Gegenwart",
      ersetzt[:1] == [True] and gegenwart == [False], (ersetzt, gegenwart))
check("und man steht wieder, wo man stand",
      (f.page, f.cat_i, f.item_i) == merk_seite)
rad[:] = []
f._zm_moeglich = lambda: False
check("Zeitmaschine aus: uebersprungen",
      v._zeitreise_live(16.0) is None and rad == [])
f._zm_moeglich = lambda: True
f._zm_vz = None
vorbereitet = []
f._zm_vorbereiten = lambda: vorbereitet.append(True) or True
_off = fm.ZM.offen
fm.ZM.offen = lambda *a, **k: 500
try:
    check("noch nicht vorbereitet: uebersprungen (kein Einlesen)",
          v._zeitreise_live(16.0) is None and rad == []
          and vorbereitet == [])
finally:
    fm.ZM.offen = _off

# -----------------------------------------------------------------------
print("Test 5: die Kapitel")
# -----------------------------------------------------------------------
check("neun Kapitel (Build 427), Kapitel 3 ist das Spiel",
      len(V.KAPITEL) == 9 and "SPIEL" in V.KAPITEL[2][1][0])
f = H.make_frontend(page=0)
v = V.Vorfuehrung(f, fm, S, BENCH)
st = v.schritte()
k3 = [s_.name for s_ in st if s_.kapitel == 3]
check("Kapitel 3: SNES, Spiel, Anleitung, Heft, eigener Test, Zeitreise",
      k3 == ["snes", "spiel", "anleitung", "heft", "eigener_test",
             "zeitreise"], k3)
# Build 374: "Super Mario World koennte ruhig 20-30 Sekunden laufen, und
# bevor die Anleitung kommt 2 s laenger warten, den Testbericht auch".
_sp = [s_ for s_ in st if s_.name == "spiel"][0]
check("das Spiel laeuft 20 bis 30 Sekunden",
      20.0 <= V.SPIEL_SEKUNDEN <= 30.0 and _sp.dauer == V.SPIEL_SEKUNDEN,
      (V.SPIEL_SEKUNDEN, _sp.dauer))
check("nach dem Spiel 2 s laenger (3,5 statt 1,5), der Heft-Test 2 s "
      "laenger stehend (4 statt 2)",
      V.NACH_SPIEL == 3.5 and V.HEFT_ERSTER == 4.0)
_vq = open(V.__file__, encoding="utf-8").read()
check("... und dort auch benutzt",
      "return self._warten(NACH_SPIEL)" in _vq
      and "erster=HEFT_ERSTER" in _vq)
check("die Kapitelnummern steigen und lassen keines aus",
      [s_.kapitel for s_ in st] == sorted(s_.kapitel for s_ in st)
      and sorted(set(s_.kapitel for s_ in st)) == list(range(1, 10)))
for name in ("designs", "einstellungen", "tempo", "dein", "ergebnis"):
    se = getattr(v, "seite_" + name)()
    soll = {"designs": 4, "einstellungen": 4, "tempo": 5, "dein": 6,
            "ergebnis": 9}[name]
    check("Seite %s steht in Kapitel %d" % (name, soll), se.kapitel == soll)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
