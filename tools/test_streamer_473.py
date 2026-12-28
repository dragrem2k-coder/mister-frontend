#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 473: Tasten-Anzeige, Timer, Todeszaehler, Chat-Abstimmung.

  1  welches Pad, welche Tasten - auch aus einer Arcade-Datei
  2  MiSTers Tastendateien richtig gelesen (v4, v3, eigene des Cores)
  3  gedrueckt oder nicht: Tasten, Achsen, Stick
  4  Kuerzel am Pad erst nach dem Halten, je Halten einmal
  5  Timer und Todeszaehler: je Spiel, gesichert, mit dem Spiel mit
  6  Twitch-Chat: Stimmen, Kanalname, Verbindung
  7  Abstimmung: eine Stimme je Zuschauer, Gleichstand, keine Stimme
  8  Server: Bedienseite, Begruessung, langsamer Browser
  9  Zufalls-Zock: Zeile nur mit Kanal, Sieger startet, ESC bricht ab
 10  Seiten: jede Einstellung bekannt, jede Taste gezeichnet
"""
import json
import os
import re
import socket
import struct
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import _harness as H                                        # noqa: E402
fm = H.fm
from fe import streamer as ST                               # noqa: E402
import fe.translations as TR                                # noqa: E402
import stream_server as SRV                                 # noqa: E402

fails = []
TMP = tempfile.mkdtemp()
echte_zeit = time.time


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def lies(*t):
    with open(os.path.join(REPO, *t), encoding="utf-8") as f:
        return f.read()


print("Test 1: Aussehen")
mra = os.path.join(TMP, "x.mra")
with open(mra, "w") as f:
    f.write('<misterromdescription><num_buttons>2</num_buttons>\n'
            '<buttons default="A,B,Start" names="Attack,Jump &amp; Run,-,-,'
            '-,-,Start,Coin,Pause"/></misterromdescription>')
a = ST.aussehen("ARCADE", mra)
check("Arcade: Tasten mit Namen, Leerplaetze behalten ihre Stelle",
      a["look"] == "arcade" and a["tasten"] == [
          "t0", "t1", "", "", "", "", "start", "coin", ""]
      and a["titel"] == {"t0": "Attack", "t1": "Jump & Run"}, a)
check("... und die Vorgaben ueberspringen die Leerplaetze",
      a["namen"][:2] == ["A", "B"] and a["namen"][6] == "Start", a["namen"])
with open(mra, "w") as f:
    f.write("<misterromdescription/>")
check("Arcade ohne Angaben: das allgemeine Pad",
      ST.aussehen("ARCADE", mra)["look"] == "pad")
check("fehlende Datei stoert nicht",
      ST.aussehen(None, "/gibt/es/nicht.mra")["look"] == "pad")
check("SNES und unbekanntes System",
      ST.aussehen("SNES", "/tmp/x.mgl")["look"] == "snes"
      and ST.aussehen("KENNTNIEMAND", "/tmp/x.mgl")["look"] == "pad")
schief = [s for s, (_l, r, n, p) in ST.SYSTEME.items()
          if not len(r.split()) == len(n.split()) == len(p.split())]
check("jede Taste hat eine Vorgabe", not schief, schief)
bekannt = {s[1] for s in fm.GAME_SYSTEMS} | {
    s[1] for s in __import__("fe.systems", fromlist=["x"])
    .OPTIONAL_GAME_SYSTEMS}
check("die Systeme heissen wie in Dragend", set(ST.SYSTEME) <= bekannt,
      set(ST.SYSTEME) - bekannt)

print("Test 2: MiSTers Tastendateien")
ST.MAP_ORDNER = os.path.join(TMP, "inputs")
os.makedirs(ST.MAP_ORDNER)


def karte(name, werte, n=38):
    werte = list(werte) + [0] * (n - len(werte))
    with open(os.path.join(ST.MAP_ORDNER, name), "wb") as f:
        f.write(struct.pack("<%dI" % n, *werte))


KREUZ = [0x321, 0x320, 0x323, 0x322]
HAUPT = KREUZ + [0x131, 0x130, 0x134, 0x133, 0x136, 0x137, 0x13a, 0x13b] \
    + [0] * 12 + [0x20000, 0x20001, 0x20003, 0x20004, 0x20000, 0x20001,
                  0, 0, 0x305, 0x30b, 0x13d, 0x13e]
karte("input_2dc8_3106_v4.map", HAUPT)
snes = ST.aussehen("SNES", "x")
b = ST.belegung(0x2dc8, 0x3106, "SNES", snes)["rollen"]
check("Haupt-Datei: A, X und Y", b["a"] == [("t", 0x131)]
      and b["x"] == [("t", 0x134)] and b["y"] == [("t", 0x133)], b)
check("Steuerkreuz und Stick", b["rechts"] == [("a", 16, 1), ("a", 0, 1)]
      and b["hoch"] == [("a", 17, 0), ("a", 1, 0)], (b["rechts"], b["hoch"]))
karte("NES_input_2dc8_3106_v4.map",
      KREUZ + [0x130, 0x01310133, 0x13a, 0x13b])
nes = ST.aussehen("NES", "x")
b = ST.belegung(0x2dc8, 0x3106, "NES", nes)["rollen"]
check("die eigene Datei des Cores geht vor, zwei Tasten je Eintrag",
      b["a"] == [("t", 0x130)] and b["b"] == [("t", 0x133), ("t", 0x131)], b)
b = ST.belegung(0x2dc8, 0x3106, "RA_NES", nes)["rollen"]
check("ein anderer Core nimmt die Haupt-Datei", b["a"] == [("t", 0x131)], b)
karte("RA_NES_input_2dc8_3106_v3.map", KREUZ + [0x133, 0x130], 32)
b = ST.belegung(0x2dc8, 0x3106, "RA_NES", nes)["rollen"]
check("v3 geht auch", b["a"] == [("t", 0x133)], b)
karte("SNES_input_2dc8_3106_v4.map", [1] * 37, 37)
check("falsche Groesse wird nicht gedeutet",
      ST._map_lesen("SNES_input_2dc8_3106") is None)
karte("../NES_input_2dc8_3106_v4.map", KREUZ + [0x133, 0x130])
b = ST.belegung(0x2dc8, 0x3106, "../NES", nes)["rollen"]
check("ein Core-Name mit Pfad oeffnet nichts", b["a"] == [("t", 0x131)])
md = ST.aussehen("Genesis", "x")
b = ST.belegung(0x2dc8, 0x3106, "MegaDrive", md)["rollen"]
check("Mega Drive nach Namen: C liegt auf R", b["c"] == [("t", 0x137)], b)
b = ST.belegung(0x2dc8, 0x3106, "MegaDrive", md, True)["rollen"]
check("... und nach Lage auf A", b["c"] == [("t", 0x131)], b)
neo = ST.belegung(0x2dc8, 0x3106, "NEOGEO",
                  ST.aussehen("NEOGEO", "x"))["rollen"]
check("Neo Geo: die Taste fuer A+B drueckt beide",
      ("a", 2, 1) in neo["a"] and ("a", 2, 1) in neo["b"]
      and ("a", 2, 1) not in neo["d"], neo)
b = ST.belegung(0x045e, 0x028e, "SNES", snes)["rollen"]
b2 = ST.belegung(0x057e, 0x2009, "SNES", snes)["rollen"]
check("ohne Datei: uebliche Codes, X und Y je Hersteller",
      b["a"] == [("t", 305)] and b["x"] == [("t", 308)]
      and b2["x"] == [("t", 307)], (b, b2))
n64 = ST.belegung(0x2dc8, 0x3106, "N64", ST.aussehen("N64", "x"))
check("N64: Stick als Stick, C-Tasten auf dem rechten",
      n64["stick"] == (0, 1) and n64["rollen"]["rechts"] == [("a", 16, 1)]
      and n64["rollen"]["c_hoch"] == [("a", 4, 0)], n64)
arc = dict(a, kern=True)
b = ST.belegung(0x2dc8, 0x3106, "cadash", arc)["rollen"]
check("Automat ohne eigene Datei: die Vorgaben aus der Arcade-Datei",
      b["t0"] == [("t", 0x131)] and b["start"] == [("t", 0x13b)], b)

ST.MISTER_INI = os.path.join(TMP, "MiSTer.ini")
check("keine MiSTer.ini: nach Namen", ST.nach_lage() is False)
with open(ST.MISTER_INI, "w") as f:
    f.write("[MiSTer]\n;gamepad_defaults=1\ngamepad_defaults=0 ; x\n")
check("gamepad_defaults=0", ST.nach_lage() is False)
with open(ST.MISTER_INI, "w") as f:
    f.write("[MiSTer]\ngamepad_defaults=1\n")
check("gamepad_defaults=1", ST.nach_lage() is True)

print("Test 3: gedrueckt?")
bel = ST.belegung(0x2dc8, 0x3106, "PSX", ST.aussehen("PSX", "x"))


def druck(*codes):
    p = bytearray(96)
    for c in codes:
        p[c >> 3] |= 1 << (c & 7)
    return p


r, s, h = ST.auswerten(bel, druck(0x130, 0x13a), {16: 1.0, 0: -0.94, 5: 1.0})
check("Tasten, Kreuz, Schulter auf einer Achse",
      set(r) == {"kreuz", "select", "rechts", "r2"}, r)
check("Stick in Zehnteln, Ruhe ist null",
      s == [-9, 0] and ST.auswerten(bel, druck(), {0: 0.11})[1] == [0, 0], s)
check("die Kuerzel sehen Select und die Richtung",
      h == {"select", "rechts"}, h)
check("eine halb gedrueckte Schulter zaehlt nicht",
      "r2" not in ST.auswerten(bel, druck(), {5: 0.4})[0]
      and "r2" not in ST.auswerten(bel, druck(), {5: -1.0})[0])

BLOCK = """I: Bus=0003 Vendor=%s Product=%s Version=0110
N: Name="%s"
H: Handlers=%s
B: PROP=0
B: EV=1b
B: KEY=%s

"""
geraete = os.path.join(TMP, "devices")
with open(geraete, "w") as f:
    f.write(BLOCK % ("2dc8", "3106", "Pad", "event3 js0",
                     "7fdb0000 0 0 0 0 0 0 0 0 0")
            + BLOCK % ("046d", "4023", "Tastatur", "sysrq kbd event0",
                       "ffff ffffffff ffffffff ffffffff")
            + BLOCK % ("0000", "0000", "MiSTer virtual input", "event2",
                       "7fdb0000 0 0 0 0 0 0 0 0 0"))
ST.GERAETE = geraete
check("nur das Pad, nie die Tastatur",
      [p[0] for p in ST.pads_suchen()] == ["/dev/input/event3"],
      ST.pads_suchen())
karte("input_046d_4023_v4.map", KREUZ)
check("... ausser sie ist in MiSTer als Pad belegt",
      len(ST.pads_suchen()) == 2)

print("Test 4: Kuerzel")
k = ST.Kuerzel()
hand = {"select", "hoch"}
check("kurz gedrueckt: nichts", k.pruefen(hand, 0.0) is None
      and k.pruefen(hand, 0.5) is None and k.pruefen(set(), 0.6) is None
      and k.pruefen(hand, 0.7) is None and k.pruefen(hand, 1.2) is None)
check("gehalten: einmal, nicht noch einmal",
      k.pruefen(hand, 1.4) == "tod_plus" and k.pruefen(hand, 5) is None)
k.pruefen(set(), 6)
check("danach wieder", k.pruefen({"select", "rechts"}, 7) is None
      and k.pruefen({"select", "rechts"}, 8) == "timer")
k.pruefen(set(), 9)
check("ohne Select oder schraeg: nichts",
      k.pruefen({"hoch"}, 10) is None and k.pruefen({"hoch"}, 12) is None
      and k.pruefen({"select", "hoch", "links"}, 13) is None
      and k.pruefen({"select", "hoch", "links"}, 15) is None)

print("Test 5: Timer und Todeszaehler")


class Server:
    def __init__(self, **cfg):
        self.cfg, self.frisch, self.ein = cfg, {}, []

    def einstellung(self, n):
        return self.cfg.get(n)

    def zuschauer(self):
        return 1

    def senden(self, was, daten):
        self.ein.append((was, daten))


uhr = [100.0]
datei = os.path.join(TMP, "z.json")
ST.Leser.start = lambda self: None          # hier gibt es keine Geraete
ST.Leser.join = lambda self, t=None: None


def neu(**cfg):
    return ST.Streamer(Server(**cfg), datei, lambda *a: None,
                       lambda s, *a: s, lambda: uhr[0])


st = neu(timer_art="hand")
st.spiel_beginnt("Eins", "SNES", "x")
st.aktion("tod_plus"), st.aktion("tod_plus")
st.spiel_beginnt("Zwei", "SNES", "x")
check("je Spiel ein eigener Stand", st.stand()["tode"] == 0)
st.aktion("tod_minus")
check("nie unter null", st.stand()["tode"] == 0)
st.spiel_beginnt("Eins", "SNES", "x")
check("beim naechsten Mal wieder da", st.stand()["tode"] == 2)
check("von Hand: der Timer steht", not st.stand()["laeuft"])
st.aktion("timer"), uhr.__setitem__(0, 110.0)
check("Timer laeuft", st.stand()["laeuft"] and st.stand()["ms"] == 10000)
st.aktion("timer"), uhr.__setitem__(0, 120.0)
check("Pause haelt ihn an", st.stand()["ms"] == 10000)
check("gesendet, was gilt",
      st.server.ein[-1][0] == "zaehler" and st.server.ein[-1][1]["tode"] == 2)
st2 = neu(timer_art="hand")
check("nach einem Neustart: Tode, Timer und Titel noch da, Timer steht",
      st2.stand()["tode"] == 2 and st2.stand()["ms"] == 10000
      and st2.stand()["titel"] == "Eins" and not st2.stand()["laeuft"],
      st2.stand())
st2.aktion("timer_null"), st2.aktion("tod_null")
check("auf null", st2.stand()["ms"] == 0 and st2.stand()["tode"] == 0)
check("Unbekanntes wird abgelehnt", st2.aktion("rm") is False)
st3 = neu(timer_art="spiel")
st3.spiel_beginnt("Drei", "NES", "x")
uhr[0] += 5
st3.spiel_endet()
uhr[0] += 50
check("mit dem Spiel mit: steht im Menue", st3.stand()["ms"] == 5000
      and ("pad", None) in st3.server.ein)
st3.spiel_beginnt("Drei", "NES", "x")
uhr[0] += 5
check("dasselbe Spiel laeuft weiter", st3.stand()["ms"] == 10000)
st3.spiel_beginnt("Vier", "NES", "x")
check("ein anderes faengt bei null an", st3.stand()["ms"] == 0)
for i in range(ST.Streamer.MERKEN + 5):
    st3.spiel = "NES|%d" % i
    st3.aktion("tod_plus")
check("die Datei waechst nicht endlos", len(st3.tode) == st3.MERKEN
      and "NES|0" not in st3.tode)
with open(datei, "w") as f:
    f.write("{kaputt")
check("eine kaputte Datei stoert nicht", neu().stand()["tode"] == 0)

print("Test 6: Twitch-Chat")
stimmen = []
c = ST.Chat("kanal", lambda w, n: stimmen.append((w, n)))
MSG = ":%s!x@x.tmi.twitch.tv PRIVMSG #kanal :%s"
for wer, text in (("anna", "1"), ("bert", " !2 "), ("cleo", "3 \U000e0000"),
                  ("dora", "12"), ("emil", "1 von 3 ist gut"), ("fred", "x1")):
    c.zeile(MSG % (wer, text))
check("nur reine Stimmen zaehlen",
      stimmen == [("anna", 1), ("bert", 2), ("cleo", 3)], stimmen)
check("PING wird beantwortet",
      c.zeile("PING :tmi.twitch.tv") == "PONG :tmi.twitch.tv\r\n")
check("Kanalname: auch als Adresse, sonst nichts",
      ST.kanal_name("https://www.twitch.tv/Mein_Kanal/") == "mein_kanal"
      and ST.kanal_name("#Kanal") == "kanal"
      and ST.kanal_name("a\r\nJOIN #b") == "" and ST.kanal_name(None) == ""
      and ST.kanal_name("mit leer") == "")
hier, dort = socket.socketpair()
stimmen[:] = []
c = ST.Chat("kanal", lambda w, n: stimmen.append((w, n)))
c._verbinden = lambda: hier
c.start()
dort.settimeout(5)
gelesen = b""
while gelesen.count(b"\r\n") < 2:
    gelesen += dort.recv(1000)
check("meldet sich namenlos und nur zum Lesen",
      re.fullmatch(rb"NICK justinfan\d+\r\nJOIN #kanal\r\n", gelesen),
      gelesen)
dort.sendall(b":x 366 y #kanal :End\r\n" + (MSG % ("gabi", "2")).encode()
             + b"\r\n:hans!x@y PRIVMSG #kan")
time.sleep(0.3)
dort.sendall(b"al :3\r\nPING :a\r\n:rest")
check("antwortet auf PING", dort.recv(100) == b"PONG :a\r\n")
check("verbunden, Stimme angekommen",
      c.verbunden and stimmen == [("gabi", 2), ("hans", 3)], stimmen)
c.halt.set()
c.join(5)
check("hoert auf, wenn die Abstimmung vorbei ist", not c.is_alive())

print("Test 7: Abstimmung")


class KeinChat:
    def __init__(self, kanal, stimme, log):
        self.verbunden, self.halt = False, threading.Event()

    def start(self):
        pass


SPIELE = [{"name": str(i), "system": "NES", "syskey": "NES", "art": str(i)}
          for i in range(3)]


def abst(sek=30):
    chef = neu(twitch_kanal="kanal")
    return ST.Abstimmung(chef, SPIELE, sek, KeinChat, lambda: uhr[0])


w = abst()
w.stimme("zu frueh", 1)
w.weiter()
check("ohne Chat laeuft die Zeit nicht", w.stand()["phase"] == "verbindet"
      and w.stand()["anzahl"] == 0)
w.chat.verbunden = True
w.weiter()
for wer, n in (("a", 1), ("b", 2), ("c", 2), ("a", 2), ("d", 9),
              ("c", 7)):
    w.stimme(wer, n)
w.weiter()
check("eine Stimme je Zuschauer, die letzte zaehlt",
      w.stand()["stimmen"] == [0, 3, 0], w.stand())
uhr[0] += 10
check("Restzeit", w.stand()["rest"] == 20, w.stand())
uhr[0] += 20
check("vorbei, der Sieger steht noch eine Weile",
      w.weiter() is False and w.stand()["sieger"] == 1
      and w.chat.halt.is_set())
w.stimme("spaet", 1)
check("danach zaehlt nichts mehr", w.stand()["anzahl"] == 3)
uhr[0] += w.ZEIGEN
check("dann ist Schluss", w.weiter() is True)
w.beenden()
check("und das Overlay raeumt auf", w.chef.server.ein[-1] == ("wahl", None))
sieger = set()
for _ in range(60):
    w = abst(10)
    w.chat.verbunden = True
    w.weiter()
    w.stimme("a", 1), w.stimme("b", 3)
    uhr[0] += 10
    w.weiter()
    sieger.add(w.sieger)
check("Gleichstand wird gelost, nur unter den Ersten", sieger == {0, 2},
      sieger)
w = abst(10)
w.chat.verbunden = True
w.weiter()
uhr[0] += 10
w.weiter()
check("keine Stimme, kein Sieger", w.phase == "ende" and w.sieger is None)
w = abst()
uhr[0] += w.FRIST + 1
w.weiter()
check("kein Chat: nach einer Weile Schluss", w.phase == "fehler"
      and w.FRIST <= 15)
chef = neu(twitch_kanal="kanal", wahl_sekunden="quatsch")
ST.Abstimmung.__init__.__defaults__ = (KeinChat, lambda: uhr[0])
check("Dauer mit Grenzen", chef.abstimmen(SPIELE).dauer == 60
      and neu(wahl_sekunden=1).abstimmen(SPIELE).dauer == 10
      and neu(wahl_sekunden=9999).abstimmen(SPIELE).dauer == 300)

print("Test 8: Server")
frei = socket.socket()
frei.bind(("127.0.0.1", 0))
port = frei.getsockname()[1]
frei.close()
srv = SRV.StreamServer(os.path.join(TMP, "art"), port=port, host="127.0.0.1",
                       config_path=os.path.join(TMP, "cfg.json"))
neue = ("show_pad", "pad_kuerzel", "show_timer", "show_tode")
check("ab Werk alles aus", not any(srv.einstellung(n) for n in neue)
      and srv.einstellung("twitch_kanal") == "")
check("Server startet", srv.start())
st = ST.Streamer(srv, os.path.join(TMP, "z2.json"), lambda *a: None,
                 lambda s, *a: s, lambda: uhr[0])
URL = "http://127.0.0.1:%d" % port


def post(pfad, daten, kopf="application/json"):
    try:
        with urllib.request.urlopen(urllib.request.Request(
                URL + pfad, json.dumps(daten).encode(),
                {"Content-Type": kopf}), timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


check("Bedienseite", b"tod_plus" in urllib.request.urlopen(
    URL + "/steuern", timeout=5).read())
check("Knopf wirkt", post("/steuern", {"aktion": "tod_plus"}) == 200
      and st.stand()["tode"] == 1)
check("fremde Webseiten nicht (kein JSON-Kopf)",
      post("/steuern", {"aktion": "tod_plus"}, "text/plain") == 400
      and st.stand()["tode"] == 1)
check("Unsinn wird abgelehnt", post("/steuern", {"aktion": 5}) == 400
      and post("/steuern", ["x"]) == 400
      and post("/steuern", {"aktion": "gibtsnicht"}) == 400)
st.aktion("timer")
uhr[0] += 42
srv.senden("wahl", {"phase": "laeuft"})


def gruss():
    r = urllib.request.urlopen(URL + "/events", timeout=5)
    t, bis = b"", time.time() + 5
    while (b"event: zaehler" not in t or not t.endswith(b"\n\n")) \
            and echte_zeit() < bis:
        t += r.read1(65536)
    return r, dict(re.findall(r"event: (\w+)\ndata: (.*)\n", t.decode()))


r, g = gruss()
check("wer spaeter dazukommt, sieht den Timer von jetzt",
      json.loads(g["zaehler"])["ms"] == 42000, g.get("zaehler"))
check("... und die laufende Abstimmung",
      json.loads(g["wahl"]) == {"phase": "laeuft"})
check("die Zuschauer werden gezaehlt", srv.zuschauer() == 1)
r.close()


class Schlange(list):
    def qsize(self):
        return len(self)

    def put_nowait(self, m):
        self.append(m)


q = Schlange()
q.__class__.__hash__ = lambda self: id(self)
srv._clients = {q}
for i in range(50):
    srv.senden("pad", {"i": i})
srv.senden("wahl", None)
srv.senden("pad", None)
check("ein langsamer Browser staut nur wenige Tastenbilder",
      len(q) == srv.PAD_STAU + 2 and "wahl" in q[-2] and "null" in q[-1],
      len(q))
srv._clients = set()
srv.stop()

print("Test 9: Zufalls-Zock")
POOL = [("Ein ziemlich langer Spieltitel Nummer %d" % i, "SNES",
         ("/f/%d.sfc" % i, ".sfc", "SNES", None, None)) for i in range(9)]


class Ende(BaseException):
    pass


def zock(breite, hoehe, tasten, streamer, sprache="de", rand=(6, 6)):
    """Spielt Tasten vor -> (Bilder, gestartet)"""
    H.set_screen(breite, hoehe)
    f = H.make_frontend(1)
    TR.CURRENT_LANG = sprache
    fm.OVERSCAN_X, fm.OVERSCAN_Y = rand
    f.streamer = streamer
    f._attract_games_pool = lambda: list(POOL)
    f.cover_quelle = lambda *a, **k: "cover"
    fm.ART.get_scaled = lambda p, w, h, *a, **k: (w, h, None)
    bild, bilder, start = [], [], []
    f.blit = lambda x, y, w, h, pix: bild.append((x, y, w, h, "<cover>"))
    fm.load_ziehung_spannung = lambda: 0
    fm.zufallszock_load_played = lambda: (set(), None)
    fm.ZA.laden = lambda *a, **k: None
    text0, clear0 = f.fb.text, f.fb.clear

    def text(x, y, s, scale=1, *a, **k):
        bild.append((x, y, len(s) * 8 * scale, 8 * scale, s))
        return text0(x, y, s, scale, *a, **k)

    def clear(*a, **k):
        del bild[:]
        return clear0(*a, **k)

    folge = iter(tasten)

    def lesen(timeout=None):
        bilder.append((list(bild), timeout))
        t = next(folge, Ende)
        if t is Ende:
            raise Ende()
        return t(f) if callable(t) else t
    f.fb.text, f.fb.clear, f.inp.read_action = text, clear, lesen
    f._zufallszock_starten = lambda pick: start.append(pick)
    try:
        f.draw_zufallszock_screen()
        zurueck = True
    except Ende:
        zurueck = False
    return bilder, start, zurueck, f


def ueberlappt(bild):
    return [(s, s2) for i, (x, y, w, h, s) in enumerate(bild)
            for (x2, y2, w2, h2, s2) in bild[i + 1:]
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h]


def worte(bild):
    return [z[4] for z in bild[0]]


for grund, streamer in (("ohne Overlay", None),
                        ("ohne Kanal", neu(twitch_kanal=""))):
    b9 = zock(320, 240, [], streamer)[0][0]
    check("%s: keine Chat-Zeile, wartet wie bisher" % grund,
          not any(TR.t("wahl_option") in s for s in worte(b9))
          and b9[1] is None, worte(b9))

mit = neu(twitch_kanal="kanal", wahl_sekunden=10)
for sprache in ("de", "en"):
    for br, ho in ((320, 240), (640, 480), (1280, 720), (1920, 1080)):
        schlecht = []
        for rand in (0, 6, 8) if br < 1280 else (0, 6):
            folge = ["down"] * 4 + ["ok"]
            bs, _s, _z, f = zock(br, ho, folge, mit, sprache, (rand, rand))
            for bild, _t in (bs[0], bs[-1]):
                if ueberlappt(bild) or any(
                        y + h > ho or (s == "<cover>" and x + w > br)
                        for x, y, w, h, s in bild):
                    schlecht.append((rand, ueberlappt(bild)[:1]))
            if not any(TR.t("wahl_option") in s for s in worte(bs[0])) \
                    or not any(TR.t("zufallszock_option_back") in s
                               for s in worte(bs[0])):
                schlecht.append((rand, "Zeile fehlt"))
        check("%s %dx%d: nichts uebereinander, alles im Bild"
              % (sprache, br, ho), not schlecht, schlecht[:3])


def verbinden(f):
    f._zock_wahl_lauf.chat.verbunden = True


def stimmt(f):
    for i, n in enumerate((2, 2, 1)):
        f._zock_wahl_lauf.stimme("z%d" % i, n)


def spaeter(sek):
    def tun(f):
        uhr[0] += sek
    return tun


oben = ["down"] * 4 + ["ok"]
bs, start, zurueck, f = zock(1920, 1080, oben + [
    verbinden, stimmt, None, spaeter(10), None, spaeter(5), None], mit)
check("waehrend der Abstimmung wird regelmaessig neu gemalt",
      bs[5][1] == 0.5 and bs[4][1] is None, [b9[1] for b9 in bs])
alles = " ".join(worte(bs[8]))
check("Stimmen und Restzeit stehen da",
      re.search(r"2:\s+2  ", alles) and re.search(r"1:\s+1  ", alles)
      and "3 Stimmen" in alles, alles)
check("der Sieger startet, genau dieses Spiel", len(start) == 1 and zurueck
      and start[0][1] in " ".join(worte(bs[1])[2:4]), start)
check("danach ist aufgeraeumt", f._zock_wahl == ()
      and f._zock_wahl_lauf is None and mit.server.ein[-1][0] == "wahl"
      and mit.server.ein[-1][1] is None)
check("Stand ist ein Tupel - nur das bekommt die Roehre",
      type(fm.Frontend._zock_wahl) is tuple)

bs, start, zurueck, f = zock(1920, 1080, oben + [
    verbinden, stimmt, None, "back", None], mit)
check("ESC bricht nur die Abstimmung ab", not start and not zurueck
      and f._zock_wahl == () and any(
          TR.t("wahl_option") in s for s in worte(bs[-1])))
bs, start, zurueck, f = zock(1920, 1080, oben + [
    verbinden, None, spaeter(10), None, spaeter(5), None], mit)
check("ohne Stimmen startet nichts", not start and f._zock_wahl == ())


def kopie(f):
    f._zock_wahl_lauf.pid = -1      # so sieht es der Roehrenprozess


bs, start, zurueck, f = zock(1920, 1080, oben + [
    verbinden, stimmt, None, kopie, spaeter(100), None, None], mit)
check("die Kopie fuer die Roehre zeichnet nur", not start
      and dict(f._zock_wahl)["phase"] == "laeuft", f._zock_wahl)
bs, start, zurueck, f = zock(1920, 1080, ["down"] * 5 + ["ok"], mit)
check("Zurueck steht jetzt eine Zeile tiefer", zurueck and not start)
quelle = lies("frontend", "frontend.py")
ab = quelle.index("def _zufallszock_start_screen")
check("Starten von Hand geht denselben Weg",
      "self._zufallszock_starten(pick)" in quelle[ab:ab + 9000])

# Spielstart meldet sich, die Vorfuehrung nie
f = H.make_frontend(1)
gemeldet = []


class Merker:
    def spiel_beginnt(self, *a):
        gemeldet.append(a)
        raise RuntimeError("darf nichts stoeren")

    def spiel_endet(self):
        gemeldet.append("ende")


f.streamer = Merker()
f._streamer_spiel(True, "X", "NES", "p", 5)
f._streamer_spiel(False, vorfuehrung=5)
check("Vorfuehrung: nichts", gemeldet == [])
f._streamer_spiel(True, "X", "NES", "p")
f._streamer_spiel(False)
check("Spiel: Beginn und Ende, ein Fehler stoert den Start nicht",
      gemeldet == [("X", "NES", "p"), "ende"], gemeldet)
ab = quelle.index("    def run_core(")
lauf = quelle[ab:quelle.index("\n    def ", ab + 10)]
check("... und beides steht in run_core()",
      lauf.count("self._streamer_spiel(") == 2)

print("Test 10: Seiten")
admin, overlay = lies("frontend", "stream_admin.html"), lies(
    "frontend", "stream_overlay.html")
felder = re.findall(r'"(\w+)"', admin[admin.index("const F = ["):].split(
    "];")[0])
check("jede Einstellung der Seite kennt der Server",
      set(felder) <= set(SRV.DEFAULT_CONFIG),
      set(felder) - set(SRV.DEFAULT_CONFIG))
check("... und jede des Servers steht auf der Seite",
      set(SRV.DEFAULT_CONFIG) <= set(felder),
      set(SRV.DEFAULT_CONFIG) - set(felder))
sammeln = admin[admin.index("function collect"):admin.index("let t=null")]
check("jedes Feld gibt es und wird gespeichert",
      all('id="%s"' % n in admin and n + ":" in sammeln for n in felder),
      [n for n in felder if n + ":" not in sammeln])
pads = overlay[overlay.index("const PADS={"):overlay.index(
    "function arcadePad")]
teile = dict(re.findall(r"\n  (\w+):(\{h:.*?)(?=\n  \w+:\{h:|\n\};)", pads,
                        re.S))
fehlt = []
for look, tasten, _n, _p in list(ST.SYSTEME.values()) + [ST.ALLGEMEIN]:
    stueck = teile.get(look, "")
    da = set(re.findall(r"\['(\w+)'", stueck))
    if "...kreuz(" in stueck:
        da |= set(ST.RICHTUNGEN)
    if "...ss(" in stueck:
        da |= {"select", "start"}
    for r in tasten.replace("+", " ").split() + list(ST.RICHTUNGEN):
        if r not in da and (look, r) not in (
                ("tg16", "run"), ("neogeo", "coin")):
            fehlt.append((look, r))
check("jedes Pad hat jede Taste gezeichnet", not fehlt, fehlt)
check("das Overlay kennt alle drei Ereignisse", all(
    "addEventListener('%s'" % e in overlay for e in (
        "pad", "zaehler", "wahl")))
check("Titel gehen nie als HTML hinein",
      overlay.count("innerHTML") == lies(
          "frontend", "stream_overlay.html").count("innerHTML")
      and "innerHTML=p.u" in overlay and "innerHTML=w" not in overlay
      and "innerHTML=g" not in overlay)
for s in ("wahl_option", "wahl_verbindet", "wahl_laeuft", "wahl_sieger",
          "wahl_keine", "wahl_fehler", "wahl_hinweis", "wahl_overlay",
          "zaehler_tode"):
    if set(TR.TRANSLATIONS.get(s, ())) != {"de", "en"}:
        check("Text " + s, False)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("ALLES GRUEN")
