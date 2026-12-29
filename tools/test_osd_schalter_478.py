#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Schalter "Dragend-OSD (Beta)" unter System > Start & Updates (478).

    python3 tools/test_osd_schalter_478.py
"""
import os
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
for _p in (os.environ.get("DRAGEND_WINSTUB") or "").split(os.pathsep):
    if _p:
        sys.path.insert(0, _p)
import fe.osd_paket as P                                 # noqa: E402
import fe.translations as TR                             # noqa: E402
import frontend as FE                                    # noqa: E402

fehler = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


W = tempfile.mkdtemp(prefix="osd478_")
Ort_echt, skript_echt, laeuft_echt = P.Ort, P.skript, P.laeuft
gerufen, scheitert, an = [], set(), [False]


def karte(name, osd=True, autostart=False, sofort=False):
    ort = Ort_echt(os.path.join(W, name))
    for d in (ort.frontend, ort.scripts, os.path.dirname(ort.startup)):
        os.makedirs(d)
    if osd:
        os.makedirs(os.path.join(ort.osd, "start"))
        for n in ["MiSTer", "wechsel.sh"] + ["autostart"] * autostart \
                + ["start/MiSTer"] * sofort:
            open(os.path.join(ort.osd, n), "w").close()
    P._laeuft.clear()
    del gerufen[:]
    scheitert.clear()
    return ort


def skript(ort, name):
    """Wie die echten Skripte: Autostart.sh schaltet um und nimmt beim
    Ausschalten den Sofortstart mit."""
    gerufen.append(name[12:-3])
    if name[12:-3] in scheitert:
        return False
    a, s = (os.path.join(ort.osd, *n.split("/")) for n in (
        "autostart", "start/MiSTer"))
    if "Autostart" in name:
        if os.path.exists(a):
            for n in (a, s):
                if os.path.exists(n):
                    os.remove(n)
        else:
            open(a, "w").close()
    elif "Sofort" in name:
        open(s, "w").close()
    return True


P.skript, P.laeuft = skript, lambda ort, proc="": an[0]


def da(ort, *n):
    return os.path.exists(os.path.join(ort.osd, *n))


print("Test 1: umschalten")
o = karte("fehlt", osd=False)
check("nicht eingerichtet", P.menue_stand(o) == "fehlt")
o = karte("a")
check("eingerichtet, aus", P.menue_stand(o) == "aus")
check("ein: bleibt auch nach dem Einschalten", P.umschalten(o, True)
      and da(o, "autostart") and gerufen == ["Autostart", "Test"], gerufen)
o = karte("b", autostart=True)
check("nur fuer jetzt aus gewesen: der Autostart bleibt an",
      P.umschalten(o, True) and da(o, "autostart") and gerufen == ["Test"],
      gerufen)
an[0] = True
o = karte("c", autostart=True, sofort=True)
check("aus: auch beim naechsten Einschalten", P.menue_stand(o) == "an"
      and P.umschalten(o, False) and not da(o, "autostart")
      and gerufen == ["Autostart", "Test"], gerufen)
check("der Sofortstart ist gemerkt", da(o, "sofort_merker")
      and not da(o, "start", "MiSTer"))
an[0] = False
P._laeuft.clear()
scheitert.add("Test")
check("ein, geht nicht: gemerkt bleibt er", not P.umschalten(o, True)
      and da(o, "sofort_merker") and not da(o, "autostart"), gerufen)
scheitert.clear()
del gerufen[:]
check("ein: der Sofortstart kommt zurueck, einmal", P.umschalten(o, True)
      and da(o, "autostart") and da(o, "start", "MiSTer")
      and not da(o, "sofort_merker")
      and gerufen == ["Autostart", "Sofort", "Test"], gerufen)
an[0] = True
P._laeuft.clear()
o = karte("c3", autostart=True)
P.umschalten(o, False)
check("ohne Sofortstart wird nichts gemerkt", not da(o, "sofort_merker"))
o = karte("c4", autostart=True, sofort=True)
P.umschalten(o, False, False)
check("aus nur fuer jetzt: Sofortstart unberuehrt", da(o, "start", "MiSTer")
      and not da(o, "sofort_merker") and gerufen == ["Test"], gerufen)
o = karte("c5", autostart=True)
open(os.path.join(o.osd, "sofort_merker"), "w").close()
check("aus mit altem Merker: der Sofortstart geht nicht an",
      P.umschalten(o, False) and gerufen == ["Autostart", "Test"], gerufen)
o = karte("c2")
check("laeuft schon, nur der Autostart fehlt: kein Neustart",
      P.umschalten(o, True) and gerufen == ["Autostart"], gerufen)
o = karte("d", autostart=True)
check("aus bis zum naechsten Einschalten", P.umschalten(o, False, False)
      and da(o, "autostart") and gerufen == ["Test"], gerufen)
o = karte("e", autostart=True, sofort=True)
scheitert.add("Test")
check("geht es nicht, steht alles wieder wie vorher",
      not P.umschalten(o, False) and da(o, "autostart")
      and da(o, "start", "MiSTer"), gerufen)
o = karte("f", autostart=True)
scheitert.add("Autostart")
check("Autostart geht nicht: gar nicht erst umschalten",
      not P.umschalten(o, False) and gerufen == ["Autostart"], gerufen)

print("Test 2: die echten Skripte")
if shutil.which("bash"):
    P.skript = skript_echt
    o = karte("echt")
    q = os.path.join(REPO, "dragend_osd")
    for n in ("sprache.sh", "ini_zeile.py"):
        shutil.copy(os.path.join(q, n), o.osd)
    for n in P.SKRIPTE:
        shutil.copy(os.path.join(q, "Scripts", n), o.scripts)
    with open(o.startup, "wb") as f:
        f.write(b"#!/bin/sh\nfremd\n")
    ok = P.autostart(o, True)
    with open(o.startup, "rb") as f:
        zeile = f.read()
    check("Autostart an, die fremde Zeile bleibt", ok and da(o, "autostart")
          and P.MARKE in zeile and b"\nfremd\n" in zeile, zeile)
    check("schon an: nichts mehr zu tun", P.autostart(o, True)
          and da(o, "autostart"))
    ok = P.autostart(o, False)
    with open(o.startup, "rb") as f:
        check("und wieder aus, wie vorher", ok and not da(o, "autostart")
              and f.read() == b"#!/bin/sh\nfremd\n")
    P.skript = skript
else:
    print("  --   kein bash, ausgelassen")

print("Test 3: das Fenster in Dragend")


class Fe(object):
    _prominent_message = None

    def __init__(self, antwort):
        self.antwort, self.gezeigt, self.lief = antwort, [], []

    def _wizard_choice(self, titel, wahl, initial=0, hint_key=None,
                       lines=None):
        self.wahl, self.zeilen = wahl, lines
        return self.antwort

    def draw(self, m=None, prominent=False):
        self.gezeigt.append(m)

    def _refresh_system_category(self):
        pass

    def run_script(self, p):
        self.lief.append((os.path.basename(p), P.wahl_lesen(P.Ort())))
        if self.klappt:
            P.wahl_merken(P.Ort(), None)
    klappt = False


def druecken(ort, antwort, klappt=False):
    P.Ort = lambda *a: ort
    FE.SCRIPTS_DIR = ort.scripts
    f = Fe(antwort)
    f.klappt = klappt
    FE.Frontend.osd_beta_schalten(f)
    P.Ort = Ort_echt
    return f


t, an[0] = TR.t, False
for lang in ("de", "en"):
    TR.CURRENT_LANG = lang
    o = karte("neu_" + lang, osd=False)
    inst = os.path.join(o.scripts, "Frontend_Install.sh")
    open(inst, "w").close()
    f = druecken(o, 0)
    check(lang + ": nicht eingerichtet: sagt, was kommt, Vorgabe ist nichts",
          f.wahl == [t("osd_beta_lassen"), t("osd_beta_einrichten")]
          and t("osd_beta_laden") in f.zeilen and not f.lief
          and P.wahl_lesen(o) is None, (f.wahl, f.lief))
    check(lang + ": Abbrechen: nichts", not druecken(o, None).lief)
    f = druecken(o, 1)
    check(lang + ": einrichten ueber den Installer", f.lief == [
        ("Frontend_Install.sh", "osd")], f.lief)
    check(lang + ": gescheitert: kein Auftrag fuer spaeter",
          P.wahl_lesen(o) is None)
    P.wahl_merken(o, "skript")
    druecken(o, 1)
    check(lang + ": und die alte Antwort steht wieder da",
          P.wahl_lesen(o) == "skript")
    druecken(o, 1, klappt=True)
    check(lang + ": geklappt: nichts wird zurueckgeschrieben",
          P.wahl_lesen(o) is None)
    os.remove(inst)
    f = druecken(o, 1)
    check(lang + ": Installer fehlt: gesagt", f.gezeigt[-1]
          == t("osd_beta_installer") and P.wahl_lesen(o) is None)
    o = karte("aus_" + lang)
    f = druecken(o, 1)
    check(lang + ": einschalten", f.wahl[1] == t("osd_beta_einschalten")
          and f.gezeigt == [t("osd_beta_neustart")] and da(o, "autostart"))
    an[0] = True
    o = karte("an_" + lang, autostart=True)
    f = druecken(o, 2)
    check(lang + ": aus nur fuer jetzt", f.wahl[1:] == [
        t("osd_beta_ausschalten"), t("osd_beta_nur_jetzt")]
        and da(o, "autostart") and gerufen == ["Test"], (f.wahl, gerufen))
    f = druecken(o, 1)
    check(lang + ": ausschalten", not da(o, "autostart"))
    o = karte("nein_" + lang, autostart=True)
    scheitert.add("Test")
    f = druecken(o, 1)
    check(lang + ": ging nicht: gesagt", f.gezeigt[-1]
          == t("osd_beta_fehler") and da(o, "autostart"), f.gezeigt)
    an[0] = False

shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
