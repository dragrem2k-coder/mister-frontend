#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town - Dragend schreibt in einen Discord-Kanal (Build 399).

NUTZER: "Wäre es möglich eine Art Dragend town zu machen? ... mit
Nickname ... Ra achviements vergleichen, oder man darüber sich zum
netplay ... verabreden kann?" - Stufe 1: ein Discord-Webhook.

GEPRUEFT WIRD:
  1. Adresse: nur echte Discord-Webhooks, gekuerzt angezeigt.
  2. Einstellungen: Vorgabe alles AUS, kaputte Datei = Vorgabe,
     .tmp + os.replace(), Spitzname gesaeubert.
  3. Nachrichten: keine Erwaehnungen ("@everyone" pingt niemanden),
     keine Formatierung aus Spielnamen, hoechstens TEXT_MAX Zeichen.
  4. Senden: 429 -> einmal warten und noch einmal; Fehler ohne
     Absturz; im Protokoll steht die Adresse NIE ganz.
  5. Sender: eigener Faden, Abstand, volle Warteschlange.
  6. Town: Schalter AUS -> nichts; dasselbe Spiel nur alle 15 Minuten.
  7. Frontend: Vorfuehrung meldet nichts, Systemmenue (Schalter erst
     nach der Einrichtung), Testnachricht, Mitspieler suchen.
  8. Verwaltung im Browser: Adresse nur gekuerzt, falsche Adresse 400,
     entfernen, Testnachricht.
  9. Geheimnis: nicht in Sicherungen, im Fehlerbericht geschwaerzt.

Ausfuehren:
    python3 tools/test_town.py
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                  # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.town as TOWN                                # noqa: E402
import fe.menu as MENU                                # noqa: E402
import fe.translations as TR                          # noqa: E402
import fe.verwaltung as VW                            # noqa: E402
import fe.sicherung as SI                             # noqa: E402
import fe.fehlerbericht as FB                         # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


GEHEIM = "AbCdEfGhIjKlMnOpQrStUvWxYz_-0123456789geheim"
HOOK = "https://discord.com/api/webhooks/123456789012345678/" + GEHEIM

TMP = tempfile.mkdtemp(prefix="town_")
DATEI = os.path.join(TMP, "frontend", "town.json")
_alt = (TOWN.DATEI, TOWN.LOG, TOWN.urllib.request.urlopen)
PROTOKOLL = []
TOWN.LOG = PROTOKOLL.append
TOWN.DATEI = DATEI


class Antwort(object):
    status = 204

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Netz(object):
    """Attrappe fuer urlopen: eine Liste von Antworten (Zahl = Status
    eines HTTPError, "weg" = nicht erreichbar, None = 204)."""

    def __init__(self, *antworten):
        self.antworten = list(antworten)
        self.anfragen = []

    def __call__(self, req, timeout=None):
        self.anfragen.append(req)
        a = self.antworten.pop(0) if self.antworten else None
        if a is None:
            return Antwort()
        if a == "weg":
            raise urllib.error.URLError("keine Verbindung")
        koerper = b'{"retry_after": 0.5}' if a == 429 else b"{}"
        raise urllib.error.HTTPError(req.full_url, a, "x", {},
                                     io.BytesIO(koerper))


def text_von(req):
    return json.loads(req.data.decode("utf-8"))


class SenderAttrappe(object):
    def __init__(self):
        self.gesendet = []

    def senden(self, url, text):
        self.gesendet.append((url, text))
        return True


try:
    # -----------------------------------------------------------------
    print("Test 1: die Adresse")
    # -----------------------------------------------------------------
    check("echter Webhook (auch ptb/canary/discordapp)", all(
        TOWN.webhook_gueltig(u) for u in (
            HOOK, HOOK.replace("discord.com", "ptb.discord.com"),
            HOOK.replace("discord.com", "canary.discord.com"),
            HOOK.replace("discord.com", "discordapp.com"), " " + HOOK + "\n")))
    check("alles andere nicht", not any(TOWN.webhook_gueltig(u) for u in (
        "", None, 42, HOOK.replace("https", "http"),
        HOOK.replace("discord.com", "discord.com.evil.de"),
        "https://evil.de/api/webhooks/123456789012345678/" + GEHEIM,
        HOOK + "/extra", HOOK + "?x=1",
        "https://discord.com/api/webhooks/123456789012345678/kurz",
        "https://discord.com/api/webhooks/abc/" + GEHEIM)))
    m = TOWN.maskiert(HOOK)
    check("gekuerzt: nur 4 Ziffern, kein Schluessel",
          m == "discord.com/api/webhooks/1234…/****" and GEHEIM not in m
          and "123456789012345678" not in m, m)
    check("keine Adresse: leer", TOWN.maskiert("quatsch") == ""
          and TOWN.maskiert(None) == "")

    # -----------------------------------------------------------------
    print()
    print("Test 2: die Einstellungen")
    # -----------------------------------------------------------------
    d = TOWN.laden()
    check("ohne Datei: alles AUS, nicht eingerichtet",
          d == TOWN.vorgaben() and not TOWN.eingerichtet(d)
          and not any(TOWN.an(s, d) for s in TOWN.SCHALTER))
    check("ohne Datei: nichts angelegt", not os.path.exists(DATEI))
    os.makedirs(os.path.dirname(DATEI))
    for kaputt in ("{", "[1,2]", '"x"'):
        with open(DATEI, "w") as f:
            f.write(kaputt)
        if TOWN.laden() != TOWN.vorgaben():
            break
    check("kaputte Datei: Vorgaben", TOWN.laden() == TOWN.vorgaben())
    with open(DATEI, "w") as f:
        json.dump({"webhook": "https://evil.de/x", "name": "x",
                   "spielt": "ja", "erfolge": 1, "netplay": True}, f)
    d = TOWN.laden()
    check("falsche Adresse und Nicht-Wahrheitswerte zaehlen nicht",
          d["webhook"] == "" and d["spielt"] is False
          and d["erfolge"] is False and d["netplay"] is True)
    check("Schalter AN, aber nicht eingerichtet: aus",
          not TOWN.an("netplay", d))
    check("Spitzname gesaeubert", TOWN.name_saeubern(
        "  Drag\x00rem \n  der\tGrosse " + "x" * 40)
        == ("Dragrem der Grosse " + "x" * 40)[:TOWN.NAME_MAX])
    check("ohne Spitzname: Ersatz", TOWN.anzeigename({"name": ""})
          == "Dragend-Spieler")
    gespeichert = TOWN.speichern({"webhook": HOOK, "name": "Dragrem",
                                  "spielt": True, "fremd": 1})
    with open(DATEI, encoding="utf-8") as f:
        roh = json.load(f)
    check("speichern: nur bekannte Schluessel, kein .tmp uebrig",
          gespeichert and set(roh) == set(TOWN.vorgaben())
          and not os.path.exists(DATEI + ".tmp"))
    check("umschalten: AN -> AUS -> AN",
          TOWN.umschalten("spielt") is False
          and TOWN.umschalten("spielt") is True
          and TOWN.laden()["spielt"] is True
          and TOWN.laden()["webhook"] == HOOK)
    check("eingerichtet + AN", TOWN.an("spielt") and not TOWN.an("erfolge"))
    nicht = TOWN.speichern(TOWN.vorgaben(), os.path.join(DATEI, "x.json"))
    check("Speichern scheitert: False, kein Absturz", nicht is False)

    # -----------------------------------------------------------------
    print()
    print("Test 3: die Nachrichten")
    # -----------------------------------------------------------------
    e = TOWN.entschaerfen("@everyone *fett* _x_ `c` [l](u) <@123>")
    check("keine Erwaehnung, keine Formatierung",
          "@everyone" not in e and "@​everyone" in e
          and "\\*fett\\*" in e and "\\_x\\_" in e and "\\`c\\`" in e
          and "\\[l\\]\\(u\\)" in e, e)
    n = json.loads(TOWN.nutzlast("x" * 5000).decode("utf-8"))
    check("Nutzlast: Absender, KEINE Erwaehnungen erlaubt, gekuerzt",
          n["username"] == "Dragend Town"
          and n["allowed_mentions"] == {"parse": []}
          and len(n["content"]) == TOWN.TEXT_MAX)

    # -----------------------------------------------------------------
    print()
    print("Test 4: senden")
    # -----------------------------------------------------------------
    netz = Netz(None)
    ok, st = TOWN.senden_jetzt(HOOK, "hallo", oeffnen=netz)
    r = netz.anfragen[0]
    check("ok: POST an den Webhook, JSON, eigener User-Agent",
          ok and r.get_method() == "POST"
          and r.full_url.startswith(HOOK)
          and r.get_header("Content-type") == "application/json"
          and r.get_header("User-agent") == TOWN.USER_AGENT
          and text_von(r)["content"] == "hallo")
    geschlafen = []
    netz = Netz(429, None)
    ok, st = TOWN.senden_jetzt(HOOK, "x", oeffnen=netz,
                               schlaf=geschlafen.append)
    check("429: retry_after abgewartet, einmal wiederholt",
          ok and geschlafen == [0.5] and len(netz.anfragen) == 2)
    netz = Netz(429, 429)
    ok, st = TOWN.senden_jetzt(HOOK, "x", oeffnen=netz, schlaf=lambda s: 0)
    check("429 zweimal: aufgegeben (nicht endlos)",
          not ok and st == 429 and len(netz.anfragen) == 2)
    netz = Netz(404)
    ok, st = TOWN.senden_jetzt(HOOK, "x", oeffnen=netz)
    check("404 (Webhook geloescht): nicht wiederholt",
          not ok and st == 404 and len(netz.anfragen) == 1)
    ok, st = TOWN.senden_jetzt(HOOK, "x", oeffnen=Netz("weg"))
    check("kein Netz: False, kein Absturz", not ok and st == 0)
    netz = Netz()
    ok, st = TOWN.senden_jetzt("", "x", oeffnen=netz)
    check("keine/falsche Adresse: gar nicht erst gesendet",
          not ok and st == 0 and netz.anfragen == []
          and TOWN.senden_jetzt("https://evil.de/x", "x", oeffnen=netz)[0]
          is False and netz.anfragen == [])
    check("im Protokoll steht die Adresse nie ganz",
          PROTOKOLL and not any(GEHEIM in z or "123456789012345678" in z
                                for z in PROTOKOLL), PROTOKOLL[-2:])

    # -----------------------------------------------------------------
    print()
    print("Test 5: der Sender (eigener Faden)")
    # -----------------------------------------------------------------
    uhr = [0.0]
    pausen = []

    def schlaf(s):
        pausen.append(round(s, 2))
        uhr[0] += s
    netz = Netz(None, "weg", None)
    s = TOWN.Sender(oeffnen=netz, schlaf=schlaf, uhr=lambda: uhr[0])
    check("falsche Adresse / leerer Text: abgelehnt",
          not s.senden("https://evil.de/x", "a") and not s.senden(HOOK, ""))
    for i in range(3):
        s.senden(HOOK, "n%d" % i)
    check("alle drei abgearbeitet (einer scheiterte)", s.warten(5.0)
          and s.gesendet == 2 and s.fehler == 1, (s.gesendet, s.fehler))
    check("der Reihe nach, mit Abstand",
          [text_von(r)["content"] for r in netz.anfragen]
          == ["n0", "n1", "n2"] and pausen == [TOWN.ABSTAND] * 2, pausen)
    voll = TOWN.Sender(oeffnen=Netz())
    voll._faden = type("F", (), {"is_alive": lambda self: True})()
    angenommen = [voll.senden(HOOK, "x")
                  for _ in range(TOWN.WARTESCHLANGE_MAX + 3)]
    check("volle Warteschlange: verworfen statt blockiert",
          angenommen.count(True) == TOWN.WARTESCHLANGE_MAX
          and angenommen[-1] is False)

    # -----------------------------------------------------------------
    print()
    print("Test 6: was die Town meldet")
    # -----------------------------------------------------------------
    TOWN.speichern({"webhook": HOOK, "name": "@Dragrem"})
    jetzt = [1000.0]
    sa = SenderAttrappe()
    tw = TOWN.Town(sender=sa, uhr=lambda: jetzt[0])
    fn = (lambda n, sp, sy: "%s|%s|%s" % (n, sp, sy))
    check("alle Schalter AUS: nichts",
          not tw.spielt(fn, "SMW", "SNES") and not tw.netplay(fn, "a", "b")
          and not tw.erfolg(lambda *a: "x", "t", 5, "s") and sa.gesendet == [])
    TOWN.speichern({"webhook": HOOK, "name": "@Dragrem", "spielt": True,
                    "erfolge": True, "netplay": True})
    check("spielt: gemeldet, Werte entschaerft",
          tw.spielt(fn, "@everyone", "SNES")
          and sa.gesendet[-1] == (HOOK, "@​Dragrem|@​everyone|SNES"),
          sa.gesendet)
    jetzt[0] += TOWN.SPIELT_PAUSE - 1
    noch = tw.spielt(fn, "@everyone", "SNES")
    anders = tw.spielt(fn, "Zelda", "SNES")
    jetzt[0] += 2
    wieder = tw.spielt(fn, "@everyone", "SNES")
    check("dasselbe Spiel erst nach 15 Minuten wieder, ein anderes sofort",
          not noch and anders and wieder and len(sa.gesendet) == 3)
    check("Erfolg: Punkte als Zahl", tw.erfolg(
        lambda n, ti, pu, sp: "%s %s %d %s" % (n, ti, pu, sp),
        "Top", "10", "SMW") and sa.gesendet[-1][1].endswith("Top 10 SMW"))
    check("Netplay", tw.netplay(fn, "SF2", "Arcade")
          and sa.gesendet[-1][1].endswith("SF2|Arcade"))
    for tk in ("town_spielt", "town_netplay"):
        check("%s: deutsch/englisch mit drei Platzhaltern" % tk,
              all(TR.TRANSLATIONS[tk][s].count("%s") == 3 for s in ("de", "en")))
    check("town_erfolg: %s %s %d %s", all(
        TR.TRANSLATIONS["town_erfolg"][s].count("%s") == 3
        and "%d" in TR.TRANSLATIONS["town_erfolg"][s] for s in ("de", "en")))

    # -----------------------------------------------------------------
    print()
    print("Test 7: das Frontend")
    # -----------------------------------------------------------------
    QUELLE = open(H.FRONTEND_PY, encoding="utf-8").read()
    rc = QUELLE[QUELLE.index("    def run_core(self"):]
    rc = rc[:rc.index("\n    def ", 10)]
    check("Spielstart: 'spielt' nur ausserhalb der Vorfuehrung",
          "if label and not vorfuehrung:\n            self._town_spielt("
          in rc)
    check("Erfolge: nur ausserhalb der Vorfuehrung, im RA-Waechter",
          "_town_erfolge = (not vorfuehrung" in rc
          and '"town": bool(_town_erfolge)' in rc)
    wa = QUELLE[QUELLE.index("    def _watch_ra_achievements_during_play"):]
    wa = wa[:wa.index("\n    def ", 10)]
    check("der RA-Waechter meldet nur mit town=True",
          "if town:\n" in wa and "self._town_erfolg(" in wa)

    TOWN.speichern(TOWN.vorgaben())
    H.set_screen(320, 240)
    f = H.make_frontend(page=1, titles=["Super Mario World"])
    sa = SenderAttrappe()
    f.town = TOWN.Town(sender=sa)
    check("nicht eingerichtet: Testnachricht -> Hinweis auf die Verwaltung",
          f._town_test() == fm.t("town_nicht_eingerichtet")
          and ":8090" in fm.t("town_nicht_eingerichtet"))
    check("Netplay-Suche AUS: nicht gesendet",
          f._town_netplay() == fm.t("town_nicht_gesendet") and not sa.gesendet)

    def town_gruppe():
        return MENU.system_items()["folders"][fm.t("sys_group_town")]
    # Build 413: das Retro-Quiz steht immer da (geht auch ohne Town)
    check("Systemmenue: Gruppe da, ohne Einrichtung nur 'Einrichten' "
          "und das Quiz",
          # Build 477: davor das Anmelden ohne Discord
          [e[1] for e in town_gruppe()["items"]] == ["town_anmelden",
                                                       "town_test",
                                                       "town_quiz"]
          and town_gruppe()["items"][0][0] == fm.t("sys_town_anmelden")
          and town_gruppe()["items"][1][0] == fm.t("sys_town_einrichten"))
    TOWN.speichern({"webhook": HOOK, "name": "Dragrem"})
    g = town_gruppe()["items"]
    # Build 468: die Schalter stehen in der Gruppe unter "Erweitert"
    schalter = town_gruppe()["folders"][fm.t("sys_mehr")]["items"]
    check("eingerichtet: Test + drei Schalter (alle AUS)",
          [e[1] for e in g] == ["town_anmelden", "town_test", "town_quiz"]
          and [e[1] for e in schalter] == ["town_spielt", "town_erfolge",
                                           "town_netplay_an"]
          and g[1][0] == fm.t("sys_town_test", "Dragrem")
          and schalter[0][0] == fm.t("sys_town_spielt_aus"),
          [e[0] for e in g + schalter])
    check("die Gruppe steht direkt nach RetroAchievements", list(
        MENU.system_items()["folders"]).index(fm.t("sys_group_town"))
        == list(MENU.system_items()["folders"]).index(
            fm.t("sys_group_ra")) + 1)
    for k in ("town_spielt", "town_erfolge", "town_netplay_an",
              "town_test"):
        check("Systemmenue behandelt %s" % k, '"%s"' % k in QUELLE[
            QUELLE.index('elif kind == "town_test":'):][:900])
    gesehen = []
    _sj = TOWN.senden_jetzt
    TOWN.senden_jetzt = lambda u, t: (gesehen.append((u, t)) or (True, 204))
    try:
        ok_text = f._town_test()
        TOWN.senden_jetzt = lambda u, t: (False, 404)
        fehl_text = f._town_test()
    finally:
        TOWN.senden_jetzt = _sj
    check("Testnachricht: gesendet, Ergebnis am Fernseher",
          ok_text == fm.t("town_test_ok") and gesehen[0][0] == HOOK
          and "Dragrem" in gesehen[0][1]
          and fehl_text == fm.t("town_test_fehler", 404))
    TOWN.umschalten("netplay")
    check("Mitspieler suchen: markiertes Spiel mit System",
          f._town_netplay() == fm.t("town_gesendet")
          and "Super Mario World" in sa.gesendet[-1][1]
          and "(SNES" in sa.gesendet[-1][1], sa.gesendet)
    f._town_spielt("Zelda", "SNES")
    check("spielt AUS: nichts", len(sa.gesendet) == 1)
    f.town = None
    check("ein Fehler in Town stoert den Spielstart nicht",
          f._town_spielt("Zelda", "SNES") is None
          and f._town_an("spielt") is False)

    # -----------------------------------------------------------------
    print()
    print("Test 8: die Verwaltung im Browser")
    # -----------------------------------------------------------------
    geaendert, test_gesendet = [], []
    V = VW.Verwaltung(None, pin_fn=lambda: None,
                      geaendert_fn=geaendert.append,
                      town_senden=lambda u, t: (test_gesendet.append((u, t))
                                                or (True, 204)))
    K = {"Host": "192.168.178.160:8090"}
    KP = dict(K, **{"X-Dragend": "1"})
    st, _typ, roh = V.anfrage("GET", "/api/town", K, "192.168.1.2")
    j = json.loads(roh)
    check("GET: Adresse nur gekuerzt", st == 200 and j["eingerichtet"]
          and j["webhook"] == TOWN.maskiert(HOOK) and GEHEIM not in roh.decode()
          and j["netplay"] is True and j["name"] == "Dragrem")
    st, _t, roh = V.anfrage("POST", "/api/town", KP, "192.168.1.2",
                            {"webhook": "https://evil.de/api/webhooks/1/x"})
    check("falsche Adresse: 400, nichts gespeichert",
          st == 400 and TOWN.laden()["webhook"] == HOOK)
    st, _t, roh = V.anfrage("POST", "/api/town", KP, "192.168.1.2",
                            {"webhook": "", "name": " Neu ", "spielt": True,
                             "erfolge": "ja"})
    d = TOWN.laden()
    check("leere Adresse laesst die alte stehen; Name und Schalter gesetzt",
          st == 200 and d["webhook"] == HOOK and d["name"] == "Neu"
          and d["spielt"] is True and d["erfolge"] is False
          and geaendert == ["town"])
    st, _t, roh = V.anfrage("POST", "/api/town_test", KP, "192.168.1.2", {})
    check("Testnachricht aus dem Browser", st == 200
          and json.loads(roh)["ok"] is True and test_gesendet[0][0] == HOOK
          and "Neu" in test_gesendet[0][1])
    st, _t, roh = V.anfrage("POST", "/api/town", KP, "192.168.1.2",
                            {"entfernen": True})
    check("entfernen", st == 200 and not json.loads(roh)["eingerichtet"]
          and TOWN.laden()["webhook"] == "")
    st, _t, roh = V.anfrage("POST", "/api/town_test", KP, "192.168.1.2", {})
    check("Testnachricht ohne Adresse: 400", st == 400
          and len(test_gesendet) == 1)
    st, _t, roh = V.anfrage("POST", "/api/town", KP, "192.168.1.2",
                            {"webhook": HOOK})
    check("neue Adresse eingetragen", st == 200
          and TOWN.laden()["webhook"] == HOOK)
    # Build 407: im Browser ueberschrieb die Meldung "nicht erreichbar"
    # die Beschriftung des Knopfs "Town-Bot entfernen" (derselbe
    # Schluessel zweimal im selben Objekt) - kein Schluessel doppelt.
    import collections as _col
    _h = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "verwaltung.html"),
              encoding="utf-8").read()
    _i = _h.index("const T = {")
    _de, _en = _h.index("  de: {", _i), _h.index("  en: {", _i)
    _ende = _h.index("\n};", _en)
    for _sp, _a, _b in (("de", _de, _en), ("en", _en, _ende)):
        _k = re.findall(r'(?:[{,]\s*)([A-Za-z_][A-Za-z0-9_]*):["\'`]',
                        _h[_a:_b])
        _dop = [k_ for k_, n_ in _col.Counter(_k).items() if n_ > 1]
        check("Verwaltung (%s): kein Text-Schluessel doppelt (%d)"
              % (_sp, len(_k)), len(_k) > 100 and not _dop, _dop)
    check("Verwaltung: Knopf 'Town-Bot entfernen' heisst so, die Meldung "
          "hat eigene Schluessel (auch fuer https)",
          'town_bot_weg:"Town-Bot entfernen"' in _h
          and "town_bot_fern:" in _h and "town_bot_fern_https:" in _h
          and "j.https ? L.town_bot_fern_https : L.town_bot_fern" in _h)
    st = V.anfrage("POST", "/api/town", K, "192.168.1.2", {"entfernen": True})
    check("POST ohne X-Dragend: 403", st[0] == 403
          and TOWN.laden()["webhook"] == HOOK)
    html = open(VW.HTML, encoding="utf-8").read()
    check("Seite: Reiter Town, Formular, deutsch und englisch",
          'id="tab-town"' in html and 'id="ansicht-town"' in html
          and 'type="password" id="town-webhook"' in html
          # Build 412: hinter "town" steht jetzt der Reiter "farben"
          and '"/api/town_test"' in html and '"town","farben"]' in html
          and html.count("town_frage_weg:") == 2)

    # -----------------------------------------------------------------
    print()
    print("Test 9: das Geheimnis")
    # -----------------------------------------------------------------
    check("nicht in Sicherungen", "town.json" in SI.DRAUSSEN)
    _tc = FB.TOWN_CFG
    FB.TOWN_CFG = DATEI
    try:
        text = "fehler bei %s\nx=%s" % (HOOK, HOOK.replace(
            "discord.com", "discordapp.com"))
        gs = FB.schwaerzen(text)
        ohne = FB.schwaerzen(text, [])
    finally:
        FB.TOWN_CFG = _tc
    check("Fehlerbericht: geschwaerzt (aus town.json und per Muster)",
          GEHEIM not in gs and GEHEIM not in ohne
          and "<Discord-Webhook>" in gs
          and "discordapp.com/api/webhooks/1234…/****" in ohne, ohne)
    check("gekuerzte Protokollzeile bleibt lesbar",
          FB.schwaerzen("Town: %s -> ok" % TOWN.maskiert(HOOK), [])
          == "Town: %s -> ok" % TOWN.maskiert(HOOK))
    import subprocess
    gefunden = subprocess.run(
        ["git", "grep", "-l", "-E", "discord(app)?\\.com/api/webhooks/[0-9]{5,}/"],
        cwd=os.path.dirname(_HERE), capture_output=True, text=True).stdout
    check("kein echter Webhook im Repo (ausser diesem Test)",
          set(gefunden.split()) <= {"tools/test_town.py"}, gefunden)
    # -----------------------------------------------------------------
    print()
    print("Test 10: mit dem Town-Bot (Build 400)")
    # -----------------------------------------------------------------
    check("Server-Adresse: ohne http ergaenzt, ohne Pfad",
          TOWN.server_saeubern("192.168.178.30:8091")
          == "http://192.168.178.30:8091"
          and TOWN.server_saeubern(" https://town.example.de/ ")
          == "https://town.example.de"
          and TOWN.server_saeubern("http://[fe80::1]:8091")
          == "http://[fe80::1]:8091")
    check("Unsinn: leer", not any(TOWN.server_saeubern(u) for u in (
        "", None, "ftp://x", "http://x/pfad", "http://x:0", "http://x:70000",
        "http://a b", "javascript:alert(1)", "http://x?y=1")))
    check("Schluessel: Form, gekuerzt",
          TOWN.schluessel_gueltig("A" * 32)
          and not TOWN.schluessel_gueltig("kurz")
          and not TOWN.schluessel_gueltig("A" * 31 + "'")
          and TOWN.schluessel_maskiert("Abcd" + "x" * 28) == "Abcd…")
    check("Modus: Bot vor Webhook",
          TOWN.modus({"server": "http://x:1", "schluessel": "A" * 32,
                      "webhook": HOOK}) == "bot"
          and TOWN.modus({"server": "http://x:1", "webhook": HOOK})
          == "webhook"
          and TOWN.modus({"schluessel": "A" * 32}) is None)

    sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "town_bot"))
    import town_kern as BK
    import town_server as BS
    bdaten = BK.Daten(":memory:")
    bapi = BK.Api(bdaten)
    bsrv = BS.TownServer(bapi, port=0, host="127.0.0.1")
    bport = bsrv.start()
    BOT = "http://127.0.0.1:%d" % bport
    BKEY = bdaten.anmelden(42, "Dragrem", 0)
    try:
        TOWN.speichern({"webhook": HOOK, "server": BOT, "schluessel": BKEY,
                        "name": "egal"})
        aufrufe = []

        def mitschreiben(req, timeout=None):
            aufrufe.append(req.full_url)
            return TOWN.urllib.request.urlopen(req, timeout=timeout)
        snd = TOWN.Sender(oeffnen=mitschreiben)
        tw = TOWN.Town(sender=snd)
        tw.zustand("spielt", "Super Mario World", "SNES")
        snd.warten(5)
        check("Tafel AUS: kein Lebenszeichen", aufrufe == []
              and bdaten.online(BK.time.time()) == [])
        check("alle Schalter AUS: nichts gemeldet",
              not tw.spielt(fn, "SMW", "SNES")
              and not tw.gespielt("SMW", "SNES", 600) and aufrufe == [])
        TOWN.speichern(dict(TOWN.laden(), tafel=True))
        tw.zustand("spielt", "Super Mario World", "SNES")
        snd.warten(5)
        on = bdaten.online(BK.time.time())
        check("Tafel AN, 'spielt' AUS: auf der Tafel, aber ohne Spiel",
              len(on) == 1 and on[0]["zustand"] == "spielt"
              and on[0]["spiel"] == "", on)
        TOWN.speichern(dict(TOWN.laden(), spielt=True, erfolge=True,
                            netplay=True))
        tw.herzschlag_einmal()
        tw.spielt(fn, "Super Mario World", "SNES")
        tw.erfolg(lambda *a: "x", "@everyone", 5000, "SMW")
        tw.netplay(fn, "Street Fighter II", "Arcade")
        tw.gespielt("Super Mario World", "SNES", 30)
        tw.gespielt("Super Mario World", "SNES", 3700.6)
        snd.warten(5)
        on = bdaten.online(BK.time.time())
        texte = [bapi.ausgang.get_nowait()
                 for _ in range(bapi.ausgang.qsize())]
        check("mit 'spielt': das Spiel auf der Tafel",
              on[0]["spiel"] == "Super Mario World", on)
        check("alles geht an den Bot - nichts an den Webhook",
              aufrufe and all(u.startswith(BOT) for u in aufrufe)
              and len(texte) == 3, aufrufe)
        check("Erfolg: Punkte begrenzt, entschaerft",
              "(+1000)" in texte[1] and "@​everyone" in texte[1], texte)
        check("gespielt: unter einer Minute nicht, sonst ganze Sekunden",
              bdaten.bestenliste("spielzeit") == [("Dragrem", 3700, 1)])
        ok, tafel = tw.tafel()
        check("Tafel holen", ok and tafel["online"][0]["name"] == "Dragrem"
              and tafel["woche"][0]["sekunden"] == 3700)
        check("hallo: der Name beim Bot", tw.hallo() == (True, 200,
                                                          "Dragrem"))
        TOWN.speichern(dict(TOWN.laden(), tafel=False))
        tw.herzschlag_einmal()
        snd.warten(5)
        check("Tafel AUS geschaltet: sofort herunter",
              bdaten.online(BK.time.time()) == [])
        n = len(aufrufe)
        tw.herzschlag_einmal()
        snd.warten(5)
        check("danach keine Lebenszeichen mehr", len(aufrufe) == n)
        TOWN.speichern(dict(TOWN.laden(), tafel=True))
        tw.herzschlag_einmal()
        snd.warten(5)
        check("Beenden: abschied() nimmt einen gleich herunter",
              bdaten.online(BK.time.time()) and tw.abschied()
              and bdaten.online(BK.time.time()) == []
              and tw.abschied() is False)
        check("Herzschlag-Faden nur einmal", tw.herzschlag_starten()
              and not tw.herzschlag_starten())
        TOWN.speichern(dict(TOWN.laden(), schluessel="Z" * 32))
        check("falscher Schluessel: abgewiesen", tw.hallo()[:2]
              == (False, 401) and tw.tafel() == (False, 401))
        check("Schluessel nie im Protokoll",
              not any(BKEY in z or "Z" * 32 in z for z in PROTOKOLL))
        TOWN.speichern(dict(TOWN.laden(), schluessel=BKEY))

        # Frontend
        f = H.make_frontend(page=1, titles=["Super Mario World"])
        f.town = TOWN.Town(sender=snd)
        g = town_gruppe()["items"]
        schalter = town_gruppe()["folders"][fm.t("sys_mehr")]["items"]
        check("Systemmenue mit Bot: Tafel und Schalter dazu",
              "town_tafel" in [e[1] for e in g]
              and [e[1] for e in schalter][3:5] == ["town_tafel_an",
                                                    "town_ticker_an"]
              and schalter[3][0] == fm.t("sys_town_tafel_an")
              and schalter[4][0] == fm.t("sys_town_ticker_aus"),
              [e[1] for e in g + schalter])
        check("Testnachricht am Fernseher: verbunden als",
              f._town_test() == fm.t("town_bot_ok", "Dragrem"))
        # Build 404: die Testnachricht steht auch im Kanal
        im_kanal = [bapi.ausgang.get_nowait()
                    for _ in range(bapi.ausgang.qsize())]
        check("Testnachricht: auch im Discord-Kanal",
              any("Dragrem" in x and "verbunden" in x for x in im_kanal),
              im_kanal)
        TOWN.speichern(dict(TOWN.laden(), schluessel="W" * 32))
        check("falscher Schluessel: der Grund am Fernseher",
              f._town_test() == fm.t("town_bot_schluessel"))
        TOWN.speichern(dict(TOWN.laden(), schluessel=BKEY))
        gezeigt = []
        f._textseite = lambda titel, zeilen, hint=None: gezeigt.append(
            [z[0] for z in zeilen])
        f.inp.read_action = lambda timeout=None: "back"
        f.town_tafel_bildschirm()
        alles = " | ".join(gezeigt[-1])
        check("Tafel am Fernseher: wer, was, Wochenliste",
              fm.t("town_tafel_holt") in gezeigt[0]
              and "Dragrem" in alles and fm.t("town_tafel_woche") in alles
              and "1:01 h" in alles, gezeigt)
        warte = ["x"]
        f.inp.read_action = lambda timeout=None: (
            warte.pop() if False else (None if warte and warte.pop() else
                                       "back"))
        gezeigt.clear()
        f.town_tafel_bildschirm()
        check("ohne Taste: nach 30 s neu geholt",
              len([g_ for g_ in gezeigt
                   if fm.t("town_tafel_holt") in g_]) == 2)
        zl = f._town_tafel_zeilen({"online": [
            {"name": "A", "zustand": "spielt", "spiel": "", "sekunden": 5},
            {"name": "B", "zustand": "menue"}, "kaputt", 7],
            "woche": "quatsch", "erfolge": [{"name": "C", "punkte": 3}]})
        check("Tafel-Zeilen: ohne Spiel 'am MiSTer', Kaputtes uebergangen",
              [z[0] for z in zl] == [fm.t("town_tafel_da", "A"),
                                     fm.t("town_tafel_menue", "B"), "",
                                     fm.t("town_tafel_erfolge"),
                                     fm.t("town_tafel_punkte", 1, "C", 3)],
              zl)
        bsrv.stop()
        gezeigt.clear()
        f.inp.read_action = lambda timeout=None: "back"
        f.town_tafel_bildschirm()
        check("Bot aus: Hinweis statt Absturz",
              gezeigt[-1] == [fm.t("town_tafel_fehler", 0)], gezeigt)
        check("Bot aus: Testnachricht nennt die Gruende (Fenster, Adresse, "
              "Firewall)", f._town_test() == fm.t("town_bot_weg")
              and "8091" in fm.t("town_bot_weg"))
        # Build 407: Bot beim Betreiber ueber https (Tailscale Funnel) -
        # dann gilt die Firewall-Frage nicht dem am MiSTer.
        _srv_alt = TOWN.laden()["server"]
        TOWN.speichern(dict(TOWN.laden(), server="https://127.0.0.1:1"))
        https_text = f._town_test()
        https_send = f._town_ergebnis(False, 0, "gut")
        TOWN.speichern(dict(TOWN.laden(), server=_srv_alt))
        check("https-Adresse: 'nicht erreichbar' ohne Firewall, mit "
              "Betreiber", https_text == fm.t("town_bot_weg_https")
              and https_send == fm.t("town_bot_weg_https")
              and "8091" not in https_text and "Betreiber" in https_text,
              https_text)
        check("http-Adresse: beim Senden weiter mit Firewall-Hinweis",
              f._town_ergebnis(False, 0, "gut") == fm.t("town_bot_weg"))
        rc_q = QUELLE[QUELLE.index("    def run_core(self"):]
        rc_q = rc_q[:rc_q.index("\n    def ", 10)]
        nicht_vf = rc_q.split("if not vorfuehrung:\n            record_playtime"
                              )[1].split("self._playtime_cache")[0]
        check("Spielzeit und 'im Menue' nur ausserhalb der Vorfuehrung",
              "\n            self._town_nach_spiel(label, syskey, "
              "played_seconds)" in nicht_vf and 'self._town_zustand("spielt", label, syskey)'
              in rc_q.split("if label and not vorfuehrung:")[1][:300])
        bq = QUELLE[QUELLE.index("    def _beenden(self):"):][:5000]
        check("Beenden: abschied() vor dem Freigeben",
              bq.index("self._abschied_nebenher()")
              < bq.index('LOG("Exit: gebe Eingaben'))
        # Build 452: im Nachzug, den run() nach dem ersten Bild anstoesst
        rq = H.koerper(QUELLE, "run", "Frontend")
        check("run(): Herzschlag gestartet", "self._start_fertig()" in rq
              and "self.town.herzschlag_starten" in H.koerper(
                  QUELLE, "_nachzug_starten", "Frontend"))
        hq = QUELLE[QUELLE.index('"town_tafel_an"):'):][:1200]
        check("Schalter 'tafel': gleich ein Lebenszeichen",
              "self.town.herzschlag_einmal()" in hq
              and "self.town_tafel_bildschirm()" in hq)

        # Verwaltung
        gerufen = []
        V2 = VW.Verwaltung(None, pin_fn=lambda: None,
                           town_bot=lambda *a: (gerufen.append(a)
                                                or (True, 200,
                                                    {"name": "Dragrem"})))
        st, _t, roh = V2.anfrage("GET", "/api/town", K, "192.168.1.2")
        j = json.loads(roh)
        check("GET: Modus Bot, Schluessel nur gekuerzt",
              j["modus"] == "bot" and j["server"] == BOT
              and j["schluessel"] == BKEY[:4] + "…"
              and BKEY not in roh.decode() and j["tafel"] is True)
        for falsch in ({"server": "ftp://x"}, {"schluessel": "kurz"}):
            st = V2.anfrage("POST", "/api/town", KP, "192.168.1.2", falsch)[0]
            if st != 400:
                break
        check("falsche Adresse / falscher Schluessel: 400, nichts geaendert",
              st == 400 and TOWN.laden()["server"] == BOT
              and TOWN.laden()["schluessel"] == BKEY)
        st, _t, roh = V2.anfrage("POST", "/api/town", KP, "192.168.1.2",
                                 {"server": "10.0.0.9:8091", "schluessel": "",
                                  "tafel": False})
        check("Adresse ergaenzt, leerer Schluessel laesst den alten",
              st == 200 and TOWN.laden()["server"] == "http://10.0.0.9:8091"
              and TOWN.laden()["schluessel"] == BKEY
              and TOWN.laden()["tafel"] is False)
        st, _t, roh = V2.anfrage("POST", "/api/town_test", KP, "192.168.1.2",
                                 {})
        check("Testnachricht mit Bot: hallo mit Namen",
              json.loads(roh) == {"ok": True, "status": 200, "bot": True,
                                  "name": "Dragrem", "https": False}
              and gerufen[0][2] == "/api/hallo")
        # Build 407: mit https-Adresse meldet der Browser das mit
        TOWN.speichern(dict(TOWN.laden(), server="https://pc.xyz.ts.net"))
        st, _t, roh = V2.anfrage("POST", "/api/town_test", KP, "192.168.1.2",
                                 {})
        check("Testnachricht mit Bot ueber https: 'https' gemeldet",
              json.loads(roh).get("https") is True)
        TOWN.speichern(dict(TOWN.laden(), server="http://10.0.0.9:8091"))
        st, _t, roh = V2.anfrage("POST", "/api/town", KP, "192.168.1.2",
                                 {"bot_entfernen": True})
        check("Town-Bot entfernen: zurueck zum Webhook",
              st == 200 and json.loads(roh)["modus"] == "webhook"
              and TOWN.laden()["schluessel"] == "")
        html = open(VW.HTML, encoding="utf-8").read()
        check("Seite: Server, Schluessel (verdeckt), Tafel, Entfernen",
              'id="town-server"' in html
              and 'type="password" id="town-schluessel"' in html
              and 'id="town-tafel"' in html and "bot_entfernen:true" in html
              and html.count("town_frage_bot_weg:") == 2)
        TOWN.speichern(dict(TOWN.laden(), schluessel=BKEY))
        _tc = FB.TOWN_CFG
        FB.TOWN_CFG = DATEI
        try:
            gs = FB.schwaerzen("schluessel %s im Text" % BKEY)
        finally:
            FB.TOWN_CFG = _tc
        check("Fehlerbericht: Schluessel geschwaerzt", BKEY not in gs
              and "<Town-Schluessel>" in gs)
    finally:
        bsrv.stop()

    # -----------------------------------------------------------------
    print()
    print("Test 11: '2 online' auf der Hauptseite (Build 403)")
    # -----------------------------------------------------------------
    b2daten = BK.Daten(":memory:")
    b2api = BK.Api(b2daten)
    b2srv = BS.TownServer(b2api, port=0, host="127.0.0.1")
    BOT2 = "http://127.0.0.1:%d" % b2srv.start()
    ICH = b2daten.anmelden(1, "Dragrem", 0)
    try:
        jetzt_b = BK.time.time()
        for i, (nm, tafel_an, zst) in enumerate((
                ("Cirdan", True, "spielt"), ("Sute", True, "menue"),
                ("Versteckt", False, "menue"), ("Weg", True, "weg"))):
            sid = b2daten.spieler(b2daten.anmelden(10 + i, nm, 0))[0]
            b2daten.status(sid, zst, "SMW", "SNES", tafel_an, jetzt_b)
        b2daten.status(b2daten.spieler(ICH)[0], "menue", "", "", True,
                       jetzt_b)
        TOWN.speichern({"server": BOT2, "schluessel": ICH})
        tw2 = TOWN.Town(sender=TOWN.Sender())
        check("vorher: unbekannt", tw2.online_andere is None
              and tw2.online_stand == 0)
        check("andere online: ich selbst, Versteckte und Abgemeldete "
              "zaehlen nicht", tw2.online_holen() == 2
              and tw2.online_andere == 2 and tw2.online_stand == 1)
        tw2.online_holen()
        check("gleiche Zahl: kein neuer Stand", tw2.online_stand == 1)
        TOWN.speichern({"server": BOT2, "schluessel": "Q" * 32})
        check("Bot lehnt ab: nichts anzeigen", tw2.online_holen() is None
              and tw2.online_stand == 2)
        TOWN.speichern({"webhook": HOOK})
        tw2.online_holen()
        check("nur Webhook: nichts, und gar nicht erst gefragt",
              tw2.online_andere is None and tw2.online_stand == 2)
        TOWN.speichern({"server": BOT2, "schluessel": ICH})

        class AltAntwort(io.BytesIO):
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        tw2.online_holen(oeffnen=lambda req, timeout=None: AltAntwort(
            json.dumps({"online": [{"name": "x"}]}).encode()))
        check("aelterer Bot ohne 'andere': nichts (statt sich selbst zu "
              "zaehlen)", tw2.online_andere is None)
        tw2.online_holen(oeffnen=lambda req, timeout=None: AltAntwort(
            json.dumps({"andere": True}).encode()))
        check("Unsinn statt Zahl: nichts", tw2.online_andere is None)
        tw2.online_holen()
        check("wieder da: 2", tw2.online_andere == 2)
        HQ = TOWN.Town.herzschlag_starten
        import inspect
        check("der Herzschlag-Faden holt die Zahl mit",
              "self.online_holen()" in inspect.getsource(HQ))
    finally:
        b2srv.stop()

    # Zeichnen: nur eine Zahl lesen - keine Datei, kein Netz
    for w, h, name in ((320, 240, "CRT"), (1920, 1080, "HDMI")):
        H.set_screen(w, h)
        f3 = H.make_frontend(page=0)
        f3._network_connected = lambda: True
        geschrieben = []
        _txt = f3.fb.text

        def mit(x, y, text, *a, **k):
            geschrieben.append(text)
            return _txt(x, y, text, *a, **k)
        f3.fb.text = mit
        _laden, _anfrage = TOWN.laden, TOWN.bot_anfrage

        def verboten(*a, **k):
            raise AssertionError("beim Zeichnen gelesen")
        TOWN.laden = TOWN.bot_anfrage = verboten
        try:
            for n in (None, 0, True):
                f3.town.online_andere = n
                geschrieben.clear()
                f3._force_full_redraw = True
                f3.draw()
                if any("online" in g for g in geschrieben):
                    break
            ohne = not any("online" in g for g in geschrieben)
            f3.town.online_andere = 3
            geschrieben.clear()
            f3._force_full_redraw = True
            f3.draw()
            mit_zahl = fm.t("town_online", 3) in geschrieben
            gruen = bytes((110, 190, 70)) in bytes(f3.fb.buf)
        finally:
            TOWN.laden, TOWN.bot_anfrage = _laden, _anfrage
        check("%s: ohne Zahl (None/0/Unsinn) nichts" % name, ohne)
        check("%s: '3 online' mit gruenem Punkt, ohne Datei und Netz"
              % name, mit_zahl and gruen)
        geschrieben.clear()
        f3._force_full_redraw = True
        f3.draw(message="Eine wirklich sehr lange Meldung, die fast "
                        "die ganze Zeile braucht")
        check("%s: lange Meldung - die Anzeige weicht" % name,
              fm.t("town_online", 3) not in geschrieben, geschrieben[-6:])

    # Leerlauf: neu zeichnen nur bei Aenderung und nur, wenn es passt
    H.set_screen(320, 240)
    f4 = H.make_frontend(page=0)
    gezeichnet = []
    f4.draw = lambda *a, **k: gezeichnet.append(1)
    f4.town.online_stand = 5
    f4._last_input_time = H.NOW[0] - 0.5
    check("gerade bedient: noch nicht", not f4._town_online_neu()
          and gezeichnet == [])
    f4._last_input_time = H.NOW[0] - 5
    f4.confirm_quit = True
    check("Dialog offen: nicht", not f4._town_online_neu())
    f4.confirm_quit = False
    check("im Leerlauf: einmal neu gezeichnet", f4._town_online_neu()
          and gezeichnet == [1] and f4._town_online_gezeigt == 5)
    f4.page = 1
    f4.town.online_stand = 6
    check("in der Spieleliste: nur gemerkt, nicht gezeichnet",
          not f4._town_online_neu() and gezeichnet == [1]
          and f4._town_online_gezeigt == 6)
    nq = QUELLE[QUELLE.index("    def next_action(self):"):][:40000]
    check("Hauptschleife: nur bei geaendertem Stand",
          '!= getattr(self, "_town_online_gezeigt", 0)):\n'
          "                self._town_online_neu()" in nq)

    # -----------------------------------------------------------------
    print()
    print("Test 12: Town-Fenster und Freundesnachrichten (Build 405)")
    # -----------------------------------------------------------------
    import struct
    import fe.input as INP
    check("Tastatur: deutsche Belegung mit Umschalt und AltGr",
          [INP.zeichen_fuer(c) for c in (30, 21, 44, 2, 12, 26, 52, 57)]
          == ["a", "z", "y", "1", "ß", "ü", ".", " "]
          and [INP.zeichen_fuer(c, True) for c in (30, 2, 9, 52, 53)]
          == ["A", "!", "(", ":", "_"]
          and INP.zeichen_fuer(16, altgr=True) == "@"
          and INP.zeichen_fuer(30, altgr=True) is None
          and INP.zeichen_fuer(59) is None)
    lies, schreib = os.pipe()

    class Tastatur(object):
        fd = lies
        gedrueckt = set()

        def tasten_jetzt(self):
            return set(self.gedrueckt)
    tast = Tastatur()
    im = INP.InputManager.__new__(INP.InputManager)
    im.devices = {"kbd": tast}
    im.last_scan = 10 ** 12

    def taste(code, wert=1, typ=INP.EV_KEY):
        os.write(schreib, struct.pack(INP.EVENT_FMT, 0, 0, typ, code, wert))
    try:
        taste(30)
        a1 = im.read_text_key()
        tast.gedrueckt = {INP.KEY_LEFTSHIFT}
        taste(30)
        a2 = im.read_text_key()
        tast.gedrueckt = {INP.KEY_RIGHTALT}
        taste(16)
        a3 = im.read_text_key()
        tast.gedrueckt = set()
        taste(30, 0)                       # Loslassen: nichts
        taste(4, 1, typ=3)                 # keine Taste: nichts
        taste(30, 2)                       # Wiederholung: Zeichen
        a4 = im.read_text_key()
        taste(INP.KEY_BACKSPACE)
        a5 = im.read_text_key()
        taste(INP.KEY_ENTER)
        a6 = im.read_text_key()
        taste(INP.KEY_ESC)
        a7 = im.read_text_key()
        taste(INP.BTN_B)
        a8 = im.read_text_key()
        taste(INP.KEY_ENTER, 2)            # Enter wiederholt: nichts
        taste(INP.KEY_F1)
        a9 = im.read_text_key()
    finally:
        os.close(lies)
        os.close(schreib)
    check("read_text_key: Zeichen, Umschalt, AltGr, Wiederholung, "
          "Ruecktaste, Enter/Esc/Pad als Aktion",
          [a1, a2, a3, a4, a5, a6, a7, a8] == [
              ("zeichen", "a"), ("zeichen", "A"), ("zeichen", "@"),
              ("zeichen", "a"), ("loeschen", None), ("aktion", "ok"),
              ("aktion", "exit"), ("aktion", "back")]
          and a9 == ("aktion", INP.KEYMAP.get(INP.KEY_F1)),
          [a1, a2, a3, a4, a5, a6, a7, a8, a9])
    check("Nachricht saeubern: Leerraum, Steuerzeichen, 200 Zeichen",
          TOWN.text_saeubern("  a\n\tb\x00 ") == "a b"
          and len(TOWN.text_saeubern("x" * 500)) == 200)

    b3daten = BK.Daten(":memory:")
    uhr3 = [5000.0]

    def uhr3_weiter():
        uhr3[0] += 10.0
        return uhr3[0]
    b3api = BK.Api(b3daten, uhr=uhr3_weiter)
    b3srv = BS.TownServer(b3api, port=0, host="127.0.0.1")
    BOT3 = "http://127.0.0.1:%d" % b3srv.start()
    K_ICH = b3daten.anmelden(1, "Dragrem", 0)
    K_SUTE = b3daten.anmelden(2, "Sute", 0)
    i_sute = b3daten.spieler(K_SUTE)[0]
    i_ich = b3daten.spieler(K_ICH)[0]
    try:
        TOWN.speichern({"server": BOT3, "schluessel": K_ICH})
        tw3 = TOWN.Town(sender=TOWN.Sender())
        check("Abgleich ohne Aenderung: nichts gesendet, Bot kennt AUS",
              tw3.abgleichen() and b3daten.schalter(i_ich) == (False, False))
        TOWN.speichern(dict(TOWN.laden(), post=True, dm=True))
        check("Abgleich: post/dm beim Bot", tw3.abgleichen()
              and b3daten.schalter(i_ich) == (True, True))
        gefragt = []
        TOWN.speichern(dict(TOWN.laden(), server="http://127.0.0.1:1",
                            post=False))
        check("Bot weg: Abgleich scheitert", not tw3.abgleichen())
        TOWN.speichern(dict(TOWN.laden(), server=BOT3))
        gefragt0 = []
        check("Bot wieder da: der gescheiterte Abgleich wird nachgeholt",
              tw3.abgleichen(oeffnen=lambda req, timeout=None: (
                  gefragt0.append(req.full_url),
                  TOWN.urllib.request.urlopen(req, timeout=timeout))[1])
              and gefragt0 and b3daten.schalter(i_ich) == (False, False))
        TOWN.speichern(dict(TOWN.laden(), post=True, dm=True))
        tw3.abgleichen()
        check("zweiter Abgleich ohne Aenderung: keine Anfrage",
              tw3.abgleichen(oeffnen=lambda *a, **k: gefragt.append(1))
              and gefragt == [])
        check("der Herzschlag gleicht ab", "self.abgleichen()" in
              inspect.getsource(TOWN.Town.herzschlag_starten))
        ok, st = tw3.nachricht("  Hallo Town!  ")
        v_ok, verlauf = tw3.verlauf()
        check("Kanal-Nachricht und Verlauf", ok and v_ok
              and verlauf[-1]["text"] == "Hallo Town!"
              and verlauf[-1]["name"] == "Dragrem")
        check("leere Nachricht: gar nicht erst gesendet",
              tw3.nachricht("   ") == (False, 400))
        check("Freunde: Sute hat Post noch AUS", tw3.freunde() == (True, []))
        b3daten.schalter_setzen(i_sute, True, False)
        ok, fr = tw3.freunde()
        check("Freunde: Sute", ok and [f["name"] for f in fr] == ["Sute"])
        check("Post an Sute", tw3.post_senden(i_sute, "Hi Sute") == (True, 200)
              and b3daten.post_neu(i_sute) == 1)
        check("Post: falsche Empfaenger-Form", tw3.post_senden("2", "x")
              == (False, 400) and tw3.post_senden(i_sute, "") == (False, 400))
        b3api.anfrage("POST", "/api/post_senden", {BK.KOPF: K_SUTE},
                      json.dumps({"an": i_ich, "text": "Hi zurueck"}).encode(),
                      "1.1.1.1")
        tw3.online_holen()
        check("ungelesene Post kommt mit dem Herzschlag (Post: 1)",
              tw3.post_neu == 1)
        stand = tw3.online_stand
        ok, liste = tw3.post()
        check("Eingang", ok and liste[0]["von"] == "Sute"
              and liste[0]["text"] == "Hi zurueck" and not liste[0]["gelesen"])
        check("gelesen: sofort Post: 0 (ohne auf den Herzschlag zu warten)",
              tw3.post_gelesen() and tw3.post_neu == 0
              and tw3.online_stand == stand + 1
              and b3daten.post_neu(i_ich) == 0)
        check("blockieren und freigeben", tw3.blockieren(i_sute)
              and b3daten.blockiert(i_ich, i_sute)
              and tw3.blockieren(i_sute, False)
              and not b3daten.blockiert(i_ich, i_sute))
        for txt in ("eins", "zwei"):
            b3api.anfrage("POST", "/api/post_senden", {BK.KOPF: K_SUTE},
                          json.dumps({"an": i_ich, "text": txt}).encode(),
                          "1.1.1.1")
        mid = tw3.post()[1][0]["id"]
        check("eine loeschen, dann alle", tw3.post_loeschen(mid)
              and len(tw3.post()[1]) == 1 and tw3.post_loeschen(None)
              and tw3.post()[1] == [])
        TOWN.speichern({"webhook": HOOK})
        check("ohne Bot: nichts davon geht ins Netz",
              tw3.verlauf() == (False, 0) and tw3.nachricht("x") == (False, 0)
              and tw3.post() == (False, 0) and not tw3.abgleichen())
        TOWN.speichern({"server": BOT3, "schluessel": K_ICH, "post": True})
        tw3._abgeglichen = None

        # Am Fernseher
        H.set_screen(320, 240)
        f5 = H.make_frontend(page=0)
        f5.town = tw3
        g = town_gruppe()["items"]
        check("Systemmenue: Fenster, Post, Schalter - DM nur mit Post AN",
              # Build 426: "Netplay einrichten" steht mit Bot ganz unten
              [e[1] for e in g][-1] == "netplay_einrichten" and
              [e[1] for e in g][1:3] == ["town_fenster", "town_post"] and
              [e[1] for e in town_gruppe()["folders"][
                  fm.t("sys_mehr")]["items"]][-3:] == [
                      "town_post_an", "town_dm_an",
                      # Build 411
                      "town_wertungen_an"])
        TOWN.speichern(dict(TOWN.laden(), post=False))
        check("Post AUS: kein DM-Schalter",
              [e[1] for e in town_gruppe()["folders"][
                  fm.t("sys_mehr")]["items"]][-2:]
              == ["town_post_an", "town_wertungen_an"])
        TOWN.speichern(dict(TOWN.laden(), post=True))
        for i in range(40):
            b3daten.verlauf_dazu("nachricht", "X", "zeile %d" % i, 1.0)
        b3daten.verlauf_dazu("nachricht", "Dragrem", "Hallo Town!", 2.0)
        gezeigt5 = []
        _seite = f5._town_seite

        def seite(titel, zeilen, hint, zurueck=0):
            gezeigt5.append((zeilen, zurueck))
            return _seite(titel, zeilen, hint, zurueck)
        f5._town_seite = seite
        # Diese Pruefung gilt der Textseite; die Reiter prueft
        # test_town_bild.py
        f5._town_reiter_zeichnen = None
        schritte = ["up", "up", "down", "letter:H", "back"]
        f5.inp.read_action = lambda timeout=None: (schritte.pop(0)
                                                   if schritte else "back")
        tippen = [("zeichen", c) for c in "allo"] + [("loeschen", None),
                                                    ("zeichen", "o"),
                                                    ("aktion", "ok")]
        f5.inp.read_text_key = lambda timeout=None: tippen.pop(0)
        kurz = []
        f5._town_kurz = kurz.append
        f5.town_fenster_bildschirm()
        texte = [z[0] for z in gezeigt5[0][0]]
        check("Town-Fenster: Verlauf mit Uhrzeit und Namen",
              any("Dragrem: Hallo Town!" in x for x in texte), texte)
        check("Tastatur-Buchstabe: gleich tippen, Enter schickt",
              kurz == [fm.t("town_gesendet_kanal")]
              and b3daten.verlauf()[-1]["text"] == "Hallo" and tippen == [])
        check("Blaettern hoch/runter",
              [z for _l, z in gezeigt5[:4]] == [0, 1, 2, 1],
              [z for _l, z in gezeigt5])
        schritte[:] = ["ok", "back"]
        f5._wizard_choice = lambda *a, **k: 2      # Schnellnachricht 2
        kurz.clear()
        f5.town_fenster_bildschirm()
        check("Pad: A -> Schnellnachricht",
              kurz == [fm.t("town_gesendet_kanal")]
              and b3daten.verlauf()[-1]["text"] == fm.t("town_schnell_2"),
              kurz)
        tippen[:] = [("zeichen", "x"), ("aktion", "exit")]
        check("Eingabe: Esc bricht ab", f5._town_eingabe("T") is None)
        tippen[:] = [("aktion", "ok"), ("zeichen", " "), ("aktion", "ok"),
                     ("zeichen", "y"), ("aktion", "ok")]
        check("Eingabe: leer/Leerraum schickt nicht", f5._town_eingabe("T")
              == "y")
        tippen[:] = [("zeichen", "z")] * 250 + [("aktion", "ok")]
        zaehler = []
        _ts5 = f5._textseite
        f5._textseite = lambda titel, zeilen, hint=None: (
            zaehler.append(zeilen[2][0]), _ts5(titel, zeilen, hint))
        try:
            fertig5 = f5._town_eingabe("T")
        finally:
            f5._textseite = _ts5
        check("Eingabe: hoechstens 200 Zeichen (auch in der Anzeige)",
              fertig5 == "z" * 200 and zaehler[-1] == "200/200"
              and max(int(z.split("/")[0]) for z in zaehler) == 200)

        # Post am Fernseher
        b3api.anfrage("POST", "/api/post_senden", {BK.KOPF: K_SUTE},
                      json.dumps({"an": i_ich, "text": "Netplay?"}).encode(),
                      "1.1.1.1")
        wahlen = []
        antworten = [1, 0, None]   # Nachricht 1 oeffnen -> Antworten; Ende

        def wahl(titel, optionen, **kw):
            wahlen.append((titel, list(optionen), kw.get("lines")))
            return antworten.pop(0) if antworten else None
        f5._wizard_choice = wahl
        f5._town_text_waehlen = lambda titel, vorgabe="": "Ja, gern!"
        kurz.clear()
        f5.town_post_bildschirm()
        check("Post: Liste mit ungelesener Nachricht, dann gelesen",
              "* Sute" in wahlen[0][1][1] and "Netplay?" in wahlen[0][1][1]
              and b3daten.post_neu(i_ich) == 0, wahlen[0][1])
        check("Post: lesen zeigt den ganzen Text, Antworten geht an Sute",
              wahlen[1][2] == ["Netplay?"]
              and b3daten.post_eingang(i_sute)[0]["text"] == "Ja, gern!"
              and kurz == [fm.t("town_post_gesendet")])
        antworten[:] = [1, 2, None]                # blockieren
        kurz.clear()
        f5.town_post_bildschirm()
        check("Post: Absender blockieren", b3daten.blockiert(i_ich, i_sute)
              and kurz == [fm.t("town_post_blockiert", "Sute")])
        antworten[:] = [1, 0, None]                # Blockierte -> freigeben
        f5.town_post_bildschirm()
        check("Post: Blockierte freigeben",
              not b3daten.blockiert(i_ich, i_sute))
        antworten[:] = [0, 0, None]                # neue Nachricht an Sute
        kurz.clear()
        f5.town_post_bildschirm()
        check("Post: neue Nachricht an Sute",
              b3daten.post_eingang(i_sute)[0]["text"] == "Ja, gern!"
              and len(b3daten.post_eingang(i_sute)) == 3
              and kurz == [fm.t("town_post_gesendet")],
              (kurz, [m["text"] for m in b3daten.post_eingang(i_sute)]))
        TOWN.speichern(dict(TOWN.laden(), post=False))
        seiten5 = []
        f5._textseite = lambda titel, zeilen, hint=None: seiten5.append(
            zeilen[0][0])
        f5.inp.read_action = lambda timeout=None: "back"
        f5.town_post_bildschirm()
        check("Post AUS: Hinweis, wie man einschaltet",
              seiten5 == [fm.t("town_post_aus")])
        TOWN.speichern(dict(TOWN.laden(), post=True))

        # Statuszeile: "Post: 2"
        H.set_screen(1920, 1080)
        f6 = H.make_frontend(page=0)
        geschrieben6 = []
        _t6 = f6.fb.text
        f6.fb.text = lambda x, y, text, *a, **k: (geschrieben6.append(text),
                                                  _t6(x, y, text, *a, **k))
        f6.town.post_neu = 2
        f6.town.online_andere = 1
        f6._force_full_redraw = True
        f6.draw()
        check("Hauptseite: der Umschlag mit der 2 neben '1 online'",
              "2" in geschrieben6
              and fm.t("town_online", 1) in geschrieben6)
        f6.town.post_neu = 0
        geschrieben6.clear()
        f6._force_full_redraw = True
        f6.draw()
        check("keine neue Post: nichts", "2" not in geschrieben6
              and "0" not in geschrieben6)

        # Systemmenue-Schalter: der Bot muss es erfahren
        hq = QUELLE[QUELLE.index('elif kind in ("town_post_an", "town_dm_an"):'):][:900]
        check("Schalter Post/DM: abgleichen, sonst zurueck mit Meldung",
              "self.town.abgleichen()" in hq and hq.count("TOWN.umschalten(schl)")
              == 2 and 'town_abgleich_fehler' in hq)
        f7 = H.make_frontend(page=0)
        f7.town = TOWN.Town(sender=TOWN.Sender())
        TOWN.speichern(dict(TOWN.laden(), server="http://127.0.0.1:1"))
        alt_post = TOWN.laden()["post"]
        f7.town.abgleichen()
        TOWN.umschalten("post")
        if not f7.town.abgleichen():
            TOWN.umschalten("post")
        check("Bot weg: Schalter bleibt, wie er war",
              TOWN.laden()["post"] == alt_post)
    finally:
        b3srv.stop()

finally:
    TOWN.DATEI, TOWN.LOG, TOWN.urllib.request.urlopen = _alt
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN (%d):" % len(fails))
    for f_ in fails:
        print("  -", f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
