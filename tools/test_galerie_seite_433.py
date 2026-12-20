#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schneller blaettern auf der Hauptseite (Build 433).

MESSUNG BEIM NUTZER (Ruckel-Protokoll, 1080p, 29 Kategorien):
  - Galerie: Schritte in einer Leiste 29-49 ms, jeder Seitenwechsel der
    Leiste 110-130 ms (fb.clear, Kopfzeile, Weihnachtsdeko, Vollbild);
  - bei jedem vollen Aufbau stand der Hauptfaden in malen()/kopf_deko();
  - Karussell: beim ersten Umlauf jedes Kategoriefoto von der Karte.

GEPRUEFT WIRD:
  1. Galerie-Seitenwechsel ohne fb.clear: das Bild ist Bildpunkt fuer
     Bildpunkt dasselbe wie beim vollen Aufbau, es geht nicht das ganze
     Bild hinaus, und jeder geaenderte Bildpunkt liegt in einem
     gemeldeten Rechteck (sonst bliebe er auf dem Schirm alt).
  2. kopf_deko(): mit Zwischenspeicher genau dasselbe Bild wie ohne;
     beim zweiten Mal auf demselben Untergrund wird nicht gemalt; ein
     anderer Untergrund wird neu gemalt; zweimal auf denselben Puffer
     gibt dasselbe wie bisher.
  3. Logo-Lader: eigener Lader, laeuft bei Tasten weiter, wird beim
     Start und je Ansicht einmal gefuettert, sein Ergebnis wird
     eingesammelt; beim Spielstart beendet.

Ausfuehren:
    python3 tools/test_galerie_seite_433.py
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                  # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.art as A                                    # noqa: E402
import fe.weihnachten as W                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


QUELLE = open(H.FRONTEND_PY, encoding="utf-8").read()


def viele_kategorien(fe, n):
    basis = fe.cats
    fe.cats = [(("KATEGORIE %d " % i) * (1 + i % 3),
                dict(basis[i % len(basis)][1]), basis[i % len(basis)][2])
               for i in range(n)]


def ungedeckt(fb, vorher, nachher, rechtecke):
    """Wie viele geaenderte Bildpunkte liegen in keinem Rechteck?"""
    stride, breite, hoehe = fb.stride, fb.width, fb.height
    offen = 0
    for y in range(hoehe):
        a = y * stride
        alt = vorher[a:a + breite * 4]
        neu = nachher[a:a + breite * 4]
        if alt == neu:
            continue
        spalten = bytearray(breite)
        for r in rechtecke:
            x, ry, w, h = r[0], r[1], r[2], r[3]
            if ry <= y < ry + h:
                x0, x1 = max(0, x), min(breite, x + w)
                if x1 > x0:
                    spalten[x0:x1] = b"\x01" * (x1 - x0)
        for x in range(breite):
            o = 4 * x
            if alt[o:o + 3] != neu[o:o + 3] and not spalten[x]:
                offen += 1
    return offen


# ---------------------------------------------------------------------
print("Test 1: Galerie - Seitenwechsel der Leiste ohne vollen Aufbau")
# ---------------------------------------------------------------------
for deko in (False, True):
    for (bw, bh, n) in ((1280, 720, 17), (1920, 1080, 29)):
        W.ERZWUNGEN = deko
        W._KOPF.clear()
        H.set_screen(bw, bh)
        fe = H.make_frontend(page=0)
        viele_kategorien(fe, n)
        fe.ansicht_haupt_setzen("galerie")
        fe._force_full_redraw = True
        fe.draw()
        fb = fe.fb
        echt_clear, echt_flip = fb.clear, fb.flip
        echt_rechtecke = fb.flip_rechtecke
        wechsel = abweichend = gecleart = vollbild = offen = 0
        gesammelt = []

        def z_clear(*a, **k):
            global gecleart
            gecleart += 1
            return echt_clear(*a, **k)

        def z_flip(*a, **k):
            global vollbild
            vollbild += 1
            return echt_flip(*a, **k)

        def z_rechtecke(r, *a, **k):
            gesammelt.extend(list(r))
            return echt_rechtecke(r, *a, **k)

        for _schritt in range(n + 2):
            alt_scroll = fe.cat_scroll
            fe.cat_i = (fe.cat_i + 1) % len(fe.cats)
            vorher = bytes(fb.buf)
            fb.clear, fb.flip, fb.flip_rechtecke = z_clear, z_flip, z_rechtecke
            del gesammelt[:]
            voll_vor = vollbild
            fe.draw()
            fb.clear, fb.flip, fb.flip_rechtecke = (echt_clear, echt_flip,
                                                    echt_rechtecke)
            ist = bytes(fb.buf)
            if fe.cat_scroll != alt_scroll:
                wechsel += 1
                if vollbild == voll_vor:
                    offen += ungedeckt(fb, vorher, ist, gesammelt)
            fe._force_full_redraw = True
            fe.draw()
            if bytes(fb.buf) != ist:
                abweichend += 1
        was = "%dx%d %s" % (bw, bh, "Deko an" if deko else "Deko aus")
        check("%s: Seitenwechsel kamen vor" % was, wechsel >= 2, wechsel)
        check("%s: kein fb.clear beim Blaettern" % was, gecleart == 0,
              gecleart)
        check("%s: kein Vollbild beim Blaettern" % was, vollbild == 0,
              vollbild)
        check("%s: jedes Bild = voller Aufbau" % was, abweichend == 0,
              abweichend)
        check("%s: jeder geaenderte Bildpunkt ist gemeldet" % was,
              offen == 0, offen)
W.ERZWUNGEN = None

check("Schluessel ohne cat_scroll",
      "fast_key = (gesamt, fb.width, fb.height, proleiste)" in QUELLE)

# ---------------------------------------------------------------------
print("Test 2: Weihnachtsdeko aus dem Zwischenspeicher")
# ---------------------------------------------------------------------
W.ERZWUNGEN = True
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
fb = fe.fb
L = fe.kat_layout()
s, ox, oy = L["s"], L["ox"], L["oy"]
gemalt = []
echt_malen = W._kopf_malen


def zaehl_malen(*a, **k):
    gemalt.append(1)
    return echt_malen(*a, **k)


W._kopf_malen = zaehl_malen
try:
    fb.clear(fm.C_BG)
    grund = bytes(fb.buf)
    # ohne Zwischenspeicher
    W._KOPF.clear()
    W._STAND.clear()
    W.kopf_deko(fb, ox, oy, s)
    ohne = bytes(fb.buf)
    check("erstes Mal: gemalt", len(gemalt) == 1)
    # zweites Mal auf demselben Untergrund: aus dem Speicher
    fb.buf[:] = grund
    W.kopf_deko(fb, ox, oy, s)
    check("zweites Mal: nicht gemalt", len(gemalt) == 1, len(gemalt))
    check("zweites Mal: dasselbe Bild", bytes(fb.buf) == ohne)
    # auf den schon geschmueckten Puffer: wie bisher (ohne Speicher)
    W.kopf_deko(fb, ox, oy, s)
    doppelt_mit = bytes(fb.buf)
    W._KOPF.clear()
    W._STAND.clear()
    fb.buf[:] = grund
    W.kopf_deko(fb, ox, oy, s)
    W.kopf_deko(fb, ox, oy, s)
    check("zweimal auf denselben Puffer: wie ohne Zwischenspeicher",
          bytes(fb.buf) == doppelt_mit)
    # anderer Untergrund: neu gemalt, richtiges Ergebnis
    vorher_n = len(gemalt)
    fb.buf[:] = grund
    fb.rect(ox, 2, 40, 3, (200, 10, 10))
    anders = bytes(fb.buf)
    W.kopf_deko(fb, ox, oy, s)
    mit = bytes(fb.buf)
    check("anderer Untergrund: neu gemalt", len(gemalt) == vorher_n + 1)
    W._KOPF.clear()
    W._STAND.clear()
    fb.buf[:] = anders
    W.kopf_deko(fb, ox, oy, s)
    check("anderer Untergrund: dasselbe wie ohne Speicher",
          bytes(fb.buf) == mit)
    check("Speicher bleibt klein", len(W._KOPF) <= W._KOPF_MAX)
    # Der Stand von malen() kommt mit: A malen, B (ohne Kette, dieselbe
    # Muetze) malen, A aus dem
    # Speicher - und dann noch einmal auf den geschmueckten Puffer. Das
    # muss dasselbe geben wie "A zweimal" ganz ohne Speicher.
    fb.buf[:] = grund
    fb.rect(0, 0, fb.width, oy + 40 * s, (90, 60, 30))
    grund_b = bytes(fb.buf)
    W._KOPF.clear()
    W._STAND.clear()
    fb.buf[:] = grund
    W.kopf_deko(fb, ox, oy, s)
    fb.buf[:] = grund_b
    W.kopf_deko(fb, ox, oy, s, kette=False)   # andere Lage, dieselbe Muetze
    fb.buf[:] = grund
    n_vor = len(gemalt)
    W.kopf_deko(fb, ox, oy, s)
    check("A kam aus dem Speicher", len(gemalt) == n_vor)
    W.kopf_deko(fb, ox, oy, s)
    check("danach auf dem geschmueckten Puffer: wie ohne Speicher",
          bytes(fb.buf) == doppelt_mit)
    # aus: nichts
    W.ERZWUNGEN = False
    fb.buf[:] = grund
    W.kopf_deko(fb, ox, oy, s)
    check("Deko aus: nichts gemalt", bytes(fb.buf) == grund)
finally:
    W._kopf_malen = echt_malen
    W.ERZWUNGEN = None

# ---------------------------------------------------------------------
print("Test 3: der Logo-Lader")
# ---------------------------------------------------------------------
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
check("eigener Lader", getattr(fe, "logo_lader", None) is not None
      and fe.logo_lader is not fe.lader)
check("eigener Name und Obergrenze",
      fe.logo_lader.name == "logo-lader"
      and fe.logo_lader.MAX_OFFEN == fm.LOGO_LADER_MAX >= 3 * 29)
check("der allgemeine heisst weiter miniatur-lader",
      fe.lader.name == "miniatur-lader" and fe.lader.MAX_OFFEN == 64)
import fe.nachladen as NL                              # noqa: E402
_ml = NL.MiniaturLader(lambda p, w, h: None, name="logo-lader")
_ml.start()
check("der Faden traegt den Namen (Ruckel-Protokoll)",
      _ml._thread is not None and _ml._thread.name == "logo-lader")
_ml.beenden()
check("beenden zaehlt mit", _ml.beendet == 1)


class Attrappe(object):
    def __init__(self):
        self.uebergeben_liste = []
        self.gestartet = 0
        self.beendet = 0
        self.raus = []

    def start(self):
        self.gestartet += 1

    def uebergeben(self, a):
        self.uebergeben_liste.append(list(a))

    def abholen(self, hoechstens=8):
        r, self.raus = self.raus[:hoechstens], self.raus[hoechstens:]
        return r

    def beenden(self):
        self.beendet += 1

    def abbrechen(self):
        raise AssertionError("der Logo-Lader darf nicht abbrechen")


att = Attrappe()
fe.logo_lader = att
fehlt = [("/x/a.art", 10, 10), ("/x/b.art", 20, 20), ("/x/c.art", 30, 30)]
echt_alle = fe.kategorie_logo_alle
echt_fehlt = A.ART.nur_im_ram_fehlt
fe.kategorie_logo_alle = lambda ansicht=None: list(fehlt)
A.ART.nur_im_ram_fehlt = lambda p, w, h: p != "/x/b.art"
try:
    n = fe._logo_vorladen()
    check("Vorladen meldet nur an, was im Speicher fehlt",
          n == 2 and att.uebergeben_liste[-1]
          == [fehlt[0], fehlt[2]], att.uebergeben_liste)
    att.uebergeben_liste[:] = []
    fe._logo_vorgeladen_fuer = None
    check("Leerlauf: einmal je Ansicht", fe._logo_vorladen_pruefen() is True
          and fe._logo_vorladen_pruefen() is False
          and len(att.uebergeben_liste) == 1)
    fe.logo_lader.beenden()
    check("Spielstart: beendet, danach wieder vorgeladen",
          att.beendet == 1 and fe._logo_vorladen_pruefen() is True
          and fe._logo_vorladen_pruefen() is False)
    eingetragen = []
    echt_ein = A.ART.nachgeladen_eintragen
    A.ART.nachgeladen_eintragen = lambda *a: eingetragen.append(a) or True
    try:
        att.raus = [("/x/a.art", 10, 10, (1, 1, b"\0\0\0\0"))]
        fe._lader_einsammeln()
        check("Ergebnis des Logo-Laders wird eingetragen",
              len(eingetragen) == 1 and eingetragen[0][0] == "/x/a.art")
    finally:
        A.ART.nachgeladen_eintragen = echt_ein
    fe.kategorie_logo_alle = lambda ansicht=None: 1 / 0
    check("Fehler beim Vorladen: 0, keine Ausnahme",
          fe._logo_vorladen() == 0)
finally:
    fe.kategorie_logo_alle = echt_alle
    A.ART.nur_im_ram_fehlt = echt_fehlt

check("Start fuettert den Logo-Lader",
      "self.logo_lader.uebergeben(_logo_nachladen)" in QUELLE)
check("eine Taste bricht nur den allgemeinen Lader ab",
      "self.lader.abbrechen()" in QUELLE
      and "logo_lader.abbrechen" not in QUELLE)
check("beim Spielstart und beim Beenden: Logo-Lader beendet",
      QUELLE.count("self.lader.beenden()\n        self.logo_lader.beenden()")
      == 2)
check("Leerlauf der Hauptseite prueft das Vorladen",
      "if self._logo_vorladen_pruefen():" in QUELLE)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
