# -*- coding: utf-8 -*-
"""Speicherplatz-Uebersicht (Build 369).

VORSCHLAG, VOM NUTZER GEWAEHLT: "Wie viel auf SD, USB und NAS frei ist
und wie viel jedes System belegt. Dann merkst du frueh, wenn die Karte
voll laeuft."

ZWEI TEILE, zwei Kosten:
  * DIE LAUFWERKE (laufwerke()) - ein statvfs() je Laufwerk, sofort da.
  * DIE SYSTEME (Zaehler) - jede Datei unter games/<System>/ auf jeder
    Wurzel. Bei einer grossen Sammlung, und erst recht auf dem Netz, sind
    das Sekunden bis Minuten. Deshalb in einem eigenen Faden, der
    Bildschirm zeigt, was schon gezaehlt ist, und wer zurueckgeht, haelt
    ihn an. Gezaehlt wird nur gelesen, nie geschrieben.

Nur Standardbibliothek; Python 3.9.
"""
import os
import threading

import fe.spielstaende as SPST

MISTER = "/media/fat"
# Ab wann ein Laufwerk als "fast voll" gilt (frei / gesamt).
KNAPP = 0.10


def _statvfs(pfad):
    try:
        st = os.statvfs(pfad)
    except OSError:
        return None
    gesamt = st.f_blocks * st.f_frsize
    frei = st.f_bavail * st.f_frsize
    if gesamt <= 0:
        return None
    return gesamt, frei


def laufwerke(mounts=None, statvfs=None):
    """[(Name, Pfad, Art, gesamt, frei)] - die Karte zuerst, dann USB,
    dann Netz. Art "sd", "usb" oder "netz"."""
    statvfs = statvfs or _statvfs
    raus = []
    k = statvfs(MISTER)
    if k:
        raus.append(("SD", MISTER, "sd", k[0], k[1]))
    for pfad, art in SPST.ziele(mounts):
        w = statvfs(pfad)
        if w:
            raus.append((os.path.basename(pfad.rstrip("/")) or pfad, pfad,
                         art, w[0], w[1]))
    return raus


def knapp(gesamt, frei):
    return gesamt > 0 and frei / float(gesamt) < KNAPP


def menge(b):
    """Bytes lesbar: 1,4 GB / 830 MB / 12 KB."""
    b = float(b or 0)
    for einheit, teiler in (("TB", 1024.0 ** 4), ("GB", 1024.0 ** 3),
                            ("MB", 1024.0 ** 2), ("KB", 1024.0)):
        if b >= teiler:
            wert = b / teiler
            text = ("%.1f" % wert) if wert < 100 else ("%.0f" % wert)
            return text.replace(".", ",") + " " + einheit
    return "%d B" % int(b)


def ort_fuer(pfad, mounts=None):
    """Auf welchem Laufwerk liegt pfad? Ueber den laengsten passenden
    Einhaengepunkt: "SD" fuer die Karte, sonst dessen Name (usb0, cifs).
    Ein NAS unter /media/fat/cifs ist damit NICHT die Karte."""
    mounts = SPST._mounts() if mounts is None else mounts
    best = ""
    for punkt, _typ in mounts:
        p = punkt.rstrip("/") or "/"
        if (pfad == p or pfad.startswith(p.rstrip("/") + "/")) \
                and len(p) > len(best):
            best = p
    if best in ("", "/", MISTER):
        return "SD"
    return os.path.basename(best) or best


def spiele_wurzeln(basen=None, mounts=None):
    """[(Ort, games-Ordner)] - wo Spiele liegen (Karte, USB, Netz)."""
    if basen is None:
        try:
            import fe.paths as P
            basen = list(P.GAMES_BASES)
        except Exception:                                # noqa: BLE001
            basen = [os.path.join(MISTER, "games")]
    mounts = SPST._mounts() if mounts is None else mounts
    raus = []
    for b in basen:
        if os.path.isdir(b):
            raus.append((ort_fuer(b, mounts), b))
    return raus


class Zaehler(object):
    """Zaehlt im Hintergrund, wie viel jedes System belegt.

    ergebnis: {System: {"bytes": n, "dateien": n, "orte": set()}}
    fertig:   threading.Event
    stand:    (gezaehlte Ordner, alle Ordner)"""

    def __init__(self, wurzeln=None, extra=None):
        self.wurzeln = spiele_wurzeln() if wurzeln is None else wurzeln
        # Dazu, was keine Spiele sind, aber Platz braucht.
        self.extra = ([("SD", os.path.join(MISTER, q), "(" + q + ")")
                       for q in SPST.QUELLEN] if extra is None else extra)
        self.ergebnis = {}
        self.fertig = threading.Event()
        self.stopp = threading.Event()
        self.stand = (0, 0)
        self._sperre = threading.Lock()

    def starten(self):
        threading.Thread(target=self.lauf, name="speicherplatz",
                         daemon=True).start()
        return self

    def anhalten(self):
        self.stopp.set()

    def _ordner_groesse(self, wurzel):
        n_bytes = n_dateien = 0
        for ordner, unter, dateien in os.walk(wurzel):
            if self.stopp.is_set():
                break
            for d in dateien:
                try:
                    st = os.lstat(os.path.join(ordner, d))
                except OSError:
                    continue
                n_bytes += st.st_size
                n_dateien += 1
        return n_bytes, n_dateien

    def lauf(self):
        try:
            auftraege = []
            for ort, wurzel in self.wurzeln:
                try:
                    namen = sorted(os.listdir(wurzel))
                except OSError:
                    continue
                for n in namen:
                    p = os.path.join(wurzel, n)
                    if os.path.isdir(p) and not n.startswith("."):
                        auftraege.append((ort, p, n))
            for ort, p, name in self.extra:
                if os.path.isdir(p):
                    auftraege.append((ort, p, name))
            self.stand = (0, len(auftraege))
            for i, (ort, p, name) in enumerate(auftraege):
                if self.stopp.is_set():
                    break
                b, d = self._ordner_groesse(p)
                with self._sperre:
                    e = self.ergebnis.setdefault(
                        name, {"bytes": 0, "dateien": 0, "orte": set()})
                    e["bytes"] += b
                    e["dateien"] += d
                    e["orte"].add(ort)
                self.stand = (i + 1, len(auftraege))
        finally:
            self.fertig.set()

    def sortiert(self):
        """[(System, bytes, dateien, orte)] - groesste zuerst."""
        with self._sperre:
            daten = [(n, e["bytes"], e["dateien"], sorted(e["orte"]))
                     for n, e in self.ergebnis.items()]
        daten.sort(key=lambda x: (-x[1], x[0].lower()))
        return daten
