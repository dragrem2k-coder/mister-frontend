# -*- coding: utf-8 -*-
"""Ein Bild fuer alles, was kein Cover hat (Build 444).

NUTZER: "es gibt halt zu einigen Spielen keine Cover, koennte man dort
nicht quasi ein selbstgemachtes Cover anzeigen lassen? ... und das Frontend
koennte sich diese Datei dann als Miniatur fuer die Spiele, die keins
haben, merken ... das gleiche fuer Ordner?"

ZWEI DATEIEN in sysart/: die Spieleschachtel (vom Nutzer selbst gestaltet,
ohne Text und weissen Rand) und ein Ordner im gleichen Stil. Beide haben in
der Mitte ein helles Feld; was darin steht, schreibt das Frontend selbst -
den Namen, und in den grossen Ansichten "keine Boxart vorhanden" in der
eingestellten Sprache.

EIN BILD FUER ALLE SPIELE: je Groesse gibt es genau eine Miniatur, und die
bleibt im Arbeitsspeicher. Vorher suchte das Frontend fuer jedes Spiel ohne
Cover eine Datei, die es nicht gibt, und beim schnellen Blaettern blieb der
Kasten leer, bis man losliess.

FUER ALLES ANDERE ZAEHLT DAS SPIEL WEITER ALS "OHNE COVER": Cover-Download,
Vorfuehrung, "Miniaturen pruefen" und Aufraeumen fragen nach echten Covern
und wissen von diesen Bildern nichts.

Hier steht nur die Rechnung (welches Bild, welcher Text wohin). Gezeichnet
wird in frontend.py, _ersatz_*()."""
from fe.versionen import ist_arcade

BOX = "box"
ORDNER = "ordner"
DATEI = {BOX: "ERSATZ_BOX.jpg", ORDNER: "ERSATZ_ORDNER.jpg"}

# Das helle Feld als Anteil des Bildes (links, oben, rechts, unten) -
# innerhalb des blauen Rahmens, mit etwas Luft fuer die runden Ecken.
FELD = {BOX: (0.085, 0.205, 0.92, 0.735),
        ORDNER: (0.085, 0.335, 0.92, 0.775)}

# Papier und Druckfarbe.
PAPIER = (237, 219, 185)
SCHRIFT = (28, 26, 24)
SCHRIFT_LEISE = (120, 104, 78)


def art_fuer(item):
    """BOX fuer Spiele (auch Arcade), ORDNER fuer Ordner - None fuer
    alles andere (Menuepunkte, Skripte, Cores)."""
    try:
        if item[1] == "folder":
            return ORDNER
        if item[1] == "game" or ist_arcade(item):
            return BOX
    except (IndexError, TypeError):
        pass
    return None


def feld(art, breite, hoehe):
    """Das helle Feld in Bildpunkten: (x, y, breite, hoehe)."""
    links, oben, rechts, unten = FELD[art]
    if breite < 120:             # Roehre: jeder Bildpunkt zaehlt
        links, rechts = links - 0.03, rechts + 0.025
    x, y = int(breite * links), int(hoehe * oben)
    return x, y, int(breite * rechts) - x, int(hoehe * unten) - y


def passender_satz(art, breite, hoehe, klein, saetze):
    """Der erste Satz, der ohne zerschnittenes Wort ins Feld geht - sonst
    der letzte (auf der Roehre ist "vorhanden" zu lang)."""
    spalten = max(1, feld(art, breite, hoehe)[2] // (8 * klein))
    for satz in saetze:
        if umbrechen(satz, spalten)[1]:
            return satz
    return saetze[-1]


def umbrechen(text, spalten):
    """Woerter auf Zeilen zu `spalten` Zeichen. (Zeilen, heil) - heil ist
    False, wenn ein Wort zerschnitten werden musste."""
    zeilen, heil, zeile = [], True, ""
    for wort in (text or "").split():
        while len(wort) > spalten:
            heil = False
            if zeile:
                zeilen.append(zeile)
                zeile = ""
            # Lieber am Bindestrich ("R-" / "Type") als mitten im Wort.
            stelle = wort.rfind("-", 0, spalten) + 1 or spalten
            zeilen.append(wort[:stelle])
            wort = wort[stelle:]
        if not wort:
            continue
        if not zeile:
            zeile = wort
        elif len(zeile) + 1 + len(wort) <= spalten:
            zeile += " " + wort
        else:
            zeilen.append(zeile)
            zeile = wort
    if zeile:
        zeilen.append(zeile)
    return zeilen, heil


def layout(art, breite, hoehe, name, zusatz, gross, klein):
    """Was in das helle Feld kommt: [(dx, dy, Text, Skala, leise)] ab der
    linken oberen Ecke des Bildes. gross/klein: groesste und kleinste
    erlaubte Schriftstufe. Genommen wird die groesste, bei der alles passt
    und kein Wort zerschnitten wird; geht das nirgends, die kleinste -
    dann faellt der Zusatz weg, und der Name endet mit "~"."""
    fx, fy, fb, fh = feld(art, breite, hoehe)
    klein = max(1, min(klein, gross))
    if fb < 8 * klein or fh < 8 * klein:
        return []
    for sk in range(gross, klein - 1, -1):
        zs = max(klein, sk - 1)
        zus = umbrechen(zusatz, max(1, fb // (8 * zs)))[0] if zusatz else []
        zus_h = len(zus) * 10 * zs + (6 * zs if zus and name else 0)
        spalten = fb // (8 * sk)
        if spalten < 1:
            continue
        zeilen, heil = umbrechen(name, spalten)
        platz = max(0, (fh - zus_h + 2 * sk) // (10 * sk))
        if heil and len(zeilen) <= platz:
            break
    else:
        # Kleinste Stufe: der Name geht vor, der Zusatz nur mit Platz.
        sk = klein
        if zus and len(zeilen) > platz:
            zus, zus_h = [], 0
            platz = max(0, (fh + 2 * sk) // (10 * sk))
        if len(zeilen) > platz:
            zeilen = zeilen[:platz]
            if zeilen:
                zeilen[-1] = zeilen[-1][:spalten - 1] + "~"
    if zus and len(zeilen) * 10 * sk + zus_h > fh:
        zus, zus_h = [], 0           # der Zusatz faellt als Erstes weg
    hoch = len(zeilen) * 10 * sk + zus_h
    y = fy + max(0, (fh - hoch) // 2)
    raus = []
    for z in zeilen:
        raus.append((fx + (fb - len(z) * 8 * sk) // 2, y, z, sk, False))
        y += 10 * sk
    if zus:
        y += 6 * zs if zeilen else 0
        for z in zus:
            raus.append((fx + max(0, (fb - len(z) * 8 * zs) // 2), y, z, zs,
                         bool(zeilen)))
            y += 10 * zs
    return raus
