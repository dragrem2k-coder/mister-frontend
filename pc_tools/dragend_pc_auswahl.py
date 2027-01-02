#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.8: das Aufklappmenue mit Mausrad.

NUTZER: "wenn ich oben das System auswaehle, moechte ich mit dem Mausrad hoch
und runter scrollen koennen und nicht die Pfeile anklicken muessen."

CustomTkinter klappt ein Menue von Windows auf. Ist es laenger als der
Schirm, rollt es nur ueber die Pfeile oben und unten. Hier kommt stattdessen
eine Liste mit Rollbalken: Mausrad, Pfeiltasten, Bild auf/ab, oder die ersten
Buchstaben tippen. Sie liegt im selben Fenster und ist kein eigenes, denn
kurzlebige Fenster ueber einem Fenster lassen Tk abstuerzen.
"""
import time

ZEILEN_MAX = 24
TIPP_PAUSE = 1.0                     # Sekunden, dann beginnt ein neues Wort


def bauen(tk, ctk, F):
    """-> die Klasse, zu benutzen wie ctk.CTkOptionMenu."""

    class Auswahl(ctk.CTkOptionMenu):
        _kasten = None

        def _open_dropdown_menu(self):
            if self._kasten is not None:
                self.zu()
            else:
                self.auf()

        # --------------------------------------------------- auf und zu
        def auf(self):
            oben = self.winfo_toplevel()
            alt = getattr(oben, "_auswahl_offen", None)
            if alt is not None:
                alt.zu()
            werte = list(self._values)
            schrift = self._apply_font_scaling(self._font)
            k = self._kasten = tk.Frame(oben, bg=F["rand"])
            b = self._liste = tk.Listbox(
                k, font=schrift, bg=F["feld"], fg=F["text"],
                selectbackground=F["auswahl"], selectforeground=F["text"],
                highlightthickness=0, borderwidth=0, activestyle="none",
                exportselection=False, selectmode="browse")
            b.insert("end", *[" %s " % w for w in werte])
            rollen = ctk.CTkScrollbar(k, command=b.yview,
                                      button_color=F["rand"],
                                      button_hover_color=F["auswahl"],
                                      fg_color=F["feld"])
            b.configure(yscrollcommand=rollen.set)
            b.pack(side="left", fill="both", expand=True, padx=(1, 0),
                   pady=1)
            # wo ist mehr Platz, darunter oder darueber?
            x = self.winfo_rootx() - oben.winfo_rootx()
            y = self.winfo_rooty() - oben.winfo_rooty()
            unter = oben.winfo_height() - y - self.winfo_height() - 8
            platz = max(unter, y - 8)
            b.update_idletasks()
            zeile = max(8, b.bbox(0)[3] + 1 if b.bbox(0) else
                        b.winfo_reqheight() // 10)
            n = max(1, min(len(werte), ZEILEN_MAX, (platz - 4) // zeile))
            if n < len(werte):
                rollen.pack(side="right", fill="y", padx=(0, 1), pady=1)
            hoch = n * zeile + 4
            breit = max(self.winfo_width(),
                        b.winfo_reqwidth() if b.winfo_reqwidth() > 1 else 0)
            breit = min(breit, oben.winfo_width() - 8)
            x = max(4, min(x, oben.winfo_width() - breit - 4))
            k.place(x=x, y=y + self.winfo_height() + 2
                    if unter >= hoch or unter >= y - 8 else y - hoch - 2,
                    width=breit, height=hoch)
            k.lift()
            self._tipp = ("", 0.0)
            self._werte = werte
            self._auf(werte.index(self._current_value)
                      if self._current_value in werte else 0, mittig=True)
            b.bind("<MouseWheel>", self._rad)
            b.bind("<Motion>", lambda e: self._auf(b.nearest(e.y),
                                                   sehen=False))
            b.bind("<ButtonRelease-1>", lambda e: self._nimm(b.nearest(e.y)))
            b.bind("<Return>", lambda _e: self._nimm())
            b.bind("<Escape>", lambda _e: self.zu())
            b.bind("<FocusOut>", lambda _e: self.zu())
            for taste, um in (("<Up>", -1), ("<Down>", 1), ("<Prior>", -n),
                              ("<Next>", n), ("<Home>", -len(werte)),
                              ("<End>", len(werte))):
                b.bind(taste, lambda _e, u=um: self._weiter(u))
            b.bind("<Key>", self._tippen)
            oben._auswahl_offen = self
            if not getattr(oben, "_auswahl_horcht", False):
                # einmal je Fenster und fuer immer: unbind() naehme in
                # aelterem Python auch fremde Bindungen mit
                oben._auswahl_horcht = True
                oben.bind("<Button-1>", lambda e: _draussen(oben, e), "+")
                oben.bind("<Configure>", lambda e: _draussen(oben, e)
                          if e.widget is oben else None, "+")
            b.focus_set()

        def zu(self):
            k, self._kasten = self._kasten, None
            if k is None:
                return
            oben = self.winfo_toplevel()
            if getattr(oben, "_auswahl_offen", None) is self:
                oben._auswahl_offen = None
            k.place_forget()
            # nicht mitten in einem seiner eigenen Ereignisse wegnehmen
            self.after_idle(k.destroy)

        def destroy(self):
            self._kasten = None
            try:
                oben = self.winfo_toplevel()
                if getattr(oben, "_auswahl_offen", None) is self:
                    oben._auswahl_offen = None
            except tk.TclError:
                pass
            super().destroy()

        # ------------------------------------------------------- drin
        def _auf(self, i, mittig=False, sehen=True):
            b, n = self._liste, len(self._werte)
            i = max(0, min(n - 1, i))
            b.selection_clear(0, "end")
            b.selection_set(i)
            b.activate(i)
            if mittig:
                b.update_idletasks()
                oben, unten = b.yview()
                b.yview_moveto(max(0.0, (i + 0.5) / max(1, n)
                                   - (unten - oben) / 2))
            elif sehen:
                b.see(i)

        def _bei(self):
            w = self._liste.curselection()
            return w[0] if w else 0

        def _weiter(self, um):
            self._auf(self._bei() + um)
            return "break"

        def _rad(self, e):
            self._liste.yview_scroll(-3 if e.delta > 0 else 3, "units")
            self._auf(self._liste.nearest(e.y), sehen=False)
            return "break"

        def _tippen(self, e):
            if not e.char or not e.char.isprintable():
                return None
            wort, wann = self._tipp
            jetzt = time.monotonic()
            wort = (wort if jetzt - wann < TIPP_PAUSE else "") \
                + e.char.lower()
            self._tipp = (wort, jetzt)
            for i, w in enumerate(self._werte):
                if w.lower().startswith(wort):
                    self._auf(i)
                    break
            return "break"

        def _nimm(self, i=None):
            wert = self._werte[self._bei() if i is None else i]
            self.zu()
            self._dropdown_callback(wert)
            return "break"

        def configure(self, require_redraw=False, **kw):
            if self._kasten is not None and (
                    "values" in kw or kw.get("state") == "disabled"):
                self.zu()
            super().configure(require_redraw=require_redraw, **kw)

    def _draussen(oben, e):
        offen = getattr(oben, "_auswahl_offen", None)
        if offen is None or offen._kasten is None:
            return
        w = str(e.widget) + "."
        if w.startswith((str(offen._kasten) + ".", str(offen) + ".")):
            return                   # die Liste selbst oder ihr Knopf
        offen.zu()
    return Auswahl
