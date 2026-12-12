#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Arcade-Pruefung (Build 359): startet dieses Arcade-Spiel, und
wenn nicht - warum nicht?

NUTZERWUNSCH, nach dem Blick auf andere Oberflaechen fuer den MiSTer:
ein Arcade-Spiel, das nicht startet, sagt auf dem MiSTer nichts dazu.
Man sieht ein schwarzes Bild oder landet wieder im Menue. Dabei steht in
der .mra-Datei alles, was es braucht:

    <rbf>jtcps1</rbf>                       der Core
    <rom index="0" zip="sf2.zip|sf2ce.zip"> die ROM-Dateien (eine reicht)
        <part name="sf2e_30g.11e" crc="fe39ee33"/>   jedes Teil mit
                                                      seiner Pruefsumme

DIE PRUEFUNG LIEST NUR. Sie oeffnet .mra-Dateien und das
Inhaltsverzeichnis der ZIP-Dateien (das steht am Ende einer ZIP und
traegt je Datei ihre CRC - entpackt wird nichts). Sie schreibt
ausschliesslich ihren eigenen Bericht (BERICHT_FILE), und den nur bei
der Pruefung ALLER Spiele.

WAS SIE NICHT PRUEFT, und das steht so auch im Bericht: die
Gesamtpruefsumme (md5) der fertig zusammengesetzten ROM. Dafuer
muesste jedes Teil entpackt und in der Reihenfolge der .mra
zusammengesetzt werden - fuer ein Neo-Geo-Spiel Dutzende Megabyte, und
der Bericht kaeme fuer 3000 Spiele erst nach einer halben Stunde. Fehlt
kein Teil und passt jede Teilpruefsumme, passt praktisch immer auch das
Ganze.

DREI ERGEBNISSE je Spiel:

    ok         Core da, eine ROM-Datei da, jedes Teil mit passender CRC
    unsicher   alles da, aber ein Teil nur dem NAMEN nach - mit anderer
               CRC (ein anderer Stand des ROM-Sets). Das startet oft,
               manchmal mit Fehlern im Bild, manchmal gar nicht.
    fehler     Core, ROM-Datei oder Teile fehlen, oder die .mra ist
               nicht lesbar
"""
import os
import time

import zipfile

# Build 408: erst beim ersten Gebrauch geladen (fe/faul.py) - gebraucht
# erst, wenn eine .mra gelesen wird.
from fe.faul import Modul as _Modul
ET = _Modul("xml.etree.ElementTree")

ARCADE_ORDNER = "/media/fat/_Arcade"
SD_WURZEL = "/media/fat"
BERICHT_FILE = "/media/fat/frontend/arcade_pruefung.txt"

# Wo MiSTer ROM-Dateien sucht: unter jedem Spiele-Ordner (Karte, USB,
# Netz - fe.paths.GAMES_BASES) die Unterordner mame und hbmame, dazu die
# alte Ablage unter _Arcade.
ROM_UNTERORDNER = ("mame", "hbmame")
ALTE_ROM_ORDNER = ("/media/fat/_Arcade/mame", "/media/fat/_Arcade/hbmame")

OK, UNSICHER, FEHLER = "ok", "unsicher", "fehler"

# Mehr Zeilen zu fehlenden Teilen zeigt eine Seite nicht - der Rest steht
# als Zahl da.
TEILE_ZEIGEN = 3


def _games_basen():
    try:
        import fe.paths
        return list(fe.paths.GAMES_BASES)
    except Exception:                                    # noqa: BLE001
        return ["/media/fat/games"]


def mra_lesen(pfad):
    """Die .mra-Datei, so weit die Pruefung sie braucht:

        {"name", "rbf", "roms": [{"zips": [...], "teile": [
            {"name", "crc", "zips": [...]}]}], "fehler": None}

    "crc" ist eine Zahl oder None, "zips" am Teil die Dateien, die das
    Teil selbst nennt (zip="..."). Teile ohne Namen und ohne CRC sind
    Daten direkt in der .mra (Fuellbytes) - die braucht keine Datei."""
    erg = {"name": os.path.splitext(os.path.basename(pfad))[0], "rbf": "",
           "roms": [], "fehler": None}
    try:
        wurzel = ET.parse(pfad).getroot()
    except (OSError, ET.ParseError) as e:
        erg["fehler"] = str(e) or type(e).__name__
        return erg
    _n = wurzel.findtext("name")
    if _n and _n.strip():
        erg["name"] = _n.strip()
    erg["rbf"] = (wurzel.findtext("rbf") or "").strip()
    for rom in wurzel.iter("rom"):
        zips = [z.strip() for z in (rom.get("zip") or "").split("|")
                if z.strip()]
        teile = []
        for part in rom.iter("part"):
            name = (part.get("name") or "").strip()
            crc_t = (part.get("crc") or "").strip().lower()
            crc = None
            if crc_t:
                try:
                    crc = int(crc_t, 16)
                except ValueError:
                    crc = None
            if not name and crc is None:
                continue
            eigene = [z.strip() for z in (part.get("zip") or "").split("|")
                      if z.strip()]
            teile.append({"name": name, "crc": crc, "zips": eigene})
        if zips or teile:
            erg["roms"].append({"zips": zips, "teile": teile})
    return erg


class Pruefung(object):
    """Merkt sich Ordnerinhalte und ZIP-Verzeichnisse - bei der Pruefung
    aller Spiele teilen sich viele .mra dieselben Dateien (Neo-Geo,
    CPS1, die Klone eines Spiels)."""

    def __init__(self, arcade_ordner=None, sd_wurzel=None, basen=None,
                 alte_rom_ordner=None):
        self.arcade_ordner = arcade_ordner or ARCADE_ORDNER
        self.sd_wurzel = sd_wurzel or SD_WURZEL
        self.basen = basen if basen is not None else _games_basen()
        self.alte_rom_ordner = (alte_rom_ordner if alte_rom_ordner
                                is not None else ALTE_ROM_ORDNER)
        self._ordner = {}
        self._zips = {}
        self._zip_orte = {}

    # -- Ordner und Dateien -------------------------------------------------
    def _liste(self, ordner):
        if ordner not in self._ordner:
            try:
                self._ordner[ordner] = os.listdir(ordner)
            except OSError:
                self._ordner[ordner] = []
        return self._ordner[ordner]

    def core_finden(self, rbf, mra_pfad):
        """Der Core zur .mra, oder None. Gesucht wird wie bei MiSTer:
        "<rbf>.rbf" oder "<rbf>_<Datum>.rbf", im Ordner der .mra, in
        seinem Unterordner cores und in jedem cores-Ordner darueber bis
        zur Karte - so findet auch ein Spiel aus _alternatives den Core
        unter _Arcade/cores. Bei mehreren gewinnt der neueste Name."""
        if not rbf:
            return None
        klein = rbf.lower()
        orte = []
        ordner = os.path.dirname(os.path.abspath(mra_pfad))
        orte.append(ordner)
        while True:
            orte.append(os.path.join(ordner, "cores"))
            if (os.path.normpath(ordner) == os.path.normpath(self.sd_wurzel)
                    or os.path.dirname(ordner) == ordner):
                break
            ordner = os.path.dirname(ordner)
        orte.append(os.path.join(self.arcade_ordner, "cores"))
        for ort in orte:
            treffer = sorted(
                (d for d in self._liste(ort)
                 if d.lower().endswith(".rbf")
                 and (d.lower() == klein + ".rbf"
                      or d.lower().startswith(klein + "_"))),
                key=lambda d: d.lower())
            if treffer:
                return os.path.join(ort, treffer[-1])
        return None

    def zip_finden(self, name):
        """Wo liegt diese ROM-Datei? Der erste Fund, oder None."""
        if name in self._zip_orte:
            return self._zip_orte[name]
        gefunden = None
        orte = [os.path.join(b, u) for b in self.basen
                for u in ROM_UNTERORDNER] + list(self.alte_rom_ordner)
        for ort in orte:
            p = os.path.join(ort, name)
            if os.path.isfile(p):
                gefunden = p
                break
        self._zip_orte[name] = gefunden
        return gefunden

    def zip_inhalt(self, pfad):
        """(CRCs, Namen in Kleinschrift) aus dem Inhaltsverzeichnis, oder
        None, wenn die Datei keine lesbare ZIP ist. Entpackt wird nichts."""
        if pfad not in self._zips:
            try:
                with zipfile.ZipFile(pfad) as z:
                    infos = z.infolist()
                self._zips[pfad] = (
                    set(i.CRC for i in infos),
                    set(os.path.basename(i.filename).lower() for i in infos))
            except (OSError, zipfile.BadZipFile, ValueError):
                self._zips[pfad] = None
        return self._zips[pfad]

    # -- Ein Spiel ----------------------------------------------------------
    def pruefen(self, mra_pfad):
        """{"titel", "pfad", "stand", "zeilen": [(ok, Schluessel, Args)],
        "core", "fehlt": [(name, crc)], "anders": [(name, crc)]}.

        ok in den Zeilen ist True (gruen), False (rot) oder None (nur zur
        Auskunft) - dieselbe Form wie beim Computer-Check."""
        mra = mra_lesen(mra_pfad)
        zeilen = []
        erg = {"titel": mra["name"], "pfad": mra_pfad, "zeilen": zeilen,
               "core": None, "fehlt": [], "anders": []}
        if mra["fehler"]:
            zeilen.append((False, "arc_fazit_fehler", ()))
            zeilen.append((False, "arc_mra_kaputt", (mra["fehler"][:60],)))
            erg["stand"] = FEHLER
            return erg
        fehler = unsicher = False
        core = self.core_finden(mra["rbf"], mra_pfad)
        erg["core"] = core
        if core:
            zeilen.append((True, "arc_core_da", (os.path.basename(core),)))
        else:
            zeilen.append((False, "arc_core_fehlt", (mra["rbf"] or "?",)))
            fehler = True
        alle_zips = []
        for rom in mra["roms"]:
            for z in rom["zips"]:
                if z not in alle_zips:
                    alle_zips.append(z)
        if not alle_zips and not any(t["zips"] for r in mra["roms"]
                                     for t in r["teile"]):
            zeilen.append((None, "arc_ohne_zip", ()))
        gesamt = gefunden = 0
        for rom in mra["roms"]:
            # EINE der genannten Dateien reicht ("sf2.zip|sf2ce.zip") -
            # gesucht wird ein Teil in ALLEN vorhandenen, so wie die
            # Klone eines Spiels ihre Teile auf Eltern und Kind verteilen.
            da = []
            kaputt = False
            for z in rom["zips"]:
                p = self.zip_finden(z)
                if p:
                    inhalt = self.zip_inhalt(p)
                    if inhalt is None:
                        zeilen.append((False, "arc_zip_kaputt", (z,)))
                        fehler = kaputt = True
                    else:
                        da.append(inhalt)
            if rom["zips"]:
                if da:
                    zeilen.append((True, "arc_zip_da",
                                   (" | ".join(rom["zips"])[:60],)))
                elif not kaputt:
                    zeilen.append((False, "arc_zip_fehlt",
                                   (" | ".join(rom["zips"])[:60],)))
                    fehler = True
            for teil in rom["teile"]:
                quellen = list(da)
                for z in teil["zips"]:
                    p = self.zip_finden(z)
                    inhalt = self.zip_inhalt(p) if p else None
                    if inhalt is not None:
                        quellen.append(inhalt)
                gesamt += 1
                if teil["crc"] is not None and any(
                        teil["crc"] in q[0] for q in quellen):
                    gefunden += 1
                    continue
                if teil["name"] and any(teil["name"].lower() in q[1]
                                        for q in quellen):
                    if teil["crc"] is None:
                        gefunden += 1
                    else:
                        erg["anders"].append((teil["name"], teil["crc"]))
                        unsicher = True
                    continue
                erg["fehlt"].append((teil["name"] or "?", teil["crc"]))
                fehler = True
        if gesamt:
            if gefunden == gesamt:
                zeilen.append((True, "arc_teile_ok", (gesamt,)))
            else:
                if erg["fehlt"]:
                    zeilen.append((False, "arc_teile_fehlen",
                                   (len(erg["fehlt"]), gesamt)))
                for name, crc in erg["fehlt"][:TEILE_ZEIGEN]:
                    zeilen.append((False, "arc_teil_fehlt",
                                   (name[:40], _crc_text(crc))))
                if erg["anders"]:
                    zeilen.append((None, "arc_teile_anders",
                                   (len(erg["anders"]), gesamt)))
                for name, crc in erg["anders"][:TEILE_ZEIGEN]:
                    zeilen.append((None, "arc_teil_anders",
                                   (name[:40], _crc_text(crc))))
        erg["stand"] = FEHLER if fehler else (UNSICHER if unsicher else OK)
        zeilen.insert(0, ({OK: True, UNSICHER: None, FEHLER: False}
                          [erg["stand"]], "arc_fazit_" + erg["stand"], ()))
        return erg

    # -- Alle Spiele --------------------------------------------------------
    def alle_mra(self):
        """Alle .mra unter _Arcade (mit Unterordnern, ohne cores und
        versteckte Ordner), sortiert."""
        raus = []
        for wurzel, ordner, dateien in os.walk(self.arcade_ordner):
            ordner[:] = sorted(o for o in ordner
                               if not o.startswith(".")
                               and o.lower() != "cores")
            for d in dateien:
                if d.lower().endswith(".mra") and not d.startswith("."):
                    raus.append(os.path.join(wurzel, d))
        return sorted(raus)


def grund(erg):
    """(Schluessel, Argumente) der Zeile, die sagt, WARUM ein Spiel nicht
    "ok" ist - die erste rote, bei "unsicher" die erste graue. Fuer die
    Uebersicht aller Spiele, die je Spiel nur eine Zeile hat."""
    gesucht = False if erg.get("stand") == FEHLER else None
    for ok, key, args in erg.get("zeilen", [])[1:]:
        if ok is gesucht:
            return key, args
    return None


def _crc_text(crc):
    return "%08x" % crc if isinstance(crc, int) else "-"


def alle_pruefen(pruefung=None, fortschritt=None, abbrechen=None):
    """Jede .mra pruefen. fortschritt(n, gesamt) wird zwischendurch
    gerufen, abbrechen() darf True liefern. Rueckgabe:
    {"ergebnisse": [...], "gesamt", "geprueft", "abgebrochen",
     "zaehler": {ok, unsicher, fehler}}"""
    p = pruefung or Pruefung()
    liste = p.alle_mra()
    raus = {"ergebnisse": [], "gesamt": len(liste), "geprueft": 0,
            "abgebrochen": False,
            "zaehler": {OK: 0, UNSICHER: 0, FEHLER: 0}}
    letzte = 0.0
    for i, pfad in enumerate(liste):
        if abbrechen is not None and abbrechen():
            raus["abgebrochen"] = True
            break
        try:
            erg = p.pruefen(pfad)
        except Exception as e:                           # noqa: BLE001
            erg = {"titel": os.path.basename(pfad), "pfad": pfad,
                   "stand": FEHLER, "core": None, "fehlt": [], "anders": [],
                   "zeilen": [(False, "arc_fazit_fehler", ()),
                              (False, "arc_mra_kaputt", (str(e)[:60],))]}
        raus["ergebnisse"].append(erg)
        raus["zaehler"][erg["stand"]] += 1
        raus["geprueft"] = i + 1
        jetzt = time.monotonic()
        if fortschritt is not None and (jetzt - letzte >= 0.25
                                        or i + 1 == len(liste)):
            letzte = jetzt
            fortschritt(i + 1, len(liste))
    return raus


def bericht_text(ergebnis, uebersetzen):
    """Der Bericht als Text - fuer die Datei. uebersetzen(schluessel,
    *args) ist t() aus fe.translations; hier steht kein eigener Text,
    damit Bildschirm und Datei dasselbe sagen."""
    z = ergebnis["zaehler"]
    zeilen = [uebersetzen("arc_alle_titel"),
              time.strftime("%Y-%m-%d %H:%M"),
              uebersetzen("arc_alle_fertig", ergebnis["geprueft"], z[OK],
                          z[FEHLER], z[UNSICHER])]
    if ergebnis.get("abgebrochen"):
        zeilen.append(uebersetzen("arc_alle_abbruch", ergebnis["geprueft"],
                                  ergebnis["gesamt"]))
    zeilen.append(uebersetzen("arc_alle_ohne_md5"))
    for stand in (FEHLER, UNSICHER):
        teil = [e for e in ergebnis["ergebnisse"] if e["stand"] == stand]
        if not teil:
            continue
        zeilen.append("")
        zeilen.append(uebersetzen("arc_alle_" + stand) + " (%d)" % len(teil))
        for e in teil:
            zeilen.append("")
            zeilen.append("%s  [%s]" % (e["titel"], e["pfad"]))
            for ok, key, args in e["zeilen"][1:]:
                zeichen = {True: "  + ", False: "  - ", None: "    "}[ok]
                zeilen.append(zeichen + uebersetzen(key, *args))
    return "\n".join(zeilen) + "\n"


def bericht_schreiben(text, pfad=None):
    """Den Bericht ablegen - ueber eine Zwischendatei, damit nie ein
    halber Bericht liegt. Rueckgabe: der Pfad, oder None."""
    pfad = pfad or BERICHT_FILE
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, pfad)
        return pfad
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return None
