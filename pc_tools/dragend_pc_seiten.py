#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.9: die neuen Seiten der Oberflaeche - "Mein MiSTer"
(Laufwerke, Spiele und Cover je System, Fehlerbericht), "Dragend Town",
"Karte pruefen", das Cover-Fenster und die Frage nach den Spielstaenden vor
dem Einrichten. App in dragend_pc.py erbt davon.
"""
import os
import time

import dragend_pc_arbeit as ARB
import dragend_pc_karte as KARTE
import dragend_pc_netz as NETZ
import dragend_pc_pruefen as PRUEF
import dragend_pc_sicherung as SICH
import dragend_pc_town as TOWN

NETZ_AB = 477                        # ab da Laufwerke, Sicherung, Bericht
HAPPEN = 300                         # Spiele je Anfrage beim Zaehlen

TEXTE = {
    "de": {
        "n_lw": "Mein MiSTer", "n_town": "Dragend Town",
        "lw_sub": "Was auf der SD-Karte und der USB-Platte deines MiSTer "
        "liegt – übers Netz.",
        "lw_laufwerke": "Laufwerke", "lw_frei": "%s frei von %s",
        "lw_sd": "SD-Karte", "lw_usb": "USB (%s)", "lw_netz": "Netzlaufwerk "
        "(%s)", "lw_verbinden": "Erst unten links mit dem MiSTer verbinden.",
        "lw_alt": "Das braucht Dragend ab Build 477 auf dem MiSTer. "
        "Aktualisieren: am MiSTer unter System → Start & Updates.",
        "lw_zaehlen": "Spiele und Cover zählen", "lw_bericht":
        "Fehlerbericht holen …", "lw_zaehlt": "%s von %s Systemen …",
        "lw_summe": "%s Spiele in %s Systemen, %s ohne Cover, zusammen %s",
        "lw_tipp": "Doppelklick auf ein System öffnet seine Cover.",
        "c_system": "System", "c_spiele": "Spiele", "c_ohne": "ohne Cover",
        "c_groesse": "Größe", "c_ort": "Laufwerk",
        "fb_fertig": "Der Fehlerbericht ist gespeichert:\n\n%s\n\nPasswörter "
        "und Schlüssel sind darin geschwärzt.",
        "sd_netz": "MiSTer im Netz  (%s)",
        "sd_netz_da": "Verbunden, Dragend Build %s. Sichern und Zurückbringen "
        "gehen übers Netz.",
        "sd_statt": "Dieser Teil ist für eine Karte, die im PC steckt. Für den "
        "verbundenen MiSTer, mit SD-Karte und USB-Platte, geht das übers Netz.",
        "sd_statt_k": "Zur Seite „Miniaturen“",
        "sd_netz_alt": "Verbunden, aber Dragend Build %s ist zu alt dafür. "
        "Nötig ist Build 477.",
        "sd_pruefen": "Karte prüfen",
        "pr_titel": "Karte prüfen", "pr_laeuft": "Prüfe die Karte …",
        "pr_vergleich": "Vergleiche mit dem Paket von GitHub …",
        "pr_platz": "Genug Platz: %s frei von %s.",
        "pr_platz_knapp": "Wenig Platz: %s frei von %s. Ist die Karte voll, "
        "kann der MiSTer keine Spielstände mehr speichern.",
        "pr_kein_dragend": "Dragend ist nicht auf dieser Karte. Seite "
        "„Einrichten“ bringt es darauf.",
        "pr_halb": "Eine Einrichtung wurde nicht fertig. Auf der Seite "
        "„Einrichten“ noch einmal starten.",
        "pr_kein_start": "Dragend startet nicht von selbst. Am MiSTer: "
        "System → Start & Updates.",
        "pr_verwaltung_aus": "Die Verwaltung im Browser ist aus. Dieses "
        "Programm erreicht den MiSTer dann nicht übers Netz. Am MiSTer: "
        "System → Netzwerk & Stream.",
        "pr_aktuell": "Dragend ist aktuell (Build %s).",
        "pr_build": "Dragend Build %s.",
        "pr_alt": "Dragend Build %s ist drauf, es gibt schon Build %s. Am "
        "MiSTer: System → Start & Updates.",
        "pr_kein_netz": "GitHub war nicht erreichbar. Dateien und Cover sind "
        "deshalb nicht geprüft.",
        "pr_grob": "Einzelne Dateien und Cover lassen sich erst nach dem "
        "Aktualisieren vergleichen.",
        "pr_dateien_gut": "Alle Dateien von Dragend sind heil.",
        "pr_dateien_fehlen": "%s Dateien fehlen: %s. Am MiSTer lädt Scripts → "
        "Frontend_Install alles neu.",
        "pr_dateien_anders": "%s Dateien sind verändert oder beschädigt: %s. "
        "Am MiSTer lädt Scripts → Frontend_Install alles neu.",
        "pr_cover_da": "Alle %s Spiele haben ein Cover.",
        "pr_cover_fehlen": "%s von %s Spielen haben kein Cover. „Miniaturen "
        "auf die Karte rechnen“ lädt sie gleich mit.",
        "pr_keine_spiele": "Keine Spiele gefunden. Liegen sie auf einer "
        "USB-Platte? Die lässt sich oben dazunehmen.",
        "schliessen": "Schließen",
        "vs_titel": "Erst die Spielstände sichern?",
        "vs_text": "Auf dieser Karte liegen %s Dateien mit Spielständen.\n\n"
        "%s\n\nDas Einrichten fasst sie nicht an. Eine Sicherung auf dem PC "
        "schützt trotzdem, wenn etwas schiefgeht oder die Karte kaputtgeht. "
        "Sie landet hier:\n%s",
        "vs_ja": "Sichern, dann einrichten", "vs_nein": "Ohne Sicherung",
        "vs_ab": "Abbrechen",
        "vs_sicher": "Wirklich ohne Sicherung weitermachen?",
        "vs_kein": "Die Sicherung ist nicht fertig geworden. Eingerichtet "
        "wurde deshalb nichts.",
        "vs_fertig": "\n\nSicherung der Spielstände:\n%s",
        "cv_ohne": "Ohne Cover", "cv_alle": "Alle Spiele",
        "cv_ansehen": "ansehen", "cv_suchen": "Suchen …",
        "cf_titel": "Cover", "cf_jetzt": "Jetzt", "cf_neu": "Neu",
        "cf_keins": "kein Cover", "cf_laedt": "lädt …",
        "cf_wahl": "Anderes Bild wählen …", "cf_tausch": "Übernehmen",
        "cf_zurueck": "Altes zurückholen",
        "cf_hinweis": "Ein Bild wählen oder hierher ziehen. Das alte Cover "
        "bleibt auf dem MiSTer liegen (Endung .dragend_alt).",
        "cf_fertig": "Neues Cover gesetzt.", "cf_wieder": "Das alte Cover "
        "ist wieder da.",
        "tn_sub": "Chatten und sehen, wer am MiSTer sitzt – auch ohne "
        "Discord.",
        "tn_1": "Anmelden", "tn_text": "Die Adresse bekommst du vom "
        "Betreiber der Town. Danach steht Dragend Town auf der Hauptseite "
        "deines MiSTer.",
        "tn_ziel": "Eintragen auf", "tn_adresse": "Adresse der Town",
        "tn_name": "Dein Spitzname", "tn_sicht": "Andere sehen",
        "tn_s_alles": "online und was ich spiele",
        "tn_s_online": "nur, dass ich online bin", "tn_s_nichts": "nichts",
        "tn_los": "Anmelden", "tn_laeuft": "Melde an …",
        "tn_kein_ziel": "MiSTer verbinden oder Karte einstecken",
        "tn_ersetzen": "Auf dem MiSTer ist schon ein Zugang eingerichtet "
        "(%s). Durch den neuen ersetzen?",
        "tn_fertig": "Angemeldet als %s.\n\nAuf der Hauptseite von Dragend "
        "steht jetzt „Dragend Town“ (ab Build 477).",
        "tn_2": "Town-Fenster", "tn_ftext": "Ein eigenes kleines Fenster: "
        "wer ist da, was wird gespielt, Nachrichten schreiben. Es bleibt "
        "offen, auch wenn du Dragend PC schließt.",
        "tn_oeffnen": "Town-Fenster öffnen",
        "tn_f_adresse": "Diese Adresse stimmt nicht.",
        "tn_f_name": "Der Spitzname braucht mindestens zwei Zeichen.",
        "tn_f_vergeben": "Diesen Namen gibt es in der Town schon.",
        "tn_f_zu": "Der Betreiber lässt gerade keine neuen Anmeldungen zu.",
        "tn_f_alt": "Der Town-Bot dort ist zu alt. Anmelden ohne Discord "
        "geht ab Fassung 2.4.",
        "tn_f_fremd": "Unter dieser Adresse antwortet keine Town.",
        "tn_f_weg": "Unter dieser Adresse antwortet niemand. Stimmt sie, und "
        "läuft der Bot?",
        "tn_f_oft": "Zu viele Versuche. Bitte später noch einmal.",
        "tn_f_voll": "Die Town ist voll.",
        "tn_f_speichern": "Der Zugang ließ sich nicht speichern.",
        "tn_f_fehler": "Das hat nicht geklappt. Bitte noch einmal.",
        "tn_f_alt_mister": "Dafür braucht der MiSTer Dragend ab Build 400.",
        "tn_f_kein_dragend": "Auf dieser Karte ist noch kein Dragend.",
        "tn_f_schon_karte": "Auf dieser Karte ist Dragend Town schon "
        "eingerichtet. Ändern bitte am MiSTer oder übers Netz.",
    },
    "en": {
        "n_lw": "My MiSTer", "n_town": "Dragend Town",
        "lw_sub": "What is on the SD card and the USB drive of your MiSTer "
        "– over the network.",
        "lw_laufwerke": "Drives", "lw_frei": "%s free of %s",
        "lw_sd": "SD card", "lw_usb": "USB (%s)",
        "lw_netz": "Network drive (%s)",
        "lw_verbinden": "Connect to the MiSTer first (bottom left).",
        "lw_alt": "This needs Dragend build 477 or later on the MiSTer. To "
        "update: System → Start & updates on the MiSTer.",
        "lw_zaehlen": "Count games and covers",
        "lw_bericht": "Get error report …", "lw_zaehlt": "%s of %s systems …",
        "lw_summe": "%s games in %s systems, %s without a cover, %s in total",
        "lw_tipp": "Double-click a system to open its covers.",
        "c_system": "System", "c_spiele": "Games", "c_ohne": "no cover",
        "c_groesse": "Size", "c_ort": "Drive",
        "fb_fertig": "The error report is saved:\n\n%s\n\nPasswords and keys "
        "are blacked out in it.",
        "sd_netz": "MiSTer on the network  (%s)",
        "sd_netz_da": "Connected, Dragend build %s. Backup and restore work "
        "over the network.",
        "sd_statt": "This part is for a card inside the PC. For the connected "
        "MiSTer, with its SD card and USB drive, it works over the network.",
        "sd_statt_k": "Go to “Thumbnails”",
        "sd_netz_alt": "Connected, but Dragend build %s is too old for this. "
        "Build 477 is needed.",
        "sd_pruefen": "Check card",
        "pr_titel": "Check card", "pr_laeuft": "Checking the card …",
        "pr_vergleich": "Comparing with the package from GitHub …",
        "pr_platz": "Enough space: %s free of %s.",
        "pr_platz_knapp": "Little space: %s free of %s. On a full card the "
        "MiSTer cannot store saved games any more.",
        "pr_kein_dragend": "Dragend is not on this card. The page “Set up” "
        "puts it there.",
        "pr_halb": "A setup was not finished. Start it again on the page "
        "“Set up”.",
        "pr_kein_start": "Dragend does not start by itself. On the MiSTer: "
        "System → Start & updates.",
        "pr_verwaltung_aus": "Management in the browser is off, so this "
        "program cannot reach the MiSTer over the network. On the MiSTer: "
        "System → Network & Stream.",
        "pr_aktuell": "Dragend is up to date (build %s).",
        "pr_build": "Dragend build %s.",
        "pr_alt": "Dragend build %s is on the card, build %s is out. On the "
        "MiSTer: System → Start & updates.",
        "pr_kein_netz": "GitHub could not be reached, so files and covers "
        "were not checked.",
        "pr_grob": "Single files and covers can only be compared after the "
        "update.",
        "pr_dateien_gut": "All files of Dragend are intact.",
        "pr_dateien_fehlen": "%s files are missing: %s. On the MiSTer, "
        "Scripts → Frontend_Install loads everything again.",
        "pr_dateien_anders": "%s files are changed or damaged: %s. On the "
        "MiSTer, Scripts → Frontend_Install loads everything again.",
        "pr_cover_da": "All %s games have a cover.",
        "pr_cover_fehlen": "%s of %s games have no cover. “Compute "
        "thumbnails onto the card” downloads them as well.",
        "pr_keine_spiele": "No games found. Are they on a USB drive? You can "
        "add it above.",
        "schliessen": "Close",
        "vs_titel": "Back up the saved games first?",
        "vs_text": "There are %s files with saved games on this card.\n\n%s"
        "\n\nThe setup does not touch them. A backup on the PC still protects "
        "you if something goes wrong or the card fails. It goes here:\n%s",
        "vs_ja": "Back up, then set up", "vs_nein": "Without backup",
        "vs_ab": "Cancel",
        "vs_sicher": "Really continue without a backup?",
        "vs_kein": "The backup was not finished, so nothing was set up.",
        "vs_fertig": "\n\nBackup of the saved games:\n%s",
        "cv_ohne": "No cover", "cv_alle": "All games",
        "cv_ansehen": "view", "cv_suchen": "Search …",
        "cf_titel": "Cover", "cf_jetzt": "Now", "cf_neu": "New",
        "cf_keins": "no cover", "cf_laedt": "loading …",
        "cf_wahl": "Choose another picture …", "cf_tausch": "Apply",
        "cf_zurueck": "Bring the old one back",
        "cf_hinweis": "Choose a picture or drop it here. The old cover stays "
        "on the MiSTer (extension .dragend_alt).",
        "cf_fertig": "New cover set.", "cf_wieder": "The old cover is back.",
        "tn_sub": "Chat and see who is at the MiSTer – even without Discord.",
        "tn_1": "Sign up", "tn_text": "You get the address from the operator "
        "of the Town. Dragend Town then shows up on the main page of your "
        "MiSTer.",
        "tn_ziel": "Enter it on", "tn_adresse": "Address of the Town",
        "tn_name": "Your nickname", "tn_sicht": "Others see",
        "tn_s_alles": "online and what I play",
        "tn_s_online": "only that I am online", "tn_s_nichts": "nothing",
        "tn_los": "Sign up", "tn_laeuft": "Signing up …",
        "tn_kein_ziel": "Connect a MiSTer or insert a card",
        "tn_ersetzen": "The MiSTer already has an access (%s). Replace it "
        "with the new one?",
        "tn_fertig": "Signed up as %s.\n\n“Dragend Town” is now on the main "
        "page of Dragend (build 477 or later).",
        "tn_2": "Town window", "tn_ftext": "A small window of its own: who is "
        "there, what is being played, write messages. It stays open when you "
        "close Dragend PC.",
        "tn_oeffnen": "Open the Town window",
        "tn_f_adresse": "This address is not right.",
        "tn_f_name": "The nickname needs at least two characters.",
        "tn_f_vergeben": "This name is already taken in the Town.",
        "tn_f_zu": "The operator does not accept new sign-ups right now.",
        "tn_f_alt": "The Town bot there is too old. Signing up without "
        "Discord needs version 2.4.",
        "tn_f_fremd": "There is no Town at this address.",
        "tn_f_weg": "Nobody answers at this address. Is it right, and is the "
        "bot running?",
        "tn_f_oft": "Too many attempts. Please try again later.",
        "tn_f_voll": "The Town is full.",
        "tn_f_speichern": "The access could not be saved.",
        "tn_f_fehler": "That did not work. Please try again.",
        "tn_f_alt_mister": "The MiSTer needs Dragend build 400 or later for "
        "this.",
        "tn_f_kein_dragend": "There is no Dragend on this card yet.",
        "tn_f_schon_karte": "Dragend Town is already set up on this card. "
        "Please change it on the MiSTer or over the network.",
    },
}

groesse = PRUEF.groesse


class Seiten(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}                           # die Farben, setzt dragend_pc.py

    def seiten_anfang(self):
        self.lw_nummer = 0           # zaehlt ein neuer Lauf, gilt der alte
        self.lw_systeme = {}
        self.cv_liste, self.cv_alle_spiele = [], None
        self.cf = None
        self.ka_danach = None
        self.ka_sicherung = ""
        self.befund = []
        self.tn_ziele = {}
        self.netz_build = 0

    # ================================================ Mein MiSTer
    def _seite_lw(self, s):
        ctk, t, F = self.ctk, self.t, self.F
        self._seitenkopf(s, t["n_lw"], t["lw_sub"])
        k = self._karte(s)
        k.pack(fill="x")
        self._label(k, t["lw_laufwerke"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(10, 4))
        self.lw_feld = ctk.CTkFrame(k, fg_color="transparent")
        self.lw_feld.pack(fill="x", padx=16, pady=(0, 10))
        self.lw_info = self._label(s, "", 12, farbe=F["leise"],
                                   wraplength=620, justify="left")
        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x", pady=10)
        self.lw_k_zaehlen = self._knopf(z, t["lw_zaehlen"], self.lw_zaehlen,
                                        haupt=True, state="disabled")
        self.lw_k_zaehlen.pack(side="left")
        self.lw_k_bericht = self._knopf(z, t["lw_bericht"], self.fb_holen,
                                        state="disabled")
        self.lw_k_bericht.pack(side="left", padx=8)
        self.lw_k_dateien = self._knopf(z, t["da_knopf"], self.da_fenster,
                                        state="disabled", width=100)
        self.lw_k_dateien.pack(side="left")
        self.lw_k_update = self._knopf(z, t["ua_knopf"], self.ua_fenster,
                                       state="disabled", width=110)
        self.lw_k_update.pack(side="left", padx=8)
        self.lw_info.pack(anchor="w", pady=(0, 6))
        k = self._karte(s)
        k.pack(fill="both", expand=True)
        rahmen, self.lw_baum = self._baum(k, (
            ("system", t["c_system"], 220, True),
            ("spiele", t["c_spiele"], 80, False),
            ("ohne", t["c_ohne"], 90, False),
            ("groesse", t["c_groesse"], 90, False),
            ("ort", t["c_ort"], 150, True)), hoehe=10)
        rahmen.pack(fill="both", expand=True, padx=12, pady=12)
        self.lw_baum.bind("<Double-1>", lambda e: self.lw_oeffnen(
            self.lw_baum.identify_row(e.y)))
        self.lw_zeigen([])

    def netz_kann(self):
        return self.klient is not None and self.mister_build >= NETZ_AB

    def lw_laden(self):
        t = self.t
        an = "normal" if self.netz_kann() else "disabled"
        self.lw_k_zaehlen.configure(state=an)
        self.lw_k_bericht.configure(state=an)
        for k in (self.lw_k_dateien, self.lw_k_update):
            k.configure(state="normal" if self.dateien_kann()
                        else "disabled")
        if not self.netz_kann():
            self.lw_info.configure(text=t[
                "lw_verbinden" if self.klient is None else "lw_alt"])
            self.lw_zeigen([])
            return
        self.lw_info.configure(text=(t["lw_tipp"] if self.lw_systeme else "")
                               if self.dateien_kann() else t["da_alt"])
        self.hintergrund(self.klient.laufwerke, self.lw_zeigen)

    def lw_zeigen(self, liste):
        ctk, t, F = self.ctk, self.t, self.F
        for w in self.lw_feld.winfo_children():
            w.destroy()
        if not liste:
            self._label(self.lw_feld, "–", 13, farbe=F["leise"]).pack(
                anchor="w")
        for d in liste[:4]:
            z = ctk.CTkFrame(self.lw_feld, fg_color="transparent")
            z.pack(fill="x", pady=2)
            name = t["lw_" + d["art"]]
            self._label(z, name % d["name"] if "%s" in name else name, 13,
                        width=170, anchor="w").pack(side="left")
            voll = 1 - d["frei"] / float(d["gesamt"] or 1)
            b = ctk.CTkProgressBar(
                z, width=300, height=10, fg_color=F["rand"],
                progress_color=F["rot"] if voll > 0.95 else F["tuerkis"])
            b.set(max(0.0, min(1.0, voll)))
            b.pack(side="left", padx=10)
            self._label(z, t["lw_frei"] % (groesse(d["frei"]),
                                           groesse(d["gesamt"])), 12,
                        farbe=F["leise"]).pack(side="left")

    def lw_zaehlen(self):
        """System fuer System, in kleinen Anfragen: Der MiSTer zeichnet
        dabei weiter."""
        if not self.netz_kann():
            return
        self.lw_nummer += 1
        nr, k = self.lw_nummer, self.klient
        liste = [s for s in self.systeme if s.get("ordner")]
        self.lw_systeme = {}
        self.lw_baum.delete(*self.lw_baum.get_children())
        self.lw_k_zaehlen.configure(state="disabled")
        self.lw_info.configure(text=self.t["lw_zaehlt"] % (0, len(liste)))

        def arbeit():
            for n, s in enumerate(liste, 1):
                von, summe = 0, {"spiele": 0, "mit": 0, "orte": {}}
                while nr == self.lw_nummer:
                    e = k.bestand(s["key"], von, HAPPEN)
                    summe["spiele"] = e["spiele"]
                    summe["mit"] += e["mit"]
                    for o, (a, g) in e["orte"].items():
                        x = summe["orte"].setdefault(o, [0, 0])
                        x[0] += a
                        x[1] += g
                    if e["bis"] <= von or e["bis"] >= e["spiele"]:
                        break
                    von = e["bis"]
                if nr != self.lw_nummer:
                    return
                self._post.put((self._lw_zeile, (nr, n, len(liste), s,
                                                 summe)))

        def fehler(e):
            if nr == self.lw_nummer:
                self.lw_k_zaehlen.configure(state="normal")
                self._fehler_zeigen(e)

        def fertig(_e):
            if nr == self.lw_nummer:
                self.lw_k_zaehlen.configure(state="normal")
        self.hintergrund(arbeit, fertig, fehler)

    def _lw_zeile(self, was):
        nr, n, gesamt, s, e = was
        if nr != self.lw_nummer:
            return
        t = self.t
        if e["spiele"]:
            self.lw_systeme[s["key"]] = e
            self.lw_baum.insert("", "end", iid=s["key"], values=(
                s["name"], e["spiele"], e["spiele"] - e["mit"],
                groesse(sum(x[1] for x in e["orte"].values())),
                ", ".join(sorted(e["orte"]))))
        if n < gesamt:
            self.lw_info.configure(text=t["lw_zaehlt"] % (n, gesamt))
            return
        alle = self.lw_systeme.values()
        self.lw_info.configure(text=t["lw_summe"] % (
            sum(x["spiele"] for x in alle), len(alle),
            sum(x["spiele"] - x["mit"] for x in alle),
            groesse(sum(o[1] for x in alle for o in x["orte"].values())))
            + "\n" + t["lw_tipp"])

    def lw_oeffnen(self, key):
        for s in self.systeme:
            if s["key"] == key:
                self.cv_sys.set(s["name"])
                self.zeige("cover")
                return

    def fb_holen(self, ziel=None):
        if not self.netz_kann():
            return
        if ziel is None:
            from tkinter import filedialog
            ziel = filedialog.asksaveasfilename(
                parent=self.root, defaultextension=".zip",
                filetypes=[("ZIP", "*.zip")], initialfile="Dragend_"
                "Fehlerbericht_%s.zip" % time.strftime("%Y-%m-%d_%H%M"))
        if not ziel:
            return
        k = self.klient

        def arbeit():
            daten = k.fehlerbericht()
            with open(ziel, "wb") as f:
                f.write(daten)
            return os.path.normpath(ziel)
        self.hintergrund(arbeit, lambda p: self._meldung(
            "showinfo", self.t["fb_fertig"] % p))

    # ============================================== der MiSTer im Netz
    def netz_karte(self):
        """Der verbundene MiSTer als Eintrag neben den SD-Karten."""
        if self.klient is None:
            return None
        return {"netz": True, "wurzel": None, "stand": "netz",
                "build": self.mister_build,
                "name": self.t["sd_netz"] % self.klient.host}

    def sd_quellen(self):
        n = self.netz_karte()
        return self.ka_liste + ([n] if n else [])

    # ================================================== Karte pruefen
    def pr_starten(self, paket=None):
        k = self.ka_karte(self.sd_wahl)
        if k is None or k.get("netz") or self.lauf is not None:
            return
        self._lauf_starten("pruefen", PRUEF.KartenPruefung(
            k["wurzel"], self.sd_platten.get(self.sd_usb.get()),
            self.neu_build, paket))

    def _pr_ende(self, lauf, st):
        self.sd_text.configure(text="")
        self.befund = list(lauf.befund)
        if st.get("phase") == "fehler":
            self._ka_fehler(st)
        elif st.get("phase") == "fertig":
            self.pr_zeigen()
        self.ka_suchen()

    def pr_text(self):
        """[(Stufe, Satz)]"""
        raus = []
        for stufe, was, angaben in self.befund:
            s = self.t["pr_" + was]
            raus.append((stufe, s % angaben if angaben else s))
        return raus

    def _fenster(self, titel, breite, hoehe):
        F = self.F
        w = self.ctk.CTkToplevel(self.root)
        w.title(titel)
        w.configure(fg_color=F["bg"])
        x = self.root.winfo_rootx() + 80
        y = self.root.winfo_rooty() + 60
        w.geometry("%dx%d+%d+%d" % (breite, hoehe, max(0, x), max(0, y)))
        w.transient(self.root)
        return w

    def pr_zeigen(self):
        zeilen = self.pr_text()
        self.letzte_meldung = "\n".join(z for _s, z in zeilen)
        if self.still:
            return None
        F = self.F
        w = self._fenster(self.t["pr_titel"], 620, 420)
        self._label(w, self.t["pr_titel"], 18, True).pack(
            anchor="w", padx=20, pady=(16, 8))
        self._knopf(w, self.t["schliessen"], w.destroy).pack(
            side="bottom", pady=14)
        farbe = {"gut": F["gruen"], "achtung": F["gelb"],
                 "schlecht": F["rot"]}
        zeichen = {"gut": "✓", "achtung": "!", "schlecht": "✗"}
        for stufe, satz in zeilen:
            z = self.ctk.CTkFrame(w, fg_color="transparent")
            z.pack(fill="x", padx=20, pady=3)
            self._label(z, zeichen[stufe], 15, True, farbe=farbe[stufe],
                        width=24).pack(side="left", anchor="n")
            self._label(z, satz, 13, wraplength=520, justify="left").pack(
                side="left", anchor="w")
        return w

    # =========================== Spielstaende vor dem Einrichten sichern
    def ka_vorher(self, k, paket):
        """Vor dem Einrichten: Liegen Spielstaende auf der Karte, wird
        zuerst die Sicherung angeboten."""
        self.ka_k_start.configure(state="disabled")
        self.ka_k_paket.configure(state="disabled")

        def fertig(zahl):
            self.ka_zeigen()
            if not zahl:
                from tkinter import messagebox
                if messagebox.askyesno(
                        self.titel, self.t["ka_frage"] % self._ka_name(k)):
                    self.ka_starten(paket, True)
                return
            antwort = self.ka_fragen(k, zahl)
            if antwort == "ja":
                self.ka_erst_sichern(k, paket)
            elif antwort == "nein":
                self.ka_starten(paket, True)

        def fehler(e):
            self.ka_zeigen()
            self._fehler_zeigen(e)
        self.hintergrund(lambda: SICH.staende_zahl(k["wurzel"]), fertig,
                         fehler)

    def ka_fragen(self, k, zahl):
        """-> "ja", "nein" (nur nach einer zweiten Frage) oder None"""
        t, F = self.t, self.F
        w = self._fenster(t["vs_titel"], 560, 340)
        erg = [None]

        def nehmen(was):
            if was == "nein":
                from tkinter import messagebox
                if not messagebox.askyesno(
                        self.titel, t["vs_sicher"], parent=w,
                        icon="warning", default="no"):
                    return
            erg[0] = was
            w.destroy()
        z = self.ctk.CTkFrame(w, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=20, pady=16)
        self._knopf(z, t["vs_ja"], lambda: nehmen("ja"), haupt=True).pack(
            side="left")
        self._knopf(z, t["vs_nein"], lambda: nehmen("nein")).pack(
            side="left", padx=8)
        self._knopf(z, t["vs_ab"], w.destroy, width=90).pack(side="right")
        self._label(w, t["vs_titel"], 18, True).pack(
            anchor="w", padx=20, pady=(16, 8))
        self._label(w, t["vs_text"] % (zahl, self._ka_name(k),
                                       self.si_ordner()), 13,
                    farbe=F["text"], wraplength=510, justify="left").pack(
                        anchor="w", padx=20)
        w.update_idletasks()
        w.grab_set()
        self.root.wait_window(w)
        return erg[0]

    def ka_erst_sichern(self, k, paket):
        if self.lauf is not None:
            return
        self.ka_danach = (k["wurzel"], paket)
        self._lauf_starten("vorher", SICH.SicherungLauf(
            k["wurzel"], self.si_ordner()))

    def _vorher_ende(self, st):
        """Nur eine fertige, gepruefte Sicherung fuehrt zum Einrichten."""
        (wurzel, paket), self.ka_danach = self.ka_danach, None
        self.ka_text.configure(text="")
        if st.get("phase") != "fertig" or not st.get("datei"):
            if st.get("phase") == "fehler":
                self._ka_fehler(st)
            self._meldung("showwarning", self.t["vs_kein"])
            self.ka_zeigen()
            return
        self.ka_sicherung = st["datei"]
        k = self.ka_karte()
        if k is None or k["wurzel"] != wurzel:
            self.ka_zeigen()
            return
        self.ka_starten(paket, True)

    # ======================================== Cover ansehen und tauschen
    def cv_filtern(self, *_a):
        """Was die Liste zeigt: alle Spiele oder nur die ohne Cover, dazu
        der Suchtext."""
        t, b = self.t, self.cv_fbaum
        alle = self.cv_art.get() == t["cv_alle"]
        if alle and self.cv_alle_spiele is None:
            if not self._cv_alle_laden():
                self.cv_liste = []
                b.delete(*b.get_children())
                b.insert("", "end", iid="leer", tags=("leise",), values=(
                    t["me_liest"] if self.me_liest("alle", self.cv_sys)
                    else "–", "", ""))
            return
        quelle = self.cv_alle_spiele if alle else self.cv_fehlend
        such = self.cv_such.get().strip().lower()
        self.cv_liste = [x for x in quelle if not such or such in (
            x.get("anzeige") or x["name"]).lower() or such in x["name"]
            .lower()]
        fehlt = {x["pfad"] for x in self.cv_fehlend}
        self.cv_fehlend_titel.configure(
            text="%s (%d)" % (t["cv_alle"], len(self.cv_liste)) if alle
            else t["ohne_cover"] % len(self.cv_liste))
        b.delete(*b.get_children())
        for i, x in enumerate(self.cv_liste):
            b.insert("", "end", iid=str(i), values=(
                x.get("anzeige") or x["name"], os.path.basename(x["pfad"]),
                t["bild_waehlen" if x["pfad"] in fehlt else "cv_ansehen"]))
        if not self.cv_liste:
            b.insert("", "end", iid="leer", values=(
                t["me_liest"] if self.me_liest("cover", self.cv_sys) else
                t["alle_da"] if not alle and not such
                and self._sys(self.cv_sys) else "–", "", ""),
                tags=("leise",))

    def _cv_alle_laden(self):
        def fertig(liste):
            self.cv_alle_spiele = liste
            self.cv_filtern()
        return self.me_laden("alle", self.cv_sys, fertig)

    def _cv_bild(self, daten, breite=230, hoehe=300):
        """Bytes -> CTkImage, passend verkleinert. None: kein Bild."""
        if not daten:
            return None
        import dragend_kern as KERN
        try:
            from PIL import Image
            with KERN.bild_oeffnen(daten) as b:
                b = b.convert("RGB")
                f = min(breite / b.width, hoehe / b.height)
                gr = max(1, int(b.width * f)), max(1, int(b.height * f))
                if f < 1:
                    b = b.resize((gr[0] * 2, gr[1] * 2) if f < 0.5 else gr,
                                 Image.LANCZOS)
            return self.ctk.CTkImage(b, size=gr)
        except Exception:                                # noqa: BLE001
            return None

    def cv_fenster(self, i):
        """Das vorhandene Cover ansehen und gegen ein anderes tauschen."""
        s = self._sys(self.cv_sys)
        if s is None or self.klient is None \
                or not 0 <= i < len(self.cv_liste):
            return None
        self.cf_zu()
        t, F, ctk = self.t, self.F, self.ctk
        spiel = self.cv_liste[i]
        w = self._fenster(t["cf_titel"], 560, 520)
        cf = self.cf = {"w": w, "sys": s["key"], "spiel": spiel,
                        "alt": None, "neu": None, "erstes": None,
                        "laeuft": False}
        w.protocol("WM_DELETE_WINDOW", self.cf_zu)
        self._label(w, spiel.get("anzeige") or spiel["name"], 16, True,
                    wraplength=510, justify="left").pack(
                        anchor="w", padx=20, pady=(14, 8))
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=20, pady=14)
        self._knopf(z, t["cf_wahl"], self.cf_waehlen).pack(side="left")
        cf["ok"] = self._knopf(z, t["cf_tausch"], self.cf_tauschen,
                               haupt=True, state="disabled", width=110)
        cf["ok"].pack(side="left", padx=8)
        cf["zurueck"] = self._knopf(z, t["cf_zurueck"], self.cf_zurueck,
                                    state="disabled")
        cf["zurueck"].pack(side="right")
        cf["info"] = self._label(w, t["cf_hinweis"], 12, farbe=F["leise"],
                                 wraplength=510, justify="left")
        cf["info"].pack(side="bottom", anchor="w", padx=20)
        m = ctk.CTkFrame(w, fg_color="transparent")
        m.pack(fill="both", expand=True, padx=14)
        m.columnconfigure((0, 1), weight=1, uniform="cf")
        m.rowconfigure(1, weight=1)
        for sp, name in enumerate(("jetzt", "neu")):
            self._label(m, t["cf_" + name], 12, farbe=F["leise"]).grid(
                row=0, column=sp)
            r = self._karte(m)
            r.grid(row=1, column=sp, sticky="nsew", padx=6, pady=4)
            r.grid_propagate(False)
            cf["b_" + name] = self._label(
                r, t["cf_laedt"] if name == "jetzt" else "–", 13,
                farbe=F["dunkel"])
            cf["b_" + name].place(relx=0.5, rely=0.5, anchor="center")
        if self.dnd:
            for ziel in (w, m):
                try:
                    self._drop(ziel, lambda pfade, _e: self.cf_neu(pfade[0])
                               if pfade else None)
                except Exception:                        # noqa: BLE001
                    pass
        self._cf_holen()
        return cf

    def cf_zu(self):
        cf, self.cf = self.cf, None
        if cf:
            cf["w"].destroy()

    def _cf_setzen(self, wo, daten):
        cf = self.cf
        b = self._cv_bild(daten)
        cf["bild_" + wo] = b
        if b is None:
            cf["b_" + wo].configure(image="", text=self.t["cf_keins"]
                                    if wo == "jetzt" else "–")
        else:
            cf["b_" + wo].configure(image=b, text="")

    def _cf_holen(self):
        cf, k = self.cf, self.klient

        def fertig(daten):
            if self.cf is not cf:
                return
            cf["alt"] = daten
            if cf["erstes"] is None:
                cf["erstes"] = daten or b""
            self._cf_setzen("jetzt", daten)
            anders = bool(cf["erstes"]) and daten != cf["erstes"]
            cf["zurueck"].configure(state="normal" if anders else "disabled")
        self.hintergrund(lambda: k.cover_lesen(
            cf["sys"], cf["spiel"]["pfad"]), fertig)

    def cf_waehlen(self):
        from tkinter import filedialog
        p = filedialog.askopenfilename(parent=self.cf["w"], filetypes=[
            ("Bilder", "*.png *.jpg *.jpeg")])
        if p:
            self.cf_neu(p)

    def cf_neu(self, pfad):
        cf = self.cf
        if cf is None:
            return False
        daten = b""
        try:
            if os.path.getsize(pfad) <= ARB.COVER_MAX:
                with open(pfad, "rb") as f:
                    daten = f.read()
        except OSError:
            pass
        if not ARB.ist_bild(daten) or self._cv_bild(daten) is None:
            cf["info"].configure(text=self.t["nur_bild"],
                                 text_color=self.F["rot"])
            return False
        cf["neu"] = daten
        self._cf_setzen("neu", daten)
        cf["info"].configure(text=self.t["cf_hinweis"],
                             text_color=self.F["leise"])
        cf["ok"].configure(state="normal")
        return True

    def cf_tauschen(self):
        if self.cf and self.cf["neu"]:
            self._cf_schicken(self.cf["neu"], "cf_fertig")

    def cf_zurueck(self):
        if self.cf and self.cf["erstes"]:
            self._cf_schicken(self.cf["erstes"], "cf_wieder")

    def _cf_schicken(self, daten, text):
        cf, k = self.cf, self.klient
        if cf["laeuft"] or not self._bereit():
            return
        cf["laeuft"] = True
        cf["ok"].configure(state="disabled")

        def fertig(_e):
            self.letzte_meldung = self.t[text]
            self.merker.cover_da(self.me_host(k), cf["sys"],
                                 cf["spiel"]["name"])
            self.cv_stand_laden()
            if self.cf is cf:
                cf["laeuft"], cf["neu"] = False, None
                cf["info"].configure(text=self.t[text],
                                     text_color=self.F["gruen"])
                self._cf_setzen("neu", None)
                self._cf_holen()

            def sagen(x):
                if self.cf is cf and not cf["neu"]:
                    cf["info"].configure(text=self.t[text] + " " + x)
            self.minis_nach(k, cf["sys"], [cf["spiel"]["name"]], sagen)

        def fehler(e):
            if self.cf is cf:
                cf["laeuft"] = False
                cf["ok"].configure(state="normal" if cf["neu"]
                                   else "disabled")
            self.me_fehler(e, self.cv_neu_lesen)
        self.hintergrund(lambda: k.cover_hochladen(
            cf["sys"], cf["spiel"]["pfad"], daten), fertig, fehler)

    # ==================================================== Dragend Town
    def _seite_town(self, s):
        ctk, t, F = self.ctk, self.t, self.F
        self._seitenkopf(s, t["n_town"], t["tn_sub"])
        k = self._karte(s)
        k.pack(fill="x")
        self._label(k, t["tn_1"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(12, 2))
        self._label(k, t["tn_text"], 12, farbe=F["leise"], wraplength=620,
                    justify="left").pack(anchor="w", padx=16, pady=(0, 8))
        g = ctk.CTkFrame(k, fg_color="transparent")
        g.pack(anchor="w", padx=16)

        def zeile(n, name, was):
            self._label(g, t[name], 13).grid(row=n, column=0, sticky="w",
                                             padx=(0, 14), pady=4)
            was.grid(row=n, column=1, sticky="w", pady=4)

        def feld(var):
            return ctk.CTkEntry(g, textvariable=var, width=330, height=32,
                                fg_color=F["bg"], border_color=F["rand"],
                                text_color=F["text"])
        self.tn_ziel = self._menue(g, lambda: None, breite=330)
        zeile(0, "tn_ziel", self.tn_ziel)
        self.tn_adresse, self.tn_name = self.tk.StringVar(), \
            self.tk.StringVar()
        zeile(1, "tn_adresse", feld(self.tn_adresse))
        zeile(2, "tn_name", feld(self.tn_name))
        self.tn_sicht = self._menue(g, lambda: None, breite=330)
        self.tn_sicht.configure(values=[t["tn_s_" + x]
                                        for x in TOWN.SICHTBAR])
        self.tn_sicht.set(t["tn_s_online"])
        zeile(3, "tn_sicht", self.tn_sicht)
        self.tn_k_los = self._knopf(k, t["tn_los"], self.tn_anmelden,
                                    haupt=True)
        self.tn_k_los.pack(anchor="w", padx=16, pady=(10, 4))
        self.tn_info = self._label(k, "", 12, farbe=F["leise"],
                                   wraplength=620, justify="left")
        self.tn_info.pack(anchor="w", padx=16, pady=(0, 10))
        k = self._karte(s)
        k.pack(fill="x", pady=14)
        self._label(k, t["tn_2"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(12, 2))
        self._label(k, t["tn_ftext"], 12, farbe=F["leise"], wraplength=620,
                    justify="left").pack(anchor="w", padx=16)
        self._knopf(k, t["tn_oeffnen"], self.tn_fenster, haupt=True).pack(
            anchor="w", padx=16, pady=(10, 14))
        self.tn_ziele_setzen()

    def tn_ziele_setzen(self):
        """Wohin der Zugang soll: verbundener MiSTer, dann Karten mit
        Dragend."""
        ziele = {}
        n = self.netz_karte()
        if n:
            ziele[n["name"]] = n
        for k in self.ka_liste:
            if k["stand"] == "da":
                ziele[self._ka_name(k)] = k
        self.tn_ziele = ziele
        namen = list(ziele) or [self.t["tn_kein_ziel"]]
        self.tn_ziel.configure(values=namen)
        if self.tn_ziel.get() not in namen:
            self.tn_ziel.set(namen[0])
        self.tn_k_los.configure(state="normal" if ziele else "disabled")

    def _tn_sagen(self, text, farbe="leise"):
        self.tn_info.configure(text=text, text_color=self.F[farbe])

    def tn_anmelden(self, ersetzen=False):
        ziel = self.tn_ziele.get(self.tn_ziel.get())
        if ziel is None:
            return
        t = self.t
        adresse, name = self.tn_adresse.get(), self.tn_name.get()
        sicht = [x for x in TOWN.SICHTBAR
                 if t["tn_s_" + x] == self.tn_sicht.get()][0]
        self.tn_k_los.configure(state="disabled")
        self._tn_sagen(t["tn_laeuft"])
        klient, build = self.klient, self.mister_build

        def arbeit():
            if ziel.get("netz"):
                return TOWN.anmelden_netz(klient, build, adresse, name,
                                          sicht, ersetzen, self.town_pfad)
            return TOWN.anmelden_karte(ziel["wurzel"], adresse, name, sicht,
                                       self.town_pfad)

        def fertig(name_):
            self.tn_k_los.configure(state="normal")
            self._tn_sagen("")
            self._meldung("showinfo", t["tn_fertig"] % name_)

        def fehler(e):
            self.tn_k_los.configure(state="normal")
            self._tn_sagen("")
            if not isinstance(e, TOWN.TownFehler):
                self._fehler_zeigen(e)
            elif e.grund == "schon":
                if self.ja_nein(t["tn_ersetzen"] % e.zusatz):
                    self.tn_anmelden(True)
            else:
                self.letzte_meldung = t["tn_f_" + e.grund]
                self._tn_sagen(self.letzte_meldung, "rot")
        self.hintergrund(arbeit, fertig, fehler)

    def ja_nein(self, frage):
        self.letzte_meldung = frage
        if self.still:
            return False
        from tkinter import messagebox
        return messagebox.askyesno(self.titel, frage)

    def tn_fenster(self):
        try:
            TOWN.fenster_oeffnen(self.sprache)
        except OSError as e:
            self._fehler_zeigen(e)
