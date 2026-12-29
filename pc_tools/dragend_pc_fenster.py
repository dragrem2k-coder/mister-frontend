#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: zwei Fenster - "Neue Karte vorbereiten" (Mr. Fusion) und
"ROM patchen". App in dragend_pc.py erbt davon. Was dabei geschieht, steht in
dragend_pc_fusion.py und dragend_pc_patch.py.
"""
import os

import dragend_pc_fusion as FUSION
import dragend_pc_karte as KARTE
import dragend_pc_patch as PATCH
import dragend_pc_sicherung as SICH

TEXTE = {
    "de": {
        "mf_knopf": "Noch gar kein MiSTer auf der Karte? Neue Karte "
        "vorbereiten …",
        "mf_titel": "Neue Karte vorbereiten",
        "mf_sub": "Macht aus einer SD-Karte eine MiSTer-Karte, mit „Mr. "
        "Fusion“ %s vom MiSTer-Projekt. Das Programm lädt es selbst (106 MB).",
        "mf_karte": "Welche Karte?", "mf_sucht": "Suche …",
        "mf_keine": "Keine passende Karte gefunden. Es erscheinen nur "
        "SD-Karten und USB-Sticks von 2 GB bis 2 TB, nie Festplatten. Fehlt "
        "deine Karte, hilft oft ein Kartenleser für USB.",
        "mf_leer": "Auf dieser Karte ist nichts, was Windows lesen kann.",
        "mf_drauf": "Darauf liegt jetzt: %s.",
        "mf_lw": "%s „%s“, %s belegt", "mf_ohne": "ohne Buchstaben",
        "mf_weg": "DIE GANZE KARTE WIRD GELÖSCHT, auch Spiele, Cover und "
        "alles andere.",
        "mf_sichern": "Vorher die Spielstände auf den PC sichern (%s "
        "gefunden)",
        "mf_sichern_text": "Gesichert werden Spielstände und Einstellungen "
        "nach\n%s\nSpiele und Cover nicht.",
        "mf_wort": "LÖSCHEN", "mf_tippen": "Zum Bestätigen %s eintippen:",
        "mf_start": "Karte löschen und vorbereiten",
        "mf_ohne_frage": "Auf dieser Karte liegen %s Spielstände. Wirklich "
        "ohne Sicherung löschen? Sie sind dann für immer weg.",
        "mf_kein": "Die Sicherung ist nicht fertig geworden. Die Karte ist "
        "unverändert.",
        "mf_laden": "Lade Mr. Fusion … %s", "mf_entpacken": "Prüfe …",
        "mf_erlaubnis": "Windows fragt gleich, ob Dragend PC Änderungen "
        "vornehmen darf: Ja.",
        "mf_schreiben": "Schreibe auf die Karte … Nicht herausziehen!",
        "mf_vergleichen": "Lese zurück und vergleiche … Nicht herausziehen!",
        "mf_fertig": "Die Karte ist vorbereitet und geprüft.\n\nFragt "
        "Windows jetzt nach dem Formatieren: Abbrechen.\n\nSo geht es "
        "weiter:\n1. Karte in den MiSTer stecken und einschalten. Nach "
        "etwa 90 Sekunden kommt das MiSTer-Menü.\n2. MiSTer ausschalten, "
        "Karte wieder in diesen PC stecken.\n3. Hier „Neu suchen“ drücken "
        "und Dragend einrichten.",
        "mf_fertig_s": "\n\nDanach bringt die Seite „SD-Karte“ deine "
        "Spielstände zurück. Die Sicherung:\n%s",
        "mf_angehalten": "Angehalten. Die Karte ist unverändert.",
        "mf_zu": "Die Karte wird gerade beschrieben. Bitte warten, bis das "
        "fertig ist.",
        "mf_f_laden": "Mr. Fusion ließ sich nicht laden. Die Karte ist "
        "unverändert.\n\n%s",
        "mf_f_image": "Die geladene Datei stimmt nicht. Die Karte ist "
        "unverändert.",
        "mf_f_abgelehnt": "Ohne diese Erlaubnis lässt Windows die Karte "
        "nicht beschreiben. Sie ist unverändert.",
        "mf_f_rechte": "Der Teil, der die Karte beschreibt, ist nicht "
        "gestartet. Die Karte ist unverändert.",
        "mf_f_andere": "Das ist nicht mehr dieselbe Karte, oder sie steckt "
        "nicht mehr. Es ist nichts geschrieben worden.",
        "mf_f_benutzt": "Die Karte wird gerade benutzt. Bitte Explorer und "
        "andere Programme schließen, die sie offen haben. Es ist nichts "
        "geschrieben worden.\n\n%s",
        "mf_f_oeffnen": "Windows gibt die Karte nicht frei. Es ist nichts "
        "geschrieben worden.\n\n%s",
        "mf_f_schreiben": "Beim Schreiben ging etwas schief. Ist der "
        "Schreibschutz am Adapter an? Sonst ist die Karte vielleicht "
        "defekt.\n\n%s",
        "mf_f_vergleich": "Die Karte gibt etwas anderes zurück, als "
        "geschrieben wurde. Sie ist vermutlich defekt oder gefälscht. Bitte "
        "eine andere nehmen.\n\n%s",
        "mf_f_abgebrochen": "Das Schreiben ist abgebrochen. Die Karte ist "
        "so nicht zu gebrauchen, bitte noch einmal starten.",
        "mf_f_unerwartet": "Das ging schief:\n\n%s",
        "pa_knopf": "ROM patchen …", "pa_titel": "ROM patchen",
        "pa_sub": "Übersetzungen und andere Patches (IPS, UPS, BPS) auf ein "
        "Spiel anwenden. Das Original bleibt, wie es ist.",
        "pa_rom": "Spiel wählen …", "pa_patch": "Patch wählen …",
        "pa_nichts": "noch nichts gewählt", "pa_name": "Name der neuen "
        "Datei", "pa_start": "Patch anwenden",
        "pa_kopf": "Kopierer-Kopf (512 Byte) vorher entfernen – probieren, "
        "wenn das Spiel sonst nicht läuft",
        "pa_ips": "Ein IPS-Patch kann nicht prüfen, ob es das richtige Spiel "
        "ist. Bitte kurz anspielen.",
        "pa_gut": "Fertig, die Prüfsumme stimmt:\n%s",
        "pa_ips_gut": "Fertig. Ob es das richtige Spiel war, zeigt sich beim "
        "Spielen:\n%s",
        "pa_kopf_weg": "\nDer Kopierer-Kopf ist dabei entfernt worden.",
        "pa_hoch": "Weiter zum Hochladen",
        "pa_f_zu_gross": "Die Datei ist zu groß dafür.",
        "pa_f_zip_mehrere": "In der ZIP sind mehrere Dateien. Bitte vorher "
        "auspacken.",
        "pa_f_zip_leer": "In der ZIP ist nichts Passendes.",
        "pa_f_lesen": "Die Datei lässt sich nicht lesen.",
        "pa_f_fremd": "Das ist ein Patch im Format xdelta oder PPF. Das kann "
        "dieses Programm nicht.",
        "pa_f_kein_patch": "Das ist kein Patch im Format IPS, UPS oder BPS.",
        "pa_f_patch_kaputt": "Der Patch ist beschädigt.",
        "pa_f_falsches_rom": "Der Patch gehört zu einer anderen Fassung "
        "dieses Spiels. In seiner Beschreibung steht meist, zu welcher.",
        "pa_f_schon": "Dieses Spiel ist schon gepatcht.",
        "pa_f_nichts": "Der Patch ändert an dieser Datei nichts.",
        "pa_f_name": "Dieser Name geht unter Windows nicht.",
        "pa_f_schreiben": "Die neue Datei ließ sich nicht speichern."},
    "en": {
        "mf_knopf": "No MiSTer on the card yet? Prepare a new card …",
        "mf_titel": "Prepare a new card",
        "mf_sub": "Turns an SD card into a MiSTer card, using “Mr. Fusion” "
        "%s from the MiSTer project. The program downloads it (106 MB).",
        "mf_karte": "Which card?", "mf_sucht": "Searching …",
        "mf_keine": "No suitable card found. Only SD cards and USB sticks "
        "from 2 GB to 2 TB are listed, never hard drives. If your card is "
        "missing, a USB card reader often helps.",
        "mf_leer": "There is nothing on this card that Windows can read.",
        "mf_drauf": "On it now: %s.",
        "mf_lw": "%s “%s”, %s used", "mf_ohne": "no drive letter",
        "mf_weg": "THE WHOLE CARD WILL BE ERASED, including games, covers "
        "and everything else.",
        "mf_sichern": "Back up the saves to the PC first (%s found)",
        "mf_sichern_text": "Saves and settings are backed up to\n%s\nGames "
        "and covers are not.",
        "mf_wort": "ERASE", "mf_tippen": "Type %s to confirm:",
        "mf_start": "Erase and prepare the card",
        "mf_ohne_frage": "There are %s saves on this card. Really erase it "
        "without a backup? They will be gone for good.",
        "mf_kein": "The backup did not finish. The card is unchanged.",
        "mf_laden": "Downloading Mr. Fusion … %s",
        "mf_entpacken": "Checking …",
        "mf_erlaubnis": "Windows will ask whether Dragend PC may make "
        "changes: Yes.",
        "mf_schreiben": "Writing to the card … Do not remove it!",
        "mf_vergleichen": "Reading back and comparing … Do not remove it!",
        "mf_fertig": "The card is prepared and verified.\n\nIf Windows now "
        "asks to format it: Cancel.\n\nNext steps:\n1. Put the card into the "
        "MiSTer and switch it on. After about 90 seconds the MiSTer menu "
        "appears.\n2. Switch the MiSTer off and put the card back into this "
        "PC.\n3. Press “Search again” here and set up Dragend.",
        "mf_fertig_s": "\n\nAfter that, the page “SD card” brings your saves "
        "back. The backup:\n%s",
        "mf_angehalten": "Stopped. The card is unchanged.",
        "mf_zu": "The card is being written. Please wait until this is "
        "done.",
        "mf_f_laden": "Mr. Fusion could not be downloaded. The card is "
        "unchanged.\n\n%s",
        "mf_f_image": "The downloaded file is not right. The card is "
        "unchanged.",
        "mf_f_abgelehnt": "Without this permission Windows does not allow "
        "writing to the card. It is unchanged.",
        "mf_f_rechte": "The part that writes to the card did not start. The "
        "card is unchanged.",
        "mf_f_andere": "This is no longer the same card, or it has been "
        "removed. Nothing was written.",
        "mf_f_benutzt": "The card is in use. Please close Explorer and other "
        "programs that have it open. Nothing was written.\n\n%s",
        "mf_f_oeffnen": "Windows does not release the card. Nothing was "
        "written.\n\n%s",
        "mf_f_schreiben": "Something went wrong while writing. Is the write "
        "protection of the adapter on? Otherwise the card may be "
        "faulty.\n\n%s",
        "mf_f_vergleich": "The card returns something else than what was "
        "written. It is probably faulty or a fake. Please use another "
        "one.\n\n%s",
        "mf_f_abgebrochen": "Writing was interrupted. The card cannot be "
        "used like this, please start again.",
        "mf_f_unerwartet": "That went wrong:\n\n%s",
        "pa_knopf": "Patch a ROM …", "pa_titel": "Patch a ROM",
        "pa_sub": "Apply translations and other patches (IPS, UPS, BPS) to a "
        "game. The original stays as it is.",
        "pa_rom": "Choose game …", "pa_patch": "Choose patch …",
        "pa_nichts": "nothing chosen yet", "pa_name": "Name of the new file",
        "pa_start": "Apply patch",
        "pa_kopf": "Remove the copier header (512 bytes) first – try this if "
        "the game does not run otherwise",
        "pa_ips": "An IPS patch cannot check whether this is the right game. "
        "Please try it briefly.",
        "pa_gut": "Done, the checksum is right:\n%s",
        "pa_ips_gut": "Done. Whether it was the right game shows when you "
        "play it:\n%s",
        "pa_kopf_weg": "\nThe copier header has been removed.",
        "pa_hoch": "Continue to upload",
        "pa_f_zu_gross": "The file is too large for this.",
        "pa_f_zip_mehrere": "The ZIP contains several files. Please unpack "
        "it first.",
        "pa_f_zip_leer": "There is nothing suitable in the ZIP.",
        "pa_f_lesen": "The file cannot be read.",
        "pa_f_fremd": "This is a patch in the xdelta or PPF format, which "
        "this program cannot apply.",
        "pa_f_kein_patch": "This is not a patch in the IPS, UPS or BPS "
        "format.",
        "pa_f_patch_kaputt": "The patch is damaged.",
        "pa_f_falsches_rom": "The patch belongs to another version of this "
        "game. Its description usually says which one.",
        "pa_f_schon": "This game is already patched.",
        "pa_f_nichts": "The patch does not change anything in this file.",
        "pa_f_name": "This name does not work on Windows.",
        "pa_f_schreiben": "The new file could not be saved."}}
MF_ABSCHNITT = {"entpacken": "mf_entpacken", "erlaubnis": "mf_erlaubnis",
                "schreiben": "mf_schreiben",
                "vergleichen": "mf_vergleichen"}


class Fenster(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}                           # die Farben, setzt dragend_pc.py
    groesse = None                   # ebenso

    def fenster_anfang(self):
        self.mf, self.pa = None, None
        self.mf_danach = None
        self.mf_sicherung = ""

    def _offen(self, fenster):
        try:
            return bool(fenster and fenster["w"].winfo_exists())
        except self.tk.TclError:
            return False

    def _kasten(self, eltern, text):
        F = self.F
        return self.ctk.CTkCheckBox(
            eltern, text=text, font=self._schrift(13), text_color=F["text"],
            fg_color=F["akzent"], hover_color=F["akzent_hell"],
            border_color="#4b3f8f", checkbox_width=20, checkbox_height=20)

    # ============================================ Neue Karte vorbereiten
    def mf_fenster(self):
        if self.lauf is not None:
            self._meldung("showinfo", self.t["laeuft_schon"])
            return
        if self._offen(self.mf):
            self.mf["w"].lift()
            return
        t, F, ctk = self.t, self.F, self.ctk
        w = self._fenster(t["mf_titel"], 660, 560)
        m = self.mf = {"w": w, "karten": [], "staende": 0, "wurzel": None}
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=20, pady=16)
        m["start"] = self._knopf(z, t["mf_start"], self.mf_los, haupt=True,
                                 state="disabled")
        m["start"].pack(side="left")
        self._knopf(z, t["schliessen"], w.destroy, width=90).pack(
            side="right")
        self._label(w, t["mf_titel"], 18, True).pack(
            anchor="w", padx=20, pady=(16, 2))
        self._label(w, t["mf_sub"] % FUSION.FASSUNG, 12, farbe=F["leise"],
                    wraplength=610, justify="left").pack(anchor="w", padx=20)
        self._label(w, t["mf_karte"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=20, pady=(14, 4))
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(fill="x", padx=20)
        m["wahl"] = self._menue(z, self.mf_zeigen, breite=430)
        m["wahl"].pack(side="left")
        m["neu"] = self._knopf(z, t["ka_neu"], self.mf_suchen)
        m["neu"].pack(side="left", padx=8)
        m["info"] = self._label(w, "", 13, wraplength=610, justify="left")
        m["info"].pack(anchor="w", padx=20, pady=(10, 0))
        m["weg"] = self._label(w, "", 13, True, farbe=F["rot"],
                               wraplength=610, justify="left")
        m["weg"].pack(anchor="w", padx=20, pady=(8, 0))
        k = m["feld"] = ctk.CTkFrame(w, fg_color="transparent")
        m["sichern"] = self._kasten(k, t["mf_sichern"] % 0)
        m["sichern"].pack(anchor="w", padx=16, pady=3)
        m["s_text"] = self._label(k, "", 12, farbe=F["leise"],
                                  wraplength=560, justify="left")
        m["s_text"].pack(anchor="w", padx=44)
        z = m["tippen"] = ctk.CTkFrame(w, fg_color="transparent")
        self._label(z, t["mf_tippen"] % t["mf_wort"], 13).pack(side="left")
        m["wort"] = self.tk.StringVar()
        m["wort"].trace_add("write", lambda *_a: self._mf_frei())
        ctk.CTkEntry(z, textvariable=m["wort"], width=130,
                     fg_color=F["feld"], border_color=F["rand"],
                     text_color=F["text"]).pack(side="left", padx=10)
        self.mf_suchen()

    def mf_suchen(self):
        m, t = self.mf, self.t
        m["info"].configure(text=t["mf_sucht"])
        m["neu"].configure(state="disabled")

        def fertig(liste):
            if not self._offen(m):
                return
            m["karten"] = liste
            namen = [self._mf_name(d) for d in liste]
            m["neu"].configure(state="normal")
            m["wahl"].configure(values=namen or [""])
            if m["wahl"].get() not in namen or not namen:
                m["wahl"].set(namen[0] if namen else "")
            self.mf_zeigen()

        def fehler(e):
            fertig([])
            self._fehler_zeigen(e)
        self.hintergrund(lambda: FUSION.karten([self.si_ordner()]), fertig,
                         fehler)

    def _mf_name(self, d):
        wege = " ".join(x for v in d["laufwerke"] for x in v["wege"])
        return "%s  %s  (%s)" % (wege or "–", d["name"],
                                 self.groesse(d["groesse"]))

    def _mf_karte(self):
        for d in self.mf["karten"]:
            if self._mf_name(d) == self.mf["wahl"].get():
                return d
        return None

    def mf_zeigen(self):
        """Was liegt auf der gewaehlten Karte? Eine andere Wahl verlangt
        eine neue Bestaetigung."""
        m, t, d = self.mf, self.t, self._mf_karte()
        m["wort"].set("")
        m["staende"], m["wurzel"] = 0, None
        if d is None:
            m["info"].configure(text=t["mf_keine"])
            m["weg"].configure(text="")
            m["feld"].pack_forget()
            m["tippen"].pack_forget()
            return
        voll = [v for v in d["laufwerke"] if v["gesamt"]]
        m["info"].configure(text=t["mf_drauf"] % "; ".join(
            t["mf_lw"] % (" ".join(v["wege"]) or t["mf_ohne"], v["name"],
                          self.groesse(v["gesamt"] - v["frei"]))
            for v in voll) if voll else t["mf_leer"])
        m["weg"].configure(text=t["mf_weg"])
        for v in d["laufwerke"]:
            if v["wege"] and KARTE.ist_mister(v["wege"][0]):
                m["wurzel"] = v["wege"][0]
                m["staende"] = SICH.staende_zahl(m["wurzel"])
        m["tippen"].pack_forget()
        m["feld"].pack_forget()
        if m["wurzel"]:
            m["sichern"].select()
            m["sichern"].configure(text=t["mf_sichern"] % m["staende"])
            m["s_text"].configure(text=t["mf_sichern_text"]
                                  % self.si_ordner())
            m["feld"].pack(fill="x", padx=4, pady=(10, 0))
        m["tippen"].pack(anchor="w", padx=20, pady=(16, 0))

    def _mf_frei(self):
        m = self.mf
        gut = m["wort"].get().strip().upper() == self.t["mf_wort"] \
            and self._mf_karte() is not None and self.lauf is None
        m["start"].configure(state="normal" if gut else "disabled")

    def mf_los(self, bestaetigt=None):
        m, d = self.mf, self._mf_karte()
        if d is None or self.lauf is not None or m["wort"].get().strip(
                ).upper() != self.t["mf_wort"]:
            return
        sichern = bool(m["wurzel"] and m["sichern"].get())
        if m["staende"] and not sichern:
            if bestaetigt is None:
                from tkinter import messagebox
                bestaetigt = messagebox.askyesno(
                    self.t["mf_titel"], self.t["mf_ohne_frage"] % m["staende"],
                    parent=m["w"], icon="warning", default="no")
            if not bestaetigt:
                return
        wurzel = m["wurzel"]
        m["w"].destroy()
        self.mf_sicherung = ""
        self.zeige("karte")
        if sichern:
            self.mf_danach = d
            self._lauf_starten("mfvorher", SICH.SicherungLauf(
                wurzel, self.si_ordner()))
        else:
            self._mf_schreiben(d)

    def _mf_schreiben(self, d):
        self._lauf_starten("fusion", FUSION.FusionLauf(
            d, [self.si_ordner()]))

    def _mf_schreibt(self):
        """Ab der Frage von Windows laesst es sich nicht mehr anhalten."""
        return self.lauf is not None and self.lauf_art == "fusion" \
            and self.lauf.laeuft() and self.lauf.stand()["abschnitt"] in (
                "erlaubnis", "schreiben", "vergleichen")

    def _mfvorher_ende(self, st):
        """Nur eine fertige, gepruefte Sicherung fuehrt zum Loeschen."""
        d, self.mf_danach = self.mf_danach, None
        self.ka_text.configure(text="")
        if st.get("phase") != "fertig" or not st.get("datei"):
            if st.get("phase") == "fehler":
                self._ka_fehler(st)
            self._meldung("showwarning", self.t["mf_kein"])
            self.ka_zeigen()
            return
        self.mf_sicherung = st["datei"]
        self._mf_schreiben(d)

    def _mf_ende(self, st):
        t = self.t
        self.ka_text.configure(text="")
        if st.get("phase") == "fehler":
            g = t.get("mf_f_" + (st.get("grund") or "unerwartet"))
            self._meldung("showerror", g % (
                st.get("zusatz") or st.get("fehlertext") or "")
                if "%s" in g else g)
        elif st.get("phase") == "angehalten":
            self._meldung("showinfo", t["mf_angehalten"])
        else:
            if self.taskleiste:
                self.taskleiste.blinken()
            self.root.bell()
            self._meldung("showinfo", t["mf_fertig"] + (
                t["mf_fertig_s"] % self.mf_sicherung
                if self.mf_sicherung else ""))
        self.mf_sicherung = ""
        self.ka_suchen()

    # ======================================================= ROM patchen
    def pa_fenster(self):
        if self._offen(self.pa):
            self.pa["w"].lift()
            return
        t, F, ctk = self.t, self.F, self.ctk
        w = self._fenster(t["pa_titel"], 660, 500)
        p = self.pa = {"w": w, "rom": None, "patch": None, "fertig": None}
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=20, pady=16)
        p["start"] = self._knopf(z, t["pa_start"], self.pa_los, haupt=True,
                                 state="disabled")
        p["start"].pack(side="left")
        p["hoch"] = self._knopf(z, t["pa_hoch"], self.pa_hoch,
                                state="disabled")
        p["hoch"].pack(side="left", padx=8)
        self._knopf(z, t["schliessen"], w.destroy, width=90).pack(
            side="right")
        self._label(w, t["pa_titel"], 18, True).pack(
            anchor="w", padx=20, pady=(16, 2))
        self._label(w, t["pa_sub"], 12, farbe=F["leise"], wraplength=610,
                    justify="left").pack(anchor="w", padx=20, pady=(0, 10))
        for was in ("rom", "patch"):
            z = ctk.CTkFrame(w, fg_color="transparent")
            z.pack(fill="x", padx=20, pady=4)
            self._knopf(z, t["pa_" + was], lambda was=was: self._pa_waehlen(
                was), width=150).pack(side="left")
            p[was + "_text"] = self._label(z, t["pa_nichts"], 13,
                                           farbe=F["leise"])
            p[was + "_text"].pack(side="left", padx=12)
        self._label(w, t["pa_name"], 12, farbe=F["leise"]).pack(
            anchor="w", padx=20, pady=(12, 2))
        p["name"] = self.tk.StringVar()
        ctk.CTkEntry(w, textvariable=p["name"], fg_color=F["feld"],
                     border_color=F["rand"], text_color=F["text"]).pack(
            fill="x", padx=20)
        p["kopf"] = self._kasten(w, t["pa_kopf"])
        p["text"] = self._label(w, "", 13, wraplength=610, justify="left")
        p["text"].pack(anchor="w", padx=20, pady=(12, 0))
        self._drop(w, lambda pfade, _e: self.pa_dateien(pfade))

    def _pa_waehlen(self, was):
        from tkinter import filedialog
        typen = [("Patch", " ".join("*" + e for e in PATCH.PATCHES)
                  + " *.zip")] if was == "patch" else []
        d = filedialog.askopenfilename(
            parent=self.pa["w"], filetypes=typen + [("*", "*.*")])
        if d:
            self.pa_setzen(was, d)

    def pa_dateien(self, pfade):
        """Hineingezogen: Am Namen ist zu sehen, was der Patch ist."""
        for d in pfade:
            if os.path.isfile(d):
                self.pa_setzen("patch" if d.lower().endswith(PATCH.PATCHES)
                               else "rom", d)

    def pa_setzen(self, was, pfad):
        p, t = self.pa, self.t
        try:
            roh, name = PATCH.datei_lesen(pfad, was == "patch")
            if was == "patch":
                PATCH.art(roh)
        except PATCH.PatchFehler as e:
            self._pa_sagen(t["pa_f_" + e.grund], "rot")
            return
        p[was] = (pfad, name, roh)
        p[was + "_text"].configure(text=name, text_color=self.F["text"])
        self._pa_sagen("")
        p["hoch"].configure(state="disabled")
        if not (p["rom"] and p["patch"]):
            return
        p["name"].set(PATCH.name_vorschlag(p["rom"][1], p["patch"][1]))
        ips = PATCH.art(p["patch"][2]).startswith("ips")
        p["kopf"].deselect()
        p["kopf"].pack_forget()
        if ips:
            self._pa_sagen(t["pa_ips"], "gelb")
            if PATCH.hat_kopf(p["rom"][2]):
                p["kopf"].pack(anchor="w", padx=20, pady=(10, 0),
                               before=p["text"])
        p["start"].configure(state="normal")

    def _pa_sagen(self, text, farbe="text"):
        self.letzte_meldung = text
        self.pa["text"].configure(text=text, text_color=self.F[farbe])

    def pa_los(self):
        p, t = self.pa, self.t
        if not (p["rom"] and p["patch"]):
            return
        pfad, _n, rom = p["rom"]
        patch, name = p["patch"][2], p["name"].get().strip()
        ohne = bool(p["kopf"].get())
        p["start"].configure(state="disabled")

        def arbeit():
            neu, geprueft, weg = PATCH.anwenden(rom, patch, ohne)
            return PATCH.ablegen(os.path.dirname(pfad), name, neu), \
                geprueft, weg

        def fertig(erg):
            if not self._offen(p):
                return
            p["fertig"] = erg[0]
            self._pa_sagen(t["pa_gut" if erg[1] else "pa_ips_gut"] % erg[0]
                           + (t["pa_kopf_weg"] if erg[2] else ""), "gruen")
            for k in ("start", "hoch"):
                p[k].configure(state="normal")

        def fehler(e):
            if not self._offen(p):
                return
            p["start"].configure(state="normal")
            if isinstance(e, PATCH.PatchFehler):
                self._pa_sagen(t["pa_f_" + e.grund], "rot")
            else:
                self._fehler_zeigen(e)
        self.hintergrund(arbeit, fertig, fehler)

    def pa_hoch(self):
        """Das neue ROM auf der Seite "ROMs" bereitlegen."""
        pfad = self.pa["fertig"]
        self.pa["w"].destroy()
        self.zeige("rom")
        self.rom_pfade([pfad])
