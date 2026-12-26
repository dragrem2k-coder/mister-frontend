#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Raster der Spieleliste wechselt die Seite ohne Vollbild (Build 464).

DER ANLASS (gemessen am 26.12.2026 am Geraet, 1080p, Taste gehalten): ein
Schritt in der Seite 22 ms, ein Seitenwechsel 75 ms. Die Wiederholung
richtet sich nach dem teuren Schritt, das Raster kam deshalb nur auf rund
zehn Schritte je Sekunde. Die Hauptseite kann es seit Build 328.

GEPRUEFT WIRD:
  1. Nach jedem Schritt ist das Bild Punkt fuer Punkt das eines vollen
     Aufbaus, im Puffer und auf dem Schirm, und es lief kein Vollbild.
     HDMI mit kleinen und grossen Kacheln und Roehre, mit und ohne den
     Sammler aus Build 445, dazu fehlende Cover und eine letzte Seite mit
     leeren Plaetzen. Mit GEGENPROBE.
  2. Hinaus geht ein Rechteck fuer alle Kacheln, nicht das ganze Bild.
  3. Der volle Weg bleibt, wenn sich mehr geaendert hat als die Seite:
     Liste, Filter, Sprache, Farben, Hintergrund, Kachelgroesse, Suche,
     Hinweisbox, fremdes Vollbild, erzwungener Aufbau, Schalter.
  4. Wartet eine Taste, wird nichts mehr geladen; danach steht das ganze
     Bild da.
  5. Das Vorauslesen fragt je Seite und Richtung nur einmal alles ab.
  6. Der Blick nach MiSTer-Skripten kommt nicht zwischen zwei Schritte
     einer gehaltenen Taste, und Kernel-Faeden liest er nur einmal.
  7. Die kuerzeren Pfadrechnungen liefern dasselbe wie os.path.

Ausfuehren:
    python3 tools/test_rasterseite_464.py
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _rasterseite import (                               # noqa: E402
    A, BASIS, FB, H, S, SKW, TITEL, TMP, TR, aufraeumen, check, ende, fm,
    GROSS, liste,
    frontend, gang, masse, sammler, schritt, speicher_leeren, voll, wege)

print(__doc__.strip().split("\n")[0])
print()

try:
    print("Test 1: jeder Schritt wie ein voller Aufbau, ohne Vollbild")
    for b, h, gross, wie in ((1920, 1080, False, "HDMI klein"),
                             (1920, 1080, True, "HDMI gross"),
                             (320, 240, False, "Roehre")):
        for an in (True, False):
            sammler(an)
            f = frontend(b, h, gross)
            was = "%s, Sammler %s: " % (wie, "an" if an else "aus")
            abw, seiten, vb = gang(f, wege(f))
            check(was + "Punkt fuer Punkt gleich", not abw,
                  "abweichend bei %s" % abw[:6] if abw else "")
            check(was + "Seiten gewechselt, kein Vollbild",
                  seiten >= 4 and vb == 0, "%d Seiten, %d Vollbilder"
                  % (seiten, vb))
            check(was + "die letzte Seite hat leere Plaetze",
                  len(TITEL) % f.items_visible != 0)

    sammler(True)
    f = frontend()
    vb = sum([schritt(f, i) for i in wege(f)[:-1]])
    ist = bytes(f.fb.buf), bytes(f.fb.mm)
    check("alle Wege am Stueck, erst am Ende verglichen",
          vb == 0 and voll(f) == ist)

    f = frontend()
    echt = f._restore_row_bg
    f._restore_row_bg = lambda x, y, w, h: echt(
        x, y, w, h) if h < 500 else f._flip_spuren.append((x, y, w, h))
    abw, _s, _v = gang(f, wege(f))
    del f._restore_row_bg
    check("GEGENPROBE: ein ungeraeumter Block faellt auf", bool(abw))

    print("Test 2: ein Rechteck fuer alle Kacheln")
    for gross in (False, True):
        f = frontend(gross=gross)
        pro = f.items_visible
        gesehen, echt = [], f.fb.flip_rechtecke
        f.fb.flip_rechtecke = lambda r, **k: gesehen.append(
            list(r)) or echt(r, **k)
        schritt(f, pro)
        del f.fb.flip_rechtecke
        geo = f.raster_geometrie(masse(f))
        felder = [f._kachel_feld(geo, p) for p in range(pro)]
        r = gesehen[0] if gesehen else [(0, 0, 0, 0)]
        x, y, w, h = r[0]
        check("genau ein Flip, ein Block", len(gesehen) == 1
              and sum(1 for q in r if q[3] > 100) == 1, r)
        check("der Block sind genau die Felder der Kacheln",
              (x, y) == felder[0][:2] and x + w == max(
                  q[0] + q[2] for q in felder) and y + h == max(
                  q[1] + q[3] for q in felder)
              and w * h == sum(q[2] * q[3] for q in felder))
        n = sum(q[2] * q[3] for q in r)
        check("hoechstens zwei Drittel des Schirms",
              n * 3 <= 1920 * 1080 * 2, "%d %%" % (n * 100 // 2073600))

    print("Test 3: hat sich mehr geaendert, bleibt es beim vollen Aufbau")
    alt_lang = TR.CURRENT_LANG
    alt_titel, alt_bg = fm.C_TITLE, fm.C_BG

    def neue_liste(f):
        node = f.cats[f.cat_i][1]
        node["items"] = liste()[::-1]
        node.pop("_display_items_cache", None)

    def anderer_filter(f):
        f._filter_text = "nur Test"

    echt_beschr = fm.FILTER.beschriftung
    fm.FILTER.beschriftung = lambda fi, t: getattr(
        AKT[0], "_filter_text", "") or echt_beschr(fi, t)
    AKT = [None]

    def hinweis(f):
        f._prominent_message = "Hallo"
        f._prominent_message_until = time.monotonic() + 60

    def farbe(name, wert):
        def tu(_f):
            setattr(fm, name, wert)
        return tu

    def hintergrund(f):
        f.fb.hintergrund_setzen(bytearray(b"\x10\x20\x30\xff" * (
            1920 * 1080)), "bild")

    def kategorie(f):
        n_, node, k = f.cats[f.cat_i]
        f.cats[f.cat_i] = ("Anders", node, k)

    def gross(_f):
        GROSS[0] = True

    def schalter(_f):
        open(S.RECHTECK_FLIP_AUS_FLAG, "w").close()
        H._zwischenspeicher_leeren()

    def suche(f):
        f._search_mode = True

    for was, tu in (
            ("nichts geaendert", None),
            ("andere Liste, gleich lang", neue_liste),
            ("anderer Filtertext", anderer_filter),
            ("andere Sprache", lambda f: TR.set_language(
                "en" if alt_lang != "en" else "de")),
            ("andere Titelfarbe", farbe("C_TITLE", (250, 200, 10))),
            ("andere Grundfarbe", farbe("C_BG", (60, 10, 10))),
            ("Hintergrundbild", hintergrund),
            ("Kategorie heisst anders", kategorie),
            ("grosse Kacheln", gross),
            ("Suche offen", suche),
            ("Hinweisbox", hinweis),
            ("fremdes Vollbild", lambda f: f.fb.mark_full_redraw()),
            ("erzwungen", lambda f: setattr(f, "_force_full_redraw", True)),
            ("Schalter rechteck_flip_aus", schalter)):
        f = AKT[0] = frontend()
        schritt(f, 1)
        if tu is not None:
            tu(f)
        vb = schritt(f, 45)
        ist = bytes(f.fb.buf)
        gleich = voll(f)[0] == ist
        check("%s: %s" % (was, "kein Vollbild" if tu is None
                          else "voller Aufbau"), vb == (tu is not None))
        check("%s: das Bild stimmt" % was, gleich)
        TR.set_language(alt_lang)
        fm.C_TITLE, fm.C_BG = alt_titel, alt_bg
        f.fb.hintergrund_setzen(None)
        if os.path.exists(S.RECHTECK_FLIP_AUS_FLAG):
            os.remove(S.RECHTECK_FLIP_AUS_FLAG)
        H._zwischenspeicher_leeren()
    fm.FILTER.beschriftung = echt_beschr

    # Die Bedingungen sichern sich gegenseitig ab (ein Wechsel der Kategorie
    # aendert Schluessel und Liste). Deshalb hier jede fuer sich.
    f = frontend()
    items, n = f._display_items(), len(TITEL)
    key = f._raster_fast_key
    neu = key[:5] + (key[5] + f.items_visible,) + key[6:]
    check("nur die Seite anders: ja",
          f._raster_seite_gewechselt(neu, items, n) is True)
    ja = [i for i in range(len(key)) if i != 5
          and f._raster_seite_gewechselt(
              neu[:i] + ("anders",) + neu[i + 1:], items, n)]
    check("jeder andere Teil des Schluessels: nein", not ja, ja)
    f._search_mode = True
    check("Suche offen: nein",
          f._raster_seite_gewechselt(neu, items, n) is False)
    f._search_mode = False
    f._overlay_active = lambda: True
    check("etwas liegt darueber: nein",
          f._raster_seite_gewechselt(neu, items, n) is False)
    del f._overlay_active
    n_, node, k_ = f.cats[f.cat_i]
    f.cats[f.cat_i] = ("Anders", node, k_)
    check("anderer Name in der Kopfzeile: nein",
          f._raster_seite_gewechselt(neu, items, n) is False)
    f.cats[f.cat_i] = (n_, node, k_)
    TR.set_language("en" if alt_lang != "en" else "de")
    fm.FILTER.beschriftung = lambda fi, t: ""
    f._raster_kopf_stand.werte = f._raster_kopf_jetzt(items, n).werte
    TR.set_language(alt_lang)
    check("anderes Wort fuer die Eintraege: nein",
          f._raster_seite_gewechselt(neu, items, n) is False)
    fm.FILTER.beschriftung = echt_beschr
    f._raster_kopf_stand = f._raster_kopf_jetzt(items, n)
    check("GEGENPROBE: alles wieder wie vorher: ja",
          f._raster_seite_gewechselt(neu, items, n) is True)
    f._raster_fast_key = None
    check("noch kein Bild gezeichnet: nein",
          f._raster_seite_gewechselt(neu, items, n) is False)

    print("Test 4: eine wartende Taste bricht das Laden ab")
    f = frontend()
    pro = f.items_visible
    speicher_leeren()
    fragen = []
    A.ART.abbruch_setzen(lambda: fragen.append(1) or True)
    schritt(f, pro)
    halb = bytes(f.fb.buf)
    im_ram = len(A.ART.scaled)
    check("es wurde gefragt und kein Cover geladen",
          bool(fragen) and im_ram <= 1, "%d im Speicher" % im_ram)
    check("das Nachzeichnen ist vorgemerkt", A.ART._deferred_something)
    A.ART.abbruch_setzen(None)
    f._nachzeichnen_vorbereiten()
    f.draw()
    fertig = bytes(f.fb.buf)
    check("danach steht das ganze Bild da", fertig != halb
          and voll(f)[0] == fertig)

    print("Test 5: Vorauslesen fragt je Seite nur einmal")
    f = frontend()

    class Lader(object):
        in_arbeit, letzte_dauer, PAUSE_EILIG, MAX_OFFEN = None, 0.0, 0.0, 99
        listen = []

        def start(self):
            pass

        def abbrechen(self):
            pass

        def abholen(self, *_a, **_k):
            return []

        def uebergeben(self, auftraege, eilig=False):
            self.listen.append(list(auftraege))
    f.lader = Lader()
    L = masse(f)
    items = f._display_items()
    f._last_scroll_dir = 1
    f.items_visible = pro

    def vor(i):
        # Die Uhr des Pruefstands steht still (siehe _harness.NOW), und ein
        # Abstand von 0 leert den Merker.
        H.NOW[0] += 0.05
        f.item_i = i
        gefragt, echt = [], A.ART.im_ram
        A.ART.im_ram = lambda *a: gefragt.append(a) or echt(*a)
        try:
            auf = f._vorauslesen_kacheln("raster", items, "SNES", L)
        finally:
            del A.ART.im_ram
        return len(gefragt), len(auf)

    speicher_leeren()
    f._vk_merk = None
    a1, a2 = vor(1), vor(2)
    check("solange etwas fehlt, wird jedes Mal gefragt und bestellt",
          a1[0] > 5 and a2[0] > 5 and a1[1] > 5 and a2[1] > 5, (a1, a2))
    for pfad, bb, hh in Lader.listen[0]:
        A.ART.get_scaled(pfad, bb, hh)
    ohne = [i for i in range(pro, 2 * pro) if i % 6 == 4]
    check("Spiele ohne Cover werden nicht bestellt", ohne
          and len(Lader.listen[0]) == pro - len(ohne)
          and all(os.path.exists(p_[0]) for p_ in Lader.listen[0]))
    b1, b2, b3 = vor(3), vor(4), vor(5)
    check("liegt alles bereit: einmal nachsehen, dann nicht mehr",
          b1[0] > 5 and b2 == (0, 0) and b3 == (0, 0), (b1, b2, b3))
    c1 = vor(pro)
    check("die naechste Seite fragt wieder", c1[0] > 2, c1)
    for pfad, bb, hh in Lader.listen[-1]:
        A.ART.get_scaled(pfad, bb, hh)
    e1, e2 = vor(pro + 3), vor(pro + 3)
    f._vk_zeit = time.monotonic() - 5
    e3 = vor(pro + 3)
    check("nach einer Pause ist der Merker neu",
          e1[0] > 2 and e2[0] == 0 and e3[0] > 2, (e1, e2, e3))
    d1 = vor(pro + 3)
    f._last_scroll_dir = -1
    d2 = vor(pro + 3)
    check("der Richtungswechsel fragt nach der anderen Nachbarseite",
          d1 == (0, 0) and d2[0] > 5 and d2[1] > 5, (d1, d2))

    print("Test 6: der Blick nach MiSTer-Skripten")

    class Wache(object):
        def __init__(self):
            self.blicke, self._zuletzt = 0, None

        def pruefen(self, sofort=False):
            self.blicke += 1
            self._zuletzt = time.monotonic()
            return True
    w = f._skriptwache = Wache()
    halten = [True]
    f._scroll_serie_aktiv = lambda: halten[0]
    check("der erste Blick findet auch beim Halten statt",
          f._skript_faellig() is True and w.blicke == 1)
    check("danach keiner mehr, solange gehalten wird",
          f._skript_faellig() is False and w.blicke == 1)
    w._zuletzt -= f.SKRIPT_AUFSCHUB + 0.1
    check("aber hoechstens fuenf Sekunden lang",
          f._skript_faellig() is True and w.blicke == 2)
    halten[0] = False
    check("ohne gehaltene Taste wie bisher",
          f._skript_faellig() is True and w.blicke == 3)
    f._skriptwache = None
    check("ohne Wache: kein Skript", f._skript_faellig() is False)
    del f._scroll_serie_aktiv

    proc = os.path.join(TMP, "proc")

    def prozess(pid, comm, ppid, *argv):
        d = os.path.join(proc, str(pid))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "stat"), "w") as aus:
            aus.write("%d (%s) S %d 1 1 0 -1\n" % (pid, comm, ppid))
        with open(os.path.join(d, "cmdline"), "wb") as aus:
            aus.write(b"".join(a_.encode() + b"\0" for a_ in argv))

    prozess(1, "init", 0, "/sbin/init")
    prozess(2, "kthreadd", 0)
    for nr in range(3, 43):
        prozess(nr, "kworker/%d" % nr, 2)
    prozess(60, "helfer", 2, "/sbin/helfer")
    prozess(100, "MiSTer", 1, "/media/fat/MiSTer")
    prozess(400, "python3", 100, "python3", "frontend.py")
    def weg(pid):
        shutil.rmtree(os.path.join(proc, str(pid)))

    gelesen, echt_stat, echt_pid = [], SKW._stat, SKW.os.getpid
    SKW._stat = lambda p, pid: gelesen.append(pid) or echt_stat(p, pid)
    SKW.os.getpid = lambda: 400
    try:
        wache = SKW.SkriptWache(proc)

        def blick():
            del gelesen[:]
            wache.pruefen(sofort=True)
            return sorted(gelesen, key=int)
        check("erster Blick: alle", len(blick()) == 45 and not wache.laufend)
        blick()
        check("nichts Neues: kein einziger wird gelesen", blick() == [])
        gerechnet, echt_ab = [], SKW.aus_baum
        SKW.aus_baum = lambda *a_: gerechnet.append(1) or echt_ab(*a_)
        try:
            blick()
            check("    und nichts gerechnet", gerechnet == [])
        finally:
            SKW.aus_baum = echt_ab
        check("mindestens jede Minute alles neu", 2 <= SKW.ALLES_NEU <= 60)
        prozess(70, "sleep", 1, "sleep", "2")
        check("nur der Neue", blick() == ["70"], gelesen)
        check("    und beim naechsten Blick noch einmal", blick() == ["70"])
        check("    dann nicht mehr", blick() == [])
        weg(70)
        prozess(71, "sleep", 1, "sleep", "2")
        check("einer geht, einer kommt", blick() == ["71"]
              and 70 not in wache._baum and 71 in wache._baum, gelesen)
        blick()
        weg(71)
        check("einer geht: nichts zu lesen", blick() == [])
        check("    und er ist vergessen", 71 not in wache._baum)
        prozess(72, "sh", 100, "/bin/sh", "-c", "/media/fat/Scripts/a.sh")
        blick()
        check("ein neues Skript faellt sofort auf", wache.laufend == ["a.sh"])
        check("    solange es laeuft, wird alles gelesen", len(blick()) == 46)
        weg(72)
        blick()
        check("    zu Ende", wache.laufend == [])
        # zwischen fork() und exec() sieht es aus wie sein Vater
        prozess(73, "MiSTer", 100, "/media/fat/MiSTer")
        blick()
        check("halb gestartet: noch nichts", wache.laufend == [])
        prozess(73, "sh", 100, "/bin/sh", "-c", "/media/fat/Scripts/b.sh")
        blick()
        check("    einen Blick spaeter erkannt", wache.laufend == ["b.sh"])
        weg(73)
        blick()
        prozess(74, "python3", 400, "python3", "/media/fat/Scripts/x.py")
        blick()
        check("was Dragend selbst startet, zaehlt nicht", wache.laufend == [])
        # MiSTer startet neu, das Skript haengt am neuen
        weg(100)
        prozess(101, "MiSTer_RA", 1, "/media/fat/MiSTer_RA")
        blick()
        prozess(75, "sh", 101, "/bin/sh", "-c", "/media/fat/Scripts/c.sh")
        blick()
        check("neues Hauptprogramm wird erkannt", wache.laufend == ["c.sh"])
        weg(75)
        blick()
        blick()
        # eine Nummer wechselt unbemerkt den Prozess
        prozess(20, "sh", 101, "/bin/sh", "-c", "/media/fat/Scripts/d.sh")
        n = 0
        while not wache.laufend and n < 99:
            blick()
            n += 1
        check("wiederverwendete Nummer: spaetestens nach %d Blicken"
              % SKW.ALLES_NEU, 1 <= n <= SKW.ALLES_NEU, n)
        weg(20)
        blick()
        while wache._blicke % SKW.ALLES_NEU:
            blick()
        check("nach dem Auffrischen nicht gleich noch einmal alles",
              blick() == [], gelesen)
        # beim Auffrischen gelistet, beim Lesen schon weg
        stat_da = SKW._stat
        SKW._stat = lambda p, pid: None if pid == "60" else stat_da(p, pid)
        blick()
        while wache._blicke % SKW.ALLES_NEU:
            blick()
        check("nicht mehr lesbar: vergessen", 60 not in wache._baum)
        SKW._stat = stat_da
        wache.proc = os.path.join(TMP, "gibtsnicht")
        blick()
        check("/proc nicht lesbar: nichts, kein Fehler",
              wache.laufend == [] and wache._baum == {})
        wache.proc = proc
        check("    danach geht es weiter", len(blick()) > 40)
    finally:
        SKW._stat, SKW.os.getpid = echt_stat, echt_pid

    print("Test 7: die kuerzeren Pfadrechnungen")
    ok = True
    for n in TITEL + ["gibt es nicht", "mit.punkt.art"]:
        p = A._art_path_in(BASIS, "SNES", n)
        da = os.path.exists(p)
        ok &= p == os.path.join(BASIS, "SNES", n + ".art")
        ok &= A.sicher_ohne_cover(p) == (not da)
    check("derselbe Pfad wie mit os.path, dieselbe Antwort", ok)
    fremd = os.path.join(TMP, "woanders", "SNES", "x.art")
    check("fremder Ordner, anderes Format, nichts",
          A.sicher_ohne_cover(fremd) is False
          and A.sicher_ohne_cover(os.path.join(BASIS, "SNES", "x.png"))
          is False and A.sicher_ohne_cover("x.art") is False
          and A.sicher_ohne_cover("") is True
          and A.sicher_ohne_cover(None) is True)
finally:
    aufraeumen()

ende()
