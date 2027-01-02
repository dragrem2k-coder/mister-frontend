#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bilder und Anleitungen aus dem Netz, fuer Dragend PC (Build 498).

NUTZER: "ich haette das gerne bei uns im PC-Programm mit drin, sodass ich
dort auswaehlen kann, fuer welches System ich was runterladen will" und
"wenn ich ein neues Spiel hinzufuege, nur fuer dieses ein Artwork auswaehlen
und laden". Geladen wird am PC, hier wird nur abgelegt.

  stand()       die Spiele eines Systems, je mit dem, was Dragend schon hat
  vorhanden()   die Namen in einem Ordner unter docs
  ablegen()     eine Datei dazulegen

ES KOMMT NUR DAZU, WAS FEHLT. Nach /media/fat/docs schreibt Dragend sonst
nie, der Ordner gehoert update_all. Erlaubt hat der Nutzer genau das hier:
"Ja, nur Fehlendes". Eine vorhandene Datei bleibt, wie sie ist. Geloescht
oder umbenannt wird nichts.

Der PC nennt System, Ordner und Namen. Angenommen werden nur die Ordner, in
denen Dragend fuer dieses System auch sucht, und nur JPEG, PNG und PDF,
erkannt am Inhalt. Aus mit frontend/pc_dateien_aus.
"""
import os
import re
import threading
import time

import fe.anleitung as ANL
import fe.art as ART
import fe.pc_dateien as PCD
import fe.pc_zugriff as PCZ
import fe.speicherplatz as SPEICHER

# Art -> (Ordner, Endungen). Die Anleitungen heissen je System anders.
ARTEN = {"cover": ("Artwork", (".jpg", ".jpeg", ".png")),
         "bild": ("Screenshots", (".jpg", ".jpeg", ".png")),
         "titel": ("Titles", (".jpg", ".jpeg", ".png")),
         "anleitung": (None, (".pdf",))}
BUCHSTABE = {"cover": "c", "bild": "b", "titel": "t", "anleitung": "a"}
BILDART = {"bild": "snap", "titel": "titel"}
BILD_MAX = 10 * 1024 * 1024
PDF_MAX = 64 * 1024 * 1024
NAME_MAX_BYTES = 240
HAPPEN, PAUSE = 20, 0.004            # wie Bestand.COVER_HAPPEN
_ANL_ORDNER = re.compile(r"(?:[A-Za-z0-9][A-Za-z0-9 .&+-]{0,50} )?Manuals")
_NAME_SCHLECHT = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]')
_SETNAME = re.compile(rb"<setname>\s*([A-Za-z0-9_.-]{1,40})\s*</setname>",
                      re.I)
_sperre = threading.Lock()
_setnamen = {}                       # (Pfad, Groesse) -> Setname


def _setname(pfad, groesse):
    """Der Name des ROM-Satzes aus einer .mra. So heissen die Bilder in der
    Quelle ("3countb"), waehrend Dragend das Spiel "3 Count Bout" nennt."""
    k = (pfad, groesse)
    if k not in _setnamen:
        try:
            with open(pfad, "rb") as f:
                m = _SETNAME.search(f.read(8192))
        except OSError:
            m = None
        _setnamen[k] = m.group(1).decode("ascii") if m else ""
    return _setnamen[k]


def _hat(bestand, sk, name):
    """Was Dragend zu diesem Spiel schon zeigt, als Buchstaben c b t a."""
    raus = ""
    if bestand._cover_da(sk, name) or ART.docs_cover(sk, name):
        raus += "c"
    for art, bildart in BILDART.items():
        if ART.docs_bildart(sk, name, bildart):
            raus += BUCHSTABE[art]
    if ANL.anleitung_finden(sk, name):
        raus += "a"
    return raus


def stand(bestand, sk, arcade="ARCADE"):
    """{"spiele": [[Name, Anzeige, Vorhandenes, Setname]], "frei", "block",
    "gezeigt"}, jeder Name einmal. gezeigt=False: Die fremden Bilder sind in
    Dragend ausgeschaltet."""
    if not bestand.bekannt(sk):
        raise ValueError("unbekanntes System")
    ANL.vergessen(sk)                # vielleicht liegen neue da
    raus, gesehen = [], set()
    for n, s in enumerate(bestand._spiele_gemerkt(sk), 1):
        if not n % HAPPEN:
            time.sleep(PAUSE)
        if s["name"] in gesehen:
            continue
        gesehen.add(s["name"])
        raus.append([s["name"], s["anzeige"], _hat(bestand, sk, s["name"]),
                     _setname(s["pfad"], s["groesse"])
                     if sk == arcade else ""])
    frei, block = platz()
    return {"spiele": raus, "frei": frei, "block": block,
            "gezeigt": ART.fremdquellen_enabled(), "an": PCD.an()}


def platz():
    """(freie Bytes, Bytes je Block) der Karte. Auf exFAT belegt auch ein
    Bild von 10 KB einen ganzen Block, oft 128 KB."""
    p = SPEICHER._statvfs(os.path.dirname(ART.DOCS_BASE))
    block = 0
    try:
        block = os.statvfs(os.path.dirname(ART.DOCS_BASE)).f_frsize
    except (OSError, AttributeError):
        pass
    return (p[1] if p else 0), block


def _ordner(sk, art, ordner):
    """"SNES/Artwork" -> der Pfad. ValueError, wenn Dragend fuer sk dort
    nicht suchen wuerde."""
    teile = ordner.split("/") if isinstance(ordner, str) else ()
    if art not in ARTEN or len(teile) != 2 or not sk:
        raise ValueError("nicht erlaubt")
    oben, unten = teile
    fest = ARTEN[art][0]
    if fest is not None:
        erlaubt = unten == fest and ART._schlank(oben) in {
            ART._schlank(x) for x in ART.docs_namen(sk)}
    else:
        erlaubt = _ANL_ORDNER.fullmatch(unten) is not None and \
            oben.lower() in {x.lower() for x in ANL.docs_namen(sk)}
    if not erlaubt or _NAME_SCHLECHT.search(oben) or oben[:1] in ". " \
            or oben[-1:] in ". ":
        raise ValueError("nicht erlaubt")
    pfad = os.path.join(ART.DOCS_BASE, oben, unten)
    # eine Verknuepfung, die aus docs hinausfuehrt
    basis = os.path.realpath(ART.DOCS_BASE)
    if not os.path.realpath(pfad).startswith(basis + os.sep):
        raise ValueError("nicht erlaubt")
    return pfad


def vorhanden(sk, art, ordner):
    """Die Namen, die dort schon liegen."""
    try:
        return sorted(os.listdir(_ordner(sk, art, ordner)))
    except OSError:
        return []


def _echt(art, endung, kopf):
    if endung == ".pdf":
        return b"%PDF-" in kopf
    if endung == ".png":
        return kopf[:8] == b"\x89PNG\r\n\x1a\n"
    return kopf[:3] == b"\xff\xd8\xff"


def ablegen(sk, art, ordner, name, lesen, groesse):
    """-> True: abgelegt. False: Dort liegt schon etwas, das bleibt."""
    if not PCD.an():
        raise ValueError("ausgeschaltet")
    wo = _ordner(sk, art, ordner)
    endung = os.path.splitext(name)[1].lower() if isinstance(name, str) \
        else ""
    if endung not in ARTEN[art][1] or _NAME_SCHLECHT.search(name) \
            or name[:1] in ". " or len(name) <= len(endung) \
            or len(name.encode("utf-8", "replace")) > NAME_MAX_BYTES:
        raise ValueError("Name ungueltig")
    if not isinstance(groesse, int) or not 0 < groesse <= (
            PDF_MAX if art == "anleitung" else BILD_MAX):
        raise ValueError("zu gross")
    ziel = os.path.join(wo, name)
    if os.path.lexists(ziel):
        return False
    kopf = []

    def mit(n):
        b = lesen(n)
        if sum(map(len, kopf)) < 1024:
            kopf.append(b[:1024])
        return b
    zwischen = ziel + ".dragend_neu"
    try:
        PCZ._schreiben(zwischen, mit, groesse)
        if not _echt(art, endung, b"".join(kopf)):
            raise ValueError("falscher Inhalt")
        with _sperre:
            if os.path.lexists(ziel):
                return False         # inzwischen kam update_all
            os.rename(zwischen, ziel)
        ART._leer_vergessen(wo)      # der Ordner war vielleicht neu
    finally:
        if os.path.lexists(zwischen):
            os.remove(zwischen)
    return True


def fertig():
    """Nach dem letzten Ablegen: die gemerkten Verzeichnisse vergessen. Der
    naechste stand() soll das Neue schon kennen, auch wenn die Hauptschleife
    noch nicht dazu kam."""
    ANL.vergessen()
    ART.docs_caches_leeren()
