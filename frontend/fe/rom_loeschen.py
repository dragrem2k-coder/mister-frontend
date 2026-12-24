# -*- coding: utf-8 -*-
"""Spiele am MiSTer loeschen (Build 451).

NUTZERWUNSCH: "ausserdem waere es ganz nett Roms die man nicht braucht am
Mister selbst loeschen zu koennen" - "Arcade auch mit loeschen Funktion".

Das ist die EINZIGE Stelle in Dragend, die ROM-Dateien anfasst. Deshalb:

  * AUS, bis der Nutzer es einschaltet (rom_loeschen_an()).
  * VERSCHOBEN, NICHT GELOESCHT: jede Datei kommt in den Papierkorb auf
    DEMSELBEN Laufwerk (<Laufwerk>/dragend_papierkorb/<Kennung>/<Nr>/), das
    ist ein Umbenennen und kostet weder Zeit noch Platz. Was wohin kam,
    steht vorher in KORB_DATEI. Endgueltig weg ist es erst beim Leeren.
  * GANZ ODER GAR NICHT: laesst sich eine Datei nicht verschieben, kommen
    die anderen sofort zurueck.
  * IM ZWEIFEL NICHT: ein Archiv mit weiteren Spielen, eine Verknuepfung,
    ein Pfad ausserhalb der Spieleordner, ein Festplatten-Abbild - dann
    sagt der Plan, warum es nicht geht (hindernis).
  * SPIELSTAENDE liegen woanders (saves, savestates) und bleiben.

ARCADE: ein Spiel ist eine .mra und eine oder mehrere ZIP-Dateien unter
games/mame. Die ZIPs teilen sich viele Spiele (Klone, Neo Geo, QSound).
ZipNutzung kennt deshalb ALLE .mra der Karte; verschoben wird eine ZIP nur,
wenn keine andere .mra sie nennt.

Nichts hier zeichnet. Python 3.9, nur Standardbibliothek.
"""
import html
import json
import os
import pickle
import re
import stat
import time

from fe.log import LOG
import fe.atomar as ATOMAR

SCHALTER = "/media/fat/frontend/rom_loeschen_an"
KORB_DATEI = "/media/fat/frontend/rom_papierkorb.json"
KORB_NAME = "dragend_papierkorb"
MRA_MERKER = "/media/fat/frontend/mra_zips.pkl"
MEDIEN = "/media"
SD = "/media/fat"

# Ein Abbild ist eine ganze Festplatte: mehrere Spiele, und die Spielstaende
# liegen DARIN.
NICHT_SYSTEME = ("AO486",)
# Teile von Cores und BIOS-Dateien - die bleiben, auch wenn nur ein einziges
# Spiel auf der Karte sie nennt.
ZIP_BLEIBT = frozenset((
    "jtbeta.zip", "neogeo.zip", "qsound.zip", "qsound_hle.zip", "pgm.zip",
    "decocass.zip", "stvbios.zip", "cpzn1.zip", "cpzn2.zip", "skns.zip",
    "namcoc69.zip", "namcoc70.zip", "namcoc75.zip", "namco50.zip",
    "namco51.zip", "namco52.zip", "namco53.zip", "namco54.zip",
    "namco62.zip", "midssio.zip", "ym2608.zip", "ym3812.zip"))


class Abgebrochen(Exception):
    """fortschritt() hat True geliefert."""


# ------------------------------------------------------------ der Schalter
def an(pfad=None):
    return os.path.exists(pfad or SCHALTER)


def schalten(pfad=None):
    pfad = pfad or SCHALTER
    try:
        if os.path.exists(pfad):
            os.remove(pfad)
        else:
            open(pfad, "w").close()
    except OSError:
        pass
    return os.path.exists(pfad)


# --------------------------------------------------------------- der Plan
class Plan(object):
    def __init__(self, titel=""):
        self.titel = titel
        self.teile = []          # [(Pfad, Groesse)] - das wird verschoben
        self.bleibt = []         # [(Dateiname, Zahl der anderen Spiele)]
        self.hindernis = None    # (Textschluessel, *Werte)

    @property
    def groesse(self):
        return sum(g for _p, g in self.teile)

    def dazu(self, pfad):
        pfad = os.path.normpath(pfad)
        if any(p == pfad for p, _g in self.teile):
            return
        self.teile.append((pfad, os.lstat(pfad).st_size))

    def aufnehmen(self, anderer):
        """Mehrere Fassungen auf einmal: alles oder nichts."""
        if self.hindernis is None:
            self.hindernis = anderer.hindernis
        for p, g in anderer.teile:
            if not any(q == p for q, _g in self.teile):
                self.teile.append((p, g))
        for b in anderer.bleibt:
            if b not in self.bleibt:
                self.bleibt.append(b)


def _echte_datei(pfad):
    try:
        return stat.S_ISREG(os.lstat(pfad).st_mode)
    except OSError:
        return False


def _darunter(pfad, ordner):
    return pfad.startswith(os.path.normpath(ordner).rstrip("/") + "/")


_CUE_DATEI = re.compile(r'^\s*FILE\s+(?:"([^"]+)"|(\S+))', re.I | re.M)


def cue_dateien(cue):
    """Die Dateien einer .cue - nur solche im selben Ordner. None, wenn sie
    nicht zu lesen ist."""
    try:
        with open(cue, "rb") as f:
            text = f.read(1 << 20).decode("utf-8", "surrogateescape")
    except OSError:
        return None
    raus = []
    for m in _CUE_DATEI.finditer(text):
        n = m.group(1) or m.group(2)
        if "/" not in n and "\\" not in n and n not in ("", ".", ".."):
            raus.append(n)
    return raus


def _im_ordner(namen, name):
    """Der wirkliche Name einer Datei im Ordner (Gross/Klein egal)."""
    if name in namen:
        return name
    klein = name.lower()
    return next((n for n in namen if n.lower() == klein), None)


def plan_spiel(pfad, endungen, wurzeln, syskey=None, discs=(), titel="",
               zip_namen=None):
    """Was zu einem Spiel gehoert.

    endungen   alle ROM-Endungen (klein, mit Punkt)
    wurzeln    die Systemordner, unter denen Spiele liegen duerfen
    discs      die Pfade aller Teile eines mehrteiligen Spiels
    zip_namen  f(Archiv) -> Namen darin oder None"""
    plan = Plan(titel or os.path.basename(pfad))
    if syskey in NICHT_SYSTEME:
        plan.hindernis = ("rl_abbild",)
        return plan
    pfad = os.path.normpath(pfad)
    m = re.match(r"(?i)(.*?\.zip)/", pfad)
    if m and not os.path.isdir(m.group(1)):
        archiv = m.group(1)
        namen = zip_namen(archiv) if zip_namen else None
        if namen is None:
            plan.hindernis = ("rl_weg",)
            return plan
        innen = pfad[len(archiv) + 1:]
        andere = [n for n in namen if not n.endswith("/")
                  and os.path.normpath(n) != innen
                  and os.path.splitext(n)[1].lower() in endungen]
        if andere:
            plan.hindernis = ("rl_im_archiv", os.path.basename(archiv),
                              len(andere))
            return plan
        teile = [archiv]
    else:
        teile = [os.path.normpath(p) for p in discs] or [pfad]
        if pfad not in teile:
            teile.insert(0, pfad)
    for p in teile:
        if os.path.islink(p):
            plan.hindernis = ("rl_verknuepfung",)
            return plan
        if not _echte_datei(p):
            plan.hindernis = ("rl_weg",)
            return plan
        if not any(_darunter(p, w) for w in wurzeln):
            plan.hindernis = ("rl_ausserhalb",)
            return plan
    try:
        for p in teile:
            _teile_dazu(plan, p, teile, endungen)
    except OSError:
        plan.hindernis = ("rl_weg",)
    return plan


def _teile_dazu(plan, pfad, teile, endungen):
    plan.dazu(pfad)
    ordner, name = os.path.split(pfad)
    stamm, endung = os.path.splitext(name)
    namen = os.listdir(ordner)
    dazu = []
    if endung.lower() == ".cue":
        # Was eine ANDERE .cue im Ordner auch nennt, bleibt.
        fremd = set()
        for n in namen:
            q = os.path.join(ordner, n)
            if n.lower().endswith(".cue") and q not in teile:
                eigene = cue_dateien(q)
                if eigene is None:
                    raise OSError("cue nicht lesbar: " + q)
                fremd.update(x.lower() for x in eigene)
        eigene = cue_dateien(pfad)
        if eigene is None:
            raise OSError("cue nicht lesbar: " + pfad)
        for n in eigene:
            if n.lower() not in fremd:
                dazu.append(_im_ordner(namen, n))
    # Begleitdateien mit demselben Namen - aber nur, wenn kein zweites
    # Spiel so heisst (Spiel.sfc neben Spiel.smc).
    if not any(os.path.splitext(n)[0].lower() == stamm.lower()
               and os.path.splitext(n)[1].lower() in endungen
               and os.path.join(ordner, n) not in teile
               and n not in dazu for n in namen):
        muster = re.compile(re.escape(stamm) + r"(\.msu|\.sbi|-\d+\.pcm)$",
                            re.I)
        dazu += [n for n in namen if muster.match(n)]
    for n in dazu:
        if n and _echte_datei(os.path.join(ordner, n)):
            plan.dazu(os.path.join(ordner, n))


# ----------------------------------------------------------------- Arcade
_ZIP_ATTR = re.compile(rb"""\bzip\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)


def zips_im_text(roh):
    """Alle ZIP-Namen einer .mra, klein geschrieben. Bewusst ohne XML zu
    zerlegen: auch eine fehlerhafte oder auskommentierte Stelle zaehlt - ein
    Spiel zu viel heisst nur, dass die ZIP bleibt."""
    raus = set()
    for a, b in _ZIP_ATTR.findall(roh):
        for z in html.unescape((a or b).decode("utf-8", "replace")
                               ).split("|"):
            z = os.path.basename(z.strip()).lower()
            if z:
                raus.add(z)
    return raus


class ZipNutzung(object):
    """Welche .mra nennt welche ZIP? Gelesen wird die ganze Karte (alle
    _-Ordner).

    BUILD 454, NUTZER: "das loeschen der spiele dauert immer etwas". Seine
    Karte hat ueber 22000 .mra, und jedes Loeschen aendert einen Ordner -
    bis Build 453 hiess das: beim naechsten Mal ALLE noch einmal lesen.
    Jetzt steht je Ordner und Datei da, was darin war. Nachgesehen wird je
    Ordner EINMAL (Aenderungszeit); in einem geaenderten je Datei (Groesse
    und Zeit), gelesen nur, was neu ist. Der Stand liegt auf der Karte
    (merker) und gilt auch nach dem Ausschalten.

    UEBERSCHRIEBENE DATEIEN aendern die Zeit ihres Ordners nicht. Das tut
    der Downloader (Update All); hat er seit dem letzten Mal gearbeitet
    (_stempel_jetzt()), wird jede Datei einzeln verglichen."""

    FASSUNG = 1

    def __init__(self, sd=None, merker=None):
        self.sd = os.path.realpath(sd or SD)
        self.merker = merker
        # Ordner -> [Zeit, Unterordner, {Name: (Groesse, Zeit, ZIPs) oder
        # None = noch zu lesen}, {Name der Verknuepfung: Ziel}]
        self._ordner = {}
        self._stempel = None
        self._geladen = merker is None
        self.gelesen = 0         # Dateien in diesem Lauf (Protokoll, Test)
        self.unlesbar = 0
        self.fertig = False

    # -- der Stand auf der Karte -------------------------------------------
    def _laden(self):
        if self._geladen:
            return
        self._geladen = True
        try:
            with open(self.merker, "rb") as f:
                d = pickle.load(f)
            if d["fassung"] == self.FASSUNG and d["sd"] == self.sd:
                self._ordner, self._stempel = d["ordner"], d["stempel"]
        except Exception:                                # noqa: BLE001
            self._ordner, self._stempel = {}, None

    def speichern(self):
        if self.merker is None:
            return
        try:
            with ATOMAR.datei(self.merker, "wb", sync=False) as f:
                pickle.dump({"fassung": self.FASSUNG, "sd": self.sd,
                             "stempel": self._stempel,
                             "ordner": self._ordner}, f,
                            protocol=pickle.HIGHEST_PROTOCOL)
        except (OSError, pickle.PicklingError) as e:
            LOG("ROM loeschen: %s nicht gemerkt: %s" % (self.merker, e))

    def _stempel_jetzt(self):
        """Hat der Downloader gearbeitet? Seine Dateien, Groesse, Zeit."""
        raus = []
        try:
            with os.scandir(os.path.join(self.sd, "Scripts", ".config",
                                         "downloader")) as it:
                for e in it:
                    st = e.stat()
                    raus.append((e.name, st.st_size, st.st_mtime_ns))
        except OSError:
            pass
        return sorted(raus)

    # -- lesen ---------------------------------------------------------------
    def _einen_ordner(self, pfad, genau):
        """Eintrag eines Ordners - der alte, wenn sich nichts getan hat."""
        zeit = os.stat(pfad).st_mtime_ns
        alt = self._ordner.get(pfad)
        if alt is not None and alt[0] == zeit and not genau:
            return alt
        bekannt = alt[2] if alt else {}
        unter, dateien, links = [], {}, {}
        with os.scandir(pfad) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() != "cores":
                        unter.append(e.name)
                elif not e.name.lower().endswith(".mra"):
                    continue
                elif e.is_symlink():
                    links[e.name] = os.path.realpath(e.path)
                else:
                    w = bekannt.get(e.name)
                    if w is not None:
                        st = e.stat()
                        if (st.st_size, st.st_mtime_ns) != w[:2]:
                            w = None
                    dateien[e.name] = w
        return [zeit, unter, dateien, links]

    def schritte(self):
        """Ein Durchgang in kleinen Schritten: liefert nach jedem Ordner
        und jeder gelesenen Datei (fertig, insgesamt). Wer aufhoert,
        verliert nichts - der naechste Durchgang liest nur den Rest."""
        self._laden()
        self.fertig = False
        self.gelesen = 0
        stempel = self._stempel_jetzt()
        genau = self._stempel is None or stempel != self._stempel
        offen = []
        for n in sorted(os.listdir(self.sd), reverse=True):
            o = os.path.join(self.sd, n)
            if n.startswith("_") and os.path.isdir(o):
                offen.append(os.path.realpath(o))
        gesehen, kaputt = set(), 0
        while offen:
            o = offen.pop()
            if o in gesehen:
                continue
            gesehen.add(o)
            try:
                eintrag = self._ordner[o] = self._einen_ordner(o, genau)
            except OSError:
                # Was darin steht, weiss niemand - also bleibt jede ZIP.
                gesehen.discard(o)
                kaputt += 1
                continue
            offen += [os.path.join(o, u)
                      for u in sorted(eintrag[1], reverse=True)]
            yield 0, 1
        for o in [o for o in self._ordner if o not in gesehen]:
            del self._ordner[o]
        # Erst jetzt: ein abgebrochener genauer Vergleich faengt neu an.
        self._stempel = stempel
        lesen = [(o, n) for o, e in self._ordner.items()
                 for n, w in e[2].items() if w is None]
        gleiche = {}
        self.unlesbar = kaputt
        for i, (o, n) in enumerate(lesen):
            try:
                with open(os.path.join(o, n), "rb") as f:
                    st = os.fstat(f.fileno())
                    zips = tuple(sorted(zips_im_text(f.read())))
                self._ordner[o][2][n] = (st.st_size, st.st_mtime_ns,
                                         gleiche.setdefault(zips, zips))
                self.gelesen += 1
            except OSError:
                self.unlesbar += 1
            yield i + 1, len(lesen)
        self.fertig = True
        if self.gelesen:
            self.speichern()

    def lesen(self, fortschritt=None):
        for i, (nr, alle) in enumerate(self.schritte()):
            if fortschritt is not None and not i % 20 \
                    and fortschritt(nr, alle):
                if self.gelesen:
                    self.speichern()
                raise Abgebrochen()
        return self

    # -- fragen --------------------------------------------------------------
    def nennen(self, namen):
        """{ZIP-Name (klein): {Pfade der .mra, die sie nennen}}"""
        raus = {n: set() for n in namen}
        for o, e in self._ordner.items():
            for n, w in e[2].items():
                if w is not None:
                    for z in w[2]:
                        if z in raus:
                            raus[z].add(os.path.join(o, n))
        return raus

    def links_auf(self, ziele):
        """[Verknuepfungen, die auf eine dieser Dateien zeigen]"""
        return sorted(os.path.join(o, n) for o, e in self._ordner.items()
                      for n, z in e[3].items() if z in ziele)


def zip_orte(name, ordner):
    """Alle Stellen, an denen diese ZIP liegt."""
    raus = []
    for o in ordner:
        p = os.path.normpath(os.path.join(o, name))
        if _darunter(p, o) and _echte_datei(p) and not any(
                os.path.samefile(p, q) for q in raus):
            raus.append(p)
    return raus


def plan_arcade(mras, nutzung, eigene_zips, rom_ordner, titel=""):
    """mras: die .mra-Dateien, die zusammen wegsollen (eine Fassung oder
    alle). eigene_zips: f(mra) -> ihre ZIP-Namen. rom_ordner: games/mame,
    games/hbmame auf allen Laufwerken."""
    plan = Plan(titel)
    weg = set()
    for m in mras:
        echt = os.path.realpath(m)
        if not _echte_datei(echt) or not echt.lower().endswith(".mra"):
            plan.hindernis = ("rl_weg",)
            return plan
        weg.add(echt)
    namen = []
    for echt in sorted(weg):
        plan.dazu(echt)
        for z in eigene_zips(echt):
            if z.lower() not in [n.lower() for n in namen]:
                namen.append(z)
    # Verknuepfungen darauf (arcade_organizer) zeigten danach ins Leere.
    for link in nutzung.links_auf(weg):
        plan.dazu(link)
    nennen = nutzung.nennen(set(os.path.basename(z).lower() for z in namen))
    for z in namen:
        klein = os.path.basename(z).lower()
        orte = zip_orte(z, rom_ordner)
        if not orte:
            continue
        andere = nennen[klein] - weg
        if andere or klein in ZIP_BLEIBT or nutzung.unlesbar:
            plan.bleibt.append((os.path.basename(z), len(andere)))
            continue
        for p in orte:
            plan.dazu(p)
    return plan


# ----------------------------------------------------------- der Papierkorb
def laufwerk(pfad, medien=None):
    """Der Einhaengepunkt, auf dem pfad liegt - None ausserhalb von
    /media."""
    medien = medien or MEDIEN
    d = os.path.realpath(os.path.dirname(pfad))
    while d != "/" and not _da(d):
        d = os.path.dirname(d)
    return d if d.startswith(medien.rstrip("/") + "/") else None


def _da(lw):
    """Ist das Laufwerk eingehaengt? (Der Ordner allein sagt nichts:
    /media/usb0 gibt es auch ohne Stick.)"""
    return os.path.ismount(lw)


def laden(datei=None):
    """Die Eintraege im Papierkorb, neueste zuerst."""
    try:
        with open(datei or KORB_DATEI, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return []
    raus = []
    for e in d if isinstance(d, list) else ():
        try:
            teile = [dict(t, von=str(t["von"]), nach=str(t["nach"]),
                          lw=str(t["lw"]), g=int(t["g"]))
                     for t in e["teile"]]
            kennung = str(e["id"])
        except (TypeError, KeyError, ValueError):
            continue
        if teile and all(_im_korb(t["nach"], t["lw"], kennung)
                         for t in teile):
            raus.append(dict(e, id=kennung, titel=str(e.get("titel") or "?"),
                             teile=teile))
    return raus


def _im_korb(pfad, lw, kennung):
    """Liegt pfad wirklich in UNSEREM Ordner? Nur dann darf es je geloescht
    werden - was auch immer in der Datei steht."""
    return (re.match(r"^[0-9]{8}-[0-9]{6}(-[0-9]+)?$", kennung) is not None
            and os.path.normpath(pfad) == pfad
            and _darunter(pfad, os.path.join(lw, KORB_NAME, kennung)))


def _speichern(eintraege, datei=None):
    datei = datei or KORB_DATEI
    if os.path.exists(datei):
        try:
            with open(datei, encoding="utf-8") as f:
                json.load(f)
        except ValueError:
            # nicht ueberschreiben, was vielleicht noch zu retten ist
            os.replace(datei, datei + ".kaputt")
    with ATOMAR.datei(datei, encoding="utf-8") as f:
        json.dump(eintraege, f, ensure_ascii=False, indent=1)


def _ordner_weg(pfad, bis):
    """Leere Ordner nach oben entfernen, bis (ohne) bis. rmdir() nimmt nur
    leere."""
    d = os.path.dirname(pfad)
    while _darunter(d, bis):
        try:
            os.rmdir(d)
        except OSError:
            return
        d = os.path.dirname(d)


def verschieben(plan, system="", extra=None, wurzeln=(), datei=None,
                jetzt=None):
    """Den Plan in den Papierkorb. -> (Eintrag, None) oder (None, Grund).
    extra: was beim Zurueckholen gebraucht wird (Favoriten)."""
    if plan.hindernis or not plan.teile:
        return None, "leer"
    eintraege = laden(datei)
    kennung = basis = time.strftime("%Y%m%d-%H%M%S",
                                    time.localtime(jetzt or time.time()))
    n = 1
    teile = []
    for p, g in plan.teile:
        lw = laufwerk(p)
        if lw is None:
            return None, "laufwerk"
        teile.append({"von": p, "lw": lw, "g": g})
    while (any(e["id"] == kennung for e in eintraege)
           or any(os.path.lexists(os.path.join(t["lw"], KORB_NAME, kennung))
                  for t in teile)):
        n += 1
        kennung = "%s-%d" % (basis, n)
    for i, t in enumerate(teile):
        t["nach"] = os.path.join(t["lw"], KORB_NAME, kennung, "%d" % i,
                                 os.path.basename(t["von"]))
    eintrag = {"id": kennung, "titel": plan.titel, "system": system,
               "teile": teile, "extra": extra or {}}
    try:
        # ZUERST aufschreiben: faellt der Strom mittendrin aus, weiss der
        # Papierkorb trotzdem, was wohin gehoert.
        _speichern([eintrag] + eintraege, datei)
    except OSError as e:
        LOG("ROM loeschen: Papierkorb nicht zu schreiben: %s" % e)
        return None, "karte"
    fertig = []
    try:
        for t in teile:
            os.makedirs(os.path.dirname(t["nach"]), exist_ok=True)
            os.replace(t["von"], t["nach"])
            fertig.append(t)
    except OSError as e:
        LOG("ROM loeschen: %s bleibt: %s - alles zurueck" % (t["von"], e))
        for f in reversed(fertig):
            os.replace(f["nach"], f["von"])
        for f in teile:
            _ordner_weg(f["nach"], f["lw"])
        _speichern(eintraege, datei)
        return None, "schreibschutz"
    for t in teile:
        # Der eigene Ordner des Spiels, wenn er jetzt leer ist.
        w = next((w for w in wurzeln if _darunter(t["von"], w)), None)
        if w:
            _ordner_weg(t["von"], w)
    return eintrag, None


def extra_setzen(kennung, extra, datei=None):
    """Etwas zu einem Eintrag dazuschreiben (die entfernten Favoriten)."""
    eintraege = laden(datei)
    for e in eintraege:
        if e["id"] == kennung:
            e["extra"] = extra
            try:
                _speichern(eintraege, datei)
            except OSError:
                pass


def _jetzt_da(t):
    """(nach, von, lw), wie sie JETZT erreichbar sind - ein USB-Laufwerk
    bekommt nicht immer dieselbe Nummer."""
    if os.path.lexists(t["nach"]):
        return t["nach"], t["von"], t["lw"]
    m = re.match(re.escape(MEDIEN) + r"/usb\d+$", t["lw"])
    if m:
        try:
            andere = sorted(os.listdir(MEDIEN))
        except OSError:
            andere = []
        for n in andere:
            lw = os.path.join(MEDIEN, n)
            nach = lw + t["nach"][len(t["lw"]):]
            if re.match(r"usb\d+$", n) and os.path.lexists(nach):
                von = lw + t["von"][len(t["lw"]):] \
                    if _darunter(t["von"], t["lw"]) else t["von"]
                return nach, von, lw
    return None, t["von"], t["lw"]


def _reste_weg(eintrag):
    """Leere Ordner eines Eintrags, der sich erledigt hat (nach einem
    Stromausfall gibt es mehr davon als Dateien)."""
    for t in eintrag["teile"]:
        _ordner_weg(t["nach"], t["lw"])


def zurueck(kennung, datei=None):
    """Einen Eintrag zurueckholen. -> (Eintrag, "ok" | "besetzt" |
    "laufwerk" | "fehler"). Nur bei "ok" ist er aus dem Papierkorb."""
    eintraege = laden(datei)
    e = next((x for x in eintraege if x["id"] == kennung), None)
    if e is None:
        return None, "fehler"
    wege = []
    for t in e["teile"]:
        nach, von, lw = _jetzt_da(t)
        if nach is None:
            if os.path.lexists(von):
                continue                 # liegt schon an seinem Platz
            if not _da(lw):
                return e, "laufwerk"
            continue                     # von Hand geloescht
        if os.path.lexists(von):
            return e, "besetzt"
        wege.append((nach, von, lw))
    if not wege:
        _reste_weg(e)
        _speichern([x for x in eintraege if x is not e], datei)
        return e, "ok"
    fertig = []
    try:
        for nach, von, _lw in wege:
            os.makedirs(os.path.dirname(von), exist_ok=True)
            os.replace(nach, von)
            fertig.append((nach, von))
    except OSError as f:
        LOG("ROM-Papierkorb: %s nicht zurueck: %s" % (von, f))
        for nach, von in reversed(fertig):
            os.replace(von, nach)
        return e, "fehler"
    for nach, _von, lw in wege:
        _ordner_weg(nach, lw)
    _reste_weg(e)
    _speichern([x for x in eintraege if x is not e], datei)
    return e, "ok"


def leeren(kennung=None, datei=None):
    """Endgueltig loeschen - einen Eintrag oder alle. -> (Zahl der Spiele,
    Bytes). Was auf einem fehlenden Laufwerk liegt, bleibt stehen."""
    eintraege = laden(datei)
    bleibt, zahl, frei = [], 0, 0
    for e in eintraege:
        if kennung is not None and e["id"] != kennung:
            bleibt.append(e)
            continue
        rest = []
        for t in e["teile"]:
            nach, _von, lw = _jetzt_da(t)
            if nach is None:
                if not _da(lw):
                    rest.append(t)
                continue
            try:
                os.remove(nach)
                frei += t["g"]
            except OSError as f:
                LOG("ROM-Papierkorb: %s bleibt: %s" % (nach, f))
                rest.append(t)
                continue
            _ordner_weg(nach, lw)
        if rest:
            bleibt.append(dict(e, teile=rest))
        else:
            zahl += 1
            _reste_weg(e)
    _speichern(bleibt, datei)
    return zahl, frei


def stand(datei=None):
    """(Zahl der Spiele, Bytes) im Papierkorb."""
    e = laden(datei)
    return len(e), sum(t["g"] for x in e for t in x["teile"])
