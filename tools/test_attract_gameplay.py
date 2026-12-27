#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Attract-Modus mit Gameplay (Build 419).

NUTZERWUNSCH: "dass man aussuchen kann, ob nur Covers angezeigt werden
oder dass der Attract-Modus auch zwischen Spielen hin und her wechseln
kann, sodass man Gameplay sieht? Mit einstellbarer Zeit, wie lange es
gezeigt wird?" - "Attract Modus machen".

GEPRUEFT WIRD:
  1. Einstellungen: Art (cover -> wechsel -> gameplay), Zeit je Spiel
     (30 s bis 3 min), Vorgaben, kaputte Dateien, kein .tmp-Rest.
  2. Welche Spiele: nur erlaubte Systeme, keine .mgl, Arcade nur .mra;
     der Pool aus Konsolenspielen und allen .mra (auch in Unterordnern);
     die Wahl bevorzugt das gezeigte Cover, laesst Abgelehntes aus.
  3. Spielstaende: Neues wird entfernt, Gesichertes zurueckgeschrieben
     (Inhalt und Zeit), Fremdes nie angefasst, neue leere Ordner weg.
  4. Jede Taste: neue Taste oder Richtung meldet, was beim Start schon
     gedrueckt war (klemmende Taste, Stick-Drift) erst nach Loslassen;
     ein Geraet mit Fehler wird ausgelassen. wait_game_exit(jede_taste)
     liefert "taste"; ohne jede_taste wie bisher.
  5. run_core(attract=True): jede Taste fuehrt zurueck, der Attract-Modus
     endet; Zeit um: er laeuft weiter. Gemerkt wird nichts.
  6. _attract_gameplay(): Art "cover" spielt nie; "wechsel" spielt das
     gezeigte Spiel, danach 30 s Cover; "gameplay" gleich das naechste;
     Taste beendet; drei Fehlstarts -> nur noch Cover; Arcade ueber die
     .mra; eine .mra ohne ZIP wird nicht gestartet; Spielstaende wie
     vorher.
  7. Hauptschleife, Menue, Texte, Vorfuehrung, Systemmenue-Erklaerung.

Ausfuehren:
    python3 tools/test_attract_gameplay.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.attract_spiel as A                             # noqa: E402
import fe.input as I                                     # noqa: E402
import fe.menu as M                                      # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="attract_test_")
A.ART_DATEI = os.path.join(TMP, "fe", "attract_art")
A.ZEIT_DATEI = os.path.join(TMP, "fe", "attract_spielzeit")

# ---------------------------------------------------------------------
print("Test 1: Einstellungen")
# ---------------------------------------------------------------------
check("Vorgabe: nur Cover, 60 s", A.art_laden() == "cover"
      and A.zeit_laden() == 60)
reihe = [A.art_weiter() for _ in range(3)]
check("Art: wechsel -> gameplay -> cover", reihe
      == ["wechsel", "gameplay", "cover"], reihe)
zeiten = [A.zeit_weiter() for _ in range(len(A.ZEITEN))]
check("Zeit: 90, 120, 180, 30, 45, 60", zeiten
      == [90, 120, 180, 30, 45, 60], zeiten)
check("Zeiten: 30 s bis 3 min", A.ZEITEN == (30, 45, 60, 90, 120, 180))
check("kein .tmp-Rest", sorted(os.listdir(os.path.dirname(A.ART_DATEI)))
      == ["attract_art", "attract_spielzeit"])
for kaputt in ("", "quatsch", "COVER\x00"):
    open(A.ART_DATEI, "w").write(kaputt)
    open(A.ZEIT_DATEI, "w").write(kaputt or "77")
    if A.art_laden() != "cover" or A.zeit_laden() != 60:
        check("kaputte Datei %r -> Vorgabe" % kaputt, False)
check("kaputte Dateien -> Vorgabe", A.art_laden() == "cover"
      and A.zeit_laden() == 60)
check("Zeit als Text", (A.zeit_text(30), A.zeit_text(60), A.zeit_text(90),
                        A.zeit_text(180))
      == ("30 s", "1 min", "1,5 min", "3 min"))


def setze(art, zeit=None):
    open(A.ART_DATEI, "w").write(art)
    if zeit is not None:
        open(A.ZEIT_DATEI, "w").write(str(zeit))


# ---------------------------------------------------------------------
print()
print("Test 2: welche Spiele")
# ---------------------------------------------------------------------
def kons(name, sk, ft=0, rom=None):
    return (name, sk, (rom or "/g/%s.rom" % name, ".rom", sk, "core.rbf",
                       (1, ft, 0)))


SNES = kons("Mario", "SNES")
check("SNES-Spiel: ja", A.spielbar(SNES))
check("fertige .mgl: nein", not A.spielbar(kons("X", "SNES", ft="mgl")))
for sk in ("PSX", "MegaCD", "Saturn", "FDS", "NEOGEO", "COLECOVISION",
           "ATARILYNX", "AMIGA", "C64", "AO486", "N64", "TGFX16CD"):
    if A.spielbar(kons("X", sk)):
        check("%s darf nicht spielen" % sk, False)
check("CD, Computer, BIOS-Pflicht: nein", not any(
    A.spielbar(kons("X", sk)) for sk in ("PSX", "FDS", "NEOGEO", "C64")))
check("Arcade: nur .mra", A.spielbar(("SF2", "ARCADE", "/a/sf2.mra"))
      and not A.spielbar(("Core", "ARCADE", "/a/cores/x.rbf")))
check("kaputter Eintrag: nein", not A.spielbar(None)
      and not A.spielbar(("X", "SNES", None)))
arcade_node = {"items": [("SF2", "core", "/a/SF2.mra"),
                         ("Jtcps1", "core", "/a/cores/jtcps1.rbf")],
               "folders": {"alternatives": {
                   "items": [("SF2 (World)", "core", "/a/alt/SF2w.MRA")],
                   "folders": {}}}}
cats = [("Arcade", arcade_node, "ARCADE"), ("Scripts", {"items": [
    ("x", "core", "/s/x.mra")], "folders": {}}, None)]
pool = A.spielpool([SNES, kons("Crash", "PSX"), kons("Y", "SNES", ft="mgl")],
                   cats)
check("Pool: SNES-Spiel und beide .mra, sonst nichts", sorted(
    p[0] for p in pool) == ["Mario", "SF2", "SF2 (World)"], pool)
SONIC = kons("Sonic", "Genesis")
gezogen = {A.waehlen([SNES, SONIC], bevorzugt=SONIC)[0] for _ in range(20)}
check("das gezeigte Cover wird gespielt", gezogen == {"Sonic"}, gezogen)
crash = kons("Crash", "PSX")
gezogen = {A.waehlen([SNES], bevorzugt=crash)[0] for _ in range(20)}
check("ein gezeigtes PSX-Spiel nicht - ein anderes", gezogen == {"Mario"})
gezogen = {A.waehlen([SNES, SONIC], pruefen=lambda e: e[0] != "Mario")[0]
           for _ in range(20)}
check("Abgelehntes wird ausgelassen", gezogen == {"Sonic"}, gezogen)
check("alles abgelehnt: None", A.waehlen(
    [SNES], pruefen=lambda e: False) is None)
check("Pruefung mit Fehler: abgelehnt", A.waehlen(
    [SNES], pruefen=lambda e: 1 / 0) is None)
gezogen = {A.waehlen([SNES, SONIC], ausser=SNES)[0] for _ in range(20)}
check("nicht zweimal dasselbe hintereinander", gezogen == {"Sonic"})
check("leerer Pool: None", A.waehlen([]) is None)
check("Speicher-Namen: ROM ohne Endung; Arcade auch Name und ZIPs",
      A.stamm_namen(kons("M", "SNES", rom="/g/Super Mario (USA).sfc"))
      == {"super mario (usa)"}
      and A.stamm_namen(("SF2", "ARCADE", "/a/Street Fighter II.mra"),
                        ["Street Fighter II", "sf2.zip", None])
      == {"street fighter ii", "sf2"})

# ---------------------------------------------------------------------
print()
print("Test 3: Spielstaende")
# ---------------------------------------------------------------------
SAVES = os.path.join(TMP, "saves")


def datei(rel, inhalt, mtime=None):
    p = os.path.join(SAVES, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    if mtime is not None:
        os.utime(p, ns=(mtime, mtime))
    return p


def lesen(rel):
    with open(os.path.join(SAVES, rel), "rb") as f:
        return f.read()


mein = datei("SNES/Super Mario (USA).sav", b"MEIN", 1_000_000_000_000_000_000)
datei("SNES/Zelda.sav", b"ZELDA", 1_100_000_000_000_000_000)
datei("SNES/Gross.sav", b"x" * (A.SICHERN_MAX_DATEI + 1),
      1_200_000_000_000_000_000)
schutz = A.SpielstandSchutz(wurzel=SAVES)
n = schutz.vorher({"super mario (usa)", "gross"})
check("gesichert: nur die Datei des Spiels (die zu grosse nicht)", n == 1
      and list(schutz.sicherung) == ["SNES/Super Mario (USA).sav"])
# Das Spiel "laeuft": es ueberschreibt seinen Stand, legt eine neue Datei
# und einen neuen Ordner an, und (theoretisch) aendert sich ein fremder.
datei("SNES/Super Mario (USA).sav", b"GEANDERT")
datei("SNES/Neu.sav", b"\xff" * 8)
datei("Genesis/Sonic.sav", b"\x00")
datei("SNES/Gross.sav", b"y" * 10)
erg = schutz.nachher()
check("der eigene Stand: zurueckgeschrieben, Inhalt und Zeit",
      lesen("SNES/Super Mario (USA).sav") == b"MEIN"
      and os.stat(mein).st_mtime_ns == 1_000_000_000_000_000_000
      and erg["zurueck"] == ["SNES/Super Mario (USA).sav"], erg)
check("neue Dateien: entfernt", not os.path.exists(
    os.path.join(SAVES, "SNES/Neu.sav")) and sorted(erg["geloescht"])
    == ["Genesis/Sonic.sav", "SNES/Neu.sav"], erg)
check("neuer, leer gewordener Ordner: entfernt", not os.path.exists(
    os.path.join(SAVES, "Genesis")))
check("fremde Datei: nicht angefasst, nur gemeldet",
      lesen("SNES/Zelda.sav") == b"ZELDA"
      and lesen("SNES/Gross.sav") == b"y" * 10
      and erg["unbekannt"] == ["SNES/Gross.sav"], erg)
check("kein .tmp-Rest", not any(f.endswith(".tmp")
                                for f in os.listdir(os.path.join(SAVES,
                                                                 "SNES"))))
check("nachher ohne vorher: nichts", A.SpielstandSchutz(
    wurzel=SAVES).nachher() == {"geloescht": [], "zurueck": [],
                                "unbekannt": []})
leer = A.SpielstandSchutz(wurzel=os.path.join(TMP, "gibtsnicht"))
leer.vorher({"x"})
datei_fremd = os.path.join(TMP, "gibtsnicht")
check("ohne saves-Ordner: kein Fehler", leer.nachher()["geloescht"] == []
      and not os.path.exists(datei_fremd))

# ---------------------------------------------------------------------
print()
print("Test 4: jede Taste")
# ---------------------------------------------------------------------
class Geraet(object):
    def __init__(self, folge, achsen=None, kaputt=False, fd=None):
        self.folge = list(folge)
        self.achsen_folge = list(achsen or [{}])
        self.kaputt = kaputt
        self.fd = fd
        self.axis = {ax: (-1, 1) for ax in self.achsen_folge[0]}
        self.axis_state = {}
        self.gefragt = 0

    def tasten_jetzt(self):
        self.gefragt += 1
        if self.kaputt:
            raise OSError(19, "No such device")
        if len(self.folge) > 1:
            self._a = (self.achsen_folge.pop(0)
                       if len(self.achsen_folge) > 1
                       else self.achsen_folge[0])
            return self.folge.pop(0)
        self._a = self.achsen_folge[0]
        return self.folge[0]

    def achse_jetzt(self, ax):
        return self._a.get(ax, 0)

    def close(self):
        pass

    def grab(self, on):
        pass


def richtung(dev, ax, w):
    return -1 if w < 0 else (1 if w > 0 else 0)


def wache_lauf(geraete, runden):
    w = A.TastenWache(richtung, lambda d: sorted(d.axis))
    raus = []
    for _ in range(runden):
        raus.append(w.gedrueckt(geraete))
    return raus


r = wache_lauf({"p": Geraet([set(), set(), {304}])}, 3)
check("neue Taste: gemeldet", r == [None, None, "p"], r)
r = wache_lauf({"p": Geraet([{30}, {30}, {30}, set(), {30}])}, 5)
check("klemmende Taste: erst nach Loslassen", r == [None, None, None, None,
                                                    "p"], r)
r = wache_lauf({"p": Geraet([set()] * 4, achsen=[{16: 0}, {16: 0},
                                                  {16: 0}, {16: 1}])}, 4)
check("Steuerkreuz (Achse): gemeldet", r == [None, None, None, "p"], r)
r = wache_lauf({"p": Geraet([set()] * 5, achsen=[{0: 1}, {0: 1}, {0: 0},
                                                  {0: 1}])}, 4)
check("Stick-Drift beim Start: erst nach der Mitte", r == [None, None, None,
                                                          "p"], r)
r = wache_lauf({"p": Geraet([set()] * 3, achsen=[{0: 1}, {0: -1}])}, 2)
check("Richtung gewechselt: gemeldet", r == [None, "p"], r)
kaputt = Geraet([set()], kaputt=True)
r = wache_lauf({"k": kaputt, "p": Geraet([set(), {1}])}, 3)
check("Geraet mit Fehler: ausgelassen, einmal gefragt", r[1] == "p"
      and kaputt.gefragt == 1, (r, kaputt.gefragt))

# wait_game_exit(jede_taste=True) mit einem nachgebauten Geraet
fe = H.make_frontend(page=0)
inp = fe.inp
r_fd, w_fd = os.pipe()
_cc, _hid, _glob, _log = (I.current_core, I._find_keyboard_hidraws,
                          I.glob.glob, I.LOG)
I._find_keyboard_hidraws = lambda: []
I.glob.glob = lambda muster: [] if "hidraw" in muster else _glob(muster)
I.LOG = lambda text: None
inp.rescan = lambda: None
inp._rescan_takt = lambda: 1e9


def spielen(folge, kern_folge, **kw):
    kern = list(kern_folge)

    class Uhrgeraet(Geraet):
        def tasten_jetzt(self):
            H.NOW[0] += 0.1
            return Geraet.tasten_jetzt(self)

    I.current_core = lambda: kern.pop(0) if len(kern) > 1 else kern[0]
    inp.devices = {"/dev/input/event3": Uhrgeraet(folge, fd=r_fd)}
    inp._zustand_fehler = set()
    inp.last_scan = H.NOW[0]
    return inp.wait_game_exit(**kw)


try:
    erg = spielen([set(), set(), set(), {304}], ["SNES"] * 400 + ["MENU"],
                  bis=H.NOW[0] + 1000, jede_taste=True)
    check("wait_game_exit(jede_taste=True): eine Taste -> 'taste'",
          erg == "taste", erg)
    erg = spielen([set(), set(), set(), {304}], ["SNES"] * 30 + ["MENU"],
                  bis=H.NOW[0] + 1000)
    check("ohne jede_taste: eine Taste aendert nichts", erg == "menu", erg)
    erg = spielen([{304}], ["SNES"] * 400 + ["MENU"],
                  bis=H.NOW[0] + 3, jede_taste=True)
    check("gehaltene Taste vom Start: Zeit um -> 'vorfuehrung'",
          erg == "vorfuehrung", erg)
finally:
    I.current_core, I._find_keyboard_hidraws, I.glob.glob, I.LOG = (
        _cc, _hid, _glob, _log)
    os.close(r_fd)
    os.close(w_fd)

# ---------------------------------------------------------------------
print()
print("Test 5: run_core(attract=True)")
# ---------------------------------------------------------------------
f = H.make_frontend(page=0, titles=["Alpha"])
f.inp.inject = lambda *a, **k: None
f._rueckkehr_wache_starten = lambda: None
f._speicher_fuer_spiel = lambda: 0
protokoll = []
zustand = {"core": "MENU", "ende": "vorfuehrung"}


def _launch(p):
    protokoll.append(("launch", p))
    zustand["core"] = "MENU" if p == fm.MENU_RBF else "SNES"


def _warten(bis=None, jede_taste=False):
    protokoll.append(("warten", bis is not None, jede_taste))
    return zustand["ende"]


_merk = {n: getattr(fm, n) for n in (
    "launch_core", "current_core", "record_playtime",
    "record_yearly_playtime", "record_diary_entry",
    "check_hidden_session_achievements")}
fm.launch_core = _launch
fm.current_core = lambda: zustand["core"]
for name in ("record_playtime", "record_yearly_playtime",
             "record_diary_entry", "check_hidden_session_achievements"):
    setattr(fm, name, (lambda n: lambda *a, **k: protokoll.append((n,))
                       )(name))
f.inp.wait_game_exit = _warten
for name in ("_rueckkehr_merken", "_wertung_nach_spiel",
             "_notify_new_achievements", "_town_spielt"):
    setattr(f, name, (lambda n: lambda *a, **k: protokoll.append((n,))
                      )(name))
try:
    f.attract_mode = True
    zustand["ende"] = "taste"
    f.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES", vorfuehrung=60,
               attract=True)
    arten = [p[0] for p in protokoll]
    check("jede Taste wird abgefragt (jede_taste=True)",
          ("warten", True, True) in protokoll, protokoll)
    check("Taste: zurueck ins Menue, Attract-Modus aus",
          ("launch", fm.MENU_RBF) in protokoll and not f.attract_mode
          and f._attract_ausstieg == "taste", protokoll)
    check("gemerkt wird nichts", not set(arten) & {
        "record_playtime", "record_diary_entry", "_rueckkehr_merken",
        "_wertung_nach_spiel", "_town_spielt"}, arten)
    protokoll[:] = []
    f.attract_mode = True
    zustand["ende"] = "vorfuehrung"
    f.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES", vorfuehrung=60,
               attract=True)
    check("Zeit um: Attract-Modus laeuft weiter",
          f.attract_mode and f._attract_ausstieg == "vorfuehrung")
    protokoll[:] = []
    f.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES", vorfuehrung=60)
    check("Vorfuehrung ohne attract: wie bisher (ohne jede_taste)",
          ("warten", True, False) in protokoll, protokoll)
finally:
    for name, w in _merk.items():
        setattr(fm, name, w)

# ---------------------------------------------------------------------
print()
print("Test 6: _attract_gameplay()")
# ---------------------------------------------------------------------
A.SAVES = SAVES
MRA = os.path.join(TMP, "Street Fighter II.mra")
open(MRA, "w").write('<misterromdescription><name>Street Fighter II</name>'
                     '<rbf>jtcps1</rbf><rom index="0" zip="sf2.zip"/>'
                     '</misterromdescription>')
SF2 = ("Street Fighter II", "ARCADE", MRA)
ROM = os.path.join(TMP, "Super Mario (USA).sfc")
open(ROM, "wb").write(b"rom")
MARIO = ("Super Mario (USA)", "SNES", (ROM, ".sfc", "SNES", "SNES.rbf",
                                       (1, "f", 0)))


def neues_frontend(pool, ende="vorfuehrung", veraendern=None):
    g = H.make_frontend(page=0, titles=["Alpha"])
    g.attract_mode = True
    g._attract_game = MARIO
    g._attract_spielpool = lambda: pool
    g._hat_cover = lambda sk, name: True
    g.gestartet = []
    enden = [ende] if isinstance(ende, str) else list(ende)

    def run_core(pfad, **kw):
        g.gestartet.append((pfad, kw))
        if veraendern:
            veraendern()
        g._attract_ausstieg = enden.pop(0) if len(enden) > 1 else enden[0]
        if kw.get("attract") and g._attract_ausstieg not in (
                "vorfuehrung", "nicht_gestartet"):
            g.attract_mode = False
    g.run_core = run_core
    return g


_aufl, _mgl = fm.CORES.aufloesen_spiel, fm.write_mgl
fm.CORES.aufloesen_spiel = lambda rom, sk, rbf: "/media/fat/_Console/SNES.rbf"
fm.write_mgl = lambda rbf, rom, dl, ft, ix, setname=None, merken=True: \
    "/tmp/attract.mgl"
_pr = fm.ARCADE.Pruefung


class Pruefung(object):
    stand = fm.ARCADE.OK

    def pruefen(self, pfad):
        return {"stand": Pruefung.stand}


fm.ARCADE.Pruefung = Pruefung
try:
    setze("cover", 90)
    g = neues_frontend([MARIO])
    g._attract_gameplay()
    check("Art 'cover': nie ein Spiel", g.gestartet == [])
    g._attract_spiel_planen(erstes=True)
    check("... und kein Zeitpunkt", g._attract_spiel_next is None)

    setze("wechsel", 90)
    g = neues_frontend([SF2, MARIO])
    g._attract_spiel_planen(erstes=True)
    check("wechsel: erstes Spiel nach 30 s Cover",
          abs(g._attract_spiel_next - (H.NOW[0] + 30.0)) < 0.01)
    g._attract_gameplay()
    check("wechsel: das gezeigte Spiel, Standard-Core, 90 s, jede Taste",
          g.gestartet == [("/tmp/attract.mgl", {
              "label": "Super Mario (USA)", "syskey": "SNES",
              "vorfuehrung": 90, "attract": True})], g.gestartet)
    check("... danach wieder 30 s Cover, Attract-Modus an",
          g.attract_mode and abs(g._attract_spiel_next
                                 - (H.NOW[0] + 30.0)) < 0.01)

    setze("gameplay", 45)
    g = neues_frontend([SF2])
    g._attract_spiel_planen(erstes=True)
    check("gameplay: das erste Spiel nach 2 s",
          abs(g._attract_spiel_next - (H.NOW[0] + 2.0)) < 0.01)
    g._attract_game = ("Crash", "PSX", ("/p/c.cue", ".cue", "PSX", "x",
                                        (1, "s", 0)))
    g._attract_gameplay()
    check("gameplay: Arcade ueber die .mra, 45 s",
          g.gestartet == [(MRA, {"label": "Street Fighter II",
                                 "syskey": "ARCADE", "vorfuehrung": 45,
                                 "attract": True})], g.gestartet)
    check("... und gleich das naechste (nach der kurzen Pause)",
          abs(g._attract_spiel_next - (H.NOW[0]
                                       + A.GAMEPLAY_PAUSE_SEKUNDEN)) < 0.01)

    Pruefung.stand = fm.ARCADE.FEHLER
    g = neues_frontend([SF2])
    g._attract_gameplay()
    check("eine .mra ohne Core/ZIP: kein Start", g.gestartet == [])
    Pruefung.stand = fm.ARCADE.OK

    g = neues_frontend([MARIO], ende="taste")
    g._attract_gameplay()
    check("Taste: Attract-Modus aus, nichts mehr geplant",
          not g.attract_mode and g._attract_spiel_next is None
          and g._last_input_time == H.NOW[0])

    g = neues_frontend([MARIO], ende="nicht_gestartet")
    for _ in range(A.FEHLSTARTS_MAX):
        g._attract_gameplay()
    check("drei Fehlstarts: nur noch Cover", len(g.gestartet)
          == A.FEHLSTARTS_MAX and g.attract_mode
          and g._attract_spiel_next is None)
    g = neues_frontend([MARIO], ende=["nicht_gestartet", "vorfuehrung"])
    g._attract_gameplay()
    g._attract_gameplay()
    check("ein Fehlstart, dann geht es: weiter mit Gameplay",
          g._attract_fehlstarts == 0 and g._attract_spiel_next is not None)

    # Spielstaende im echten Ablauf
    shutil.rmtree(SAVES)
    datei("SNES/Super Mario (USA).sav", b"MEIN", 1_000_000_000_000_000_000)

    def spiel_schreibt():
        datei("SNES/Super Mario (USA).sav", b"UEBERSCHRIEBEN")
        datei("NES/Neu.sav", b"\xff")

    g = neues_frontend([MARIO], veraendern=spiel_schreibt)
    g._attract_gameplay()
    check("Spielstaende danach wie vorher", len(g.gestartet) == 1
          and lesen("SNES/Super Mario (USA).sav") == b"MEIN"
          and not os.path.exists(os.path.join(SAVES, "NES")))

    def absturz():
        datei("SNES/Neu2.sav", b"\xff")
        raise RuntimeError("Core weg")

    g = neues_frontend([MARIO], veraendern=absturz)
    try:
        g._attract_gameplay()
    except RuntimeError:
        pass
    check("auch wenn der Start abbricht: Spielstaende wie vorher",
          not os.path.exists(os.path.join(SAVES, "SNES/Neu2.sav")))
    g = neues_frontend([])
    g._attract_game = ("Crash", "PSX", ("/p/c.cue", ".cue", "PSX", "x",
                                        (1, "s", 0)))
    g._attract_gameplay()
    check("nichts Spielbares: bleibt bei den Covern", g.gestartet == []
          and g.attract_mode)
finally:
    fm.CORES.aufloesen_spiel, fm.write_mgl = _aufl, _mgl
    fm.ARCADE.Pruefung = _pr

g = H.make_frontend(page=0, titles=["Alpha"])
g.cats = [("Arcade", arcade_node, "ARCADE")] + list(g.cats)
g._attract_pool = None
p1 = g._attract_spielpool()
check("Spielpool im Frontend: mit Arcade, gemerkt",
      {"SF2", "SF2 (World)"} <= {e[0] for e in p1}
      and g._attract_spielpool() is p1)
g.cats = list(g.cats)
check("... und neu, wenn sich die Kategorien aendern",
      g._attract_spielpool() is not p1)

# ---------------------------------------------------------------------
print()
print("Test 7: Hauptschleife, Menue, Texte")
# ---------------------------------------------------------------------
QF = open(H.FRONTEND_PY, encoding="utf-8").read()
na = QF.split("    def next_action(self):")[1].split("\n    def ")[0]
check("next_action: im Attract-Modus zur Zeit 'attract_spiel'",
      'return "attract_spiel"' in na
      and na.index('return "attract_spiel"')
      < na.index("self._advance_attract()"))
hs = QF.split("act = self.next_action()")[1][:1200]
check("Hauptschleife: 'attract_spiel' -> _attract_gameplay()",
      'if act == "attract_spiel":' in hs
      and "self._attract_gameplay()" in hs)
ea = QF.split("    def _enter_attract_mode(self):")[1].split(
    "\n    def ")[0]
check("Attract-Start plant das erste Spiel",
      "self._attract_spiel_planen(erstes=True)" in ea)


def alle_aktionen(knoten):
    raus = []
    for it in knoten.get("items", ()):
        raus.append(it[1])
    for sub in knoten.get("folders", {}).values():
        raus.extend(alle_aktionen(sub))
    return raus


setze("cover")
akt = alle_aktionen(M.system_items())
check("Menue bei 'nur Cover': Art ja, Zeit nein",
      "attract_art" in akt and "attract_spielzeit" not in akt)
setze("wechsel")
akt = alle_aktionen(M.system_items())
check("Menue bei Gameplay: beide, direkt nach der Verzoegerung",
      akt.index("attract_art") == akt.index("attract_delay") + 1
      and akt.index("attract_spielzeit") == akt.index("attract_art") + 1)
check("Handler im Frontend", 'elif kind == "attract_art":' in QF
      and "ATTRACT_SPIEL.art_weiter()" in QF
      and 'elif kind == "attract_spielzeit":' in QF
      and "ATTRACT_SPIEL.zeit_weiter()" in QF)
import fe.translations as T                               # noqa: E402
_tr = T.TRANSLATIONS if hasattr(T, "TRANSLATIONS") else None
schluessel = ("sys_attract_art", "attract_art_cover", "attract_art_wechsel",
              "attract_art_gameplay", "sys_attract_spielzeit")
quelle_tr = open(T.__file__, encoding="utf-8").read()
check("Texte de/en", all('"%s":' % k in quelle_tr for k in schluessel))
import fe.vorfuehrung as V                                # noqa: E402
gruppe = [g_ for g_ in V.GRUPPEN if g_[0] == "bedienung"][0]
check("Vorfuehrung: in der Gruppe Bedienung",
      {"attract_art", "attract_spielzeit"} <= set(gruppe[3]))
import fe.system_texte as ST                              # noqa: E402
erkl = {k for g_ in ST.GRUPPEN for e in g_[3] for k in e["kinds"]}
check("Systemmenue erklaert beide", {"attract_art",
                                      "attract_spielzeit"} <= erkl)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
