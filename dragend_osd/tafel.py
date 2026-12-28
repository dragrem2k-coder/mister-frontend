# -*- coding: utf-8 -*-
"""Das MiSTer-Menue als Tafel ueber Dragend. Teil des Testprojekts.

Bisher drueckte Dragend fuer das Umschalten selbst Tasten: F9 zeigt Dragend,
F12 das Menue. Beide koennen verloren gehen, und niemand erfaehrt es. Das
eigene Hauptprogramm hat dafuer einen direkten Draht (TOR): Dragend sagt, was
es will, und bekommt eine Antwort.

  open_osd()     das Menue erscheint ueber Dragends Bild, nichts wird
                 umgeschaltet. Geht es zu, ist Dragend sofort wieder dran.
  inject(F9/F12) fragt erst den Draht, erst ohne ihn kommt die Taste.

BEIM EINSCHALTEN (Test 23) zeigt das Hauptprogramm Dragends Bild von selbst,
schon bevor Dragend danach fragt. Es hat da aber viel zu tun und antwortete
manchmal erst nach einer halben oder ganzen Sekunde. Dragend fragt deshalb
beim ersten Mal nur noch und rechnet gleich weiter. Die Antwort sieht es sich
an, wenn das Bild fertig ist. Abschalten: leere Datei dragend_osd/f9_warten.

An Dragends Dateien wird nichts geaendert. Laeuft das originale Hauptprogramm,
antwortet niemand, und alles geht genau wie bisher.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import os
import select
import socket
import sys
import threading
import time

TOR = "/tmp/dragend_osd.sock"
DIREKT = "/tmp/dragend_direkt"      # das Hauptprogramm zeigt gleich Dragend
WARTEN = "/media/fat/dragend_osd/f9_warten"
F9, F12 = 67, 88
OHNE = (None, "nein", "nein fb_terminal")   # dann hilft nur die Taste
LOSLASSEN = 0.7             # so lange wird auf losgelassene Tasten gewartet


def protokoll(text):
    try:
        import zweitbild
        zweitbild.protokoll(text)
    except Exception:                                    # noqa: BLE001
        pass


class Draht(object):
    """Eine Frage, eine Antwort. Dazwischen kommen Ereignisse (Nummer 0)."""

    def __init__(self, tor=TOR):
        self.tor = tor
        self.s = None
        self.pid = os.getpid()
        self.nr = 0
        self.sperre = threading.Lock()
        self.ereignisse = []

    def _auf(self):
        if self.s is None:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
            s.setblocking(False)
            s.bind("\0dragend_%d_%d" % (os.getpid(), id(self) & 0xFFFF))
            self.s = s
        return self.s

    def _lesen(self, frist):
        """Naechste Nachricht als (Nummer, Text) oder None."""
        if not select.select([self.s], [], [], max(0.0, frist))[0]:
            return None
        try:
            nr, _, wort = self.s.recv(200).decode("ascii",
                                                  "replace").partition(" ")
            return int(nr), wort
        except (OSError, ValueError):
            return -1, ""

    def frage(self, wort, frist=1.0):
        """Antwort, "" wenn keine kam, None wenn niemand da ist."""
        if os.getpid() != self.pid:
            return None                 # die Kopie fuer die Roehre
        with self.sperre:
            try:
                s = self._auf()
                self.nr += 1
                s.sendto(b"%d %s" % (self.nr, wort.encode("ascii")), self.tor)
            except (OSError, AttributeError):
                return None
            ende = time.monotonic() + frist
            while True:
                n = self._lesen(ende - time.monotonic())
                if n is None:
                    return ""
                if n[0] == self.nr:
                    return n[1]
                if n[0] == 0:
                    self.ereignisse.append(n[1])

    def schicken(self, wort):
        """Fragen, ohne zu warten. -> Nummer oder None, wenn niemand da ist"""
        if os.getpid() != self.pid:
            return None
        with self.sperre:
            try:
                s = self._auf()
                self.nr += 1
                s.sendto(b"%d %s" % (self.nr, wort.encode("ascii")), self.tor)
                return self.nr
            except (OSError, AttributeError):
                return None

    def nachsehen(self, nr):
        """Ist die Antwort auf schicken() inzwischen da? "", wenn nicht"""
        with self.sperre:
            while self.s is not None:
                n = self._lesen(0)
                if n is None:
                    break
                if n[0] == nr:
                    return n[1]
                if n[0] == 0:
                    self.ereignisse.append(n[1])
        return ""

    def ereignis(self, frist):
        """Auf ein Ereignis warten: Text oder None."""
        with self.sperre:
            if not self.ereignisse and self.s is not None:
                n = self._lesen(frist)
                if n is not None and n[0] == 0:
                    self.ereignisse.append(n[1])
            return self.ereignisse.pop(0) if self.ereignisse else None

    def vergessen(self):
        with self.sperre:
            while self.s is not None and self._lesen(0) is not None:
                pass
            del self.ereignisse[:]


class Tafel(object):
    def __init__(self, draht):
        self.draht = draht
        self.klemmt = set()     # Tasten, die ein Geraet staendig meldet
        self.sicher = False     # das letzte F9 ist bestaetigt
        self.eilig = False      # Einschalten: nicht auf die Antwort warten
        self.offen = None       # Nummer der Frage, die noch laeuft
        self.taste = None       # die echte Taste druecken
        self.g = {}

    # -- Hilfen ----------------------------------------------------------------
    def log(self, text):
        f = self.g.get("LOG")
        if f is not None:
            f("Tafel: " + text)
        protokoll("Tafel: " + text)

    def losgelassen(self, inp, frist=LOSLASSEN):
        """Warten, bis keine Taste mehr unten ist. Sonst bekaeme der andere
        nur noch das Loslassen zu sehen."""
        ende = time.monotonic() + frist
        while True:
            unten = set()
            for pfad, d in list(getattr(inp, "devices", {}).items()):
                try:
                    unten.update((pfad, c) for c in d.tasten_jetzt())
                except Exception:                        # noqa: BLE001
                    pass
            self.klemmt &= unten        # inzwischen doch losgelassen
            unten -= self.klemmt
            if not unten:
                return
            if time.monotonic() >= ende:
                self.klemmt |= unten
                return
            time.sleep(0.01)

    @staticmethod
    def still(f, *a):
        try:
            return f(*a)
        except Exception as e:                           # noqa: BLE001
            protokoll("Tafel: %s: %r" % (getattr(f, "__name__", f), e))
            return None

    def nachfassen(self, inp, nr, frist=3.0):
        """Das Bild ist fertig, die Antwort noch nicht da. Daneben warten:
        ein spaetes Nein braucht die Taste."""
        ende = time.monotonic() + frist
        antwort = ""
        while not antwort and time.monotonic() < ende:
            time.sleep(0.02)
            antwort = self.draht.nachsehen(nr)
        self.log("Dragend zeigen, spaet: %s" % (antwort or "keine Antwort"))
        if antwort in OHNE:
            self.taste(inp, F9)

    # -- Oeffnen ---------------------------------------------------------------
    def oeffnen(self, fe):
        """True: erledigt. False: bitte der alte Weg."""
        self.g = type(fe)._dosd_open_osd.__globals__
        t0 = time.monotonic()
        if self.draht.frage("stand", 0.5) != "bild":
            return False
        fe._rueckkehr_wache_stoppen()
        self.losgelassen(fe.inp)
        self.draht.vergessen()
        fe.inp.grab(False)
        antwort = self.draht.frage("auf")
        if antwort == "":
            # unklar, ob sie noch aufgeht: dann lieber gar nicht
            antwort = self.draht.frage("zu")
            self.draht.vergessen()
            self.log("keine Antwort auf 'auf', danach %r" % antwort)
            return False
        if antwort != "ja":
            self.log("geht hier nicht (%s), also wie bisher" % antwort)
            return False
        self.log("auf nach %.0f ms" % ((time.monotonic() - t0) * 1000))
        try:
            ende = self.warten(fe)
        except Exception as e:                           # noqa: BLE001
            self.log("Fehler: %r" % e)
            self.draht.frage("zu")
            ende = "menue"
        self.log("Ende: %s" % ende)
        self.zurueck(fe, ende)
        fe._last_input_time = time.monotonic()
        return True

    def warten(self, fe):
        """Bis die Tafel zu ist: "zu", "zu skript", "menue" oder "weg"."""
        stumm = False
        blick = time.monotonic() + 1.0
        fehlt = 0
        while True:
            e = self.draht.ereignis(0.25)
            if e is not None:
                if stumm:
                    self.still(fe.music.resume_after_core)
                return e
            if not stumm:
                self.still(fe.music.tick)
            if self.g["current_core"]() not in ("", "MENU"):
                return "weg"            # im Menue wurde ein Kern geladen
            if time.monotonic() < blick:
                continue
            blick = time.monotonic() + 1.0
            st = self.draht.frage("stand", 0.8)
            if st is None or st == "":
                # Ein Neustart des Hauptprogramms dauert, ein voller
                # Rechner auch. Weg ist es erst beim dritten Mal.
                fehlt += 1 if st == "" else 2
                if st is None:
                    blick = time.monotonic() + 0.3
                if fehlt >= 3:
                    return "weg"
                continue
            fehlt = 0
            if st == "kern":
                return "weg"
            if st == "skript" and not stumm:
                stumm = True
                self.still(fe.music.pause_for_core)
            elif st == "ueber" and stumm:
                stumm = False
                self.still(fe.music.resume_after_core)
            elif st in ("bild", "menue"):
                # das Ereignis dazu kann gerade erst eintreffen
                e = self.draht.ereignis(0.05)
                if stumm:
                    self.still(fe.music.resume_after_core)
                return e or ("zu skript" if st == "bild" else "menue")

    # -- Zurueck -----------------------------------------------------------------
    def konsole_wieder(self, fe):
        """Fuer ein Skript nimmt das Hauptprogramm die Konsole aus dem
        Grafikmodus. Dragend weiss davon nichts und muss sie neu sperren,
        sonst schreibt der Login-Gruss in sein Bild."""
        klasse = type(fe)
        if klasse._tty1_grafik:
            klasse._tty1_grafik = False
            klasse.textkonsole_grafik_an()

    def zurueck(self, fe, ende):
        if ende == "weg":
            return self.nach_neustart(fe)
        if not ende.startswith("zu"):
            self.still(self.konsole_wieder, fe)
            fe.back_to_frontend()
            return None
        # Dragends Bild steht noch da, es fehlt nur das Pad
        fe.inp.grab(True)
        self.losgelassen(fe.inp)
        fe.inp.flush()
        if ende != "zu":
            # ein Skript hat in denselben Bildspeicher geschrieben
            self.still(self.konsole_wieder, fe)
            self.still(fe.set_cursor_blink, False)
            self.still(fe.konsole_cursor_aus)
            self.still(fe.fb.refresh_geometry)
            fe.fb.full_redraw_gen += 1
            fe._force_full_redraw = True
            fe.draw()
            fe._f9_aufraeumen_ab = time.monotonic() + fe.NACHFASSEN_SEK
        return None

    def nach_neustart(self, fe):
        """Aus dem Menue wurde ein Spiel geladen, oder das Hauptprogramm hat
        neu angefangen (andere INI, Neustart im Menue)."""
        g = self.g
        self.still(fe.music.pause_for_core)
        kern = ""
        ende = time.monotonic() + 20.0
        while time.monotonic() < ende:
            kern = g["current_core"]()
            if kern not in ("", "MENU") or \
                    self.draht.frage("stand", 0.3) in ("bild", "menue"):
                break
            time.sleep(0.1)
        self.still(self.konsole_wieder, fe)
        if kern not in ("", "MENU"):
            self.log("%s laeuft" % kern)
            self.im_spiel(fe, g)
            time.sleep(fe.RUECKKEHR_PAUSE)
            fe.back_to_frontend(vorzeichnen=True)
            fe._f9_nach_rueckkehr()
        else:
            fe.back_to_frontend()
        self.still(fe.music.resume_after_core)

    def im_spiel(self, fe, g):
        """Wie in run_core(): alles anhalten und auf den Ausstieg warten."""
        def anhalten():
            with fe._hg_sperre:
                fe._hg_spiel = True
                fe.cover_laden.anhalten()
                fe.miniaturen_hg.anhalten()
                fe.jpg_umstellung.anhalten()
                if g["INDEX_HELFER"][0] is not None:
                    g["INDEX_HELFER"][0].anhalten()
        for f in (anhalten, g["PREWARMER"].beenden, fe.lader.beenden,
                  fe.logo_lader.beenden, fe._speicher_fuer_spiel):
            self.still(f)
        while g["current_core"]() != "MENU":
            res = fe.inp.wait_game_exit()
            if res in ("combo", "hid_combo", "pad_combo"):
                self.log("Ausstieg am Pad (%s)" % res)
                g["launch_core"](g["MENU_RBF"])
                t1 = time.monotonic()
                while g["current_core"]() != "MENU" \
                        and time.monotonic() - t1 < 10:
                    time.sleep(0.1)

    # -- Einhaengen --------------------------------------------------------------
    def dragend_anpassen(self):
        """Sobald es Dragends Klasse gibt."""
        klasse = getattr(sys.modules.get("__main__"), "Frontend", None)
        if klasse is None or "_dosd_open_osd" in vars(klasse):
            return
        tafel, alt = self, klasse.open_osd
        self.g = alt.__globals__

        def open_osd(fe):
            if not tafel.oeffnen(fe):
                return alt(fe)
            return None
        open_osd.__doc__ = alt.__doc__
        klasse._dosd_open_osd = alt
        klasse.open_osd = open_osd

        frist = klasse._f9_nachlauf_abwarten

        def _f9_nachlauf_abwarten(fe):
            if tafel.offen is not None:
                nr, tafel.offen = tafel.offen, None
                antwort = tafel.draht.nachsehen(nr)
                if antwort not in OHNE:
                    if antwort:
                        tafel.log("Dragend zeigen: %s" % antwort)
                    else:
                        threading.Thread(target=tafel.nachfassen, daemon=True,
                                         args=(fe.inp, nr)).start()
                    fe._f9_frist = 0.0
                    return None
                tafel.log("Dragend zeigen: %s, also F9" % antwort)
                tafel.taste(fe.inp, F9)
                fe._f9_frist = time.monotonic() + fe.F9_NACHLAUF_SEK
                return frist(fe)
            # Die Pause gibt der Taste Zeit, beim Hauptprogramm anzukommen.
            # Hat es schon geantwortet, ist nichts abzuwarten.
            if tafel.sicher:
                tafel.sicher = False
                fe._f9_frist = 0.0
                return None
            return frist(fe)
        _f9_nachlauf_abwarten.__doc__ = frist.__doc__
        klasse._f9_nachlauf_abwarten = _f9_nachlauf_abwarten

        f12 = klasse._f12_bis_das_osd_kommt

        def _f12_bis_das_osd_kommt(fe):
            if tafel.menue_steht():
                fe._rueckkehr_wache_stoppen()
                return None
            return f12(fe)
        _f12_bis_das_osd_kommt.__doc__ = f12.__doc__
        klasse._f12_bis_das_osd_kommt = _f12_bis_das_osd_kommt

        konsole = klasse.enter_console_mode

        def enter_console_mode(fe, nachlauf=True):
            eilig, tafel.eilig = tafel.eilig, False
            nr = tafel.draht.schicken("bild") if eilig else None
            if nr is None:
                return konsole(fe, nachlauf)    # auch wenn niemand da ist
            # Vor der Taste macht Dragend 0,1 s Pause, damit das
            # Hauptprogramm die Tastatur wieder sieht. Hier kommt keine.
            tafel.offen, tafel.sicher = nr, False
            fe.inp.grab(False)
            fe._f9_frist = time.monotonic()
            if nachlauf:
                fe._f9_nachlauf_abwarten()
            return None
        enter_console_mode.__doc__ = konsole.__doc__
        klasse.enter_console_mode = enter_console_mode

    def menue_steht(self, frist=1.0):
        """Beim Beenden (Test 24): das Menue zeigen und nachfragen, ob es
        steht. Dragend misst dafuer sonst bis zu 2 s lang die Last."""
        self.offen, self.sicher = None, False
        if self.draht.frage("menue") != "ja":
            return False
        ende = time.monotonic() + frist
        while self.draht.frage("stand", 0.3) != "menue":
            if time.monotonic() >= ende:
                self.log("Beenden: das Menue steht nicht, also mit F12")
                return False
            time.sleep(0.02)
        self.log("Beenden: das Menue steht")
        return True

    def statt_taste(self, code):
        """True: das Umschalten ist erledigt, keine Taste noetig."""
        if code == F9:
            self.sicher = self.eilig = False
        self.offen = None
        antwort = self.draht.frage("bild" if code == F9 else "menue")
        if antwort in OHNE:
            return False
        if code == F9:
            self.sicher = antwort == "ja"
        self.log("%s: %s" % ("Dragend zeigen" if code == F9 else
                             "Menue zeigen", antwort or "keine Antwort"))
        # Ohne Antwort liegt der Auftrag dort noch. Eine Taste dazu wuerde
        # ihn womoeglich gleich wieder umkehren.
        return True


def start(klasse, draht=None):
    """In Dragends InputManager einhaengen."""
    tafel = Tafel(draht or Draht())
    echt_neu, echt_inject = klasse.__init__, klasse.inject

    def __init__(inp, *a, **k):
        try:
            tafel.dragend_anpassen()
        except Exception as e:                           # noqa: BLE001
            protokoll("Tafel geht nicht: %r" % e)
        return echt_neu(inp, *a, **k)

    def inject(inp, keycode, *a, **k):
        if keycode in (F9, F12):
            try:
                if tafel.statt_taste(keycode):
                    return None
            except Exception as e:                       # noqa: BLE001
                protokoll("Draht: %r" % e)
        return echt_inject(inp, keycode, *a, **k)
    inject.__doc__ = echt_inject.__doc__
    klasse.__init__, klasse.inject = __init__, inject
    tafel.taste = echt_inject
    # Nur einmal, und nur wenn Dragends Bild ohnehin schon steht
    tafel.eilig = os.path.exists(DIREKT) and not os.path.exists(WARTEN)
    return tafel
