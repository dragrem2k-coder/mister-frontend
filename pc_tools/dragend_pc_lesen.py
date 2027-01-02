#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.2: die Seite "Anleitungen & Tests".

Links waehlt man System und Spiel. Die Anleitung holt der PC vom MiSTer und
oeffnet sie mit dem eigenen PDF-Programm. Die Heft-Tests oeffnen sich bei
kultboy.com im Browser: Programme weist die Seite ab, Menschen nicht.

Die Liste kommt von fe/pc_lesen.py am MiSTer (ab Build 480).
App in dragend_pc.py erbt von Lesen.
"""
import os
import re
import subprocess
import sys
import tempfile
import time
import webbrowser

import dragend_pc_linux as LINUX                         # noqa: E402
import dragend_pc_netz as NETZ

AB_BUILD = 480
KULTBOY = "https://www.kultboy.com/"
ARTEN = {"pdf": ".pdf", "txt": ".txt", "md": ".txt"}
BEHALTEN = 7 * 86400             # so lange (s) bleibt eine Anleitung am PC

TEXTE = {
    "de": {
        "n_lesen": "Anleitungen & Tests",
        "le_sub": "Spielanleitungen von deinem MiSTer und Tests aus alten "
        "Heften bei kultboy.com.",
        "le_erst": "Erst unten links mit dem MiSTer verbinden.",
        "le_build": "Dafür braucht der MiSTer Dragend ab Build 480. Update am "
        "MiSTer: System → Start & Updates.",
        "le_suchen": "Spiel suchen", "le_nur": "Nur mit Anleitung",
        "le_spiel": "Spiel", "le_anleitung": "Anleitung",
        "le_oeffnen": "Anleitung öffnen",
        "le_kultboy": "Heft-Tests im Browser",
        "le_laedt": "Lade …",
        "le_zahl": "%d Spiele, %d mit Anleitung",
        "le_keine_docs": "Für dieses System liegen keine Anleitungen auf dem "
        "MiSTer. Sie gehören nach docs/<System> auf der SD-Karte, die Datei "
        "heißt wie das Spiel.",
        "le_holt": "Hole die Anleitung … %d %%",
        "le_offen": "Geöffnet: %s",
        "le_ging_nicht": "Das ging nicht: %s",
        "le_kein_programm": "Kein Programm für %s gefunden. Die Datei liegt "
        "hier: %s",
        "le_kb": "Im Browser geöffnet: %s"},
    "en": {
        "n_lesen": "Manuals & reviews",
        "le_sub": "Game manuals from your MiSTer and reviews from old German "
        "magazines at kultboy.com.",
        "le_erst": "First connect to the MiSTer at the bottom left.",
        "le_build": "This needs Dragend build 480 or later on the MiSTer. "
        "Update there: System → Start & updates.",
        "le_suchen": "Search game", "le_nur": "Only with manual",
        "le_spiel": "Game", "le_anleitung": "Manual",
        "le_oeffnen": "Open manual",
        "le_kultboy": "Magazine reviews in the browser",
        "le_laedt": "Loading …",
        "le_zahl": "%d games, %d with a manual",
        "le_keine_docs": "There are no manuals for this system on the MiSTer. "
        "They belong in docs/<system> on the SD card, named like the game.",
        "le_holt": "Fetching the manual … %d %%",
        "le_offen": "Opened: %s",
        "le_ging_nicht": "That did not work: %s",
        "le_kein_programm": "No program found for %s. The file is here: %s",
        "le_kb": "Opened in the browser: %s"}}


# ------------------------------------------------------------ Regeln
def dateiname(name, art):
    """Ein Name, den Windows annimmt. art kommt vom MiSTer, erlaubt ist nur,
    was in ARTEN steht: Geoeffnet wird nie etwas Ausfuehrbares."""
    if art not in ARTEN:
        raise ValueError(art)
    n = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(name)).strip(" .")[:120]
    return "Dragend " + (n or "Anleitung") + ARTEN[art]


def gefiltert(liste, suche="", nur=False):
    w = suche.strip().lower().split()
    return [x for x in liste if (x[2] or not nur)
            and all(y in x[1].lower() for y in w)]


def aufraeumen(ordner, jetzt=None):
    """Eigene, aeltere Anleitungen loeschen. Der Ordner gehoert nur uns."""
    grenze = (jetzt or time.time()) - BEHALTEN
    try:
        for n in os.listdir(ordner):
            p = os.path.join(ordner, n)
            if n.startswith("Dragend ") and os.path.getmtime(p) < grenze:
                os.remove(p)
    except OSError:
        pass                         # noch offen: beim naechsten Mal


def holen(klient, sk, name, ordner, fortschritt=None):
    """Die Anleitung nach ordner legen. -> Pfad"""
    a = klient.spiel_lesen(sk, name)["anleitung"]
    if not a:
        raise ValueError("nicht da")
    ziel = os.path.join(ordner, dateiname("%s (%s)" % (name, sk), a["art"]))
    if os.path.isfile(ziel) and os.path.getsize(ziel) == a["groesse"]:
        return ziel
    os.makedirs(ordner, exist_ok=True)
    tmp, n = ziel + ".tmp", 0
    with open(tmp, "wb") as f:
        while n < a["groesse"]:
            daten = klient.anleitung_teil(sk, name, n)
            if not daten:
                break
            f.write(daten)
            n += len(daten)
            if fortschritt:
                fortschritt(min(100, n * 100 // a["groesse"]))
    if n != a["groesse"]:
        os.remove(tmp)
        raise ValueError("%d / %d" % (n, a["groesse"]))
    os.replace(tmp, ziel)
    return ziel


def oeffnen(pfad):
    if sys.platform == "win32":
        os.startfile(pfad)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin"
                          else "xdg-open", pfad], env=LINUX.umgebung())


# --------------------------------------------------------- Oberflaeche
class Lesen(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}

    def lesen_anfang(self):
        self.le_ordner = os.path.join(tempfile.gettempdir(),
                                      "Dragend-PC-Anleitungen")
        self.le_alle = None          # die Liste des Systems
        self.le_an = None
        self.le_gezeigt = []
        self.le_holt = False

    def _seite_lesen(self, s):
        ctk, t, F = self.ctk, self.t, self.F
        self._seitenkopf(s, t["n_lesen"], t["le_sub"])
        k = self._karte(s)
        k.pack(fill="both", expand=True)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=12, pady=(12, 8))
        self.le_sys = self._menue(z, self._le_system_neu, breite=220)
        self.le_sys.pack(side="left")
        self.le_suche = ctk.CTkEntry(
            z, placeholder_text=t["le_suchen"], height=30, width=120,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        self.le_suche.pack(side="left", fill="x", expand=True, padx=10)
        self.le_suche.bind("<KeyRelease>", lambda _e: self.le_zeigen())
        self.le_nur = self.tk.BooleanVar(
            value=bool(self.einst.get("le_nur")))
        ctk.CTkCheckBox(
            z, text=t["le_nur"], variable=self.le_nur,
            command=self._le_nur_neu, checkbox_width=20, checkbox_height=20,
            fg_color=F["akzent"], border_color=F["rand"],
            hover_color=F["auswahl"], text_color=F["text"],
            font=self._schrift(13)).pack(side="right")
        self._knopf(z, t["ld_knopf"], lambda: self.ld_fenster(
            self.le_sys, (self._le_wahl() or [None])[0]), width=120).pack(
                side="right", padx=(0, 10))
        # unten zuerst: In einem kleinen Fenster schrumpft die Liste
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=12, pady=(8, 12))
        self.le_k_auf = self._knopf(z, t["le_oeffnen"], self.le_oeffnen,
                                    True, width=170)
        self.le_k_auf.pack(side="left")
        self.le_k_kb = self._knopf(z, t["le_kultboy"], self.le_kultboy,
                                   width=200)
        self.le_k_kb.pack(side="left", padx=10)
        self.me_leiste(z, "lesen", lambda: self._le_holen(True)).pack(
            side="right")
        self.le_info = self._label(k, "", 12, farbe=F["leise"], anchor="w",
                                   justify="left")
        self.le_info.pack(side="bottom", fill="x", padx=12)
        r, self.le_baum = self._baum(k, (
            ("spiel", t["le_spiel"], 500, True),
            ("art", t["le_anleitung"], 110, False)))
        r.pack(fill="both", expand=True, padx=12)
        # Breite von der Liste: Am Text selbst loeste es sich endlos aus
        self.le_baum.bind("<Configure>", lambda e: self.le_info.configure(
            wraplength=max(200, int(e.width / self.ctk.ScalingTracker
                                    .get_widget_scaling(self.le_info)))))
        self.le_baum.bind("<<TreeviewSelect>>", lambda _e: self._le_knoepfe())
        self.le_baum.bind("<Double-1>", lambda _e: self._le_doppelt())
        self.le_baum.bind("<Return>", lambda _e: self._le_doppelt())
        self._le_knoepfe()

    # ------------------------------------------------------- Laden
    def le_laden(self):
        """Beim Oeffnen der Seite."""
        t = self.t
        host = self.klient.host if self.klient is not None else None
        if host is None or self.mister_build < AB_BUILD:
            self.le_an = self.le_alle = None
            self.le_info.configure(text=t["le_erst" if host is None
                                          else "le_build"])
            self.le_zeigen(False)
            return
        namen = [s["name"] for s in self.systeme if s.get("ordner")]
        self.le_sys.configure(values=namen or [""])
        if self.le_sys.get() not in namen:
            n = self.einst.get("le_sys")
            self.le_sys.set(n if n in namen else (namen or [""])[0])
        self._le_system_neu(False)

    def _le_system_neu(self, merken=True):
        s = self._sys(self.le_sys)
        self.le_an = s["key"] if s else None
        if s is None or self.klient is None:
            self.le_zeigen()
            return
        if merken:
            self.einst["le_sys"] = s["name"]
            self.einst_sichern()
        if not self._le_holen():
            self.le_alle = None
            self.le_info.configure(text=self.t["le_laedt"])
            self.le_zeigen(False)

    def _le_holen(self, neu=False):
        def fertig(liste):
            self.le_alle = liste
            self.le_zeigen()
        return self.me_laden("lesen", self.le_sys, fertig, neu,
                             self._le_fehler)

    def _le_fehler(self, e):
        if isinstance(e, (NETZ.PinNoetig, NETZ.Gesperrt)):
            self._fehler_zeigen(e)
        self.le_info.configure(text=self.t["le_ging_nicht"] % e)

    def _le_nur_neu(self):
        self.einst["le_nur"] = bool(self.le_nur.get())
        self.einst_sichern()
        self.le_zeigen()

    # ------------------------------------------------------ Anzeige
    def le_zeigen(self, text=True):
        b, alle = self.le_baum, self.le_alle
        b.delete(*b.get_children())
        self.le_gezeigt = gefiltert(alle or (), self.le_suche.get(),
                                    self.le_nur.get())
        for i, x in enumerate(self.le_gezeigt):
            b.insert("", "end", iid=str(i), values=(x[1], x[2].upper()),
                     tags=() if x[2] else ("leise",))
        if text and alle is not None:
            mit = sum(1 for x in alle if x[2])
            self.le_info.configure(
                text=self.t["le_zahl"] % (len(alle), mit) if mit or not alle
                else self.t["le_keine_docs"])
        self._le_knoepfe()

    def _le_wahl(self):
        w = self.le_baum.selection()
        return self.le_gezeigt[int(w[0])] if w else None

    def _le_knoepfe(self):
        x = self._le_wahl()
        self.le_k_auf.configure(state="normal" if x and x[2]
                                and not self.le_holt else "disabled")
        self.le_k_kb.configure(state="normal" if x else "disabled")

    def _le_doppelt(self):
        x = self._le_wahl()
        if x and x[2]:
            self.le_oeffnen()
        elif x:
            self.le_kultboy()

    # ------------------------------------------------------- Knoepfe
    def le_oeffnen(self):
        x = self._le_wahl()
        if not x or not x[2] or self.le_holt or self.klient is None:
            return
        klient, sk, ordner = self.klient, self.le_an, self.le_ordner
        self.le_holt = True
        self._le_knoepfe()
        self.le_info.configure(text=self.t["le_holt"] % 0)

        def stand(n):
            self._post.put((lambda p: self.le_info.configure(
                text=self.t["le_holt"] % p), n))

        def arbeit():
            aufraeumen(ordner)
            return holen(klient, sk, x[0], ordner, stand)

        def fertig(pfad):
            self.le_holt = False
            self._le_knoepfe()
            text = self.t["le_offen"] % x[1]
            try:
                oeffnen(pfad)
            except OSError:
                text = self.t["le_kein_programm"] % (x[2].upper(), pfad)
            self.le_info.configure(text=text)

        def fehler(e):
            self.le_holt = False
            self._le_knoepfe()
            if str(e) in ("nicht da", "nicht erlaubt"):
                self.me_fehler(e, lambda: self._le_holen(True))
            else:
                self._le_fehler(e)
        self.hintergrund(arbeit, fertig, fehler)

    def le_kultboy(self):
        x = self._le_wahl()
        if not x or self.klient is None:
            return
        klient, sk = self.klient, self.le_an

        def fertig(d):
            url = str(d.get("kultboy") or "")
            if url.startswith(KULTBOY):
                webbrowser.open(url)
                self.le_info.configure(text=self.t["le_kb"] % x[1])
        self.hintergrund(lambda: klient.spiel_lesen(sk, x[0]), fertig,
                         self._le_fehler)
