#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueft die Spielbeschreibungen aus der fremden Datenbank (Build 139).

Der Nutzer wollte in der Galerie rechts neben dem Cover mehr sehen -
urspruenglich ein Bildschirmfoto, "ohne dass irgendetwas vorbereitet
oder umgerechnet werden muss". Beim Durchsehen der Ordner unter
/media/fat/docs kam etwas Besseres heraus: neben gameinfo.tsv liegt
dort je Sprache eine synopsis_<xx>.tsv mit einer Beschreibung pro
Spiel. Gemessen an der SNES-Datei des Nutzers: 1785 von 1802
Schluesseln haben einen Text (99%), Einlesen 4 ms, 1,3 MB im Speicher.

Das Frontend fuehrt Deutsch und Englisch - nur diese beiden Dateien
werden gelesen (Nutzerentscheidung).

Geprueft wird:
  1. Finden - exakt und ueber den unscharfen Namensabgleich,
  2. Sprache - Deutsch bevorzugt, Englisch fuellt Luecken; eine
     englische Oberflaeche bekommt NIE deutschen Text,
  3. Schalter "fremde Quellen" gilt auch hier,
  4. waehrend des Scrollens wird die 1,3-MB-Datei NICHT eingelesen,
  5. der Speicher laeuft nicht voll (hoechstens zwei Systemdateien),
  6. die Galerie zeichnet den Text wirklich - und die Liste nicht
     (dort haengt die Cache-Schluesselgroesse der Miniaturen dran).

Ausfuehren:
    python3 tools/test_beschreibung.py
"""
import os
import shutil
import sys
import tempfile
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

# DIE C-BIBLIOTHEK BESORGT DER PRUEFSTAND (siehe DRAGEND_LIB in
# tools/_harness.py, Build 239). Hier stand das einmal selbst, und das
# waere ein zweiter Ort fuer dieselbe Wahrheit gewesen.
#
# WARUM ES UEBERHAUPT DARAUF ANKOMMT: Test 9 weiter unten prueft eine
# Zusage, die es nur MIT dem Textzeichner in C gibt - der erste
# Auftritt eines Textes legt keinen Cache-Eintrag an, der zweite schon
# (Build 227). Ohne die Bibliothek faellt text() in den Streifen-Weg,
# der schon beim ersten Mal cacht, und der Test schlug fehl, ohne dass
# am Frontend etwas falsch war.
import _harness as H                                    # noqa: E402

sys.path.insert(0, os.path.join(_REPO, "frontend"))
import fe.art as A                                      # noqa: E402
import fe.settings as S                                 # noqa: E402
import fe.translations as T                             # noqa: E402

# Build 445: dieser Test zaehlt die EINZELNEN Aufrufe nach C - den Weg,
# den eine aeltere libdragend weiter geht. Gesammelt prueft
# tools/test_auftrag_445.py.
H.fm.Framebuffer.auftrag_ausfuehrer = None
fails = []


def syn(syskey, name, sprache, warten=2.0):
    """docs_synopsis(), aber mit Geduld.

    Seit Build 141 liest _docs_synopsis_tabelle() die 1,3-MB-Datei in
    einem HINTERGRUND-Thread (sie kostete im Zeichenweg des Geraets
    gemessen ueber eine Sekunde). Der erste Aufruf liefert deshalb
    planmaessig "" und weckt den Nachlader. Fuer die inhaltlichen
    Pruefungen hier interessiert das Ergebnis, nicht der Takt -
    also kurz warten. Dass der erste Aufruf leer ist UND den Nachlader
    weckt, prueft Test 4 ausdruecklich."""
    ende = time.time() + warten
    while True:
        t = A.docs_synopsis(syskey, name, sprache)
        if t or time.time() > ende:
            return t
        time.sleep(0.02)


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


def _text_mitschreiben(f, ziel):
    """Beide Textwege mitschreiben - fb.text() UND fb.text_viele().

    SEIT BUILD 227 gibt es zwei. Mehrere Zeilen auf einmal gehen als
    Bund nach C (fb.text_viele), einzelne und kurze weiterhin durch
    fb.text(). Ein Haken auf nur einem der beiden sieht je nach
    Textmenge alles oder nichts - und meldet dann einen Fehler, wo
    keiner ist.

    Rueckgabe: eine Funktion, die beide Haken wieder loest."""
    echt_text = f.fb.text
    echt_viele = f.fb.text_viele

    def _text(x, y, txt, sk, *a, **k):
        ziel.append(txt)
        return echt_text(x, y, txt, sk, *a, **k)

    def _viele(auftraege):
        auftraege = list(auftraege)
        ergebnis = echt_viele(auftraege)
        if ergebnis:
            # Nur was wirklich gezeichnet wurde: lehnt C den Bund ab,
            # zeichnet der Aufrufer ihn einzeln - und dann zaehlt ihn
            # schon der andere Haken.
            ziel.extend(auftrag[2] for auftrag in auftraege)
        return ergebnis

    f.fb.text = _text
    f.fb.text_viele = _viele

    def _loesen():
        f.fb.text = echt_text
        f.fb.text_viele = echt_viele

    return _loesen


DE = ("Super Mario World fuehrt Mario und Luigi ins Dinosaurierland, wo sie "
      "gemeinsam mit Yoshi gegen Bowser und die Koopalinge antreten. Das "
      "Spiel bietet 96 Ausgaenge und zahlreiche Geheimwege.")
EN = ("Super Mario World takes Mario and Luigi to Dinosaur Land, where they "
      "team up with Yoshi against Bowser and the Koopalings.")
NUR_EN = "Only an English text exists for this one."

tmp = tempfile.mkdtemp(prefix="dragend_synopsis_")
_alt = (A.DOCS_BASE, A.FREMD_ZUSATZ_WURZELN, S.FREMDQUELLEN_AUS_FLAG,
        T.CURRENT_LANG)
try:
    docs = os.path.join(tmp, "docs")
    for sys_ in ("SNES", "NES"):
        os.makedirs(os.path.join(docs, sys_, "Artwork"))
    art = os.path.join(docs, "SNES", "Artwork")
    with open(os.path.join(art, "synopsis_de.tsv"), "w",
              encoding="utf-8") as fh:
        fh.write("#key\tsynopsis\n")
        fh.write("Super Mario World (USA)\t%s\n" % DE)
        fh.write("Nur Englisch (USA)\t\n")          # leere Zelle = Luecke
    with open(os.path.join(art, "synopsis_en.tsv"), "w",
              encoding="utf-8") as fh:
        fh.write("#key\tsynopsis\n")
        fh.write("Super Mario World (USA)\t%s\n" % EN)
        fh.write("Nur Englisch (USA)\t%s\n" % NUR_EN)
    # Eine Sprache, die wir bewusst NICHT lesen.
    with open(os.path.join(art, "synopsis_fr.tsv"), "w",
              encoding="utf-8") as fh:
        fh.write("#key\tsynopsis\n")
        fh.write("Super Mario World (USA)\tUn texte francais.\n")
    # Zweites System, damit die Verdraengung etwas zu verdraengen hat.
    with open(os.path.join(docs, "NES", "Artwork", "synopsis_de.tsv"), "w",
              encoding="utf-8") as fh:
        fh.write("#key\tsynopsis\n")
        fh.write("Super Mario Bros. (World)\tEin NES-Text.\n")

    A.DOCS_BASE = docs
    A.FREMD_ZUSATZ_WURZELN = ()
    S.FREMDQUELLEN_AUS_FLAG = os.path.join(tmp, "fremdquellen_aus")
    A.docs_caches_leeren()
    H._zwischenspeicher_leeren()
    A.ART._defer_uncached = False

    print("Test 1: finden")
    check("exakter Name",
          syn("SNES", "Super Mario World (USA)", "de") == DE)
    check("anders benanntes ROM (unscharfer Abgleich)",
          syn("SNES", "Super Mario World (E) [!]", "de") == DE,
          "GoodTools-Schreibweise")
    check("was es nicht gibt, gibt es nicht",
          syn("SNES", "Gibt es gar nicht", "de") == "")
    check("ohne System oder Namen kein Absturz",
          syn(None, "x", "de") == ""
          and syn("SNES", "", "de") == "")

    print()
    print("Test 2: Sprache")
    check("Deutsch wird bevorzugt",
          syn("SNES", "Super Mario World (USA)", "de") == DE)
    check("Englisch bleibt Englisch",
          syn("SNES", "Super Mario World (USA)", "en") == EN)
    check("eine Luecke im Deutschen fuellt das Englische",
          syn("SNES", "Nur Englisch (USA)", "de") == NUR_EN)
    # Der umgekehrte Weg waere ein deutscher Absatz in einer
    # englischen Oberflaeche - genau das soll nicht passieren.
    with open(os.path.join(art, "synopsis_de.tsv"), "a",
              encoding="utf-8") as fh:
        fh.write("Nur Deutsch (USA)\tEin deutscher Text.\n")
    A.docs_caches_leeren()
    check("aber Englisch faellt NIE auf Deutsch zurueck",
          syn("SNES", "Nur Deutsch (USA)", "en") == "")
    # Das Frontend fragt nur "de" oder "en" - kaeme doch einmal etwas
    # anderes an, gilt Englisch, und die franzoesische Datei bleibt
    # ungelesen (sie steht nicht in DOCS_SPRACHEN).
    check("eine fremde Sprache landet bei Englisch",
          syn("SNES", "Super Mario World (USA)", "fr") == EN)
    check("die franzoesische Datei wird nie eingelesen",
          not any(spr == "fr" for _sys, spr in A._docs_syn_cache))

    print()
    print("Test 3: der Schalter 'fremde Quellen' gilt auch hier")
    open(S.FREMDQUELLEN_AUS_FLAG, "w").close()
    H._zwischenspeicher_leeren()
    # fe/art.py merkt sich den Schalter einmal je Sitzung (_fremd_an) -
    # das Menue raeumt ihn beim Umschalten mit weg (siehe den
    # "fremdquellen"-Zweig in frontend.py), also hier genauso.
    A.docs_caches_leeren()
    check("aus heisst aus",
          syn("SNES", "Super Mario World (USA)", "de") == "")
    os.remove(S.FREMDQUELLEN_AUS_FLAG)
    H._zwischenspeicher_leeren()
    A.docs_caches_leeren()
    check("und wieder an heisst wieder an",
          syn("SNES", "Super Mario World (USA)", "de") == DE)

    print()
    print("Test 4: die 1,3-MB-Datei blockiert den Zeichenweg nicht")
    # Build 141: das Einlesen kostete im Profil des Geraets ueber eine
    # Sekunde, MITTEN im Zeichenweg. Es laeuft jetzt im Hintergrund -
    # der erste Aufruf liefert planmaessig nichts und weckt den
    # Nachlader, der fertige Text kommt kurz darauf.
    A.docs_caches_leeren()
    A.ART._deferred_something = False
    erster = A.docs_synopsis("SNES", "Super Mario World (USA)", "de")
    check("der erste Aufruf liefert sofort und leer", erster == "")
    check("der Nachlader wird geweckt",
          syn("SNES", "Super Mario World (USA)", "de") == DE
          and A.ART._deferred_something is True)

    print()
    print("Test 4b: der Ausweich-Index entsteht erst bei Bedarf")
    # Der eigentliche Fund: vergleichsname() lief JE ZEILE beim
    # Einlesen - 1787 Aufrufe, gemessen 803 ms von 1089 ms. Gebraucht
    # wird er nur, wenn der exakte Name nicht trifft.
    A.docs_caches_leeren()
    syn("SNES", "Super Mario World (USA)", "de")      # exakter Treffer
    check("nach einem exakten Treffer gibt es keinen Index",
          ("SNES", "de") not in A._docs_syn_knapp)
    syn("SNES", "Super Mario World (E) [!]", "de")    # unscharf
    check("erst der unscharfe Treffer baut ihn",
          ("SNES", "de") in A._docs_syn_knapp)
    check("und er trifft auch", 
          syn("SNES", "Super Mario World (E) [!]", "de") == DE)

    print()
    print("Test 5: hoechstens zwei Systemdateien im Speicher")
    # Eine Datei ist 1,3 MB gross - wer durch zwanzig Systeme blaettert,
    # haette sonst 26 MB Text im Speicher, den niemand mehr anschaut.
    A.docs_caches_leeren()
    syn("SNES", "Super Mario World (USA)", "de")   # de
    syn("SNES", "Nur Englisch (USA)", "en")        # + en
    syn("NES", "Super Mario Bros. (World)", "de")  # + NES/de
    check("nicht mehr als %d Tabellen gehalten" % A.DOCS_SYNOPSIS_MAX,
          len(A._docs_syn_cache) <= A.DOCS_SYNOPSIS_MAX,
          "%d" % len(A._docs_syn_cache))
    check("und die zuletzt gebrauchte ist noch da",
          ("NES", "de") in A._docs_syn_cache)
    check("Buchfuehrung und Inhalt bleiben gleich lang",
          len(A._docs_syn_order) == len(A._docs_syn_cache),
          "%d / %d" % (len(A._docs_syn_order), len(A._docs_syn_cache)))

    print()
    print("Test 6: die Galerie zeichnet den Text, die Liste nicht")
    A.docs_caches_leeren()
    T.CURRENT_LANG = "de"
    H.set_screen(1920, 1080)
    f = H.make_frontend(page=1, titles=["Super Mario World (USA)",
                                        "Nur Deutsch (USA)",
                                        "Gibt es gar nicht"])
    A.ART._defer_uncached = False

    def _rechte_spalte(f):
        """Was rechts neben dem Cover steht, als Bytes."""
        fb = f.fb
        has_art = f.hat_artspalte(f._display_items(), f.cats[f.cat_i][2])
        L = f.layout_items(has_art)
        geo = f.galerie_geometrie(L)
        return bytes(fb.buf[geo["oben"] * fb.stride:
                            geo["leiste_y"] * fb.stride])

    syn("SNES", "Super Mario World (USA)", "de")   # Tabelle vorladen
    f.ansicht_setzen("galerie")
    f.item_i = 2                      # Spiel OHNE Beschreibung
    f._force_full_redraw = True
    f.draw()
    ohne = _rechte_spalte(f)
    f.item_i = 0                      # Spiel MIT Beschreibung
    f._force_full_redraw = True
    f.draw()
    mit = _rechte_spalte(f)
    check("mit Beschreibung sieht die Spalte anders aus als ohne",
          mit != ohne)

    # Gegenprobe: ohne die Datenbank muss dasselbe Spiel genauso
    # aussehen wie eines ohne Text - sonst hat der Test oben nur den
    # unterschiedlichen Titel gesehen.
    _basis = A.DOCS_BASE
    A.DOCS_BASE = os.path.join(tmp, "gibtsnicht")
    A.docs_caches_leeren()
    f.item_i = 0
    f._force_full_redraw = True
    f.draw()
    ohne_db = _rechte_spalte(f)
    A.DOCS_BASE = _basis
    A.docs_caches_leeren()
    check("ohne Datenbank bleibt die Spalte wie frueher",
          ohne_db != mit)

    # Die Liste darf NICHT betroffen sein: die Hoehe ihrer Boxart-
    # Spalte geht ueber cover_box_size() in den Schluessel des
    # Miniatur-Caches ein. Beim Nutzer haengen daran 28.517 Miniaturen.
    f.ansicht_setzen("liste")
    f.item_i = 0
    kasten_mit = f.cover_box_size(500, 900, "SNES",
                                  f._display_items()[0], 3)
    A.DOCS_BASE = os.path.join(tmp, "gibtsnicht")
    A.docs_caches_leeren()
    kasten_ohne = f.cover_box_size(500, 900, "SNES",
                                   f._display_items()[0], 3)
    A.DOCS_BASE = _basis
    A.docs_caches_leeren()
    check("die Miniatur-Kastengroesse aendert sich NICHT",
          kasten_mit == kasten_ohne,
          "%r vs %r" % (kasten_mit, kasten_ohne))

    print()
    print("Test 7: ein gekappter Text ist als gekappt zu erkennen")
    # _wrap() haengt seine Tilde nur an, wenn die letzte ZEILE zu lang
    # war - bricht es wegen max_lines mittendrin ab, endet der Text
    # stillschweigend auf einem beliebigen Wort. Bei einer Datenzeile
    # egal, bei einem Absatz nicht: man haelt ihn fuer vollstaendig.
    syn("SNES", "Super Mario World (USA)", "de")   # Tabelle wieder da
    A.ART._defer_uncached = False
    roh = f._wrap(DE, 40, max_lines=3)
    check("_wrap() selbst markiert das nicht", not roh[-1].endswith("~"),
          roh[-1])
    # Der Zeichenweg tut es. Geprueft wird er ueber die Pixel: mit
    # wenig Platz muss die Spalte anders aussehen als mit viel.
    # GEAENDERT (Build 227): seit der Textzeichner in C sitzt, gehen
    # mehrere Zeilen als EIN Bund durch fb.text_viele() und einzelne
    # weiterhin durch fb.text(). Mitgeschrieben werden muessen deshalb
    # beide Wege - ein Haken nur auf fb.text() hat hier nichts mehr
    # gesehen und den Test rot gemeldet, obwohl das Bild stimmte.
    gezeichnet = []
    _loesen = _text_mitschreiben(f, gezeichnet)
    try:
        f._beschreibung_zeichnen(100, 100, 100 + 3 * 11 * 2, 40 * 8 * 2,
                                 ("Super Mario World (USA)", "game", None),
                                 "SNES", 3)
    finally:
        _loesen()
    check("gezeichnet wurde ueberhaupt etwas", bool(gezeichnet),
          "%d Zeilen" % len(gezeichnet))
    check("und die letzte Zeile ist als gekappt markiert",
          bool(gezeichnet) and gezeichnet[-1].endswith("~"),
          gezeichnet[-1] if gezeichnet else "-")
    check("keine gezeichnete Zeile ist zu lang",
          all(len(z) <= 40 for z in gezeichnet),
          "max %d" % (max(len(z) for z in gezeichnet) if gezeichnet else 0))

    print()
    print("Test 8: beim Scrollen wird die Beschreibung NICHT gezeichnet")
    # Der eigentliche Fund aus dem Geraete-Profil (Build 141): das
    # Zeichnen kostete 159 ms von 259 ms eines Galerie-Schritts, weil
    # der Textcache hier prinzipiell nie greifen kann - jede Zeile ist
    # ein eigener Satz, also ist jeder Aufruf ein Fehltreffer zum
    # vollen Preis. Beim Scrollen faellt sie deshalb jetzt weg, genau
    # wie ein noch nicht gerechnetes Cover.
    syn("SNES", "Super Mario World (USA)", "de")
    gezeichnet = []
    _loesen = _text_mitschreiben(f, gezeichnet)
    args = (100, 100, 100 + 8 * 11 * 2, 40 * 8 * 2,
            ("Super Mario World (USA)", "game", None), "SNES", 3)
    try:
        A.ART._defer_uncached = True          # "gerade am Scrollen"
        A.ART._deferred_something = False
        f._beschreibung_zeichnen(*args)
        beim_scrollen = len(gezeichnet)
        geweckt = A.ART._deferred_something
        A.ART._defer_uncached = False         # Stillstand
        f._beschreibung_zeichnen(*args)
        im_stillstand = len(gezeichnet) - beim_scrollen
    finally:
        _loesen()
    check("waehrend des Scrollens keine einzige Zeile",
          beim_scrollen == 0, "%d" % beim_scrollen)
    check("aber der Nachlader wird geweckt", geweckt is True)
    check("im Stillstand wird gezeichnet", im_stillstand > 0,
          "%d Zeilen" % im_stillstand)

    print()
    print("Test 9: die Beschreibung verstopft den Textcache nicht")
    # 502 Fehltreffer standen im Profil des Nutzers. Jeder davon legt
    # einen Eintrag an, der nie wieder getroffen wird, und verdraengt
    # dafuer einen, der getroffen wuerde.
    fb = f.fb
    vorher = len(fb._textcache)
    fb.text(10, 10, "Ein einmaliger Satz, den es nie wieder gibt.", 2,
            cachen=False)
    check("mit cachen=False waechst der Cache nicht",
          len(fb._textcache) == vorher, "%d -> %d" % (vorher,
                                                      len(fb._textcache)))
    # GEAENDERT (Build 227): "ohne das Kennzeichen waechst er" stimmt
    # so nicht mehr, und zwar zum Besseren. Seit dem Textzeichner in C
    # legt der ERSTE Auftritt eines Textes keinen Eintrag mehr an - er
    # wird nur gemerkt; der Streifen entsteht beim ZWEITEN. Das ist
    # dieselbe Absicht wie bei cachen=False, nur ohne dass der Aufrufer
    # sie aussprechen muss: beim Scrollen kommt jeder Titel genau
    # einmal vor, Menuepunkte und Kopfzeilen bei jedem Bild wieder.
    einmalig = "Ein zweiter einmaliger Satz."
    fb.text(10, 40, einmalig, 2)
    check("ein Satz, den es nur einmal gibt, bleibt draussen",
          len(fb._textcache) == vorher,
          "%d -> %d" % (vorher, len(fb._textcache)))
    fb.text(10, 40, einmalig, 2)
    check("beim zweiten Mal wird er behalten",
          len(fb._textcache) == vorher + 1,
          "%d -> %d" % (vorher, len(fb._textcache)))
    # Und das BILD muss dasselbe sein - der Cache darf nur das
    # Gedaechtnis aendern, nicht das Ergebnis.
    fb.clear((0, 0, 0))
    fb.text(10, 10, "Pruefsatz", 2, cachen=False)
    a = bytes(fb.buf[10 * fb.stride:30 * fb.stride])
    fb.clear((0, 0, 0))
    fb.text(10, 10, "Pruefsatz", 2)
    b = bytes(fb.buf[10 * fb.stride:30 * fb.stride])
    check("gezeichnet wird bitgenau dasselbe", a == b)

finally:
    A.DOCS_BASE, A.FREMD_ZUSATZ_WURZELN = _alt[0], _alt[1]
    S.FREMDQUELLEN_AUS_FLAG = _alt[2]
    T.CURRENT_LANG = _alt[3]
    A.ART._defer_uncached = False
    A.docs_caches_leeren()
    H._zwischenspeicher_leeren()
    shutil.rmtree(tmp, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Tests bestanden.")
