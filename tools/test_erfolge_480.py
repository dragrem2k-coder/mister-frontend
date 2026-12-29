#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 480: RetroAchievements fuer Dragend PC (fe/pc_erfolge.py), ueber die
echte Verwaltung, und das OBS-Passwort bleibt am MiSTer."""
import http.client
import json
import os
import re
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(WURZEL, "frontend"))
import _ra_nachbau as NB                                  # noqa: E402
import fe.pc_erfolge as PCE                               # noqa: E402
import fe.retroachievements as RA                         # noqa: E402
import fe.verwaltung as VW                                # noqa: E402
import stream_server as SRV                               # noqa: E402

rot = 0


def ok(was, gut, mehr=""):
    global rot
    print("%s %s%s" % ("OK  " if gut else "FEHL", was,
                       "" if gut else "  -> %r" % (mehr,)))
    rot += not gut


W = tempfile.mkdtemp(prefix="erf_")
ra = NB.einrichten(RA, PCE, W)
v = VW.Verwaltung(VW.Bestand([], lambda: []), port=0, host="127.0.0.1",
                  pin_fn=lambda: None)
v.start()
PORT = v._httpd.server_address[1]
alles = b""


def frage(weg, port=None, methode="GET", daten=None):
    global alles
    c = http.client.HTTPConnection("127.0.0.1", port or PORT, timeout=10)
    c.request(methode, weg, None if daten is None else json.dumps(daten),
              {"Content-Type": "application/json", "X-Dragend": "1"})
    r = c.getresponse()
    roh = r.read()
    alles += roh
    c.close()
    try:
        return r.status, json.loads(roh.decode("utf-8"))
    except ValueError:
        return r.status, roh


try:
    print("Uebersicht")
    st, d = frage("/api/erfolge")
    sp = {s["nr"]: s for s in d["spiele"]}
    ok("alle Spiele, auch das ohne Erfolg", st == 200 and d["an"] and set(sp)
       == {228, 10, 724, 33, 900}, d)
    ok("Softcore und Hardcore getrennt", (sp[228]["sc"], sp[228]["hc"],
       sp[228]["max"]) == (4, 2, 6) and (sp[900]["sc"], sp[900]["max"])
       == (0, 12), sp[228])
    ok("zuletzt gespielt zuerst, auch wenn ein Erfolg aelter ist",
       [s["nr"] for s in d["spiele"]] == [724, 900, 228, 33, 10],
       [(s["nr"], s["zeit"]) for s in d["spiele"]])
    ok("Auszeichnung", (sp[10]["art"], sp[724]["art"], sp[228]["art"])
       == ("mastered", "completed", ""), sp)
    ok("Profil nur mit Zahlen", d["profil"] == {
        "punkte": 2717, "softcore": 3941, "rang": 48937,
        "seit": "2026-03-18"}, d["profil"])
    n = len(ra.fragen)
    frage("/api/erfolge")
    ok("gemerkt: keine neue Frage an RA", len(ra.fragen) == n)
    frage("/api/erfolge?neu=1")
    ok("mit neu=1 frisch", len(ra.fragen) == n + 3, ra.fragen[n:])
    ra.ohne_zuletzt = True
    ok("ohne die Liste der gespielten geht der Rest", len(frage(
        "/api/erfolge?neu=1")[1]["spiele"]) == 4)
    ra.ohne_zuletzt = False
    ra.weg = True
    st, d = frage("/api/erfolge?neu=1")
    ok("RA weg: der letzte Stand, als alt gekennzeichnet", st == 200
       and d["alt"] and len(d["spiele"]) == 4, (st, d))
    PCE._alle.clear()
    st, d = frage("/api/erfolge")
    ok("RA weg und nichts gemerkt: ein klarer Fehler", st == 400
       and d["fehler"] == "RA antwortet nicht", (st, d))
    ra.weg = False

    print("Ein Spiel")
    st, d = frage("/api/erfolge_spiel?nr=228")
    e = d["erfolge"]
    ok("alle Erfolge in der Reihenfolge von RA", st == 200 and [
        z[0] for z in e] == [z[0] for z in NB.ERFOLGE] and not d["alt"], d)
    ok("frei, Datum und Hardcore", [(z[4], z[6]) for z in e] == [
        (True, True), (True, False), (True, False), (True, True),
        (False, False), (False, False)] and e[0][5] and e[4][5] is None, e)
    n = len(ra.fragen)
    ok("gemerkt", not frage("/api/erfolge_spiel?nr=228")[1]["alt"]
       and len(ra.fragen) == n)
    ok("nichts in Dragends Dateien geschrieben", not os.path.exists(
        RA.RA_ACHIEVEMENTS_CACHE_FILE))
    with open(RA.RA_ACHIEVEMENTS_CACHE_FILE, "w") as f:
        json.dump({"55": {"ts": 1, "data": [
            ["Alt", "", 5, "101", True, "2026-01-01 10:00:00"]]}}, f)
    with open(RA.RA_ACHIEVEMENTS_CACHE_FILE, "rb") as f:
        vorher = f.read()
    d = frage("/api/erfolge_spiel?nr=55")[1]
    ok("was Dragend schon weiss, kommt sofort (auch das alte Format)",
       d["alt"] and d["erfolge"][0][0] == "Alt"
       and d["erfolge"][0][6] is False and len(ra.fragen) == n, d)
    d = frage("/api/erfolge_spiel?nr=55&neu=1")[1]
    with open(RA.RA_ACHIEVEMENTS_CACHE_FILE, "rb") as f:
        ok("frisch nachgeholt, Dragends Datei bleibt", len(d["erfolge"])
           == 24 and f.read() == vorher, len(d["erfolge"]))
    ok("falsche Nummern", [frage("/api/erfolge_spiel" + x)[0] for x in (
        "", "?nr=x", "?nr=0", "?nr=-3")] == [400] * 4)

    print("Icons")
    with open(os.path.join(PCE.BADGE_DIR, "101.png"), "wb") as f:
        f.write(NB.png((255, 0, 0)))
    with open(os.path.join(PCE.BADGE_DIR, "102.png"), "wb") as f:
        f.write(b"<html>kaputt")
    with open(os.path.join(W, "geheim.png"), "wb") as f:
        f.write(NB.png((0, 0, 0)))
    n = len(ra.fragen)
    ok("vorhandenes Icon", frage("/api/ra_symbol?name=101") == (
        200, NB.png((255, 0, 0))))
    ok("fehlt oder kaputt: 404, der MiSTer laedt nichts nach",
       [frage("/api/ra_symbol?name=" + x)[0] for x in ("102", "103")]
       == [404, 404] and len(ra.fragen) == n
       and not os.path.exists(os.path.join(PCE.BADGE_DIR, "103.png")))
    ok("kein Weg hinaus", [frage("/api/ra_symbol?name=" + x)[0] for x in (
        "../geheim", "..%2Fgeheim", "", "a.b", "C:x")] == [400] * 5)

    print("Zugang")
    ok("Name und Schluessel verlassen den MiSTer nie",
       NB.SCHLUESSEL.encode() not in alles and NB.NAME.encode()
       not in alles and b"privat" not in alles)
    open(RA.RA_DISABLED_FLAG, "w").close()
    ok("ausgeschaltet", frage("/api/erfolge")[1] == {
        "an": False, "grund": "aus"}
       and frage("/api/erfolge_spiel?nr=228")[0] == 400)
    os.remove(RA.RA_DISABLED_FLAG)
    os.remove(RA.RA_CONFIG_FILE)
    ok("nicht eingerichtet", frage("/api/erfolge")[1] == {
        "an": False, "grund": "zugang"})
    v.pin_fn = lambda: "1234"
    ok("mit PIN: ohne sie nichts", [frage(x)[0] for x in VW.ERFOLG_WEGE]
       == [401] * 3)
    v.pin_fn = lambda: None

    print("OBS-Passwort")
    datei = os.path.join(W, "stream.json")
    with open(datei, "w") as f:
        json.dump({"obs_password": "ganzgeheim", "obs_host": "10.0.0.3"}, f)

    class Ohne(SRV.StreamServer):
        gesendet = ()

        def _obs(self):
            SRV._obs_switch_scene = lambda *a: setattr(self, "gesendet", a)
            self.obs_switch_to_game()
            return self.gesendet
    s = Ohne(os.path.join(W, "art"), port=0, host="127.0.0.1",
             config_path=datei)
    s.start()
    p2 = s._httpd.server_address[1]
    alles = b""

    def gespeichert():
        with open(datei) as f:
            return json.load(f)["obs_password"]
    d = frage("/config", p2)[1]
    ok("/config nennt es nicht mehr, sagt aber, dass es da ist",
       d["obs_password"] == "" and d["obs_password_da"] is True
       and d["obs_host"] == "10.0.0.3", d)
    c = http.client.HTTPConnection("127.0.0.1", p2, timeout=5)
    c.request("GET", "/events")
    r = c.getresponse()
    kopf = b"".join(r.readline() for _ in range(6))
    d = frage("/config", p2, "POST", {"obs_password": "", "scale": 120})[1]
    ok("leer geschickt: das alte bleibt, alles andere gilt", d["scale"]
       == 120 and gespeichert() == "ganzgeheim"
       and "obs_password_da" not in json.load(open(datei)), d)
    kopf += r.readline() + r.readline()
    c.close()
    ok("auch /events verraet nichts", b'"scale": 120' in kopf
       and b"ganzgeheim" not in kopf and b"ganzgeheim" not in alles, kopf)
    s._config.update(obs_control_enabled=True, obs_game_scene="Spiel")
    ok("zu OBS geht das echte", s._obs()[2] == "ganzgeheim", s._obs())
    frage("/config", p2, "POST", {"obs_password": "neues"})
    ok("ein neues wird uebernommen", gespeichert() == "neues"
       and b"neues" not in alles.replace(b"ra_neues", b""))
    s.stop()
    s._httpd.server_close()
    seite = open(os.path.join(WURZEL, "frontend", "stream_admin.html"),
                 encoding="utf-8").read()
    ok("die Seite sagt es an", "c.obs_password_da" in seite
       and not re.search(r'\$\("obs_password"\)\.value = ', seite))
finally:
    v.stop()
    shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not rot else "%d ROT" % rot))
sys.exit(1 if rot else 0)
