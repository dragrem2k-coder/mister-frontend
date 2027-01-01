# -*- coding: utf-8 -*-
"""ROM-Ordner finden, die anders heissen oder woanders liegen (Build 437).

NUTZER: "falls jemand seine roms woanders liegen hat muesste das frontend
diese selbststaendig finden und richtig zuordnen koennen" - "wenn zum
beispiel die standard ordner anders hiessen oder woanders lagen". Und
als Grund, warum Neue abspringen: "wenn jemand seine roms in
irgendwelchen ordnern nicht in der richtigen kategorie angezeigt bekam".

Dragend sucht ROMs in festen Ordnern je System (fe/systems.py, z. B.
games/SNES) auf jeder Spiele-Wurzel (fe/paths.py). Ein Ordner "Super
Nintendo", "SFC" oder "ROMs/snes" blieb unsichtbar.

WAS HIER PASSIERT:
  suchen()     Geht die Wurzeln durch (Karte, USB, Netz - dazu die Karte
               selbst fuer /media/fat/ROMs), hoechstens drei Ebenen tief,
               und erkennt einen Ordner
                 - am NAMEN (Liste ALIASE, Gross-/Kleinschreibung und
                   Zeichen egal: "Super Nintendo" = "super-nintendo" =
                   "SUPERNINTENDO"), oder
                 - an den DATEIEN (mindestens MIN_DATEIEN mit einer
                   Endung, die nur EIN System hat, und die Mehrheit).
               Was schon gescannt wird, faellt weg. Nichts wird
               verschoben, umbenannt oder angelegt.
  speichern()  Was der Nutzer bestaetigt hat, landet in
               /media/fat/frontend/rom_orte.json - Pfad und Systemordner.
  anwenden()   Haengt diese Pfade (absolut) an die Ordnerlisten der
               Systeme in fe/systems.py. os.path.join(wurzel, "/abs")
               ergibt "/abs" - damit sehen sie ALLE Stellen, die
               Systemordner durchgehen (Scan, Signatur, ROM-Waechter,
               Boxart-Download), ohne dass eine davon etwas davon weiss.
               Doppelt wird nichts eingelesen: der Scan merkt sich jeden
               Ordner (realpath) nur einmal.

Gestartet wird ein solches Spiel wie jedes andere: die MGL zeigt mit
"../../../../.." auf den absoluten Pfad (fe/launch.py).
"""
import json
import os
import re

ORTE_DATEI = "/media/fat/frontend/rom_orte.json"
TIEFE = 3
MIN_DATEIEN = 3
EINTRAEGE_HOECHSTENS = 3000     # je Ordner gelesen, dann reicht es
ORDNER_HOECHSTENS = 600         # insgesamt durchsucht

# Zusaetzliche Suchwurzeln (nur zum SUCHEN, keine Spiele-Wurzeln)
EXTRA_WURZELN = ("/media/fat",)

# Hier wird nie hineingesehen
AUSGESCHLOSSEN = frozenset(n.lower() for n in (
    "$RECYCLE.BIN", "System Volume Information", "lost+found", "linux",
    "config", "saves", "savestates", "Scripts", "docs", "frontend",
    "MiSTer_Frontend", "_Arcade", "_Computer", "_Console", "_Other",
    "_Utility", "_RA_Cores", "_Netplay", "_Custom Cores", "Cheats",
    "_Pinedra Collection", "pinedra", "minicast",
    "Filters", "Filters_Audio", "Gamma", "Presets", "Shadow_Masks",
    "wallpapers", "music", "font", "logs", "cifs", "netplay",
    "dragend_papierkorb", "Dragend_Spielstaende", "MiSTer_offline",
    "MiSTer_online", "Mister_NBlood", "MiSTer_Quake", "RT4K",
))

# Standardordner (wie in fe/systems.py) -> weitere Namen. Verglichen wird
# nach norm(): klein, nur Buchstaben und Ziffern.
ALIASE = {
    # Bewusst NICHT "nintendo", "sega", "atari": das sind Hersteller -
    # ein Ordner "Nintendo" enthaelt meist mehrere Systeme.
    "NES": ("nes", "famicom", "nintendoentertainmentsystem",
            "fc", "nintendones"),
    "SNES": ("snes", "supernintendo", "superfamicom", "sfc", "supernes",
             "supernintendoentertainmentsystem", "nintendosnes"),
    "MegaDrive": ("megadrive", "genesis", "segagenesis", "segamegadrive",
                  "md", "gen", "segamd"),
    "N64": ("n64", "nintendo64"),
    "PSX": ("psx", "ps1", "playstation", "playstation1", "sonyplaystation",
            "psone"),
    "GAMEBOY": ("gameboy", "gb", "nintendogameboy", "gameboycolor", "gbc"),
    "GBA": ("gba", "gameboyadvance", "nintendogameboyadvance"),
    "NDS": ("nds", "nintendods"),
    "SMS": ("sms", "mastersystem", "segamastersystem"),
    "GameGear": ("gamegear", "gg", "segagamegear"),
    "TGFX16": ("tgfx16", "pcengine", "turbografx", "turbografx16", "pce",
               "tg16", "supergrafx"),
    "TGFX16-CD": ("tgfx16cd", "pcenginecd", "turbografxcd", "pcecd",
                  "tg16cd", "turbocd"),
    "MegaCD": ("megacd", "segacd", "mcd", "segamegacd"),
    "Saturn": ("saturn", "segasaturn"),
    "NEOGEO": ("neogeo", "neogeoaes", "neogeomvs", "aes"),
    "NeoGeo-CD": ("neogeocd",),
    "S32X": ("s32x", "32x", "sega32x"),
    "Atari2600": ("atari2600", "a2600", "vcs", "atarivcs"),
    "ATARI5200": ("atari5200", "a5200"),
    "ATARI7800": ("atari7800", "a7800"),
    "AtariLynx": ("atarilynx", "lynx"),
    "Jaguar": ("jaguar", "atarijaguar"),
    "Coleco": ("coleco", "colecovision"),
    "Intellivision": ("intellivision", "intv"),
    "VECTREX": ("vectrex",),
    "ODYSSEY2": ("odyssey2", "videopac", "magnavoxodyssey2"),
    "WonderSwan": ("wonderswan", "ws"),
    "WonderSwanColor": ("wonderswancolor", "wsc"),
    "VirtualBoy": ("virtualboy", "vb"),
    "3DO": ("3do", "panasonic3do"),
    "CD-i": ("cdi", "philipscdi"),
    "PokemonMini": ("pokemonmini",),
    "SGB": ("sgb", "supergameboy"),
    "FDS": ("fds", "famicomdisksystem"),
    "C64": ("c64", "commodore64"),
    "Amiga": ("amiga", "commodoreamiga"),
    "Amstrad": ("amstrad", "amstradcpc", "cpc"),
}


def norm(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def _standard_ordner(systeme):
    """{Standardordner: [Systemkey, ...]} - nur einfache Namen (ohne
    "/": die Unterordner-Systeme wie SNES/SMW_HACKS haengen an ihrem
    Hauptordner)."""
    raus = {}
    for e in systeme:
        for f in e[2]:
            if "/" in f or os.path.isabs(f):
                continue
            raus.setdefault(f, [])
            if e[1] not in raus[f]:
                raus[f].append(e[1])
    return raus


def alias_tabelle(systeme):
    """{norm(name): Standardordner} - die eigenen Namen der Ordner
    zuerst, dann ALIASE (nur fuer Ordner, die es in systeme gibt)."""
    std = _standard_ordner(systeme)
    raus = {}
    for f in std:
        raus.setdefault(norm(f), f)
    for f, namen in ALIASE.items():
        if f not in std:
            continue
        for n in namen:
            raus.setdefault(norm(n), f)
    return raus


# Endungen, die zwar nur EIN System hat, die aber auch sonst ueberall
# vorkommen (Disketten- und Festplattenabbilder, Bandaufnahmen, BASIC) -
# an ihnen allein wird kein Ordner erkannt.
ENDUNGEN_UNSICHER = frozenset((".img", ".ima", ".vfd", ".vhd", ".dsk",
                               ".tap", ".bas", ".min", ".int", ".car",
                               ".prg"))


def endungen_eindeutig(systeme):
    """{".sfc": "SNES", ...} - Endungen, die nur EIN Standardordner hat
    (ohne ENDUNGEN_UNSICHER)."""
    je = {}
    for e in systeme:
        ordner = [f for f in e[2] if "/" not in f and not os.path.isabs(f)]
        if not ordner:
            continue
        for end in e[4]:
            je.setdefault(end.lower(), set()).add(ordner[0])
    return {end: next(iter(o)) for end, o in je.items()
            if len(o) == 1 and end not in ENDUNGEN_UNSICHER}


def _ordner_lesen(pfad):
    """(Unterordner, {Endung: Anzahl}) - hoechstens EINTRAEGE_HOECHSTENS."""
    unter, endungen = [], {}
    try:
        with os.scandir(pfad) as it:
            for i, e in enumerate(it):
                if i >= EINTRAEGE_HOECHSTENS:
                    break
                name = e.name
                if name.startswith("."):
                    continue
                try:
                    if e.is_dir(follow_symlinks=False):
                        unter.append(name)
                    elif e.is_file(follow_symlinks=False):
                        end = os.path.splitext(name)[1].lower()
                        if end:
                            endungen[end] = endungen.get(end, 0) + 1
                except OSError:
                    continue
    except OSError:
        pass
    return unter, endungen


def _nach_dateien(endungen, eindeutig):
    """Der Standardordner, auf den die Dateien zeigen - oder None."""
    zaehl = {}
    gesamt = 0
    for end, n in endungen.items():
        f = eindeutig.get(end)
        if f is None:
            continue
        zaehl[f] = zaehl.get(f, 0) + n
        gesamt += n
    if not zaehl:
        return None
    f, n = max(zaehl.items(), key=lambda kv: kv[1])
    if n >= MIN_DATEIEN and n * 2 > gesamt:
        return f
    return None


def suchen(wurzeln, systeme, bekannt=(), extra=EXTRA_WURZELN):
    """[(pfad, Standardordner, grund), ...] - grund "name" oder "dateien".

    wurzeln: die Spiele-Wurzeln (fe.paths.GAMES_BASES); ihre Ordner mit
    Standardnamen werden ohnehin gescannt und fallen weg - samt allem
    darunter. bekannt: Pfade, die schon gespeichert sind."""
    tabelle = alias_tabelle(systeme)
    eindeutig = endungen_eindeutig(systeme)
    std = list(_standard_ordner(systeme))
    # Was der Scan wirklich liest: wurzel/STANDARDNAME - genau so
    # geschrieben. Auf FAT/exFAT findet er damit auch "snes", auf einem
    # Dateisystem mit Gross-/Kleinschreibung nicht.
    schon = [os.path.join(w, f) for w in wurzeln for f in std]
    bekannt_n = {os.path.normpath(p) for p in bekannt}
    raus = []
    gesehen = set()
    besucht = [0]

    def gescannt(pfad):
        for s in schon:
            if pfad == s or pfad.startswith(s + "/"):
                return True
            klein, s_klein = pfad.lower(), s.lower()
            if klein == s_klein or klein.startswith(s_klein + "/"):
                try:
                    if os.path.samefile(pfad[:len(s)], s):
                        return True
                except OSError:
                    pass
        return False

    def durch(pfad, tiefe, ist_spielwurzel):
        if besucht[0] >= ORDNER_HOECHSTENS:
            return
        besucht[0] += 1
        unter, _end = _ordner_lesen(pfad)
        for name in sorted(unter):
            kind = os.path.join(pfad, name)
            klein = name.lower()
            if (klein in AUSGESCHLOSSEN or klein == "games"
                    or klein.startswith("_") or klein.startswith("mister")):
                continue
            real = os.path.realpath(kind)
            if real in gesehen:
                continue
            gesehen.add(real)
            if gescannt(kind):
                continue
            if os.path.normpath(kind) in bekannt_n:
                continue
            f = tabelle.get(norm(name))
            k_unter, k_end = _ordner_lesen(kind)
            if f is not None:
                # Ein Sammelordner ("Nintendo" mit "SNES" und "Game Boy"
                # darin) ist kein Systemordner - dann tiefer sehen.
                andere = {tabelle.get(norm(u)) for u in k_unter} - {None, f}
                if not andere:
                    raus.append((kind, f, "name"))
                    continue
                if tiefe < TIEFE:
                    durch(kind, tiefe + 1, False)
                continue
            f = _nach_dateien(k_end, eindeutig)
            if f is not None:
                raus.append((kind, f, "dateien"))
                continue
            if tiefe < TIEFE and k_unter:
                durch(kind, tiefe + 1, False)

    alle = []
    for w in list(wurzeln) + list(extra):
        if w not in alle and os.path.isdir(w):
            alle.append(w)
    for w in alle:
        durch(w, 1, w in wurzeln)
    return raus


# -- gespeicherte Orte -----------------------------------------------------

def laden(datei=None):
    """[(pfad, Standardordner), ...] aus der Datei - kaputt/fehlt: []."""
    try:
        with open(datei or ORTE_DATEI, encoding="utf-8") as f:
            daten = json.load(f)
        return [(str(e["pfad"]), str(e["ordner"])) for e in daten
                if isinstance(e, dict) and e.get("pfad") and e.get("ordner")]
    except (OSError, ValueError, TypeError, KeyError):
        return []


def speichern(orte, datei=None):
    """Ueber .tmp und os.replace. True bei Erfolg."""
    datei = datei or ORTE_DATEI
    try:
        d = os.path.dirname(datei)
        if d:
            os.makedirs(d, exist_ok=True)
        tmp = datei + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump([{"pfad": p, "ordner": o} for p, o in orte], f,
                      ensure_ascii=False, indent=1)
        os.replace(tmp, datei)
        return True
    except OSError:
        return False


def wirklicher_pfad(pfad, media="/media"):
    """Den Pfad, wie er JETZT erreichbar ist. Ein USB-Laufwerk haengt
    nach einem Neustart nicht immer unter derselben Nummer - dann wird
    derselbe Ordner unter den anderen <media>/usbN gesucht."""
    if os.path.isdir(pfad):
        return pfad
    m = re.match(re.escape(media.rstrip("/")) + r"/usb\d+/", pfad)
    if not m:
        return pfad
    rest = pfad[m.end():]
    try:
        for n in sorted(os.listdir(media)):
            if re.match(r"^usb\d+$", n):
                kand = os.path.join(media, n, rest)
                if os.path.isdir(kand):
                    return kand
    except OSError:
        pass
    return pfad


def anwenden(systeme, orte):
    """Die Pfade an die Ordnerlisten haengen - an JEDES System, das den
    Standardordner hat (GAMEBOY: Game Boy und Game Boy Color). Liefert
    die Zahl der angehaengten Eintraege. Mehrfach aufrufbar."""
    n = 0
    for pfad, ordner in orte:
        echt = wirklicher_pfad(pfad)
        for e in systeme:
            if ordner in e[2] and echt not in e[2]:
                e[2].append(echt)
                n += 1
    return n


def vergessen(systeme, datei=None):
    """Alle angehaengten (absoluten) Pfade wieder heraus und die Datei
    weg. Liefert die Zahl der entfernten Eintraege."""
    n = 0
    for e in systeme:
        weg = [f for f in e[2] if os.path.isabs(f)]
        for f in weg:
            e[2].remove(f)
            n += 1
    try:
        os.remove(datei or ORTE_DATEI)
    except OSError:
        pass
    return n
