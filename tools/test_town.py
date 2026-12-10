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
    check("Systemmenue: Gruppe da, ohne Einrichtung nur 'Einrichten'",
          [e[1] for e in town_gruppe()["items"]] == ["town_test"]
          and town_gruppe()["items"][0][0] == fm.t("sys_town_einrichten"))
    TOWN.speichern({"webhook": HOOK, "name": "Dragrem"})
    g = town_gruppe()["items"]
    check("eingerichtet: Test + drei Schalter (alle AUS)",
          [e[1] for e in g] == ["town_test", "town_spielt", "town_erfolge",
                                "town_netplay_an"]
          and g[0][0] == fm.t("sys_town_test", "Dragrem")
          and g[1][0] == fm.t("sys_town_spielt_aus"), [e[0] for e in g])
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
    st = V.anfrage("POST", "/api/town", K, "192.168.1.2", {"entfernen": True})
    check("POST ohne X-Dragend: 403", st[0] == 403
          and TOWN.laden()["webhook"] == HOOK)
    html = open(VW.HTML, encoding="utf-8").read()
    check("Seite: Reiter Town, Formular, deutsch und englisch",
          'id="tab-town"' in html and 'id="ansicht-town"' in html
          and 'type="password" id="town-webhook"' in html
          and '"/api/town_test"' in html and '"town"]' in html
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
