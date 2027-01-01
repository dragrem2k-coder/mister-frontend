#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das eigene Farbschema in der Verwaltung im Browser (Build 412).

NUTZER: "1,2 und 5 machen wir" - Nummer 5 war "Theme-Editor im
Browser" (aus dem Vergleich mit FrontierMr, das einen eigenen
Theme-Editor hat).

GEPRUEFT WIRD:
  1. Dieselben sechs Farben wie im Frontend (THEME_FELDER ==
     THEME_FARBFELDER), dieselbe Datei.
  2. GET /api/theme: Vorlagen als #rrggbb mit Namen, das eigene Schema,
     das aktive; kaputte Vorlagen fallen weg.
  3. POST /api/theme: schreibt genau das Format, das das Frontend liest
     (eigenes_theme_lesen); eine falsche Farbe: 400 und nichts
     geschrieben; meldet "theme" bzw. "theme_an".
  4. Das Frontend: _theme_stand_web() zeigt nur, was man am Fernseher
     auch durchschalten kann (keine gesperrten Geheim-Themes);
     "theme_an" schaltet das Schema ein, "theme" nicht (ausser es lief
     schon); eine kaputte Datei faellt auf ein gueltiges Schema zurueck.
  5. Die Seite im Browser (Playwright): Reiter Farben, Felder gefuellt,
     Vorschau folgt, Kontrast-Warnung, Speichern schickt das Richtige,
     Export und Import.
"""
import json
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="theme_browser_")
DATEI = os.path.join(TMP, "theme_eigen.json")
KOPF = {"Host": "127.0.0.1", "X-Dragend": "1"}
SYS = list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS)
_alt = (fm.THEME_EIGEN_FILE, fm.THEME_FILE)
fm.THEME_EIGEN_FILE = DATEI
fm.THEME_FILE = os.path.join(TMP, "theme")
try:
    print("Test 1: dieselben Farben, dieselbe Datei")
    check("THEME_FELDER == THEME_FARBFELDER",
          tuple(VW.THEME_FELDER) == tuple(fm.THEME_FARBFELDER))
    check("dieselbe Datei", VW.THEME_DATEI == _alt[0])
    check("Farben wandeln hin und zurueck",
          VW.farbe_hex((16, 18, 24)) == "#101218"
          and VW.farbe_rgb("#101218") == [16, 18, 24]
          and VW.farbe_rgb("#FFfF00") == [255, 255, 0])
    check("Unsinn: None", VW.farbe_hex((1, 2)) is None
          and VW.farbe_hex((1, 2, 300)) is None
          and VW.farbe_rgb("101218") is None and VW.farbe_rgb("#12345") is None
          and VW.farbe_rgb(None) is None and VW.farbe_rgb("#gggggg") is None)

    print("Test 2 und 3: die Schnittstelle")
    gemeldet = []
    stand = {"vorlagen": [("dark", fm.THEMES["dark"]),
                          ("kaputt", {"C_BG": (1, 2)}),
                          ("green", fm.THEMES["green"])],
             "namen": {"dark": "Dunkel (Standard)", "green": "Retro-Gruen"},
             "eigen": None, "aktiv": "green"}
    V = VW.Verwaltung(VW.Bestand(SYS, lambda: [TMP]), pin_fn=lambda: None,
                      geaendert_fn=gemeldet.append, theme_fn=lambda: stand,
                      theme_datei=DATEI)

    def frag(methode, pfad, daten=None):
        st, _typ, roh = V.anfrage(methode, pfad, KOPF, "127.0.0.1", daten)
        try:
            return st, json.loads(roh.decode("utf-8"))
        except ValueError:
            return st, None
    st, a = frag("GET", "/api/theme")
    check("GET: zwei gueltige Vorlagen, kaputte weg, mit Titel",
          st == 200 and [v["name"] for v in a["vorlagen"]] == ["dark", "green"]
          and a["vorlagen"][0]["titel"] == "Dunkel (Standard)"
          and a["vorlagen"][0]["farben"]["C_BG"] == "#101218"
          and a["vorlagen"][1]["monochrome"] is True
          and a["eigen"] is None and a["aktiv"] == "green", a)
    farben = {"C_BG": "#000000", "C_PANEL": "#202020", "C_TEXT": "#f0f0f0",
              "C_DIM": "#808080", "C_TITLE": "#ffffff", "C_ACCENT": "#ff8800"}
    for falsch in ({"farben": dict(farben, C_DIM="grau")},
                   {"farben": {k: v for k, v in farben.items()
                               if k != "C_TITLE"}},
                   {"farben": "rot"}, {}):
        st, _a = frag("POST", "/api/theme", falsch)
        check("falsch (%s): 400, nichts geschrieben" % str(falsch)[:40],
              st == 400 and not os.path.exists(DATEI))
    check("ohne X-Dragend: 403", V.anfrage(
        "POST", "/api/theme", {"Host": "127.0.0.1"}, "127.0.0.1",
        {"farben": farben})[0] == 403 and not os.path.exists(DATEI))
    st, a = frag("POST", "/api/theme", {"farben": farben, "monochrome": True})
    roh = json.load(open(DATEI, encoding="utf-8"))
    check("POST: geschrieben im Format des Frontends",
          st == 200 and roh["C_ACCENT"] == [255, 136, 0]
          and roh["monochrome"] is True and set(roh) == set(
              list(VW.THEME_FELDER) + ["monochrome"])
          and not os.path.exists(DATEI + ".tmp"), roh)
    gelesen = fm.eigenes_theme_lesen(DATEI)
    check("das Frontend liest es genau so",
          gelesen and gelesen["C_ACCENT"] == (255, 136, 0)
          and gelesen["monochrome"] is True)
    check("gemeldet: 'theme' (nur speichern)", gemeldet == ["theme"]
          and a["verwenden"] is False and a["eigen"]["farben"] == farben)
    frag("POST", "/api/theme", {"farben": farben, "verwenden": True})
    check("mit 'verwenden': 'theme_an'", gemeldet[-1] == "theme_an")
    check("PIN gilt auch hier", VW.Verwaltung(
        VW.Bestand(SYS, lambda: [TMP]), pin_fn=lambda: "1234",
        theme_fn=lambda: stand, theme_datei=DATEI).anfrage(
        "GET", "/api/theme", KOPF, "127.0.0.1")[0] == 401)
    V_ohne = VW.Verwaltung(VW.Bestand(SYS, lambda: [TMP]),
                           pin_fn=lambda: None)
    st, _t, roh = V_ohne.anfrage("GET", "/api/theme", KOPF, "127.0.0.1")
    check("ohne theme_fn: leere Antwort statt Absturz",
          st == 200 and json.loads(roh)["vorlagen"] == [])

    print("Test 4: das Frontend")
    os.remove(DATEI)
    fm.eigenes_theme_laden()
    fe = H.make_frontend(page=0)
    _secrets = fm._load_secrets_unlocked
    fm._load_secrets_unlocked = lambda: set()
    ws = fe._theme_stand_web()
    check("Vorlagen: die freien Schemata - kein gesperrtes Geheim-Theme",
          [n for n, _t in ws["vorlagen"]] == fm.THEME_ORDER
          and fm.THEME_ORDER[:3] == ["dark", "light", "green"]
          and ws["eigen"] is None, [n for n, _t in ws["vorlagen"]])
    fm._load_secrets_unlocked = lambda: {"secret_theme_1"}
    check("freigeschaltetes Geheim-Theme ist dabei",
          "secret_gold" in [n for n, _t in fe._theme_stand_web()["vorlagen"]])
    fm._load_secrets_unlocked = _secrets
    fm._theme_datei_schreiben("dark")
    fm.apply_theme("dark")
    with open(DATEI, "w", encoding="utf-8") as fh:
        json.dump(dict({k: [10, 20, 30] for k in VW.THEME_FELDER},
                       C_ACCENT=[255, 136, 0], monochrome=False), fh)
    fe._verwaltung_geaendert("theme")
    fe._verwaltung_uebernehmen()
    check("'theme': gespeichert, aber nicht eingeschaltet",
          fm.current_theme_name() == "dark" and fm.C_ACCENT ==
          fm.THEMES["dark"]["C_ACCENT"] and "eigen" in fm.THEMES)
    fe._verwaltung_geaendert("theme_an")
    fe._verwaltung_uebernehmen()
    check("'theme_an': eingeschaltet und angewendet",
          fm.current_theme_name() == "eigen" and fm.C_ACCENT == (255, 136, 0)
          and fm.C_BG == (10, 20, 30))
    with open(DATEI, "w", encoding="utf-8") as fh:
        json.dump(dict({k: [1, 2, 3] for k in VW.THEME_FELDER},
                       C_ACCENT=[0, 255, 0]), fh)
    fe._verwaltung_geaendert("theme")
    fe._verwaltung_uebernehmen()
    check("lief schon: neue Farben gleich sichtbar",
          fm.C_ACCENT == (0, 255, 0))
    with open(DATEI, "w", encoding="utf-8") as fh:
        fh.write("{kaputt")
    fe._verwaltung_geaendert("theme")
    fe._verwaltung_uebernehmen()
    check("kaputte Datei: zurueck auf ein gueltiges Schema (kein Absturz)",
          "eigen" not in fm.THEMES and fm.C_BG == fm.THEMES["dark"]["C_BG"])
    fm._theme_datei_schreiben("dark")
    fm.apply_theme("dark")
    quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("die Verwaltung bekommt theme_fn und die Datei",
          "theme_fn=self._theme_stand_web, theme_datei=THEME_EIGEN_FILE"
          in quelle)

    print("Test 5: die Seite im Browser")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None
        print("  --   ohne Playwright nicht geprueft")
    if sync_playwright:
        if os.path.exists(DATEI):
            os.remove(DATEI)
        gemeldet.clear()
        stand["eigen"] = None
        V3 = VW.Verwaltung(VW.Bestand(SYS, lambda: [TMP]), port=0,
                           host="127.0.0.1", pin_fn=lambda: None,
                           geaendert_fn=gemeldet.append,
                           theme_fn=lambda: stand, theme_datei=DATEI)
        V3.start()
        try:
            with sync_playwright() as pw:
                br = pw.chromium.launch()
                seite = br.new_page(accept_downloads=True)
                fehler = []
                seite.on("pageerror", lambda e: fehler.append(str(e)))
                seite.goto("http://127.0.0.1:%d/" % V3.port)
                seite.click("#tab-farben")
                seite.wait_for_selector("#fa-vorlage option", state="attached")
                check("Reiter Farben: Vorlagen in der Auswahl, aktive markiert",
                      seite.locator("#fa-vorlage option").count() == 2
                      and "aktiv" in seite.locator(
                          "#fa-vorlage option").nth(1).inner_text())
                check("Felder mit der aktiven Vorlage gefuellt (Retro-Gruen)",
                      seite.input_value("#fa-C_BG-hex") == "#061009"
                      and seite.is_checked("#fa-mono"))
                seite.select_option("#fa-vorlage", "0")
                seite.click("#fa-nehmen")
                check("Vorlage uebernehmen", seite.input_value(
                    "#fa-C_BG-hex") == "#101218"
                    and not seite.is_checked("#fa-mono"))
                seite.fill("#fa-C_ACCENT-hex", "#ff8800")
                hg = seite.eval_on_selector(
                    "#fa-v-wahl", "e => getComputedStyle(e).backgroundColor")
                check("Vorschau folgt (Auswahl in der Akzentfarbe)",
                      hg == "rgb(255, 136, 0)", hg)
                check("guter Kontrast: keine Warnung",
                      seite.inner_text("#fa-warnung").strip() == "")
                seite.fill("#fa-C_TEXT-hex", "#141824")
                check("schlechter Kontrast: Warnung",
                      "Kontrast" in seite.inner_text("#fa-warnung"))
                seite.fill("#fa-C_TEXT-hex", "#dcdfe8")
                seite.click("#fa-an")
                seite.wait_for_timeout(500)
                roh = json.load(open(DATEI, encoding="utf-8")) \
                    if os.path.exists(DATEI) else {}
                check("Speichern und einschalten: Datei und Meldung",
                      roh.get("C_ACCENT") == [255, 136, 0]
                      and roh.get("C_TEXT") == [220, 223, 232]
                      and gemeldet == ["theme_an"], (roh, gemeldet))
                check("nach dem Speichern: Felder bleiben, 'Eigenes' aktiv in "
                      "der Auswahl", seite.input_value("#fa-C_ACCENT-hex")
                      == "#ff8800" and seite.input_value("#fa-vorlage")
                      == "eigen" and "aktiv" in seite.locator(
                          "#fa-vorlage option").nth(0).inner_text())
                with seite.expect_download() as dl:
                    seite.click("#fa-export")
                pfad = dl.value.path()
                exp = json.load(open(pfad, encoding="utf-8"))
                check("Export: Dragend-Farbschema als JSON",
                      dl.value.suggested_filename == "dragend_farbschema.json"
                      and exp.get("dragend_farbschema") == 1
                      and exp["farben"]["C_ACCENT"] == "#ff8800")
                imp = os.path.join(TMP, "fremd.json")
                with open(imp, "w", encoding="utf-8") as fh:
                    json.dump({"dragend_farbschema": 1, "monochrome": True,
                               "farben": dict(farben, C_BG="#112233")}, fh)
                seite.set_input_files("#fa-datei", imp)
                seite.wait_for_timeout(300)
                check("Import: Felder gefuellt, noch nicht gespeichert",
                      seite.input_value("#fa-C_BG-hex") == "#112233"
                      and seite.is_checked("#fa-mono")
                      and gemeldet == ["theme_an"])
                schlecht = os.path.join(TMP, "schlecht.json")
                with open(schlecht, "w", encoding="utf-8") as fh:
                    json.dump({"farben": farben}, fh)
                seite.set_input_files("#fa-datei", schlecht)
                seite.wait_for_timeout(300)
                check("Import einer fremden Datei: Fehlermeldung",
                      "kein Dragend-Farbschema" in seite.inner_text(
                          "#meldung")
                      and seite.input_value("#fa-C_BG-hex") == "#112233")
                check("keine Skriptfehler", not fehler, fehler)
                br.close()
        finally:
            V3.stop()
finally:
    fm.THEME_EIGEN_FILE, fm.THEME_FILE = _alt
    fm.eigenes_theme_laden()
    fm.apply_theme(fm.current_theme_name())
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
