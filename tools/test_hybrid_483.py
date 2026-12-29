#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 483: Auftrag ohne fehlende Cover, ruhiges Overlay, Hybrid & Ports.

  1  der Auftrag fuer den PC nennt nur Cover, die es gibt
  2  Vorbereiten und "Miniaturen pruefen" zaehlen genauso
  3  die Kategorie: Quellen, Namen, Reihenfolge, zwei Fassungen
  4  sie steht am alten Platz, Einstellungen des Nutzers gelten weiter
  5  das Overlay holt ein Cover erst beim Stehenbleiben (in Chrome)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import _harness as H                                        # noqa: E402
fm = H.fm
import fe.art as A                                          # noqa: E402
import fe.filter as FI                                      # noqa: E402
import fe.hauptseite as HS                                  # noqa: E402
import fe.hybride as HY                                     # noqa: E402
import fe.scan as SC                                        # noqa: E402

fails = []
TMP = tempfile.mkdtemp(prefix="b483_")


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if not cond else ""))
    if not cond:
        fails.append(label)


def datei(*teile, inhalt=b""):
    p = os.path.join(TMP, *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


print("Test 1: der Auftrag nennt nur Cover, die es gibt")
HD, SD = os.path.join(TMP, "art_hd"), os.path.join(TMP, "art")
da = [datei("art_hd", "SNES", "Da %d.png" % i, inhalt=b"x" * (i + 1))
      for i in range(3)]
da.append(datei("art_hd", "SNES", "Alt.art", inhalt=b"ART1"))
os.makedirs(SD, exist_ok=True)
fm.ART_HD = A.ART_HD = HD
fm.ART_BASE = A.ART_BASE = SD
A._art_index_cache.clear()
A.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
A.thumb_cache_modus_setzen(True)
H.set_screen(1920, 1080)


def spiel(name):
    return (name, "game", ("/r/" + name, ".sfc", "SNES", None, (1, "f", 0)))


def frontend():
    fe = H.make_frontend(page=0)
    fe.cats = [("SNES", {"items": [spiel("Da %d" % i) for i in range(3)]
                         + [spiel("Alt")]
                         + [spiel("Ohne %d" % i) for i in range(50)],
                         "folders": {}}, "SNES"),
               ("NES", {"items": [spiel("Nichts")], "folders": {}}, "NES")]
    fe.AUFTRAG_DATEI = os.path.join(TMP, "auftrag.json")
    fe.kategorie_logo_auftraege = lambda: []
    fe.build_categories = lambda *a, **k: None
    return fe


fe = frontend()
kaesten = len(fe.vorbereitungs_kaesten(fe._vorbereitung_geo()))
fe._thumb_prewarm_durchlauf(nur_auftrag=True)
with open(fe.AUFTRAG_DATEI, encoding="utf-8") as f:
    auftrag = json.load(f)
pfade = [e["p"] for e in auftrag["cover"]]
check("genau die vier vorhandenen Cover",
      sorted(map(os.path.normcase, pfade))
      == sorted(map(os.path.normcase, da)), pfade)
check("jedes mit allen Groessen",
      kaesten >= 3 and all(len(e["k"]) == kaesten for e in auftrag["cover"]),
      auftrag["cover"][:1])
# Nach dem Einlesen verschwunden: der Index kennt es noch
weg = da[1]
os.remove(weg)
A.quelldaten_vergessen()
fe._prewarm_auftrag_schreiben([(p, [(100, 100)]) for p in da],
                              [(os.path.join(TMP, "logo.art"), 5, 5)])
with open(fe.AUFTRAG_DATEI, encoding="utf-8") as f:
    pfade = [e["p"] for e in json.load(f)["cover"]]
check("ein inzwischen geloeschtes Cover und ein fehlendes Logo bleiben weg",
      pfade == [p for p in da if p != weg], pfade)
datei("art_hd", "SNES", "Da 1.png", inhalt=b"xx")
A.quelldaten_vergessen()

print("Test 2: Vorbereiten und Miniaturen pruefen")
fe = frontend()
gerechnet = []


class EinKern(object):
    def start(self):
        return False

    def frei(self):
        return True

    def beenden(self):
        pass


alt = fm.prewarm_thumb_mehrfach, fm.Doppelkern
fm.prewarm_thumb_mehrfach = lambda p, k: (gerechnet.append(p)
                                          or ["fertig"] * len(k))
fm.Doppelkern = EinKern
try:
    fe._thumb_prewarm_durchlauf()
finally:
    fm.prewarm_thumb_mehrfach, fm.Doppelkern = alt
check("gerechnet wird je vorhandenem Cover einmal", len(gerechnet) == 4,
      gerechnet)
z = fe.miniaturen_bilanz()
check("Miniaturen pruefen: vier Cover, Spiele ohne Cover fehlen nicht",
      z[0] == ("SNES", 54, 4, 0, 4 * kaesten)
      and z[1] == ("NES", 1, 0, 0, 0), z)

print("Test 3: was in die Kategorie kommt")
KARTE = os.path.join(TMP, "karte")
for n in ("3S-ARM_20261021", "DUKE3D", "Chess_20240410", "NBlood", "Quake",
          "MalditaCastilla_20260927", "Sonic_Mania_20260427",
          "Sonic_Mania_20260827", "Sonic_Mania_43_20260427",
          "PSX2XCPU_20260413", "DVD_Player", "GenMidi_20240817"):
    datei("karte", "_Other", n + ".rbf")
datei("karte", "_Other", "Maldita Castilla.mgl")
datei("karte", "_Custom Cores", "PapriumMD.mgl")
datei("karte", "_Custom Cores", "Cores", "Paprium.rbf")
datei("karte", "_Pinedra Collection", "Quake.mgl")
datei("karte", "_Pinedra Collection", "Ikaruga.mgl")
datei("karte", "_Computer", "C64_20260101.rbf")
datei("karte", "_Netplay", "Raum.mgl")
SC.BASE = KARTE
OHNE = fm.Frontend.DROP_ENTIRELY


def kategorien(**k):
    return SC.scan_cores(**k)


kats = kategorien(ohne=OHNE)
namen = [k[0] for k in kats]
check("eine Kategorie am Platz von Custom Cores",
      namen == ["Computer", "Hybrid & Ports", "Netplay"], namen)
inhalt = dict((k[0], k[1]) for k in kats)["Hybrid & Ports"]
check("Hybride, Pinedra und Custom Cores, nach Namen sortiert",
      [e[0] for e in inhalt] == [
          "Blood", "Duke Nukem 3D", "Ikaruga", "Maldita Castilla",
          "PapriumMD", "Quake", "Quake - Pinedra", "Sonic Mania",
          "Sonic Mania 4-3", "Street Fighter III 3rd Strike"],
      [e[0] for e in inhalt])
wo = {e[0]: os.path.relpath(e[2], KARTE).replace(os.sep, "/")
      for e in inhalt}
check("die .mgl geht vor, sonst die neueste Fassung",
      wo["Maldita Castilla"] == "_Other/Maldita Castilla.mgl"
      and wo["Sonic Mania"] == "_Other/Sonic_Mania_20260827.rbf", wo)
check("Quake einzeln und von Pinedra sind zwei Eintraege",
      wo["Quake"] == "_Other/Quake.rbf"
      and wo["Quake - Pinedra"] == "_Pinedra Collection/Quake.mgl", wo)
check("Namen taugen als Dateiname",
      not [n for n in HY.HYBRIDE.values() if set(n) & set('/\\:*?"<>|')])
check("das Systemmenue liest nur seine Ordner",
      [k[0] for k in kategorien(nur={"Consoles"})] == [])
check("ausgelassen heisst ausgelassen",
      "Hybrid & Ports" not in [k[0] for k in kategorien(
          ohne=OHNE | {"Hybrid & Ports"})])
check("der markierte Zuletzt-Ordner zaehlt nicht mit",
      "PapriumMD" not in [e[0] for k in kategorien(
          ohne=OHNE, skip_dir=os.path.join(KARTE, "_Custom Cores"))
          for e in k[1]])
shutil.rmtree(os.path.join(KARTE, "_Custom Cores"))
shutil.rmtree(os.path.join(KARTE, "_Pinedra Collection"))
namen = [k[0] for k in kategorien(ohne=OHNE)]
check("ohne _Custom Cores kommt sie aus _Other",
      namen == ["Computer", "Netplay", "Hybrid & Ports"], namen)
for n in os.listdir(os.path.join(KARTE, "_Other")):
    if not n.startswith(("Chess", "PSX2", "DVD", "GenMidi")):
        os.remove(os.path.join(KARTE, "_Other", n))
check("ohne Hybride gibt es die Kategorie nicht",
      [k[0] for k in kategorien(ohne=OHNE)] == ["Computer", "Netplay"])

print("Test 4: Einstellungen von frueher gelten weiter")
check("Hauptseite: dasselbe Kuerzel wie Custom Cores",
      HS.schluessel("Hybrid & Ports") == HS.schluessel("Custom Cores")
      == "name:Custom Cores", HS.schluessel("Hybrid & Ports"))
kats = [("NES", {}, "NES"), ("Hybrid & Ports", {}, None),
        ("System", {}, None)]
check("ausgeblendet bleibt ausgeblendet",
      [k[0] for k in HS.anwenden(kats, aus=["name:Custom Cores"],
                                 reihenfolge=[])] == ["NES", "System"])
FI.KATEGORIEN_DATEI = os.path.join(TMP, "filter.json")
with open(FI.KATEGORIEN_DATEI, "w", encoding="utf-8") as f:
    json.dump([{"name": "F", "kat": "Custom Cores", "filter": {}},
               {"name": "G", "kat": "SNES", "filter": {}}], f)
check("gemerkte Filter finden ihre Kategorie",
      [e["kat"] for e in FI.gemerkte_laden()] == ["Hybrid & Ports", "SNES"],
      FI.gemerkte_laden())
check("dasselbe Abzeichen",
      A._category_art_key("Hybrid & Ports", None) == "CUSTOM_CORES")

print("Test 5: das Overlay")
with open(os.path.join(REPO, "frontend", "stream_overlay.html"),
          encoding="utf-8") as f:
    html = f.read()
CHROME = [p for p in (
    shutil.which("google-chrome"), shutil.which("chromium"),
    shutil.which("chromium-browser"),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe")
    if p and os.path.exists(p)]
VORN = """<script>
const abrufe=[]; const horcher={};
window.EventSource=class{addEventListener(n,f){horcher[n]=f;} close(){}};
// Bilder: merken statt laden, antworten nach 100 ms
for(const id of ['boxart','ra-wall-cover']){
  const b=document.getElementById(id); let s=null, nr=0;
  b.getAttribute=()=>s;              // ein echtes src wuerde laden
  Object.defineProperty(b,'src',{get:()=>s,set:v=>{
    s=v; abrufe.push(id[0]+':'+v.split('name=')[1]);
    const n=++nr;
    setTimeout(()=>{ if(n!==nr) return;
      const f=v.includes('leer')?b.onerror:b.onload; if(f) f(); },100);
  }});
}
</script><script>"""
HINTEN = """<script>
(async()=>{
 const w=ms=>new Promise(r=>setTimeout(r,ms));
 const sag=(n,d)=>horcher[n]({data:JSON.stringify(d)});
 const zu=n=>sag('state',{syskey:'SNES',name:n,list:[]});
 const st=()=>{const b=document.getElementById('boxart').classList;
   return [abrufe.splice(0).join(' '),b.contains('hidden'),
           b.contains('wartet')];};
 const e=[]; sag('config',{ra_wall_cover:'links'});
 for(let i=1;i<=20;i++){zu('S'+i); await w(80);}
 e.push(st()); await w(600); e.push(st());
 zu('S20'); await w(600); e.push(st());
 zu('A'); await w(350); zu('B'); await w(150); e.push(st());
 await w(500); e.push(st());
 zu('leer'); await w(600); e.push(st());
 zu('A'); await w(100); sag('state',{syskey:'',name:'Menue',list:[]});
 await w(600); e.push(st());
 zu('A'); await w(600); e.push(st());
 const p=document.createElement('pre'); p.id='erg';
 p.textContent='<<'+JSON.stringify(e)+'>>'; document.body.appendChild(p);
})();
</script>"""
if not CHROME:
    print("  --   kein Chrome gefunden, dieser Teil entfaellt")
else:
    kopf, rest = html.split("<script>", 1)
    seite = datei("overlay.html", inhalt=(
        kopf + VORN + rest.replace("</body>", HINTEN + "</body>")
    ).encode("utf-8"))
    raus = subprocess.run(
        [CHROME[0], "--headless=new", "--disable-gpu", "--no-first-run",
         "--no-sandbox", "--user-data-dir=" + os.path.join(TMP, "chrome"),
         "--virtual-time-budget=15000", "--dump-dom",
         "file:///" + seite.replace(os.sep, "/").lstrip("/")],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        timeout=90).stdout.decode("utf-8", "replace")
    try:
        e = json.loads(raus.split("&lt;&lt;[[")[1].split("]]&gt;&gt;")[0]
                       .join(("[[", "]]")))
    except (IndexError, ValueError):
        e = None
    check("Seite laeuft", e is not None and len(e) == 8, raus[-300:])
    if e and len(e) == 8:
        check("20 schnelle Schritte: kein einziger Abruf",
              e[0][0] == "", e[0])
        check("stehen geblieben: ein Abruf je Bild, dann sichtbar",
              e[1] == ["b:S20 r:S20", False, False], e[1])
        check("dasselbe Spiel noch einmal gemeldet: kein Abruf",
              e[2] == ["", False, False], e[2])
        check("ein altes Bild kommt nicht neben den neuen Titel",
              e[3] == ["b:A r:A", False, True], e[3])
        check("danach das richtige", e[4] == ["b:B r:B", False, False], e[4])
        check("kein Cover: Platz verschwindet", e[5][1] is True, e[5])
        check("weiter ins Menue: der bestellte Abruf entfaellt",
              e[6][0] == "" and e[6][1] is True, e[6])
        check("und danach geht es wieder", e[7] == ["b:A r:A", False, False],
              e[7])

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
