# -*- coding: utf-8 -*-
"""Fremde Programme in /media/fat/Scripts in Ruhe lassen (Build 456).

GEMELDET (GitHub, Issue 2, von dgoosse): nach jedem Installieren oder
Update starteten gamesmenu.sh, remote.sh, zaparoo.sh und andere nicht mehr
("Bus error"). Auf dem MiSTer heissen auch uebersetzte Programme (ELF)
"irgendwas.sh". Die Installer nahmen aber aus JEDER .sh in Scripts/ alle
CR-Zeichen heraus (gedacht gegen Windows-Zeilenenden) - und zerstoerten
damit die Programme anderer Leute.

Die Installer fassen seit Build 456 nur noch ihre eigenen Dateien an. Das
allein reicht nicht: beim Update auf Build 456 laeuft noch einmal der ALTE
Installer, der schon auf der Karte liegt. Er ruft aber vor dem Kopieren
fe/rueckfall.py aus dem NEUEN Paket auf, und von dort kommt schuetzen():

    tr -d '\\r' < X.sh > X.sh.__nl__ && mv X.sh.__nl__ X.sh || true

Gibt es "X.sh.__nl__" schon - als ORDNER -, scheitert diese Zeile, und
X.sh bleibt unberuehrt. Kein Kopieren, kein Umbenennen, kein Platz; bricht
der Installer ab, bleibt nur ein leerer Ordner liegen. Den raeumen
Frontend_Update.sh und der naechste Start weg (aufheben()).

beschaedigte() findet, was schon kaputt ist: ein uebersetztes Programm
ohne ein einziges CR-Byte gibt es in dieser Groesse nicht. Reparieren kann
das niemand, die Bytes sind weg - nur neu herunterladen hilft.

Nur Standardbibliothek, ohne das Paket fe (laeuft im Installer).
"""
import os

SCRIPTS = "/media/fat/Scripts"
SPERRE = ".__nl__"
ELF = b"\x7fELF"
# Bei 64 KB waere im Mittel 256-mal ein CR zu erwarten.
MINDESTENS = 64 * 1024
LESEN = 4 * 1024 * 1024


def _skripte(scripts):
    try:
        namen = sorted(os.listdir(scripts))
    except OSError:
        return []
    return [n for n in namen if n.endswith(".sh")
            and os.path.isfile(os.path.join(scripts, n))]


def schuetzen(scripts, eigene):
    """Vor einem alten Installer: jede .sh sperren, die nicht aus unserem
    Paket kommt (eigene: die Namen des Pakets). -> gesperrte Namen."""
    raus = []
    for n in _skripte(scripts):
        if n in eigene:
            continue
        try:
            os.mkdir(os.path.join(scripts, n + SPERRE))
        except FileExistsError:
            pass
        except OSError:
            continue
        raus.append(n)
    return raus


def aufheben(scripts=SCRIPTS):
    """Die Sperren wegnehmen - nur leere Ordner mit unserem Namen."""
    zahl = 0
    try:
        namen = os.listdir(scripts)
    except OSError:
        return 0
    for n in namen:
        if n.endswith(".sh" + SPERRE):
            try:
                os.rmdir(os.path.join(scripts, n))
                zahl += 1
            except OSError:
                pass
    return zahl


def _kaputt(pfad):
    try:
        with open(pfad, "rb") as f:
            if f.read(4) != ELF or os.fstat(f.fileno()).st_size < MINDESTENS:
                return False
            rest = LESEN
            while rest > 0:
                teil = f.read(1 << 16)
                if not teil:
                    break
                if b"\r" in teil:
                    return False
                rest -= len(teil)
    except OSError:
        return False
    return True


def beschaedigte(scripts=SCRIPTS):
    """Namen der Programme, denen alle CR-Bytes fehlen."""
    return [n for n in _skripte(scripts)
            if _kaputt(os.path.join(scripts, n))]
