# -*- coding: utf-8 -*-
"""Cover auf der Roehre: schneller da und feiner. Teil des Testprojekts.

Drei Dinge, alle nur in den Abspaltungen von zweitbild.py. Dragend selbst
merkt davon nichts.

  HdmiQuelle   Ein Cover fuer die Roehre aus dem grossen Original zu rechnen
               dauert rund eine halbe Sekunde. Fuer HDMI liegt dasselbe Cover
               meist schon verkleinert auf der Karte, und das ist immer noch
               mindestens doppelt so gross wie noetig: daraus geht es rund
               zehnmal so schnell.
  Voraus       liest die naechsten Cover von der Karte in den Speicher,
               solange der Zwilling nichts zu tun hat.
  Fein         Die Roehre zeigt 640 Punkte nebeneinander, Dragend zeichnet
               320. Steht das Bild, holt Fein jedes sichtbare Cover noch
               einmal in doppelter Breite. zwei_fein() in quelltext/zwei.c
               setzt es ein, wo es wirklich zu sehen ist.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import array
import os
import struct

AUS = "/media/fat/dragend_osd/crt_320"      # da: wie bisher, 320 verdoppelt
KLEIN_B, KLEIN_H = 200, 260     # groesser ist auf der Roehre kein Cover


def hdmi_kaesten(fe):
    """Welche Groessen "Miniaturen vorbereiten" fuer HDMI anlegt, kleinste
    zuerst. Im Original zu rufen: dort ist fe.fb der grosse Bildschirm."""
    raus = set()
    if fe.fb.height < 720:
        return []
    for ansicht in ("raster", "galerie"):
        try:
            for g in fe._ansicht_geometrien(ansicht, erzwingen=True):
                if g[0] == "fest" and g[1] > 0 and g[2] > 0:
                    raus.add((int(g[1]), int(g[2])))
        except Exception:                                # noqa: BLE001
            pass
    return sorted(raus, key=lambda k: k[0] * k[1])


class HdmiQuelle(object):
    def __init__(self, am, kaesten):
        self.am, self.kaesten = am, list(kaesten)
        self.treffer = 0
        self.echt = am.original_lesen
        self.ordner = os.path.join(am.THUMB_CACHE_BASE, "hd")

    def einbauen(self):
        """original_lesen() ist die eine Stelle, an der Dragend ein Original
        liest, um es zu verkleinern."""
        if not self.kaesten:
            return
        q = self

        def original_lesen(path, ziel_b=0, ziel_h=0):
            if 0 < ziel_b <= KLEIN_B and 0 < ziel_h <= KLEIN_H:
                bild = q.lesen(path, 2 * ziel_b, 2 * ziel_h)
                masse = q.masse(path) if bild is not None else None
                # Nur ein echtes Verkleinern. Kleine Originale vergroessert
                # Dragend in ganzen Stufen, und das muss so bleiben.
                if masse and (masse[0] > ziel_b or masse[1] > ziel_h) \
                        and bild[0] < masse[0] and bild[1] < masse[1]:
                    q.treffer += 1
                    return tuple(bild[:3]) + (masse,)
            return q.echt(path, ziel_b, ziel_h)
        self.am.original_lesen = original_lesen

    def masse(self, path):
        """Breite und Hoehe des Originals, nur aus dem Anfang der Datei"""
        try:
            with open(path, "rb") as f:
                anfang = f.read(65536)
            if anfang[:4] == b"ART1":
                return struct.unpack("<HH", anfang[4:8])
            m = self.am._BILDLIB.masse(anfang)
            return (int(m[0]), int(m[1])) if m else None
        except Exception:                                # noqa: BLE001
            return None

    def lesen(self, path, mind_b, mind_h):
        """Die kleinste HDMI-Miniatur, die den Kasten mind_b x mind_h noch
        ausfuellt: (b, h, Punkte) oder None."""
        am = self.am
        if not path:
            return None
        vorher = am.THUMB_CACHE_DIR
        am.THUMB_CACHE_DIR = self.ordner
        try:
            for b, h in self.kaesten:
                if b < mind_b or h < mind_h:
                    continue
                bild = am._thumb_cache_get(path, b, h, False, False)
                if bild is None or bild is am.ORIGINAL_PASST:
                    continue
                # Ein breites Cover fuellt den Kasten nur in der Breite, ein
                # hohes nur in der Hoehe: eins von beiden muss reichen
                if bild[0] >= mind_b - 2 or bild[1] >= mind_h - 2:
                    return bild
            return None
        except Exception:                                # noqa: BLE001
            return None
        finally:
            am.THUMB_CACHE_DIR = vorher


class Quellen(object):
    """Merkt sich, aus welcher Datei ein Cover kommt (Test 21).

    Dragend sieht dafuer bei 240 Zeilen erst im Ordner art und dann in art_hd
    nach. Das Vorauslesen fragt je Cover und Kachelgroesse, das Zeichnen gleich
    noch einmal: im Raster ein Viertel der ganzen Rechenzeit. Eine neue Seite
    fragt neu, und nach HALTBAR Sekunden wird auf jeden Fall nachgesehen."""
    HALTBAR = 10.0
    HOECHSTENS = 3000

    def __init__(self, fe, uhr):
        self.fe, self.uhr = fe, uhr
        self.gemerkt = {}
        self.echt = fe.cover_quelle
        fe.cover_quelle = self.holen

    def leeren(self):
        self.gemerkt.clear()

    def holen(self, syskey, name):
        if getattr(self.fe, "_bildart_je_spiel", None):
            return self.echt(syskey, name)      # umgeschaltete Bildart
        t, wer = self.uhr(), (syskey, name)
        m = self.gemerkt.get(wer)
        if m is None or not 0 <= t - m[1] < self.HALTBAR:
            if len(self.gemerkt) >= self.HOECHSTENS:
                self.gemerkt.clear()
            m = self.gemerkt[wer] = self.echt(syskey, name), t
        return m[0]


class Voraus(object):
    """Immer nur ein Cover je Aufruf: dazwischen sieht der Zwilling nach, ob
    der naechste Schritt da ist."""
    VOR, ZURUECK = 45, 15
    ERNEUT = 10         # so weit weitergeblaettert: neu zielen

    def __init__(self, zwilling, am):
        self.z, self.am = zwilling, am
        self.wo = None
        self.i, self.d = 0, 1
        self.lauf = None
        self.geholt = 0
        self.erledigt = {}      # Platz in der Liste -> Eintrag (Test 19)
        self.nr = None          # Stand, zu dem lauf gehoert (Test 21)

    def offen(self, fe):
        """Gibt es etwas zu lesen? Wird in jeder Runde gefragt. Solange kein
        neuer Auftrag kam, hat sich an der Antwort nichts geaendert."""
        nr = getattr(self.z, "stand_nr", None)
        if nr is not None and nr == self.nr:
            return self.lauf is not None
        if self.z.art is None or fe.attract_mode or fe.page not in (0, 1):
            return False
        i = fe.item_i if fe.page == 1 else 0
        d = 1 if getattr(fe, "_last_scroll_dir", 1) >= 0 else -1
        ort = (fe.page, fe.cat_i, repr(fe.nav_path), id(fe.cats),
               fe.aktuelle_ansicht()) if fe.page == 1 else (
                   0, id(fe.cats), fe.aktuelle_ansicht_haupt())
        if ort != self.wo or abs(i - self.i) >= self.ERNEUT \
                or (d != self.d and i != self.i):
            if ort != self.wo:
                self.erledigt = {}
            self.wo, self.i, self.d = ort, i, d
            self.lauf = self.reihe(fe, i, d)
        self.nr = nr
        return self.lauf is not None

    def weiter(self):
        try:
            next(self.lauf)
        except StopIteration:
            self.lauf = None
        except Exception:                                # noqa: BLE001
            self.lauf = None

    def reihe(self, fe, i, d):
        art, am = self.z.art, self.am
        if fe.page == 0:
            for a in fe._kat_logo_eintraege(fe.aktuelle_ansicht_haupt()):
                if self.holen(art, am, *a[:3]):
                    yield
            return
        eintraege, sk = fe._display_items(), fe.cats[fe.cat_i][2]
        geos = fe._ansicht_geometrien(fe.aktuelle_ansicht())
        n = len(eintraege)
        # Test 19: bei gehaltener Taste wird alle zehn Schritte neu gezielt,
        # und jedes Mal wurden alle sechzig Eintraege von vorn geprueft. Das
        # kostete mehr als das Lesen. Was erledigt ist, bleibt es, solange
        # derselbe Eintrag dort steht und in der Naehe ist.
        reihum = [k for k in list(range(i, i + d * (self.VOR + 1), d)) + list(
            range(i - d, i - d * (self.ZURUECK + 1), -d)) if 0 <= k < n]
        alt = self.erledigt
        da = self.erledigt = {k: alt[k] for k in reihum
                              if k in alt and alt[k] is eintraege[k]}
        for k in reihum:
            if k in da:
                continue
            fertig = True
            for g in geos:
                try:
                    ziel = fe.cover_pfad_und_kasten(eintraege[k], sk, g)
                except Exception:                        # noqa: BLE001
                    ziel = None
                if ziel and not self.holen(art, am, *ziel) \
                        and self.fehlt_noch(art, am, *ziel):
                    fertig = False      # rechnet vielleicht noch der Helfer
                yield
            if fertig:
                da[k] = eintraege[k]

    @staticmethod
    def fehlt_noch(art, am, pfad, b, h):
        """Weder im Speicher noch auf der Karte"""
        return (pfad, "box", b, h) not in getattr(art, "scaled", {}) \
            and am.thumb_cache_groesse(pfad, b, h) < 0

    def holen(self, art, am, pfad, b, h):
        """Nur was fertig auf der Karte liegt. 8 Byte sind Dragends Vermerk
        "das Original passt so"."""
        if (pfad, "box", b, h) in getattr(art, "scaled", {}) \
                or am.thumb_cache_groesse(pfad, b, h) <= 64:
            return False
        art.get_scaled(pfad, b, h)
        self.geholt += 1
        return True


class Fein(object):
    """Merkt sich, welches Cover wo gemalt wurde, und holt es feiner nach."""
    HOECHSTENS = 6 * 1024 * 1024
    FELDER = 64

    def __init__(self, zwilling, am, quelle, breite, hoehe):
        self.z, self.am, self.quelle = zwilling, am, quelle
        self.breite, self.hoehe = breite, hoehe
        self.herkunft = {}          # id(Punkte) -> (Punkte, Pfad, b, h)
        self.fein = {}              # (Pfad, b, h) -> Punkte oder None
        self.bytes = 0
        self.gelegt = []            # [x, y, b, h, Punkte], das letzte oben
        self.fertig = True

    # -- Mithoeren ---------------------------------------------------------
    def einbauen(self, fe, art):
        f, echt_blit = self, fe.blit
        passend = art.get_scaled

        def get_scaled(pfad, b, h, *a, **k):
            r = passend(pfad, b, h, *a, **k)
            if r is not None and pfad and isinstance(r[2], bytes) \
                    and r[0] <= KLEIN_B and r[1] <= KLEIN_H:
                if len(f.herkunft) > 400:
                    f.herkunft.clear()
                    f.herkunft.update((id(g[4]), (g[4], g[5], g[2], g[3]))
                                      for g in f.gelegt)
                f.herkunft[id(r[2])] = (r[2], pfad, r[0], r[1])
            return r

        def blit(x, y, b, h, pix):
            echt_blit(x, y, b, h, pix)
            f.gemalt(x, y, b, h, pix)
        art.get_scaled, fe.blit = get_scaled, blit

        # Wird der Bildschirm geleert, liegt nichts mehr von vorher da
        crt, leeren = self.z.crt, self.z.crt.clear

        def clear(*a, **k):
            f.gelegt = []
            return leeren(*a, **k)
        crt.clear = clear

    def gemalt(self, x, y, b, h, pix):
        von = self.herkunft.get(id(pix))
        if x < 0 or y < 0 or von is None or von[0] is not pix \
                or (b, h) != von[2:]:
            return
        # Was ganz darunter verschwindet, wird nicht mehr gebraucht. Alles
        # andere sortiert der Vergleich mit dem Bild von selbst aus.
        self.gelegt = [g for g in self.gelegt if not (
            x <= g[0] and y <= g[1] and g[0] + g[2] <= x + b
            and g[1] + g[3] <= y + h)][-self.FELDER + 1:]
        self.gelegt.append((x, y, b, h, pix, von[1]))
        self.fertig = False

    # -- Fuers Zeigen --------------------------------------------------------
    def felder(self):
        """Die Liste fuer zwei_fein(): (Feld, Anzahl, was festzuhalten ist)"""
        raus, halten = array.array("L"), []
        for x, y, b, h, pix, pfad in self.gelegt:
            fein = self.fein.get((pfad, b, h))
            if fein is None:
                continue
            halten.append((pix, fein))
            raus.extend((x, y, b, h, adresse(pix), adresse(fein)))
        return raus, len(raus) // 6, halten

    # -- Nachholen -------------------------------------------------------------
    def offen(self):
        return not self.fertig

    def weiter(self, alt):
        """Ein Cover feiner holen. alt: was die Roehre zuletzt gezeigt hat;
        dort wird die Stelle als geaendert vermerkt. True: es gibt Neues."""
        for x, y, b, h, pix, pfad in reversed(self.gelegt):
            if (pfad, b, h) in self.fein:
                continue
            fein = self.holen(pfad, b, h)
            if self.bytes > self.HOECHSTENS:
                self.fein.clear()
                self.bytes = 0
            self.fein[pfad, b, h] = fein
            if fein is None:
                return False
            self.bytes += len(fein)
            if alt is not None:
                self.anmerken(alt, x, y, b, h)
            return True
        self.fertig = True
        return False

    def anmerken(self, alt, x, y, b, h):
        zeile = self.breite * 4
        for j in range(max(0, y), min(self.hoehe, y + h)):
            for i in (x, min(self.breite, x + b) - 1):
                a = j * zeile + i * 4 + 3
                alt[a] ^= 0x55
        # dazwischen vergleicht zwei_fein() nicht mehr: es nimmt alles vom
        # ersten bis zum letzten geaenderten Punkt der Zeile

    def holen(self, pfad, b, h):
        """Dasselbe Cover, b*2 breit und h hoch - oder None"""
        bild = self.quelle.lesen(pfad, 2 * b, h)
        if bild is None:
            try:
                if os.path.getsize(pfad) > 300 * 1024:
                    return None         # das grosse Original dauert zu lange
                bild = self.quelle.echt(pfad, 2 * b, 2 * h)
            except Exception:                            # noqa: BLE001
                return None
        if not bild or bild[0] < b * 5 // 4 or bild[1] < h:
            return None                 # feiner wird es damit nicht
        if bild[0] < 2 * b:
            return None
        try:
            fein = self.am._verkleinern_flaechenmittel(
                bild[2], bild[0], bild[1], 2 * b, h)
        except Exception:                                # noqa: BLE001
            return None
        return bytes(fein) if fein and len(fein) == 8 * b * h else None


def adresse(roh):
    """Wo die Punkte eines bytes-Objekts liegen"""
    return id(roh) + BYTES_KOPF


BYTES_KOPF = bytes.__basicsize__ - 1
