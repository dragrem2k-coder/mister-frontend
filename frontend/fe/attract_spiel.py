# -*- coding: utf-8 -*-
"""Attract-Modus mit Gameplay (Build 419).

NUTZERWUNSCH: "Waere eine Erweiterung des Attract-Modus machbar? Dass man
aussuchen kann, ob nur Cover angezeigt werden oder ob der Attract-Modus
auch zwischen Spielen hin und her wechseln kann, sodass man Gameplay
sieht? Mit einstellbarer Zeit, wie lange es gezeigt wird?"

DREI ARTEN (Datei /media/fat/frontend/attract_art):
    cover     wie bisher: nur Cover, alle 6 Sekunden ein anderes (Vorgabe)
    wechsel   Cover und Gameplay im Wechsel: WECHSEL_COVER_SEKUNDEN Cover,
              dann laeuft ein Spiel, dann wieder Cover ...
    gameplay  nur Gameplay: ein Spiel nach dem anderen

DIE ZEIT JE SPIEL (Datei /media/fat/frontend/attract_spielzeit): ZEITEN.
Unter 45 Sekunden sieht man oft nur den Titelbildschirm - die meisten
Spiele zeigen ihre eigene Demo erst nach 20 bis 60 Sekunden ohne Eingabe.

GESTARTET WIRD WIE IN DER VORFUEHRUNG (Frontend.run_core(vorfuehrung=)):
Standard-Core, keine Fragen, keine Spielzeit, kein Tagebuch, keine
Erfolge, kein Town, kein "Wie war's?". Dazu hier:

  * NUR SICHERE SYSTEME (ERLAUBT): Arcade und Modul-Konsolen, die ohne
    BIOS-Datei und ohne Eingabe anlaufen. CD-Systeme, Computer, Systeme
    mit BIOS-Pflicht (FDS, Neo Geo, ColecoVision, Lynx ...) bleiben aussen
    vor - sie haengen oder warten auf eine Taste. Eine Arcade-.mra wird
    vorher geprueft (Core und ZIPs da, fe/arcade.py); eine fertige .mgl
    wird nie gestartet.

  * JEDE TASTE BEENDET: Frontend.inp.wait_game_exit(jede_taste=True) mit
    der TastenWache unten - ueber den Tastenzustand (EVIOCGKEY) und die
    Achsen (EVIOCGABS), beides geht auch, waehrend MiSTer die Geraete
    gesperrt hat (Build 380).

  * SPIELSTAENDE BLEIBEN, WIE SIE WAREN (SpielstandSchutz): vor dem Start
    wird /media/fat/saves vermerkt (Name, Groesse, Zeit) und die Datei des
    Spiels gesichert (in den Arbeitsspeicher). Danach: was neu dazukam,
    wird geloescht - es kann nur aus diesem Anlauf stammen; was sich
    geaendert hat und gesichert ist, wird zurueckgeschrieben (.tmp und
    os.replace, alte Zeit wieder gesetzt). Nichts anderes wird angefasst.

Nur die Cover-Art bleibt die Vorgabe: wer nichts einstellt, merkt nichts.
"""
import glob
import os
import random

import fe.zufallsauswahl as _ZA

ART_DATEI = "/media/fat/frontend/attract_art"
ZEIT_DATEI = "/media/fat/frontend/attract_spielzeit"
ARTEN = ("cover", "wechsel", "gameplay")
ART_VORGABE = "cover"
ZEITEN = (30, 45, 60, 90, 120, 180)          # Sekunden je Spiel
ZEIT_VORGABE = 60
# Bei "wechsel": so lange laufen die Cover, bevor das naechste Spiel kommt.
WECHSEL_COVER_SEKUNDEN = 30.0
# Bei "gameplay": so lange steht nach der Rueckkehr das Cover-Bild, bevor
# das naechste Spiel startet (MiSTer braucht die Pause ohnehin, und man
# sieht, dass Dragend noch da ist).
GAMEPLAY_PAUSE_SEKUNDEN = 4.0
# Wie oft hintereinander ein Start schiefgehen darf, bevor der Attract-
# Modus fuer diesen Durchgang bei den Covern bleibt.
FEHLSTARTS_MAX = 3

# Arcade und Modul-Konsolen, die ohne BIOS-Datei und ohne Eingabe
# anlaufen (Schluessel aus fe/systems.py).
ERLAUBT = frozenset((
    "ARCADE",
    "NES", "SNES", "SMW_HACKS",
    "Genesis", "SMS", "GAMEGEAR", "SG1000", "S32X",
    "TGFX16",
    "GAMEBOY", "GBC", "GBA",
    "ATARI2600", "ATARI7800",
    "WONDERSWAN", "WONDERSWANCOLOR",
))

# Build 421 (Nutzer: "dass man sich beim neuen Attract-Modus die
# Kategorien aussuchen kann, die angezeigt werden sollen - wenn ich zum
# Beispiel nur SNES und NES sehen will", "an- und ausschaltbar fuer jede
# Kategorie"): welche Systeme der Attract-Modus zeigt - Cover UND Gameplay.
# Keine Datei heisst alle (auch neu dazukommende), wie beim Zufalls-Zock.
AUSWAHL_DATEI = "/media/fat/frontend/attract_systeme.json"
AUSWAHL = _ZA.SystemAuswahl(AUSWAHL_DATEI)

SAVES = "/media/fat/saves"
# Groesser ist kein Spielstand einer Modul-Konsole; was groesser ist, wird
# nicht gesichert (nur vermerkt).
SICHERN_MAX_DATEI = 2 * 1024 * 1024
SICHERN_MAX_GESAMT = 8 * 1024 * 1024


# ----------------------------------------------------------------------
# Einstellungen
# ----------------------------------------------------------------------
def _lesen(pfad):
    try:
        with open(pfad) as f:
            return f.read().strip()
    except (OSError, UnicodeDecodeError):
        return None


def _schreiben(pfad, text):
    """Ueber .tmp und os.replace - eine volle Karte laesst die alte Datei
    stehen, statt eine leere zu hinterlassen."""
    tmp = pfad + ".tmp"
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(tmp, "w") as f:
            f.write(text)
        os.replace(tmp, pfad)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def art_laden(pfad=None):
    w = _lesen(pfad or ART_DATEI)
    return w if w in ARTEN else ART_VORGABE


def art_weiter(pfad=None):
    jetzt = art_laden(pfad)
    neu = ARTEN[(ARTEN.index(jetzt) + 1) % len(ARTEN)]
    _schreiben(pfad or ART_DATEI, neu)
    return neu


def zeit_laden(pfad=None):
    w = _lesen(pfad or ZEIT_DATEI)
    try:
        z = int(w)
    except (TypeError, ValueError):
        return ZEIT_VORGABE
    return z if z in ZEITEN else ZEIT_VORGABE


def zeit_weiter(pfad=None):
    jetzt = zeit_laden(pfad)
    neu = ZEITEN[(ZEITEN.index(jetzt) + 1) % len(ZEITEN)]
    _schreiben(pfad or ZEIT_DATEI, str(neu))
    return neu


def zeit_text(sekunden):
    """'30 s', '1 min', '1,5 min' - fuer die Beschriftung."""
    if sekunden < 60:
        return "%d s" % sekunden
    if sekunden % 60 == 0:
        return "%d min" % (sekunden // 60)
    return ("%.1f min" % (sekunden / 60.0)).replace(".", ",")


# ----------------------------------------------------------------------
# Welche Spiele
# ----------------------------------------------------------------------
def spielbar(eintrag):
    """Darf dieses Spiel (name, syskey, arg) im Attract-Modus laufen?"""
    try:
        _name, syskey, arg = eintrag
    except (TypeError, ValueError):
        return False
    if syskey not in ERLAUBT:
        return False
    if syskey == "ARCADE":
        return (isinstance(arg, str)
                and arg.lower().endswith(".mra"))
    try:
        rom, _ext, _sk, rbf, (_dl, ft, _ix) = arg
    except (TypeError, ValueError):
        return False
    return bool(rom) and bool(rbf) and ft != "mgl"


def arcade_eintraege(cats):
    """Alle .mra aus der Arcade-Kategorie als (name, "ARCADE", pfad)."""
    raus = []

    def walk(node):
        for it in node.get("items", ()):
            if (len(it) >= 3 and it[1] == "core" and isinstance(it[2], str)
                    and it[2].lower().endswith(".mra")):
                raus.append((it[0], "ARCADE", it[2]))
        for sub in node.get("folders", {}).values():
            walk(sub)

    for _name, node, syskey in cats:
        if syskey == "ARCADE" and isinstance(node, dict):
            walk(node)
    return raus


def spielpool(konsolen_pool, cats):
    """Was im Attract-Modus spielen darf: die Konsolenspiele aus dem
    Attract-Pool (fe: _attract_games_pool) der erlaubten Systeme und alle
    Arcade-.mra."""
    pool = [e for e in konsolen_pool if spielbar(e)]
    pool.extend(e for e in arcade_eintraege(cats) if spielbar(e))
    return pool


def waehlen(pool, bevorzugt=None, ausser=None, pruefen=None, zuege=12):
    """Ein Spiel aus dem Pool - zuerst `bevorzugt` (das gerade gezeigte
    Cover), wenn es spielbar ist. `pruefen(eintrag)` darf ablehnen (eine
    .mra ohne ZIP). None, wenn sich in `zuege` Versuchen keins findet."""
    kandidaten = []
    if bevorzugt is not None and spielbar(bevorzugt):
        kandidaten.append(bevorzugt)
    if pool:
        for _ in range(zuege):
            kandidaten.append(random.choice(pool))
    for e in kandidaten:
        if ausser is not None and e == ausser and len(pool) > 1:
            continue
        if not spielbar(e):
            continue
        if pruefen is not None:
            try:
                if not pruefen(e):
                    continue
            except Exception:                            # noqa: BLE001
                continue
        return e
    return None


def stamm_namen(eintrag, mra_namen=None):
    """Die Dateinamen (ohne Endung, klein), unter denen MiSTer den
    Spielstand dieses Spiels ablegt."""
    namen = set()
    try:
        _name, syskey, arg = eintrag
    except (TypeError, ValueError):
        return namen
    if syskey == "ARCADE":
        namen.add(os.path.splitext(os.path.basename(arg))[0].lower())
        for n in mra_namen or ():
            if n:
                namen.add(os.path.splitext(os.path.basename(n))[0].lower())
    else:
        try:
            rom = arg[0]
        except (TypeError, IndexError):
            rom = None
        if rom:
            namen.add(os.path.splitext(os.path.basename(rom))[0].lower())
    return namen


# ----------------------------------------------------------------------
# Spielstaende
# ----------------------------------------------------------------------
class SpielstandSchutz(object):
    """Vorher vermerken, nachher zuruecksetzen - siehe Kopf der Datei."""

    def __init__(self, wurzel=None, log=None):
        self.wurzel = wurzel or SAVES
        self.log = log or (lambda _t: None)
        self.vorher_stand = None
        self.vorher_ordner = None
        self.sicherung = {}

    def _stand(self):
        dateien, ordner = {}, set()
        if not os.path.isdir(self.wurzel):
            return dateien, ordner
        for wo, dirs, files in os.walk(self.wurzel):
            rel_wo = os.path.relpath(wo, self.wurzel)
            if rel_wo != ".":
                ordner.add(rel_wo)
            for f in files:
                p = os.path.join(wo, f)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                rel = os.path.relpath(p, self.wurzel)
                dateien[rel] = (st.st_size, st.st_mtime_ns)
        return dateien, ordner

    def vorher(self, staemme):
        """Stand vermerken und die Dateien mit diesen Namen sichern."""
        self.vorher_stand, self.vorher_ordner = self._stand()
        self.sicherung = {}
        gesamt = 0
        staemme = {s.lower() for s in staemme if s}
        for rel, (groesse, mtime) in sorted(self.vorher_stand.items()):
            stamm = os.path.splitext(os.path.basename(rel))[0].lower()
            if stamm not in staemme:
                continue
            if (groesse > SICHERN_MAX_DATEI
                    or gesamt + groesse > SICHERN_MAX_GESAMT):
                self.log("Attract: %s nicht gesichert (zu gross)" % rel)
                continue
            try:
                with open(os.path.join(self.wurzel, rel), "rb") as f:
                    daten = f.read()
            except OSError as e:
                self.log("Attract: %s nicht lesbar: %s" % (rel, e))
                continue
            self.sicherung[rel] = (daten, mtime)
            gesamt += len(daten)
        return len(self.sicherung)

    def nachher(self):
        """Neues loeschen, Gesichertes zurueckschreiben. Liefert
        {"geloescht": [...], "zurueck": [...], "unbekannt": [...]}."""
        erg = {"geloescht": [], "zurueck": [], "unbekannt": []}
        if self.vorher_stand is None:
            return erg
        jetzt, ordner = self._stand()
        for rel in sorted(jetzt):
            p = os.path.join(self.wurzel, rel)
            if rel not in self.vorher_stand:
                try:
                    os.remove(p)
                    erg["geloescht"].append(rel)
                except OSError as e:
                    self.log("Attract: %s nicht entfernt: %s" % (rel, e))
                continue
            if jetzt[rel] == self.vorher_stand[rel]:
                continue
            gesichert = self.sicherung.get(rel)
            if gesichert is None:
                erg["unbekannt"].append(rel)
                continue
            daten, mtime = gesichert
            tmp = p + ".tmp"
            try:
                with open(tmp, "wb") as f:
                    f.write(daten)
                os.replace(tmp, p)
                os.utime(p, ns=(mtime, mtime))
                erg["zurueck"].append(rel)
            except OSError as e:
                self.log("Attract: %s nicht zurueckgeschrieben: %s"
                         % (rel, e))
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        # Ordner, die erst jetzt entstanden sind und leer blieben (MiSTer
        # legt saves/<Core> beim ersten Start an).
        for rel in sorted(ordner - self.vorher_ordner, key=len,
                          reverse=True):
            try:
                os.rmdir(os.path.join(self.wurzel, rel))
            except OSError:
                pass
        for rel in erg["unbekannt"]:
            self.log("Attract: %s hat sich geaendert (nicht gesichert)"
                     % rel)
        self.vorher_stand = None
        self.sicherung = {}
        return erg


def saves_wurzeln(usb_muster="/media/usb*/saves"):
    """Build 423: wo MiSTer Spielstaende ablegt - /media/fat/saves und,
    wenn im OSD "Speicher: USB" gewaehlt ist, /media/usbN/saves."""
    raus = [SAVES]
    for p in sorted(glob.glob(usb_muster)):
        if os.path.isdir(p) and p not in raus:
            raus.append(p)
    return raus


class SpielstaendeSchuetzen(object):
    """Build 423: SpielstandSchutz fuer jede Wurzel aus saves_wurzeln()
    (Karte und USB) - dieselben Regeln, die Ergebnisse mit vollem Pfad."""

    def __init__(self, wurzeln=None, log=None):
        self.teile = [SpielstandSchutz(wurzel=w, log=log)
                      for w in (wurzeln if wurzeln is not None
                                else saves_wurzeln())]

    def vorher(self, staemme):
        return sum(t.vorher(staemme) for t in self.teile)

    def nachher(self):
        erg = {"geloescht": [], "zurueck": [], "unbekannt": []}
        for t in self.teile:
            e = t.nachher()
            for k in erg:
                erg[k].extend(os.path.join(t.wurzel, r) for r in e[k])
        return erg


# ----------------------------------------------------------------------
# Jede Taste
# ----------------------------------------------------------------------
class TastenWache(object):
    """Meldet, sobald an einem Geraet eine Taste NEU gedrueckt oder eine
    Richtung NEU gehalten wird. Was beim Start schon gedrueckt war (eine
    klemmende Taste, ein Stick mit Drift), zaehlt erst, wenn es einmal
    losgelassen wurde.

    geraete: {pfad: geraet} mit geraet.tasten_jetzt() und
    geraet.achse_jetzt(achse); richtung(geraet, achse, wert) -> -1/0/1;
    achsen(geraet) -> die auszuwertenden Achsen."""

    def __init__(self, richtung, achsen):
        self.richtung = richtung
        self.achsen = achsen
        self.basis = {}            # pfad -> (tasten, {achse: stellung})
        self.kaputt = set()

    def _jetzt(self, geraet):
        tasten = set(geraet.tasten_jetzt())
        stellung = {}
        for ax in self.achsen(geraet):
            try:
                stellung[ax] = self.richtung(geraet, ax,
                                             geraet.achse_jetzt(ax))
            except (OSError, ValueError, KeyError, ZeroDivisionError):
                continue
        return tasten, stellung

    def gedrueckt(self, geraete):
        """Pfad des Geraets mit einer neuen Eingabe, sonst None."""
        for pfad, geraet in list(geraete.items()):
            if pfad in self.kaputt:
                continue
            try:
                tasten, stellung = self._jetzt(geraet)
            except (OSError, AttributeError, ValueError):
                self.kaputt.add(pfad)
                continue
            alt = self.basis.get(pfad)
            if alt is None:
                self.basis[pfad] = (tasten, stellung)
                continue
            alt_tasten, alt_stellung = alt
            if tasten - alt_tasten:
                return pfad
            for ax, w in stellung.items():
                if w and alt_stellung.get(ax, 0) != w:
                    return pfad
            # Losgelassenes vergessen, damit es beim naechsten Druck zaehlt
            self.basis[pfad] = (alt_tasten & tasten,
                                {ax: (w if alt_stellung.get(ax, 0) == w
                                      else 0)
                                 for ax, w in stellung.items()})
        return None
