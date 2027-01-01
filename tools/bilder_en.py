#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Bilder der englischen Anleitungen.

Dieselben Bildschirme wie in den deutschen, mit Dragend auf Englisch:
Tafel, Town-Fenster, Meinungskasten, Post, der untere Rand der Hauptseite,
die Verwaltung im Browser und die Hauptseite mit SNES ALTTP Tracker und
SMW Hacks. Namen und Nachrichten sind erfunden, der Town-Bot laeuft im
selben Prozess.

Schreibt docs/_anleitung_assets/*_en.png. Braucht Pillow und, fuer die
Verwaltung, Playwright. Ohne Playwright bleibt das vorhandene Bild.

Aufruf:
    python3 tools/bilder_en.py
"""
import json
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.argv = sys.argv[:1]
import screenshots_bauen as SB                           # noqa: E402
import fe.translations as TR                             # noqa: E402
from PIL import Image                                    # noqa: E402

ZIEL = os.path.join(_REPO, "docs", "_anleitung_assets")
fm, H = SB.fm, SB.H

# Was in den deutschen Bildern von den Mitspielern kommt
SATZ = {
    "Mute City gewonnen": "Mute City won",
    "Yoshi gefunden": "Yoshi found",
    "Mute City gewonnen (+25) - F-Zero": "Mute City won (+25) - F-Zero",
    "Yoshi gefunden (+10) - Super Mario World":
        "Yoshi found (+10) - Super Mario World",
    "Welt 1 geschafft (+5) - Super Mario World":
        "World 1 beaten (+5) - Super Mario World",
    "Wer hat heute Abend Lust auf Netplay?": "Netplay tonight, anyone?",
    "Bin dabei! In 10 Minuten?": "I'm in! In 10 minutes?",
    "Passt, bis gleich!": "Great, see you then!",
    "Danke fürs Mitspielen gestern!": "Thanks for playing yesterday!",
    "Hab endlich Welt 8 geschafft!": "Finally beat world 8!",
}
NAME = {"preview_16_town_tafel.png": "town_tafel_en.png",
        "preview_17_town_fenster.png": "town_fenster_en.png",
        "preview_19_town_meinungen.png": "town_meinungen_en.png"}


def bild(fb):
    b, g, r, _a = Image.frombytes(
        "RGBA", (fb.width, fb.height), bytes(fb.buf)).split()
    return Image.merge("RGB", (r, g, b))


def ablegen(im, name):
    im.save(os.path.join(ZIEL, name), optimize=True)
    print("    %s  (%dx%d)" % ((name,) + im.size))


def fernseher():
    """Tafel, Fenster und Meinungen aus screenshots_bauen.town_bilder(),
    dazu die Post und der Rand der Hauptseite."""
    sys.path.insert(0, os.path.join(_REPO, "town_bot"))
    import town_kern as BK

    class Daten(BK.Daten):
        def ereignis(self, sid, art, zeit, spiel, system, text="", *a, **k):
            return super().ereignis(sid, art, zeit, spiel, system,
                                    SATZ.get(text, text), *a, **k)

        def verlauf_dazu(self, art, name, text, *a, **k):
            return super().verlauf_dazu(art, name, SATZ.get(text, text),
                                        *a, **k)

    class Api(BK.Api):
        def anfrage(self, methode, pfad, kopf, rumpf=b"", *a, **k):
            if pfad == "/api/post_senden":
                j = json.loads(rumpf.decode())
                j["text"] = SATZ.get(j["text"], j["text"])
                rumpf = json.dumps(j).encode()
            return super().anfrage(methode, pfad, kopf, rumpf, *a, **k)

    fertig = []

    def speichern(fb, name):
        ablegen(bild(fb).resize((1220, 686), Image.LANCZOS), NAME[name])
        if name != "preview_17_town_fenster.png" or fertig:
            return
        fertig.append(1)
        # Noch steht der Bot: Hauptseite und Post
        import fe.town as TOWN
        f = SB.ohne_vorauslader(H.make_frontend(page=0))
        f.town = TOWN.Town(sender=TOWN.Sender())
        f.town.online_holen()
        f.draw()
        im = bild(f.fb)
        ablegen(im.crop((780, 975, 1850, 975 + 50)),
                "town_hauptseite_unten_en.png")
        f.inp.read_action = lambda *a, **k: "back"
        f.town_post_bildschirm()
        ablegen(bild(f.fb).resize((1220, 686), Image.LANCZOS)
                .crop((0, 0, 1220, 520)), "town_post_en.png")

    alt = BK.Daten, BK.Api, SB.speichern
    BK.Daten, BK.Api, SB.speichern = Daten, Api, speichern
    try:
        SB.town_bilder()
    finally:
        BK.Daten, BK.Api, SB.speichern = alt


def menue(sprache):
    """Hauptseite, Spieleliste und Galerie fuer die Anleitung zum
    PC-Programm (tools/pc_anleitung_erzeugen.py), in beiden Sprachen."""
    import fe.settings as S
    TR.CURRENT_LANG = sprache
    namen = {"Favoriten": "Favorites", "Weiterspielen": "Continue Playing",
             "Zuletzt gespielt": "Recently Played",
             "Sammlungen": "Collections", "Zufalls-Zock": "Random Pick"}

    def englisch(f):
        """Was in den Beispieldaten deutsch steht."""
        if sprache == "en":
            f.cats = [(namen.get(n, n), k, s) for n, k, s in f.cats]
        return f

    def daten(_system, name):
        d = dict(SB.META.get(name, {}))
        if sprache == "en" and "genre" in d:
            d["genre"] = d["genre"].replace("Rollenspiel", "RPG")
        return d
    fm.get_meta = daten
    for name, ansicht in (("haupt", "kachelwand"), ("liste", "liste"),
                          ("galerie", "galerie")):
        if name == "haupt":
            S.ANSICHT_HAUPT_FILE = os.path.join(SB._TMP, "ansicht_pc.txt")
            S.ansicht_haupt_schreiben(ansicht)
            H._zwischenspeicher_leeren()
            f = englisch(SB.hauptseite(1920, 1080))
            f._ansicht_haupt = None
        else:
            f = englisch(SB.spieleliste(1920, 1080))
            f.ansicht_setzen(ansicht)
        f.draw()
        ablegen(bild(f.fb).resize((1000, 562), Image.LANCZOS).quantize(
            200, dither=Image.Dither.NONE),
                "menue_%s_%s.png" % (name, sprache))
        if name == "haupt":
            S.ansicht_haupt_schreiben("liste")
            H._zwischenspeicher_leeren()


def einfach(sprache):
    """Die einfache Ansicht des Systemmenues fuer die Kurzanleitung
    (Build 493)."""
    TR.CURRENT_LANG = sprache
    H.set_screen(1920, 1080)
    f = SB.ohne_vorauslader(H.make_frontend(page=1))
    f.cats = [("System", fm.system_items(einfach=True), None)]
    f.cat_i, f.nav_path, f.item_i, f.scroll = 0, [], 1, 0
    f.ansicht_setzen("liste")
    f.draw()
    # Unten und rechts ist nichts: weg damit, dann ist die Schrift groesser
    ablegen(bild(f.fb).crop((0, 0, 1220, 740)).resize(
        (1000, 607), Image.LANCZOS).quantize(
        200, dither=Image.Dither.NONE), "menue_einfach_%s.png" % sprache)


def tracker(sprache):
    """Hauptseite mit den beiden Zusatzpunkten"""
    f = SB.hauptseite(1920, 1080)
    alle = f.cats[0][1]
    f.cats = [(n, alle, k) for n, k in (
        ("SMW Hacks", "SMW_HACKS"),
        ("SNES ALTTP Tracker", "SNES_ALTTP_TRACKER"),
        ("System", "SYSTEM"))]
    f.cat_i = 1
    f.ansicht_haupt_setzen("liste")
    f.draw()
    ablegen(bild(f.fb).resize((1220, 686), Image.LANCZOS)
            .crop((0, 0, 1220, 560)), "snes_tracker_%s.png" % sprache)


def verwaltung():
    """Die echte Seite im Browser, mit festen Antworten"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("    (Playwright fehlt - town_verwaltung_en.png bleibt)")
        return
    antwort = {
        "/api/info": {"sprache": "en", "pin": False, "version": "5.5",
                      "name": "MiSTer"},
        "/api/systeme": [],
        "/api/town": {"eingerichtet": False, "modus": "", "name": "Dragrem"},
    }

    def beantworten(route):
        pfad = "/" + route.request.url.split("/", 3)[3].split("?")[0]
        if pfad == "/":
            with open(os.path.join(_REPO, "frontend", "verwaltung.html"),
                      encoding="utf-8") as f:
                route.fulfill(body=f.read(), content_type="text/html")
        else:
            route.fulfill(body=json.dumps(antwort.get(pfad, {})),
                          content_type="application/json")
    with sync_playwright() as p:
        b = p.chromium.launch()
        s = b.new_page(viewport={"width": 900, "height": 860},
                       device_scale_factor=2)
        s.route("**/*", beantworten)
        s.goto("http://mister.local:8090/")
        s.click("#tab-town")
        s.wait_for_function(
            "document.getElementById('town-name').value === 'Dragrem'")
        s.fill("#town-server", "https://my-pc.tail1234.ts.net")
        s.fill("#town-schluessel", "x" * 32)
        for n in ("spielt", "erfolge", "netplay", "tafel", "post",
                  "wertungen", "ticker"):
            s.check("#town-" + n)
        s.evaluate("document.activeElement.blur()")
        roh = s.screenshot(full_page=True)
        b.close()
    import io
    ablegen(Image.open(io.BytesIO(roh)).convert("RGB"),
            "town_verwaltung_en.png")


def main():
    import fe.weihnachten as WN
    WN.ERZWUNGEN = False
    SB.cover_vorbereiten()
    SB.daten_unterschieben()
    menue("de")
    tracker("de")
    einfach("de")
    menue("en")
    tracker("en")
    einfach("en")
    fernseher()
    verwaltung()


if __name__ == "__main__":
    main()
