#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - das Zusatzprogramm fuer den PC (Build 391).

Was die "Verwaltung im Browser" kann, als eigenes Programm - und dazu,
was ein Programm besser kann als eine Webseite:

  * Miniaturen: den Auftrag am MiSTer erstellen lassen und auf allen
    Kernen dieses Rechners rechnen (bitgenau wie der MiSTer bei PNG und
    .art), hochladen. Fortschritt auch in der Taskleiste.
  * Cover: einen ganzen Bilder-Ordner (mit Unterordnern) draufziehen -
    zugeordnet ueber den Dateinamen -, die gewaehlten hochladen; fehlende
    am MiSTer laden lassen.
  * ROMs: Dateien oder ganze Ordner (Unterordner bleiben erhalten) in
    ein System laden.
  * Statistik.
  * Den MiSTer im Heimnetz von selbst finden.
  * Schliessen waehrend eines Laufs: auf Wunsch minimiert weiterrechnen;
    am Ende blinkt das Fenster in der Taskleiste.

Verbindung: die Verwaltung im Browser des Frontends (am MiSTer unter
System -> Wartung einschalten), Port 8090, PIN auf Wunsch. Kein SSH,
kein Root-Passwort.

Starten:  python3 dragend_pc.py      (Python 3.8+, Pillow; tkinterdnd2
                                      fuer Ziehen und Ablegen, optional)
EXE:      bauen_pc.bat - oder fertig unter GitHub "Releases".
"""
import json
import locale
import multiprocessing
import os
import queue
import sys
import threading
import time

HIER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402

VERSION = "1.0"
TITEL = "Dragend PC"

TEXTE = {
    "de": {
        "mister": "MiSTer:", "suchen": "Suchen", "verbinden": "Verbinden",
        "verbunden": "● verbunden", "getrennt": "○ nicht verbunden",
        "sucht": "sucht … %d/%d", "keiner": "Kein MiSTer gefunden.\n\n"
        "Ist am MiSTer die Verwaltung eingeschaltet?\nSystem → Wartung → "
        "Verwaltung im Browser",
        "mehrere": "Mehrere gefunden – welcher?", "pin_titel": "PIN",
        "pin_text": "PIN eingeben (steht am Fernseher unter System → "
        "Wartung → Browser-PIN):", "pin_merken": "PIN merken",
        "gesperrt": "Zu viele falsche PINs – bitte eine Minute warten.",
        "nicht_erreichbar": "Der MiSTer antwortet nicht.\n\n%s\n\nIst die "
        "Verwaltung eingeschaltet (System → Wartung → Verwaltung im "
        "Browser)?",
        "t_mini": "Miniaturen", "t_cover": "Cover", "t_rom": "ROMs",
        "t_stat": "Statistik",
        "mi_text": "Rechnet die Miniaturen auf diesem PC – auf allen "
        "Kernen – und legt sie auf dem MiSTer ab. Anhalten verliert nichts.",
        "mi_auftrag": "Auftrag am MiSTer erstellen", "start": "Start",
        "anhalten": "Anhalten", "mi_kein": "Noch kein Auftrag.",
        "mi_wartet": "Das Frontend stellt den Auftrag zusammen … (am "
        "Fernseher zu sehen)", "mi_stand": "Auftrag vom %s: %s Miniaturen "
        "aus %s Covern – %s, %s.", "weich": "weich verkleinert",
        "scharf": "scharf verkleinert", "mi_passt_nicht": "Der Auftrag "
        "stammt von einer anderen Frontend-Fassung – bitte neu erstellen.",
        "mi_lauf": "%s von %s Covern · %s neu · %s lagen schon · %s Fehler "
        "· %.1f/s", "rest": " · noch etwa %s",
        "mi_fertig": "Fertig: %s Miniaturen neu abgelegt.",
        "mi_angehalten": "Angehalten: %s Miniaturen neu abgelegt.",
        "mi_nichts": "Im Auftrag fehlt nichts mehr.",
        "system": "System:", "cv_stand": "%s von %s Spielen haben ein "
        "Cover, %s fehlen.", "boxart": "Fehlende am MiSTer laden",
        "boxart_keins": "(für dieses System gibt es keinen Boxart-Download)",
        "boxart_laeuft": "Boxart-Download läuft …", "boxart_fertig":
        "Boxart-Download beendet.", "ablage_cover": "Bilder oder Ordner "
        "hierher ziehen", "ablage_rom": "Dateien oder Ordner hierher ziehen",
        "ohne_dnd": "(Ziehen und Ablegen braucht tkinterdnd2 – die Knöpfe "
        "gehen immer)", "ordner_waehlen": "Ordner wählen …",
        "dateien_waehlen": "Dateien wählen …", "c_bild": "Bild",
        "c_spiel": "Spiel", "c_treffer": "Treffer", "genau": "genau",
        "aehnlich": "ähnlich", "kein_treffer": "kein Treffer",
        "doppelt": "doppelt", "auswahl_hoch": "Ausgewählte hochladen",
        "cv_vorschlag": "%s Bilder: %s genau, %s ähnlich, %s ohne Treffer "
        "(Haken per Klick).", "cv_lauf": "%s von %s hochgeladen, %s Fehler",
        "ziel": "Ziel:", "unterordner": "Unterordner:", "ersetzen":
        "Vorhandene ersetzen (die alte Datei kommt in den Papierkorb)",
        "rom_auswahl": "%s Dateien (%s) – %s passen nicht zum System.",
        "hochladen": "Hochladen", "rom_lauf": "%s von %s · %s neu · %s "
        "schon da · %s Fehler · %s", "aktualisieren": "Aktualisieren",
        "st_zeit": "Spielzeit gesamt", "st_starts": "Starts",
        "st_spiele": "Spiele gespielt", "st_systeme": "Systeme",
        "st_top_zeit": "Am längsten gespielt", "st_top_starts":
        "Am häufigsten gestartet", "st_je_system": "Spielzeit je System",
        "zu_titel": "Läuft noch", "zu_frage": "Es läuft noch etwas.\n\n"
        "Ja: minimiert weiterrechnen (das Fenster blinkt am Ende).\nNein: "
        "anhalten und beenden.", "fertig_titel": "Fertig",
        "fehler": "Fehler", "erst_verbinden": "Bitte zuerst verbinden.",
        "laeuft_schon": "Es läuft schon etwas – bitte warten oder "
        "anhalten.",
    },
    "en": {
        "mister": "MiSTer:", "suchen": "Search", "verbinden": "Connect",
        "verbunden": "● connected", "getrennt": "○ not connected",
        "sucht": "searching … %d/%d", "keiner": "No MiSTer found.\n\n"
        "Is the browser management switched on at the MiSTer?\nSystem → "
        "Maintenance → Browser management",
        "mehrere": "Several found – which one?", "pin_titel": "PIN",
        "pin_text": "Enter the PIN (shown on the TV under System → "
        "Maintenance → Browser PIN):", "pin_merken": "Remember PIN",
        "gesperrt": "Too many wrong PINs – please wait a minute.",
        "nicht_erreichbar": "The MiSTer does not answer.\n\n%s\n\nIs the "
        "browser management switched on (System → Maintenance → Browser "
        "management)?",
        "t_mini": "Thumbnails", "t_cover": "Covers", "t_rom": "ROMs",
        "t_stat": "Statistics",
        "mi_text": "Computes the thumbnails on this PC – on all cores – and "
        "stores them on the MiSTer. Stopping loses nothing.",
        "mi_auftrag": "Create job on the MiSTer", "start": "Start",
        "anhalten": "Stop", "mi_kein": "No job yet.",
        "mi_wartet": "The frontend is collecting the job … (visible on the "
        "TV)", "mi_stand": "Job from %s: %s thumbnails from %s covers – %s, "
        "%s.", "weich": "smooth scaling", "scharf": "sharp scaling",
        "mi_passt_nicht": "The job comes from a different frontend version "
        "– please create it again.",
        "mi_lauf": "%s of %s covers · %s new · %s already there · %s errors "
        "· %.1f/s", "rest": " · about %s left",
        "mi_fertig": "Done: %s thumbnails stored.",
        "mi_angehalten": "Stopped: %s thumbnails stored.",
        "mi_nichts": "Nothing is missing in the job any more.",
        "system": "System:", "cv_stand": "%s of %s games have a cover, %s "
        "missing.", "boxart": "Fetch missing on the MiSTer",
        "boxart_keins": "(there is no box art download for this system)",
        "boxart_laeuft": "Box art download running …", "boxart_fertig":
        "Box art download finished.", "ablage_cover": "Drop images or "
        "folders here", "ablage_rom": "Drop files or folders here",
        "ohne_dnd": "(drag and drop needs tkinterdnd2 – the buttons always "
        "work)", "ordner_waehlen": "Choose folder …",
        "dateien_waehlen": "Choose files …", "c_bild": "Image",
        "c_spiel": "Game", "c_treffer": "Match", "genau": "exact",
        "aehnlich": "similar", "kein_treffer": "no match",
        "doppelt": "duplicate", "auswahl_hoch": "Upload selected",
        "cv_vorschlag": "%s images: %s exact, %s similar, %s without match "
        "(click to tick).", "cv_lauf": "%s of %s uploaded, %s errors",
        "ziel": "Target:", "unterordner": "Sub-folder:", "ersetzen":
        "Replace existing (the old file goes to the trash)",
        "rom_auswahl": "%s files (%s) – %s do not match the system.",
        "hochladen": "Upload", "rom_lauf": "%s of %s · %s new · %s already "
        "there · %s errors · %s", "aktualisieren": "Refresh",
        "st_zeit": "Total play time", "st_starts": "Starts",
        "st_spiele": "Games played", "st_systeme": "Systems",
        "st_top_zeit": "Played longest", "st_top_starts":
        "Started most often", "st_je_system": "Play time per system",
        "zu_titel": "Still running", "zu_frage": "Something is still "
        "running.\n\nYes: keep computing minimised (the window flashes at "
        "the end).\nNo: stop and quit.", "fertig_titel": "Done",
        "fehler": "Error", "erst_verbinden": "Please connect first.",
        "laeuft_schon": "Something is running already – please wait or "
        "stop it.",
    },
}


# ------------------------------------------------------- Einstellungen
def einstellungen_pfad():
    if sys.platform == "win32":
        basis = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(basis, "Dragend-PC", "einstellungen.json")
    basis = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config")
    return os.path.join(basis, "dragend-pc", "einstellungen.json")


def einstellungen_lesen(pfad=None):
    try:
        with open(pfad or einstellungen_pfad(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def einstellungen_schreiben(d, pfad=None):
    pfad = pfad or einstellungen_pfad()
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(tmp, pfad)
    except OSError:
        pass


def sprache_vorgabe():
    try:
        loc = (locale.getlocale()[0] or os.environ.get("LANG") or "")
    except ValueError:
        loc = ""
    return "de" if loc.lower().startswith("de") else "en"


def dauer(sek):
    sek = int(round(sek))
    if sek >= 3600:
        return "%d h %d min" % (sek // 3600, (sek % 3600) // 60)
    if sek >= 60:
        return "%d min" % round(sek / 60.0)
    return "%d s" % sek


def groesse(n):
    for e in ("B", "KB", "MB", "GB"):
        if n < 1024 or e == "GB":
            return ("%d %s" % (n, e)) if e == "B" else ("%.1f %s" % (n, e))
        n /= 1024.0


def fortschritt_text(art, st, t):
    """Die Zeile unter dem Balken - ohne tkinter, damit pruefbar."""
    if art == "mini":
        erledigt = st.get("cover", 0) + st.get("weg", 0)
        sek = max(0.001, time.time() - (st.get("t0") or time.time()))
        txt = t["mi_lauf"] % (erledigt, st.get("cover_gesamt", 0),
                              st.get("neu", 0), st.get("da", 0),
                              st.get("fehler", 0), st.get("mini", 0) / sek)
        if st.get("cover", 0) >= 5 and erledigt < st.get("cover_gesamt", 0):
            rest = (st["cover_gesamt"] - erledigt) * sek / st["cover"]
            txt += t["rest"] % dauer(rest)
        return txt, erledigt, st.get("cover_gesamt", 0)
    if art == "cover":
        return (t["cv_lauf"] % (st.get("fertig", 0), st.get("gesamt", 0),
                                st.get("fehler", 0)),
                st.get("fertig", 0), st.get("gesamt", 0))
    txt = t["rom_lauf"] % (st.get("fertig", 0), st.get("gesamt", 0),
                           st.get("neu", 0), st.get("vorhanden", 0),
                           st.get("fehler", 0), st.get("aktuell", ""))
    return txt, st.get("bytes_fertig", 0), st.get("bytes_gesamt", 0)


# ------------------------------------------------------ nur Windows
class Taskleiste(object):
    """Fortschritt im Taskleisten-Symbol (ITaskbarList3) und Blinken.
    Ausserhalb von Windows - oder wenn irgendetwas nicht klappt - tut
    sie still nichts: ein Komfort darf das Programm nie stoeren."""

    def __init__(self, hwnd):
        self.ok = False
        self.hwnd = hwnd
        if sys.platform != "win32" or not hwnd:
            return
        try:
            import ctypes
            from ctypes import wintypes
            ole32 = ctypes.windll.ole32
            ole32.CoInitialize(None)

            class GUID(ctypes.Structure):
                _fields_ = [("a", ctypes.c_ulong), ("b", ctypes.c_ushort),
                            ("c", ctypes.c_ushort),
                            ("d", ctypes.c_ubyte * 8)]

            def guid(s):
                g = GUID()
                ole32.CLSIDFromString(ctypes.c_wchar_p(s), ctypes.byref(g))
                return g
            clsid = guid("{56FDF344-FD6D-11d0-958A-006097C9A090}")
            iid = guid("{ea1afb91-9e28-4b86-90e9-9e9f8a5eefaf}")
            p = ctypes.c_void_p()
            if ole32.CoCreateInstance(ctypes.byref(clsid), None, 1,
                                      ctypes.byref(iid),
                                      ctypes.byref(p)) != 0 or not p:
                return
            vt = ctypes.cast(ctypes.cast(p, ctypes.POINTER(
                ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))

            def methode(i, *typen):
                return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                          *typen)(vt[i])
            methode(3)(p)                                # HrInit
            self._wert = methode(9, wintypes.HWND, ctypes.c_ulonglong,
                                 ctypes.c_ulonglong)     # SetProgressValue
            self._art = methode(10, wintypes.HWND, ctypes.c_int)
            self._p = p
            self._ctypes = ctypes
            self.ok = True
        except Exception:                                # noqa: BLE001
            self.ok = False

    def wert(self, n, gesamt):
        if self.ok:
            try:
                self._art(self._p, self.hwnd, 2)         # TBPF_NORMAL
                self._wert(self._p, self.hwnd, max(0, int(n)),
                           max(1, int(gesamt)))
            except Exception:                            # noqa: BLE001
                pass

    def aus(self):
        if self.ok:
            try:
                self._art(self._p, self.hwnd, 0)         # TBPF_NOPROGRESS
            except Exception:                            # noqa: BLE001
                pass

    def blinken(self):
        if sys.platform != "win32" or not self.hwnd:
            return
        try:
            import ctypes
            from ctypes import wintypes

            class FLASHWINFO(ctypes.Structure):
                _fields_ = [("cbSize", wintypes.UINT),
                            ("hwnd", wintypes.HWND),
                            ("dwFlags", wintypes.DWORD),
                            ("uCount", wintypes.UINT),
                            ("dwTimeout", wintypes.DWORD)]
            fi = FLASHWINFO(ctypes.sizeof(FLASHWINFO), self.hwnd,
                            3 | 12, 0, 0)    # ALLES, bis nach vorne geholt
            ctypes.windll.user32.FlashWindowEx(ctypes.byref(fi))
        except Exception:                                # noqa: BLE001
            pass


# ------------------------------------------------------------ Oberflaeche
class App(object):
    TAKT_MS = 250

    def __init__(self, root, einst=None, einst_pfad=None, dnd=False):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk = tk, ttk
        self.root = root
        self.einst_pfad = einst_pfad
        self.einst = einst if einst is not None else einstellungen_lesen(
            einst_pfad)
        self.sprache = self.einst.get("sprache") or sprache_vorgabe()
        self.t = TEXTE.get(self.sprache, TEXTE["de"])
        self.dnd = dnd
        self.klient = None
        self.systeme = []
        self.lauf = None
        self.lauf_art = None
        self._post = queue.Queue()
        self._mini_poll = None
        self._boxart_poll = None
        self.cover_zeilen = []
        self.rom_liste = []
        self.taskleiste = None
        root.title(TITEL)
        root.minsize(720, 520)
        self._bauen()
        root.protocol("WM_DELETE_WINDOW", self.schliessen)
        root.after(100, self._pumpe)
        root.after(self.TAKT_MS, self._takt)

    # ---------------------------------------------------- Hilfsmittel
    def hintergrund(self, arbeit, fertig=None, fehler=None):
        """arbeit() in einem Faden; fertig(ergebnis)/fehler(ausnahme)
        danach im Faden der Oberflaeche."""
        def lauf():
            try:
                erg = arbeit()
            except Exception as e:                       # noqa: BLE001
                self._post.put((fehler or self._fehler_zeigen, e))
                return
            if fertig:
                self._post.put((fertig, erg))
        threading.Thread(target=lauf, daemon=True).start()

    def _pumpe(self):
        try:
            while True:
                fn, arg = self._post.get_nowait()
                try:
                    fn(arg)
                except Exception as e:                   # noqa: BLE001
                    self._fehler_zeigen(e)
        except queue.Empty:
            pass
        self.root.after(100, self._pumpe)

    def _fehler_zeigen(self, e):
        from tkinter import messagebox
        if isinstance(e, NETZ.PinNoetig):
            self.pin_fragen(lambda: None)
            return
        if isinstance(e, NETZ.Gesperrt):
            messagebox.showerror(TITEL, self.t["gesperrt"])
            return
        messagebox.showerror(TITEL, "%s: %s" % (self.t["fehler"], e))

    def _ablage(self, eltern, text_key, ziel_fn):
        """Ein Feld zum Ablegen - mit tkinterdnd2, sonst nur Hinweis."""
        tk = self.tk
        f = tk.Label(eltern, text=self.t[text_key], relief="groove", bd=2,
                     height=3, fg="#666")
        if self.dnd:
            try:
                from tkinterdnd2 import DND_FILES
                f.drop_target_register(DND_FILES)
                f.dnd_bind("<<Drop>>", lambda e: (ziel_fn(
                    list(self.root.tk.splitlist(e.data))), e.action)[1])
            except Exception:                            # noqa: BLE001
                f.configure(text=self.t[text_key] + "\n" + self.t["ohne_dnd"])
        else:
            f.configure(text=self.t[text_key] + "\n" + self.t["ohne_dnd"])
        return f

    # --------------------------------------------------------- Aufbau
    def _bauen(self):
        tk, ttk, t = self.tk, self.ttk, self.t
        oben = ttk.Frame(self.root, padding=8)
        oben.pack(fill="x")
        ttk.Label(oben, text=t["mister"]).pack(side="left")
        self.host = tk.StringVar(value=self.einst.get("host") or "MiSTer")
        ttk.Entry(oben, textvariable=self.host, width=22).pack(
            side="left", padx=4)
        self.k_suchen = ttk.Button(oben, text=t["suchen"],
                                   command=self.suchen)
        self.k_suchen.pack(side="left")
        ttk.Button(oben, text=t["verbinden"],
                   command=self.verbinden).pack(side="left", padx=4)
        self.status = ttk.Label(oben, text=t["getrennt"])
        self.status.pack(side="left", padx=8)

        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self._tab_mini()
        self._tab_cover()
        self._tab_rom()
        self._tab_stat()
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self._tab_neu())

    def _tab_mini(self):
        ttk, t = self.ttk, self.t
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text=t["t_mini"])
        ttk.Label(f, text=t["mi_text"], wraplength=640).pack(anchor="w")
        self.mi_stand = ttk.Label(f, text="", wraplength=640)
        self.mi_stand.pack(anchor="w", pady=8)
        z = ttk.Frame(f)
        z.pack(anchor="w")
        self.mi_k_auftrag = ttk.Button(z, text=t["mi_auftrag"],
                                       command=self.mi_auftrag)
        self.mi_k_auftrag.pack(side="left")
        self.mi_k_start = ttk.Button(z, text=t["start"], state="disabled",
                                     command=self.mi_start)
        self.mi_k_start.pack(side="left", padx=6)
        self.mi_k_stopp = ttk.Button(z, text=t["anhalten"],
                                     state="disabled", command=self.anhalten)
        self.mi_k_stopp.pack(side="left")
        self.mi_balken = ttk.Progressbar(f, maximum=1000)
        self.mi_balken.pack(fill="x", pady=(10, 4))
        self.mi_text = ttk.Label(f, text="")
        self.mi_text.pack(anchor="w")
        self.mi_meld = ttk.Label(f, text="", foreground="#b03030",
                                 wraplength=640, justify="left")
        self.mi_meld.pack(anchor="w", pady=4)

    def _system_auswahl(self, eltern, befehl):
        ttk = self.ttk
        cb = ttk.Combobox(eltern, state="readonly", width=32)
        cb.bind("<<ComboboxSelected>>", lambda e: befehl())
        return cb

    def _tab_cover(self):
        ttk, t = self.ttk, self.t
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text=t["t_cover"])
        z = ttk.Frame(f)
        z.pack(fill="x")
        ttk.Label(z, text=t["system"]).pack(side="left")
        self.cv_sys = self._system_auswahl(z, self.cv_system_neu)
        self.cv_sys.pack(side="left", padx=4)
        self.cv_k_boxart = ttk.Button(z, text=t["boxart"],
                                      command=self.cv_boxart)
        self.cv_k_boxart.pack(side="left", padx=6)
        self.cv_stand = ttk.Label(f, text="")
        self.cv_stand.pack(anchor="w", pady=4)
        self.cv_boxinfo = ttk.Label(f, text="", foreground="#666")
        self.cv_boxinfo.pack(anchor="w")
        a = self._ablage(f, "ablage_cover", self.cv_pfade)
        a.pack(fill="x", pady=6)
        z = ttk.Frame(f)
        z.pack(anchor="w")
        ttk.Button(z, text=t["ordner_waehlen"], command=lambda: self._waehlen(
            True, self.cv_pfade, [("Bilder", "*.png *.jpg *.jpeg")])).pack(
                side="left")
        ttk.Button(z, text=t["dateien_waehlen"], command=lambda: self._waehlen(
            False, self.cv_pfade, [("Bilder", "*.png *.jpg *.jpeg")])).pack(
                side="left", padx=6)
        sp = ("an", "bild", "spiel", "treffer")
        self.cv_baum = ttk.Treeview(f, columns=sp, show="headings", height=8)
        for c, k, w in (("an", None, 40), ("bild", "c_bild", 230),
                        ("spiel", "c_spiel", 230), ("treffer", "c_treffer",
                                                    90)):
            self.cv_baum.heading(c, text=t[k] if k else "✓")
            self.cv_baum.column(c, width=w, stretch=c in ("bild", "spiel"))
        self.cv_baum.pack(fill="both", expand=True, pady=4)
        self.cv_baum.bind("<Button-1>", self.cv_klick)
        self.cv_info = ttk.Label(f, text="")
        self.cv_info.pack(anchor="w")
        z = ttk.Frame(f)
        z.pack(fill="x", pady=4)
        self.cv_k_hoch = ttk.Button(z, text=t["auswahl_hoch"],
                                    state="disabled", command=self.cv_hoch)
        self.cv_k_hoch.pack(side="left")
        self.cv_k_stopp = ttk.Button(z, text=t["anhalten"],
                                     state="disabled", command=self.anhalten)
        self.cv_k_stopp.pack(side="left", padx=6)
        self.cv_balken = ttk.Progressbar(f, maximum=1000)
        self.cv_balken.pack(fill="x")
        self.cv_text = ttk.Label(f, text="")
        self.cv_text.pack(anchor="w")
        self.cv_meld = ttk.Label(f, text="", foreground="#b03030",
                                 wraplength=640, justify="left")
        self.cv_meld.pack(anchor="w")

    def _tab_rom(self):
        tk, ttk, t = self.tk, self.ttk, self.t
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text=t["t_rom"])
        z = ttk.Frame(f)
        z.pack(fill="x")
        ttk.Label(z, text=t["system"]).pack(side="left")
        self.rom_sys = self._system_auswahl(z, self.rom_system_neu)
        self.rom_sys.pack(side="left", padx=4)
        ttk.Label(z, text=t["ziel"]).pack(side="left", padx=(10, 0))
        self.rom_ziel = ttk.Combobox(z, state="readonly", width=34)
        self.rom_ziel.pack(side="left", padx=4)
        z = ttk.Frame(f)
        z.pack(fill="x", pady=4)
        ttk.Label(z, text=t["unterordner"]).pack(side="left")
        self.rom_unter = tk.StringVar()
        ttk.Entry(z, textvariable=self.rom_unter, width=30).pack(
            side="left", padx=4)
        self.rom_ersetzen = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text=t["ersetzen"],
                        variable=self.rom_ersetzen).pack(anchor="w")
        a = self._ablage(f, "ablage_rom", self.rom_pfade)
        a.pack(fill="x", pady=6)
        z = ttk.Frame(f)
        z.pack(anchor="w")
        ttk.Button(z, text=t["ordner_waehlen"], command=lambda: self._waehlen(
            True, self.rom_pfade)).pack(side="left")
        ttk.Button(z, text=t["dateien_waehlen"], command=lambda: self._waehlen(
            False, self.rom_pfade)).pack(side="left", padx=6)
        self.rom_info = ttk.Label(f, text="")
        self.rom_info.pack(anchor="w", pady=4)
        z = ttk.Frame(f)
        z.pack(fill="x")
        self.rom_k_hoch = ttk.Button(z, text=t["hochladen"],
                                     state="disabled", command=self.rom_hoch)
        self.rom_k_hoch.pack(side="left")
        self.rom_k_stopp = ttk.Button(z, text=t["anhalten"],
                                      state="disabled", command=self.anhalten)
        self.rom_k_stopp.pack(side="left", padx=6)
        self.rom_balken = ttk.Progressbar(f, maximum=1000)
        self.rom_balken.pack(fill="x", pady=4)
        self.rom_text = ttk.Label(f, text="")
        self.rom_text.pack(anchor="w")
        self.rom_meld = ttk.Label(f, text="", foreground="#b03030",
                                  wraplength=640, justify="left")
        self.rom_meld.pack(anchor="w")

    def _tab_stat(self):
        ttk, t = self.ttk, self.t
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text=t["t_stat"])
        ttk.Button(f, text=t["aktualisieren"],
                   command=self.stat_laden).pack(anchor="w")
        self.st_kopf = ttk.Label(f, text="", font=("TkDefaultFont", 11,
                                                   "bold"))
        self.st_kopf.pack(anchor="w", pady=6)
        self.st_baeume = {}
        z = ttk.Frame(f)
        z.pack(fill="both", expand=True)
        for i, k in enumerate(("st_top_zeit", "st_top_starts",
                               "st_je_system")):
            sp = ttk.Frame(z)
            sp.grid(row=0, column=i, sticky="nsew", padx=4)
            z.columnconfigure(i, weight=1)
            ttk.Label(sp, text=t[k]).pack(anchor="w")
            b = ttk.Treeview(sp, columns=("a", "b"), show="",
                             height=10)
            b.heading("a", text="")
            b.heading("b", text="")
            b.column("a", width=170)
            b.column("b", width=80, anchor="e")
            b.pack(fill="both", expand=True)
            self.st_baeume[k] = b
        z.rowconfigure(0, weight=1)

    # ------------------------------------------------------- Verbinden
    def _neuer_klient(self):
        host, port = NETZ.host_und_port(self.host.get())
        return NETZ.Klient(host, port, self.einst.get("pin", ""))

    def verbinden(self, danach=None):
        k = self._neuer_klient()
        self.status.configure(text="…")

        def arbeit():
            info = k.info()
            systeme = k.systeme()          # braucht die PIN, falls gesetzt
            return info, systeme

        def fertig(erg):
            info, systeme = erg
            self.klient = k
            self.systeme = systeme
            self.status.configure(text="%s  (%s)" % (self.t["verbunden"],
                                                     k.host))
            self.einst["host"] = self.host.get().strip()
            if info.get("sprache") in TEXTE:
                self.einst["sprache"] = info["sprache"]
            einstellungen_schreiben(self.einst, self.einst_pfad)
            self._systeme_fuellen()
            self._tab_neu()
            if danach:
                danach()

        def fehler(e):
            self.status.configure(text=self.t["getrennt"])
            if isinstance(e, NETZ.PinNoetig):
                self.pin_fragen(lambda: self.verbinden(danach))
            elif isinstance(e, NETZ.Gesperrt):
                from tkinter import messagebox
                messagebox.showerror(TITEL, self.t["gesperrt"])
            else:
                from tkinter import messagebox
                messagebox.showerror(TITEL, self.t["nicht_erreichbar"] % e)
        self.hintergrund(arbeit, fertig, fehler)

    def pin_fragen(self, weiter):
        from tkinter import simpledialog
        p = simpledialog.askstring(self.t["pin_titel"], self.t["pin_text"],
                                   parent=self.root, show="•")
        if p is None:
            return
        self.einst["pin"] = p.strip()
        einstellungen_schreiben(self.einst, self.einst_pfad)
        if self.klient is not None:
            self.klient.pin = self.einst["pin"]
        weiter()

    def suchen(self):
        self.k_suchen.configure(state="disabled")

        def melden(n, gesamt):
            self._post.put((lambda a: self.status.configure(
                text=self.t["sucht"] % a), (n, gesamt)))

        def fertig(gefunden):
            self.k_suchen.configure(state="normal")
            from tkinter import messagebox
            if not gefunden:
                self.status.configure(text=self.t["getrennt"])
                messagebox.showinfo(TITEL, self.t["keiner"])
                return
            adr = gefunden[0][0]
            if len(gefunden) > 1:
                adr = self._eins_waehlen([g[0] for g in gefunden]) or adr
            self.host.set(adr)
            self.verbinden()

        def fehler(e):
            self.k_suchen.configure(state="normal")
            self._fehler_zeigen(e)
        self.hintergrund(lambda: NETZ.suchen(fortschritt=melden), fertig,
                         fehler)

    def _eins_waehlen(self, liste):
        tk = self.tk
        w = tk.Toplevel(self.root)
        w.title(TITEL)
        w.transient(self.root)
        tk.Label(w, text=self.t["mehrere"]).pack(padx=10, pady=6)
        lb = tk.Listbox(w, height=min(8, len(liste)))
        for x in liste:
            lb.insert("end", x)
        lb.selection_set(0)
        lb.pack(padx=10, fill="x")
        erg = [None]

        def ok():
            sel = lb.curselection()
            erg[0] = liste[sel[0]] if sel else None
            w.destroy()
        tk.Button(w, text="OK", command=ok).pack(pady=8)
        w.grab_set()
        self.root.wait_window(w)
        return erg[0]

    def _systeme_fuellen(self):
        namen = [s["name"] for s in self.systeme]
        for cb in (self.cv_sys, self.rom_sys):
            cb.configure(values=namen)
        mit = [s["name"] for s in self.systeme if s.get("ordner")]
        if mit and not self.cv_sys.get():
            self.cv_sys.set(mit[0])
        if mit and not self.rom_sys.get():
            self.rom_sys.set(mit[0])
        self.rom_system_neu()

    def _sys(self, cb):
        n = cb.get()
        for s in self.systeme:
            if s["name"] == n:
                return s
        return None

    def _bereit(self):
        if self.klient is None:
            from tkinter import messagebox
            messagebox.showinfo(TITEL, self.t["erst_verbinden"])
            return False
        if self.lauf is not None and self.lauf.laeuft():
            from tkinter import messagebox
            messagebox.showinfo(TITEL, self.t["laeuft_schon"])
            return False
        return True

    def _tab_neu(self):
        if self.klient is None:
            return
        i = self.nb.index(self.nb.select())
        if i == 0:
            self.mi_stand_laden()
        elif i == 1:
            self.cv_system_neu()
        elif i == 3:
            self.stat_laden()

    def _waehlen(self, ordner, ziel, typen=None):
        from tkinter import filedialog
        if ordner:
            p = filedialog.askdirectory(parent=self.root)
            if p:
                ziel([p])
        else:
            p = filedialog.askopenfilenames(parent=self.root,
                                            filetypes=typen or [])
            if p:
                ziel(list(p))

    # ------------------------------------------------------ Miniaturen
    def mi_stand_laden(self):
        if self.klient is None:
            return
        k = self.klient

        def fertig(st):
            t = self.t
            if st.get("angefordert"):
                txt = t["mi_wartet"]
            elif not st.get("da"):
                txt = t["mi_kein"]
            elif not st.get("passt"):
                txt = t["mi_passt_nicht"]
            else:
                txt = t["mi_stand"] % (
                    time.strftime("%d.%m.%Y %H:%M",
                                  time.localtime(st["zeit"])),
                    st["miniaturen"], st["cover"],
                    "HDMI" if st.get("hd") else "CRT",
                    t["scharf"] if st.get("scharf") else t["weich"])
            self.mi_stand.configure(text=txt)
            frei = not (self.lauf is not None and self.lauf.laeuft())
            self.mi_k_start.configure(state="normal" if (
                frei and st.get("da") and st.get("passt")
                and not st.get("angefordert")) else "disabled")
            self.mi_k_auftrag.configure(state="normal" if (
                frei and not st.get("angefordert")) else "disabled")
            if self._mini_poll:
                self.root.after_cancel(self._mini_poll)
                self._mini_poll = None
            if st.get("angefordert"):
                self._mini_poll = self.root.after(2000, self.mi_stand_laden)
        self.hintergrund(k.miniaturen, fertig)

    def mi_auftrag(self):
        if not self._bereit():
            return
        self.hintergrund(self.klient.auftrag_anfordern,
                         lambda _e: self.mi_stand_laden())

    def mi_start(self):
        if not self._bereit():
            return
        self._lauf_starten("mini", ARB.MiniaturLauf(self.klient))

    # ------------------------------------------------------------ Cover
    def cv_system_neu(self):
        """Anderes System: Stand holen, alten Vorschlag verwerfen."""
        self.cv_stand_laden()
        if self.cover_zeilen:
            self.cover_zeilen = []
            self.cv_baum.delete(*self.cv_baum.get_children())
            self.cv_info.configure(text="")
            self.cv_k_hoch.configure(state="disabled")

    def cv_stand_laden(self):
        s = self._sys(self.cv_sys)
        if s is None or self.klient is None:
            return
        k = self.klient

        def fertig(st):
            self.cv_stand.configure(text=self.t["cv_stand"] % (
                st["mit"], st["spiele"], st["spiele"] - st["mit"]))
            self.cv_k_boxart.configure(
                state="normal" if st.get("boxart") else "disabled")
            self.cv_boxinfo.configure(
                text="" if st.get("boxart") else self.t["boxart_keins"])
        self.hintergrund(lambda: k.cover_stand(s["key"]), fertig)

    def cv_pfade(self, pfade):
        s = self._sys(self.cv_sys)
        if s is None or self.klient is None:
            self._bereit()
            return
        k = self.klient
        bilder, _ = ARB.dateien_sammeln(pfade, ARB.BILD_ENDUNGEN)

        def fertig(zeilen):
            self.cover_zeilen = zeilen
            self._cv_zeigen()
        self.hintergrund(lambda: ARB.cover_vorschlag(
            k, s["key"], [b for b, _u in bilder]), fertig)

    def _cv_zeigen(self):
        t = self.t
        b = self.cv_baum
        b.delete(*b.get_children())
        n = {"genau": 0, "aehnlich": 0, None: 0, "doppelt": 0}
        for i, z in enumerate(self.cover_zeilen):
            z.setdefault("an", bool(z.get("pfad")))
            n[z.get("art") if z.get("art") in n else None] += 1
            b.insert("", "end", iid=str(i), values=(
                "✓" if z["an"] else "", z["name"], z.get("spiel") or "–",
                t.get(z.get("art") or "kein_treffer", z.get("art"))))
        self.cv_info.configure(text=t["cv_vorschlag"] % (
            len(self.cover_zeilen), n["genau"], n["aehnlich"],
            n[None] + n["doppelt"]))
        self.cv_k_hoch.configure(state="normal" if any(
            z["an"] for z in self.cover_zeilen) else "disabled")

    def cv_klick(self, e):
        zeile = self.cv_baum.identify_row(e.y)
        if not zeile:
            return
        z = self.cover_zeilen[int(zeile)]
        if z.get("pfad"):
            z["an"] = not z["an"]
            self.cv_baum.set(zeile, "an", "✓" if z["an"] else "")
            self.cv_k_hoch.configure(state="normal" if any(
                x["an"] for x in self.cover_zeilen) else "disabled")

    def cv_hoch(self):
        s = self._sys(self.cv_sys)
        if s is None or not self._bereit():
            return
        liste = [(z["datei"], z["pfad"]) for z in self.cover_zeilen
                 if z.get("an") and z.get("pfad")]
        if liste:
            self._lauf_starten("cover", ARB.CoverLauf(self.klient, s["key"],
                                                      liste))

    def cv_boxart(self):
        s = self._sys(self.cv_sys)
        if s is None or not self._bereit():
            return
        k = self.klient
        self.hintergrund(lambda: k.boxart_laden(s["key"]),
                         lambda _e: self._boxart_takt())

    def _boxart_takt(self):
        k = self.klient

        def fertig(st):
            if st.get("laeuft"):
                zeile = (st.get("zeilen") or [""])[-1]
                self.cv_boxinfo.configure(text="%s %s" % (
                    self.t["boxart_laeuft"], zeile))
                self.cv_k_boxart.configure(state="disabled")
                self._boxart_poll = self.root.after(2000, self._boxart_takt)
            else:
                self.cv_boxinfo.configure(text=self.t["boxart_fertig"])
                self.cv_stand_laden()
        self.hintergrund(k.boxart_stand, fertig)

    # ------------------------------------------------------------- ROMs
    def rom_system_neu(self):
        s = self._sys(self.rom_sys)
        if s is None:
            return
        self.rom_ziel.configure(values=s.get("ziele") or [])
        if s.get("ziele"):
            self.rom_ziel.set(s["ziele"][0])
        if self.rom_liste:
            self.rom_liste = []
            self.rom_info.configure(text="")
            self.rom_k_hoch.configure(state="disabled")

    def rom_pfade(self, pfade):
        s = self._sys(self.rom_sys)
        if s is None:
            self._bereit()
            return
        # die Liste kommt vom MiSTer (mit .zip) - genau das nimmt er an
        endungen = set(e.lower() for e in s.get("endungen") or [])
        self.rom_liste, uebrig = ARB.dateien_sammeln(pfade, endungen)
        summe = sum(os.path.getsize(d) for d, _u in self.rom_liste
                    if os.path.exists(d))
        self.rom_info.configure(text=self.t["rom_auswahl"] % (
            len(self.rom_liste), groesse(summe), uebrig))
        self.rom_k_hoch.configure(
            state="normal" if self.rom_liste else "disabled")

    def rom_hoch(self):
        s = self._sys(self.rom_sys)
        if s is None or not self.rom_liste or not self._bereit():
            return
        self._lauf_starten("rom", ARB.RomLauf(
            self.klient, s["key"], self.rom_ziel.get(),
            self.rom_unter.get().strip(), self.rom_liste,
            ersetzen=bool(self.rom_ersetzen.get())))

    # --------------------------------------------------------- Statistik
    def stat_laden(self):
        if self.klient is None:
            return

        def fertig(s):
            t = self.t
            self.st_kopf.configure(text="%s: %s   ·   %s: %s   ·   %s: %s   "
                                   "·   %s: %s" % (
                                       t["st_zeit"],
                                       dauer(s["gesamt_sekunden"]),
                                       t["st_starts"], s["gesamt_starts"],
                                       t["st_spiele"], s["spiele"],
                                       t["st_systeme"], s["systeme"]))
            for k, liste, wert in (
                    ("st_top_zeit", s["top_zeit"],
                     lambda x: dauer(x["sekunden"])),
                    ("st_top_starts", s["top_starts"],
                     lambda x: str(x["starts"])),
                    ("st_je_system", s["je_system"],
                     lambda x: dauer(x["sekunden"]))):
                b = self.st_baeume[k]
                b.delete(*b.get_children())
                for x in liste:
                    b.insert("", "end", values=(x.get("name")
                                                or x.get("system"), wert(x)))
        self.hintergrund(self.klient.statistik, fertig)

    # ------------------------------------------------------------ Laeufe
    def _teile(self, art):
        return {"mini": (self.mi_balken, self.mi_text, self.mi_meld,
                         self.mi_k_stopp),
                "cover": (self.cv_balken, self.cv_text, self.cv_meld,
                          self.cv_k_stopp),
                "rom": (self.rom_balken, self.rom_text, self.rom_meld,
                        self.rom_k_stopp)}[art]

    def _lauf_starten(self, art, lauf):
        self.lauf, self.lauf_art = lauf, art
        for k in (self.mi_k_start, self.mi_k_auftrag, self.cv_k_hoch,
                  self.rom_k_hoch):
            k.configure(state="disabled")
        self._teile(art)[3].configure(state="normal")
        self._teile(art)[2].configure(text="")
        if self.taskleiste is None:
            try:
                self.root.update_idletasks()
                hwnd = int(self.root.wm_frame(), 16) \
                    if sys.platform == "win32" else 0
            except (ValueError, self.tk.TclError):
                hwnd = 0
            self.taskleiste = Taskleiste(hwnd)
        lauf.starten()

    def anhalten(self):
        if self.lauf is not None:
            self.lauf.anhalten()

    def _takt(self):
        try:
            self._takt_inhalt()
        finally:
            self.root.after(self.TAKT_MS, self._takt)

    def _takt_inhalt(self):
        if self.lauf is None:
            return
        st = self.lauf.stand()
        balken, text, meld, stopp = self._teile(self.lauf_art)
        txt, n, gesamt = fortschritt_text(self.lauf_art, st, self.t)
        anteil = (n / float(gesamt)) if gesamt else 1.0
        balken.configure(value=int(1000 * min(1.0, anteil)))
        text.configure(text=txt)
        meld.configure(text="\n".join(st.get("meldungen") or []))
        if self.lauf.laeuft():
            self.root.title("%d %% – %s" % (int(100 * anteil), TITEL))
            if self.taskleiste:
                self.taskleiste.wert(n, gesamt)
            return
        # vorbei
        art, self.lauf, self.lauf_art = self.lauf_art, None, None
        stopp.configure(state="disabled")
        self.root.title(TITEL)
        if self.taskleiste:
            self.taskleiste.aus()
        self._lauf_ende(art, st)

    def _lauf_ende(self, art, st):
        from tkinter import messagebox
        t = self.t
        if st.get("phase") == "pin":
            self.pin_fragen(lambda: None)
        elif st.get("phase") == "fehler":
            messagebox.showerror(TITEL, "%s: %s" % (t["fehler"],
                                                    st.get("fehlertext")))
        else:
            if art == "mini":
                if not (st.get("neu") or st.get("da") or st.get("fehler")) \
                        and st.get("phase") == "fertig":
                    msg = t["mi_nichts"]
                else:
                    msg = (t["mi_angehalten"] if st.get("phase") ==
                           "angehalten" else t["mi_fertig"]) % st.get("neu")
            else:
                msg = fortschritt_text(art, st, t)[0]
            self.letzte_meldung = msg
            if self.taskleiste:
                self.taskleiste.blinken()
            self.root.bell()
            if not getattr(self, "still", False):
                messagebox.showinfo(t["fertig_titel"], msg)
        if art == "mini":
            self.mi_stand_laden()
        elif art == "cover":
            # die hochgeladenen nicht noch einmal anbieten
            for z in self.cover_zeilen:
                z["an"] = False
            self.cv_stand_laden()
            self._cv_zeigen()
        else:
            self.rom_k_hoch.configure(
                state="normal" if self.rom_liste else "disabled")
        if art != "mini":
            self.mi_stand_laden()

    def schliessen(self):
        if self.lauf is not None and self.lauf.laeuft():
            from tkinter import messagebox
            a = messagebox.askyesno(self.t["zu_titel"], self.t["zu_frage"])
            if a:
                self.root.iconify()
                return
            self.lauf.anhalten()
            self.lauf.warten(10)
        self.root.destroy()


def main():
    multiprocessing.freeze_support()
    dnd = False
    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
        dnd = True
    except Exception:                                    # noqa: BLE001
        import tkinter as tk
        root = tk.Tk()
    App(root, dnd=dnd)
    root.mainloop()


if __name__ == "__main__":
    main()
