#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Retro-Quiz des Tages (Build 413).

NUTZER (Town-Ideen mit Beispielbildern): "4 und 5 machen wir" - Nummer 5:
jeden Tag zehn Fragen aus den Daten der eigenen Spiele, die Punkte gehen
in eine Tagesliste der Town.

GEPRUEFT WIRD:
  1. fe/quiz.py: Punkte mit Tempo-Bonus, derselbe Tag -> dieselben Fragen,
     ein anderer -> andere; vier verschiedene Antworten, die richtige
     stimmt, keine falsche ist zufaellig auch richtig (auch nicht bei
     "Welches Spiel ..." mit zwei Spielen desselben Studios im selben
     Jahr), jedes Spiel nur einmal, die Arten wechseln; zu wenig Daten ->
     zu wenig Fragen; die Merkdatei (tmp + replace, kaputt -> leer).
  2. Town-Bot 1.8: /api/quiz nimmt nur das erste Ergebnis des Tages
     (Kanal und Verlauf einmal, ohne Worte im Verlauf), prueft die Zahlen,
     Tagesliste nach Punkten, am naechsten Tag neu, /abmelden loescht;
     /quiz-Text.
  3. Frontend: die Spiele kommen aus den Kategorien (ohne Arcade, ohne
     Testarchiv), fest fuer den Tag; ein ganzer Durchgang mit 7 richtigen
     Antworten -> 1050 Punkte, einmal gemeldet, Merkdatei; ein zweiter am
     selben Tag ist eine Uebungsrunde (nichts gemeldet); Abbrechen behaelt
     die Punkte; ein nicht gemeldeter erster Versuch wird nachgeholt; zu
     wenig Daten -> Hinweis, nichts geschrieben; die Tagesliste der Town
     mit dem eigenen Ergebnis; Webhook-Text.
  4. Zeichnen: 640x480, 1280x720, 1920x1080 (vier Kaesten) und 320x240
     (Liste) - auch mit sehr langen Namen bleibt alles im Bild und ueber
     der Bedienhilfe, auch aufgedeckt (gruen/rot).
  5. Town-Fenster und Textfassung zeigen Quiz-Eintraege.
"""
import json
import os
import queue
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
_ROOT = os.path.dirname(os.path.dirname(H.FRONTEND_PY))
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
sys.path.insert(0, os.path.join(_ROOT, "town_bot"))
import fe.quiz as QZ                                     # noqa: E402
import town_kern as K                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="quiz_")


def sammlung(n=60):
    """n Spiele, Studios und Gattungen gemischt; zwei Spiele desselben
    Studios im selben Jahr (die Falle fuer "Welches Spiel ...")."""
    studios = ["Nintendo", "Capcom", "Konami", "Sega", "Rare", "Hudson",
               "Namco", "Taito"]
    gattungen = ["Platform", "Shooter", "Racing", "Puzzle", "RPG",
                 "Fighting"]
    spiele = []
    for i in range(n):
        spiele.append({"titel": "Spiel %02d" % i, "system": "SNES",
                       "jahr": 1985 + i % 12, "entw": studios[i % 8],
                       "gattung": gattungen[i % 6]})
    return spiele


print("Test 1: fe/quiz.py")
check("Punkte: falsch 0, sofort 150, 5 s 125, ab 10 s 100",
      QZ.punkte(False, 0) == 0 and QZ.punkte(True, 0) == 150
      and QZ.punkte(True, 5) == 125 and QZ.punkte(True, 10) == 100
      and QZ.punkte(True, 99) == 100 and QZ.punkte(True, -3) == 150
      and QZ.punkte(True, "x") == 100)
check("Hoechstpunkte wie beim Bot", QZ.PUNKTE_MAX == K.QUIZ_PUNKTE_MAX
      and QZ.FRAGEN == K.QUIZ_FRAGEN)
sp = sammlung()
f1 = QZ.fragen_bauen(sp, QZ.zufall("2026-12-24"))
f2 = QZ.fragen_bauen(sp, QZ.zufall("2026-12-24"))
f3 = QZ.fragen_bauen(sp, QZ.zufall("2026-12-25"))
check("zehn Fragen; derselbe Tag dieselben, ein anderer andere",
      len(f1) == 10 and f1 == f2 and f1 != f3)
nach_titel = {s["titel"]: s for s in sp}
gut = True
for fr in f1 + f3 + QZ.fragen_bauen(sp, QZ.zufall("x"), 40):
    ant = fr["antworten"]
    if len(ant) != 4 or len({str(a).lower() for a in ant}) != 4:
        gut = False
        print("     doppelt:", fr)
    r = ant[fr["richtig"]]
    s = nach_titel[fr["titel"]]
    if fr["art"] == "entwickler":
        soll = r == s["entw"]
    elif fr["art"] == "jahr":
        soll = r == str(s["jahr"])
    elif fr["art"] == "gattung":
        soll = r == s["gattung"]
    else:
        soll = r == s["titel"] and not any(
            nach_titel[a]["entw"] == s["entw"]
            and nach_titel[a]["jahr"] == s["jahr"]
            for i, a in enumerate(ant) if i != fr["richtig"])
    if not soll:
        gut = False
        print("     falsch:", fr)
check("vier verschiedene Antworten, die richtige stimmt, keine falsche "
      "ist auch richtig", gut)
check("jedes Spiel nur einmal, die Arten wechseln",
      len({f["titel"] for f in f1}) == 10
      and len({f["art"] for f in f1}) >= 3, [f["art"] for f in f1])
falle = [dict(s, entw="Nintendo", jahr=1990) for s in sp[:4]] + sp[4:8]
ok = True
for tag in range(30):
    for fr in QZ.fragen_bauen(falle, QZ.zufall(tag)):
        if fr["art"] == "spiel":
            r = fr["antworten"][fr["richtig"]]
            for i, a in enumerate(fr["antworten"]):
                if i != fr["richtig"] and a in [s["titel"] for s in falle[:4]] \
                        and r in [s["titel"] for s in falle[:4]]:
                    ok = False
check("'Welches Spiel': kein zweites des Studios aus dem Jahr als falsche "
      "Antwort", ok)
check("zu wenig Daten: zu wenig Fragen",
      len(QZ.fragen_bauen(sp[:3], QZ.zufall(1))) < 10
      and QZ.fragen_bauen([], QZ.zufall(1)) == [])
check("ohne Jahr und Studio nur Gattungsfragen",
      {f["art"] for f in QZ.fragen_bauen(
          [dict(s, jahr=0, entw="") for s in sp], QZ.zufall(2))}
      == {"gattung"})
pfad = os.path.join(TMP, "sub", "quiz.json")
check("Merkdatei: schreiben, lesen, kein .tmp",
      QZ.stand_schreiben({"datum": "2026-12-24", "punkte": 5}, pfad)
      and QZ.stand_lesen(pfad)["punkte"] == 5
      and QZ.heute_gespielt("2026-12-24", pfad)
      and not QZ.heute_gespielt("2026-12-25", pfad)
      and not os.path.exists(pfad + ".tmp"))
open(pfad, "w").write("{kaputt")
check("kaputt/kein Objekt: leer", QZ.stand_lesen(pfad) == {}
      and (open(pfad, "w").write("[1]") or True) and QZ.stand_lesen(pfad)
      == {} and QZ.stand_lesen(os.path.join(TMP, "fehlt")) == {})

print("Test 2: Town-Bot 1.8")
uhr = [K.time.mktime((2026, 12, 24, 12, 0, 0, 0, 0, -1))]
d = K.Daten(":memory:")
aus = queue.Queue(maxsize=5)
api = K.Api(d, uhr=lambda: uhr[0], ausgang=aus)
k1 = d.anmelden(1, "Anna", 0)
k2 = d.anmelden(2, "Ben", 0)


def an(m, p, daten=None, key=k1):
    roh = json.dumps(daten).encode() if daten is not None else b""
    return api.anfrage(m, p, {K.KOPF: key}, roh, "1.2.3.4")


# Build 422: der Bot ist weiter (1.9, Linux) - das Quiz braucht ab 1.8.
check("Version ab 1.8", tuple(int(x) for x in K.VERSION.split("."))
      >= (1, 8), K.VERSION)
r1 = an("POST", "/api/quiz", {"punkte": 1230, "richtig": 8})
r2 = an("POST", "/api/quiz", {"punkte": 1500, "richtig": 10})
check("erstes Ergebnis zaehlt, zweites nicht",
      r1 == (200, {"ok": True, "neu": True})
      and r2 == (200, {"ok": True, "neu": False}))
kanal = [aus.get_nowait() for _ in range(aus.qsize())]
check("Kanal: einmal", len(kanal) == 1 and "1230" in kanal[0]
      and "8 von 10" in kanal[0], kanal)
v = [e for e in d.verlauf() if e["art"] == "quiz"]
check("Verlauf: einmal, ohne Worte", len(v) == 1
      and v[0]["text"] == "1230 (8/10)" and v[0]["name"] == "Anna", v)
check("Zahlen geprueft: zu viel, negativ, keine Zahl, bool -> 400",
      all(an("POST", "/api/quiz", x, key=k2)[0] == 400 for x in (
          {"punkte": K.QUIZ_PUNKTE_MAX + 1, "richtig": 1},
          {"punkte": 10, "richtig": K.QUIZ_FRAGEN + 1},
          {"punkte": -1, "richtig": 1}, {"punkte": "9", "richtig": 1},
          {"punkte": True, "richtig": 1}, {})))
an("POST", "/api/quiz", {"punkte": 1400, "richtig": 9}, key=k2)
st, liste = an("GET", "/api/quiz")
check("Tagesliste nach Punkten", st == 200 and liste["liste"] == [
    {"name": "Ben", "punkte": 1400, "richtig": 9},
    {"name": "Anna", "punkte": 1230, "richtig": 8}], liste)
text = K.quiz_text(d, uhr[0], "de")
check("/quiz-Text", "Ben" in text and "1400" in text
      and text.index("Ben") < text.index("Anna"), text)
uhr[0] += 86400
check("naechster Tag: neue Liste, wieder ein erstes Ergebnis",
      an("GET", "/api/quiz")[1]["liste"] == []
      and an("POST", "/api/quiz", {"punkte": 100, "richtig": 1})[1]["neu"])
d.abmelden(1)
check("/abmelden loescht die Quiz-Ergebnisse",
      d._eins("SELECT COUNT(*) FROM quiz WHERE spieler_id=1")[0] == 0)
check("ohne Ergebnisse: /quiz sagt es",
      K.quiz_text(K.Daten(":memory:"), uhr[0], "en").strip() != "")

print("Test 3: Frontend")
QZ.QUIZ_DATEI = os.path.join(TMP, "quiz.json")
META = {}
for i, s in enumerate(sammlung(40)):
    META["Spiel %02d (USA)" % i] = {"developer": s["entw"],
                                    "year": str(s["jahr"]),
                                    "genre": "Action/" + s["gattung"]}
TITEL = sorted(META) + ["Ohne Daten"]
_get_meta = fm.get_meta
fm.get_meta = lambda sk, label: META.get(label, {}) if sk == "SNES" else {}
H.set_screen(1280, 720)


def frontend():
    f = H.make_frontend(page=1, titles=TITEL)
    f.cats.insert(0, ("Arcade", {"items": [
        ("Spiel 01 (USA)", "game", ("/a/x.mra", ".mra", None))],
        "folders": {}}, None))
    f.page = 0
    return f


f = frontend()
spiele = f._quiz_spiele(QZ.zufall("2026-12-24"))
check("Spiele aus den Kategorien, mit Daten, Titel ohne Region",
      len(spiele) == 40 and all(s["system"] == f._wertung_systemname("SNES")
                                for s in spiele)
      and {s["titel"] for s in spiele} == {"Spiel %02d" % i
                                           for i in range(40)}
      and spiele[0]["gattung"] in ("Platform", "Shooter", "Racing", "Puzzle",
                                   "RPG", "Fighting"),
      len(spiele))
check("fest fuer den Tag", spiele == f._quiz_spiele(QZ.zufall("2026-12-24")))


class Lauf(object):
    """Spielt das Quiz: beantwortet die ersten `richtig` Fragen richtig,
    den Rest falsch; mit abbruch_bei=n wird bei Frage n abgebrochen."""

    def __init__(self, f, richtig=7, abbruch_bei=None):
        self.f = f
        self.richtig = richtig
        self.abbruch_bei = abbruch_bei
        self.frage = None
        self.nr = 0
        self.wahl = 0
        self.aufgedeckt = None
        self.texte = []
        self.wizard = []
        self.gezeichnet = []
        self.fragen = []
        echt = f._quiz_zeichnen

        def zeichnen(fr, nr, wahl, punkte, anteil, aufgedeckt=None,
                     gewonnen=0):
            self.frage, self.nr, self.wahl = fr, nr, wahl
            self.aufgedeckt = aufgedeckt
            self.gezeichnet.append((nr, punkte, aufgedeckt, gewonnen))
            if aufgedeckt is None and (not self.fragen
                                       or self.fragen[-1] != fr):
                self.fragen.append(fr)
            return echt(fr, nr, wahl, punkte, anteil, aufgedeckt, gewonnen)
        f._quiz_zeichnen = zeichnen
        f._textseite = lambda titel, zeilen, hint=None: self.texte.append(
            [z for z, _c in zeilen])
        f._wizard_choice = lambda *a, **k: (self.wizard.append(a[0]), 1)[1]
        f.inp.read_action = self.taste

    def taste(self, timeout=None):
        if self.frage is None or self.aufgedeckt is not None:
            self.frage = None if self.aufgedeckt is not None else self.frage
            return None if timeout is not None else "ok"
        if self.abbruch_bei is not None and self.nr == self.abbruch_bei:
            return "back"
        ziel = self.frage["richtig"] if self.nr <= self.richtig \
            else (self.frage["richtig"] + 1) % 4
        if self.wahl == ziel:
            return "ok"
        if (self.wahl ^ 1) == ziel or (self.wahl & 2) == (ziel & 2):
            return "right"
        return "down"


gemeldet = []
f = frontend()
f.town.quiz_melden = lambda p, r, text_fn=None: (
    gemeldet.append((p, r, text_fn("Anna", p, r))), True)[1]
f.town.quiz_liste = lambda **kw: (True, [{"name": "Ben", "punkte": 1400,
                                          "richtig": 9}])
f._town_bot = lambda: True
f.town.einstellungen = lambda: dict(TOWN_D)
import fe.town as TOWN                                   # noqa: E402
TOWN_D = dict(TOWN.vorgaben(), name="Anna")
heute = time.strftime("%Y-%m-%d")
lauf = Lauf(f)
f.quiz_bildschirm()
erste_fragen = list(lauf.fragen)
check("ein Durchgang: 10 Fragen, 7 richtig sofort -> 1050 Punkte, einmal "
      "gemeldet", [g[:2] for g in gemeldet] == [(1050, 7)]
      and max(n for n, _p, _a, _g in lauf.gezeichnet) == 10,
      (gemeldet, lauf.gezeichnet[-1:]))
check("Webhook-Text", gemeldet and gemeldet[0][2] == fm.t(
    "town_quiz", "Anna", 1050, 7, 10))
check("aufgedeckt mit +150 bzw. 0",
      [g for _n, _p, a, g in lauf.gezeichnet if a is not None]
      == [150] * 7 + [0] * 3)
st = QZ.stand_lesen()
check("Merkdatei: heute, 1050, gemeldet", st == {
    "datum": heute, "punkte": 1050, "richtig": 7, "gesendet": True}, st)
ende = lauf.texte[-1]
check("Ende: Ergebnis, gemeldet, Tagesliste mit eigenem Ergebnis vorn",
      ende[0] == fm.t("quiz_ergebnis", 1050, 7, 10)
      and fm.t("quiz_gemeldet") in ende
      and fm.t("quiz_town_zeile", 1, "Ben", 1400, 9, 10) in ende
      and fm.t("quiz_town_zeile", 2, "Anna", 1050, 7, 10) in ende, ende)

gemeldet[:] = []
lauf = Lauf(f, richtig=10)
f.quiz_bildschirm()
check("zweiter Versuch: Uebungsrunde, nichts gemeldet, Merkdatei bleibt",
      gemeldet == [] and fm.t("quiz_uebung", 1050) in lauf.texte[-1]
      and QZ.stand_lesen()["punkte"] == 1050
      and lauf.texte[-1][0] == fm.t("quiz_ergebnis", 1500, 10, 10))
check("dieselben Fragen am selben Tag", lauf.fragen == erste_fragen
      and len(erste_fragen) == 10)

os.remove(QZ.QUIZ_DATEI)
lauf = Lauf(f, richtig=10, abbruch_bei=4)
f.quiz_bildschirm()
check("Abbrechen (mit Rueckfrage): die Punkte bis dahin zaehlen",
      gemeldet == [(450, 3, fm.t("town_quiz", "Anna", 450, 3, 10))]
      and lauf.wizard == [fm.t("quiz_aufhoeren")], gemeldet)

gemeldet[:] = []
QZ.stand_schreiben({"datum": heute, "punkte": 300, "richtig": 2,
                    "gesendet": False})
lauf = Lauf(f)
f.quiz_bildschirm()
check("nicht gemeldeter erster Versuch wird nachgeholt, dann Uebung",
      [g[:2] for g in gemeldet] == [(300, 2)]
      and QZ.stand_lesen()["gesendet"] is True
      and fm.t("quiz_uebung", 300) in lauf.texte[-1])

os.remove(QZ.QUIZ_DATEI)
gemeldet[:] = []
f2 = frontend()
for c in f2.cats:
    if isinstance(c[1], dict):
        c[1]["items"] = [it for it in c[1].get("items") or ()
                         if it[0] in TITEL[:3]]
lauf = Lauf(f2)
f2.quiz_bildschirm()
check("zu wenig Daten: Hinweis, nichts geschrieben, nichts gemeldet",
      lauf.texte[-1] == [fm.t("quiz_zu_wenig")]
      and not os.path.exists(QZ.QUIZ_DATEI) and gemeldet == [])

f.town.quiz_liste = lambda **kw: (False, 0)
check("Tagesliste nicht zu holen: Hinweis",
      f._quiz_town_zeilen(None, 0) == [(fm.t("quiz_town_fehler"),
                                        fm.C_DIM)])
f.town.quiz_liste = lambda **kw: (True, [])
check("niemand sonst: Hinweis", fm.t("quiz_town_leer") in
      [z for z, _c in f._quiz_town_zeilen(None, 0)])
check("ohne Town: Melden liefert False, kein Absturz",
      H.make_frontend(page=0)._quiz_melden(1, 1) is False)

print("Test 4: Zeichnen")
LANG = {"art": "entwickler", "titel": "Ein sehr langer Spieltitel " * 3,
        "system": "Super Nintendo Entertainment System", "jahr": 1994,
        "entw": "X",
        "antworten": ["Sehr langer Studioname GmbH & Co. KG " * 2,
                      "Kurz", "Mittel langer Name", "W" * 70],
        "richtig": 1}
SPIEL = dict(LANG, art="spiel", entw="Studio " * 6)
for (w, h) in ((640, 480), (1280, 720), (1920, 1080), (320, 240)):
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    fb = f.fb
    stand = {}
    for fr in (LANG, SPIEL):
        for aufgedeckt in (None, 0, 1):
            texte, kaesten = [], []
            et, er = fb.text, fb.rect_rounded
            fb.text = lambda x, y, s, scale=2, fg=None, bg=None, cachen=True: \
                texte.append((x, y, len(s) * 8 * scale, 8 * scale, s))
            fb.rect_rounded = lambda x, y, ww, hh, *a, **k: kaesten.append(
                (x, y, ww, hh))
            hinweis = []
            f._hinweis_unten = lambda hint, sc=None: hinweis.append(hint)
            try:
                f._quiz_zeichnen(fr, 3, 2, 420, 0.5, aufgedeckt,
                                 150 if aufgedeckt == 1 else 0)
            finally:
                fb.text, fb.rect_rounded = et, er
            s = fm._skala(w, h)
            sc = s - 1 if s > 1 else 1
            unten = h - h * fm.OVERSCAN_Y // 100 - f._hinweis_hoehe(
                hinweis[0], sc)
            raus = [(x, y, ww, hh, t_) for x, y, ww, hh, t_ in texte
                    if x < 0 or x + ww > w or y < 0 or y + hh > unten]
            raus += [k for k in kaesten if k[0] < 0 or k[0] + k[2] > w
                     or k[1] + k[3] > unten]
            ueber = []
            for i, a in enumerate(kaesten):
                for b in kaesten[i + 1:]:
                    if (a[0] < b[0] + b[2] and b[0] < a[0] + a[2]
                            and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]):
                        # der Auswahlrahmen liegt um seinen Kasten
                        if not (a[0] <= b[0] and a[1] <= b[1]
                                and a[0] + a[2] >= b[0] + b[2]):
                            ueber.append((a, b))
            stand.setdefault("raus", []).extend(raus)
            stand.setdefault("ueber", []).extend(ueber)
            if aufgedeckt is not None:
                meldung = [t_ for *_r, t_ in texte if t_.startswith(
                    (fm.t("quiz_richtig", 0)[:5], fm.t("quiz_falsch", "")[:5]))]
                stand.setdefault("meldung", []).append(bool(meldung))
            stand.setdefault("kaesten", []).append(len(kaesten))
    gross = w >= 640
    check("%dx%d: alles im Bild und ueber der Bedienhilfe" % (w, h),
          not stand["raus"], stand["raus"][:3])
    check("%dx%d: %s" % (w, h, "vier Kaesten, keine Ueberschneidung"
                         if gross else "Liste ohne Kaesten"),
          (not stand["ueber"] and min(stand["kaesten"]) >= 4) if gross
          else max(stand["kaesten"]) == 0, (stand["ueber"][:2],
                                            stand["kaesten"]))
    check("%dx%d: aufgedeckt steht die Meldung da" % (w, h),
          all(stand["meldung"]))
    f._quiz_zeichnen(LANG, 1, 0, 0, 1.0)            # echt, ohne Absturz

print("Test 5: Town-Fenster")
H.set_screen(1280, 720)
f = H.make_frontend(page=0)
zeilen = f._town_verlauf_zeilen([{"art": "quiz", "name": "Anna",
                                  "text": "1230 (8/10)", "zeit": 0}])
check("Textfassung", len(zeilen) == 1 and fm.t(
    "town_quiz_text", 1230, 8, 10) in zeilen[0][0], zeilen)
gesehen = []
_echt = f._town_ereignis
f._town_ereignis = lambda a, n, t_: (gesehen.append(a), _echt(a, n, t_))[1]
f._town_fenster_zeichnen([{"art": "quiz", "name": "Anna",
                           "text": "1230 (8/10)", "zeit": 0}], 0, "")
check("Fenster zeigt den Quiz-Eintrag", gesehen == ["quiz"])
check("Symbol fuer das Quiz", "quiz" in f.TOWN_SYMBOLE
      and all(len(z) == 8 for z in f.TOWN_SYMBOLE["quiz"])
      and len(f.TOWN_SYMBOLE["quiz"]) == 8)

fm.get_meta = _get_meta
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
