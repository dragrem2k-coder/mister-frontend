#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hilfsskript fuer tools/test_dragend_pc_stream.py: die Seite "Streamer"
bedienen, gegen den echten Overlay-Server (frontend/stream_server.py) mit
den echten Streamer-Funktionen. Aufruf: <angaben.json>, gibt am Ende eine
JSON-Zeile aus."""
import json
import os
import socket
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HIER), "pc_tools"))
sys.path.insert(1, os.path.join(os.path.dirname(_HIER), "frontend"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_stream as ST                           # noqa: E402
import stream_server as SRV                              # noqa: E402
from fe.streamer import Streamer                         # noqa: E402

A = json.load(open(sys.argv[1], encoding="utf-8"))
W, erg = A["ordner"], {}
KONFIG = os.path.join(W, "stream_config.json")


class Klient(object):
    host, port, pin = "127.0.0.1", 8090, ""


def server(port, mit_streamer=True, ohne=()):
    s = SRV.StreamServer(os.path.join(W, "art"), port=port, host="127.0.0.1",
                         config_path=KONFIG)
    if not mit_streamer:             # wie vor Build 473
        for n in ST.WERTE:
            s._config.pop(n, None)
    for n in ohne:
        s._config.pop(n, None)
    if not s.start():
        raise SystemExit("Port %d belegt" % port)
    s._httpd.handle_error = lambda *_a: None      # abgerissene Leitungen
    s.leitungen, echt = [], s._httpd.process_request
    s._httpd.process_request = lambda r, a: (s.leitungen.append(r),
                                             echt(r, a))
    return s, Streamer(s, os.path.join(W, "z.json")) if mit_streamer else None


def aus(s):
    """Wie ein Neustart des MiSTer: Auch die offenen Leitungen sind weg."""
    s.stop()
    s._httpd.server_close()
    for x in s.leitungen:
        try:
            x.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


with open(KONFIG, "w") as f:
    json.dump({"obs_password": "ganzgeheim", "obs_host": "10.0.0.3",
               "accent": "#123456"}, f)
srv, st = server(0)
PORT = srv._httpd.server_address[1]

root, dnd = PC.fenster_bauen()
PC.NEU.fragen = lambda *_a: {"pc": "9.9", "build": 999}
app = PC.App(root, {"sprache": A["sprache"], "host": ""},
             os.path.join(W, "einst.json"), dnd)
app.still = True
T = app.t
geoeffnet = []
ST.webbrowser.open = geoeffnet.append
ST.PAUSE = 0.3
app.st_port = PORT


def warten(fn, sek=8.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if fn():
            return True
        time.sleep(0.01)
    return False


def text(w):
    return w.cget("text")


def bild(name):
    if not A.get("bilder"):
        return
    from PIL import ImageGrab
    root.lift()
    root.attributes("-topmost", True)
    warten(lambda: False, 0.7)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    ImageGrab.grab((x, y, x + root.winfo_width(), y + root.winfo_height()),
                   all_screens=True).save(os.path.join(
                       A["bilder"], "%s_%s.png" % (name, A["sprache"])))


def gesperrt():
    return all(str(w.cget("state")) == "disabled" for w in app.st_felder
               + [app.st_k_kanal] + list(app.st_knopf.values()))


warten(lambda: False, 0.3)
app.zeige("stream")
erg["ohne MiSTer: sagt es, alles gesperrt"] = text(app.st_info) \
    == T["st_erst"] and gesperrt() and app.st_hoerer is None
app.klient, app.mister_build = Klient(), 479
app.zeige("rom")
erg["auf einer anderen Seite wird nicht zugehoert"] = app.st_hoerer is None \
    and srv.zuschauer() == 0
app.zeige("stream")
erg["verbunden"] = warten(lambda: app.st_zustand == "da" and app.st_stand) \
    and text(app.st_info) == T["st_da"] and not gesperrt()
app._seite_neu()
app._seite_neu()
erg["genau eine Leitung"] = srv.zuschauer() == 1
erg["das OBS-Passwort bleibt draussen"] = "geheim" not in repr(
    app.st_config) and set(app.st_config) == set(ST.WERTE)
erg["ab Werk alles aus"] = not any(v.get() for v in app.st_var.values()) \
    and app.st_art.get() == T["st_hand"]

for n, c in zip(ST.SCHALTER, app.st_felder):
    c.toggle()
    erg["Schalter %s kommt an" % n] = warten(
        lambda: srv.einstellung(n) is True and app.st_config.get(n) is True) \
        and app.st_var[n].get()
app.st_felder[ST.SCHALTER.index("pad_kuerzel")].toggle()
erg["und wieder aus"] = warten(lambda: srv.einstellung("pad_kuerzel")
                               is False) and not app.st_var[
                                   "pad_kuerzel"].get()
app.st_art._command(T["st_spiel"])
erg["Timer mit dem Spiel"] = warten(
    lambda: app.st_config.get("timer_art") == "spiel") \
    and app.st_art.get() == T["st_spiel"] \
    and srv.einstellung("timer_art") == "spiel"
app.st_art._command(T["st_hand"])
erg["Timer von Hand"] = warten(lambda: srv.einstellung("timer_art")
                               == "hand")
with open(KONFIG) as f:
    d = json.load(f)
erg["alles andere bleibt, auch das Passwort am MiSTer"] = (
    d["obs_password"], d["obs_host"], d["accent"]) == (
        "ganzgeheim", "10.0.0.3", "#123456") and d["show_pad"] is True

app.st_kanal.set("https://www.twitch.tv/Dragrem_Test/")
app.st_kanal_setzen()
erg["Kanal, auch aus einer Adresse"] = warten(
    lambda: srv.einstellung("twitch_kanal") == "dragrem_test"
    and text(app.st_kanal_info) == T["st_kanal_ok"]) \
    and app.st_kanal.get() == "dragrem_test" and st.kanal() == "dragrem_test"
app.st_kanal.set("kein name!")
app.st_kanal_setzen()
warten(lambda: False, 0.4)
erg["kein Kanalname: gesagt, nichts geschickt"] = text(app.st_kanal_info) \
    == T["st_kanal_falsch"] and srv.einstellung("twitch_kanal") \
    == "dragrem_test"
app.st_felder[0].toggle()
warten(lambda: srv.einstellung("show_pad") is False)
warten(lambda: False, 0.3)
erg["was man gerade tippt, bleibt stehen"] = app.st_kanal.get() \
    == "kein name!"
app.st_kanal.set("")
app.st_kanal_setzen()
erg["leer schaltet aus"] = warten(lambda: srv.einstellung("twitch_kanal")
                                  == "" and text(app.st_kanal_info)
                                  == T["st_kanal_weg"])

st.spiel, st.titel = "SNES|Zelda", "Zelda"
app.st_knopf["tod_plus"].invoke()
app.st_knopf["tod_plus"].invoke()
erg["zwei Tode, mit Spiel"] = warten(lambda: text(app.st_tode) == "2") \
    and st.tode == {"SNES|Zelda": 2} \
    and text(app.st_info) == T["st_da_spiel"] % "Zelda"
app.st_knopf["tod_minus"].invoke()
erg["einer weniger"] = warten(lambda: text(app.st_tode) == "1")
app.st_knopf["timer"].invoke()
erg["der Timer laeuft sichtbar"] = warten(
    lambda: text(app.st_zeit) == "0:01", 4) \
    and text(app.st_knopf["timer"]) == T["st_pause"]
st.ms += 3725000                     # am MiSTer weitergestellt
st.zaehler_zeigen()
erg["mit Stunden"] = warten(lambda: text(app.st_zeit).startswith("1:02:0"))
bild("stream")
root.geometry("960x680")
app.neues_zeigen()
warten(lambda: False, 0.5)
eng = [n for n, w in (
    ("neu", app.k_neu), ("hinweis", app.alt_hinweis),
    ("town", app.nav["town"]), ("timer", app.st_knopf["timer"]),
    ("tode", app.st_knopf["tod_null"]))
    if not w.winfo_ismapped() or w.winfo_height() < w.winfo_reqheight()
    or w.winfo_rooty() + w.winfo_height()
    > root.winfo_rooty() + root.winfo_height()]
erg["kleinstes Fenster: alles passt, auch beide Hinweise %s" % (eng or "")] \
    = not eng and text(app.alt_hinweis) != ""
bild("stream_klein")
app.st_knopf["timer"].invoke()
erg["Pause"] = warten(lambda: st.seit is None and text(
    app.st_knopf["timer"]) == T["st_start"])
app.st_knopf["tod_null"].invoke()
warten(lambda: False, 0.3)
erg["auf null fragt erst"] = st.tode == {"SNES|Zelda": 1} \
    and text(app.st_knopf["tod_null"]) == T["st_sicher"]
app.st_knopf["tod_null"].invoke()
erg["beim zweiten Mal"] = warten(lambda: text(app.st_tode) == "0") \
    and st.tode == {} and text(app.st_knopf["tod_null"]) == T["st_null"]
app.st_knopf["timer_null"].invoke()
erg["die Frage vergeht von selbst"] = warten(lambda: text(
    app.st_knopf["timer_null"]) == T["st_null"], 4) and st.ms > 3000000
app.st_knopf["timer_null"].invoke()
app.st_knopf["timer_null"].invoke()
erg["Timer auf null"] = warten(lambda: st.ms == 0
                               and text(app.st_zeit) == "0:00")

for b in app.st_wege:
    b.invoke()
b = "http://127.0.0.1:%d" % PORT
erg["Browser und Adresse"] = geoeffnet == [b + "/admin", b + "/steuern"] \
    and root.clipboard_get() == b + "/" and b + "/" in app.letzte_meldung

echt, ST.schicken = ST.schicken, lambda *a, **k: 1 / 0
app.st_felder[1].toggle()
erg["kam nicht an: gesagt, der Haken geht zurueck"] = warten(
    lambda: text(app.st_meld) == T["st_ging_nicht"]) \
    and app.st_var["show_timer"].get() is True
ST.schicken = echt

aus(srv)
erg["Overlay weg: sagt, wo man es einschaltet"] = warten(
    lambda: app.st_zustand == "aus") and text(app.st_info) == T["st_aus"] \
    and gesperrt() and text(app.st_zeit) == "–"
srv, st = server(PORT)
erg["wieder da, von selbst"] = warten(lambda: app.st_zustand == "da"
                                      and app.st_stand)
h = app.st_hoerer
app.zeige("rom")
vorher = app.st_zustand


def leer():                          # der Server merkt es beim Senden
    srv.senden("zaehler", {})
    return srv.zuschauer() == 0


erg["Seite verlassen: Leitung zu"] = app.st_hoerer is None \
    and warten(leer) and warten(lambda: not h.is_alive())
app._st_kommt((h, "weg", None))      # ein Nachzuegler
erg["die alte Leitung aendert nichts mehr"] = app.st_zustand == vorher
aus(srv)
srv, st = server(PORT, ohne=ST.AB)      # Build 473 bis 480
app.zeige("stream")
neu = {n: app.st_felder[ST.SCHALTER.index(n)] for n in ST.AB}
erg["aelteres Dragend: die neuen Schalter gesperrt, mit Grund"] = warten(
    lambda: app.st_zustand == "da") and all(
        str(c.cget("state")) == "disabled" and text(c).endswith(
            (T["st_ab"] % ("", ST.AB[n]))[-12:]) for n, c in neu.items()) \
    and str(app.st_felder[0].cget("state")) == "normal"
bild("stream_alt")
aus(srv)
srv, st = server(PORT)
erg["nach dem Update gehen sie"] = warten(lambda: all(
    str(c.cget("state")) == "normal" and text(c) == T["st_" + n]
    for n, c in neu.items()))
app.zeige("rom")
aus(srv)
srv, st = server(PORT, False)
app.zeige("stream")
erg["zu altes Overlay: gesagt, Browser geht"] = warten(
    lambda: app.st_zustand == "alt") and gesperrt() \
    and str(app.st_wege[0].cget("state")) == "normal"
app.klient = None
app._seite_neu()
erg["getrennt"] = app.st_hoerer is None and text(app.st_info) \
    == T["st_erst"]
aus(srv)
root.destroy()
print(json.dumps(erg))
