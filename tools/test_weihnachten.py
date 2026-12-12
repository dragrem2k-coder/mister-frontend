#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Weihnachts-Deko (Build 342).

NUTZERWUNSCH: fallender Schnee, eine Muetze am "M", eine warmweisse
Lichterkette, Wichtel-Zock statt Zufalls-Zock - von selbst vom 1.12.
bis 6.1., und "wer es nicht will sollte es in system mit schalter an
und ausschalten koennen".

GEPRUEFT WIRD:
  1. Zeitraum und Schalter: auto/an/aus, Unbekanntes zaehlt als auto,
     der Schalter laeuft auto -> an -> aus -> auto; die Umgebung und
     ERZWUNGEN gehen vor.
  2. Das Mischen ueber grosse Ganzzahlen rechnet Punkt fuer Punkt
     dasselbe wie die Formel; das vierte Byte bleibt unberuehrt.
  3. malen() ist wiederholbar: zweimal gemalt = einmal gemalt, und nach
     einem neu geschriebenen Titel liegt die Muetze wieder genau so da
     (kein doppeltes Abdunkeln der weichen Raender). Am Schirmrand wird
     abgeschnitten statt abgestuerzt.
  4. Die Lichterkette endet samt Lichthof ueber dem Titel; bei zu
     schmalem Rand gibt es keine.
  5. Schnee raeumt sich selbst weg: nach wischen() ist der Puffer
     wieder das saubere Bild - auch wenn dazwischen jemand ueber einen
     Teil der Flocken gezeichnet hat.
  6. Im echten Frontend: Schnee faellt nur im Leerlauf, Puffer und
     Schirm bleiben dabei deckungsgleich, _schnee_weg() hinterlaesst
     beides sauber; kein Schnee bei Fenster, Navigation, Attract,
     anderer Seite oder ausgeschalteter Deko.
  7. Hauptseite: Muetze und Kette in allen sechs Ansichten; der
     schnelle Teil-Neuaufbau aendert daran keinen Bildpunkt.
  8. Wichtel-Zock: Uebersetzung, Wiedererkennen in fe/hauptseite.py und
     fe/art.py, Umbenennen an Ort und Stelle, und zurueck.
  9. Der Menuepunkt und seine Behandlung; Bench und Pruefstand
     schalten die Deko ab; die Bilder sind alle da.

Ausfuehren:
    python3 tools/test_weihnachten.py
"""
import os
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

import fe.settings as SE                                 # noqa: E402
import fe.translations as TR                             # noqa: E402
import fe.weihnachten as WN                              # noqa: E402
import fe.hauptseite as HS                               # noqa: E402
import fe.art as ART                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lt(m, d):
    return time.struct_time((2026, m, d, 12, 0, 0, 0, 1, 0))


print(__doc__.strip().split("\n")[0])
print()
TMP = tempfile.mkdtemp(prefix="weihnacht_")
_alt_datei = SE.WEIHNACHTEN_FILE
SE.WEIHNACHTEN_FILE = os.path.join(TMP, "weihnachten")

# ---------------------------------------------------------------------------
print("Test 1: Zeitraum und Schalter")
# ---------------------------------------------------------------------------
WN.ERZWUNGEN = None
os.environ.pop("DRAGEND_WEIHNACHTEN", None)
H._zwischenspeicher_leeren()
check("ohne Datei: auto", SE.load_weihnachten() == "auto")
tage = [((11, 30), False), ((12, 1), True), ((12, 24), True),
        ((12, 31), True), ((1, 1), True), ((1, 6), True), ((1, 7), False),
        ((7, 15), False)]
check("auto: genau 1.12. bis 6.1.",
      all(WN.aktiv(lt(m, d)) == soll for (m, d), soll in tage),
      [(m, d, WN.aktiv(lt(m, d))) for (m, d), _s in tage])
stufen = [SE.cycle_weihnachten() for _ in range(3)]
check("Schalter: auto -> an -> aus -> auto", stufen == ["an", "aus", "auto"],
      stufen)
with open(SE.WEIHNACHTEN_FILE, "w") as f:
    f.write("an\n")
H._zwischenspeicher_leeren()
check("an: auch im Juli", WN.aktiv(lt(7, 15)) is True)
with open(SE.WEIHNACHTEN_FILE, "w") as f:
    f.write("aus")
H._zwischenspeicher_leeren()
check("aus: auch an Heiligabend", WN.aktiv(lt(12, 24)) is False)
with open(SE.WEIHNACHTEN_FILE, "w") as f:
    f.write("Quatsch")
H._zwischenspeicher_leeren()
check("Unbekanntes zaehlt als auto", SE.load_weihnachten() == "auto")
os.environ["DRAGEND_WEIHNACHTEN"] = "an"
check("Umgebung geht vor dem Datum", WN.aktiv(lt(7, 15)) is True)
os.environ.pop("DRAGEND_WEIHNACHTEN")
WN.ERZWUNGEN = False
check("ERZWUNGEN geht vor allem", WN.aktiv(lt(12, 24)) is False)

# ---------------------------------------------------------------------------
print()
print("Test 2: das Mischen rechnet richtig")
# ---------------------------------------------------------------------------
import random                                            # noqa: E402
rnd = random.Random(7)


def referenz(b, unter):
    out = bytearray(len(unter))
    for p in range(b.w * b.h):
        q = WN._STUFE[b.roh[p * 4 + 3]]
        for c in range(3):
            out[p * 4 + c] = (unter[p * 4 + c] * (15 - q) // 15
                              + b.roh[p * 4 + c] * q // 15)
        out[p * 4 + 3] = unter[p * 4 + 3]
    return bytes(out)


for name in ("muetze_2", "birne_3a", "birne_1b"):
    b = WN.bild(name)
    unter = bytes(rnd.randrange(256) for _ in range(b.laenge))
    check("%s: Punkt fuer Punkt wie die Formel" % name,
          b.mischen(unter) == referenz(b, unter))
b = WN.bild("muetze_3")
check("die Muetze hat weiche Raender (mehrere Zwischenstufen)",
      len(b.stufen) >= 8, len(b.stufen))

# ---------------------------------------------------------------------------
print()
print("Test 3: malen() ist wiederholbar")
# ---------------------------------------------------------------------------


class FB(object):
    def __init__(self, w, h, farbe=(11, 13, 19)):
        self.width, self.height, self.stride = w, h, w * 4
        self.buf = bytearray(bytes((farbe[2], farbe[1], farbe[0], 0))
                             * (w * h))

    @staticmethod
    def px(rgb):
        return bytes((rgb[2], rgb[1], rgb[0], 0))

    def block(self, x, y, w, h, rgb):
        for yy in range(y, y + h):
            o = yy * self.stride + x * 4
            self.buf[o:o + w * 4] = self.px(rgb) * w


WN._STAND.clear()
fb = FB(200, 120)
fb.block(40, 40, 60, 30, (250, 250, 250))       # "Titel"
sauber = bytes(fb.buf)
b = WN.bild("muetze_2")
WN.malen(fb, b, 30, 10)
einmal = bytes(fb.buf)
check("die Muetze ist zu sehen", einmal != sauber)
WN.malen(fb, b, 30, 10)
check("zweimal gemalt = einmal gemalt", bytes(fb.buf) == einmal)
fb.block(40, 40, 60, 30, (250, 250, 250))       # Titel neu geschrieben
WN.malen(fb, b, 30, 10)
check("nach neu geschriebenem Titel genau wie vorher", bytes(fb.buf) == einmal)
for _ in range(5):
    fb.block(40, 40, 60, 30, (250, 250, 250))
    WN.malen(fb, b, 30, 10)
check("auch nach fuenf Runden kein Abdunkeln", bytes(fb.buf) == einmal)
fb.block(40, 40, 60, 30, (20, 200, 20))         # Titel in anderer Farbe
WN.malen(fb, b, 30, 10)
fb2 = FB(200, 120)
fb2.block(40, 40, 60, 30, (20, 200, 20))
WN._STAND.clear()
WN.malen(fb2, b, 30, 10)
check("neuer Untergrund: wie frisch gemalt", bytes(fb.buf) == bytes(fb2.buf))
fb3 = FB(60, 40)
try:
    r = WN.malen(fb3, b, -20, -30)
    ok = r is not None and r[0] == 0 and r[1] == 0
except Exception as e:                                   # noqa: BLE001
    ok = False
    r = e
check("am Schirmrand abgeschnitten statt abgestuerzt", ok, r)
check("ganz ausserhalb: nichts", WN.malen(fb3, b, 500, 500) is None)

# ---------------------------------------------------------------------------
print()
print("Test 4: die Lichterkette")
# ---------------------------------------------------------------------------
gut = True
info = []
for W, oy, s in ((1920, 54, 3), (1280, 36, 2), (640, 24, 1), (320, 12, 1),
                 (1920, 20, 3), (1920, 100, 3)):
    plan = WN.kette_plan(W, oy, s)
    if plan is None:
        gut = False
        info.append((W, oy, "keine"))
        continue
    stuecke, birnen = plan
    for (x, y, w, d) in stuecke:
        if x < 0 or x + w > W or y < 0 or y + d > oy:
            gut = False
            info.append(("Draht", W, oy, x, y, w, d))
    for name, bx, by in birnen:
        bb = WN.bild(name)
        if bb is None or by - bb.ay + bb.h > oy or not 0 <= bx < W:
            gut = False
            info.append(("Birne", W, oy, name, by))
    if len(birnen) < 8:
        gut = False
        info.append((W, oy, len(birnen)))
check("Draht und Birnen samt Lichthof enden ueber dem Titel", gut, info)
check("zu schmaler Rand: keine Kette",
      WN.kette_plan(1920, 6, 3) is None and WN.kette_plan(1920, 0, 3) is None)

# ---------------------------------------------------------------------------
print()
print("Test 5: Schnee raeumt sich selbst weg")
# ---------------------------------------------------------------------------
fb = FB(320, 200)
fb.block(10, 10, 100, 50, (200, 40, 40))
sauber = bytes(fb.buf)
sn = WN.Schnee(320, 200, 3, seed=1)
sn.zeichnen(fb)
check("Flocken liegen", bytes(fb.buf) != sauber and len(sn.gezeichnet) > 20,
      len(sn.gezeichnet))
sn.wischen(fb)
check("nach wischen() wieder das saubere Bild", bytes(fb.buf) == sauber)
for _ in range(30):
    sn.schritt(0.05)
    sn.wischen(fb)
    sn.zeichnen(fb)
sn.wischen(fb)
check("nach 30 Schritten sauber", bytes(fb.buf) == sauber)
sn.zeichnen(fb)
fb.block(0, 80, 320, 30, (30, 90, 200))          # Laufschrift o.ae.
soll = FB(320, 200)
soll.block(10, 10, 100, 50, (200, 40, 40))
soll.block(0, 80, 320, 30, (30, 90, 200))
sn.wischen(fb)
check("dazwischen uebermalt: das Neue bleibt, der Rest wird sauber",
      bytes(fb.buf) == bytes(soll.buf))
roehre = WN.Schnee(320, 240, 1, seed=2)
check("Roehre: weniger und kleinere Flocken",
      len(roehre.flocken) == WN.SCHNEE_ZAHL_ROEHRE
      and max(len(f) for f in roehre.formen) <= 2,
      (len(roehre.flocken), [len(f) for f in roehre.formen]))

# ---------------------------------------------------------------------------
print()
print("Test 6: Schnee im echten Frontend")
# ---------------------------------------------------------------------------
WN.ERZWUNGEN = True
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
check("aktiv beim Start erkannt", fe._weihnacht_an is True)
fe.draw()
sauber = bytes(fe.fb.buf)
check("Schirm = Puffer nach draw()", bytes(fe.fb.mm) == sauber)
fe._last_input_time = H.NOW[0] - 5.0


def ticks(n, dialog=False, nav=False):
    for _ in range(n):
        H.NOW[0] += 0.06
        fe._schnee_tick(dialog, nav)


ticks(5)
check("im Leerlauf faellt Schnee",
      fe._schnee is not None and len(fe._schnee.gezeichnet) > 20
      and bytes(fe.fb.buf) != sauber)
check("Puffer und Schirm bleiben deckungsgleich",
      bytes(fe.fb.mm) == bytes(fe.fb.buf))
fe._schnee_weg()
check("_schnee_weg(): Puffer wieder sauber", bytes(fe.fb.buf) == sauber)
check("_schnee_weg(): Schirm wieder sauber", bytes(fe.fb.mm) == sauber)
# Build 371: der Schnee bleibt beim Druecken liegen.
def stellen():
    return [(g[0], g[1]) for g in fe._schnee.gezeichnet]


ticks(3)
vorher = stellen()
schirm = bytes(fe.fb.mm)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
check("sanft geraeumt: im Puffer weg, auf dem Schirm noch da",
      bytes(fe.fb.buf) == sauber and bytes(fe.fb.mm) == schirm
      and fe.fb.vor_flip is not None)
fe.fb.flip()
check("... und vor dem Flip an derselben Stelle wieder eingesetzt",
      stellen() == vorher and bytes(fe.fb.buf) == schirm
      and bytes(fe.fb.mm) == schirm and fe.fb.vor_flip is None)
ticks(2)
vorher = stellen()
fe.draw()
check("draw(): der Schnee bleibt liegen, an derselben Stelle",
      stellen() == vorher and bytes(fe.fb.mm) == bytes(fe.fb.buf)
      and bytes(fe.fb.buf) != sauber)
fe._schnee_weg()
_nach = bytes(fe.fb.buf)
fe.draw()                                # dieselbe Uhrzeit, ohne Schnee
sauber = bytes(fe.fb.buf)
check("... und darunter liegt das saubere Bild (wie draw() ohne Schnee)",
      _nach == sauber and bytes(fe.fb.mm) == sauber)
ticks(2)
fe._schnee_im_draw = False
fe._schnee_weg(sanft=True)
fe.fb.flip_rechtecke([(0, 0, 8, 8)])
check("ein Fenster statt draw(): die Flocken gehen beim ersten Flip weg",
      bytes(fe.fb.buf) == sauber and bytes(fe.fb.mm) == sauber)
ticks(2)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
fe.fb.flip_rows(0, 4)
check("flip_rows: die Flocken ausserhalb des Bandes stimmen auch",
      bytes(fe.fb.mm) == bytes(fe.fb.buf) and fe._schnee.gezeichnet)
ticks(2)
fe._schnee_im_draw = False
fe._schnee_weg(sanft=True)
fe.fb.flip_rows(0, 4)
check("flip_rows aus einem Fenster: die Flocken ausserhalb des Bandes "
      "gehen auch auf dem Schirm weg",
      bytes(fe.fb.buf) == sauber and bytes(fe.fb.mm) == sauber)
ticks(2)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
fe.confirm_quit = True
fe.fb.flip()
fe.confirm_quit = False
check("mit offenem Fenster wird nicht wieder eingesetzt",
      bytes(fe.fb.buf) == sauber and bytes(fe.fb.mm) == sauber)
ticks(2)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
H.NOW[0] += 0.06
fe._schnee_tick(False, True)
check("sanft geraeumt, aber nichts geflippt: der naechste Takt bereinigt",
      bytes(fe.fb.mm) == bytes(fe.fb.buf) and fe.fb.vor_flip is None
      and not fe._schnee_offen)
check("... und zeichnet die Flocken dabei nur einmal",
      fe._schnee.gezeichnet
      and len(fe._schnee.gezeichnet) == len(set(stellen())),
      (len(fe._schnee.gezeichnet), len(set(stellen()))))
fe._schnee_weg()
ticks(2)
vorher = stellen()
ticks(3, nav=True)
check("kurz nach einer Taste: liegt, steht still",
      stellen() == vorher and bytes(fe.fb.mm) == bytes(fe.fb.buf))
ticks(2)
check("... und faellt danach weiter", stellen() != vorher)
_held = getattr(fe.inp, "held", None)
# Build 372: so setzt der Eingabeweg die Taste im Moment des Drueckens -
# die erste Wiederholung kommt erst 0,4 s spaeter. Das ist ein normaler
# Tastendruck und darf den Schnee NICHT wegnehmen.
fe.inp.held = (30, "down", H.NOW[0] + 0.4, 0.1)
ticks(1)
vorher = stellen()
schirm = bytes(fe.fb.mm)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
check("Taste gerade gedrueckt (noch keine Wiederholung): sanft, der "
      "Schirm behaelt den Schnee",
      bytes(fe.fb.mm) == schirm and fe.fb.vor_flip is not None)
fe.draw()
check("... und nach dem Neuzeichnen liegt er an derselben Stelle",
      stellen() == vorher and bytes(fe.fb.mm) == bytes(fe.fb.buf))
H.NOW[0] += 0.06
fe._schnee_tick(False, True)
check("... und der Takt laesst ihn liegen", stellen() == vorher)
# Build 372: Hoch/Runter geht nicht ueber draw(), sondern ueber den
# leichten Weg (_draw_navigate_cats/_items) - auch dort bleibt er liegen.
fe.inp.held = None
ticks(2)
vorher = stellen()
fe._schnee_im_draw = False
fe._schnee_weg(sanft=True)               # so wie next_action() vor "return act"
_alt_i = fe.cat_i
fe.cat_i = (fe.cat_i + 1) % len(fe.cats)
_leicht = fe._draw_navigate_cats(_alt_i)
if not _leicht:
    fe.draw()
check("Hoch/Runter auf der Hauptseite: der Schnee bleibt an derselben "
      "Stelle", stellen() == vorher and bytes(fe.fb.mm) == bytes(fe.fb.buf),
      _leicht)
fe.cat_i = _alt_i
fe._schnee_weg()
fe.draw()
sauber = bytes(fe.fb.buf)                # die Seite wie vorher, ohne Schnee
ticks(1)
# Die Wiederholung hat angefangen: jetzt ist die Taste GEHALTEN.
fe.inp.held = (30, "down", H.NOW[0] - 0.01, 0.1)
fe._schnee_im_draw = True
fe._schnee_weg(sanft=True)
check("gehaltene Taste: wie bisher ganz weg, Puffer und Schirm",
      bytes(fe.fb.buf) == sauber and bytes(fe.fb.mm) == sauber
      and fe.fb.vor_flip is None)
ticks(3, nav=True)
check("gehaltene Taste: kein Schnee", not fe._schnee.gezeichnet)
fe.inp.held = _held
fe._schnee_weg()
# Build 406: nach einem ECHTEN Tastendruck (next_action setzt
# _last_input_time) pausiert der Schnee eine Sekunde - weg aus Puffer UND
# Schirm, kein Wiedereinsetzen beim Neuzeichnen, danach an derselben
# Stelle zurueck. Bench 32: mit liegendem Schnee kostete jeder Druck
# 19 ms mehr.
check("Pause nach einer Taste: eine Sekunde", WN.SCHNEE_RUHE == 1.0)
fe._last_input_time = H.NOW[0] - 5.0
fe.draw()
sauber406 = bytes(fe.fb.buf)
ticks(3)
vorher406 = stellen()
check("vorher liegt Schnee", len(vorher406) > 20)
fe._last_input_time = H.NOW[0]           # wie next_action() beim Druck
fe._schnee_im_draw = False
fe._schnee_weg(sanft=True)
_alt_i = fe.cat_i
fe.cat_i = (fe.cat_i + 1) % len(fe.cats)
if not fe._draw_navigate_cats(_alt_i):
    fe.draw()
check("Taste gedrueckt: der Schnee ist weg - im Puffer und auf dem Schirm",
      not fe._schnee.gezeichnet and bytes(fe.fb.mm) == bytes(fe.fb.buf)
      and fe.fb.vor_flip is None)
fe.cat_i = _alt_i
fe.draw()
check("... und ein weiteres Neuzeichnen setzt ihn nicht wieder ein",
      not fe._schnee.gezeichnet and bytes(fe.fb.buf) == sauber406)
for _ in range(15):                      # 0,9 s Leerlauf
    H.NOW[0] += 0.06
    fe._schnee_tick(False, False)
check("in der Sekunde danach faellt keiner",
      not fe._schnee.gezeichnet and bytes(fe.fb.buf) == sauber406)
_t406 = H.NOW[0]
fe._last_input_time = H.NOW[0]           # noch ein Druck: kostet nichts
fe._schnee_weg(sanft=True)
check("weitere Tasten in der Pause: nichts zu raeumen",
      fe.fb.vor_flip is None and not fe._schnee_offen)
H.NOW[0] = _t406 + 1.0
fe._schnee_tick(False, False)
check("nach einer Sekunde Ruhe: wieder da, an derselben Stelle",
      stellen() == vorher406 and bytes(fe.fb.mm) == bytes(fe.fb.buf))
fe.attract_mode = True
fe._last_input_time = H.NOW[0]
check("im Attract-Modus haelt die Pause nichts auf",
      fe._schnee_einsetzen_erlaubt())
fe.attract_mode = False
fe._last_input_time = H.NOW[0] - 5.0
fe._schnee_weg()
for label, kw, vorher in (("kein Schnee bei offenem Fenster", {"dialog": True}, None),
                          ("kein Schnee auf anderer Seite", {},
                           lambda: setattr(fe, "page", 2))):
    fe.page = 0
    fe.attract_mode = False
    fe._last_input_time = H.NOW[0] - 5.0
    ticks(2)
    if vorher:
        vorher()
    ticks(2, **kw)
    check(label, not fe._schnee.gezeichnet
          and bytes(fe.fb.mm) == bytes(fe.fb.buf))
fe.page = 0
fe.attract_mode = False
fe._last_input_time = H.NOW[0] - 5.0
# Build 372: auch im Attract-Modus ("wenn der Attract-Modus laeuft, faellt
# kein Schnee mehr - geht das dort nicht?").
fe._schnee_weg()
# Ohne Cover findet der Pruefstand kein Spiel - eines vorgeben.
_spiel = ("Testspiel", "SNES", "/f/0.sfc")
fe._attract_waehlen = lambda ausser=None: _spiel
fe._attract_games_pool = lambda: [_spiel]
fe._enter_attract_mode()
if fe.attract_mode:
    ticks(3)
    check("Attract-Modus: es schneit",
          fe._schnee.gezeichnet and bytes(fe.fb.mm) == bytes(fe.fb.buf))
    vorher = stellen()
    fe._advance_attract()
    check("Attract-Modus: das naechste Spiel - der Schnee bleibt liegen",
          stellen() == vorher and bytes(fe.fb.mm) == bytes(fe.fb.buf))
    ticks(2)
    check("... und faellt weiter", stellen() != vorher
          and bytes(fe.fb.mm) == bytes(fe.fb.buf))
    fe._schnee_weg()
    _a = bytes(fe.fb.buf)
    fe.draw()
    check("... darunter das saubere Bild des Spiels", bytes(fe.fb.buf) == _a)
else:
    check("Attract-Modus liess sich im Pruefstand starten", False)
fe.attract_mode = False
import re                                                # noqa: E402
_nq = H.nur_code(H.koerper(open(H.FRONTEND_PY, encoding="utf-8").read(),
                           "next_action"))
_ia = re.search(r"if self\.attract_mode:\n\s*timeout = 1\.0", _nq)
check("Attract-Modus: der Leerlauf wacht im Takt des Schnees auf",
      _ia and re.search(r'if getattr\(self, "_weihnacht_an", False\):\s*'
                        r'timeout = WEIHNACHT\.SCHNEE_TAKT',
                        _nq[_ia.end():_ia.end() + 600]))
_ib = _nq.index("if time.monotonic() >= self._attract_change_next:")
check("Attract-Modus: der Schnee-Takt laeuft dort mit",
      "self._schnee_tick(False, False)" in _nq[_ib:_ib + 300])
fe.page = 0
fe._last_input_time = H.NOW[0] - 5.0
fe.draw()
fe._weihnacht_an = False
ticks(3)
check("Deko aus: kein Schnee", not fe._schnee.gezeichnet)
fe._weihnacht_an = True
fe.fb.vor_flip = lambda: 1 / 0
fe.fb.flip()
check("ein Fehler im Haken kostet kein Bild",
      bytes(fe.fb.mm) == bytes(fe.fb.buf) and fe.fb.vor_flip is None)
quelle = H.nur_code(H.koerper(open(H.FRONTEND_PY, encoding="utf-8").read(),
                              "next_action"))
import re                                                # noqa: E402
check("next_action: vor 'return act' wird der Schnee sanft weggeraeumt",
      re.search(r"self\._schnee_im_draw = False\n\s*"
                r"self\._schnee_weg\(sanft=True\)\n\s*return act\n",
                quelle))
check("next_action: vorgemerkte Aktion wie bisher ganz",
      re.search(r"self\._schnee_weg\(\)\n\s*return vorgemerkt\n", quelle))
# Build 372: der Attract-Modus raeumt nicht mehr weg (dort schneit es
# jetzt) - es bleiben vorgemerkte Aktion, "return act", Update- und
# Build-Hinweis und das Nachzeichnen.
check("next_action: vor dem Nachzeichnen und den Hinweisen",
      quelle.count("self._schnee_weg(") >= 5, quelle.count("self._schnee_weg("))
check("next_action: der Takt weckt auch, wenn gleich wieder Schnee kommt",
      "self._schnee_einsetzen_erlaubt()" in quelle)
_dq = H.nur_code(H.koerper(open(H.FRONTEND_PY, encoding="utf-8").read(),
                           "draw"))
check("draw(): raeumt sanft und meldet sich als Neuzeichnen",
      re.search(r"self\._schnee_im_draw = True\n\s*"
                r"self\._schnee_weg\(sanft=True\)", _dq))

# Gleichmaessige Schritte (Build 371)
check("30 Bilder je Sekunde", abs(WN.SCHNEE_TAKT - 1 / 30.0) < 1e-9)
gleich = True
mehrere = 0
for _s in (1, 3, 4):
    sn = WN.Schnee(1920, 1080, _s, seed=7)
    ys = [[f[1] for f in sn.flocken]]
    for _ in range(12):
        sn.schritt(WN.SCHNEE_TAKT)
        ys.append([f[1] for f in sn.flocken])
    for i, (dy, alle, versatz) in enumerate(sn.takt):
        d = [round(ys[k + 1][i] - ys[k][i], 6) for k in range(12)]
        if any(x < -1 for x in d):
            continue                      # oben wieder eingestiegen
        if alle == 1 and set(d) != {float(dy)}:
            gleich = False
        if alle > 1:
            mehrere += 1
            if sorted(set(d)) != [0.0, 1.0]:
                gleich = False
check("jede Flocke rueckt in gleichen ganzen Schritten (kein 1-2-1-2), "
      "auch die langsamen", gleich and mehrere > 0, mehrere)
_y = [f[1] for f in sn.flocken]
sn.schritt(0)
check("dt = 0: nichts bewegt sich", [f[1] for f in sn.flocken] == _y)
langsam = WN.Schnee(320, 240, 1, seed=3)
check("Roehre: langsame Flocken ruecken alle n Bilder um einen Punkt",
      any(alle > 1 for _d, alle, _v in langsam.takt)
      and all(d == 1 for d, alle, _v in langsam.takt if alle > 1))
check("next_action: der Schnee kommt als letztes in der Leerlaufrunde",
      quelle.rfind("self._schnee_tick(") > quelle.rfind("_draw_dynamic_track_marquee"))

# ---------------------------------------------------------------------------
# Bench-Abschnitt W (Build 371)
import fe.bench as BE                                    # noqa: E402
_bz = []
_erz = WN.ERZWUNGEN
WN.ERZWUNGEN = False
_an = fe._weihnacht_an
fe._weihnacht_an = False
fe.fb.vor_flip = None
BE._abschnitt_w(_bz.append, fe)
_bt = "\n".join(_bz)
check("Bench W: Schneebild und Tastendruck gemessen",
      " W  Weihnachts-Schnee" in _bt and "ein Schneebild" in _bt
      and "Schnee liegt" in _bt and "ABGEBROCHEN" not in _bt, _bz[:6])
check("Bench W: danach ist die Deko wieder, wie sie war, ohne Schnee",
      WN.ERZWUNGEN is False and fe._weihnacht_an is False
      and fe.fb.vor_flip is None
      and bytes(fe.fb.mm) == bytes(fe.fb.buf))
WN.ERZWUNGEN = _erz
fe._weihnacht_an = _an
_lq = open(BE.__file__, encoding="utf-8").read()
_lq = _lq[_lq.index("def lauf("):]
check("Bench W steht im Lauf", "_abschnitt_w(b, fe)" in _lq)

print()
print("Test 7: Muetze und Kette auf der Hauptseite")
# ---------------------------------------------------------------------------


def band(fe):
    L = fe.layout_cats()
    zl = fe.fb.stride
    unten = L["oy"] + 24 * L["s"]
    return bytes(fe.fb.buf[0:unten * zl])


for ansicht in ("liste", "raster", "galerie", "kachelwand", "dashboard",
                "karussell"):
    WN.ERZWUNGEN = True
    fe = H.make_frontend(page=0)
    fe.ansicht_haupt_setzen(ansicht)
    fe._force_full_redraw = True
    fe.draw()
    mit = band(fe)
    WN.ERZWUNGEN = False
    fe._force_full_redraw = True
    fe.fb.full_redraw_gen += 1
    fe.draw()
    ohne = band(fe)
    check("%s: Muetze und Kette sind zu sehen" % ansicht, mit != ohne)
    WN.ERZWUNGEN = True
    fe._force_full_redraw = True
    fe.fb.full_redraw_gen += 1
    fe.draw()
    check("%s: wieder eingeschaltet genau wie vorher" % ansicht,
          band(fe) == mit)
    for schritt in (1, 1, 1, -1):
        fe.cat_i = (fe.cat_i + schritt) % len(fe.cats)
        fe.draw()
    check("%s: nach vier Schritten kein Bildpunkt anders" % ansicht,
          band(fe) == mit)
WN.ERZWUNGEN = True
fe = H.make_frontend(page=0)
fe.ansicht_haupt_setzen("liste")
fe._force_full_redraw = True
fe.draw()
fe.cat_i = (fe.cat_i + 1) % len(fe.cats)
fe.draw()
check("liste: der schnelle Weg wurde dabei wirklich genommen",
      getattr(fe, "_pgc_fast_taken", False) is True)

# ---------------------------------------------------------------------------
print()
print("Test 8: Wichtel-Zock")
# ---------------------------------------------------------------------------
WN.umleitung_setzen(True)
check("Titel heisst WICHTEL-ZOCK", TR.t("zufallszock_title") == "WICHTEL-ZOCK")
check("die Aktion darunter auch",
      TR.t("sys_zufallszock_action").startswith("Wichtel-Zock"))
check("fe/hauptseite.py erkennt beide Namen",
      HS.schluessel("WICHTEL-ZOCK") == "zufallszock_title"
      and HS.schluessel("ZUFALLS-ZOCK") == "zufallszock_title")
check("fe/art.py: dieselbe Sysart in beiden Jahreszeiten",
      "alle_fassungen(\"zufallszock_title\")" in open(ART.__file__,
                                                     encoding="utf-8").read())
WN.ERZWUNGEN = False
fe = H.make_frontend(page=0)
namen = [c[0] for c in fe.cats]
check("ohne Deko: ZUFALLS-ZOCK in der Liste", "ZUFALLS-ZOCK" in namen
      and TR.t("zufallszock_title") == "ZUFALLS-ZOCK")
WN.ERZWUNGEN = True
check("Umschalten erkannt", fe._weihnacht_pruefen(sofort=True) is True)
namen = [c[0] for c in fe.cats]
check("an Ort und Stelle umbenannt", "WICHTEL-ZOCK" in namen
      and "ZUFALLS-ZOCK" not in namen, namen)
i = namen.index("WICHTEL-ZOCK")
check("die Aktion darin heisst mit",
      fe.cats[i][1]["items"][0][0].startswith("Wichtel-Zock")
      and fe.cats[i][1]["items"][0][1] == "zufallszock_draw")
WN.ERZWUNGEN = False
fe._weihnacht_pruefen(sofort=True)
namen = [c[0] for c in fe.cats]
check("und zurueck", "ZUFALLS-ZOCK" in namen and "WICHTEL-ZOCK" not in namen
      and TR.t("zufallszock_title") == "ZUFALLS-ZOCK")
check("ohne Aenderung: nichts zu tun", fe._weihnacht_pruefen(sofort=True)
      is False)

# ---------------------------------------------------------------------------
print()
print("Test 9: Menue, Bench, Pruefstand, Bilder")
# ---------------------------------------------------------------------------
menu = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "fe", "menu.py"),
            encoding="utf-8").read()
check("Menuepunkt steht in fe/menu.py", '"weihnachten", None)' in menu)
code = open(H.FRONTEND_PY, encoding="utf-8").read()
check("Behandlung: umschalten, sofort pruefen, Menue auffrischen",
      'elif kind == "weihnachten":\n' in code
      and "cycle_weihnachten()\n                            "
          "self._weihnacht_pruefen(sofort=True)" in code)
for stufe in ("auto", "an", "aus"):
    check("Beschriftung fuer %s in beiden Sprachen" % stufe,
          all(TR.TRANSLATIONS["weihnachten_" + stufe].get(l)
              for l in ("de", "en")))
check("--bench schaltet die Deko ab",
      'if sys.argv.count("--bench"):\n        WEIHNACHT.ERZWUNGEN = False' in code)
check("der Pruefstand schaltet sie ab",
      "_WEIHNACHT.ERZWUNGEN = False" in open(os.path.join(_HIER, "_harness.py"),
                                             encoding="utf-8").read())
from fe.weihnacht_bilder import BILDER                   # noqa: E402
fehlt = [n for n in ["muetze_%d" % s for s in (1, 2, 3, 4)]
         + ["birne_%d%s" % (r, v) for r in range(1, 9) for v in "ab"]
         if n not in BILDER or WN.bild(n) is None]
check("alle Bilder da und lesbar", not fehlt, fehlt)

# ---------------------------------------------------------------------------
print()
print("Test 10: Build 374 - schneller, kein Flackern beim Halten")
# ---------------------------------------------------------------------------
# Bench 32 am Geraet: ein Schneebild 34 ms (102 % des Takts), und "der
# Schnee flackert beim Gedrueckthalten".
import fe.art as _ART                                    # noqa: E402

H.set_screen(1920, 1080)
WN.ERZWUNGEN = True
fx = H.make_frontend(page=0)
fx.draw()
fbx = fx.fb
sauber_x = bytes(fbx.buf)
a_ = WN.Schnee(1920, 1080, 3, seed=5)
b_ = WN.Schnee(1920, 1080, 3, seed=5)
b_._schnell = False
ra = a_.zeichnen(fbx)
bild_a = bytes(fbx.buf)
a_.wischen(fbx)
check("schneller Weg: ueber libdragend", a_._schnell is True
      and _ART._LIB is not None)
check("schneller Weg: danach wieder das saubere Bild",
      bytes(fbx.buf) == sauber_x)
rb = b_.zeichnen(fbx)
check("schneller und Python-Weg malen Punkt fuer Punkt dasselbe",
      bytes(fbx.buf) == bild_a and sorted(ra) == sorted(rb))
b_.wischen(fbx)
check("Python-Weg: wieder sauber", bytes(fbx.buf) == sauber_x)
# Jemand zeichnet ueber Flocken und flippt das (die Laufschrift):
a_.zeichnen(fbx)
fbx.flip_rechtecke([g[:4] for g in a_.gezeichnet], skip_vsync=True)
streifen = (0, 0, 1920, 400)
for yy in range(0, 400):
    o = yy * fbx.stride
    fbx.buf[o:o + 1920 * 4] = bytes((1, 2, 3, 0)) * 1920
fbx.flip_rechtecke([streifen], skip_vsync=True)
soll = bytearray(sauber_x)
for yy in range(0, 400):
    o = yy * fbx.stride
    soll[o:o + 1920 * 4] = bytes((1, 2, 3, 0)) * 1920
check("das Flip-Protokoll kennt den fremden Streifen",
      fbx.geflippt_seit(a_._gen) == [streifen], fbx.geflippt_seit(a_._gen))
a_.wischen(fbx)
check("uebermalt: das Neue bleibt, der Rest wird sauber",
      bytes(fbx.buf) == bytes(soll))
fbx.buf[:] = sauber_x
fbx.flip()
a_.zeichnen(fbx)
fbx.flip_rechtecke([g[:4] for g in a_.gezeichnet], skip_vsync=True)
for yy in range(0, 400):                 # jemand zeichnet neu ...
    o = yy * fbx.stride
    fbx.buf[o:o + 1920 * 4] = bytes((1, 2, 3, 0)) * 1920
fbx.flip()                               # ... und bringt ALLES auf den Schirm
check("ein Vollbild-Flip: das Protokoll sagt 'alles'",
      fbx.geflippt_seit(a_._gen) is None)
a_.wischen(fbx)
check("nach einem Vollbild-Flip: vorsichtig - das Neue bleibt",
      bytes(fbx.buf) == bytes(soll))
fbx.buf[:] = sauber_x
fbx.flip()
# naechstes_bild(): alter und neuer Platz in EINEM Rechteck
a_.zeichnen(fbx)
alt_boxen = [g[:4] for g in a_.gezeichnet]
a_.schritt(WN.SCHNEE_TAKT)
rr = a_.naechstes_bild(fbx)
neu_boxen = [g[:4] for g in a_.gezeichnet]


def _drin(box, rechtecke):
    x, y, w, h = box
    return any(rx <= x and ry <= y and x + w <= rx + rw and y + h <= ry + rh
               for rx, ry, rw, rh in rechtecke)


check("naechstes_bild(): jeder alte und neue Platz liegt in einem "
      "Flip-Rechteck", all(_drin(bx, rr) for bx in alt_boxen + neu_boxen))
check("... und es sind hoechstens so viele Rechtecke wie Flocken, plus "
      "die oben neu eingestiegenen",
      len(rr) <= len(neu_boxen) + 10, (len(rr), len(neu_boxen)))
a_.wischen(fbx)
check("... danach wieder sauber", bytes(fbx.buf) == sauber_x)
# Ausduennen
n0 = len(a_.flocken)
naehe = sum(1 for f in a_.flocken if f[2] == 2)
check("ausduennen: 15 % weniger, die nahen bleiben",
      a_.ausduennen(0.15, 16) and len(a_.flocken) == n0 - int(n0 * 0.15)
      and sum(1 for f in a_.flocken if f[2] == 2) == naehe
      and len(a_.takt) == len(a_.flocken))
c_ = WN.Schnee(1920, 1080, 3, seed=1)
c_.zeichnen(fbx)
check("ausduennen nur, wenn nichts gezeichnet ist",
      c_.ausduennen(0.5, 16) is False)
c_.wischen(fbx)
d_ = WN.Schnee(320, 240, 1, seed=1)
for _k in range(10):
    d_.ausduennen(0.5, 16)
check("nie unter die Mindestzahl", len(d_.flocken) == 16)
# Die Automatik im Frontend: zu teuer -> weniger Flocken
fbx.flip()                               # Schirm = Puffer nach den Proben oben
fx._last_input_time = H.NOW[0] - 5.0
for _k in range(3):
    H.NOW[0] += 0.04
    fx._schnee_tick(False, False)
n1 = len(fx._schnee.flocken)
fx._schnee_kosten = 0.020                # 20 ms je Bild
fx._schnee_bilder = 20
H.NOW[0] += 0.04
fx._schnee_tick(False, False)
check("zu teuer (20 ms von 33): weniger Flocken, danach neu gemessen",
      len(fx._schnee.flocken) < n1 and fx._schnee_bilder == 1
      and bytes(fbx.mm) == bytes(fbx.buf),
      (n1, len(fx._schnee.flocken), fx._schnee_bilder,
       bytes(fbx.mm) == bytes(fbx.buf)))
fx._schnee_kosten = 0.002
fx._schnee_bilder = 20
n2 = len(fx._schnee.flocken)
H.NOW[0] += 0.04
fx._schnee_tick(False, False)
check("billig (2 ms): alle bleiben", len(fx._schnee.flocken) == n2)
# Gehalten: auch ZWISCHEN zwei Wiederholungen
fx._schnee_weg()
fx.inp.held = (30, "down", H.NOW[0] + 0.4, 0.1)
check("eben gedrueckt: nicht gehalten", not fx._schnee_gehalten())
H.NOW[0] += 0.45
fx.inp.held = (30, "down", H.NOW[0] + 0.08, 0.08)   # naechste Wiederholung
check("Wiederholung laeuft, die naechste kommt erst: trotzdem gehalten",
      fx._schnee_gehalten())
H.NOW[0] += 0.04
check("... auch dazwischen", fx._schnee_gehalten())
fx.inp.held = (31, "up", H.NOW[0] + 0.4, 0.1)
check("eine andere Taste: von vorn", not fx._schnee_gehalten())
fx.inp.held = None
check("losgelassen: nicht gehalten", not fx._schnee_gehalten())
fx._schnee_weg()

SE.WEIHNACHTEN_FILE = _alt_datei
WN.ERZWUNGEN = False
WN.umleitung_setzen(False)
print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
