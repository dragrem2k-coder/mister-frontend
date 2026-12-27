# -*- coding: utf-8 -*-
"""Bench fuer HDMI und Roehre zugleich - Teil des Testprojekts.

WAS KOSTET DAS ZWEITE BILD? Dragends eigener Bench misst nur HDMI, und mit
beendetem Dragend. Hier laeuft das echte Dragend samt dem zweiten Bild, und
statt der Hand drueckt dieses Modul die Tasten: erst einzeln, dann gehalten,
in jeder Ansicht. Abwechselnd mit und ohne Roehre, im selben Lauf, auf
denselben Eintraegen. Der Unterschied ist also genau das zweite Bild.

  ohne - mit - mit - ohne    je Ansicht, davor ein Durchgang zum Warmlaufen.
  So trifft alles, was sich mit der Zeit aendert, beide gleich.

Damit man sieht, WORAN es liegt, steht je Schritt auch dabei:
  Rechenzeit   was Dragend selbst rechnet. Steigt sie mit der Roehre, bremsen
               sich beide im Speicher oder es kommt Arbeit dazu.
  Rest         fertig waere er, durfte aber nicht: der Prozessorkern war
               belegt, oder er hat auf den Bildwechsel gewartet.
  Seiten       Speicher, den der Kernel fuer diesen Schritt neu hergeben
               musste (je 4 KB): neue Bilder, und was er doppeln muss, weil
               sich der Zwilling den Speicher mit Dragend teilt.

Es werden keine Einstellungen gespeichert. Danach steht alles wie vorher.
Eine echte Taste bricht ab.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import ctypes
import mmap
import os
import resource
import struct
import sys
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
BERICHT = HIER + "/bench_beide.txt"
FERTIG = "/tmp/dragend_bench_fertig"
STAND = "/tmp/dragend_bench_stand"

ANLAUF = 12.0           # so lange nach dem Start kommt Dragend zur Ruhe
SETZEN = 1.5            # nach dem Umschalten: der Zwilling baut seine Seite
EINZELN = 8             # einzelne Druecke je Durchgang ...
PAUSE = 0.45            # ... mit so viel Ruhe dazwischen
HALTEN = 2.6            # so lange wird die Taste gehalten
ANLAUF_HALTEN = 0.7     # davon zaehlt der Anfang nicht (wird erst schneller)

RING = 512
EINTRAG = "<ddi"
E_GR = struct.calcsize(EINTRAG)
KEY = ("bench", "bench", 0)


def mitte(w):
    w = sorted(w)
    return w[len(w) // 2] if w else None


def spitze(w):
    """90 von 100 liegen darunter"""
    w = sorted(w)
    return w[min(len(w) - 1, len(w) * 9 // 10)] if w else None


def kern():
    return -1


try:
    _k = ctypes.CDLL(None).sched_getcpu
    _k.restype = ctypes.c_int

    def kern():                                          # noqa: F811
        return _k()
except (OSError, AttributeError):
    pass


def cpu_zeit(pid):
    """Verbrauchte Rechenzeit eines Programms in Sekunden"""
    try:
        with open("/proc/%s/stat" % pid) as f:
            felder = f.read().rsplit(")", 1)[1].split()
        return (int(felder[11]) + int(felder[12])) / float(
            os.sysconf("SC_CLK_TCK"))
    except (OSError, ValueError, IndexError):
        return None


def hauptprogramm():
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                if os.readlink("/proc/%s/exe" % d).startswith(
                        HIER + "/MiSTer"):
                    return d
            except OSError:
                pass
    return None


class Abbruch(Exception):
    pass


class Bench(object):
    def __init__(self, klasse_fb, klasse_ein, sagen=lambda t: None,
                 kurz=False):
        self.sagen = sagen
        self.kurz = kurz
        self.z = None               # das zweite Bild, setzt start_mit()
        self.fe = None
        self.pid = os.getpid()
        self.faden = threading.get_ident()
        self.fertig = False
        self.danach = None          # was erst nach dem Messen wieder angeht
        self.plan = None
        self.jetzt = None           # (was, ...) woran gerade gearbeitet wird
        self.bis = 0.0
        self.s = None               # der Schritt, der gerade gezeichnet wird
        self.schritte = None        # wohin er gehoert
        self.daten = {}             # (Ansicht, mit, "einzeln"/"halten") -> []
        self.last = {}              # (Ansicht, mit) -> [Sekunden, wer: Zeit]
        self.reihenfolge = []
        self.hinweise = []
        self.haupt = hauptprogramm()
        self.ring = mmap.mmap(-1, 64 + RING * E_GR)
        self._eingabe(klasse_ein)
        for n in ("flip", "flip_rows", "flip_rechtecke"):
            if hasattr(klasse_fb, n):
                self._ausgabe(klasse_fb, n)

    # -- Haken: ganz innen, alles andere liegt darueber -------------------
    def _eingabe(self, klasse):
        b, echt = self, klasse.read_action

        def read_action(inp, timeout=None):
            if b.fertig or os.getpid() != b.pid \
                    or threading.get_ident() != b.faden:
                return echt(inp, timeout=timeout)
            b.schritt_zu()
            if b.fe is None:
                b.fe = b.suchen(sys._getframe(1))
                if b.fe is None:
                    return echt(inp, timeout=timeout)
                b.plan = b.ablauf(b.fe, inp)
            try:
                return b.weiter(inp, echt, timeout)
            except Exception as e:                       # noqa: BLE001
                b.schluss("abgebrochen: %s" % (
                    e if isinstance(e, Abbruch) else repr(e)))
                return None
        klasse.read_action = read_action

    def _ausgabe(self, klasse, name):
        b, echt = self, getattr(klasse, name)

        def neu(fb, *a, **k):
            r = echt(fb, *a, **k)
            if b.s is not None and os.getpid() == b.pid \
                    and threading.get_ident() == b.faden:
                t = time.monotonic()
                b.s[3] = t
                if b.s[2] is None:
                    b.s[2] = t
            return r
        neu.__name__, neu.__doc__ = name, echt.__doc__
        setattr(klasse, name, neu)

    def start_mit(self, z):
        """Das zweite Bild ist da: mitschreiben, wann es fertig ist."""
        self.z = z
        if z is None:
            return
        b, echt = self, type(z).messen

        def messen(liste, text, dauer):
            if os.getpid() != b.pid and text.startswith("Blaettern: Roehre"):
                t = time.monotonic()
                n = struct.unpack_from("<I", b.ring, 0)[0]
                struct.pack_into(EINTRAG, b.ring, 64 + n % RING * E_GR,
                                 t - dauer, t, kern())
                struct.pack_into("<I", b.ring, 0, n + 1)
                return
            if os.getpid() != b.pid or b.fertig:
                echt(liste, text, dauer)
        type(z).messen = staticmethod(messen)

    @staticmethod
    def suchen(f):
        """Dragends Hauptschleife wartet - und nicht irgendeine Seite."""
        for _ in range(9):
            if f is None:
                return None
            if f.f_code.co_name == "next_action":
                w = f.f_back
                fe = f.f_locals.get("self")
                if w is not None and w.f_code.co_name == "run" \
                        and getattr(fe, "cats", None):
                    return fe
                return None
            f = f.f_back
        return None

    # -- Ein Schritt ---------------------------------------------------------
    def schritt_auf(self):
        u = resource.getrusage(resource.RUSAGE_THREAD)
        self.s = [time.monotonic(), time.thread_time(), None, None,
                  u.ru_minflt, u.ru_nivcsw, kern()]

    def schritt_zu(self):
        s, self.s = self.s, None
        if s is None:
            return
        c, t = time.thread_time(), time.monotonic()
        if s[2] is None or self.schritte is None:
            return                      # nichts gezeichnet
        u = resource.getrusage(resource.RUSAGE_THREAD)
        self.schritte.append({
            "ab": s[0], "bild": (s[2] - s[0]) * 1000,
            "fertig": (s[3] - s[0]) * 1000, "ganz": (t - s[0]) * 1000,
            "cpu": (c - s[1]) * 1000, "seiten": u.ru_minflt - s[4],
            "verdraengt": u.ru_nivcsw - s[5], "kern": s[6]})

    # -- Der Ablauf ------------------------------------------------------------
    def weiter(self, inp, echt, timeout):
        ende = None if timeout is None else time.monotonic() + timeout
        while True:
            t = time.monotonic()
            if self.jetzt is None:
                try:
                    self.jetzt = next(self.plan)
                except StopIteration:
                    self.schluss(None)
                    return None
                was = self.jetzt[0]
                if was == "taste":
                    taste, self.jetzt = self.jetzt[1], None
                    self.schritt_auf()
                    return taste
                self.bis = t + self.jetzt[-1]
                if was == "halten":
                    inp._hold(KEY, self.jetzt[1])
                    self.schritt_auf()
                    return self.jetzt[1]
            halten = self.jetzt[0] == "halten"
            if t >= self.bis:
                if halten:
                    inp.held = None
                self.jetzt = None
                continue
            rest = self.bis - t
            if ende is not None:
                rest = min(rest, max(0.0, ende - t))
            a = echt(inp, timeout=rest)
            if a is not None:
                if halten and inp.held is not None and inp.held[0] == KEY:
                    self.schritt_auf()
                    return a
                raise Abbruch("Taste gedrueckt")
            if ende is not None and time.monotonic() >= ende:
                return None

    def ablauf(self, fe, inp):
        """Liefert, was als naechstes zu tun ist."""
        self.merken(fe)
        self.stand("wartet, bis Dragend zur Ruhe kommt")
        yield "warte", ANLAUF
        welt = type(fe).next_action.__globals__
        seiten = []
        haupt = [fe.aktuelle_ansicht_haupt()] if self.kurz else list(
            welt.get("ANSICHTEN_HAUPT") or ("liste",))
        seiten += [(0, a) for a in haupt]
        ziel = self.groesste(fe)
        if ziel is not None:
            seiten += [(1, a) for a in (
                [None] if self.kurz else welt.get("ANSICHTEN") or ("liste",))]
        for nr, (seite, ansicht) in enumerate(seiten):
            if fe.page != seite:
                # aus der Liste heraus: dort ist "down" genau eine weiter
                fe.ansicht_haupt_setzen("liste")
                fe.cat_i = max(0, ziel - 1)
                yield "taste", "down"
                yield "warte", 0.4
                yield "taste", "ok"
                yield "warte", 1.0
                if fe.page != 1:
                    self.hinweise.append("Die Spieleliste ging nicht auf")
                    return
            if seite == 0:
                if ansicht != fe.ansicht_haupt_setzen(ansicht) \
                        or fe.aktuelle_ansicht_haupt() != ansicht:
                    continue
            elif ansicht is not None:
                fe.ansicht_setzen(ansicht)
                if fe.aktuelle_ansicht() != ansicht:
                    continue
            else:
                ansicht = fe.aktuelle_ansicht()
            name = ("Hauptseite " if seite == 0 else "Spiele ") + ansicht
            self.reihenfolge.append(name)
            self.stand("%d von %d: %s" % (nr + 1, len(seiten), name))
            for runde, mit in enumerate((True, False, True, True, False)):
                for x in self.durchgang(fe, inp, seite, name, mit,
                                        runde > 0):
                    yield x

    def durchgang(self, fe, inp, seite, name, mit, zaehlt):
        z = self.z
        self.schritte = None
        if z is not None:
            if mit:
                z.aus = False
                z.zw_tot = 0
                z.zw_neu = z.sig_neu = z.gedrueckt = True
                z.dirty = time.monotonic()
            else:
                z.zwilling_weg()
                z.aus = True
        elif mit:
            return
        # von derselben Stelle los: eins weiter und mit einem Druck zurueck.
        # In Coverflow, Galerie und Karussell geht es seitwaerts weiter, dort
        # springt "down" eine ganze Seite. Was gilt, weiss Dragend erst nach
        # dem ersten Zeichnen der Ansicht.
        for zurueck, ruhe in (("up", 0.3), (None, SETZEN)):
            seitwaerts = "down" in (getattr(
                inp, "seiten_aktionen", None) or ())
            fe._force_full_redraw = True
            fe.fb.mark_full_redraw()
            if seite == 0:
                fe.cat_i, fe.cat_scroll = 1, 0
            else:
                fe.item_i, fe.scroll = 1, 0
            yield "taste", zurueck or ("left" if seitwaerts else "up")
            yield "warte", ruhe
        weiter = "right" if seitwaerts else "down"
        self.ring_lesen()
        for art in ("einzeln", "halten"):
            liste = []
            if zaehlt:
                self.schritte = liste
            wer = self.wer_rechnet()
            t0 = time.monotonic()
            if art == "einzeln":
                for _ in range(EINZELN):
                    yield "taste", weiter
                    yield "warte", PAUSE
            else:
                yield "halten", weiter, HALTEN
                if zaehlt:
                    self.last_merken((name, mit), wer, time.monotonic() - t0)
                yield "warte", 0.3
            self.schritte = None
            if not zaehlt:
                continue
            if mit:
                if z.aus or z.zw_pid is None:
                    self.hinweise.append(
                        "%s: das zweite Bild lief nicht mit" % name)
                self.roehre_zuordnen(liste)
            if art == "halten":
                ab = t0 + ANLAUF_HALTEN
                liste = [s for s in liste if s["ab"] >= ab]
            for a, b in zip(liste, liste[1:]):
                b["abstand"] = (b["ab"] - a["ab"]) * 1000
            self.daten.setdefault((name, mit, art), []).extend(liste)

    # -- Die Roehre ------------------------------------------------------------
    def ring_lesen(self):
        """Was der Zwilling seit dem letzten Mal gezeigt hat"""
        n = struct.unpack_from("<I", self.ring, 0)[0]
        raus = [struct.unpack_from(EINTRAG, self.ring, 64 + i * E_GR)
                for i in range(min(n, RING))]
        struct.pack_into("<I", self.ring, 0, 0)
        return sorted(raus)

    def roehre_zuordnen(self, liste):
        """Zu jedem Schritt das erste Bild, das ihn (oder einen spaeteren)
        zeigt. Kam es erst mit einem spaeteren, wurde er uebersprungen."""
        bilder = self.ring_lesen()
        for i, s in enumerate(liste):
            danach = liste[i + 1]["ab"] if i + 1 < len(liste) else 1e18
            for geschickt, gezeigt, k in bilder:
                if geschickt >= s["ab"] - 0.0005:
                    s["roehre"] = (gezeigt - s["ab"]) * 1000
                    s["weg"] = geschickt >= danach - 0.0005
                    s["selber_kern"] = k == s["kern"]
                    break

    # -- Wer rechnet wie viel? ---------------------------------------------------
    def wer_rechnet(self):
        return {"Dragend": cpu_zeit(self.pid),
                "Roehre": cpu_zeit(self.z.zw_pid) if self.z is not None
                and self.z.zw_pid else None,
                "Hauptprogramm": cpu_zeit(self.haupt) if self.haupt
                else None}

    def last_merken(self, wohin, vorher, dauer):
        nachher = self.wer_rechnet()
        m = self.last.setdefault(wohin, {"": 0.0})
        m[""] += dauer
        for k, v in nachher.items():
            if v is not None and vorher.get(k) is not None:
                m[k] = m.get(k, 0.0) + v - vorher[k]

    # -- Drumherum ---------------------------------------------------------------
    @staticmethod
    def groesste(fe):
        """Die Kategorie mit den meisten Eintraegen direkt in der Liste"""
        best, n = None, 30
        for i, c in enumerate(fe.cats):
            if isinstance(c[1], dict) and c[2] \
                    and len(c[1].get("items") or ()) > n:
                best, n = i, len(c[1]["items"])
        return best

    def merken(self, fe):
        d = fe.__dict__
        self.vorher = {k: d.get(k) for k in (
            "page", "cat_i", "cat_scroll", "item_i", "scroll",
            "_ansicht_haupt", "_weihnacht_an")}
        self.vorher["nav_path"] = list(d.get("nav_path") or ())
        je = d.get("_ansicht_je_kat")
        self.vorher["_ansicht_je_kat"] = dict(je) if je is not None else None
        # Schnee kostet auch, aber nur im Dezember: ohne ihn vergleichbar
        fe._weihnacht_an = False
        self.welt = type(fe).ansicht_setzen.__globals__
        self.merker = self.welt.get("ansicht_benutzt_merken")
        if self.merker is not None:
            self.welt["ansicht_benutzt_merken"] = lambda *a: None

    def schluss(self, grund):
        self.fertig = True
        self.s = self.schritte = None
        fe, z = self.fe, self.z
        try:
            inp = getattr(fe, "inp", None)
            if inp is not None and inp.held is not None \
                    and inp.held[0] == KEY:
                inp.held = None
            if self.merker is not None:
                self.welt["ansicht_benutzt_merken"] = self.merker
            fe.__dict__.update(self.vorher)
            for n in ("_pgc_fast_key", "_pgi_fast_key", "_raster_fast_key",
                      "_galerie_fast_key", "_kat_raster_fast_key",
                      "_kat_galerie_fast_key", "_kat_wand_fast_key",
                      "_kat_dash_fast_key", "_kat_kar_fast_key"):
                setattr(fe, n, None)
            fe._force_full_redraw = True
            fe.fb.mark_full_redraw()
            fe.draw()
        except Exception as e:                           # noqa: BLE001
            self.sagen("Bench, Aufraeumen: %r" % e)
        if self.danach is not None:
            try:
                self.danach()
            except Exception as e:                       # noqa: BLE001
                self.sagen("Bench, Einblenden: %r" % e)
        if z is not None:
            z.aus = False
            z.zw_tot = 0
            z.zw_neu = z.sig_neu = z.gedrueckt = True
            z.dirty = time.monotonic()
        try:
            text = self.bericht(grund)
            with open(BERICHT + ".neu", "w") as f:
                f.write(text)
            if os.path.exists(BERICHT):
                os.replace(BERICHT, BERICHT[:-4] + "_davor.txt")
            os.replace(BERICHT + ".neu", BERICHT)
        except Exception as e:                           # noqa: BLE001
            self.sagen("Bench, Bericht: %r" % e)
        self.stand("fertig")
        try:
            open(FERTIG, "w").close()
        except OSError:
            pass

    def stand(self, text):
        try:
            with open(STAND, "w") as f:
                f.write(text + "\n")
        except OSError:
            pass

    # -- Der Bericht -------------------------------------------------------------
    def bericht(self, grund):
        z = []
        fb = self.fe.fb
        z.append("DRAGEND-OSD-BENCH: HDMI UND ROEHRE ZUGLEICH")
        z.append("")
        z.append("%s, Dragend Build %s, HDMI %dx%d"
                 % (time.strftime("%d.%m.%Y %H:%M"), self.build(),
                    fb.width, fb.height))
        z.append("Alle Zeiten in Millisekunden ab dem Tastendruck: Mitte, "
                 "in Klammern:")
        z.append("90 von 100 Schritten sind schneller. Ohne Schnee gemessen.")
        if grund:
            z.append("NICHT VOLLSTAENDIG, " + grund)
        for h in sorted(set(self.hinweise)):
            z.append("HINWEIS: " + h)
        for name in self.reihenfolge:
            if not any(k[0] == name for k in self.daten):
                continue
            z.append("")
            z.append("%-38s %13s %13s %8s" % (
                name.upper(), "nur HDMI", "HDMI+Roehre", "mehr"))
            for art, titel in (("einzeln", "Einzelner Druck"),
                               ("halten", "Taste gehalten")):
                o = self.daten.get((name, False, art), [])
                m = self.daten.get((name, True, art), [])
                if not o and not m:
                    continue
                z.append("  %s (%d und %d Schritte)" % (titel, len(o),
                                                        len(m)))
                z.append(self.zeile("Bild auf HDMI", o, m, "bild"))
                if art == "halten":
                    z.append(self.zeile("alles fertig", o, m, "ganz"))
                    a, b = (mitte([s["abstand"] for s in l
                                   if "abstand" in s]) for l in (o, m))
                    if a and b:
                        z.append("    %-34s %8.1f      %8.1f      %+5.1f" % (
                            "Schritte je Sekunde", 1000 / a, 1000 / b,
                            1000 / b - 1000 / a))
                z.append(self.zeile("davon Rechenzeit", o, m, "cpu"))
                z.append(self.zeile("Rest (belegt, Bildwechsel)",
                                    *[[dict(s, rest=s["ganz"] - s["cpu"])
                                       for s in l] for l in (o, m)], "rest"))
                z.append(self.zeile("neue Speicherseiten", o, m,
                                    "seiten", "%.0f"))
                r = [s for s in m if "roehre" in s]
                if r:
                    z.append(self.zeile("Bild auf der Roehre", [], r,
                                        "roehre"))
                    z.append("    %-34s %8s      %7.0f %%" % (
                        "auf der Roehre uebersprungen", "",
                        100.0 * sum(s["weg"] for s in r) / len(r)))
                    z.append("    %-34s %8s      %7.0f %%" % (
                        "beide auf demselben Kern", "",
                        100.0 * sum(s["selber_kern"] for s in r) / len(r)))
            lo, lm = (self.last.get((name, x)) for x in (False, True))
            for wer in ("Dragend", "Roehre", "Hauptprogramm"):
                w = [100.0 * l[wer] / l[""] if l and wer in l and l[""]
                     else None for l in (lo, lm)]
                if w[0] is None and w[1] is None:
                    continue
                z.append("  %-36s %8s      %8s" % (
                    "Prozessor beim Halten: " + wer,
                    *("" if x is None else "%.0f %%" % x for x in w)))
        z.append("")
        z.append(self.gesamt())
        return "\n".join(z) + "\n"

    @staticmethod
    def zeile(titel, o, m, was, form="%.1f"):
        a, b = [s[was] for s in o], [s[was] for s in m]
        teile = []
        for w in (a, b):
            teile.append("%s (%s)" % (form % mitte(w), "%.0f" % spitze(w))
                         if w else "")
        mehr = "%+.1f" % (mitte(b) - mitte(a)) if a and b else ""
        return "    %-34s %13s %13s %8s" % (titel, teile[0], teile[1], mehr)

    def gesamt(self):
        """Ein Satz zum Mitnehmen"""
        v = []
        for name in self.reihenfolge:
            a, b = (mitte([s["ganz"] for s in self.daten.get(
                (name, x, "halten"), [])]) for x in (False, True))
            if a and b:
                v.append(b / a)
        if not v:
            return "Kein Vergleich moeglich."
        return ("ZUSAMMEN: Beim Halten braucht ein Schritt mit Roehre das "
                "%.2ffache\n(Mitte ueber %d Ansichten, von %.2f bis %.2f)."
                % (mitte(v), len(v), min(v), max(v)))

    @staticmethod
    def build():
        try:
            import json
            with open("/media/fat/frontend/LATEST_BUILD.json") as f:
                return json.load(f)["build_id"].rsplit("-", 1)[1]
        except Exception:                                # noqa: BLE001
            return "?"
