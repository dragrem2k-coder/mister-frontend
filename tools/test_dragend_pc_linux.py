#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.9: was unter Linux anders ist (dragend_pc_linux.py).

Laeuft auch unter Windows, dort wird Linux nur gespielt. Auf GitHub laeuft
der Test im Linux-Auftrag mit dem echten X11 (Xvfb)."""
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PC = os.path.join(REPO, "pc_tools")
sys.path.insert(0, PC)
import dragend_pc_linux as L                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  " + str(extra)[:300]))
    if not cond:
        fails.append(label)


def lies(*weg):
    with open(os.path.join(REPO, *weg), encoding="utf-8") as f:
        return f.read()


print("Test 1: Umgebung fuer fremde Programme")
e = {"LD_LIBRARY_PATH": "/tmp/_MEI1", "LD_LIBRARY_PATH_ORIG": "/opt/x"}
neu = L.umgebung(e, True)
check("der alte Wert ist zurueck", neu == {"LD_LIBRARY_PATH": "/opt/x"}, neu)
check("die eigene Umgebung bleibt", len(e) == 2, e)
neu = L.umgebung({"LD_LIBRARY_PATH": "/tmp/_MEI1", "A": "1"}, True)
check("gab es keinen, ist er weg", neu == {"A": "1"}, neu)
e = {"LD_LIBRARY_PATH": "/meins"}
check("ohne Paket bleibt alles", L.umgebung(e) == e)


class Browser(object):
    gesehen = []

    def open(self, url):
        self.gesehen.append((url, os.environ.get("LD_LIBRARY_PATH")))
        if url == "kaputt":
            raise OSError("weg")
        return True


os.environ.pop("LD_LIBRARY_PATH_ORIG", None)
os.environ["LD_LIBRARY_PATH"] = "/tmp/_MEI1"
b = Browser()
L.browser(b, False)
b.open("a")
L.browser(b, True)
ok = b.open("b")
try:
    b.open("kaputt")
except OSError:
    pass
check("der Browser bekommt die fremde Umgebung", ok and Browser.gesehen == [
    ("a", "/tmp/_MEI1"), ("b", None), ("kaputt", None)], Browser.gesehen)
check("danach steht die eigene wieder da, auch nach einem Fehler",
      os.environ.pop("LD_LIBRARY_PATH", None) == "/tmp/_MEI1")

print("Test 2: das Mausrad")
try:
    import tkinter as tk
    root = tk.Tk()
except Exception as x:                                   # noqa: BLE001
    print("  (keine Oberflaeche: %s)" % x)
    check("unter Linux muss sie da sein", not L.AN, x)
else:
    root.geometry("300x300+50+50")
    c = tk.Canvas(root, width=90, height=60)
    c.pack()
    eigen = tk.Frame(root, width=40, height=20)
    eigen.pack()
    feld = tk.Entry(root)
    feld.pack()
    liste = tk.Listbox(root, height=3)
    liste.pack()
    halt = tk.Frame(root, width=40, height=20)
    halt.pack()
    da = []
    root.bind_all("<MouseWheel>", lambda e: da.append(
        ("alle", e.widget, e.delta, e.x, e.y)))
    c.bind("<MouseWheel>", lambda e: da.append(("c1", e.widget, e.delta)))
    c.bind("<MouseWheel>", lambda e: da.append(("c2", e.widget, e.delta)),
           "+")
    halt.bind("<MouseWheel>", lambda e: da.append(
        ("halt", e.widget, e.delta)) or "break")
    selbst = []
    eigen.bind("<Button-4>", lambda _e: selbst.append(1))
    check("unter Windows aus", L.AN or L.mausrad(root) is False)
    check("unter Linux an", L.mausrad(root, True) is True)
    root.update()
    feld.focus_force()
    root.update()

    def dreh(w, taste):
        del da[:]
        w.event_generate("<Button-%d>" % taste, x=5, y=7)
        root.update()
        return list(da)

    check("hoch: alle Empfaenger unter der Maus, in Reihenfolge",
          dreh(c, 4) == [("c1", c, 1), ("c2", c, 1), ("alle", c, 1, 5, 7)],
          da)
    check("runter", dreh(c, 5) == [
        ("c1", c, -1), ("c2", c, -1), ("alle", c, -1, 5, 7)], da)
    check("der Cursor steht woanders, das stoert nicht",
          root.focus_get() in (feld, None))
    check("'break' haelt an", dreh(halt, 4) == [("halt", halt, 1)], da)
    check("was selbst rollt, rollt nicht doppelt", dreh(liste, 4) == []
          and dreh(eigen, 4) == [] and selbst == [1], (da, selbst))
    try:
        import customtkinter as ctk
    except ImportError:
        print("  (customtkinter fehlt)")
    else:
        # wie unter Linux: eine Zeile je Schritt
        from customtkinter.windows.widgets import ctk_scrollable_frame as SF
        alt, SF.sys = SF.sys, type("sys", (), {"platform": "linux"})
        rolle = ctk.CTkScrollableFrame(root, height=60)
        for i in range(30):
            tk.Label(rolle, text=str(i)).pack()
        rolle.pack()
        root.geometry("300x500")
        root.update()
        vorher = rolle._parent_canvas.yview()[0]
        for _ in range(3):
            dreh(rolle.winfo_children()[2], 5)
        runter = rolle._parent_canvas.yview()[0]
        for _ in range(3):
            dreh(rolle.winfo_children()[2], 4)
        check("die Seiten von CustomTkinter rollen mit", vorher == 0
              and runter > 0 and rolle._parent_canvas.yview()[0] == 0,
              (vorher, runter))
        SF.sys = alt
    root.destroy()

print("Test 3: Bau")
sh, bat = lies("pc_tools", "bauen_linux.sh"), lies("pc_tools", "bauen_pc.bat")
wf = lies(".github", "workflows", "dragend_pc.yml")
win = re.findall(r"--hidden-import (\w+)", bat)
lin = re.search(r"for m in (.*?); do", sh, re.S).group(1).replace(
    "\\", " ").split()
check("dieselben Module wie unter Windows", sorted(win) == sorted(lin),
      set(win) ^ set(lin))
check("und auf GitHub", sorted(win) == sorted(
    re.findall(r"--hidden-import (\w+)", wf)))
da = {n[:-3] for n in os.listdir(PC) if re.match(
    r"dragend_(pc_|kern|town_pc).*\.py$", n)}
check("kein Modul vergessen", da == set(win), da ^ set(win))


def daten(text, trenner):
    return sorted(z.replace("\\", "/").replace(trenner, "|") for z in
                  re.findall(r'--add-data "([^"]+)"', text))


check("dieselben Beilagen, nur das Symbol fuer Windows fehlt",
      [x for x in daten(bat, ";") if ".ico" not in x] == daten(sh, ":"),
      (daten(bat, ";"), daten(sh, ":")))
check("Unix-Zeilenenden", b"\r" not in open(
    os.path.join(PC, "bauen_linux.sh"), "rb").read())
check("der Windows-Bau wartet nicht auf Linux",
      "needs: windows" in wf and wf.index("  windows:") < wf.index("  linux:")
      and "needs: linux" not in wf)
name = "Dragend-PC-Linux.tar.gz"
quelle = lies("pc_tools", "dragend_pc_update.py")
check("ein Name fuer das Paket", name in sh and name in wf and name in quelle)
aus = subprocess.run([sys.executable, "-c", (
    "import sys; sys.path.insert(0, %r); sys.platform = 'linux'\n"
    "import dragend_pc_update as U\n"
    "r = [{'tag_name': 'pc-v3.0', 'assets': [{'name': 'Dragend-PC.exe'}]},"
    "{'tag_name': 'pc-v2.9', 'assets': [{'name': '%s'}]}]\n"
    "print(U.neueste_pc(r))") % (PC, name)], capture_output=True, text=True)
check("unter Linux zaehlt nur ein Release mit Linux-Paket",
      aus.stdout.strip() == "2.9", aus.stdout + aus.stderr)
check("keine feste Windows-Schrift mehr im Town-Fenster",
      lies("pc_tools", "dragend_town_pc.py").count('"Segoe UI') == 3)
print("FEHLER: %s" % fails if fails else "Alles in Ordnung.")
sys.exit(1 if fails else 0)
