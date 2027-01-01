# -*- coding: utf-8 -*-
"""Der aufgeraeumte Ordner Scripts (Build 493).

NUTZER: "Aufraeumen im Ordner Scripts. Dort liegen rund 15 Skripte [...].
Sichtbar braeuchte es nur wenige. Das ist aber heikel, weil alte
Installationen sie noch aufrufen."

Deshalb bleibt im Paket alles, wo es ist: Alte Installer, der Befehl mit
curl und Dragend PC finden ihre Skripte weiter unter Scripts/ und kopieren
sie bei jedem Update wieder auf die Karte. Erst wenn Dragend startet,
wandern die acht aus WEG nach frontend/skripte/. Sie sind dann im
MiSTer-Menue nicht mehr zu sehen, laufen aber weiter - finden() kennt
beide Orte.

Angefasst werden nur die Namen aus WEG, und nur, wenn die Datei auch eines
unserer Skripte ist: Scripts/ gehoert nicht uns allein (Build 456).

Abschalten: die Datei frontend/skripte_alle anlegen. Beim naechsten Start
liegt dann alles wieder in Scripts/.
"""
import os

SCRIPTS = "/media/fat/Scripts"
ABLAGE = "/media/fat/frontend/skripte"
ALLE_FLAG = "/media/fat/frontend/skripte_alle"

# Was Dragend selbst aufruft, was es als Schalter im Menue gibt, und was nur
# per SSH gebraucht wird. Name -> ein Stueck Text, das nur unsere Datei hat.
WEG = {
    "Frontend_Boxart_Download.sh": b"mister_boxart.py",
    "Frontend_Gameinfo_Download.sh": b"mister_gameinfo.py",
    "Frontend_Stream_Toggle.sh": b"stream_enabled",
    "Frontend_FB_Probe.sh": b"fb_probe",
    "Frontend_Update.sh": b"frontend.lock",
    "Frontend_Install_Remote.sh": b"mister-frontend",
    "Frontend_Install_Offline.sh": b"frontend/frontend.py",
    "update_frontend.sh": b"Frontend_Update.sh",
}


def _unseres(pfad, marke):
    try:
        if os.path.islink(pfad) or not os.path.isfile(pfad):
            return False
        with open(pfad, "rb") as f:
            daten = f.read(1 << 20)
        return daten[:2] == b"#!" and marke in daten
    except OSError:
        return False


def _verschieben(von, nach, namen):
    """Umbenennen auf derselben Karte: Ein Skript, das gerade laeuft,
    liest seine Datei unbeschadet zu Ende."""
    zahl = 0
    for n in namen:
        q, z = os.path.join(von, n), os.path.join(nach, n)
        if not _unseres(q, WEG[n]) or os.path.islink(z) or os.path.isdir(z):
            continue
        try:
            os.makedirs(nach, exist_ok=True)
            os.replace(q, z)
            zahl += 1
        except OSError:
            continue        # bleibt, wo es ist, und laeuft dort weiter
    return zahl


def aufraeumen(scripts=None, ablage=None, alle_flag=None):
    """Beim Start. Kostet ohne Arbeit einen Blick in einen Ordner.
    -> wie viele Skripte gewandert sind."""
    scripts, ablage = scripts or SCRIPTS, ablage or ABLAGE
    if os.path.exists(alle_flag or ALLE_FLAG):
        von, nach = ablage, scripts
    else:
        von, nach = scripts, ablage
    try:
        da = set(os.listdir(von))
    except OSError:
        return 0
    if not os.path.isdir(scripts):
        return 0
    namen = [n for n in WEG if n in da]
    if von == ablage:
        # Was in Scripts/ liegt, ist neuer: das hat der Installer gebracht
        namen = [n for n in namen
                 if not os.path.exists(os.path.join(scripts, n))]
    return _verschieben(von, nach, namen)


def finden(pfad, ablage=None):
    """Der Ort, an dem ein Skript jetzt liegt. Nur fuer unsere eigenen
    Namen, alles andere kommt unveraendert zurueck."""
    name = os.path.basename(pfad)
    if name in WEG and not os.path.exists(pfad):
        neu = os.path.join(ablage or ABLAGE, name)
        if os.path.exists(neu):
            return neu
    return pfad
