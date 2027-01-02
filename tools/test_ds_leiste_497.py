#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 497: Weiterspielen fuer den Nintendo DS, Tastenleiste in der Mitte.

  1. Nintendo DS: nur der offizielle Core, Platz 4, Fristen nach Groesse.
  2. Tastenleiste: mittig auf Hauptseite und in Listen, sonst wie bisher.
  3. Songtitel: laeuft so breit, wie er zu sehen ist.
  4. Der Menuepunkt heisst jetzt nach dem, was er tut.

Ausfuehren:
    python3 tools/test_ds_leiste_497.py
"""
import os
import struct
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.menue_ordnung as O                             # noqa: E402
import fe.stelle as S                                    # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(name, ok, extra=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %s" % (extra,)))
    if not ok:
        fails.append(name)


ORT = tempfile.mkdtemp(prefix="ds497_").replace("\\", "/")
S.SAVESTATES = ORT + "/savestates"

print("Test 1: Nintendo DS")
NEU, ALT = "_Console/NDS_20270101", "_Console/NDS_20261228"
ROM = ORT + "/Chrono Trigger (USA) (En,Fr).nds"
with open(ROM, "wb") as fh:
    fh.truncate(60 * 1048576)
check("offizieller Core: geht", S.moeglich(ROM, NEU))
check("  auch mit .rbf, spaeterem Datum und ohne Datum",
      all(S.moeglich(ROM, r) for r in (NEU + ".rbf", "_Console/NDS",
                                       "_Console/NDS_20280229")))
check("NDS4MiSTer kennt nur F1: nicht anbieten",
      not S.moeglich(ROM, ALT) and not S.moeglich(ROM, ALT + ".rbf"))
ss = S.platz_datei(ROM, NEU).replace("\\", "/")
check("Platz 4 im Ordner NDS", ss
      == ORT + "/savestates/NDS/Chrono Trigger (USA) (En,Fr)_4.ss", ss)
check("gewartet wird nach der Groesse des Spiels",
      abs(S.fruehestens(NEU, ROM) - S.KERNE["nds"][1]
          - 60 / S.LADEN_MB["nds"]) < 0.01, S.fruehestens(NEU, ROM))
check("  ohne Datei nur die Grundzeit",
      S.fruehestens(NEU, ORT + "/weg.nds") == S.KERNE["nds"][1])
check("die anderen Cores: Zeiten wie bisher",
      all(S.fruehestens("_Console/" + n, ROM) == S.KERNE[n][1]
          and S.frist("_Console/" + n) == S.SPEICHERN_FRIST
          for n in S.KERNE if n != "nds"))
check("der DS darf laenger speichern", S.frist(NEU) > S.SPEICHERN_FRIST)
# Der Kopf, wie nds_states.sv ihn schreibt: Zaehler, Worte (Seiten zu
# 2 KiB), dann der Stand
for seiten, gut in ((2200, True), (2201, False)):
    p = ORT + "/x_4.ss"
    with open(p, "wb") as fh:
        fh.write(struct.pack("<2I", 7, seiten * 512))
        fh.write(b"\1" * (2200 * 2048))
    check("Savestate des DS %s" % ("erkannt" if gut else
                                   "noch nicht ganz geschrieben"),
          bool(S.heil(p)) is gut)

print("\nTest 2: die Tastenleiste steht in der Mitte")
fm.Frontend._sync_track_marquee = lambda self, *a, **k: None
SPIELE = [("Spiel %04d" % i, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                      None)) for i in range(1200)]
MISCH = [("Hacks/", "folder", "Hacks")] + SPIELE
EINST = [("Sprache", "lang", None), ("Ton", "volume", None)]
LANG = "Chris Huelsbeck - The Great Giana Sisters, Title Theme (Remix)"


def zeile(items, i, lied="", w=1920, h=1080):
    H.set_screen(w, h)
    fe = H.make_frontend(page=1)
    fe.view = {"items": items, "title": "X"}
    fe.item_i, fe._track_mq_name = i, lied
    texte, echt = [], fe.fb.text

    def text(x, y, z, scale=1, *a, **k):
        texte.append((x, z, len(z) * 8 * scale))
        return echt(x, y, z, scale, *a, **k)

    fe.fb.text = text
    fe._fusszeile_zeichnen(w * fm.OVERSCAN_X // 100, h - 90, fm._skala(w, h))
    del fe.fb.text
    leg = next(((x, x + b) for x, z, b in texte if "B:" in z), None)
    titel = next((z for _x, z, _b in texte if "B:" not in z
                  and "/" not in z), "")
    return fe, leg, titel


for sprache in ("de", "en"):
    TR.CURRENT_LANG = sprache
    for name, items, i, lied in (("Spiel", MISCH, 1, ""),
                                 ("Spiel mit Musik", MISCH, 1, LANG),
                                 ("Einstellung", EINST, 0, "")):
        _f, leg, titel = zeile(items, i, lied)
        # ein Wort kuerzer als das laengste ("Oeffnen") darf es danebenliegen
        check("%s, %s: mittig" % (sprache, name),
              leg and abs((leg[0] + leg[1]) / 2 - 960) <= 32, leg)
        check("  und der Titel bleibt lesbar",
              len(titel) >= (16 if lied else 0), titel)
TR.CURRENT_LANG = "de"
enden = {zeile(MISCH, i)[1][1] for i in (0, 1, 2)}
check("beim Blaettern bleiben B, X und Y stehen", len(enden) == 1, enden)
breiten = {len(zeile(MISCH, i, LANG)[2]) for i in (0, 1, 2)}
check("und der Songtitel wird nicht breiter und schmaler",
      len(breiten) == 1, breiten)
f, leg, _t = zeile(MISCH, 1, w=640, h=480)
s = fm._skala(640, 480)
check("kein Platz in der Mitte: rechts neben der Zahl wie bisher",
      leg and leg[1] == f._positionsfeld(640 * fm.OVERSCAN_X // 100, s)[0]
      - f.LISTE_ABSTAND * s, leg)
KURZ = SPIELE[:5]
_f, leg, _t = zeile(KURZ, 1, w=640, h=480)
check("kurze Liste ohne Musik: dort passt sie mittig",
      leg and abs((leg[0] + leg[1]) / 2 - 320) <= 8, leg)
_f, leg, titel = zeile(KURZ, 1, LANG, w=640, h=480)
check("  mit Musik geht der Titel vor: wieder rechts",
      len(titel) >= 16 and (not leg or (leg[0] + leg[1]) / 2 > 340),
      (leg, titel))
check("Roehre: keine", zeile(MISCH, 1, w=320, h=240)[1] is None)

for w, h in ((1920, 1080), (1280, 720)):
    H.set_screen(w, h)
    for meldung in (None, "Gespeichert"):
        fe = H.make_frontend(page=0)
        texte, echt = [], fe.fb.text

        def text(x, y, z, scale=1, *a, **k):
            texte.append((x, z, len(z) * 8 * scale))
            return echt(x, y, z, scale, *a, **k)

        fe.fb.text = text
        fe.draw(message=meldung)
        del fe.fb.text
        leg = next(((x, x + b) for x, z, b in texte if "B:" in z), None)
        if meldung is None:
            check("Hauptseite %dx%d: mittig" % (w, h),
                  leg and abs((leg[0] + leg[1]) / 2 - w / 2) <= 1, leg)
            check("  und der schnelle Aufbau raeumt sie ganz weg",
                  fe._status_links <= leg[0], fe._status_links)
        else:
            m = next((x, x + b) for x, z, b in texte if z == meldung)
            check("  mit Meldung: rechts davon oder gar nicht",
                  leg is None or leg[0] >= m[1], (leg, m))

print("\nTest 3: der Songtitel laeuft bis zum Ende durch")
fe, _leg, titel = zeile(MISCH, 1, LANG)
sicht = len(titel)
check("Fenster = was zu sehen ist", fe._titel_zeichen() == sicht, sicht)
gesehen = set()
fe.track_mq_off = fe.track_mq_pause = 0
for _i in range(60):
    fe._track_tick_next = 0
    fe._track_marquee_tick(fe._titel_zeichen())
    gesehen.add(fe.track_marquee_text(sicht))
check("das letzte Wort kommt ins Bild", any(z.endswith("(Remix)")
                                           for z in gesehen))
fe.page = 0
check("Hauptseite: 24 wie bisher", fe._titel_zeichen() == 24)
fe.track_mq_off, fe.track_mq_pause = len(LANG) - 16, 0
for _i in range(9):
    fe._track_tick_next = 0
    fe._track_marquee_tick(24)
check("Liste am Ende verlassen: er faengt wieder von vorn an",
      fe.track_mq_off < len(LANG) - 24, fe.track_mq_off)

print("\nTest 4: der Name im Systemmenue")
T = TR.TRANSLATIONS["sys_einf_an"]
check("sagt, was passiert", T == {"en": "Show fewer settings",
                                  "de": "Weniger Einstellungen zeigen"}, T)
st = O.STICHWORTE["menue_einfach"].split()
check("der alte Name findet ihn weiter",
      set("einfache ansicht simple view".split()) <= set(st), st)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
