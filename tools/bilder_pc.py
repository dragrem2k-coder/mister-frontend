#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Bilder fuer die Anleitung zum PC-Programm (Dragend PC 2.9).

Zeigt jede Seite des echten Programms mit erfundenen Beispieldaten und legt
die Bilder nach docs/_anleitung_assets/pc_<seite>_<sprache>.png. Kein MiSTer,
kein Netz und keine Karte sind beteiligt. Braucht Windows, Pillow und
customtkinter, und das Fenster muss kurz vorne liegen.

    python3 tools/bilder_pc.py de|en [Seite ...]

Seiten: karte neu sd mister roms cover lesen uebersicht laden erfolge town
stream. "stream" laedt das Stream-Overlay des MiSTer und braucht unter Windows ein Ersatzmodul fuer
fcntl im PYTHONPATH.
"""
import os
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
sys.path.insert(1, os.path.join(REPO, "frontend"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_erfolge as ER                          # noqa: E402
import dragend_pc_fenster as FE                          # noqa: E402

L = sys.argv[1]
NUR = sys.argv[2:]
ZIEL = os.path.join(REPO, "docs", "_anleitung_assets")
W = tempfile.mkdtemp()
BREITE = 1000
GB = 1 << 30
DE = L == "de"

NAMEN = {"SNES": "Super Nintendo", "NES": "NES", "Genesis": "Mega Drive",
         "PSX": "PlayStation", "GAMEBOY": "Game Boy"}
TITEL = [("Sternenreiter", "Star Rider"), ("Burg der Schatten",
          "Castle of Shadows"), ("Turbo Rallye", "Turbo Rally"),
         ("Kletterheld", "Climbing Hero"), ("Das letzte Labyrinth",
          "The Last Maze"), ("Pixel Piloten", "Pixel Pilots"),
         ("Insel der Roboter", "Robot Island"), ("Mondbasis 9", "Moonbase 9"),
         ("Drachenfeuer", "Dragon Fire"), ("Eishockey 95", "Ice Hockey 95"),
         ("Tiefseejäger", "Deep Sea Hunter"), ("Zeitsprung", "Time Leap")]
TITEL = [t[0 if DE else 1] for t in TITEL]
ERFOLGE = [
    ("Erster Schritt", "Schaffe das erste Level.", "First step",
     "Finish the first level.", 5, 1, 1, "▲"),
    ("Höhenflug", "Fliege ein ganzes Level, ohne zu landen.", "High flyer",
     "Fly through a whole level without landing.", 10, 1, 1, "✈"),
    ("Münzsammler", "Sammle 100 Münzen in einem Level.", "Coin collector",
     "Collect 100 coins in one level.", 10, 1, 0, "●"),
    ("Geheimgang", "Finde einen versteckten Ausgang.", "Secret passage",
     "Find a hidden exit.", 10, 1, 0, "⚑"),
    ("Eiszeit", "Besiege den Wächter der dritten Welt.", "Ice age",
     "Beat the guardian of the third world.", 25, 1, 1, "❄"),
    ("Ohne Kratzer", "Besiege den Endgegner ohne Treffer.", "Not a scratch",
     "Beat the final boss without taking a hit.", 25, 0, 0, "♥"),
    ("Alles gesehen", "Finde alle versteckten Ausgänge.", "Seen it all",
     "Find every hidden exit.", 50, 0, 0, "★")]
FARBEN = ["#3f8f5a", "#3b6fb5", "#c79a2f", "#7d55b8", "#3aa3b0", "#b8475a",
          "#c0702c"]


def spiel(i, sk):
    ende = {"SNES": ".sfc", "NES": ".nes", "Genesis": ".md", "PSX": ".cue",
            "GAMEBOY": ".gb"}[sk]
    n = TITEL[i % len(TITEL)]
    return {"name": n, "anzeige": n, "datei": n + ende, "ordner": "",
            "pfad": "/media/usb0/games/%s/%s%s" % (sk, n, ende),
            "groesse": (1 + i % 4) << 19, "favorit": False, "wurzel": "",
            "db": None}


class Klient(object):
    """Antwortet wie der MiSTer, nur mit Beispielen."""
    host, port, pin = "MiSTer", 8090, ""

    def systeme(self):
        return [{"key": k, "name": n, "ordner": ["x"],
                 "ziele": ["/media/usb0/games/" + k], "endungen": [".x"]}
                for k, n in NAMEN.items()]

    def laufwerke(self):
        return [{"name": "SD", "pfad": "/media/fat", "art": "sd",
                 "gesamt": 119 * GB, "frei": 41 * GB},
                {"name": "usb0", "pfad": "/media/usb0", "art": "usb",
                 "gesamt": 1863 * GB, "frei": 1212 * GB}]

    def bestand(self, sk, von, anzahl):
        f = {"SNES": 134, "NES": 121, "Genesis": 98, "PSX": 42,
             "GAMEBOY": 87}[sk]
        return {"spiele": f, "mit": f - len(sk), "von": 0, "bis": f,
                "orte": {"usb0": [f, f * (430 << 20 if sk == "PSX"
                                          else 900 << 10)]}}

    def spiele(self, sk):
        return sorted([spiel(i, sk) for i in range(12)],
                      key=lambda x: x["name"])

    def lesen(self, _sk):
        return [[n, n, "" if i in (3, 7, 9) else "pdf"]
                for i, n in enumerate(sorted(TITEL))]

    def cover_stand(self, sk):
        return {"key": sk, "spiele": 134, "mit": 128, "boxart": True,
                "fehlend": [spiel(i, sk) for i in (1, 3, 4, 7, 8, 10)]}

    def docs_stand(self, sk):
        # je System etwas anderes, das Super Nintendo bleibt wie in "laden"
        v = list(NAMEN).index(sk) if sk in NAMEN else 0
        return {"frei": 41 * GB, "block": 131072, "gezeigt": True, "an": True,
                "spiele": [[n, n, "" if i == 4 else "cbta"[:(i + v) % 5], ""]
                           for i, n in enumerate(sorted(TITEL)[:12 - v])]}

    def erfolge(self, neu=False):
        z = [(6, "SNES/Super Famicom", 5, 3, 7, ""),
             (0, "Genesis/Mega Drive", 32, 32, 32, "mastered"),
             (8, "NES/Famicom", 11, 4, 30, "beaten-softcore"),
             (11, "Game Boy", 18, 0, 24, "beaten-softcore"),
             (2, "PlayStation", 9, 9, 41, ""),
             (4, "SNES/Super Famicom", 3, 3, 52, ""),
             (10, "Genesis/Mega Drive", 0, 0, 27, ""),
             (5, "Arcade", 1, 0, 25, "")]
        return {"an": True, "profil": {"punkte": 1240, "softcore": 860,
                                       "rang": 48210, "seit": "2026-01-01"},
                "spiele": [{"nr": i + 1, "titel": TITEL[n], "system": s,
                            "sc": a, "hc": b, "max": g, "art": r,
                            "bild": "/Images/%d.png" % (900 + i),
                            "zeit": "2026-12-%02d 20:00:00" % (28 - i)}
                           for i, (n, s, a, b, g, r) in enumerate(z)]}

    def erfolge_spiel(self, _nr, neu=False):
        return {"alt": False, "erfolge": [
            [e[0 if DE else 2], e[1 if DE else 3], e[4], str(i), bool(e[5]),
             "2026-12-%02d 19:00:00" % (12 + i) if e[5] else None,
             bool(e[6])] for i, e in enumerate(ERFOLGE)]}


def icon(_self, name, _klient):
    """Selbst gezeichnet, damit kein fremdes Bild in die Anleitung kommt."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    n = int(name[1:])
    farbe, zeichen = ("#4b3aa8", "◆") if n >= 900 else (
        FARBEN[n], ERFOLGE[n][7])
    b = Image.new("RGB", (128, 128), farbe)
    d = ImageDraw.Draw(b)
    d.rectangle((0, 84, 128, 128), fill="#14102a")
    d.text((64, 62), zeichen, anchor="mm", fill="#ffffff",
           font=ImageFont.truetype("seguisym.ttf", 80))
    aus = io.BytesIO()
    b.save(aus, "PNG")
    return aus.getvalue()


def karte(stand, build, buchstabe="E:\\"):
    return {"wurzel": buchstabe, "name": "MiSTer_Data", "frei": 41 * GB,
            "gesamt": 119 * GB, "stand": stand, "build": build}


KARTEN = [karte("leer", 0)]
PC.KARTE.karten = lambda *_a: list(KARTEN)
PC.KARTE.usb_platten = lambda *_a: [("F:\\", "Spiele" if DE else "Games")]
PC.NEU.fragen = lambda *_a: {"pc": None, "build": None}
ER.Icons.holen = icon
FE.FUSION.karten = lambda pfade=(): [{
    "nr": 2, "bus": 7, "wechsel": True, "name": "SD Card Reader",
    "serie": "", "sektor": 512, "groesse": 128 * 10 ** 9, "laufwerke": [{
        "guid": "x", "wege": ["E:\\"], "name": "SDCARD", "fs": "exFAT",
        "kennung": "aa", "gesamt": 128 * 10 ** 9, "frei": 127 * 10 ** 9,
        "verteilt": False, "windows": False, "platten": [2]}]}]
root, dnd = PC.fenster_bauen()
app = PC.App(root, {"sprache": L, "host": "MiSTer", "neues": True,
                    "sicherung_ordner": "C:\\Dragend-Sicherung" if DE
                    else "C:\\Dragend-Backup"},
             os.path.join(W, "e.json"), dnd)
app.still = True


def warten(bed, sek=6.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if bed():
            return True
        time.sleep(0.01)
    return False


def bild(name, w=None):
    from PIL import Image, ImageGrab
    w = w or root
    w.lift()
    w.attributes("-topmost", True)
    w.focus_force()
    warten(lambda: False, 0.7)
    x, y = w.winfo_rootx(), w.winfo_rooty()
    b = ImageGrab.grab((x, y, x + w.winfo_width(), y + w.winfo_height()),
                       all_screens=True).convert("RGB")
    b = b.resize((BREITE, b.height * BREITE // b.width), Image.LANCZOS)
    b.quantize(200, dither=Image.Dither.NONE).save(os.path.join(
        ZIEL, "pc_%s_%s.png" % (name, L)), optimize=True)
    w.attributes("-topmost", False)
    print("pc_%s_%s.png" % (name, L), flush=True)


def soll(name):
    return not NUR or name in NUR


def ruhe(sek=0.6):
    warten(lambda: False, sek)


root.geometry("1060x720")
ruhe()
app.zeige("karte")
warten(lambda: app.ka_liste)
ruhe()
if soll("karte"):
    bild("karte")
if soll("neu"):
    app.mf_fenster()
    warten(lambda: app.mf["karten"])
    ruhe()
    bild("neu", app.mf["w"])
    app.mf["w"].destroy()
    app.mf = None

KARTEN[:] = [karte("da", 480)]
app.klient, app.mister_build = Klient(), 480
app.systeme = app.klient.systeme()
app.status.configure(text="%s  ·  MiSTer" % app.t["verbunden"],
                     text_color=app.F["gruen"] if hasattr(app, "F")
                     else PC.F["gruen"])
app._systeme_fuellen()
for n, seite in (("sd", "sd"), ("mister", "lw"), ("roms", "rom"),
                 ("cover", "cover"), ("lesen", "lesen"),
                 ("erfolge", "erfolge"), ("town", "town")):
    if not soll(n):
        continue
    if n == "erfolge":
        app.er_zeigen = "alle"
    app.zeige(seite)
    ruhe(1.0)
    if n == "mister":
        app.lw_zaehlen()
        ruhe(1.0)
    if n == "sd":
        app.sd_wahl.set(app._ka_name(KARTEN[0]))
        app.sd_zeigen()
        app.sd_usb.set(list(app.sd_platten)[0])
    if n == "lesen":
        app.le_sys.set("Super Nintendo")
        app._le_system_neu()
        ruhe()
        app.le_baum.selection_set("1")
    if n == "town":
        app.tn_name.set("RetroFan")
    bild(n)
if soll("laden") or soll("uebersicht"):
    # eine erfundene Sammlung, ohne Netz
    import io
    import dragend_pc_laden as LA
    from PIL import Image, ImageDraw
    b = Image.new("RGB", (300, 400), "#7d55b8")
    z = ImageDraw.Draw(b)
    z.polygon([(150, 90), (210, 250), (150, 215), (90, 250)], fill="#f2e6c8")
    z.ellipse((60, 290, 240, 360), fill="#3aa3b0")
    p = io.BytesIO()
    b.save(p, "JPEG")

    class Angebot(object):
        def __init__(self, sk):
            self.fehler = {}
            self.listen = {a: [LA.Eintrag(
                a, n, LA.ENDUNGEN[a][0], sk + "/" + a, g + i * 7000, "", n)
                for i, n in enumerate(TITEL) if (i + len(a)) % 6]
                for a, g in zip(LA.ARTEN, (90000, 30000, 20000, 9000000))}
            self.zuordner = {a: LA.Zuordner(self.listen[a])
                             for a in LA.ARTEN}
    LA.Angebot, LA.holen = Angebot, lambda *_a, **_k: p.getvalue()
    app.mister_build = 499
    app.ld_fenster(spiel=sorted(TITEL)[4])
    warten(lambda: app.ld["plan"])
    app.ld["sys"].set("Super Nintendo")
    app.ld["nur"].deselect()
    app.ld_zeigen()
    app.ld["arten"]["anleitung"].select()
    app._ld_knoepfe()
    ruhe(1.5)
    if soll("laden"):
        bild("laden", app.ld["w"])
    if soll("uebersicht"):
        app.ld_ansicht(app.t["ue_alle"])
        u = app.ld["ue"]
        a = app._ue_art()
        warten(lambda: app.ld["lauf"] is None and not u["liest"] and all(
            a in z["erg"] or z["fehler"] for z in u["zeilen"]), 20)
        app.ue_kreuz([z["sk"] for z in u["zeilen"]][:3], ("cover", "bild"))
        ruhe(1.5)
        bild("uebersicht", app.ld["w"])
    app.ld["w"].destroy()
    ruhe()
if soll("stream"):
    import stream_server as SRV
    from fe.streamer import Streamer
    with open(os.path.join(W, "s.json"), "w") as f:
        f.write('{"show_pad": true, "show_timer": true, "show_tode": true}')
    s = SRV.StreamServer(os.path.join(W, "art"), port=0, host="127.0.0.1",
                         config_path=os.path.join(W, "s.json"))
    s.start()
    st = Streamer(s, os.path.join(W, "z.json"))
    st.spiel, st.titel = "SNES|x", TITEL[6]
    st.tode, st.ms = {"SNES|x": 7}, 1503000
    st.zaehler_zeigen()
    app.klient.host = "127.0.0.1"
    app.st_port = s._httpd.server_address[1]
    app.zeige("stream")
    warten(lambda: app.st_zustand == "da" and app.st_stand)
    ruhe()
    bild("stream")
os._exit(0)
