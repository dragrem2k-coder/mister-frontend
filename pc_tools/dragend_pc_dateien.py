#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: die Dateien auf dem MiSTer (SD-Karte, USB-Platte,
Netzlaufwerk) und update_all, beides uebers Netz. Braucht Dragend ab Build
478. App in dragend_pc.py erbt davon.

Was gesperrt ist, entscheidet allein der MiSTer (frontend/fe/pc_dateien.py).
Geloeschtes kommt dort in den Papierkorb.
"""
import os
import re
import time

import dragend_pc_netz as NETZ
from dragend_pc_arbeit import _Lauf

AB = 478
TAKT = 700                           # ms zwischen zwei Blicken
_SCHLECHT = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

TEXTE = {
    "de": {
        "da_knopf": "Dateien …", "ua_knopf": "update_all …",
        "da_alt": "„Dateien“ und „update_all“ brauchen Dragend ab Build 478 "
        "auf dem MiSTer.",
        "da_titel": "Dateien auf dem MiSTer", "da_korb": "Papierkorb",
        "da_hoch": "Eine Ebene hoch", "da_neu": "Neu laden",
        "da_name": "Name", "da_groesse": "Größe", "da_zeit": "Geändert",
        "da_schutz": "Schutz", "da_lesen": "nur ansehen",
        "da_zu": "gesperrt", "da_holen": "Auf den PC holen …",
        "da_dateien": "Dateien hinauf …", "da_ordner": "Ordner hinauf …",
        "da_umbenennen": "Umbenennen …", "da_anlegen": "Neuer Ordner …",
        "da_abbruch": "Abbrechen", "da_weg": "In den Papierkorb",
        "da_zurueck": "Zurückholen",
        "da_stand": "%s Einträge", "da_leer": "Hier ist nichts.",
        "da_tipp": "Doppelklick öffnet einen Ordner. Dateien vom PC "
        "einfach hineinziehen.",
        "da_nur": "Hier darf nichts verändert werden, damit der MiSTer "
        "weiter läuft.",
        "da_frage_weg": "In den Papierkorb legen?\n\n%s\n\nEr liegt auf dem "
        "MiSTer: hier links oben unter „Papierkorb“, am Fernseher unter "
        "System → Spiele & Cores.",
        "da_frage_neu": "%s gibt es dort schon. Ersetzen? Die alten kommen "
        "in den Papierkorb.",
        "da_l_holen": "Hole %s … %s", "da_l_hoch": "Schicke %s … %s",
        "da_geholt": "%s Dateien geholt nach\n%s",
        "da_hinauf": "%s Dateien sind auf dem MiSTer.",
        "da_ausgelassen": "%s gesperrte ausgelassen.",
        "da_angehalten": "Angehalten.",
        "da_cover": "Cover und Spielstände heißen noch wie vorher.",
        "da_f_gesperrt": "Das ist gesperrt.",
        "da_f_gibt es schon": "Das gibt es dort schon.",
        "da_f_nicht da": "Das gibt es nicht mehr. Bitte neu laden.",
        "da_f_Name nicht erlaubt": "Dieser Name geht nicht.",
        "da_f_kein Platz": "Auf dem Laufwerk ist nicht genug Platz.",
        "da_f_zu viele": "Das sind mehr als 500 Dateien auf einmal. Bitte "
        "in kleineren Stücken.",
        "da_f_Verknuepfung": "Das ist eine Verknüpfung, die bleibt.",
        "da_f_Laufwerk nicht da": "Dieses Laufwerk ist nicht mehr da.",
        "da_f_ausgeschaltet": "Die Dateiansicht ist auf dem MiSTer "
        "ausgeschaltet.",
        "ua_titel": "update_all",
        "ua_sub": "Aktualisiert Cores und mehr. Es läuft auf dem MiSTer und "
        "am Fernseher, hier siehst du dasselbe Bild. Danach kann der MiSTer "
        "von selbst neu starten.",
        "ua_start": "update_all starten", "ua_tasten": "Tasten:",
        "ua_letzter": "Letzter Lauf: %s", "ua_nie": "unbekannt",
        "ua_fehlt": "update_all ist nicht auf dem MiSTer.",
        "ua_wartet": "Der MiSTer fängt gleich an …",
        "ua_verfallen": "Der MiSTer hat nicht angefangen. Läuft gerade ein "
        "Spiel oder ist ein Fenster offen? Zurück in die Spieleliste und "
        "noch einmal starten.",
        "ua_laeuft": "Läuft. Die Tasten unten wirken wie am MiSTer.",
        "ua_code": "Fertig. Mit Enter zurück zu Dragend.",
        "ua_fertig": "Fertig, Dragend ist wieder da.",
        "ua_fehler": "Fertig, aber mit einem Fehler (Code %s).",
        "ua_weg": "Keine Verbindung. Vermutlich startet der MiSTer neu …",
        "ua_da": "Der MiSTer ist wieder da."},
    "en": {
        "da_knopf": "Files …", "ua_knopf": "update_all …",
        "da_alt": "“Files” and “update_all” need Dragend build 478 or newer "
        "on the MiSTer.",
        "da_titel": "Files on the MiSTer", "da_korb": "Trash",
        "da_hoch": "Up one level", "da_neu": "Reload",
        "da_name": "Name", "da_groesse": "Size", "da_zeit": "Changed",
        "da_schutz": "Protection", "da_lesen": "view only",
        "da_zu": "locked", "da_holen": "Copy to the PC …",
        "da_dateien": "Send files …", "da_ordner": "Send folder …",
        "da_umbenennen": "Rename …", "da_anlegen": "New folder …",
        "da_abbruch": "Cancel", "da_weg": "Move to trash",
        "da_zurueck": "Restore",
        "da_stand": "%s entries", "da_leer": "There is nothing here.",
        "da_tipp": "Double-click opens a folder. Simply drag files from the "
        "PC into this window.",
        "da_nur": "Nothing can be changed here, so that the MiSTer keeps "
        "running.",
        "da_frage_weg": "Move to the trash?\n\n%s\n\nThe trash is on the "
        "MiSTer: here at the top left under “Trash”, on the TV under System "
        "→ Games & cores.",
        "da_frage_neu": "%s already exist there. Replace them? The old ones "
        "go to the trash.",
        "da_l_holen": "Copying %s … %s", "da_l_hoch": "Sending %s … %s",
        "da_geholt": "%s files copied to\n%s",
        "da_hinauf": "%s files are on the MiSTer.",
        "da_ausgelassen": "%s locked ones skipped.",
        "da_angehalten": "Stopped.",
        "da_cover": "Covers and saves still have the old name.",
        "da_f_gesperrt": "This is locked.",
        "da_f_gibt es schon": "This already exists there.",
        "da_f_nicht da": "This no longer exists. Please reload.",
        "da_f_Name nicht erlaubt": "This name does not work.",
        "da_f_kein Platz": "There is not enough space on the drive.",
        "da_f_zu viele": "These are more than 500 files at once. Please use "
        "smaller portions.",
        "da_f_Verknuepfung": "This is a link, it stays.",
        "da_f_Laufwerk nicht da": "This drive is no longer there.",
        "da_f_ausgeschaltet": "The file view is switched off on the MiSTer.",
        "ua_titel": "update_all",
        "ua_sub": "Updates cores and more. It runs on the MiSTer and on the "
        "TV, here you see the same picture. Afterwards the MiSTer may "
        "restart by itself.",
        "ua_start": "Start update_all", "ua_tasten": "Keys:",
        "ua_letzter": "Last run: %s", "ua_nie": "unknown",
        "ua_fehlt": "update_all is not on the MiSTer.",
        "ua_wartet": "The MiSTer is about to start …",
        "ua_verfallen": "The MiSTer did not start. Is a game running or a "
        "window open? Go back to the game list and start again.",
        "ua_laeuft": "Running. The keys below work as on the MiSTer.",
        "ua_code": "Done. Press Enter to return to Dragend.",
        "ua_fertig": "Done, Dragend is back.",
        "ua_fehler": "Done, but with an error (code %s).",
        "ua_weg": "No connection. The MiSTer is probably restarting …",
        "ua_da": "The MiSTer is back."}}


def _verbinden(pfad, name):
    return pfad + "/" + name if pfad else name


def frei_name(pfad):
    """Am PC wird nie etwas ersetzt: "Datei (2).txt"."""
    kopf, endung = os.path.splitext(pfad)
    if os.path.isdir(pfad):
        kopf, endung = pfad, ""
    i = 1
    while os.path.lexists(pfad):
        i += 1
        pfad = "%s (%d)%s" % (kopf, i, endung)
    return pfad


def pc_name(name):
    """Ein Name, wie Windows ihn nimmt - und nie ein Weg hinaus."""
    n = _SCHLECHT.sub("_", name).rstrip(" .")
    return n or "_"


class HolLauf(_Lauf):
    """Vom MiSTer auf den PC. eintraege: [(Name, Ordner?, Groesse)]"""

    def __init__(self, klient, lw, pfad, eintraege, ziel):
        _Lauf.__init__(self)
        self.k, self.lw, self.pfad = klient, lw, pfad
        self.eintraege, self.ziel = eintraege, ziel
        self._setzen(datei="", bytes_fertig=0, bytes_gesamt=0, fertig=0,
                     gesperrt=0)

    def _lauf(self):
        plan = []
        for name, ordner, groesse in self.eintraege:
            hin = frei_name(os.path.join(self.ziel, pc_name(name)))
            if ordner:
                self._ordner(_verbinden(self.pfad, name), hin, plan)
            else:
                plan.append((_verbinden(self.pfad, name), hin, groesse))
        self._setzen(bytes_gesamt=sum(p[2] for p in plan))
        for was, hin, _g in plan:
            if self._stopp.is_set():
                return
            self._setzen(datei=was.rsplit("/", 1)[-1])
            self._eine(was, hin)

    def _ordner(self, pfad, hin, plan):
        os.makedirs(hin, exist_ok=True)
        von = 0
        while not self._stopp.is_set():
            d = self.k.dateien(self.lw, pfad, von)
            for name, ordner, groesse, _z, schutz in d["eintraege"]:
                q = os.path.join(hin, pc_name(name))
                if schutz == "zu":
                    self._plus("gesperrt")
                elif ordner:
                    self._ordner(_verbinden(pfad, name), q, plan)
                else:
                    plan.append((_verbinden(pfad, name), q, groesse))
            if d["bis"] <= von or d["bis"] >= d["gesamt"]:
                return
            von = d["bis"]

    def _eine(self, was, hin):
        hin = frei_name(hin)
        halb = frei_name(hin + ".teil")
        n = 0
        try:
            with open(halb, "xb") as f:
                while not self._stopp.is_set():
                    b = self.k.datei_teil(self.lw, was, n)
                    if not b:
                        break
                    f.write(b)
                    n += len(b)
                    self._plus("bytes_fertig", len(b))
            if not self._stopp.is_set():
                os.rename(halb, hin)
                self._plus("fertig")
        finally:
            if os.path.exists(halb):
                os.remove(halb)


class HinLauf(_Lauf):
    """Vom PC auf den MiSTer. dateien: [(Datei am PC, Ordner, Name)], ohne
    ersetzen kommt alles Vorhandene nach .schon_da."""

    def __init__(self, klient, lw, dateien, ordner=(), ersetzen=False):
        _Lauf.__init__(self)
        self.k, self.lw = klient, lw
        self.dateien, self.ordner = dateien, ordner
        self.ersetzen, self.schon_da = ersetzen, []
        self._setzen(datei="", bytes_fertig=0, fertig=0, gesperrt=0,
                     bytes_gesamt=sum(os.path.getsize(d[0])
                                      for d in dateien))

    def _lauf(self):
        for wo, name in self.ordner:
            try:
                self.k.datei_tun("ordner", lw=self.lw, pfad=wo, name=name)
            except NETZ.Fehler as e:
                if str(e) != "gibt es schon":
                    raise
        davor = 0
        for datei, wo, name in self.dateien:
            if self._stopp.is_set():
                return
            self._setzen(datei=name, bytes_fertig=davor)
            try:
                self.k.datei_hoch(
                    self.lw, wo, name, datei, os.path.getmtime(datei),
                    self.ersetzen, lambda n, davor=davor: self._setzen(
                        bytes_fertig=davor + n))
                self._plus("fertig")
            except NETZ.Fehler as e:
                if str(e) != "gibt es schon":
                    raise
                self.schon_da.append((datei, wo, name))
            davor += os.path.getsize(datei)


def sammeln(pfade, wo):
    """Was am PC gewaehlt wurde -> (Dateien, Ordner) fuer HinLauf."""
    dateien, ordner = [], []
    for p in pfade:
        p = os.path.normpath(p)
        if os.path.isfile(p):
            dateien.append((p, wo, os.path.basename(p)))
        elif os.path.isdir(p):
            basis = os.path.dirname(p)
            for o, ds, fs in os.walk(p):
                ds.sort()
                rel = os.path.relpath(o, basis).replace(os.sep, "/")
                ordner.append((_verbinden(wo, rel.rpartition("/")[0])
                               if "/" in rel else wo, rel.rpartition("/")[2]))
                dateien += [(os.path.join(o, f), _verbinden(wo, rel), f)
                            for f in sorted(fs)]
    return dateien, ordner


class Dateien(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}                           # die Farben, setzt dragend_pc.py
    groesse = None                   # ebenso

    def dateien_anfang(self):
        self.da, self.ua = None, None

    def dateien_kann(self):
        return self.klient is not None and self.mister_build >= AB

    # =========================================================== Dateien
    def da_fenster(self):
        if not self.dateien_kann():
            return
        if self._offen(self.da):
            self.da["w"].lift()
            return
        t, F, ctk = self.t, self.F, self.ctk
        w = self._fenster(t["da_titel"], 900, 600)
        w.minsize(760, 460)
        d = self.da = {"w": w, "lw": None, "pfad": "", "nr": 0, "lauf": None,
                       "liste": {}, "frei": False, "laufwerke": {}}
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=(14, 6))
        d["wahl"] = self._menue(z, self.da_laufwerk, breite=250)
        d["wahl"].pack(side="left")
        d["auf"] = self._knopf(z, t["da_hoch"], self.da_auf, width=120)
        d["auf"].pack(side="left", padx=8)
        d["neu"] = self._knopf(z, t["da_neu"], self.da_laden, width=100)
        d["neu"].pack(side="left")
        d["ort"] = self._label(w, "", 13, True, wraplength=850,
                               justify="left")
        d["ort"].pack(anchor="w", padx=18)
        z = d["e_zeile"] = ctk.CTkFrame(w, fg_color="transparent")
        d["e_was"] = self._label(z, "", 13)
        d["e_was"].pack(side="left", padx=(2, 8))
        self._knopf(z, t["da_abbruch"], lambda: self._da_eingabe_ende(
            False), width=90).pack(side="right")
        self._knopf(z, "OK", lambda: self._da_eingabe_ende(True), haupt=True,
                    width=70).pack(side="right", padx=8)
        d["e_wert"], d["e_fertig"] = self.tk.StringVar(), None
        d["e_feld"] = ctk.CTkEntry(
            z, textvariable=d["e_wert"], fg_color=F["feld"],
            border_color=F["rand"], text_color=F["text"])
        d["e_feld"].pack(side="left", fill="x", expand=True)
        d["e_feld"].bind("<Return>", lambda _e: self._da_eingabe_ende(True))
        d["e_feld"].bind("<Escape>", lambda _e: self._da_eingabe_ende(False))
        # unten zuerst, damit es im kleinen Fenster nicht verschwindet
        d["text"] = self._label(w, "", 12, farbe=F["leise"], wraplength=850,
                                justify="left")
        d["text"].pack(side="bottom", anchor="w", padx=18, pady=(2, 10))
        d["balken"] = ctk.CTkProgressBar(w, progress_color=F["akzent"],
                                         fg_color=F["rand"], height=10)
        d["balken"].set(0)
        d["balken"].pack(side="bottom", fill="x", padx=18, pady=(8, 2))
        unten = [ctk.CTkFrame(w, fg_color="transparent") for _ in (0, 1)]
        for z in reversed(unten):
            z.pack(side="bottom", fill="x", padx=16, pady=3)
        for n, zeile, befehl in (
                ("holen", 0, self.da_holen),
                ("dateien", 0, lambda: self._da_waehlen(False)),
                ("ordner", 0, lambda: self._da_waehlen(True)),
                ("anhalten", 0, self.da_anhalten),
                ("umbenennen", 1, self.da_umbenennen),
                ("anlegen", 1, self.da_anlegen), ("weg", 1, self.da_weg),
                ("zurueck", 1, self.da_zurueck)):
            d["k_" + n] = self._knopf(
                unten[zeile], t["anhalten"] if n == "anhalten"
                else t["da_" + n], befehl, state="disabled")
            d["k_" + n].pack(side="left", padx=(0, 8))
        rahmen, baum = self._baum(w, (
            ("name", t["da_name"], 430, True),
            ("groesse", t["da_groesse"], 90, False),
            ("zeit", t["da_zeit"], 130, False),
            ("schutz", t["da_schutz"], 100, False)), 10, "extended")
        rahmen.pack(fill="both", expand=True, padx=16, pady=(6, 4))
        d["baum"] = baum
        baum.bind("<<TreeviewSelect>>", lambda _e: self._da_knoepfe())
        baum.bind("<Double-1>", lambda e: self.da_oeffnen(
            baum.identify_row(e.y)))
        self._drop(w, lambda pfade, _e: self.da_hinauf(pfade))

        def fertig(e):
            if not self._offen(d):
                return
            if not e.get("an"):
                d["text"].configure(text=t["da_f_ausgeschaltet"])
                return
            for x in e["laufwerke"]:
                name = t["lw_" + x["art"]]
                d["laufwerke"][name % x["name"] if "%s" in name
                               else name] = x["pfad"]
            namen = list(d["laufwerke"])
            d["wahl"].configure(values=namen + [t["da_korb"]])
            if namen:
                d["wahl"].set(namen[0])
                self.da_laufwerk()
        self.hintergrund(self.klient.dateien_laufwerke, fertig)

    def da_laufwerk(self):
        self.da["lw"] = self.da["laufwerke"].get(self.da["wahl"].get())
        self.da["pfad"] = ""
        self.da_laden()

    def da_auf(self):
        self.da["pfad"] = self.da["pfad"].rpartition("/")[0]
        self.da_laden()

    def da_oeffnen(self, zeile):
        e = self.da["liste"].get(zeile)
        if self.da["lw"] and e and e[1] and e[4] != "zu":
            self.da["pfad"] = _verbinden(self.da["pfad"], e[0])
            self.da_laden()

    def _da_fehler(self, e):
        """Was der MiSTer sagt, in ganzen Saetzen."""
        satz = self.t.get("da_f_" + str(e))
        if satz:
            self._meldung("showwarning", satz)
        else:
            self._fehler_zeigen(e)

    def da_laden(self, danach=""):
        d, t, k = self.da, self.t, self.klient
        d["nr"] += 1
        self._da_eingabe_ende(False)
        nr, lw, pfad = d["nr"], d["lw"], d["pfad"]
        d["baum"].delete(*d["baum"].get_children())
        d["liste"], d["frei"] = {}, False
        d["ort"].configure(text=d["wahl"].get() + (
            "  ›  " + pfad.replace("/", "  ›  ") if pfad else ""))
        self._da_knoepfe()

        def zeigen(e):
            """Ein Stueck der Liste."""
            if not self._offen(d) or nr != d["nr"]:
                return
            d["frei"] = e["frei"]
            for x in e["eintraege"]:
                i = "z%d" % len(d["liste"])
                d["liste"][i] = x
                d["baum"].insert("", "end", iid=i, values=(
                    ("▸ " if x[1] else "   ") + x[0],
                    "" if x[1] else self.groesse(x[2]),
                    time.strftime("%Y-%m-%d %H:%M", time.localtime(x[3]))
                    if x[3] else "", {"zu": t["da_zu"], "lesen": t[
                        "da_lesen"]}.get(x[4], "")),
                    tags=("leise",) if x[4] else ())

        def arbeit():
            if lw is None:
                self._post.put((zeigen, {"frei": False, "eintraege": [
                    [x["titel"] + "   (%s)" % x["von"], False, x["groesse"],
                     0, "", x["id"]] for x in k.datei_korb()]}))
                return
            von = 0
            while nr == d["nr"]:
                e = k.dateien(lw, pfad, von)
                self._post.put((zeigen, e))
                if e["bis"] <= von or e["bis"] >= e["gesamt"]:
                    return
                von = e["bis"]

        def fertig(_e):
            if self._offen(d) and nr == d["nr"]:
                n = len(d["liste"])
                d["text"].configure(text=danach or (
                    (t["da_stand"] % n if n else t["da_leer"])
                    + ("" if lw is None else "  " + t[
                        "da_tipp" if d["frei"] else "da_nur"])))
                self._da_knoepfe()

        def fehler(e):
            if self._offen(d) and nr == d["nr"]:
                self._da_fehler(e)
        self.hintergrund(arbeit, fertig, fehler)

    def _da_gewaehlt(self):
        d = self.da
        return [d["liste"][i] for i in d["baum"].selection()
                if i in d["liste"]]

    def _da_knoepfe(self):
        d = self.da
        g, ruht = self._da_gewaehlt(), d["lauf"] is None
        da = d["lw"] is not None
        offen = da and bool(g) and all(x[4] == "" for x in g)
        for n, an in (
                ("holen", da and g and all(x[4] != "zu" for x in g)),
                ("dateien", d["frei"]), ("ordner", d["frei"]),
                ("umbenennen", offen and len(g) == 1), ("weg", offen),
                ("anlegen", d["frei"]),
                ("zurueck", not da and len(g) == 1)):
            d["k_" + n].configure(state="normal" if an and ruht
                                  else "disabled")
        d["k_anhalten"].configure(state="disabled" if ruht else "normal")
        for n in ("auf", "neu", "wahl"):
            d[n].configure(state="normal" if ruht and (
                n != "auf" or d["pfad"]) else "disabled")

    # ---------------------------------------------------- Uebertragen
    def _da_lauf(self, lauf, text, ende):
        d = self.da
        d["lauf"] = lauf
        self._da_knoepfe()
        lauf.starten()

        def blick():
            # erst fragen, ob er laeuft: Sonst ist der Stand aelter als
            # das Ende
            laeuft, st = lauf.laeuft(), lauf.stand()
            if not laeuft and hasattr(lauf, "wohin"):
                self.me_datei(lauf.k, lauf.wohin)
            if not self._offen(d):
                lauf.anhalten()              # Fenster zu
                if laeuft:
                    self.root.after(150, blick)
                return
            n, g = st["bytes_fertig"], st["bytes_gesamt"]
            d["balken"].set(min(1.0, n / float(g)) if g else 0)
            if laeuft:
                d["text"].configure(text=self.t[text] % (
                    st["datei"], "%s / %s" % (self.groesse(n),
                                              self.groesse(g))))
                self.root.after(150, blick)
                return
            d["lauf"] = None
            d["balken"].set(0)
            if st["phase"] == "fehler":
                self.da_laden()
                self._da_fehler(NETZ.Fehler(st["fehlertext"]))
            elif st["phase"] == "pin":
                self.pin_fragen(lambda: None)
                self._da_knoepfe()
            else:
                ende(st)
        blick()

    def da_anhalten(self):
        if self.da["lauf"] is not None:
            self.da["lauf"].anhalten()

    def _da_schluss(self, st, satz):
        t = self.t
        if st["phase"] == "angehalten":
            satz = t["da_angehalten"] + " " + satz
        if st.get("gesperrt"):
            satz += " " + t["da_ausgelassen"] % st["gesperrt"]
        self.letzte_meldung = satz
        return satz

    def da_holen(self, ziel=None):
        d, g = self.da, self._da_gewaehlt()
        if not g or d["lauf"] is not None:
            return
        if ziel is None:
            from tkinter import filedialog
            ziel = filedialog.askdirectory(parent=d["w"])
        if ziel:
            ziel = os.path.normpath(ziel)
            self._da_lauf(HolLauf(self.klient, d["lw"], d["pfad"],
                                  [x[:3] for x in g], ziel), "da_l_holen",
                          lambda st: (d["text"].configure(
                              text=self._da_schluss(st, self.t["da_geholt"]
                                                    % (st["fertig"], ziel))),
                              self._da_knoepfe()))

    def _da_waehlen(self, ordner):
        from tkinter import filedialog
        w = self.da["w"]
        p = [filedialog.askdirectory(parent=w)] if ordner \
            else list(filedialog.askopenfilenames(parent=w))
        self.da_hinauf([x for x in p if x])

    def da_hinauf(self, pfade, ersetzen=None):
        d = self.da
        if not pfade or not d["frei"] or d["lauf"] is not None:
            return
        dateien, ordner = sammeln(pfade, d["pfad"])
        self._da_hin(dateien, ordner, 0, False, ersetzen)

    def _da_hin(self, dateien, ordner, schon, ersetzen, antwort):
        d, t = self.da, self.t
        lauf = HinLauf(self.klient, d["lw"], dateien, ordner, ersetzen)
        lauf.wohin = {wo for _d, wo, _n in dateien} | {
            _verbinden(wo, n) for wo, n in ordner}
        # auch jetzt schon: Das Programm kann dazwischen zugehen
        self.me_datei(lauf.k, lauf.wohin)

        def ende(st):
            n = schon + st["fertig"]
            if lauf.schon_da and st["phase"] == "fertig":
                ja = antwort
                if ja is None:
                    from tkinter import messagebox
                    ja = messagebox.askyesno(
                        t["da_titel"], t["da_frage_neu"]
                        % len(lauf.schon_da), parent=d["w"])
                if ja:
                    self._da_hin(lauf.schon_da, (), n, True, antwort)
                    return
            self.da_laden(self._da_schluss(st, t["da_hinauf"] % n))
        self._da_lauf(lauf, "da_l_hoch", ende)

    # --------------------------------------------------------- Aendern
    def _da_eingabe(self, titel, vorgabe, fertig):
        """Die Zeile ueber der Liste. Bewusst kein eigenes Fenster: Ein
        Fenster ueber einem Fenster, das gleich wieder zugeht, brachte Tk
        zum Absturz."""
        d = self.da
        d["e_was"].configure(text=titel.rstrip(" …") + ":")
        d["e_wert"].set(vorgabe)
        d["e_fertig"] = (vorgabe, fertig)
        d["e_zeile"].pack(fill="x", padx=16, pady=(4, 0), after=d["ort"])
        d["e_feld"].focus_set()
        d["e_feld"].select_range(0, len(os.path.splitext(vorgabe)[0]))

    def _da_eingabe_ende(self, gut):
        d = self.da
        (vorgabe, fertig), d["e_fertig"] = d["e_fertig"] or ("", None), None
        name = d["e_wert"].get().strip()
        d["e_zeile"].pack_forget()
        if gut and fertig and name and name != vorgabe:
            fertig(name)

    def _da_tun(self, arbeit, danach="", pfade=("",)):
        """pfade: was sich dadurch aendert, "" heisst vielleicht alles."""
        d, k = self.da, self.klient

        def fertig(_e):
            self.me_datei(k, pfade)
            if self._offen(d):
                self.letzte_meldung = danach
                self.da_laden(danach)

        def fehler(e):
            self.me_datei(k, pfade)
            if self._offen(d):
                self.da_laden()
                self._da_fehler(e)
        self.hintergrund(arbeit, fertig, fehler)

    def da_umbenennen(self):
        d, g, k = self.da, self._da_gewaehlt(), self.klient
        if len(g) != 1:
            return
        lw, pfad = d["lw"], _verbinden(d["pfad"], g[0][0])
        self._da_eingabe(
            self.t["da_umbenennen"], g[0][0],
            lambda n: self._da_tun(
                lambda: k.datei_tun("name", lw=lw, pfad=pfad, name=n),
                self.t["da_cover"] if pfad.lower().startswith("games/")
                and not g[0][1] else "", (pfad, _verbinden(d["pfad"], n))))

    def da_anlegen(self):
        d, k = self.da, self.klient
        lw, pfad = d["lw"], d["pfad"]
        self._da_eingabe(
            self.t["da_anlegen"], "", lambda n: self._da_tun(
                lambda: k.datei_tun("ordner", lw=lw, pfad=pfad, name=n),
                pfade=(_verbinden(pfad, n),)))

    def da_weg(self, bestaetigt=None):
        d, g, k = self.da, self._da_gewaehlt(), self.klient
        if not g:
            return
        if bestaetigt is None:
            from tkinter import messagebox
            namen = [x[0] for x in g[:8]] + (["…"] if len(g) > 8 else [])
            bestaetigt = messagebox.askyesno(
                self.t["da_titel"], self.t["da_frage_weg"]
                % "\n".join(namen), parent=d["w"])
        if not bestaetigt:
            return
        lw, wege = d["lw"], [_verbinden(d["pfad"], x[0]) for x in g]

        def arbeit():
            for p in wege:
                k.datei_tun("weg", lw=lw, pfad=p)
        self._da_tun(arbeit, pfade=wege)

    def da_zurueck(self):
        g, k = self._da_gewaehlt(), self.klient
        if len(g) == 1 and self.da["lw"] is None:
            self._da_tun(lambda: k.datei_tun("zurueck", id=g[0][5]))

    # ======================================================== update_all
    def ua_fenster(self):
        if not self.dateien_kann():
            return
        if self._offen(self.ua):
            self.ua["w"].lift()
            return
        t, F, ctk = self.t, self.F, self.ctk
        w = self._fenster(t["ua_titel"], 900, 600)
        w.minsize(700, 420)
        u = self.ua = {"w": w, "lief": False, "weg": False, "fragt": False,
                       "zustand": "", "nr": 0}
        self._label(w, t["ua_sub"], 12, farbe=F["leise"], wraplength=850,
                    justify="left").pack(anchor="w", padx=18, pady=(14, 6))
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(fill="x", padx=18)
        u["start"] = self._knopf(z, t["ua_start"], self.ua_starten,
                                 haupt=True, state="disabled")
        u["start"].pack(side="left")
        u["letzter"] = self._label(z, "", 12, farbe=F["leise"])
        u["letzter"].pack(side="left", padx=12)
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=18, pady=(4, 14))
        self._label(z, t["ua_tasten"], 12, farbe=F["leise"]).pack(
            side="left", padx=(0, 8))
        u["tasten"] = []
        for zeichen, name in (("↑", "hoch"), ("↓", "runter"),
                              ("←", "links"), ("→", "rechts"),
                              ("Enter", "enter"), ("Esc", "esc")):
            k = self._knopf(z, zeichen, lambda name=name: self.ua_taste(
                name), width=60, state="disabled")
            k.pack(side="left", padx=(0, 6))
            u["tasten"].append(k)
        u["info"] = self._label(w, "", 13, wraplength=850, justify="left")
        u["info"].pack(side="bottom", anchor="w", padx=18, pady=(4, 2))
        u["text"] = self.tk.Text(
            w, bg="#000000", fg="#d8d8d8", font=("Consolas", 9),
            wrap="none", relief="flat", state="disabled", height=5,
            padx=8, pady=6)
        u["text"].pack(fill="both", expand=True, padx=18, pady=(10, 4))
        self._ua_blick()

    def _ua_blick(self):
        """Alle TAKT ms nachsehen, nie zwei Fragen zugleich."""
        u, k = self.ua, self.klient
        if not self._offen(u):
            return
        self.root.after(TAKT if not u["weg"] else 4 * TAKT, self._ua_blick)
        if u["fragt"] or k is None:
            return
        u["fragt"], nr = True, u["nr"]

        def fertig(e):
            u["fragt"] = False
            # eine Antwort von vor dem Start gilt nicht mehr
            if self._offen(u) and nr == u["nr"]:
                self._ua_zeigen(e)

        def fehler(_e):
            u["fragt"] = False
            if self._offen(u) and (u["zustand"] in ("wartet", "laeuft")
                                   or u["lief"]):
                u["weg"] = True
                self._ua_sagen("ua_weg", "gelb")
                for x in u["tasten"]:
                    x.configure(state="disabled")
        self.hintergrund(k.update_all, fertig, fehler)

    def _ua_sagen(self, was, farbe="text", wert=None):
        satz = self.t[was] % wert if wert is not None else self.t[was]
        self.letzte_meldung = satz
        self.ua["info"].configure(text=satz, text_color=self.F[farbe])

    def _ua_zeigen(self, e):
        u, t, z = self.ua, self.t, e.get("zustand")
        u["zustand"] = z
        u["letzter"].configure(text=t["ua_letzter"] % (
            time.strftime("%Y-%m-%d %H:%M", time.localtime(e["letzter"]))
            if e.get("letzter") else t["ua_nie"]))
        laeuft = z == "laeuft"
        u["start"].configure(state="normal" if e.get("da") and z not in (
            "laeuft", "wartet") else "disabled")
        for k in u["tasten"]:
            k.configure(state="normal" if laeuft else "disabled")
        if not e.get("da"):
            self._ua_sagen("ua_fehlt", "gelb")
        elif z == "wartet":
            self._ua_sagen("ua_wartet")
        elif z == "verfallen":
            self._ua_sagen("ua_verfallen", "gelb")
        elif laeuft:
            u["lief"] = True
            if e.get("code"):
                self._ua_code("ua_code", e["code"])
            else:
                self._ua_sagen("ua_laeuft")
            self._ua_text(e.get("zeilen") or [])
        elif z == "fertig" and u["lief"]:
            u["lief"] = False
            self.me_vergessen()              # es bringt auch Spiele mit
            self._ua_code("ua_fertig", e.get("code"))
        elif u["weg"]:
            # Nach einem Neustart weiss Dragend nichts mehr vom Lauf
            u["lief"] = False
            self.me_vergessen()
            self._ua_sagen("ua_da", "gruen")
        u["weg"] = False

    def _ua_code(self, gut, code):
        if code in (None, "", "0"):
            self._ua_sagen(gut, "gruen")
        else:
            self._ua_sagen("ua_fehler", "gelb", code)

    def _ua_text(self, zeilen):
        x = self.ua["text"]
        neu = "\n".join(zeilen)
        if neu == x.get("1.0", "end-1c"):
            return
        x.configure(state="normal")
        x.delete("1.0", "end")
        x.insert("1.0", neu)
        x.configure(state="disabled")
        x.see("%d.0" % max(1, len(zeilen)))

    def ua_starten(self):
        u, k = self.ua, self.klient
        u["start"].configure(state="disabled")
        self.me_vergessen()
        u["nr"] += 1

        def fertig(_e):
            u["nr"] += 1
            if self._offen(u):
                self._ua_sagen("ua_wartet")
        self.hintergrund(k.update_all_starten, fertig)

    def ua_taste(self, name):
        self.hintergrund(lambda: self.klient.update_all_taste(name),
                         None, lambda _e: None)
