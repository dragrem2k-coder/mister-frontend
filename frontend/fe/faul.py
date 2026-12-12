# -*- coding: utf-8 -*-
"""Module erst laden, wenn sie gebraucht werden (Build 408).

NUTZER: "Ich will unbedingt noch das es schneller und fluessiger
laeuft!" - Punkt 3, der Start. Bench 32 (Build 406): "Programm geladen
899 ms". Gemessen am PC: rund ein Viertel dieser Ladezeit geht an
Bibliotheken, die beim Start niemand braucht - urllib.request (zieht
ssl, http.client und email nach sich), http.server und xml.etree.
Gebraucht werden sie fuers Netz (RetroAchievements, Town,
Update-Pruefung, Kultboy), fuer die Verwaltung im Browser und das
Stream-Overlay und fuer Arcade-Dateien - und fast immer in einem Faden
NACH dem ersten Bild.

NICHT FUER MODULE, DIE AUCH ALLEIN LAUFEN: fe/rueckfall.py (die
Installer rufen es vor dem Update) und fe/sicherung.py (das es dann als
"import sicherung" holt) kennen das Paket fe nicht - dort bleibt es beim
gewohnten import.

WIE: Modul("urllib") steht dort, wo vorher "import urllib.request"
stand, unter DEMSELBEN Namen. Beim ersten Zugriff auf ein Attribut wird
das echte Modul geladen; urllib.request, urllib.error usw. laedt er als
Untermodul nach. Alles andere bleibt, wie es war:

  * urllib.request.urlopen(...) ruft das echte urlopen.
  * except urllib.error.HTTPError greift wie vorher - der Ausdruck wird
    erst ausgewertet, wenn eine Ausnahme ankommt.
  * TOWN.urllib.request.urlopen = attrappe (so ersetzen die Pruefungen
    das Netz) setzt das Attribut am ECHTEN Modul, genau wie vorher.

Laden ist sicher aus mehreren Faeden: importlib nimmt dafuer seine
eigene Sperre je Modul.

tools/test_faul_laden.py prueft, dass die Module beim Start wirklich
nicht geladen werden und dass alles danach gleich funktioniert."""
import importlib


class Modul(object):
    """Stellvertreter fuer ein Modul, das erst beim ersten Zugriff
    geladen wird."""

    __slots__ = ("_faul_name", "_faul_mod")

    def __init__(self, name):
        object.__setattr__(self, "_faul_name", name)
        object.__setattr__(self, "_faul_mod", None)

    def _faul_laden(self):
        mod = self._faul_mod
        if mod is None:
            mod = importlib.import_module(self._faul_name)
            object.__setattr__(self, "_faul_mod", mod)
        return mod

    def __getattr__(self, attr):
        mod = self._faul_laden()
        try:
            return getattr(mod, attr)
        except AttributeError:
            pass
        # Ein Untermodul (urllib -> urllib.request), das noch niemand
        # geladen hat. Gibt es keins, bleibt es beim AttributeError.
        voll = self._faul_name + "." + attr
        try:
            return importlib.import_module(voll)
        except ModuleNotFoundError as e:
            if e.name != voll:
                raise                 # dem Untermodul fehlt etwas
            raise AttributeError(attr)

    def __setattr__(self, attr, wert):
        setattr(self._faul_laden(), attr, wert)

    def __repr__(self):
        return "<faul geladenes Modul %s%s>" % (
            self._faul_name, "" if self._faul_mod is None else " (geladen)")
