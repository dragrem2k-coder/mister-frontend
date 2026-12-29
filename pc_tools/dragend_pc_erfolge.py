#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.2: die Seite "Erfolge" (RetroAchievements).

Links alle Spiele mit Fortschritt, rechts die Erfolge des gewaehlten Spiels:
alle, geschafft oder nicht geschafft, umschaltbar zwischen Softcore und
Hardcore. Die Daten liefert der MiSTer (fe/pc_erfolge.py, ab Build 480), der
RA-Zugang bleibt dort.

Icons kommen aus dem Ordner neben den Einstellungen, sonst vom MiSTer, sonst
von RetroAchievements selbst (oeffentliche Bilder, ohne Zugang).
App in dragend_pc.py erbt von Erfolge.
"""
import http.client
import os
import queue
import re
import threading
import time
import webbrowser
from datetime import datetime, timezone

import dragend_kern as KERN
import dragend_pc_netz as NETZ

AB_BUILD = 480
BILDER = "media.retroachievements.org"
SEITE = "https://retroachievements.org/game/%d"
BILD_MAX = 2 * 1024 * 1024
ICON, KOPF = 40, 56              # Kantenlaenge in Punkten
NAME = re.compile(r"[A-Za-z0-9]{1,16}")
WEG = re.compile(r"/Images/([A-Za-z0-9]{1,16})\.png")
ZEIGEN = ("alle", "da", "offen")
SORTEN = ("zeit", "titel", "prozent", "system")
GOLD = "#f5c542"

TEXTE = {
    "de": {
        "n_erfolge": "Erfolge",
        "er_sub": "Deine RetroAchievements: jedes Spiel, jeder Erfolg.",
        "er_erst": "Erst unten links mit dem MiSTer verbinden.",
        "er_build": "Dafür braucht der MiSTer Dragend ab Build 480. Update am "
        "MiSTer: System → Start & Updates.",
        "er_zugang": "Am MiSTer ist noch kein RetroAchievements-Zugang "
        "hinterlegt. Einrichten: System → RetroAchievements.",
        "er_aus": "RetroAchievements ist am MiSTer ausgeschaltet. Einschalten: "
        "System → RetroAchievements.",
        "er_laedt": "Lade …",
        "er_leer": "Noch kein Spiel mit RetroAchievements gespielt.",
        "er_nichts": "RetroAchievements antwortet gerade nicht. Bitte später "
        "noch einmal.",
        "er_alt": "RetroAchievements antwortet nicht. Zu sehen ist der letzte "
        "Stand.",
        "er_profil": "%s Punkte Hardcore  ·  %s Softcore  ·  Rang %s  ·  "
        "%d Spiele",
        "er_sc": "Softcore", "er_hc": "Hardcore",
        "er_neu": "Neu laden", "er_seite": "Im Browser ansehen",
        "er_suchen": "Spiel suchen",
        "er_s_zeit": "Zuletzt gespielt", "er_s_titel": "Name",
        "er_s_prozent": "Fortschritt", "er_s_system": "System",
        "er_z_alle": "Alle %d", "er_z_da": "Geschafft %d",
        "er_z_offen": "Nicht geschafft %d",
        "er_von": "%d von %d", "er_kopf": "%s  ·  %d von %d  ·  %d von %d "
        "Punkten",
        "er_punkte": "%d P.", "er_offen": "offen",
        "er_nur_sc": "In Softcore geschafft",
        "er_a_mastered": "gemeistert", "er_a_completed": "komplett",
        "er_a_beaten-hardcore": "durchgespielt",
        "er_a_beaten-softcore": "durchgespielt",
        "er_nix_da": "Hier noch nichts geschafft.",
        "er_nix_offen": "Alles geschafft!",
        "er_waehlen": "Links ein Spiel wählen."},
    "en": {
        "n_erfolge": "Achievements",
        "er_sub": "Your RetroAchievements: every game, every achievement.",
        "er_erst": "First connect to the MiSTer at the bottom left.",
        "er_build": "This needs Dragend build 480 or later on the MiSTer. "
        "Update there: System → Start & updates.",
        "er_zugang": "There is no RetroAchievements account on the MiSTer yet. "
        "Set it up: System → RetroAchievements.",
        "er_aus": "RetroAchievements is switched off on the MiSTer. Switch it "
        "on: System → RetroAchievements.",
        "er_laedt": "Loading …",
        "er_leer": "No game played with RetroAchievements yet.",
        "er_nichts": "RetroAchievements does not answer right now. Please try "
        "again later.",
        "er_alt": "RetroAchievements does not answer. This is the last known "
        "state.",
        "er_profil": "%s points hardcore  ·  %s softcore  ·  rank %s  ·  "
        "%d games",
        "er_sc": "Softcore", "er_hc": "Hardcore",
        "er_neu": "Reload", "er_seite": "Open in the browser",
        "er_suchen": "Search game",
        "er_s_zeit": "Last played", "er_s_titel": "Name",
        "er_s_prozent": "Progress", "er_s_system": "System",
        "er_z_alle": "All %d", "er_z_da": "Unlocked %d",
        "er_z_offen": "Locked %d",
        "er_von": "%d of %d", "er_kopf": "%s  ·  %d of %d  ·  %d of %d points",
        "er_punkte": "%d pts", "er_offen": "locked",
        "er_nur_sc": "Unlocked in softcore",
        "er_a_mastered": "mastered", "er_a_completed": "completed",
        "er_a_beaten-hardcore": "beaten",
        "er_a_beaten-softcore": "beaten",
        "er_nix_da": "Nothing unlocked here yet.",
        "er_nix_offen": "Everything unlocked!",
        "er_waehlen": "Choose a game on the left."}}


# ------------------------------------------------------------ Regeln
def geschafft(z, hc):
    """z: [Titel, Text, Punkte, Icon, frei, Datum, Hardcore]. In Softcore
    zaehlt alles, in Hardcore nur Hardcore."""
    return bool(z[6] if hc else z[4])


def auswahl(zeilen, hc, zeigen):
    if zeigen == "alle":
        return list(zeilen)
    return [z for z in zeilen if geschafft(z, hc) == (zeigen == "da")]


def punkte(zeilen, hc):
    """(Punkte geschafft, Punkte gesamt)"""
    return (sum(z[2] for z in zeilen if geschafft(z, hc)),
            sum(z[2] for z in zeilen))


def prozent(da, gesamt):
    """100 nur, wenn wirklich alles geschafft ist."""
    if gesamt <= 0 or da <= 0:
        return 0
    return 100 if da >= gesamt else max(1, min(99, da * 100 // gesamt))


def spiele_sortiert(spiele, sorte, hc, suche=""):
    w = suche.strip().lower().split()
    liste = [s for s in spiele if all(
        x in (s["titel"] + " " + s["system"]).lower() for x in w)]
    liste.sort(key=lambda s: s["titel"].lower())
    if sorte == "zeit":
        liste.sort(key=lambda s: s["zeit"], reverse=True)
    elif sorte == "prozent":
        liste.sort(key=lambda s: s["hc" if hc else "sc"] / float(s["max"]),
                   reverse=True)
    elif sorte == "system":
        liste.sort(key=lambda s: s["system"].lower())
    return liste


def datum(utc, sprache):
    """RA nennt die Zeit in UTC, hier zaehlt der Tag am PC."""
    try:
        d = datetime.strptime(str(utc)[:19].replace("T", " "),
                              "%Y-%m-%d %H:%M:%S").replace(
                                  tzinfo=timezone.utc).astimezone()
    except ValueError:
        return ""
    return d.strftime("%d.%m.%Y" if sprache == "de" else "%Y-%m-%d")


def zahl(n, sprache):
    if not isinstance(n, int):
        return "–"
    return "{:,}".format(n).replace(",", "." if sprache == "de" else ",")


# ------------------------------------------------------------- Icons
class Icons(object):
    """PNG-Bytes zu einem Namen. "x12345" ist ein Erfolg, "b064828" das Bild
    eines Spiels. Ein Fehler kostet nur dieses eine Bild."""

    def __init__(self, ordner):
        self.ordner = ordner
        self._netz = None

    def _pfad(self, name):
        return os.path.join(self.ordner, name + ".png")

    def holen(self, name, klient):
        if not NAME.fullmatch(name[1:]) or name[0] not in "xb":
            return None
        try:
            with open(self._pfad(name), "rb") as f:
                return f.read(BILD_MAX)
        except OSError:
            pass
        daten = None
        if name[0] == "x" and klient is not None:
            try:
                daten = klient.ra_symbol(name[1:])
            except NETZ.Fehler:
                daten = None
        if daten is None:
            daten = self._von_ra(name)
        if daten is None or not daten.startswith(b"\x89PNG"):
            return None
        try:
            os.makedirs(self.ordner, exist_ok=True)
            tmp = self._pfad(name) + ".tmp"
            with open(tmp, "wb") as f:
                f.write(daten)
            os.replace(tmp, self._pfad(name))
        except OSError:
            pass
        return daten

    def _von_ra(self, name):
        weg = ("/Badge/%s.png" if name[0] == "x" else "/Images/%s.png") \
            % name[1:]
        for _ in (0, 1):
            try:
                if self._netz is None:
                    self._netz = http.client.HTTPSConnection(BILDER,
                                                             timeout=8)
                self._netz.request("GET", weg,
                                   headers={"User-Agent": "Dragend-PC"})
                r = self._netz.getresponse()
                daten = r.read(BILD_MAX)
                if r.status != 200:
                    self.zu()
                    return None
                return daten
            except (OSError, http.client.HTTPException):
                self.zu()
        return None

    def zu(self):
        if self._netz is not None:
            self._netz.close()
            self._netz = None


def bilder_machen(daten, kante):
    """(farbig, grau) als Pillow-Bilder."""
    from PIL import Image, ImageEnhance
    b = KERN.bild_oeffnen(daten).convert("RGB").resize(
        (kante, kante), Image.LANCZOS)
    g = ImageEnhance.Brightness(b.convert("L").convert("RGB")).enhance(0.5)
    return b, g


# --------------------------------------------------------- Oberflaeche
class Liste(object):
    """Eine gezeichnete Liste: viele Zeilen mit Balken und Bildern in einer
    einzigen Flaeche. Einzelne Bausteine je Zeile waeren zu traege."""

    def __init__(self, app, eltern, malen, taste=None):
        tk, self.app, self.F = app.tk, app, app.F
        self.malen, self.taste = malen, taste
        self.k = app.ctk.ScalingTracker.get_widget_scaling(eltern)
        r = tk.Frame(eltern, bg=self.F["karte"])
        self.rahmen = r
        self.c = tk.Canvas(r, bg=self.F["karte"], highlightthickness=0,
                           width=10, height=10, takefocus=bool(taste))
        b = app.ctk.CTkScrollbar(r, command=self.c.yview,
                                 button_color=self.F["rand"],
                                 button_hover_color=self.F["auswahl"])
        self.c.configure(yscrollcommand=b.set)
        b.pack(side="right", fill="y")
        self.c.pack(side="left", fill="both", expand=True)
        self.breite, self._uhr = 0, None
        self._schriften = {}
        self.c.bind("<Configure>", self._groesse)
        self.c.bind("<MouseWheel>", lambda e: self._rollen(
            -1 if e.delta > 0 else 1))
        self.c.bind("<Button-4>", lambda _e: self._rollen(-1))
        self.c.bind("<Button-5>", lambda _e: self._rollen(1))
        if taste:
            for n, wert in (("<Up>", -1), ("<Down>", 1), ("<Prior>", -8),
                            ("<Next>", 8)):
                self.c.bind(n, lambda _e, w=wert: (taste(w), "break")[1])

    def _rollen(self, richtung):
        if self.c.yview() != (0.0, 1.0):
            self.c.yview_scroll(richtung * 3, "units")
        return "break"

    def _groesse(self, e):
        if e.width == self.breite:
            return
        self.breite = e.width
        if self._uhr:
            self.c.after_cancel(self._uhr)
        self._uhr = self.c.after(60, self.neu)

    def p(self, n):
        return int(round(n * self.k))

    def schrift(self, groesse, fett=False):
        s = self._schriften.get((groesse, fett))
        if s is None:
            from tkinter import font
            s = self._schriften[(groesse, fett)] = font.Font(
                root=self.c, family=self.app._schrift(12).cget("family"),
                size=-self.p(groesse), weight="bold" if fett else "normal")
        return s

    def kurz(self, text, breite, schrift):
        if schrift.measure(text) <= breite:
            return text
        a, z = 0, len(text)
        while a < z:
            m = (a + z + 1) // 2
            if schrift.measure(text[:m].rstrip() + "…") <= breite:
                a = m
            else:
                z = m - 1
        return text[:a].rstrip() + "…"

    def neu(self, oben=False):
        self._uhr = None
        self.c.delete("all")
        hoehe = self.malen(self) if self.breite > 40 else 0
        self.c.configure(scrollregion=(0, 0, self.breite, max(1, hoehe)),
                         yscrollincrement=self.p(20))
        if oben:
            self.c.yview_moveto(0)

    def zeigen(self, y1, y2):
        """So weit rollen, dass y1 bis y2 zu sehen ist."""
        h = self.c.winfo_height()
        gesamt = float(self.c.cget("scrollregion").split()[3])
        oben = self.c.canvasy(0)
        if y1 < oben:
            self.c.yview_moveto(y1 / gesamt)
        elif y2 > oben + h:
            self.c.yview_moveto((y2 - h) / gesamt)


class Erfolge(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}
    er_ordner = None                 # fuer Tests: wohin die Icons kommen

    def erfolge_anfang(self):
        e = self.einst
        self.er_hc = e.get("er_modus") == "hc"
        self.er_zeigen = e.get("er_zeigen") \
            if e.get("er_zeigen") in ZEIGEN else "alle"
        self.er_sorte = e.get("er_sorte") \
            if e.get("er_sorte") in SORTEN else "zeit"
        self.er_leeren()
        self.er_bild = {}            # Name -> (farbig, grau) oder None
        self.er_auftraege = queue.Queue()
        self.er_faden = None
        self.er_icons = Icons(self.er_ordner or os.path.join(
            os.path.dirname(self.einst_pfad or self.einst_pfad_vorgabe()),
            "ra_icons"))

    def er_leeren(self):
        self.er_host, self.er_uhr = None, 0.0
        self.er_daten, self.er_spiele = None, {}
        self.er_nr, self.er_nummer = None, getattr(self, "er_nummer", 0) + 1
        self.er_meld, self.er_laedt = "", False

    def _seite_erfolge(self, s):
        ctk, t, F = self.ctk, self.t, self.F
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x", pady=(0, 10))
        self.er_modus = self._er_wahl(z, (t["er_sc"], t["er_hc"]),
                                      self._er_modus_neu)
        self.er_modus.set(t["er_hc" if self.er_hc else "er_sc"])
        self.er_modus.pack(side="right", anchor="n", pady=(4, 0))
        self.er_k_neu = self._knopf(z, t["er_neu"], lambda: self.er_laden(
            True), width=90)
        self.er_k_neu.configure(height=30)
        self.er_k_neu.pack(side="right", anchor="n", padx=10, pady=(4, 0))
        self._label(z, t["n_erfolge"], 22, True).pack(anchor="w")
        self.er_info = self._label(z, t["er_sub"], 13, farbe=F["leise"],
                                   anchor="w", justify="left")
        self.er_info.pack(anchor="w")

        g = ctk.CTkFrame(s, fg_color="transparent")
        g.pack(fill="both", expand=True)
        g.grid_columnconfigure(0, weight=2, uniform="er")
        g.grid_columnconfigure(1, weight=3, uniform="er")
        g.grid_rowconfigure(0, weight=1)
        k = self._karte(g)
        k.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=10, pady=(10, 6))
        self.er_suche = ctk.CTkEntry(
            z, placeholder_text=t["er_suchen"], height=30, width=90,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        self.er_suche.pack(side="left", fill="x", expand=True)
        self.er_suche.bind("<KeyRelease>",
                           lambda _e: self.er_links.neu(oben=True))
        self.er_sortung = self._menue(z, self._er_sorte_neu, breite=140)
        self.er_sortung.configure(values=[t["er_s_" + x] for x in SORTEN])
        self.er_sortung.set(t["er_s_" + self.er_sorte])
        self.er_sortung.pack(side="right", padx=(6, 0))
        self.er_links = Liste(self, k, self._er_spiele_malen,
                              self._er_schritt)
        self.er_links.rahmen.pack(fill="both", expand=True, padx=8,
                                  pady=(0, 10))

        k = self._karte(g)
        k.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=12, pady=(10, 4))
        self.er_kopfbild = ctk.CTkLabel(z, text="", width=KOPF, height=KOPF)
        self.er_kopfbild.pack(side="left", padx=(0, 10))
        x = ctk.CTkFrame(z, fg_color="transparent")
        x.pack(side="left", fill="x", expand=True)
        self.er_titel = self._label(x, "", 15, True, anchor="w")
        self.er_titel.pack(fill="x")
        self.er_unter = self._label(x, "", 12, farbe=F["leise"], anchor="w")
        self.er_unter.pack(fill="x")
        self.er_balken = ctk.CTkProgressBar(
            x, progress_color=F["tuerkis"], fg_color=F["rand"], height=7)
        self.er_balken.set(0)
        self.er_balken.pack(fill="x", pady=(2, 0))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=12, pady=(4, 6))
        self.er_filter = self._er_wahl(z, ("1", "2", "3"),
                                       self._er_filter_neu)
        self.er_filter.pack(side="left")
        self.er_k_seite = ctk.CTkButton(
            z, text=t["er_seite"], width=20, height=26,
            fg_color="transparent", hover_color=F["feld"],
            text_color=F["tuerkis"], font=self._schrift(12),
            command=self.er_browser)
        self.er_knopfstand = None
        self.er_rechts = Liste(self, k, self._er_zeilen_malen)
        self.er_rechts.rahmen.pack(fill="both", expand=True, padx=8,
                                   pady=(0, 10))
        self.er_malen()

    def _er_wahl(self, eltern, werte, befehl):
        F = self.F
        return self.ctk.CTkSegmentedButton(
            eltern, values=list(werte), command=befehl,
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"], font=self._schrift(12))

    # ------------------------------------------------------- Laden
    def er_laden(self, neu=False):
        """Beim Oeffnen der Seite und mit "Neu laden"."""
        host = self.klient.host if self.klient is not None else None
        if host != self.er_host:
            self.er_leeren()
            self.er_host = host
        if host is None or self.mister_build < AB_BUILD:
            self.er_meld = self.t["er_erst" if host is None else "er_build"]
            self.er_malen()
            return
        if self.er_laedt or (self.er_daten and not neu
                             and time.monotonic() - self.er_uhr < 60):
            return
        self.er_laedt, self.er_meld = True, ""
        self.er_malen()
        klient, nummer = self.klient, self.er_nummer

        def fertig(d):
            if nummer != self.er_nummer:
                return
            self.er_laedt = False
            if not d.get("an"):
                self.er_daten = None
                self.er_meld = self.t["er_zugang" if d.get("grund")
                                      == "zugang" else "er_aus"]
                self.er_malen()
                return
            self.er_daten, self.er_uhr = d, time.monotonic()
            self.er_meld = self.t["er_alt"] if d.get("alt") else ""
            if self._er_spiel() is None:
                da = self.er_sichtbar()
                self.er_nr = da[0]["nr"] if da else None
            self.er_malen()
            if self.er_nr:
                self._er_holen(self.er_nr, neu)

        def fehler(e):
            if nummer != self.er_nummer:
                return
            self.er_laedt = False
            self._er_panne(e)
        self.hintergrund(lambda: klient.erfolge(neu), fertig, fehler)

    def _er_panne(self, e):
        if isinstance(e, (NETZ.PinNoetig, NETZ.Gesperrt)):
            self._fehler_zeigen(e)
        self.er_meld = self.t["er_nichts" if not self.er_daten else "er_alt"]
        self.er_malen()

    def _er_holen(self, nr, neu=False):
        """Erst zeigen, was der MiSTer schon weiss, dann frisch von RA."""
        klient, nummer = self.klient, self.er_nummer
        if klient is None:
            return

        def fertig(d):
            if nummer != self.er_nummer:
                return
            self.er_spiele[nr] = d
            neu = self._er_nachziehen(nr, d)
            if nr == self.er_nr:
                self.er_malen(links=neu)
                if d.get("alt") and not neu:
                    self._er_holen(nr, True)

        def fehler(e):
            if nummer == self.er_nummer and nr == self.er_nr:
                if nr not in self.er_spiele:
                    self.er_spiele[nr] = {"erfolge": None}
                self._er_panne(e)
        self.hintergrund(lambda: klient.erfolge_spiel(nr, neu), fertig,
                         fehler)

    def _er_nachziehen(self, nr, d):
        """Frische Erfolge koennen weiter sein als die Uebersicht. Dann
        zaehlt links dasselbe wie rechts."""
        s = self._er_spiel()
        if d.get("alt") or not d["erfolge"] or s is None or s["nr"] != nr:
            return False
        neu = {"sc": len(auswahl(d["erfolge"], False, "da")),
               "hc": len(auswahl(d["erfolge"], True, "da")),
               "max": len(d["erfolge"])}
        if all(s[k] == w for k, w in neu.items()):
            return False
        s.update(neu)
        return True

    def er_waehlen(self, nr):
        if nr == self.er_nr:
            return
        self.er_nr = nr
        d = self.er_spiele.get(nr)
        self.er_malen()
        self.er_rechts.c.yview_moveto(0)
        if d is None or d.get("alt") or d["erfolge"] is None:
            self._er_holen(nr)

    def _er_schritt(self, n):
        da = self.er_sichtbar()
        if da:
            i = next((i for i, s in enumerate(da) if s["nr"] == self.er_nr),
                     None)
            i = 0 if i is None else max(0, min(len(da) - 1, i + n))
            self.er_waehlen(da[i]["nr"])
            h = self.er_links.p(56)
            self.er_links.zeigen(i * h, (i + 1) * h)

    # ----------------------------------------------------- Schalter
    def _er_merken(self, **werte):
        self.einst.update(werte)
        self.einst_sichern()

    def _er_modus_neu(self, wert):
        self.er_hc = wert == self.t["er_hc"]
        self._er_merken(er_modus="hc" if self.er_hc else "sc")
        self.er_malen()

    def _er_filter_neu(self, wert):
        self.er_zeigen = ZEIGEN[self.er_filter.cget("values").index(wert)]
        self._er_merken(er_zeigen=self.er_zeigen)
        self.er_malen(links=False)
        self.er_rechts.c.yview_moveto(0)

    def _er_sorte_neu(self):
        self.er_sorte = [x for x in SORTEN if self.t["er_s_" + x]
                         == self.er_sortung.get()][0]
        self._er_merken(er_sorte=self.er_sorte)
        self.er_links.neu(oben=True)

    def er_browser(self):
        if self.er_nr:
            webbrowser.open(SEITE % self.er_nr)

    # ------------------------------------------------------ Anzeige
    def _er_spiel(self):
        for s in (self.er_daten or {}).get("spiele", ()):
            if s["nr"] == self.er_nr:
                return s
        return None

    def er_sichtbar(self):
        return spiele_sortiert((self.er_daten or {}).get("spiele", ()),
                               self.er_sorte, self.er_hc,
                               self.er_suche.get())

    def er_malen(self, links=True):
        t, F, d = self.t, self.F, self.er_daten
        text = self.er_meld
        if not text and self.er_laedt and not d:
            text = t["er_laedt"]
        elif not text and d:
            p = d.get("profil") or {}
            text = t["er_profil"] % (
                zahl(p.get("punkte"), self.sprache),
                zahl(p.get("softcore"), self.sprache),
                zahl(p.get("rang"), self.sprache), len(d["spiele"])) \
                if d["spiele"] else t["er_leer"]
        self.er_info.configure(text=text or t["er_sub"], text_color=F[
            "gelb" if self.er_meld else "leise"])
        self.er_k_neu.configure(
            state="normal" if self.klient is not None and not self.er_laedt
            and self.mister_build >= AB_BUILD else "disabled")
        s = self._er_spiel()
        zeilen = (self.er_spiele.get(self.er_nr) or {}).get("erfolge")
        hc = self.er_hc
        werte = [t["er_z_" + x] % len(auswahl(zeilen or (), hc, x))
                 for x in ZEIGEN]
        neu = (werte, bool(zeilen))
        if neu != self.er_knopfstand:     # kostet sonst jedes Mal 50 ms
            self.er_knopfstand = neu
            self.er_filter.configure(
                values=werte, state="normal" if zeilen else "disabled")
        self.er_filter.set(werte[ZEIGEN.index(self.er_zeigen)])
        self.er_balken.configure(progress_color=GOLD if hc
                                 else F["tuerkis"])
        if s is None:
            self.er_titel.configure(text="")
            self.er_unter.configure(text="")
            self.er_balken.set(0)
            self.er_k_seite.pack_forget()
        else:
            self.er_titel.configure(text=s["titel"])
            da, alle = s["hc" if hc else "sc"], s["max"]
            if zeilen:
                da = len(auswahl(zeilen, hc, "da"))
                alle = len(zeilen)
                self.er_unter.configure(text=t["er_kopf"] % (
                    (s["system"], da, alle) + punkte(zeilen, hc)))
            else:
                self.er_unter.configure(text="%s  ·  %s" % (
                    s["system"], t["er_von"] % (da, alle)))
            self.er_balken.set(prozent(da, alle) / 100.0)
            if not self.er_k_seite.winfo_manager():
                self.er_k_seite.pack(side="right")
        self._er_kopf_malen()
        if links:
            self.er_links.neu()
        self.er_rechts.neu()

    def _er_kopf_malen(self):
        s = self._er_spiel()
        m = WEG.fullmatch(s["bild"]) if s else None
        b = self._er_symbol("b" + m.group(1)) if m else None
        if b is None:
            b = self._er_leerbild()
        self.er_kopfbild.configure(image=b[0])

    def _er_leerbild(self):
        """Ein leeres Bild statt keinem: CustomTkinter 5.2 behaelt sonst das
        alte."""
        b = getattr(self, "_er_leer", None)
        if b is None:
            from PIL import Image
            b = self._er_leer = (self.ctk.CTkImage(Image.new(
                "RGB", (2, 2), self.F["feld"]), size=(KOPF, KOPF)), None)
        return b

    def _er_spiele_malen(self, l):
        t, F, c, p = self.t, self.F, l.c, l.p
        hoehe, hc = p(56), self.er_hc
        gross, klein = l.schrift(13), l.schrift(11)
        spiele = self.er_sichtbar()
        for i, s in enumerate(spiele):
            y, an = i * hoehe, s["nr"] == self.er_nr
            marke = "s%d" % s["nr"]
            c.create_rectangle(0, y, l.breite, y + hoehe - p(3), width=0,
                               fill=F["auswahl"] if an else F["karte"],
                               tags=marke)
            da = s["hc" if hc else "sc"]
            wert = "%d %%" % prozent(da, s["max"])
            c.create_text(l.breite - p(8), y + p(6), text=wert, anchor="ne",
                          font=gross, fill=F["text"], tags=marke)
            c.create_text(p(8), y + p(6), anchor="nw", font=gross,
                          fill=F["text"], tags=marke, text=l.kurz(
                              s["titel"], l.breite - p(28)
                              - gross.measure(wert), gross))
            unter = "%s  ·  %s" % (s["system"], t["er_von"] % (da, s["max"]))
            art = s.get("art") or ""
            if hc and art in ("completed", "beaten-softcore"):
                art = ""             # das zaehlt in Hardcore nicht
            if art and "er_a_" + art in t:
                unter += "  ·  " + t["er_a_" + art]
            c.create_text(p(8), y + p(24), anchor="nw", font=klein,
                          fill="#d5cdfa" if an else F["leise"], tags=marke,
                          text=l.kurz(unter, l.breite - p(16), klein))
            x1, x2, yb = p(8), l.breite - p(8), y + p(42)
            c.create_rectangle(x1, yb, x2, yb + p(5), width=0,
                               fill="#15102b" if an else F["rand"],
                               tags=marke)
            if da:
                c.create_rectangle(
                    x1, yb, x1 + max(p(3), (x2 - x1) * da // s["max"]),
                    yb + p(5), width=0, fill=GOLD if hc else F["tuerkis"],
                    tags=marke)
            c.tag_bind(marke, "<Button-1>", lambda _e, n=s["nr"]: (
                c.focus_set(), self.er_waehlen(n)))
        return len(spiele) * hoehe

    def _er_zeilen_malen(self, l):
        t, F, c, p, hc = self.t, self.F, l.c, l.p, self.er_hc
        d = self.er_spiele.get(self.er_nr)
        zeilen = (d or {}).get("erfolge")
        gross, klein = l.schrift(13), l.schrift(12)
        if not zeilen:
            text = "" if self.er_nr is None or d else t["er_laedt"]
            if self.er_nr is None and self.er_daten:
                text = t["er_waehlen"]
            c.create_text(p(8), p(8), anchor="nw", text=text, font=gross,
                          fill=F["leise"])
            return p(30)
        zeigen = auswahl(zeilen, hc, self.er_zeigen)
        if not zeigen:
            c.create_text(p(8), p(8), anchor="nw", font=gross,
                          fill=F["leise"], text=t["er_nix_" + self.er_zeigen])
            return p(30)
        y, rand, kante = 0, p(8), p(ICON)
        rechts = max(klein.measure("00.00.0000"),
                     klein.measure(t["er_punkte"] % 100)) + p(16)
        for z in zeigen:
            da = geschafft(z, hc)
            x = rand + kante + p(12)
            breite = max(p(60), l.breite - x - rechts)
            a = c.create_text(x, y + rand, anchor="nw", width=breite,
                              font=gross, text=z[0],
                              fill=F["text"] if da else F["leise"])
            u = c.bbox(a)[3]
            if z[1]:
                a = c.create_text(x, u + p(1), anchor="nw", width=breite,
                                  font=klein, text=z[1],
                                  fill=F["leise"] if da else F["dunkel"])
                u = c.bbox(a)[3]
            if hc and not da and z[4]:
                a = c.create_text(x, u + p(1), anchor="nw", font=klein,
                                  text=t["er_nur_sc"], fill=F["tuerkis"])
                u = c.bbox(a)[3]
            c.create_text(l.breite - p(6), y + rand, anchor="ne", font=klein,
                          text=t["er_punkte"] % z[2],
                          fill=F["text"] if da else F["leise"])
            c.create_text(
                l.breite - p(6), y + rand + p(18), anchor="ne", font=klein,
                fill=F["leise"], text=datum(z[5], self.sprache) if da
                else t["er_offen"])
            if da and z[6]:          # Hardcore: goldener Rahmen
                c.create_rectangle(rand - p(2), y + rand - p(2),
                                   rand + kante + p(2) - 1,
                                   y + rand + kante + p(2) - 1, width=0,
                                   fill=GOLD)
            name = "x" + str(z[3] or "")
            b = self._er_symbol(name)
            if b is None:            # _er_bilder_da() setzt es hier ein
                c.create_rectangle(rand, y + rand, rand + kante - 1,
                                   y + rand + kante - 1, width=0,
                                   fill=F["feld2"], tags=(
                                       name, "da" if da else "offen"))
            else:
                c.create_image(rand, y + rand, anchor="nw",
                               image=b[0 if da else 1])
            y = max(u, y + rand + kante) + rand
            c.create_line(rand, y, l.breite - p(6), y, fill=F["rand"])
        return y

    # -------------------------------------------------------- Icons
    def _er_symbol(self, name):
        """Fertig zum Zeichnen oder None: Dann kommt es, sobald es da ist."""
        if name in self.er_bild:
            return self.er_bild[name]
        self.er_bild[name] = None
        self.er_auftraege.put((name, self.klient))
        if self.er_faden is None:
            self.er_faden = threading.Thread(target=self._er_lader,
                                             daemon=True)
            self.er_faden.start()
        return None

    def _er_lader(self):
        kante = self.er_rechts.p(ICON)
        fertig, zuletzt = [], time.monotonic()
        while True:
            try:
                name, klient = self.er_auftraege.get(
                    timeout=0.05 if fertig else None)
                b = None
                try:
                    daten = self.er_icons.holen(name, klient)
                    if daten:
                        b = bilder_machen(daten, kante if name[0] == "x"
                                          else KOPF * 2)
                except Exception:                        # noqa: BLE001
                    b = None         # ein kaputtes Bild bleibt leer
                if b:
                    fertig.append((name, b))
            except queue.Empty:
                pass
            # gesammelt melden, damit nicht jedes Icon neu zeichnen laesst
            if fertig and (time.monotonic() - zuletzt > 0.25
                           or self.er_auftraege.empty()):
                self._post.put((self._er_bilder_da, fertig))
                fertig, zuletzt = [], time.monotonic()

    def _er_bilder_da(self, liste):
        from PIL import ImageTk
        c = self.er_rechts.c
        for name, (b, g) in liste:
            if name[0] == "b":
                self.er_bild[name] = (self.ctk.CTkImage(
                    b, size=(KOPF, KOPF)), None)
            else:
                self.er_bild[name] = (
                    ImageTk.PhotoImage(b, master=self.root),
                    ImageTk.PhotoImage(g, master=self.root))
                for i in c.find_withtag(name):
                    x, y = c.coords(i)[:2]
                    c.create_image(x, y, anchor="nw", image=self.er_bild[
                        name]["da" not in c.gettags(i)])
                    c.delete(i)
        self._er_kopf_malen()
