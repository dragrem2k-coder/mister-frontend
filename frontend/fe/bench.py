#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bench-Modus (Build 177): eine feste, wiederholbare Messung.

    python3 /media/fat/frontend/frontend.py --bench

WARUM ES DEN GIBT

Jede Zahl in diesem Projekt seit Build 73 wurde von Hand erhoben:
DRAGEND_PROFILE setzen, scrollen, "grep PERF" im Log, abtippen. Das
hat funktioniert, aber es ist jedes Mal ein anderer Ablauf, und
zwischen zwei Geraeten laesst sich so gar nichts vergleichen. Degauss
veroeffentlicht Messreihen; wer mitreden will, braucht dieselbe Art
von Zahl.

DER ENTWURFSGRUNDSATZ: VERGLEICHBAR HEISST UNABHAENGIG VOM BESTAND

Die wichtigsten Zahlen hier haengen NICHT davon ab, was auf der Karte
liegt. Das Testbild wird erzeugt, nicht gelesen; die Bildgroessen sind
fest; die Zahl der Schritte ist fest. Zwei Geraete, die diesen Lauf
machen, messen dasselbe.

Was doch vom Bestand abhaengt - Einlesen, Speicher je Spiel - wird JE
SPIEL normiert ausgegeben, damit 2000 und 97000 Spiele vergleichbar
bleiben. Und was sich prinzipiell nicht vergleichen laesst (das
Dekodieren einer echten JPEG-Datei haengt an genau dieser Datei),
steht in einem eigenen Abschnitt mit genau diesem Hinweis daneben.

WAS DER BENCH NICHT TUT

Er schreibt NICHTS nach /media/fat. Keine Miniatur, keine
Einstellung, keine Cache-Datei. Die Messung des Cache-Schreibens
laeuft in einem temporaeren Ordner, der danach wieder verschwindet -
sonst waere der erste Bench-Lauf eines Nutzers ein stiller Eingriff
in seinen Bestand.

Er bewertet auch nichts. Hier steht, was gemessen wurde; was daraus
folgt, entscheidet ein Mensch.
"""
import gc
import os
import platform
import shutil
import select as _select      # Build 306, Abschnitt L.1b
from collections import deque as _deque   # Build 308, Abschnitt M
import struct
import sys
import tempfile
import threading                # Build 344, Abschnitt P (_FsUhr)
import time
import zlib

import fe.messwerte as MESS    # Build 343, Abschnitte S und T

# 4 ab Build 216 (Abschnitt J), 3 ab Build 215 (Abschnitt I),
# 2 ab Build 214 (Abschnitt H). Die Nummer steht im Kopf
# jedes Berichts, damit zwei Berichte vergleichbar SIND und nicht nur so
# aussehen - wer eine 1 und eine 2 nebeneinanderlegt, sieht sofort, dass
# in der einen ein Abschnitt fehlt. Die Abschnitte A bis G haben sich
# dabei nicht geaendert, ihre Zahlen bleiben also vergleichbar.
#
# 14 ab Build 293: Abschnitt B weist beim Schlangenstand eine neue Zahl
# aus ("zusammengefasst") und sagt, dass der NEUESTE Auftrag zuerst
# abgearbeitet wird. Die ZEITEN in B sind damit weiter vergleichbar -
# die Reihenfolge in der Schlange aendert aber, WELCHE Cover auf der
# Karte landen, und ein Bericht 13 neben einem Bericht 14 muss das
# sehen lassen. Genau dafuer ist diese Nummer da: Berichte, die
# vergleichbar AUSSEHEN, aber unter verschiedenen Regeln entstanden
# sind, sind die unangenehmste Sorte Messfehler.
# 15 ab Build 300: Abschnitt L (Eingabelatenz) ist neu, und Abschnitt
# K liest sich anders, weil karte_mit_schatten() seit Build 299 ueber
# die Vorlage laeuft und dort KEIN Flaechenfueller mehr gerufen wird.
# Wer zwei Berichte vergleicht, muss das sehen koennen.
# 16 ab Build 301: Abschnitt L hat eine Spalte mehr (noetig/reicht),
# rechnet den Boden jetzt IN der Messschleife (vorher stand dort der
# Zustand der zuletzt gesetzten Ansicht) und hat einen Teil 4 fuer die
# Hintergrundarbeit. Zwei Berichte mit derselben Nummer muessen
# vergleichbar sein - also neue Nummer.
# 21 ab Build 320: zwei neue Abschnitte (N Speicherbereinigung, O
# Listenansicht mit Cover bei gehaltener Taste), und Abschnitt L nennt
# die Geraete beim Namen samt der uebersprungenen. Dazu aendern sich
# zwei Zahlen aus sachlichem Grund: "Haupt kachelwand" und "Haupt
# dashboard" in Abschnitt J (Vorlagen je Reihe, kein restore mehr).
# 22 ab Build 321: Abschnitt P (Namensverzeichnisse nach dem Start) ist
# neu, L.1b misst eine Sekunde statt 0,3 und zaehlt mit der richtigen
# Ereignisgroesse (vorher ein Drittel zu wenig), L nennt SYN_DROPPED
# und die Uhr der Zeitstempel, und L.4 zaehlt die Pausen ab ihrem
# BEGINN. Die Zahlen in L.1b sind deshalb mit Bericht 21 nicht
# vergleichbar.
# 23 ab Build 322: die Eingabegeraete bestellen beim Kernel nur noch
# die Achsen, die das Frontend auswertet (EVIOCSMASK) - beim Pro
# Controller fallen RX und RY weg. L.1b zeigt deshalb rund 40 % weniger
# Ereignisse, ohne dass sich am Pad etwas geaendert hat; L nennt die
# Maske in einer eigenen Zeile.
# 24 ab Build 323: Abschnitt Q (Hauptseite durchblaettern, das Fenster
# wandert mit) ist neu - Abschnitt J pendelt mit Absicht innerhalb des
# Fensters und hat diesen Schritt nie gemessen.
# 25 ab Build 343: Abschnitte R (Kategorie oeffnen), S (Rueckkehr aus
# dem Core, aus den Messungen im echten Betrieb) und T (Speicher) sind
# neu. Anlass: ein Vergleich mit einem anderen Frontend, in dem bei
# Dragend genau dort "kein belastbarer Messwert" stand.
# 26 ab Build 344: Abschnitt P schluesselt den laengsten Happen auf
# (Dateisystem gegen Python, die langsamsten Aufrufe) und wartet vorher
# den Vorarbeit-Faden ab; Abschnitt S kennt das Vorzeichnen.
# 27 ab Build 347: Abschnitt P nennt die als fehlend/leer gemerkten
# Bildordner, die ohne Dateizugriff uebersprungen wurden.
# 28 ab Build 356: Abschnitt P zaehlt in 2c alle Zugriffe ausserhalb
# der SD-Karte (USB, Netz) ueber ALLE Systeme und nennt die langsamsten -
# 2b sah nur die drei laengsten Happen. Abschnitt A hat eine Zeile mehr
# ("Rueckkehr aus dem Konstruktor"), die bisher als "nicht zugeordnet"
# uebrig blieb.
# 29 ab Build 358: Abschnitt U misst die Spieleliste, wenn das Fenster
# mitwandert (Taste gehalten ueber den Listenrand) - J pendelt mit
# Absicht im Fenster, L laeuft quer durch und mischt beides.
# 31 ab Build 360: Abschnitt V rechnet die Miniaturen fuer den
#    Vergleich selbst (vorher lagen sie oft noch nicht auf der Karte)
#    und nennt, wie viele daliegen.
# 30 ab Build 359: Abschnitt V vergleicht Raster, Galerie und Coverflow
#    mit und ohne Vorlesen in Laufrichtung; Abschnitt B misst ohne es
#    (seine drei Zustaende kalt/Karte/warm bleiben, was sie waren), und
#    Abschnitt S trennt Messungen mit Musik nach dem ersten Bild.
# 33 ab Build 445: neuer Abschnitt X - derselbe Schritt einzeln und in
#    einem Zug gezeichnet. J und K messen mit Absicht weiter EINZELN: sie
#    haengen Haken an die Zeichenfunktionen, und die sammeln seit 445 nur.
# 34 ab Build 446: Abschnitt P misst zusaetzlich mit dem zweiten Kern
#    (Teil 4). Die Teile 1 bis 3 messen weiter ohne ihn.
# 35 ab Build 448: Abschnitt U haelt die Taste jetzt wirklich (vorher sah
#    das Frontend lauter einzelne Schritte ohne Eingabe und las bei jedem
#    das grosse Cover von der Karte: 153 ms in der Liste statt der rund 45,
#    die beim Halten anfallen) und nennt die einzelnen daneben. V haelt sie
#    ebenso. Die Zahlen sind mit frueheren Laeufen nicht vergleichbar, nur
#    die Spalte "einzeln".
# 36 ab Build 450: Abschnitt A teilt den Start vom EINSCHALTEN auf (kalt),
#    dazu wann das Startskript lief und wann Dragend bedienbar war.
BENCH_VERSION = 36

# Feste Masse fuer die vergleichbaren Messungen. Bewusst KEINE
# Ableitung aus der Aufloesung: sonst misst ein 1080p-Geraet etwas
# anderes als ein CRT, und genau das soll dieser Teil ja ausschliessen.
#
# 1200x1600 ist ein typischer Scan aus der Artwork-Datenbank (siehe
# BUILD_119: Cover werden seit v4.4 in Originalgroesse gelesen), und
# 578x770 ist der Kasten, in den 1920x1080 sie einpasst.
QUELL_B, QUELL_H = 1200, 1600
ZIEL_B, ZIEL_H = 578, 770
# Der kleine Kasten - so gross wie eine Rasterkachel auf 1080p.
KLEIN_B, KLEIN_H = 176, 235

# Wie oft eine Einzelmessung wiederholt wird. Genommen wird der
# MEDIAN, nicht der Mittelwert: auf einem Geraet, auf dem nebenher
# noch etwas laeuft, verschiebt ein einzelner Ausreisser den
# Mittelwert, den Median nicht.
WDH_BILLIG = 9
WDH_TEUER = 3
# Zeichenschritte je Ansicht. 60 ist keine runde Zahl aus Bequem-
# lichkeit: darunter dominiert der erste, kalte Schritt das Ergebnis.
SCHRITTE = 60

# DAS KOSTENMODELL DES GERAETS (Build 245), aus Abschnitt I.1 des
# Berichts vom 04.10.: dort kostet derselbe Umfang einmal in 136 langen
# Zeilen a 7680 Byte und einmal in 952 kurzen a 1096 Byte, in C 2,36
# gegen 2,83 ms. Daraus die beiden Anteile - der Grundaufwand JE ZEILE
# und der Preis JE MEGABYTE Nutzlast.
#
# WOFUER DAS DA IST: um einen gemessenen Posten gegen das zu halten,
# was seine Flaeche erklaert. Abschnitt K nennt karte_mit_schatten mit
# 8,840 ms; gezaehlte Zeilen und Punkte ergeben nach diesem Modell gut
# 3 ms. Die Luecke ist die eigentliche Auskunft, und sie steht nur da,
# wenn beide Zahlen nebeneinander stehen.
#
# Es sind Werte DIESES Geraets (DE10-Nano, 1080p). Auf einem anderen
# stimmen sie nicht - deshalb steht neben dem Modell immer auch die
# Messung, und die Luecke wird nie allein berichtet.
MS_JE_ZEILE = 0.000576
MS_JE_MB = 2.1
# BUILD 303: UND DER PREIS EINER KOPIE, der ein anderer ist.
#
# MS_JE_MB oben ist der Preis des FUELLENS - geschrieben werden N Byte.
# Eine Kopie bewegt 2N: sie liest N und schreibt N. Aus Abschnitt H.1
# seines Berichts (Bench 17), RAM gegen RAM:
#
#     1.0 MB   2.399 ms   2.40 je MB
#     4.0 MB  10.218 ms   2.55 je MB
#     7.9 MB  20.310 ms   2.57 je MB
#
# Gebraucht wird das seit Build 299: die Karte wird aus einer Vorlage
# KOPIERT, nicht gefuellt. Mit dem Fuell-Preis gerechnet kaeme sie um
# ein Fuenftel zu billig heraus, und genau solche stillen Verwechslungen
# machen aus einem Modell eine Ausrede.
MS_JE_MB_KOPIE = 2.55


# ---------------------------------------------------------------------
# Messwerkzeug
# ---------------------------------------------------------------------
def _median(werte):
    w = sorted(werte)
    n = len(w)
    if not n:
        return 0.0
    return w[n // 2] if n % 2 else (w[n // 2 - 1] + w[n // 2]) / 2.0


def messen(fn, wdh=WDH_BILLIG):
    """(Median, Bestwert) in Millisekunden.

    Der Bestwert steht mit dabei, weil er die andere Frage beantwortet:
    der Median sagt, was der Nutzer erlebt, der Bestwert, was das Geraet
    koennte, wenn nichts dazwischenfunkt. Laufen die beiden weit
    auseinander, stoert etwas - und das ist selbst ein Befund."""
    zeiten = []
    for _ in range(max(1, wdh)):
        # Die Muellabfuhr genau EINMAL vor der Messung anstossen, dann
        # abschalten: sonst faellt sie mal in die eine, mal in die
        # andere Wiederholung und macht aus einer Messung ein
        # Wuerfelspiel.
        gc.collect()
        gc.disable()
        try:
            t = time.monotonic()
            fn()
            zeiten.append((time.monotonic() - t) * 1000.0)
        finally:
            gc.enable()
    return _median(zeiten), min(zeiten)


class Bericht(object):
    """Sammelt die Zeilen und gibt sie auf stdout UND ins Log aus.

    Beides, weil beide Wege gebraucht werden: wer den Bench per SSH
    startet, will ihn sofort sehen; wer ihn jemandem schickt, schickt
    die Log-Datei."""

    def __init__(self, log=None):
        self.zeilen = []
        self._log = log

    def __call__(self, text=""):
        self.zeilen.append(text)
        try:
            print(text)
        except OSError:
            pass
        if self._log:
            try:
                self._log("BENCH " + text)
            except Exception:                            # noqa: BLE001
                pass

    def posten(self, name, ms, best=None, zusatz=""):
        """Eine Messzeile in einheitlicher Form."""
        zeile = "   %-38s %9.2f ms" % (name, ms)
        if best is not None and best > 0 and ms > best * 1.25:
            # Nur zeigen, wenn er wirklich abweicht - sonst ist es
            # Rauschen in der Ausgabe statt Information.
            zeile += "   (best %.2f)" % best
        if zusatz:
            zeile += "   " + zusatz
        self(zeile)

    def text(self):
        return "\n".join(self.zeilen) + "\n"


# ---------------------------------------------------------------------
# Erzeugte Testdaten - der Grund, warum der Lauf vergleichbar ist
# ---------------------------------------------------------------------
def testbild(w, h):
    """Deterministische BGRA-Pixel mit harten Kanten und Verlaeufen.

    Harte Kanten, weil das Flaechenmittel daran am meisten zu tun hat;
    Verlaeufe, damit zlib beim Cache-Schreiben nicht unrealistisch gut
    komprimiert. Ohne den zweiten Teil waere die Cache-Messung eine
    Messung von "eine Flaeche in einer Farbe".

    GEAENDERT (Build 178). Hier stand eine Schleife ueber jeden
    einzelnen Bildpunkt. Auf dem Geraet gemessen: **25,5 Sekunden**
    fuer 1200x1600 - zwei Drittel der gesamten Laufzeit des Benchs,
    und zwar reine Vorbereitung, bevor die erste Zahl entsteht. Fuer
    ein Werkzeug, das Leute auf ihren Geraeten laufen lassen sollen,
    ist das nicht zumutbar.

    Jetzt werden ACHT Zeilen ehrlich ausgerechnet, und jede Bildzeile
    entsteht daraus mit bytes.translate() - einer Tabelle je Zeile,
    damit nicht einfach dieselbe Zeile wiederholt dasteht.
    translate() laeuft in C; die Python-Schleife geht nur noch ueber
    die HOEHE statt ueber jeden Punkt. Gemessen 30 ms statt 25
    Sekunden.

    DIE ZUSAMMENSETZUNG IST NICHT BELIEBIG. Sie entscheidet ueber
    genau eine Zahl im Bericht: wie lange das Packen einer Miniatur
    dauert. Ein Bild aus einer Farbe waere in Nullkommanichts gepackt,
    reines Rauschen gar nicht. Deshalb halb flaechige Kacheln (wie der
    Hintergrund eines Covers), halb Rauschen und Verlaeufe (wie das
    Motiv). Das ergibt nachgemessen rund 48 % bei Packstufe 1 - und
    damit ungefaehr das, was das Geraet an einem echten Cover gemeldet
    hat. Der erreichte Wert steht im Bericht mit dabei, damit niemand
    ihn glauben muss."""
    basis = []
    for p in range(8):
        z = bytearray()
        s = (p * 2654435761 + 12345) & 0xFFFFFFFF
        for x in range(w):
            s = (1103515245 * s + 12345) & 0x7FFFFFFF
            if ((x >> 5) + p) & 1:
                # Flaechig, mit harter Kante zur Nachbarkachel.
                z.append((60 + p * 13) & 255)
                z.append((90 + p * 7) & 255)
                z.append((120 + p * 3) & 255)
            else:
                z.append((s >> 16) & 255)
                z.append(((x * 5 + p * 97) // 3) & 255)
                z.append(((x * 3) // 2) & 255)
            z.append(0)
        basis.append(bytes(z))
    raus = bytearray(w * h * 4)
    breite = w * 4
    for y in range(h):
        # Je Zeile eine eigene Verschiebung. Sie wandert nicht linear
        # mit y, sonst waeren zwei benachbarte Zeilen fuer zlib fast
        # dasselbe - und genau das soll die Messung nicht sein.
        d = (y * 37 + (y >> 3) * 11) & 255
        tabelle = bytes(((i + d) & 255) for i in range(256))
        raus[y * breite:(y + 1) * breite] = \
            basis[(y * 7 + (y >> 5)) % 8].translate(tabelle)
    return bytes(raus)


def _png_chunk(typ, daten):
    return (struct.pack(">I", len(daten)) + typ + daten
            + struct.pack(">I", zlib.crc32(typ + daten) & 0xFFFFFFFF))


def testbild_png(pix, w, h):
    """Aus denselben Pixeln eine echte PNG-Datei bauen.

    Von Hand, ohne Bibliothek - eine PNG-Datei ist ein Kopf, ein
    zlib-Strom mit einem Filterbyte je Zeile und ein Ende. Das ist
    hier die ganze Kunst und spart, eine feste Bilddatei mit
    auszuliefern. (Und ausgelieferte Dateien, die keine .py sind,
    hatten wir schon einmal: die Installer kopieren nur bestimmte
    Muster, siehe Build 161.)"""
    roh = bytearray()
    for y in range(h):
        roh.append(0)                                    # Filter "None"
        z = y * w * 4
        for x in range(w):
            i = z + x * 4
            # BGRA im Speicher -> RGB in der Datei
            roh.append(pix[i + 2])
            roh.append(pix[i + 1])
            roh.append(pix[i])
    kopf = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", kopf)
            + _png_chunk(b"IDAT", zlib.compress(bytes(roh), 6))
            + _png_chunk(b"IEND", b""))


def testbild_art1(pix, w, h, stufe):
    """Dasselbe im eigenen Format - so liegt eine Miniatur im Cache.

    Die Packstufe wird UEBERGEBEN und kommt aus fe/art.py
    (THUMB_PACKSTUFE). Hier stand bis Build 178 eine feste 6, weil
    das der Vorgabewert von zlib ist - das Frontend packt aber seit
    Build 154 mit Stufe 1. Gemeldet wurden dadurch 1176 ms fuer
    etwas, das in Wirklichkeit rund halb so lange dauert. Eine Zahl,
    die nach Produktionskosten aussah und keine war."""
    return b"ART1" + struct.pack("<HH", w, h) + zlib.compress(pix, stufe)


# ---------------------------------------------------------------------
# Abschnitte
# ---------------------------------------------------------------------
def _kopf(b, fe, A, fm, mister_last=None):
    b("=" * 62)
    b("Dragend Bench %d" % BENCH_VERSION)
    b("=" * 62)
    try:
        build = "?"
        import json
        # Neben frontend.py, nicht darueber: dort liegt sie sowohl im
        # Projektordner als auch nach der Installation unter
        # /media/fat/frontend (siehe Build 161, wo genau diese Datei
        # monatelang gar nicht erst mitkopiert wurde).
        p = os.path.join(os.path.dirname(os.path.abspath(fm.__file__)),
                         "LATEST_BUILD.json")
        with open(p) as f:
            build = json.load(f).get("build_id", "?")
    except Exception:                                    # noqa: BLE001
        build = "?"
    b("Build      : %s" % build)
    b("Zeit       : %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    b("System     : %s %s (%s)" % (platform.system(), platform.release(),
                                   platform.machine()))
    b("Python     : %s" % sys.version.split()[0])
    fbo = getattr(fe, "fb", None)
    if fbo is not None:
        b("Anzeige    : %dx%d, Skala %d"
          % (fbo.width, fbo.height, fm._skala(fbo.width, fbo.height)))
    lib = getattr(A, "_LIB", None)
    b("C-Modul    : %s"
      % ("libdragend Version %s" % A.DRAGEND_LIB_VERSION if lib
         else "NICHT geladen - alles rechnet in Python"))
    b("Verkleinern: %s"
      % ("scharf (nearest)" if A.scharf_verkleinern_an() else "weich (Mittel)"))
    spiele = 0
    systeme = 0
    try:
        for _name, node, _syskey in fe.cats:
            systeme += 1
            spiele += _zaehlen(node)
    except Exception:                                    # noqa: BLE001
        pass
    b("Bestand    : %d Spiele in %d Kategorien" % (spiele, systeme))
    # GEGEN WEN WURDE GEMESSEN (Build 272)
    # ------------------------------------------------------------------
    # Zeichnet MiSTer sein eigenes Menue, laeuft es mit rund 90-100 %
    # Last; liegt unser Bild oben, schlaeft es bei 1-2 % (gemessen in
    # kernel_probe.py, und es ist das Signal aus Build 152). Auf einem
    # Geraet mit ZWEI Kernen ist das der Unterschied zwischen "die
    # Maschine fuer sich" und "die Haelfte davon".
    #
    # Diese Zeile steht hier, weil ein Bericht ohne sie nicht
    # vergleichbar ist - und weil genau dieser Unterschied zwischen
    # den Berichten vom alten und vom neuen Kernel moeglicherweise
    # mitgemessen wurde: auf 5.15 sass das erste F9 aus
    # Frontend.__init__(), auf 6.18 nicht.
    if mister_last is None:
        b("MiSTer     : nicht gemessen - unbekannt, gegen WEN hier "
          "gemessen wird")
    elif mister_last < 25.0:
        b("MiSTer     : schlaeft (%.0f %% Last) - unser Bild liegt oben, "
          "die Maschine gehoert dem Bench" % mister_last)
    else:
        b("MiSTer     : BESCHAEFTIGT (%.0f %% Last) - es zeichnet sein "
          "eigenes Menue und" % mister_last)
        b("             nimmt sich dabei einen Kern. ALLE Zahlen unten "
          "sind dagegen")
        b("             gemessen und nicht mit einem ruhigen Lauf "
          "vergleichbar.")
    # DIE PROFILIERUNG MUSS HIER STEHEN, und zwar laut (Build 224).
    #
    # WAS PASSIERT IST: auf dem Geraet des Nutzers lag seit einer
    # frueheren Fehlersuche die Datei /media/fat/frontend/profile. Damit
    # laeuft um JEDEN Seitenaufbau ein vollstaendiges cProfile, und
    # danach gehen PERF-Zeile, zwoelf PROFILE-Zeilen und die
    # TEXTCACHE-Bilanz EINZELN auf die SD-Karte - achtzehn Dateizugriffe
    # je Scrollschritt. Aufgefallen ist es erst, als Abschnitt J in
    # Build 222 anfing, die Rufer der Dateizugriffe zu nennen.
    #
    # Die Zahlen davor waren dadurch rund doppelt so hoch wie die
    # Wirklichkeit: Spieleliste 97,7 gegen 47,2 ms je Schritt,
    # Hauptseite-Galerie 106,7 gegen 58,3. Mehrere Builds lang wurde an
    # Zehntelmillisekunden gefeilt, waehrend daneben ein Profiler lief.
    #
    # Ein Messgeraet, das seinen eigenen Zustand verschweigt, ist ein
    # schlechtes Messgeraet. Deshalb steht es jetzt im Kopf, mit
    # Ausrufezeichen und mit dem Befehl zum Abstellen daneben.
    # fm ist das Frontend-Modul selbst (dort liegt auch _skala und die
    # LATEST_BUILD.json daneben) - der Schalter wird also direkt dort
    # gefragt, nicht ueber sys.modules und den Klassennamen.
    try:
        _an = bool(fm.profiling_an())
        _flagge = getattr(fm, "PROFILE_FLAG", "?")
    except Exception:                                    # noqa: BLE001
        _an, _flagge = False, "?"
    if _an:
        b("")
        b("!!! ACHTUNG: DIE PROFILIERUNG IST EINGESCHALTET !!!")
        b("    Um jeden Seitenaufbau laeuft ein vollstaendiges cProfile,")
        b("    und jede Messung darunter ist dadurch ZU HOCH - auf dem")
        b("    DE10-Nano gemessen rund um das Doppelte.")
        b("    Abstellen:  rm %s" % _flagge)
        b("    (oder DRAGEND_PROFILE aus der Umgebung nehmen), dann")
        b("    diesen Bench noch einmal laufen lassen.")
    b("")
    b("Die Abschnitte A und B haengen vom Bestand ab und sind deshalb")
    b("JE SPIEL normiert. Abschnitt C rechnet mit einem ERZEUGTEN Bild")
    b("fester Groesse und ist damit zwischen Geraeten direkt")
    b("vergleichbar. Abschnitt D ist es ausdruecklich nicht.")
    return spiele


def _zaehlen(node, tiefe=0):
    """Spiele in einem Kategoriebaum.

    GEAENDERT (Build 178): rechnet jetzt mit der ECHTEN Baumform
    ({"folders": {...}, "items": [...]}, siehe fe/scan.py) statt
    ueber alle Werte zu summieren und dabei zu hoffen. Das alte
    Vorgehen kam zufaellig auf die richtige Zahl - aber daneben stand
    _irgendein_cover() mit derselben Annahme und lag falsch. Eine
    Vermutung, die an einer Stelle aufgeht und an der naechsten nicht,
    ist keine Vermutung, die man stehen lassen sollte.

    Bleibt trotzdem defensiv: der Bench laeuft auf fremden Geraeten,
    und ein unerwarteter Knoten darf ihn nicht umbringen."""
    if tiefe > 6 or not isinstance(node, dict):
        return 0
    try:
        n = sum(1 for e in (node.get("items") or ())
                if isinstance(e, (list, tuple)) and len(e) >= 2
                and e[1] != "folder")
        for unter in (node.get("folders") or {}).values():
            n += _zaehlen(unter, tiefe + 1)
        return n
    except Exception:                                    # noqa: BLE001
        return 0


def _abschnitt_a(b, fe, spiele, startdauer):
    b("")
    b("A  START  (haengt vom Bestand ab)")
    if startdauer is None:
        b("   -- nicht gemessen (Bench ohne Startmessung aufgerufen)")
        return
    b("   %-38s %9.2f ms" % ("Start bis Kategorien bereit",
                             startdauer * 1000.0))
    if spiele > 0:
        b("   %-38s %9.4f ms" % ("davon je Spiel",
                                 startdauer * 1000.0 / spiele))
    else:
        b("   (kein Bestand erkannt - je-Spiel-Wert entfaellt)")
    # WOHIN DIE SEKUNDEN GEHEN (Build 275)
    # ------------------------------------------------------------------
    # NUTZERFRAGE: "eventuell den Startvorgang noch beschleunigen
    # koennen?" Mit einer einzigen Zahl ist das nicht zu beantworten -
    # dieselbe Lage wie bei den ungeklaerten Millisekunden in
    # Abschnitt K vor Build 270.
    #
    # DIE AUFTEILUNG GAB ES SCHON, nur nicht hier: fuenfzehn Marken
    # liegen im Startweg (seit Build 158), geschrieben wurden sie bisher
    # nur ins Protokoll. Jetzt sammelt _startmarke() sie zusaetzlich in
    # einer Liste, und sie stehen in dem Bericht, der verglichen und
    # verschickt wird.
    #
    # JEDE MARKE IST EIN EIGENES STUECK ZEIT (Richtigstellung Build 276)
    # ------------------------------------------------------------------
    # Build 275 hat "davon ..." als UNTERposten gerechnet, also als in
    # der Zeile darueber schon enthalten. Das ist falsch, und der erste
    # Bericht vom Geraet hat es sofort gezeigt:
    #
    #   Framebuffer und Eingaben offen               85 ms     3 %
    #        Metadaten-Vorwaermer angestossen       815 ms    28 %
    #   ...
    #   Summe der Oberposten                        226 ms     8 %
    #   nicht zugeordnet                           2682 ms
    #
    # 815 ms koennen nicht in 85 ms enthalten sein. _startmarke()
    # rechnet "jetzt minus letzte Marke" und setzt die letzte Marke neu
    # - die Stuecke sind also LUECKENLOS HINTEREINANDER und schneiden
    # sich nie. "davon" ist eine Benennung, die sagt, zu welchem
    # Abschnitt ein Schritt gehoert; eine Verschachtelung der ZEIT ist
    # es nicht. Eingerueckt wird weiter, gerechnet wird mit allen.
    #
    # LEHRE: eine Gegenprobe prueft die Rechnung, nicht die Annahme,
    # auf der sie steht. Sie hat hier korrekt "es geht nicht auf"
    # gemeldet - und wer sie nicht liest, haette aus "nicht zugeordnet
    # 2682 ms" geschlossen, der Start bestehe fast nur aus Unbekanntem.
    posten = list(getattr(fe, "_startposten_fertig", None) or ())
    if not posten:
        b("   (keine Aufteilung vorhanden - aeltere Fassung oder der")
        b("    Start lief ohne Marken)")
        return
    b("")
    b("   AUFGETEILT (Build 275/276) - jede Zeile ist ein eigenes")
    b("   Stueck Zeit; 'davon' sagt nur, zu welchem Abschnitt ein")
    b("   Schritt gehoert, und ist NICHT in der Zeile darueber")
    b("   enthalten:")
    for name, dauer in posten:
        unter = name.startswith("davon ")
        anteil = (dauer / startdauer * 100.0) if startdauer > 0 else 0.0
        b("%s%-*s %8.0f ms  %4.0f %%"
          % ("        " if unter else "   ", 33 if unter else 38,
             name[6:] if unter else name, dauer * 1000.0, anteil))
    # Die Gegenprobe auf die eigene Rechnung: ALLE Stuecke zusammen
    # muessen die Startdauer ergeben. Gehen sie nicht auf, fehlt eine
    # Marke - und dann ist genau das die Auskunft (die Lehre aus Build
    # 193, "eine Aufschluesselung, die nicht aufgeht, schickt einen an
    # die falsche Stelle").
    summe = sum(d for _n, d in posten)
    b("   %-38s %8.0f ms  %4.0f %%"
      % ("Summe aller Stuecke", summe * 1000.0,
         (summe / startdauer * 100.0) if startdauer > 0 else 0.0))
    if startdauer - summe > 0.05:
        b("   %-38s %8.0f ms   <- hier fehlt eine Marke"
          % ("nicht zugeordnet", (startdauer - summe) * 1000.0))
    # BUILD 303: HAT DER VORLAUF DER SPIELELISTE GETRAGEN?
    #
    # Die Marke "davon scan_games()" allein sagt es nicht: wird sie
    # klein, kann das am Vorlauf liegen oder an einem warmen
    # Dateisystem. Die dritte Zahl entscheidet es - sie ist die Zeit,
    # die der Hauptfaden am Ende doch noch auf den Faden warten musste.
    # Null heisst: die F9-Frist hat das Einlesen vollstaendig
    # geschluckt. Eine grosse Zahl heisst: es hat NICHT ueberlappt, und
    # dann ist das zu sehen und nicht zu glauben.
    try:
        from fe.scan import vorladen_stand as _vst
        _vg, _vd, _vw = _vst()
        b("")
        b("   VORLAUF DER SPIELELISTE (Build 303)")
        b("   %-38s %s" % ("Ergebnis", _vg))
        b("   %-38s %8.0f ms" % ("Vorlauf gelaufen", _vd * 1000.0))
        b("   %-38s %8.0f ms" % ("davon der Start noch abgewartet",
                                 _vw * 1000.0))
        if _vg == "aus dem Cache vorgeladen":
            b("   -> %.0f der %.0f ms hat die F9-Frist getragen (%.0f %%)"
              % ((_vd - _vw) * 1000.0, _vd * 1000.0,
                 ((_vd - _vw) / _vd * 100.0) if _vd > 0 else 0.0))
    except Exception:                                    # noqa: BLE001
        pass
    # BUILD 408: WORAUS "_partition_core_cats()" BESTEHT. Bench 32
    # nannte 230 ms ohne Aufteilung - der Arcade-Baum kommt aus einem
    # Zwischenspeicher, die uebrigen _-Ordner (_Computer, _Console, ...)
    # werden je Start gelesen.
    try:
        from fe.scan import CORES_ZEITEN as _cz
        b("")
        b("   CORE-ORDNER (Build 408, letzter Aufruf)")
        b("   %-38s %8.0f ms" % ("Arcade-Baum", _cz["arcade"] * 1000.0))
        b("   %-38s %8.0f ms" % ("%d weitere _-Ordner gelesen" % _cz["ordner"],
                                 _cz["uebrige"] * 1000.0))
    except Exception:                                    # noqa: BLE001
        pass
    # BUILD 362: DER STARTWEG BEIM EINSCHALTEN. Der Bench selbst
    # startet von Hand und kann nicht messen, wie lange beim Einschalten
    # das OSD zu sehen war - das hat der Start beim Einschalten in /tmp
    # hinterlegt (fe/startweg.py). Gelesen, nicht gemessen.
    try:
        import fe.startweg as _SW
        for _z in _SW.bench_zeilen(_SW.laden()):
            b(_z)
    except Exception:                                    # noqa: BLE001
        pass


def _groesste_kategorie(fe):
    """(Index, Eintragszahl, Name) der Kategorie mit den meisten
    Eintraegen DIREKT in ihrer Liste - oder (None, 0, "").

    Gezaehlt wird bewusst nur der Wurzelknoten und nicht der ganze
    Baum: gemessen wird ja die Liste, die tatsaechlich auf dem Schirm
    steht. Eine Kategorie mit 5000 Spielen in Unterordnern zeigt an
    der Wurzel vielleicht zwoelf Ordner - und waere damit genauso
    ungeeignet wie eine leere."""
    best_i, best_n, best_name = None, 0, ""
    try:
        for i, eintrag in enumerate(fe.cats):
            name, node = eintrag[0], eintrag[1]
            if not isinstance(node, dict):
                continue
            n = len(node.get("items") or ())
            if n > best_n:
                best_i, best_n, best_name = i, n, name
    except Exception:                                    # noqa: BLE001
        pass
    return best_i, best_n, best_name


def _abschnitt_b(b, fe, S, spiele, A=None):
    """Zeichnen - KALT und WARM getrennt (Build 178).

    Der erste Anlauf hat beides in eine Zahl geworfen, und die war
    dadurch nicht das, was draufstand. Auf dem Geraet des Nutzers kam
    "Spieleliste liste je Schritt 194 ms" heraus, waehrend das Raster
    daneben 72 ms brauchte. Das liest sich wie ein Befund ueber den
    Zeichenweg der Liste - in Wirklichkeit steckte darin, dass jeder
    Schritt ein Cover in voller Groesse NEU RECHNET, weil die
    Miniatur noch nicht vorlag.

    Beides ist echt und beides interessiert:

      KALT  So fuehlt es sich beim ersten Durchblaettern an, bevor
            "Miniaturen vorbereiten" gelaufen ist.
      WARM  Derselbe Weg noch einmal ueber dieselben Spiele, jetzt
            mit vorliegenden Miniaturen. DAS ist die Zahl ueber den
            Zeichenweg.

    Und noch eine ehrliche Einschraenkung, die in den Bericht gehoert:
    hier wird in einer engen Schleife gezeichnet. Beim echten
    Scrollen laesst das Frontend die Boxart-Spalte aus, sobald schnell
    geblaettert wird (Build 76) - das greift hier nicht. Die
    Kalt-Zahl ist damit die OBERGRENZE, nicht der Alltag.

    WELCHE KATEGORIE GEMESSEN WIRD (Build 179). Das stand hier
    nirgends - und war deshalb ein Zufall: der Zeiger blieb einfach
    dort stehen, wo die Schleife ueber die Hauptseite ihn liegen
    gelassen hatte. Auf dem Geraet des Nutzers war das im ersten Lauf
    PlayStation, im zweiten Super Game Boy. Seine Rueckmeldung:

        "der bench landet immer im supergameboy dann passiert nichts
         mehr, es werden keine covers gescrollt nichts. der erste
         bench landete im playstation, dort scrollte er dann weiter"

    Genau so ist es: eine Kategorie mit einem einzigen Eintrag laesst
    item_i durch die Modulo-Rechnung auf 0 stehen, das Bild aendert
    sich nie, und gemessen wird ein Standbild. Damit erklaeren sich
    auch die drei Zahlen 52.98 / 52.97 / 52.99 aus jenem Lauf - drei
    voellig verschiedene Zeichenwege, identisch auf die Hundertstel,
    weil keiner von ihnen etwas zu tun hatte.

    Und es macht den ganzen Abschnitt unvergleichbar: zwei Geraete
    haetten in verschiedenen Kategorien gemessen, ohne dass es
    irgendwo gestanden haette. Jetzt wird die groesste Kategorie
    bewusst gewaehlt, und ihr Name und ihre Eintragszahl stehen im
    Bericht."""
    b("")
    b("B  ZEICHNEN  (%d Schritte je Ansicht, Bestand des Geraets)"
      % SCHRITTE)
    b("   kalt  = Miniatur muss erst gerechnet werden")
    b("   Karte = Miniatur liegt auf der Karte, aber nicht im RAM")
    b("   warm  = sie liegt im RAM")
    b("   (beim echten Scrollen laesst das Frontend die Boxart-Spalte")
    b("    aus, sobald schnell geblaettert wird - kalt ist die")
    b("    Obergrenze, nicht der Alltag)")
    # EHRLICHKEIT UEBER DIE EIGENE MESSUNG (Build 218): diese Zahlen
    # kommen aus fe.draw(), und das ist fuer die LISTE der volle
    # Neuaufbau - ihr leichter Pfad (_draw_navigate_items) wird von
    # draw() nie gerufen. Die Reihe bleibt absichtlich so, damit sie mit
    # allen Laeufen seit Build 177 vergleichbar bleibt; wer den echten
    # Schritt sehen will, liest Abschnitt J.
    b("   HINWEIS: fuer die LISTE ist das der volle Neuaufbau (so wie")
    b("   nach dem Stillstand). Den leichten Schritt, der beim Scrollen")
    b("   laeuft, misst Abschnitt J.")
    fbo = fe.fb
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen gefunden")
    else:
        b("   gemessen in: %s (%d Eintraege in der Liste)"
          % (kat_name, kat_n))
        if kat_n < 20:
            b("   ACHTUNG: das ist WENIG. Die Zahlen der Spieleliste")
            b("   sagen bei so kurzer Liste kaum etwas aus.")
    for seite, name in ((0, "Hauptseite"), (1, "Spieleliste")):
        fe.page = seite
        if seite == 1 and kat_i is not None:
            # NICHT dort messen, wo die Hauptseiten-Schleife den
            # Zeiger zufaellig liegen gelassen hat - siehe oben.
            fe.cat_i = kat_i
            fe.nav_path = []
        for ansicht in ansichten_der_seite(S, seite):
            try:
                _wirklich = ansicht_einstellen(fe, seite, ansicht)
            except Exception:                            # noqa: BLE001
                continue
            if _wirklich != ansicht:
                b("   %-12s %-10s -- auf diesem Bild nicht zu haben"
                  " (gezeigt wuerde: %s)" % (name, ansicht, _wirklich))
                continue

            def _voll():
                # Erzwungen, damit nicht der schnelle Pfad gemessen
                # wird und trotzdem "voller Aufbau" darueber steht.
                fe._force_full_redraw = True
                fbo.mark_full_redraw()
                fe.draw()

            def _durchlauf():
                # Immer am selben Punkt anfangen - sonst laeuft der
                # warme Durchgang ueber ANDERE Spiele als der kalte,
                # und der Vergleich der beiden Zahlen waere wertlos.
                if seite == 0:
                    fe.cat_i = 0
                else:
                    fe.item_i = 0
                for _ in range(SCHRITTE):
                    if seite == 0:
                        fe.cat_i = (fe.cat_i + 1) % max(1, len(fe.cats))
                    else:
                        # Umlaufen statt hochzaehlen: bei einer kurzen
                        # Liste liefe der Zeiger sonst ueber das Ende
                        # hinaus, und gemessen wuerde nicht mehr das
                        # Scrollen, sondern das Abfangen.
                        try:
                            n = len(fe._display_items())
                        except Exception:                # noqa: BLE001
                            n = 0
                        fe.item_i = (fe.item_i + 1) % max(1, n)
                    fe.draw()

            try:
                ms, best = messen(_voll, WDH_TEUER)
                b.posten("%s %-8s voller Aufbau" % (name, ansicht), ms, best)
            except Exception as e:                       # noqa: BLE001
                b("   %-38s FEHLER %s" % ("%s %s voll" % (name, ansicht), e))
                continue

            try:
                # WORAUS BESTEHT DER KALTE FALL? (Build 242)
                #
                # Im Bericht vom 04.10. steht "Spieleliste liste je
                # Schritt kalt 296,82 ms" - der groesste Einzelwert des
                # ganzen Berichts. Was darin steckt, stand bisher
                # nirgends, und zusammengerechnet aus Abschnitt C und D
                # kam ich auf 180 ms: Dekodieren rund 70, Verkleinern
                # mit Flaechenmittel rund 110. Die restlichen 116 ms
                # waren geraten, und geraten ist hier zuwenig: davon
                # haengt ab, ob die naechste Arbeit am Dekodierer oder
                # am Verkleinerer ansetzt.
                #
                # Gemessen wird im KALTEN Durchlauf selbst, nicht an
                # einem erzeugten Bild - es sind die echten Dateien
                # dieses Geraets, in den echten Kastengroessen.
                # DER REST WIRD WEITER AUFGETEILT (Build 245). Im
                # Bericht vom 04.10. steht der kalte Schritt der
                # Spieleliste mit 309,54 ms, davon dekodieren 88,9 und
                # verkleinern 47,0 - und "Rest 173,6 ms". Der Rest ist
                # damit der groesste unbenannte Posten des ganzen
                # Berichts, groesser als die beiden benannten zusammen.
                #
                # WAS DARIN STECKEN KANN, und das ist keine Vermutung,
                # sondern aus Abschnitt C ablesbar: dort kostet
                # "Miniatur packen und schreiben" 741 ms und "Miniatur
                # lesen und entpacken" 97 ms. Geschrieben wird in einem
                # eigenen Thread je Cover (_thumb_cache_put_async), und
                # dieses Geraet hat zwei Kerne - die Zeit taucht also
                # NICHT als Aufruf im Zeichenweg auf, sondern als
                # Rechenzeit, die der Zeichenschleife gleichzeitig
                # fehlt. Genau so sieht ein unbenannter Rest aus.
                #
                # Gezaehlt wird deshalb beides: das Nachsehen auf der
                # Karte (laeuft im Zeichenweg) und das Wegschreiben
                # (laeuft daneben). Das Wegschreiben wird ausdruecklich
                # NICHT vom Schritt abgezogen - es liegt parallel, und
                # eine Zahl, die man abziehen darf, ist es nicht.
                _kalt_konto = {"lesen": [0, 0.0], "klein": [0, 0.0],
                               "holen": [0, 0.0]}
                # Aus Threads geschrieben: angehaengt statt addiert.
                # list.append ist unteilbar, "+=" auf ein Listenfeld
                # nicht - bei 60 Threads geht sonst gelegentlich eine
                # Messung verloren, und zwar lautlos.
                _kalt_put = []
                _kalt_echt = []
                if A is not None:
                    _echt_put = getattr(A, "_thumb_cache_put", None)
                    if _echt_put is not None:
                        _kalt_echt.append(("_thumb_cache_put", _echt_put))

                        def _h_put(*a, **k):
                            t0 = time.monotonic()
                            try:
                                return _echt_put(*a, **k)
                            finally:
                                _kalt_put.append(time.monotonic() - t0)

                        A._thumb_cache_put = _h_put
                    for _n, _schl in (("original_lesen", "lesen"),
                                      ("_verkleinern", "klein"),
                                      ("_thumb_cache_get", "holen")):
                        _e = getattr(A, _n, None)
                        if _e is None:
                            continue
                        _kalt_echt.append((_n, _e))

                        def _h_kalt(echt=_e, schl=_schl):
                            def haken(*a, **k):
                                t0 = time.monotonic()
                                try:
                                    return echt(*a, **k)
                                finally:
                                    _kalt_konto[schl][0] += 1
                                    _kalt_konto[schl][1] += (
                                        time.monotonic() - t0)
                            return haken

                        setattr(A, _n, _h_kalt())
                try:
                    kalt, _ = messen(_durchlauf, 1)
                finally:
                    for _n, _e in _kalt_echt:
                        setattr(A, _n, _e)
                # Die Miniaturen werden im Hintergrund weggeschrieben
                # (_thumb_cache_put_async). Ohne diese Pause waere der
                # warme Durchgang teils noch ein kalter, und zwar je
                # nach Geraet unterschiedlich weit - also nicht
                # vergleichbar.
                time.sleep(1.0)
                # DER DRITTE ZUSTAND (Build 188). Zwischen "muss
                # gerechnet werden" und "liegt im RAM" liegt der Fall,
                # der beim Scrollen durch eine grosse Sammlung der
                # HAEUFIGSTE ist: die Miniatur liegt auf der Karte,
                # aber nicht mehr im Speicher - verdraengt, oder das
                # Frontend wurde neu gestartet. Der Weg dorthin ist
                # Lesen, Entpacken und Eintragen, und der stand bisher
                # in keiner Zahl. Genau dieser Zustand entscheidet
                # aber, wie sich das Geraet im Alltag anfuehlt.
                karte = None
                if A is not None:
                    try:
                        A.ART.ram_leeren()
                        karte, _ = messen(_durchlauf, 1)
                    except Exception:                    # noqa: BLE001
                        karte = None
                warm, _ = messen(_durchlauf, 1)
                b.posten("%s %-8s je Schritt kalt" % (name, ansicht),
                         kalt / SCHRITTE)
                _kl = _kalt_konto["lesen"]
                _kk = _kalt_konto["klein"]
                _kh = _kalt_konto["holen"]
                if _kl[0] or _kk[0]:
                    b("      davon dekodieren %5.1f ms (%d x),"
                      " verkleinern %5.1f ms (%d x), Rest %5.1f ms"
                      % (_kl[1] * 1000.0 / SCHRITTE, _kl[0],
                         _kk[1] * 1000.0 / SCHRITTE, _kk[0],
                         max(0.0, (kalt - (_kl[1] + _kk[1]) * 1000.0)
                             / SCHRITTE)))
                    if _kh[0]:
                        b("      davon im Rest: auf der Karte nachsehen"
                          " %5.1f ms (%d x)"
                          % (_kh[1] * 1000.0 / SCHRITTE, _kh[0]))
                    if _kalt_put:
                        _ps = sum(_kalt_put)
                        b("      DANEBEN (Schreib-Warteschlange, nicht"
                          " im Schritt enthalten):")
                        b("        Miniaturen packen und schreiben"
                          " %5.1f ms (%d x)"
                          % (_ps * 1000.0 / SCHRITTE, len(_kalt_put)))
                        b("        Das ist Rechenzeit, die der"
                          " Zeichenschleife gleichzeitig fehlt. Sie")
                        b("        gehoert NICHT abgezogen - sie"
                          " erklaert den Rest, sie ist nicht er.")
                        # Build 247: seit die Schlange da ist, laeuft
                        # das in EINEM Faden statt in einem je Cover.
                        # Die Zahl, die das belegt, ist nicht die Zeit
                        # (die bleibt dieselbe Summe), sondern ob die
                        # Schlange mitkommt. 'verworfen' ist der Wert,
                        # auf den es ankommt: steht er hoch, ist die
                        # Karte langsamer als das Scrollen, und dann
                        # werden Cover spaeter noch einmal gerechnet.
                        _st = getattr(A, "thumb_schreib_stand", None)
                        if _st is not None:
                            try:
                                _w, _wb, _er, _vw = _st()
                                b("        Schlange: %d wartend"
                                  " (%.1f MB), %d erledigt,"
                                  " %d verworfen"
                                  % (_w, _wb / 1048576.0, _er, _vw))
                                # BUILD 293: getrennt ausgewiesen, und
                                # zwar bewusst NICHT bei 'verworfen'.
                                # Ein zusammengefasster Auftrag ist
                                # gespartes Packen - wer ihn zu den
                                # Verlusten zaehlt, liest die Lage
                                # schlechter, als sie ist. Mit
                                # getattr, damit eine aeltere
                                # fe/art.py den Bench nicht umbringt.
                                _zu = getattr(A, "thumb_schreib_zusatz",
                                              None)
                                if _zu is not None:
                                    _dp = _zu()[0]
                                    b("        davon %d mal denselben"
                                      " Auftrag zusammengefasst"
                                      " (gespartes Packen,"
                                      " kein Verlust)" % _dp)
                                b("        Abgearbeitet wird der"
                                  " NEUESTE zuerst (Build 293) - wer"
                                  " eben zu")
                                b("        sehen war, wird eher wieder"
                                  " gebraucht. EIN Arbeitsfaden,")
                                b("        vorher einer JE COVER, und"
                                  " das hat auf zwei Kernen")
                                b("        beide belegt (Build 247).")
                            except Exception:            # noqa: BLE001
                                pass
                if karte is not None:
                    zus = ""
                    if warm > 0 and karte / warm >= 1.2:
                        zus = "(%.1fx teurer als warm)" % (karte / warm)
                    b.posten("%s %-8s je Schritt Karte" % (name, ansicht),
                             karte / SCHRITTE, None, zus)
                # Den Faktor nur nennen, wenn es wirklich einen gibt.
                # Sonst stuende bei jedem Eintrag "(1x billiger)" -
                # eine Aussage, die keine ist, und bei Rauschen sogar
                # eine falsche.
                zusatz = ""
                if warm > 0 and kalt / warm >= 1.2:
                    zusatz = "(%.1fx billiger als kalt)" % (kalt / warm)
                elif warm > 0 and kalt / warm <= 0.83:
                    zusatz = "(warm LANGSAMER - im Rauschen)"
                b.posten("%s %-8s je Schritt warm" % (name, ansicht),
                         warm / SCHRITTE, None, zusatz)
            except Exception as e:                       # noqa: BLE001
                b("   %-38s FEHLER %s"
                  % ("%s %s Schritt" % (name, ansicht), e))
    # Der reine Bildtransport, ohne alles davor. Die Zahl, gegen die
    # jede Zeichenoptimierung sich messen lassen muss - schneller als
    # das geht nicht.
    #
    # ZWEIMAL, und das ist der Punkt (Build 179): einmal ohne das
    # Warten auf den Bildaufbau, einmal mit. Die Werte oben sind alle
    # ohne gemessen, sonst raste jede Zahl auf ein Vielfaches der
    # Bildperiode ein und man saehe nur noch die Bildwiederholrate.
    # Was das Warten kostet, gehoert trotzdem in den Bericht - es ist
    # ja echte Wartezeit, nur eben keine Rechenzeit.
    try:
        ohne, best = messen(lambda: fbo.flip(skip_vsync=True), WDH_TEUER)
        b.posten("Voller Flip ohne Vsync (%.1f MB)"
                 % (fbo.size / 1048576.0), ohne, best)
        mit, _ = messen(lambda: fbo.flip(skip_vsync=False), WDH_TEUER)
        # GENAUER BENANNT (Build 249): das ist der SCHLECHTESTE Fall,
        # nicht "das Warten". Ein voller Flip dauert hier knapp eine
        # Bildperiode; danach ist der Bildwechsel gerade vorbei, und es
        # wird fast ein ganzes Bild gewartet. Abschnitt H.3 misst
        # denselben Vorgang mit verteilter Phase und nennt deshalb eine
        # kleinere Zahl - beide sind richtig, und der Bericht hat sich
        # vor Build 249 an dieser Stelle selbst widersprochen.
        b.posten("Voller Flip mit Vsync", mit, None,
                 "Warten im schlechtesten Fall %.1f ms (siehe H.3)"
                 % max(0.0, mit - ohne))
        # BUILD 205: derselbe Transport, aber als BAND - und zwar in
        # Millisekunden JE MEGABYTE, damit beide vergleichbar sind.
        #
        # DIE FRAGE, UND WARUM SIE HIER STEHT. Im Profillauf des Nutzers
        # kostete ein Schritt in der Rasteransicht 68 ms, davon 45 im
        # Flippen: zwei Baender mit zusammen 385 Bildzeilen, also rund
        # 2,8 MB, mit 28 ms reiner Kopierzeit. Mit der Rate des vollen
        # Flips (7,9 MB in 12,6 ms) waeren das 4,5 ms gewesen -
        # sechsmal weniger. Entweder ist eine Teilkopie je Byte
        # tatsaechlich viel teurer als eine ganze, oder eine meiner
        # Annahmen stimmt nicht.
        #
        # Eine Erklaerung habe ich schon widerlegt: flip_rows() legt mit
        # "self.buf[off:end]" eine Zwischenkopie an, flip() nicht. Auf
        # dem Entwicklungsrechner kostet das nichts (Faktor 1,00-1,05
        # gemessen) - dort ist mm aber ein bytearray und kein mmap auf
        # ungepufferten Bildspeicher. Genau deshalb muss es das Geraet
        # beantworten und nicht ich.
        #
        # Wenn ein Band je Megabyte deutlich teurer ist als ein
        # Vollbild, betrifft das JEDEN leichten Zeichenweg im Frontend -
        # dann waere das die wichtigste Zahl im ganzen Bericht.
        try:
            hoehe = max(1, min(fbo.height // 3, fbo.height))
            mb_band = (hoehe * fbo.stride) / 1048576.0
            mb_voll = fbo.size / 1048576.0
            band, b_best = messen(
                lambda: fbo.flip_rows(0, hoehe, skip_vsync=True),
                WDH_TEUER)
            b.posten("Band-Flip ohne Vsync (%.1f MB)" % mb_band,
                     band, b_best)
            # BUILD 206: der direkte A/B-Vergleich, damit der Gewinn
            # belegt ist und nicht gerechnet. Links der alte Weg mit
            # Zwischenkopie, rechts der neue ueber memoryview - dieselbe
            # Datenmenge, derselbe Lauf, dieselbe Maschine.
            try:
                _off = 0
                _ende = hoehe * fbo.stride

                def _alt():
                    fbo.mm[_off:_ende] = fbo.buf[_off:_ende]

                alt_ms, alt_best = messen(_alt, WDH_TEUER)
                b.posten("  derselbe Streifen auf dem alten Weg",
                         alt_ms, alt_best)
                if band > 0:
                    b("   MEMORYVIEW   : spart %.1f ms auf %.1f MB "
                      "(Faktor %.1f)"
                      % (max(0.0, alt_ms - band), mb_band,
                         alt_ms / band if band else 0))
            except Exception as e:                       # noqa: BLE001
                b("   Vergleich alt/neu: nicht messbar (%s)" % e)
            if ohne > 0 and mb_band > 0 and mb_voll > 0:
                r_voll = ohne / mb_voll
                r_band = band / mb_band
                b("   JE MEGABYTE : Vollbild %.2f ms, Band %.2f ms"
                  % (r_voll, r_band))
                if r_band > r_voll * 1.5:
                    b("                 -> ein Band ist je Byte %.1fmal"
                      % (r_band / r_voll))
                    b("                    teurer. Das betrifft JEDEN")
                    b("                    leichten Zeichenweg.")
                elif r_band < r_voll * 0.67:
                    b("                 -> ein Band ist sogar billiger")
                    b("                    je Byte. Dann liegen die")
                    b("                    45 ms aus dem Profil woanders.")
                else:
                    b("                 -> gleich teuer je Byte. Die")
                    b("                    Teilkopie ist also nicht das")
                    b("                    Problem.")
        except Exception as e:                           # noqa: BLE001
            b("   Band-Flip: nicht messbar (%s)" % e)
    except Exception as e:                               # noqa: BLE001
        b("   Voller Flip: FEHLER %s" % e)


def _abschnitt_c(b, A):
    b("")
    b("C  BILDKETTE  (erzeugtes Bild %dx%d - VERGLEICHBAR)"
      % (QUELL_B, QUELL_H))
    t = time.monotonic()
    pix = testbild(QUELL_B, QUELL_H)
    b("   (Testbild in %.0f ms erzeugt, %.1f MB)"
      % ((time.monotonic() - t) * 1000.0, len(pix) / 1048576.0))

    for kb, kh, was in ((ZIEL_B, ZIEL_H, "Boxart-Spalte 1080p"),
                        (KLEIN_B, KLEIN_H, "Rasterkachel 1080p")):
        b("   -> %dx%d  (%s)" % (kb, kh, was))
        ms, best = messen(
            lambda: A._verkleinern_flaechenmittel(pix, QUELL_B, QUELL_H,
                                                  kb, kh), WDH_TEUER)
        b.posten("Flaechenmittel (C, wenn geladen)", ms, best)
        ms, best = messen(
            lambda: A._verkleinern_nearest(pix, QUELL_B, QUELL_H, kb, kh),
            WDH_TEUER)
        b.posten("Nearest (C, wenn geladen)", ms, best)
    # Python als Vergleichswert - das ist die Zahl, gegen die der
    # Gewinn des C-Moduls behauptet wird. Nur am kleinen Kasten: in
    # Python kostet der grosse auf dem Geraet Sekunden, und der
    # Faktor ist derselbe.
    if A._LIB is not None:
        ms_py, _ = messen(
            lambda: A._verkleinern_flaechenmittel_py(
                pix, QUELL_B, QUELL_H, KLEIN_B, KLEIN_H), 1)
        ms_c, _ = messen(
            lambda: A._verkleinern_flaechenmittel(
                pix, QUELL_B, QUELL_H, KLEIN_B, KLEIN_H), WDH_TEUER)
        b.posten("Dasselbe in Python (zum Vergleich)", ms_py, None,
                 "Faktor %.0f" % (ms_py / ms_c) if ms_c > 0 else "")

    # Build 352: der Wirbel der Zeitmaschine (c/dragend.c, ab Fassung
    # 9). In einen EIGENEN Puffer, nicht auf den Schirm - gemessen wird
    # das Rechnen, das Bild sieht niemand. Das erste Bild baut die
    # Tabelle und steht deshalb getrennt da.
    if getattr(A, "wirbel_da", lambda: False)():
        _wb, _wh = 1280, 720
        _puf = bytearray(_wb * _wh * 4)
        try:
            t = time.monotonic()
            A.wirbel_zeichnen(_puf, _wb * 4, _wb, _wh, 0, 0)
            _erst = (time.monotonic() - t) * 1000.0
            ms, best = messen(
                lambda: A.wirbel_zeichnen(_puf, _wb * 4, _wb, _wh, 500, 0),
                WDH_BILLIG)
            b.posten("Zeitreise-Wirbel 1280x720 je Bild (C)", ms, best,
                     "erstes Bild mit Tabelle %.0f ms" % _erst)
        finally:
            A.wirbel_freigeben()
    else:
        b("   Zeitreise-Wirbel: kein C (Fassung 9 fehlt) - die Zeitreise "
          "zeigt den Ringtunnel aus Python")

    # Der Cache-Weg: schreiben und lesen, so wie eine Miniatur
    # tatsaechlich abgelegt wird. In einem TEMPORAEREN Ordner.
    klein = A._verkleinern(pix, QUELL_B, QUELL_H, ZIEL_B, ZIEL_H)
    ordner = tempfile.mkdtemp(prefix="dragend_bench_")
    try:
        datei = os.path.join(ordner, "probe.art")
        roh = bytes(klein)

        stufe = getattr(A, "THUMB_PACKSTUFE", 1)

        def _schreiben():
            with open(datei, "wb") as f:
                f.write(testbild_art1(roh, ZIEL_B, ZIEL_H, stufe))
        ms, best = messen(_schreiben, WDH_TEUER)
        groesse = os.path.getsize(datei)
        # Das Packverhaeltnis steht bewusst mit dabei: wie lange das
        # Packen dauert, haengt am Bildinhalt, und so muss niemand
        # glauben, dass das Testbild sich wie ein echtes Cover
        # verhaelt - er sieht es.
        b.posten("Miniatur packen und schreiben", ms, best,
                 "%d KB aus %d KB (%.0f %%), Packstufe %d"
                 % (groesse // 1024, len(roh) // 1024,
                    100.0 * groesse / max(1, len(roh)), stufe))

        def _lesen():
            with open(datei, "rb") as f:
                d = f.read()
            zlib.decompress(d[8:])
        ms, best = messen(_lesen, WDH_BILLIG)
        b.posten("Miniatur lesen und entpacken", ms, best)

        # PNG dekodieren - der Weg fuer eigene Cover im PNG-Format.
        # Das Bild wird hier erzeugt, also auch das vergleichbar.
        png = testbild_png(pix, QUELL_B, QUELL_H)
        pdatei = os.path.join(ordner, "probe.png")
        with open(pdatei, "wb") as f:
            f.write(png)
        ms, best = messen(lambda: A.original_lesen(pdatei, ZIEL_B, ZIEL_H),
                          WDH_TEUER)
        b.posten("PNG lesen und dekodieren", ms, best,
                 "%d KB" % (len(png) // 1024))
    finally:
        shutil.rmtree(ordner, ignore_errors=True)


def _abschnitt_d(b, fe, A):
    b("")
    b("D  ECHTE DATEI VON DER KARTE  (NICHT vergleichbar)")
    b("   Haengt an genau dieser Datei - Groesse, Format, wo sie auf")
    b("   der Karte liegt. Steht hier, weil der Unterschied zwischen")
    b("   C und D selbst eine Auskunft ist.")
    pfad = _irgendein_cover(fe, A)
    if not pfad:
        b("   -- kein Cover gefunden, uebersprungen")
        return
    try:
        groesse = os.path.getsize(pfad)
    except OSError:
        b("   -- Cover nicht lesbar, uebersprungen")
        return
    b("   Datei      : %s (%d KB)"
      % (os.path.basename(pfad), groesse // 1024))
    ms, best = messen(lambda: A.original_lesen(pfad, ZIEL_B, ZIEL_H),
                      WDH_TEUER)
    b.posten("lesen und dekodieren (auf Kastenmass)", ms, best)
    ms, best = messen(lambda: A.original_lesen(pfad, 0, 0), WDH_TEUER)
    b.posten("lesen und dekodieren (volle Groesse)", ms, best)


class _KeinVergleich(Exception):
    """Kein Vergleichswert zu holen - siehe _abschnitt_e().

    Eine eigene Ausnahme und kein return: der Abschnitt hat einen
    except-Zweig, der "uebersprungen" meldet und den Rest des Berichts
    stehen laesst, und genau dort soll dieser Fall landen."""


def _abschnitt_e(b, fe):
    """Lohnt Scroll-Blitting auf der Hauptseite - AUF DIESEM GERAET?

    DIE FRAGE, UND WARUM SIE UEBERHAUPT NOCH EINMAL GESTELLT WIRD.

    Rollt beim Scrollen im Hauptmenue die Liste weiter, gibt es keinen
    leichten Zeichenweg: es laeuft ein voller Aufbau. Im Log des Nutzers
    kostet das "rows=77", also 77 ms fuer zwoelf Zeilen Text.

    Die naheliegende Abhilfe waere, den schon gezeichneten Block im
    Speicher um eine Zeile zu verschieben und nur die neu freigewordene
    Zeile zu setzen. Genau das gab es schon einmal (Build 96) und wurde
    wieder entfernt (Build 102), mit Messwerten:

        CRT  320x240    0.50 ms voll -> 0.65 ms geblittet
        720p 1280x720   1.25 ms voll -> 1.63 ms geblittet
        HDMI 1920x1080  2.04 ms voll -> 2.84 ms geblittet

    Es kostete in jeder Aufloesung. Der Kommentar an der Fundstelle sagt
    ausdruecklich, dass das festgehalten wurde, damit niemand dieselbe
    Idee ein zweites Mal baut - und daran halte ich mich.

    ABER: "2.04 ms voll" ist ein Wert vom Entwicklungsrechner. Auf dem
    Geraet des Nutzers kostet derselbe Aufbau 77 ms. Das Verhaeltnis
    zwischen Schrift setzen und Speicher schieben ist auf einer schwachen
    ARM-CPU ein voellig anderes als auf einem PC - dort ist Text billig
    und die Kopie teuer, hier umgekehrt. Ein Schluss, der auf dem einen
    Rechner richtig ist, kann auf dem anderen falsch sein.

    Deshalb wird hier NICHT das Feature nachgebaut, sondern es werden
    seine ZUTATEN gemessen, jede einzeln und jede so einfach, dass an
    ihrer Richtigkeit nichts zu deuten ist:

        - was ein voller Aufbau der Hauptseite kostet,
        - was das Verschieben des Listenblocks kostet,
        - was EINE Kategoriezeile kostet.

    Die Entscheidung folgt dann aus der Rechnung, nicht aus einer
    Vermutung. Gezeichnet wird nur in den Puffer, nie auf den Schirm."""
    b("")
    b("E  SCROLL-BLITTING IM HAUPTMENUE: LOHNT ES HIER?")
    b("   Gemessen werden die Zutaten, nicht das Feature. Siehe den")
    b("   Kommentar im Quelltext: dieselbe Idee war schon einmal")
    b("   gebaut und wurde als Verlust entfernt - allerdings mit")
    b("   Messwerten vom Entwicklungsrechner.")
    fb = getattr(fe, "fb", None)
    if fb is None:
        b("   -- kein Bildspeicher, uebersprungen")
        return
    try:
        L = fe.layout_cats()
    except Exception as e:                               # noqa: BLE001
        b("   -- Layout nicht ermittelbar (%s), uebersprungen" % e)
        return
    visible = int(L.get("visible") or 0)
    rowh = int(L.get("rowh") or 0)
    y0 = int(L.get("y0") or 0)
    if visible < 3 or rowh < 2:
        b("   -- Liste zu kurz fuer eine Aussage, uebersprungen")
        return
    stride = fb.stride
    hoehe = min(visible * rowh, max(0, fb.height - y0))
    if hoehe <= rowh:
        b("   -- Listenbereich zu klein, uebersprungen")
        return
    b("   Liste      : %d Zeilen a %d Punkte, Block %d Zeilen hoch"
      % (visible, rowh, hoehe))

    try:
        ms_voll, best_voll = messen(lambda: fe.draw_page_cats(flip=False))
        b.posten("voller Aufbau der Hauptseite", ms_voll, best_voll)

        # Der Block um genau eine Zeile nach oben. Eine einzige
        # Schnittzuweisung - mehr ist ein Verschieben nicht.
        a = y0 * stride
        e = (y0 + hoehe - rowh) * stride
        q0 = a + rowh * stride
        q1 = e + rowh * stride
        if q1 > len(fb.buf):
            b("   -- Block passt nicht, Verschieben uebersprungen")
            return

        def schieben():
            fb.buf[a:e] = fb.buf[q0:q1]

        ms_schieb, best_schieb = messen(schieben)
        b.posten("Listenblock um eine Zeile verschieben",
                 ms_schieb, best_schieb)

        maxc = max(4, (int(L.get("list_right") or 0) - int(L.get("ox") or 0))
                   // (8 * int(L.get("s") or 1)))

        def eine_zeile():
            fe._draw_cat_row(fe.cat_scroll, 0, L, maxc)

        ms_zeile, best_zeile = messen(eine_zeile)
        b.posten("eine Kategoriezeile zeichnen", ms_zeile, best_zeile)

        # DER VERGLEICHSWERT WAR FALSCH GEWAEHLT, und der Fehler ist
        # meiner (bemerkt beim Nachrechnen des Laufs vom 28.09.2026).
        #
        # Verglichen wurde gegen den VOLLEN Aufbau (dort 83,1 ms). Beim
        # gehaltenen Scrollen laeuft aber nicht der volle Aufbau, sondern
        # der schnelle Pfad - und der stand im selben Bericht, in
        # Abschnitt B, mit 59,7 ms. Die Ersparnis war damit um 23 ms zu
        # gross angegeben, und aus Faktor 1,5 wurde Faktor 2,1.
        #
        # Es bleibt ein Gewinn, aber die richtige Zahl entscheidet, ob er
        # den Umbau wert ist. Deshalb wird der schnelle Pfad jetzt selbst
        # gemessen - EIN Schritt, so wie er beim Scrollen anfaellt.
        # DIESER BLOCK IST BEIM ERSTEN LAUF AUF DEM GERAET GESTORBEN,
        # und der Fehler war meiner: "nicht messbar (IndexError: list
        # index out of range), uebersprungen" - und damit war das
        # ERGEBNIS des ganzen Abschnitts weg, obwohl alle drei Zutaten
        # darueber sauber gemessen waren.
        #
        # Die Ursache: draw() zeichnet die Seite, die gerade eingestellt
        # ist. Abschnitt B laeuft VOR diesem hier und laesst fe.page auf
        # 1 stehen, dazu einen item_i, der zu einer anderen Kategorie
        # gehoerte. draw() ist dann in der Spieleliste gelandet und dort
        # ueber das Ende gelaufen.
        #
        # Die Lehre steht schon zweimal in diesem Modul: ein Abschnitt
        # darf sich NICHT darauf verlassen, in welchem Zustand der
        # vorige ihn zuruecklaesst (siehe _groesste_kategorie() in
        # Abschnitt B, Build 178). Also selbst einstellen - und
        # hinterher zuruecksetzen, damit der naechste Abschnitt es
        # ebenso vorfindet wie erwartet.
        _alte_seite = getattr(fe, "page", 0)
        _alter_cat = getattr(fe, "cat_i", 0)
        fe.page = 0
        if not getattr(fe, "cats", None):
            b("   -- keine Kategorien, Schritt-Vergleich uebersprungen")
            raise _KeinVergleich()
        fe.cat_i = min(_alter_cat, len(fe.cats) - 1)

        # DER VERGLEICH WAR NOCH IMMER SCHIEF, und das hat der Lauf vom
        # 28.09. selbst gezeigt: "EIN Schritt, schneller Pfad = 123,06
        # ms" bei einem VOLLEN Aufbau von 80,95 ms. Ein Schritt kann
        # nicht teurer sein als der ganze Neuaufbau. Zwei Fehler steckten
        # darin:
        #
        #   1. fe.draw() ruft den leichten Pfad der Hauptseite GAR NICHT
        #      (_draw_navigate_cats haengt an run(), nicht an draw()) -
        #      gemessen wurde also wieder der volle Aufbau.
        #   2. Dazu kamen ein Vollbild-Flip und die Hausarbeit, waehrend
        #      auf der anderen Seite der Rechnung (verschieben + zwei
        #      Zeilen) NUR in den Puffer gezeichnet wird.
        #
        # Jetzt der leichte Pfad, und beide Seiten OHNE Flip: dessen Zeit
        # ist in _perf_flip ausgewiesen und wird abgezogen. Damit stehen
        # links und rechts dieselbe Sorte Arbeit.
        _fenster_e = max(2, min(int(getattr(fe, "cats_visible", 0) or 0) - 2,
                                len(fe.cats) - 1))
        _zaehler_e = [0]
        _flip_e = [0.0]

        def _schritt():
            _zaehler_e[0] += 1
            alt = fe.cat_i
            fe.cat_i = _zaehler_e[0] % _fenster_e
            _f0 = getattr(fe, "_perf_flip", 0.0)
            if not fe._draw_navigate_cats(alt):
                fe.draw()
            _flip_e[0] += getattr(fe, "_perf_flip", 0.0) - _f0

        # ABWECHSELND MESSEN, UND DIE STREUUNG MIT AUSGEBEN
        # (Build 242). Der Anlass sind zwei Laeufe des Nutzers auf
        # demselben Geraet, zwei Tage auseinander:
        #
        #   03.10.  verschieben 39,0 + 3,7 = 42,7   Schritt 50,7
        #           -> "knapp besser (7,9 ms)"
        #   04.10.  verschieben 37,8 + 3,6 = 41,4   Schritt 37,9
        #           -> "es lohnt NICHT"
        #
        # Dasselbe Geraet, dieselbe Frage, umgekehrtes Urteil. Nicht
        # weil sich etwas geaendert hat, sondern weil beide Seiten um
        # rund 15 Prozent streuen und die Schwelle scharf ist. Ein
        # Bench, der bei gleicher Lage mal so und mal so urteilt, ist
        # an dieser Stelle kein Werkzeug, sondern ein Wuerfel.
        #
        # ZWEI AENDERUNGEN, und beide stehen schon in
        # tools/diag_feinheiten.py, wo derselbe Fehler gemacht wurde:
        # erstens abwechselnd messen statt erst alles von der einen und
        # dann alles von der anderen Seite - sonst traegt jede Haelfte
        # den Zustand des Geraets in genau diesem Moment. Zweitens die
        # Streuung ausgeben, damit sichtbar ist, ob der Unterschied
        # groesser ist als sie.
        _runden_e = 3
        _schieb, _zeil, _schrit, _flips = [], [], [], []
        try:
            for _ in range(4):
                _schritt()                   # warmlaufen, nicht messen
            for _r in range(_runden_e):
                _schieb.append(messen(schieben)[0])
                _zeil.append(messen(eine_zeile)[0])
                _flip_e[0] = 0.0
                _vorher = _zaehler_e[0]
                _schrit.append(messen(_schritt)[0])
                _laeufe = max(1, _zaehler_e[0] - _vorher)
                _flips.append(_flip_e[0] * 1000.0 / _laeufe)
            ms_schieb = _median(_schieb)
            ms_zeile = _median(_zeil)
            ms_schritt = _median(_schrit)
            best_schritt = min(_schrit)
            ms_flip_e = _median(_flips)
        finally:
            fe.page = _alte_seite
            fe.cat_i = min(_alter_cat, max(0, len(fe.cats) - 1))
        b.posten("EIN Schritt, leichter Pfad", ms_schritt, best_schritt)
        # best ausdruecklich als None: die Attrappe in tools/test_bench.py
        # verlangt das dritte Argument, und ein Messabschnitt soll nicht
        # daran haengen, welche Vorgabewerte der Bericht gerade hat.
        b.posten("davon der Flip (wird abgezogen)", ms_flip_e, None)
        ms_schritt = max(0.0, ms_schritt - ms_flip_e)

        # Die Rechnung, offen hingeschrieben: beim Weiterrollen muessen
        # zwei Zeilen neu gesetzt werden (die neu freigewordene und die
        # Markierung).
        geblittet = ms_schieb + 2 * ms_zeile
        # DIE STREUUNG BEIDER SEITEN, als Spanne ueber die Runden. Sie
        # ist das Mass dafuer, ob der Unterschied unten ueberhaupt eine
        # Aussage ist.
        _sp_blit = ((max(_schieb) - min(_schieb))
                    + 2 * (max(_zeil) - min(_zeil))) if _schieb else 0.0
        _sp_schr = (max(_schrit) - min(_schrit)) if _schrit else 0.0
        _rauschen = max(_sp_blit, _sp_schr)
        b("")
        b("   RECHNUNG   : verschieben %.1f + zwei Zeilen %.1f = %.1f ms"
          % (ms_schieb, 2 * ms_zeile, geblittet))
        b("                leichter Pfad OHNE Flip          = %.1f ms"
          % ms_schritt)
        b("                voller Aufbau (nur zum Einordnen)= %.1f ms"
          % ms_voll)
        b("   STREUUNG   : %d Runden, geblittet +-%.1f ms, Schritt"
          " +-%.1f ms" % (_runden_e, _sp_blit, _sp_schr))
        # Ab hier wird gegen den SCHNELLEN PFAD gerechnet, nicht gegen
        # den vollen Aufbau.
        ms_voll = ms_schritt
        # KEIN URTEIL AUS NICHTS. Beim ersten Anlauf stand hier direkt
        # der Vergleich - und im Pruefstand, der die Uhr einfriert, kamen
        # drei Nullen heraus, woraufhin der Abschnitt seelenruhig "es
        # lohnt NICHT" meldete. Ein Messwerkzeug, das aus fehlenden Daten
        # ein Ergebnis macht, ist schlimmer als keines: es klingt wie ein
        # Befund. Deshalb erst die Frage, ob ueberhaupt etwas gemessen
        # wurde.
        if ms_voll < 0.05:
            b("   ERGEBNIS   : NICHT MESSBAR - der volle Aufbau kommt auf")
            b("                %.3f ms heraus. Das ist keine Aussage,"
              % ms_voll)
            b("                sondern eine stehende oder zu grobe Uhr.")
        elif abs(ms_voll - geblittet) <= _rauschen:
            # KEIN URTEIL, WENN DER UNTERSCHIED IM RAUSCHEN LIEGT
            # (Build 242). Genau hier hat der Abschnitt zwischen zwei
            # Laeufen des Nutzers das Urteil umgedreht, ohne dass sich
            # etwas geaendert hatte. "Zu knapp zum Entscheiden" ist die
            # ehrliche Antwort und zugleich die nuetzlichere: sie sagt,
            # dass hier nichts zu holen ist, was den Umbau wert waere.
            b("   ERGEBNIS   : ZU KNAPP - der Unterschied (%.1f ms) ist"
              % abs(ms_voll - geblittet))
            b("                nicht groesser als die Streuung (%.1f ms)."
              % _rauschen)
            b("                Daraus folgt kein Umbau: was im Rauschen")
            b("                liegt, merkt beim Scrollen niemand.")
            b("                (Genau hier hat dieser Abschnitt vor")
            b("                 Build 242 zwischen zwei Laeufen das")
            b("                 Urteil umgedreht.)")
        elif geblittet < ms_voll * 0.8:
            b("   ERGEBNIS   : es LOHNT hier - %.1f ms gespart je Schritt,"
              % (ms_voll - geblittet))
            b("                also Faktor %.1f. Auf dem Entwicklungs-"
              % (ms_voll / max(0.01, geblittet)))
            b("                rechner war es umgekehrt.")
            b("                (Verglichen mit dem SCHNELLEN Pfad - bis")
            b("                 Build 215 stand hier der volle Aufbau,")
            b("                 und die Ersparnis war zu gross.)")
        elif geblittet < ms_voll:
            b("   ERGEBNIS   : knapp besser (%.1f ms) - zu wenig fuer den"
              % (ms_voll - geblittet))
            b("                Aufwand und das Risiko. Finger weg.")
        else:
            b("   ERGEBNIS   : es lohnt NICHT, genau wie damals auf dem")
            b("                Entwicklungsrechner. Build 102 bleibt")
            b("                richtig, und zwar auch hier.")
    except Exception as e:                               # noqa: BLE001
        # UEBERSPRUNGEN, nicht ABGEBROCHEN - und das ist ein
        # Unterschied, auf den tools/test_bench.py besteht. Ein
        # Messabschnitt, der nicht messen kann, sagt das und laesst den
        # Rest des Berichts stehen; beim ersten Anlauf ist genau das
        # schiefgegangen (ein unlesbarer Kategoriebaum liess
        # draw_page_cats() auffliegen, und der ganze Abschnitt meldete
        # ABGEBROCHEN). Der Bench ist ein Werkzeug fuer den Notfall - er
        # muss auch dann noch das liefern, was er messen KONNTE.
        b("   -- nicht messbar (%s: %s), uebersprungen"
          % (type(e).__name__, e))
    finally:
        # Der Puffer ist jetzt halb bemalt. Den naechsten echten Aufbau
        # voll erzwingen, damit auf dem Schirm nichts Halbes landet.
        try:
            fb.mark_full_redraw()
            fe._force_full_redraw = True
        except Exception:                                # noqa: BLE001
            pass


def _eintraege(node, tiefe=0):
    """Alle Spiel-Eintraege eines Kategorieknotens, flach.

    NEU (Build 178). Vorher stand hier die Annahme, ein Knoten sei
    eine Liste. Er ist aber ein Dict aus "folders" und "items" (siehe
    fe/scan.py, _node_to_json) - und die Suche ist deshalb bei JEDER
    Kategorie sofort weitergesprungen. Auf einem Geraet mit 30064
    Spielen meldete der Bench "kein Cover gefunden", und der ganze
    Abschnitt D lief nie. Ein stiller Fehlschlag, der aussah wie ein
    Befund ueber den Bestand des Nutzers."""
    if tiefe > 6 or not isinstance(node, dict):
        return
    for e in node.get("items") or ():
        if isinstance(e, (list, tuple)) and len(e) >= 2 and e[1] != "folder":
            yield e
    for unter in (node.get("folders") or {}).values():
        for e in _eintraege(unter, tiefe + 1):
            yield e


def _irgendein_cover(fe, A):
    """Das erste Cover, das sich finden laesst - oder None.

    Absichtlich anspruchslos: der Bench soll auch auf einem Geraet
    ohne Artwork durchlaufen, nur eben ohne diesen Abschnitt. Die
    Obergrenze verhindert, dass die Suche bei einem grossen Bestand
    ohne jedes Artwork minutenlang ueber die Karte laeuft."""
    versuche = 0
    try:
        for _name, node, syskey in fe.cats:
            for eintrag in _eintraege(node):
                versuche += 1
                if versuche > 400:
                    return None
                p = A.art_path(syskey, eintrag[0])
                if p and os.path.exists(p):
                    return p
    except Exception:                                    # noqa: BLE001
        pass
    return None


# ---------------------------------------------------------------------
class _Messbedingungen(object):
    """Alles, was waehrend Abschnitt B anders sein muss als im
    Normalbetrieb - an einer Stelle, mit Begruendung, und hinterher
    wieder zurueckgestellt.

    DREI DINGE, jedes aus einem Fehler im vorigen Lauf geboren:

    1. DER MINIATUREN-CACHE ZEIGT IN EINEN TEMPORAEREN ORDNER.
       Zeichnen rechnet Cover, und ein gerechnetes Cover wird
       weggeschrieben - der Bench hat also auf die Karte geschrieben,
       waehrend im Bericht stand, er tue das nicht.

    2. DAS AUSLAGERN AN DEN ARBEITSPROZESS WIRD ABGESCHALTET.
       Der Vorauslader ist seit Build 102 ein EIGENER PROZESS
       (subprocess.Popen in fe/prewarm.py). Punkt 1 wirkt deshalb
       nur im Elternprozess: der Arbeitsprozess schrieb weiter auf
       die Karte, und der Elternprozess suchte im temporaeren Ordner
       und fand nie etwas. Ein dauerhafter Fehlschlag, bei dem jeder
       Schritt sofort abbrach - gemessen wurde nichts mehr.

       Mit auslagern=None rechnet der Zeichenweg selbst, im selben
       Prozess. Kalt misst damit die echte Berechnung, warm den
       Lesevorgang aus dem Cache, und auf der Karte landet nichts.

    3. DAS VSYNC-WARTEN FAELLT WEG.
       flip() wartet auf den Bildaufbau, im Code mit "8-17 ms auf
       echter Hardware" beziffert. Bei 60 Hz rastet damit jeder
       Schritt auf ein Vielfaches von 16,7 ms ein - im zweiten Lauf
       standen drei Ansichten bei 49.94, 50.21 und 49.95 ms, also
       exakt drei Bildperioden. Gemessen wurde die Bildwiederholrate,
       nicht das Frontend. Das Warten wird darum uebersprungen und
       weiter unten EINMAL separat ausgewiesen."""

    def __init__(self, A, fm, fe, hd):
        self.A, self.fm, self.fe, self.hd = A, fm, fe, hd
        self.ordner = None
        self.alt_base = self.alt_dir = None
        self.alt_auslagern = self._kein_auslagern = None
        self.alt_vsync = None

    def __enter__(self):
        A, fe = self.A, self.fe
        self.alt_base, self.alt_dir = A.THUMB_CACHE_BASE, A.THUMB_CACHE_DIR
        try:
            self.ordner = tempfile.mkdtemp(prefix="dragend_bench_cache_")
            A.THUMB_CACHE_BASE = self.ordner
            A.thumb_cache_modus_setzen(self.hd)
        except Exception:                                # noqa: BLE001
            pass
        # (2) Arbeitsprozess aus dem Spiel nehmen.
        try:
            self.alt_auslagern = A.ART.auslagern
            A.ART.auslagern = None
            self._kein_auslagern = True
        except Exception:                                # noqa: BLE001
            self._kein_auslagern = False
        try:
            self.fm.PREWARMER.beenden()
        except Exception:                                # noqa: BLE001
            pass
        # (3) Kein Warten auf den Bildaufbau.
        try:
            self.alt_vsync = fe._vsync_ueberspringen
            fe._vsync_ueberspringen = lambda *_a, **_k: True
        except Exception:                                # noqa: BLE001
            pass
        return self

    def __exit__(self, *_a):
        A, fe = self.A, self.fe
        if self.alt_vsync is not None:
            try:
                fe._vsync_ueberspringen = self.alt_vsync
            except Exception:                            # noqa: BLE001
                pass
        if self._kein_auslagern:
            try:
                A.ART.auslagern = self.alt_auslagern
            except Exception:                            # noqa: BLE001
                pass
        if self.alt_base is not None:
            A.THUMB_CACHE_BASE = self.alt_base
        if self.alt_dir is not None:
            A.THUMB_CACHE_DIR = self.alt_dir
        if self.ordner:
            # Kurz warten: ein Hintergrund-Thread, der nach dem
            # Aufraeumen noch schreibt, legt den Ordner wieder an.
            time.sleep(0.5)
            shutil.rmtree(self.ordner, ignore_errors=True)
            self.ordner = None
        return False



def _abschnitt_f(b, fe):
    """Was kostet ein Blick in den BILDSPEICHER - auf diesem Geraet?

    DER ANLASS IST EIN FEHLER VON MIR, und deshalb steht dieser
    Abschnitt hier. In Build 209 habe ich den Bildwaechter von acht
    einzelnen Bildpunkten auf ganze Zeilen umgestellt und die Kosten auf
    dem Entwicklungsrechner gemessen: 0,013 ms fuer 150 kB. Damit habe
    ich sogar begruendet, dass sich C dafuer nicht lohnt.

    Im Profillauf auf dem Geraet des Nutzers stand dann:

        2   0.004   0.002   0.004   0.002   _waechter_pruefen

    ZWEI MILLISEKUNDEN je Blick, das Hundertfuenfzigfache. Der
    Unterschied ist nicht die CPU, sondern WELCHER SPEICHER: auf dem PC
    ist mm ein bytearray im normalen RAM, auf dem Geraet ist es der
    Bildspeicher - ungecacht, ueber den Bus, und beim Lesen noch
    unangenehmer als beim Schreiben.

    Genau diese Zahl kann nur das Geraet liefern. Der Abschnitt misst
    deshalb drei Dinge nebeneinander, und die Verhaeltnisse sind die
    Aussage:

      - dieselbe Menge Bytes aus dem PUFFER lesen (normaler RAM),
      - dieselbe Menge aus dem BILDSPEICHER lesen,
      - und was ein Waechter-Blick in seiner jetzigen Form kostet.

    Wer hier spaeter etwas an den Proben aendert, sieht in einer Zeile,
    was es kostet - und muss es nicht auf dem falschen Rechner raten."""
    b("")
    b("-" * 62)
    b(" F  Lesen aus dem Bildspeicher (der Fehler aus Build 209)")
    b("-" * 62)
    fb = fe.fb
    if not getattr(fb, "_waechter_an", False):
        b("   -- Bildwaechter ist aus, nichts zu messen")
        return
    zb = int(getattr(fb, "_waechter_zeile_bytes", 0) or 0)
    proben = len(getattr(fb, "_waechter_offsets", ()) or ())
    if zb <= 0 or proben <= 0:
        b("   -- keine Proben eingerichtet, uebersprungen")
        return
    pro_blick = min(int(getattr(fb, "WAECHTER_PRO_BLICK", proben)), proben)
    b("   Proben     : %d Zeilen a %d Byte, %d je Blick (%d kB)"
      % (proben, zb, pro_blick, pro_blick * zb // 1024))

    menge = pro_blick * zb
    if menge > len(fb.buf) or menge > getattr(fb, "size", 0):
        b("   -- Bild zu klein fuer diese Menge, uebersprungen")
        return

    # Die drei Messungen. Bewusst mit demselben Byte-Umfang, sonst
    # vergleicht man Aepfel mit Birnen.
    ziel = bytearray(menge)
    mvz = memoryview(ziel)

    def aus_puffer():
        mvz[:] = memoryview(fb.buf)[0:menge]

    def aus_bildspeicher():
        mvz[:] = memoryview(fb.mm)[0:menge]

    ms_buf, best_buf = messen(aus_puffer)
    b.posten("%d kB aus dem Puffer (RAM)" % (menge // 1024),
             ms_buf, best_buf)
    ms_mm, best_mm = messen(aus_bildspeicher)
    b.posten("%d kB aus dem Bildspeicher" % (menge // 1024),
             ms_mm, best_mm)
    if ms_buf > 0:
        b("   %-38s %9.1fx" % ("Bildspeicher teurer als RAM um Faktor",
                               ms_mm / ms_buf))

    ms_w, best_w = messen(fb._waechter_pruefen)
    b.posten("ein Waechter-Blick, wie er jetzt laeuft", ms_w, best_w)
    b("")
    b("   Zum Vergleich: im Profillauf des Nutzers stand der Blick mit")
    b("   2,00 ms, als noch ALLE %d Proben je Blick angesehen wurden."
      % proben)
    ganz = ms_w * proben / float(max(1, pro_blick))
    b("   Alle %d auf einmal waeren hier %.2f ms." % (proben, ganz))


def _abschnitt_g(b, fe, A):
    """Was kostet die Dateisystem-Arbeit im Zeichenweg - auf DIESEM
    Geraet?

    ZWEI UMBAUTEN AUS BUILD 212 werden hier nachgemessen, und zwar
    getrennt, weil sie unterschiedlich gut begruendet sind:

    1. os.utime() je Cache-Treffer ist aus dem Lesepfad heraus. Fuer den
       ZEITgewinn gibt es schon eine Zahl von diesem Geraet (Build 74:
       0,1 ms je Marke) - der Umbau ist deshalb NICHT mit Geschwindigkeit
       begruendet, sondern mit Schreibzugriffen auf die Karte waehrend
       des Scrollens. Hier steht die Zahl trotzdem, damit niemand sie
       spaeter schaetzen muss.

    2. os.stat() je Nachschlagen ist aus dem Zeichenweg heraus. Dafuer
       gibt es KEINE Messung von echter Hardware, also wird auch nichts
       behauptet - das erledigt dieser Abschnitt.

    Gemessen wird mit einer echten Datei im Miniaturen-Zwischenspeicher,
    nicht mit einer erfundenen: nur so trifft es dieselbe Karte, dasselbe
    Dateisystem und dieselben Puffer wie im Betrieb."""
    b("")
    b("-" * 62)
    b(" G  Dateisystem im Zeichenweg (Build 212)")
    b("-" * 62)
    import os as _os
    import tempfile as _tempfile
    verz = getattr(A, "THUMB_CACHE_DIR", None)
    if not verz or not _os.path.isdir(verz):
        b("   -- kein Miniaturen-Verzeichnis, uebersprungen")
        return
    try:
        fd, probe = _tempfile.mkstemp(prefix="bench_", dir=verz)
        _os.write(fd, b"x" * 4096)
        _os.close(fd)
    except OSError as e:
        b("   -- konnte keine Probedatei anlegen (%s), uebersprungen" % e)
        return
    try:
        b("   Probedatei  : %s" % _os.path.basename(probe))

        ms_utime, best_utime = messen(lambda: _os.utime(probe, None))
        b.posten("os.utime auf die Karte (eine Marke)", ms_utime, best_utime)
        b("   %-38s %9.2f ms" % ("21 Kacheln, wie bisher je Aufbau",
                                 ms_utime * 21))

        ms_stat, best_stat = messen(lambda: _os.stat(probe))
        b.posten("os.stat, warm (Kernel kennt die Datei)", ms_stat, best_stat)
        b("   %-38s %9.2f ms" % ("21 Kacheln, wie bisher je Aufbau",
                                 ms_stat * 21))

        # Und der Schluessel als Ganzes - stat plus Zeichenkette plus
        # SHA1 -, einmal mit dem neuen Zwischenspeicher und einmal ohne.
        if hasattr(A, "_thumb_cache_key") and hasattr(A, "_quell_stat"):
            def mit_speicher():
                A._thumb_cache_key(probe, 270, 361)

            def ohne_speicher():
                A._quell_stat.pop(probe, None)
                A._thumb_cache_key(probe, 270, 361)

            ms_ohne, best_ohne = messen(ohne_speicher)
            b.posten("Cache-Schluessel OHNE Zwischenspeicher",
                     ms_ohne, best_ohne)
            A._thumb_cache_key(probe, 270, 361)     # einmal warmlaufen
            ms_mit, best_mit = messen(mit_speicher)
            b.posten("Cache-Schluessel MIT Zwischenspeicher",
                     ms_mit, best_mit)
            if ms_mit > 0:
                b("   %-38s %9.1fx" % ("gespart je Schluessel, Faktor",
                                       ms_ohne / ms_mit))
            b("   %-38s %9.2f ms" % ("21 Kacheln gespart je Aufbau",
                                     (ms_ohne - ms_mit) * 21))
            A._quell_stat.pop(probe, None)
        b("")
        b("   Zur Einordnung: das LESEN einer Miniatur kostet auf diesem")
        b("   Geraet laut Build 74 rund 11,2 ms, das Entpacken 1,3 ms.")
        b("   Daran gemessen entscheidet sich, ob die Zahlen oben ueber-")
        b("   haupt eine Rolle spielen.")
    finally:
        try:
            _os.unlink(probe)
        except OSError:
            pass



def _abschnitt_h(b, fe):
    """Die Uebertragungs-Matrix: was kostet eine Kopie in den
    Bildspeicher, in Abhaengigkeit von GROESSE und ZAHL DER AUFRUFE?

    WOZU DAS GEBRAUCHT WIRD, und zwar fuer eine ganz konkrete
    Entscheidung. _baender_flippen() in frontend.py fasst zwei Baender
    zusammen, wenn sie sich UEBERLAPPEN oder direkt aneinandergrenzen -
    sonst kopiert es zweimal. Bei zwei Kacheln in derselben Reihe, aber
    nicht nebeneinander, liegt dazwischen eine LUECKE: ein Streifen, der
    sich nicht geaendert hat. Zwei Kopien heissen zwei Aufrufe (und ohne
    Auslassen zwei Wartezeiten), eine Kopie heisst die Luecke mit
    uebertragen. Ab welcher Luecke lohnt sich was?

    Diese Frage ist mit einer Zahl beantwortet - aber nur mit einer von
    DIESEM Geraet. Auf dem Entwicklungsrechner ist der Bildspeicher
    normaler RAM, und genau dieser Unterschied hat in Build 209 schon
    einmal zu einer falschen Entscheidung gefuehrt (siehe Abschnitt F).
    Deshalb rechnet dieser Abschnitt die Schwelle nicht aus, er MISST
    ihre drei Bestandteile:

      1. den Preis JE BYTE, ueber die Groesse hinweg - denn wenn er
         konstant ist, ist die Luecke einfach Bytes;
      2. den Aufschlag JE AUFRUF - dieselbe Menge in einem Stueck gegen
         dieselbe Menge in N Stuecken. Das ist der Teil, der eine
         Zusammenfassung ueberhaupt lohnend macht;
      3. die WARTEZEIT auf den Bildwechsel, allein gemessen.

    Und daraus die Schwelle, in Bildzeilen, zweimal: mit Warten (Schalter
    aus) und ohne (Schalter an). Zwei Zahlen, weil es zwei verschiedene
    Antworten sind und nicht eine mit Sternchen.

    WAS HIER IN DEN BILDSPEICHER GESCHRIEBEN WIRD: ausschliesslich der
    INHALT DES EIGENEN PUFFERS, an dieselbe Stelle - also genau das, was
    ein flip() auch schreiben wuerde. Kein Testmuster. Damit kann dieser
    Abschnitt das Bild nicht beschaedigen, egal wo er abbricht; am Ende
    steht trotzdem ein voller flip(), damit der Bildwaechter seinen
    Sollwert wieder hat. NUR RAM->RAM und RAM->Bildspeicher: aus dem
    Bildspeicher LESEN kostet laut Abschnitt F ein Vielfaches, und das
    hier soll den Schreibweg vermessen, nicht ihn mit dem Lesepreis
    verruehren."""
    b("")
    b("-" * 62)
    b(" H  Uebertragungs-Matrix (Build 214)")
    b("-" * 62)
    fb = getattr(fe, "fb", None)
    if fb is None or not hasattr(fb, "mm") or not hasattr(fb, "buf"):
        b("   -- kein Bildspeicher, uebersprungen")
        return
    stride = int(getattr(fb, "stride", 0) or 0)
    groesse = min(int(getattr(fb, "size", 0) or 0), len(fb.buf))
    if stride <= 0 or groesse <= 0:
        b("   -- Bildspeicher ohne Masse, uebersprungen")
        return
    mvm = memoryview(fb.mm)
    mvb = memoryview(fb.buf)
    ram = bytearray(groesse)
    mvr = memoryview(ram)
    b("   Bild       : %dx%d, %d Byte je Zeile, %.1f MB gesamt"
      % (getattr(fb, "width", 0), getattr(fb, "height", 0), stride,
         groesse / 1048576.0))

    # ------------------------------------------------------------------
    # 1. Der Preis je Byte ueber die Groesse hinweg.
    # ------------------------------------------------------------------
    b("")
    b("   1) je Groesse - Preis je MB sagt, ob es linear ist")
    b("   %-14s %10s %10s %10s %10s"
      % ("Menge", "RAM ms", "je MB", "Bild ms", "je MB"))
    stufen = [1024, 4096, 16384, 65536, 262144, 1048576, 4194304, groesse]
    gesehen = set()
    je_mb_bild = {}
    for n in stufen:
        n = min(n, groesse)
        if n in gesehen or n <= 0:
            continue
        gesehen.add(n)

        def r2r(_n=n):
            mvr[0:_n] = mvb[0:_n]

        def r2f(_n=n):
            mvm[0:_n] = mvb[0:_n]

        wdh = WDH_BILLIG if n <= 262144 else WDH_TEUER
        ms_r, _best_r = messen(r2r, wdh)
        ms_f, _best_f = messen(r2f, wdh)
        mb = n / 1048576.0
        je_mb_bild[n] = (ms_f / mb) if mb > 0 else 0.0
        b("   %-14s %10.3f %10.2f %10.3f %10.2f"
          % (_menge(n), ms_r, (ms_r / mb) if mb else 0.0,
             ms_f, je_mb_bild[n]))

    # ------------------------------------------------------------------
    # 2. Der Aufschlag je Aufruf: dieselbe Menge, in N Stuecken.
    # ------------------------------------------------------------------
    b("")
    b("   2) je Aufruf - DIESELBE Menge, in N Stuecken kopiert")
    gesamt = min(1048576, groesse)
    b("   %-14s %10s %10s" % ("Stuecke", "Bild ms", "Aufschlag"))
    ms_eins = None
    aufschlag = 0.0
    ms_teile = {}
    for teile in (1, 2, 4, 8, 16, 32, 64):
        stueck = gesamt // teile
        if stueck < 64:
            continue
        starts = [i * stueck for i in range(teile)]

        def stueckweise(_s=starts, _l=stueck):
            for _o in _s:
                mvm[_o:_o + _l] = mvb[_o:_o + _l]

        ms, _best = messen(stueckweise, WDH_BILLIG)
        ms_teile[teile] = ms
        if ms_eins is None:
            ms_eins = ms
            b("   %-14s %10.3f %10s" % ("1", ms, "-"))
            continue
        # Der Aufschlag JE ZUSAETZLICHEM Aufruf - nicht der Unterschied
        # zum vorigen Zeile, sondern immer gegen das eine Stueck. Sonst
        # steht in der Spalte das Rauschen zwischen zwei Nachbarn.
        auf = (ms - ms_eins) / float(teile - 1)
        b("   %-14s %10.3f %10.3f ms" % (str(teile), ms, auf))
        # ACHT IST DIE ZAHL, MIT DER WEITERGERECHNET WIRD, und das ist
        # eine Wahl mit Grund: bei zwei Stuecken verschwindet der eine
        # zusaetzliche Aufruf im Rauschen, bei 64 misst man vor allem die
        # Python-Schleife um die Kopie herum. Acht liegt dazwischen und
        # entspricht der Groessenordnung, die im Betrieb vorkommt (die
        # Kachelansicht kopiert zwei bis drei Baender). Faellt die
        # Acht-Stufe aus, weil das Bild zu klein ist, gilt der letzte
        # gemessene Wert - besser als gar keiner, und die Tabelle
        # darueber zeigt, welcher es war.
        if teile == 8 or aufschlag <= 0.0:
            aufschlag = max(0.0, auf)

    # ------------------------------------------------------------------
    # 3. Die Wartezeit auf den Bildwechsel, allein.
    # ------------------------------------------------------------------
    b("")
    ms_vsync = 0.0
    if hasattr(fb, "_wait_vsync"):
        ms_vsync, best_v = messen(fb._wait_vsync, WDH_BILLIG)
        if getattr(fb, "_vsync_supported", None) is False:
            b("   3) dieses Geraet kennt kein Vsync-Warten (0 ms)")
            ms_vsync = 0.0
        else:
            # EINE ZAHL FUER DAS VSYNC-WARTEN IST IMMER FALSCH
            # (Build 249), und zwei Stellen dieses Berichts haben sich
            # darueber widersprochen:
            #
            #     Abschnitt B:  "das Warten kostet 16,7 ms"
            #     Abschnitt H.3: "Warten auf den Bildwechsel 3,26 ms"
            #
            # BEIDE WAREN RICHTIG GEMESSEN und beide sind Artefakte
            # dessen, was DAVOR lief. Das Warten ist, was vom Bild noch
            # uebrig ist - zwischen 0 und einer ganzen Bildperiode:
            #
            #   * Abschnitt B flippt vorher 7,9 MB, und das dauert
            #     15,65 ms, also fast genau ein Bild. Danach ist der
            #     Bildwechsel eben vorbei, und es wird fast ein ganzes
            #     Bild gewartet. Deterministisch der SCHLECHTESTE Fall.
            #   * H.3 hat bisher nur gewartet, ohne irgendetwas dazwi-
            #     schen. Zwei aufeinanderfolgende Wartevorgaenge liegen
            #     dann genau ein Bild auseinander, der zweite kehrt
            #     sofort zurueck. Deterministisch der BESTE Fall.
            #
            # Gemessen wird deshalb jetzt mit WECHSELNDER Vorarbeit:
            # vor jedem Warten wird unterschiedlich lange gerechnet, so
            # dass die Messpunkte ueber die Bildperiode verteilt
            # liegen. Berichtet werden kleinster, mittlerer und
            # groesster Wert - und aus dem groessten die Bildperiode,
            # denn laenger als ein Bild kann niemand warten.
            _proben = []
            for _i in range(24):
                # Vorarbeit von 0 bis rund einer Bildperiode, in
                # Schritten, die kein Teiler davon sind - sonst
                # laufen alle Proben wieder in dieselbe Phase.
                _ziel = time.monotonic() + (_i % 12) * 0.0017
                while time.monotonic() < _ziel:
                    pass
                _t0 = time.monotonic()
                fb._wait_vsync()
                _proben.append((time.monotonic() - _t0) * 1000.0)
            _proben.sort()
            _klein = _proben[0]
            _mitte = _median(_proben)
            _gross = _proben[-1]
            b.posten("3) Warten auf den Bildwechsel (Mittelwert)",
                     _mitte)
            b("      kleinster %.2f ms, groesster %.2f ms"
              " (24 Proben, verteilte Phase)" % (_klein, _gross))
            if _gross > 1.0:
                b("      daraus die Bildperiode: rund %.1f ms"
                  " (%.1f Hz)" % (_gross, 1000.0 / _gross))
            b("      ZU LESEN ALS: das Warten ist, was vom Bild noch")
            b("      uebrig ist - zwischen 0 und einer ganzen Periode.")
            b("      Eine einzelne Zahl sagt nur, wieviel Arbeit")
            b("      davor lag. Abschnitt B nennt deshalb den")
            b("      schlechtesten Fall (dort wird vorher ein ganzes")
            b("      Bild kopiert), nicht denselben Wert wie hier.")
            ms_vsync = _mitte
        # Der Zaehler aus Build 214 darf von dieser Messung nichts
        # behalten - sonst stuende sie in der naechsten RUCKLER-Zeile.
        if hasattr(fb, "vsync_ms_und_zuruecksetzen"):
            fb.vsync_ms_und_zuruecksetzen()
    else:
        b("   3) kein _wait_vsync vorhanden, uebersprungen")

    # ------------------------------------------------------------------
    # 4. Die Schwelle, in Bildzeilen.
    # ------------------------------------------------------------------
    b("")
    b("   4) daraus die Luecken-Schwelle fuer _baender_flippen()")
    # Der Preis einer Zeile: aus der Stufe, die einem echten Band am
    # naechsten kommt (256 kB), nicht aus dem Vollbild - dort ist der
    # Preis je Byte gemessen guenstiger, und mit einer zu guenstigen
    # Zahl faellt die Schwelle zu gross aus.
    bezug = 262144 if 262144 in je_mb_bild else max(je_mb_bild or {0: 0.0})
    je_mb = je_mb_bild.get(bezug, 0.0)
    ms_zeile = je_mb * stride / 1048576.0
    b("   %-38s %9.4f ms" % ("eine Bildzeile (%s-Stufe)" % _menge(bezug),
                             ms_zeile))
    # KEIN URTEIL AUS RAUSCHEN, und diese Schranke steht hier aus einem
    # Grund: auf dem Entwicklungsrechner ist mm ein bytearray im
    # normalen RAM, eine Kopie von 128 kB kostet dort Mikrosekunden, und
    # der "Aufschlag je Aufruf" faellt dann mal positiv, mal NEGATIV aus
    # (gemessen: 4 Stuecke schneller als 1). Aus solchen Zahlen eine
    # Schwelle zu rechnen ergibt eine Zahl, die aussieht wie ein Befund -
    # genau der Fehler, den Abschnitt E schon einmal gemacht hat und
    # seither ausdruecklich verweigert.
    #
    # Verlangt wird deshalb: der Aufschlag ist positiv UND acht Stuecke
    # sind messbar teurer als eines (mindestens ein Zehntel). Trifft das
    # nicht zu, steht hier NICHT MESSBAR und sonst nichts.
    ms_acht = ms_teile.get(8, ms_teile.get(4, 0.0))
    belastbar = (ms_zeile > 0 and aufschlag > 0 and ms_eins
                 and ms_acht >= ms_eins * 1.10)
    if ms_zeile <= 0:
        b("   -- ohne Preis je Zeile keine Schwelle")
    elif not belastbar:
        b("   ERGEBNIS   : NICHT MESSBAR - der Aufschlag je Aufruf liegt")
        b("                im Rauschen (1 Stueck %.3f ms, 8 Stuecke"
          % (ms_eins or 0.0))
        b("                %.3f ms). Das ist keine Schwelle, sondern eine"
          % ms_acht)
        b("                Kopie, die zu billig ist, um sie zu zaehlen -")
        b("                auf dem Geraet ist sie es nicht. Dort messen.")
    else:
        mit = (aufschlag + ms_vsync) / ms_zeile
        ohne = aufschlag / ms_zeile
        b("   %-38s %9.0f Zeilen" % ("Schwelle MIT Warten (Schalter aus)",
                                     mit))
        b("   %-38s %9.0f Zeilen" % ("Schwelle OHNE Warten (Schalter an)",
                                     ohne))
        if ms_vsync <= 0:
            b("   (beide gleich, weil dieses Geraet kein Vsync-Warten")
            b("    kennt - dort ist der Schalter ohnehin ohne Wirkung.)")
        b("")
        b("   Zu lesen als: liegen zwei Baender weniger als so viele")
        b("   Zeilen auseinander, ist EINE Kopie ueber die Luecke hinweg")
        b("   billiger als zwei Kopien. Mehr nicht - ob es auch besser")
        b("   AUSSIEHT, steht hier nicht, und die Entscheidung darueber")
        b("   gehoert nicht in einen Bench.")

    # ------------------------------------------------------------------
    # Und einmal ueber den echten Weg, damit die Zahlen oben nicht in
    # einer eigenen Welt leben: flip_rows() macht mehr als die Kopie
    # (Bildwaechter, Rueckleser, Buchfuehrung).
    # ------------------------------------------------------------------
    hoehe = int(getattr(fb, "height", 0) or 0)
    if hoehe >= 8 and hasattr(fb, "flip_rows"):
        band = max(1, hoehe // 8)
        b("")
        b("   5) derselbe Umfang ueber flip_rows(), mit allem Drumherum")
        for tag, skip in (("mit Warten", False), ("ohne Warten", True)):
            ms, best = messen(
                lambda _b=band, _s=skip: fb.flip_rows(0, _b, skip_vsync=_s),
                WDH_BILLIG)
            b.posten("%d Zeilen, %s" % (band, tag), ms, best)
        if hasattr(fb, "vsync_ms_und_zuruecksetzen"):
            fb.vsync_ms_und_zuruecksetzen()
    # Sollwert des Bildwaechters wieder herstellen: oben wurde in mm
    # geschrieben, ohne dass er es erfahren hat.
    try:
        fb.flip()
        if hasattr(fb, "vsync_ms_und_zuruecksetzen"):
            fb.vsync_ms_und_zuruecksetzen()
    except Exception:                                    # noqa: BLE001
        pass


def _menge(n):
    """1024 -> "1 kB", 1048576 -> "1,0 MB" - damit die Spalte lesbar
    bleibt und nicht siebenstellig wird."""
    if n >= 1048576:
        return "%.1f MB" % (n / 1048576.0)
    if n >= 1024:
        return "%d kB" % (n // 1024)
    return "%d B" % n


def _abschnitt_i(b, fe, A):
    """Kurze Zeilen gegen lange: was kostet der Rechteck-Flip wirklich?

    DIE FRAGE, DIE DIESER ABSCHNITT ENTSCHEIDET, und sie ist die einzige
    offene aus Build 215. Ein Rechteck-Flip kopiert weniger Bytes, aber
    in kuerzeren Stuecken: eine Rasterkachel ist 270 Punkte breit, das
    sind 1080 Byte je Zeile, ein Band hat 7680. Abschnitt H hat gezeigt,
    dass kleine Kopien je Byte dramatisch teurer sind (auf dem DE10-Nano
    59,79 ms/MB bei 1 kB gegen 1,68 bei 1 MB, Faktor 37). Damit ist die
    Frage nicht mehr, ob weniger Bytes schneller sind - sondern ob der
    Aufschlag je STUECK aus dem Weg ist.

    Er ist es nur, wenn die Schleife in C laeuft. Genau das messen die
    zwei Teile hier:

      1. DERSELBE BYTE-UMFANG, einmal in langen und einmal in kurzen
         Zeilen - und zwar je dreimal: naiv in Python, ueber memoryview,
         und ueber rechtecke_kopieren() in C. Das Verhaeltnis "kurz zu
         lang" IST die Antwort. Steht es in C bei etwa eins, ist der
         Rechteck-Flip so schnell wie er aussieht; steht es bei fuenf,
         ist er ein Verlust, und dann gehoert die Schalterdatei
         rechteck_flip_aus auf die Karte.

      2. DIE ECHTEN FORMEN eines Scrollschritts, damit nicht nur ein
         Verhaeltnis dasteht, sondern die Millisekunden, die der Nutzer
         erlebt: das Band aus Build 133 (888 Zeilen voll) gegen die
         Rechtecke aus Build 215 (zwei Kacheln, Namenszeile, Fusszeile).

    Geschrieben wird - wie in Abschnitt H - ausschliesslich der Inhalt
    des EIGENEN Puffers an dieselbe Stelle, also genau das, was ein
    Flip auch schreibt. Der Abschnitt kann das Bild deshalb nicht
    beschaedigen; am Ende steht trotzdem ein voller flip(), damit der
    Bildwaechter seinen Sollwert wiederhat."""
    b("")
    b("-" * 62)
    b(" I  Kurze Zeilen gegen lange: der Rechteck-Flip (Build 215)")
    b("-" * 62)
    fb = getattr(fe, "fb", None)
    if fb is None or not hasattr(fb, "mm") or not hasattr(fb, "buf"):
        b("   -- kein Bildspeicher, uebersprungen")
        return
    stride = int(getattr(fb, "stride", 0) or 0)
    breite = int(getattr(fb, "width", 0) or 0)
    hoehe = int(getattr(fb, "height", 0) or 0)
    if stride <= 0 or breite <= 0 or hoehe <= 0:
        b("   -- Bildspeicher ohne Masse, uebersprungen")
        return
    kop = getattr(A, "rechtecke_kopieren", None) if A is not None else None
    hat_c = bool(kop) and getattr(A, "_LIB", None) is not None
    b("   Bild       : %dx%d, %d Byte je Zeile" % (breite, hoehe, stride))
    b("   C-Kopierer : %s" % ("rechtecke_kopieren aus libdragend"
                              if hat_c else "NICHT da - nur Python"))
    mvm = memoryview(fb.mm)
    mvb = memoryview(fb.buf)

    def python_naiv(rechtecke):
        for (x, y, w, h) in rechtecke:
            n = w * 4
            off = y * stride + x * 4
            for _ in range(h):
                fb.mm[off:off + n] = fb.buf[off:off + n]
                off += stride

    def python_mv(rechtecke):
        for (x, y, w, h) in rechtecke:
            n = w * 4
            off = y * stride + x * 4
            for _ in range(h):
                mvm[off:off + n] = mvb[off:off + n]
                off += stride

    def ueber_c(rechtecke):
        kop(fb.buf, fb.mm, stride, hoehe, fb.size, rechtecke)

    def bytes_von(rechtecke):
        return sum(w * 4 * h for (_x, _y, w, h) in rechtecke)

    # ------------------------------------------------------------------
    # 1. Derselbe Umfang, lange gegen kurze Zeilen.
    # ------------------------------------------------------------------
    # Ziel: rund ein MB, und zwar GENAU gleich viel in beiden Faellen -
    # sonst vergleicht man zwei Sachen auf einmal. Die kurze Fassung ist
    # ein Siebtel breit und bekommt dafuer siebenmal so viele Zeilen,
    # verteilt auf sieben Rechtecke nebeneinander.
    # EIN Siebtel breit, dafuer siebenmal so viele Zeilen - derselbe
    # Byte-Umfang, nur anders geschnitten. Die Zeilenzahl der langen
    # Fassung wird so gewaehlt, dass die kurze noch ins Bild passt
    # (hoehe // 7), und zusaetzlich auf rund ein MB begrenzt.
    #
    # WARUM NUR EIN Rechteck und nicht sieben nebeneinander: sieben
    # Rechtecke waeren siebenmal der Umfang, und dann verglichen wir
    # zwei Dinge auf einmal. Was hier gemessen werden soll, ist allein
    # die ZEILENLAENGE.
    teiler = 7
    schmal = max(1, breite // teiler)
    zeilen_lang = max(1, min(hoehe // teiler, 1048576 // stride))
    zeilen_kurz = min(hoehe, zeilen_lang * teiler)
    lang = [(0, 0, breite, zeilen_lang)]
    kurz = [(0, 0, schmal, zeilen_kurz)]
    b("")
    b("   1) einmal %d Byte in %d langen Zeilen a %d Byte,"
      % (bytes_von(lang), zeilen_lang, breite * 4))
    b("      einmal %d Byte in %d kurzen Zeilen a %d Byte"
      % (bytes_von(kurz), zeilen_kurz, schmal * 4))
    if bytes_von(lang) > 0:
        _abw = 100.0 * abs(bytes_von(kurz) - bytes_von(lang)) / bytes_von(lang)
        if _abw > 5.0:
            b("      (Umfang weicht um %.0f %% ab - das Verhaeltnis unten"
              % _abw)
            b("       ist entsprechend zu lesen)")
    b("   %-20s %10s %10s %10s" % ("", "lang ms", "kurz ms", "kurz/lang"))
    ergebnis = {}
    wege = [("Python naiv", python_naiv), ("Python memoryview", python_mv)]
    if hat_c:
        wege.append(("C rechtecke_kopieren", ueber_c))
    for name, fn in wege:
        ms_l, _bl = messen(lambda _f=fn: _f(lang), WDH_TEUER)
        ms_k, _bk = messen(lambda _f=fn: _f(kurz), WDH_TEUER)
        ergebnis[name] = (ms_l, ms_k)
        b("   %-20s %10.2f %10.2f %10s"
          % (name, ms_l, ms_k,
             ("%.1fx" % (ms_k / ms_l)) if ms_l > 0 else "-"))

    # ------------------------------------------------------------------
    # 2. Die echten Formen eines Scrollschritts.
    # ------------------------------------------------------------------
    # Die Masse sind die gemessenen aus Build 215, auf diese Bildhoehe
    # umgerechnet: eine Kachel ist 270x361 auf 1080p (plus 3*Skala Rand
    # fuer die Markierung), die Namenszeile 11 und die Fusszeile 8
    # Textzeilen hoch.
    f = hoehe / 1080.0
    kb = max(1, min(breite // 2, int(288 * (breite / 1920.0))))
    kh = max(1, min(hoehe, int(379 * f)))
    nz = max(1, int(33 * f))
    fz = max(1, int(24 * f))
    band = [(0, 0, breite, min(hoehe, max(1, int(888 * f))))]
    rechte = []
    for i in range(2):
        x = min(breite - kb, i * (kb + 8))
        rechte.append((max(0, x), 0, kb, kh))
    rechte.append((0, min(hoehe - nz, int(880 * f)), breite, nz))
    rechte.append((0, max(0, hoehe - fz), breite, fz))
    b("")
    b("   2) ein echter Scrollschritt, beide Wege")
    b("   %-24s %9s %9s %9s" % ("", "MB", "ms", "ms je MB"))
    for name, rechtecke, wie in (
            ("Band (Build 133)", band, python_mv),
            ("Rechtecke, Python", rechte, python_mv),
            ("Rechtecke, C", rechte, ueber_c if hat_c else None)):
        if wie is None:
            continue
        n = bytes_von(rechtecke)
        mb = n / 1048576.0
        ms, _best = messen(lambda _f=wie, _r=rechtecke: _f(_r), WDH_TEUER)
        b("   %-24s %9.2f %9.2f %9.2f"
          % (name, mb, ms, (ms / mb) if mb > 0 else 0.0))

    # ------------------------------------------------------------------
    # 3. Flaechen fuellen: Python gegen C (Build 219).
    # ------------------------------------------------------------------
    # DIE ANDERE HAELFTE DERSELBEN FRAGE. Teil 1 und 2 messen das
    # KOPIEREN (Puffer -> Bildspeicher), hier geht es um das FUELLEN
    # (eine Farbe in den Puffer) - fb.rect() und die Karte mit Schatten.
    # Abschnitt J weist die vier zusammen als "karten" aus, und das war
    # im Lauf vom 28.09. der groesste benannte Posten eines Schritts:
    # 47,0 ms in der Spieleliste bei 10 Aufrufen.
    #
    # WARUM DAS HIER STEHEN MUSS: auf dem Entwicklungsrechner ist C
    # EXAKT gleich schnell wie Python (0,53 gegen 0,51 ms auf 700x900) -
    # dort kostet eine Zuweisung je Bildzeile fast nichts. Ob es auf
    # diesem Geraet lohnt, haengt allein am Grundaufwand je Zeile, und
    # den kennt nur dieses Geraet.
    fueller = getattr(fb, "flaechen_fueller", None)
    b("")
    b("   3) Flaechen fuellen: Python gegen C (fb.rect)")
    if fueller is None:
        b("      -- kein C-Fueller eingehaengt (alte libdragend oder")
        b("         flaechen_c_aus), nichts zu vergleichen")
    else:
        _mz = getattr(fb, "FLAECHEN_C_MIN_ZEILEN", 0)
        _mp = getattr(fb, "FLAECHEN_C_MIN_PUNKTE", 0)
        b("      C wird ab %d Zeilen ODER ab %d Punkten benutzt -"
          % (_mz, _mp))
        b("      darunter ist der Sprung teurer als die gesparten")
        b("      Zuweisungen. ZWEI Schwellen, weil es zwei Gruende gibt:")
        b("      viele ZEILEN (der Aufwand je Zeile faellt weg) und viel")
        b("      FLAECHE (die Nutzlast wandert in memcpy). Ein 3x771-")
        b("      Balken hat nur 2314 Punkte und kostet Python trotzdem")
        b("      771 Zuweisungen - das ist der Fund aus Build 220.")
        b("   %-24s %9s %9s %9s %s" % ("Flaeche", "Python ms", "C ms",
                                       "Faktor", "genutzt"))
        for fw, fh in ((700, 900), (400, 300), (60, 40),
                       (3, 771), (9, 361), (697, 3), (128, 128)):
            fw = min(fw, breite)
            fh = min(fh, hoehe)
            if fw <= 0 or fh <= 0:
                continue
            _echt = fb.flaechen_fueller
            try:
                fb.flaechen_fueller = None
                ms_py, _bp = messen(
                    lambda _w=fw, _h=fh: fb.rect(0, 0, _w, _h, (7, 9, 11)),
                    WDH_TEUER)
                fb.flaechen_fueller = _echt
                ms_c, _bc = messen(
                    lambda _w=fw, _h=fh: fb.rect(0, 0, _w, _h, (7, 9, 11)),
                    WDH_TEUER)
            finally:
                fb.flaechen_fueller = _echt
            b("   %-24s %9.3f %9.3f %9s %s"
              % ("%dx%d" % (fw, fh), ms_py, ms_c,
                 ("%.1fx" % (ms_py / ms_c)) if ms_c > 0 else "-",
                 "ja" if (fh >= _mz or fw * fh >= _mp) else "nein"))
        # UND DER RAHMEN - vier Balken, von denen einzeln keiner die
        # Schwelle erreicht. Genau so zeichnet die Rasteransicht die
        # Markierung um die Kachel, und das ist der Posten, den Build
        # 220 angegangen ist.
        _rahmen = [(0, 0, min(288, breite), 9),
                   (0, 352, min(288, breite), 9),
                   (0, 0, 9, min(361, hoehe)),
                   (min(279, breite - 9), 0, 9, min(361, hoehe))]
        _rahmen = [r for r in _rahmen if r[2] > 0 and r[3] > 0]
        if _rahmen and hasattr(fb, "rect_viele"):
            _echt = fb.flaechen_fueller
            try:
                fb.flaechen_fueller = None
                ms_py, _bp = messen(
                    lambda: [fb.rect(*r, (7, 9, 11)) for r in _rahmen],
                    WDH_TEUER)
                fb.flaechen_fueller = _echt
                ms_c, _bc = messen(
                    lambda: fb.rect_viele(_rahmen, (7, 9, 11)), WDH_TEUER)
            finally:
                fb.flaechen_fueller = _echt
            b("   %-24s %9.3f %9.3f %9s %s"
              % ("Rahmen aus 4 Balken", ms_py, ms_c,
                 ("%.1fx" % (ms_py / ms_c)) if ms_c > 0 else "-", "ja"))
        b("      (Gefuellt wird in den PUFFER, nicht auf den Schirm -")
        b("       auf dem Bild landet davon nichts.)")

        # ------------------------------------------------------------
        # 3b) BREIT UND NIEDRIG - die Luecke in den Schwellen
        #     (Build 245)
        # ------------------------------------------------------------
        # WARUM DAS HIER DAZUKOMMT. Im Bericht vom 04.10. nennt
        # Abschnitt K den zweitgroessten Fuellposten der Listenansicht:
        #
        #     rect_rounded  853x39  ->  2,146 ms, in JEDEM Schritt
        #
        # Das ist die Zeilenhervorhebung. 853x39 sind 39 Zeilen (unter
        # der Zeilenschwelle 96) und 33.267 Punkte (unter der
        # Punktschwelle 65.536) - sie geht also in Python, und zwar
        # absichtlich. Die Tabelle darueber sagt aber, dass die
        # Entscheidung in diesem Bereich gar nicht geprueft ist: sie
        # misst 60x40 (2.400 Punkte, Python und C gleich teuer) und
        # 128x128 (16.384 Punkte, C 2,8x besser - aber mit 128 Zeilen
        # ohnehin ueber der Zeilenschwelle). Zwischen 2.400 und 33.267
        # Punkten bei WENIGEN Zeilen steht keine einzige Zahl.
        #
        # Genau diese Luecke wird hier gefuellt, mit den Massen der
        # echten Aufrufer: die Zeilenhervorhebung der Spieleliste
        # (853x39), dieselbe auf der Hauptseite (1300x54), und
        # daneben schmalere und niedrigere Varianten, damit der
        # Umschlagpunkt zwischen ihnen liegt und nicht geraten werden
        # muss. Was dabei herauskommt, entscheidet ueber
        # FLAECHEN_C_MIN_PUNKTE - und zwar als Messwert, nicht als
        # Schaetzung.
        b("")
        b("   3b) breit und niedrig - wo faengt C an zu lohnen?")
        b("       Die Zeilenhervorhebung der Liste ist 853x39: wenige")
        b("       Zeilen, viel Flaeche. Dieser Bereich war bisher")
        b("       ungemessen, und dort liegt die Entscheidung.")
        b("   %-24s %9s %9s %9s %s" % ("Flaeche", "Python ms", "C ms",
                                       "Faktor", "genutzt"))
        _bn_treffer = []
        for fw, fh in ((853, 39), (1300, 54), (853, 20), (853, 10),
                       (400, 39), (200, 39)):
            fw = min(fw, breite)
            fh = min(fh, hoehe)
            if fw <= 0 or fh <= 0:
                continue
            _echt = fb.flaechen_fueller
            try:
                fb.flaechen_fueller = None
                ms_py, _bp = messen(
                    lambda _w=fw, _h=fh: fb.rect(0, 0, _w, _h, (7, 9, 11)),
                    WDH_TEUER)
                fb.flaechen_fueller = _echt
                ms_c, _bc = messen(
                    lambda _w=fw, _h=fh: fb.rect(0, 0, _w, _h, (7, 9, 11)),
                    WDH_TEUER)
            finally:
                fb.flaechen_fueller = _echt
            _genutzt = (fh >= _mz or fw * fh >= _mp)
            b("   %-24s %9.3f %9.3f %9s %s"
              % ("%dx%d (%d Punkte)" % (fw, fh, fw * fh), ms_py, ms_c,
                 ("%.1fx" % (ms_py / ms_c)) if ms_c > 0 else "-",
                 "ja" if _genutzt else "nein"))
            if ms_c > 0 and not _genutzt:
                _bn_treffer.append((fw * fh, ms_py / ms_c, ms_py - ms_c))
        # Das Urteil in einem Satz - und nur, wenn die Zahlen eines
        # hergeben. Gesucht ist die KLEINSTE ungenutzte Flaeche, bei
        # der C deutlich gewinnt: unterhalb davon darf die Schwelle
        # nicht fallen, oberhalb verschenkt sie Zeit.
        _lohnt = [t for t in _bn_treffer if t[1] >= 1.5]
        if _lohnt:
            _lohnt.sort()
            _pkt, _fak, _diff = _lohnt[0]
            b("   ERGEBNIS 3b : ab %d Punkten gewinnt C schon %.1fx"
              " (%.2f ms),"% (_pkt, _fak, _diff))
            b("                 und dort wird es NICHT benutzt. Die")
            b("                 Punktschwelle steht auf %d und ist damit"
              % _mp)
            b("                 zu hoch - gemessen gewinnt C bereits bei")
            b("                 %d Punkten, also gehoert sie dorthin und"
              % _pkt)
            b("                 nicht auf einen geschaetzten Wert.")
        elif _bn_treffer:
            b("   ERGEBNIS 3b : kein Gewinn - unter der Schwelle ist")
            b("                 Python zu Recht im Spiel. Finger weg.")

    # ------------------------------------------------------------------
    # 4. Das Urteil - und nur, wenn es eines gibt.
    # ------------------------------------------------------------------
    b("")
    if not hat_c:
        b("   ERGEBNIS   : KEINE AUSSAGE - ohne libdragend laeuft der")
        b("                Rechteck-Flip in Python, und dort entscheidet")
        b("                der Aufschlag je Stueck. Dieses Geraet kann die")
        b("                Frage also nicht beantworten.")
    else:
        ms_l, ms_k = ergebnis.get("C rechtecke_kopieren", (0.0, 0.0))
        if ms_l <= 0:
            b("   ERGEBNIS   : NICHT MESSBAR - die lange Fassung kam auf")
            b("                0 ms heraus. Das ist eine stehende oder zu")
            b("                grobe Uhr, kein Befund.")
        else:
            verh = ms_k / ms_l
            b("   ERGEBNIS   : kurze Zeilen kosten in C das %.1f-fache"
              % verh)
            # Die Schwelle: der Rechteck-Weg kopiert beim Schritt nach
            # oben/unten 1,19 gegen 6,50 MB, also ein Fuenftel. Bis zu
            # einem Aufschlag von fuenf bleibt er also vorn.
            if verh < 3.0:
                b("                -> der Rechteck-Flip lohnt klar, er")
                b("                   kopiert ein Fuenftel der Bytes.")
            elif verh < 5.0:
                b("                -> er lohnt noch, aber knapp. Die")
                b("                   Zahlen aus Teil 2 sind hier die")
                b("                   Entscheidung, nicht dieses")
                b("                   Verhaeltnis.")
            else:
                b("                -> ER LOHNT NICHT. Dann gehoert")
                b("                   /media/fat/frontend/rechteck_flip_aus")
                b("                   angelegt, und Build 215 war ein")
                b("                   Irrtum. Kein Update noetig.")
    try:
        fb.flip()
        if hasattr(fb, "vsync_ms_und_zuruecksetzen"):
            fb.vsync_ms_und_zuruecksetzen()
    except Exception:                                    # noqa: BLE001
        pass


def schritt_funktion(fe, seite):
    """EIN Scrollschritt, genau wie ihn die Bedienung ausloest.

    HERAUSGELOEST (Build 231), weil fe/show.py dieselbe Messung
    braucht. Zwei Fassungen desselben Schritts waeren zwei Gelegenheiten
    auseinanderzulaufen - und genau daran ist Abschnitt J in Build 218
    schon einmal gescheitert (gemessen wurde der volle Neuaufbau statt
    des leichten Pfads, 132,87 ms statt des echten Schritts).

    Die Reihenfolge ist die aus run(): erst den leichten Pfad
    versuchen, und nur wenn der ablehnt, den vollen Aufbau. Fuer Raster
    und Galerie lehnt er immer ab (er kennt nur Zeilen)."""
    zeichnen = zeichen_funktion(fe, seite)
    if seite == 0:
        def _schritt(i):
            alt = fe.cat_i
            fe.cat_i = i % max(1, len(fe.cats))
            zeichnen(alt)
    else:
        def _schritt(i):
            # Dieselbe Quelle wie in Abschnitt B - eine zweite waere
            # eine zweite Gelegenheit, auseinanderzulaufen.
            try:
                n = len(fe._display_items())
            except Exception:                            # noqa: BLE001
                n = 0
            alt = fe.item_i
            fe.item_i = i % max(1, n)
            zeichnen(alt)
    return _schritt


def taste_halten(fe, an):
    """Dem Frontend sagen, dass gerade eine Taste gehalten wird - genau die
    zwei Zeitmarken, die im Betrieb jede Wiederholung setzt (Build 448)."""
    jetzt = time.monotonic() if an else 0.0
    fe._last_input_time = jetzt
    inp = getattr(fe, "inp", None)
    if inp is not None:
        inp._last_repeat_time = jetzt


def zeichen_funktion(fe, seite):
    """NUR das Zeichnen nach einem Indexwechsel - ohne den Index zu setzen.

    HERAUSGELOEST (Build 308) aus schritt_funktion(). Abschnitt M
    braucht genau diese Haelfte: dort setzt NICHT der Bench den Index,
    sondern nav_anwenden() im Frontend - also derselbe Weg, den ein
    Tastendruck nimmt. Gezeichnet werden muss danach trotzdem, und zwar
    in derselben Reihenfolge wie in run(): erst der leichte Pfad, und
    nur wenn der ablehnt, der volle Aufbau.

    Haette Abschnitt M diese zwei Zeilen selbst hingeschrieben, waere
    es die dritte Fassung desselben Zeichenschritts gewesen - genau die
    Dopplung, an der Abschnitt J in Build 218 schon einmal gescheitert
    ist (gemessen wurde der volle Neuaufbau statt des leichten Pfads)."""
    if seite == 0:
        def _zeichnen(alt):
            if not fe._draw_navigate_cats(alt):
                fe.draw()
    else:
        def _zeichnen(alt):
            if not fe._draw_navigate_items(alt):
                fe.draw()
    return _zeichnen


def ansichten_der_seite(S, seite):
    """Welche Ansichten hat DIESE Seite?

    BUILD 319, UND ES IST EIN EIGENER FEHLER AUS BUILD 318. Bis dahin
    hatten Hauptseite und Spieleliste dieselben drei Ansichten, und
    vier Schleifen in diesem Modul (dazu eine in fe/show.py) liefen
    fuer beide Seiten ueber S.ANSICHTEN. Dann kam zweierlei:

      * Build 316 gab der Hauptseite eine eigene Liste mit SECHS
        Ansichten (ANSICHTEN_HAUPT). Die drei neuen standen in keiner
        der Schleifen - gemessen wurden sie nie.
      * Build 318 haengte "coverflow" an S.ANSICHTEN. Damit lief die
        Hauptseiten-Schleife ueber einen Wert, den die Hauptseite gar
        nicht kennt. ansicht_haupt_setzen() macht daraus stumm
        "liste" - und im Bericht haette "Haupt coverflow" gestanden,
        mit den Zahlen der Liste.

    Eine Messung unter falschem Namen ist schlimmer als eine fehlende.
    Genau dieselbe Sorte Fehler wie in Build 178 ("der bench landet
    immer im supergameboy") und in Build 216 (dreimal dieselbe Zeile).

    EINE Funktion, die alle fuenf Schleifen fragen - nicht fuenf
    Abfragen, die jede fuer sich wissen muss, welche Liste gilt."""
    if seite == 0:
        return tuple(getattr(S, "ANSICHTEN_HAUPT", None) or S.ANSICHTEN)
    return tuple(S.ANSICHTEN)


def ansicht_einstellen(fe, seite, ansicht):
    """Die Ansicht setzen - und zurueckgeben, was das Frontend danach
    WIRKLICH zeichnet.

    Das ist die zweite Haelfte derselben Absicherung: setzen allein
    beweist nichts. Auf der Roehre faellt jede HD-Ansicht zurueck
    (Kachelwand -> Liste, Coverflow -> Galerie), und ein unbekannter
    Wert wird zu "liste". Wer nur setzt und dann misst, misst in
    beiden Faellen etwas anderes, als er darueberschreibt.

    Gefragt wird das Frontend selbst, mit derselben Funktion, die
    auch der Zeichenweg fragt. Der Aufrufer vergleicht und ueberspringt
    die Ansicht, wenn sie auf diesem Bild nicht zu haben ist."""
    if seite == 0:
        fe.ansicht_haupt_setzen(ansicht)
        frage = getattr(fe, "aktuelle_ansicht_haupt", None)
    else:
        fe.ansicht_setzen(ansicht)
        frage = getattr(fe, "aktuelle_ansicht", None)
    if frage is None:
        return ansicht
    return frage()


def fenster_spanne(fe, seite):
    """Wie weit darf der Zeiger pendeln, ohne das Fenster zu verlassen?

    IM SICHTBAREN FENSTER PENDELN, nicht durch die Liste laufen - die
    Korrektur aus Build 219. Sobald das Fenster weiterscrollen muss,
    lehnt der leichte Pfad ab und es laeuft ein VOLLER Aufbau; gemessen
    waere dann ein Mittelwert aus beidem, also keine von beiden Zahlen.

    Ein Rand von zwei Zeilen, weil der leichte Pfad verlangt, dass ALTE
    und NEUE Zeile im Fenster liegen."""
    if seite == 0:
        fenster = int(getattr(fe, "cats_visible", 0) or 0)
        gesamt = max(1, len(getattr(fe, "cats", ()) or ()))
    else:
        fenster = int(getattr(fe, "items_visible", 0) or 0)
        try:
            gesamt = max(1, len(fe._display_items()))
        except Exception:                                # noqa: BLE001
            gesamt = 1
    return max(2, min(fenster - 2, gesamt - 1))


def _abschnitt_j(b, fe, S, A, fm):
    """WORAUS besteht ein Scrollschritt? Auf DIESEM Geraet.

    DER ANLASS IST EINE LUECKE IN MEINER EIGENEN BUCHFUEHRUNG. Abschnitt
    B sagt seit Build 177, was ein Schritt KOSTET - auf dem DE10-Nano
    zuletzt 67 ms in der Kachelansicht und 164 ms in der Galerie. Was
    darin steckt, sagt er nicht. Und weil Build 215 die Kopie in den
    Bildspeicher auf ein Fuenftel gebracht hat (gemessen: 18,55 -> 3,46
    ms), ist die Kopie als Erklaerung erledigt: es bleiben rund 150 ms
    ohne Namen.

    Die haben mich zweimal zu einer falschen Vermutung verleitet, und
    beide Male stand die Zahl auf dem Entwicklungsrechner - wo dieselben
    Schritte 0,7 bis 1,7 ms brauchen, also das Sechzigfache schneller
    sind. Deshalb steht hier kein Urteil, sondern eine Aufteilung.

    GEMESSEN WIRD MIT HAKEN AN DEN VERDAECHTIGEN, nicht mit Zaehlern im
    Zeichenweg: der Bench ist ein Messgeraet und darf umhaengen, der
    Betrieb soll nichts davon merken. Drei Posten werden namentlich
    ausgewiesen, weil sie die drei verschiedenen SORTEN Arbeit sind:

      restore   Hintergrund freiraeumen - Kopie im RAM (Vorlage ->
                Puffer), zeilenweise.
      blit      ein fertiges Cover in den Puffer - Kopie im RAM, aber
                aus einem ANDERS gerasterten Quellpuffer, deshalb
                zeilenweise in Python.
      flip      Puffer -> Bildspeicher, seit Build 215 ueber Rechtecke
                und in C.

    Dazu Zahl der Aufrufe und Zahl der ZEILEN - die sind
    geraeteunabhaengig und damit das, was ein Vergleich zweier Geraete
    ueberhaupt erlaubt.

    Was NICHT ausgewiesen wird, steht als "Rest" da: Text, Rahmen,
    Karten mit Schatten, die Beschreibung, Hausarbeit. Ist der Rest der
    groesste Posten, ist das das Ergebnis dieses Abschnitts - dann ist
    die naechste Messung dort faellig und nicht bei den Kopien."""
    b("")
    b("-" * 62)
    b(" J  Woraus besteht ein Scrollschritt? (Build 216)")
    b("-" * 62)
    b("   (seit Build 445 mit Absicht EINZELN gezeichnet, zum Aufteilen -")
    b("    was ein Schritt heute wirklich kostet, steht in Abschnitt X)")
    fbo = getattr(fe, "fb", None)
    if fbo is None:
        b("   -- kein Framebuffer, uebersprungen")
        return
    if not hasattr(fe, "ansicht_setzen") or not hasattr(S, "ANSICHTEN"):
        b("   -- Ansichten nicht ansprechbar, uebersprungen")
        return

    K = type(fe)
    echt_restore = K._restore_row_bg
    echt_blit = K.blit
    echt_rect = getattr(fbo, "flip_rechtecke", None)
    echt_rows = fbo.flip_rows
    echt_voll = fbo.flip
    echt_text = fbo.text
    echt_beschr = getattr(K, "_beschreibung_zeichnen", None)
    echt_cover = getattr(K, "_ansicht_cover", None)
    # NEU (Build 238): die Boxart-Karte der LISTENANSICHT. Bis hierher
    # hatte "cover" nur _ansicht_cover() am Haken - das ist der Weg von
    # Raster und Galerie. In der Liste kommt das Cover ueber
    # draw_art_panel(), und dessen Arbeit stand deshalb namenlos im
    # REST. Genau dort steht in der Listenansicht "karten 14,4 ms" und
    # "REST 9,8 ms", und genau dort haben wir drei Builds lang an der
    # Stelle vorbeigemessen, die im Alltag staendig laeuft.
    echt_panel = getattr(K, "draw_art_panel", None)
    # os.stat UND builtins.open - nicht io.open: der eingebaute open()
    # ist eine eigene Bindung, ein Haken an io.open ginge daran vorbei.
    # os.path.exists() und isfile() gehen ueber os.stat und sind damit
    # mitgezaehlt.
    _os = __import__("os")
    _bi = __import__("builtins")
    _sys = __import__("sys")
    _wer = {}
    _datei_echt = [(_os, "stat", _os.stat), (_bi, "open", _bi.open)]
    # rect_viele GEHOERT DAZU (Build 242), und das Fehlen war ein
    # Messfehler, den Build 241 selbst erzeugt hat: dort wurde der
    # Cover-Rahmen von vier rect()-Aufrufen auf einen rect_viele()
    # zusammengefasst. Der Posten "karten" fiel daraufhin von 13,81 auf
    # 13,02 ms - und ein Teil davon war keine Ersparnis, sondern
    # Blindheit: der neue Aufruf stand in keinem Haken. Ein Posten, der
    # kleiner wird, weil man wegsieht, ist schlimmer als ein grosser.
    _KARTEN = [(fbo, n) for n in ("karte_mit_schatten",
                                  "rect_rounded_schatten",
                                  "rect_rounded", "rect", "rect_viele")
               if hasattr(fbo, n)]
    _karten_echt = [(o, n, getattr(o, n)) for (o, n) in _KARTEN]
    konto = {}

    # DIE POSTEN, und jeder ist eine andere SORTE Arbeit. Ohne diese
    # Aufteilung stand in Build 216 ein "Rest" von 27 bis 63 ms da - der
    # groesste Posten ueberall, und ohne Namen.
    _POSTEN = ("restore", "blit", "flip", "text", "karten", "beschr",
               "cover", "datei", "panel")

    def _null():
        konto.clear()
        for p in _POSTEN:
            konto[p + "_ms"] = 0.0
            konto[p + "_n"] = 0.0
        _wer.clear()
        for k in ("restore_zeilen", "blit_zeilen", "flip_bytes",
                  "text_zeichen", "text_in_beschr_ms", "in_beschr",
                  "in_karte", "karten_innen",
                  # BUILD 303: BYTES, NICHT NUR ZEILEN. Siehe die
                  # Begruendung bei der Byte-Zeile der Ausgabe.
                  "restore_bytes", "blit_bytes", "karten_flaeche",
                  "karten_kopiert",
                  # BUILD 319: wie oft ging das VOLLBILD hinaus?
                  "voll_n"):
            konto[k] = 0.0

    def h_restore(self, x, y, w, h):
        t0 = time.monotonic()
        r = echt_restore(self, x, y, w, h)
        konto["restore_ms"] += time.monotonic() - t0
        konto["restore_n"] += 1
        konto["restore_zeilen"] += max(0, h)
        konto["restore_bytes"] += max(0, w) * max(0, h) * 4
        return r

    def h_blit(self, x, y, w, h, pix):
        t0 = time.monotonic()
        r = echt_blit(self, x, y, w, h, pix)
        konto["blit_ms"] += time.monotonic() - t0
        konto["blit_n"] += 1
        konto["blit_zeilen"] += max(0, h)
        konto["blit_bytes"] += max(0, w) * max(0, h) * 4
        return r

    echt_kopierer_j = getattr(fbo, "zeilen_kopierer", None)
    _kop_vorher_j = {}
    if "zeilen_kopierer" in getattr(fbo, "__dict__", {}):
        _kop_vorher_j["zeilen_kopierer"] = fbo.__dict__["zeilen_kopierer"]

    def h_kopierer(ziel, zstride, quelle, qstride, zx, zy, bb, hh,
                   *rest):
        # *rest (Build 319): der Kopierer nimmt seitdem einen Versatz
        # in die Quelle. Durchgereicht und nicht benannt - ein Haken,
        # der die Parameter seines Originals aufzaehlt, bricht bei
        # jedem neuen.
        if konto["in_karte"]:
            konto["karten_kopiert"] += int(bb) * int(hh)
        return echt_kopierer_j(ziel, zstride, quelle, qstride, zx, zy,
                               bb, hh, *rest)

    def h_rect(rechtecke, skip_vsync=False):
        rechtecke = list(rechtecke)
        t0 = time.monotonic()
        n = echt_rect(rechtecke, skip_vsync=skip_vsync)
        konto["flip_ms"] += time.monotonic() - t0
        konto["flip_n"] += 1
        konto["flip_bytes"] += n or 0
        return n

    def h_rows(y, h, skip_vsync=False):
        t0 = time.monotonic()
        r = echt_rows(y, h, skip_vsync)
        konto["flip_ms"] += time.monotonic() - t0
        konto["flip_n"] += 1
        konto["flip_bytes"] += max(0, h) * fbo.stride
        return r

    def h_voll(skip_vsync=False):
        t0 = time.monotonic()
        r = echt_voll(skip_vsync)
        konto["flip_ms"] += time.monotonic() - t0
        konto["flip_n"] += 1
        konto["flip_bytes"] += fbo.size
        konto["voll_n"] += 1
        return r

    # --- und die Posten, die bisher im "Rest" verschwunden sind -------
    #
    # TEXT. Gezaehlt werden auch die ZEICHEN: eine Zeile Beschreibung und
    # eine Kopfzeile sind beides "ein text()-Aufruf", kosten aber nicht
    # dasselbe.
    def h_text(x, y, txt, *a, **k):
        t0 = time.monotonic()
        r = echt_text(x, y, txt, *a, **k)
        dt = time.monotonic() - t0
        konto["text_ms"] += dt
        konto["text_n"] += 1
        try:
            konto["text_zeichen"] += len(txt)
        except TypeError:
            pass
        # Laeuft dieser Aufruf INNERHALB der Beschreibung, wird er dort
        # noch einmal mitgemessen - sonst stuende dieselbe Zeit zweimal
        # in der Tabelle und der Rest waere zu klein. Siehe h_beschr().
        if konto["in_beschr"]:
            konto["text_in_beschr_ms"] += dt
        return r

    # KARTEN UND RAHMEN: abgerundete Rechtecke, Schatten, Flaechen. Auf
    # dem Geraet sind das Python-Schleifen ueber Bildzeilen, genau wie
    # restore - nur ohne Vorlage.
    #
    # UND DIESE VIER RUFEN SICH GEGENSEITIG: karte_mit_schatten() ruft
    # rect_rounded_schatten() und rect_rounded(), und die rufen rect().
    # Ohne Zaehler stand dieselbe Zeit deshalb bis zu dreimal in
    # "karten" - der Posten war zu gross und der REST um denselben
    # Betrag zu klein, also genau dort falsch, wo ich als naechstes
    # suche. Gezaehlt wird nur der AEUSSERSTE Aufruf; die inneren
    # stecken in seiner Zeit schon drin. Dieselbe Bauweise wie bei
    # h_beschr() und "text".
    def _h_karte(echt):
        def haken(*a, **k):
            if konto["in_karte"]:
                konto["karten_innen"] += 1
                return echt(*a, **k)
            t0 = time.monotonic()
            konto["in_karte"] += 1
            try:
                r = echt(*a, **k)
            finally:
                konto["in_karte"] -= 1
            konto["karten_ms"] += time.monotonic() - t0
            konto["karten_n"] += 1
            # BUILD 304: DIE NOMINALE FLAECHE, und nur die.
            #
            # In Build 303 hiess dieser Zaehler "karten_bytes" und
            # stand in der Byte-Zeile des Berichts neben restore, blit
            # und flip - als waere es dieselbe Groesse. Ist es nicht:
            # hier steht w*h*4, also die Flaeche, die die Karte
            # EINNIMMT. Was wirklich bewegt wird, ist weniger, sobald
            # die Aussparung greift (Build 234/244) - und genau diese
            # Frage sollte die Zeile beantworten.
            #
            # Im Bericht vom 31.10. stand fuer 'Liste liste' karten
            # 2,94 MB. Daraus war NICHT zu lesen, ob die Aussparung
            # greift: 2,94 MB ist die Flaeche, und die ist dieselbe,
            # ob gespart wird oder nicht. Eine Zahl, die bei beiden
            # Antworten gleich aussieht, beantwortet die Frage nicht.
            #
            # Daneben steht deshalb jetzt "karten_kopiert" - die
            # Bytes, die der Zeilenkopierer im Auftrag der Karte
            # wirklich bewegt hat (siehe h_kopierer).
            try:
                konto["karten_flaeche"] += int(a[2]) * int(a[3]) * 4
            except Exception:                            # noqa: BLE001
                pass
            return r
        return haken

    # DAS COVER SUCHEN - und das ist der erste Verdaechtige fuer den
    # REST (Build 221). _ansicht_cover() fragt den Bild-Cache, baut
    # Cache-Schluessel, vergleicht Namen und fasst dabei die KARTE an.
    # Abschnitt G hat gemessen, was das dort kostet: ein os.stat 0,20 ms
    # warm, 21 Kacheln 4,24 ms. Im Bericht vom 29.09. steht REST mit 38
    # bis 79 ms je Schritt, also mehr als alle benannten Posten
    # zusammen - und wer nicht misst, raet.
    def h_cover(self, *a, **k):
        t0 = time.monotonic()
        try:
            return echt_cover(self, *a, **k)
        finally:
            konto["cover_ms"] += time.monotonic() - t0
            konto["cover_n"] += 1

    # UND DIE KARTE SELBST, eine Ebene tiefer: os.stat und open im
    # Zeichenweg. Gezaehlt wird beides zusammen, denn beide gehen auf
    # dieselbe SD-Karte. Liegt "datei" hoch, ist der naechste Schritt
    # ein Zwischenspeicher und keine schnellere Schleife.
    def _h_datei(echt):
        def haken(*a, **k):
            t0 = time.monotonic()
            try:
                return echt(*a, **k)
            finally:
                konto["datei_ms"] += time.monotonic() - t0
                konto["datei_n"] += 1
                # WER FRAGT? (Build 222) Ohne diese Zeile stand im
                # Bericht nur "20 Zugriffe" und niemand wusste, welche.
                # Genommen wird der Rahmen des Aufrufers, NICHT
                # traceback.extract_stack(): das liest die
                # Quelltextzeilen ueber linecache und ruft dabei selbst
                # os.stat - also eine Endlosschleife in genau diesem
                # Haken. Ein f_code-Zugriff kostet nichts.
                try:
                    _f = _sys._getframe(1)
                    _w = _f.f_code.co_name
                    if _f.f_back is not None:
                        _w = _f.f_back.f_code.co_name + " > " + _w
                    # AUCH DIE ZEIT, nicht nur die Zahl (Build 241).
                    #
                    # Hier stand nur ein Zaehler, und dadurch war die
                    # Zeile nicht zu beurteilen. Im Bericht vom 04.10.
                    # stand "0.6/Schritt _basen_merkmal > getmtime", und
                    # das sah nach einem Posten aus - bis man
                    # nachrechnet: 0,6 Zugriffe mal 0,18 ms (Abschnitt
                    # G, os.stat warm) sind 0,1 ms je Schritt. Eine
                    # Zahl, die man erst mit einem anderen Abschnitt
                    # multiplizieren muss, um sie zu lesen, ist eine
                    # Einladung zur falschen Vermutung. Jetzt steht die
                    # Zeit daneben.
                    _e = _wer.get(_w)
                    if _e is None:
                        _wer[_w] = [1, time.monotonic() - t0]
                    else:
                        _e[0] += 1
                        _e[1] += time.monotonic() - t0
                except Exception:                        # noqa: BLE001
                    pass
        return haken

    # DIE BESCHREIBUNG rechnet Umbrueche (reine Zeichenkettenarbeit) und
    # zeichnet dann Zeilen. Ausgewiesen wird nur ihr EIGENER Anteil, die
    # Textzeit darin gehoert zu "text".
    # DIE BOXART-KARTE DER LISTE. Ausgewiesen wird nur ihr EIGENER
    # Anteil: Karten, Kopien und Text darin haben ihre eigenen Posten
    # und wuerden sonst doppelt zaehlen. Uebrig bleibt, was wirklich
    # nur hier passiert - vor allem das Beschaffen des Bildes.
    def h_panel(self, *a, **k):
        t0 = time.monotonic()
        _vor = (konto["karten_ms"] + konto["blit_ms"] + konto["text_ms"]
                + konto["restore_ms"])
        try:
            return echt_panel(self, *a, **k)
        finally:
            _innen = (konto["karten_ms"] + konto["blit_ms"]
                      + konto["text_ms"] + konto["restore_ms"]) - _vor
            konto["panel_ms"] += max(0.0, time.monotonic() - t0 - _innen)
            konto["panel_n"] += 1

    def h_beschr(self, *a, **k):
        t0 = time.monotonic()
        konto["in_beschr"] += 1
        try:
            r = echt_beschr(self, *a, **k)
        finally:
            konto["in_beschr"] -= 1
        konto["beschr_ms"] += time.monotonic() - t0
        konto["beschr_n"] += 1
        return r

    # ERST das Konto anlegen, DANN die Haken setzen. Andersherum lief
    # das Warmlaufen in einen KeyError, weil die Haken in ein leeres
    # Konto schreiben wollten - und weil der Abschnitt seine Ansichten
    # einzeln absichert, stand als Ergebnis "uebersprungen (KeyError)"
    # statt einer Tabelle. Genau die Sorte Fehler, die ein grosszuegiges
    # except verdeckt.
    _null()
    schritte = max(10, SCHRITTE // 2)
    b("   %d Schritte je Ansicht, alles warm, INNERHALB des sichtbaren"
      % schritte)
    b("   Fensters (sonst laeuft die Haelfte als voller Aufbau, siehe")
    b("   Quelltext). Zeiten je SCHRITT.")
    b("")
    K._restore_row_bg = h_restore
    K.blit = h_blit
    # BUILD 304: der Zeilenkopierer, aber nur solange die Karte laeuft.
    # konto["in_karte"] sagt das schon (Build 241), hier wird es nur
    # gelesen. OHNE staticmethod() - das ist der Fehler aus Build 303,
    # siehe Abschnitt K.
    if echt_kopierer_j is not None:
        fbo.zeilen_kopierer = h_kopierer
    if echt_rect is not None:
        fbo.flip_rechtecke = h_rect
    fbo.flip_rows = h_rows
    fbo.flip = h_voll
    fbo.text = h_text
    for (_o, _n, _e) in _karten_echt:
        setattr(_o, _n, _h_karte(_e))
    if echt_beschr is not None:
        K._beschreibung_zeichnen = h_beschr
    if echt_cover is not None:
        K._ansicht_cover = h_cover
    if echt_panel is not None:
        K.draw_art_panel = h_panel
    for (_o, _n, _e) in _datei_echt:
        setattr(_o, _n, _h_datei(_e))
    # DIE GROESSTE KATEGORIE, genau wie Abschnitt B sie waehlt - und aus
    # demselben Grund.
    #
    # BEIM ERSTEN LAUF AUF DEM GERAET WAR DAS DER FEHLER: hier stand nur
    # "fe.page = 1", und der Zeiger blieb dort liegen, wo die
    # Hauptseiten-Schleife ihn hatte. Ergebnis im Bericht: die drei
    # "Liste"-Zeilen waren BUCHSTABENGLEICH (849 Zeilen, 0 blit, ein
    # Vollbild) - dreimal dieselbe Messung, weil die Ansicht nie
    # gewechselt hat. Sichtbar wurde es erst am Widerspruch zu Abschnitt
    # B: der sagt fuer die Galerie 157,7 ms, dieser hier 59,3.
    #
    # Genau derselbe Fehler steckte in Build 178 schon einmal in
    # Abschnitt B ("der bench landet immer im supergameboy"). Deshalb
    # jetzt dieselbe Loesung an derselben Funktion.
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is not None:
        b("   gemessen in: %s (%d Eintraege)" % (kat_name, kat_n))
    try:
        for seite, name in ((0, "Haupt"), (1, "Liste")):
            fe.page = seite
            if seite == 1:
                if kat_i is None:
                    b("   %-20s -- keine Kategorie mit Eintraegen" % "Liste")
                    continue
                fe.cat_i = kat_i
                fe.nav_path = []
            for ansicht in ansichten_der_seite(S, seite):
                try:
                    _wirklich = ansicht_einstellen(fe, seite, ansicht)
                except Exception:                        # noqa: BLE001
                    continue
                if _wirklich != ansicht:
                    b("   %-20s -- auf diesem Bild nicht zu haben"
                      " (gezeigt wuerde: %s)"
                      % (name + " " + ansicht, _wirklich))
                    continue

                # DER SCHRITT, WIE IHN DIE BEDIENUNG MACHT - und das
                # ist in Build 218 der eigentliche Umbau an diesem
                # Abschnitt.
                #
                # Bisher stand hier nur fe.draw(). Das ist fuer Raster
                # und Galerie richtig: dort baut die Ansicht ihren
                # schnellen Weg INNERHALB von draw_page_items(). Fuer die
                # LISTE ist es falsch - deren leichter Pfad heisst
                # _draw_navigate_items() und wird von draw() nie
                # gerufen. Gemessen wurde also der volle Neuaufbau, und
                # im Bericht vom 28.09. stand fuer die Liste 132,87 ms,
                # waehrend der echte Schritt ein voellig anderer ist.
                #
                # Jetzt genau die Reihenfolge aus run(): erst den
                # leichten Pfad versuchen, und nur wenn der ablehnt, den
                # vollen Aufbau. Fuer Raster und Galerie lehnt er immer
                # ab (er kennt nur Zeilen), dort aendert sich also
                # nichts.
                # Build 231: der Schritt steht jetzt in
                # schritt_funktion() - fe/show.py misst denselben.
                _schritt = schritt_funktion(fe, seite)

                # WARMLAUFEN, und zwar zweimal durch: beim ersten Mal
                # werden die Miniaturen gerechnet, erst beim zweiten
                # liegen alle im RAM. Ohne das misst dieser Abschnitt
                # das Rechnen von Covern und nennt es "Rest".
                try:
                    for _r in range(2):
                        for i in range(schritte):
                            _schritt(i)
                except Exception as e:                   # noqa: BLE001
                    b("   %-20s -- uebersprungen (%s)"
                      % (name + " " + ansicht, type(e).__name__))
                    continue

                # IM SICHTBAREN FENSTER PENDELN, nicht durch die Liste
                # laufen - und das ist die Korrektur aus Build 219.
                #
                # WAS VORHER HERAUSKAM: der Zeiger lief mit i % n durch
                # die Liste, und sobald das Fenster weiterscrollen muss,
                # lehnt der leichte Pfad ab (scroll hat sich geaendert)
                # und es laeuft ein VOLLER Aufbau. Bei 17 sichtbaren
                # Zeilen waren das rund 13 von 30 Schritten. Im Bericht
                # vom 28.09. stand deshalb "Liste liste 126,53 ms" mit
                # einem Flip von 5,5 MB - ein Mittelwert aus leichten
                # Schritten (3,12 MB) und vollen Aufbauten, also keine
                # von beiden Zahlen.
                #
                # Genau dieselbe Sorte Fehler wie in Build 178 ("der
                # bench landet immer im supergameboy") und in Build 216
                # (J waehlte die Kategorie nicht): der Zustand, in dem
                # gemessen wird, muss zur Frage passen.
                _fenster = fenster_spanne(fe, seite)
                # BUILD 319: ERST AN DEN ANFANG, DANN MESSEN - und das
                # ist ein Fehler dieses Abschnitts, den die neue
                # Verteilung beim ERSTEN Lauf selbst gezeigt hat:
                #
                #     Liste liste   Vollbild-Flips: 1 von 30 Schritten
                #
                # in jeder Ansicht der Spieleliste, auf jedem Rechner.
                # Das Warmlaufen oben endet bei Eintrag schritte-1,
                # also weit unterhalb des Fensters. Der ERSTE gemessene
                # Schritt springt von dort auf Eintrag 0 - das Fenster
                # muss scrollen, der leichte Pfad lehnt ab, und es
                # laeuft ein voller Aufbau. Einer von dreissig, in
                # JEDEM Bericht seit Build 219, und er stand unbemerkt
                # im Mittelwert: bei rund 130 ms fuer einen vollen
                # Aufbau sind das gut drei Millisekunden auf jeder
                # Zeile der Spieleliste, die kein Scrollschritt je
                # gekostet hat.
                #
                # Auf der Hauptseite fiel es nicht auf, weil dort
                # weniger Kategorien stehen als Schritte laufen und
                # der Zeiger ohnehin im Fenster landet.
                #
                # Abschnitt K macht es seit Build 239 richtig
                # ("schritt(0) - erst zeichnen"). Hier fehlte die
                # Zeile.
                try:
                    _schritt(0)
                except Exception:                        # noqa: BLE001
                    pass
                _null()
                _haus0 = getattr(fe, "_perf_house", 0.0)
                # BUILD 319: JEDER SCHRITT EINZELN, nicht nur die Summe.
                #
                # Bis hierher stand im Bericht EINE Zahl je Ansicht,
                # der Mittelwert. Seine Meldung war aber nie "es ist
                # im Schnitt langsam", sondern "ab und zu ein paar
                # haenger beim scrollen" - und ein Haenger ist genau
                # das, was ein Mittelwert wegrechnet. Zwanzig Schritte
                # zu 42 ms und sechzehn zu 25 plus vier zu 110 ergeben
                # dieselbe Zeile.
                #
                # Dass es solche Schritte gibt, ist kein Verdacht ins
                # Blaue: Abschnitt K meldet fuer die Liste bei
                # gedrueckter Taste "mit Aussparung gerufen 16 von 20
                # mal". Der kurze Weg haengt an fb.full_redraw_gen -
                # vier Schritte, in denen er nicht gilt, sind vier
                # Schritte, in denen etwas den Puffer fuer ungueltig
                # erklaert hat. Auf dem Entwicklungsrechner sind es
                # zwanzig von zwanzig; es passiert also nur am Geraet,
                # und nur dort laesst es sich zaehlen.
                #
                # Zwei Uhrabfragen je Schritt - gegen 20 bis 50 ms ein
                # Fehler in der dritten Nachkommastelle.
                _zeiten = []
                _zst = getattr(A, "ZEIGER_STAND", None)
                _z0 = tuple(_zst) if _zst else (0, 0)
                t0 = time.monotonic()
                for i in range(schritte):
                    _ts = time.monotonic()
                    _schritt(i % _fenster)
                    _zeiten.append((time.monotonic() - _ts) * 1000.0)
                ges = (time.monotonic() - t0) * 1000.0 / schritte
                _z1 = tuple(_zst) if _zst else (0, 0)
                je = 1000.0 / schritte
                r = konto["restore_ms"] * je
                bl = konto["blit_ms"] * je
                fl = konto["flip_ms"] * je
                tx = konto["text_ms"] * je
                ka = konto["karten_ms"] * je
                # Die Textzeit INNERHALB der Beschreibung steht schon
                # unter "text" - sonst zaehlte sie doppelt und der Rest
                # waere zu klein.
                be = max(0.0, (konto["beschr_ms"]
                               - konto["text_in_beschr_ms"]) * je)
                ha = max(0.0, (getattr(fe, "_perf_house", 0.0) - _haus0) * je)
                co = konto["cover_ms"] * je
                # Die Dateizeit steckt zum groessten Teil IN "cover" -
                # sie wird deshalb nur ausgewiesen, nicht abgezogen.
                da = konto["datei_ms"] * je
                # Build 238: die Boxart-Karte der Liste. Ihr EIGENER
                # Anteil - Karten, Kopien und Text darin stehen schon in
                # den eigenen Posten (siehe h_panel).
                pa = konto["panel_ms"] * je
                rest = max(0.0,
                           ges - r - bl - fl - tx - ka - be - ha - co - pa)
                b("   %-18s  ges %8.2f ms" % (name + " " + ansicht, ges))
                # BUILD 319: die Verteilung - siehe oben bei _zeiten.
                _med = _median(_zeiten)
                _lang = max(_zeiten) if _zeiten else 0.0
                _kurzs = min(_zeiten) if _zeiten else 0.0
                _vollb = int(konto["voll_n"])
                b("     VERTEILUNG: Median %.2f   schnellster %.2f   "
                  "langsamster %.2f ms" % (_med, _kurzs, _lang))
                # Ein Ausreisser ist DOPPELT so lang wie ueblich UND
                # mindestens zwei Millisekunden laenger. Die zweite
                # Bedingung ist fuer schnelle Rechner da: bei Schritten
                # von einer halben Millisekunde ist "doppelt so lang"
                # das Rauschen der Uhr und kein Befund.
                _aus = len([z for z in _zeiten
                            if z > 2.0 * _med and z - _med > 2.0])
                b("     Vollbild-Flips: %d von %d Schritten   "
                  "Ausreisser (> 2x Median): %d"
                  % (_vollb, schritte, _aus))
                if _vollb:
                    b("     -> DAS SIND HAENGER, UND SIE HABEN EINEN")
                    b("        NAMEN. Ein Schritt mit Vollbild ist ein")
                    b("        voller Aufbau: der schnelle Pfad hat")
                    b("        abgelehnt. In einem Fenster, in dem nur")
                    b("        der Zeiger pendelt, darf das nicht")
                    b("        vorkommen - nachzusehen waere, wer")
                    b("        fb.mark_full_redraw() ruft (frontend.log")
                    b("        um diese Zeit).")
                elif _aus:
                    b("     -> einzelne Schritte dauern ein Vielfaches,")
                    b("        OHNE dass ein Vollbild hinausging. Dann")
                    b("        liegt es nicht am Zeichenweg, sondern an")
                    b("        etwas daneben: Hintergrundarbeit, die")
                    b("        Speicherbereinigung, ein Zugriff auf die")
                    b("        Karte (siehe 'davon Karte' unten).")
                if _zst:
                    _zn = (_z1[0] - _z0[0]) / float(schritte)
                    _zl = (_z1[1] - _z0[1]) / float(schritte)
                    b("     Zeiger nach C: %.1f neu gebaut, %.2f mal"
                      " geleert je Schritt" % (_zn, _zl))
                    if _zn >= 1.0:
                        b("     -> der Zeigerspeicher in fe/art.py")
                        b("        haelt seine Eintraege nicht. Bis")
                        b("        Build 318 waren das 7 bis 13 je")
                        b("        Schritt; seit 319 muss hier 0.0")
                        b("        stehen.")
                b("     restore %6.2f   blit %6.2f   flip %6.2f"
                  % (r, bl, fl))
                b("     text    %6.2f   karten %5.2f   beschr %5.2f"
                  "   haus %5.2f" % (tx, ka, be, ha))
                # %.1f STATT %d (Build 241): hier stand "davon Karte
                # 3.35 in 0 Zugriffen" - 3,35 ms fuer null Zugriffe.
                # Das war kein Widerspruch im Frontend, sondern ein
                # Formatfehler: %d auf 0,7 schreibt 0.
                b("     cover   %6.2f   panel %5.2f"
                  "   (davon Karte %.2f in %.1f Zugriffen)"
                  % (co, pa, da, konto["datei_n"] / float(schritte)))
                for _w, _e in sorted(_wer.items(),
                                     key=lambda e: -e[1][1])[:3]:
                    b("        %5.1f/Schritt %6.2f ms  %s"
                      % (_e[0] / float(schritte),
                         _e[1] * 1000.0 / schritte, _w[-40:]))
                b("     REST    %6.2f   (%.0f %% des Schritts)"
                  % (rest, 100.0 * rest / max(0.01, ges)))
                b("     Aufrufe: restore %d/%dz  blit %d/%dz  flip %d/%.1fMB"
                  % (konto["restore_n"] / schritte,
                     konto["restore_zeilen"] / schritte,
                     konto["blit_n"] / schritte,
                     konto["blit_zeilen"] / schritte,
                     konto["flip_n"] / schritte,
                     konto["flip_bytes"] / schritte / 1048576.0))
                # BUILD 303: UND DIE BYTES, WEIL DIE ANTWORT DORT LIEGT.
                #
                # Fuer die C++-Frage wurde an seinen Zahlen
                # nachgerechnet, dass restore, flip, text und karten
                # schon durch libdragend laufen - 66 bis 75 Prozent
                # eines Schritts. Uebrig bleibt dann nur ein Hebel:
                # WENIGER BYTE. Nur stand im Bericht bisher bei
                # restore und karten die Zahl der ZEILEN und beim Flip
                # die der Megabyte - drei Posten, zwei Masseinheiten,
                # und keine Summe.
                #
                # Hier stehen sie in derselben Einheit, mit dem Preis
                # DIESES Geraets daneben. Der groesste Posten dieser
                # Zeile ist die naechste Aufgabe, und zwar belegt
                # statt geraten.
                _mb_r = konto["restore_bytes"] / schritte / 1048576.0
                _mb_b = konto["blit_bytes"] / schritte / 1048576.0
                _mb_k = konto["karten_kopiert"] / schritte / 1048576.0
                _mb_kf = konto["karten_flaeche"] / schritte / 1048576.0
                _mb_f = konto["flip_bytes"] / schritte / 1048576.0
                b("     BYTES je Schritt: restore %.2f  blit %.2f  "
                  "karten %.2f  flip %.2f MB"
                  % (_mb_r, _mb_b, _mb_k, _mb_f))
                b("     zusammen %.2f MB bei %.2f MB Bildschirm"
                  " (= %.1f Bildschirme je Schritt)"
                  % (_mb_r + _mb_b + _mb_k + _mb_f,
                     fbo.size / 1048576.0,
                     (_mb_r + _mb_b + _mb_k + _mb_f)
                     / max(0.01, fbo.size / 1048576.0)))
                b("     Modell: %.2f ms (Kopien zu %.2f, Flip zu %.2f"
                  " ms/MB)"
                  % ((_mb_r + _mb_b + _mb_k) * MS_JE_MB_KOPIE
                     + _mb_f * MS_JE_MB,
                     MS_JE_MB_KOPIE, MS_JE_MB))
                # BUILD 304: FLAECHE GEGEN WIRKLICH KOPIERT.
                #
                # DREI FAELLE, UND SIE BEDEUTEN VERSCHIEDENES - die
                # erste Fassung dieser Zeile hat zwei davon
                # verwechselt und bei 0 kopierten Byte "100 % gespart"
                # geschrieben. Gespart war da nichts: die Vorlage war
                # gar nicht im Spiel.
                if _mb_kf > 0.01:
                    b("     Karten: %.2f MB Flaeche, %.2f MB wirklich"
                      " kopiert" % (_mb_kf, _mb_k))
                    if _mb_k < _mb_kf * 0.05:
                        b("     -> die KARTENVORLAGE (Build 299) kommt")
                        b("        hier nicht zum Einsatz - die Karte")
                        b("        wird gefuellt, nicht kopiert. Ein")
                        b("        Fuellen bewegt N Byte, eine Kopie 2N,")
                        b("        also ist das NICHT schlechter; es")
                        b("        heisst nur, dass der Hebel hier")
                        b("        woanders liegt (Abschnitt K sagt, wo).")
                    elif _mb_k >= _mb_kf * 0.90:
                        b("     -> die Vorlage kopiert, und die")
                        b("        AUSSPARUNG greift NICHT: es werden")
                        b("        rund so viele Byte bewegt, wie die")
                        b("        Karte gross ist. Drei Viertel davon")
                        b("        werden gleich darauf uebermalt -")
                        b("        nachzusehen waere _kurz und _luecke")
                        b("        in frontend.py. DAS ist dann der")
                        b("        groesste einzelne Hebel.")
                    else:
                        b("     -> die Vorlage kopiert, und die")
                        b("        Aussparung greift: %.0f %% der"
                          % ((1.0 - _mb_k / _mb_kf) * 100.0))
                        b("        Flaeche werden nicht bewegt.")
                b("              text %d/%dZeichen  karten %d(+%d innen)"
                  "  beschr %d"
                  % (konto["text_n"] / schritte,
                     konto["text_zeichen"] / schritte,
                     konto["karten_n"] / schritte,
                     konto["karten_innen"] / schritte,
                     konto["beschr_n"] / schritte))
    finally:
        K._restore_row_bg = echt_restore
        K.blit = echt_blit
        if echt_kopierer_j is not None:
            if "zeilen_kopierer" in _kop_vorher_j:
                fbo.zeilen_kopierer = _kop_vorher_j["zeilen_kopierer"]
            else:
                try:
                    del fbo.zeilen_kopierer
                except AttributeError:
                    pass
        if echt_rect is not None:
            fbo.flip_rechtecke = echt_rect
        fbo.flip_rows = echt_rows
        fbo.flip = echt_voll
        fbo.text = echt_text
        for (_o, _n, _e) in _karten_echt:
            setattr(_o, _n, _e)
        if echt_beschr is not None:
            K._beschreibung_zeichnen = echt_beschr
        if echt_cover is not None:
            K._ansicht_cover = echt_cover
        if echt_panel is not None:
            K.draw_art_panel = echt_panel
        for (_o, _n, _e) in _datei_echt:
            setattr(_o, _n, _e)
    b("")
    b("   Zu lesen als: der groesste Posten sagt, wo die naechste Arbeit")
    b("   liegt - und nur er. restore, blit und karten sind zeilenweise")
    b("   Kopien bzw. Schleifen; bei ihnen zaehlt die Zahl der ZEILEN,")
    b("   nicht die der Bytes (siehe Abschnitt I). Bleibt REST gross,")
    b("   fehlt weiterhin ein Posten - dann ist die naechste Aufgabe,")
    b("   ihn zu finden, und nicht, irgendwas zu beschleunigen.")

_EV_ARTEN = {0: "SYN", 1: "KEY", 2: "REL", 3: "ABS", 4: "MSC"}
_EV_CODES = {(0, 0): "REPORT", (0, 3): "DROPPED",
             (3, 0): "X", (3, 1): "Y", (3, 2): "Z", (3, 3): "RX",
             (3, 4): "RY", (3, 5): "RZ", (3, 16): "HAT0X",
             (3, 17): "HAT0Y", (4, 4): "SCAN", (4, 5): "TIMESTAMP",
             (2, 0): "X", (2, 1): "Y", (2, 8): "WHEEL"}


def _ereignis_name(typ, code):
    """"ABS RX" statt "3/3" - fuer die Aufteilung in Abschnitt L.1b."""
    return "%s %s" % (_EV_ARTEN.get(typ, str(typ)),
                      _EV_CODES.get((typ, code), str(code)))


def _abschnitt_l(b, fe, S, A, fm):
    """WIE LANGE WARTET EIN TASTENDRUCK? (Build 300)

    DER ANLASS, und er steht dreimal im Postfach: "mein joypad 8bitdo
    reagiert manchmal erst recht spaet", "das mit dem joypad noch
    angehen", "egal ob ich per bluetooth receiver angeschlossen habe
    oder direkt per usb kabel am mister".

    Dass es an BEIDEN Anschlusswegen auftritt, schliesst die
    Funkstrecke aus. Was bleibt, ist der Eingabeweg im Frontend - und
    ueber den hat dieser Bench bis heute KEINE EINZIGE ZAHL gesagt.
    Genau deshalb steht hier ein Abschnitt und kein Umbau: an einem
    Weg zu schrauben, von dem man nichts gemessen hat, ist in diesem
    Projekt schon zweimal schiefgegangen (Abschnitt E erzaehlt die
    Geschichte, und Build 299 hat sie wiederholt - dort stand eine
    Messung vom Entwicklungsrechner gegen die Wirklichkeit auf dem
    Geraet, und die Wirklichkeit hat gewonnen).

    GEMESSEN WIRD OHNE TASTENDRUCK, und das ist der Trick an diesem
    Abschnitt: niemand sitzt beim Bench am Pad. Gemessen wird deshalb
    nicht die Reaktion, sondern das FENSTER, in dem keine Reaktion
    moeglich ist - die Zeit zwischen zwei Blicken auf die
    Eingabegeraete. Ein Druck, der genau nach einem Blick ankommt,
    wartet genau diese Zeit. Das ist die Obergrenze, sie ist
    reproduzierbar, und sie haengt an keiner Hand.

    DREI TEILE:
      1) was ein Blick selbst kostet, wenn nichts anliegt
      2) wie lange das Fenster zwischen zwei Blicken ist, je Ansicht
      3) welche Wiederholrate das Frontend daraus ableitet - und ob
         sie zu dem passt, was es zeichnen kann (das war der Fehler
         aus Build 297, nur damals fuer eine Richtung)
    """
    b("")
    b("-" * 62)
    b(" L  Wie lange wartet ein Tastendruck? (Build 300-303)")
    b("-" * 62)
    import fe.input as _FI
    inp = getattr(fe, "inp", None)
    if inp is None:
        b("   -- keine Eingabe geoeffnet")
        return

    # --- 0) WELCHE GERAETE sind ueberhaupt offen? -------------------
    #
    # Steht zuerst, weil es die Frage beantwortet, die bei einem
    # 8bitdo zuerst kommt: meldet es sich als EIN Geraet oder als
    # mehrere? Ein Pad, das zusaetzlich als Tastatur erscheint, wird
    # zweimal abgefragt - und die Rueckmeldung "reagiert manchmal
    # spaet" sieht bei zwei Quellen anders aus als bei einer.
    # BUILD 306: DAS FELD HEISST devices, NICHT devs.
    #
    # Hier stand getattr(inp, "devs", []) - ein Feld, das es in
    # fe/input.py nie gegeben hat. getattr() liefert dann die Vorgabe,
    # also eine leere Liste, und der Bericht schrieb in JEDEM Lauf
    # "Offene Eingabegeraete 0". Nachgesehen: read_action() arbeitet
    # mit self.devices (ein dict), angelegt in __init__ als
    # "self.devices = {}".
    #
    # DAS WAR NICHT NUR EINE FALSCHE ZAHL. Teil 1 dieses Abschnitts
    # misst "ein Blick ohne Warten" - und ohne ein einziges Geraet
    # nimmt read_action() den Zweig "if not fds: time.sleep(...)".
    # Gemessen wurde also der Preis des LEEREN Wegs, nicht der Preis,
    # auf seine Pads zu sehen. Genau in dem Abschnitt, der die
    # Eingabe-Verzoegerung erklaeren soll.
    #
    # Dieselbe Sorte wie der tote Haken aus Build 305: der Wert sah
    # nach "nichts zu berichten" aus, war aber "nicht gemessen".
    # getattr() mit Vorgabe ist dafuer gebaut, eine aeltere Fassung zu
    # ueberleben - und verschweigt dabei einen Tippfehler.
    _dv = getattr(inp, "devices", None)
    if isinstance(_dv, dict):
        geraete = list(_dv.values())
    else:
        geraete = list(_dv or [])
    b("   Offene Eingabegeraete                     %d" % len(geraete))
    for d in geraete[:8]:
        art = "Tastatur" if getattr(d, "is_kbd", True) else "Pad"
        achsen = len(getattr(d, "axis", {}) or {})
        # DER NAME (Build 320). Bisher stand hier nur "event4" - und
        # an einem Dateinamen sieht man nicht, WAS das Geraet ist. Der
        # Bench vom 13.11. hat event4 mit 5150 Meldungen/s gezeigt;
        # dass das der Bewegungssensor des Pads ist, war ein SCHLUSS
        # aus der Rate. Mit dem Namen steht es da.
        b("     %-8s %-8s %d Achsen  %s"
          % (art, os.path.basename(str(getattr(d, "path", "?")))[:8],
             achsen, str(getattr(d, "name", "?"))[:38]))
    if len(geraete) > 8:
        b("     ... und %d weitere" % (len(geraete) - 8))
    # WAS GAR NICHT ERST GEOEFFNET WURDE (Build 320). Ein Geraet ohne
    # Tasten kann keine Eingabe liefern, aber sehr wohl tausende
    # Meldungen in der Sekunde - und jede davon wurde auf dem Faden
    # gelesen, der auch zeichnet. Steht hier ein Geraet, das ein Pad
    # IST, dann hat der Filter in fe/input.py zu viel weggenommen -
    # bitte genau diese Zeile zurueckmelden.
    try:
        from fe import input as _eingabe
        _weg = list(getattr(_eingabe, "UEBERSPRUNGEN", ()))
    except Exception:                                    # noqa: BLE001
        _weg = None
    # BUILD 321: zwei Zeilen zur Meldung "die ersten 10 sekunden das
    # joypad manchmal wie eingefroren". Ob die Zeitstempel auf der Uhr
    # von time.monotonic() liegen (sonst fehlt in LATENZ und
    # EINGABE-STAU die Zeit, die ein Druck beim Kernel lag), und wie oft
    # der Kernel seit dem Start Ereignisse weggeworfen hat.
    _mono = sum(1 for d in geraete if getattr(d, "uhr_monoton", False))
    b("   Zeitstempel auf monotoner Uhr             %d von %d"
      % (_mono, len(geraete)))
    # Build 322: hat der Kernel die ungenutzten Achsen abbestellt
    # bekommen (EVIOCSMASK)? Nur Geraete mit Achsen zaehlen.
    _mit_achsen = [d for d in geraete if getattr(d, "axis", None)]
    b("   Nur genutzte Achsen bestellt (Maske)      %d von %d"
      % (sum(1 for d in _mit_achsen if getattr(d, "maske_gesetzt", False)),
         len(_mit_achsen)))
    _sd = dict(getattr(inp, "syn_dropped", None) or {})
    b("   Vom Kernel verworfen (SYN_DROPPED)        %d"
      % sum(_sd.values()))
    for _pf, _n in sorted(_sd.items()):
        b("     %-8s %d mal" % (os.path.basename(str(_pf))[:8], _n))
    if _weg is None:
        b("   Uebersprungene Geraete                    nicht lesbar")
    else:
        b("   Uebersprungene Geraete                    %d" % len(_weg))
        for _pf, _nm, _gr in _weg[:8]:
            b("     %-8s %-24s %s"
              % (os.path.basename(str(_pf))[:8], str(_gr)[:24],
                 str(_nm)[:38]))

    # --- 1b) WIE GESPRAECHIG SIND DIE GERAETE? (Build 306) ----------
    #
    # DIE ZAHL, DIE SEINEN BEFUND ENTSCHEIDET. Nutzermeldung vom
    # 07.11.: "wenn ich hoch und runter scrolle und dann mal eine
    # richtung gedrueckt halte und dann nach oben gedrueckt halte
    # reagiert manchmal die eingabe ueberhaupt nicht! oder sehr
    # langsam und dauert lange".
    #
    # WARUM DAS HIERHER GEHOERT. read_action() muss die Warteschlange
    # LEEREN, bevor sie eine faellige Wiederholung durchlaesst - sonst
    # geht ein Loslassen dahinter verloren (Build 277). Geleert wird
    # bis zu LEEREN_MAX mal, und zwar auf DEM FADEN, DER AUCH ZEICHNET.
    #
    # Reisst der Strom nie ab, laeuft diese Schleife immer wieder:
    # select() kehrt sofort zurueck, weil etwas anliegt, und keines
    # dieser Ereignisse ist eine Aktion. Der Kommentar bei Build 280
    # nennt das Geraet, an dem das zuerst auffiel - einen Nintendo Pro
    # Controller, der ein zweites Eingabegeraet fuer seine Lagesensoren
    # mitbringt: "Die Lagesensoren senden dauernd, und keines ihrer
    # Ereignisse ist eine Aktion."
    #
    # Gezaehlt wird deshalb, wieviele ROHE Ereignisse je Sekunde
    # ankommen, OHNE dass jemand eine Taste drueckt. Ist die Zahl
    # klein, ist der Verdacht erledigt. Ist sie gross, ist der eigene
    # Lesefaden nicht Geschmack, sondern notwendig.
    #
    # Verbraucht werden die Ereignisse gefahrlos: beim Bench drueckt
    # niemand, und das Frontend wartet.
    b("")
    b("   1b) Wie gespraechig sind die Geraete? (Build 306)")
    if not geraete:
        b("      -- kein Geraet offen, nichts zu zaehlen")
    else:
        # BUILD 321: EINE SEKUNDE STATT 0,3, UND RICHTIG GEZAEHLT. Hier
        # stand "_EV = 24  # sizeof(struct input_event), 32 bit" - das
        # ist die Groesse auf einem 64-Bit-Rechner. Auf dem DE10-Nano
        # (armv7l) ist ein Ereignis 16 Byte gross (fe/input.py rechnet
        # es mit struct.calcsize aus). Gezaehlt wurde also ein Drittel
        # zu wenig: aus "127 je Sekunde" im Bericht vom 14.11. werden
        # rund 190, und die 5150 des Bewegungssensors am 13.11. waren
        # eher 7700. Dazu jetzt die Aufteilung nach Art und Code - sie
        # sagt, WOHER der Strom kommt, und ob man ihn im Kernel
        # abbestellen koennte (EVIOCSMASK).
        _mess_s = 1.0
        _zahl = {}
        _arten = {}
        _t_end = time.monotonic() + _mess_s
        _fds = {}
        for d in geraete:
            try:
                _fds[d.fd] = d
            except Exception:                            # noqa: BLE001
                pass
        _EV = _FI.EVENT_SIZE
        try:
            while time.monotonic() < _t_end and _fds:
                _r, _, _ = _select.select(list(_fds), [], [], 0.01)
                for _fd in _r:
                    try:
                        _data = os.read(_fd, _EV * 64)
                    except OSError:
                        continue
                    _zahl[_fd] = _zahl.get(_fd, 0) + max(1, len(_data) // _EV)
                    _je = _arten.setdefault(_fd, {})
                    for _off in range(0, len(_data) - _EV + 1, _EV):
                        _e = struct.unpack_from(_FI.EVENT_FMT, _data, _off)
                        _k = (_e[2], _e[3])
                        _je[_k] = _je.get(_k, 0) + 1
        except Exception as e:                           # noqa: BLE001
            b("      -- nicht messbar (%s)" % type(e).__name__)
        _summe = 0
        for _fd, d in _fds.items():
            _n = _zahl.get(_fd, 0)
            _summe += _n
            b("      %-28s %6d Ereignisse = %7.0f je Sekunde"
              % (os.path.basename(str(getattr(d, "path", "?")))[:28],
                 _n, _n / _mess_s))
            _je = _arten.get(_fd) or {}
            for (_typ, _code), _m in sorted(_je.items(),
                                            key=lambda kv: -kv[1])[:5]:
                b("         %-22s %7.0f je Sekunde"
                  % (_ereignis_name(_typ, _code), _m / _mess_s))
        b("      %-28s %6d            = %7.0f je Sekunde"
          % ("zusammen", _summe, _summe / _mess_s))
        b("")
        if _summe == 0:
            b("      ZU LESEN ALS: die Geraete schweigen, wenn niemand")
            b("      drueckt. Dann kostet das Leeren nichts, und der")
            b("      Verdacht auf einen Dauerstrom ist ausgeraeumt -")
            b("      die Verzoegerung kommt dann allein aus der")
            b("      Schrittdauer (Abschnitt J).")
        else:
            _je_schritt = _summe / _mess_s * 0.055
            b("      ZU LESEN ALS: bei einem Schritt von 55 ms liegen")
            b("      im Schnitt %.0f Ereignisse vor, wenn der" % _je_schritt)
            b("      Zeichenfaden das naechste Mal hinsieht. Jedes")
            b("      davon muss er lesen und verwerfen, BEVOR er den")
            b("      echten Tastendruck findet - und das auf dem")
            b("      Faden, der auch zeichnet. Liegt die Zahl ueber")
            b("      LEEREN_MAX (%d), reisst der Strom nicht ab, und"
              % getattr(_FI, "LEEREN_MAX", 64))
            b("      dann ist ein eigener Lesefaden die Abhilfe.")

    # --- 1) was ein BLICK kostet, wenn nichts anliegt ---------------
    #
    # read_action(timeout=0) ist der Blick ohne Warten. Kostet er
    # selbst schon viel, waere das ein Posten im Scrollschritt - und
    # dann waere die Abhilfe eine andere als bei einem langen Fenster.
    N = 200
    t0 = time.perf_counter()
    for _ in range(N):
        try:
            inp.read_action(timeout=0)
        except Exception:                                # noqa: BLE001
            b("   ein Blick ohne Warten                 -- nicht messbar")
            N = 0
            break
    if N:
        je_blick = (time.perf_counter() - t0) / N * 1000.0
        b("   ein Blick ohne Warten                  %8.3f ms" % je_blick)
        b("     (%d Messungen; das ist der Preis des HINSEHENS," % N)
        b("      nicht die Wartezeit - die steht unter 2)")

    # --- 2) das FENSTER zwischen zwei Blicken -----------------------
    #
    # Hier wird ein echter Scrollschritt gefahren und dabei gezaehlt,
    # wie viel Zeit zwischen zwei read_action-Aufrufen verstreicht.
    # Gemessen wird mit einem Haken an read_action, nicht mit einer
    # Zahl im Betrieb: der Bench darf umhaengen, das Frontend soll
    # nichts davon merken.
    b("")
    b("   2) Fenster ohne Blick auf das Pad - je Ansicht")
    b("      Ein Druck, der direkt nach einem Blick ankommt, wartet")
    b("      so lange. Das ist die Obergrenze, nicht der Mittelwert.")
    echt_read = inp.read_action
    letzter = [0.0]
    luecken = []
    je_ansicht = {}             # Ansicht -> (Mittel, Groesstes) in ms

    def _haken(timeout=None, _e=echt_read):
        jetzt = time.perf_counter()
        if letzter[0]:
            luecken.append((jetzt - letzter[0]) * 1000.0)
        try:
            return _e(timeout=timeout)
        finally:
            letzter[0] = time.perf_counter()

    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    try:
        inp.read_action = _haken
        for seite, name in ((0, "Haupt"), (1, "Liste")):
            fe.page = seite
            if seite == 1:
                if kat_i is None:
                    continue
                fe.cat_i = kat_i
                fe.nav_path = []
            for ansicht in ansichten_der_seite(S, seite):
                try:
                    _wirklich = ansicht_einstellen(fe, seite, ansicht)
                except Exception:                        # noqa: BLE001
                    continue
                if _wirklich != ansicht:
                    # Siehe ansichten_der_seite(): lieber keine Zeile
                    # als eine unter falschem Namen.
                    continue
                _schritt = schritt_funktion(fe, seite)
                del luecken[:]
                letzter[0] = 0.0
                try:
                    # Warmlaufen, dann messen - dieselbe Reihenfolge
                    # wie in Abschnitt J, und aus demselben Grund.
                    for i in range(10):
                        _schritt(i)
                        inp.read_action(timeout=0)
                    del luecken[:]
                    letzter[0] = 0.0
                    for i in range(30):
                        _schritt(i)
                        inp.read_action(timeout=0)
                except Exception as e:                   # noqa: BLE001
                    b("      %-20s -- uebersprungen (%s)"
                      % (name + " " + ansicht, type(e).__name__))
                    continue
                if not luecken:
                    continue
                mittel = sum(luecken) / len(luecken)
                # DEN BODEN HIER RECHNEN, NICHT SPAETER.
                #
                # BUILD 301: die erste Fassung hat das in Teil 3
                # nachgeholt - und dort stand dann der Eingabe-Zustand
                # der ZULETZT gesetzten Ansicht, nicht der jeweils
                # berichteten. Im Bericht sah man das daran, dass
                # "Haupt liste (down)" einen Boden von 250 ms bekam,
                # also den Seiten-Boden, obwohl hoch/runter in der
                # Liste eine einzelne Zeile bewegt.
                #
                # Hier stimmt er von selbst: _schritt() hat gerade
                # gezeichnet, und der Zeichenweg meldet der Eingabe
                # dabei, welche Richtungen eine ganze Seite bewegen
                # (_seiten_aktionen_melden()). Ein Zustand, den man
                # nachbauen muss, ist ein Zustand, den man falsch
                # nachbaut.
                seiten = set(getattr(inp, "seiten_aktionen", ()) or ())
                # Die Aktion, die EINEN Eintrag bewegt: im Raster und
                # in der Galerie links/rechts, in der Liste hoch/runter.
                act = "right" if "right" not in seiten else "down"
                boden = noetig = None
                if hasattr(inp, "zeichenzeit_melden"):
                    try:
                        _vorher_zz = dict(getattr(inp, "_zeichenzeit",
                                                  {}) or {})
                        # BUILD 302: auch die Proben sichern und
                        # leeren. Seit Build 302 haelt die Eingabe die
                        # letzten Messungen je Aktion auf (siehe
                        # REPEAT_MESS_AUSREISSER in fe/input.py). Ohne
                        # das Leeren wuerden die Werte der VORIGEN
                        # Ansicht mitzaehlen, und die Tabelle wuerde
                        # Zahlen zeigen, die zu keiner Ansicht gehoeren
                        # - derselbe Fehler wie der aus Build 301 eine
                        # Zeile darueber, nur eine Ebene tiefer.
                        _vorher_zp = dict(getattr(inp, "_zeichenproben",
                                                  {}) or {})
                        inp._zeichenzeit = {}
                        inp._zeichenproben = {}
                        # BUILD 302: DIE ECHTEN LUECKEN EINSPEISEN,
                        # nicht den Mittelwert achtmal.
                        #
                        # Bis Build 301 stand hier der Mittelwert, so
                        # oft wiederholt, wie das Fenster lang ist. Das
                        # war richtig, solange der Boden an einem
                        # Mittelwert hing - er haette bei echten Werten
                        # dasselbe ergeben. Seit Build 302 haengt er an
                        # einem hohen Quantil ueber die letzten
                        # Messungen, und ein achtmal wiederholter
                        # Mittelwert hat per Bauart KEINE Streuung: der
                        # Bericht wuerde also genau die Groesse
                        # verschweigen, um die es geht. Eingespeist
                        # werden deshalb die letzten tatsaechlich
                        # gemessenen Luecken, in ihrer Reihenfolge.
                        _fenster = max(1, int(
                            getattr(_FI, "REPEAT_MESS_FENSTER", 8) or 8))
                        for _l in luecken[-_fenster:]:
                            inp.zeichenzeit_melden(act, _l / 1000.0)
                        frist = (getattr(inp, "_zeichenzeit", {})
                                 or {}).get(act)
                        frist = mittel if frist is None else frist * 1000.0
                        boden = inp._repeat_floor(act) * 1000.0
                        noetig = frist * getattr(
                            _FI, "REPEAT_MESS_RESERVE", 1.15)
                        inp._zeichenzeit = _vorher_zz
                        inp._zeichenproben = _vorher_zp
                    except Exception:                    # noqa: BLE001
                        boden = noetig = None
                je_ansicht[name + " " + ansicht] = (
                    mittel, max(luecken), act, boden, noetig, frist)
                b("      %-20s Mittel %6.2f ms, groesstes %6.2f ms"
                  % (name + " " + ansicht, mittel, max(luecken)))
    finally:
        inp.read_action = echt_read

    # --- 3) passt die Wiederholrate zu dem, was gezeichnet wird? ----
    #
    # DAS WAR DER FEHLER AUS BUILD 297, und er ist dieselbe Sorte:
    # das Frontend fragt in einem Takt nach, den es nicht zeichnen
    # kann, und die faelligen Wiederholungen stauen sich. Damals
    # teilten sich hoch und runter EINEN Messwert; seither hat jede
    # Richtung ihren eigenen. Hier steht, was dabei herauskommt -
    # und nebeneinander, was ein Schritt wirklich kostet.
    b("")
    b("   3) angeforderte Wiederholrate gegen gemessene Zeichendauer")
    # DIE ECHTE RECHNUNG, NICHT EINE NACHGEBAUTE. Beim Bench drueckt
    # niemand eine Taste, also hat _zeichenzeit noch nichts gesehen.
    # Statt die Formel hier ein zweites Mal hinzuschreiben (der Fehler,
    # den dieses Projekt in Build 298 fuenfmal bei Testhelfern gemacht
    # hat), werden die GEMESSENEN Schrittdauern aus Teil 2 durch
    # zeichenzeit_melden() geschickt und danach _repeat_floor() gefragt.
    # Der Zustand wird hinterher zurueckgestellt - der Bench darf
    # umhaengen, der Betrieb soll nichts davon merken.
    _sichern = dict(getattr(inp, "_zeichenzeit", {}) or {})
    try:
        from fe.settings import load_scroll_tempo as _tempo
        faktor = float(_tempo())
    except Exception:                                    # noqa: BLE001
        faktor = 1.0
    b("      Scrollgeschwindigkeit (Build 256): %.2f" % faktor)
    b("      Reserve (REPEAT_MESS_RESERVE):     %.2f"
      % getattr(_FI, "REPEAT_MESS_RESERVE", 1.15))
    b("      Boeden: normal %.0f ms, Seite %.0f ms, Minimum %.0f ms"
      % (getattr(_FI, "REPEAT_FLOOR", 0) * 1000,
         getattr(_FI, "REPEAT_FLOOR_PAGE", 0) * 1000,
         getattr(_FI, "REPEAT_FLOOR_MIN", 0) * 1000))
    b("      Minimum bei hoeherem Tempo (Build 302): %.1f ms"
      % (getattr(_FI, "REPEAT_FLOOR_BILD", 0) * 1000))
    b("      Messfenster / geduldete Ausreisser: %d / %d"
      % (getattr(_FI, "REPEAT_MESS_FENSTER", 0),
         getattr(_FI, "REPEAT_MESS_AUSREISSER", 0)))
    b("")
    if je_ansicht:
        b("      %-22s %9s %9s %9s %9s %7s %9s"
          % ("Ansicht (Aktion)", "Mittel", "Frist", "noetig", "Boden",
             "reicht", "groesstes"))
        for ans in sorted(je_ansicht):
            (mittel_ms, groesstes_ms, act, boden, noetig,
             frist_ms) = je_ansicht[ans]
            if boden is None:
                b("      %-22s -- nicht berechenbar" % (ans,))
                continue
            passt = "ja" if boden + 1e-9 >= noetig else "NEIN"
            b("      %-22s %6.2f ms %6.2f ms %6.2f ms %6.2f ms %7s "
              "%6.2f ms"
              % (ans + " (" + act + ")", mittel_ms, frist_ms, noetig,
                 boden, passt, groesstes_ms))
        b("")
        b("      'Mittel' ist der Durchschnitt der gemessenen")
        b("      Schritte, 'Frist' der Wert, den die Eingabe daraus")
        b("      macht: seit Build 302 der zweitgroesste der letzten")
        b("      acht Messungen statt des Mittels. 'noetig' ist")
        b("      Frist x Reserve, 'Boden' der tatsaechlich")
        b("      angeforderte Abstand.")
        b("")
        b("      LIEGT DER BODEN UNTER 'noetig', fordert das Frontend")
        b("      mehr an, als es zeichnen kann, und die faelligen")
        b("      Wiederholungen stauen sich. Genau dieser Fehler stand")
        b("      bis Build 300 in _tempo_anwenden().")
        b("")
        b("      LIEGT DER BODEN DEUTLICH DARUEBER, ist es der")
        b("      umgekehrte Fehler: es koennte schneller, tut es aber")
        b("      nicht. Bis Build 301 zog REPEAT_FLOOR_MIN jeden Boden")
        b("      auf 40 ms hoch, womit die eingestellte")
        b("      Scrollgeschwindigkeit ueberall wirkungslos war, wo ein")
        b("      Schritt billiger als 40 ms ist.")
        b("")
        b("      'Frist' GEGEN 'Mittel' ist das Mass fuer die")
        b("      Gleichmaessigkeit. Liegen sie zusammen, laufen die")
        b("      Schritte ruhig. Ist die Frist viel groesser, ist")
        b("      mindestens jeder vierte Schritt teuer - das kommt")
        b("      dann nicht aus der Wiederholrate, sondern von etwas,")
        b("      das NEBENHER laeuft (siehe Teil 4). Und 'groesstes'")
        b("      ueber der Frist ist der NORMALFALL und kein Fehler:")
        b("      genau einen Ausreisser je Fenster soll die Frist")
        b("      ausblenden.")
    # --- 4) wer laeuft NEBENHER? -----------------------------------
    #
    # BUILD 301, und das ist der Teil, der den gemeldeten Befund
    # erklaert: "fuehlt sich an als wuerde das Frontend immer neu
    # berechnen oder nachrechnen". Es rechnet auch - auf dem zweiten
    # Kern. Abschnitt C nennt 709 ms fuer EINE Miniatur, Abschnitt B
    # 202,7 ms je Durchgang, und Abschnitt J weist
    # "_schreib_arbeiter > _thumb_cache_put" mitten im Scrollschritt
    # aus. Seit Build 301 pausiert der Arbeiter, solange eine Taste
    # gehalten wird - hier steht, ob er das wirklich getan hat.
    b("")
    b("   4) Hintergrundarbeit waehrend der Eingabe (Build 301, 302, 303)")
    # BUILD 303: DIE TASTE WIRD JETZT GEHALTEN.
    #
    # In den Berichten 16 und 17 stand hier zweimal "Pausen des
    # Schreib-Arbeiters 0", und das war keine Auskunft: beim Bench
    # drueckt niemand, also kann die Pause aus Build 301 gar nicht
    # greifen. Zwei Builds lang war damit unbekannt, ob die Pause im
    # Betrieb ueberhaupt etwas tut - und eine Zahl, die in jedem Fall
    # 0 ist, ist keine Messung.
    #
    # NACHGESTELLT WIRD DER ECHTE HERGANG, in dieser Reihenfolge:
    #   1. langsam blaettern -> der Arbeiter bekommt Auftraege,
    #   2. Taste halten      -> er muss pausieren.
    # Die zweite Haelfte allein wuerde nichts zeigen: waehrend des
    # Scrollens werden noch nicht gerechnete Cover uebersprungen
    # (Build 244), es kommen also keine neuen Auftraege dazu. Genau
    # darum muss die Schlange VORHER gefuellt werden.
    #
    # UND DER ZUSTAND WIRD HERGESTELLT, NICHT UMGANGEN: gesetzt wird
    # _last_input_time, woraus der Zeichenweg _defer_uncached selbst
    # neu rechnet. Ein von Hand gesetzter Schalter haette in Build 300
    # schon einmal einen Test gruen gemacht, der nichts prueft.
    try:
        _p_vor = A.schreib_pausen_stand()
        _st = getattr(A, "thumb_schreib_stand", None)
        _q_vor = _st()[0] if _st is not None else -1
        _schritt4 = None
        try:
            fe.page = 1 if kat_i is not None else 0
            if kat_i is not None:
                fe.cat_i = kat_i
                fe.nav_path = []
            fe.ansicht_setzen("liste") if fe.page == 1 \
                else fe.ansicht_haupt_setzen("liste")
            _schritt4 = schritt_funktion(fe, fe.page)
        except Exception:                                # noqa: BLE001
            _schritt4 = None
        if _schritt4 is None:
            b("      -- kein Schritt herstellbar, uebersprungen")
        else:
            # 1) Schlange fuellen - OHNE gehaltene Taste.
            fe._last_input_time = 0.0
            for _i in range(14):
                _schritt4(_i)
            _q_gefuellt = _st()[0] if _st is not None else -1
            # 2) Und jetzt halten.
            _p_mitte = A.schreib_pausen_stand()
            for _i in range(40):
                fe._last_input_time = time.monotonic()
                _schritt4(_i)
            _p_nach = A.schreib_pausen_stand()
            # BUILD 321: DIE LAUFENDE PAUSE MITZAEHLEN. Bis Build 320
            # zaehlte fe/art.py eine Pause erst an ihrem ENDE - und die
            # kommt erst nach dem Loslassen oder nach 3 Sekunden. 40
            # Schritte zu 38 ms sind 1,5 Sekunden: abgelesen wurde
            # mitten in der Pause, und dort stand 0 (Bericht vom
            # 14.11.). Jetzt zaehlt der Beginn, und ob gerade pausiert
            # wird, steht in einer eigenen Zeile.
            _laeuft_fn = getattr(A, "schreib_pause_laeuft", None)
            _laeuft = _laeuft_fn() if _laeuft_fn is not None else None
            _q_nach = _st()[0] if _st is not None else -1
            b("      Auftraege in der Schlange vorher    %d" % _q_vor)
            b("      nach 14 Schritten ohne Taste        %d" % _q_gefuellt)
            b("      nach 40 gehaltenen Schritten        %d" % _q_nach)
            b("      Pausen VOR dem Halten               %d" % _p_mitte[0])
            b("      Pausen NACH 40 gehaltenen Schritten %d"
              % _p_nach[0])
            b("      Arbeiter pausiert gerade            %s"
              % ("ja, seit %.0f ms" % (_laeuft * 1000.0)
                 if _laeuft is not None else "nein"))
            b("      dabei gewartet                  %8.3f s"
              % (_p_nach[1] - _p_mitte[1]))
            b("      Pausentakt / Obergrenze         %5.0f ms / %.1f s"
              % (getattr(A, "SCHREIB_PAUSE_TAKT", 0) * 1000.0,
                 getattr(A, "SCHREIB_PAUSE_MAX", 0)))
            b("")
            _neu = _p_nach[0] - _p_mitte[0]
            if _laeuft is not None and _neu == 0:
                # Kann mit der Zaehlung ab Beginn eigentlich nicht mehr
                # vorkommen - steht hier, damit eine aeltere art.py
                # nicht wieder "pausiert nicht" meldet.
                _neu = 1
            if _q_gefuellt <= 0 and _neu == 0:
                b("      ZU LESEN ALS: die Schlange war leer, es gab")
                b("      also nichts zu pausieren. Das ist kein Befund")
                b("      ueber die Pause - bei einer Sammlung, deren")
                b("      Miniaturen alle schon geschrieben sind, hat")
                b("      der Arbeiter im Alltag nichts zu tun, und")
                b("      dann kann Build 301 auch nichts verbessern.")
            elif _neu > 0:
                b("      ZU LESEN ALS: die Pause GREIFT - der Arbeiter")
                b("      hat %d mal angehalten, waehrend gescrollt" % _neu)
                b("      wurde. Das ist der Beweis, der in den")
                b("      Berichten 16 und 17 gefehlt hat.")
            else:
                b("      ZU LESEN ALS: es lagen %d Auftraege an und der"
                  % _q_gefuellt)
                b("      Arbeiter hat trotzdem NICHT pausiert. Dann")
                b("      greift die Pause nicht, und Build 301 ist an")
                b("      dieser Stelle wirkungslos - nachzusehen waere")
                b("      _navigation_aktiv() in fe/art.py.")
        _ = _p_vor
    except Exception as e:                               # noqa: BLE001
        b("      -- nicht abfragbar (%s)" % type(e).__name__)

    b("")
    b("   ZU LESEN ALS: liegt das groesste Fenster aus 2) deutlich")
    b("   ueber einer Bildperiode (16,6 ms laut H.3), dann ist das")
    b("   die Zeit, die ein Druck im schlechtesten Fall wartet - und")
    b("   zwar unabhaengig vom Pad, vom Kabel und vom Funk. Abhilfe")
    b("   ist dann entweder ein billigerer Schritt (Abschnitt J sagt,")
    b("   wo) oder das Lesen in einem eigenen Faden. Was von beidem,")
    b("   entscheidet diese Zahl - nicht ein Gefuehl.")


def _abschnitt_k(b, fe, S, A):
    """Welche Fuellaufrufe macht ein Scrollschritt - und wieviele?
    (Build 241)

    WARUM DIESER ABSCHNITT NOETIG WURDE, und das ist eine Rechnung, die
    nicht aufging. Im Bericht vom 04.10. steht fuer die Listenansicht
    "karten 13,81 ms". Nach dem Kostenmodell aus Abschnitt H und I
    muessten es rund drei sein:

        5 Aufrufe x 0,40 ms Aufruf-Overhead      = 2,0 ms
        174.000 Punkte x 0,0000057 ms            = 1,0 ms

    Zwischen 3 und 13,81 liegen zehn Millisekunden, und die sind in
    JEDEM Schritt da. Woran das liegt, liess sich auf dem
    Entwicklungsrechner nicht feststellen - dort kostet derselbe
    Schritt 1,36 ms statt 39, und die Unterschiede verschwinden im
    Rauschen. Also wird es hier gemessen, auf dem Geraet.

    DAS COVER WIRD UNTERGESCHOBEN. Ohne Cover ist diese Messung blind:
    der Rahmen um das Cover, der Schlagschatten darunter und die
    Aussparung in der Karte entstehen nur, wenn get_scaled() etwas
    liefert. Genau diese Teile sind der Gegenstand. Es wird ein
    ERZEUGTES Bild benutzt, nicht eines von der Karte - gemessen werden
    soll der Zeichenweg, nicht das Dekodieren (das steht in Abschnitt
    C und D).

    ZWEI DURCHGAENGE SEIT BUILD 245 - und der zweite fehlte, was ein
    ganzes Build unsichtbar gemacht hat. Build 244 spart beim
    Schnellscrollen die Flaeche des Cover-Kastens aus; gemessen
    (tools/diag_panel_kurzweg.py) fallen die gefuellten Bytes dabei von
    2,71 auf 0,66 MB. Im Geraetebericht vom 04.10. war davon NICHTS zu
    sehen - karte_mit_schatten stand mit 8,840 ms sogar minimal ueber
    den 8,295 ms des Vorberichts. Der Grund ist dieser Abschnitt
    selbst: er schiebt bei JEDEM Aufruf ein Cover unter, und der kurze
    Weg greift ausdruecklich nur, wenn KEINES da ist. Gemessen wurde
    also zweimal derselbe Pfad, und der Unterschied war Rauschen.

    Deshalb laeuft jede Ansicht jetzt zweimal:

        mit Cover        get_scaled() liefert ein erzeugtes Bild
        Taste gedrueckt  get_scaled() liefert NICHTS und zaehlt
                         _defer_count hoch - genau so verhaelt es
                         sich beim Schnellscrollen mit "Cover sofort"

    Der zweite Durchgang ist der Alltag beim Durchblaettern einer
    grossen Kategorie, und er ist der einzige, in dem der kurze Weg
    ueberhaupt vorkommt. _defer_count wird auf der ArtCache-INSTANZ
    gezaehlt, nicht am Modul - derselbe Fehler hat in Build 244 schon
    einmal eine Messung stillschweigend entwertet.

    UND DER GROESSTE POSTEN WIRD AUFGESCHLUESSELT. 8,840 ms fuer eine
    Karte von 769x945 liessen sich mit dem Kostenmodell aus Abschnitt
    I.1 nicht erklaeren: die Aussparung lag damals schon drin, gezaehlt
    kommt man auf rund 2.450 Zeilen und 0,8 MB, und das Modell (je
    Zeile 0,000576 ms, je MB 2,1 ms) sagt dafuer gut 3 ms. Die Luecke
    ist groesser als der Posten, den Build 244 herausgeholt hat - also
    wird sie benannt, bevor irgendwer sie wegoptimiert: fuer den
    teuersten Aufruf stehen jetzt die C-Aufrufe, die Zeilen, die
    Punkte, das Modell daraus und der ungeklaerte Rest daneben.

    DIE ZAHL DER AUFRUFE IST DIE UEBERTRAGBARE GROESSE. Abschnitt I.3
    misst eine 60x40-Flaeche mit 0,489 ms in C und eine 697x3 mit
    0,318 ms - beides winzige Flaechen. Das ist nicht die Flaeche, das
    ist der Aufruf.

    UND SEIT BUILD 270 WIRD DIE LUECKE AUFGETEILT - das ist der
    naechste Schritt, den die Notiz zu Bench 8 vom 04.10. ausdruecklich
    verlangt hat: "Naechster Schritt ist nicht optimieren, sondern
    messen."

    Die Lage: im A/B-Lauf mit Build 268 steht karte_mit_schatten in der
    Listenansicht mit 12,15 ms (alter Kernel) bzw. 12,55 ms (neuer),
    das Modell erklaert 3,64 ms - rund 8,5 ms sind unbenannt, in JEDEM
    Schritt, auf BEIDEN Kerneln. Das ist der groesste unbenannte Posten
    im ganzen Bericht, und er ist seit Bench 8 unveraendert da.

    "Ungeklaert" sagt aber nicht, WO. Zwei Moeglichkeiten, und sie
    fuehren zu genau entgegengesetzten Abhilfen:

      * Die Zeit steckt in der VORBEREITUNG in Python - die
        Zeilenschleife ueber die Eckenzeilen (einzug() je Zeile), das
        Buendeln, der Bau des Tupels fuer C. Dann hilft nur, weniger
        vorzubereiten; eine kleinere Flaeche aendert nichts.
      * Die Zeit steckt IM C-Aufruf, und zwar in der ZAHL der
        Rechtecke - bei einer Karte mit Radius 96 sind das einige
        hundert Streifen von je einer Zeile. Dann hilft
        Zusammenfassen.

    Gemessen wird das an genau der Stelle, an der es entsteht: der
    C-Fueller ist ohnehin schon eingehakt (er liefert Zeilen und
    Punkte), und dieser Haken nimmt jetzt zusaetzlich die Zeit und die
    Zahl der Rechtecke. Die Differenz zur gemessenen Gesamtzeit des
    aeussersten Aufrufs IST die Python-Vorbereitung - ohne Schaetzung
    und ohne eine zweite Messstelle.

    EHRLICH DAZU: der Haken kostet je C-Aufruf zwei Uhrabfragen. Bei
    drei Aufrufen je Schritt ist das vernachlaessigbar, bei dreihundert
    waere es der Messwert selbst - deshalb steht die Zahl der Aufrufe
    im Bericht direkt daneben."""
    b("")
    b("-" * 62)
    b(" K  Welche Fuellaufrufe macht ein Scrollschritt? (Build 241,"
      " 245)")
    b("-" * 62)
    fbo = getattr(fe, "fb", None)
    if fbo is None:
        b("   kein Bildspeicher - uebersprungen")
        return
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   keine Kategorie mit Eintraegen - uebersprungen")
        return
    b("   Das Cover ist ERZEUGT, nicht gelesen: hier geht es um den")
    b("   Zeichenweg, nicht um das Dekodieren (Abschnitt C und D).")
    b("   Gezaehlt wird nur der AEUSSERSTE Aufruf - karte_mit_schatten()")
    b("   ruft rect_rounded(), und die ruft rect().")
    b("   ZWEI DURCHGAENGE je Ansicht (Build 245): einmal MIT Cover,")
    b("   einmal mit uebersprungenem Cover - so, wie es sich beim")
    b("   Schnellscrollen verhaelt. Nur im zweiten kommt der kurze Weg")
    b("   aus Build 244 ueberhaupt vor; im Bericht vom 04.10. wurde")
    b("   deshalb zweimal derselbe Pfad gemessen.")
    b("")

    # Das Cover unterschieben. Die Groesse wechselt von Schritt zu
    # Schritt, wie bei echten Boxarts - sonst waere die Aussparung in
    # der Karte immer dieselbe, und das ist der Fall, den es nicht gibt.
    #
    # WO get_scaled() WIRKLICH SITZT (Build 242): auf der ArtCache-
    # INSTANZ, nicht am Modul. Das Bench bekommt absichtlich das MODUL
    # uebergeben (siehe die Begruendung an der Aufrufstelle in
    # frontend.py: original_lesen, _verkleinern und art_path liegen
    # dort), und deshalb stand im ersten Bericht mit Abschnitt K die
    # Zeile "kein Bild-Zwischenspeicher - uebersprungen" - der ganze
    # Abschnitt lief ins Leere, und zwar lautlos.
    #
    # Beide Faelle werden jetzt bedient: ein Modul mit .ART darin, und
    # die Instanz selbst (so ruft tools/test_fuellaufrufe.py es auf).
    _traeger = A
    if not hasattr(_traeger, "get_scaled"):
        _traeger = getattr(A, "ART", None)
    echt_scaled = getattr(_traeger, "get_scaled", None)
    if echt_scaled is None:
        b("   kein Bild-Zwischenspeicher - uebersprungen")
        return
    zaehler = [0]
    puffer = {}

    def _cover(quelle, breite, hoehe, **k):
        zaehler[0] += 1
        aw = max(8, int(breite) - (zaehler[0] % 3) * 7)
        ah = max(8, int(hoehe) - (zaehler[0] % 4) * 5)
        pix = puffer.get((aw, ah))
        if pix is None:
            pix = bytes(bytearray([40, 90, 160, 0])) * aw * ah
            puffer[(aw, ah)] = pix
        return (aw, ah, pix)

    # DER ZWEITE DURCHGANG (Build 245): das Cover wird UEBERSPROCHEN,
    # nicht weggelassen. Der Unterschied entscheidet, welchen Zweig
    # draw_art_panel() nimmt - bei einem fehlenden Cover kommt der
    # Platzhalter, bei einem uebersprungenen der Anfangsbuchstabe aus
    # Build 243, und nur dort kann der kurze Weg aus Build 244 greifen.
    # Gezaehlt wird auf der INSTANZ, denn genau dort liest
    # frontend.py den Zaehler.
    def _cover_uebersprungen(quelle, breite, hoehe, **k):
        _i = _traeger
        _i._defer_count = getattr(_i, "_defer_count", 0) + 1
        return None

    _NAMEN = ("karte_mit_schatten", "rect_rounded_schatten",
              "rect_rounded", "rect", "rect_viele")
    echte = [(n, getattr(fbo, n)) for n in _NAMEN if hasattr(fbo, n)]
    konto = {}
    tiefe = [0]
    # Was INNERHALB des gerade laufenden aeussersten Aufrufs nach C
    # geht: Aufrufe, Zeilen, Punkte. Damit laesst sich der groesste
    # Posten gegen das Kostenmodell aus Abschnitt I.1 halten, statt
    # ihn nur zu benennen.
    aktuell = [None]
    innen = {}
    # BUILD 303: Bytes durch den Zeilenkopierer, je aeusserem Aufruf.
    kopiert = {}
    # BUILD 303: je Kartenmass, wie oft mit Aussparung gerufen.
    aussparung = {}
    # BUILD 305: die Innereien der Kartenvorlage - Bau gegen Treffer.
    vorlage = {}
    teile = {}

    def _haken(name, echt):
        def ersatz(*a, **k):
            if tiefe[0]:
                return echt(*a, **k)
            try:
                if name == "rect_viele":
                    masse = "%d Rechtecke" % len(list(a[0]))
                else:
                    masse = "%dx%d" % (int(a[2]), int(a[3]))
            except Exception:                            # noqa: BLE001
                masse = "?"
            # BUILD 303: WURDE DIE AUSSPARUNG MITGEGEBEN?
            #
            # DIE OFFENE FRAGE DIESES BUILDS, und im Container nicht zu
            # beantworten: dort gibt es keine Cover, also gibt der
            # Aufrufer die Aussparung zu Recht nie mit. Auf dem Geraet
            # entscheidet sie ueber 60 bis 82 Prozent der Kartenbytes
            # (nachgerechnet: 2,83 MB voll, 1,13 MB mit Cover-
            # Aussparung, 0,52 MB mit der Kasten-Aussparung aus
            # Build 244). Ohne diese Zahl bleibt die naechste
            # Verbesserung geraten.
            if name == "karte_mit_schatten":
                _asp = k.get("aussparen") if k else None
                if _asp is None and len(a) >= 9:
                    _asp = a[8]
                _e = aussparung.setdefault(masse, [0, 0])
                _e[0] += 1
                if _asp:
                    _e[1] += 1
            t0 = time.monotonic()
            tiefe[0] += 1
            aktuell[0] = (name, masse)
            try:
                return echt(*a, **k)
            finally:
                aktuell[0] = None
                tiefe[0] -= 1
                e = konto.setdefault((name, masse), [0, 0.0])
                e[0] += 1
                e[1] += time.monotonic() - t0
        return ersatz

    # Der C-Fueller ist die EINE Stelle, an der die Nutzlast wirklich
    # geschrieben wird - rect(), rect_viele(), die Eckenbuendel und das
    # Karte-und-Schatten-Band gehen alle dort hinein. Wer ihn zaehlt,
    # bekommt Zeilen und Punkte ohne jede Schaetzung.
    echt_fueller = getattr(fbo, "flaechen_fueller", None)

    def _haken_fueller(buf, stride, hoehe_, grenze, rechtecke):
        wer = aktuell[0]
        if wer is not None:
            try:
                _rl = tuple(rechtecke)
            except Exception:                            # noqa: BLE001
                _rl = ()
            e = innen.setdefault(wer, [0, 0, 0, 0.0, 0])
            e[0] += 1
            e[1] += sum(int(r[3]) for r in _rl)
            e[2] += sum(int(r[2]) * int(r[3]) for r in _rl)
            e[4] += len(_rl)
            # DIE ZEIT IM C-FUELLER SELBST (Build 270). Siehe den
            # Docstring: ohne diese Zahl ist "ungeklaert" eine Luecke
            # ohne Richtung.
            _t = time.monotonic()
            try:
                return echt_fueller(buf, stride, hoehe_, grenze, _rl)
            finally:
                e[3] += time.monotonic() - _t
        return echt_fueller(buf, stride, hoehe_, grenze, rechtecke)

    # BUILD 303: UND DER ZEILENKOPIERER, aus einem Grund, der zwei
    # Berichte lang in die Irre gefuehrt hat.
    #
    # Der Haken oben sitzt am C-FUELLER. Seit Build 299 kopiert
    # karte_mit_schatten() die Karte aber aus einer Vorlage, statt sie
    # zu fuellen - sie geht also durch den ZEILENKOPIERER, und der war
    # hier nicht eingehakt. Im Bericht stand deshalb bei dem groessten
    # Posten "KEIN C-Aufruf - das Fuellen laeuft hier in Python", und
    # das war schlicht FALSCH: es laeuft in C, nur durch die andere
    # Tuer. Nachgezaehlt im Container trifft die Vorlage in 7 von 7
    # Faellen.
    #
    # Eine Messung, die die Haelfte der Wege nicht kennt, erzeugt
    # keinen leeren Wert, sondern eine falsche Auskunft - und auf die
    # hin haette man an der richtigen Stelle das Falsche getan.
    echt_kopierer = getattr(fbo, "zeilen_kopierer", None)

    def _haken_kopierer(ziel, zstride, quelle, qstride, zx, zy, bb, hh,
                        *rest):
        wer = aktuell[0]
        if wer is not None:
            e = kopiert.setdefault(wer, [0, 0, 0, 0.0])
            e[0] += 1
            e[1] += int(hh)
            e[2] += int(bb) * int(hh)
            # BUILD 319: UND DIE ZEIT, die hier drei Builds lang
            # gefehlt hat.
            #
            # Im Bericht stand "Rest in Python 5,25 ms" - und das war
            # ein NAME, keine Messung. Gerechnet wurde er als
            # "gemessen minus Modell minus Vorlage minus Teile", und
            # das Modell ist ein Preis je Megabyte aus Abschnitt I. Die
            # Zeit IM Kopierer selbst hat niemand genommen. Was davon
            # Python war und was C, liess sich aus der Zeile also gar
            # nicht ablesen - sie hiess nur so.
            #
            # Genau dieselbe Luecke hat Build 270 beim C-FUELLER
            # geschlossen (e[3] dort), und genau deshalb konnte man
            # damals sagen, wo die Zeit steckt. Beim Kopierer wurde es
            # in Build 303 nicht mitgebaut. Der Name einer Marke ist
            # keine Messung - das stand schon ueber Build 291.
            _t = time.monotonic()
            try:
                return echt_kopierer(ziel, zstride, quelle, qstride,
                                     zx, zy, bb, hh, *rest)
            finally:
                e[3] += time.monotonic() - _t
        return echt_kopierer(ziel, zstride, quelle, qstride, zx, zy,
                             bb, hh, *rest)

    # BUILD 305: WO STECKEN DIE SECHS MILLISEKUNDEN?
    #
    # Aus Abschnitt K seines Berichts vom 01.11. (Bench 18):
    #
    #     karte_mit_schatten 769x945                 9.628 ms
    #       C-ZEILENKOPIERER: 4.0 Aufrufe, 1626 Zeilen, 1.06 MB
    #       Modell daraus (2.55 ms/MB Kopie)         3.65 ms
    #       gemessen                                 9.63 ms
    #       ungeklaert                               5.98 ms
    #       mit Aussparung gerufen       20 von 20 mal
    #
    # DAS WIDERLEGT, WAS BUILD 303 VERMUTET HAT. Dort stand "die Karte
    # haengt an der Speicherbandbreite" - mit greifender Aussparung
    # erklaeren die Bytes aber nur 38 Prozent. Die restlichen 6 ms
    # sind etwas anderes, und ohne sie zu benennen waere jede weitere
    # Aenderung geraten.
    #
    # DASSELBE WERKZEUG WIE BUILD 270, der bei rect_viele genau diese
    # Frage geklaert hat ("im C-Fueller selbst" gegen "davor in
    # Python"). Eingehakt werden die zwei Stellen, an denen die
    # Vorlage arbeitet:
    #   _karte_vorlage - anlegen ODER im Zwischenspeicher finden. Ein
    #     Neubau rendert die ganze Karte samt Schattenringen; passiert
    #     das auch nur jeden zwanzigsten Schritt, steht es im Mittel.
    #   _karte_teile   - die bis zu vier Scheiben je Aussparung,
    #     zwischengespeichert nach lueck_rel. Die Cover-Groesse
    #     wechselt von Spiel zu Spiel, also kann dieser Speicher bei
    #     JEDEM Schritt daneben liegen.
    #
    # Gezaehlt wird der NEUBAU daran, dass der Vorlagenspeicher
    # gewachsen ist - nicht an einer Uhr und nicht an einer Vermutung.
    echt_vorlage = getattr(fbo.__class__, "_karte_vorlage", None)
    echt_teile = getattr(fbo.__class__, "_karte_teile", None)

    def _haken_vorlage(self, *a, **k):
        wer = aktuell[0]
        if wer is None:
            return echt_vorlage(self, *a, **k)
        _vor = len(getattr(self, "_kartenvorlagen", None) or ())
        _t = time.monotonic()
        try:
            return echt_vorlage(self, *a, **k)
        finally:
            e = vorlage.setdefault(wer, [0, 0, 0.0])
            e[0] += 1
            if len(getattr(self, "_kartenvorlagen", None) or ()) > _vor:
                e[1] += 1
            e[2] += time.monotonic() - _t

    def _haken_teile(self, *a, **k):
        wer = aktuell[0]
        if wer is None:
            return echt_teile(self, *a, **k)
        _t = time.monotonic()
        try:
            return echt_teile(self, *a, **k)
        finally:
            e = teile.setdefault(wer, [0, 0.0])
            e[0] += 1
            e[1] += time.monotonic() - _t

    # BUILD 319: WARUM "16 VON 20"? - DIE ZWEI MOEGLICHEN GRUENDE,
    # GEZAEHLT.
    #
    # Im Bericht vom 09.11. (Bench 20) steht fuer die Liste bei
    # gedrueckter Taste "mit Aussparung gerufen 16 von 20 mal", und
    # darunter seit Build 303 der Satz "nachzusehen waere, warum _kurz
    # nicht in jedem Schritt gilt (full_redraw_gen in _stand?)". Das
    # ist eine Vermutung mit Fragezeichen, und sie steht dort seit
    # fuenfzehn Builds.
    #
    # _kurz in draw_art_panel() verlangt, dass der STAND des Panels
    # derselbe ist wie im Schritt davor. Zwei Dinge koennen ihn
    # aendern, und sie verlangen entgegengesetzte Abhilfen:
    #
    #   * fb.full_redraw_gen - irgendwer hat den Puffer fuer
    #     ungueltig erklaert. Dann ist der Schritt ein voller Aufbau,
    #     und DAS ist der Haenger, nicht die Karte.
    #   * die GEOMETRIE des Cover-Kastens. cover_box_size() rechnet
    #     die Texthoehe zuerst und gibt dem Cover den Rest, in drei
    #     Stufen. Hat ein Spiel sieben Infozeilen und das naechste
    #     keine, wechselt die Stufe - und der alte Kasten passt nicht
    #     mehr. Das ist dann KEIN Fehler, sondern die Folge davon,
    #     dass die Spalte sich dem Text anpasst.
    #
    # Auf dem Entwicklungsrechner sind es zwanzig von zwanzig: die
    # Eintraege dort haben keine Metadaten, die Stufe wechselt nie.
    # Entscheiden laesst es sich also nur am Geraet - und dort wird es
    # jetzt gezaehlt statt vermutet.
    echt_kasten = getattr(type(fe), "cover_box_size", None)
    kasten = {"letzt": None, "wechsel": 0, "gen": None, "gen_wechsel": 0}

    def _haken_kasten(self, *a, **k):
        r = echt_kasten(self, *a, **k)
        try:
            jetzt = (r[0], r[1])
            if kasten["letzt"] is not None and jetzt != kasten["letzt"]:
                kasten["wechsel"] += 1
            kasten["letzt"] = jetzt
        except Exception:                                # noqa: BLE001
            pass
        return r

    def _durchgang(ansicht, titel):
        """Eine Ansicht einmal durchmessen und berichten. Gibt False
        zurueck, wenn die Ansicht uebersprungen wurde.

        Der Kastenzaehler (Build 319) haengt schon WAEHREND des
        Warmlaufens: gezaehlt wird ein WECHSEL, und der erste
        gemessene Schritt braucht dafuer einen Vorgaenger. Im ersten
        Entwurf hing er erst danach - und der Test zaehlte drei
        Wechsel bei vier fehlenden kurzen Wegen. Der vierte war der
        Sprung vom letzten Warmlauf-Schritt auf den ersten gemessenen."""
        kasten["letzt"] = None
        if echt_kasten is not None:
            # Auf der KLASSE, mit self - eine Methode, kein
            # staticmethod.
            type(fe).cover_box_size = _haken_kasten
        try:
            return _durchgang_innen(ansicht, titel)
        finally:
            if echt_kasten is not None:
                type(fe).cover_box_size = echt_kasten

    def _durchgang_innen(ansicht, titel):
        try:
            if ansicht_einstellen(fe, 1, ansicht) != ansicht:
                # Auf diesem Bild nicht zu haben (Coverflow auf der
                # Roehre) - siehe ansichten_der_seite().
                return False
        except Exception:                                # noqa: BLE001
            return False
        try:
            schritt = schritt_funktion(fe, 1)
            schritt(0)                  # erst zeichnen (siehe Build 239)
            spanne = fenster_spanne(fe, 1)
            for i in range(schritte):           # warmlaufen
                schritt(i % spanne)
        except Exception as e:                           # noqa: BLE001
            b("   %-8s uebersprungen (%s)" % (ansicht, type(e).__name__))
            return False
        konto.clear()
        innen.clear()
        kopiert.clear()
        aussparung.clear()
        vorlage.clear()
        teile.clear()
        aktuell[0] = None
        for n, _e in echte:
            setattr(fbo, n, _haken(n, getattr(fbo, n)))
        if echt_fueller is not None:
            fbo.flaechen_fueller = _haken_fueller
        # BUILD 306: UND DIE ZWEI HAKEN AUS BUILD 305, die dort NIE
        # EINGEHAENGT WURDEN.
        #
        # Im Bericht vom 07.11. fehlte bei karte_mit_schatten die Zeile
        # "AUFGETEILT (Build 305)" - die 7,08 ms blieben unerklaert.
        # Der Grund stand nicht im Code, sondern in meinem Bauskript:
        # dort ersetzte ein str.replace() ein Muster, das es nach
        # Build 304 nicht mehr gab (der lange Kommentar lag inzwischen
        # zwischen 'if' und Zuweisung). str.replace() tut dann
        # STILLSCHWEIGEND NICHTS, und ich hatte an genau dieser Stelle
        # kein assert gesetzt.
        #
        # Die Folge: _haken_vorlage und _haken_teile waren definiert,
        # das Zurueckstellen unten war da - nur eingehaengt wurde
        # nichts. Toter Code, und die Messung sah aus wie "nichts zu
        # berichten" statt wie "nicht gemessen".
        #
        # AUF DER KLASSE, mit self - das sind Methoden, kein
        # staticmethod (siehe die andere Seite dieses Fehlers bei
        # zeilen_kopierer unten und in Build 304/305).
        if echt_vorlage is not None:
            fbo.__class__._karte_vorlage = _haken_vorlage
        if echt_teile is not None:
            fbo.__class__._karte_teile = _haken_teile
        # Build 319: ab hier zaehlen - der Haken selbst haengt schon
        # seit dem Warmlaufen (siehe _durchgang).
        kasten["wechsel"] = 0
        kasten["gen_wechsel"] = 0
        kasten["gen"] = getattr(fbo, "full_redraw_gen", None)
        # Was vorher IN DER INSTANZ stand (meist nichts) - siehe das
        # Zurueckstellen unten.
        _kop_vorher = {}
        if "zeilen_kopierer" in getattr(fbo, "__dict__", {}):
            _kop_vorher["zeilen_kopierer"] = fbo.__dict__["zeilen_kopierer"]
        if echt_kopierer is not None:
            # OHNE staticmethod(), UND DAS IST DER FEHLER AUS DEM
            # BERICHT VOM 31.10. (Build 303, erste Fassung).
            #
            # Hier stand staticmethod(_haken_kopierer). Gesetzt wird
            # aber auf eine INSTANZ, nicht auf die Klasse - und das
            # Deskriptor-Protokoll, das ein staticmethod-Objekt wieder
            # zur Funktion macht, laeuft nur bei einem Zugriff ueber
            # die KLASSE. Im Instanz-Verzeichnis liegt danach das
            # staticmethod-Objekt selbst.
            #
            # AB PYTHON 3.10 IST SO EIN OBJEKT AUFRUFBAR, DAVOR NICHT.
            # Der Container rechnet mit 3.13, das Geraet mit 3.9.6 -
            # hier lief es durch, dort stand im Bericht:
            #
            #     ABSCHNITT K ABGEBROCHEN: TypeError:
            #     'staticmethod' object is not callable
            #
            # und weil der Wiederherstell-Zweig unten denselben Fehler
            # machte, blieb die Instanz fuer den REST des Laufs kaputt:
            # vier von sechs Ansichten in Abschnitt L fielen mit aus.
            #
            # Eine Instanz braucht die Funktion blank. Sie wird dort
            # nicht gebunden, weil das Deskriptor-Protokoll fuer
            # Eintraege im Instanz-Verzeichnis gar nicht gilt.
            fbo.zeilen_kopierer = _haken_kopierer
        try:
            t0 = time.monotonic()
            for i in range(schritte):
                schritt(i % spanne)
                # Build 319: hat DIESER Schritt den Puffer fuer
                # ungueltig erklaert? Ein Vergleich je Schritt.
                _g = getattr(fbo, "full_redraw_gen", None)
                if _g != kasten["gen"]:
                    kasten["gen_wechsel"] += 1
                    kasten["gen"] = _g
            ges = (time.monotonic() - t0) * 1000.0 / schritte
        finally:
            for n, _e in echte:
                setattr(fbo, n, _e)
            if echt_fueller is not None:
                fbo.flaechen_fueller = echt_fueller
            if echt_vorlage is not None:
                fbo.__class__._karte_vorlage = echt_vorlage
            if echt_teile is not None:
                fbo.__class__._karte_teile = echt_teile
            if echt_kopierer is not None:
                # ZURUECKSTELLEN HEISST WEGNEHMEN, nicht ueberschreiben:
                # war es vorher ein Klassenattribut (der Normalfall -
                # frontend.py setzt es dort), dann soll danach wieder
                # die Klasse antworten und nicht eine Kopie in der
                # Instanz. Ein Eintrag im Instanz-Verzeichnis
                # ueberdeckt die Klasse fuer immer.
                if "zeilen_kopierer" in _kop_vorher:
                    fbo.zeilen_kopierer = _kop_vorher["zeilen_kopierer"]
                else:
                    try:
                        del fbo.zeilen_kopierer
                    except AttributeError:
                        pass
            aktuell[0] = None
        aufrufe = sum(e[0] for e in konto.values()) / float(schritte)
        summe = sum(e[1] for e in konto.values()) * 1000.0 / schritte
        b("   Liste %-8s %-16s Schritt %7.2f ms, davon Fuellen %6.2f ms"
          % (ansicht, titel, ges, summe))
        b("      %.1f Aufrufe je Schritt, im Schnitt %.3f ms je Aufruf"
          % (aufrufe, summe / max(0.001, aufrufe)))
        geordnet = sorted(konto.items(), key=lambda e: -e[1][1])
        for (name, masse), (n, sek) in geordnet[:6]:
            b("        %-22s %-13s %5.2f x  %7.3f ms"
              % (name, masse, n / float(schritte),
                 sek * 1000.0 / schritte))
        # DER GROESSTE POSTEN GEGEN DAS KOSTENMODELL. Nur fuer den
        # teuersten Aufruf, und nur wenn er ueberhaupt nach C geht -
        # sonst ist genau das die Auskunft.
        if geordnet:
            (gname, gmasse), (gn, gsek) = geordnet[0]
            e = innen.get((gname, gmasse))
            gms = gsek * 1000.0 / schritte
            k = kopiert.get((gname, gmasse))
            b("      davon im groessten Posten (%s):" % gname)
            if k and k[0]:
                # BUILD 303: DER WEG UEBER DIE VORLAGE (Build 299).
                _kn = k[0] / float(schritte)
                _kz = k[1] / float(schritte)
                _kb = k[2] / float(schritte)
                b("        C-ZEILENKOPIERER: %.1f Aufrufe, %.0f Zeilen,"
                  % (_kn, _kz))
                b("        %.2f MB je Schritt (Kartenvorlage, Build 299)"
                  % (_kb / 1048576.0))
                _mod_k = (_kb / 1048576.0 * MS_JE_MB_KOPIE
                          + _kz * MS_JE_ZEILE)
                b("        Modell daraus (%.2f ms/MB Kopie)       %6.2f ms"
                  % (MS_JE_MB_KOPIE, _mod_k))
                b("        gemessen                               %6.2f ms"
                  % gms)
                b("        ungeklaert                             %6.2f ms"
                  % (gms - _mod_k))
                b("        ZU LESEN ALS: eine Kopie bewegt 2N Byte (sie")
                b("        liest N und schreibt N), ein Fuellen nur N.")
                b("        Liegt 'gemessen' beim Modell, ist die Karte")
                b("        an der Speicherbandbreite - dann hilft kein")
                b("        schnellerer Weg, nur WENIGER BYTE, also die")
                b("        Aussparung (Build 234/244):")
                # BUILD 305: DIE AUFTEILUNG DER UNGEKLAERTEN ZEIT.
                _v = vorlage.get((gname, gmasse))
                _t = teile.get((gname, gmasse))
                _kop_ms = None
                if _v or _t:
                    b("        AUFGETEILT (Build 305):")
                    _v_ms = (_v[2] * 1000.0 / schritte) if _v else 0.0
                    _t_ms = (_t[1] * 1000.0 / schritte) if _t else 0.0
                    if _v:
                        b("          Vorlage: %.1f Aufrufe, davon %.2f NEU"
                          % (_v[0] / float(schritte),
                             _v[1] / float(schritte)))
                        b("          Zeit in _karte_vorlage()      %6.2f ms"
                          % _v_ms)
                        if _v[1] >= _v[0] * 0.5:
                            b("          -> die Vorlage wird fast JEDEN")
                            b("             Schritt neu gebaut. Dann ist")
                            b("             der Zwischenspeicher die")
                            b("             Ursache, nicht die Kopie;")
                            b("             nachzusehen waere der")
                            b("             Schluessel in _karte_vorlage().")
                    if _t:
                        b("          Zeit in _karte_teile()        %6.2f ms"
                          % _t_ms)
                    # BUILD 319: GEMESSEN STATT ABGEZOGEN. Bis hierher
                    # stand an dieser Stelle "Rest in Python" als
                    # Differenz gegen das MODELL - siehe den Haken am
                    # Kopierer, warum das keine Auskunft war.
                    _kop_ms = (k[3] * 1000.0 / schritte
                               if len(k) > 3 else None)
                    if _kop_ms is not None:
                        b("          im Kopierer GEMESSEN (Sprung nach C"
                          " + Kopie)  %6.2f ms" % _kop_ms)
                        b("            davon ueber dem Modell      "
                          "%6.2f ms" % (_kop_ms - _mod_k))
                        _rest_py = gms - _kop_ms - _v_ms - _t_ms
                        b("          Rest in Python (jetzt wirklich) "
                          "%6.2f ms" % _rest_py)
                        b("          Zu lesen als: 'im Kopierer' ist die")
                        b("          Zeit von vor dem Sprung bis nach der")
                        b("          Rueckkehr - Zeiger besorgen, Sprung,")
                        b("          Kopie. Liegt sie weit ueber dem")
                        b("          Modell, ist es der SPRUNG und nicht")
                        b("          die Bytes (Abschnitt J zaehlt dazu")
                        b("          die neu gebauten Zeiger). Nur was")
                        b("          unter 'Rest in Python' steht, ist")
                        b("          Vorbereitung.")
                    else:
                        _rest_py = gms - _mod_k - _v_ms - _t_ms
                        b("          Rest (gegen das Modell)       %6.2f ms"
                          % _rest_py)
                _as = aussparung.get(gmasse)
                if _as and _as[0]:
                    b("        mit Aussparung gerufen       %d von %d mal"
                      % (_as[1], _as[0]))
                    if not _as[1]:
                        b("        KEINE EINZIGE - dann wird die ganze")
                        b("        Karte kopiert, obwohl drei Viertel")
                        b("        davon gleich uebermalt werden. Das")
                        b("        waere der naechste Hebel, und zwar")
                        b("        bei _kurz / _luecke in frontend.py.")
                    elif _as[1] < _as[0]:
                        # BUILD 319: gezaehlt statt gefragt - siehe
                        # den Block ueber _haken_kasten().
                        b("        Teilweise also. WARUM, gezaehlt in")
                        b("        denselben %d Schritten:" % schritte)
                        b("          Cover-Kasten hat die Groesse"
                          " gewechselt   %d mal" % kasten["wechsel"])
                        b("          Puffer fuer ungueltig erklaert"
                          "         %d mal" % kasten["gen_wechsel"])
                        if kasten["gen_wechsel"]:
                            b("        -> full_redraw_gen ist gestiegen:")
                            b("           das waren VOLLE AUFBAUTEN mitten")
                            b("           im Scrollen. Das ist der Haenger,")
                            b("           nicht die Karte - Abschnitt J")
                            b("           nennt dazu die Vollbild-Flips.")
                        elif kasten["wechsel"]:
                            b("        -> der Kasten wechselt die Stufe,")
                            b("           weil die Spiele verschieden viel")
                            b("           Text haben (cover_box_size gibt")
                            b("           dem Cover den Rest). Kein Fehler -")
                            b("           aber in diesen Schritten wird die")
                            b("           ganze Karte kopiert. Abhilfe waere,")
                            b("           beim Durchblaettern bei EINER")
                            b("           Stufe zu bleiben.")
                        else:
                            b("        -> KEINES von beiden. Dann aendert")
                            b("           sich etwas anderes in _stand")
                            b("           (Farbe, Akzent) - nachzusehen in")
                            b("           draw_art_panel().")
                    else:
                        b("        In JEDEM Schritt - die Aussparung")
                        b("        greift, und die Bytes oben sind")
                        b("        schon die gesparten.")
            elif not e or not e[0]:
                b("        KEIN C-Aufruf - weder Fueller noch")
                b("        Zeilenkopierer. Das Fuellen laeuft hier in")
                b("        Python, und dann erklaert die Flaeche nichts.")
            else:
                _n_c = e[0] / float(schritte)
                _zl = e[1] / float(schritte)
                _pk = e[2] / float(schritte)
                _c_ms = e[3] * 1000.0 / schritte
                _rechtecke = e[4] / float(schritte)
                _modell = _zl * MS_JE_ZEILE + (_pk * 4.0 / 1048576.0) * MS_JE_MB
                b("        %.1f C-Aufrufe, %.0f Zeilen, %.0f Punkte"
                  " (%.2f MB)" % (_n_c, _zl, _pk, _pk * 4.0 / 1048576.0))
                b("        Modell daraus (I.1: %.6f ms/Zeile,"
                  " %.1f ms/MB)  %6.2f ms"
                  % (MS_JE_ZEILE, MS_JE_MB, _modell))
                b("        gemessen                                "
                  "      %6.2f ms" % gms)
                b("        ungeklaert                              "
                  "      %6.2f ms" % (gms - _modell))
                # WO DIE LUECKE LIEGT (Build 270) - die eigentliche
                # Auskunft. Siehe den Docstring: "zaehlen, nicht
                # optimieren".
                b("        AUFGETEILT (Build 270):")
                b("          im C-Fueller selbst                   "
                  "    %6.2f ms   (%.1f Rechtecke in %.1f Aufrufen)"
                  % (_c_ms, _rechtecke, _n_c))
                b("          davor in Python (vorbereiten)         "
                  "    %6.2f ms" % (gms - _c_ms))
                if _rechtecke > 0:
                    b("          je Rechteck im C-Fueller              "
                      "    %6.3f ms" % (_c_ms / _rechtecke))
                b("          ungeklaert INNERHALB von C            "
                  "    %6.2f ms" % (_c_ms - _modell))
                if _c_ms < _modell:
                    b("          (negativ heisst: das Schreiben selbst ist")
                    b("           billiger als das Modell - dann steckt die")
                    b("           Zeit in der Vorbereitung, nicht im Fuellen)")
                b("        Zu lesen als: steht die Zeit in PYTHON, ist die")
                b("        Vorbereitung der Posten (die Zeilenschleife, das")
                b("        Buendeln, der Tupelbau) - dann hilft weniger")
                b("        Vorbereiten und keine kleinere Flaeche. Steht sie")
                b("        in C und 'je Rechteck' ist gross, sind es die")
                b("        vielen kleinen Rechtecke - dann hilft")
                b("        Zusammenfassen. Der Haken selbst kostet je")
                b("        C-Aufruf zwei Uhrabfragen; bei %.1f Aufrufen je"
                  % _n_c)
                b("        Schritt ist das der Fehlerbalken dieser Zeilen.")
                if gms < _modell:
                    # Sonst liest sich eine negative Zahl wie ein
                    # Fehler. Das Modell sind Messwerte des DE10-Nano;
                    # auf einem schnelleren Rechner ist es zu hoch,
                    # und die Zeile sagt dann genau das.
                    b("        (negativ = dieser Rechner ist schneller")
                    b("         als das Modell - es sind Werte des")
                    b("         DE10-Nano. Nur dort ist die Luecke")
                    b("         eine Aussage.)")
        b("")
        return True

    schritte = max(10, SCHRITTE // 3)
    # Build 444: auch Spiele, die kein Cover haben, bekommen hier das
    # untergeschobene - sonst stuende dort das Ersatzbild, und dieser
    # Abschnitt maesse etwas anderes als frueher.
    _fm = getattr(getattr(type(fe), "_ansicht_cover", None),
                  "__globals__", {})
    _echt_ohne = _fm.get("sicher_ohne_cover")
    try:
        if _echt_ohne is not None:
            _fm["sicher_ohne_cover"] = lambda pfad: False
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        for ansicht in ansichten_der_seite(S, 1):
            # Durchgang 1: mit Cover - wie seit Build 241.
            _traeger.get_scaled = _cover
            try:
                if not _durchgang(ansicht, "mit Cover"):
                    continue
            finally:
                _traeger.get_scaled = echt_scaled
            # Durchgang 2: Taste gedrueckt, Cover uebersprungen.
            _merk_defer = getattr(_traeger, "_defer_count", None)
            _traeger.get_scaled = _cover_uebersprungen
            try:
                _durchgang(ansicht, "Taste gedrueckt")
            finally:
                _traeger.get_scaled = echt_scaled
                if _merk_defer is None:
                    try:
                        del _traeger._defer_count
                    except Exception:                    # noqa: BLE001
                        pass
                else:
                    _traeger._defer_count = _merk_defer
    finally:
        if _echt_ohne is not None:
            _fm["sicher_ohne_cover"] = _echt_ohne
        _traeger.get_scaled = echt_scaled
        for n, _e in echte:
            setattr(fbo, n, _e)
        if echt_fueller is not None:
            fbo.flaechen_fueller = echt_fueller

    b("   WAS IN DER ZEILE 'Taste gedrueckt' STEHEN MUSS: der kurze")
    b("   Weg aus Build 244 spart dort die Flaeche des Cover-Kastens")
    b("   aus. Greift er, zaehlt karte_mit_schatten rund 174.000")
    b("   Punkte (0,66 MB) bei etwa 2.600 Zeilen; greift er nicht,")
    b("   wird die ganze Karte gefuellt - dann stehen dort rund")
    b("   678.000 Punkte (2,71 MB). Die Punktzahl ist damit die")
    b("   Kontrolle, und sie haengt an keiner Uhr.")
    b("")
    b("   Zu lesen als: 'ms je Aufruf' ist die Zahl, auf die es")
    b("   ankommt. Liegt sie deutlich ueber dem, was die Flaechen")
    b("   erklaeren (Abschnitt I.3: eine 60x40-Flaeche kostet in C")
    b("   0,489 ms, eine 697x3 0,318 ms - beides fast reiner")
    b("   Aufruf-Overhead), dann ist ZUSAMMENFASSEN die Abhilfe und")
    b("   nicht eine kleinere Flaeche. Steht sie darunter, steckt die")
    b("   Zeit in der Flaeche, und dann zaehlt die Aussparung.")


class _PadAttrappe:
    """Ein Eingabegeraet, dessen Ereignisse aus einer Roehre kommen.

    WARUM EINE ROEHRE UND KEIN SCHALTER (Build 308). Der Nutzer will
    Tastendruecke im Bench - "ich moechte das du in bench tastendruecke
    mit einbaust und damit die listen ansicht durchscrollst". Die
    naheliegende Loesung waere, dem Frontend die Aktion "down" direkt in
    die Hand zu druecken. Damit waere aber genau der Weg uebersprungen,
    der gemessen werden soll: select(), das Buendel-Lesen aus Build 306,
    _translate(), der aufgehobene Rest, gestaute_schritte() aus Build
    307 und die Wiederhol-Rechnung. Gemessen wuerde die Attrappe und
    nicht das Frontend - derselbe Fehler, den Build 300 mit einem von
    Hand gesetzten Schalter schon einmal gemacht hat, und zu dem in
    Abschnitt L.4 der Satz steht: "ein Zustand, den man nachbauen muss,
    ist ein Zustand, den man falsch nachbaut".

    EINE os.pipe() IST EIN DATEIDESKRIPTOR WIE /dev/input/eventN:
    select() wartet darauf, os.read() liest daraus, und ganze
    input_event-Strukturen hineinzuschreiben ist genau das, was der
    Kernel beim echten Pad tut. Ab fe/input.py aendert sich deshalb
    NICHTS - keine Zeile im Eingabeweg weiss, dass sie beim Bench
    laeuft. Das ist der ganze Trick, und er ist der Grund, warum dieser
    Abschnitt etwas beweist.

    GEPACKT WIRD MIT _FI.EVENT_FMT, NICHT MIT EINER EIGENEN ZAHL. Der
    Bericht hat in Abschnitt L.1b eine fest eingetippte 24 stehen, und
    das geht dort gut aus, weil nur gezaehlt wird. Hier werden die
    Bytes von input.py AUSGEPACKT - eine zweite Formatangabe waere eine
    zweite Gelegenheit auseinanderzulaufen, und zwar lautlos: ein um
    vier Bytes verschobenes Feld liefert immer noch Zahlen.

    KEIN uinput, und das ist Absicht: dafuer braucht man /dev/uinput und
    Rechte, das Geraet taucht systemweit auf, und MiSTer selbst liest
    mit. Eine Roehre existiert nur in diesem Prozess und ist nach dem
    Abschnitt wieder weg."""

    def __init__(self, fmt, name="bench-pad"):
        self._fmt = fmt
        self._lese, self._schreib = os.pipe()
        self.fd = self._lese
        self.path = "/dev/input/" + name
        self.name = name
        self.is_kbd = True
        self.grabbed = False
        self.axis = {}
        self.axis_state = {}
        self.geschrieben = 0

    def grab(self, on):
        # Ein echtes grab() waere hier nicht nur sinnlos, sondern
        # schaedlich: EVIOCGRAB auf einer Roehre scheitert, und ein
        # grab auf seinen ECHTEN Pads haette der Bench nicht zu
        # vergeben. Also absichtlich folgenlos.
        self.grabbed = on

    def _roh(self, etype, code, value):
        os.write(self._schreib,
                 struct.pack(self._fmt, 0, 0, etype, code, value))
        self.geschrieben += 1

    def druck(self, code, ev_key=1, ev_syn=0):
        """Ein kurzer Tastendruck: drucken, melden, loslassen, melden.

        Genau diese vier Ereignisse schickt eine Tastatur auch, und die
        Reihenfolge ist wichtig: das Loslassen raeumt self.held, sonst
        liefe nach dem Stoss eine Wiederholung weiter und die Messung
        haette eine zweite Ursache."""
        self._roh(ev_key, code, 1)
        self._roh(ev_syn, 0, 0)
        self._roh(ev_key, code, 0)
        self._roh(ev_syn, 0, 0)

    def close(self):
        for fd in (self._lese, self._schreib):
            try:
                os.close(fd)
            except OSError:
                pass


def _abschnitt_m(b, fe, S, A, fm):
    """WAS PASSIERT BEI ZEHN DRUECKERN? (Build 308)

    DER ANLASS, und er steht zweimal im Postfach. Am 08.11.: "wenn ich
    10 mal kurz hintereinander hoch druecke und dann wieder nach unten
    druecke bleibt er auch ab und zu haengen". Und danach, als
    Auftrag: "ich moechte das du in bench tastendruecke mit einbaust
    und damit die listen ansicht durchscrollst 5-8 mal runter 5-8 mal
    hoch im wechsel damit du merkst im bench wo die haenger her
    kommen".

    WAS DER BENCH BIS HEUTE NICHT GEMESSEN HAT. Abschnitt J misst, was
    ein ZEICHENSCHRITT kostet - er setzt den Index selbst und zeichnet.
    Abschnitt L misst das FENSTER zwischen zwei Blicken auf das Pad.
    Beide sind richtig, und beide ueberspringen genau die Stelle, an
    der sein Befund entsteht: was passiert, wenn mehrere Druecker
    ankommen, waehrend noch gezeichnet wird. Build 307 hat dort etwas
    geaendert, und der Beweis dafuer stand bisher nur im Container
    (tools/test_gestaute_schritte.py), nicht auf seinem Geraet.

    DREI TEILE:
      1) ein Stoss in EINE Richtung, 5 bis 8 Druecker
      2) der Richtungswechsel im Stoss - das gemeldete "haengt"
      3) die Bilanz: ist auch nur ein Druecker verlorengegangen?

    JEDER TEIL LAEUFT ZWEIMAL, und das ist der Kern dieses Abschnitts:
    einmal mit dem Zusammenfassen aus Build 307 und einmal ohne. Ohne
    diesen A/B-Vergleich waere "Build 307 wirkt" eine Behauptung; mit
    ihm stehen zwei Zahlen nebeneinander, gemessen auf seinem Geraet,
    an seiner Sammlung, in derselben Minute."""
    b("")
    b("-" * 62)
    b(" M  Tastendruecke nachgestellt - 5 bis 8 im Wechsel (Build 308)")
    b("-" * 62)
    import fe.input as _FI
    inp = getattr(fe, "inp", None)
    if inp is None:
        b("   -- keine Eingabe geoeffnet")
        return
    if not hasattr(fe, "nav_anwenden"):
        # Wenn diese Zeile im Bericht steht, ist der Abschnitt gegen
        # eine aeltere frontend.py gelaufen. Dann lieber gar keine Zahl
        # als eine aus einem nachgebauten Weg.
        b("   -- nav_anwenden() fehlt (frontend.py aelter als Build 308)")
        return
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen")
        return
    try:
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        fe.ansicht_setzen("liste")
        items = fe._display_items()
    except Exception as e:                               # noqa: BLE001
        b("   -- Listenansicht nicht herstellbar (%s: %s)"
          % (type(e).__name__, e))
        return
    n_items = len(items)
    if n_items < 20:
        b("   -- nur %d Eintraege, zu wenig fuer einen Stoss" % n_items)
        return
    b("   Kategorie %s, Ansicht liste, %d Eintraege"
      % (str(kat_name)[:24], n_items))
    # DIE SCHRITTWEITE IST 1, UND DAS IST KEINE ANNAHME. In der
    # Spieleliste gilt laut _schritte() in frontend.py "liste:
    # hoch/runter = ein Schritt", und move_step steht dort seit Build
    # 123 fest auf 1 (der Turbo-Sprung betrifft nur links/rechts).
    # Deshalb kann dieser Abschnitt die Weite 1 uebergeben, ohne den
    # Zustand der Hauptschleife nachzubauen.
    WEITE = 1
    zeichnen = zeichen_funktion(fe, 1)
    pad = _PadAttrappe(_FI.EVENT_FMT)
    CODE = {"down": _FI.KEY_DOWN, "up": _FI.KEY_UP}
    # ALLES SICHERN, WAS ANGEFASST WIRD. Der Bench darf umhaengen, der
    # Betrieb soll nichts davon merken - dieselbe Regel wie in
    # Abschnitt L bei _zeichenzeit.
    _s_devices = inp.devices
    _s_rescan = inp.rescan
    _s_held = inp.held
    _s_rest = getattr(inp, "_ereignis_rest", None)
    _s_vor = getattr(inp, "_vorgelegt", None)
    _s_zz = dict(getattr(inp, "_zeichenzeit", {}) or {})
    _s_zp = dict(getattr(inp, "_zeichenproben", {}) or {})
    _s_lrt = getattr(inp, "_last_repeat_time", 0.0)
    _s_lra = getattr(inp, "_last_repeat_act", None)
    _s_scan = getattr(inp, "last_scan", 0.0)
    _s_item = fe.item_i
    bilanz = []            # je Durchgang: (soll, ist) Wegstrecke
    rest_ende = vor_ende = None

    def _nichts_tun(force=False):
        # rescan() wuerde die Attrappe aus inp.devices werfen und die
        # echten Pads wieder eintragen - mitten im Stoss. read_action()
        # ruft es alle paar Sekunden von selbst auf.
        return None

    def _stoss(folge, zusammen):
        """Einen Stoss in die Roehre schreiben und abarbeiten.

        folge ist eine Liste von (Richtung, Anzahl). ALLES wird VOR dem
        ersten read_action() geschrieben - genau so kommt es bei ihm an,
        wenn er schneller drueckt als ein Schritt dauert (46,57 ms laut
        Abschnitt J). Danach wird abgearbeitet, bis nichts mehr kommt.

        Rueckgabe: (Aktionen, Dauer_ms, soll, ist)
        """
        inp.held = None
        inp._ereignis_rest = _deque()
        inp._vorgelegt = None
        inp._zeichenzeit = {}
        inp._zeichenproben = {}
        inp._last_repeat_act = None
        fe.item_i = n_items // 2      # Mitte, damit nichts umlaeuft
        for _w in range(6):           # warmlaufen, wie in Abschnitt J
            alt = fe.item_i
            fe.item_i = (fe.item_i + 1) % n_items
            zeichnen(alt)
        start_i = fe.item_i
        soll = 0
        for richtung, k in folge:
            for _ in range(k):
                pad.druck(CODE[richtung])
            soll += k * (-1 if richtung == "up" else 1)
        aktionen = []
        t0 = time.perf_counter()
        while True:
            act = inp.read_action(timeout=0.0)
            if act is None:
                break
            if act not in ("up", "down", "left", "right"):
                continue
            alt = fe.item_i
            n = fe.nav_anwenden(act, items, WEITE, zusammen=zusammen)
            zeichnen(alt)
            aktionen.append((act, n, (time.perf_counter() - t0) * 1000.0))
        dauer = (time.perf_counter() - t0) * 1000.0
        ist = (fe.item_i - start_i + n_items) % n_items
        bilanz.append(((soll + n_items) % n_items, ist))
        return aktionen, dauer, (soll + n_items) % n_items, ist

    def _zeile(titel, aktionen, dauer):
        gedrueckt = sum(n for _a, n, _t in aktionen)
        erste = aktionen[0][0] if aktionen else "-"
        wechsel = "-"
        for _a, _n, _t in aktionen:
            if _a != erste:
                wechsel = "%6.1f" % _t
                break
        b("      %-30s %5d %7d %9.1f %9s"
          % (titel, gedrueckt, len(aktionen), dauer, wechsel))

    try:
        inp.devices = {pad.path: pad}
        inp.rescan = _nichts_tun
        inp.last_scan = time.monotonic()

        # --- 1) ein Stoss in EINE Richtung -------------------------
        b("")
        b("   1) ein Stoss in eine Richtung")
        b("      %-30s %5s %7s %9s %9s"
          % ("Durchgang", "Tasten", "Zeichnen", "gesamt ms", "Wechsel"))
        for k in (5, 6, 7, 8):
            for zusammen, wie in ((False, "einzeln"), (True, "Build 307")):
                akt, dauer, soll, ist = _stoss([("down", k)], zusammen)
                _zeile("%dx runter, %s" % (k, wie), akt, dauer)

        # --- 2) der Richtungswechsel im Stoss ----------------------
        #
        # DAS IST DER GEMELDETE FALL, und die Reihenfolge ist genau
        # seine: erst mehrfach in eine Richtung, dann in die andere -
        # und zwar BEVOR die erste Richtung abgearbeitet ist. Die
        # Spalte "Wechsel" sagt, nach wievielen Millisekunden die neue
        # Richtung ueberhaupt gewirkt hat. Das ist das Mass fuer
        # "bleibt haengen".
        b("")
        b("   2) Richtungswechsel im Stoss - das gemeldete 'haengt'")
        b("      %-30s %5s %7s %9s %9s"
          % ("Durchgang", "Tasten", "Zeichnen", "gesamt ms", "Wechsel"))
        for k1, k2 in ((8, 5), (5, 8), (8, 8), (6, 7)):
            for zusammen, wie in ((False, "einzeln"), (True, "Build 307")):
                akt, dauer, soll, ist = _stoss(
                    [("down", k1), ("up", k2)], zusammen)
                _zeile("%dx runter %dx hoch, %s" % (k1, k2, wie),
                       akt, dauer)

        # --- 3) im Wechsel, mehrere Runden -------------------------
        b("")
        b("   3) sechs Runden im Wechsel (5,8,6,7,8,5)")
        for zusammen, wie in ((False, "einzeln"), (True, "Build 307")):
            folge = []
            for i, k in enumerate((5, 8, 6, 7, 8, 5)):
                folge.append(("down" if i % 2 == 0 else "up", k))
            akt, dauer, soll, ist = _stoss(folge, zusammen)
            b("      %-30s %5d Tasten, %d Zeichenschritte, %.1f ms"
              % (wie, sum(n for _a, n, _t in akt), len(akt), dauer))

        rest_ende = len(getattr(inp, "_ereignis_rest", ()) or ())
        vor_ende = getattr(inp, "_vorgelegt", None)
    except Exception as e:                               # noqa: BLE001
        b("   -- abgebrochen: %s: %s" % (type(e).__name__, e))
    finally:
        inp.devices = _s_devices
        inp.rescan = _s_rescan
        inp.held = _s_held
        if _s_rest is not None:
            inp._ereignis_rest = _s_rest
            try:
                inp._ereignis_rest.clear()
            except Exception:                            # noqa: BLE001
                pass
        inp._vorgelegt = _s_vor
        inp._zeichenzeit = _s_zz
        inp._zeichenproben = _s_zp
        inp._last_repeat_time = _s_lrt
        inp._last_repeat_act = _s_lra
        inp.last_scan = _s_scan
        fe.item_i = min(_s_item, max(0, n_items - 1))
        pad.close()
        # WAS WAEHREND DES ABSCHNITTS AUF SEINEN PADS PASSIERT IST,
        # WIRD WEGGEWORFEN. Solange die Roehre das einzige Geraet war,
        # hat niemand seine echten Pads gelesen - alles, was er in der
        # Zeit gedrueckt hat, liegt danach im Kernel und wuerde beim
        # ersten Blick danach auf einen Schlag losgehen. Ein Bench
        # laeuft Minuten; das waere ein Zeiger, der von selbst
        # davonspringt. flush() raeumt auch _ereignis_rest und
        # _vorgelegt mit - beides ist hier erwuenscht.
        try:
            inp.flush()
        except Exception:                                # noqa: BLE001
            pass

    # --- Bilanz: ist ein Druecker verlorengegangen? ----------------
    #
    # DIE WICHTIGSTE ZAHL DES ABSCHNITTS, und nicht die schnellste.
    # Zusammenfassen darf nichts wegwerfen: wer achtmal drueckt, will
    # acht Eintraege weiter. Ein verschluckter Tastendruck waere ein
    # schlimmerer Fehler als der, den Build 307 behoben hat - und er
    # waere im Alltag kaum zu bemerken, weil man nicht mitzaehlt.
    b("")
    b("   Bilanz: Soll-Weg gegen Ist-Weg")
    if not bilanz:
        b("      -- keine Durchgaenge gelaufen")
    else:
        schief = [(s, i) for s, i in bilanz if s != i]
        b("      Durchgaenge                         %d" % len(bilanz))
        b("      davon mit abweichendem Weg          %d" % len(schief))
        b("      Rest im Puffer am Ende              %s"
          % ("%d" % rest_ende if rest_ende is not None else "?"))
        b("      vorgelegte Aktion am Ende           %s"
          % ("keine" if vor_ende is None else str(vor_ende)))
        b("")
        if not schief and not rest_ende and vor_ende is None:
            b("      ZU LESEN ALS: jeder Druecker hat gezaehlt, der")
            b("      Puffer ist leer, und es liegt keine Aktion mehr")
            b("      vor. Zusammenfassen hat also nichts weggeworfen -")
            b("      nur weniger oft gezeichnet.")
        elif schief:
            b("      ZU LESEN ALS: in %d Durchgaengen stimmt der Weg"
              % len(schief))
            b("      NICHT. Dann faehrt Build 307 den Zeiger woandershin")
            b("      als die Finger wollten, und das ist ein Fehler, der")
            b("      vor jeder Geschwindigkeit kommt. Erste Zahlen:")
            for s, i in schief[:4]:
                b("        soll %d, ist %d" % (s, i))
        else:
            b("      ZU LESEN ALS: der Weg stimmt, aber es liegt noch")
            b("      etwas im Puffer (%s) oder vorgelegt (%s). Beides"
              % (rest_ende, vor_ende))
            b("      ist nach einem abgearbeiteten Stoss unerwartet.")

    b("")
    b("   ZU LESEN ALS: 'Zeichnen' ist die Zahl, auf die es ankommt -")
    b("   jeder Zeichenschritt kostet in dieser Ansicht laut Abschnitt")
    b("   J rund 46,6 ms, und solange gezeichnet wird, reagiert nichts.")
    b("   'Wechsel' sagt, wann die zweite Richtung gewirkt hat. Liegt")
    b("   'einzeln' dort deutlich hoeher als 'Build 307', ist genau das")
    b("   das gemeldete Haengen - und dann ist es behoben. Liegen beide")
    b("   gleich hoch, kommt es aus dem Zeichnen selbst, und die")
    b("   Abhilfe steht in Abschnitt K (3,95 ms Python je Karte).")


def gc_lauf(arbeit):
    """arbeit() ausfuehren und JEDE Speicherbereinigung darin stoppen.

    Python ruft die Eintraege in gc.callbacks vor und nach jeder
    Sammlung auf und nennt dabei die Stufe. Das ist die einzige Stelle,
    an der man eine Sammlung von aussen sieht - sie laeuft sonst
    mitten in irgendeiner Zeile, ohne Spur.

    Rueckgabe: {"ms": Gesamtdauer von arbeit(),
                "laeufe": [n0, n1, n2], "gc_ms": [ms0, ms1, ms2],
                "laengste": (ms, Stufe) oder None}

    Eigene Funktion, damit tools/test_gc_messung.py genau DIESEN Weg
    pruefen kann und nicht einen nachgebauten."""
    laeufe = [0, 0, 0]
    gc_ms = [0.0, 0.0, 0.0]
    laengste = [None]
    start = [0.0]

    def _melder(phase, info):
        if phase == "start":
            start[0] = time.perf_counter()
            return
        dauer = (time.perf_counter() - start[0]) * 1000.0
        stufe = max(0, min(2, int(info.get("generation", 0))))
        laeufe[stufe] += 1
        gc_ms[stufe] += dauer
        if laengste[0] is None or dauer > laengste[0][0]:
            laengste[0] = (dauer, stufe)

    gc.callbacks.append(_melder)
    try:
        t0 = time.perf_counter()
        arbeit()
        gesamt = (time.perf_counter() - t0) * 1000.0
    finally:
        try:
            gc.callbacks.remove(_melder)
        except ValueError:
            pass
    return {"ms": gesamt, "laeufe": laeufe, "gc_ms": gc_ms,
            "laengste": laengste[0]}


def _abschnitt_n(b, fe, S, A, fm):
    """Was kostet Pythons Speicherbereinigung - und hilft das Einfrieren?

    DER ANLASS (13.11.): "ab und an gibt es immer noch haenger beim
    scrollen egal in welche richtung". Abschnitt J desselben Laufs
    zeigt Ausreisser OHNE Vollbild - Schritte, die ein Vielfaches
    dauern, obwohl der Zeichenweg derselbe war. Dann liegt es an etwas
    NEBEN dem Zeichnen, das auf demselben Faden laeuft.

    Die Speicherbereinigung ist so etwas, und sie stand bisher in
    keinem Abschnitt. Build 320 friert den stehenden Bestand ein
    (gc.freeze()), OHNE dass gemessen war, ob sie die Ursache ist.
    Dieser Abschnitt holt die Messung nach, auf dem Geraet:

      1) der Stand - wie viele Objekte, welche Schwellen
      2) eine volle Sammlung, OHNE und MIT Einfrieren
      3) derselbe Scroll-Lauf, OHNE und MIT Einfrieren - und jede
         Sammlung darin einzeln gestoppt

    WAS EIN URTEIL WAERE: steht bei 3) in der Zeile "ohne" eine
    laengste Sammlung von vielen Millisekunden, dann war das ein
    Haenger, und Build 320 hat ihn behoben. Steht dort fast nichts,
    kommen die Haenger woanders her - und auch das ist dann gemessen
    statt vermutet."""
    b("")
    b("-" * 62)
    b(" N  Speicherbereinigung - ohne und mit Einfrieren (Build 320)")
    b("-" * 62)
    if not hasattr(gc, "freeze"):
        b("   -- gc.freeze() fehlt (Python aelter als 3.7)")
        return
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen")
        return
    vorher_eis = gc.get_freeze_count()
    war_an = gc.isenabled()
    b("   Speicherbereinigung                        %s"
      % ("an" if war_an else "AUS"))
    b("   Schwellen (Stufe 0/1/2)                    %s"
      % "/".join(str(x) for x in gc.get_threshold()))
    b("   Eingefroren beim Eintritt                  %d Objekte"
      % vorher_eis)
    _s_page, _s_cat, _s_item = fe.page, fe.cat_i, fe.item_i
    _s_nav = list(getattr(fe, "nav_path", []) or [])
    try:
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        if ansicht_einstellen(fe, 1, "liste") != "liste":
            b("   -- Listenansicht nicht herstellbar")
            return
        schritt = schritt_funktion(fe, 1)
        spanne = fenster_spanne(fe, 1)
        SCHRITTE = 120
        # Warmlaufen, damit beide Laeufe dieselben Zwischenspeicher
        # vorfinden - sonst baut der erste sie auf und der zweite
        # nicht, und der Unterschied waere der Aufbau.
        for _r in range(2):
            for i in range(spanne):
                schritt(i)
        schritt(0)

        def _scrollen():
            for i in range(SCHRITTE):
                schritt(i % spanne)

        def _voll():
            werte = []
            for _i in range(3):
                t0 = time.perf_counter()
                gc.collect()
                werte.append((time.perf_counter() - t0) * 1000.0)
            return min(werte), _median(werte)

        def _zeile(titel, erg):
            lf, ms = erg["laeufe"], erg["gc_ms"]
            lg = erg["laengste"]
            b("     %-6s %7.2f ms/Schritt   Sammlungen %d/%d/%d   "
              "darin %.2f ms"
              % (titel, erg["ms"] / float(SCHRITTE), lf[0], lf[1], lf[2],
                 sum(ms)))
            if lg is None:
                b("            keine einzige Sammlung in %d Schritten"
                  % SCHRITTE)
            else:
                b("            laengste Sammlung %.2f ms (Stufe %d)"
                  % (lg[0], lg[1]))

        # --- OHNE: alles zurueck in die Betrachtung --------------------
        gc.unfreeze()
        gc.collect()
        n_ohne = len(gc.get_objects())
        voll_ohne = _voll()
        lauf_ohne = gc_lauf(_scrollen)
        # --- MIT: genau das, was das Frontend im Leerlauf tut ----------
        gc.freeze()
        n_eis = gc.get_freeze_count()
        n_mit = len(gc.get_objects())
        voll_mit = _voll()
        lauf_mit = gc_lauf(_scrollen)

        b("   Verwaltete Objekte                         %d" % n_ohne)
        b("     davon nach dem Einfrieren noch im Blick  %d  (%d im Eis)"
          % (n_mit, n_eis))
        b("   Eine VOLLE Sammlung (kuerzeste / Median von 3)")
        b("     ohne   %8.2f / %8.2f ms" % voll_ohne)
        b("     mit    %8.2f / %8.2f ms" % voll_mit)
        b("   %d Scrollschritte, Liste liste, %s"
          % (SCHRITTE, str(kat_name)[:24]))
        _zeile("ohne", lauf_ohne)
        _zeile("mit", lauf_mit)
        b("")
        b("   ZU LESEN ALS: 'Sammlungen a/b/c' sind die drei Stufen -")
        b("   nur die dritte (c) geht den ganzen Bestand ab und kostet")
        b("   so viel wie 'volle Sammlung'. Steht in der Zeile 'ohne'")
        b("   eine laengste Sammlung, die an einen Scrollschritt")
        b("   heranreicht, dann war das ein Haenger, und die Zeile")
        b("   'mit' zeigt, dass er weg ist. Steht in beiden Zeilen")
        b("   fast nichts, kommt das Haengen NICHT aus der")
        b("   Speicherbereinigung - dann bitte die RUCKLER-Zeilen aus")
        b("   /tmp/frontend.log mitschicken.")
    finally:
        # Den Zustand so hinterlassen, wie er war: das Einfrieren
        # gehoert dem Frontend (Leerlauf), nicht dem Bench.
        try:
            if vorher_eis == 0:
                gc.unfreeze()
        except Exception:                                # noqa: BLE001
            pass
        fe.page, fe.cat_i, fe.item_i = _s_page, _s_cat, _s_item
        fe.nav_path = _s_nav


def _abschnitt_o(b, fe, S, A, fm):
    """Die Listenansicht mit Cover, Taste gehalten - vorher und jetzt.

    DER ANLASS (13.11.): "was mich auch noch ein wenig stoert ist das
    scrollen in der listen ansicht mit eingeschalteten cover wechsel
    das das nicht schneller laeuft".

    Abschnitt B desselben Laufs nennt die Ursache in zwei Zeilen
    (je Schritt Karte 159,28 ms, warm 72,42 ms): das Cover wurde in
    jedem Schritt im Zeichenweg von der Karte gelesen. Seit Build 320
    liest es ein zweiter Faden im Voraus, und der Zeichenweg nimmt
    nur noch, was schon im Speicher liegt.

    WARUM EIN EIGENER ABSCHNITT. B, J und K messen alle im STILLSTAND
    (dort ist der Cover-Schutz aus) - sie zeigen nach Build 320
    dieselben Zahlen wie vorher, und das waere dann kein Beweis in
    die eine oder die andere Richtung. Hier wird die Taste gehalten
    (_last_input_time), der Faden laeuft wirklich, und gelesen wird
    von der Karte.

    DREI LAEUFE ueber dieselben Eintraege, jedes Mal mit leerem
    Arbeitsspeicher:

      wie bisher    ohne Vorausleser, das Cover wird im Zeichenweg
                    gelesen - der Stand von Build 319
      jetzt         so schnell es geht
      jetzt, im     dieselben Schritte im Tempo von "wie bisher" -
      alten Tempo   kommt bei gleichem Tempo jedes Cover an?

    "ohne Cover" zaehlt die Schritte, in denen das Bild noch nicht im
    Speicher lag und die Spalte deshalb leer blieb. Das ist der Preis
    der Geschwindigkeit, und er steht hier, statt verschwiegen zu
    werden."""
    b("")
    b("-" * 62)
    b(" O  Listenansicht mit Cover, Taste gehalten (Build 320)")
    b("-" * 62)
    lader = getattr(fe, "lader", None)
    if lader is None or not hasattr(fe, "_vorauslesen"):
        b("   -- kein Vorausleser (frontend.py aelter als Build 320)")
        return
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen")
        return
    EINTRAEGE = 24
    _s_page, _s_cat, _s_item = fe.page, fe.cat_i, fe.item_i
    _s_nav = list(getattr(fe, "nav_path", []) or [])
    _s_zeit = getattr(fe, "_last_input_time", 0.0)
    _s_sofort = getattr(fm, "cover_sofort_enabled", None)
    _s_schwelle = getattr(A, "GROSSE_MINIATUR_BYTES", None)
    if _s_sofort is None or _s_schwelle is None:
        b("   -- fe/art.py oder frontend.py aelter als Build 320")
        return
    try:
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        if ansicht_einstellen(fe, 1, "liste") != "liste":
            b("   -- Listenansicht nicht herstellbar")
            return
        items = fe._display_items()
        n = min(EINTRAEGE, len(items))
        if n < 8:
            b("   -- nur %d Eintraege, zu wenig" % n)
            return
        syskey = fe.cats[kat_i][2]
        zeichnen = zeichen_funktion(fe, 1)
        # Der Schalter "Cover sofort" gilt fuer diesen Abschnitt als
        # AN - ohne ihn wird die Spalte beim Halten gar nicht
        # gezeichnet, und es gaebe nichts zu messen. Die Datei auf der
        # Karte bleibt unberuehrt.
        fm.cover_sofort_enabled = lambda: True

        def _gehe(i, gehalten):
            alt = fe.item_i
            fe.item_i = i
            fe._last_scroll_dir = 1
            fe._last_input_time = time.monotonic() if gehalten else 0.0
            zeichnen(alt)

        # 1) Die Miniaturen herstellen - im Stillstand, wie es der
        #    Alltag vor dem ersten Scrollen auch tut - und warten, bis
        #    sie geschrieben sind.
        fe.item_i = 0
        fe._last_input_time = 0.0
        fe.draw()
        for i in range(n):
            _gehe(i, False)
        _st = getattr(A, "thumb_schreib_stand", None)
        _ende = time.monotonic() + 30.0
        while _st is not None and time.monotonic() < _ende:
            try:
                if _st()[0] <= 0:
                    break
            except Exception:                            # noqa: BLE001
                break
            time.sleep(0.05)
        time.sleep(0.2)

        # 2) Fuer wie viele Eintraege gibt es etwas zu messen?
        geo = fe._art_panel_geometrie("liste")
        gross = 0
        kasten = None
        for i in range(n):
            try:
                pk = fe.cover_pfad_und_kasten(items[i], syskey, geo)
            except Exception:                            # noqa: BLE001
                pk = None
            if not (pk and pk[0]):
                continue
            if (pk[1] * pk[2] * 4 >= _s_schwelle
                    and A.thumb_cache_groesse(*pk)
                    > A.GROSSE_MINIATUR_DATEI_MIN):
                gross += 1
                kasten = (pk[1], pk[2])
        b("   Kategorie %s, %d Eintraege" % (str(kat_name)[:24], n))
        b("   davon mit grosser Miniatur auf der Karte   %d" % gross)
        if gross == 0 or kasten is None:
            b("   -- nichts zu messen: kein Cover dieser Eintraege ist")
            b("      gross genug (unter 1 MB, etwa auf der Roehre), oder")
            b("      es gibt keine Cover. Dann aendert Build 320 hier")
            b("      nichts, und es ist auch nichts langsam.")
            return
        b("   Cover-Kasten %dx%d, %.2f MB roh"
          % (kasten[0], kasten[1], kasten[0] * kasten[1] * 4 / 1048576.0))

        def _lauf(takt):
            """(ms je Schritt, Schritte ohne Cover)"""
            lader.abbrechen()
            time.sleep(0.15)
            while lader.abholen():
                pass
            A.ART.ram_leeren()
            fe._vl_merk = None
            fe.item_i = 0
            fe._last_input_time = 0.0
            fe._force_full_redraw = True
            fe.draw()
            auf0 = getattr(A.ART, "gross_aufgeschoben", 0)
            t0 = time.perf_counter()
            for i in range(1, n):
                ts = time.perf_counter()
                _gehe(i, True)
                if takt:
                    rest = takt - (time.perf_counter() - ts)
                    if rest > 0:
                        time.sleep(rest)
            dauer = (time.perf_counter() - t0) * 1000.0 / float(n - 1)
            return dauer, getattr(A.ART, "gross_aufgeschoben", 0) - auf0

        # --- wie bisher: kein Vorausleser, lesen im Zeichenweg ---------
        A.GROSSE_MINIATUR_BYTES = 1 << 60
        fe._vorauslesen = lambda *_a, **_k: []
        try:
            alt_ms, alt_ohne = _lauf(0.0)
        finally:
            A.GROSSE_MINIATUR_BYTES = _s_schwelle
            try:
                del fe._vorauslesen
            except AttributeError:
                pass
        # --- jetzt -----------------------------------------------------
        neu_ms, neu_ohne = _lauf(0.0)
        takt_ms, takt_ohne = _lauf(alt_ms / 1000.0)

        def _zeile(titel, ms, ohne):
            b("     %-22s %7.2f ms/Schritt  %5.1f Schritte/s   "
              "ohne Cover %2d von %d"
              % (titel, ms, 1000.0 / ms if ms > 0 else 0.0, ohne, n - 1))

        b("   %d Schritte abwaerts, Arbeitsspeicher vorher geleert"
          % (n - 1))
        _zeile("wie bisher", alt_ms, alt_ohne)
        _zeile("jetzt", neu_ms, neu_ohne)
        _zeile("jetzt, im alten Tempo", takt_ms, takt_ohne)
        b("   Letztes Lesen im Faden                     %.1f ms"
          % (getattr(lader, "letzte_dauer", 0.0) * 1000.0))
        b("")
        b("   ZU LESEN ALS: 'wie bisher' gegen 'jetzt' ist der Gewinn")
        b("   an Tempo. 'ohne Cover' bei 'jetzt' ist sein Preis: so")
        b("   viele Schritte lang war das Bild noch nicht da. Die")
        b("   dritte Zeile ist die Gegenrechnung - im alten Tempo")
        b("   sollte dort 0 stehen (hoechstens der erste Schritt), dann")
        b("   geht nichts verloren, was vorher zu sehen war. Steht dort")
        b("   deutlich mehr, kommt der Faden nicht nach, und das waere")
        b("   ein Fehler in Build 320.")
        b("   Die Zahlen sind OHNE das Warten auf den Bildaufbau und")
        b("   ohne die Wiederholrate der Taste - im Betrieb ist ein")
        b("   Schritt deshalb laenger, und es kommen MEHR Cover an als")
        b("   in der Zeile 'jetzt'.")
    finally:
        fm.cover_sofort_enabled = _s_sofort
        A.GROSSE_MINIATUR_BYTES = _s_schwelle
        try:
            lader.abbrechen()
        except Exception:                                # noqa: BLE001
            pass
        fe.page, fe.cat_i, fe.item_i = _s_page, _s_cat, _s_item
        fe.nav_path = _s_nav
        fe._last_input_time = _s_zeit


SD_WURZEL = "/media/fat/"


class _FsUhr(object):
    """Stoppt die Dateisystem-Aufrufe EINES Fadens (Build 344, Abschnitt
    P) und bucht sie auf den gerade laufenden Happen.

    Bench 25 zeigte bei N64 einen Happen von 582 ms bei nur 836
    Eintraegen - nach Build 342 wird ein Ordner aber in Portionen zu 256
    Eintraegen gelesen. Die Zeit steckt also woanders, und wo, laesst
    sich nur am Geraet sehen. Gestoppt werden os.listdir, os.stat (darueber
    laufen auch exists/isdir/getmtime), os.lstat, das Oeffnen eines
    os.scandir und jeder Schritt durch ihn. Andere Faeden laufen
    ungestoppt durch - die Vorarbeit des Frontends kann nebenher
    laufen und darf das Bild nicht verfaelschen."""

    NAMEN = ("listdir", "stat", "lstat", "scandir")

    def __init__(self):
        self.faden = threading.get_ident()
        self.happen = 0
        self.je = {}        # happen -> [fs_ms, anzahl, [(ms, was, pfad)]]
        self._alt = {}
        # Build 356: alles ausserhalb der SD-Karte, ueber alle Happen
        # (und, wenn der Aufrufer dieselbe Liste weiterreicht, ueber
        # alle Systeme): [ms, anzahl, [(ms, was, pfad)]]
        self.aussen = None

    def buchen(self, was, pfad, ms):
        if self.aussen is not None and not str(pfad).startswith(
                SD_WURZEL):
            a = self.aussen
            a[0] += ms
            a[1] += 1
            if len(a[2]) < 5 or ms > a[2][-1][0]:
                a[2].append((ms, was, str(pfad)))
                a[2].sort(reverse=True)
                del a[2][5:]
        eintrag = self.je.setdefault(self.happen, [0.0, 0, []])
        eintrag[0] += ms
        eintrag[1] += 1
        top = eintrag[2]
        if len(top) < 3 or ms > top[-1][0]:
            top.append((ms, was, str(pfad)))
            top.sort(reverse=True)
            del top[3:]

    def _huelle(self, name, echt):
        uhr = self

        def gestoppt(*a, **k):
            if threading.get_ident() != uhr.faden:
                return echt(*a, **k)
            t0 = time.perf_counter()
            try:
                erg = echt(*a, **k)
            finally:
                uhr.buchen(name, a[0] if a else "",
                           (time.perf_counter() - t0) * 1000.0)
            if name == "scandir":
                return _ScanUhr(erg, uhr, a[0] if a else "")
            return erg
        return gestoppt

    def __enter__(self):
        for n in self.NAMEN:
            self._alt[n] = getattr(os, n)
            setattr(os, n, self._huelle(n, self._alt[n]))
        return self

    def __exit__(self, *exc):
        for n, f in self._alt.items():
            setattr(os, n, f)
        return False


class _ScanUhr(object):
    """Ein os.scandir, dessen Schritte gestoppt werden (siehe _FsUhr).
    Verhaelt sich nach aussen wie das Original: iterierbar, mit with,
    close()."""

    def __init__(self, it, uhr, pfad):
        self._it, self._uhr, self._pfad = it, uhr, pfad

    def __iter__(self):
        return self

    def __next__(self):
        t0 = time.perf_counter()
        try:
            return next(self._it)
        finally:
            self._uhr.buchen("scandir-lesen", self._pfad,
                             (time.perf_counter() - t0) * 1000.0)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def close(self):
        try:
            self._it.close()
        except Exception:                                # noqa: BLE001
            pass


def _kurz(pfad, n=38):
    pfad = str(pfad)
    return pfad if len(pfad) <= n else "..." + pfad[-(n - 3):]


def _abschnitt_p(b, fe, S, A, fm):
    """Abschnitt P. Die Teile 1 bis 3 messen ohne den zweiten Kern - so
    bleiben sie mit frueheren Laeufen vergleichbar."""
    helfer, A.INDEX_HELFER[0] = A.INDEX_HELFER[0], None
    try:
        systeme = _abschnitt_p_selbst(b, fe, S, A, fm)
        if systeme:
            _abschnitt_p_zweiter_kern(b, A, systeme)
    finally:
        A.INDEX_HELFER[0] = helfer


def _abschnitt_p_zweiter_kern(b, A, systeme):
    """Teil 4 (Build 446): dieselben Systeme mit dem Prozess auf dem
    zweiten Kern - erst alles neu, dann noch einmal aus dem Gemerkten.

    "Hauptprozess" ist die RECHENZEIT hier (thread_time): das Warten auf
    den anderen Kern zaehlt nicht mit, denn es haelt niemanden auf. Der
    laengste Happen ist ebenso Rechenzeit."""
    import shutil
    import tempfile
    from fe.index_helfer import IndexHelfer
    b("")
    b("   4) dasselbe mit dem zweiten Kern (Build 446)")
    ordner = tempfile.mkdtemp(prefix="dragend_index_")
    helfer = A.INDEX_HELFER[0] = IndexHelfer(speicher=ordner)
    b("      %-24s %10s %14s %16s" % ("", "gesamt ms", "Hauptprozess",
                                       "laengster Happen"))
    try:
        for was in ("neu gebaut", "gemerkt (2. Start)"):
            marke = [0.0]
            groesste = [0.0]

            def _zw():
                jetzt = time.thread_time()
                groesste[0] = max(groesste[0], jetzt - marke[0])
                marke[0] = jetzt
            t0, c0 = time.perf_counter(), time.thread_time()
            marke[0] = c0
            n = 0
            for sk in systeme:
                for w in A.INDEX_WARM_WURZELN:
                    A._art_index_cache.pop((w, sk), None)
                    n += len(A._art_index(w, sk, _zw))
                A._docs_index_cache.pop(sk, None)
                n += len(A._docs_index(sk, "boxart", _zw))
                _zw()
            b("      %-24s %10.0f %11.0f ms %13.1f ms"
              % (was, (time.perf_counter() - t0) * 1000.0,
                 (time.thread_time() - c0) * 1000.0, groesste[0] * 1000.0))
        b("      Eintraege %d, davon Ordner gebaut %d, gemerkt %d"
          % (n, helfer.gebaut, helfer.gemerkt))
        if not helfer.gebaut and not helfer.gemerkt:
            b("      -- der zweite Kern hat nichts beigetragen (siehe Log)")
    finally:
        helfer.beenden()
        shutil.rmtree(ordner, ignore_errors=True)
    b("      Zu vergleichen mit 'Vorarbeit zusammen' oben: die lief ganz")
    b("      im Hauptprozess. Jetzt zaehlt dort nur noch die Spalte")
    b("      'Hauptprozess'.")


def _abschnitt_p_selbst(b, fe, S, A, fm):
    """Die Namensverzeichnisse: was nach dem Start im Hintergrund laeuft.

    DER ANLASS (14.11.): "wenn ich denn mister anmache und das frontend
    startet hab ich das gefuehl als wenn die ersten 10 sekunden das
    joypad manchmal wie eingefroren ist ! und eingaben uebersprungen
    oder nicht wahrgenommen werden! danach wirds dann besser".

    Nach dem Start baut das Frontend fuer jedes System die
    Namensverzeichnisse der Cover (fe/art.py: _art_index fuer ART_HD und
    ART_BASE, _docs_index fuer die fremde Datenbank) - teils im Leerlauf
    der Hauptschleife (index_warmlaufen), teils in einem Faden
    (_prewarm_art_dirs). Beides ist zum grossen Teil reines Python, und
    beides war bisher nicht unterbrechbar: ein begonnenes Verzeichnis
    lief durch. Genau dieselbe Meldung gab es schon in Build 107 und
    Build 295.

    DREI TEILE:
      1) vergleichsname() je Aufruf, alte gegen neue Fassung, an den
         echten Dateinamen des groessten Cover-Ordners - und ob beide
         dasselbe liefern,
      2) jedes System kalt neu gebaut, mit der Zeit je System und dem
         LAENGSTEN Stueck zwischen zwei Happen - so lange wartet ein
         Druck jetzt hoechstens, wenn er in die Vorarbeit faellt,
      3) die Summe: so viel Vorarbeit liegt nach jedem Start an."""
    b("")
    b("-" * 62)
    b(" P  Namensverzeichnisse - die Vorarbeit nach dem Start (Build 321)")
    b("-" * 62)
    wurzeln = tuple(getattr(A, "INDEX_WARM_WURZELN", ()) or ())
    if not wurzeln or not hasattr(A, "_art_index"):
        b("   -- fe/art.py kennt die Namensverzeichnisse nicht")
        return
    systeme = []
    for _n, _node, sk in getattr(fe, "cats", ()) or ():
        if sk and sk not in systeme:
            systeme.append(sk)
    b("   Systeme mit eigenem Schluessel             %d" % len(systeme))
    if not systeme:
        return
    # Build 344: erst den Vorarbeit-Faden des Frontends fertig werden
    # lassen - sonst misst P, wer gerade die GIL hat, und nicht, wie
    # lang ein Happen ist.
    _va = getattr(fe, "_vorarbeit", None)
    if _va is not None and hasattr(_va, "warten"):
        _t_va = time.perf_counter()
        try:
            _va.warten(hoechstens=15.0)
        except Exception:                                # noqa: BLE001
            pass
        b("   Vorarbeit-Faden vorher abgewartet       %7.0f ms"
          % ((time.perf_counter() - _t_va) * 1000.0))
    _andere = [t.name for t in threading.enumerate()
               if t is not threading.current_thread() and t.is_alive()]
    b("   andere Faeden waehrend der Messung       %d%s"
      % (len(_andere), (" (" + ", ".join(_andere[:5]) + ")")
         if _andere else ""))
    # --- 1) vergleichsname alt gegen neu -------------------------------
    groesster, namen = None, []
    for sk in systeme:
        for w in wurzeln:
            try:
                alle = os.listdir(os.path.join(w, sk))
            except OSError:
                continue
            if len(alle) > len(namen):
                groesster, namen = os.path.join(w, sk), alle
    namen = [fn.rsplit(".", 1)[0] for fn in namen[:2000]]
    alt_fn = getattr(A, "vergleichsname_zeichenweise", None)
    if not namen or alt_fn is None:
        b("   -- keine Cover-Dateien gefunden, Teil 1 entfaellt")
    else:
        def _je(fn):
            t0 = time.perf_counter()
            for n in namen:
                fn(n)
            return (time.perf_counter() - t0) / len(namen) * 1000.0
        # Abwechselnd und je dreimal, der kleinste Wert zaehlt - sonst
        # bezahlt die erste Fassung das Aufwaermen (im Container stand
        # beim ersten Versuch "Faktor 0.8", abwechselnd gemessen 1.6).
        ms_alt = ms_neu = None
        for _ in range(3):
            a_ = _je(alt_fn)
            n_ = _je(A.vergleichsname)
            ms_alt = a_ if ms_alt is None else min(ms_alt, a_)
            ms_neu = n_ if ms_neu is None else min(ms_neu, n_)
        abw = sum(1 for n in namen if alt_fn(n) != A.vergleichsname(n))
        b("   1) vergleichsname, %d Namen aus %s"
          % (len(namen), groesster[-34:]))
        b("      zeichenweise (bis Build 320)       %8.4f ms je Aufruf"
          % ms_alt)
        b("      neu (Build 321)                    %8.4f ms je Aufruf"
          % ms_neu)
        b("      Faktor                             %8.1f"
          % (ms_alt / ms_neu if ms_neu > 0 else 0.0))
        b("      gleiches Ergebnis                  %s"
          % ("ja, bei allen %d" % len(namen) if abw == 0
             else "NEIN - %d Abweichungen, das waere ein Fehler" % abw))
    # --- 2) jedes System kalt neu bauen --------------------------------
    b("")
    b("   2) jedes System kalt neu gebaut (Cover-Ordner beider Wurzeln")
    b("      und das Cover der fremden Datenbank - genau ein Warmlauf-Tick)")
    BUDGET = 25.0
    t_ende = time.monotonic() + BUDGET
    zeilen = []
    luecke_max = [0.0]

    aufschluss = {}      # sk -> (happen_ms, fs_ms, anzahl, top, wo)
    aussen = [0.0, 0, []]   # Build 356, siehe _FsUhr.aussen

    def _bauen(sk):
        marke = [time.perf_counter()]
        groesste = [0.0]
        groesster_happen = [0]
        wo = ["Anfang"]
        stelle = ["Anfang"]
        uhr = _FsUhr()
        uhr.aussen = aussen

        def _zw():
            jetzt = time.perf_counter()
            if jetzt - marke[0] > groesste[0]:
                groesste[0] = jetzt - marke[0]
                groesster_happen[0] = uhr.happen
                wo[0] = stelle[0]
            marke[0] = jetzt
            uhr.happen += 1
        for w in wurzeln:
            A._art_index_cache.pop((w, sk), None)
        A._docs_index_cache.pop(sk, None)
        t0 = time.perf_counter()
        n = 0
        with uhr:
            for w in wurzeln:
                stelle[0] = "Cover-Ordner " + _kurz(w, 24)
                n += len(A._art_index(w, sk, _zw))
            stelle[0] = "fremde Datenbank"
            n += len(A._docs_index(sk, "boxart", _zw))
            _zw()
        fs = uhr.je.get(groesster_happen[0], [0.0, 0, []])
        aufschluss[sk] = (groesste[0] * 1000.0, fs[0], fs[1], fs[2], wo[0])
        return (time.perf_counter() - t0) * 1000.0, n, groesste[0] * 1000.0

    gemessen = 0
    for sk in systeme:
        if time.monotonic() > t_ende:
            break
        try:
            ms, n, lk = _bauen(sk)
        except Exception as e:                           # noqa: BLE001
            b("      %-12s -- %s" % (sk[:12], type(e).__name__))
            continue
        gemessen += 1
        zeilen.append((ms, sk, n, lk))
        luecke_max[0] = max(luecke_max[0], lk)
    zeilen.sort(reverse=True)
    b("      %-12s %10s %10s %16s"
      % ("System", "ms", "Eintraege", "laengster Happen"))
    for ms, sk, n, lk in zeilen[:10]:
        b("      %-12s %10.1f %10d %13.1f ms" % (sk[:12], ms, n, lk))
    if len(zeilen) > 10:
        b("      ... und %d weitere" % (len(zeilen) - 10))
    summe = sum(z[0] for z in zeilen)
    # --- Build 344: der laengste Happen aufgeschluesselt --------------
    b("")
    b("   2b) die drei laengsten Happen aufgeschluesselt (Build 344)")
    for sk in sorted(aufschluss, key=lambda k: -aufschluss[k][0])[:3]:
        hm, fsm, anz, top, wo_ = aufschluss[sk]
        b("      %-12s %7.1f ms, davon Dateisystem %7.1f ms in %d Aufrufen"
          % (sk[:12], hm, fsm, anz))
        b("         Python/Warten  %7.1f ms   endete in: %s"
          % (max(0.0, hm - fsm), wo_))
        for ms_, was, pfad in top:
            b("         %8.1f ms  %-13s %s" % (ms_, was, _kurz(pfad)))
    # --- Build 356: was ausserhalb der Karte liegt ------------------
    # NUTZERWUNSCH "langsamer USB-Zugriff": Bench 26 fand ihn nur, weil
    # er zufaellig im laengsten Happen steckte (402 ms, ein stat auf
    # einen Bildordner neben den ROMs auf usb0). Hier steht jetzt jeder
    # Zugriff ausserhalb von /media/fat - ueber alle Systeme. Steht da
    # "keiner", liegt beim Vorbereiten nichts mehr auf USB oder im Netz.
    b("")
    b("   2c) Zugriffe ausserhalb der SD-Karte (USB, Netz) - Build 356")
    if not aussen[1]:
        b("      keiner - beim Vorbereiten wird nur die Karte gelesen")
    else:
        b("      zusammen %9.1f ms in %d Aufrufen" % (aussen[0], aussen[1]))
        for ms_, was, pfad in aussen[2]:
            b("         %8.1f ms  %-13s %s" % (ms_, was, _kurz(pfad)))
    b("")
    b("   3) gemessen %d von %d Systemen" % (gemessen, len(systeme)))
    b("      Vorarbeit zusammen                 %8.0f ms" % summe)
    b("      teuerstes System am Stueck         %8.0f ms"
      % (zeilen[0][0] if zeilen else 0.0))
    b("      laengster Happen ueberhaupt        %8.1f ms" % luecke_max[0])
    # Build 347: was die gemerkten leeren Bildordner gespart haben.
    _merker = getattr(A, "_leer_merker", None)
    if _merker is not None:
        try:
            b("      gemerkte leere Bildordner          %8d"
              % len(_merker()))
            b("      davon diese Sitzung uebersprungen  %8d"
              % A.LEER_UEBERSPRUNGEN[0])
        except Exception:                                # noqa: BLE001
            pass
    b("")
    b("   ZU LESEN ALS: 'teuerstes System am Stueck' ist, wie lange ein")
    b("   Druck bis Build 320 hoechstens wartete, wenn er in einen")
    b("   Warmlauf-Tick fiel - der lief durch. 'laengster Happen' ist")
    b("   die Wartezeit seit Build 321: der Tick bricht beim naechsten")
    b("   Happen ab. 'Vorarbeit zusammen' ist, wie viel davon nach jedem")
    b("   Start im Leerlauf und im Faden ansteht - das sind die 'ersten")
    b("   10 Sekunden'. Ob ein Druck dabei verloren ging, steht in")
    b("   Abschnitt L ('Vom Kernel verworfen') und im Log")
    b("   (EINGABE: ... SYN_DROPPED, EINGABE-STAU).")
    b("   2b sagt, WORAN der laengste Happen haengt: steht fast alles")
    b("   beim Dateisystem und dort EIN langsamer Aufruf, ist es ein")
    b("   kalter Zugriff auf die Karte (dann hilft nur, ihn aus dem")
    b("   Hauptfaden zu halten); steht es bei 'Python/Warten', rechnet")
    b("   der Happen zu lange oder ein anderer Faden hielt die GIL.")
    return [z[1] for z in zeilen]


def _abschnitt_q(b, fe, S, A, fm):
    """Die Hauptseite DURCHBLAETTERN - das Fenster wandert mit (Build 323).

    DER ANLASS steht in seinem Log vom 14.11.: auf der Hauptseite
    ("Seite=0"), bei gehaltener Taste "up", zweiunddreissig
    RUCKLER-Zeilen hintereinander mit je 80 bis 110 ms. Abschnitt J
    nennt fuer dieselbe Seite 20 bis 42 ms je Schritt - aber J pendelt
    mit Absicht INNERHALB des sichtbaren Fensters (fenster_spanne()).
    Wer die Taste haelt, laeuft ueber den Rand, und dann muss das
    Fenster mitwandern. Diesen Schritt hat bisher kein Abschnitt
    gemessen.

    Gemessen wird je Ansicht: zweimal durch alle Kategorien, in
    Einerschritten, so wie die Taste es tut - mit Mittel, Median, dem
    langsamsten Schritt und wie viele Schritte ein VOLLBILD gezeichnet
    haben (fb.full_redraw_gen - dieselbe Zaehlung wie "Vollbild-Flips" in
    Abschnitt J). Nicht gezaehlt wird, wie oft draw() lief: ausser der
    Liste nehmen alle Ansichten der Hauptseite IMMER draw() und haben
    darin ihren eigenen schnellen Weg - die Zahl hiesse also nichts."""
    b("")
    b("-" * 62)
    b(" Q  Hauptseite durchblaettern - das Fenster wandert (Build 323)")
    b("-" * 62)
    n = len(getattr(fe, "cats", ()) or ())
    if n < 3:
        b("   -- zu wenige Kategorien")
        return
    _s_page, _s_cat = fe.page, fe.cat_i
    _s_ansicht = fe.aktuelle_ansicht_haupt() if hasattr(
        fe, "aktuelle_ansicht_haupt") else None
    _echt_draw = fe.draw
    b("   %d Kategorien, je Ansicht %d Schritte (zweimal ganz durch)"
      % (n, 2 * n))
    b("   %-12s %9s %9s %9s %12s"
      % ("Ansicht", "Mittel", "Median", "langsam", "Vollbild"))
    try:
        fe.page = 0
        for ansicht in ansichten_der_seite(S, 0):
            if ansicht_einstellen(fe, 0, ansicht) != ansicht:
                continue
            schritt = schritt_funktion(fe, 0)
            fe.cat_i = 0
            fe.cat_scroll = 0
            fe._force_full_redraw = True
            _echt_draw()
            fe._last_input_time = 0
            zeiten = []
            voll = 0
            for k in range(1, 2 * n + 1):
                gen = getattr(fe.fb, "full_redraw_gen", 0)
                t0 = time.perf_counter()
                schritt(k)
                zeiten.append((time.perf_counter() - t0) * 1000.0)
                if getattr(fe.fb, "full_redraw_gen", 0) != gen:
                    voll += 1
            b("   %-12s %7.2f ms %7.2f ms %7.2f ms %7d von %d"
              % (ansicht, sum(zeiten) / len(zeiten), _median(zeiten),
                 max(zeiten), voll, len(zeiten)))
    finally:
        fe.page, fe.cat_i = _s_page, _s_cat
        if _s_ansicht:
            try:
                fe.ansicht_haupt_setzen(_s_ansicht)
            except Exception:                            # noqa: BLE001
                pass
    b("")
    b("   ZU LESEN ALS: liegt 'Mittel' hier deutlich ueber Abschnitt J")
    b("   und ist 'Vollbild' gross, dann kostet das MITWANDERN des")
    b("   Fensters - das sind die 80 bis 110 ms aus den RUCKLER-Zeilen")
    b("   beim Halten der Taste. Die RUCKLER-Zeile nennt seit Build 323")
    b("   die Ansicht ('Ansicht=...').")


# ======================================================================
# BUILD 343: KATEGORIE OEFFNEN (R), RUECKKEHR AUS DEM CORE (S), SPEICHER (T)
# ======================================================================
def _abschnitt_u(b, fe, S, A, fm):
    """Die Spieleliste, wenn das Fenster mitwandert (Build 358).

    DER ANLASS: haelt man in einer langen Liste die Taste, ist ab dem
    Listenrand JEDER Schritt einer, bei dem das Fenster eine Zeile
    weiterrueckt. Abschnitt J misst das mit Absicht nicht (er pendelt
    im Fenster), Abschnitt L laeuft quer durch und mischt beides. Bench
    28 zeigte den Unterschied nur indirekt: J "Liste liste" 31 ms, L
    45 ms im Mittel, die Frist 62 ms.

    Gemessen wird je Ansicht der Spieleliste: vom unteren Rand des
    Fensters 40 Schritte nach unten, jeder davon wandert. Dazu, wie oft
    das GANZE Bild hinausging und wie viele MB je Schritt - seit Build
    358 gehen in der Listenansicht nur Kopf, Listenblock, Fusszeile und
    das Panel hinaus."""
    b("")
    b("-" * 62)
    b(" U  Spieleliste - das Fenster wandert (Build 358)")
    b("-" * 62)
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None or kat_n < 60:
        b("   -- keine Kategorie mit mindestens 60 Eintraegen")
        return
    fbo = fe.fb
    _s = (fe.page, fe.cat_i, fe.item_i, getattr(fe, "scroll", 0),
          list(getattr(fe, "nav_path", []) or []))
    _s_taste = (getattr(fe, "_last_input_time", 0.0),
                getattr(getattr(fe, "inp", None), "_last_repeat_time", 0.0),
                getattr(fe, "_last_scroll_dir", 1))
    _s_ansicht = fe.aktuelle_ansicht() if hasattr(fe, "aktuelle_ansicht") \
        else None
    echt_voll = fbo.flip
    echt_rect = getattr(fbo, "flip_rechtecke", None)
    echt_rows = fbo.flip_rows
    konto = {"voll": 0, "bytes": 0}

    def h_voll(skip_vsync=False):
        konto["voll"] += 1
        konto["bytes"] += fbo.size
        return echt_voll(skip_vsync)

    def h_rect(rechtecke, skip_vsync=False):
        n = echt_rect(rechtecke, skip_vsync=skip_vsync)
        konto["bytes"] += n or 0
        return n

    def h_rows(y, h, skip_vsync=False):
        konto["bytes"] += max(0, h) * fbo.stride
        return echt_rows(y, h, skip_vsync)

    b("   gemessen in: %s (%d Eintraege), je Ansicht 40 Schritte"
      % (kat_name, kat_n))
    b("   %-12s %9s %9s %9s %10s %9s %9s"
      % ("gehalten", "Mittel", "Median", "langsam", "Vollbild", "MB/Schr",
         "einzeln"))
    try:
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        fbo.flip = h_voll
        if echt_rect is not None:
            fbo.flip_rechtecke = h_rect
        fbo.flip_rows = h_rows
        for ansicht in ansichten_der_seite(S, 1):
            if ansicht_einstellen(fe, 1, ansicht) != ansicht:
                continue
            def _lauf(ab, gehalten):
                """40 wandernde Schritte ab Eintrag ab. Beim Halten mit der
                Luft, die das Frontend zwischen zwei Schritten laesst
                (REPEAT_MESS_RESERVE)."""
                taste_halten(fe, False)
                fe._last_scroll_dir = 1
                fe.item_i = ab
                fe.scroll = ab
                fe._force_full_redraw = True
                fe.draw()
                sichtbar = max(1, int(getattr(fe, "items_visible", 1) or 1))
                schritt = schritt_funktion(fe, 1)
                start = ab + sichtbar - 1
                for k in range(start - 3, start + 1):
                    taste_halten(fe, gehalten)
                    schritt(max(0, k))
                zeiten = []
                konto["voll"] = 0
                konto["bytes"] = 0
                for k in range(start + 1, start + 41):
                    taste_halten(fe, gehalten)
                    t0 = time.perf_counter()
                    schritt(k)
                    dt = time.perf_counter() - t0
                    zeiten.append(dt * 1000.0)
                    if gehalten:
                        time.sleep(dt * 0.15)
                return zeiten

            # Andere Eintraege fuer den zweiten Lauf - sonst laegen deren
            # Cover schon im Speicher.
            zeiten = _lauf(0, True)
            voll, menge = konto["voll"], konto["bytes"]
            einzeln = _lauf(min(200, max(0, kat_n - 120)), False)
            b("   %-12s %6.2f ms %6.2f ms %6.2f ms %7d/%d %9.2f %6.2f ms"
              % (ansicht, sum(zeiten) / len(zeiten), _median(zeiten),
                 max(zeiten), voll, len(zeiten),
                 menge / 1048576.0 / len(zeiten),
                 sum(einzeln) / len(einzeln)))
    finally:
        fbo.flip = echt_voll
        if echt_rect is not None:
            fbo.flip_rechtecke = echt_rect
        fbo.flip_rows = echt_rows
        (fe.page, fe.cat_i, fe.item_i, fe.scroll, fe.nav_path) = _s
        (fe._last_input_time, _rep, fe._last_scroll_dir) = _s_taste
        if getattr(fe, "inp", None) is not None:
            fe.inp._last_repeat_time = _rep
        if _s_ansicht:
            try:
                fe.ansicht_setzen(_s_ansicht)
            except Exception:                            # noqa: BLE001
                pass
    b("")
    b("   ZU LESEN ALS: 'Mittel' ist, was ein Schritt beim Halten der")
    b("   Taste ueber den Listenrand kostet - der Normalfall in langen")
    b("   Listen. 'einzeln' ist derselbe Schritt ohne gehaltene Taste und")
    b("   ohne Pause: dann liest er sein Cover selbst von der Karte (so")
    b("   mass dieser Abschnitt bis Bench 34). 'Vollbild' sollte in der")
    b("   Liste 0 sein (seit Build 358); 'MB/Schr' ist, was dabei auf den")
    b("   Schirm geht (das ganze Bild sind %.2f MB)." % (fbo.size / 1048576.0))


def _ohne_vorlesen(fe, funktion, *args):
    """funktion(*args) mit abgeschaltetem Vorlesen der Kachelansichten
    (Build 359). Ohne das Vorlesen im Frontend (aelter als Build 359)
    laeuft sie einfach so."""
    if not hasattr(fe, "_vorauslesen_kacheln"):
        return funktion(*args)
    fe._vorauslesen_kacheln = lambda *_a, **_k: []
    try:
        return funktion(*args)
    finally:
        try:
            del fe._vorauslesen_kacheln
        except AttributeError:
            pass
        lader = getattr(fe, "lader", None)
        if lader is not None:
            try:
                lader.abbrechen()
            except Exception:                            # noqa: BLE001
                pass


def _abschnitt_v(b, fe, S, A, fm):
    """Raster, Galerie und Coverflow - mit und ohne Vorlesen (Build 359).

    DER ANLASS steht in Bench 29: liegt ein Cover auf der Karte, aber
    nicht im Arbeitsspeicher, kostet ein Schritt im Coverflow doppelt so
    viel wie warm (82 gegen 42 ms), in der Galerie ebenso. Seit Build
    359 meldet jeder Schritt die Cover der naechsten Schritte beim
    Nachlade-Faden an (_vorauslesen_kacheln() im Frontend).

    GEMESSEN wird wie in Abschnitt O: Arbeitsspeicher leer, die
    Miniaturen liegen auf der Karte, Taste gehalten. Drei Laeufe je
    Ansicht - ohne Vorlesen, mit, und mit im Tempo des ersten (dort
    sollte 'ohne Cover' nicht groesser sein als ohne Vorlesen).
    'ohne Cover' zaehlt die Cover, die ein Schritt auslassen musste,
    weil sie noch nicht da waren."""
    b("")
    b("-" * 62)
    b(" V  Raster, Galerie, Coverflow: Vorlesen (Build 359)")
    b("-" * 62)
    lader = getattr(fe, "lader", None)
    if lader is None or not hasattr(fe, "_vorauslesen_kacheln"):
        b("   -- kein Vorlesen (frontend.py aelter als Build 359)")
        return
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None or kat_n < 40:
        b("   -- keine Kategorie mit mindestens 40 Eintraegen")
        return
    _s = (fe.page, fe.cat_i, fe.item_i, getattr(fe, "scroll", 0),
          list(getattr(fe, "nav_path", []) or []),
          getattr(fe, "_last_input_time", 0.0),
          getattr(fe, "_last_scroll_dir", 1))
    _s_ansicht = fe.aktuelle_ansicht() if hasattr(fe, "aktuelle_ansicht") \
        else None
    ART = A.ART
    b("   gemessen in: %s (%d Eintraege), Arbeitsspeicher vor jedem Lauf"
      % (kat_name, kat_n))
    b("   geleert, Taste gehalten")
    b("   %-10s %-22s %9s %9s %11s"
      % ("Ansicht", "Lauf", "Mittel", "langsam", "ohne Cover"))
    try:
        fe.page = 1
        fe.cat_i = kat_i
        fe.nav_path = []
        zeichnen = zeichen_funktion(fe, 1)

        def _gehe(i, gehalten):
            alt = fe.item_i
            fe.item_i = i
            fe._last_scroll_dir = 1
            taste_halten(fe, gehalten)
            zeichnen(alt)

        for ansicht in ("raster", "galerie", "coverflow"):
            if ansicht_einstellen(fe, 1, ansicht) != ansicht:
                continue
            # Build 360: auch das erste Bild rechnet selbst - siehe 1).
            _ausl = getattr(ART, "auslagern", None)
            ART.auslagern = None
            try:
                fe.item_i = 0
                fe._force_full_redraw = True
                fe._last_input_time = 0.0
                fe.draw()
            finally:
                ART.auslagern = _ausl
            pro = max(1, int(getattr(fe, "items_visible", 1) or 1))
            schritte = {"raster": 2 * pro + 2, "galerie": 2 * pro + 2,
                        "coverflow": 30}[ansicht]
            schritte = max(4, min(schritte, kat_n - 3))
            # 1) Die Miniaturen herstellen, im Stillstand - auch die der
            #    Seite NACH dem letzten Schritt (die liest das Vorlesen
            #    dort schon an).
            #
            #    BUILD 360: IM HAUPTFADEN. Bench 30 zeigte in allen drei
            #    Laeufen dieselbe Zahl "ohne Cover" - die Miniaturen
            #    lagen nach diesem Schritt gar nicht auf der Karte: das
            #    Zeichnen gab das Rechnen an den Vorauslader-Prozess ab
            #    (ART.auslagern), und der war noch nicht fertig. Dann
            #    gibt es fuer das Vorlesen nichts zu lesen, und der
            #    Vergleich misst nur seine Kosten. Hier wird deshalb
            #    selbst gerechnet, und gezaehlt, was danach daliegt.
            _ausl = getattr(ART, "auslagern", None)
            ART.auslagern = None
            try:
                for i in range(0, schritte + pro + 3):
                    if i >= kat_n:
                        break
                    _gehe(i, False)
            finally:
                ART.auslagern = _ausl
            _st = getattr(A, "thumb_schreib_stand", None)
            _ende = time.monotonic() + 30.0
            while _st is not None and time.monotonic() < _ende:
                try:
                    if _st()[0] <= 0:
                        break
                except Exception:                        # noqa: BLE001
                    break
                time.sleep(0.05)
            time.sleep(0.2)
            # Was davon jetzt auf der Karte liegt - in genau den
            # Kaesten, die das Vorlesen anfragt.
            try:
                _items = fe._display_items()
                _syskey = fe.cats[fe.cat_i][2]
                _L = fe.layout_items(fe.hat_artspalte(_items, _syskey))
                _soll = set()
                _alt_i = fe.item_i
                for i in range(0, schritte):
                    fe.item_i = i
                    for idx, bb, hh in fe._kachel_ziele(
                            ansicht, len(_items), _L):
                        pk = fe.cover_pfad_und_kasten(
                            _items[idx], _syskey, ("fest", bb, hh, _L["s"]))
                        if pk and pk[0]:
                            _soll.add(pk)
                fe.item_i = _alt_i
                _da = sum(1 for pk in _soll if A.thumb_cache_has(*pk))
                b("   %-10s Miniaturen auf der Karte: %d von %d"
                  % (ansicht, _da, len(_soll)))
            except Exception as e:                       # noqa: BLE001
                b("   %-10s Miniaturen auf der Karte: nicht gezaehlt (%s)"
                  % (ansicht, e))

            def _lauf(takt):
                lader.abbrechen()
                time.sleep(0.15)
                while lader.abholen():
                    pass
                ART.ram_leeren()
                fe._vk_merk = None
                fe.item_i = 0
                fe._last_input_time = 0.0
                fe._force_full_redraw = True
                fe.draw()
                ohne0 = getattr(ART, "_defer_count", 0)
                zeiten = []
                for i in range(1, schritte + 1):
                    ts = time.perf_counter()
                    _gehe(i, True)
                    dt = time.perf_counter() - ts
                    zeiten.append(dt * 1000.0)
                    if takt:
                        rest = takt - dt
                        if rest > 0:
                            time.sleep(rest)
                return (sum(zeiten) / len(zeiten), max(zeiten),
                        getattr(ART, "_defer_count", 0) - ohne0)

            fe._vorauslesen_kacheln = lambda *_a, **_k: []
            try:
                alt_ms, alt_max, alt_ohne = _lauf(0.0)
            finally:
                try:
                    del fe._vorauslesen_kacheln
                except AttributeError:
                    pass
            neu_ms, neu_max, neu_ohne = _lauf(0.0)
            tk_ms, tk_max, tk_ohne = _lauf(alt_ms / 1000.0)
            for titel, ms, mx, ohne in (
                    ("ohne Vorlesen", alt_ms, alt_max, alt_ohne),
                    ("mit Vorlesen", neu_ms, neu_max, neu_ohne),
                    ("mit, im Tempo von ohne", tk_ms, tk_max, tk_ohne)):
                b("   %-10s %-22s %6.2f ms %6.2f ms %6d/%d"
                  % (ansicht, titel, ms, mx, ohne, schritte))
    finally:
        try:
            lader.abbrechen()
        except Exception:                                # noqa: BLE001
            pass
        (fe.page, fe.cat_i, fe.item_i, fe.scroll, fe.nav_path,
         fe._last_input_time, fe._last_scroll_dir) = _s
        if _s_ansicht:
            try:
                fe.ansicht_setzen(_s_ansicht)
            except Exception:                            # noqa: BLE001
                pass
    b("")
    b("   ZU LESEN ALS: 'ohne' gegen 'mit' ist der Gewinn je Schritt,")
    b("   'langsam' der laengste Schritt - im Raster der Seitenwechsel.")
    b("   Die Zeilen sind OHNE Warten auf die Taste gemessen; im Betrieb")
    b("   hat der Faden zwischen zwei Schritten mehr Zeit, und es kommt")
    b("   mehr an. In der dritten Zeile sollte 'ohne Cover' nicht")
    b("   groesser sein als in der ersten.")


def _mb(kb):
    return "%7.1f MB" % (kb / 1024.0) if isinstance(kb, (int, float)) \
        else "      -   "


class _Einzeln(object):
    """Solange dieser Block laeuft, zeichnet jeder Aufruf fuer sich wie
    bis Build 444 (ein Eintrag am Framebuffer-Objekt verdeckt den der
    Klasse)."""

    def __init__(self, fbo, an=True):
        self.fbo = fbo
        self.an = an and getattr(fbo, "auftrag_ausfuehrer", None) is not None

    def __enter__(self):
        if self.an:
            self.fbo.buf                 # was aussteht, vorher zeichnen
            self.fbo.auftrag_ausfuehrer = None
        return self

    def __exit__(self, *_a):
        if self.an:
            self.fbo.__dict__.pop("auftrag_ausfuehrer", None)


def _abschnitt_x(b, fe, S, A, fm):
    """Der Zeichenschritt als EIN Auftrag (Build 445) - gegen denselben
    Schritt mit einzelnen Aufrufen.

    Beide Wege abwechselnd, Runde fuer Runde, damit eine Pause des
    Systems nicht nur den einen trifft. Dazu, wie viel des Schritts in C
    steckt: der Rest ist Python."""
    b("")
    b("-" * 62)
    b(" X  Zeichenschritt in einem Zug (Build 445)")
    b("-" * 62)
    fbo = getattr(fe, "fb", None)
    echt = getattr(fbo, "auftrag_ausfuehrer", None)
    if echt is None:
        b("   -- die geladene libdragend kann das nicht (vor Version 10),")
        b("      oder DRAGEND_EINZELN ist gesetzt")
        return
    kat_i, _kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen gefunden")
        return
    _s = (fe.page, fe.cat_i, fe.item_i, getattr(fe, "scroll", 0),
          list(getattr(fe, "nav_path", []) or []))
    _s_ansichten = {}
    zaehler = {"ms": 0.0, "n": 0, "auftraege": 0}

    def gemessen(dst, stride, hoehe, breite, a, schirm=None, flips=()):
        t0 = time.perf_counter()
        ok = echt(dst, stride, hoehe, breite, a, schirm, flips)
        zaehler["ms"] += (time.perf_counter() - t0) * 1000.0
        zaehler["n"] += 1
        zaehler["auftraege"] += len(a) // 9
        return ok

    b("   Spieleliste gemessen in: %s; Median aus je 40 Schritten"
      % kat_name)
    b("   %-17s %9s %9s %7s  %8s %8s %6s"
      % ("Ansicht", "einzeln", "ein Zug", "Faktor", "davon C", "Auftraege",
         "Rufe"))
    try:
        for seite in (0, 1):
            fe.page = seite
            fe.nav_path = []
            if seite:
                fe.cat_i = kat_i
            _s_ansichten[seite] = (fe.aktuelle_ansicht() if seite
                                   else fe.aktuelle_ansicht_haupt())
            for ansicht in ansichten_der_seite(S, seite):
                if ansicht_einstellen(fe, seite, ansicht) != ansicht:
                    continue
                if seite:
                    fe.item_i = fe.scroll = 0
                else:
                    fe.cat_i = 0
                schritt = schritt_funktion(fe, seite)
                schritt(0)
                spanne = fenster_spanne(fe, seite)
                for i in range(spanne):
                    schritt(i)
                zeiten = {True: [], False: []}
                zaehler.update(ms=0.0, n=0, auftraege=0)
                k = 0
                for _runde in range(5):
                    for einzeln in (True, False):
                        with _Einzeln(fbo, einzeln):
                            if not einzeln:
                                fbo.auftrag_ausfuehrer = gemessen
                            try:
                                for _ in range(8):
                                    k += 1
                                    t0 = time.perf_counter()
                                    schritt(k % spanne)
                                    zeiten[einzeln].append(
                                        (time.perf_counter() - t0) * 1000.0)
                            finally:
                                if not einzeln:
                                    fbo.__dict__.pop("auftrag_ausfuehrer",
                                                     None)
                alt = _median(zeiten[True])
                neu = _median(zeiten[False])
                n = float(len(zeiten[False]))
                b("   %-17s %6.2f ms %6.2f ms %6.1fx  %5.2f ms %8.0f %6.1f"
                  % (("Haupt " if seite == 0 else "Liste ") + ansicht,
                     alt, neu, alt / max(0.001, neu), zaehler["ms"] / n,
                     zaehler["auftraege"] / n, zaehler["n"] / n))
            ansicht_einstellen(fe, seite, _s_ansichten[seite])
    finally:
        fbo.__dict__.pop("auftrag_ausfuehrer", None)
        (fe.page, fe.cat_i, fe.item_i, fe.scroll, fe.nav_path) = _s
    b("")
    b("   ZU LESEN ALS: 'einzeln' ist der Schritt wie bis Build 444, 'ein")
    b("   Zug' der von heute. 'davon C' ist die Zeit im einen Aufruf -")
    b("   Zeichnen und Kopie auf den Schirm zusammen. Was darueber")
    b("   hinausgeht, ist Python; nur dort ist danach noch etwas zu")
    b("   holen. 'Rufe' sollte 1 sein (in der Liste 2).")


def _abschnitt_t(b, fe, speicher_start=None):
    """Speicher - so, wie der Kernel ihn diesem Prozess zuschreibt
    (/proc/self/status). Am ENDE des Bench gefragt, damit "jetzt" alle
    Zwischenspeicher enthaelt, die das Durchblaettern gefuellt hat;
    "beim Start des Bench" ist der Stand direkt nach dem Aufbau.

    Waehrend ein Spiel laeuft, kann der Bench nicht messen - diesen Wert
    schreibt run_core() bei jedem echten Spielstart mit in die
    Rueckkehr-Datei (fe/messwerte.py)."""
    b("")
    b("-" * 62)
    b(" T  Speicher (Build 343)")
    b("-" * 62)
    jetzt = MESS.speicher()
    if not jetzt:
        b("   -- /proc/self/status nicht lesbar, nichts zu messen")
        return
    start = speicher_start or {}

    def z(name, wert):
        b("   %-40s %s" % (name, wert))
    z("belegt beim Start des Bench", _mb(start.get("belegt")))
    z("belegt jetzt (nach allen Abschnitten)", _mb(jetzt.get("belegt")))
    z("  davon eigene Daten (ohne Programmcode)", _mb(jetzt.get("anonym")))
    z("Spitze seit dem Start", _mb(jetzt.get("spitze")))
    sysm = MESS.system_speicher()
    if sysm:
        b("   Linux auf diesem MiSTer: gesamt %s, frei %s"
          % (_mb(sysm.get("gesamt")).strip(),
             _mb(sysm.get("verfuegbar")).strip()))
    im_core = [e.get("speicher_im_core_kb") for e in MESS.rueckkehr_laden()
               if isinstance(e.get("speicher_im_core_kb"), (int, float))]
    if im_core:
        z("waehrend eines Spiels (letzte von %d)" % len(im_core),
          _mb(im_core[-1]))
    else:
        z("waehrend eines Spiels", "-- noch keine Messung:")
        b("      einmal ein Spiel starten und beenden, dann den Bench")
        b("      noch einmal laufen lassen (siehe Abschnitt S)")
    b("")
    b("   ZU LESEN ALS: das Frontend bleibt waehrend des Spiels im")
    b("   Speicher - es wartet auf den Ausstieg (Pad-Kombination, F1),")
    b("   zaehlt die Spielzeit und ist danach ohne Neustart sofort da.")
    b("   Den Cores nimmt das nichts weg: Linux bekommt auf dem MiSTer")
    b("   nur seinen eigenen Teil des Speichers, die Cores haben ihren")
    b("   Bereich ausserhalb davon.")


def _abschnitt_s(b):
    """Rueckkehr aus dem Core - aus den Messungen, die run_core() bei
    jeder ECHTEN Rueckkehr ablegt. Nachstellen laesst sich das nicht:
    der Bench kann keinen Core starten, ohne sich selbst zu beenden."""
    b("")
    b("-" * 62)
    b(" S  Rueckkehr aus dem Core (Build 343)")
    b("-" * 62)
    alle = MESS.rueckkehr_laden()
    if not alle:
        b("   -- noch keine Messung. Seit Build 343 misst das Frontend")
        b("      jede Rueckkehr aus einem Spiel selbst. Einmal ein Spiel")
        b("      starten und beenden, dann den Bench wiederholen.")
        return
    b("   Messungen                                %d (die letzten %d"
      " werden gemerkt)" % (len(alle), MESS.RUECKKEHR_MAX))

    def zeile(name, schl, werte=None):
        werte = werte if werte is not None else alle
        w = [e.get(schl) for e in werte
             if isinstance(e.get(schl), (int, float))]
        if not w:
            return
        b("   %-34s Median %6.0f ms, laengste %6.0f ms"
          % (name, MESS.median(w), max(w)))
    # Build 359: Musik und Overlay kommen seit diesem Build NACH dem
    # ersten Bild. Messungen davor zaehlten sie mit - beide in EINEN
    # Median zu werfen, ergaebe eine Zahl, die keiner der beiden Wege
    # je gemessen hat. Gibt es neue, gelten die Zeilen nur fuer sie.
    neu = [e for e in alle if e.get("listen_danach")]
    basis = neu or alle
    if neu:
        b("   davon seit Build 359 (Musik nach dem Bild) %d" % len(neu))
    zeile("Menue erkannt -> erstes Bild", "gesamt_ms", basis)
    zeile("  Nacharbeit (Spielzeit, OBS, RA, Listen)", "nacharbeit_ms",
          basis)
    zeile("  Rest der Pause fuer MiSTer", "pause_ms", basis)
    if not neu:
        zeile("  Musik, Overlay", "listen_ms", basis)
    zeile("  Bildschirm uebernehmen", "konsole_ms", basis)
    zeile("    darin vorgezeichnet (Build 344)", "vorgezeichnet_ms", basis)
    zeile("  erstes Bild auf den Schirm", "zeichnen_ms", basis)
    if neu:
        zeile("danach Musik, Overlay (Build 359)", "listen_ms", neu)
        alt_ = [e for e in alle if not e.get("listen_danach")]
        zeile("zum Vergleich: vor Build 359", "gesamt_ms", alt_)
    taste = [e for e in basis if isinstance(e.get("ab_ausstieg_ms"),
                                            (int, float))]
    if taste:
        zeile("Ausstiegs-Taste -> erstes Bild (%d)" % len(taste),
              "ab_ausstieg_ms", taste)
    b("   die letzten:")
    for e in alle[-5:]:
        try:
            wann = time.strftime("%d.%m. %H:%M", time.localtime(e["zeit"]))
        except Exception:                                # noqa: BLE001
            wann = "?"
        b("      %s  %5d ms  (%s)" % (wann, e.get("gesamt_ms", 0),
                                      e.get("weg", "?")))
    b("")
    b("   ZU LESEN ALS: 'Menue erkannt' ist der Moment, in dem das")
    b("   Frontend sieht, dass MiSTer wieder im Menue ist. Beim Ausstieg")
    b("   ueber Pad-Kombination oder F1 zaehlt die Zeile 'Ausstiegs-")
    b("   Taste' ab dem Druck selbst. SEIT BUILD 344: nachgesehen wird")
    b("   alle 0,2 s (vorher 0,7 s), die Pause von einer Sekunde zaehlt")
    b("   ab dem Menue (die Nacharbeit laeuft in ihr), und das erste")
    b("   Bild wird waehrend der F9-Frist vorgezeichnet. SEIT BUILD")
    b("   359 kommen Musik und Overlay erst NACH dem ersten Bild; die")
    b("   Zeilen oben gelten dann nur fuer diese neuen Messungen, die")
    b("   aelteren stehen als Vergleich darunter.")


def _abschnitt_r(b, fe, S):
    """Eine Kategorie oeffnen - die groesste, so wie sie der Nutzer
    oeffnet: Liste aufbereiten (sortieren, filtern, Ordner davor) und das
    erste Bild in der eingestellten Ansicht. Drei Zahlen, weil sie
    verschiedenes sagen:

      erstes Mal     so, wie es der Bench vorfindet
      Liste neu      die Liste wird neu aufbereitet, die Cover liegen
                     schon im Speicher - das Oeffnen selbst
      alles warm     nichts neu aufzubereiten - nur das Zeichnen"""
    b("")
    b("-" * 62)
    b(" R  Kategorie oeffnen (Build 343)")
    b("-" * 62)
    kat_i, kat_n, kat_name = _groesste_kategorie(fe)
    if kat_i is None:
        b("   -- keine Kategorie mit Eintraegen gefunden")
        return
    node = fe.cats[kat_i][1]
    _s = (fe.page, fe.cat_i, list(getattr(fe, "nav_path", []) or []),
          getattr(fe, "item_i", 0), getattr(fe, "scroll", 0))
    try:
        ansicht = fe.aktuelle_ansicht() if hasattr(fe, "aktuelle_ansicht") \
            else "?"
    except Exception:                                    # noqa: BLE001
        ansicht = "?"
    b("   %s, %d Eintraege, Ansicht %s" % (kat_name, kat_n, ansicht))

    def oeffnen(neu_aufbereiten):
        if neu_aufbereiten:
            node.pop("_display_items_cache", None)
            if hasattr(fe, "_anzeige_geaendert"):
                fe._anzeige_geaendert()
        fe.page = 0
        fe.cat_i = kat_i
        t0 = time.perf_counter()
        fe.page = 1
        fe.nav_path = []
        fe.item_i = 0
        fe.scroll = 0
        fe._force_full_redraw = True
        fe.fb.mark_full_redraw()
        fe.draw()
        return (time.perf_counter() - t0) * 1000.0
    try:
        erst = oeffnen(True)
        neu = [oeffnen(True) for _ in range(3)]
        warm = [oeffnen(False) for _ in range(3)]
        b("   erstes Mal                               %8.1f ms" % erst)
        b("   Liste neu aufbereitet (Median von 3)     %8.1f ms"
          % MESS.median(neu))
        b("   alles warm, nur zeichnen (Median von 3)  %8.1f ms"
          % MESS.median(warm))
    finally:
        (fe.page, fe.cat_i, fe.nav_path, fe.item_i, fe.scroll) = _s
    b("")
    b("   ZU LESEN ALS: gemessen wird die groesste Liste DIREKT in einer")
    b("   Kategorie (Ordner zaehlen als ein Eintrag). Die Spiele liegen")
    b("   schon im Speicher - eingelesen werden sie beim Start")
    b("   (Abschnitt A), nicht beim Oeffnen.")


def _abschnitt_w(b, fe):
    """Der Weihnachts-Schnee (Build 371): was ein Schneebild kostet und
    was er einem Tastendruck hinzufuegt.

    Nutzerwunsch: "kriegen wir die Weihnachtsdeko fluessiger? oder dass
    es waehrend der Bedienung weiter laeuft?" Seit Build 371 faellt er
    mit 30 Bildern je Sekunde und bleibt bei einzelnen Tastendruecken
    liegen (im Puffer weggeraeumt, vor dem Flip wieder eingesetzt). Bei
    GEHALTENER Taste ist er aus - das schnelle Blaettern misst er also
    nicht, das bleibt wie es ist.

    Der Bench schaltet die Deko sonst ab (er misst im Dezember dasselbe
    wie im Juni); hier wird sie nur fuer diesen Abschnitt eingeschaltet
    und danach wieder ab. Geschrieben wird nichts."""
    import fe.weihnachten as WN
    b("")
    b("-" * 62)
    b(" W  Weihnachts-Schnee (Build 371)")
    b("-" * 62)
    fb = getattr(fe, "fb", None)
    if fb is None or not hasattr(fe, "_schnee_tick"):
        b("   -- kein Bildspeicher, nichts zu messen")
        return
    # Dieselbe Skala wie das Frontend - ohne es zu importieren (siehe
    # lauf()): die Funktion steht im Modul der Frontend-Klasse.
    skala = getattr(sys.modules.get(type(fe).__module__), "_skala", None)
    s_ = skala(fb.width, fb.height) if skala else (
        1 if fb.height < 400 else 3)
    budget = WN.SCHNEE_TAKT * 1000.0
    alt = (WN.ERZWUNGEN, getattr(fe, "_weihnacht_an", False),
           getattr(fe, "_schnee", None), fe._last_input_time, fe.page,
           fe.attract_mode)
    try:
        WN.ERZWUNGEN = True
        fe._weihnacht_an = True
        fe.attract_mode = False
        fe.page = 0
        fe._schnee = None
        fe._force_full_redraw = True
        fe.draw()
        sn = WN.Schnee(fb.width, fb.height, s_, seed=1)
        sn.zeichnen(fb)
        fb.flip_rechtecke([g[:4] for g in sn.gezeichnet], skip_vsync=True)

        # Build 374: in seinen Teilen gemessen - Bench 32 meldete 34 ms
        # je Bild, ohne zu sagen, wo.
        teile = {"schritt": [], "wischen": [], "zeichnen": [], "flip": []}

        def ein_bild():
            t0 = time.perf_counter()
            sn.schritt(WN.SCHNEE_TAKT)
            t1 = time.perf_counter()
            alt_ = sn.wischen(fb)
            t2 = time.perf_counter()
            neu_ = sn.zeichnen(fb)
            t3 = time.perf_counter()
            fb.flip_rechtecke(alt_ + neu_, skip_vsync=True)
            t4 = time.perf_counter()
            for k, a, e in (("schritt", t0, t1), ("wischen", t1, t2),
                            ("zeichnen", t2, t3), ("flip", t3, t4)):
                teile[k].append((e - a) * 1000.0)
        zeiten = []
        for _ in range(60):
            t0 = time.perf_counter()
            ein_bild()
            zeiten.append((time.perf_counter() - t0) * 1000.0)
        weg = sn.wischen(fb)
        fb.flip_rechtecke(weg, skip_vsync=True)
        med = _median(zeiten)
        b("   %d Flocken, %dx%d, Takt %.1f ms (%d Bilder/s)"
          % (len(sn.flocken), fb.width, fb.height, budget,
             int(round(1.0 / WN.SCHNEE_TAKT))))
        b("   ein Schneebild (60x)                     Median %5.2f ms,"
          " laengstes %5.2f ms" % (med, max(zeiten)))
        b("   Anteil am Takt                            %5.0f %%"
          % (med / budget * 100.0))
        b("     Weg: %s" % ("libdragend (Build 374)" if getattr(
            sn, "_schnell", None) else "Python"))
        for k in ("schritt", "wischen", "zeichnen", "flip"):
            b("     %-10s                             Median %5.2f ms"
              % (k, _median(teile[k])))

        # Ein Tastendruck: dieselbe Seite neu zeichnen, ohne und mit
        # liegendem Schnee - genau der Weg aus next_action() und draw().
        def druck(mit_schnee):
            if mit_schnee:
                fe._last_input_time = time.monotonic() - 5.0
                fe._schnee_tick(False, False)
            t0 = time.perf_counter()
            fe._schnee_im_draw = False
            fe._schnee_weg(sanft=True)
            fe.draw()
            dt = (time.perf_counter() - t0) * 1000.0
            fe._schnee_weg()
            return dt
        ohne = [druck(False) for _ in range(WDH_BILLIG)]
        mit = [druck(True) for _ in range(WDH_BILLIG)]
        m_o, m_m = _median(ohne), _median(mit)
        b("   Tastendruck, Seite neu - ohne Schnee     Median %5.2f ms"
          % m_o)
        b("   Tastendruck, Seite neu - Schnee liegt    Median %5.2f ms"
          "   (+%.2f)" % (m_m, m_m - m_o))
    finally:
        try:
            fe._schnee_weg()
        except Exception:                                # noqa: BLE001
            pass
        (WN.ERZWUNGEN, fe._weihnacht_an, fe._schnee, fe._last_input_time,
         fe.page, fe.attract_mode) = alt
        fe._force_full_redraw = True
        try:
            fe.draw()
        except Exception:                                # noqa: BLE001
            pass
    b("")
    b("   ZU LESEN ALS: 'Anteil am Takt' ist, wie viel der 33 ms ein")
    b("   Schneebild selbst braucht - der Rest bleibt fuer Tasten und")
    b("   alles andere im Leerlauf. Die Zeile 'Schnee liegt' ist das, was")
    b("   ein EINZELNER Tastendruck im Dezember mehr kostet (wegraeumen")
    b("   im Puffer, wieder einsetzen vor dem Flip). Bei gehaltener Taste")
    b("   faellt kein Schnee - das Blaettern misst Abschnitt K wie immer.")
    b("   SEIT BUILD 374 laeuft ein Schneebild ueber libdragend (retten,")
    b("   fuellen, zurueckschreiben je in einem Zug), und das Frontend")
    b("   nimmt Flocken weg, wenn ein Bild mehr als 30 % des Takts kostet.")


def lauf(fe, fm, A, S, startdauer=None, log=None, mister_last=None):
    """Den kompletten Bench fahren und den Bericht als Text
    zurueckgeben. Bekommt alles, was er braucht, uebergeben - dieses
    Modul importiert das Frontend nicht, sonst haette man zwei
    Ladewege fuer dieselbe Datei."""
    b = Bericht(log)
    # Build 343: Speicher direkt nach dem Aufbau, fuer Abschnitt R.
    speicher_start = MESS.speicher()
    spiele = _kopf(b, fe, A, fm, mister_last)
    _abschnitt_a(b, fe, spiele, startdauer)
    try:
        hd = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd):
            # Build 359: B ohne das Vorlesen der Kachelansichten - sonst
            # holt der Faden waehrend des Durchgangs "Karte" die Cover
            # schon in den Speicher, und aus dem Zustand "liegt auf der
            # Karte, nicht im RAM" wuerde ein Gemisch. Was das Vorlesen
            # bringt, misst Abschnitt V.
            _ohne_vorlesen(fe, _abschnitt_b, b, fe, S, spiele, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT B ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_c(b, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT C ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_d(b, fe, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT D ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_e(b, fe)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT E ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_f(b, fe)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT F ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_g(b, fe, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT G ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_h(b, fe)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT H ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_i(b, fe, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT I ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd2 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd2):
            with _Einzeln(getattr(fe, "fb", None)):
                _abschnitt_j(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT J ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd3 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd3):
            with _Einzeln(getattr(fe, "fb", None)):
                _abschnitt_k(b, fe, S, A)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT K ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hdx = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hdx):
            _abschnitt_x(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT X ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd4 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd4):
            _abschnitt_l(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT L ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd5 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd5):
            _abschnitt_m(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT M ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd6 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd6):
            _abschnitt_n(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT N ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd7 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd7):
            _abschnitt_o(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT O ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_p(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT P ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd8 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd8):
            _abschnitt_q(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT Q ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hdu = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hdu):
            _abschnitt_u(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT U ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hdv = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hdv):
            _abschnitt_v(b, fe, S, A, fm)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT V ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        hd9 = getattr(fe, "fb", None) is not None and fe.fb.height >= 720
        with _Messbedingungen(A, fm, fe, hd9):
            _abschnitt_r(b, fe, S)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT R ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    try:
        _abschnitt_s(b)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT S ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    # Build 371: der Weihnachts-Schnee (schaltet die Deko nur fuer sich
    # ein und danach wieder ab).
    try:
        _abschnitt_w(b, fe)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT W ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    # T zuletzt: "belegt jetzt" soll alles enthalten, was der Bench
    # gefuellt hat.
    try:
        _abschnitt_t(b, fe, speicher_start)
    except Exception as e:                               # noqa: BLE001
        b("   ABSCHNITT T ABGEBROCHEN: %s: %s" % (type(e).__name__, e))
    b("")
    b("=" * 62)
    b("Ende. Nichts auf der Karte wurde veraendert.")
    b("=" * 62)
    return b.text()
