#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.8: die Uebersicht "Alle Systeme" im Fenster "Bilder &
Anleitungen laden".

NUTZER: "ich haette auch gerne eine Uebersicht so wie in update_all im Extra
Content, dass ich dort das jeweilige System markieren kann und mir aussuchen
kann, was ich genau laden will, mit Vergleich vorher nachher."

Eine Zeile je System, ein Feld je Art. Im Feld steht, fuer wie viele Spiele
etwas da ist und wie viele es danach waeren. Ein Klick kreuzt es an. Unten
steht, wie viel das zusammen ist und wie viel Platz danach bleibt.

Die Systeme werden nacheinander gelesen, waehrend man schon ankreuzen kann.
Der MiSTer braucht fuer ein grosses beim ersten Mal bis 28 s, danach kommt es
aus der gemerkten Liste am PC (dragend_pc_merken.py).
"""

import dragend_pc_laden as LADEN
from dragend_pc_laden import ARTEN, ART_TEXT, BUCHSTABE, ENDUNGEN, RESERVE

TEXTE = {
    "de": {
        "ue_alle": "Alle Systeme", "ue_ein": "Ein System",
        "ue_hilfe": "Ankreuzen, was geladen werden soll. Ein Klick auf den "
        "Namen nimmt die ganze Zeile, ein Klick auf die Überschrift alle "
        "Systeme.",
        "ue_system": "System", "ue_spiele": "Spiele", "ue_dazu": "Dazu",
        "ue_nichts": "Alle abwählen", "ue_neu": "Neu prüfen",
        "ue_ansehen": "Einzelne Spiele …",
        "ue_prueft": "Prüfe %s (%d von %d) …",
        "ue_geprueft": "%d Systeme geprüft. Zahlen: für so viele Spiele ist "
        "etwas da, (+n) kann dazukommen, – gibt es dort nicht, ? war nicht "
        "zu lesen.",
        "ue_geprueft_paket": "%d Systeme geprüft. Zahlen: so viele Dateien "
        "sind da, (+n) gibt es noch in der Sammlung, – gibt es dort nicht, "
        "? war nicht zu lesen.",
        "ue_schief": "ging nicht", "ue_vor": "Vorher", "ue_nach": "Nachher",
        "ue_platz": "Frei auf der Karte",
        "ue_start": "Angekreuztes laden",
        "ue_leer": "Noch nichts angekreuzt.",
        "ue_summe": "Dateien: %d, Systeme: %d, zusammen %s."},
    "en": {
        "ue_alle": "All systems", "ue_ein": "One system",
        "ue_hilfe": "Tick what you want. Click a name for the whole row, or "
        "a heading for all systems.",
        "ue_system": "System", "ue_spiele": "Games", "ue_dazu": "Adds",
        "ue_nichts": "Untick all", "ue_neu": "Check again",
        "ue_ansehen": "Single games …",
        "ue_prueft": "Checking %s (%d of %d) …",
        "ue_geprueft": "%d systems checked. Numbers: so many games have one, "
        "(+n) can be added, – is not available, ? could not be read.",
        "ue_geprueft_paket": "%d systems checked. Numbers: so many files are "
        "there, (+n) more are in the collection, – is not available, ? "
        "could not be read.",
        "ue_schief": "failed", "ue_vor": "Before", "ue_nach": "After",
        "ue_platz": "Free on the card",
        "ue_start": "Get what is ticked",
        "ue_leer": "Nothing ticked yet.",
        "ue_summe": "Files: %d, systems: %d, %s in all."}}


def ohne_doppelte(teile):
    """Zwei Systeme mit demselben Ordner (SNES und die Hacks) brauchen eine
    Datei nur einmal."""
    raus, gesehen = [], set()
    for sk, plan in teile:
        neu = []
        for e, name in plan:
            ziel = (e.ordner, name.lower())
            if ziel not in gesehen:
                gesehen.add(ziel)
                neu.append((e, name))
        if neu:
            raus.append((sk, neu))
    return raus


def zaehlen(spiele):
    """{Art: fuer wie viele Spiele es etwas gibt}"""
    return {a: sum(1 for x in spiele if BUCHSTABE[a] in x[2])
            for a in ARTEN}


def dazu(spiele, plan):
    """{Art: wie viele Spiele etwas dazubekommen}. Das koennen mehr sein als
    Dateien: Zwei Fassungen eines Spiels teilen sich ein Bild."""
    raus = {}
    for a in ARTEN:
        da = [(a, n) for _e, n in plan[a]]
        raus[a] = len([1 for x in LADEN.passende(
            [y for y in spiele if BUCHSTABE[a] not in y[2]], da, a)])
    return raus


class Uebersicht(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    def _ue_bauen(self, w):
        d, t, F, ctk = self.ld, self.t, self.F, self.ctk
        u = d["ue"] = {"zeilen": [], "kreuz": set(), "nr": 0,
                       "liest": False, "block": 0, "frei": 0}
        self._label(w, t["ue_hilfe"], 13, farbe=F["leise"]).pack(
            anchor="w", padx=18, pady=(0, 6))
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=(0, 6))
        u["was"] = self._ld_wahl(z, [t["ld_meine"], t["ld_paket"]],
                                 lambda _v: self._ue_umfang(), 13)
        u["was"].set(t["ld_meine"])
        u["was"].pack(side="left")
        for name, was in (("k_neu", self._ue_neu), ("k_nichts",
                                                    self._ue_keins),
                          ("k_ansehen", self._ue_ansehen)):
            u[name] = self._knopf(z, t["ue_" + name[2:]], was, width=120)
            u[name].pack(side="right", padx=(8, 0))
        # ---- unten zuerst: Im kleinen Fenster schrumpft die Liste
        unten = self._karte(w)
        unten.pack(side="bottom", fill="x", padx=16, pady=4)
        r = ctk.CTkFrame(unten, fg_color="transparent")
        r.pack(side="right", padx=14, pady=10)
        u["felder"] = {}
        for n, (feld, text) in enumerate([(a, ART_TEXT[a]) for a in ARTEN]
                                         + [("frei", "ue_platz")]):
            self._label(r, t[text], 12, farbe=F["leise"]).grid(
                row=0, column=n + 1, padx=12, sticky="e")
            for zeile, wann in ((1, "vor"), (2, "nach")):
                if not n:
                    self._label(r, t["ue_" + wann], 12,
                                farbe=F["leise"]).grid(row=zeile, column=0,
                                                       sticky="w")
                x = u["felder"][feld, wann] = self._label(
                    r, "–", 14, True, farbe=F["text"] if wann == "vor"
                    else F["gruen"])
                x.grid(row=zeile, column=n + 1, padx=12, sticky="e")
        z = ctk.CTkFrame(unten, fg_color="transparent")
        z.pack(side="left", anchor="w", fill="both", expand=True, padx=12,
               pady=10)
        zz = ctk.CTkFrame(z, fg_color="transparent")
        zz.pack(anchor="w")
        u["k_start"] = self._knopf(zz, t["ue_start"], self.ue_start,
                                   haupt=True, state="disabled")
        u["k_start"].pack(side="left")
        u["k_stopp"] = self._knopf(zz, t["anhalten"], self.ld_anhalten,
                                   state="disabled")
        u["k_stopp"].pack(side="left", padx=8)
        u["summe"] = self._label(z, "", 12, farbe=F["leise"], wraplength=400,
                                 justify="left")
        u["summe"].pack(anchor="w", pady=(6, 0))
        # ---- die Systeme
        rahmen, b = self._baum(w, (
            ("sys", t["ue_system"], 210, True),
            ("spiele", t["ue_spiele"], 70, False)) + tuple(
                (a, t[ART_TEXT[a]], 165, True) for a in ARTEN)
            + (("dazu", t["ue_dazu"], 95, False),), hoehe=6)
        rahmen.pack(side="top", fill="both", expand=True, padx=16, pady=2)
        u["baum"] = b
        b.tag_configure("an", foreground=F["gruen"])
        b.bind("<ButtonRelease-1>", self._ue_klick)
        for a in ARTEN:
            b.heading(a, command=lambda a=a: self._ue_spalte(a))
        b.heading("sys", command=lambda: self._ue_spalte(None))

    def _ue_auf(self):
        """Die Ansicht kommt nach vorn: Zeilen anlegen, dann lesen."""
        d, u = self.ld, self.ld["ue"]
        if not u["zeilen"]:
            u["zeilen"] = [
                {"sk": s["key"], "name": s["name"], "s": s, "spiele": None,
                 "angebot": None, "erg": {}, "fehler": None}
                for s in self.systeme
                if s.get("ordner") and s["key"] in LADEN.QUELLEN]
            b = u["baum"]
            b.delete(*b.get_children())
            jetzt = d["sys"].get()
            for z in u["zeilen"]:
                b.insert("", "end", iid=z["sk"], values=(z["name"],))
                if z["name"] == jetzt:
                    b.selection_set(z["sk"])
                    b.see(z["sk"])
        self._ue_zeigen()
        self._ue_weiter()

    def _ue_art(self):
        """"meine" oder "paket" """
        return "meine" if self.ld["ue"]["was"].get() == self.t["ld_meine"] \
            else "paket"

    def _ue_umfang(self):
        self._ue_zeigen()
        self._ue_weiter()

    def _ue_neu(self):
        """Noch einmal nachsehen, was am MiSTer liegt."""
        u = self.ld["ue"]
        u["nr"] += 1
        u["liest"] = False
        self.me_vergessen("docs")
        self.ld_angebote.clear()
        for z in u["zeilen"]:
            z.update(spiele=None, angebot=None, erg={}, fehler=None)
        self._ue_umfang()

    # -------------------------------------------------------- Lesen
    def _ue_weiter(self):
        """Das naechste System, das noch fehlt. Immer nur eins: Der MiSTer
        soll nebenher bedienbar bleiben."""
        d, t, u, k = self.ld, self.t, self.ld["ue"], self.klient
        if u["liest"] or d["lauf"] is not None or k is None \
                or d["ansicht"] != "alle":
            return
        art = self._ue_art()
        offen = [z for z in u["zeilen"] if art not in z["erg"]
                 and z["fehler"] is None]
        if not offen:
            if not d.get("grund"):
                d["text"].configure(text=t[
                    "ue_geprueft" if art == "meine" else
                    "ue_geprueft_paket"] % len(u["zeilen"]))
            return
        z = offen[0]
        alle = len(u["zeilen"])
        d["grund"] = ""
        d["text"].configure(text=t["ue_prueft"] % (
            z["name"], alle - len(offen) + 1, alle))
        u["liest"], nr = True, u["nr"]
        u["baum"].set(z["sk"], "spiele", "…")

        def arbeit():
            a = self._ld_angebot(z["sk"])
            if art == "meine":
                st = self._ld_stand(k, z["s"])
                sp = [list(x) for x in st["spiele"]]
                plan = {x: LADEN.plan_spiele(sp, a, (x,)) for x in ARTEN}
                return a, sp, {"da": zaehlen(sp), "plan": plan,
                               "dazu": dazu(sp, plan)}, st
            namen = {}

            def vorhanden(x, ordner):
                if (x, ordner) not in namen:
                    namen[x, ordner] = k.docs_da(z["sk"], x, ordner)
                return namen[x, ordner]
            plan = {x: LADEN.plan_alles(a, (x,), vorhanden) for x in ARTEN}
            da = {x: sum(1 for (y, _o), v in namen.items() if y == x
                         for n in v if n.lower().endswith(ENDUNGEN[x]))
                  for x in ARTEN}
            return a, None, {"da": da, "plan": plan, "dazu": {
                x: len(plan[x]) for x in ARTEN}}, None

        def fertig(e):
            if not self._offen(d) or nr != u["nr"]:
                return
            u["liest"] = False
            z["angebot"] = e[0]
            if e[1] is not None:
                z["spiele"] = e[1]
                z["zeit"] = e[3]["zeit"]
                u["block"] = e[3].get("block", 0)
                u["frei"] = e[3]["frei"]
                u["an"] = e[3].get("an", True)
            z["erg"][art] = e[2]
            self._ue_zeile(z)
            self._ue_knoepfe()
            self._ue_weiter()

        def fehler(e):
            if not self._offen(d) or nr != u["nr"]:
                return
            u["liest"] = False
            z["fehler"] = e
            self._ue_zeile(z)
            if isinstance(e, (LADEN.NETZ.PinNoetig, LADEN.NETZ.Gesperrt,
                              LADEN.NETZ.Veraltet)) or not getattr(
                                  e, "status", 0) and "nicht erreichbar" \
                    in str(e):
                self._ld_fehler(e)   # gilt auch fuer alle anderen
                return
            self._ue_weiter()
        self.hintergrund(arbeit, fertig, fehler)

    # ------------------------------------------------------ Anzeige
    def _ue_zeigen(self):
        for z in self.ld["ue"]["zeilen"]:
            self._ue_zeile(z)
        self._ue_knoepfe()

    def _ue_zeile(self, z):
        t, u, art = self.t, self.ld["ue"], self._ue_art()
        e = z["erg"].get(art)
        werte, an, g = [z["name"]], False, 0
        werte.append("" if z["spiele"] is None else len(z["spiele"]))
        for a in ARTEN:
            if z["fehler"] is not None:
                text = t["ue_schief"] if a == ARTEN[0] else ""
            elif e is None:
                text = ""
            elif a in z["angebot"].fehler:
                text = "?"           # die Liste war nicht zu laden
            elif not z["angebot"].listen[a]:
                text = "–"
            elif not e["plan"][a]:
                text = "✓ %d" % e["da"][a]
            elif (z["sk"], a) in u["kreuz"]:
                an = True
                g += LADEN.umfang(e["plan"][a])[1]
                text = "☑ %d → %d" % (e["da"][a], e["da"][a] + e["dazu"][a])
            else:
                text = "☐ %d (+%d)" % (e["da"][a], e["dazu"][a])
            werte.append(text)
        werte.append(self.groesse(g) if g else "")
        u["baum"].item(z["sk"], values=werte, tags=("an",) if an else ())

    def _ue_gewaehlt(self):
        """[(Zeile, [Arten])], was angekreuzt ist und etwas braechte."""
        u, art, raus = self.ld["ue"], self._ue_art(), []
        for z in u["zeilen"]:
            e = z["erg"].get(art)
            arten = [a for a in ARTEN if e and e["plan"][a]
                     and (z["sk"], a) in u["kreuz"]]
            if arten:
                raus.append((z, arten))
        return raus

    def _ue_teile(self):
        art = self._ue_art()
        return ohne_doppelte([(z["sk"], [x for a in arten
                                         for x in z["erg"][art]["plan"][a]])
                              for z, arten in self._ue_gewaehlt()])

    def _ue_knoepfe(self):
        d, t, u, art = self.ld, self.t, self.ld["ue"], self._ue_art()
        ruht, teile = d["lauf"] is None, self._ue_teile()
        n, g, b = LADEN.umfang([x for _sk, p in teile for x in p],
                               u["block"])
        gew = {z["sk"]: arten for z, arten in self._ue_gewaehlt()}
        for a in ARTEN:
            da = mehr = 0
            for z in u["zeilen"]:
                e = z["erg"].get(art)
                if e:
                    da += e["da"][a]
                    if a in gew.get(z["sk"], ()):
                        mehr += e["dazu"][a]
            u["felder"][a, "vor"].configure(text=str(da))
            u["felder"][a, "nach"].configure(text=str(da + mehr))
        frei = u["frei"]
        for wann, wert in (("vor", frei), ("nach", frei - b)):
            u["felder"]["frei", wann].configure(
                text=self.groesse(max(0, wert)) if frei else "–",
                text_color=self.F["rot"] if wann == "nach"
                and wert < RESERVE and n else
                self.F["text"] if wann == "vor" else self.F["gruen"])
        passt = b + RESERVE <= frei
        if not n:
            satz = t["ue_leer"]
        elif not passt:
            satz = t["ld_platz"] % (self.groesse(b), self.groesse(frei))
        else:
            satz = t["ue_summe"] % (n, len(teile), self.groesse(g))
            if any("anleitung" in x for x in gew.values()):
                satz += " " + t["ld_langsam"]
        if not u.get("an", True):
            satz = t["ld_f_ausgeschaltet"]
        u["summe"].configure(text=satz)
        u["k_start"].configure(state="normal" if ruht and n and passt
                               and u.get("an", True) else "disabled")
        u["k_stopp"].configure(state="disabled" if ruht else "normal")
        for name in ("k_neu", "k_nichts", "k_ansehen", "was"):
            u[name].configure(state="normal" if ruht else "disabled")

    # ------------------------------------------------------ Ankreuzen
    def _ue_klick(self, e):
        u = self.ld["ue"]
        b = u["baum"]
        if b.identify_region(e.x, e.y) not in ("cell", "tree"):
            return
        sk, spalte = b.identify_row(e.y), b.identify_column(e.x)
        try:
            n = int(spalte.lstrip("#")) - 3
        except ValueError:
            return
        if sk and n < len(ARTEN):
            self.ue_kreuz([sk], ARTEN if n < 0 else (ARTEN[n],))

    def _ue_spalte(self, a):
        """Klick auf die Ueberschrift: diese Art bei allen Systemen."""
        self.ue_kreuz([z["sk"] for z in self.ld["ue"]["zeilen"]],
                      ARTEN if a is None else (a,))

    def ue_kreuz(self, sks, arten):
        """Ankreuzen, oder alles abwaehlen, wenn schon alles an ist. Wo
        nichts zu holen ist, kommt kein Kreuz hin."""
        d, u, art = self.ld, self.ld["ue"], self._ue_art()
        if d["lauf"] is not None:
            return
        moeglich = set()
        for z in u["zeilen"]:
            e = z["erg"].get(art)
            if z["sk"] in sks and e:
                moeglich |= {(z["sk"], a) for a in arten if e["plan"][a]}
        if moeglich <= u["kreuz"]:
            u["kreuz"] -= moeglich
        else:
            u["kreuz"] |= moeglich
        self._ue_zeigen()

    def _ue_keins(self):
        self.ld["ue"]["kreuz"].clear()
        self._ue_zeigen()

    def _ue_ansehen(self):
        """Die markierte Zeile in der Ansicht "Ein System"."""
        d, u = self.ld, self.ld["ue"]
        w = u["baum"].selection()
        for z in u["zeilen"]:
            if w and z["sk"] == w[0]:
                d["sys"].set(z["name"])
        self.ld_ansicht(self.t["ue_ein"])

    # ---------------------------------------------------------- Lauf
    def ue_start(self):
        u = self.ld["ue"]
        self._ld_starten(self._ue_teile(), {
            z["sk"]: z["spiele"] for z in u["zeilen"] if z["spiele"]})

    def _ue_nachtragen(self, lauf):
        """Nach einem Lauf, auch aus der Ansicht "Ein System"."""
        u = self.ld["ue"]
        u["frei"] = max(0, u["frei"] - LADEN.gebraucht(lauf, u["block"]))
        ordner = {e.ordner for _sk, p in lauf.teile for e, _n in p}
        for z in u["zeilen"]:
            da = lauf.da.get(z["sk"])
            if da and z["spiele"] is not None and "meine" in z["erg"]:
                LADEN.nachtragen(z["spiele"], da)
                plan = {x: LADEN.plan_spiele(z["spiele"], z["angebot"], (x,))
                        for x in ARTEN}
                z["erg"]["meine"] = {"da": zaehlen(z["spiele"]),
                                     "plan": plan,
                                     "dazu": dazu(z["spiele"], plan)}
            # Die ganze Sammlung sieht noch einmal nach, auch bei Systemen
            # mit demselben Ordner
            if "paket" in z["erg"] and z["angebot"] is not None and any(
                    e.ordner in ordner for a in ARTEN
                    for e in z["angebot"].listen[a][:1]):
                del z["erg"]["paket"]
