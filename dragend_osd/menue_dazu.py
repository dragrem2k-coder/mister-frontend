# -*- coding: utf-8 -*-
"""Drei Schalter unter System > Start & Updates, dazu unter System > Bild & Röhre
die Wahl, wo Dragend erscheint, und drei fuers Aussehen. Teil des Testprojekts.

An Dragends Dateien wird nichts geaendert: beim Laden von fe/menu.py wird
system_items() eingepackt und bekommt die Zeilen dazu, und die Taste OK
auf einer davon wird abgefangen, bevor Dragend sie sieht. Geschaltet wird mit
denselben Skripten wie von Hand (Scripts/Dragend_OSD_*.sh).

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import importlib.abc
import importlib.util
import os
import subprocess
import sys

D = "/media/fat/dragend_osd"
SKRIPTE = "/media/fat/Scripts"
INI = "/media/fat/MiSTer.ini"
ARTEN = {"dosd_osd": "Dragend_OSD_Test.sh",
         "dosd_auto": "Dragend_OSD_Autostart.sh",
         "dosd_sofort": "Dragend_OSD_Sofort.sh"}
ROEHRE = "Dragend_OSD_Roehre.sh"
# Dragends eigene Zeile "Menue-Video: HDMI / CRT". Laeuft das Dragend-OSD,
# wird daraus eine Wahl aus dreien (siehe video_waehlen()).
VIDEO = "crtmenu"
VIDEO_ARTEN = ("hdmi", "beide", "crt")
# Vier Schalter direkt darunter, die nur eine leere Datei sind: liegt sie da,
# ist es AUS. Alle gelten sofort.
FEIN, WEICH, BLENDE = "dosd_fein", "dosd_weich", "dosd_blende"
GLEITEN = "dosd_gleiten"
DATEIEN = {FEIN: "crt_320", WEICH: "weich_aus", BLENDE: "blende_aus",
           GLEITEN: "gleiten_aus"}

TEXTE = {
    "de": {
        "dosd_osd": "Dragend-OSD: %s",
        "dosd_auto": "Dragend-OSD beim Einschalten: %s",
        "dosd_sofort": "Original-Menü überspringen: %s",
        "video": "Menü-Video: %s",
        "dosd_fein": "Röhre schärfer (640): %s",
        "dosd_weich": "Cover weich einblenden: %s",
        "dosd_blende": "Röhre blendet weich: %s",
        "dosd_gleiten": "Röhre: Auswahl gleitet: %s",
        "hdmi": "HDMI", "beide": "HDMI + CRT", "crt": "Nur CRT",
        "video_frage": "Wo soll Dragend erscheinen?",
        "video_text": "Nur CRT: MiSTer startet neu",
        "reboot": "Der MiSTer startet neu ...",
        "ini": "MiSTer.ini nicht änderbar",
        "an": "AN", "aus": "AUS",
        "neustart": "Einen Moment, Dragend startet kurz neu ...",
        "auto_an": "Gilt ab dem nächsten Einschalten",
        "auto_aus": "Ab dem nächsten Einschalten Original",
        "fehler": "Umschalten ging nicht: %s",
        "neuer": "%s (MiSTer ist neuer)",
        "neuer_titel": "Dein MiSTer ist neuer",
        "neuer_kurz": "Hauptprogramm %s, im Dragend-OSD %s. Es läuft weiter. "
                      "Neues vom MiSTer fehlt bis zum nächsten Update.",
        "verstanden": "Verstanden"},
    "en": {
        "dosd_osd": "Dragend OSD: %s",
        "dosd_auto": "Dragend OSD at power-on: %s",
        "dosd_sofort": "Skip the original menu: %s",
        "video": "Menu video: %s",
        "dosd_fein": "Sharper CRT (640): %s",
        "dosd_weich": "Fade in covers: %s",
        "dosd_blende": "Soft fades on the CRT: %s",
        "dosd_gleiten": "CRT: selection glides: %s",
        "hdmi": "HDMI", "beide": "HDMI + CRT", "crt": "CRT only",
        "video_frage": "Where should Dragend appear?",
        "video_text": "CRT only: MiSTer restarts",
        "reboot": "The MiSTer restarts ...",
        "ini": "cannot change MiSTer.ini",
        "an": "ON", "aus": "OFF",
        "neustart": "One moment, Dragend restarts ...",
        "auto_an": "Applies from the next power-on",
        "auto_aus": "Original from the next power-on",
        "fehler": "Switching failed: %s",
        "neuer": "%s (MiSTer is newer)",
        "neuer_titel": "Your MiSTer is newer",
        "neuer_kurz": "Main program %s, in the Dragend OSD %s. It keeps "
                      "working. New MiSTer features come with the next "
                      "update.",
        "verstanden": "Understood"},
}
ERKLAERUNG = (
    dict(kinds=("dosd_osd",), titel="Dragend-OSD",
         text="Das MiSTer-Menü im Aussehen von Dragend. AUS bringt das "
              "originale Menü zurück, bis zum nächsten Ausschalten oder "
              "bis du es hier wieder einschaltest. Dragend startet dafür "
              "kurz neu."),
    dict(kinds=("dosd_auto",), titel="Dragend-OSD beim Einschalten",
         text="AN: Der MiSTer startet gleich in Dragend mit dem "
              "Dragend-OSD. Kommt das einmal nicht hoch, startet beim "
              "nächsten Mal von selbst das Original."),
    dict(kinds=("dosd_sofort",), titel="Original-Menü überspringen",
         text="AN: Beim Einschalten erscheint das normale MiSTer-Menü gar "
              "nicht erst, sondern gleich Dragends Logo. Dafür kommt eine "
              "Zeile in die MiSTer.ini (mit Sicherung), AUS nimmt sie "
              "wieder heraus. Klappt ein Start nicht, kommt beim nächsten "
              "Mal von selbst das Original.",
         vorgabe="AUS"),
    dict(kinds=(FEIN,), titel="Röhre schärfer",
         text="Die Röhre zeigt 640 statt 320 Punkte nebeneinander. Cover "
              "werden schärfer, sobald das Bild steht, und schräge Kanten "
              "der Schrift glatter. Aufteilung und Größen bleiben gleich.",
         vorgabe="AN"),
    dict(kinds=(BLENDE,), titel="Röhre blendet weich",
         text="Auf der Röhre geht ein Bild weich in das nächste über. Das "
              "macht der FPGA-Teil, es kostet fast nichts. Beim schnellen "
              "Blättern und beim Halten nicht. Braucht die 640 Punkte.",
         vorgabe="AN"),
    dict(kinds=(GLEITEN,), titel="Röhre: Auswahl gleitet",
         text="Der Balken in der Liste und der Rahmen in Raster, Galerie "
              "und Kachelwand gleiten auf der Röhre zum nächsten Eintrag, "
              "statt zu springen. Beim schnellen Blättern und beim Halten "
              "springt die Auswahl wie bisher.",
         vorgabe="AN"),
    dict(kinds=(WEICH,), titel="Cover weich einblenden",
         text="Das große Cover auf HDMI geht weich in das nächste über, "
              "statt umzuspringen. Beim Halten einer Richtung nicht, und "
              "jede Taste beendet es sofort.",
         vorgabe="AN"),
    dict(kinds=("crtmenu",), titel="Menü-Video",
         text="Wo Dragend erscheint. HDMI: nur dort. HDMI + CRT: auf beiden "
              "zugleich, auf der Röhre am analogen Ausgang in eigener "
              "Auflösung, das kostet etwas Tempo. Nur CRT: ganz auf 320x240 "
              "für die Röhre, der MiSTer startet dafür neu.",
         vorgabe="HDMI"),
)
# Dieselben auf Englisch (Beta 1), fuer fe/system_texte_en.py
ERKLAERUNG_EN = (
    dict(kinds=("dosd_osd",), titel="Dragend OSD",
         text="The MiSTer menu in the look of Dragend. OFF brings back the "
              "original menu, until the next power-off or until you switch "
              "it on here again. Dragend restarts for this."),
    dict(kinds=("dosd_auto",), titel="Dragend OSD at power-on",
         text="ON: the MiSTer starts right into Dragend with the Dragend "
              "OSD. If that fails once, the original starts by itself the "
              "next time."),
    dict(kinds=("dosd_sofort",), titel="Skip the original menu",
         text="ON: at power-on the normal MiSTer menu does not appear at "
              "all, you see Dragend's logo right away. This adds a line to "
              "MiSTer.ini (with a backup), OFF takes it out again. If a "
              "start fails, the original comes back by itself the next "
              "time.",
         vorgabe="OFF"),
    dict(kinds=(FEIN,), titel="Sharper CRT",
         text="The CRT shows 640 instead of 320 pixels per line. Covers get "
              "sharper as soon as the picture rests, and slanted edges of "
              "the text are smoother. Layout and sizes stay the same.",
         vorgabe="ON"),
    dict(kinds=(BLENDE,), titel="Soft fades on the CRT",
         text="On the CRT one picture fades softly into the next. The FPGA "
              "does this, it costs next to nothing. Not while scrolling "
              "fast or holding a direction. Needs the 640 pixels.",
         vorgabe="ON"),
    dict(kinds=(GLEITEN,), titel="CRT: selection glides",
         text="The bar in the list and the frame in grid, gallery and tile "
              "wall glide to the next entry on the CRT instead of jumping. "
              "While scrolling fast or holding a direction the selection "
              "jumps as before.",
         vorgabe="ON"),
    dict(kinds=(WEICH,), titel="Fade in covers",
         text="The big cover on HDMI fades softly into the next one instead "
              "of jumping. Not while you hold a direction, and any button "
              "ends it at once.",
         vorgabe="ON"),
    dict(kinds=("crtmenu",), titel="Menu video",
         text="Where Dragend appears. HDMI: only there. HDMI + CRT: on both "
              "at once, on the CRT at the analogue output in its own "
              "resolution, which costs a little speed. CRT only: everything "
              "in 320x240 for the CRT, the MiSTer restarts for this.",
         vorgabe="HDMI"),
)


def protokoll(text):
    try:
        import zweitbild
        zweitbild.protokoll(text)
    except Exception:                                    # noqa: BLE001
        pass


def osd_laeuft():
    """Laeuft das Hauptprogramm aus unserem Ordner?"""
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                if os.readlink("/proc/%s/exe" % d).startswith(D + "/MiSTer"):
                    return True
            except OSError:
                pass
    return False


def ini_gesetzt():
    try:
        with open(INI, "rb") as f:
            return b"\nmain=dragend_osd/start/MiSTer" in f.read()
    except OSError:
        return False


_osd = [None]


def stand(art):
    if art in DATEIEN:
        return not os.path.exists(os.path.join(D, DATEIEN[art]))
    if art == "dosd_auto":
        return os.path.exists(D + "/autostart")
    if art == "dosd_sofort":
        return ini_gesetzt()
    if _osd[0] is None:
        _osd[0] = osd_laeuft()      # aendert sich nur mit einem Neustart
    return _osd[0]


def t(name):
    try:
        import fe.translations as TR
        sprache = TR.current_lang()
    except Exception:                                    # noqa: BLE001
        sprache = "de"
    return TEXTE.get(sprache, TEXTE["en"])[name]


def video_stand():
    import fe.settings as S
    if S.crt_menu_active():
        return "crt"
    return "beide" if os.path.exists(D + "/crt_an") else "hdmi"


def video_geht():
    """"Beides" braucht das eigene Hauptprogramm und die eigene menu.rbf."""
    return stand("dosd_osd") and os.path.exists(D + "/menu.rbf") \
        and os.path.exists(os.path.join(SKRIPTE, ROEHRE))


def aussehen():
    """Welche der vier Zeilen gerade etwas bewirken"""
    raus = []
    if video_geht() and video_stand() == "beide":
        raus.append(FEIN)
        if stand(FEIN) and getattr(
                sys.modules.get("einblenden"), "EINER", None) is not None:
            raus.append(BLENDE)
        raus.append(GLEITEN)
    if video_stand() != "crt" and getattr(
            sys.modules.get("weich"), "EINER", None) is not None:
        raus.append(WEICH)
    return [(t(a) % t("an" if stand(a) else "aus"), a, None) for a in raus]


def zeilen():
    raus = []
    for art, datei in ARTEN.items():
        if os.path.exists(os.path.join(SKRIPTE, datei)):
            name = t(art) % t("an" if stand(art) else "aus")
            if art == "dosd_osd" and neuer():
                name = t("neuer") % name
            raus.append((name, art, None))
    return raus


# IST DAS HAUPTPROGRAMM DES MISTER NEUER? (Beta 1)
#
# Update All ersetzt /media/fat/MiSTer, unseres nicht: das kommt nur mit einem
# neuen Dragend. Solange fehlen hier die Neuerungen des MiSTer. Das steht an
# der Zeile "Dragend-OSD", und einmal je Fassung sagt Dragend es von sich aus.
# Verglichen wird in fe/osd_paket.py, gelesen nur nach einer Aenderung.
GEZEIGT = D + "/original_gezeigt"
_neuer = [None]


def neuer():
    """-> (unsere, seine) Fassung oder ()"""
    if _neuer[0] is None:
        try:
            import fe.osd_paket as P
            _neuer[0] = P.original_neuer(P.Ort(os.path.dirname(D))) or ()
        except Exception as e:                           # noqa: BLE001
            protokoll("Fassungen vergleichen: %r" % e)
            _neuer[0] = ()
    return _neuer[0]


_gefragt = [False]


def hinweis_faellig():
    if _gefragt[0]:
        return False
    # Bench und Vorfuehrung druecken ihre Tasten selbst
    if not stand("dosd_osd") or "bench_beide" in sys.modules             or any(a.startswith("--") for a in sys.argv[1:]):
        _gefragt[0] = True
        return False
    paar = neuer()
    schon = None
    try:
        with open(GEZEIGT) as f:
            schon = f.read().strip()
    except OSError:
        pass
    if not paar or schon == paar[1]:
        _gefragt[0] = True
        return False
    return True


def hinweis(fe):
    """Ein Fenster mit einem Knopf, je Fassung des MiSTer einmal."""
    import fe.osd_paket as P
    import fe.translations as TR
    paar = neuer()
    _gefragt[0] = True
    try:
        with open(GEZEIGT, "w") as f:
            f.write(paar[1])
    except OSError:
        pass
    protokoll("Hinweis: das Hauptprogramm des MiSTer ist neuer (%s)" % paar[1])
    lang = TR.current_lang()
    fe._wizard_choice(
        t("neuer_titel"), [t("verstanden")], hint_key="choice_hint_plain",
        lines=[t("neuer_kurz") % (P.datum(paar[1], lang),
                                  P.datum(paar[0], lang))])
    fe._force_full_redraw = True
    fe.draw()


def einfuegen(knoten):
    """Unsere Zeilen an ihren Platz, und die Zeile "Menue-Video" neu
    beschriftet. Wohin sie gehoeren, steht seit Build 468 bei Dragend
    (fe/menue_ordnung.py)."""
    import fe.translations as TR
    try:
        import fe.menue_ordnung as O
    except ImportError:
        return einfuegen_467(knoten, TR)
    neu = zeilen() + aussehen()
    if video_geht():
        neu.append((t("video") % t(video_stand()), VIDEO, None))
    O.einordnen(knoten, neu, TR.t)


def einfuegen_467(knoten, TR):
    """Mit einem zurueckgeholten Dragend vor 468: vorn in "Optionen"."""
    geht = video_geht()
    for ordner in knoten.get("folders", {}).values():
        alt = [e for e in ordner.get("items", ()) if e[1] not in DATEIEN]
        for i, e in enumerate(alt):
            if e[1] == VIDEO:
                if geht:
                    alt[i] = (t("video") % t(video_stand()),) + tuple(e[1:])
                ordner["items"] = alt[:i + 1] + aussehen() + alt[i + 1:]
                break
    ordner = knoten.get("folders", {}).get(TR.t("sys_group_behavior"))
    if ordner is None:
        return
    alt = [e for e in ordner.get("items", ()) if e[1] not in ARTEN]
    ordner["items"] = zeilen() + alt


def menue_anpassen(modul):
    echt = modul.system_items

    def system_items(*a, **k):
        knoten = echt(*a, **k)
        try:
            einfuegen(knoten)
        except Exception as e:                           # noqa: BLE001
            protokoll("Schalter im Menue: %r" % e)
        return knoten
    system_items.__doc__ = echt.__doc__
    modul.system_items = system_items


class Beobachter(importlib.abc.MetaPathFinder):
    """Meldet sich genau einmal: wenn Dragend fe/menu.py laedt."""

    def find_spec(self, name, pfad=None, ziel=None):
        if name != "fe.menu":
            return None
        sys.meta_path.remove(self)
        spec = importlib.util.find_spec(name)
        if spec is None or spec.loader is None:
            return spec
        echt = spec.loader.exec_module

        def exec_module(modul):
            echt(modul)
            try:
                menue_anpassen(modul)
            except Exception as e:                       # noqa: BLE001
                protokoll("Schalter im Menue gehen nicht: %r" % e)
        spec.loader.exec_module = exec_module
        return spec


def frei(fe):
    """Weder Attract-Modus noch ein Fenster davor?"""
    return not (fe.attract_mode or fe.confirm_quit or fe.confirm_update
                or fe._overlay_active())


def gewaehlt(fe):
    """Steht die Auswahl auf einer unserer Zeilen? -> Art oder None"""
    if fe.page != 1 or not frei(fe):
        return None
    items = fe._display_items()
    if not 0 <= fe.item_i < len(items):
        return None
    art = items[fe.item_i][1]
    if art == VIDEO:
        return art if video_geht() else None
    return art if art in ARTEN or art in DATEIEN else None


def skript(datei):
    """-> None oder die Meldung, warum es nicht ging"""
    try:
        r = subprocess.run(
            ["bash", os.path.join(SKRIPTE, datei)], timeout=30,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, env=dict(os.environ, DOSD_STILL="1"))
        if r.returncode:
            return t("fehler") % (r.stdout.decode(
                "utf-8", "replace").strip().splitlines() or ["?"])[-1][:80]
    except (OSError, subprocess.SubprocessError) as e:
        return t("fehler") % str(e)[:80]
    return None


def crt_datei(an):
    """Das zweite Bild fuer den naechsten Start vormerken."""
    if an:
        open(D + "/crt_an", "w").close()
    elif os.path.exists(D + "/crt_an"):
        os.remove(D + "/crt_an")


def neu_starten():
    os.system("sync; reboot")
    # Bis der MiSTer ausgeht, nichts mehr annehmen
    __import__("time").sleep(60)


def video_waehlen(fe, zweit=None):
    """HDMI, beides oder nur CRT.

    HDMI <-> beides ist nur die Datei crt_an, Dragend startet dafuer kurz neu.
    "Nur CRT" ist Dragends eigener CRT-Modus (der Block in der MiSTer.ini,
    geschrieben von Dragend selbst, samt der Rueckfrage nach dem Neustart).
    Beides zugleich vertraegt sich nicht: dort liegt der analoge Ausgang am
    Bild von HDMI. Deshalb geht immer nur eins von dreien."""
    import fe.settings as S
    alt = video_stand()
    w = fe._wizard_choice(
        t("video_frage"), [t(a) for a in VIDEO_ARTEN],
        initial=VIDEO_ARTEN.index(alt), hint_key="choice_hint_plain",
        lines=[t("video_text")])
    neu = alt if w is None else VIDEO_ARTEN[w]
    meldung = None
    if neu != alt:
        protokoll("Menue-Video: %s -> %s" % (alt, neu))
        hatte = os.path.exists(D + "/crt_an")
        if "crt" in (alt, neu):
            try:
                crt_datei(neu == "beide")
                an = S.toggle_crt_menu()
            except OSError as e:
                an, meldung = None, t("fehler") % str(e)[:80]
            if an is None or an != (neu == "crt"):
                try:
                    crt_datei(hatte)
                except OSError:
                    pass
                meldung = meldung or t("fehler") % t("ini")
            else:
                if an:
                    S.mark_crt_pending_confirm()
                else:
                    S.clear_crt_pending_confirm()
                fe.draw(t("reboot"), prominent=True)
                neu_starten()
                return
        else:
            fe._force_full_redraw = True
            fe.draw(t("neustart"), prominent=True)
            meldung = skript(ROEHRE)
            if not meldung:
                return
            fe._prominent_message = None    # sonst verdeckt sie die Meldung
        protokoll("Menue-Video: %s" % meldung)
    fe._refresh_system_category()
    if zweit is not None:
        zweit.zw_neu = True
    fe._force_full_redraw = True
    fe.draw(meldung) if meldung else fe.draw()


def umlegen(fe, art, zweit=None):
    """Roehre schaerfer, Cover weich: Datei anlegen oder weg, gilt sofort."""
    datei, meldung = os.path.join(D, DATEIEN[art]), None
    fe._last_input_time = __import__("time").monotonic()
    try:
        if os.path.exists(datei):
            os.remove(datei)
        else:
            open(datei, "w").close()
    except OSError as e:
        meldung = t("fehler") % str(e)[:80]
    an = stand(art)
    protokoll("Schalter %s: %s" % (art, "an" if an else "aus"))
    if art == FEIN and zweit is not None:
        zweit.halb = an and zweit.kann_halb
    if art == BLENDE:
        blende = getattr(zweit, "blende", None)
        if blende is not None:
            blende.an = an
    if art == WEICH:
        einer = getattr(sys.modules.get("weich"), "EINER", None)
        if einer is not None:
            einer.schalten(an)
    fe._refresh_system_category()
    if zweit is not None:
        zweit.zw_neu = True
    fe._force_full_redraw = True
    fe.draw(meldung) if meldung else fe.draw()


def schalten(fe, art, zweit=None):
    """Das Skript ausfuehren und zeigen, was herauskam."""
    neustart = art == "dosd_osd"
    fe._last_input_time = __import__("time").monotonic()
    if neustart:
        fe.draw(t("neustart"), prominent=True)
    meldung = skript(ARTEN[art])
    protokoll("Schalter %s: %s%s" % (art, "an" if stand(art) else "aus",
                                     ", " + meldung if meldung else ""))
    if neustart and not meldung:
        return
    if neustart:
        fe._prominent_message = None
    fe._refresh_system_category()
    if zweit is not None:
        zweit.zw_neu = True         # die Beschriftung ist neu
    fe._force_full_redraw = True
    if meldung is None and art in ("dosd_auto", "dosd_sofort"):
        meldung = t("auto_an" if stand(art) or art == "dosd_sofort"
                    else "auto_aus")
    fe.draw(meldung) if meldung else fe.draw()


def taste_abfangen(klasse, zweit_holen=lambda: None):
    echt = klasse.read_action
    dabei = [False]                 # die Wahl selbst wartet auch auf OK

    def read_action(inp, *a, **k):
        akt = echt(inp, *a, **k)
        if dabei[0] or not akt or (akt != "ok" and _gefragt[0]):
            return akt
        f = sys._getframe(1)
        for _ in range(3):
            if f is None:
                return akt
            if f.f_code.co_name == "next_action":
                break
            f = f.f_back
        else:
            return akt
        fe = f.f_locals.get("self")
        try:
            if not _gefragt[0] and frei(fe) and hinweis_faellig():
                dabei[0] = True
                try:
                    hinweis(fe)
                finally:
                    dabei[0] = False
                return None
        except Exception as e:                           # noqa: BLE001
            _gefragt[0] = True
            protokoll("Hinweis: %r" % e)
        if akt != "ok":
            return akt
        try:
            art = gewaehlt(fe)
        except Exception:                                # noqa: BLE001
            art = None
        if art is None:
            return akt
        dabei[0] = True
        try:
            if art == VIDEO:
                video_waehlen(fe, zweit_holen())
            elif art in DATEIEN:
                umlegen(fe, art, zweit_holen())
            else:
                schalten(fe, art, zweit_holen())
        except Exception as e:                           # noqa: BLE001
            protokoll("Schalter %s: %r" % (art, e))
        finally:
            dabei[0] = False
        return None
    klasse.read_action = read_action


class NachLaden(importlib.abc.MetaPathFinder):
    """Dasselbe fuer fe/system_texte.py: "Was macht das?" im Kontextmenue.
    Auf Englisch fragt Dragend fe/system_texte_en.py (seit Build 462)."""

    def __init__(self, modul="fe.system_texte", texte=ERKLAERUNG):
        self.modul, self.texte = modul, texte

    def find_spec(self, name, pfad=None, ziel=None):
        if name != self.modul:
            return None
        sys.meta_path.remove(self)
        spec = importlib.util.find_spec(name)
        if spec is None or spec.loader is None:
            return spec
        echt = spec.loader.exec_module

        def exec_module(modul):
            echt(modul)
            try:
                alt = modul.erklaerung_zu
                eigene = {k: ("Dragend-OSD", e) for e in self.texte
                          for k in e["kinds"]}
                modul.erklaerung_zu = lambda kind: (
                    None if kind == VIDEO and not video_geht()
                    else eigene.get(kind)) or alt(kind)
            except Exception as e:                       # noqa: BLE001
                protokoll("Erklaerungen: %r" % e)
        spec.loader.exec_module = exec_module
        return spec


def start():
    sys.meta_path.insert(0, Beobachter())
    sys.meta_path.insert(0, NachLaden())
    sys.meta_path.insert(0, NachLaden("fe.system_texte_en", ERKLAERUNG_EN))
