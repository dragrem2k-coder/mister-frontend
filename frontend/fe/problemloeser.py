#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Erste Hilfe: der Problemloeser (Build 377).

NUTZER: "wie sieht es aus mit einer Installationshilfe fuer wirklich
unbegabte Menschen, die das nutzen wollen und eventuell ihre ROMs
woanders liegen haben oder auf Probleme stossen?"

WAS ES TUT: einmal nachsehen und in einfachen Worten sagen, was fehlt
oder falsch liegt - und was man dagegen tut. Es AENDERT NICHTS: keine
Datei wird verschoben, umbenannt oder geschrieben. Wer etwas aendern
muss, tut das am PC oder ueber Update All; die Texte sagen wie.

GEPRUEFT WIRD:
  spiele      Liegen ueberhaupt Spiele dort, wo MiSTer sucht
              (games/<System> auf Karte, USB und Netz)?
  fremde      Liegen Spiele in Ordnern, die MiSTer nicht kennt -
              "roms", "Spiele", "Emulation" ...?
  namen       Heisst ein Systemordner anders, als MiSTer erwartet -
              "Super Nintendo" statt "SNES"?
  arcade      Gibt es Arcade-Spiele (_Arcade/*.mra), aber keinen
              Ordner fuer ihre ROMs (games/mame)?
  cover       Fehlen die Bilder (das Frontend fragt selbst nach, der
              Zaehler wird hineingereicht)?
  platz       Ist ein Laufwerk fast voll?
  netz        Gibt es Internet (fuer Downloads und Update All)?
  unter       SMW_HACKS und ZELDA_MSU: liegen sie in games/SNES und
              heissen sie so (Build 382)?
  rando       Liegen Zelda-Randomizer-ROMs lose in games/SNES statt in
              ZELDA_MSU, obwohl der SNES_Tracker-Core da ist?
  pad         Laeuft ein Pad so, dass das Frontend es im Spiel nicht
              sehen kann (Xbox-Modus, siehe pads_ohne_zugang())?

Jeder Befund ist (stufe, titel, text): OK, HINWEIS oder PROBLEM. Die
Texte stehen in fe/translations.py (pl_*), damit Deutsch und Englisch
gleich gut sind. Gelesen wird nur flach (eine bis zwei Ebenen) und mit
Deckel - auch bei 40000 Spielen dauert das Sekunden, nicht Minuten.
"""
import os
import re

OK, HINWEIS, PROBLEM = 0, 1, 2

# Ordnernamen, unter denen Leute ihre Spiele ablegen, die MiSTer aber
# nicht durchsucht (klein geschrieben verglichen).
FREMDE_NAMEN = ("roms", "rom", "spiele", "emulation", "emulators",
                "retro", "isos", "games_alt", "mister", "mister games")

_FREMD = frozenset("".join(c for c in f if c.isalnum()) for f in FREMDE_NAMEN)

# Andere uebliche Namen fuer Systemordner -> der Ordner, den MiSTer
# erwartet. Klein geschrieben, ohne Leer- und Bindestriche.
ALIAS = {
    "supernintendo": "SNES", "supernes": "SNES", "superfamicom": "SNES",
    "sfc": "SNES", "snes": "SNES",
    "nintendo": "NES", "famicom": "NES", "nes": "NES",
    "megadrive": "MegaDrive", "genesis": "Genesis", "md": "MegaDrive",
    "segagenesis": "Genesis", "segamegadrive": "MegaDrive",
    "gameboy": "GAMEBOY", "gb": "GAMEBOY", "gbc": "GAMEBOY",
    "gameboycolor": "GAMEBOY",
    "gameboyadvance": "GBA", "gba": "GBA",
    "n64": "N64", "nintendo64": "N64",
    "psx": "PSX", "ps1": "PSX", "playstation": "PSX", "playstation1": "PSX",
    "mastersystem": "SMS", "segamastersystem": "SMS", "sms": "SMS",
    "gamegear": "SMS", "gg": "SMS",
    "pcengine": "TGFX16", "turbografx": "TGFX16", "turbografx16": "TGFX16",
    "tgfx16": "TGFX16", "pce": "TGFX16",
    "segacd": "MegaCD", "megacd": "MegaCD",
    "saturn": "Saturn", "segasaturn": "Saturn",
    "neogeo": "NEOGEO",
    "mame": "mame", "arcade": "mame",
}

# Wieviele Dateien je Ordner hoechstens gezaehlt werden, und wie tief.
ZAEHL_DECKEL = 500
TIEFE = 2


def _schluessel(name):
    return "".join(c for c in (name or "").lower() if c.isalnum())


def _endungen(systeme):
    """Ordnername -> Menge der ROM-Endungen (aus fe/systems.py)."""
    raus = {}
    for eintrag in systeme:
        for ordner in eintrag[2]:
            top = ordner.split("/")[0]
            raus.setdefault(top, set()).update(
                e.lower() for e in eintrag[4].keys())
    raus.setdefault("mame", set()).add(".zip")
    return raus


def _zaehlen(pfad, endungen, tiefe=TIEFE, deckel=ZAEHL_DECKEL):
    """Wieviele Dateien mit diesen Endungen liegen hier (flach, mit
    Deckel)? Ordner mit "." vorn werden uebersprungen."""
    n = 0
    stapel = [(pfad, 0)]
    while stapel and n < deckel:
        ordner, t = stapel.pop()
        try:
            eintraege = os.listdir(ordner)
        except OSError:
            continue
        for e in eintraege:
            if e.startswith("."):
                continue
            voll = os.path.join(ordner, e)
            if os.path.splitext(e)[1].lower() in endungen:
                n += 1
                if n >= deckel:
                    break
            elif t < tiefe and os.path.isdir(voll):
                stapel.append((voll, t + 1))
    return n


def _ziel_fuer(name, endungen):
    """Welchen Systemordner meint dieser Name? Erst exakt (ohne
    Gross/Klein), dann ueber ALIAS. None, wenn keiner passt."""
    k = _schluessel(name)
    for ordner in endungen:
        if _schluessel(ordner) == k:
            return ordner
    return ALIAS.get(k)


def wurzeln(media="/media"):
    """Die Laufwerke: /media/fat, jedes andere unter /media, und die
    Freigaben unter /media/fat/cifs."""
    raus = []
    if os.path.isdir(os.path.join(media, "fat")):
        raus.append(os.path.join(media, "fat"))
    try:
        for e in sorted(os.listdir(media)):
            p = os.path.join(media, e)
            if e != "fat" and os.path.isdir(p):
                raus.append(p)
    except OSError:
        pass
    cifs = os.path.join(media, "fat", "cifs")
    if os.path.isdir(cifs):
        raus.append(cifs)
        try:
            for e in sorted(os.listdir(cifs)):
                p = os.path.join(cifs, e)
                if os.path.isdir(p) and e != "games":
                    raus.append(p)
        except OSError:
            pass
    return raus


def spiele_orte(wurzel_liste, endungen):
    """{Systemordner: [(Pfad, Anzahl, Laufwerk), ...]} - was MiSTer findet: unter
    <Wurzel>/games/<System> und (USB) <Wurzel>/<System>."""
    raus = {}
    for w in wurzel_liste:
        for basis in (os.path.join(w, "games"),
                      w if not w.endswith("/fat") else None):
            if not basis or not os.path.isdir(basis):
                continue
            for ordner, end in endungen.items():
                p = os.path.join(basis, ordner)
                if os.path.isdir(p):
                    n = _zaehlen(p, end)
                    if n:
                        raus.setdefault(ordner, []).append((p, n, w))
    return raus


def fremde_orte(wurzel_liste, endungen):
    """[(Ordner, Wurzel, [(System, Anzahl), ...])] - Spiele in Ordnern,
    die MiSTer nicht durchsucht (roms, Spiele, ...)."""
    raus = []
    for w in wurzel_liste:
        try:
            namen = os.listdir(w)
        except OSError:
            continue
        for name in sorted(namen):
            k = _schluessel(name)
            # "Games" statt "games": auf einem Laufwerk mit Gross/Klein
            # (USB mit ext4/NTFS) sucht MiSTer daran vorbei.
            if not (k in _FREMD or (k == "games" and name != "games")):
                continue
            p = os.path.join(w, name)
            if not os.path.isdir(p):
                continue
            funde = []
            try:
                unter = sorted(os.listdir(p))
            except OSError:
                continue
            for u in unter:
                ziel = _ziel_fuer(u, endungen)
                up = os.path.join(p, u)
                if not ziel or not os.path.isdir(up):
                    continue
                n = _zaehlen(up, endungen.get(ziel, ()))
                if n:
                    funde.append((ziel, n))
            if funde:
                raus.append((p, w, funde))
    return raus


def falsche_namen(wurzel_liste, endungen):
    """[(Pfad, richtiger Name, Anzahl)] - Systemordner unter games/, die
    anders heissen als erwartet (anders geschrieben oder ein anderer
    ueblicher Name)."""
    raus = []
    for w in wurzel_liste:
        basis = os.path.join(w, "games")
        try:
            namen = sorted(os.listdir(basis))
        except OSError:
            continue
        for name in namen:
            if name in endungen:
                continue
            p = os.path.join(basis, name)
            ziel = _ziel_fuer(name, endungen)
            if not ziel or not os.path.isdir(p):
                continue
            # Auf einer Karte ohne Gross/Klein findet MiSTer "snes"
            # auch als "SNES" - dann ist es kein Fehler.
            if os.path.isdir(os.path.join(basis, ziel)) and \
                    os.path.samefile(p, os.path.join(basis, ziel)):
                continue
            n = _zaehlen(p, endungen.get(ziel, ()))
            if n:
                raus.append((p, ziel, n))
    return raus


# ======================================================================
# SMW-HACKS UND ZELDA-RANDOMIZER (Build 382)
#
# NUTZER: "haben wir da auch SMW-Hacks und Zelda-Randomizer-ROMs
# bedacht?" - Beide wohnen in einem UNTERORDNER von SNES:
#
#     games/SNES/SMW_HACKS    eigene Kategorie, laeuft mit dem SNES-Core
#     games/SNES/ZELDA_MSU    Kategorie des SNES_Tracker-Cores
#
# Liegt so ein Ordner direkt unter games (games/SMW_HACKS) oder heisst
# er anders ("SMW Hacks", "Zelda Randomizer"), findet ihn niemand - bzw.
# die Spiele landen in der normalen SNES-Liste statt in ihrer eigenen.
# Und Randomizer-ROMs, die lose in games/SNES liegen, sieht der
# Tracker-Core nicht. Auch hier gilt: nur nachsehen, nichts aendern.
# ======================================================================

# Andere Namen, unter denen Leute diese Ordner anlegen (Schluessel wie
# _schluessel(): klein, nur Buchstaben und Ziffern). Bewusst NICHT
# "zelda", "smw" oder "randomizer" allein - ein Ordner "Zelda" mit den
# normalen Zelda-Spielen ist kein Fehler.
UNTER_ALIAS = {
    "SMW_HACKS": ("smwhacks", "smwhack", "smwromhacks",
                  "supermarioworldhacks", "marioworldhacks"),
    "ZELDA_MSU": ("zeldamsu", "alttpmsu", "alttpr", "alttprandomizer",
                  "alttprando", "zeldarandomizer", "zeldarando", "z3r",
                  "lttprandomizer"),
}

# Dateinamen von Randomizer-Seeds: alttpr.com liefert "ALttPR - ...",
# aeltere Fassungen "ALttP - VT_...", dazu z3r und freie Namen.
_RANDO = re.compile(
    r"alttpr|(?<![a-z0-9])z3r(?![a-z])|alttp.*(?:vt[_ -]|rando|seed)"
    r"|zelda.*rando|(?:link to the past|lttp).*rando", re.I)
_ROM_SNES = (".sfc", ".smc")


def ist_randomizer(name):
    """Sieht der Dateiname nach einem Zelda-Randomizer-Seed aus?"""
    stamm, end = os.path.splitext(name or "")
    return end.lower() in _ROM_SNES and bool(_RANDO.search(stamm))


def _unter_ziele(systeme):
    """{"SMW_HACKS": "SNES", ...} - Unterordner, die ein System fuer
    sich beansprucht, und ihr Systemordner."""
    raus = {}
    for eintrag in systeme:
        for ordner in eintrag[2]:
            if "/" in ordner:
                top, sub = ordner.split("/", 1)
                raus[sub.split("/", 1)[0]] = top
    return raus


def _basen(wurzel_liste):
    """Die Ordner, in denen MiSTer Systemordner sucht: <Wurzel>/games,
    auf USB und im Netz auch die Wurzel selbst."""
    for w in wurzel_liste:
        for b in (os.path.join(w, "games"),
                  w if not w.endswith("/fat") else None):
            if b and os.path.isdir(b):
                yield b


def _gleich(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def unterordner_orte(wurzel_liste, systeme):
    """[(Pfad, richtiger Pfad, Anzahl, direkt_unter_games)] - SMW_HACKS
    und ZELDA_MSU am falschen Platz oder falsch benannt.

    direkt_unter_games True: der Ordner liegt neben SNES statt darin -
    dann findet ihn gar niemand. False: er liegt in SNES, heisst aber
    anders - dann stehen die Spiele in der normalen SNES-Liste."""
    ziele = _unter_ziele(systeme)
    raus = []
    for b in _basen(wurzel_liste):
        try:
            oben = sorted(os.listdir(b))
        except OSError:
            continue
        for sub, top in sorted(ziele.items()):
            namen = set(UNTER_ALIAS.get(sub, ())) | {_schluessel(sub)}
            richtig = os.path.join(b, top, sub)
            # 1. direkt unter games (oder auf dem USB-Stick ganz oben)
            for name in oben:
                p = os.path.join(b, name)
                if _schluessel(name) in namen and os.path.isdir(p):
                    n = _zaehlen(p, _ROM_SNES)
                    if n:
                        raus.append((p, richtig, n, True))
            # 2. in SNES, aber anders geschrieben
            sysordner = os.path.join(b, top)
            try:
                drin = sorted(os.listdir(sysordner))
            except OSError:
                continue
            for name in drin:
                p = os.path.join(sysordner, name)
                if name == sub or _schluessel(name) not in namen \
                        or not os.path.isdir(p) or _gleich(p, richtig):
                    continue
                n = _zaehlen(p, _ROM_SNES)
                if n:
                    raus.append((p, richtig, n, False))
    return raus


def randomizer_lose(wurzel_liste, systeme, ziel="ZELDA_MSU"):
    """[(SNES-Ordner, richtiger Pfad, Anzahl, Beispiel)] - Randomizer-
    ROMs in games/SNES (auch in dessen Unterordnern), aber nicht in
    ZELDA_MSU. Die beanspruchten Unterordner (SMW_HACKS, ZELDA_MSU) und
    falsch geschriebene ZELDA_MSU-Ordner (die meldet
    unterordner_orte()) werden nicht durchsucht."""
    top = _unter_ziele(systeme).get(ziel)
    if not top:
        return []
    beansprucht = {_schluessel(s) for s, t in _unter_ziele(systeme).items()
                   if t == top}
    beansprucht |= set(UNTER_ALIAS.get(ziel, ()))
    raus = []
    for b in _basen(wurzel_liste):
        sysordner = os.path.join(b, top)
        if not os.path.isdir(sysordner):
            continue
        n, beispiel = 0, None
        stapel = [(sysordner, 0)]
        while stapel and n < ZAEHL_DECKEL:
            ordner, t = stapel.pop()
            try:
                eintraege = sorted(os.listdir(ordner))
            except OSError:
                continue
            for e in eintraege:
                if e.startswith("."):
                    continue
                voll = os.path.join(ordner, e)
                if ist_randomizer(e):
                    n += 1
                    beispiel = beispiel or e
                elif t < TIEFE and os.path.isdir(voll) and not (
                        t == 0 and _schluessel(e) in beansprucht):
                    stapel.append((voll, t + 1))
        if n:
            raus.append((sysordner, os.path.join(sysordner, ziel), n,
                         beispiel))
    return raus


def tracker_da(systeme, ziel="ZELDA_MSU"):
    """Liegt der Core des Systems, das ZELDA_MSU beansprucht, auf der
    Karte? (core_check_path, sechstes Feld der optionalen Systeme)"""
    for eintrag in systeme:
        if len(eintrag) > 5 and any(
                o.split("/")[1:2] == [ziel] for o in eintrag[2]):
            try:
                from fe.systems import optional_core_file
                return optional_core_file(eintrag[5]) is not None
            except Exception:                            # noqa: BLE001
                return os.path.exists(eintrag[5] or "")
    return False


def arcade_ohne_roms(fat="/media/fat", wurzel_liste=()):
    """(Anzahl .mra, ROM-Ordner gefunden?)"""
    mra = 0
    try:
        for e in os.listdir(os.path.join(fat, "_Arcade")):
            if e.lower().endswith(".mra"):
                mra += 1
    except OSError:
        return 0, True
    for w in wurzel_liste or (fat,):
        for p in (os.path.join(w, "games", "mame"),
                  os.path.join(w, "games", "hbmame"),
                  os.path.join(w, "mame")):
            if os.path.isdir(p):
                return mra, True
    return mra, False


# ======================================================================
# DAS PAD IM XBOX-MODUS (Build 377)
#
# NUTZER, nach dem MiSTer-Update vom 3.12.2026 (neues Linux, gebaut
# "Thu Dec 3 20:31:49 CST 2026"): "die L, R, Start, Select Kombi geht
# bei keinem System mehr, vorher ging sie ueberall". Seine Liste:
#
#     N: Name="8BitDo Ultimate Wireless / Pro 2 Wired Controller"
#     H: Handlers=js0 event3
#     hidraw0..4: Logitech-Empfaenger, Tastatur, Maus, "8BitDo Receiver"
#
# Waehrend ein Core laeuft, sperrt MiSTer die Eingabegeraete fuer alle
# anderen (EVIOCGRAB) - das Frontend liest die Kombination deshalb seit
# Build 326 ueber /dev/hidraw*. Im Xbox-Modus haengt das Pad am
# xpad-Treiber, und der legt KEIN hidraw an; usbmon ist in diesem
# Linux nicht eingebaut (CONFIG_USB_MON is not set). Dann sieht kein
# Programm ausser MiSTer die Tasten. Das Frontend kann das nicht
# reparieren - aber es kann es SAGEN, statt still nicht zu reagieren.
# ======================================================================
PAD_HINWEIS_FILE = "/media/fat/frontend/pad_hinweis.json"


def pads_ohne_zugang(sys_input="/sys/class/input"):
    """[Name, ...] der Gamepads (mit js-Schnittstelle), die an keinem
    HID-Geraet haengen - fuer die gibt es kein /dev/hidraw*."""
    raus = []
    try:
        eintraege = sorted(os.listdir(sys_input))
    except OSError:
        return raus
    for e in eintraege:
        if not e.startswith("input"):
            continue
        basis = os.path.join(sys_input, e)
        try:
            kinder = os.listdir(basis)
        except OSError:
            continue
        if not any(k.startswith("js") for k in kinder):
            continue
        try:
            with open(os.path.join(basis, "name"), encoding="utf-8",
                      errors="replace") as f:
                name = f.read().strip()
        except OSError:
            name = e
        eltern = os.path.realpath(os.path.join(basis, "device"))
        if os.path.isdir(os.path.join(eltern, "hidraw")):
            continue
        if name and name not in raus:
            raus.append(name)
    return raus


def pad_hinweis_offen(namen, pfad=None):
    """Die Namen, zu denen der Hinweis noch nicht gezeigt wurde."""
    import json
    try:
        with open(pfad or PAD_HINWEIS_FILE, encoding="utf-8") as f:
            gezeigt = set(json.load(f))
    except (OSError, ValueError, TypeError):
        gezeigt = set()
    return [n for n in namen if n not in gezeigt]


def pad_hinweis_merken(namen, pfad=None):
    """Merken, dass der Hinweis zu diesen Pads gezeigt wurde (ueber
    .tmp und os.replace)."""
    import json
    pfad = pfad or PAD_HINWEIS_FILE
    try:
        with open(pfad, encoding="utf-8") as f:
            alt = list(json.load(f))
    except (OSError, ValueError, TypeError):
        alt = []
    neu = alt + [n for n in namen if n not in alt]
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(neu[-50:], f, ensure_ascii=False)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def befunde(systeme, t, wurzel_liste=None, fat="/media/fat",
            cover=None, laufwerke=None, netz=None, pads=None,
            tracker=None, ausstiege=None):
    """Alle Befunde als [(stufe, titel, text)], das Schlimmste zuerst.

    t          Uebersetzer (fe.translations.t)
    cover      [(Kategorie, mit Cover, Stichprobe)] oder None
    laufwerke  [(Name, Pfad, Art, gesamt, frei)] oder None
    netz       True/False oder None (nicht geprueft)
    pads       [Name] der Pads ohne Zugang (pads_ohne_zugang()) oder
               None
    tracker    Liegt der SNES_Tracker-Core auf der Karte? None: selbst
               nachsehen (core_check_path des Systems mit ZELDA_MSU)
    ausstiege  [(Pad-Name, "L + R + Select"[, Grund])] der Pads mit einer
               anderen Kombination als L+R+Select+Start (Build 395/396).
               Grund: "osd" (ohne die OSD-Taste), "art" (automatisch
               die Schultertasten), "gewaehlt" (Einstellung) - oder None"""
    endungen = _endungen(systeme)
    if wurzel_liste is None:
        wurzel_liste = wurzeln()
    raus = []
    orte = spiele_orte(wurzel_liste, endungen)
    n_spiele = sum(n for liste in orte.values() for _p, n, _w in liste)
    fremd = fremde_orte(wurzel_liste, endungen)
    falsch = falsche_namen(wurzel_liste, endungen)

    if not n_spiele:
        raus.append((PROBLEM, t("pl_keine_spiele_t"),
                     t("pl_keine_spiele")))
    else:
        systeme_n = len([o for o in orte if o != "mame"])
        laufw = []
        for liste in orte.values():
            for _p, _n, w in liste:
                if w not in laufw:
                    laufw.append(w)
        raus.append((OK, t("pl_spiele_t"),
                     t("pl_spiele", systeme_n, ", ".join(laufw[:4]))))
    for p, w, funde in fremd:
        teile = ", ".join("%s (%d)" % (s, n) for s, n in funde)
        raus.append((PROBLEM, t("pl_fremd_t", p),
                     t("pl_fremd", p, teile, os.path.join(w, "games"),
                       os.path.basename(p))))
    for p, ziel, n in falsch:
        raus.append((PROBLEM, t("pl_name_t", os.path.basename(p)),
                     t("pl_name", p, n, ziel)))
    for p, richtig, n, oben in unterordner_orte(wurzel_liste, systeme):
        raus.append((PROBLEM if oben else HINWEIS,
                     t("pl_unter_t", os.path.basename(p)),
                     t("pl_unter" if oben else "pl_unter_name", p, n,
                       richtig, os.path.basename(richtig))))
    if tracker is None:
        tracker = tracker_da(systeme)
    if tracker:
        for p, richtig, n, bsp in randomizer_lose(wurzel_liste, systeme):
            raus.append((HINWEIS, t("pl_rando_t"),
                         t("pl_rando", p, n, bsp, richtig)))
    mra, roms = arcade_ohne_roms(fat, wurzel_liste)
    if mra and not roms:
        raus.append((PROBLEM, t("pl_arcade_t"), t("pl_arcade", mra)))
    if cover is not None:
        ohne = [k for k, mit, stich in cover if stich and not mit]
        wenig = [k for k, mit, stich in cover
                 if stich and 0 < mit < stich // 2]
        if ohne:
            raus.append((HINWEIS, t("pl_cover_t"),
                         t("pl_cover", ", ".join(ohne[:8])
                           + (" …" if len(ohne) > 8 else ""))))
        elif wenig:
            raus.append((HINWEIS, t("pl_cover_wenig_t"),
                         t("pl_cover_wenig", ", ".join(wenig[:8]))))
        elif cover:
            raus.append((OK, t("pl_cover_ok_t"), t("pl_cover_ok")))
    for name, _pfad, _art, gesamt, frei in laufwerke or ():
        if gesamt > 0 and frei / float(gesamt) < 0.05:
            raus.append((HINWEIS, t("pl_platz_t", name),
                         t("pl_platz", name, int(frei / 1024 ** 2))))
    for name in pads or ():
        raus.append((HINWEIS, t("pl_pad_t"), t("pl_pad", name)))
    for eintrag in ausstiege or ():
        name, kombi = eintrag[0], eintrag[1]
        grund = eintrag[2] if len(eintrag) > 2 else "osd"
        text = {"osd": "pl_ausstieg", "art": "pl_ausstieg_art",
                "gewaehlt": "pl_ausstieg_gewaehlt"}.get(grund,
                                                        "pl_ausstieg")
        raus.append((HINWEIS, t("pl_ausstieg_t", kombi),
                     t(text, name, kombi)))
    if netz is False:
        raus.append((HINWEIS, t("pl_netz_t"), t("pl_netz")))
    elif netz is True:
        raus.append((OK, t("pl_netz_ok_t"), t("pl_netz_ok")))
    raus.sort(key=lambda b: -b[0])
    return raus
