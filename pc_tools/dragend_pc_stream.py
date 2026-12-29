#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.1: die Seite "Streamer".

Die wichtigsten Schalter des Stream-Overlays (Tasten-Anzeige, Timer,
Todeszaehler, Chat-Abstimmung) und die Knoepfe fuer Timer und Tode. Alles
Weitere stellt man im Browser ein, die Seite oeffnet ihn.

Gesprochen wird mit dem Overlay selbst (stream_server.py am MiSTer, Port
8080), so wie es seine eigenen Webseiten tun. Das geht ab Build 473. Seine
Einstellungen enthalten das OBS-Passwort: Es wird gleich beim Lesen
weggelassen, und geschickt wird immer nur der eine geaenderte Wert.
App in dragend_pc.py erbt von Stream.
"""
import http.client
import json
import re
import socket
import threading
import time
import webbrowser

PORT = 8080
PAUSE = 3.0                          # bis zum naechsten Versuch
SCHALTER = ("show_pad", "show_timer", "show_tode", "pad_eins", "snac_pad",
            "pad_kuerzel")
AB = {"snac_pad": 481, "pad_eins": 482}     # spaeter dazugekommen
WERTE = SCHALTER + ("timer_art", "twitch_kanal")
AKTIONEN = ("tod_plus", "tod_minus", "tod_null", "timer", "timer_null")
KANAL = re.compile(r"^[a-z0-9_]{2,25}$")          # wie fe/streamer.py

TEXTE = {
    "de": {
        "n_stream": "Streamer",
        "st_sub": "Das Stream-Overlay für OBS: die wichtigsten Schalter, "
        "Timer und Todeszähler.",
        "st_erst": "Erst unten links mit dem MiSTer verbinden.",
        "st_sucht": "Suche das Overlay …",
        "st_aus": "Das Overlay antwortet nicht. Einschalten am MiSTer: System → "
        "Netzwerk & Stream → Stream-Overlay, danach Dragend neu starten.",
        "st_alt": "Dieses Overlay kennt die Schalter noch nicht. Nötig ist "
        "Dragend ab Build 473.",
        "st_da": "Das Overlay läuft.",
        "st_da_spiel": "Das Overlay läuft. Zuletzt gespielt: %s",
        "st_admin": "Einstellen im Browser", "st_steuern":
        "Bedienen im Browser", "st_obs": "Adresse für OBS kopieren",
        "st_obs_ok": "Kopiert: %s – in OBS als Browser-Quelle eintragen.",
        "st_1": "Im Stream zeigen", "st_show_pad": "Tasten-Anzeige",
        "st_show_timer": "Timer", "st_show_tode": "Todeszähler",
        "st_pad_eins": "Nur ein Pad zeigen", "st_snac_pad":
        "SNAC-Pads (Beta)", "st_ab": "%s – ab Build %d",
        "st_pad_kuerzel": "Auch am Pad bedienen (Select halten + Richtung)",
        "st_art": "Der Timer läuft", "st_hand": "von Hand",
        "st_spiel": "mit dem Spiel",
        "st_kanal": "Twitch-Kanal", "st_merken": "Speichern",
        "st_kanal_was": "Damit entscheidet der Chat im Zufalls-Zock. Leer "
        "schaltet es aus.",
        "st_kanal_ok": "Gespeichert.", "st_kanal_weg": "Gespeichert, die "
        "Abstimmung ist aus.",
        "st_kanal_falsch": "Das ist kein Kanalname. Erlaubt sind Buchstaben, "
        "Ziffern und _.",
        "st_mehr": "Ecken, Größen und Farben: „Einstellen im Browser“. SNAC-Pads "
        "anlernen: „Bedienen im Browser“.",
        "st_timer": "Timer", "st_tode": "Tode", "st_start": "Start",
        "st_pause": "Pause", "st_null": "Auf null", "st_sicher": "Sicher?",
        "st_ging_nicht": "Das kam nicht an. Bitte noch einmal."},
    "en": {
        "n_stream": "Streamer",
        "st_sub": "The stream overlay for OBS: the main switches, timer and "
        "death counter.",
        "st_erst": "First connect to the MiSTer at the bottom left.",
        "st_sucht": "Looking for the overlay …",
        "st_aus": "The overlay does not answer. Switch it on at the MiSTer: "
        "System → Network & stream → Stream overlay, then restart Dragend.",
        "st_alt": "This overlay does not know the switches yet. It needs "
        "Dragend build 473 or later.",
        "st_da": "The overlay is running.",
        "st_da_spiel": "The overlay is running. Last played: %s",
        "st_admin": "Settings in the browser", "st_steuern":
        "Controls in the browser", "st_obs": "Copy address for OBS",
        "st_obs_ok": "Copied: %s – add it in OBS as a browser source.",
        "st_1": "Show in the stream", "st_show_pad": "Button display",
        "st_show_timer": "Timer", "st_show_tode": "Death counter",
        "st_pad_eins": "Show only one pad", "st_snac_pad":
        "SNAC pads (beta)", "st_ab": "%s – build %d or later",
        "st_pad_kuerzel": "Also control it with the pad (hold Select + "
        "direction)",
        "st_art": "The timer runs", "st_hand": "by hand",
        "st_spiel": "with the game",
        "st_kanal": "Twitch channel", "st_merken": "Save",
        "st_kanal_was": "Lets the chat decide in the random draw. Empty "
        "switches it off.",
        "st_kanal_ok": "Saved.", "st_kanal_weg": "Saved, the vote is off.",
        "st_kanal_falsch": "This is not a channel name. Letters, digits and _ "
        "are allowed.",
        "st_mehr": "Corners, sizes and colours: “Settings in the browser”. "
        "Teaching SNAC pads: “Controls in the browser”.",
        "st_timer": "Timer", "st_tode": "Deaths", "st_start": "Start",
        "st_pause": "Pause", "st_null": "Reset", "st_sicher": "Sure?",
        "st_ging_nicht": "That did not arrive. Please try again."}}


def kanal_name(text):
    """Der Kanalname, auch aus einer ganzen Adresse. None: keiner."""
    n = str(text or "").strip().lower().rstrip("/").split("/")[-1]
    n = n.lstrip("#@")
    return n if not n or KANAL.match(n) else None


def zeit_text(ms):
    s = max(0, int(ms // 1000))
    h, m = s // 3600, s // 60 % 60
    return "%d:%02d:%02d" % (h, m, s % 60) if h else "%d:%02d" % (m, s % 60)


def adresse(host, port, weg="/"):
    return "http://%s:%d%s" % (host, port, weg)


def nur_unsere(config):
    """Nur die Werte dieser Seite - nie das OBS-Passwort."""
    return {k: config.get(k) for k in WERTE if k in config} \
        if isinstance(config, dict) else {}


def schicken(host, port, weg, daten, timeout=5):
    """POST an das Overlay. Die Antwort zaehlt nur als ja oder nein."""
    c = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        c.request("POST", weg, json.dumps(daten).encode("utf-8"),
                  {"Content-Type": "application/json"})
        r = c.getresponse()
        r.read()
        if r.status != 200:
            raise OSError("HTTP %d" % r.status)
    finally:
        c.close()


class Hoerer(threading.Thread):
    """Haengt am Overlay wie eine Browser-Quelle und meldet, was kommt:
    melden(self, "config"|"zaehler"|"weg", daten). Eine Leitung statt vieler
    Fragen: Das Overlay merkt erst spaet, wenn eine zugeht."""

    def __init__(self, host, port, melden):
        threading.Thread.__init__(self, daemon=True)
        self.host, self.port, self.melden = host, port, melden
        self.halt = threading.Event()
        self._sock = None

    def beenden(self):
        """Unter Windows endet der Faden erst mit der naechsten Zeile vom
        Overlay (hoechstens 15 s). Was er noch meldet, zaehlt nicht mehr."""
        self.halt.set()
        s = self._sock
        if s is not None:
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def run(self):
        while not self.halt.is_set():
            c = http.client.HTTPConnection(self.host, self.port, timeout=5)
            try:
                c.connect()
                self._sock = c.sock
                # alle 15 s kommt ein Lebenszeichen
                c.sock.settimeout(40)
                c.request("GET", "/events")
                r = c.getresponse()
                if r.status == 200:
                    self._lesen(r)
            except (OSError, http.client.HTTPException, ValueError):
                pass
            finally:
                self._sock = None
                c.close()
            if not self.halt.is_set():
                self.melden(self, "weg", None)
                self.halt.wait(PAUSE)

    def _lesen(self, r):
        art = ""
        while not self.halt.is_set():
            zeile = r.readline()
            if not zeile:
                return
            zeile = zeile.decode("utf-8", "replace").rstrip("\r\n")
            if zeile.startswith("event: "):
                art = zeile[7:]
            elif zeile.startswith("data: ") and art in ("config", "zaehler"):
                d = json.loads(zeile[6:])
                self.melden(self, art, nur_unsere(d) if art == "config"
                            else d)


class Stream(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}
    st_port = PORT

    def stream_anfang(self):
        self.st_hoerer = None
        self.st_config, self.st_stand, self.st_ab = {}, None, 0.0
        self.st_zustand = "erst"     # erst, sucht, aus, alt, da
        self.st_sicher = {}

    def _seite_stream(self, s):
        ctk, t, F = self.ctk, self.t, self.F
        self._seitenkopf(s, t["n_stream"], t["st_sub"])
        k = self._karte(s)
        k.pack(fill="x")
        self.st_info = self._label(k, "", 13, wraplength=700,
                                   justify="left")
        self.st_info.pack(anchor="w", padx=16, pady=(8, 4))
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(anchor="w", padx=16, pady=(0, 6))
        self.st_wege = []
        for i, (n, fn) in enumerate((
                ("st_admin", lambda: self.st_browser("/admin")),
                ("st_steuern", lambda: self.st_browser("/steuern")),
                ("st_obs", self.st_adresse))):
            b = self._knopf(z, t[n], fn, haupt=not i, state="disabled",
                            width=170)
            b.pack(side="left", padx=(0, 8))
            self.st_wege.append(b)
        self.st_meld = self._label(k, "", 12, farbe=F["leise"],
                                   wraplength=700, justify="left")
        self.st_meld.pack(anchor="w", padx=16, pady=(0, 4))

        k = self._karte(s)
        k.pack(fill="x", pady=10)
        self._label(k, t["st_1"], 14, True, farbe="#c8c1ee").pack(
            anchor="w", padx=16, pady=(10, 4))
        self.st_var, self.st_felder = {}, []
        g = ctk.CTkFrame(k, fg_color="transparent")
        g.pack(fill="x", padx=16)
        for i, n in enumerate(SCHALTER):
            v = self.tk.BooleanVar(value=False)
            c = ctk.CTkCheckBox(
                g, text=t["st_" + n], variable=v, state="disabled",
                command=lambda n=n: self.st_setzen(n, self.st_var[n].get()),
                font=self._schrift(13), text_color=F["text"],
                text_color_disabled=F["dunkel"],
                fg_color=F["akzent"], hover_color=F["akzent_hell"],
                border_color="#4b3f8f", checkbox_width=20,
                checkbox_height=20)
            if i < 5:
                c.grid(row=i // 3, column=i % 3, sticky="w", padx=(0, 26),
                       pady=4)
            else:
                c.grid(row=2, column=0, columnspan=3, sticky="w", pady=4)
            self.st_var[n] = v
            self.st_felder.append(c)
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=4)
        self._label(z, t["st_art"], 13).pack(side="left", padx=(0, 10))
        self.st_art = ctk.CTkSegmentedButton(
            z, values=[t["st_hand"], t["st_spiel"]], state="disabled",
            command=lambda w: self.st_setzen(
                "timer_art", "spiel" if w == t["st_spiel"] else "hand"),
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"], font=self._schrift(12))
        self.st_art.pack(side="left")
        z = ctk.CTkFrame(k, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=4)
        self._label(z, t["st_kanal"], 13).pack(side="left", padx=(0, 10))
        self.st_kanal = self.tk.StringVar()
        self.st_feld = ctk.CTkEntry(
            z, textvariable=self.st_kanal, width=190, height=32,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        self.st_feld.pack(side="left")
        self.st_feld.bind("<Return>", lambda _e: self.st_kanal_setzen())
        self.st_k_kanal = self._knopf(z, t["st_merken"],
                                      self.st_kanal_setzen, width=90,
                                      state="disabled")
        self.st_k_kanal.pack(side="left", padx=8)
        self.st_kanal_info = self._label(k, t["st_kanal_was"], 12,
                                         farbe=F["leise"])
        self.st_kanal_info.pack(anchor="w", padx=16)
        self._label(k, t["st_mehr"], 12, farbe=F["leise"]).pack(
            anchor="w", padx=16, pady=(0, 10))

        z = ctk.CTkFrame(s, fg_color="transparent")
        z.pack(fill="x")
        self.st_knopf = {}
        self.st_zeit = self._st_kasten(z, "st_timer", 0, (
            ("timer", t["st_start"], True), ("timer_null", t["st_null"],
                                             False)))
        self.st_tode = self._st_kasten(z, "st_tode", 1, (
            ("tod_minus", "−1", False), ("tod_plus", "+1", True),
            ("tod_null", t["st_null"], False)))
        self.st_malen()
        self._st_takt()

    def _st_kasten(self, eltern, titel, spalte, knoepfe):
        eltern.grid_columnconfigure(spalte, weight=1, uniform="st")
        k = self._karte(eltern)
        k.grid(row=0, column=spalte, sticky="nsew",
               padx=(0, 6) if not spalte else (6, 0))
        self._label(k, self.t[titel], 12, farbe=self.F["leise"]).pack(
            pady=(8, 0))
        w = self._label(k, "–", 32, True)
        w.pack()
        z = self.ctk.CTkFrame(k, fg_color="transparent")
        z.pack(pady=(4, 12))
        for was, text, haupt in knoepfe:
            b = self._knopf(z, text, lambda was=was: self.st_druecken(was),
                            haupt=haupt, state="disabled", width=92)
            b.pack(side="left", padx=4)
            self.st_knopf[was] = b
        return w

    # ------------------------------------------------------- Leitung
    def st_leitung(self):
        """Bei jedem Seitenwechsel und nach dem Verbinden: zuhoeren nur,
        solange die Seite offen ist."""
        host = self.klient.host if self.klient is not None else None
        soll = host if self.seite == "stream" else None
        h = self.st_hoerer
        if h is not None and h.host != soll:
            h.beenden()
            self.st_hoerer = h = None
        if h is None and soll:
            self.st_config, self.st_stand = {}, None
            self.st_zustand = "sucht"
            self.st_meld.configure(text="")
            self.st_hoerer = Hoerer(
                soll, self.st_port, lambda *a: self._post.put(
                    (self._st_kommt, a)))
            self.st_hoerer.start()
        elif not host:
            self.st_config, self.st_stand = {}, None
            self.st_zustand = "erst"
        self.st_malen()

    def _st_kommt(self, a):
        h, art, d = a
        if h is not self.st_hoerer:
            return                   # von einer alten Leitung
        if art == "weg":
            self.st_zustand, self.st_stand = "aus", None
        elif art == "config":
            neu = d.get("twitch_kanal") or ""
            if neu != self.st_config.get("twitch_kanal"):
                self.st_kanal.set(neu)
            self.st_config = d
            self.st_zustand = "da" if "show_pad" in d else "alt"
        elif isinstance(d, dict):
            self.st_stand, self.st_ab = d, time.monotonic()
        self.st_malen()

    # ------------------------------------------------------- Anzeige
    def st_malen(self):
        t, F, z = self.t, self.F, self.st_zustand
        text = t["st_" + z]
        titel = (self.st_stand or {}).get("titel")
        if z == "da" and titel:
            text = t["st_da_spiel"] % titel
        self.st_info.configure(text=text, text_color=F[
            {"da": "gruen", "aus": "gelb", "alt": "gelb"}.get(z, "leise")])
        an = "normal" if z == "da" else "disabled"
        for w in self.st_felder + [self.st_art, self.st_k_kanal]:
            w.configure(state=an)
        for w in self.st_wege:
            w.configure(state="normal" if z in ("da", "alt") else "disabled")
        for n, c in zip(SCHALTER, self.st_felder):
            self.st_var[n].set(self.st_config.get(n) is True)
            if n in AB:              # ein aelteres Dragend kennt ihn nicht
                fehlt = z == "da" and n not in self.st_config
                c.configure(text=t["st_ab"] % (t["st_" + n], AB[n]) if fehlt
                            else t["st_" + n])
                if fehlt:
                    c.configure(state="disabled")
        self.st_art.set(t["st_spiel" if self.st_config.get("timer_art")
                          == "spiel" else "st_hand"])
        d = self.st_stand
        bereit = "normal" if z == "da" and d else "disabled"
        for b in self.st_knopf.values():
            b.configure(state=bereit)
        self.st_knopf["timer"].configure(
            text=t["st_pause" if d and d.get("laeuft") else "st_start"])
        self.st_tode.configure(text=str(d.get("tode", 0)) if d else "–")
        self._st_zeit_malen()

    def _st_zeit_malen(self):
        d = self.st_stand
        text = "–"
        if d:
            text = zeit_text(d.get("ms", 0) + (
                (time.monotonic() - self.st_ab) * 1000
                if d.get("laeuft") else 0))
        if self.st_zeit.cget("text") != text:
            self.st_zeit.configure(text=text)

    def _st_takt(self):
        if self.seite == "stream":
            self._st_zeit_malen()
        self.root.after(250, self._st_takt)

    # ------------------------------------------------------- Knoepfe
    def _st_senden(self, weg, daten, fertig=None):
        """Der neue Stand kommt ueber die Leitung zurueck."""
        host, port = self.klient.host, self.st_port
        self.st_meld.configure(text="")

        def fehler(_e):
            self.letzte_meldung = self.t["st_ging_nicht"]
            self.st_meld.configure(text=self.letzte_meldung,
                                   text_color=self.F["rot"])
            self.st_malen()          # Haken wieder wie am MiSTer
        self.hintergrund(lambda: schicken(host, port, weg, daten),
                         lambda _x: fertig and fertig(), fehler)

    def st_setzen(self, name, wert, fertig=None):
        if self.klient is not None and self.st_zustand == "da" \
                and name in WERTE:
            self._st_senden("/config", {name: wert}, fertig)

    def st_kanal_setzen(self):
        t, F = self.t, self.F
        n = kanal_name(self.st_kanal.get())
        if self.st_zustand != "da":
            return
        if n is None:
            self.st_kanal_info.configure(text=t["st_kanal_falsch"],
                                         text_color=F["rot"])
            return

        def fertig():
            self.st_kanal.set(n)
            self.st_kanal_info.configure(
                text=t["st_kanal_ok" if n else "st_kanal_weg"],
                text_color=F["leise"])
        self.st_setzen("twitch_kanal", n, fertig)

    def st_druecken(self, was):
        """Auf null erst beim zweiten Druck, wie auf der Webseite."""
        if was not in AKTIONEN or self.klient is None \
                or self.st_zustand != "da":
            return
        if was.endswith("_null"):
            b, uhr = self.st_knopf[was], self.st_sicher.pop(was, None)
            if uhr is None:
                b.configure(text=self.t["st_sicher"])
                self.st_sicher[was] = self.root.after(
                    2500, lambda: (self.st_sicher.pop(was, None),
                                   b.configure(text=self.t["st_null"])))
                return
            self.root.after_cancel(uhr)
            b.configure(text=self.t["st_null"])
        self._st_senden("/steuern", {"aktion": was})

    def st_browser(self, weg):
        if self.klient is not None:
            webbrowser.open(adresse(self.klient.host, self.st_port, weg))

    def st_adresse(self):
        if self.klient is None:
            return
        a = adresse(self.klient.host, self.st_port)
        self.root.clipboard_clear()
        self.root.clipboard_append(a)
        self.letzte_meldung = self.t["st_obs_ok"] % a
        self.st_meld.configure(text=self.letzte_meldung,
                               text_color=self.F["leise"])
