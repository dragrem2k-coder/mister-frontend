#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oberflaeche von Dragend-Server gegen den nachgebauten Server. Wird von
test_dragend_server.py --fenster gerufen: W, Bildordner (leer = keine)."""
import os
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HIER, "..", "pc_tools"))
import dragend_server_pc as P                                  # noqa: E402
import dragend_server_netz as N                                # noqa: E402

W, BILDER = sys.argv[1], sys.argv[2]
fehler = []


def check(was, ok, info=""):
    print(("  OK   " if ok else "  FEHL ") + was
          + ("" if ok else "  %s" % (info,)))
    if not ok:
        fehler.append(was)


class Server(N.Server):
    gerufen = []

    def konsole(self, was):
        self.gerufen.append(was)
        return subprocess.Popen([sys.executable, "-c", ""])


s = Server("anna", "192.0.2.5", ssh=[sys.executable, os.path.join(
    HIER, "_dragend_server_ssh.py")], schluessel=os.path.join(W, "k"))
root, dnd = P.fenster_bauen()
root.report_callback_exception = lambda *a: (
    fehler.append("Ausnahme"), sys.__excepthook__(*a))
N.github_version_echt = N.github_version
N.github_version = lambda **_k: "9.9"
app = P.App(root, os.path.join(W, "einst.json"), server=s, dnd=dnd)
app.still = True
app.einst["ordner"] = os.path.join(W, "pc2")
os.makedirs(app.einst["ordner"], exist_ok=True)


def warte(bed, zeit=25):
    ende = time.monotonic() + zeit
    while time.monotonic() < ende:
        root.update()
        if bed():
            root.update()
            return True
        time.sleep(0.01)
    return False


def bild(name):
    if not BILDER:
        return
    from PIL import ImageGrab
    root.attributes("-topmost", True)
    root.lift()
    for _ in range(12):
        root.update()
        time.sleep(0.03)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    ImageGrab.grab((x, y, x + root.winfo_width(),
                    y + root.winfo_height())).save(
        os.path.join(BILDER, name + ".png"))


def ruhe():
    return not app.laeuft


def zeilen(b):
    return [b.item(i, "values") for i in b.get_children()]


def waehle(b, text):
    b.selection_set([i for i in b.get_children()
                     if any(text == str(v).strip(" ▸")
                            for v in b.item(i, "values"))])
    return bool(b.selection())


print("Test 10: die Fenster")
check("Uebersicht", warte(lambda: app.stand) and app.kachel["bot"][0].cget(
    "text") == "läuft" and zeilen(app.st_baum)[0][0] == "Mia"
    and "Zelda" in zeilen(app.st_baum)[0][1], zeilen(app.st_baum))
bild("1_stand")
check("Fenster passt auf den Schirm", root.winfo_rooty()
      + root.winfo_height() <= root.winfo_screenheight())
app.dienst("bot", "restart")
for _ in range(8):
    root.update()
    time.sleep(0.02)
check("Fortschritt ist zu sehen", app.jobleiste.winfo_ismapped()
      and app.jobleiste.winfo_height() > 30)
bild("9_job")
check("neu starten", warte(ruhe) and "anhalten"
      not in app.letzte_meldung)
warte(lambda: not app.stand_laeuft)
app.zeige("proto")
check("Protokoll", warte(lambda: "Probe" in app.p_text.get("1.0", "end")))
app.p_fehler.select()
app.proto_zeigen()
check("nur Fehler", "Town laeuft" not in app.p_text.get("1.0", "end")
      and "Probe" in app.p_text.get("1.0", "end"))
bild("2_proto")
app.zeige("spieler")
check("Spieler", warte(lambda: len(zeilen(app.s_baum)) == 3))
app.s_such.insert(0, "to")
app.spieler_zeigen()
check("suchen", [z[0] for z in zeilen(app.s_baum)] == ["Tom"])
waehle(app.s_baum, "Tom")
app.spieler_tat("sperren")
check("sperren", warte(ruhe) and warte(
    lambda: zeilen(app.s_baum)[0][5] == "gesperrt"))
app.s_such.delete(0, "end")
app.spieler_zeigen()
check("Auswahl bleibt nach dem Neuladen", [
    e["name"] for e in app.gewaehlt(app.s_baum, "spieler")] == ["Tom"])
bild("3_spieler")
app.spieler_tat("loeschen")
check("gesperrte erst entsperren", ruhe() and "entsperren"
      in app.letzte_meldung)
app.spieler_tat("sperren")
warte(ruhe)
warte(lambda: not any(z[5] for z in zeilen(app.s_baum)))
app.antwort = False
app.spieler_tat("loeschen")
check("nein heisst nein", ruhe())
app.antwort = True
app.spieler_tat("schluessel")
check("neuer Schluessel", warte(ruhe) and warte(
    lambda: app.letzte_meldung.startswith("Neuer Schlüssel")))
app.zeige("chat")
check("Chat, das Neueste oben", warte(
    lambda: len(zeilen(app.c_baum)) == 3)
    and zeilen(app.c_baum)[0][2] == "Hallo 2")
bild("4_chat")
waehle(app.c_baum, "Hallo 1")
app.chat_weg()
check("Nachricht loeschen", warte(ruhe) and warte(
    lambda: len(zeilen(app.c_baum)) == 2))
app.zeige("sich")
warte(lambda: zeilen(app.si_baum))
app.sich_jetzt()
check("jetzt sichern", warte(ruhe) and warte(
    lambda: len(zeilen(app.si_baum)) == 3)
    and "USB-Platte" in app.letzte_meldung, app.letzte_meldung)
bild("5_sich")
waehle(app.si_baum, "Server")
app.sich_ansehen()
check("ansehen", warte(ruhe) and "3 Spieler" in app.letzte_meldung,
      app.letzte_meldung)
app.sich_holen()
check("holen", warte(ruhe) and "1 Datei geholt" in app.letzte_meldung,
      app.letzte_meldung)
app.sich_zurueck()
check("zurueckspielen: erst ansehen, dann fragen", warte(
    lambda: ruhe() and "läuft wieder" in app.letzte_meldung),
    app.letzte_meldung)
db = os.path.join(app.einst["ordner"], os.listdir(app.einst["ordner"])[0])
app.sich_vom_pc(db)
check("vom PC", warte(lambda: "Sehe" in (app.laeuft or "")) and warte(
    lambda: ruhe() and "läuft wieder" in app.letzte_meldung),
    app.letzte_meldung)
waehle(app.si_baum, "Volle Sicherung")
app.sich_zurueck()
check("eine volle nur holen", ruhe() and "Umzug" in app.letzte_meldung)
app.sich_voll()
check("volle Sicherung im Konsolenfenster", s.gerufen[-1:] == ["voll"])
app.zeige("platte")
check("Platte", warte(lambda: len(zeilen(app.u_baum)) == 3)
      and "frei von" in app.u_frei.cget("text"))
bild("6_platte")
waehle(app.u_baum, "dragend-town")
app.platte_weg()
check("der Ordner des Bots bleibt", ruhe() and "gehört dem Bot"
      in app.letzte_meldung)
app.platte_laden("Bilder")
warte(lambda: app.pfad == "Bilder")
app.hinauf([db])
check("hinauf", warte(lambda: "1 Datei auf" in app.letzte_meldung)
      and warte(lambda: len(zeilen(app.u_baum)) == 3), app.letzte_meldung)
app.antwort = False
app.hinauf([db])
check("gibt es schon: fragt erst", warte(
    lambda: "gibt es dort schon" in app.letzte_meldung) and ruhe())
app.antwort = True
waehle(app.u_baum, "leer.txt")
app.platte_weg()
check("loeschen", warte(ruhe) and warte(
    lambda: len(zeilen(app.u_baum)) == 2)
    and os.path.isfile(os.path.join(W, "platte", "Papierkorb", "leer.txt")))
app.platte_hoch()
check("eine Ebene hoeher", warte(lambda: app.pfad == ""))
app.zeige("update")
check("Update: es gibt einen neueren", warte(
    lambda: "neuer als deiner" in app.b_neu.cget("text")))
app.update_datei(os.path.join(W, "neu.tar.gz"))
check("Paket aufspielen", app.laeuft and warte(ruhe)
      and app.letzte_meldung == "Bot 9.9 läuft.", app.letzte_meldung)
warte(lambda: "neuesten Stand" in app.b_neu.cget("text"))
check("zeigt den neuen Stand", "Bot 9.9" in app.b_da.cget("text")
      and "Installiere" in app.b_text.get("1.0", "end"))
bild("7_update")
app.stand_laden(True)
app.update_laden()
check("Uebersicht sieht danach weiter nach", warte(
    lambda: not app.stand_laeuft and app.stand))
app.zeige("verb")
app.v_rechner.insert(0, "a b")
app.testen()
check("schlechte Adresse", "Zeichen" in app.letzte_meldung)
app.v_rechner.delete(0, "end")
app.v_rechner.insert(0, "192.0.2.5")
app.v_name.insert(0, "anna")
app.testen()
check("testen", warte(ruhe) and app.letzte_meldung.startswith(
    "Verbunden mit dragend-server") and app.seite == "stand",
    app.letzte_meldung)
check("Adresse gemerkt", N.einst_lesen(os.path.join(
    W, "einst.json"))["name"] == "anna")
app.zeige("verb")
bild("8_verb")
root.geometry("980x600")
for k in ("stand", "platte", "spieler"):
    app.zeige(k)
    for _ in range(5):
        root.update()
        time.sleep(0.02)
    bild("klein_" + k)
check("jeder Fehlergrund hat einen Text", app.fehlertext(
    N.ServerFehler("ausweis_neu")).count("ssh-keygen -R") == 1)
root.destroy()
print("%d FEHLER" % len(fehler) if fehler else "Fenster gruen")
sys.exit(1 if fehler else 0)
