"""Ansichtswechsel ohne Aufploppen, Logos ohne Ansammeln (Build 440).

NUTZER: "wenn ich die ansicht per tastenkombination wechsel sehe ich
eins, die anderen ploppen erst auf wenn ich das scrollen anfange" -
und: "das war vorher nicht".

  1. Ein Aufbau, den eine Taste ausloest, bricht nicht mehr ab - er
     laedt alles, auch wenn schon die naechste Eingabe wartet (das
     Loslassen der Kombination). Abbrechen darf nur das Nachzeichnen.
  2. Ein abgebrochenes Nachzeichnen kommt wieder (bis Build 439 blieb
     es als erledigt stehen), und nach NACHZEICHNEN_ABBRUECHE_MAX
     Abbruechen laeuft es einmal ganz durch.
  3. Geschuetzt im Speicher sind nur die Kategoriebilder der Ansicht,
     in der die Hauptseite steht; die einer frueheren gehen wie Cover.
  4. Auch geschuetzte Bilder belegen hoechstens LOGO_SCHUTZ_MAX, wenn
     Cover Platz brauchen.

Ausfuehren:
    python3 tools/test_ansicht_wechsel_440.py
"""
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                        # noqa: E402

import fe.art as A                                          # noqa: E402

# Build 444: die Cover hier sind erfunden, es gibt keine Dateien - sonst
# fragte der Zeichenpfad gar nicht erst danach.
H.fm.sicher_ohne_cover = lambda pfad: False
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


def frischer_cache():
    c = A.ArtCache()
    c.scaled = {}
    c.scaled_order = []
    c.scaled_bytes = 0
    return c


def ablegen(c, pfad, w, h, n):
    c._scaled_cache_put((pfad, "box", w, h), (w, h, bytearray(n)))


LOGO = A.SYSART_BASE + "/%s.art"
COVER = "/media/fat/frontend/art_hd/SNES/Cover%03d.art"

# ---------------------------------------------------------------------------
print("Test 1: ein Aufbau aus einer Taste laedt alles")
# ---------------------------------------------------------------------------
H.set_screen(1920, 1080)
fe = H.make_frontend(page=1)


class Inp(object):
    """Es wartet IMMER eine Eingabe - wie beim Loslassen der Kombination."""

    def __init__(self):
        self.n = 0

    def eingabe_anstehend(self):
        self.n += 1
        return True


geladen = []
echt_get = A._thumb_cache_get


def get_mit(*a, **kw):
    # Nur der Hauptfaden zaehlt: der Nachlade-Faden liest seit Build 441
    # auch ohne "Cover sofort" voraus und haelt niemanden auf.
    if threading.current_thread() is threading.main_thread():
        geladen.append(a[0])
    return echt_get(*a, **kw)


echtes_inp = fe.inp
A._thumb_cache_get = get_mit
try:
    fe.inp = Inp()
    A.ART.scaled = {}
    A.ART.scaled_order = []
    A.ART.scaled_bytes = 0
    abbr0 = A.ART.abbrueche
    fe.draw_page_items()
    check("es wird geladen, obwohl eine Eingabe wartet", len(geladen) >= 1,
          len(geladen))
    check("die Eingabe wird dafuer nicht einmal gefragt", fe.inp.n == 0,
          fe.inp.n)
    check("kein Abbruch gezaehlt", A.ART.abbrueche == abbr0)
    fe.page = 0
    geladen[:] = []
    fe.draw_page_cats()
    check("auf der Hauptseite ebenso: nicht gefragt", fe.inp.n == 0,
          fe.inp.n)
    fe.page = 1

    # -----------------------------------------------------------------------
    print()
    print("Test 2: das Nachzeichnen bricht ab - und kommt wieder")
    # -----------------------------------------------------------------------
    A.ART.scaled = {}
    A.ART.scaled_order = []
    A.ART.scaled_bytes = 0
    geladen[:] = []
    fe._nachzeichnen_abgebrochen = 0
    fe._settled_redrawn = False
    A.ART._deferred_something = False
    abgebrochen = fe._nachzeichnen_lauf()
    check("beim Nachzeichnen wird gefragt und abgebrochen",
          abgebrochen and fe.inp.n >= 1 and not geladen,
          (abgebrochen, fe.inp.n, geladen[:2]))
    check("es bleibt offen (nicht erledigt) und vermerkt",
          fe._settled_redrawn is False and A.ART._deferred_something)
    check("ein Abbruch in Folge gezaehlt", fe._nachzeichnen_abgebrochen == 1)
    check("die Frage ist danach wieder weg",
          A.ART.abbruch_frage is None and not fe._im_nachzeichnen)
    for _ in range(fe.NACHZEICHNEN_ABBRUECHE_MAX - 1):
        fe._nachzeichnen_lauf()
    check("nach %d Abbruechen in Folge ..." % fe.NACHZEICHNEN_ABBRUECHE_MAX,
          fe._nachzeichnen_abgebrochen == fe.NACHZEICHNEN_ABBRUECHE_MAX)
    geladen[:] = []
    abgebrochen = fe._nachzeichnen_lauf()
    check("... laeuft es einmal ganz durch und laedt",
          not abgebrochen and len(geladen) >= 1, len(geladen))
    check("und ist danach erledigt, der Zaehler auf null",
          fe._settled_redrawn is True and fe._nachzeichnen_abgebrochen == 0)

    class Ruhig(Inp):
        def eingabe_anstehend(self):
            self.n += 1
            return False
    fe.inp = Ruhig()
    A.ART.scaled = {}
    A.ART.scaled_order = []
    A.ART.scaled_bytes = 0
    check("ohne wartende Eingabe: gleich erledigt",
          fe._nachzeichnen_lauf() is False and fe._settled_redrawn is True)

    # Eine Ausnahme beim Zeichnen laesst den Vermerk nicht stehen.
    echt_items = fe.draw_page_items

    def wirft():
        raise RuntimeError("Absicht")
    fe.draw_page_items = wirft
    try:
        fe._nachzeichnen_lauf()
    except RuntimeError:
        pass
    fe.draw_page_items = echt_items
    check("nach einer Ausnahme steht _im_nachzeichnen nicht mehr",
          not fe._im_nachzeichnen)
finally:
    A._thumb_cache_get = echt_get
    fe.inp = echtes_inp

# ---------------------------------------------------------------------------
print()
print("Test 3: geschuetzt sind nur die Bilder der aktuellen Ansicht")
# ---------------------------------------------------------------------------
c = frischer_cache()
c.logo_schutz = frozenset([(351, 468), (180, 241)])     # Galerie, 1080p
gross = c.SCALED_BUDGET // 40          # 40 Stueck fuellen das Budget
for n in ("SNES", "NES", "MD"):
    ablegen(c, LOGO % n, 304, 792, gross)               # alte Ansicht
    ablegen(c, LOGO % n, 351, 468, gross)               # aktuelle
for i in range(60):
    ablegen(c, COVER % i, 200, 280, gross)
alt = [k for k in c.scaled if A._ist_kategorie_logo(k[0]) and k[2] == 304]
neu = [k for k in c.scaled if A._ist_kategorie_logo(k[0]) and k[2] == 351]
check("die Bilder der aktuellen Ansicht bleiben", len(neu) == 3, neu)
check("die der alten Ansicht werden verdraengt", alt == [], alt)
check("die neuesten Cover sind da", (COVER % 59, "box", 200, 280) in c.scaled)
check("das Budget wird gehalten",
      c.scaled_bytes <= c.SCALED_BUDGET + gross, c.scaled_bytes)

c = frischer_cache()                       # ohne Angabe: wie bisher
for n in ("SNES", "NES", "MD"):
    ablegen(c, LOGO % n, 304, 792, gross)
for i in range(30):
    ablegen(c, COVER % i, 200, 280, gross)
check("ohne logo_schutz bleiben alle Logos (wie bis Build 439)",
      len([k for k in c.scaled if A._ist_kategorie_logo(k[0])]) == 3)

# ---------------------------------------------------------------------------
print()
print("Test 4: hoechstens LOGO_SCHUTZ_MAX fuer geschuetzte Bilder")
# ---------------------------------------------------------------------------
c = frischer_cache()
c.logo_schutz = frozenset([(1079, 517)])                # Dashboard
stueck = c.SCALED_BUDGET // 16
for i in range(14):                                     # 14/16 des Budgets
    ablegen(c, LOGO % ("K%02d" % i), 1079, 517, stueck)
for i in range(40):
    ablegen(c, COVER % i, 200, 280, stueck)
logos = [k for k in c.scaled if A._ist_kategorie_logo(k[0])]
logo_bytes = sum(len(c.scaled[k][2]) for k in logos)
check("geschuetzte Bilder belegen hoechstens LOGO_SCHUTZ_MAX",
      logo_bytes <= c.LOGO_SCHUTZ_MAX, "%d MB" % (logo_bytes >> 20))
check("aber nicht mehr als noetig (Buchfuehrung des Deckels)",
      logo_bytes > c.LOGO_SCHUTZ_MAX - stueck, "%d MB" % (logo_bytes >> 20))
check("geflogen sind die aeltesten",
      (LOGO % "K00", "box", 1079, 517) not in c.scaled
      and (LOGO % "K13", "box", 1079, 517) in c.scaled)
covers = [k for k in c.scaled if not A._ist_kategorie_logo(k[0])]
check("und Cover haben wieder Platz", len(covers) >= 6, len(covers))
check("die Buchfuehrung stimmt",
      c.scaled_bytes == sum(len(v[2]) for v in c.scaled.values())
      and len(c.scaled) == len(c.scaled_order))
# Der Deckel wird mitten in EINER Verdraengung erreicht: ein grosses
# Bild muss mehrere wegschieben - ab dem Deckel gehen keine Logos mehr.
c = frischer_cache()
c.logo_schutz = frozenset([(1079, 517)])
stueck = c.SCALED_BUDGET // 64
for i in range(40):                                     # 40/64
    ablegen(c, LOGO % ("D%02d" % i), 1079, 517, stueck)
ablegen(c, COVER % 999, 200, 280, 36 * stueck)          # +36/64
logo_bytes = sum(len(v[2]) for k, v in c.scaled.items()
                 if A._ist_kategorie_logo(k[0]))
check("in einer Verdraengung: Logos bis genau an den Deckel",
      logo_bytes == c.LOGO_SCHUTZ_MAX, "%d von %d Stueck" % (
          logo_bytes // stueck, c.LOGO_SCHUTZ_MAX // stueck))

# ---------------------------------------------------------------------------
print()
print("Test 5: das Frontend setzt den Schutz nach der Ansicht")
# ---------------------------------------------------------------------------
A.ART.logo_schutz = None
fe2 = H.make_frontend(page=0)
check("beim Start gesetzt", isinstance(A.ART.logo_schutz, frozenset)
      and len(A.ART.logo_schutz) >= 1, A.ART.logo_schutz)
erwartet = frozenset((b, h) for b, h, _f in fe2._kat_logo_kaesten("galerie"))
check("fuer eine Ansicht genau ihre Kaesten",
      fe2._logo_schutz_setzen("galerie") == erwartet
      and A.ART.logo_schutz == erwartet, A.ART.logo_schutz)
echt_k = fe2._kat_logo_kaesten
fe2._kat_logo_kaesten = lambda *a, **k: 1 / 0
check("ein Fehler laesst den alten Stand",
      fe2._logo_schutz_setzen("karussell") == erwartet)
fe2._kat_logo_kaesten = echt_k
fe2._logo_vorgeladen_fuer = None
_alt_ansicht = fe2.aktuelle_ansicht_haupt
fe2.aktuelle_ansicht_haupt = lambda: "raster"
fe2._logo_vorladen_pruefen()
fe2.aktuelle_ansicht_haupt = _alt_ansicht
check("der Ansichtswechsel im Leerlauf stellt ihn um",
      A.ART.logo_schutz == frozenset(
          (b, h) for b, h, _f in fe2._kat_logo_kaesten("raster")),
      A.ART.logo_schutz)
A.ART.logo_schutz = None

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
