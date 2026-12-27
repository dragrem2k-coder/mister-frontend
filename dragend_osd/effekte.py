# -*- coding: utf-8 -*-
"""Zeitmaschine und Zufalls-Zock, fluessig. Teil des Testprojekts, seit
Test 23.

ZEITMASCHINE. Den Wirbel in 1920x1080 zu rechnen dauert am MiSTer rund eine
Zehntelsekunde je Bild, das sind neun Bilder in der Sekunde. Hier wird er in
960x540 gerechnet, und das FPGA vergroessert ihn. Das Umstellen liegt hinter
dem weissen Blitz, mit dem der Effekt ohnehin beginnt und endet. Linux und
Dragend merken davon nichts: der Befehl fb_cmd2 stellt nur das FPGA um. Geht
etwas schief, setzt das Hauptprogramm das volle Format von selbst wieder,
sobald es Dragends Bild das naechste Mal zeigt.

ZUFALLS-ZOCK. Bisher wechselten waehrend der Ziehung drei Textzeilen. Jetzt
laufen drei Walzen, die nacheinander stehen bleiben, und zwar auf den Spielen,
die wirklich gezogen wurden. Dauer, Sound und Tasten wie bisher.

Dieselbe Walze laeuft auf der Roehre, dort zeichnet sie der Zwilling.

Abschalten: die leere Datei dragend_osd/effekte_aus. Dann zeichnet Dragend
wieder selbst. Das tut es auch, wenn hier etwas nicht passt.

An Dragends Dateien wird nichts geaendert.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import math
import operator
import os
import random
import sys
import threading
import time
import types

AUS = "/media/fat/dragend_osd/effekte_aus"
BEFEHL = "/dev/MiSTer_cmd"
KLEINER = 2                 # in jeder Richtung
UMSTELLEN = 0.04            # so lange bleibt es dafuer weiss

TITEL = 14                  # so viele verschiedene laufen durch
TEMPO = 16.0                # Titel je Sekunde am Anfang
STOPP = (0.56, 0.78, 1.0)   # wann die Walzen stehen, von oben nach unten
STEHT = 0.35                # so lange stehen am Ende alle drei
RASTEN = 0.14               # die Walze federt beim Einrasten kurz nach
WOELBUNG = 0.94             # 0 flach, 1 ein ganzer halber Zylinder
STUFEN = 5                  # Helligkeiten von der Mitte zum Rand
ZIEL = 3                    # darueber sind noch Titel zu sehen
BILDER = 1200               # Notbremse, falls die Uhr steht


def an():
    return not os.path.exists(AUS)


# ---------------------------------------------------------------------------
# Zeitmaschine
# ---------------------------------------------------------------------------
class Halb(object):
    """Dragends Frontend, nur mit einem kleineren Bildschirm. Das echte bleibt
    unberuehrt: im Hintergrund fragen andere Faeden nach seiner Groesse."""

    def __init__(self, fe, fb):
        self.__dict__.update(_fe=fe, fb=fb)

    def __getattr__(self, name):
        if name.startswith("_zm_") and name != "_zm_uhr":
            f = getattr(type(self._fe), name)
            if isinstance(f, types.FunctionType):
                return types.MethodType(f, self)
        return getattr(self._fe, name)


def kleiner_schirm(fb):
    """960x540 im Arbeitsspeicher. Ausgegeben wird an den Anfang desselben
    Bildspeichers."""
    from zweitbild import schirm_bauen
    klein = schirm_bauen(type(fb), fb, fb.width // KLEINER,
                         fb.height // KLEINER)
    n, ziel = klein.size, fb.mm

    def flip(skip_vsync=False):
        if not skip_vsync:
            fb._wait_vsync()
        ziel[:n] = klein.buf
    klein.flip = flip           # nicht der eingehaengte: das zaehlt nicht
    klein.maske = None
    return klein


def passt(fb):
    """Nur das volle HDMI-Bild, und nur wenn Dragend es ganz gewoehnlich
    ausgibt (keine Lochmaske, nicht hochkant)."""
    return (fb.width, fb.height, fb.stride) == (1920, 1080, 7680) \
        and getattr(fb, "maske", None) is None \
        and getattr(fb, "haeppchen", 1) <= 1 \
        and len(fb.mm) >= fb.stride * fb.height


def format_setzen(teiler, pfad=None):
    fd = os.open(pfad or BEFEHL, os.O_WRONLY | getattr(
        os, "O_NONBLOCK", 0))
    try:
        os.write(fd, b"fb_cmd2 8888 1 %d" % teiler)
    finally:
        os.close(fd)


def zeitreise(self, von, nach, echt, sehen, sagen):
    """-> dasselbe wie Dragends _zm_effekt()"""
    g = echt.__globals__
    fb = self.fb
    if not an() or not passt(fb) or not g["RE"].an() \
            or not g["_c_wirbel_da"]():
        return echt(self, von, nach)
    if sehen("stand") != "bild":        # das Hauptprogramm zeigt anderes
        return echt(self, von, nach)
    klein = kleiner_schirm(fb)
    weiss = (255, 255, 255)
    fb.rect(0, 0, fb.width, fb.height, weiss)
    fb.flip()
    try:
        format_setzen(KLEINER)
    except OSError as e:
        sagen("Zeitmaschine wie bisher: %s" % e)
        return echt(self, von, nach)
    ganz = False
    try:
        time.sleep(UMSTELLEN)
        ganz = echt(Halb(self, klein), von, nach)
    finally:
        # Vor dem Zurueckstellen muss der ganze Bildspeicher einfarbig sein.
        # Wer den Effekt ueberspringt, soll nicht geblendet werden.
        farbe = weiss if ganz else g.get("C_BG", (0, 0, 0))
        try:
            fb.rect(0, 0, fb.width, fb.height, farbe)
            fb.flip()
        finally:
            format_setzen(1)
            sehen("stand")
            time.sleep(UMSTELLEN)
        fb.mark_full_redraw()
        self._force_full_redraw = True
    return ganz


# ---------------------------------------------------------------------------
# Zufalls-Zock
# ---------------------------------------------------------------------------
def misch(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


class Walzen(object):
    """Drei Walzen mit Text.

    Jede Bildzeile liegt fertig bereit, und welche wohin gehoert, sucht
    griff() in einem Zug heraus. Gemalt werden nur die, die noch nicht so
    dastehen. Rechts vom laengsten Titel aendert sich nie etwas, das wird nur
    einmal gemalt. Alles davon braucht es, damit der MiSTer 60 Bilder in der
    Sekunde schafft."""

    def __init__(self, fb, x, breite, oben, abstand, skala, zahl, farben):
        text, blass, grund, rand = farben
        self.fb, self.x, self.skala, self.zahl = fb, x, skala, zahl
        self.b = breite
        self.zh = 8 * skala
        self.luft = max(2, self.zh // 2)
        self.schritt = self.zh + self.luft          # von Titel zu Titel
        self.h = max(self.zh, min(abstand - max(2, self.luft // 2),
                                  self.schritt * 5 // 2))
        self.oben = [oben + i * abstand + self.zh // 2 - self.h // 2
                     for i in range(zahl)]
        # Die ersten Stufen fuer die gezogenen Spiele, die anderen fuer das,
        # was nur durchlaeuft
        self.farben = [(misch(f, grund, 0.85 * i / (STUFEN - 1.0)),
                        misch(grund, rand, i / (STUFEN - 1.0)))
                       for f in (text, blass) for i in range(STUFEN)]
        # Welche Zeile der Walze steht in welcher Bildzeile, und wie hell?
        r = self.h / (2.0 * WOELBUNG)
        self.zeilen = []
        for j in range(self.h):
            u = ((j + 0.5) / self.h * 2 - 1) * WOELBUNG
            dunkel = 1.0 - math.sqrt(1.0 - u * u)
            self.zeilen.append((
                int(math.floor(r * math.asin(u))),
                min(STUFEN - 1, int(dunkel * STUFEN * 1.3))))
        # Fuer das Umfaerben: Schrift und Grund mit eigenen Nummern je Kanal
        self.tafeln = []
        for t, g in self.farben:
            tafel = bytearray(256)
            tafel[1:7] = bytes((t[2], t[1], t[0], g[2], g[1], g[0]))
            self.tafeln.append(bytes(tafel))
        self.lager = {}                 # Titel -> acht Zeilen, ungefaerbt
        self.fertig = [{} for _ in range(zahl)]
        self.griffe = {}                # Lage zwischen zwei Titeln -> Griff
        self.breiten = [breite] * zahl
        self.steht = [(None,) * self.h] * zahl

    def grundieren(self, i, folge):
        """Einmal die ganze Breite. Danach nur noch, was Schrift traegt."""
        ab = self.oben[i] * self.fb.stride + self.x * 4
        for _d, stufe in self.zeilen:
            self.fb.buf[ab:ab + self.b * 4] = \
                self.fb.px(self.farben[stufe][1]) * self.b
            ab += self.fb.stride
        self.breiten[i] = min(self.b, max(map(len, folge)) * self.zh)

    def titel(self, i, text, ziel):
        """Ein Titel als Liste: je Helligkeit die acht Zeilen und die
        Luecke."""
        raus = self.fertig[i].get((text, ziel))
        if raus is None:
            roh = self.lager.get(text)
            if roh is None:
                streifen = self.fb._text_strip(
                    text[:self.b // self.zh], self.skala, (3, 2, 1),
                    (6, 5, 4), False)
                roh = self.lager[text] = [
                    bytes(z) for z in streifen[::self.skala]]
            raus = []
            for stufe in range(STUFEN):
                farbe = stufe if ziel else stufe + STUFEN
                leer = self.fb.px(self.farben[farbe][1]) * self.breiten[i]
                raus += [z.translate(self.tafeln[farbe]) + leer[len(z):]
                         for z in roh]
                raus.append(leer)
            self.fertig[i][text, ziel] = raus
        return raus

    def griff(self, lage):
        """Fuer jede Bildzeile ihr Platz in der Liste aus fuenf Titeln, wenn
        die Mitte lage Zeilen in den dritten hineinreicht."""
        g = self.griffe.get(lage)
        if g is None:
            plaetze = []
            for d, stufe in self.zeilen:
                k, z = divmod(2 * self.schritt + lage + d,
                              self.schritt)
                z -= self.luft // 2
                zeile = z // self.skala if 0 <= z < self.zh else 8
                plaetze.append((k * STUFEN + stufe) * 9 + zeile)
            g = self.griffe[lage] = operator.itemgetter(*plaetze)
        return g

    def zeichnen(self, i, folge, wo):
        """Walze i, in der Mitte der Titel Nummer wo (auch dazwischen).
        Nummer ZIEL ist das gezogene Spiel."""
        fb = self.fb
        k, lage = divmod(int(math.floor(wo * self.schritt))
                         + self.schritt // 2, self.schritt)
        titel = []
        for n in range(k - 2, k + 3):
            titel += self.titel(i, folge[n], n == ZIEL)
        neu = self.griff(lage)(titel)
        ziel, zl = memoryview(fb.buf), fb.stride
        von = self.oben[i] * zl + self.x * 4
        n = self.breiten[i] * 4
        for zeile, alt in zip(neu, self.steht[i]):
            if zeile is not alt:
                ziel[von:von + n] = zeile
            von += zl
        self.steht[i] = neu

    def kasten(self, i):
        return self.x, self.oben[i], self.breiten[i], self.h


def ort(t, stopp, weg):
    """Wie viele Titel fehlen der Walze zur Zeit t noch bis zum Ziel?"""
    if t < stopp:
        return weg * (1.0 - t / stopp) ** 2.4
    t = (t - stopp) / RASTEN
    return -0.16 * math.sin(math.pi * t) if t < 1.0 else 0.0


def endzeile(titel, zusatz, platz):
    """Genau so steht das Spiel gleich danach in Dragends Auswahl."""
    zeile = "%s   %s" % (titel, zusatz)
    if len(zeile) > platz:
        bleibt = platz - len(zusatz) - 5
        if bleibt < 4:
            return zeile[:platz - 1] + "~"
        zeile = "%s~   %s" % (titel[:bleibt], zusatz)
    return zeile


def ziehung(self, fb, ox, oy, text_w, s, games_top, row_h, rows_scale,
            maxchars, playable, picks, cover_cache, cell_w, covers_h, g,
            uhr=time.monotonic):
    """-> False: hier geht es nicht, bitte wie bisher"""
    dauer = g["load_ziehung_spannung"]() / 1000.0
    if dauer <= 0 or not picks or not an():
        return False
    sauber = [" ".join(p[1].split()) for p in picks]
    vorrat = [" ".join(p[1].split()) for p in
              random.sample(playable, min(TITEL, len(playable)))] or sauber
    zeilen = []
    for p, titel in zip(picks, sauber):
        zusatz = g["system_display_name"](p[0])
        if p[2]:
            zusatz += " - %s" % p[2]
        if p[3]:
            zusatz += "  RA-ID: %s" % p[3]
        zeilen.append("  " + endzeile(titel, zusatz, maxchars))
    lauf = ["  " + (v if len(v) <= maxchars else v[:maxchars - 1] + "~")
            for v in vorrat]
    grund = g["C_BG"]
    w = Walzen(fb, ox, min(text_w, (maxchars + 2) * 8 * rows_scale),
               games_top, row_h, rows_scale, len(picks),
               (g["C_TITLE"], misch(g["C_TEXT"], g["C_DIM"], 0.6),
                g["C_PANEL"], misch(grund, (0, 0, 0), 0.35)))
    if min(w.oben) < 0 or w.oben[-1] + w.h > fb.height \
            or ox + w.b > fb.width:
        return False
    # Die Titel laufen von oben nach unten durch, bis Nummer ZIEL da ist
    drehen = max(0.2, dauer - STEHT)
    stopps, wege, folgen = [], [], []
    for i in range(len(picks)):
        stopp = drehen * STOPP[min(i + 3 - len(picks), 2)]
        weg = max(3, int(TEMPO * stopp / 2.4))
        folge = [random.choice(lauf) for _ in range(weg + ZIEL + 3)]
        for k in range(1, len(folge)):          # nie zweimal hintereinander
            if folge[k] == folge[k - 1] and len(lauf) > 1:
                folge[k] = lauf[(lauf.index(folge[k]) + 1) % len(lauf)]
        folge[ZIEL] = zeilen[i]
        stopps.append(stopp)
        wege.append(weg)
        folgen.append(folge)

    fb.clear(grund)
    self._draw_zufallszock_title(fb, ox, oy, text_w, s)
    self._hinweis_unten(g["t"]("zufallszock_drawing"),
                        s - 1 if s > 1 else 1)
    if getattr(fb, "_auftraege", None) is not None:
        fb.auftraege_raus()             # sonst kaeme das erst nach der Walze
    for i, folge in enumerate(folgen):
        w.grundieren(i, folge)
        w.zeichnen(i, folge, ZIEL + wege[i])

    griff = g["SoundGriff"]()
    try:
        self._play_ducked_sfx("zufall_ziehung", griff=griff)
    except Exception:                                    # noqa: BLE001
        g["LOG"]("Zufalls-Zock: Ziehungssound konnte nicht starten")
        griff.stoppen()
    # Die Cover kommen daneben von der Karte, die Walzen laufen weiter
    laden = threading.Thread(target=still, daemon=True, args=(
        self._zufallszock_cover_sichern, picks, cover_cache, cell_w,
        covers_h, s))
    bilder = 0
    try:
        fb.flip()
        laden.start()
        t0 = vor = uhr()
        steht = [False] * len(picks)
        while bilder < BILDER:
            t = uhr() - t0
            if t >= dauer:
                break
            neu = []
            for i, folge in enumerate(folgen):
                if steht[i]:
                    continue
                w.zeichnen(i, folge, ZIEL + ort(t, stopps[i], wege[i]))
                steht[i] = t >= stopps[i] + RASTEN
                neu.append(w.kasten(i))
            if neu:
                fb.flip_rechtecke(neu)
                bilder += 1
            # Den Takt gibt der Bildwechsel, auf den die Ausgabe wartet. Eine
            # Pause obendrauf verpasste jeden zweiten. Nur ohne ihn die Uhr.
            if not neu:
                pause = 0.03
            elif getattr(fb, "_vsync_supported", None):
                pause = 0
            else:
                pause = max(0, 1.0 / 60 - (uhr() - vor))
            akt = self.inp.read_action(timeout=pause)
            jetzt = uhr()
            if jetzt <= vor and bilder > 3:
                break                   # die Uhr steht
            vor = jetzt
            if akt and jetzt - t0 >= g["ZIEHUNG_TASTENSPERRE"]:
                break
        if t > 0.5:
            g["LOG"]("Zufalls-Zock: Walzen, %d Bilder in %.1f s"
                     % (bilder, min(t, stopps[-1] + RASTEN)))
    finally:
        griff.stoppen()
        if laden.ident is not None:
            laden.join(10.0)
    return True


def still(f, *a):
    try:
        f(*a)
    except BaseException:                                # noqa: BLE001
        pass                    # Dragend laedt sie danach noch einmal selbst


# ---------------------------------------------------------------------------
# Einhaengen
# ---------------------------------------------------------------------------
def anpassen(klasse, sehen, sagen=lambda t: None):
    """Die Namen und die Angaben muessen bleiben, wie sie bei Dragend sind:
    daran erkennt zweitbild.py die Bewegung und fuehrt sie auf der Roehre
    noch einmal auf."""
    if getattr(klasse, "_dosd_effekte", False):
        return
    klasse._dosd_effekte = True
    reise = klasse._zm_effekt
    zock = klasse._zufallszock_ziehung_zeigen

    def _zm_effekt(self, von, nach):
        return zeitreise(self, von, nach, reise, sehen, sagen)
    _zm_effekt.__doc__ = reise.__doc__

    def _zufallszock_ziehung_zeigen(self, fb, ox, oy, text_w, s, games_top,
                                    row_h, rows_scale, maxchars, playable,
                                    picks, cover_cache, cell_w, covers_h):
        angaben = (fb, ox, oy, text_w, s, games_top, row_h, rows_scale,
                   maxchars, playable, picks, cover_cache, cell_w, covers_h)
        try:
            if ziehung(self, *angaben, g=zock.__globals__):
                return self._zufallszock_cover_sichern(
                    picks, cover_cache, cell_w, covers_h, s)
        except Exception as e:                           # noqa: BLE001
            sagen("Walzen gehen nicht: %r" % e)
        return zock(self, *angaben)
    _zufallszock_ziehung_zeigen.__doc__ = zock.__doc__

    for neu, alt in ((_zm_effekt, reise),
                     (_zufallszock_ziehung_zeigen, zock)):
        a, b = neu.__code__, alt.__code__
        if a.co_varnames[:a.co_argcount] != b.co_varnames[:b.co_argcount]:
            sagen("Effekt %s: Dragend ruft ihn jetzt anders" % a.co_name)
        else:
            setattr(klasse, a.co_name, neu)


def start(klasse, sehen=lambda wort: None, sagen=lambda t: None):
    """In Dragends InputManager einhaengen: wird er gebaut, gibt es auch
    Dragends Klasse."""
    echt = klasse.__init__

    def __init__(inp, *a, **k):
        try:
            fe = getattr(sys.modules.get("__main__"), "Frontend", None)
            if fe is not None:
                anpassen(fe, sehen, sagen)
        except Exception as e:                           # noqa: BLE001
            sagen("Effekte gehen nicht: %r" % e)
        return echt(inp, *a, **k)
    klasse.__init__ = __init__
