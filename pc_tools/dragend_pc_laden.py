#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.7: Cover, Screenshots, Titelbilder und Anleitungen aus dem
Netz, je System oder nur fuer ein einzelnes Spiel.

NUTZER: "ich haette das gerne bei uns im PC-Programm mit drin, sodass ich
dort auswaehlen kann, fuer welches System ich was runterladen will" und
"wenn ich ein neues Spiel hinzufuege, nur fuer dieses ein Artwork auswaehlen
und laden".

WOHER: dieselben Sammlungen wie update_all. Die Bilder stellt chipster6502
zusammen (github.com/chipster6502/artworkdb-...), die Anleitungen ajgowans
(Listen auf GitHub, die PDFs selbst bei archive.org). Zu jeder Art gibt es
eine Liste mit Name, Groesse und Pruefsumme, jede Datei ist einzeln zu haben.

WOHIN: nach docs/ auf dem MiSTer, an dieselbe Stelle und unter demselben
Namen wie bei update_all. fe/pc_docs.py (ab Build 498) legt nur dazu, was
fehlt. Findet Dragend das Bild unter dem Namen der Sammlung nicht - Arcade
und Neo Geo heissen dort wie der ROM-Satz -, bekommt es den Namen des Spiels.

  Angebot     die Listen eines Systems
  Zuordner    welcher Eintrag gehoert zu welchem Spiel
  LadeLauf    holen, pruefen, hinaufschicken
  Laden       Teil von App: das Fenster
"""
import collections
import hashlib
import io
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

import dragend_kern as KERN
import dragend_pc_cover as COVER
import dragend_pc_netz as NETZ
from dragend_pc_arbeit import _Lauf

AB = 498
ARTEN = ("cover", "bild", "titel", "anleitung")
BUCHSTABE = {"cover": "c", "bild": "b", "titel": "t", "anleitung": "a"}
LISTE = {"cover": "box2d", "bild": "snap", "titel": "title"}
ENDUNGEN = {"cover": (".jpg", ".jpeg", ".png"),
            "bild": (".jpg", ".jpeg", ".png"),
            "titel": (".jpg", ".jpeg", ".png"), "anleitung": (".pdf",)}
BILDER_URL = "https://raw.githubusercontent.com/chipster6502/"
LISTEN_URL = "https://raw.githubusercontent.com/ajgowans/"
PDF_URL = "https://archive.org/download/"
ERLAUBT = (BILDER_URL, LISTEN_URL, PDF_URL)
LISTE_MAX = 16 * 1024 * 1024
DATEI_MAX = 64 * 1024 * 1024
ZEILEN_MAX = 3000
FEHLER_AM_STUECK = 5

# System in Dragend -> (Bilder: Gruppe/Name, Anleitungen), je nur die
# Sammlung des Systems selbst. Fehlt ein System, gibt es dort nichts dafuer.
QUELLEN = {
    "NES": ("nintendo-consoles/nes", "nes"),
    "SNES": ("nintendo-consoles/snes", "snes"),
    "Genesis": ("sega/genesis", "megadrive"),
    "N64": ("nintendo-consoles/n64", "n64"),
    "PSX": ("sony/psx", "psx"),
    "GAMEBOY": ("nintendo-handhelds/gameboy", "gameboy"),
    "GBC": ("nintendo-handhelds/gbc", "gbc"),
    "GBA": ("nintendo-handhelds/gba", "gba"),
    "SMS": ("sega/sms", "sms"),
    "TGFX16": ("nec/tgfx16", "turbografx16"),
    "TGFX16CD": ("nec/tgfx16-cd", "turbografxcd"),
    "MegaCD": ("sega/megacd", "segacd"),
    "Saturn": ("sega/saturn", "segasaturn"),
    "NEOGEO": ("snk/neogeo", "neogeoaes"),
    "NEOGEOCD": ("snk/neogeo-cd", "neogeocd"),
    "SMW_HACKS": ("nintendo-consoles/snes", None),
    "SNES_ALTTP_TRACKER": ("nintendo-consoles/snes", None),
    "VIRTUALBOY": ("nintendo-consoles/virtualboy", "virtualboy"),
    "3DO": ("misc/3do", "3do"),
    "ADVENTUREVISION": (None, "avision"),
    "ARCADIA": (None, "arcadia2001"),
    "ASTROCADE": (None, "ballyastrocade"),
    "ATARI2600": ("atari/atari2600", "atari2600"),
    "ATARI5200": ("atari/atari5200", "atari5200"),
    "ATARI7800": ("atari/atari7800", "atari7800"),
    "ATARILYNX": ("atari/atarilynx", "atarilynx"),
    "CDI": ("misc/cd-i", "cdi"),
    "CHANNELF": (None, "channelf"),
    "COLECOVISION": ("misc/coleco", "colecovision"),
    "CREATIVISION": (None, "creativision"),
    "FDS": ("nintendo-consoles/fds", "fds"),
    "GAMEGEAR": ("sega/gamegear", "gamegear"),
    "INTELLIVISION": ("misc/intellivision", "intellivision"),
    "JAGUAR": ("atari/jaguar", "jaguar"),
    "ODYSSEY2": ("misc/odyssey2", "odyssey2"),
    "POKEMONMINI": (None, "pokemonmini"),
    "SG1000": ("sega/sg-1000", "segasg1000"),
    "S32X": ("sega/s32x", "sega32x"),
    "VC4000": (None, "vc4000"),
    "VECTREX": ("misc/vectrex", "vectrex"),
    "WONDERSWAN": ("misc/wonderswan", None),
    "WONDERSWANCOLOR": ("misc/wonderswancolor", "wonderswanc"),
    "ARCADE": ("arcade/arcade", None),
}

Eintrag = collections.namedtuple(
    "Eintrag", "art stamm endung ordner groesse md5 url")


# ------------------------------------------------------------- Namen
def vergleichsname(base):
    """Wie in Dragend (fe/namensindex.py): ohne Klammern, nur Buchstaben
    und Ziffern, gross. tools/test_dragend_pc_laden.py vergleicht beide."""
    aus, tief = [], 0
    for c in base:
        if c in "([{":
            tief += 1
        elif c in ")]}":
            tief = max(0, tief - 1)
        elif not tief and c.isalnum():
            aus.append(c.upper())
    return "".join(aus)


def ohne_nummer(name):
    """"042 Super Spiel" -> "Super Spiel", wie in Dragend."""
    return re.sub(r"^\d+\s*(?=\S)", "", name) or name


def _region(name):
    m = re.search(r"\(([^)]*)\)", name)
    return set(x.strip().lower() for x in m.group(1).split(",")) if m \
        else set()


# ------------------------------------------------------------- Netz
def holen(url, hoechstens, stopp=None, versuche=3):
    """Die Bytes hinter url. Nur von den Adressen in ERLAUBT. Ist die
    Gegenstelle ueberlastet, wird gewartet statt weiter gedraengt."""
    if not url.startswith(ERLAUBT):
        raise NETZ.Fehler("fremde Adresse")
    for n in range(versuche):
        warten = 2.0 * (n + 1)
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    url, headers=COVER.UA), timeout=40) as r:
                teile, da = [], 0
                while True:
                    if stopp is not None and stopp.is_set():
                        raise NETZ.Fehler("angehalten")
                    b = r.read(65536)
                    if not b:
                        return b"".join(teile)
                    teile.append(b)
                    da += len(b)
                    if da > hoechstens:
                        raise NETZ.Fehler("zu gross")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n + 1 == versuche:
                raise NETZ.Fehler("HTTP %d" % e.code, e.code)
            try:
                warten = min(60.0, max(warten, float(
                    e.headers.get("Retry-After") or 0)))
            except ValueError:
                pass
        except NETZ.Fehler:
            raise
        except Exception as e:                           # noqa: BLE001
            if n + 1 == versuche:
                raise NETZ.Fehler(str(getattr(e, "reason", e)))
        if stopp is not None:
            stopp.wait(warten)
        else:
            time.sleep(warten)
    raise NETZ.Fehler("nicht erreichbar")


def liste_lesen(roh, art):
    """Die Liste einer Sammlung -> ([Eintrag], Adresse von index.tsv).
    Was nicht genau so aussieht wie erwartet, bleibt weg."""
    with zipfile.ZipFile(io.BytesIO(roh)) as z:
        erste = z.infolist()[0]
        if erste.file_size > LISTE_MAX * 4:
            raise NETZ.Fehler("zu gross")
        d = json.loads(z.read(erste).decode("utf-8"))
    basis, raus, index = str(d.get("base_files_url") or ""), [], None
    for weg, v in d["files"].items():
        weg = weg.lstrip("|")
        teile = weg.split("/")
        url = v.get("url") or (basis + quote(weg) if basis else "")
        if len(teile) != 4 or teile[0] != "docs" \
                or not url.startswith(ERLAUBT):
            continue
        if teile[3] == "index.tsv":
            index = url
        stamm, endung = os.path.splitext(teile[3])
        gr = v.get("size")
        if endung.lower() in ENDUNGEN[art] and isinstance(gr, int) \
                and 0 < gr <= DATEI_MAX and v.get("hash"):
            raus.append(Eintrag(art, stamm, endung, "/".join(teile[1:3]),
                                gr, str(v["hash"]), url))
    return raus, index


class Angebot(object):
    """Was es fuer ein System gibt. listen[art] ist leer, wenn es dort
    nichts gibt, fehler[art] sagt, wenn eine Liste nicht zu laden war."""

    def __init__(self, sk, lader=holen):
        self.sk = sk
        self.listen = {a: [] for a in ARTEN}
        self.fehler = {}
        self.namen = []              # [(Name, Schluessel der Sammlung)]
        bilder, pdf = QUELLEN.get(sk, (None, None))
        wege = {}
        if bilder:
            gruppe, name = bilder.split("/")
            for a, x in LISTE.items():
                wege[a] = "%sartworkdb-%s/db/%s_%s.json.zip" % (
                    BILDER_URL, gruppe, name, x)
        if pdf:
            wege["anleitung"] = "%smanualsdb-%s/db/db.json.zip" % (
                LISTEN_URL, pdf)
        index = None
        with ThreadPoolExecutor(4) as ex:
            lauf = {a: ex.submit(lader, u, LISTE_MAX)
                    for a, u in wege.items()}
        for a in wege:
            try:
                self.listen[a], i = liste_lesen(lauf[a].result(), a)
                index = index or i
            except Exception as e:                       # noqa: BLE001
                self.fehler[a] = e
        if wege and len(self.fehler) == len(wege):
            raise next(iter(self.fehler.values()))
        if index:
            try:
                self._index(lader(index, LISTE_MAX))
            except NETZ.Fehler:
                pass                 # dann eben nur nach Namen
        self.zuordner = {a: Zuordner(self.listen[a], self.namen)
                         for a in ARTEN}

    def _index(self, roh):
        for z in roh.decode("utf-8", "replace").splitlines():
            t = z.split("\t")
            if len(t) >= 4 and not z.startswith("#") and t[0] and t[3]:
                self.namen.append((t[0], t[3]))


class Zuordner(object):
    """Findet zu einem Spiel den Eintrag. Erst genau, dann wie Dragend ohne
    Klammern, zuletzt ueber die Namensliste der Sammlung: Dort steht zu
    jeder Fassung ("... (Japan)", "kof98"), unter welchem Namen das Bild
    liegt."""

    def __init__(self, eintraege, namen=()):
        self.genau, self.aehnlich = {}, {}
        for e in eintraege:
            self.genau.setdefault(e.stamm, e)
            v = vergleichsname(e.stamm)
            if v:
                self.aehnlich.setdefault(v, []).append(e)
        self.schluessel, self.auch = {}, {}
        for name, key in namen:
            for n in (name.lower(), vergleichsname(name), key.lower()):
                if n:
                    self.schluessel.setdefault(n, set()).add(key)
            self.auch.setdefault(key, []).append(name)

    def _direkt(self, name):
        e = self.genau.get(name)
        if e is not None:
            return e
        region = _region(name)
        liste = self.aehnlich.get(vergleichsname(name)) or ()
        return min(liste, default=None, key=lambda x: (
            x.stamm.startswith("!"), not region & _region(x.stamm),
            COVER.region_rank(x.stamm), x.stamm))

    def finden(self, name, setname=""):
        """-> Eintrag oder None. Der Name des ROM-Satzes ist eindeutig und
        geht deshalb vor."""
        kurz = ohne_nummer(name)
        return (setname and (self.genau.get(setname)
                             or self._liste(setname.lower()))) \
            or self._direkt(name) \
            or self._liste(name.lower(), vergleichsname(name), kurz.lower(),
                           vergleichsname(kurz)) \
            or (self._direkt(kurz) if kurz != name else None) or None

    def _liste(self, *namen):
        for n in namen:
            keys = self.schluessel.get(n) if n else None
            # Meint derselbe Name zwei verschiedene Spiele, lieber keins
            if not keys or len({vergleichsname(k) for k in keys}) != 1:
                continue
            for k in sorted(keys):
                for x in [k] + self.auch.get(k, []):
                    e = self._direkt(x)
                    if e is not None:
                        return e
        return None


def zielname(spiel, e):
    """Unter welchem Namen die Datei auf den MiSTer kommt: wie in der
    Sammlung, wenn Dragend sie so zum Spiel findet, sonst wie das Spiel."""
    if e.stamm == spiel or (vergleichsname(spiel) and vergleichsname(
            e.stamm) == vergleichsname(spiel)):
        return e.stamm + e.endung
    return spiel + e.endung


def plan_spiele(spiele, angebot, arten):
    """[(Eintrag, Name auf dem MiSTer)] fuer alles, was den Spielen fehlt.
    Zwei Fassungen eines Spiels brauchen nur ein Bild."""
    raus, gesehen = [], set()
    for a in arten:
        z = angebot.zuordner[a]
        for name, _anzeige, hat, setname in spiele:
            v = (a, vergleichsname(name) or name)
            if BUCHSTABE[a] in hat or v in gesehen:
                continue
            e = z.finden(name, setname)
            if e is None:
                continue
            gesehen.add(v)
            ziel = (a, e.ordner, zielname(name, e).lower())
            if ziel not in gesehen:
                gesehen.add(ziel)
                raus.append((e, zielname(name, e)))
    return raus


def plan_alles(angebot, arten, vorhanden):
    """Die ganze Sammlung, ohne was schon da liegt. vorhanden(art, ordner)
    nennt die Namen."""
    raus = []
    for a in arten:
        da = {}
        for e in angebot.listen[a]:
            if e.ordner not in da:
                da[e.ordner] = {n.lower() for n in vorhanden(a, e.ordner)}
            if (e.stamm + e.endung).lower() not in da[e.ordner]:
                raus.append((e, e.stamm + e.endung))
    return raus


def nachtragen(spiele, da):
    """Geladenes in der Liste vermerken, nach derselben Regel, nach der
    Dragend es findet. Am MiSTer neu lesen dauerte bei Arcade 28 s. da sind
    (Art, Dateiname), die Buchstaben stehen dann in jedem Spiel."""
    genau = {(a, os.path.splitext(n)[0]) for a, n in da}
    aehnlich = {(a, vergleichsname(n)) for a, n in genau}
    for x in spiele:
        v = vergleichsname(x[0])
        for a in ARTEN:
            if BUCHSTABE[a] not in x[2] and (
                    (a, x[0]) in genau or (v and (a, v) in aehnlich)):
                x[2] += BUCHSTABE[a]


def umfang(plan, block=0):
    """(Dateien, Bytes, Bytes auf der Karte)"""
    b = max(1, block)
    return (len(plan), sum(e.groesse for e, _n in plan),
            sum((e.groesse + b - 1) // b * b for e, _n in plan))


# -------------------------------------------------------------- Lauf
class LadeLauf(_Lauf):
    """Den Plan abarbeiten. Die Bilder laufen zu dritt, die Anleitungen nur
    zu zweit: archive.org ist langsam und soll es nicht ausbaden."""

    def __init__(self, klient, sk, plan, lader=holen, schon=None):
        _Lauf.__init__(self)
        self.k, self.sk, self.plan = klient, sk, list(plan)
        self.lader, self.schon = lader, dict(schon or {})
        self.am_stueck = 0
        self.halt = None
        self.da = []                 # (Art, Name), was jetzt dort liegt
        n, g, _b = umfang(self.plan)
        self._setzen(gesamt=n, bytes_gesamt=g, fertig=0, bytes_fertig=0,
                     neu=0, vorhanden=0, fehler=0, datei="")

    def _lauf(self):
        bilder = [x for x in self.plan if x[0].art != "anleitung"]
        pdfs = [x for x in self.plan if x[0].art == "anleitung"]
        try:
            for liste, n in ((bilder, 3), (pdfs, 2)):
                with ThreadPoolExecutor(n) as ex:
                    list(ex.map(self._eine, liste))
                if self.halt is not None:
                    raise self.halt
        finally:
            if self.stand()["neu"]:
                self.k.docs_ende(self.sk)

    def _eine(self, x):
        e, name = x
        if self._stopp.is_set() or self.halt is not None:
            return
        self._setzen(datei=name)
        aus_dem_netz = False
        try:
            daten = self.schon.get(e.url)
            if daten is None:
                aus_dem_netz = True
                daten = self.lader(e.url, e.groesse, self._stopp)
                aus_dem_netz = False
            if len(daten) != e.groesse or hashlib.md5(
                    daten).hexdigest() != e.md5:
                raise NETZ.Fehler("Pruefsumme")
            neu = self.k.docs_hoch(self.sk, e.art, e.ordner, name, daten)
            self._plus("neu" if neu else "vorhanden")
            self.da.append((e.art, name))
            self.am_stueck = 0
        except (NETZ.PinNoetig, NETZ.Gesperrt, NETZ.Veraltet) as f:
            self.halt = f
            return
        except NETZ.Fehler as f:
            if self._stopp.is_set():
                return
            # Diese Gruende gelten auch fuer jede weitere Datei, ebenso ein
            # MiSTer, der nicht mehr antwortet
            if str(f) in ("kein Platz", "ausgeschaltet") or (
                    not aus_dem_netz and not f.status
                    and str(f) != "Pruefsumme"):
                self.halt = f
                return
            self._plus("fehler")
            self._melden("%s: %s" % (name, f))
            with self._sperre:
                self.am_stueck += 1
                if self.am_stueck >= FEHLER_AM_STUECK:
                    self.halt = f
        self._plus("fertig")
        self._plus("bytes_fertig", e.groesse)


# --------------------------------------------------------- Oberflaeche
TEXTE = {
    "de": {
        "ld_knopf": "Bilder & PDFs …",
        "ld_titel": "Bilder & Anleitungen laden",
        "ld_sub": "Aus denselben Sammlungen wie update_all. Es kommt nur "
        "dazu, was fehlt. Vorhandenes bleibt, wie es ist.",
        "ld_build": "Dafür braucht der MiSTer Dragend ab Build 498. Update "
        "am MiSTer: System → Start & Updates.",
        "ld_cover": "Cover", "ld_bild": "Screenshot", "ld_titel_a": "Titelbild",
        "ld_anleitung": "Anleitung",
        "ld_suchen": "Spiel suchen", "ld_nur": "Nur wo es etwas zu holen "
        "gibt", "ld_spiel": "Spiel",
        "ld_laedt": "Lese die Spiele und die Listen …",
        "ld_nichts": "Für dieses System gibt es in den Sammlungen nichts. "
        "Cover holt auf der Seite „Cover“ der Knopf „Fehlende am MiSTer "
        "laden“.",
        "ld_zahl": "%d Spiele. ✓ ist da, ↓ kann geladen werden, – gibt es "
        "dort nicht. Frei auf der Karte: %s.",
        "ld_mehr": "Nur die ersten %d sind zu sehen, bitte suchen.",
        "ld_f_liste": "Nicht zu laden: %s.",
        "ld_aus": "Die fremden Bilder sind in Dragend ausgeschaltet. Was du "
        "hier lädst, erscheint erst, wenn du sie im Systemmenü wieder "
        "einschaltest.",
        "ld_waehle": "Links ein Spiel wählen.",
        "ld_da": "Schon da. Vorhandenes wird nicht ersetzt.",
        "ld_vorschlag": "%s\n%s", "ld_keins": "Nichts gefunden. Unten kannst "
        "du selbst suchen.",
        "ld_leer": "Gibt es für dieses System nicht.",
        "ld_bild_laedt": "Lade Vorschau …", "ld_ohne_bild": "Keine Vorschau",
        "ld_andere": "Anderen Eintrag suchen", "ld_eintrag": "Eintrag",
        "ld_eins": "Nur das laden", "ld_spiel_alles": "Alles für dieses "
        "Spiel",
        "ld_meine": "Meine Spiele", "ld_paket": "Ganze Sammlung",
        "ld_start": "Fehlendes laden", "ld_umfang": "%s: %d (%s)",
        "ld_summe": "%d Dateien, %s. Belegt auf der Karte rund %s.",
        "ld_langsam": "Anleitungen kommen langsam, oft 10 Sekunden und mehr "
        "je Stück.",
        "ld_platz": "Das passt nicht auf die Karte: gebraucht rund %s, frei "
        "%s.",
        "ld_rechnet": "Sehe nach, was fehlt …",
        "ld_lauf": "%d von %d: %s",
        "ld_fertig": "Fertig: %d neu", "ld_stopp": "Angehalten: %d neu",
        "ld_schon": ", %d waren schon da", "ld_schief": ", %d gingen nicht",
        "ld_mini": "Die Miniaturen dazu rechnet der MiSTer selbst, oder "
        "schneller die Seite „Miniaturen“.",
        "ld_f_kein Platz": "Auf der Karte ist kein Platz mehr.",
        "ld_f_ausgeschaltet": "Am MiSTer ist das Schreiben vom PC aus "
        "abgeschaltet (frontend/pc_dateien_aus).",
        "ld_f_Pruefsumme": "Prüfsumme stimmt nicht",
        "ld_ging_nicht": "Das ging nicht: %s"},
    "en": {
        "ld_knopf": "Images & PDFs …",
        "ld_titel": "Get images & manuals",
        "ld_sub": "From the same collections update_all uses. Only what is "
        "missing is added. Existing files stay as they are.",
        "ld_build": "This needs Dragend build 498 or later on the MiSTer. "
        "Update there: System → Start & updates.",
        "ld_cover": "Cover", "ld_bild": "Screenshot",
        "ld_titel_a": "Title screen", "ld_anleitung": "Manual",
        "ld_suchen": "Search game", "ld_nur": "Only where something can be "
        "added", "ld_spiel": "Game",
        "ld_laedt": "Reading the games and the lists …",
        "ld_nichts": "The collections have nothing for this system. For "
        "covers, use “Fetch missing on the MiSTer” on the page “Covers”.",
        "ld_zahl": "%d games. ✓ is there, ↓ can be added, – is not "
        "available. Free on the card: %s.",
        "ld_mehr": "Only the first %d are shown, please search.",
        "ld_f_liste": "Could not be loaded: %s.",
        "ld_aus": "External images are switched off in Dragend. What you get "
        "here only appears after you switch them back on in the system menu.",
        "ld_waehle": "Choose a game on the left.",
        "ld_da": "Already there. Existing files are not replaced.",
        "ld_vorschlag": "%s\n%s", "ld_keins": "Nothing found. You can search "
        "for it yourself below.",
        "ld_leer": "Not available for this system.",
        "ld_bild_laedt": "Loading preview …", "ld_ohne_bild": "No preview",
        "ld_andere": "Search another entry", "ld_eintrag": "Entry",
        "ld_eins": "Get only this", "ld_spiel_alles": "Everything for this "
        "game",
        "ld_meine": "My games", "ld_paket": "Whole collection",
        "ld_start": "Get what is missing", "ld_umfang": "%s: %d (%s)",
        "ld_summe": "%d files, %s. Takes about %s on the card.",
        "ld_langsam": "Manuals arrive slowly, often 10 seconds or more "
        "each.",
        "ld_platz": "This does not fit on the card: needs about %s, free "
        "%s.",
        "ld_rechnet": "Checking what is missing …",
        "ld_lauf": "%d of %d: %s",
        "ld_fertig": "Done: %d new", "ld_stopp": "Stopped: %d new",
        "ld_schon": ", %d were already there", "ld_schief": ", %d failed",
        "ld_mini": "The MiSTer makes the thumbnails itself, or use the page "
        "“Thumbnails”, which is faster.",
        "ld_f_kein Platz": "There is no space left on the card.",
        "ld_f_ausgeschaltet": "Writing from the PC is switched off on the "
        "MiSTer (frontend/pc_dateien_aus).",
        "ld_f_Pruefsumme": "wrong checksum",
        "ld_ging_nicht": "That did not work: %s"}}
ART_TEXT = {"cover": "ld_cover", "bild": "ld_bild", "titel": "ld_titel_a",
            "anleitung": "ld_anleitung"}
RESERVE = 200 * 1024 * 1024          # so viel soll auf der Karte frei bleiben


class Laden(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py."""

    F = {}
    groesse = None                   # setzt dragend_pc.py
    LD_VORSCHAU = (250, 140)

    def laden_anfang(self):
        self.ld = None
        self.ld_angebote = {}        # System -> Angebot

    def ld_fenster(self, menue=None, spiel=None):
        """Das Fenster, gleich mit dem System aus menue und dem Spiel."""
        if self.klient is None:
            return
        if self.mister_build < AB:
            self._meldung("showinfo", self.t["ld_build"])
            return
        if self._offen(self.ld):
            self.ld["w"].lift()
            return
        t, F, ctk = self.t, self.F, self.ctk
        w = self._fenster(t["ld_titel"], 1000, 690)
        w.minsize(900, 640)
        d = self.ld = {"w": w, "nr": 0, "lauf": None, "spiele": [],
                       "gezeigt": [], "angebot": None, "sk": None,
                       "stand": {}, "art": "cover", "wahl": {},
                       "bild_nr": 0, "bytes": {}, "funde": {}, "eintraege":
                       [], "plan": None, "spiel": spiel, "da": {}}
        # ---- oben
        self._label(w, t["ld_sub"], 12, farbe=F["leise"]).pack(
            anchor="w", padx=18, pady=(12, 4))
        z = ctk.CTkFrame(w, fg_color="transparent")
        z.pack(fill="x", padx=16, pady=(0, 6))
        d["sys"] = self._menue(z, self.ld_laden, breite=210)
        d["sys"].pack(side="left")
        d["suche"] = self._ld_feld(z, t["ld_suchen"], self.ld_zeigen)
        d["suche"].pack(side="left", fill="x", expand=True, padx=10)
        d["nur"] = self._kasten(z, t["ld_nur"])
        d["nur"].configure(command=self.ld_zeigen)
        d["nur"].select()
        d["nur"].pack(side="left")
        # ---- unten, zuerst gepackt: Im kleinen Fenster schrumpft die Liste
        d["text"] = self._label(w, "", 12, farbe=F["leise"], wraplength=930,
                                justify="left")
        d["text"].pack(side="bottom", anchor="w", padx=18, pady=(0, 10))
        d["balken"] = ctk.CTkProgressBar(w, progress_color=F["akzent"],
                                         fg_color=F["rand"], height=8)
        d["balken"].set(0)
        d["balken"].pack(side="bottom", fill="x", padx=18, pady=(4, 4))
        unten = self._karte(w)
        unten.pack(side="bottom", fill="x", padx=16, pady=4)
        z = ctk.CTkFrame(unten, fg_color="transparent")
        z.pack(fill="x", padx=12, pady=(10, 4))
        d["was"] = self._ld_wahl(z, [t["ld_meine"], t["ld_paket"]],
                                 lambda _v: self.ld_rechnen())
        d["was"].set(t["ld_meine"])
        d["was"].pack(side="left", padx=(0, 14))
        d["arten"] = {}
        for a in ARTEN:
            k = self._kasten(z, t[ART_TEXT[a]])
            k.configure(command=self._ld_knoepfe)
            if a == "cover":
                k.select()
            k.pack(side="left", padx=(0, 12))
            d["arten"][a] = k
        z = ctk.CTkFrame(unten, fg_color="transparent")
        z.pack(fill="x", padx=12, pady=(2, 10))
        d["k_start"] = self._knopf(z, t["ld_start"], self.ld_alles,
                                   haupt=True, state="disabled")
        d["k_start"].pack(side="left")
        d["k_stopp"] = self._knopf(z, t["anhalten"], self.ld_anhalten,
                                   state="disabled")
        d["k_stopp"].pack(side="left", padx=8)
        d["summe"] = self._label(z, "", 12, farbe=F["leise"], wraplength=620,
                                 justify="left")
        d["summe"].pack(side="left", padx=6)
        # ---- rechts: ein Spiel
        mitte = ctk.CTkFrame(w, fg_color="transparent")
        mitte.pack(fill="both", expand=True, padx=16, pady=2)
        r = self._karte(mitte)
        r.pack(side="right", fill="y", padx=(10, 0))
        d["name"] = self._label(r, t["ld_waehle"], 13, True, wraplength=270,
                                justify="left")
        d["name"].pack(anchor="w", padx=12, pady=(10, 4))
        d["k_art"] = self._ld_wahl(r, [t[ART_TEXT[a]] for a in ARTEN],
                                   self._ld_art, 11)
        d["k_art"].set(t["ld_cover"])
        d["k_art"].pack(padx=12)
        # unten zuerst, die Liste der Eintraege darf schrumpfen
        z = ctk.CTkFrame(r, fg_color="transparent")
        z.pack(side="bottom", fill="x", padx=12, pady=(4, 10))
        d["k_eins"] = self._knopf(z, t["ld_eins"], self.ld_eins, width=112,
                                  state="disabled")
        d["k_eins"].pack(side="left")
        d["k_spiel"] = self._knopf(z, t["ld_spiel_alles"], self.ld_spiel,
                                   width=150, state="disabled")
        d["k_spiel"].pack(side="left", padx=(8, 0))
        b, h = self.LD_VORSCHAU
        d["bild"] = ctk.CTkLabel(r, text="", width=b, height=h,
                                 fg_color=F["bg"], corner_radius=8,
                                 text_color=F["leise"],
                                 font=self._schrift(12))
        d["bild"].pack(padx=12, pady=8)
        d["info"] = self._label(r, "", 11, farbe=F["leise"], wraplength=270,
                                justify="left")
        d["info"].pack(anchor="w", padx=12)
        d["esuche"] = self._ld_feld(r, t["ld_andere"], self._ld_eintraege)
        d["esuche"].pack(fill="x", padx=12, pady=(6, 4))
        rahmen, d["ebaum"] = self._baum(r, (
            ("e", t["ld_eintrag"], 250, True),), hoehe=3)
        rahmen.pack(fill="both", expand=True, padx=12)
        d["ebaum"].bind("<<TreeviewSelect>>", self._ld_eintrag)
        # ---- links: die Spiele
        rahmen, d["baum"] = self._baum(mitte, (
            ("spiel", t["ld_spiel"], 300, True),) + tuple(
                (a, t[ART_TEXT[a]], 82, False) for a in ARTEN), hoehe=6)
        rahmen.pack(side="left", fill="both", expand=True)
        d["baum"].bind("<<TreeviewSelect>>", lambda _e: self._ld_gewaehlt())
        namen = [s["name"] for s in self.systeme if s.get("ordner")]
        d["sys"].configure(values=namen or [""])
        vor = menue.get() if menue is not None else ""
        d["sys"].set(vor if vor in namen else (namen or [""])[0])
        self.ld_laden()

    def _ld_von_liste(self, baum):
        """Das markierte Spiel der Seite "Cover" oder "ROMs"."""
        quelle = self.cv_liste if baum is self.cv_fbaum else self.rom_gezeigt
        w = [int(i) for i in baum.selection() if i.isdigit()]
        return quelle[w[0]]["name"] if len(w) == 1 and w[0] < len(
            quelle) else None

    def _ld_feld(self, eltern, hinweis, befehl):
        F = self.F
        f = self.ctk.CTkEntry(
            eltern, placeholder_text=hinweis, height=30, width=120,
            fg_color=F["bg"], border_color=F["rand"], text_color=F["text"])
        f.bind("<KeyRelease>", lambda _e: befehl())
        return f

    def _ld_wahl(self, eltern, werte, befehl, schrift=12):
        F = self.F
        return self.ctk.CTkSegmentedButton(
            eltern, values=werte, command=befehl,
            selected_color=F["auswahl"], selected_hover_color=F["akzent"],
            unselected_color=F["feld"], unselected_hover_color=F["feld2"],
            fg_color=F["feld"], text_color=F["text"],
            font=self._schrift(schrift))

    # -------------------------------------------------------- Lesen
    def ld_laden(self):
        """Spiele und Listen des Systems holen."""
        d, t, k = self.ld, self.t, self.klient
        s = self._sys(d["sys"])
        d["nr"] += 1
        nr = d["nr"]
        d["sk"] = s["key"] if s else None
        d["spiele"], d["angebot"], d["funde"] = [], None, {}
        d["da"], d["plan"] = {}, None
        self.ld_zeigen()
        if s is None or k is None:
            d["text"].configure(text=t["ld_nichts"])
            return
        sk = s["key"]
        d["text"].configure(text=t["ld_laedt"])

        def arbeit():
            a = self.ld_angebote.get(sk)
            if a is None or a.fehler:
                a = Angebot(sk)
            st = k.docs_stand(sk)
            funde = {}
            for x in st["spiele"]:
                funde[x[0]] = {
                    b: None if BUCHSTABE[b] in x[2]
                    else a.zuordner[b].finden(x[0], x[3]) for b in ARTEN}
            return a, st, funde

        def fertig(e):
            if not self._offen(d) or nr != d["nr"]:
                return
            d["angebot"], d["stand"], d["funde"] = e
            self.ld_angebote[sk] = e[0]
            d["spiele"] = e[1]["spiele"]
            d["grund"] = ""
            self.ld_zeigen()
            self._ld_aufschlagen()
            self.ld_rechnen()

        def fehler(e):
            if self._offen(d) and nr == d["nr"]:
                self._ld_fehler(e)
        self.hintergrund(arbeit, fertig, fehler)

    def _ld_fehler(self, e):
        if isinstance(e, (NETZ.PinNoetig, NETZ.Gesperrt, NETZ.Veraltet)):
            self._fehler_zeigen(e)
        self.ld["text"].configure(text=self._ld_grund(e))

    def _ld_grund(self, e):
        return self.t.get("ld_f_" + str(e)) or self.t["ld_ging_nicht"] % e

    def _ld_aufschlagen(self):
        """Das Spiel, mit dem das Fenster geoeffnet wurde."""
        d = self.ld
        name, d["spiel"] = d["spiel"], None
        if not name:
            return
        if name not in [x[0] for x in d["gezeigt"]]:
            d["nur"].deselect()
            self.ld_zeigen()
        for i, x in enumerate(d["gezeigt"]):
            if x[0] == name:
                d["baum"].selection_set(str(i))
                d["baum"].see(str(i))

    # ------------------------------------------------------ Anzeige
    def ld_zeigen(self):
        d, t = self.ld, self.t
        vorher = self._ld_spiel()
        w = d["suche"].get().strip().lower().split()
        nur, gezeigt = bool(d["nur"].get()), []
        for x in d["spiele"]:
            if all(y in x[1].lower() for y in w) and (
                    not nur or any(d["funde"][x[0]].values())):
                gezeigt.append(x)
        zuviel = len(gezeigt) > ZEILEN_MAX
        d["gezeigt"] = gezeigt = gezeigt[:ZEILEN_MAX]
        b = d["baum"]
        b.delete(*b.get_children())
        for i, x in enumerate(gezeigt):
            f = d["funde"][x[0]]
            b.insert("", "end", iid=str(i), values=(x[1],) + tuple(
                "✓" if BUCHSTABE[a] in x[2] else "↓" if f[a] else "–"
                for a in ARTEN))
            if vorher is not None and x[0] == vorher[0]:
                b.selection_set(str(i))
                b.see(str(i))
        a = d["angebot"]
        if a is not None:
            if not any(a.listen.values()):
                satz = [t["ld_nichts"]]
            else:
                satz = [t["ld_zahl"] % (len(d["spiele"]),
                                        self.groesse(d["stand"]["frei"]))]
            if zuviel:
                satz.append(t["ld_mehr"] % ZEILEN_MAX)
            if a.fehler:
                satz.append(t["ld_f_liste"] % ", ".join(
                    "%s (%s)" % (t[ART_TEXT[x]], a.fehler[x])
                    for x in ARTEN if x in a.fehler))
            if not d["stand"].get("gezeigt", True):
                satz.append(t["ld_aus"])
            if not d["stand"].get("an", True):
                satz.append(t["ld_f_ausgeschaltet"])
            if d.get("grund"):
                satz.insert(0, d["grund"])
            d["text"].configure(text=" ".join(satz))
        self._ld_gewaehlt()

    def _ld_spiel(self):
        d = self.ld
        w = d["baum"].selection()
        return d["gezeigt"][int(w[0])] if w and int(w[0]) < len(
            d["gezeigt"]) else None

    def _ld_art(self, _v=None):
        d = self.ld
        wert = d["k_art"].get()
        for a in ARTEN:
            if self.t[ART_TEXT[a]] == wert:
                d["art"] = a
        self._ld_gewaehlt()

    def _ld_gewaehlt(self):
        """Ein anderes Spiel oder eine andere Art: Vorschlag zeigen."""
        d, x = self.ld, self._ld_spiel()
        d["name"].configure(text=x[1] if x else self.t["ld_waehle"])
        if d["esuche"].get():        # leer geraeumt fehlte der Hinweis
            d["esuche"].delete(0, "end")
        self._ld_eintraege()
        self._ld_vorschau()

    def _ld_fund(self, x, a):
        """Was fuer Spiel x und Art a geladen wuerde: selbst gewaehlt oder
        der Vorschlag."""
        return self.ld["wahl"].get((self.ld["sk"], x[0], a)) \
            or self.ld["funde"][x[0]][a]

    def _ld_eintraege(self):
        """Die Eintraege der Sammlung, die zur Suche passen."""
        d, x, a = self.ld, self._ld_spiel(), self.ld["art"]
        b = d["ebaum"]
        b.delete(*b.get_children())
        d["eintraege"] = []
        if x is None or d["angebot"] is None or BUCHSTABE[a] in x[2]:
            return
        w = d["esuche"].get().strip().lower().split()
        jetzt = self._ld_fund(x, a)
        if w:
            liste = [e for e in d["angebot"].listen[a]
                     if all(y in e.stamm.lower() for y in w)]
        elif jetzt is not None:
            liste = [jetzt]
        else:                        # was mit demselben Wort anfaengt
            erstes = re.split(r"[\s,:_-]+", x[0].lower())[0]
            liste = [e for e in d["angebot"].listen[a] if len(erstes) > 2
                     and e.stamm.lower().startswith(erstes)]
        d["eintraege"] = sorted(liste, key=lambda e: e.stamm.lower())[:200]
        for i, e in enumerate(d["eintraege"]):
            b.insert("", "end", iid=str(i), values=(e.stamm,))

    def _ld_eintrag(self, _e=None):
        d, x = self.ld, self._ld_spiel()
        w = d["ebaum"].selection()
        if x is not None and w:
            d["wahl"][d["sk"], x[0], d["art"]] = d["eintraege"][int(w[0])]
            self._ld_vorschau()

    def _ld_vorschau(self):
        d, t, x, a = self.ld, self.t, self._ld_spiel(), self.ld["art"]
        d["bild_nr"] += 1
        nr, text, info, e = d["bild_nr"], "", "", None
        if x is not None and d["angebot"] is not None:
            e = None if BUCHSTABE[a] in x[2] else self._ld_fund(x, a)
            if BUCHSTABE[a] in x[2]:
                text, info = "✓", t["ld_da"]
            elif e is not None:
                info = t["ld_vorschlag"] % (e.stamm, self.groesse(e.groesse))
                text = "PDF" if a == "anleitung" else t["ld_bild_laedt"]
            else:
                info = t["ld_keins" if d["angebot"].listen[a]
                         else "ld_leer"]
        self._ld_bild(None, text)
        d["info"].configure(text=info)
        self._ld_knoepfe()
        if e is None or a == "anleitung":
            return

        def arbeit():
            time.sleep(0.25)         # beim Durchblaettern nicht jedes holen
            if nr != d["bild_nr"]:
                return None
            daten = d["bytes"].get(e.url)
            if daten is None:
                daten = holen(e.url, e.groesse, versuche=1)
                if len(d["bytes"]) > 40:
                    d["bytes"].clear()
                d["bytes"][e.url] = daten
            bild = KERN.bild_oeffnen(daten).convert("RGB")
            b, h = self.LD_VORSCHAU
            m = min((b - 10) / bild.width, (h - 10) / bild.height)
            return bild.resize((max(1, round(bild.width * m)),
                                max(1, round(bild.height * m))))

        def fertig(bild):
            if bild is not None and self._offen(d) and nr == d["bild_nr"]:
                self._ld_bild(bild, "")

        def fehler(_e):
            if self._offen(d) and nr == d["bild_nr"]:
                self._ld_bild(None, t["ld_ohne_bild"])
        self.hintergrund(arbeit, fertig, fehler)

    def _ld_bild(self, bild, text):
        # CustomTkinter nimmt ein Bild nur weg, wenn ein leeres kommt
        from PIL import Image
        d = self.ld
        if bild is None:
            bild = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        d["foto"] = self.ctk.CTkImage(bild, size=bild.size)
        d["bild"].configure(image=d["foto"], text=text)

    # -------------------------------------------------------- Umfang
    def ld_rechnen(self):
        """Wie viel fehlt je Art? Fuer die ganze Sammlung muss der MiSTer
        sagen, was schon in den Ordnern liegt."""
        d, t, k = self.ld, self.t, self.klient
        d["plan"] = None
        a, nr = d["angebot"], d["nr"]
        self._ld_knoepfe()
        if a is None:
            return
        if d["was"].get() == t["ld_meine"]:
            d["plan"] = {x: plan_spiele(d["spiele"], a, (x,))
                         for x in ARTEN}
            self._ld_knoepfe()
            return
        sk, da = d["sk"], d["da"]

        def vorhanden(art, ordner):
            if (art, ordner) not in da:
                da[art, ordner] = k.docs_da(sk, art, ordner)
            return da[art, ordner]

        def fertig(plan):
            if self._offen(d) and nr == d["nr"] \
                    and d["was"].get() == t["ld_paket"]:
                d["plan"] = plan
                self._ld_knoepfe()

        def fehler(e):
            if self._offen(d) and nr == d["nr"]:
                d["was"].set(t["ld_meine"])
                self._ld_fehler(e)
        d["summe"].configure(text=t["ld_rechnet"])
        self.hintergrund(lambda: {x: plan_alles(a, (x,), vorhanden)
                                  for x in ARTEN}, fertig, fehler)

    def _ld_gewaehlte_arten(self):
        d = self.ld
        return [a for a in ARTEN if d["arten"][a].get()
                and d["angebot"] is not None and d["angebot"].listen[a]]

    def _ld_knoepfe(self):
        d, t = self.ld, self.t
        ruht, plan = d["lauf"] is None, d["plan"]
        darf = ruht and d["stand"].get("an", True)
        block = d["stand"].get("block", 0)
        for a in ARTEN:
            text = t[ART_TEXT[a]]
            if plan is not None:
                n, g, _b = umfang(plan[a])
                text = t["ld_umfang"] % (text, n, self.groesse(g)) if n \
                    else "%s: 0" % text
            d["arten"][a].configure(text=text)
        satz, los = "", False
        if plan is not None:
            arten = self._ld_gewaehlte_arten()
            n, g, b = umfang([x for a in arten for x in plan[a]], block)
            frei = d["stand"].get("frei", 0)
            if n and b + RESERVE > frei:
                satz = t["ld_platz"] % (self.groesse(b), self.groesse(frei))
            elif n:
                los = True
                satz = t["ld_summe"] % (n, self.groesse(g), self.groesse(b))
                if "anleitung" in arten and plan["anleitung"]:
                    satz += " " + t["ld_langsam"]
        if plan is not None or d["angebot"] is None:
            d["summe"].configure(text=satz)
        d["k_start"].configure(state="normal" if los and darf
                               else "disabled")
        d["k_stopp"].configure(state="disabled" if ruht else "normal")
        x = self._ld_spiel()
        eins = x is not None and d["angebot"] is not None and darf
        d["k_eins"].configure(state="normal" if eins and self._ld_plan_eins(
            x, (d["art"],)) else "disabled")
        d["k_spiel"].configure(state="normal" if eins and self._ld_plan_eins(
            x, ARTEN) else "disabled")
        d["sys"].configure(state="normal" if ruht else "disabled")

    def _ld_plan_eins(self, x, arten):
        raus = []
        for a in arten:
            e = None if BUCHSTABE[a] in x[2] else self._ld_fund(x, a)
            if e is not None:
                raus.append((e, zielname(x[0], e)))
        return raus

    # ---------------------------------------------------------- Lauf
    def ld_eins(self):
        x = self._ld_spiel()
        if x is not None:
            self._ld_los(self._ld_plan_eins(x, (self.ld["art"],)))

    def ld_spiel(self):
        x = self._ld_spiel()
        if x is not None:
            self._ld_los(self._ld_plan_eins(x, ARTEN))

    def ld_alles(self):
        d = self.ld
        if d["plan"] is not None:
            self._ld_los([x for a in self._ld_gewaehlte_arten()
                          for x in d["plan"][a]])

    def ld_anhalten(self):
        if self._offen(self.ld) and self.ld["lauf"] is not None:
            self.ld["lauf"].anhalten()

    def _ld_los(self, plan):
        d, sk, k = self.ld, self.ld["sk"], self.klient
        if not plan or d["lauf"] is not None or k is None:
            return
        d["lauf"] = lauf = LadeLauf(k, sk, plan, schon=d["bytes"])
        self._ld_knoepfe()
        lauf.starten()

        def blick():
            # erst fragen, ob er laeuft: Sonst ist der Stand aelter als
            # das Ende
            laeuft, st = lauf.laeuft(), lauf.stand()
            if not self._offen(d):
                lauf.anhalten()              # Fenster zu
            elif laeuft:
                d["balken"].set(min(1.0, st["bytes_fertig"] / float(
                    st["bytes_gesamt"] or 1)))
                d["text"].configure(text=self.t["ld_lauf"] % (
                    min(st["fertig"] + 1, st["gesamt"]), st["gesamt"],
                    st["datei"]))
            if laeuft:
                self.root.after(150, blick)
                return
            if st["neu"]:
                self.me_vergessen("cover", sk, k)
                self.me_vergessen("lesen", sk, k)
                if self.seite == "cover":
                    self.cv_stand_laden()
                elif self.seite == "lesen":
                    self.le_laden()
            if self._offen(d):
                d["lauf"] = None
                d["balken"].set(0)
                if sk == d["sk"]:
                    self._ld_nachtragen(lauf)
                self._ld_ende(st, {e.art for e, _n in plan})
        blick()

    def _ld_nachtragen(self, lauf):
        d = self.ld
        nachtragen(d["spiele"], lauf.da)
        for x in d["spiele"]:
            for a in ARTEN:
                if BUCHSTABE[a] in x[2]:
                    d["funde"][x[0]][a] = None
        d["da"] = {}
        da = set(lauf.da)
        d["stand"]["frei"] = max(0, d["stand"].get("frei", 0) - umfang(
            [p for p in lauf.plan if (p[0].art, p[1]) in da],
            d["stand"].get("block", 0))[2])

    def _ld_ende(self, st, arten):
        t = self.t
        satz = t["ld_fertig" if st["phase"] == "fertig"
                 else "ld_stopp"] % st["neu"]
        if st["vorhanden"]:
            satz += t["ld_schon"] % st["vorhanden"]
        if st["fehler"]:
            satz += t["ld_schief"] % st["fehler"]
        satz += "."
        if st["phase"] == "fehler":
            satz += " " + self._ld_grund(st["fehlertext"])
        elif st["phase"] == "pin":
            self.pin_fragen(lambda: None)
        elif st["meldungen"]:
            satz += " " + "; ".join(st["meldungen"][:2]) + "."
        if st["neu"] and "cover" in arten:
            satz += " " + t["ld_mini"]
        self.letzte_meldung = satz
        self.ld["grund"] = satz
        self.ld_zeigen()
        self.ld_rechnen()
