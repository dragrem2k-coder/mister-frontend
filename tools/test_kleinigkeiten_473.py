#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 473: leisere Klaenge, Dialogtext auf der Roehre, Beenden.

  1  Zeitmaschine und Zufalls-Zock leiser, alles andere unveraendert
  2  "Miniaturen werden vorbereitet": Erklaerung und alle drei Antworten
     stehen auf 320x240 ganz da; mit Platz sieht der Dialog aus wie bisher
  3  Beenden: der Abschied vom Town-Bot haelt den Ausstieg nicht auf
"""
import os
import re
import sys
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import _harness as H                                        # noqa: E402
fm = H.fm
import fe.audio as A                                        # noqa: E402
import fe.translations as TR                                # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


with open(os.path.join(REPO, "frontend", "frontend.py"),
          encoding="utf-8") as f:
    quelle = f.read()

print("Test 1: Lautstaerke")
A.VOLUME = 100
voll = int(A._mpg_scale())
check("Zeitmaschine deutlich, Ziehung etwas leiser",
      int(A._mpg_scale("zeitreise")) == int(32768 * 0.3)
      and int(A._mpg_scale("zufall_ziehung")) == int(32768 * 0.7))
check("alles andere wie bisher", voll == 32768
      and int(A._mpg_scale("achievement")) == voll)
A.VOLUME = 50
check("die eingestellte Lautstaerke gilt weiter",
      int(A._mpg_scale()) == 16384
      and int(A._mpg_scale("zeitreise")) == int(16384 * 0.3))
A.VOLUME = 100
import fe.reiseeffekt as RE                                 # noqa: E402
check("die Namen gibt es wirklich",
      set(A.LEISER) == {RE.SOUND, "zufall_ziehung"}
      and '_play_ducked_sfx("zufall_ziehung"' in quelle
      and "_play_ducked_sfx(RE.SOUND" in quelle, sorted(A.LEISER))
ab = quelle.index("    def _play_ducked_sfx(")
spielt = quelle[ab:quelle.index("\n    def ", ab + 10)]
check("... und der Klang wird mit seinem Namen gespielt",
      "_mpg_scale(name)" in spielt and "_mpg_scale()" not in spielt)

print("Test 2: Dialog auf der Roehre")


class Ende(BaseException):
    pass


def dialog(b, h, sprache, rand, lines, optionen):
    H.set_screen(b, h)
    f = H.make_frontend(1)
    TR.CURRENT_LANG = sprache
    fm.OVERSCAN_X, fm.OVERSCAN_Y = rand, rand
    bild, echt = [], f.fb.text

    def text(x, y, s, scale=1, *a, **k):
        bild.append((x, y, len(s) * 8 * scale, 8 * scale, s))
        return echt(x, y, s, scale, *a, **k)

    def lesen(*a, **k):
        raise Ende()
    f.fb.text, f.inp.read_action = text, lesen
    try:
        f._wizard_choice(TR.t("thumb_prewarm"), optionen,
                         hint_key="choice_hint_plain", lines=lines)
    except Ende:
        pass
    return bild


check("der Dialog fragt mit drei Antworten", re.search(
    r't\("thumb_prewarm"\),\s*\[t\("mh_hintergrund"\), t\("mh_jetzt"\), '
    r't\("ua_abbrechen"\)\],\s*initial=0, hint_key="choice_hint_plain",\s*'
    r'lines=\[t\("mh_erklaerung"\)\]', quelle) is not None)
for sprache in ("de", "en"):
    TR.CURRENT_LANG = sprache
    optionen = [TR.t("mh_hintergrund"), TR.t("mh_jetzt"),
                TR.t("ua_abbrechen")]
    text = TR.t("mh_erklaerung")
    for rand in (0, 4, 6, 8):
        bild = dialog(320, 240, sprache, rand, [text], optionen)
        alles = " ".join(z[4].strip() for z in bild)
        wo = "%s, Rand %d: " % (sprache, rand)
        check(wo + "die Erklaerung steht ganz da",
              " ".join(text.split()) in " ".join(alles.split())
              if rand <= 6 else text.split()[0] in alles, alles)
        # breiter Rand: das Zeilenende darf fehlen, die Zeile nicht
        check(wo + "alle drei Antworten", all(
            any(z[4].strip("> ") == o or rand > 6 and z[4].endswith("~")
                and o.startswith(z[4].strip("> ~")) for z in bild)
            for o in optionen), alles)
        check(wo + "nichts uebereinander, nichts draussen", not [
            1 for i, p in enumerate(bild) for q in bild[i + 1:]
            if p[0] < q[0] + q[2] and q[0] < p[0] + p[2]
            and p[1] < q[1] + q[3] and q[1] < p[1] + p[3]]
            and all(p[1] + p[3] <= 240 and p[0] + p[2] <= 320 for p in bild))
bild = dialog(1920, 1080, "de", 6, ["Ein kurzer Satz."], ["Eins", "Zwei"])
s = fm._skala(1920, 1080)
wahl = [z[1] for z in bild if z[4].strip("> ") in ("Eins", "Zwei")]
check("mit Platz: Abstaende wie bisher", wahl[1] - wahl[0] == 36 * s
      and wahl[0] - next(z[1] for z in bild if z[4] == "Ein kurzer Satz.")
      == 42 * s, (wahl, s))

print("Test 3: Beenden")
f = H.make_frontend(1)
halt, gerufen = threading.Event(), []


class Bot:
    def abschied(self, timeout=None):
        gerufen.append(timeout)
        halt.wait(10)


f.town = Bot()
t0 = time.monotonic()
faden, frist = f._abschied_nebenher()
check("ein Bot, der nicht antwortet, haelt nicht auf",
      time.monotonic() - t0 < 0.5 and faden.daemon, time.monotonic() - t0)
faden.join(0.2)
check("er wird aber gerufen, mit Frist", gerufen == [f.ABSCHIED_SEK]
      and f.ABSCHIED_SEK <= 2.0 and frist <= t0 + 2.6, gerufen)
halt.set()
faden.join(5)


class Kaputt:
    def abschied(self, timeout=None):
        raise OSError("weg")


f.town = Kaputt()
fehler, threading.excepthook = [], lambda a: fehler.append(a)
f._abschied_nebenher()[0].join(5)
check("ein Fehler dabei bleibt still", fehler == [], fehler)
ab = quelle.index("    def _beenden(self")
block = quelle[ab:quelle.index("\n    def ", ab + 10)]
check("erst verabschieden, dann freigeben; warten erst ganz am Ende",
      block.index("abschied = self._abschied_nebenher()")
      < block.index("self.inp.grab(False)")
      < block.index("self.music.shutdown()")
      < block.index("abschied[0].join("))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("ALLES GRUEN")
