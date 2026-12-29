#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 477: Dragend Town auf der Hauptseite und Anmelden ohne Discord.

GEPRUEFT WIRD
  1. die Kategorie ist nur da, wenn ein Town-Bot eingerichtet ist, steht
     hinter Weiterspielen/Zuletzt, vor den Favoriten, und bleibt dort
  2. ausblenden geht, die Zahlen kommen nach, ohne an Ort und Stelle
     umzuschreiben (daran merkt es der Roehrenprozess)
  3. fe/town_anmelden gegen den echten Bot-Server
  4. der Ablauf am Fernseher, mit Pad, auf 320x240 und 1920x1080
  5. zu jedem Grund gibt es einen Text in beiden Sprachen

    python3 tools/test_town_hauptseite_477.py [Ordner fuer Bilder]
"""
import json
import io
import os
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import _harness as H                                     # noqa: E402
import fe.hauptseite as HS                               # noqa: E402
import fe.town as TOWN                                   # noqa: E402
import fe.town_anmelden as TA                            # noqa: E402
import fe.translations as TR                             # noqa: E402
import town_kern as K                                    # noqa: E402
import town_server as S                                  # noqa: E402

fm = H.fm
fails = []
BILDER = sys.argv[1] if len(sys.argv) > 1 else None


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra and not cond else ""))
    if not cond:
        fails.append(label)


def bild(f, name):
    if BILDER:
        from PIL import Image
        fb = f.fb
        z = getattr(fb, "stride", None) or len(fb.buf) // fb.height
        Image.frombuffer("RGB", (fb.width, fb.height), bytes(fb.buf), "raw",
                         "BGRX", z, 1).save(os.path.join(
                             BILDER, "%s_%d.png" % (name, fb.width)))


W = tempfile.mkdtemp(prefix="town477_")
TOWN.DATEI = os.path.join(W, "town.json")
if hasattr(HS, "DATEI"):
    HS.DATEI = os.path.join(W, "hauptseite.json")
KEY = "k" * 40


def town(**kw):
    d = dict(server="http://127.0.0.1:9", schluessel=KEY, name="Mia")
    d.update(kw)
    with open(TOWN.DATEI, "w", encoding="utf-8") as g:
        json.dump(d, g)


def namen(f):
    return [c[0] for c in f.cats]


T = fm.t
print("Test 1: die Kategorie")
H.set_screen(1920, 1080)
f = H.make_frontend(page=0)
check("ohne Einrichtung nicht da", T("town_cat") not in namen(f))
f.cats = [(T("continue_cat"), fm._wrap_flat([]), None),
          (T("recent_cat"), fm._wrap_flat([]), None),
          ("Super Nintendo", fm._wrap_flat([]), "SNES"),
          ("System", fm._wrap_flat([]), None)]
f.cat_i = 2
town()
f._sync_town_category()
check("eingerichtet: hinter Weiterspielen und Zuletzt",
      namen(f)[:3] == [T("continue_cat"), T("recent_cat"), T("town_cat")],
      namen(f))
check("man bleibt, wo man war", f.cats[f.cat_i][0] == "Super Nintendo")
favs = fm.load_favorites
fm.load_favorites = lambda: [("Zelda", "game", ("/x", ".sfc", "SNES", 0, 0))]
f._sync_favorites_category()
check("Favoriten danach", namen(f).index(T("favorites_cat"))
      == namen(f).index(T("town_cat")) + 1, namen(f))
f._sync_town_category()
check("und nach jedem Abgleich wieder nur einmal und dort",
      namen(f).count(T("town_cat")) == 1 and namen(f).index(T("town_cat"))
      == 2, namen(f))
fm.load_favorites = favs
arten = [x[1] for x in f._town_kat_punkte()]
check("Chat, Post, wer ist da, Quiz", arten[:4] == [
    "town_fenster", "town_post", "town_tafel", "town_quiz"], arten)
town(wertungen=True)
check("Vergleich nur mit Wertungen", "town_vergleich" in [
    x[1] for x in f._town_kat_punkte()] and "town_vergleich" not in arten)
check("kann ausgeblendet werden", "town_cat" in HS.BESONDERE)

print("\nTest 2: Zahlen")
f.cat_i, f.page, f.nav_path, f.item_i = f._town_kat_index(), 1, [], 2
f.town.online_andere = None
f._sync_town_category()
f.cat_i, f.page = f._town_kat_index(), 1
vorher, knoten = f.cats, f.cats[f.cat_i][1]
check("unveraendert: nichts zu tun", f._town_kat_auffrischen() is False)
f.town.online_andere = 4
check("jemand kommt: die Zeile zeigt es", f._town_kat_auffrischen()
      and any("(4)" in x[0] for x in f.cats[f.cat_i][1]["items"]))
check("neue Liste, die alte bleibt heil", f.cats is not vorher
      and f.cats[f.cat_i][1] is not knoten
      and not any("(4)" in x[0] for x in knoten["items"]))
f._force_full_redraw = True
f.draw()
bild(f, "town_liste")
os.remove(TOWN.DATEI)
f._sync_town_category()
check("abgemeldet: weg, und zurueck auf die Hauptseite",
      T("town_cat") not in namen(f) and f.page == 0)

print("\nTest 3: Anmelden gegen den echten Server")
check("Adressen: Port und http ergaenzt", TA.kandidaten("192.168.1.5")
      == ["http://192.168.1.5:8091"]
      and TA.kandidaten("town.example.org")[0] == "https://town.example.org"
      and TA.kandidaten("") == [], TA.kandidaten("town.example.org"))
srv = None
try:
    db = K.Daten(os.path.join(W, "t.db"))
    api = K.Api(db, protokoll=lambda *a: None)
    srv = S.TownServer(api, 0, "127.0.0.1")
    ADR = "127.0.0.1:%d" % srv.start()
except TypeError as e:
    check("Bot-Server startet", False, e)
if srv:
    check("nichts da: weg", TA.einrichten("127.0.0.1:1", "Mia",
                                          timeout=1)[1] == "weg")
    check("Name zu kurz", TA.einrichten(ADR, "M") == (False, "name"))
    check("bei Fehlern wird nichts geschrieben",
          not os.path.exists(TOWN.DATEI))
    check("angemeldet", TA.einrichten(ADR, "Mia", "alles") == (True, None))
    d = TOWN.laden()
    check("alles eingetragen", TOWN.modus(d) == "bot" and d["name"] == "Mia"
          and d["tafel"] and d["spielt"] and d["post"], sorted(d))
    alt = d["schluessel"]
    check("vergeben", TA.einrichten(ADR, "mia") == (False, "vergeben")
          or TA.einrichten(ADR, "mia")[1] == "vergeben")
    check("die alte Einrichtung bleibt dabei",
          TOWN.laden()["schluessel"] == alt)
    speichern = TOWN.speichern
    TOWN.speichern = lambda *a, **k: False
    check("Karte voll: speichern", TA.einrichten(ADR, "Tom")
          == (False, "speichern"))
    TOWN.speichern = speichern
    check("danach geht derselbe Name noch einmal",
          TA.einrichten(ADR, "Tom") == (True, None))
    check("abmelden loescht beim Bot und hier", TA.abmelden() == (True, None)
          and TOWN.modus(TOWN.laden()) != "bot"
          and TA.einrichten(ADR, "Tom") == (True, None))
    d = TOWN.laden()
    TOWN.speichern(dict(d, schluessel="x" * 40))
    check("abmelden mit einem Schluessel, den der Bot nicht kennt",
          TA.abmelden() == (True, None) and TOWN.modus(TOWN.laden()) != "bot")

    def alter_bot(req, timeout=None):
        return io.BytesIO(b'{"dienst": "Dragend Town Bot", "version": "2.3"}')
    check("Bot vor 2.4: alt", TA.suchen("127.0.0.1:1", oeffnen=alter_bot)
          == (None, "alt"))
    check("anderer Dienst: fremd", TA.suchen(
        "127.0.0.1:1", oeffnen=lambda r, timeout=None: io.BytesIO(b"{}"))
        == (None, "fremd"))
    os.remove(TOWN.DATEI)

    print("\nTest 4: am Fernseher")

    class Pad(object):
        """Drueckt der Reihe nach, was der Ablauf braucht."""

        def __init__(self, f, texte):
            self.f, self.texte = f, texte
            self.n = 0

    for w, h in ((320, 240), (1920, 1080)):
        H.set_screen(w, h)
        f = H.make_frontend(page=0)
        f._town_neu_verbunden = lambda: None
        gezeigt = []

        def feld(titel, vorschlag="", maxlen=None, art_=None, f=f, w=w):
            gezeigt.append(art_)
            return ADR if art_ == "adresse" else "Pad%d" % w
        echt = type(f).name_abfragen
        # Raster: jede Art, jedes Feld im Bild
        for art_ in ("adresse", "name", "text"):
            f.PICKER_FELDER = f._picker_felder_fuer(art_)
            rechtecke = []
            fr, ft = f.fb.rect, f.fb.text
            f.fb.rect = lambda x, y, b_, h_, *a, **k: (
                rechtecke.append((x, y, b_, h_)), fr(x, y, b_, h_, *a, **k))
            f.fb.text = lambda x, y, txt, sk, *a, **k: (
                rechtecke.append((x, y, len(txt) * 8 * sk, 8 * sk)),
                ft(x, y, txt, sk, *a, **k))
            # so weit oben wie in name_abfragen(), hoechstens
            f._draw_letter_picker(22 * (fm._skala(w, h) + 1)
                                  + 14 * fm._skala(w, h))
            del f.fb.rect, f.fb.text
            aus = [r for r in rechtecke if r[0] < 0 or r[1] < 0
                   or r[0] + r[2] > w or r[1] + r[3] > h]
            check("%d: Raster %s passt ins Bild" % (w, art_), not aus,
                  aus[:3])
            del f.PICKER_FELDER

        # eine Nachricht mit dem Pad: gross am Anfang, dann klein
        drueck = []

        def weg_zu(ziel, f=f):
            """Aktionen vom jetzigen Feld zum gewuenschten."""
            i = [k for k, x in enumerate(f.PICKER_FELDER)
                 if x == ziel or (ziel[1] is None and x[0] == ziel[0])][0]
            f._picker_i = i
        ziele = [("letter", "H"), ("letter", "i"), ("shift", None),
                 ("letter", "!"), ("done", None)]

        def lesen(timeout=None, f=f):
            if len(ziele) == 4:
                bild(f, "tastatur")
            weg_zu(ziele.pop(0))
            return "ok"
        f.inp.read_action = lesen
        text = f.name_abfragen("Nachricht", maxlen=60, art_="text")
        check("%d: Bildschirmtastatur schreibt 'Hi!'" % w, text == "Hi!",
              text)
        check("%d: danach wieder das alte Raster" % w,
              "PICKER_FELDER" not in f.__dict__)

        f.name_abfragen = feld
        antworten = [0, 0, 1]       # Pad, Pad, "nur online"
        titel = []

        def wahl(tt, optionen, *a, f=f, **k):
            titel.append(tt)
            f.inp.read_action = lambda timeout=None: "ok"
            type(f)._wizard_choice(f, tt, optionen, *a, **k)
            bild(f, "anmelden%d" % len(titel))
            return antworten.pop(0)
        f._wizard_choice = wahl
        erg = f.town_anmelden_bildschirm()
        d = TOWN.laden()
        check("%d: angemeldet" % w, erg and "Pad%d" % w in erg
              and TOWN.modus(d) == "bot" and d["tafel"]
              and not d["spielt"], erg)
        check("%d: danach auf der Hauptseite" % w,
              f._town_kat_index() is not None)
        antworten[:] = [2, 1]       # abmelden, ja
        erg = f.town_anmelden_bildschirm()
        check("%d: abgemeldet, Eintrag weg" % w,
              erg == T("town_an_ab_fertig") and f._town_kat_index() is None,
              erg)
        antworten[:] = [None]
        check("%d: Abbruch laesst alles, wie es ist" % w,
              f.town_anmelden_bildschirm() is None
              and TOWN.modus(TOWN.laden()) != "bot")
        antworten[:] = [0, 1, 0, None]   # falsche Adresse, nochmal, Abbruch
        f.name_abfragen = lambda *a, **k: ""
        check("%d: leere Adresse: Grund, dann Abbruch" % w,
              f.town_anmelden_bildschirm() is None)
    srv.stop()

print("\nTest 5: Texte")
fehlt = []
quelle = open(os.path.join(REPO, "frontend", "verwaltung.html"),
              encoding="utf-8").read()
for g in TA.GRUENDE:
    for tab in ("de", "en"):
        if not TR.TRANSLATIONS.get("town_an_" + g, {}).get(tab):
            fehlt.append((tab, g))
check("zu jedem Grund ein Text", not fehlt, fehlt)
check("die Browserseite kennt das Anmelden",
      "/api/town_anmelden" in quelle and "town_an_g" in quelle)

print()
if fails:
    print("FEHLGESCHLAGEN (%d):" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
