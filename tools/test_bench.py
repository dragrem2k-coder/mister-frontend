#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Bench-Modus (Build 177).

WORUM ES GEHT

Jede Messung in diesem Projekt seit Build 73 war Handarbeit:
DRAGEND_PROFILE setzen, scrollen, "grep PERF", abtippen. Das ergibt
Zahlen fuer GENAU dieses Geraet an GENAU diesem Tag - zwischen zwei
Geraeten laesst sich damit nichts vergleichen.

"--bench" macht daraus einen festen Ablauf. Der entscheidende Teil
des Entwurfs ist, dass die Kernzahlen NICHT vom Bestand abhaengen:
das Testbild wird erzeugt, die Bildgroessen stehen fest, die Zahl der
Schritte steht fest.

DIE ZWEI FALLEN, DIE DIESER TEST BEWACHT

1. DER BENCH DARF NICHTS AUF DER KARTE ANFASSEN. Er rechnet
   Miniaturen aus und schreibt sie - wenn das im echten Cache landet,
   ist der erste Bench-Lauf eines Nutzers ein stiller Eingriff in
   seinen Bestand. Test 4 legt eine Attrappe ueber /media/fat und
   prueft, dass dort nichts entsteht.

2. EIN BENCH, DER BEIM ERSTEN UNERWARTETEN DING ABBRICHT, IST
   NUTZLOS. Er laeuft auf fremden Geraeten, mit fremden Bestaenden,
   ohne Artwork, ohne C-Modul. Test 5 nimmt ihm nacheinander Teile
   weg und prueft, dass trotzdem ein vollstaendiger Bericht
   herauskommt.

Ausfuehren:
    python3 tools/test_bench.py
"""
import io
import os
import sys
import tempfile
import time
import zlib

# VOR dem Pruefstand merken: tools/_harness.py friert time.monotonic()
# auf einen festen Wert ein, damit Puls und Laufschrift in den
# Zeichentests reproduzierbar sind. Fuer ein BENCH ist das toedlich -
# jede Messung waere 0.00 ms, und der Test wuerde nur pruefen, dass
# Nullen an der richtigen Stelle stehen. Waehrend der Bench-Laeufe
# unten wird deshalb kurz die echte Uhr eingesetzt.
_ECHTE_UHR = time.monotonic

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

# Wie tools/test_c_modul.py: ohne die x86-Fassung wuerde der Vergleich
# "C gegen Python" nichts pruefen.
if not os.environ.get("DRAGEND_LIB"):
    for _k in (os.path.join(_REPO, "frontend", "c", "libdragend_x86.so"),
               os.path.join(_REPO, "frontend", "libdragend_x86.so")):
        if os.path.exists(_k):
            os.environ["DRAGEND_LIB"] = _k
            break

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as A                                       # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.bench as B                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


# Klein rechnen - dieser Test prueft den ABLAUF, nicht die
# Geschwindigkeit. Mit den echten Massen (1200x1600, 60 Schritte,
# neun Wiederholungen) liefe er Minuten.
B.QUELL_B, B.QUELL_H = 60, 80
B.ZIEL_B, B.ZIEL_H = 29, 38
B.KLEIN_B, B.KLEIN_H = 9, 12
B.WDH_BILLIG, B.WDH_TEUER = 2, 1
B.SCHRITTE = 3

H.SCREEN[:] = [1920, 1080]

# Abschnitt M schreibt Tastendruecke in eine Roehre (os.pipe). Unter Windows
# liest select() die nicht, sie laeuft voll und der Test steht. Das faellt erst
# auf, seit das Systemmenue 20 Zeilen hat (Build 492): Es ist hier die groesste
# Kategorie, und darunter laesst der Bench den Abschnitt aus.
if os.name == "nt":
    B._PadAttrappe._roh = lambda self, *a: None


def lauf(fe=None):
    gefroren = fm.time.monotonic
    fm.time.monotonic = _ECHTE_UHR
    try:
        return B.lauf(fe or H.make_frontend(page=0), fm, A, S,
                      startdauer=1.234, log=None)
    finally:
        fm.time.monotonic = gefroren


# ---------------------------------------------------------------------------
print("Test 1: der Bericht entsteht und ist vollstaendig")
# ---------------------------------------------------------------------------
text = lauf()
for marke in ("Dragend Bench", "A  START", "B  ZEICHNEN", "C  BILDKETTE",
              "D  ECHTE DATEI", "Nichts auf der Karte wurde veraendert"):
    check("Abschnitt %-24s steht im Bericht" % ("'" + marke + "'"),
          marke in text)
check("kein Abschnitt ist abgebrochen",
      "ABGEBROCHEN" not in text,
      [z for z in text.splitlines() if "ABGEBROCHEN" in z][:2])
check("keine FEHLER-Zeile im Bericht",
      "FEHLER" not in text,
      [z for z in text.splitlines() if "FEHLER" in z][:2])
check("kein Abschnitt wurde wegen eines TypeError uebersprungen",
      "(TypeError)" not in text,
      [z for z in text.splitlines() if "(TypeError)" in z][:2])

# ---------------------------------------------------------------------------
print()
print("Test 1b: der Bench haengt seine Haken sauber wieder aus")
# ---------------------------------------------------------------------------
# DER FEHLER AUS BUILD 303/304, UND ER WAR TEUER. Abschnitt K hat
# einen Haken auf den Zeilenkopierer gesetzt und ihn FALSCH
# zurueckgestellt - danach war die Framebuffer-Instanz fuer den REST
# des Laufs kaputt: vier von sechs Ansichten in Abschnitt L fielen mit
# aus, und Teil 4 meldete "nicht abfragbar".
#
# Dass der Bench einen Abschnitt verliert, ist verkraftbar (so ist er
# gebaut). Dass er dabei das MESSOBJEKT beschaedigt, ist es nicht -
# und genau das sieht man am Bericht nicht, weil die folgenden
# Abschnitte nur "uebersprungen" melden.
#
# GEPRUEFT WIRD DESHALB AM OBJEKT, nicht am Text: nach dem Lauf muss
# jede eingehakte Stelle wieder die Originalfunktion sein, und eine
# Karte muss sich noch zeichnen lassen.
from fe.framebuffer import Framebuffer as _FBK                # noqa: E402
_ORIG = {}
for _n in ("_karte_vorlage", "_karte_teile", "_karte_aus_vorlage",
           "karte_mit_schatten", "blit", "_restore_row_bg"):
    _ORIG[_n] = getattr(_FBK, _n, None) or getattr(
        type(H.make_frontend(page=0)), _n, None)
_fe_nach = H.make_frontend(page=0)
_text2 = lauf(_fe_nach)
_haengen = []
for _n in ("_karte_vorlage", "_karte_teile", "_karte_aus_vorlage",
           "karte_mit_schatten"):
    _jetzt = getattr(_FBK, _n, None)
    if _ORIG.get(_n) is not None and _jetzt is not _ORIG[_n]:
        _haengen.append(_n)
check("keine Hilfsfunktion der Karte bleibt eingehakt", not _haengen,
      "%r" % (_haengen,) if _haengen else
      "geprueft am Objekt, nicht am Bericht")
check("der Zeilenkopierer liegt wieder bei der Klasse",
      "zeilen_kopierer" not in getattr(_fe_nach.fb, "__dict__", {}),
      "ein Eintrag im Instanz-Verzeichnis ueberdeckt die Klasse fuer "
      "immer - genau das war der zweite Teil des Fehlers aus Build 303")
# UND DIE GEGENPROBE AM VERHALTEN: eine Karte muss sich zeichnen
# lassen, und zwar durch die Vorlage (Build 299). Nur so faellt auch
# ein Haken auf, der zwar "gleich aussieht", aber nicht mehr tut.
_fe_nach.fb.clear((16, 18, 24))
_vor_eintrag = _fe_nach.fb._karte_vorlage(
    100, 100, 378, 492, 9, (32, 36, 46), (8, 9, 12), 12, (16, 18, 24))
check("und die Kartenvorlage arbeitet noch", _vor_eintrag is not None,
      "sonst waere sie still ausgefallen und die Karte nur langsamer")

# ---------------------------------------------------------------------------
print()
print("Test 1c: kein Haken ist toter Code")
# ---------------------------------------------------------------------------
# DER FEHLER AUS BUILD 305, und er war unsichtbar.
#
# Im Bericht vom 07.11. fehlte bei karte_mit_schatten die Zeile
# "AUFGETEILT (Build 305)". Im Code war alles da: die Hakenfunktionen
# _haken_vorlage und _haken_teile, die Konten, das Zurueckstellen, die
# Ausgabe. Nur EINGEHAENGT wurde nichts - mein Bauskript hatte ein
# str.replace() auf ein Muster angewendet, das es nach Build 304 nicht
# mehr gab, und str.replace() tut dann STILLSCHWEIGEND NICHTS.
#
# Die Messung sah damit aus wie "nichts zu berichten" statt wie "nicht
# gemessen" - und das ist der Unterschied, um den sich die letzten
# fuenf Builds gedreht haben.
#
# GEPRUEFT WIRD DIE EINE EIGENSCHAFT, die den Fehler ausmacht: eine
# Hakenfunktion, die nirgends ZUGEWIESEN wird, kann nicht wirken. Das
# ist am Syntaxbaum zu sehen und braucht kein laufendes Geraet.
import ast as _ast                                           # noqa: E402
_bq = io.open(os.path.join(_REPO, "frontend", "fe", "bench.py"),
              encoding="utf-8").read()
_bt = _ast.parse(_bq)
_definiert = set()
for _k in _ast.walk(_bt):
    if isinstance(_k, _ast.FunctionDef) and (
            _k.name.startswith("_haken") or _k.name.startswith("h_")):
        _definiert.add(_k.name)
_zugewiesen = set()
for _k in _ast.walk(_bt):
    if not isinstance(_k, (_ast.Assign, _ast.Call)):
        continue
    for _n in _ast.walk(_k):
        if isinstance(_n, _ast.Name):
            _zugewiesen.add(_n.id)
_tot = sorted(n for n in _definiert
              if n not in _zugewiesen
              or _bq.count(n) < 2)
check("jeder Haken wird auch eingehaengt", not _tot,
      "toter Haken: %r" % (_tot,) if _tot else
      "%d Haken geprueft: %s" % (len(_definiert),
                                 ", ".join(sorted(_definiert))))

# ---------------------------------------------------------------------------
print()
print("Test 2: die Kopfdaten sagen, WORAUF gemessen wurde")
# ---------------------------------------------------------------------------
# Ohne die ist eine Zahl wertlos - genau das war das Problem an den
# bisher von Hand abgetippten Messwerten.
for feld in ("Build", "System", "Python", "Anzeige", "C-Modul",
             "Verkleinern", "Bestand"):
    check("Kopfzeile %-12s vorhanden" % feld,
          any(z.startswith(feld) for z in text.splitlines()))
check("die Aufloesung steht wirklich drin", "1920x1080" in text)
check("und der Hinweis auf die Vergleichbarkeit",
      "VERGLEICHBAR" in text and "NICHT vergleichbar" in text)

# ---------------------------------------------------------------------------
print()
print("Test 3: die bestandsabhaengigen Zahlen sind JE SPIEL normiert")
# ---------------------------------------------------------------------------
# Das ist der Punkt, an dem 2000 und 97000 Spiele vergleichbar werden.
check("der Startwert wird je Spiel ausgewiesen",
      "je Spiel" in text or "kein Bestand erkannt" in text)
check("die Startdauer selbst steht da",
      "1234.00 ms" in text, [z for z in text.splitlines()
                             if "Start bis" in z][:1])

# ---------------------------------------------------------------------------
print()
print("Test 4: DER BENCH FASST DIE KARTE NICHT AN")
# ---------------------------------------------------------------------------
# Die Attrappe sandboxt /media/fat NICHT (siehe tools/_harness.py) -
# hier wird deshalb von Hand ein Ersatzordner untergeschoben und
# danach nachgesehen, ob etwas darin gelandet ist.
sandbox = tempfile.mkdtemp(prefix="bench_karte_")
alt_thumb = A.THUMB_CACHE_BASE
alt_art = A.ART_BASE
try:
    A.THUMB_CACHE_BASE = os.path.join(sandbox, "thumbs")
    A.ART_BASE = os.path.join(sandbox, "art")
    vorher = set()
    for wurzel, _d, dateien in os.walk(sandbox):
        for d in dateien:
            vorher.add(os.path.join(wurzel, d))
    lauf()
    nachher = set()
    for wurzel, _d, dateien in os.walk(sandbox):
        for d in dateien:
            nachher.add(os.path.join(wurzel, d))
    neu = nachher - vorher
    check("keine einzige Datei im Cache-Ordner entstanden",
          not neu, "%d neue: %s" % (len(neu), sorted(neu)[:3]))
finally:
    A.THUMB_CACHE_BASE = alt_thumb
    A.ART_BASE = alt_art

# Und der temporaere Ordner, in dem der Bench WIRKLICH schreibt, muss
# hinterher weg sein - sonst sammelt sich bei jedem Lauf Muell in /tmp.
vor_tmp = set(p for p in os.listdir(tempfile.gettempdir())
              if p.startswith("dragend_bench_"))
lauf()
nach_tmp = set(p for p in os.listdir(tempfile.gettempdir())
               if p.startswith("dragend_bench_"))
check("der temporaere Arbeitsordner wird wieder aufgeraeumt",
      nach_tmp <= vor_tmp, "uebrig: %s" % sorted(nach_tmp - vor_tmp)[:3])

# ---------------------------------------------------------------------------
print()
print("Test 5: er laeuft auch durch, wenn etwas FEHLT")
# ---------------------------------------------------------------------------
# Der Bench landet auf fremden Geraeten. Dort fehlt mal das C-Modul,
# mal das Artwork, mal sieht der Kategoriebaum anders aus als hier.
alt_lib = A._LIB
try:
    A._LIB = None
    t2 = lauf()
    check("ohne C-Modul laeuft er durch",
          "ABGEBROCHEN" not in t2 and "C  BILDKETTE" in t2)
    check("und sagt ehrlich, dass Python rechnet",
          "NICHT geladen" in t2)
finally:
    A._LIB = alt_lib

alt_pfad = A.art_path
try:
    A.art_path = lambda *a, **k: None
    t3 = lauf()
    check("ohne jedes Cover laeuft er durch",
          "ABGEBROCHEN" not in t3)
    check("und sagt, dass Abschnitt D uebersprungen wurde",
          "uebersprungen" in t3)
finally:
    A.art_path = alt_pfad


class KaputterBaum(object):
    """Ein Kategoriebaum, der auf jede Frage mit einer Ausnahme
    antwortet - das Schlimmste, was _zaehlen() passieren kann."""

    def __iter__(self):
        raise RuntimeError("kaputt")

    def values(self):
        raise RuntimeError("kaputt")


fe = H.make_frontend(page=0)
fe.cats = [("Kaputt", KaputterBaum(), "snes")]
t4 = lauf(fe)
check("ein unlesbarer Kategoriebaum bringt ihn nicht um",
      "ABGEBROCHEN" not in t4 and "Ende." in t4)

# ---------------------------------------------------------------------------
print()
print("Test 6: das erzeugte Testbild taugt als Messgrundlage")
# ---------------------------------------------------------------------------
# Wenn das Bild aus einer einzigen Farbe bestuende, waere die
# Cache-Messung eine Messung von "zlib komprimiert Nullen".
pix = B.testbild(64, 48)
check("es hat die richtige Groesse", len(pix) == 64 * 48 * 4,
      "%d" % len(pix))
check("es ist bei jedem Lauf dasselbe", pix == B.testbild(64, 48))
farben = set(bytes(pix[i:i + 4]) for i in range(0, len(pix), 4))
check("es hat viele verschiedene Farbwerte", len(farben) > 200,
      "%d" % len(farben))
# Das Packverhaeltnis MUSS an einem grossen Bild geprueft werden:
# bei 64x48 hat zlib gar kein Fenster, dort kommt immer ~98 % heraus,
# und die Pruefung wuerde nichts aussagen. Genau das war beim ersten
# Anlauf der Fall.
gross = B.testbild(600, 800)
gepackt = len(zlib.compress(gross, 1))
anteil = 100.0 * gepackt / len(gross)
check("es packt sich wie ein Cover, nicht wie eine Flaeche",
      25.0 <= anteil <= 80.0,
      "%.0f %% bei Packstufe 1 - das Geraet meldete an einem echten "
      "Cover 47 %%" % anteil)

# Und das erzeugte PNG muss ein PNG sein, das unser eigener Leseweg
# auch wirklich versteht - sonst misst Abschnitt C einen Fehlschlag.
png = B.testbild_png(pix, 64, 48)
check("das erzeugte PNG hat die richtige Signatur",
      png.startswith(b"\x89PNG\r\n\x1a\n"))
ordner = tempfile.mkdtemp(prefix="bench_png_")
try:
    p = os.path.join(ordner, "x.png")
    io.open(p, "wb").write(png)
    gelesen = A.original_lesen(p, 32, 24)
    check("und original_lesen() kann es lesen", gelesen is not None,
          "sonst misst Abschnitt C einen Fehlschlag statt eine Dauer")
    if gelesen:
        check("mit den richtigen Massen", gelesen[3] == (64, 48),
              str(gelesen[3]))
finally:
    import shutil
    shutil.rmtree(ordner, ignore_errors=True)

# Das eigene Format ebenso.
art1 = B.testbild_art1(pix, 64, 48, 1)
check("das erzeugte ART1 faengt mit der Kennung an",
      art1.startswith(b"ART1"))

# ---------------------------------------------------------------------------
print()
print("Test 7: der Median, nicht der Mittelwert")
# ---------------------------------------------------------------------------
# Auf einem Geraet, auf dem nebenher etwas laeuft, verschiebt EIN
# Ausreisser den Mittelwert und macht die Zahl unbrauchbar.
check("gerade Anzahl", abs(B._median([1, 2, 3, 4]) - 2.5) < 1e-9)
check("ungerade Anzahl", B._median([5, 1, 3]) == 3)
check("ein Ausreisser zieht ihn nicht mit",
      B._median([1, 1, 1, 1, 1000]) == 1)
check("leere Liste ergibt 0", B._median([]) == 0.0)

zaehler = [0]


def _zaehl():
    zaehler[0] += 1


ms, best = B.messen(_zaehl, 5)
check("messen() ruft genau so oft auf, wie verlangt", zaehler[0] == 5,
      "%d" % zaehler[0])
check("und liefert zwei Zahlen", ms >= 0 and best >= 0 and best <= ms)
import gc                                                # noqa: E402
check("die Muellabfuhr laeuft danach wieder", gc.isenabled(),
      "sonst waechst der Speicher bis zum Ende des Laufs")

# ---------------------------------------------------------------------------
print()
print("Test 8: der Schalter haengt am Einstieg")
# ---------------------------------------------------------------------------
quelle = io.open(os.path.join(_REPO, "frontend", "frontend.py"),
                 encoding="utf-8").read()
check('"--bench" wird in sys.argv gesucht', '"--bench" in sys.argv' in quelle)
check("das Bench-Modul wird dort geladen", "import fe.bench as BENCH" in quelle)
check("es bekommt das MODUL fe.art, nicht den ArtCache",
      'sys.modules["fe.art"]' in quelle,
      "ART ist eine Instanz - original_lesen() gaebe es dort nicht")
check("der Bericht wird zusaetzlich in eine Datei geschrieben",
      "BENCH_AUSGABE" in quelle)
check("und die liegt in /tmp, nicht auf der Karte",
      'BENCH_AUSGABE = "/tmp/' in quelle)
# Ohne das bliebe nach dem Bench ein schwarzer Schirm mit Cursor
# stehen, statt zurueck ins MiSTer-Menue zu gehen - genau der
# Fehler aus Build 163/165/166, nur an einer neuen Stelle.
# Das Fenster war 2500 Zeichen gross und hat in Build 272 nicht mehr
# gereicht, weil davor ein Begruendungsblock dazukam - dieselbe Sorte
# Fehler wie in Build 267 bei der Grafikmodus-Pruefung: ein Test, der
# an einer TEXTSTELLE haengt statt an einer Zusage, kippt beim
# Umformulieren. Jetzt gross genug fuer den ganzen Zweig.
_nach_bench = quelle.split('"--bench" in sys.argv')[1][:6000]
check("danach wird sauber beendet (Bildschirm zurueck an MiSTer)",
      "_fe._beenden()" in _nach_bench)
check("und der Prozess endet dort, statt in run() weiterzulaufen",
      "sys.exit(0)" in _nach_bench)

bq = io.open(os.path.join(_REPO, "frontend", "fe", "bench.py"),
             encoding="utf-8").read()
check("fe/bench.py importiert das Frontend NICHT",
      "import frontend" not in bq,
      "sonst gaebe es zwei Ladewege fuer dieselbe Datei")

# ---------------------------------------------------------------------------
print()
print("Test 9: die Fehler aus dem ERSTEN Lauf auf echter Hardware")
# ---------------------------------------------------------------------------
# Build 177 lief einmal auf dem DE10-Nano. Der Lauf hat vier Fehler
# im Messgeraet selbst aufgedeckt - dieser Block haelt jeden davon
# einzeln fest.

# (1) Die Packstufe MUSS dieselbe sein wie im echten Cache. Gemeldet
#     wurden 1176 ms fuer etwas, das in Wirklichkeit halb so lange
#     dauert - eine Zahl, die nach Produktionskosten aussah.
art_quelle = io.open(os.path.join(_REPO, "frontend", "fe", "art.py"),
                     encoding="utf-8").read()
check("art.py hat eine benannte Packstufe", hasattr(A, "THUMB_PACKSTUFE"))
check("und der echte Schreibweg benutzt sie",
      "zlib.compress(pix, THUMB_PACKSTUFE)" in art_quelle,
      "sonst kann sie wieder auseinanderlaufen")
check("keine feste Stufe mehr im Bench",
      "zlib.compress(pix, 6)" not in bq and "zlib.compress(pix, 1)" not in bq)
gross_art = B.testbild_art1(B.testbild(64, 48), 64, 48, A.THUMB_PACKSTUFE)
check("und testbild_art1 nimmt die Stufe entgegen",
      gross_art.startswith(b"ART1"))

# (2) Die Cover-Suche muss den ECHTEN Baum verstehen. Bei 30064
#     Spielen meldete der Bench "kein Cover gefunden".
baum = {"folders": {"Unter": {"folders": {},
                              "items": [("Tief", "rom", ("a", "b", "c", "d",
                                                         ()))]}},
        "items": [("Oben", "rom", ("a", "b", "c", "d", ())),
                  ("Ordner", "folder", ("a", "b", "c", "d", ()))]}
namen = [e[0] for e in B._eintraege(baum)]
check("Eintraege werden auch aus Unterordnern geholt",
      "Oben" in namen and "Tief" in namen, str(namen))
check("und Ordner zaehlen nicht als Spiel", "Ordner" not in namen)
check("_zaehlen kommt auf dieselbe Zahl", B._zaehlen(baum) == 2,
      "%d" % B._zaehlen(baum))
check("ein Nicht-Dict bringt beide nicht um",
      B._zaehlen(["kaputt"]) == 0 and list(B._eintraege("kaputt")) == [])

# (3) Das Testbild darf nicht die halbe Laufzeit kosten. 1200x1600
#     brauchte 25,5 Sekunden auf dem Geraet.
# _ECHTE_UHR, nicht time.monotonic(): der Pruefstand hat die
# eingefroren, sonst kaeme hier immer 0 ms heraus - und die
# Pruefung waere genau die Sorte Gruen, die nichts bedeutet.
_t = _ECHTE_UHR()
B.testbild(1200, 1600)
_dauer = (_ECHTE_UHR() - _t) * 1000.0
# Der Entwicklungsrechner ist rund 30x schneller als der DE10-Nano
# (nachgemessen, siehe Projektnotizen). 300 ms hier heissen also rund
# 9 s dort - immer noch viel, aber nie wieder 25 s.
check("1200x1600 entsteht in unter 300 ms", _dauer < 300.0,
      "%.0f ms (auf dem Geraet rund %.0fx so viel)" % (_dauer, 30))

# (4) Kalt und warm muessen GETRENNT im Bericht stehen.
check("der Bericht weist kalt getrennt aus", "je Schritt kalt" in text)
check("und warm getrennt", "je Schritt warm" in text)
check("und sagt, was der Unterschied bedeutet",
      "Miniatur muss erst gerechnet werden" in text)
check("und nennt die Einschraenkung ehrlich",
      "Obergrenze" in text,
      "beim echten Scrollen wird die Boxart-Spalte ausgelassen")

# (5) Der fuenfte Fehler, den erst das Nachlesen im Code zutage
#     brachte: Zeichnen RECHNET Cover, und ein gerechnetes Cover wird
#     weggeschrieben. Abschnitt B hat also sehr wohl auf die Karte
#     geschrieben, waehrend im Bericht stand, er tue das nicht.
check("es gibt eigene Messbedingungen fuer Abschnitt B",
      "class _Messbedingungen" in bq)
check("und Abschnitt B laeuft darin",
      "with _Messbedingungen(" in bq)

# ---------------------------------------------------------------------------
print()
print("Test 10: die Fehler aus dem ZWEITEN Lauf auf echter Hardware")
# ---------------------------------------------------------------------------
# Rueckmeldung des Nutzers: "der bench landet immer im supergameboy,
# dann passiert nichts mehr, es werden keine covers gescrollt nichts.
# der erste bench landete im playstation, dort scrollte er dann
# weiter."
#
# Genau so war es: der Zeiger blieb dort stehen, wo die Schleife ueber
# die Hauptseite ihn liegen gelassen hatte. In einer Kategorie mit
# einem einzigen Eintrag steht item_i durch die Modulo-Rechnung fest
# auf 0 - das Bild aendert sich nie, gemessen wird ein Standbild.
# Daher auch die 52.98 / 52.97 / 52.99 aus jenem Lauf: drei voellig
# verschiedene Zeichenwege, identisch auf die Hundertstel.

class FakeFE(object):
    def __init__(self, cats):
        self.cats = cats


def knoten(n, mit_ordner=0):
    return {"folders": {"U%d" % i: {"folders": {}, "items": []}
                        for i in range(mit_ordner)},
            "items": [("S%d" % i, "rom", ("a", "b", "c", "d", ()))
                      for i in range(n)]}


f_ = FakeFE([("Super Game Boy", knoten(1), "sgb"),
             ("PlayStation", knoten(800), "psx"),
             ("Kaputt", "keine Ahnung", "x")])
i_, n_, na_ = B._groesste_kategorie(f_)
check("die groesste Kategorie wird BEWUSST gewaehlt",
      (i_, n_, na_) == (1, 800, "PlayStation"), "%s" % ((i_, n_, na_),))
check("ein unbrauchbarer Knoten dazwischen stoert nicht", i_ == 1)
check("ohne jede Kategorie kommt (None, 0, '') zurueck",
      B._groesste_kategorie(FakeFE([])) == (None, 0, ""))
check("und eine Kategorie ohne Eintraege wird nicht gewaehlt",
      B._groesste_kategorie(FakeFE([("Leer", knoten(0), "x")]))[0] is None)
# Eine Kategorie, deren Spiele alle in UNTERordnern liegen, zeigt an
# der Wurzel nur Ordner - sie waere zum Messen genauso ungeeignet wie
# eine leere, obwohl _zaehlen() sie gross findet.
tief = {"folders": {"A": knoten(500)}, "items": []}
check("Spiele in Unterordnern zaehlen fuer die WAHL nicht mit",
      B._groesste_kategorie(FakeFE([("Tief", tief, "x")]))[0] is None,
      "gemessen wird die Liste auf dem Schirm, nicht der Baum")
check("_zaehlen findet sie trotzdem", B._zaehlen(tief) == 500)

check("der Bericht nennt die gemessene Kategorie",
      "gemessen in:" in text, [z for z in text.splitlines()
                               if "gemessen in" in z][:1])
check("und warnt bei einer zu kurzen Liste",
      "ACHTUNG" in bq and "sagen bei so kurzer Liste" in bq)

# Das Vsync-Warten darf nicht mehr in den Schrittwerten stecken.
check("die Messbedingungen schalten das Vsync-Warten ab",
      "_vsync_ueberspringen" in bq)
check("und der Flip wird getrennt mit und ohne ausgewiesen",
      "ohne Vsync" in text and "mit Vsync" in text)
# GEAENDERT (Build 249): die Zeile sagt jetzt, dass es der
# SCHLECHTESTE Fall ist, und verweist auf H.3. Vorher stand dort "das
# Warten kostet X ms" und widersprach damit H.3 - beide Zahlen waren
# richtig gemessen, nur war die eine der beste und die andere der
# schlechteste Fall derselben Sache.
check("die Angabe nennt den schlechtesten Fall und verweist auf H.3",
      "Warten im schlechtesten Fall" in text and "siehe H.3" in text,
      "eine einzelne Vsync-Zahl sagt nur, wieviel Arbeit davor lag")

# Und das Auslagern an den ARBEITSPROZESS muss aus sein, sonst
# schreibt der weiter auf die Karte (eigener Prozess, sieht die
# Umleitung nicht) und der Elternprozess findet nie etwas.
check("das Auslagern an den Arbeitsprozess wird abgeschaltet",
      "ART.auslagern = None" in bq)
check("und der Vorauslader beendet",
      "PREWARMER.beenden()" in bq)

class FakeFM(object):
    class PREWARMER(object):
        @staticmethod
        def beenden():
            pass


# ERST das Frontend bauen, DANN den Ausgangszustand merken: eine neue
# Frontend-Instanz haengt ihren eigenen Vorauslader in ART.auslagern.
# Andersherum verglichen der Test gegen einen Wert, den es zu dem
# Zeitpunkt gar nicht mehr gab - und meldete Rot, obwohl das
# Wiederherstellen stimmte.
fe_ = H.make_frontend(page=0)
alt_dir = A.THUMB_CACHE_DIR
alt_ausl = A.ART.auslagern
with B._Messbedingungen(A, FakeFM, fe_, True) as u:
    check("waehrenddessen zeigt der Cache woanders hin",
          A.THUMB_CACHE_DIR != alt_dir, A.THUMB_CACHE_DIR)
    check("und zwar in einen temporaeren Ordner",
          A.THUMB_CACHE_DIR.startswith(tempfile.gettempdir()))
    check("das Auslagern ist wirklich aus", A.ART.auslagern is None)
    check("und das Vsync-Warten wird uebersprungen",
          fe_._vsync_ueberspringen(None) is True)
    _tmp_ordner = u.ordner
check("danach steht der Cache wieder auf dem Original",
      A.THUMB_CACHE_DIR == alt_dir, A.THUMB_CACHE_DIR)
check("das Auslagern ist wiederhergestellt",
      A.ART.auslagern is alt_ausl)
check("und der temporaere Ordner ist weg",
      not os.path.exists(_tmp_ordner or "/nichts"))

# ---------------------------------------------------------------------------
print()
print("Block 11: der dritte Zustand - Miniatur auf der Karte, nicht im RAM")
# ---------------------------------------------------------------------------
# Zwischen "muss gerechnet werden" und "liegt im RAM" liegt der Fall,
# der beim Scrollen durch eine grosse Sammlung der haeufigste ist.
# Ohne ihn misst der Bench zwei Zustaende, die im Alltag beide selten
# sind.
import fe.art as _A                                      # noqa: E402

check("ArtCache kann seinen RAM leeren", hasattr(_A.ART, "ram_leeren"))
_A.ART._scaled_cache_put(("x",), (1, 1, b"\x00\x00\x00\xff"))
_A.ART.cache["/irgendwas"] = (1, 1, b"\x00\x00\x00\xff")
_A.ART.ram_leeren()
check("danach ist der Kasten-Cache leer", not _A.ART.scaled)
check("und der Original-Cache auch", not _A.ART.cache,
      "bleibt einer stehen, ist der naechste Durchgang halb warm")
check("die Buchhaltung wird mitgeleert",
      _A.ART.scaled_bytes == 0 and _A.ART._original_bytes == 0
      and not _A.ART.order and not _A.ART.scaled_order)

import fe.bench as _BE  # noqa: E402

_q = io.open(os.path.join(_REPO, "frontend", "fe", "bench.py"),
             encoding="utf-8").read()
check("der Bench misst den Zustand auch", "je Schritt Karte" in _q)
check("und leert dafuer den RAM", "ram_leeren()" in _q)
check("die Kopfzeile erklaert alle drei Zustaende",
      "Karte = Miniatur liegt auf der Karte" in _q)
check("ohne A bleibt der Bench lauffaehig", "if A is not None:" in _q,
      "der Abschnitt wird auch aus Tests ohne Modul gerufen")

# ---------------------------------------------------------------------------
print()
print("Test 12: Abschnitt E faellt KEIN Urteil aus fehlenden Daten")
# ---------------------------------------------------------------------------
# Das ist der Fehler, den dieser Abschnitt beim Bauen selbst hatte. Der
# Pruefstand friert time.monotonic ein (siehe _harness.py), also kamen
# fuer alle drei Zutaten Nullen heraus - und der Abschnitt meldete
# seelenruhig "es lohnt NICHT". Ein Messwerkzeug, das aus fehlenden
# Daten ein Ergebnis macht, ist schlimmer als keines: es klingt wie ein
# Befund und beendet die Suche.
_zeilen = []


class _B(object):
    def __call__(self, t):
        _zeilen.append(t)

    def posten(self, name, ms, best):
        _zeilen.append("%s %s %s" % (name, ms, best))


_fe_e = H.make_frontend(page=0)
_BE._abschnitt_e(_B(), _fe_e)
_txt = "\n".join(_zeilen)
check("bei stehender Uhr sagt er NICHT MESSBAR",
      "NICHT MESSBAR" in _txt,
      "sonst faellt er ein Urteil ueber nichts")
check("und kein Urteil in eine Richtung",
      "es LOHNT hier" not in _txt and "lohnt NICHT" not in _txt, _txt[-200:])
check("die alten Messwerte stehen als Warnung im Abschnitt",
      "2.04 ms voll -> 2.84 ms geblittet" in _q,
      "damit niemand die Idee ein drittes Mal baut")
check("und dass sie vom Entwicklungsrechner stammen",
      "Entwicklungsrechner" in _q,
      "das ist der Grund, warum die Frage neu gestellt wird")
check("er misst die Zutaten, nicht das Feature",
      "Listenblock um eine Zeile verschieben" in _q
      and "eine Kategoriezeile zeichnen" in _q)
check("und er zeichnet nur in den Puffer",
      "flip=False" in _q and "mark_full_redraw()" in _q,
      "auf dem Schirm darf nichts Halbes landen")

# ---------------------------------------------------------------------------
print()
print("Test 13: der Band-Flip wird gegen den Vollflip gestellt")
# ---------------------------------------------------------------------------
# Anlass: im Profillauf des Nutzers kostete ein Rasterschritt 68 ms,
# davon 45 im Flippen - zwei Baender mit zusammen 2,8 MB und 28 ms
# reiner Kopierzeit, wo die Rate des Vollflips 4,5 ms erwarten liesse.
# Eine Erklaerung (die Zwischenkopie in flip_rows) ist auf dem
# Entwicklungsrechner bereits widerlegt; dort ist mm aber ein bytearray
# und kein mmap. Also misst es das Geraet.
check("der Bench misst auch ein Band, nicht nur das Vollbild",
      "Band-Flip ohne Vsync" in _q)
check("und stellt beide JE MEGABYTE gegenueber",
      "JE MEGABYTE" in _q,
      "nur so sind zwei verschieden grosse Kopien vergleichbar")
check("er faellt kein Urteil ohne Zahlen",
      "if ohne > 0 and mb_band > 0" in _q)
check("der alte Weg wird zum Vergleich mitgemessen",
      "auf dem alten Weg" in _q and "MEMORYVIEW" in _q,
      "der Gewinn soll belegt sein, nicht gerechnet")
check("und warum das Geraet antworten muss, nicht der PC",
      "bytearray und kein mmap" in _q)

# ---------------------------------------------------------------------------
print()
print("Test 14: Abschnitt H - die Uebertragungs-Matrix (Build 214)")
# ---------------------------------------------------------------------------
# Er soll die Frage beantworten, ab welcher LUECKE zwei Baender besser
# zu einer Kopie zusammengefasst werden. Drei Dinge muss er dabei
# aushalten, und alle drei sind hier festgehalten.

check("der Abschnitt steht im Bericht", " H  Uebertragungs-Matrix" in text)
check("und ist nicht abgebrochen", "ABSCHNITT H ABGEBROCHEN" not in text,
      [z for z in text.splitlines() if "ABSCHNITT H" in z][:1])
check("die Bench-Nummer wurde mit angehoben", B.BENCH_VERSION >= 2,
      "sonst sehen zwei unvergleichbare Berichte gleich aus")

# (1) DAS BILD DARF NICHT KAPUTTGEHEN. Der Abschnitt schreibt in den
#     Bildspeicher - wenn er dabei ein Testmuster hineinschreibt, sieht
#     der Nutzer waehrend des Benchs Streifen, und im schlimmsten Fall
#     bleiben sie stehen.
check("er schreibt NUR den eigenen Puffer in den Bildspeicher",
      "mvm[0:_n] = mvb[0:_n]" in bq and "mvm[_o:_o + _l] = mvb[_o:_o + _l]"
      in bq)
check("und liest NICHT aus dem Bildspeicher",
      "= mvm[" not in bq.split(" H  Uebertragungs-Matrix")[-1],
      "das kostet laut Abschnitt F ein Vielfaches - Thema von F, nicht H")
check("am Ende steht ein voller flip(), damit der Waechter stimmt",
      "Sollwert des Bildwaechters wieder herstellen" in bq)

_fe_h = H.make_frontend(page=0)
# Ein erkennbares Muster in den PUFFER (nicht in den Bildspeicher):
# danach muss der Bildspeicher genau dieses Muster zeigen. Waere der
# Abschnitt mit einem eigenen Testmuster unterwegs, stimmte der
# Vergleich unten nicht mehr. 997 ist eine Primzahl, damit das Muster
# nicht zufaellig auf Zeilen- oder Punktgrenzen einrastet.
for _i in range(0, len(_fe_h.fb.buf), 997):
    _fe_h.fb.buf[_i] = (_i // 997) % 256
_zeilen_h = []


class _BH(object):
    def __call__(self, t=""):
        _zeilen_h.append(t)

    def posten(self, name, ms, best=None, zusatz=""):
        _zeilen_h.append("%s %s" % (name, ms))


_gefroren = fm.time.monotonic
fm.time.monotonic = _ECHTE_UHR
try:
    B._abschnitt_h(_BH(), _fe_h)
finally:
    fm.time.monotonic = _gefroren
_txt_h = "\n".join(_zeilen_h)
check("nach dem Abschnitt zeigt der Schirm genau den Puffer",
      bytes(_fe_h.fb.mm) == bytes(_fe_h.fb.buf),
      "sonst stehen Reste der Messung auf dem Bild")

# (2) KEIN URTEIL AUS RAUSCHEN. Auf diesem Rechner ist mm ein bytearray
#     im RAM; der Aufschlag je Aufruf faellt dort mal positiv, mal
#     negativ aus. Genau darum darf aus solchen Zahlen KEINE Schwelle
#     herauskommen - derselbe Anspruch wie in Abschnitt E (Test 12).
#
#     GEPRUEFT UND EINMAL FALSCH GEBAUT (Build 215): hier stand zuerst
#     "auf dem Entwicklungsrechner sagt er NICHT MESSBAR". Das ist eine
#     Behauptung ueber MESSRAUSCHEN - und prompt lief der Test einmal
#     rot, weil acht Stuecke zufaellig 12 % teurer ausfielen als eines
#     und der Abschnitt voellig zu Recht eine Schwelle ausgab. Ein Test,
#     der von der Tageslaune der Uhr abhaengt, ist schlimmer als keiner:
#     er verlernt einem das Hinsehen. Jetzt werden BEIDE Zweige mit
#     FESTEN Zahlen durchgespielt - messen() wird dafuer ersetzt.
_echte_messen = _BE.messen
try:
    def _messen_fest(fn, wdh=None, _folge=[]):
        """Feste Werte statt einer Messung - in der Reihenfolge, in der
        Abschnitt H sie abholt."""
        fn()                                   # einmal wirklich laufen
        return (_folge.pop(0) if _folge else (1.0, 1.0))

    # Fall A: der Aufschlag liegt im Rauschen (8 Stuecke nicht teurer).
    _BE.messen = lambda fn, wdh=None: (fn(), (1.0, 1.0))[1]
    _zeilen_h[:] = []
    B._abschnitt_h(_BH(), H.make_frontend(page=0))
    _txt_a = "\n".join(_zeilen_h)
    check("bei gleichen Zeiten sagt er NICHT MESSBAR",
          "NICHT MESSBAR" in _txt_a,
          "sonst steht da eine Zahl, die nach Befund aussieht")
    check("und nennt beide Messwerte, aus denen das folgt",
          "1 Stueck" in _txt_a and "8 Stuecke" in _txt_a)

    # Fall B: 8 Stuecke deutlich teurer - jetzt MUSS eine Schwelle
    # herauskommen, sonst verweigert der Abschnitt jede Auskunft.
    _zaehler = [0]

    def _messen_steigend(fn, wdh=None):
        fn()
        _zaehler[0] += 1
        # Die Stueck-Messungen sind die Aufrufe 9 bis 15 (nach acht
        # Groessenstufen); grob steigend genuegt fuer die Schranke.
        return (1.0 + 0.5 * max(0, _zaehler[0] - 9), 1.0)

    _BE.messen = _messen_steigend
    _zeilen_h[:] = []
    B._abschnitt_h(_BH(), H.make_frontend(page=0))
    _txt_b = "\n".join(_zeilen_h)
    check("bei deutlichem Aufschlag nennt er eine Schwelle",
          "Schwelle MIT Warten" in _txt_b and "NICHT MESSBAR" not in _txt_b,
          _txt_b[-160:])
    check("und zwar zwei - mit und ohne Warten",
          "Schwelle OHNE Warten" in _txt_b)
finally:
    _BE.messen = _echte_messen
check("die Schranke steht im Code, nicht im Zufall",
      "ms_acht >= ms_eins * 1.10" in bq)
check("und der Grund dafuer ist dort aufgeschrieben",
      "4 Stuecke schneller als 1" in bq)

# (3) ER MUSS DIE DREI BESTANDTEILE EINZELN NENNEN. Eine Schwelle ohne
#     ihre Zutaten kann niemand nachrechnen - und das ist der Punkt, an
#     dem Build 209 schiefgegangen ist.
for marke in ("je Groesse", "je Aufruf", "Luecken-Schwelle",
              "eine Bildzeile"):
    check("er weist '%s' einzeln aus" % marke, marke in _txt_h)
check("er misst RAM und Bildspeicher nebeneinander",
      "RAM ms" in _txt_h and "Bild ms" in _txt_h,
      "der Unterschied IST die Aussage, nicht eine der zwei Zahlen")
check("und rechnet je MB, damit Groessen vergleichbar sind",
      "je MB" in _txt_h)
check("die Wartezeit wird getrennt gemessen",
      "Vsync" in _txt_h or "Bildwechsel" in _txt_h)
check("und der Vsync-Zaehler aus Build 214 danach zurueckgesetzt",
      _fe_h.fb.vsync_ms_und_zuruecksetzen() == 0.0,
      "sonst steht die Bench-Wartezeit in der naechsten RUCKLER-Zeile")
check("zum Schluss laeuft derselbe Umfang ueber flip_rows()",
      "flip_rows()" in _txt_h,
      "damit die rohen Zahlen nicht in einer eigenen Welt leben")

# (4) Und er darf nicht umfallen, wenn der Bildspeicher fehlt - der
#     Bench laeuft auf fremden Geraeten.
class _OhneFB(object):
    fb = None


_zeilen_h[:] = []
B._abschnitt_h(_BH(), _OhneFB())
check("ohne Bildspeicher ueberspringt er sich selbst",
      "uebersprungen" in "\n".join(_zeilen_h), "\n".join(_zeilen_h)[-80:])

# ---------------------------------------------------------------------------
print()
print("Test 15: Abschnitt I - kurze Zeilen gegen lange (Build 215)")
# ---------------------------------------------------------------------------
# Er entscheidet die einzige offene Frage aus Build 215: ein Rechteck-
# Flip kopiert ein Fuenftel der Bytes, aber in Zeilen von 1080 statt
# 7680 Byte - und laut Abschnitt H sind kleine Kopien je Byte auf dem
# DE10-Nano bis zum 37-fachen teurer. Dass der Aufschlag je Stueck in C
# verschwindet, ist eine Behauptung, bis dieses Geraet sie bestaetigt.
check("der Abschnitt steht im Bericht",
      " I  Kurze Zeilen gegen lange" in text)
check("und ist nicht abgebrochen", "ABSCHNITT I ABGEBROCHEN" not in text,
      [z for z in text.splitlines() if "ABSCHNITT I" in z][:1])
check("die Bench-Nummer ist wieder mitgewachsen", B.BENCH_VERSION >= 3,
      "sonst sehen zwei unvergleichbare Berichte gleich aus")

_zeilen_i = []
_fe_i = H.make_frontend(page=0)
for _i in range(0, len(_fe_i.fb.buf), 997):
    _fe_i.fb.buf[_i] = (_i // 997) % 256


class _BI(object):
    def __call__(self, t=""):
        _zeilen_i.append(t)

    def posten(self, name, ms, best=None, zusatz=""):
        _zeilen_i.append("%s %s" % (name, ms))


_gefroren = fm.time.monotonic
fm.time.monotonic = _ECHTE_UHR
try:
    _BE._abschnitt_i(_BI(), _fe_i, A)
finally:
    fm.time.monotonic = _gefroren
_txt_i = "\n".join(_zeilen_i)

check("nach dem Abschnitt zeigt der Schirm genau den Puffer",
      bytes(_fe_i.fb.mm) == bytes(_fe_i.fb.buf),
      "sonst stehen Reste der Messung auf dem Bild")
check("er vergleicht DENSELBEN Umfang anders geschnitten",
      "langen Zeilen" in _txt_i and "kurzen Zeilen" in _txt_i)
check("und nennt das Verhaeltnis, nicht nur zwei Zahlen",
      "kurz/lang" in _txt_i,
      "das Verhaeltnis IST die Antwort")
check("alle drei Wege stehen nebeneinander",
      "Python naiv" in _txt_i and "Python memoryview" in _txt_i
      and "C rechtecke_kopieren" in _txt_i,
      "ohne den naiven Weg fehlt der Bezug zu Build 206")
check("er misst auch die ECHTEN Formen eines Schritts",
      "Band (Build 133)" in _txt_i and "Rechtecke, C" in _txt_i,
      "sonst steht da ein Verhaeltnis ohne Millisekunden")
check("und rechnet je MB", "ms je MB" in _txt_i)
check("es kommt ein klares Urteil heraus",
      "ERGEBNIS" in _txt_i and ("lohnt" in _txt_i or "AUSSAGE" in _txt_i),
      _txt_i[-200:])

# OHNE libdragend darf er KEIN Urteil faellen - dann laeuft der
# Rechteck-Flip in Python, und dort entscheidet der Aufschlag je Stueck.
_alt_lib = A._LIB
try:
    A._LIB = None
    _zeilen_i[:] = []
    _fe_i2 = H.make_frontend(page=0)
    fm.time.monotonic = _ECHTE_UHR
    try:
        _BE._abschnitt_i(_BI(), _fe_i2, A)
    finally:
        fm.time.monotonic = _gefroren
    _txt_ohne = "\n".join(_zeilen_i)
    check("ohne C sagt er KEINE AUSSAGE", "KEINE AUSSAGE" in _txt_ohne,
          "sonst urteilt er ueber einen Weg, der so nicht laeuft")
    check("und nennt den Grund", "libdragend" in _txt_ohne)
finally:
    A._LIB = _alt_lib

# Und er muss - wie H - ohne Bildspeicher einfach durchlaufen.
_zeilen_i[:] = []
_BE._abschnitt_i(_BI(), _OhneFB(), A)
check("ohne Bildspeicher ueberspringt er sich selbst",
      "uebersprungen" in "\n".join(_zeilen_i))

# Die Schalterdatei, die aus dem Urteil folgen kann, muss es geben.
check("der Weg zurueck ist ein touch, kein Update",
      "rechteck_flip_aus" in _q,
      "der Abschnitt nennt sie im Urteil - dann muss sie auch wirken")
import fe.settings as _S15                               # noqa: E402

check("und die Einstellung kennt sie",
      hasattr(_S15, "RECHTECK_FLIP_AUS_FLAG")
      and hasattr(_S15, "rechteck_flip_enabled"))

# ---------------------------------------------------------------------------
print()
print("Test 16: Abschnitt J - woraus besteht ein Schritt (Build 216)")
# ---------------------------------------------------------------------------
# Die Luecke, die er schliesst: Abschnitt B sagt seit Build 177, was ein
# Schritt KOSTET (auf dem DE10-Nano 67 ms im Raster, 164 in der
# Galerie), nicht woraus er besteht. Seit Build 215 ist die Kopie in den
# Bildspeicher als Erklaerung erledigt (18,55 -> 3,46 ms), es bleiben
# rund 150 ms ohne Namen - und die haben mich zweimal zu einer falschen
# Vermutung verleitet.
check("der Abschnitt steht im Bericht",
      " J  Woraus besteht ein Scrollschritt" in text)
check("und ist nicht abgebrochen", "ABSCHNITT J ABGEBROCHEN" not in text,
      [z for z in text.splitlines() if "ABSCHNITT J" in z][:1])
check("die Bench-Nummer ist mitgewachsen", B.BENCH_VERSION >= 4)
# GEAENDERT (Build 217): die Aufteilung ist feiner geworden, und damit
# auch diese Pruefungen. In Build 216 stand im Bericht ein "Rest" von 27
# bis 63 ms - der groesste Posten ueberall und ohne Namen. Jetzt werden
# Text, Karten/Rahmen, Beschreibung und Hausarbeit einzeln ausgewiesen.
# Geprueft werden die POSTENNAMEN, nicht die Spaltenbreiten - sonst
# faellt der Test bei jeder Formatierung um.
for _posten in ("restore", "blit", "flip", "text", "karten", "beschr",
                "haus", "cover", "REST"):
    check("Abschnitt J weist '%s' aus" % _posten, _posten in text)
check("und nennt Aufrufe UND Zeilen",
      "Aufrufe: restore" in text and "z  blit" in text,
      "Zeilen sind geraeteunabhaengig, Millisekunden nicht")
check("der Rest wird als Anteil beziffert",
      "% des Schritts" in text,
      "eine absolute Zahl allein sagt nicht, ob noch etwas fehlt")
check("er sagt, wie die Tabelle zu lesen ist",
      "der groesste Posten sagt, wo die naechste Arbeit" in _q)
check("und was ein grosser Rest bedeutet",
      "fehlt weiterhin ein Posten" in _q)
# Die Textzeit INNERHALB der Beschreibung darf nicht zweimal zaehlen -
# sonst waere der Rest zu klein und die Aufteilung eine Luege.
check("die Textzeit der Beschreibung wird nicht doppelt gezaehlt",
      "text_in_beschr_ms" in _q and "- konto[\"text_in_beschr_ms\"]" in _q)
# Er misst mit Haken an den Verdaechtigen - der Betrieb darf davon
# nichts merken. Also muessen die Haken danach wieder weg sein.
check("die Haken werden in einem finally zurueckgehaengt",
      _q.count("K._restore_row_bg = echt_restore") == 1
      and _q.count("K.blit = echt_blit") == 1)
_fe_j = H.make_frontend(page=1)
_vor_r = type(_fe_j)._restore_row_bg
_vor_b = type(_fe_j).blit
_zeilen_j = []


class _BJ(object):
    def __call__(self, t=""):
        _zeilen_j.append(t)

    def posten(self, name, ms, best=None, zusatz=""):
        _zeilen_j.append("%s %s" % (name, ms))


_gefroren = fm.time.monotonic
fm.time.monotonic = _ECHTE_UHR
try:
    _BE._abschnitt_j(_BJ(), _fe_j, S, A, fm)
finally:
    fm.time.monotonic = _gefroren
check("nach dem Abschnitt haengt _restore_row_bg wieder am Original",
      type(_fe_j)._restore_row_bg is _vor_r)
check("und blit auch", type(_fe_j).blit is _vor_b,
      "sonst messen alle folgenden Abschnitte mit Haken")
_txt_j = "\n".join(_zeilen_j)
check("es kommt eine Tabelle heraus, keine Ausnahme",
      "ges " in _txt_j and "REST" in _txt_j
      and "ABGEBROCHEN" not in _txt_j)
check("und sie enthaelt Zeilen fuer beide Seiten",
      "Haupt " in _txt_j and "Liste " in _txt_j, _txt_j[:200])
# Der Abschnitt laeuft in den Messbedingungen - sonst schreibt das
# Warmlaufen Miniaturen auf die Karte des Nutzers.
check("er laeuft in den Messbedingungen",
      "_Messbedingungen(A, fm, fe, hd2)" in _q,
      "sonst landen die Miniaturen des Warmlaufens im echten Cache")
# DER FEHLER AUS DEM LAUF VOM 28.09.: J setzte nur fe.page = 1 und liess
# den Zeiger dort liegen, wo die Hauptseiten-Schleife ihn hatte. Die drei
# "Liste"-Zeilen im Bericht waren daraufhin buchstabengleich - dreimal
# dieselbe Messung. Abschnitt B hat dasselbe Problem in Build 178 schon
# einmal gehabt und mit _groesste_kategorie() geloest.
_jq = _q[_q.index("def _abschnitt_j"):]
check("J waehlt die groesste Kategorie, wie Abschnitt B",
      "_groesste_kategorie(fe)" in _jq)
check("und setzt den Navigationspfad zurueck",
      "fe.nav_path = []" in _jq,
      "sonst misst er in einem Unterordner, der gar keine Liste hat")
check("die Vorgeschichte steht dabei",
      "buchstabengleich" in _jq.lower()
      or "BUCHSTABENGLEICH" in _jq)

# ---------------------------------------------------------------------------
print()
print("Test 17: Abschnitt E vergleicht gegen den SCHNELLEN Pfad")
# ---------------------------------------------------------------------------
# DER FEHLER WAR MEINER: E verglich das Blitten gegen den VOLLEN Aufbau
# (83,1 ms im Lauf vom 28.09.), waehrend beim gehaltenen Scrollen der
# schnelle Pfad laeuft - der stand im selben Bericht mit 59,7 ms. Die
# Ersparnis war um 23 ms zu gross, aus Faktor 1,5 wurde 2,1.
check("E misst den schnellen Pfad selbst",
      "EIN Schritt, schneller Pfad" in _q)
check("und rechnet dagegen, nicht gegen den vollen Aufbau",
      "ms_voll = ms_schritt" in _q)
check("der volle Aufbau bleibt zum Einordnen stehen",
      "nur zum Einordnen" in _q,
      "er ist nicht falsch, er war nur der falsche Vergleich")
check("und der Bericht sagt, dass sich der Vergleich geaendert hat",
      "bis" in _q and "stand hier der volle Aufbau" in _q)
check("die Warmlauf-Schritte werden nicht mitgemessen",
      "warmlaufen, nicht messen" in _q)
# DER LAUF VOM 28.09. HAT E UMGEBRACHT: "nicht messbar (IndexError),
# uebersprungen" - und damit war das ERGEBNIS weg, obwohl alle drei
# Zutaten sauber gemessen waren. Ursache: draw() zeichnet die Seite, die
# eingestellt ist, und Abschnitt B laesst fe.page auf 1 stehen.
_eq = _q[_q.index("def _abschnitt_e"):]
_eq = _eq[:_eq.index("\ndef ", 10)]
check("E stellt die Seite selbst ein", "fe.page = 0" in _eq)
check("und setzt sie hinterher zurueck",
      "fe.page = _alte_seite" in _eq and "finally:" in _eq)
check("ohne Kategorien steigt es sauber aus",
      "_KeinVergleich" in _eq,
      "sonst stuerzt es dort, wo es nichts zu messen gibt")

# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
print()
print("Test: unbekannte Optionen sagen es (Build 230)")
# ---------------------------------------------------------------------------
# NUTZERMELDUNG: "python3 /media/fat/frontend/frontend.py --show der
# befehl startet das frontend sonst passiert garnichts". Genau so war
# es - alles ausser --bench wurde stillschweigend ignoriert und das
# Frontend startete normal. Wer sich vertippt, sitzt dann davor und
# weiss nicht, warum nichts passiert ist.
_qf = open(H.FRONTEND_PY, encoding="utf-8", errors="replace").read()
check("es gibt eine Liste der Optionen", '_OPTIONEN = {' in _qf)
check("eine unbekannte wird gemeldet",
      'print("Unbekannte Option: %s"' in _qf)
check("und zwar VOR dem Framebuffer",
      _qf.index("_unbekannt = [a for a in sys.argv")
      < _qf.index("_fe = Frontend()"),
      "sonst liegt die Meldung unter dem Bild")
check("--help zeigt dieselbe Liste ohne Fehler",
      'sys.exit(2 if _unbekannt else 0)' in _qf,
      "2 fuer einen Fehler, 0 fuer eine Frage")
check("--bench steht in der Liste", '"--bench":' in _qf)

# ---------------------------------------------------------------------------
print()
print("Abschnitt J: die Boxart-Karte der LISTE hat jetzt einen Namen")
# ---------------------------------------------------------------------------
# BIS BUILD 237 hatte der Posten "cover" nur _ansicht_cover() am Haken -
# das ist der Weg von Raster und Galerie. In der Listenansicht kommt das
# Cover ueber draw_art_panel(), und dessen Arbeit stand deshalb namenlos
# im REST. Genau dort steht "karten 14,4 ms" und "REST 9,8 ms", und
# genau dort haben wir drei Builds lang an der Stelle vorbeigemessen,
# die im Alltag staendig laeuft.
_qb = open(os.path.join(_REPO, "frontend", "fe", "bench.py"),
           encoding="utf-8").read()
check("draw_art_panel haengt am Haken",
      "K.draw_art_panel = h_panel" in _qb)
check("und wird danach wieder geloest",
      "K.draw_art_panel = echt_panel" in _qb,
      "ein Messgeraet darf nichts zurueecklassen")
check("der Posten steht in der Liste", '"panel"' in _qb)
check("nur der EIGENE Anteil wird ausgewiesen",
      "max(0.0, time.monotonic() - t0 - _innen)" in _qb,
      "Karten, Kopien und Text darin haben eigene Posten")
check("und er wird vom REST abgezogen",
      "- co - pa)" in _qb,
      "sonst stuende er doppelt da")
check("die Bench-Nummer ist mitgewachsen", B.BENCH_VERSION >= 6,
      str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Abschnitt E: kein Urteil, wenn der Unterschied im Rauschen liegt")
# ---------------------------------------------------------------------------
# DER ANLASS SIND ZWEI LAEUFE DES NUTZERS auf demselben Geraet, zwei
# Tage auseinander, mit UMGEKEHRTEM Urteil:
#
#   03.10.  verschieben 39,0 + 3,7 = 42,7   Schritt 50,7  -> "knapp besser"
#   04.10.  verschieben 37,8 + 3,6 = 41,4   Schritt 37,9  -> "lohnt NICHT"
#
# Nicht weil sich etwas geaendert hat, sondern weil beide Seiten um rund
# 15 Prozent streuen und die Schwelle scharf ist. Ein Bench, der bei
# gleicher Lage mal so und mal so urteilt, ist an dieser Stelle kein
# Werkzeug, sondern ein Wuerfel.
_e = _q.split("def _abschnitt_e")[1].split("\ndef ")[0]
check("er misst ABWECHSELND, nicht erst alles von einer Seite",
      "for _r in range(_runden_e):" in _e
      and _e.index("_schieb.append") < _e.index("_schrit.append"),
      "sonst traegt jede Haelfte den Zustand des Geraets in dem Moment")
check("er nimmt den Median ueber die Runden",
      "_median(_schieb)" in _e and "_median(_schrit)" in _e)
check("und gibt die STREUUNG aus", "STREUUNG" in _e,
      "ohne sie ist der Unterschied unten nicht zu beurteilen")
check("das Urteil haengt an der Streuung",
      "abs(ms_voll - geblittet) <= _rauschen" in _e)
check("und der Zweig sagt ZU KNAPP statt lohnt/lohnt nicht",
      "ZU KNAPP" in _e)
# Die Sperre gegen die stehende Uhr muss VOR dem neuen Zweig stehen -
# sonst machte der Pruefstand aus drei Nullen ein "ZU KNAPP" statt
# "NICHT MESSBAR".
check("die Nicht-messbar-Sperre steht vor dem Streuungs-Zweig",
      _e.index("if ms_voll < 0.05:")
      < _e.index("abs(ms_voll - geblittet) <= _rauschen"),
      "sonst machte eine stehende Uhr aus drei Nullen ein Ergebnis")

# ---------------------------------------------------------------------------
print()
print("Abschnitt B: woraus besteht der kalte Fall?")
# ---------------------------------------------------------------------------
# "Spieleliste liste je Schritt kalt 296,82 ms" ist der groesste
# Einzelwert des ganzen Berichts, und was darin steckt, stand nirgends.
# Zusammengerechnet aus Abschnitt C und D kam ich auf 180 ms - die
# restlichen 116 waren geraten.
_bb = _q.split("def _abschnitt_b")[1].split("\ndef ")[0]
check("der kalte Durchlauf wird zerlegt", "_kalt_konto" in _bb)
check("dekodieren und verkleinern getrennt",
      '"lesen"' in _bb and '"klein"' in _bb)
# Der Haken MUSS im finally geloest werden, das direkt auf die Messung
# folgt - bleibt er stehen, messen alle folgenden Abschnitte durch ihn
# hindurch, und das waere ein Messfehler, der nach einem Befund aussieht.
_nach_kalt = _bb.split("kalt, _ = messen(_durchlauf, 1)", 1)[1][:300]
check("die Haken werden direkt danach im finally geloest",
      "finally:" in _nach_kalt and "setattr(A, _n, _e)" in _nach_kalt,
      "sonst messen alle folgenden Abschnitte durch den Haken")
check("und die Zeile nennt auch den Rest", "Rest %5.1f ms" in _bb,
      "sonst sieht man nicht, ob die Aufteilung vollstaendig ist")

# ---------------------------------------------------------------------------
print()
print("Abschnitt K und der karten-Posten")
# ---------------------------------------------------------------------------
check("rect_viele haengt im karten-Haken", '"rect", "rect_viele")' in _q,
      "Build 241 hat vier rect() zu einem rect_viele gemacht - ohne "
      "Haken faellt der Posten, weil man wegsieht")
check("Abschnitt K findet den ArtCache auch im Modul",
      'getattr(A, "ART", None)' in _q,
      "im ersten Bericht stand 'kein Bild-Zwischenspeicher - "
      "uebersprungen': das Bench bekommt absichtlich das MODUL")
check("die Bench-Nummer ist erneut mitgewachsen", B.BENCH_VERSION >= 7,
      str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 245: die drei Messluecken des Berichts vom 04.10.")
# ---------------------------------------------------------------------------
# 1. ABSCHNITT K MISST BEIDE FAELLE.
#
# Der Bericht vom 04.10. hat Build 244 nicht gesehen, und zwar nicht
# aus Rauschen: Abschnitt K schiebt bei JEDEM Aufruf ein Cover unter,
# und der kurze Weg greift ausdruecklich nur ohne. Gemessen wurde also
# zweimal derselbe Pfad. Genau das darf nicht zurueckkommen.
check("Abschnitt K hat einen Durchgang mit uebersprungenem Cover",
      "_cover_uebersprungen" in _q,
      "ohne ihn ist der kurze Weg aus Build 244 im Bericht unsichtbar")
check("und er zaehlt _defer_count hoch statt nur None zu liefern",
      "_defer_count" in _q,
      "ein FEHLENDES Cover nimmt den Platzhalter-Zweig, ein "
      "UEBERSPRUNGENES den Anfangsbuchstaben - nur dort greift 244")
check("gezaehlt wird auf dem Traeger, den auch frontend.py liest",
      "_i = _traeger" in _q and "_i._defer_count" in _q,
      "am Modul statt an der Instanz gezaehlt hat in Build 244 schon "
      "einmal eine ganze Messung entwertet")
check("beide Durchgaenge sind im Bericht unterscheidbar",
      '"mit Cover"' in _q and '"Taste gedrueckt"' in _q)
check("der zweite Durchgang stellt get_scaled wieder her",
      _q.count("_traeger.get_scaled = echt_scaled") >= 3,
      "sonst sieht jeder folgende Abschnitt kein Cover mehr")
check("und _defer_count wird auf den alten Stand zurueckgesetzt",
      "_merk_defer" in _q,
      "der Zaehler steuert im Betrieb das Nachladen - ein vom Bench "
      "hinterlassener Wert waere eine Nebenwirkung")

# 2. DER GROESSTE POSTEN WIRD GEGEN DAS MODELL GEHALTEN.
check("der teuerste Fuellaufruf wird aufgeschluesselt",
      "davon im groessten Posten" in _q)
check("mit Zeilen UND Punkten, nicht nur mit einer Zeit",
      "C-Aufrufe, %.0f Zeilen, %.0f Punkte" in _q,
      "Zeilen und Punkte haengen an keiner Uhr und gelten auf jedem "
      "Rechner - die Zeit nicht")
check("das Kostenmodell steht als benannte Konstante da",
      hasattr(B, "MS_JE_ZEILE") and hasattr(B, "MS_JE_MB"),
      "sonst stehen die Zahlen des DE10 mitten im Formatstring")
check("und der Bericht nennt sie, damit die Rechnung nachvollziehbar ist",
      "Modell daraus (I.1:" in _q)
check("ein negativer Rest wird erklaert, nicht nur gedruckt",
      "negativ = dieser Rechner ist schneller" in _q,
      "auf dem Entwicklungsrechner ist das Modell zu hoch - ohne den "
      "Satz liest sich die Zahl wie ein Fehler")
check("kein C-Aufruf ist selbst die Auskunft",
      "KEIN C-Aufruf" in _q,
      "dann erklaert die Flaeche gar nichts, und das muss dastehen")
check("und die Punktzahl steht als Kontrolle fuer Build 244 daneben",
      "678.000 Punkte" in _q and "174.000" in _q,
      "greift der kurze Weg nicht, steht dort die vierfache Punktzahl")

# 3. DIE SCHWELLENLUECKE UND DER KALTE REST.
_bi = _q.split("def _abschnitt_i")[1].split("\ndef ")[0]
check("Abschnitt I misst jetzt auch breit-und-niedrig",
      "3b) breit und niedrig" in _bi,
      "853x39 kostet auf dem Geraet 2,146 ms in Python und liegt "
      "unter BEIDEN Schwellen - gemessen war dieser Bereich nie")
check("mit den Massen der echten Aufrufer",
      "(853, 39)" in _bi and "(1300, 54)" in _bi,
      "die Zeilenhervorhebung der Spieleliste und die der Hauptseite")
check("und das Urteil nennt den gemessenen Punkt, nicht einen geschaetzten",
      "gemessen gewinnt C bereits bei" in _bi
      and "nicht auf einen geschaetzten Wert" in _bi)
check("der kalte Fall zaehlt auch das Nachsehen auf der Karte",
      '"holen"' in _bb and "_thumb_cache_get" in _bb,
      "Rest 173,6 ms war der groesste unbenannte Posten des Berichts")
check("und das Wegschreiben der Miniaturen",
      "_thumb_cache_put" in _bb and "_kalt_put" in _bb)
check("aus Threads wird angehaengt, nicht addiert",
      "_kalt_put.append" in _bb,
      "list.append ist unteilbar, '+=' auf ein Listenfeld nicht - bei "
      "60 Threads geht sonst lautlos eine Messung verloren")
check("und es wird NICHT vom Schritt abgezogen",
      "gehoert NICHT abgezogen" in _bb,
      "es laeuft parallel auf dem zweiten Kern - abziehen waere eine "
      "Rechnung, die nicht stimmt")
check("die Bench-Nummer ist fuer Build 245 mitgewachsen",
      B.BENCH_VERSION >= 8, str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 270: 'ungeklaert' bekommt eine Richtung")
# ---------------------------------------------------------------------------
# DIE NOTIZ ZU BENCH 8 VOM 04.10. VERLANGT GENAU DAS: "Naechster
# Schritt ist nicht optimieren, sondern messen." karte_mit_schatten
# steht mit 12,15 ms (alter Kernel) bzw. 12,55 ms (neuer) da, das
# Modell erklaert 3,64 - rund 8,5 ms sind unbenannt, in JEDEM Schritt,
# auf BEIDEN Kerneln.
#
# "Ungeklaert" sagt aber nicht, WO, und die beiden Moeglichkeiten
# fuehren zu entgegengesetzten Abhilfen: steckt die Zeit in der
# Vorbereitung in Python, hilft weniger Vorbereiten; steckt sie in C
# bei dreihundert Streifen, hilft Zusammenfassen. Eine Zahl, die
# beides offenlaesst, kann man nicht benutzen.
check("der C-Fueller-Haken nimmt jetzt auch die ZEIT",
      "e[3] += time.monotonic() - _t" in _q,
      "ohne sie bleibt 'ungeklaert' eine Luecke ohne Richtung")
check("und er nimmt sie im finally",
      _q.split("_t = time.monotonic()")[1].split("\n\n")[0].count(
          "finally:") >= 1,
      "ein Fehler im Fueller darf die Messung nicht stumm machen")
check("die Zahl der Rechtecke wird mitgezaehlt",
      "e[4] += len(_rl)" in _q,
      "'je Rechteck' ist die Zahl, die zwischen Flaeche und Aufruf "
      "unterscheidet - siehe Abschnitt I.3")
check("das Konto hat dafuer fuenf Faecher",
      "innen.setdefault(wer, [0, 0, 0, 0.0, 0])" in _q,
      "ein Fach zuwenig waere ein IndexError mitten in der Messung")
check("der Bericht teilt die Luecke auf",
      "AUFGETEILT (Build 270)" in _q
      and "im C-Fueller selbst" in _q
      and "davor in Python (vorbereiten)" in _q)
check("Python ist die DIFFERENZ, nicht eine zweite Messung",
      "(gms - _c_ms)" in _q,
      "eine zweite Messstelle waere ein zweiter Weg zum selben Wert - "
      "genau die Sorte Nachbau, die Build 260 gekostet hat")
check("und es steht da, was aus welchem Fall folgt",
      "steht die Zeit in PYTHON" in _q and "Zusammenfassen" in _q,
      "eine Zahl ohne die Folgerung daneben wird beim naechsten Mal "
      "wieder nur angesehen")
check("die Kosten des Hakens selbst sind benannt",
      "zwei Uhrabfragen" in _q,
      "bei dreihundert Aufrufen je Schritt waere der Haken der "
      "Messwert - dann muss die Zahl der Aufrufe daneben stehen")
check("die Bench-Nummer ist fuer Build 270 mitgewachsen",
      B.BENCH_VERSION >= 10, str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 272: gegen WEN wurde gemessen?")
# ---------------------------------------------------------------------------
# NUTZERMELDUNG: "wenn ich das Frontend beende und dann per PowerShell
# die Bench starte, bleibt das Bild im OSD-Menue. Beim alten Kernel
# habe ich den Bench immer mitlaufen sehen."
#
# Der Grund steht seit Build 184/185 im Code: ein einzelnes F9 aus
# Frontend.__init__() sitzt auf 6.18 nicht, und die Nachfasser laufen
# aus der Hauptschleife - die der Bench nie erreicht.
#
# UND DAS IST EIN MESSFEHLER, NICHT NUR KOSMETIK: zeichnet MiSTer sein
# eigenes Menue, laeuft es mit 90-100 % Last (kernel_probe.py); liegt
# unser Bild oben, schlaeft es bei 1-2 %. Auf zwei Kernen ist das der
# Unterschied zwischen der ganzen Maschine und der Haelfte.
_fq = io.open(os.path.join(_REPO, "frontend", "frontend.py"),
              encoding="utf-8").read()
check("der Bench holt sich erst den Bildschirm",
      "_fe._auf_eigenes_bild_warten()" in _fq,
      "dieselbe Funktion wie die Boot-Animation - kein zweiter Weg")
check("und zwar VOR dem Messen",
      _fq.index("_fe._auf_eigenes_bild_warten()")
      < _fq.index("_text = BENCH.lauf("))
check("MiSTers Last wird gemessen und weitergegeben",
      "_fe._anzeige_messen()" in _fq and "mister_last=_last" in _fq)
check("der Kopf nimmt sie an", "mister_last=None" in _q
      and "_kopf(b, fe, A, fm, mister_last)" in _q)
check("und sagt es, wenn gegen ein beschaeftigtes MiSTer gemessen wurde",
      "BESCHAEFTIGT" in _q and "nicht mit einem ruhigen Lauf" in _q,
      "ein Bericht ohne diese Zeile ist nicht vergleichbar - und genau "
      "dieser Unterschied steckt moeglicherweise in den 15 % zwischen "
      "altem und neuem Kernel")
check("ein Fehlschlag haelt den Bench NICHT auf",
      "Bench: Bildschirm holen fehlgeschlagen" in _fq,
      "eine Messung, die wegen des Bildschirms gar nicht laeuft, waere "
      "schlimmer als eine unsichtbare")
check("die Bench-Nummer ist fuer Build 272 mitgewachsen",
      B.BENCH_VERSION >= 11, str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 275: Abschnitt A sagt, WOHIN die Sekunden gehen")
# ---------------------------------------------------------------------------
# NUTZERFRAGE: "eventuell den Startvorgang noch beschleunigen koennen?"
# Abschnitt A sagte dazu eine einzige Zahl ("Start bis Kategorien
# bereit 2998 ms") - und das ist dieselbe Lage wie bei den
# ungeklaerten Millisekunden in Abschnitt K vor Build 270: eine Zahl
# ohne Aufteilung schickt einen an die falsche Stelle.
#
# DIE AUFTEILUNG GAB ES SCHON, nur nicht im Bericht: fuenfzehn
# _startmarke()-Aufrufe liegen im Startweg, seit Build 158 mit genau
# dieser Begruendung. Geschrieben wurden sie ins Protokoll - also
# dorthin, wo sie beim Vergleich zweier Berichte niemand sieht.
check("die Marken werden gesammelt, nicht nur geloggt",
      "self._startposten.append((was, dauer))" in _fq,
      "fuenfzehn Marken lagen schon im Startweg - sie kamen nur nie "
      "im Bericht an")
check("und nur die des STARTS",
      "self._startposten = None" in _fq
      and "_startposten_fertig" in _fq,
      "build_categories() laeuft spaeter wieder (RA-Daten, "
      "Neueinlesen) - dessen Marken sind keine Startzeiten")
# Kein Fenster aus Zeichenzahl: die Begruendung ueber dem Anhaengen
# ist lang, und ein zu enges Fenster liesse den Test an einer
# Umformulierung scheitern statt an der Sache (Lehre aus 267 und 272).
# Geprueft wird der Rumpf von _startmarke bis zur naechsten Methode.
_marke_rumpf = _fq.split("def _startmarke", 1)[1].split("\n    def ", 1)[0]
check("ein fehlendes Feld stoert den Start nicht",
      "except AttributeError" in _marke_rumpf
      and "self._startposten.append" in _marke_rumpf,
      "eine Messung darf den Start nie verhindern - dieselbe Zusage "
      "wie beim LOG daneben")
check("Abschnitt A gibt die Aufteilung aus",
      "AUFGETEILT (Build 275/276)" in _q and "_startposten_fertig" in _q)

# RICHTIGSTELLUNG (Build 276). Build 275 hat "davon ..." als
# UNTERposten gerechnet, also als in der Zeile darueber enthalten. Der
# erste Bericht vom Geraet hat das widerlegt:
#
#   Framebuffer und Eingaben offen               85 ms
#        Metadaten-Vorwaermer angestossen       815 ms
#   Summe der Oberposten                        226 ms
#   nicht zugeordnet                           2682 ms
#
# 815 ms koennen nicht in 85 ms stecken. _startmarke() rechnet "jetzt
# minus letzte Marke" und setzt die letzte Marke neu - die Stuecke
# liegen also lueckenlos hintereinander und schneiden sich nie.
check("jede Marke ist ein eigenes Stueck Zeit",
      "summe = sum(d for _n, d in posten)" in _q
      and "Summe aller Stuecke" in _q,
      "eine Verschachtelung der ZEIT gibt es nicht - 'davon' ist eine "
      "Benennung, keine Klammer")
check("Unterposten werden weiter eingerueckt",
      'name.startswith("davon ")' in _q,
      "lesbar bleibt die Zugehoerigkeit, gerechnet wird mit allen")
check("und es gibt die Gegenprobe auf die eigene Rechnung",
      "hier fehlt eine Marke" in _q,
      "eine Aufschluesselung, die nicht aufgeht, schickt einen an die "
      "falsche Stelle - die Lehre aus Build 193")
check("die Marken des Starts stehen in der richtigen Reihenfolge",
      _fq.index('_startmarke("Musik, RA-Abruf angestossen")')
      < _fq.index('_startmarke("davon Metadaten-Vorwaermer'),
      "vorher trug die Vorwaermer-Marke die Zeit von Musik und "
      "RA-Abruf mit - 815 ms auf dem falschen Namen")
# UMBENANNT IN BUILD 291, nicht abgeschwaecht. Die Zusage dieser
# Pruefung ist "der Musikposten liegt noch INNERHALB der Liste",
# und die gilt unveraendert - es waren die 850 ms, die der Gegenprobe
# gefehlt haben. Nur heisst die Marke jetzt "Musikstart angestossen"
# statt "Musik gestartet", weil Build 291 den blockierenden
# music.tick() in einen Faden verlegt hat: gemessen wird seither das
# Lostreten, nicht das Starten. Ein Name, der mehr behauptet, als er
# messen kann, hat in diesem Projekt schon zweimal einen Fehlschluss
# gekostet (Build 276, und der 820-ms-Posten in Build 291).
check("und der Musikstart hat eine eigene",
      '_startmarke("Musikstart angestossen")' in _fq
      and _fq.index('_startmarke("Musikstart angestossen")')
      < _fq.index("self._startposten_fertig = list"),
      "er lief bisher NACH dem Dichtmachen der Liste - das waren die "
      "850 ms, die der Gegenprobe gefehlt haben")
check("ohne Aufteilung sagt der Bericht genau das",
      "keine Aufteilung vorhanden" in _q,
      "eine aeltere Fassung hat die Liste nicht - das ist eine "
      "Auskunft und kein Absturz")
check("die Bench-Nummer ist fuer Build 275/276 mitgewachsen",
      B.BENCH_VERSION >= 13, str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 247: die Schreib-Warteschlange im Bericht")
# ---------------------------------------------------------------------------
check("der kalte Fall nennt den Stand der Schlange",
      "Schlange: %d wartend" in _bb,
      "ohne 'verworfen' weiss niemand, ob die Karte mitkommt")
check("und sagt, dass es EIN Arbeitsfaden ist",
      "EIN Arbeitsfaden" in _bb,
      "vorher einer je Cover - das hat auf zwei Kernen beide belegt")
check("der Stand wird abgefragt, nicht behauptet",
      'getattr(A, "thumb_schreib_stand", None)' in _bb,
      "eine aeltere fe/art.py hat die Funktion nicht")
check("die Bench-Nummer ist fuer Build 247 mitgewachsen",
      B.BENCH_VERSION >= 9, str(B.BENCH_VERSION))

# ---------------------------------------------------------------------------
print()
print("Build 249: das Vsync-Warten mit verteilter Phase")
# ---------------------------------------------------------------------------
_bh = _q.split("def _abschnitt_h")[1].split("\ndef ")[0]
check("H.3 misst mit wechselnder Vorarbeit",
      "verteilte Phase" in _bh,
      "ohne sie liegen alle Proben in derselben Phase - einmal der "
      "beste, einmal der schlechteste Fall, und beides sieht nach "
      "einer Messung aus")
check("und nennt kleinsten, mittleren und groessten Wert",
      "kleinster %.2f ms, groesster %.2f ms" in _bh)
check("aus dem groessten wird die Bildperiode abgeleitet",
      "daraus die Bildperiode" in _bh,
      "laenger als ein Bild kann niemand warten - das ist die Probe "
      "auf die Messung selbst")
check("und der Bericht erklaert, warum eine Zahl allein falsch ist",
      "ZU LESEN ALS: das Warten ist, was vom Bild noch" in _bh)
check("mindestens zwei Dutzend Proben",
      "for _i in range(24)" in _bh)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
