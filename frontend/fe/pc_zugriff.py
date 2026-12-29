#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Was Dragend PC ueber das Netz am MiSTer liest und schreibt (Build 477).

NUTZER: "schoen waere noch, wenn ich das Tool oeffne und mich mit meinem
MiSTer verbinde, dann auch noch auf die SD-Karte zuzugreifen beziehungsweise
... auf die USB-Platte" und "auch Punkt drei, Sicherung auf den PC".

  Laufwerke    Karte, USB, Netz: Platz und je System, was wo liegt
  Sicherung    Spielstaende, config/ und MiSTer*.ini zum PC. Zugangsdaten
               nie: dieselbe Regel wie in Dragend PC (geheim())
  zurueck      nur Spielstaende, die hier FEHLEN. Ersetzt wird nichts
  Fehlerbericht  derselbe wie im Menue, geschwaerzt

Erreichbar nur ueber fe/verwaltung.py: Heimnetz, PIN auf Wunsch, Aenderungen
nur mit dem Kopf "X-Dragend". Jeder Name aus dem Netz geht durch _pfad().
"""
import os
import re
import shutil
import tempfile
import time
import zlib

import fe.speicherplatz as SPEICHER

MISTER = "/media/fat"
SPIELSTAENDE = ("saves", "savestates")
CONFIG_MAX = 8 * 1024 * 1024
TEIL_MAX = 4 * 1024 * 1024
STAND_MAX = 512 * 1024 * 1024
ABLEGEN_MAX = 40 * 1024 * 1024
RESERVE = 32 * 1024 * 1024
HAPPEN = 256 * 1024
PAUSE = 0.002
_INI = re.compile(r"MiSTer(_.*)?\.ini", re.I)
_EIGENE = re.compile(r"Dragend_Sicherung_[\w\-]+\.zip")


def geheim(name):
    """Zugangsdaten, egal in welchem Ordner. Wortgleich mit
    pc_tools/dragend_pc_sicherung.py (der Test vergleicht beide)."""
    n = name.rsplit("/", 1)[-1].lower()
    if "retroachiev" in n:
        return True
    return not n.endswith((".cfg", ".map")) and re.search(
        r"netplay.*\.(ini|json|txt|conf)|wpa_|passw|token|webhook|secret", n
    ) is not None


# --------------------------------------------------------- Laufwerke
def laufwerke():
    return [{"name": n, "pfad": p, "art": a, "gesamt": g, "frei": f}
            for n, p, a, g, f in SPEICHER.laufwerke()]


def bestand(b, sk, von, anzahl):
    """Ein Stueck eines Systems: wie viele Spiele auf welchem Laufwerk
    liegen und wie viele davon ein Cover haben. In Teilen, damit keine
    Anfrage lange dauert (siehe Build 417 in fe/verwaltung.py)."""
    if not b.bekannt(sk):
        raise ValueError("unbekanntes System")
    if not isinstance(von, int) or not isinstance(anzahl, int) or von < 0 \
            or not 0 < anzahl <= b.FEHLEND_TEIL_MAX:
        raise ValueError("Bereich ungueltig")
    spiele = b._spiele_gemerkt(sk)
    teil = spiele[von:von + anzahl]
    orte, merk, mit = {}, {}, 0
    for n, x in enumerate(teil, 1):
        if n % b.COVER_HAPPEN == 0:
            time.sleep(b.COVER_PAUSE)
        w = x.get("wurzel") or os.path.dirname(x["pfad"])
        if w not in merk:
            merk[w] = SPEICHER.ort_fuer(w)
        o = orte.setdefault(merk[w], [0, 0])
        o[0] += 1
        o[1] += x.get("groesse") or 0
        if b._cover_da(sk, x["name"]):
            mit += 1
    return {"key": sk, "spiele": len(spiele), "von": von,
            "bis": von + len(teil), "mit": mit, "orte": orte}


# --------------------------------------------------------- Sicherung
def _dateien(unter):
    basis = os.path.join(MISTER, unter)
    raus = []
    for o, ds, fs in os.walk(basis):
        ds.sort()
        time.sleep(PAUSE)
        for f in sorted(fs):
            p = os.path.join(o, f)
            if f.endswith(".tmp"):
                continue
            try:
                st = os.stat(p)
            except OSError:
                continue
            raus.append([os.path.relpath(p, MISTER).replace(os.sep, "/"),
                         st.st_size, int(st.st_mtime)])
    return raus


def liste():
    """[[Name, Groesse, Zeit]] - was auf den PC gehoert."""
    raus = []
    for o in SPIELSTAENDE:
        raus += _dateien(o)
    raus += [d for d in _dateien("config")
             if d[1] <= CONFIG_MAX and not geheim(d[0])]
    try:
        namen = sorted(os.listdir(MISTER))
    except OSError:
        namen = []
    for n in namen:
        p = os.path.join(MISTER, n)
        if _INI.fullmatch(n) and os.path.isfile(p) and not geheim(n):
            st = os.stat(p)
            raus.append([n, st.st_size, int(st.st_mtime)])
    return raus


def _pfad(name, nur_staende=False):
    """Der Pfad zu einem Namen aus dem Netz - oder ValueError."""
    if not isinstance(name, str) or not name or "\\" in name \
            or "\x00" in name or len(name) > 1024:
        raise ValueError("nicht erlaubt")
    teile = name.split("/")
    if any(x in ("", ".", "..") for x in teile):
        raise ValueError("nicht erlaubt")
    oben = teile[0]
    if len(teile) == 1:
        if nur_staende or not _INI.fullmatch(name) or geheim(name):
            raise ValueError("nicht erlaubt")
        basis = MISTER
    elif oben in SPIELSTAENDE:
        basis = os.path.join(MISTER, oben)
    elif oben == "config" and not nur_staende and not geheim(name):
        basis = os.path.join(MISTER, oben)
    else:
        raise ValueError("nicht erlaubt")
    pfad = os.path.join(MISTER, *teile)
    # saves/ darf selbst eine Verknuepfung sein (auf die USB-Platte),
    # hinaus aus dem Ordner fuehrt trotzdem kein Weg
    echt = os.path.realpath(basis).rstrip(os.sep) + os.sep
    if not os.path.realpath(pfad).startswith(echt):
        raise ValueError("nicht erlaubt")
    return pfad


def datei_teil(name, von):
    """Hoechstens TEIL_MAX Bytes ab von. Leer heisst: zu Ende."""
    pfad = _pfad(name)
    if not isinstance(von, int) or von < 0 or not os.path.isfile(pfad):
        raise ValueError("nicht da")
    with open(pfad, "rb") as f:
        f.seek(von)
        return f.read(TEIL_MAX)


def pruefsumme(name):
    pfad = _pfad(name, nur_staende=True)
    if not os.path.isfile(pfad):
        return None
    c = 0
    with open(pfad, "rb") as f:
        for b in iter(lambda: f.read(HAPPEN), b""):
            c = zlib.crc32(b, c)
            time.sleep(PAUSE)
    return c & 0xffffffff


def dragend_sicherung():
    """Dragends eigene Sicherung (fe/sicherung.py) als Bytes."""
    import fe.sicherung as SI
    tmp = tempfile.mkdtemp(prefix="dragend_pc_")
    try:
        pfad, _n = SI.sichern(ziel=tmp)
        with open(pfad, "rb") as f:
            return f.read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _schreiben(ziel, lesen, groesse, zeit=None):
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    platz = SPEICHER._statvfs(os.path.dirname(ziel))
    if platz and platz[1] < groesse + RESERVE:
        raise ValueError("kein Platz")
    tmp = ziel + ".tmp"
    try:
        rest = groesse
        with open(tmp, "wb") as f:
            while rest:
                b = lesen(min(rest, HAPPEN))
                if not b:
                    raise ValueError("abgebrochen")
                f.write(b)
                rest -= len(b)
        if zeit:
            os.utime(tmp, (zeit, zeit))
        os.replace(tmp, ziel)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def spielstand_schreiben(name, lesen, groesse, zeit=None):
    """Einen FEHLENDEN Spielstand ablegen. -> True, oder False, wenn es
    schon einen gibt: Der bleibt, er koennte der neuere sein."""
    pfad = _pfad(name, nur_staende=True)
    if os.path.lexists(pfad):
        return False
    if not 0 <= groesse <= STAND_MAX:
        raise ValueError("zu gross")
    _schreiben(pfad, lesen, groesse,
               zeit if isinstance(zeit, int) and zeit > 0 else None)
    return True


def sicherung_ablegen(name, lesen, groesse):
    """Dragends eigene Sicherung nach frontend/sicherung legen. Zurueck-
    gespielt wird sie von Hand im Menue."""
    import fe.sicherung as SI
    if not isinstance(name, str) or not _EIGENE.fullmatch(name):
        raise ValueError("nicht erlaubt")
    if not 0 < groesse <= ABLEGEN_MAX:
        raise ValueError("zu gross")
    ziel = os.path.join(SI.ZIEL, name)
    if os.path.lexists(ziel):
        return False
    _schreiben(ziel, lesen, groesse)
    return True


def fehlerbericht(info=None):
    import fe.fehlerbericht as FB
    pfad, _teile = FB.erstellen(info)
    with open(pfad, "rb") as f:
        return os.path.basename(pfad), f.read()
