# -*- coding: utf-8 -*-
"""Miniaturen fuer die Roehre mit vorbereiten. Teil des Testprojekts.

Steht Dragend auf "HDMI + CRT", braucht jedes Cover zwei Groessen. Dragends
"Miniaturen vorbereiten" rechnet nur die fuer HDMI. Hier kommt die andere
Haelfte dazu:

  Vorbereiten   ein eigener Prozess rechnet nebenher die Cover fuer die
                Roehre, mit niedrigster Prioritaet. Beim Blaettern, im Spiel
                und bei knappem Speicher haelt er inne.
  PC-Auftrag    fragt, fuer welches Bild der Auftrag sein soll. Eine
                Auftragsdatei gilt immer fuer eines von beiden.

  Fortsetzen    Bei grossen Sammlungen dauert das. Schaltet man vorher aus,
                ging es bisher nie weiter: HDMI war laengst fertig, und auf
                der Roehre fehlten die restlichen Cover fuer immer. Jetzt
                steht der Stand in dragend_osd/roehre_vorrat, und nach dem
                naechsten Start geht es von selbst dort weiter.

Welche Groessen das sind, rechnet Dragend selbst aus: der Prozess ist eine
Abspaltung mit dem kleinen Bildschirm, wie der Zwilling in zweitbild.py.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import ctypes
import os
import signal
import struct
import sys
import time

STAND = 32              # ab hier im gemeinsamen Speicher: fertig, gesamt
BEWEGT = 24             # wann zuletzt geblaettert wurde (monotone Uhr)
RUHE = 1.5              # so lange danach wird nicht gerechnet
FREI = 100              # MB, die mindestens uebrig bleiben
OFFEN = "/media/fat/dragend_osd/roehre_vorrat"   # "<fertig> <gesamt>"
FEHLER_ZEIGEN = 10      # hoechstens so viele mit Namen ins Protokoll
WEITER_NACH = 60.0      # so lange nach dem Start, und nur in Ruhe
TEXTE = {
    "de": ("Auftrag für welches Bild?", "HDMI", "Röhre (CRT)"),
    "en": ("Job for which picture?", "HDMI", "CRT")}


class RoehrenVorrat(object):
    def __init__(self, zweit, protokoll):
        self.z, self.sag = zweit, protokoll
        self.pid = None
        self.seit = time.monotonic()
        self.weiter = None          # noch nicht nachgesehen

    # -- Haken in Dragend ----------------------------------------------------
    def einhaengen(self, klasse):
        v = self
        if hasattr(klasse, "run_thumb_prewarm_all"):
            echt = klasse.run_thumb_prewarm_all

            def run_thumb_prewarm_all(fe, nur_auftrag=False):
                if v.z.in_kopie:
                    return echt(fe, nur_auftrag=nur_auftrag)
                if nur_auftrag:
                    return v.auftrag(fe, echt)
                v.starten(fe)
                return echt(fe)
            klasse.run_thumb_prewarm_all = run_thumb_prewarm_all
        if hasattr(klasse, "miniaturen_hg_starten"):
            echt_hg = klasse.miniaturen_hg_starten

            def miniaturen_hg_starten(fe):
                if not v.z.in_kopie:
                    v.abbruch_mithoeren(fe)
                    v.starten(fe)
                return echt_hg(fe)
            klasse.miniaturen_hg_starten = miniaturen_hg_starten

    def abbruch_mithoeren(self, fe):
        """Wer den Lauf fuer HDMI abbricht, meint beide."""
        mh, v = fe.miniaturen_hg, self
        if "abbrechen" in vars(mh):
            return
        echt = mh.abbrechen

        def abbrechen(*a, **k):
            # Dragend ruft es auch beim Beenden: dann geht es spaeter weiter
            if sys._getframe(1).f_code.co_name != "_beenden":
                v.beenden()
            return echt(*a, **k)
        mh.abbrechen = abbrechen

    # -- Der Prozess ---------------------------------------------------------
    def laeuft(self):
        if self.pid is None:
            return False
        try:
            if os.waitpid(self.pid, os.WNOHANG)[0] == 0:
                return True
        except OSError:
            pass
        self.pid = None
        return False

    def fortsetzen(self, fe):
        """In Ruhe zu rufen, wenn die Haupt- oder Spieleseite zu sehen ist:
        wurde das Vorbereiten beim letzten Mal nicht fertig?"""
        if self.weiter is False or time.monotonic() - self.seit < WEITER_NACH:
            return
        self.weiter = False         # einmal je Start
        if os.path.exists(OFFEN) and not self.laeuft():
            self.sag("Cover fuer die Roehre: es geht weiter")
            self.starten(fe)

    @staticmethod
    def stand_lesen():
        try:
            with open(OFFEN) as f:
                a, b = f.read().split()
            return int(a), int(b)
        except (OSError, ValueError):
            return 0, 0

    def stand_merken(self, fertig, zahl):
        """Im Rechenprozess: der darf sonst nichts schreiben."""
        try:
            with open(OFFEN, "w") as f:
                f.write("%d %d" % (fertig, zahl))
        except OSError:
            pass

    @staticmethod
    def stand_weg():
        try:
            os.remove(OFFEN)
        except OSError:
            pass

    def beenden(self):
        self.stand_weg()                # bewusst abgebrochen
        if self.laeuft():
            try:
                os.kill(self.pid, signal.SIGKILL)
                os.waitpid(self.pid, 0)
            except OSError:
                pass
            self.pid = None
            self.sag("Cover fuer die Roehre: abgebrochen")

    def abspalten(self, arbeit):
        z = self.z
        eltern = os.getpid()
        struct.pack_into("<II", z.status, STAND, 0, 0)
        try:
            z.schirm_pflegen()
            z.auslassen.davor(z.fe.fb, z.art_objekt())
            pid = os.fork()
        except (OSError, MemoryError) as e:
            z.auslassen.danach()
            self.sag("Cover fuer die Roehre: %s" % e)
            return False
        if pid:
            z.auslassen.danach()
            self.pid = pid
            return True
        code = 3
        try:
            try:
                # Endet Dragend, dann auch er
                ctypes.CDLL(None).prctl(1, signal.SIGKILL, 0, 0, 0)
            except (OSError, AttributeError):
                pass
            if os.getppid() == eltern:
                z.auslassen.in_der_kopie(z.art_objekt())
                z.in_kopie = True
                import zweitbild
                zweitbild.ERLAUBT.add(OFFEN)
                am = z.einrichten(False)
                z.fe.inp.read_action = lambda *a, **k: None
                arbeit(z.fe, am)
                code = 0
        except BaseException:                            # noqa: BLE001
            import traceback
            self.sag("Cover fuer die Roehre: " + traceback.format_exc())
        finally:
            os._exit(code)

    def starten(self, fe):
        self.weiter = False
        if self.laeuft():
            return
        if not os.path.exists(OFFEN):
            self.stand_merken(0, 0)
        self.abspalten(self.alles_rechnen)

    def innehalten(self):
        """Warten, solange jemand blaettert, spielt oder der Speicher knapp
        ist. Dafuer ist der zweite Kern dann da."""
        from zweitbild import freier_speicher
        z = self.z
        while True:
            seit = time.monotonic() - struct.unpack_from(
                "<d", z.status, BEWEGT)[0]
            if seit < RUHE:
                time.sleep(max(0.05, RUHE - seit))
                continue
            frei = freier_speicher()
            if not z.menue() or (frei is not None and frei < FREI):
                time.sleep(2)
                continue
            return

    def alles_rechnen(self, fe, am):
        os.nice(14)
        t0 = time.monotonic()
        ziele, zahl = {}, 0

        def dazu(ziel):
            kaesten = ziele.setdefault(ziel[0], [])
            if ziel[1:] in kaesten:
                return 0
            kaesten.append(ziel[1:])
            return 1
        for ziel in fe.kategorie_logo_auftraege():
            zahl += dazu(tuple(ziel))
        geo = fe._vorbereitung_geo()
        geos = fe.vorbereitungs_kaesten(geo) if geo else []
        for nr, (eintrag, system) in enumerate(fe._alle_spiel_eintraege()):
            if nr % 50 == 0:
                self.innehalten()
            for g in geos:
                try:
                    ziel = fe.cover_pfad_und_kasten(eintrag, system, g)
                except Exception:                        # noqa: BLE001
                    ziel = None
                if ziel:
                    zahl += dazu(tuple(ziel))
        self.sag("Cover fuer die Roehre: %d Groessen aus %d Covern zu pruefen"
                 % (zahl, len(ziele)))
        try:
            am.thumb_cache_bedarf_setzen(zahl)
        except Exception:                                # noqa: BLE001
            pass
        gerechnet = fertig = fehler = gezeigt = 0
        ab, damals = self.stand_lesen()
        if damals != zahl:
            ab = 0                      # andere Sammlung, von vorn
        elif ab:
            self.sag("Cover fuer die Roehre: weiter bei %d von %d" % (
                ab, zahl))
        for nr, (pfad, kaesten) in enumerate(ziele.items()):
            if fertig + len(kaesten) <= ab:
                fertig += len(kaesten)
                continue
            self.innehalten()
            try:
                erg = am.prewarm_thumb_mehrfach(pfad, kaesten)
            except Exception:                            # noqa: BLE001
                erg = ("fehler",) * len(kaesten)
            neu = sum(1 for e in erg if e == "fertig")
            gerechnet += neu
            # Test 17: was nicht ging, fehlte bisher stillschweigend
            kaputt = sum(1 for e in erg if e == "fehler")
            if kaputt:
                if gezeigt < FEHLER_ZEIGEN:
                    gezeigt += 1        # %a: Umlaute brechen sonst alles ab
                    self.sag("Cover fuer die Roehre: geht nicht: %a" % pfad)
                fehler += kaputt
            fertig += len(kaesten)
            struct.pack_into("<II", self.z.status, STAND, fertig, zahl)
            if (nr + 1) % 50 == 0:
                self.stand_merken(fertig, zahl)
            if (nr + 1) % 1000 == 0:
                self.sag("Cover fuer die Roehre: %d von %d" % (fertig, zahl))
            if neu:
                time.sleep(0.02)
        self.stand_weg()
        self.sag("Cover fuer die Roehre: fertig, %d neu gerechnet in %.0f min"
                 ", %d davon aus den Miniaturen fuer HDMI, %d gingen nicht"
                 % (gerechnet, (time.monotonic() - t0) / 60,
                    getattr(self.z.quelle, "treffer", 0), fehler))

    # -- Der Auftrag fuer den PC ---------------------------------------------
    def auftrag(self, fe, echt):
        import fe.translations as TR
        frage, hdmi, crt = TEXTE.get(TR.current_lang(), TEXTE["en"])
        w = fe._wizard_choice(frage, [hdmi, crt], initial=0,
                              hint_key="choice_hint_plain")
        if w is None:
            fe._force_full_redraw = True
            fe.draw()
            return None
        if w == 0:
            return echt(fe, nur_auftrag=True)
        datei = type(fe).AUFTRAG_DATEI
        vorher = self.marke(datei)
        if self.laeuft():
            self.beenden()
        if not self.abspalten(self.auftrag_schreiben):
            fe.draw(TR.t("thumb_auftrag_failed"), prominent=True)
            return None
        t0 = time.monotonic()
        code = 1
        while True:
            try:
                pid, st = os.waitpid(self.pid, os.WNOHANG)
            except OSError:
                break
            if pid:
                code = st
                break
            n, gesamt = struct.unpack_from("<II", self.z.status, STAND)
            fe._draw_prewarm_progress(n, max(1, gesamt), 0, t0,
                                      titel_key="thumb_auftrag_pruefen")
            time.sleep(0.4)
        self.pid = None
        neu = self.marke(datei)
        if code or neu is None or neu == vorher:
            text = "thumb_auftrag_failed"
            if not code:
                text = "thumb_prewarm_nothing"
            fe.draw(TR.t(text), prominent=True)
            return None
        n = struct.unpack_from("<II", self.z.status, STAND)[0]
        self.sag("PC-Auftrag fuer die Roehre: %d Miniaturen" % n)
        fe.draw(TR.t("thumb_auftrag_done", n), prominent=True)
        return None

    @staticmethod
    def marke(datei):
        try:
            s = os.stat(datei)
            return s.st_ino, s.st_mtime_ns, s.st_size
        except OSError:
            return None

    def auftrag_schreiben(self, fe, am):
        import json
        import zweitbild
        z, datei = self.z, type(fe).AUFTRAG_DATEI
        zweitbild.ERLAUBT.update((datei, datei + ".tmp"))

        def fortschritt(i, gesamt, *a, **k):
            struct.pack_into("<II", z.status, STAND, i, gesamt)
        fe._draw_prewarm_progress = fortschritt
        fe.draw = lambda *a, **k: None
        vorher = self.marke(datei)
        fe._thumb_prewarm_durchlauf(nur_auftrag=True)
        if self.marke(datei) == vorher:
            return
        with open(datei, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("hd"):
            raise ValueError("Auftrag gilt fuer HDMI")
        struct.pack_into("<II", z.status, STAND,
                         sum(len(e["k"]) for e in d["cover"]), 1)
