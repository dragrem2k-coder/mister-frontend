#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: ROM-Patches anwenden (Uebersetzungen, Verbesserungen).

IPS, IPS32, UPS und BPS. Das Original bleibt immer, wie es ist: Heraus kommt
eine neue Datei daneben. UPS und BPS bringen Pruefsummen mit, da ist sicher,
ob es das richtige ROM war. IPS hat keine, da sieht man es erst beim Spielen.

Geschrieben nach den oeffentlichen Beschreibungen der Formate, ohne fremden
Code.
"""
import os
import re
import zipfile
import zlib

PATCHES = (".ips", ".ips32", ".ups", ".bps")
NIE_ROM = (".txt", ".nfo", ".diz", ".md", ".pdf", ".jpg", ".png", ".url",
           ".htm", ".html") + PATCHES
MAX = 256 * 1024 * 1024
KOPF = 512                          # so lang ist der Kopf alter Kopierer


class PatchFehler(Exception):
    def __init__(self, grund):
        Exception.__init__(self, grund)
        self.grund = grund


# --------------------------------------------------------------- Dateien
def datei_lesen(pfad, patch=False):
    """-> (Bytes, Dateiname). Auch aus einer ZIP, wenn klar ist, welche
    Datei gemeint ist."""
    try:
        if not pfad.lower().endswith(".zip"):
            if os.path.getsize(pfad) > MAX:
                raise PatchFehler("zu_gross")
            with open(pfad, "rb") as f:
                return f.read(), os.path.basename(pfad)
        with zipfile.ZipFile(pfad) as z:
            wahl = [i for i in z.infolist() if not i.is_dir()
                    and "__MACOSX" not in i.filename
                    and (i.filename.lower().endswith(PATCHES) if patch
                         else not i.filename.lower().endswith(NIE_ROM))]
            if len(wahl) != 1:
                raise PatchFehler("zip_mehrere" if wahl else "zip_leer")
            if wahl[0].file_size > MAX:
                raise PatchFehler("zu_gross")
            return z.read(wahl[0]), os.path.basename(wahl[0].filename)
    except (OSError, zipfile.BadZipFile, RuntimeError, zlib.error,
            NotImplementedError):
        raise PatchFehler("lesen")


def art(patch):
    """"ips" | "ips32" | "ups" | "bps", sonst PatchFehler."""
    for kopf, was in ((b"PATCH", "ips"), (b"IPS32", "ips32"),
                      (b"UPS1", "ups"), (b"BPS1", "bps")):
        if patch.startswith(kopf):
            return was
    if patch.startswith((b"\xd6\xc3\xc4", b"PPF")):
        raise PatchFehler("fremd")
    raise PatchFehler("kein_patch")


def hat_kopf(rom):
    """Haengt vorn ein Kopierer-Kopf dran? (SNES: 512 Byte zu viel)"""
    return len(rom) > KOPF and len(rom) % 1024 == KOPF


# --------------------------------------------------------------- Formate
def _ips(rom, p, breit):
    n = 4 if breit else 3
    schluss = b"EEOF" if breit else b"EOF"
    raus, i = bytearray(rom), 5
    while True:
        # "EOF" ist auch eine gueltige Adresse: Schluss nur, wenn danach
        # nichts mehr kommt oder genau die Laenge zum Abschneiden
        if p[i:i + n] == schluss and len(p) - i - n in (0, n):
            break
        if i + n + 2 > len(p):
            raise PatchFehler("patch_kaputt")
        ort = int.from_bytes(p[i:i + n], "big")
        lang = int.from_bytes(p[i + n:i + n + 2], "big")
        i += n + 2
        if lang:
            stueck = p[i:i + lang]
            i += lang
            if len(stueck) != lang:
                raise PatchFehler("patch_kaputt")
        else:
            if i + 3 > len(p):
                raise PatchFehler("patch_kaputt")
            lang = int.from_bytes(p[i:i + 2], "big")
            stueck = p[i + 2:i + 3] * lang
            i += 3
        if ort + lang > MAX:
            raise PatchFehler("patch_kaputt")
        if ort > len(raus):
            raus.extend(bytes(ort - len(raus)))
        raus[ort:ort + lang] = stueck
    if len(p) - i - n == n:
        del raus[int.from_bytes(p[i + n:], "big"):]
    return bytes(raus)


class _Zahlen(object):
    """Die Zahlen variabler Laenge von UPS und BPS."""

    def __init__(self, p, i, ende):
        self.p, self.i, self.ende = p, i, ende

    def zahl(self):
        wert, stelle = 0, 1
        while True:
            if self.i >= self.ende or stelle > 1 << 56:
                raise PatchFehler("patch_kaputt")
            x = self.p[self.i]
            self.i += 1
            wert += (x & 0x7f) * stelle
            if x & 0x80:
                return wert
            stelle <<= 7
            wert += stelle


def _summen(p):
    """-> (Pruefsumme des Originals, des Ergebnisses)"""
    if len(p) < 18 or zlib.crc32(p[:-4]) != int.from_bytes(p[-4:],
                                                           "little"):
        raise PatchFehler("patch_kaputt")
    return (int.from_bytes(p[-12:-8], "little"),
            int.from_bytes(p[-8:-4], "little"))


def _ups(rom, p):
    z = _Zahlen(p, 4, len(p) - 12)
    alt, neu = z.zahl(), z.zahl()
    if alt != len(rom) or neu > MAX:
        raise PatchFehler("falsches_rom")
    raus = bytearray(rom[:neu]) + bytes(max(0, neu - len(rom)))
    ort = 0
    while z.i < z.ende:
        ort += z.zahl()
        bis = p.find(b"\0", z.i, z.ende)
        if bis < 0:
            raise PatchFehler("patch_kaputt")
        for x in p[z.i:bis]:
            if ort < neu:
                raus[ort] ^= x
            ort += 1
        ort += 1
        z.i = bis + 1
    return bytes(raus)


def _bps(rom, p):
    z = _Zahlen(p, 4, len(p) - 12)
    alt, neu = z.zahl(), z.zahl()
    if alt != len(rom) or neu > MAX:
        raise PatchFehler("falsches_rom")
    n = z.zahl()                          # Angaben zum Patch: egal
    z.i += n
    raus, von_rom, von_neu = bytearray(), 0, 0
    while z.i < z.ende:
        n = z.zahl()
        tat, lang = n & 3, (n >> 2) + 1
        ort = len(raus)
        if ort + lang > neu:
            raise PatchFehler("patch_kaputt")
        if tat == 0:
            raus += rom[ort:ort + lang]
        elif tat == 1:
            raus += p[z.i:min(z.i + lang, z.ende)]
            z.i += lang
        else:
            n = z.zahl()
            weg = -(n >> 1) if n & 1 else n >> 1
            if tat == 2:
                von_rom += weg
                if von_rom < 0:
                    raise PatchFehler("patch_kaputt")
                raus += rom[von_rom:von_rom + lang]
                von_rom += lang
            else:
                von_neu += weg
                if not 0 <= von_neu < ort:
                    raise PatchFehler("patch_kaputt")
                # Darf ueber das eigene Ende hinaus lesen: das ist die
                # Wiederholung eines Musters
                muster = bytes(raus[von_neu:von_neu + lang])
                raus += (muster * (lang // len(muster) + 1))[:lang]
                von_neu += lang
        if len(raus) != ort + lang:
            raise PatchFehler("patch_kaputt")
    if len(raus) != neu:
        raise PatchFehler("patch_kaputt")
    return bytes(raus)


def anwenden(rom, patch, ohne_kopf=False):
    """-> (neues ROM, geprueft, Kopf entfernt).

    geprueft: Pruefsummen von Original und Ergebnis stimmen.
    ohne_kopf: nur fuer IPS - den Kopierer-Kopf vorher weglassen. Bei UPS
    und BPS verraet es die Pruefsumme."""
    was = art(patch)
    if was in ("ips", "ips32"):
        weg = ohne_kopf and hat_kopf(rom)
        alt = rom[KOPF:] if weg else rom
        neu = _ips(alt, patch, was == "ips32")
        if neu == alt:
            raise PatchFehler("nichts")
        return neu, False, weg
    soll_alt, soll_neu = _summen(patch)
    for weg in (False, True):
        if weg and not hat_kopf(rom):
            continue
        alt = rom[KOPF:] if weg else rom
        summe = zlib.crc32(alt)
        if summe == soll_alt:
            neu = (_ups if was == "ups" else _bps)(alt, patch)
            if zlib.crc32(neu) != soll_neu:
                raise PatchFehler("patch_kaputt")
            return neu, True, weg
        if summe == soll_neu:
            raise PatchFehler("schon")
    raise PatchFehler("falsches_rom")


# ---------------------------------------------------------------- Ablage
def name_vorschlag(rom_name, patch_name):
    """"Spiel (Japan).sfc" + "Spiel_de_v1.bps" -> der Name der neuen Datei.
    Vorn steht der alte Name: Daran findet Dragend das Cover."""
    kopf, endung = os.path.splitext(rom_name)
    zusatz = os.path.splitext(patch_name)[0]
    if zusatz.lower().startswith(kopf.lower()):
        zusatz = zusatz[len(kopf):]
    zusatz = re.sub(r"[()\[\]{}]", " ", zusatz).strip(" -_.")
    return "%s (%s)%s" % (kopf, zusatz or "Patch", endung)


def name_gut(name):
    return bool(name and not re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
                and name == name.strip() and not name.endswith(".")
                and len(name) < 200)


def ablegen(ordner, name, roh):
    """Neue Datei schreiben, nie eine vorhandene ersetzen. -> Pfad"""
    if not name_gut(name):
        raise PatchFehler("name")
    kopf, endung = os.path.splitext(name)
    i = 1
    while True:
        pfad = os.path.join(ordner, name if i == 1 else "%s %d%s" % (
            kopf, i, endung))
        try:
            f = open(pfad, "xb")
            break
        except FileExistsError:
            i += 1
        except OSError:
            raise PatchFehler("schreiben")
    try:
        with f:
            f.write(roh)
    except OSError:
        os.remove(pfad)
        raise PatchFehler("schreiben")
    return pfad
