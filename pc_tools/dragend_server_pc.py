#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Server: den Town-Server von Windows aus bedienen.

Nur fuer den, der den Server betreibt. Mitspieler brauchen es nicht, sie
nehmen Dragend PC. Gebraucht werden Windows 10 oder 11 (ssh steckt darin),
customtkinter und Pillow; tkinterdnd2 fuer Ziehen und Ablegen.

Die Verbindung steht in dragend_server_netz.py, was auf dem Server geschieht
in dragend_server_fern.py. Hier ist nur die Oberflaeche.
"""
import os
import sys
import threading
import time

import dragend_server_netz as NETZ
from dragend_server_netz import ServerFehler, dauer, groesse

VERSION = "1.1"
TITEL = "Dragend-Server"
SCHRIFT = "Segoe UI"
HIER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
SYMBOL_PNG = os.path.join(HIER, "dragend.png")
SYMBOL_ICO = os.path.join(HIER, "dragend.ico")
TAKT_S = 60                        # so oft sieht die Uebersicht nach

F = {"bg": "#0e0b1c", "seite": "#15112b", "karte": "#17132e",
     "rand": "#2a2350", "feld": "#1d1838", "feld2": "#241e45",
     "text": "#e9e6f7", "leise": "#9a93c2", "dunkel": "#7f78a8",
     "akzent": "#7c4dff", "akzent_hell": "#9b74ff", "tuerkis": "#22d3ee",
     "rot": "#ff7a8f", "gruen": "#3ee08f", "gelb": "#f2d14b",
     "auswahl": "#3b2a9e"}

GRUND = {
    "adresse": "Adresse oder Benutzer fehlt oder enthält Zeichen, die dort "
    "nicht hingehören.",
    "kein_ssh": "Windows findet sein ssh nicht. Einstellungen → System → "
    "Optionale Features → „OpenSSH-Client“ hinzufügen.",
    "zugang": "Der Server lässt dieses Programm noch nicht hinein. Unter "
    "„Verbindung“ einmal „Zugang einrichten“ drücken.",
    "ausweis": "Dieser PC kennt den Server noch nicht. Unter „Verbindung“ "
    "einmal „Zugang einrichten“ drücken und die Frage mit yes beantworten.",
    "ausweis_neu": "Der Server weist sich anders aus als beim letzten Mal. "
    "Nach einer Neuinstallation ist das normal, sonst nicht: Dann bitte erst "
    "klären, ob unter dieser Adresse wirklich dein Server antwortet.\n\n"
    "War es eine Neuinstallation, in PowerShell eingeben:\n"
    "ssh-keygen -R %s\nund danach „Zugang einrichten“ drücken.",
    "weg": "Der Server antwortet nicht. Ist er an und im selben Netz?",
    "zeit": "Der Server hat zu lange nichts von sich hören lassen.",
    "abgerissen": "Die Verbindung ist abgerissen.",
    "abgebrochen": "Die Übertragung ist abgebrochen.",
    "angehalten": "Angehalten.",
    "kein_python": "Auf dem Server fehlt python3.",
    "rechte": "Dafür fehlt die Freigabe. Unter „Verbindung“ einmal „Zugang "
    "einrichten“ drücken.",
    "dienst": "Das hat der Server abgelehnt.",
    "startet_nicht": "Der Dienst ist nicht wieder hochgekommen. Die letzten "
    "Zeilen aus dem Protokoll:",
    "haelt_nicht": "Der Bot ließ sich nicht anhalten. Es ist nichts "
    "verändert.",
    "alter_bot": "Dafür muss auf dem Server mindestens Bot 2.4 laufen. Unter "
    "„Bot-Update“ geht das mit einem Knopf.",
    "keine_town": "Auf dem Server gibt es noch keine Spielerdatei.",
    "kein_bot": "Auf dem Server gibt es keinen Bot unter ~/dragend-town.",
    "weg_dort": "Das gibt es dort nicht mehr. Die Liste ist neu geladen.",
    "discord": "Wer über Discord dabei ist, darf Netplay ohnehin.",
    "gesperrt": "Der Spieler ist gesperrt. Erst entsperren, dann löschen – "
    "sonst könnte er sich gleich neu anmelden.",
    "kopie": "Die Sicherung ließ sich nicht lesen. Die alten sind noch da.",
    "kaputt": "Diese Datei ist keine heile Sicherung der Town. Es ist nichts "
    "verändert.",
    "zurueckgenommen": "Mit dieser Sicherung startet der Bot nicht. Der "
    "Stand von vorher ist wieder da.",
    "kein_paket": "Das ist kein Paket des Town-Bots. Es ist nichts "
    "verändert.",
    "alter_laeuft": "Das Update hat nicht geklappt. Der alte Bot läuft "
    "wieder.",
    "beide_kaputt": "Das Update hat nicht geklappt, und auch der alte Bot "
    "startet nicht. Bitte ins Protokoll sehen.",
    "internet": "GitHub ist nicht zu erreichen oder hat Unerwartetes "
    "geschickt.",
    "keine_platte": "Die USB-Platte hängt nicht am Server.",
    "geschuetzt": "Der Ordner dragend-town gehört dem Bot. Er lässt sich "
    "hier nur ansehen und holen.",
    "platz": "Auf der Platte ist dafür nicht genug Platz.",
    "gibt_es": "Das gibt es dort schon.",
    "ist_ordner": "Dort liegt schon ein Ordner mit diesem Namen.",
    "unbekannt": "Das geht nicht.",
    "pc_datei": "Eine Datei auf diesem PC lässt sich nicht lesen oder "
    "schreiben:",
    "schluessel_anlegen": "Der Schlüssel ließ sich nicht anlegen.",
    "unerwartet": "Auf dem Server ist etwas schiefgegangen:"}
MIT_TEXT = ("dienst", "startet_nicht", "alter_laeuft", "beide_kaputt",
            "pc_datei", "unerwartet", "internet", "abgerissen",
            "schluessel_anlegen")
ORTE = {"lokal": "Server", "usb": "USB-Platte", "voll": "Volle Sicherung"}


def datum(z):
    try:
        return time.strftime("%d.%m.%Y %H:%M", time.localtime(z)) if z \
            else "–"
    except (OSError, ValueError, OverflowError):
        return "–"


class App(object):
    SEITEN = (("stand", "◈", "Übersicht"), ("proto", "≡", "Protokoll"),
              ("spieler", "☗", "Spieler"), ("chat", "✎", "Chat"),
              ("sich", "▣", "Sicherungen"), ("platte", "▤", "USB-Platte"),
              ("update", "▲", "Bot-Update"), ("verb", "◎", "Verbindung"))

    def __init__(self, root, einst_pfad=None, server=None, dnd=False,
                 web=None):
        import tkinter as tk
        from tkinter import ttk
        import customtkinter as ctk
        self.tk, self.ttk, self.ctk, self.root = tk, ttk, ctk, root
        self.einst_pfad = einst_pfad
        self.einst = NETZ.einst_lesen(einst_pfad)
        self.dnd, self.web = dnd, web or {}
        self.fest = server               # nur fuer die Pruefung
        self.still = False               # ebenso: keine Fenster
        self.antwort = True
        self.letzte_meldung = ""
        self.post = NETZ.Post()
        self.laeuft, self.stopp = None, None
        self.stand, self.stand_um, self.stand_laeuft = None, 0.0, False
        self.geladen = set()
        self.listen = {}
        self.pfad = ""
        self.nummer = {}
        ctk.set_appearance_mode("dark")
        try:
            root.configure(fg_color=F["bg"])
        except Exception:                                # noqa: BLE001
            root.configure(bg=F["bg"])
        root.title(TITEL)
        # mittig und nie groesser als der Schirm (Windows vergroessert mit)
        z = ctk.ScalingTracker.get_window_scaling(root)
        sb, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        b, h = min(1120, int(sb / z) - 20), min(740, int(sh / z) - 90)
        root.geometry("%dx%d+%d+%d" % (
            b, h, max(0, (sb - b * z) // 2), max(0, (sh - h * z) // 2 - 35)))
        root.minsize(min(980, b), min(600, h))
        self._symbol()
        self._stil()
        self._bauen()
        root.protocol("WM_DELETE_WINDOW", self.schliessen)
        self._pumpe()
        self.zeige("stand" if self.bereit() else "verb")
        self._takt()

    # ------------------------------------------------------ Grundlagen
    def _symbol(self):
        try:
            self.symbol = self.tk.PhotoImage(file=SYMBOL_PNG)
            self.root.iconphoto(True, self.symbol)
            if sys.platform == "win32":
                self.root.iconbitmap(SYMBOL_ICO)
        except Exception:                                # noqa: BLE001
            pass

    def _schrift(self, g=13, fett=False):
        return self.ctk.CTkFont(family=SCHRIFT, size=g,
                                weight="bold" if fett else "normal")

    def _stil(self):
        st = self.ttk.Style(self.root)
        try:
            st.theme_use("clam")
        except self.tk.TclError:
            pass
        st.configure("D.Treeview", background=F["karte"],
                     fieldbackground=F["karte"], foreground=F["text"],
                     rowheight=30, borderwidth=0, relief="flat",
                     font=(SCHRIFT, 10))
        st.map("D.Treeview", background=[("selected", F["auswahl"])],
               foreground=[("selected", "#ffffff")])
        st.configure("D.Treeview.Heading", background=F["feld"],
                     foreground=F["leise"], relief="flat",
                     font=(SCHRIFT, 10, "bold"))
        st.map("D.Treeview.Heading", background=[("active", F["feld2"])])
        st.layout("D.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    def _pumpe(self):
        import queue
        try:
            while True:
                fn, arg = self.post.q.get_nowait()
                if fn is None:
                    continue
                try:
                    fn(arg)
                except Exception as e:                   # noqa: BLE001
                    self.fehler(e)
        except queue.Empty:
            pass
        self.root.after(80, self._pumpe)

    def _takt(self):
        if self.seite == "stand" and self.bereit() and not self.laeuft \
                and time.monotonic() - self.stand_um > TAKT_S \
                and self.root.state() != "iconic":
            self.stand_laden(leise=True)
        self.root.after(1000, self._takt)

    def meldung(self, text, art="showinfo"):
        self.letzte_meldung = text
        if not self.still:
            from tkinter import messagebox
            getattr(messagebox, art)(TITEL, text, parent=self.root)

    def frage(self, text, warnung=False):
        self.letzte_meldung = text
        if self.still:
            return self.antwort
        from tkinter import messagebox
        return messagebox.askyesno(
            TITEL, text, parent=self.root,
            icon="warning" if warnung else "question",
            default="no" if warnung else "yes")

    def fehlertext(self, e):
        if not isinstance(e, ServerFehler):
            return "%s: %s" % (type(e).__name__, e)
        t = GRUND.get(e.grund, e.grund)
        if "%s" in t:
            t = t % (self.einst["rechner"] or "ADRESSE")
        if e.text and e.grund in MIT_TEXT:
            t += "\n\n" + e.text.strip()[-900:]
        return t

    def fehler(self, e):
        self.meldung(self.fehlertext(e), "showerror")

    def bereit(self):
        return self.fest is not None or bool(
            self.einst["rechner"] and os.path.isfile(NETZ.schluessel_pfad()))

    def server(self):
        return self.fest or NETZ.Server(self.einst["name"],
                                        self.einst["rechner"])

    # Kurze Anfragen: laufen nebenher. Kommt eine neuere derselben Art
    # dazu, zaehlt nur die.
    def hole(self, was, fertig, fehler=None, **angaben):
        if not self.bereit():
            return self.zeige("verb")
        n = self.nummer[was] = self.nummer.get(was, 0) + 1

        def nur_neueste(fn):
            return lambda arg: fn(arg) if self.nummer[was] == n else None
        self.post.arbeit(lambda: self.server().ruf(was, 45, **angaben),
                         nur_neueste(fertig),
                         nur_neueste(fehler or self.fehler))

    # Alles, was etwas veraendert oder laenger dauert: immer nur eins
    def job(self, titel, arbeit, fertig=None, haltbar=False, fehler=None):
        """arbeit(melde) im Faden. melde(text) oder melde(anteil=0..1)."""
        if not self.bereit():
            self.zeige("verb")
            return False
        if self.laeuft:
            self.meldung("Es läuft noch: %s" % self.laeuft)
            return False
        self.laeuft, self.stopp = titel, threading.Event()
        self.j_text.configure(text=titel + " …")
        self.j_balken.configure(mode="indeterminate")
        self.j_balken.start()
        if haltbar:
            self.j_halt.configure(state="normal")
            self.j_halt.pack(side="right", padx=(0, 12))
        self.jobleiste.pack(side="bottom", fill="x", padx=26, pady=(0, 16),
                             before=self.seiten[self.seite])
        letzte = [0.0]

        def melde(text=None, anteil=None):
            jetzt = time.monotonic()
            if anteil is not None and jetzt - letzte[0] < 0.1 \
                    and anteil < 1:
                return
            letzte[0] = jetzt
            self.post.q.put((lambda _a: self._job_zeigen(text, anteil),
                             None))

        def ende(fn, erg):
            self.laeuft = None
            self.j_balken.stop()
            self.j_halt.pack_forget()
            self.jobleiste.pack_forget()
            if fn:
                fn(erg)
        self.post.arbeit(lambda: arbeit(melde),
                         lambda erg: ende(fertig, erg),
                         lambda e: ende(fehler or self.fehler, e))
        return True

    def _job_zeigen(self, text, anteil):
        if not self.laeuft:
            return
        if text:
            self.j_text.configure(text=text)
        if anteil is not None:
            if self.j_balken.cget("mode") != "determinate":
                self.j_balken.stop()
                self.j_balken.configure(mode="determinate")
            self.j_balken.set(max(0.0, min(1.0, anteil)))

    def anhalten(self):
        if self.stopp:
            self.stopp.set()
            self.j_halt.configure(state="disabled")

    def schliessen(self):
        if self.laeuft and not self.frage(
                "Es läuft noch: %s\n\nTrotzdem schließen?" % self.laeuft,
                True):
            return
        self.root.destroy()

    # ------------------------------------------------------- Bausteine
    def _karte(self, eltern, **kw):
        return self.ctk.CTkFrame(eltern, fg_color=F["karte"],
                                 border_color=F["rand"], border_width=1,
                                 corner_radius=14, **kw)

    def _knopf(self, eltern, text, befehl, haupt=False, **kw):
        farben = dict(fg_color=F["akzent"], hover_color=F["akzent_hell"],
                      text_color="#ffffff") if haupt else dict(
            fg_color=F["feld"], hover_color=F["feld2"], border_width=1,
            border_color="#352d63", text_color=F["text"])
        kw.setdefault("width", 40)
        return self.ctk.CTkButton(
            eltern, text=text, command=befehl, corner_radius=9, height=34,
            text_color_disabled=F["dunkel"], font=self._schrift(13, haupt),
            **farben, **kw)

    def _label(self, eltern, text="", g=13, fett=False, farbe=None, **kw):
        return self.ctk.CTkLabel(eltern, text=text,
                                 font=self._schrift(g, fett),
                                 text_color=farbe or F["text"], **kw)

    def _kopf(self, s, titel, sub, laden=None):
        z = self._reihe(s, 0)
        self._label(z, titel, 22, True).pack(side="left")
        if laden:
            self._knopf(z, "Neu laden", laden).pack(side="right")
        self._label(s, sub, 13, farbe=F["leise"]).pack(anchor="w",
                                                       pady=(0, 12))

    def _reihe(self, eltern, pady=(0, 10), **kw):
        z = self.ctk.CTkFrame(eltern, fg_color="transparent")
        z.pack(fill="x", pady=pady, **kw)
        return z

    def _feld(self, eltern, **kw):
        return self.ctk.CTkEntry(eltern, height=34, fg_color=F["feld"],
                                 border_color=F["rand"],
                                 text_color=F["text"],
                                 font=self._schrift(13), **kw)

    def _baum(self, eltern, spalten, auswahl="browse"):
        k = self._karte(eltern)
        k.pack(fill="both", expand=True)
        r = self.tk.Frame(k, bg=F["karte"])
        r.pack(fill="both", expand=True, padx=10, pady=10)
        b = self.ttk.Treeview(r, columns=[x[0] for x in spalten],
                              show="headings", style="D.Treeview",
                              selectmode=auswahl)
        for name, titel, breite, dehnen in spalten:
            b.heading(name, text=titel, anchor="w")
            b.column(name, width=breite, stretch=dehnen, anchor="w")
        roll = self.ctk.CTkScrollbar(r, command=b.yview,
                                     button_color=F["rand"],
                                     button_hover_color=F["auswahl"])
        b.configure(yscrollcommand=roll.set)
        roll.pack(side="right", fill="y")
        b.pack(side="left", fill="both", expand=True)
        for n, f in (("leise", F["dunkel"]), ("rot", F["rot"]),
                     ("gruen", F["gruen"])):
            b.tag_configure(n, foreground=f)
        return b

    def _fuellen(self, baum, was, liste, zeile):
        """zeile(e) -> (Werte, Tag). Die Auswahl bleibt, wo sie war."""
        alt = {self._kennung(e) for e in self.gewaehlt(baum, was)}
        self.listen[was] = liste
        baum.delete(*baum.get_children())
        for i, e in enumerate(liste):
            werte, tag = zeile(e)
            baum.insert("", "end", iid=str(i), values=werte,
                        tags=(tag,) if tag else ())
        baum.selection_set([str(i) for i, e in enumerate(liste)
                            if self._kennung(e) in alt])

    @staticmethod
    def _kennung(e):
        return (e.get("ort"), e.get("id"), e.get("name"))

    def gewaehlt(self, baum, was):
        li = self.listen.get(was) or []
        return [li[int(i)] for i in baum.selection() if int(i) < len(li)]

    def _text(self, eltern):
        return self.ctk.CTkTextbox(eltern, fg_color=F["karte"],
                                   border_color=F["rand"], border_width=1,
                                   text_color=F["text"], corner_radius=14,
                                   wrap="word", font=self.ctk.CTkFont(
                                       family="Consolas", size=12))

    @staticmethod
    def _schreiben(feld, text, dazu=False):
        feld.configure(state="normal")
        if not dazu:
            feld.delete("1.0", "end")
        feld.insert("end", text)
        feld.see("end")
        feld.configure(state="disabled")

    def _bauen(self):
        ctk = self.ctk
        l = ctk.CTkFrame(self.root, width=230, corner_radius=0,
                         fg_color=F["seite"])
        l.pack(side="left", fill="y")
        l.pack_propagate(False)
        kopf = ctk.CTkFrame(l, fg_color="transparent")
        kopf.pack(fill="x", padx=14, pady=(18, 20))
        try:
            from PIL import Image
            self.logo = ctk.CTkImage(Image.open(SYMBOL_PNG), size=(42, 42))
            ctk.CTkLabel(kopf, text="", image=self.logo).pack(side="left")
        except Exception:                                # noqa: BLE001
            pass
        t = ctk.CTkFrame(kopf, fg_color="transparent")
        t.pack(side="left", padx=10)
        self._label(t, "DRAGEND-SERVER", 14, True).pack(anchor="w")
        self._label(t, "FÜR DEN BETREIBER", 9, farbe=F["tuerkis"]).pack(
            anchor="w")
        self.nav = {}
        for k, z, name in self.SEITEN:
            b = ctk.CTkButton(l, text="  %s   %s" % (z, name), anchor="w",
                              height=36, corner_radius=10,
                              fg_color="transparent",
                              hover_color=F["feld2"], text_color=F["leise"],
                              font=self._schrift(14),
                              command=lambda k=k: self.zeige(k))
            b.pack(fill="x", padx=12, pady=1)
            self.nav[k] = b
        self.unten = self._label(l, "", 12, farbe=F["leise"],
                                 wraplength=200, justify="left")
        self.unten.pack(side="bottom", anchor="w", padx=18, pady=16)
        rechts = ctk.CTkFrame(self.root, fg_color=F["bg"], corner_radius=0)
        rechts.pack(side="left", fill="both", expand=True)
        self.jobleiste = self._karte(rechts)
        self.j_text = self._label(self.jobleiste, "", 12, farbe=F["leise"],
                                  anchor="w")
        self.j_text.pack(anchor="w", padx=14, pady=(8, 0))
        z = ctk.CTkFrame(self.jobleiste, fg_color="transparent")
        z.pack(fill="x", pady=(2, 10))
        self.j_halt = self._knopf(z, "Anhalten", self.anhalten)
        self.j_balken = ctk.CTkProgressBar(z, height=8, fg_color=F["rand"],
                                           progress_color=F["tuerkis"])
        self.j_balken.pack(side="left", fill="x", expand=True, padx=14)
        self.seiten, self.seite = {}, None
        for k, _z, _n in self.SEITEN:
            s = self.seiten[k] = ctk.CTkFrame(rechts, fg_color=F["bg"],
                                              corner_radius=0)
            getattr(self, "_seite_" + k)(s)

    def zeige(self, k):
        for name, s in self.seiten.items():
            if name == k:
                s.pack(fill="both", expand=True, padx=26, pady=22)
            else:
                s.pack_forget()
            self.nav[name].configure(
                fg_color=F["auswahl"] if name == k else "transparent",
                text_color="#ffffff" if name == k else F["leise"])
        self.seite = k
        if self.bereit() and k not in self.geladen:
            self.geladen.add(k)
            {"stand": self.stand_laden, "proto": self.proto_laden,
             "spieler": self.spieler_laden, "chat": self.chat_laden,
             "sich": self.sich_laden, "platte": self.platte_laden,
             "update": self.update_laden}.get(k, lambda: None)()

    # ------------------------------------------------------- Uebersicht
    def _seite_stand(self, s):
        self._kopf(s, "Übersicht", "Läuft alles? Diese Seite sieht jede "
                   "Minute selbst nach.", self.stand_laden)
        self.st_hinweis = self._label(s, "", 13, farbe=F["gelb"],
                                      justify="left", wraplength=800)
        z = self.st_kacheln = self._reihe(s)
        self.kachel = {}
        for i, (k, titel) in enumerate((
                ("bot", "Town-Bot"), ("netplay", "Netplay-Server"),
                ("rechner", "Rechner"), ("platte", "USB-Platte"))):
            z.grid_columnconfigure(i, weight=1, uniform="k")
            r = self._karte(z)
            r.grid(row=0, column=i, sticky="nsew",
                   padx=(0 if not i else 5, 0 if i == 3 else 5))
            self._label(r, titel, 11, farbe=F["leise"]).pack(
                anchor="w", padx=14, pady=(10, 0))
            w = self._label(r, "–", 20, True)
            w.pack(anchor="w", padx=14)
            u = self._label(r, "", 12, farbe=F["leise"], justify="left",
                            wraplength=165)
            u.pack(anchor="w", padx=14, pady=(0, 12))
            self.kachel[k] = (w, u)
        z = self._reihe(s, (0, 4))
        for name, d in (("Town-Bot", "bot"), ("Netplay-Server", "netplay")):
            r = self._reihe(s, (0, 6))
            self._label(r, name, 13, True, width=130, anchor="w").pack(
                side="left")
            for text, tat in (("Neu starten", "restart"),
                              ("Anhalten", "stop"), ("Starten", "start")):
                self._knopf(r, text, lambda d=d, tat=tat: self.dienst(
                    d, tat)).pack(side="left", padx=(0, 8))
        z.destroy()
        r = self._reihe(s, (0, 12))
        self._label(r, "Rechner", 13, True, width=130, anchor="w").pack(
            side="left")
        self._knopf(r, "Neu starten", self.rechner_neu).pack(side="left",
                                                             padx=(0, 8))
        self._knopf(r, "Ubuntu aktualisieren …", lambda: self.konsole(
            "ubuntu", "stand")).pack(side="left", padx=(0, 8))
        self._knopf(r, "Konsole öffnen", lambda: self.konsole(
            "anmelden")).pack(side="left")
        self._label(s, "Gerade in der Town", 15, True).pack(anchor="w",
                                                            pady=(2, 6))
        self.st_baum = self._baum(s, (("name", "Name", 180, False),
                                      ("tut", "Macht gerade", 360, True),
                                      ("seit", "Seit", 120, False)))

    def stand_laden(self, leise=False):
        if self.stand_laeuft or not self.bereit():
            return
        self.stand_laeuft = True
        self.unten.configure(text="○ sehe nach …", text_color=F["leise"])
        self.hole("stand", self.stand_zeigen,
                  lambda e: self._stand_fehler(e, leise))

    def _stand_fehler(self, e, leise):
        self.stand_laeuft, self.stand_um = False, time.monotonic()
        self.stand = None
        self.unten.configure(text="○ nicht verbunden", text_color=F["rot"])
        for w, u in self.kachel.values():
            w.configure(text="–", text_color=F["text"])
            u.configure(text="")
        self.st_baum.delete(*self.st_baum.get_children())
        self._hinweis(self.fehlertext(e))
        if not leise:
            self.fehler(e)

    def _hinweis(self, text):
        self.st_hinweis.configure(text=text)
        if text:
            self.st_hinweis.pack(anchor="w", pady=(0, 10),
                                 before=self.st_kacheln)
        else:
            self.st_hinweis.pack_forget()

    def stand_zeigen(self, d):
        self.stand_laeuft, self.stand_um = False, time.monotonic()
        self.stand = d
        r, p = d["rechner"], d["platte"]
        self.unten.configure(text="● verbunden mit %s\nStand %s" % (
            r["name"], time.strftime("%H:%M:%S")), text_color=F["gruen"])

        def kachel(k, text, farbe, unten):
            w, u = self.kachel[k]
            w.configure(text=text, text_color=F[farbe])
            u.configure(text=unten)

        def dienst(k, zusatz):
            x = d[k]
            if not x["da"]:
                return kachel(k, "nicht da", "leise", "Kein solcher Dienst")
            if x["an"] and x["antwortet"]:
                return kachel(k, "läuft", "gruen", "seit %s%s" % (
                    dauer(x["seit"]), zusatz))
            kachel(k, "antwortet nicht" if x["an"] else "steht", "rot",
                   "Dienst läuft, sagt aber nichts" if x["an"]
                   else "Zustand: %s" % x["zustand"])
        dienst("bot", "\nFassung %s · Discord %s" % (
            d["bot"]["version"] or d["version"] or "?",
            d["discord"] or "?"))
        dienst("netplay", "")
        teile = ["seit %s" % dauer(r.get("laeuft"))]
        if r.get("ram"):
            teile.append("RAM %s frei" % groesse(r["ram"]["frei"]))
        if r.get("platz"):
            teile.append("Platte %s frei" % groesse(r["platz"]["frei"]))
        kachel("rechner", "%d °C" % round(r["grad"]) if r.get("grad")
               else "läuft", "rot" if (r.get("grad") or 0) >= 85 else "gruen",
               "\n".join(teile))
        s = d["sicherung"]
        letzte = (s["usb"] or [None])[0]
        if p["da"]:
            kachel("platte", "%s frei" % groesse(p.get("frei")), "gruen",
                   "von %s\nGesichert: %s" % (
                       groesse(p.get("gesamt")),
                       time.strftime("%d.%m. %H:%M", time.localtime(
                           letzte["zeit"])) if letzte else "noch nie"))
        else:
            kachel("platte", "fehlt" if p["eingerichtet"] else "keine",
                   "rot" if p["eingerichtet"] else "leise",
                   "Eingerichtet, hängt aber nicht am Server"
                   if p["eingerichtet"] else "Nicht eingerichtet")
        h = []
        if d.get("town"):
            h.append(GRUND.get(d["town"], ""))
        if not d["rechte"]:
            h.append("Ansehen geht, neu starten nicht: " + GRUND["rechte"])
        if r.get("neustart_noetig"):
            h.append("Ubuntu möchte nach einem Update neu gestartet werden.")
        elif r.get("updates"):
            h.append("Für Ubuntu gibt es %d Updates." % r["updates"])
        frei = (r.get("platz") or {}).get("frei")
        if frei is not None and frei < 2 << 30:
            h.append("Auf dem Server sind nur noch %s frei."
                     % groesse(frei))
        lok = (s["lokal"] or [None])[0]
        if d["version"] and (not lok or time.time() - lok["zeit"]
                             > 3 * 86400):
            h.append("Die letzte tägliche Sicherung ist älter als drei "
                     "Tage oder fehlt.")
        self._hinweis("\n".join(x for x in h if x))
        jetzt = time.time()

        def zeile(e):
            tut = {"spielt": "spielt ", "menue": "im Menü"}.get(
                e["zustand"], e["zustand"])
            if e["zustand"] == "spielt":
                tut += e["spiel"] + (" (%s)" % e["system"]
                                     if e["system"] else "")
            return (e["name"], tut, dauer(jetzt - e["seit"])
                    if e.get("seit") else ""), \
                "gruen" if e["zustand"] == "spielt" else None
        self._fuellen(self.st_baum, "online", d.get("online") or [], zeile)

    def dienst(self, name, tat):
        wer = {"bot": "Town-Bot", "netplay": "Netplay-Server"}[name]
        folge = {"bot": "Solange er steht, ist niemand in der Town.",
                 "netplay": "Laufende Netplay-Partien brechen ab."}[name]
        if tat != "start" and not self.frage("%s %s?\n\n%s" % (
                wer, "neu starten" if tat == "restart" else "anhalten",
                folge)):
            return
        self.job("%s: %s" % (wer, {"start": "startet", "stop": "hält an",
                                   "restart": "startet neu"}[tat]),
                 lambda m: self.server().ruf("dienst", 90, dienst=name,
                                             tat=tat),
                 lambda _e: self.stand_laden(),
                 fehler=lambda e: (self.stand_laden(True), self.fehler(e)))

    def rechner_neu(self):
        if self.frage("Den ganzen Server-Rechner neu starten?\n\nTown und "
                      "Netplay sind dann ein bis zwei Minuten weg.", True):
            self.job("Rechner startet neu", lambda m: self.server().ruf(
                "neustart"), lambda _e: self.meldung(
                    "Der Server startet neu. In ein bis zwei Minuten auf "
                    "„Neu laden“ drücken."))

    # -------------------------------------------------------- Protokoll
    def _seite_proto(self, s):
        self._kopf(s, "Protokoll", "Was Bot und Netplay-Server gemeldet "
                   "haben, das Neueste unten.", self.proto_laden)
        z = self._reihe(s)
        self.p_dienst = self.ctk.CTkSegmentedButton(
            z, values=["Town-Bot", "Netplay-Server"], height=34,
            command=lambda _v: self.proto_laden(), fg_color=F["feld"],
            selected_color=F["akzent"], unselected_color=F["feld"],
            selected_hover_color=F["akzent_hell"],
            unselected_hover_color=F["feld2"], font=self._schrift(13))
        self.p_dienst.set("Town-Bot")
        self.p_dienst.pack(side="left")
        self.p_fehler = self.ctk.CTkCheckBox(
            z, text="nur Fehler", command=self.proto_zeigen,
            font=self._schrift(13), text_color=F["text"],
            fg_color=F["akzent"], hover_color=F["akzent_hell"],
            border_color=F["dunkel"])
        self.p_fehler.pack(side="left", padx=16)
        self._knopf(z, "Alles kopieren", self.proto_kopieren).pack(
            side="right")
        self.p_text = self._text(s)
        self.p_text.pack(fill="both", expand=True)
        self.p_roh = ""

    def proto_laden(self):
        d = "bot" if self.p_dienst.get() == "Town-Bot" else "netplay"

        def da(e):
            self.p_roh = e["text"]
            self.proto_zeigen()
        self.hole("protokoll", da, dienst=d, n=500)

    def proto_zeigen(self):
        import re
        zeilen = self.p_roh.splitlines()
        if self.p_fehler.get():
            zeilen = [z for z in zeilen if re.search(
                r"(?i)fehler|error|traceback|failed|exception|warn", z)]
        self._schreiben(self.p_text, "\n".join(zeilen)
                        or "Nichts gefunden.")

    def proto_kopieren(self):
        self.kopieren(self.p_text.get("1.0", "end").strip())

    def kopieren(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    # ---------------------------------------------------------- Spieler
    def _seite_spieler(self, s):
        self._kopf(s, "Spieler", "Wer sich in der Town angemeldet hat, über "
                   "Discord oder ohne.", self.spieler_laden)
        z = self._reihe(s)
        self.s_such = self._feld(z, width=220,
                                 placeholder_text="Name suchen")
        self.s_such.pack(side="left")
        self.s_such.bind("<KeyRelease>", lambda _e: self.spieler_zeigen())
        self.s_offen = self.ctk.CTkSwitch(
            z, text="Anmelden ohne Discord erlauben",
            command=self.anmelden_schalten, font=self._schrift(13),
            text_color=F["text"], progress_color=F["akzent"])
        self.s_offen.pack(side="right")
        z = self._reihe(s, 0, side="bottom")
        for text, tat in (("Sperren / entsperren", "sperren"),
                          ("Netplay erlauben / nehmen", "netplay"),
                          ("Neuer Schlüssel", "schluessel"),
                          ("Chat löschen", "chat"),
                          ("Spieler löschen", "loeschen")):
            self._knopf(z, text, lambda t=tat: self.spieler_tat(t)).pack(
                side="left", padx=(0, 8), pady=(10, 0))
        self.s_baum = self._baum(s, (
            ("name", "Name", 200, True), ("art", "Dabei über", 130, False),
            ("netplay", "Netplay", 90, False),
            ("zuletzt", "Zuletzt da", 150, False),
            ("seit", "Angemeldet", 150, False),
            ("stand", "Zustand", 100, False)))
        self.s_alle = []

    def spieler_laden(self):
        def da(d):
            self.s_alle = d["liste"]
            (self.s_offen.select if d["anmelden"]
             else self.s_offen.deselect)()
            self.spieler_zeigen()
        self.hole("spieler", da)

    def spieler_zeigen(self):
        such = self.s_such.get().strip().casefold()
        self._fuellen(self.s_baum, "spieler", [
            e for e in self.s_alle if such in e["name"].casefold()],
            lambda e: ((e["name"], "Discord" if e["discord"]
                        else "ohne Discord", "ja" if e["netplay"]
                        else "nein", datum(e["zuletzt"]),
                        datum(e["angelegt"]), "gesperrt" if e["gesperrt"]
                        else ""), "rot" if e["gesperrt"] else None))

    def anmelden_schalten(self):
        an = bool(self.s_offen.get())
        if not self.job("Einstellung speichern",
                        lambda m: self.server().ruf("anmelden", an=an),
                        lambda _e: None, fehler=lambda e: (
                            self.spieler_laden(), self.fehler(e))):
            (self.s_offen.deselect if an else self.s_offen.select)()

    def spieler_tat(self, was):
        w = self.gewaehlt(self.s_baum, "spieler")
        if not w:
            return self.meldung("Erst einen Spieler in der Liste anklicken.")
        e, tat, frage = w[0], was, None
        if was == "sperren":
            if e["gesperrt"]:
                tat = "entsperren"
            else:
                frage = "%s sperren?\n\nDer Spieler kommt dann nicht mehr " \
                    "in die Town." % e["name"]
        elif was == "netplay":
            tat = "netplay_aus" if e["netplay"] else "netplay_an"
            if e["discord"]:
                return self.meldung(GRUND["discord"])
            if tat == "netplay_an":
                frage = "%s für Netplay freigeben?\n\nDamit bekommt der " \
                    "Spieler den Netplay-Schlüssel, der für alle " \
                    "derselbe ist." % e["name"]
        elif was == "schluessel":
            frage = "%s einen neuen Schlüssel geben?\n\nDer alte gilt dann " \
                "nicht mehr. Der neue muss am MiSTer eingetragen " \
                "werden." % e["name"]
        elif was == "chat":
            frage = "Alle Chat-Nachrichten von %s löschen?" % e["name"]
        elif was == "loeschen":
            if e["gesperrt"]:
                return self.meldung(GRUND["gesperrt"])
            frage = "%s ganz löschen?\n\nName, Bestenlisten-Einträge und " \
                "Zugang sind dann weg. Zurück geht es nur über eine " \
                "Sicherung." % e["name"]
        if frage and not self.frage(frage, was in ("loeschen", "sperren")):
            return

        def fertig(d):
            self.spieler_laden()
            self.geladen.discard("chat")
            if d.get("schluessel"):
                self.schluessel_zeigen(e["name"], d["schluessel"])
            elif "anzahl" in d:
                self.meldung("%d Nachrichten gelöscht." % d["anzahl"])
        self.job("%s wird geändert" % e["name"], lambda m: self.server().ruf(
            "spieler_tat", id=e["id"], name=e["name"], tat=tat), fertig,
            fehler=lambda x: (self.spieler_laden(), self.fehler(
                self._dort(x))))

    @staticmethod
    def _dort(e):
        """"weg" heisst bei einer Liste: der Eintrag, nicht der Server."""
        return ServerFehler("weg_dort") if isinstance(e, ServerFehler) \
            and e.grund == "weg" and not e.text else e

    def schluessel_zeigen(self, name, schluessel):
        self.letzte_meldung = "Neuer Schlüssel für %s" % name
        if self.still:
            return
        f = self.ctk.CTkToplevel(self.root, fg_color=F["bg"])
        f.title(TITEL)
        f.geometry("560x220")
        f.transient(self.root)
        self._label(f, "Neuer Schlüssel für %s" % name, 16, True).pack(
            anchor="w", padx=20, pady=(18, 4))
        self._label(f, "Er wird nur dieses eine Mal gezeigt. Am besten "
                    "privat schicken.", farbe=F["leise"]).pack(
            anchor="w", padx=20)
        e = self._feld(f)
        e.insert(0, schluessel)
        e.configure(state="readonly")
        e.pack(fill="x", padx=20, pady=14)
        self._knopf(f, "Kopieren", lambda: self.kopieren(schluessel),
                    True).pack(side="left", padx=20)
        self._knopf(f, "Schließen", f.destroy).pack(side="left")
        f.after(200, f.grab_set)

    # ------------------------------------------------------------- Chat
    def _seite_chat(self, s):
        self._kopf(s, "Chat", "Die letzten Nachrichten, das Neueste oben. "
                   "Was in Discord steht, löscht man dort.",
                   self.chat_laden)
        z = self._reihe(s, 0, side="bottom")
        self._knopf(z, "Nachricht löschen", self.chat_weg).pack(
            side="left", pady=(10, 0))
        self.c_baum = self._baum(s, (("zeit", "Wann", 140, False),
                                     ("name", "Name", 150, False),
                                     ("text", "Nachricht", 460, True)))

    def chat_laden(self):
        self.hole("chat", lambda d: self._fuellen(
            self.c_baum, "chat", d["liste"][::-1], lambda e: (
                (datum(e["zeit"]), e["name"], e["text"]),
                "leise" if e["art"] == "discord" else None)))

    def chat_weg(self):
        w = self.gewaehlt(self.c_baum, "chat")
        if not w:
            return self.meldung("Erst eine Nachricht anklicken.")
        if self.frage("Diese Nachricht von %s löschen?\n\n%s" % (
                w[0]["name"], w[0]["text"][:200])):
            self.job("Nachricht löschen", lambda m: self.server().ruf(
                "chat_weg", id=w[0]["id"]), lambda _d: self.chat_laden())

    # ------------------------------------------------------ Sicherungen
    def _seite_sich(self, s):
        self._kopf(s, "Sicherungen", "Spieler, Chat und Bestenlisten. Der "
                   "Bot sichert jeden Tag selbst.", self.sich_laden)
        z = self._reihe(s)
        self._knopf(z, "Jetzt sichern", self.sich_jetzt, True).pack(
            side="left", padx=(0, 8))
        self.si_voll = self._knopf(z, "Volle Sicherung mit Token …",
                                   self.sich_voll)
        self.si_voll.pack(side="left")
        self.si_info = self._label(z, "", 12, farbe=F["leise"])
        self.si_info.pack(side="right")
        z = self._reihe(s, 0, side="bottom")
        for text, fn in (("Auf den PC holen", self.sich_holen),
                         ("Ansehen", self.sich_ansehen),
                         ("Zurückspielen", self.sich_zurueck),
                         ("Vom PC zurückspielen …", self.sich_vom_pc)):
            self._knopf(z, text, fn).pack(side="left", padx=(0, 8),
                                          pady=(10, 0))
        self.si_baum = self._baum(s, (
            ("zeit", "Von wann", 150, False), ("ort", "Liegt auf", 140,
                                               False),
            ("art", "Art", 230, True), ("name", "Datei", 260, True),
            ("gr", "Größe", 90, False)))

    def sich_laden(self):
        def art(e):
            if e["ort"] == "voll":
                return "alles, mit Token und Schlüsseln"
            if e["name"].startswith("vor_update"):
                return "vor einem Bot-Update"
            if e["name"].startswith("vor_zurueck"):
                return "vor dem Zurückspielen"
            return "täglich"

        def da(d):
            li = [dict(e, ort=o) for o in ("lokal", "usb", "voll")
                  for e in d[o]]
            li.sort(key=lambda e: e["zeit"], reverse=True)
            self.si_info.configure(
                text="" if d["usb_da"] else "USB-Platte hängt nicht dran"
                if d["usb_an"] else "Keine USB-Platte eingerichtet",
                text_color=F["rot"] if d["usb_an"] else F["leise"])
            self.si_voll.configure(state="normal" if d["voll_geht"]
                                   else "disabled")
            self._fuellen(self.si_baum, "sich", li, lambda e: (
                (datum(e["zeit"]), ORTE[e["ort"]], art(e), e["name"],
                 groesse(e["groesse"])), None))
        self.hole("sicherungen", da)

    def _sich_wahl(self, voll=False):
        w = self.gewaehlt(self.si_baum, "sich")
        if not w:
            self.meldung("Erst eine Sicherung in der Liste anklicken.")
        elif w[0]["ort"] == "voll" and not voll:
            self.meldung("Eine volle Sicherung ist für den Umzug auf einen "
                         "neuen Rechner gedacht. Hier lässt sie sich nur "
                         "holen.")
        else:
            return w[0]

    def sich_jetzt(self):
        def fertig(d):
            self.sich_laden()
            self.meldung("Gesichert: %s%s" % (d["name"], {
                None: "", True: "\nAuch auf der USB-Platte.",
                False: "\nAuf die USB-Platte ging es nicht. Hängt sie "
                "dran?"}[d["usb"]]))
        self.job("Sicherung läuft", lambda m: self.server().ruf(
            "sichern", 120), fertig)

    def sich_voll(self):
        if self.frage("Die volle Sicherung enthält auch Bot-Token und "
                      "Schlüssel. Sie ist für den Umzug auf einen neuen "
                      "Rechner gedacht und gehört in keine fremden "
                      "Hände.\n\nAnlegen?"):
            self.konsole("voll", "sich")

    def ordner_fragen(self):
        """Wohin auf dem PC? Merkt sich den letzten Ordner."""
        if self.still:
            return self.einst["ordner"]
        from tkinter import filedialog
        o = filedialog.askdirectory(
            parent=self.root, title="Wohin auf diesem PC?",
            initialdir=self.einst["ordner"] or os.path.expanduser("~"))
        if o:
            self.einst["ordner"] = os.path.normpath(o)
            NETZ.einst_schreiben(self.einst, self.einst_pfad)
        return os.path.normpath(o) if o else ""

    def _holen(self, **angaben):
        ordner = self.ordner_fragen()
        if not ordner:
            return
        stopp = threading.Event()

        def arbeit(m):
            return self.server().holen(ordner, lambda b, g, n: m(
                "Hole %s von %s" % (groesse(b), groesse(g)),
                b / float(g or 1)), stopp, **angaben)

        def fertig(erg):
            neu, n, kaputt = erg
            t = "%d Datei%s geholt nach\n%s" % (
                n, "" if n == 1 else "en", ordner)
            if kaputt:
                t += "\n\n%d ließen sich nicht lesen und fehlen." % kaputt
            self.meldung(t, "showwarning" if kaputt else "showinfo")
        if self.job("Hole vom Server", arbeit, fertig, True,
                    lambda e: self.fehler(self._dort(e))):
            self.stopp = stopp

    def sich_holen(self):
        e = self._sich_wahl(True)
        if e:
            self._holen(ort=e["ort"], name=e["name"])

    def sich_ansehen(self):
        e = self._sich_wahl()
        if e:
            self.job("Sehe in die Sicherung", lambda m: self.server().ruf(
                "ansehen", ort=e["ort"], name=e["name"]),
                lambda d: self.meldung(self._inhalt(d)),
                fehler=lambda x: self.fehler(self._dort(x)))

    @staticmethod
    def _inhalt(d):
        return "Darin: %d Spieler (jetzt sind es %d), %d Einträge im " \
            "Verlauf, der letzte vom %s." % (
                d["spieler"], d["jetzt"], d["verlauf"], datum(d["zuletzt"]))

    def sich_zurueck(self):
        e = self._sich_wahl()
        if e:
            self._zurueck(None, "%s (%s)" % (e["name"], ORTE[e["ort"]]),
                          ort=e["ort"], name=e["name"])

    def sich_vom_pc(self, pfad=None):
        if not pfad:
            from tkinter import filedialog
            pfad = filedialog.askopenfilename(
                parent=self.root, title="Sicherung wählen",
                initialdir=self.einst["ordner"] or None,
                filetypes=[("Sicherung der Town", "*.db")])
        if not pfad:
            return
        try:
            with open(pfad, "rb") as f:
                roh = f.read()
        except OSError as e:
            return self.fehler(ServerFehler("pc_datei", str(e)))
        self._zurueck(roh, os.path.basename(pfad), ort="pc")

    def _zurueck(self, roh, titel, **wo):
        """Erst ansehen, dann mit dem Inhalt vor Augen fragen."""
        def ruf(was, m=None):
            zeile = (lambda d: m(d.get("zeile"))) if m else None
            if roh is None:
                return self.server().ruf(was, 180, zeile=zeile, **wo)
            return self.server().mit_datei(was, roh, 180, zeile=zeile, **wo)

        def fertig(d):
            self.geladen -= {"spieler", "chat"}
            self.sich_laden()
            self.meldung("Zurückgespielt, der Bot läuft wieder.\n\nDer "
                         "Stand von vorher liegt auf dem Server als\n%s"
                         % d["vorher"])

        def gesehen(d):
            if self.frage("%s zurückspielen?\n\n%s\n\nAlles, was seitdem "
                          "dazukam, ist danach nicht mehr in der Town. Der "
                          "jetzige Stand wird vorher gesichert, der Bot "
                          "startet dabei neu." % (titel, self._inhalt(d)),
                          True):
                self.job("Spiele zurück", lambda m: ruf("zurueck", m),
                         fertig, fehler=self._mittendrin)
        self.job("Sehe in die Sicherung", lambda m: ruf("ansehen"), gesehen,
                 fehler=lambda x: self.fehler(self._dort(x)))

    def _mittendrin(self, e):
        """Riss die Verbindung ab, macht der Server trotzdem zu Ende."""
        if isinstance(e, ServerFehler) and e.grund in ("abgerissen", "weg",
                                                       "zeit"):
            return self.meldung(
                "Die Verbindung ist abgerissen. War der Server schon dabei, "
                "macht er allein zu Ende.\n\nIn einer Minute in der "
                "Übersicht nachsehen, ob der Bot läuft.", "showwarning")
        self.fehler(self._dort(e))

    # ------------------------------------------------------- USB-Platte
    def _seite_platte(self, s):
        self._kopf(s, "USB-Platte", "Die Festplatte am Server. Der Ordner "
                   "dragend-town gehört dem Bot und ist geschützt.",
                   self.platte_laden)
        z = self._reihe(s)
        self._knopf(z, "↑", self.platte_hoch).pack(side="left", padx=(0, 8))
        self.u_pfad = self._label(z, "/", 14, True)
        self.u_pfad.pack(side="left")
        self.u_frei = self._label(z, "", 12, farbe=F["leise"])
        self.u_frei.pack(side="right")
        z2 = self._reihe(s, 0, side="bottom")
        self._knopf(z2, "Platte einrichten …", lambda: self.konsole(
            "usb", "platte")).pack(side="left", padx=(0, 8), pady=(8, 0))
        self._knopf(z2, "Platte abmelden …", self.platte_ab).pack(
            side="left", pady=(8, 0))
        if self.dnd:
            self._label(z2, "Dateien lassen sich auch in die Liste ziehen.",
                        12, farbe=F["leise"]).pack(side="right",
                                                   pady=(8, 0))
        z = self._reihe(s, 0, side="bottom")
        for text, fn in (("Auf den PC holen", self.platte_holen),
                         ("Dateien hinauf …", lambda: self.platte_rauf(
                             False)),
                         ("Ordner hinauf …", lambda: self.platte_rauf(True)),
                         ("Neuer Ordner …", self.platte_neu),
                         ("Löschen", self.platte_weg),
                         ("Papierkorb leeren", self.platte_leeren)):
            self._knopf(z, text, fn).pack(side="left", padx=(0, 8),
                                          pady=(10, 0))
        self.u_baum = self._baum(s, (("name", "Name", 420, True),
                                     ("gr", "Größe", 110, False),
                                     ("zeit", "Geändert", 150, False)),
                                 "extended")
        self.u_baum.bind("<Double-1>", self._platte_doppelt)
        if self.dnd:
            try:
                from tkinterdnd2 import DND_FILES
                self.u_baum.drop_target_register(DND_FILES)

                def ab(e):
                    # erst zurueck, dann fragen: der Explorer wartet sonst
                    p = list(self.root.tk.splitlist(e.data))
                    self.root.after(50, lambda: self.hinauf(p))
                    return e.action
                self.u_baum.dnd_bind("<<Drop>>", ab)
            except Exception:                            # noqa: BLE001
                pass

    def platte_laden(self, pfad=None):
        ziel = self.pfad if pfad is None else pfad

        def da(d):
            self.pfad = ziel
            self.u_pfad.configure(text="/" + ziel)
            self.u_frei.configure(text="%s frei von %s%s" % (
                groesse(d.get("frei")), groesse(d.get("gesamt")),
                " · zeige die ersten %d" % len(d["liste"]) if d["mehr"]
                else ""), text_color=F["leise"])
            self._fuellen(self.u_baum, "platte", d["liste"], lambda e: (
                (("▸  " if e["ordner"] else "    ") + e["name"],
                 "" if e["ordner"] else groesse(e["groesse"]),
                 datum(e["zeit"])), None))

        def nicht(e):
            if isinstance(e, ServerFehler) and e.grund == "keine_platte":
                self.pfad = ""
                self.u_pfad.configure(text="/")
                self.u_frei.configure(text=GRUND["keine_platte"],
                                      text_color=F["rot"])
                self._fuellen(self.u_baum, "platte", [], None)
            elif isinstance(e, ServerFehler) and e.grund == "weg" \
                    and not e.text and ziel:
                self.platte_laden("")
            else:
                self.fehler(e)
        self.hole("ordner", da, nicht, pfad=ziel)

    def _platte_doppelt(self, e):
        i = self.u_baum.identify_row(e.y)
        if i:
            x = self.listen["platte"][int(i)]
            if x["ordner"]:
                self.platte_laden(self._dorthin(x["name"]))

    def _dorthin(self, name):
        return (self.pfad + "/" + name).strip("/")

    def platte_hoch(self):
        if self.pfad:
            self.platte_laden(self.pfad.rpartition("/")[0])

    def _platte_wahl(self):
        w = self.gewaehlt(self.u_baum, "platte")
        if not w:
            self.meldung("Erst etwas in der Liste anklicken. Mit Strg geht "
                         "auch mehreres.")
        return w

    def platte_holen(self):
        w = self._platte_wahl()
        if w:
            self._holen(pfade=[self._dorthin(e["name"]) for e in w])

    def _geschuetzt(self):
        if self.pfad.split("/")[0].lower() == "dragend-town":
            self.meldung(GRUND["geschuetzt"])
            return True

    def platte_rauf(self, ordner):
        if self._geschuetzt():
            return
        from tkinter import filedialog
        if ordner:
            o = filedialog.askdirectory(parent=self.root,
                                        title="Welcher Ordner?")
            p = [o] if o else []
        else:
            p = list(filedialog.askopenfilenames(parent=self.root,
                                                 title="Welche Dateien?"))
        self.hinauf(p)

    def hinauf(self, pfade):
        pfade = [os.path.normpath(p) for p in pfade if os.path.exists(p)]
        if not pfade or self._geschuetzt():
            return
        if any(not os.path.basename(p) for p in pfade):
            return self.meldung("Ein ganzes Laufwerk geht nicht. Bitte "
                                "Ordner oder Dateien wählen.")
        ziel, stopp = self.pfad, threading.Event()

        def los(d):
            if d["da"] and not self.frage(
                    "Das gibt es dort schon:\n\n%s%s\n\nGleichnamige "
                    "Dateien ersetzen?" % ("\n".join(d["da"][:8]),
                                           "\n…" if len(d["da"]) > 8
                                           else ""), True):
                return

            def arbeit(m):
                return self.server().hoch(pfade, ziel, lambda b, g, n: m(
                    "Schicke %s von %s" % (groesse(b), groesse(g)),
                    b / float(g or 1)), stopp)

            def ende(e):
                self.platte_laden()
                self.fehler(self._dort(e))
            if self.job("Schicke auf die Platte", arbeit, lambda n: (
                    self.platte_laden(), self.meldung(
                        "%d Datei%s auf der Platte." % (
                            n, "" if n == 1 else "en"))), True, ende):
                self.stopp = stopp
        self.hole("gibt_es", los, ziel=ziel,
                  namen=[os.path.basename(p) for p in pfade])

    def platte_neu(self, name=None):
        if self._geschuetzt():
            return
        if name is None:
            name = self.ctk.CTkInputDialog(
                title=TITEL, text="Name des neuen Ordners:",
                fg_color=F["bg"], button_fg_color=F["akzent"]).get_input()
        if name and name.strip():
            self.job("Ordner anlegen", lambda m: self.server().ruf(
                "neuer_ordner", pfad=self.pfad, name=name),
                lambda _d: self.platte_laden())

    def _loeschen(self, pfade, endgueltig):
        self.job("Lösche", lambda m: self.server().ruf(
            "loeschen", 600, pfade=pfade, endgueltig=endgueltig),
            lambda _d: self.platte_laden(),
            fehler=lambda e: (self.platte_laden(), self.fehler(
                self._dort(e))))

    def platte_weg(self):
        if self._geschuetzt():
            return
        w = self._platte_wahl()
        if not w:
            return
        pfade = [self._dorthin(e["name"]) for e in w]
        if any(p.split("/")[0].lower() == "dragend-town" for p in pfade):
            return self.meldung(GRUND["geschuetzt"])
        if "Papierkorb" in pfade:
            return self.meldung("Dafür gibt es „Papierkorb leeren“.")
        fest = self.pfad.split("/")[0] == "Papierkorb"
        namen = "\n".join(e["name"] for e in w[:8]) + (
            "\n…" if len(w) > 8 else "")
        if self.frage(("Endgültig löschen?\n\n%s\n\nDas lässt sich nicht "
                       "zurücknehmen." if fest else "In den Papierkorb der "
                       "Platte?\n\n%s") % namen, fest):
            self._loeschen(pfade, fest)

    def platte_leeren(self):
        if self.frage("Den Papierkorb der USB-Platte leeren?\n\nWas darin "
                      "liegt, ist danach endgültig weg.", True):
            self._loeschen(["Papierkorb"], True)

    def platte_ab(self):
        if self.frage("Die USB-Platte abmelden?\n\nDer Bot sichert dann nur "
                      "noch auf dem Server. Auf der Platte bleibt alles, "
                      "wie es ist."):
            self.konsole("usb_ab", "platte")

    # ------------------------------------------------------- Bot-Update
    def _seite_update(self, s):
        self._kopf(s, "Bot-Update", "Vorher werden die Spieler gesichert. "
                   "Startet der neue Bot nicht, kommt der alte zurück.",
                   self.update_laden)
        k = self._karte(s)
        k.pack(fill="x", pady=(0, 12))
        self.b_da = self._label(k, "Auf dem Server: –", 15, True)
        self.b_da.pack(anchor="w", padx=16, pady=(12, 0))
        self.b_neu = self._label(k, "Auf GitHub: –", 13, farbe=F["leise"])
        self.b_neu.pack(anchor="w", padx=16, pady=(0, 8))
        z = self._reihe(k, (0, 14), padx=16)
        self.b_knopf = self._knopf(z, "Von GitHub aufspielen",
                                   self.update_github, True)
        self.b_knopf.pack(side="left", padx=(0, 8))
        self._knopf(z, "Paket vom PC …", self.update_datei).pack(side="left")
        self.b_text = self._text(s)
        self.b_text.pack(fill="both", expand=True)
        self._schreiben(self.b_text, "Hier steht nachher, was geschieht.")
        self.v_da = self.v_neu = ""

    def update_laden(self):
        def da(d):
            self.v_da = d["bot"]["version"] or d["version"]
            self.b_da.configure(text="Auf dem Server: %s" % (
                "Bot " + self.v_da if self.v_da else "kein Bot"))
            self._update_text()
            self.stand_zeigen(d)
        self.hole("stand", da, lambda e: self._stand_fehler(e, False))

        def neu(v):
            self.v_neu = v
            self._update_text()
        self.post.arbeit(lambda: NETZ.github_version(**self.web), neu,
                         lambda e: self.b_neu.configure(
                             text="GitHub ist gerade nicht zu erreichen.",
                             text_color=F["rot"]))

    def _update_text(self):
        if self.v_neu:
            neuer = self.v_da and NETZ.neuer(self.v_neu, self.v_da)
            self.b_neu.configure(text="Auf GitHub: Bot %s%s" % (
                self.v_neu, "" if not self.v_da else " – neuer als deiner"
                if neuer else " – du bist auf dem neuesten Stand"
                if self.v_neu == self.v_da else " – älter als deiner"),
                text_color=F["gelb"] if neuer else F["leise"])

    def _update_frage(self, v, woher):
        art = "aufspielen" if NETZ.neuer(v, self.v_da) or not self.v_da \
            else "noch einmal aufspielen" if v == self.v_da \
            else "aufspielen, obwohl er ÄLTER ist als deiner (%s)" % self.v_da
        return self.frage("Bot %s (%s) %s?\n\nDie Town ist dabei kurz weg."
                          % (v, woher, art), NETZ.neuer(self.v_da, v))

    def update_github(self):
        if not self.v_neu:
            self.update_laden()
            return self.meldung("GitHub hat noch nicht geantwortet. Gleich "
                                "noch einmal probieren.")
        if self._update_frage(self.v_neu, "von GitHub"):
            self._update(lambda m: NETZ.github_paket(
                melden=lambda t: m("  " + t), **self.web)[0])

    def update_datei(self, pfad=None):
        if not pfad:
            from tkinter import filedialog
            pfad = filedialog.askopenfilename(
                parent=self.root, title="Paket des Town-Bots",
                filetypes=[("Linux-Paket", "*.tar.gz *.tgz")])
        if not pfad:
            return
        try:
            roh, v = NETZ.paket_lesen(pfad)
        except ServerFehler as e:
            return self.fehler(e)
        if self._update_frage(v, os.path.basename(pfad)):
            self._update(lambda m: roh)

    def _update(self, paket):
        zu = [False]

        def zeigen(t):
            self._schreiben(self.b_text, t + "\n", True)

        def zeile(m, t):
            # Der Schluss des Installers erklaert die erste Einrichtung
            if t.startswith("Fertig. So geht es weiter"):
                zu[0] = True
            elif t.startswith(("Starte den Bot", "Das ging nicht")):
                zu[0] = False
            if not zu[0] and t.strip():
                m(t.strip())
                self.post.q.put((zeigen, t.rstrip()))

        def arbeit(m):
            roh = paket(lambda t: zeile(m, t))
            return self.server().mit_datei(
                "update", roh, 900, zeile=lambda d: zeile(
                    m, d.get("zeile") or ""))

        def fertig(d):
            zeigen("Bot %s läuft." % d["version"])
            self.update_laden()
            self.geladen -= {"sich", "spieler", "chat"}
            self.meldung("Bot %s läuft." % d["version"])

        def nicht(e):
            zeigen(self.fehlertext(e))
            self.update_laden()
            self._mittendrin(e)
        if not self.laeuft:
            self._schreiben(self.b_text, "")
        self.job("Bot-Update", arbeit, fertig, fehler=nicht)

    # ------------------------------------------------------- Verbindung
    def _seite_verb(self, s):
        self._kopf(s, "Verbindung", "Einmal einrichten, danach geht alles "
                   "ohne Passwort.")
        k = self._karte(s)
        k.pack(fill="x", pady=(0, 12))
        z = self._reihe(k, (14, 6), padx=16)
        self._label(z, "Adresse des Servers", width=160, anchor="w").pack(
            side="left")
        self.v_rechner = self._feld(z, width=260,
                                    placeholder_text="z. B. 192.168.1.20")
        self.v_rechner.pack(side="left")
        z = self._reihe(k, (0, 10), padx=16)
        self._label(z, "Benutzer dort", width=160, anchor="w").pack(
            side="left")
        self.v_name = self._feld(z, width=260,
                                 placeholder_text="dein Linux-Benutzername")
        self.v_name.pack(side="left")
        for feld, w in ((self.v_rechner, "rechner"), (self.v_name, "name")):
            if self.einst[w]:
                feld.insert(0, self.einst[w])
        z = self._reihe(k, (0, 14), padx=16)
        self._knopf(z, "Zugang einrichten", self.zugang, True).pack(
            side="left", padx=(0, 8))
        self._knopf(z, "Verbindung testen", self.testen).pack(
            side="left", padx=(0, 8))
        self._knopf(z, "Zugang entfernen …", self.zugang_weg).pack(
            side="left")
        self._label(s, "So geht „Zugang einrichten“", 15, True).pack(
            anchor="w", pady=(4, 4))
        self._label(s, (
            "1.  Es öffnet sich ein schwarzes Fenster. Beim ersten Mal fragt "
            "es, ob du dem Server traust: yes eintippen, Enter.\n"
            "2.  Dein Linux-Passwort eintippen, Enter. Man sieht dabei "
            "nichts, das ist normal.\n"
            "3.  Für die Freigabe fragt Linux es noch einmal. Danach steht "
            "dort FERTIG.\n"
            "4.  Zurück hier prüft das Programm die Verbindung selbst.\n\n"
            "Dein Passwort sieht nur Linux, dieses Programm nicht. Es legt "
            "auf diesem PC einen eigenen Schlüssel an (.ssh\\dragend_server)"
            " und darf damit ohne Passwort nur Town-Bot und Netplay-Server "
            "starten und anhalten und den Rechner neu starten.\n\n"
            "Wer an diesen PC kommt, kommt damit auch auf den Server. Gibst "
            "du den PC her, vorher „Zugang entfernen“ drücken."),
            13, farbe=F["leise"], justify="left", wraplength=800).pack(
            anchor="w")
        self._label(s, "%s %s" % (TITEL, VERSION), 11,
                    farbe=F["dunkel"]).pack(side="bottom", anchor="w")

    def verb_merken(self):
        rechner = self.v_rechner.get().strip()
        name = self.v_name.get().strip()
        if not NETZ.ziel_gut(name, rechner):
            self.meldung(GRUND["adresse"], "showwarning")
            return False
        if (rechner, name) != (self.einst["rechner"], self.einst["name"]):
            self.einst.update(rechner=rechner, name=name)
            NETZ.einst_schreiben(self.einst, self.einst_pfad)
            self._vergessen()
        return True

    def _vergessen(self):
        self.geladen.clear()
        self.stand, self.stand_laeuft, self.pfad = None, False, ""
        for k in self.nummer:             # Antworten vom alten Server
            self.nummer[k] += 1

    def testen(self):
        if not self.verb_merken():
            return
        if not self.bereit():
            return self.meldung(GRUND["zugang"])

        def da(d):
            self.stand_zeigen(d)
            self._vergessen()
            self.stand = d
            self.meldung("Verbunden mit %s (%s).%s" % (
                d["rechner"]["name"], d["rechner"]["system"],
                "" if d["rechte"] else "\n\nDie Freigabe fehlt noch: "
                "Ansehen geht, neu starten nicht."))
            self.zeige("stand")
        self.job("Verbindung testen", lambda m: self.server().ruf(
            "stand", 45), da)

    def zugang(self):
        if self.verb_merken():
            self.konsole("einrichten", danach=self.testen)

    def zugang_weg(self):
        if self.bereit() and self.frage(
                "Schlüssel und Freigabe vom Server entfernen?\n\nDanach "
                "kommt dieses Programm nicht mehr auf den Server.", True):
            def danach():
                self._vergessen()
                self.unten.configure(text="○ nicht verbunden",
                                     text_color=F["leise"])
                self.zeige("verb")
            self.konsole("entfernen", danach=danach)

    def konsole(self, was, seite=None, danach=None):
        """Ein Konsolenfenster oeffnen; ist es zu, geht es hier weiter."""
        if was != "einrichten" and not self.bereit():
            return self.zeige("verb")
        try:
            p = self.fest.konsole(was) if self.fest else NETZ.Server(
                self.einst["name"], self.einst["rechner"]).konsole(was)
        except (ServerFehler, OSError) as e:
            return self.fehler(e)

        def zu(_e):
            if danach:
                danach()
            elif seite:
                self.geladen.discard(seite)
                if self.seite == seite:
                    self.zeige(seite)
        self.post.arbeit(p.wait, zu)


def fenster_bauen():
    """Mit Ziehen und Ablegen, wenn tkinterdnd2 da ist. -> (Fenster, dnd)"""
    import customtkinter as ctk
    try:
        from tkinterdnd2 import TkinterDnD
    except Exception:                                    # noqa: BLE001
        return ctk.CTk(), False

    class Fenster(ctk.CTk, TkinterDnD.DnDWrapper):
        pass
    root = Fenster()
    try:
        root.TkdndVersion = TkinterDnD._require(root)
        return root, True
    except Exception:                                    # noqa: BLE001
        return root, False


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Dragend.Server")
        except Exception:                                # noqa: BLE001
            pass
    root, dnd = fenster_bauen()
    App(root, dnd=dnd)
    root.mainloop()


if __name__ == "__main__":
    main()
