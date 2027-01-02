#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Bilder fuer README und VORSCHAU aus dem ECHTEN Zeichenpfad
erzeugen (Build 129).

WARUM ES DAS GIBT. Die Bilder im Verzeichnis screenshots/ waren von
Hand entstanden und danach nie wieder angefasst worden. Beim Nutzer
kam das als "auch die Screenshots sind veraltet" zurueck - zu Recht:
sie zeigten die Spieleliste von Build 100, die drei Ansichten (Build
122/124) gab es darauf ueberhaupt nicht, und die Hauptseite sah anders
aus als heute.

Ein Bild, das nur einmal von Hand entsteht, veraltet zwangslaeufig.
Dieses Skript macht daraus etwas, das sich nach jedem groesseren Build
in einer Minute neu erzeugen laesst.

WAS ECHT IST UND WAS NICHT. Gezeichnet wird mit fb.rect/fb.text/
draw() - demselben Weg, den das Frontend auf dem Geraet nimmt,
inklusive Overscan, Kastenstufen, Schriften und Farben. Was hier zu
eng aussieht, ist auf dem Geraet auch zu eng.

Nicht echt sind die INHALTE: Spieltitel, Cover und Spielstaende sind
Platzhalter. Cover sind urheberrechtlich geschuetzt und haben in einem
oeffentlichen Bilderverzeichnis nichts verloren - die hier erzeugten
Ersatzcover sind einfache Farbflaechen mit Rahmen und Titelbalken. Die
Sysart-Abzeichen der Hauptseite sind dagegen die echten aus
frontend/sysart, die gehoeren zum Projekt.

Ausfuehren:
    python3 tools/screenshots_bauen.py [Zielordner]
"""
import os
import shutil
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

import _harness as H                                    # noqa: E402

fm = H.fm
# Build 455: ohne den Gruss vom 24. und 31.12. - die Bilder sollen nicht
# davon abhaengen, an welchem Tag sie entstehen.
fm.seasonal_decoration = lambda: None
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_REPO,
                                                          "screenshots")

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow fehlt - ohne das kann ich nichts speichern.\n"
             "  pip install Pillow")


# Farben fuer die Ersatzcover. Bewusst kraeftig und unterschiedlich:
# an einer Kachelwand aus Grautoenen sieht man nicht, ob das Raster
# taugt.
FARBEN = [
    (176, 58, 46), (40, 116, 166), (34, 153, 84), (183, 149, 11),
    (125, 60, 152), (23, 165, 137), (211, 84, 0), (52, 73, 94),
    (192, 57, 43), (41, 128, 185), (39, 174, 96), (243, 156, 18),
    (142, 68, 173), (26, 188, 156), (230, 126, 34), (44, 62, 80),
    (169, 50, 38), (36, 113, 163), (30, 132, 73), (185, 119, 14),
]

TITEL = [
    "Super Mario World",
    "The Legend of Zelda - A Link to the Past",
    "König der Löwen",
    "F-Zero",
    "Chrono Trigger",
    "Secret of Mana",
    "Super Metroid",
    "Grüße aus Straßburg",
    "Mega Man X",
    "Donkey Kong Country 2 - Diddy's Kong Quest",
    "Star Fox",
    "Earthbound",
    "Terranigma",
    "Pilotwings",
    "Actraiser",
    "Tetris Attack",
    "Yoshi's Island",
    "Final Fantasy VI",
    "Illusion of Time",
    "Soul Blazer",
]

# Echte Namen und Systemschluessel - zu jedem gibt es eine Datei in
# frontend/sysart, sonst stuenden auf der Hauptseite nur Platzhalter.
KATEGORIEN = [
    ("Favoriten", "FAVORITES"), ("Weiterspielen", "CONTINUE"),
    ("Zuletzt gespielt", "RECENT"), ("Sammlungen", "COLLECTIONS"),
    ("Zufalls-Zock", "ZUFALLSZOCK"), ("Arcade", "ARCADE"),
    ("NES", "NES"), ("SNES", "SNES"), ("Game Boy", "GAMEBOY"),
    ("Game Boy Color", "GBC"), ("Game Boy Advance", "GBA"),
    ("Nintendo 64", "N64"), ("Mega Drive", "Genesis"),
    ("Master System", "SMS"), ("Game Gear", "GAMEGEAR"),
    ("Mega CD", "MegaCD"), ("PC Engine", "TGFX16"),
    ("Neo Geo", "NEOGEO"), ("Atari 2600", "ATARI2600"),
    ("Atari Lynx", "ATARILYNX"), ("ColecoVision", "COLECOVISION"),
    ("Intellivision", "INTELLIVISION"), ("Computer", "COMPUTER"),
    ("System", "SYSTEM"),
]

_TMP = tempfile.mkdtemp(prefix="screenshots_")


# 400x533 ist kein Zufall. Der groesste Kasten ist der Listenkasten auf
# HDMI (733x909) - ein Cover, das hineinpasst, ohne ganzzahlig
# vergroessert zu werden, laeuft dort durch den Passt-genau-Zweig und
# muss gar nicht verkleinert werden. Beim ersten Anlauf standen hier
# 600x800, und das Skript lief nach zehn Minuten noch: zwanzig Cover
# mal ein halbes Dutzend Kastengroessen mal reine Python-
# Flaechenmittelung. Die Bildgroesse ist fuer Platzhalter voellig egal,
# die Laufzeit nicht.
COVER_B, COVER_H = 400, 533


def cover_bauen(pfad, farbe, w=COVER_B, h=COVER_H, titel=None):
    """Ein Ersatzcover als .art.

    BUILD 410 (Version 5.3): mit Titel. Ein Verlauf in der Farbe, ein
    heller Innenrahmen, der Spieltitel in grosser Schrift und unten klein
    "Platzhalter" - eine eigene, schlichte Gestaltung, die mit keiner
    echten Verpackung zu verwechseln ist. Ohne Titel (oder ohne Schrift
    auf dem Rechner) die alte Fassung:

    Rahmen, Flaeche, Titelbalken.

    Als .art statt PNG, weil das Frontend das ohne Bildbibliothek
    liest: so entstehen die Bilder auch auf einem Rechner ohne libpng
    gleich.

    Gebaut wird ZEILENWEISE aus drei fertigen Mustern statt Punkt fuer
    Punkt - es gibt hier nur drei Sorten Zeile, und eine Schleife ueber
    213 200 Bildpunkte je Cover ist der Unterschied zwischen zwei
    Sekunden und zehn Minuten."""
    import struct
    import zlib
    if titel and _cover_mit_titel(pfad, farbe, w, h, titel):
        return
    r, g, b = farbe
    hell = (min(255, r + 55), min(255, g + 55), min(255, b + 55))
    dunkel = (r // 3, g // 3, b // 3)
    rand_x = max(1, w // 14)
    rand_y = max(1, h // 18)

    def zeile(fuellung):
        p = bytes((fuellung[2], fuellung[1], fuellung[0], 255))
        d = bytes((dunkel[2], dunkel[1], dunkel[0], 255))
        return d * rand_x + p * (w - 2 * rand_x) + d * rand_x

    voll = bytes((dunkel[2], dunkel[1], dunkel[0], 255)) * w
    normal = zeile(farbe)
    balken = zeile(hell)
    balken_ab = h * 3 // 4
    balken_bis = balken_ab + max(2, h // 11)

    zeilen = []
    for y in range(h):
        if y < rand_y or y >= h - rand_y:
            zeilen.append(voll)
        elif balken_ab <= y < balken_bis:
            zeilen.append(balken)
        else:
            zeilen.append(normal)
    roh = b"".join(zeilen)
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h) + zlib.compress(roh, 6))


def _cover_mit_titel(pfad, farbe, w, h, titel):
    """Das Ersatzcover mit Titel (Build 410). -> False, wenn keine
    Schrift da ist."""
    import struct
    import zlib
    from PIL import ImageDraw, ImageFont
    schrift = None
    for kandidat in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            schrift = ImageFont.truetype(kandidat, w // 9)
            klein = ImageFont.truetype(kandidat, w // 22)
            break
        except OSError:
            continue
    if schrift is None:
        return False
    r, g, b = farbe
    bild = Image.new("RGB", (w, h))
    zeichnen = ImageDraw.Draw(bild)
    for y in range(h):                              # Verlauf nach unten
        k = 1.0 - 0.55 * y / h
        zeichnen.line([(0, y), (w, y)],
                      fill=(int(r * k), int(g * k), int(b * k)))
    rand = w // 18
    hell = (min(255, r + 90), min(255, g + 90), min(255, b + 90))
    zeichnen.rectangle([rand, rand, w - rand - 1, h - rand - 1],
                       outline=hell, width=max(2, w // 80))
    # Titel umbrechen: Woerter auffuellen, solange die Zeile passt
    zeilen, zeile = [], ""
    for wort in titel.replace(" - ", " ").split():
        probe = (zeile + " " + wort).strip()
        if zeichnen.textlength(probe, font=schrift) <= w - 4 * rand:
            zeile = probe
        else:
            if zeile:
                zeilen.append(zeile)
            zeile = wort
    if zeile:
        zeilen.append(zeile)
    zeilen = zeilen[:5]
    hoehe = w // 9 + w // 40
    y = (h - len(zeilen) * hoehe) // 2 - h // 12
    for z in zeilen:
        breite = zeichnen.textlength(z, font=schrift)
        zeichnen.text(((w - breite) // 2 + 3, y + 3), z, font=schrift,
                      fill=(0, 0, 0))
        zeichnen.text(((w - breite) // 2, y), z, font=schrift,
                      fill=(255, 255, 255))
        y += hoehe
    unten = "PLATZHALTER"
    breite = zeichnen.textlength(unten, font=klein)
    zeichnen.text(((w - breite) // 2, h - rand - w // 10), unten,
                  font=klein, fill=hell)
    roh = bild.convert("RGBA").tobytes("raw", "BGRA")
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h) + zlib.compress(roh, 6))
    return True


def cover_vorbereiten():
    """Fuer jeden Beispieltitel ein Ersatzcover anlegen und ART_BASE
    darauf zeigen lassen."""
    basis = os.path.join(_TMP, "art")
    os.makedirs(os.path.join(basis, "SNES"), exist_ok=True)
    # Der Dateiname richtet sich nach dem TITEL, nicht nach dem
    # ROM-Pfad - so sucht das Frontend (siehe cover_pfad_und_kasten()).
    # Beim ersten Anlauf hiessen die Dateien "0.art".."19.art", und das
    # Ergebnis war ein Raster aus lauter leeren Kacheln.
    for i, titel in enumerate(TITEL):
        cover_bauen(os.path.join(basis, "SNES", titel + ".art"),
                    FARBEN[i % len(FARBEN)], titel=titel)
    fm.ART_BASE = basis
    fm.ART_HD = basis
    import fe.art as A
    A.ART_BASE = basis
    A.ART_HD = basis
    A._art_index_cache.clear()
    # Der Miniatur-Zwischenspeicher gehoert in den Temporaerordner -
    # sonst schreibt ein Bilderlauf in den echten Cache des Rechners.
    A.THUMB_CACHE_DIR = os.path.join(_TMP, "thumbs")
    os.makedirs(A.THUMB_CACHE_DIR, exist_ok=True)
    fm.SYSART_BASE = os.path.join(_REPO, "frontend", "sysart")
    A.SYSART_BASE = fm.SYSART_BASE
    fm.KACHELN.BASIS = os.path.join(fm.SYSART_BASE, "eckig")
    # Build 314: der Fotosatz der neuen Hauptseiten. Ohne diese zwei
    # Zeilen zeigt das Bild die Abzeichen und behauptet damit etwas
    # anderes, als auf dem Geraet zu sehen ist.
    fm.SYSART_FOTO_BASE = os.path.join(_REPO, "frontend", "sysart_foto")
    A.SYSART_FOTO_BASE = fm.SYSART_FOTO_BASE


# Spieldaten als Platzhalter. Ohne sie steht in der Infospalte nur der
# Titel, und die Galerie - deren halbe Daseinsberechtigung diese Spalte
# ist - saehe auf dem Bild leer aus. Ein frisch installiertes Frontend
# ohne Artwork-Datenbank sieht tatsaechlich so aus; als Werbebild waere
# es trotzdem irrefuehrend.
META = {
    "Super Mario World": {"year": "1990", "players": "2",
                          "genre": "Jump & Run"},
    "The Legend of Zelda - A Link to the Past":
        {"year": "1991", "players": "1", "genre": "Action-Adventure"},
    "König der Löwen": {"year": "1994", "players": "1", "genre": "Jump & Run"},
    "F-Zero": {"year": "1990", "players": "1", "genre": "Rennspiel"},
    "Chrono Trigger": {"year": "1995", "players": "1", "genre": "Rollenspiel"},
    "Secret of Mana": {"year": "1993", "players": "3",
                       "genre": "Action-Rollenspiel"},
    "Super Metroid": {"year": "1994", "players": "1", "genre": "Action"},
    "Mega Man X": {"year": "1993", "players": "1", "genre": "Action"},
    "Star Fox": {"year": "1993", "players": "1", "genre": "Shooter"},
    "Earthbound": {"year": "1994", "players": "1", "genre": "Rollenspiel"},
}

SPIELZEIT = {
    "Chrono Trigger": {"seconds": 41 * 3600 + 12 * 60, "launches": 23},
    "Super Mario World": {"seconds": 9 * 3600 + 40 * 60, "launches": 14},
    "Secret of Mana": {"seconds": 3 * 3600 + 5 * 60, "launches": 4},
    "Super Metroid": {"seconds": 12 * 3600, "launches": 8},
}


# Beschreibungen als Platzhalter (Build 139). Auf dem Geraet kommen
# sie aus synopsis_de.tsv/synopsis_en.tsv der Artwork-Datenbank unter
# /media/fat/docs; hier wird genau so eine Datei in einem
# Temporaerordner angelegt und DOCS_BASE darauf gezeigt. Damit laeuft
# der Text durch denselben Weg wie spaeter auf dem MiSTer - inklusive
# Namensabgleich und Umbruch.
#
# Die Texte sind eigene Kurzfassungen, nicht die der Datenbank: ein
# Bilderverzeichnis im Repo ist nicht der Ort, fremde Texte zu
# verbreiten.
BESCHREIBUNG = {
    "Super Mario World":
        "Mario und Luigi im Dinosaurierland: 96 Ausgänge, zahlreiche "
        "Geheimwege und der erstmals spielbare Yoshi, der Gegner "
        "verschlucken und dadurch besondere Fähigkeiten erlangen kann. "
        "Startspiel des Super Nintendo und bis heute eine der am "
        "dichtesten gebauten Welten der Reihe.",
    "The Legend of Zelda - A Link to the Past":
        "Link zieht aus, um Zelda und die sieben Weisen zu retten. Das "
        "Abenteuer führt durch eine helle Oberwelt und eine dunkle "
        "Spiegelwelt, zwischen denen man hin und her wechselt, um "
        "Rätsel zu lösen und Wege zu öffnen.",
    "König der Löwen":
        "Jump & Run zum Zeichentrickfilm, in zwei Lebensaltern: erst "
        "als junger Simba, spaeter als ausgewachsener Löwe mit anderen "
        "Fähigkeiten. Bekannt vor allem fuer seinen hohen "
        "Schwierigkeitsgrad.",
    "F-Zero":
        "Rennspiel mit schwebenden Gleitern auf Hochgeschwindigkeits"
        "kursen. Eines der ersten Spiele, das den Mode-7-Effekt des "
        "Super Nintendo fuer eine drehbare Streckenansicht nutzte.",
    "Chrono Trigger":
        "Eine Gruppe von Helden reist durch mehrere Zeitalter, um eine "
        "Katastrophe abzuwenden. Was in einer Epoche geschieht, "
        "verändert die nächste - daraus ergeben sich mehrere "
        "mögliche Enden.",
    "Secret of Mana":
        "Action-Rollenspiel, das bis zu drei Spieler gleichzeitig "
        "zulässt. Statt eines Menüs wählt man Angriffe und Zauber "
        "über einen Ring, der sich um die Figur legt.",
    "Super Metroid":
        "Samus Aran erkundet den Planeten Zebes. Neue Ausrüstung "
        "öffnet Wege, an denen man vorher vorbeigelaufen ist - die "
        "Vorlage fuer ein ganzes Genre.",
    "Mega Man X":
        "Schneller, beweglicher Ableger der Mega-Man-Reihe mit "
        "Wandsprung und Sprint. Besiegte Gegner hinterlassen ihre "
        "Waffe, und die Reihenfolge entscheidet über den "
        "Schwierigkeitsgrad.",
    "Star Fox":
        "Raumkampf in echtem 3D, moeglich durch den Super-FX-Chip im "
        "Modul. Drei Streckenzweige mit steigendem Schwierigkeitsgrad.",
    "Earthbound":
        "Rollenspiel in einer heutigen Vorstadt statt in einer "
        "Fantasiewelt: Baseballschläger statt Schwert, Hamburger "
        "statt Heiltrank, Bus statt Reitvogel.",
}


def beschreibungen_unterschieben():
    """Eine synopsis_de.tsv anlegen und die Datenbank darauf zeigen."""
    import fe.art as A
    import fe.translations as T
    ordner = os.path.join(_TMP, "docs", "SNES", "Artwork")
    os.makedirs(ordner, exist_ok=True)
    with open(os.path.join(ordner, "synopsis_de.tsv"), "w",
              encoding="utf-8") as fh:
        fh.write("#key\tsynopsis\n")
        for titel, text in BESCHREIBUNG.items():
            fh.write("%s\t%s\n" % (titel, text))
    A.DOCS_BASE = os.path.join(_TMP, "docs")
    A.FREMD_ZUSATZ_WURZELN = ()
    A.docs_caches_leeren()
    T.CURRENT_LANG = "de"


def daten_unterschieben():
    """Platzhalter-Spieldaten einhaengen.

    Die Spielzeit kommt NICHT ueber eine Attrappe an einer Funktion,
    sondern ueber die DATEI, aus der sie sonst gelesen wird. Grund: sie
    wird an vier Stellen gelesen (frontend.py, fe/achievements.py,
    fe/playtime.py selbst), und wer nur einen dieser Namen ersetzt,
    bekommt ein Bild, in dem die Galerie Stunden anzeigt und der
    Trophaeenraum daneben lauter Nullen - genau so beim ersten Anlauf
    passiert."""
    import json
    import fe.playtime as PT
    fm.get_meta = lambda syskey, name: META.get(name, {})

    daten = {t: dict(w, syskey="SNES") for t, w in SPIELZEIT.items()}
    pfad = os.path.join(_TMP, "playtime.json")
    with open(pfad, "w") as f:
        json.dump(daten, f)
    PT.PLAYTIME_FILE = pfad

    jahr = os.path.join(_TMP, "playtime_yearly.json")
    import datetime
    with open(jahr, "w") as f:
        json.dump({str(datetime.date.today().year):
                   {t: w["seconds"] for t, w in SPIELZEIT.items()}}, f)
    PT.PLAYTIME_YEARLY_FILE = jahr

    erst = os.path.join(_TMP, "first_played.json")
    with open(erst, "w") as f:
        json.dump({t: "2026-0%d-1%d" % (i + 1, i)
                   for i, t in enumerate(SPIELZEIT)}, f)
    PT.FIRST_PLAYED_FILE = erst


def ohne_vorauslader(f):
    """Den Vorauslader stilllegen.

    Sonst startet ein echter Arbeitsprozess, und der Bild-Cache liefert
    fuer einen Teil der Kacheln "kommt gleich" statt eines Bildes - auf
    dem Geraet richtig, in einem Standbild nur ein halb gefuelltes
    Raster.

    Muss NACH make_frontend() passieren: der Konstruktor setzt
    ART.auslagern selbst und wuerde eine Zuweisung davor
    ueberschreiben."""
    fm.ART.auslagern = None
    f.lader.beenden()
    return f


def speichern(fb, name):
    bild = Image.frombytes("RGBA", (fb.width, fb.height), bytes(fb.buf))
    b, g, r, _a = bild.split()
    Image.merge("RGB", (r, g, b)).save(os.path.join(ZIEL, name),
                                       optimize=True)
    print("    %s  (%dx%d)" % (name, fb.width, fb.height))


def spieleliste(breite, hoehe):
    """Die Spieleliste einer Kategorie, die auch SNES HEISST.

    make_frontend() nimmt die erste Kategorie, die auf dem
    Testrechner existiert - hier "Zufalls-Zock". Fuer ein Bild in der
    README ist das irrefuehrend: es zeigt SNES-Titel unter einer
    Ueberschrift, unter der so nie etwas stuende."""
    H.set_screen(breite, hoehe)
    f = ohne_vorauslader(H.make_frontend(page=1))
    spiele = [(t, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
              for i, t in enumerate(TITEL)]
    f.cats = [("SNES", {"folders": {}, "items": spiele}, "SNES")]
    f.cat_i = 0
    f.nav_path = []
    f.item_i = 4
    f.scroll = 0
    f._playtime_cache = dict(SPIELZEIT)
    return f


def hauptseite(breite, hoehe):
    H.set_screen(breite, hoehe)
    f = ohne_vorauslader(H.make_frontend(page=0))
    spiele = [(t, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
              for i, t in enumerate(TITEL)]
    f.cats = [(n, {"folders": {}, "items": list(spiele)}, k)
              for n, k in KATEGORIEN]
    f.cat_i = 7                                       # SNES
    return f


def alte_bilder_weg():
    """Build 410 (Version 5.3): vor einem vollen Lauf in den Ordner
    screenshots/ des Repos alles weg, was dieses Skript erzeugt oder
    frueher von Hand dort lag - sonst bleiben Bilder liegen, die keiner
    mehr erzeugt (und die etwas Altes zeigen). Nur im eigenen Ordner,
    nie in einem angegebenen Ziel."""
    if os.path.abspath(ZIEL) != os.path.join(_REPO, "screenshots"):
        return
    for n in os.listdir(ZIEL):
        if n.lower().endswith((".png", ".jpg")):
            os.remove(os.path.join(ZIEL, n))


def town_bilder():
    """Build 410: Tafel und Town-Fenster (Build 409) mit einem echten
    Bot-Kern im selben Prozess - Namen und Nachrichten sind erfunden."""
    import json
    import time
    sys.path.insert(0, os.path.join(_REPO, "town_bot"))
    import fe.town as TOWN
    import fe.wertungen as WT
    import town_kern as BK
    import town_server as BS
    TOWN.DATEI = os.path.join(_TMP, "town.json")
    TOWN.LOG = lambda *a: None
    d = BK.Daten(":memory:")
    api = BK.Api(d)
    srv = BS.TownServer(api, port=0, host="127.0.0.1")
    bot = "http://127.0.0.1:%d" % srv.start()
    jetzt = time.time()
    k_ich = d.anmelden(1, "Dragrem", 0)
    k_s = d.anmelden(2, "Sute", 0)
    k_c = d.anmelden(3, "Cirdan", 0)
    i_ich, i_s, i_c = (d.spieler(k)[0] for k in (k_ich, k_s, k_c))
    for i in (i_ich, i_s, i_c):
        d.schalter_setzen(i, True, False)
    for sid, spiel, system, vor in ((i_s, "Super Mario World", "SNES", 1460),
                                    (i_c, "F-Zero", "SNES", 400)):
        d.status(sid, "spielt", spiel, system, True, jetzt - vor)
        d.status(sid, "spielt", spiel, system, True, jetzt)
    d.status(i_ich, "menue", "", "", True, jetzt)
    for sid, sek in ((i_ich, 24000), (i_s, 11100), (i_c, 6300)):
        d.ereignis(sid, "gespielt", jetzt - 3600, "Super Mario World", "SNES",
                   sekunden=sek)
    d.ereignis(i_c, "erfolg", jetzt - 3000, "F-Zero", "SNES",
               "Mute City gewonnen", 25)
    d.ereignis(i_s, "erfolg", jetzt - 2000, "Super Mario World", "SNES",
               "Yoshi gefunden", 10)
    t0 = jetzt - 47 * 60
    for n, (art, name, text) in enumerate((
            ("spielt", "Cirdan", "F-Zero (SNES)"),
            ("erfolg", "Cirdan", "Mute City gewonnen (+25) - F-Zero"),
            ("nachricht", "Sute", "Wer hat heute Abend Lust auf Netplay?"),
            ("netplay", "Dragrem", "Secret of Mana (SNES)"),
            ("nachricht", "Cirdan", "Bin dabei! In 10 Minuten?"),
            ("nachricht", "Dragrem", "Passt, bis gleich!"),
            ("spielt", "Sute", "Super Mario World (SNES)"),
            ("erfolg", "Sute", "Yoshi gefunden (+10) - Super Mario World"),
            # Build 472: zwei Erfolge im selben Spiel werden eine Zeile
            ("erfolg", "Sute", "Welt 1 geschafft (+5) - Super Mario World"),
            # Build 411: eine Wertung im Town-Fenster
            ("wertung", "Cirdan", "Secret of Mana (SNES): 93 %"))):
        d.verlauf_dazu(art, name, text, t0 + n * 5 * 60)
    for k, text in ((k_s, "Danke fürs Mitspielen gestern!"),
                    (k_c, "Hab endlich Welt 8 geschafft!")):
        api.anfrage("POST", "/api/post_senden", {BK.KOPF: k},
                    json.dumps({"an": i_ich, "text": text}).encode(),
                    "127.0.0.2")
    # Build 411: gemeinsame Wertungen (erfundene) - fuer das Spiel der
    # Woche auf der Tafel und den Meinungskasten
    k_b = d.anmelden(4, "Bobo", 0)
    i_b = d.spieler(k_b)[0]
    for sid in (i_ich, i_s, i_c, i_b):
        d.teilen_setzen(sid, True)
    for sid, k, titel, spass, fazit, werte in (
            (i_s, "SNES|super mario world", "Super Mario World", 96,
             "pflicht", {"grafik": 90, "sound": 95, "steuerung": 98}),
            (i_c, "SNES|super mario world", "Super Mario World", 88, "",
             {"grafik": 85}),
            (i_b, "SNES|super mario world", "Super Mario World", 84, "fans",
             {}),
            (i_s, "SNES|secret of mana", "Secret of Mana", 90, "zu_zweit",
             {}),
            (i_c, "SNES|secret of mana", "Secret of Mana", 93, "", {}),
            (i_s, "SNES|f zero", "F-Zero", 80, "", {})):
        d.wertung_setzen(sid, {"k": k, "titel": titel, "system": "SNES",
                               "spass": spass, "werte": werte,
                               "fazit": fazit}, jetzt - 1800)
    TOWN.speichern({"server": bot, "schluessel": k_ich, "name": "Dragrem",
                    "spielt": True, "erfolge": True, "netplay": True,
                    "tafel": True, "post": True, "wertungen": True})
    # Echte Uhrzeiten (der Harness setzt sonst ueberall "13:37")
    alt_strftime = fm.time.strftime
    fm.time.strftime = H._echt_strftime
    try:
        H.set_screen(1920, 1080)
        f = ohne_vorauslader(H.make_frontend(page=0))
        f.town = TOWN.Town(sender=TOWN.Sender())
        f.town.online_holen()
        f.inp.read_action = lambda *a, **k: "back"
        f.town_tafel_bildschirm()
        speichern(f.fb, "preview_16_town_tafel.png")
        f.town_fenster_bildschirm()
        speichern(f.fb, "preview_17_town_fenster.png")
        # Build 411: der Meinungskasten (mit eigener Wertung auf der Karte)
        WT.an_setzen(True)
        f = ohne_vorauslader(H.make_frontend(
            page=1, titles=["Super Mario World (USA)", "F-Zero (USA)"]))
        WT.speichern("SNES", "Super Mario World (USA)",
                     {"spass": 91, "grafik": 90, "sound": 90,
                      "fazit": "gut_gealtert"})
        f.town = TOWN.Town(sender=TOWN.Sender())
        f.town.wertungen_lokal = f._town_wertungen_lokal
        f.town.wertungen_takt(sofort=True)
        f.item_i = 0
        f.inp.read_action = lambda *a, **k: "back"
        f.town_meinungen_bildschirm()
        speichern(f.fb, "preview_19_town_meinungen.png")
        WT.loeschen("SNES", "Super Mario World (USA)")
        WT.an_setzen(False)
    finally:
        fm.time.strftime = alt_strftime
        srv.stop()


def weihnachts_bild():
    """Build 410: die Hauptseite mit Schnee, Muetze und Lichterkette
    (fe/weihnachten.py) - erzwungen, damit das Bild nicht vom Datum
    abhaengt."""
    import fe.weihnachten as WN
    WN.ERZWUNGEN = True
    try:
        f = hauptseite(1920, 1080)
        f.ansicht_haupt_setzen("liste")
        f.draw()
        f._last_input_time = H.NOW[0] - 5.0
        for _ in range(12):
            H.NOW[0] += 0.06
            f._schnee_tick(False, False)
        speichern(f.fb, "preview_18_weihnachten.png")
    finally:
        WN.ERZWUNGEN = False


def systemmenue_bild():
    """Build 471 (Version 5.5): das in Build 468 neu geordnete Systemmenue."""
    H.set_screen(1920, 1080)
    f = ohne_vorauslader(H.make_frontend(page=1))
    f.cats = [("System", fm.system_items(), None)]
    f.cat_i, f.nav_path, f.item_i, f.scroll = 0, [], 1, 0
    f.ansicht_setzen("liste")
    f.draw()
    speichern(f.fb, "preview_20_systemmenue.png")


def _landschaft(fb):
    """Ein gemaltes Hintergrundbild, fuer die Bilder von Build 499."""
    from PIL import Image, ImageDraw
    b, h = fb.width, fb.height
    oben, unten = (44, 30, 92), (236, 132, 92)
    im = Image.new("RGB", (1, h))
    for y in range(h):
        im.putpixel((0, y), tuple(o + (u - o) * y // h
                                  for o, u in zip(oben, unten)))
    im = im.resize((b, h))
    z = ImageDraw.Draw(im)
    z.ellipse((b * 62 // 100, h * 40 // 100, b * 78 // 100,
               h * 40 // 100 + b * 16 // 100), fill=(255, 214, 140))
    for farbe, tief, spitzen in (
            ((110, 62, 112), 0.62, (0, 9, 3, 12, 1, 10, 4, 11, 0)),
            ((66, 40, 88), 0.74, (6, 0, 10, 3, 12, 2, 7, 1, 9)),
            ((28, 20, 48), 0.88, (0, 5, 2, 7, 1, 4, 0, 6, 3))):
        punkte = [(b * i // (len(spitzen) - 1),
                   int(h * (tief - s * 0.012)))
                  for i, s in enumerate(spitzen)]
        z.polygon([(0, h)] + punkte + [(b, h)], fill=farbe)
    r, g, bl = im.split()
    return Image.merge("RGBA", (bl, g, r, Image.new("L", im.size))).tobytes()


def oberflaeche_bilder():
    """Build 499: Menue als Kacheln, Erfolge als Abzeichen, eigenes
    Hintergrundbild. Spielname, Erfolge und Icons sind erfunden."""
    import random

    def taste(*folge):
        rest = list(folge)
        return lambda timeout=None: rest.pop(0) if rest else "back"
    alt = (fm.ra_enabled, fm.lookup_ra_progress, fm.BADGES,
           fm.fetch_ra_game_achievements_cached)
    fm.ra_enabled, fm.lookup_ra_progress = lambda: True, lambda *a: (41, 64)
    try:
        f = spieleliste(1920, 1080)
        akt = ("spiel_info", "anleitung", "ra_showcase", "core_spiel",
               "eigen", "favorite", "completed", "aehnlich", "verstecken",
               "search", "filter", "buchstabe", "ansicht", "random")
        satz = {"ra_showcase": "ctx_erfolge", "favorite": "ctx_fav_aus",
                "completed": "ctx_done_an", "search": "ctx_suche",
                "random": "ctx_zufall", "eigen": "ctx_eigen_aus"}
        f.inp.read_action = taste()
        f._wizard_choice("", [fm.t(satz.get(a, "ctx_" + a)) for a in akt],
                         kacheln=list(akt), initial=2)
        speichern(f.fb, "preview_22_menue_kacheln.png")

        rnd = random.Random(5)
        namen = ("First Steps", "Treasure Hunter", "Not a Scratch",
                 "Against the Clock", "Secret Passage", "Grand Finale")

        class Icons(object):
            def fehlend(self, _n):
                return []

            def get(self, n):
                r = random.Random(n)
                a, c = ([r.randrange(40, 250) for _ in range(3)] + [255]
                        for _ in range(2))
                art = r.randrange(3)
                raus = bytearray()
                for y in range(64):
                    for x in range(64):
                        dx, dy = abs(x - 32), abs(y - 32)
                        drin = (dx * dx + dy * dy < 480, dx + dy < 26,
                                max(dx, dy) < 19)[art]
                        raus += bytes(a if drin else c)
                return 64, 64, bytes(raus)
        fm.BADGES = Icons()
        erf = [(namen[i % 6] + ("" if i < 6 else " %d" % (i // 6 + 1)),
                "Finish the level without losing a single life.",
                rnd.choice((5, 10, 25)), "b%d" % i, i < 41,
                "2026-11-%02d 20:15:00" % (1 + i % 28) if i < 41 else None,
                i < 30) for i in range(64)]
        fm.fetch_ra_game_achievements_cached = lambda *a, **k: erf
        f.inp.read_action = taste(*["right"] * 4)
        f.draw_ra_showcase_screen("Chrono Trigger", 1)
        speichern(f.fb, "preview_23_erfolge.png")
    finally:
        (fm.ra_enabled, fm.lookup_ra_progress, fm.BADGES,
         fm.fetch_ra_game_achievements_cached) = alt
    f = hauptseite(1920, 1080)
    fm.glas_farbe_setzen()
    f.fb.hintergrund_setzen(_landschaft(f.fb), "probe")
    f.ansicht_haupt_setzen("raster")
    f.cat_i = 2
    f.draw()
    speichern(f.fb, "preview_24_hintergrund.png")


def main():
    os.makedirs(ZIEL, exist_ok=True)
    alte_bilder_weg()
    # Build 410: die Weihnachts-Deko nur auf ihrem eigenen Bild - sonst
    # haengt es vom Datum des Laufs ab, ob ueberall Muetzen sitzen.
    import fe.weihnachten as WN
    WN.ERZWUNGEN = False
    cover_vorbereiten()
    daten_unterschieben()
    beschreibungen_unterschieben()
    print("Bilder nach %s" % ZIEL)

    print("  Hauptseite:")
    for ansicht, name in (("liste", "preview_1_kategorien.png"),
                          ("raster", "preview_7_hauptseite_raster.png"),
                          ("galerie", "preview_8_hauptseite_galerie.png")):
        f = hauptseite(1920, 1080)
        f.ansicht_haupt_setzen(ansicht)
        f.draw()
        speichern(f.fb, name)

    print("  Spieleliste:")
    for ansicht, name in (("liste", "preview_2_spieleliste.png"),
                          ("raster", "preview_9_liste_raster.png"),
                          ("galerie", "preview_10_liste_galerie.png")):
        f = spieleliste(1920, 1080)
        f.ansicht_setzen(ansicht)
        f.draw()
        speichern(f.fb, name)

    print("  Ordner-Navigation:")
    f = spieleliste(1920, 1080)
    _n, node, _k = f.cats[f.cat_i]
    node["folders"] = {
        "Final Fantasy VII": {"folders": {}, "items": [
            ("Final Fantasy VII (Disc 1)", "game",
             ("/f/ff7d1.chd", ".chd", "PSX", None, None)),
            ("Final Fantasy VII (Disc 2)", "game",
             ("/f/ff7d2.chd", ".chd", "PSX", None, None)),
            ("Final Fantasy VII (Disc 3)", "game",
             ("/f/ff7d3.chd", ".chd", "PSX", None, None))]},
        "Metal Gear Solid": {"folders": {}, "items": [
            ("Metal Gear Solid (Disc 1)", "game",
             ("/f/mgs1.chd", ".chd", "PSX", None, None)),
            ("Metal Gear Solid (Disc 2)", "game",
             ("/f/mgs2.chd", ".chd", "PSX", None, None))]},
    }
    node.pop("_display_items_cache", None)
    f.item_i = 0
    f.ansicht_setzen("liste")
    f.draw()
    speichern(f.fb, "preview_3_ordner.png")

    print("  Attract-Modus:")
    f = spieleliste(1920, 1080)
    try:
        f._enter_attract_mode()
        f.draw_attract()
        speichern(f.fb, "preview_4_attract.png")
    except Exception as e:                               # noqa: BLE001
        print("    (uebersprungen: %s)" % e)

    print("  Trophaeenraum und Jahresrueckblick:")
    # Diese beiden zeichnen NICHT nur - sie zeichnen und warten dann auf
    # eine Taste ("beliebige Taste kehrt zurueck"). Ohne Tastatur laeuft
    # das Skript an dieser Stelle endlos; beim ersten Anlauf lief es
    # nach zehn Minuten noch.
    #
    # Die Loesung ist nicht, die Schleife zu umgehen, sondern ihr zu
    # antworten: eine Attrappe liefert beim ersten Lesen "ok". Gezeichnet
    # wurde zu dem Zeitpunkt bereits (fb.flip() steht davor), das Bild
    # steht also vollstaendig im Puffer.
    for name, ruf in (("preview_5_trophaeenraum.png",
                       "draw_trophy_room_screen"),
                      ("preview_6_jahresrueckblick.png",
                       "draw_year_review_screen")):
        f = spieleliste(1920, 1080)
        f.inp.read_action = lambda *a, **k: "ok"
        try:
            getattr(f, ruf)()
            speichern(f.fb, name)
        except Exception as e:                           # noqa: BLE001
            print("    (%s uebersprungen: %s)" % (ruf, e))

    print("  Coverflow (Build 313, eigene Ansicht seit 318):")
    # Ueber die ECHTE Einstellung und nicht ueber eine Attrappe: so
    # laeuft genau der Weg, den das Frontend auch nimmt - samt der
    # HDMI-Schwelle.
    #
    # BUILD 318: ueber ansicht_setzen("coverflow"), nicht mehr ueber
    # einen eigenen Stil-Schalter. Haette diese Stelle weiter
    # galerie_stil_schreiben() gerufen, waere hier ab sofort die
    # klassische Galerie herausgekommen, und das Bild haette etwas
    # behauptet, was es nicht gibt.
    import fe.settings as _S
    f = spieleliste(1920, 1080)
    f.ansicht_setzen("coverflow")
    f.draw()
    speichern(f.fb, "preview_12_galerie_flow.png")

    print("  Die drei neuen Hauptseiten-Ansichten (Build 314/316):")
    # Ueber die ECHTE Einstellung und nicht ueber eine Attrappe -
    # sonst wuerde das Bild einen Weg zeigen, den das Frontend so nie
    # nimmt (samt HDMI-Schwelle).
    #
    # BUILD 316: ueber ansicht_haupt_setzen() und nicht mehr ueber
    # einen eigenen Stil-Schalter - den gibt es nicht mehr. Haette
    # diese Stelle weiter haupt_stil_schreiben() gerufen, waeren hier
    # ab sofort dreimal dasselbe Bild der Liste herausgekommen, und
    # die Vorschaubilder haetten etwas behauptet, was es nicht gibt.
    _S.ANSICHT_HAUPT_FILE = os.path.join(_TMP, "ansicht_haupt.txt")
    for ansicht, name in (("kachelwand", "preview_13_haupt_kachelwand.png"),
                          ("dashboard", "preview_14_haupt_dashboard.png"),
                          ("karussell", "preview_15_haupt_karussell.png")):
        _S.ansicht_haupt_schreiben(ansicht)
        H._zwischenspeicher_leeren()
        f = hauptseite(1920, 1080)
        f._ansicht_haupt = None
        f.draw()
        speichern(f.fb, name)
    _S.ansicht_haupt_schreiben("liste")
    H._zwischenspeicher_leeren()

    print("  Steckbrief (Build 311):")
    # Dieselbe Tasten-Attrappe wie beim Trophaeenraum: die Seite
    # zeichnet und wartet dann auf eine Taste. Gezeichnet ist sie zu
    # dem Zeitpunkt bereits (fb.flip() steht davor).
    for name, breite, hoehe in (("preview_11_spiel_info.png", 1920, 1080),
                                ("preview_crt_4_spiel_info.png", 320, 240)):
        f = spieleliste(breite, hoehe)
        f.inp.read_action = lambda *a, **k: "ok"
        # UND draw() STILLLEGEN. Anders als der Trophaeenraum zeichnet
        # der Steckbrief beim Verlassen die Liste wieder - im Puffer
        # stuende sonst genau das, was man NICHT sehen will. Beim
        # ersten Anlauf war das Bild die Spieleliste.
        f.draw = lambda *a, **k: None
        try:
            f.spiel_info_bildschirm()
            speichern(f.fb, name)
        except Exception as e:                           # noqa: BLE001
            print("    (uebersprungen: %s)" % e)

    print("  CRT 320x240 - dort entscheidet sich, ob eine Ansicht taugt:")
    for ansicht, name in (("liste", "preview_crt_1_liste.png"),
                          ("raster", "preview_crt_2_raster.png"),
                          ("galerie", "preview_crt_3_galerie.png")):
        f = spieleliste(320, 240)
        f.ansicht_setzen(ansicht)
        f.draw()
        speichern(f.fb, name)
    f = hauptseite(320, 240)
    f.ansicht_haupt_setzen("liste")
    f.draw()
    speichern(f.fb, "preview_crt_0_hauptseite.png")

    print("  Dragend Town (Build 409):")
    town_bilder()
    print("  Systemmenue:")
    systemmenue_bild()
    print("  Weihnachts-Deko:")
    weihnachts_bild()
    print("  Menue, Erfolge, Hintergrundbild (Build 499):")
    oberflaeche_bilder()

    shutil.rmtree(_TMP, ignore_errors=True)
    print()
    print("Fertig. Die Inhalte sind Platzhalter, das Layout ist echt.")


if __name__ == "__main__":
    main()
