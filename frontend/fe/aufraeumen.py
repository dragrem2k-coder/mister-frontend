# -*- coding: utf-8 -*-
"""Aufraeumen: Cover und Miniaturen ohne Spiel (Build 442).

NUTZERWUNSCH: "wenn man spiele loescht brauchen alte covers ja nicht im
cache oder auf der sd karte bleiben sonst muellt die sich irgendwann zu".

DIE EINE REGEL: im Zweifel bleibt es liegen. Ein Bild zu viel kostet ein
paar hundert KB, ein Bild zu wenig kostet Vertrauen.

COVER (art/ und art_hd/)
  * Angesehen werden nur Ordner bekannter Systeme, darin nur Bilddateien.
    Die fremde Datenbank unter /media/fat/docs ist nie dabei.
  * "Gibt es das Spiel noch?" wird an den ROM-Ordnern SELBST gefragt, in
    diesem Moment gelesen - nicht an der Spieleliste allein: die laesst
    Gefiltertes weg. Zusammengeworfen werden alle Datei- und Ordnernamen,
    die Namen in Archiven und alle Namen der Liste; verglichen wird
    genauso unscharf wie bei der Cover-Suche (fe/art.py: _art_index).
  * EIN FEHLENDES LAUFWERK SIEHT AUS WIE GELOESCHTE SPIELE. Deshalb
    merkt sich merken() jeden Systemordner, der je auf USB oder NAS lag.
    Fehlt einer davon - oder laesst sich ein Ordner nicht lesen -, wird
    das System uebersprungen (Fund.gesperrt).
  * Geloescht wird nicht, sondern in den PAPIERKORB verschoben. Von dort
    geht es zurueck, bis er von Hand geleert wird.

MINIATUREN (thumb_cache/hd bzw. sd)
  Ihr Name ist eine Pruefsumme, das Spiel steht nicht dabei. Weg kann,
  was zu einem Cover im Papierkorb gehoert, und was zu KEINEM jetzigen
  Cover passt und seit ALT_TAGE nicht mehr gebraucht wurde (die
  Aenderungszeit ist die Marke "zuletzt benutzt"). Eine zu viel wird beim
  naechsten Blick einfach neu gerechnet.

Nichts hier zeichnet oder liest Tasten: fortschritt(...) liefert True,
wenn abgebrochen werden soll. Python 3.9, nur Standardbibliothek.
"""
import json
import os
import time

from fe.log import LOG
import fe.atomar as ATOMAR

FRONTEND = "/media/fat/frontend"
PAPIERKORB = FRONTEND + "/papierkorb"
STAND_DATEI = FRONTEND + "/aufraeumen.json"
ARCADE = "ARCADE"
ARCADE_ORDNER = "/media/fat/_Arcade"

BILD_ENDUNGEN = (".art", ".jpg", ".jpeg", ".png")
ALT_TAGE = 30
# Ab diesem Anteil gilt ein Fund als auffaellig: er ist dann nicht
# vorausgewaehlt. Das kann ein ganzes Cover-Paket sein - oder ein
# Laufwerk, das Dragend noch nie gesehen hat.
AUFFAELLIG = 0.5
MAX_TIEFE = 24


class Abgebrochen(Exception):
    """fortschritt() hat True geliefert."""


class Fund(object):
    """Was ein System an Covern ohne Spiel hat."""

    def __init__(self, syskey):
        self.syskey = syskey
        self.dateien = []        # [(pfad, groesse)]
        self.gesamt = 0          # Bilddateien des Systems ueberhaupt
        self.gesperrt = None     # Grund (Ordnername), sonst None

    @property
    def groesse(self):
        return sum(g for _p, g in self.dateien)

    @property
    def auffaellig(self):
        return (self.gesamt > 0
                and len(self.dateien) > self.gesamt * AUFFAELLIG)


# ------------------------------------------------------------- der Stand
def stand_laden(datei=None):
    """{"ordner": [Kennungen], "spiele": {System: Zahl}, "form": ...,
    "weg": n} - kaputt oder nicht da: leer."""
    try:
        with open(datei or STAND_DATEI, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = None
    if not isinstance(d, dict):
        d = {}
    ordner = d.get("ordner")
    spiele = d.get("spiele")
    weg = d.get("weg")
    return {
        "ordner": sorted(set(str(o) for o in ordner))
        if isinstance(ordner, list) else [],
        "spiele": dict((str(k), v) for k, v in spiele.items()
                       if isinstance(v, int))
        if isinstance(spiele, dict) else {},
        "form": d.get("form"),
        "weg": weg if isinstance(weg, int) and weg > 0 else 0,
    }


def stand_speichern(stand, datei=None):
    try:
        with ATOMAR.datei(datei or STAND_DATEI, encoding="utf-8") as f:
            json.dump(stand, f, ensure_ascii=False)
        return True
    except OSError as e:
        LOG("Aufraeumen: Stand nicht gespeichert: %s" % e)
        return False


def _fluechtig(kennungen):
    """Nur, was verschwinden kann, ohne geloescht zu sein. Selbst
    gefundene Ordner (voller Pfad, fe/rom_orte.py) prueft sperren()."""
    return set(k for k in kennungen
               if k.startswith(("usb:", "nas:")) and ":/" not in k)


def merken(kennungen, datei=None):
    """Nach jedem Einlesen: die Systemordner auf USB und NAS merken
    (Kennungen wie "usb:SNES", siehe _games_signature() in fe/scan.py).
    Geschrieben wird nur, wenn einer neu ist."""
    neu = _fluechtig(kennungen)
    if not neu:
        return False
    stand = stand_laden(datei)
    alle = set(stand["ordner"]) | neu
    if alle == set(stand["ordner"]):
        return False
    stand["ordner"] = sorted(alle)
    return stand_speichern(stand, datei)


def fehlende(kennungen, datei=None):
    """Gemerkte USB-/NAS-Ordner, die gerade nicht da sind."""
    return sorted(set(stand_laden(datei)["ordner"]) - set(kennungen))


def ordner_vergessen(weg, datei=None):
    """Der Nutzer sagt: diesen Ordner gibt es nicht mehr."""
    stand = stand_laden(datei)
    stand["ordner"] = [o for o in stand["ordner"] if o not in set(weg)]
    return stand_speichern(stand, datei)


def sperren(systeme, fehlend, eigene_orte=()):
    """{Systemkey: fehlender Ordner} - fehlend aus fehlende(),
    eigene_orte: [(pfad, Standardordner)] aus fe/rom_orte.py."""
    raus = {}
    weg = [(k.split(":", 1)[1], k) for k in fehlend]
    weg += [(ordner, pfad) for pfad, ordner in eigene_orte
            if not os.path.isdir(pfad)]
    for e in systeme:
        for ordner, name in weg:
            if ordner in e[2]:
                raus.setdefault(e[1], name)
    return raus


def spiele_vergleichen(zahlen, form, gesperrt=(), datei=None):
    """Nach dem Einlesen: wie viele Spiele sind seit dem letzten Mal
    verschwunden? zahlen: {System: Zahl}. form: was die Liste formt
    (Filter, Buendeln) - aendert sich das, sagt die Zahl nichts.

    Rueckgabe: alle seit dem letzten Aufraeumen verschwundenen, wenn
    GERADE welche dazugekommen sind, sonst 0."""
    stand = stand_laden(datei)
    alt = stand["spiele"]
    neu_weg = 0
    neu = dict(zahlen)
    for sk, n in alt.items():
        if sk in gesperrt:
            neu[sk] = n                 # Laufwerk fehlt: Zahl behalten
        elif stand["form"] == form:
            neu_weg += max(0, n - zahlen.get(sk, 0))
    if neu == alt and stand["form"] == form:
        return 0
    stand["spiele"], stand["form"] = neu, form
    stand["weg"] += neu_weg
    stand_speichern(stand, datei)
    return stand["weg"] if neu_weg else 0


def erledigt(datei=None):
    """Nach dem Aufraeumen faengt das Zaehlen von vorn an."""
    stand = stand_laden(datei)
    if stand["weg"]:
        stand["weg"] = 0
        stand_speichern(stand, datei)


# ------------------------------------------------------- was es noch gibt
def namen_im_ordner(wurzeln, zip_namen, fortschritt=None):
    """Alle Namen (Dateien ohne Endung, Ordner, Inhalte von Zips) unter
    den Ordnern. OSError geht an den Aufrufer: ein halb gelesener Ordner
    ist keine Auskunft."""
    namen = set()
    gesehen = set()
    offen = [(w, 0) for w in wurzeln]
    n = 0
    while offen:
        ordner, tiefe = offen.pop()
        echt = os.path.realpath(ordner)
        if echt in gesehen:
            continue
        gesehen.add(echt)
        if tiefe > MAX_TIEFE:
            raise OSError("zu tief verschachtelt: " + ordner)
        with os.scandir(ordner) as eintraege:
            for e in eintraege:
                n += 1
                if fortschritt is not None and not n % 200 and fortschritt():
                    raise Abgebrochen()
                if e.is_dir():
                    namen.add(e.name)
                    offen.append((e.path, tiefe + 1))
                    continue
                stamm, endung = os.path.splitext(e.name)
                namen.add(stamm)
                if endung.lower() == ".zip":
                    innen = zip_namen(e.path)
                    if innen is None:
                        raise OSError("Archiv nicht lesbar: " + e.path)
                    for i in innen:
                        for teil in i.split("/"):
                            if teil:
                                namen.add(teil)
                                namen.add(os.path.splitext(teil)[0])
    return namen


def ohne_spiel(bilder, namen, vergleich, ohne_nummer):
    """Die Bilddateien (Namen mit Endung), zu denen es keinen Namen gibt.
    Dieselben Schreibweisen wie in _art_index(): genau, ohne fuehrende
    Nummer, unscharf."""
    rest = []
    for b in bilder:
        stamm = b.rsplit(".", 1)[0]
        if stamm not in namen and ohne_nummer(stamm) not in namen:
            rest.append(b)
    if not rest:
        return []
    knapp = set(vergleich(n) for n in namen)
    knapp.discard("")
    raus = []
    for b in rest:
        stamm = b.rsplit(".", 1)[0]
        v = vergleich(stamm)
        # Ohne Vergleichsnamen (nur Sonderzeichen) laesst sich nichts
        # sagen - liegen lassen.
        if (v and v not in knapp and stamm not in knapp
                and ohne_nummer(stamm) not in knapp):
            raus.append(b)
    return raus


def cover_suchen(basen, systeme, wurzeln, listen_namen, vergleich,
                 ohne_nummer, zip_namen, gesperrt=None, fortschritt=None):
    """[Fund, ...] - je System, das Bilder ohne Spiel hat oder gesperrt
    ist.

    basen         die Cover-Ordner (ART_HD, ART_BASE)
    systeme       bekannte Systemkeys, in Anzeigereihenfolge
    wurzeln       {Systemkey: [ROM-Ordner, die es gibt]}
    listen_namen  {Systemkey: Namen, die immer gelten}
    fortschritt   f(nr, anzahl, Systemkey) -> True bricht ab"""
    gesperrt = gesperrt or {}
    raus = []
    for nr, sk in enumerate(systeme):
        def weiter(nr=nr, sk=sk):
            return (fortschritt is not None
                    and bool(fortschritt(nr, len(systeme), sk)))
        if weiter():
            raise Abgebrochen()
        bilder = {}                      # Name -> [Ordner]
        fund = Fund(sk)
        for basis in basen:
            ordner = os.path.join(basis, sk)
            try:
                alle = os.listdir(ordner)
            except OSError:
                continue
            for n in alle:
                if (os.path.splitext(n)[1].lower() in BILD_ENDUNGEN
                        and not n.startswith(".")):
                    bilder.setdefault(n, []).append(ordner)
                    fund.gesamt += 1
        if not bilder:
            continue
        if sk in gesperrt:
            fund.gesperrt = gesperrt[sk]
            raus.append(fund)
            continue
        namen = set(listen_namen.get(sk) or ())
        # Erst mit der Liste - der Blick in die ROM-Ordner kostet Zeit
        # und ist nur noetig, wenn danach noch etwas uebrig ist.
        rest = ohne_spiel(sorted(bilder), namen, vergleich, ohne_nummer)
        if rest:
            try:
                namen = namen_im_ordner(wurzeln.get(sk) or (), zip_namen,
                                        weiter)
            except OSError as e:
                LOG("Aufraeumen: %s uebersprungen: %s" % (sk, e))
                fund.gesperrt = str(e)
                raus.append(fund)
                continue
            rest = ohne_spiel(rest, namen, vergleich, ohne_nummer)
        for n in rest:
            for ordner in bilder[n]:
                p = os.path.join(ordner, n)
                try:
                    st = os.lstat(p)
                except OSError:
                    continue
                if os.path.isfile(p) and not os.path.islink(p):
                    fund.dateien.append((p, st.st_size))
        if fund.dateien:
            raus.append(fund)
    return raus


# -------------------------------------------------------------- Miniaturen
def miniaturen_suchen(ordner, behalten, sicher_weg=None, geschuetzt=(),
                      jetzt=None, alt_tage=ALT_TAGE, fortschritt=None):
    """[(pfad, groesse, system), ...] - die Miniaturen in ordner, die weg
    koennen. system ist None fuer die alten, die zu nichts mehr passen.

    behalten    Schluessel, die ein jetziges Cover braucht
    sicher_weg  {Schluessel: System} der Cover ohne Spiel - das Alter
                zaehlt dort nicht
    geschuetzt  volle Pfade, die nie verdraengt werden (Kategorielogos)"""
    sicher_weg = sicher_weg or {}
    jetzt = time.time() if jetzt is None else jetzt
    grenze = jetzt - alt_tage * 86400.0
    raus = []
    try:
        unter = sorted(os.listdir(ordner))
    except OSError:
        return raus
    for nr, u in enumerate(unter):
        if fortschritt is not None and fortschritt(nr, len(unter), u):
            raise Abgebrochen()
        try:
            with os.scandir(os.path.join(ordner, u)) as eintraege:
                for e in eintraege:
                    if not e.name.endswith(".art") or e.path in geschuetzt:
                        continue
                    k = e.name[:-4]
                    if k in behalten:
                        continue
                    st = e.stat()
                    sk = sicher_weg.get(k)
                    if sk is not None or st.st_mtime < grenze:
                        raus.append((e.path, st.st_size, sk))
        except OSError:
            continue
    return raus


def loeschen(dateien, fortschritt=None):
    """Miniaturen loeschen. -> (Zahl, Bytes). Abbrechen laesst den Rest
    einfach liegen."""
    n = b = 0
    for i, (p, g) in enumerate(dateien):
        if (fortschritt is not None and not i % 50
                and fortschritt(i, len(dateien), "")):
            break
        try:
            os.remove(p)
        except OSError:
            continue
        n += 1
        b += g
    return n, b


# -------------------------------------------------------------- Papierkorb
def in_den_papierkorb(dateien, basen, korb=None, fortschritt=None):
    """Cover verschieben: <basis>/<System>/<Datei> nach
    <korb>/<Name der Basis>/<System>/<Datei>. -> [(alter Pfad, Groesse)]

    Nur umbenennen, nie kopieren: liegt art/ auf einem anderen Laufwerk
    (Verknuepfung), schlaegt das fehl und das Cover bleibt, wo es ist."""
    korb = korb or PAPIERKORB
    fertig = []
    for i, (p, g) in enumerate(dateien):
        if (fortschritt is not None and not i % 20
                and fortschritt(i, len(dateien), "")):
            break
        basis = next((b for b in basen
                      if p.startswith(b.rstrip("/") + "/")), None)
        if basis is None:
            continue
        ziel = os.path.join(korb, os.path.basename(basis.rstrip("/")),
                            os.path.relpath(p, basis))
        try:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            os.replace(p, ziel)
        except OSError as e:
            LOG("Aufraeumen: %s bleibt liegen: %s" % (p, e))
            continue
        fertig.append((p, g))
    return fertig


def _korb_dateien(basen, korb):
    """[(Pfad im Korb, urspruenglicher Pfad)] - nur, was dieses Modul
    dort abgelegt haben kann: Bilder in <Basis>/<System>/."""
    raus = []
    for basis in basen:
        oben = os.path.join(korb, os.path.basename(basis.rstrip("/")))
        try:
            systeme = sorted(os.listdir(oben))
        except OSError:
            continue
        for sk in systeme:
            d = os.path.join(oben, sk)
            if os.path.islink(d):
                continue
            try:
                namen = sorted(os.listdir(d))
            except OSError:
                continue
            for n in namen:
                if os.path.splitext(n)[1].lower() in BILD_ENDUNGEN:
                    raus.append((os.path.join(d, n),
                                 os.path.join(basis, sk, n)))
    return raus


def korb_stand(basen, korb=None):
    """(Zahl der Bilder, Bytes)."""
    n = b = 0
    for p, _z in _korb_dateien(basen, korb or PAPIERKORB):
        try:
            b += os.lstat(p).st_size
            n += 1
        except OSError:
            pass
    return n, b


def _leere_ordner_weg(basen, korb):
    """rmdir() nimmt nur leere Ordner - mehr als leer raeumt das nie."""
    for basis in basen:
        oben = os.path.join(korb, os.path.basename(basis.rstrip("/")))
        try:
            unter = os.listdir(oben)
        except OSError:
            continue
        for d in [os.path.join(oben, u) for u in unter] + [oben]:
            try:
                os.rmdir(d)
            except OSError:
                pass
    try:
        os.rmdir(korb)
    except OSError:
        pass


def korb_leeren(basen, korb=None, fortschritt=None):
    """Endgueltig loeschen. -> (Zahl, Bytes)"""
    korb = korb or PAPIERKORB
    dateien = []
    for p, _z in _korb_dateien(basen, korb):
        try:
            dateien.append((p, os.lstat(p).st_size))
        except OSError:
            pass
    erg = loeschen(dateien, fortschritt)
    _leere_ordner_weg(basen, korb)
    return erg


def korb_zurueck(basen, korb=None, fortschritt=None):
    """Alles zurueck an seinen Platz. Liegt dort inzwischen ein neues
    Cover, gewinnt das neue, und das alte bleibt im Korb. -> Zahl"""
    korb = korb or PAPIERKORB
    n = 0
    alle = _korb_dateien(basen, korb)
    for i, (p, ziel) in enumerate(alle):
        if (fortschritt is not None and not i % 20
                and fortschritt(i, len(alle), "")):
            break
        if os.path.lexists(ziel):
            continue
        try:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            os.replace(p, ziel)
            n += 1
        except OSError as e:
            LOG("Aufraeumen: %s nicht zurueck: %s" % (p, e))
    _leere_ordner_weg(basen, korb)
    return n
