#!/bin/bash
# ===========================================================
#  Dragend PC: das Programm fuer Linux selbst bauen (Beta, seit 2.9)
#
#  Normalerweise nicht noetig: Das fertige Paket
#  Dragend-PC-Linux.tar.gz gibt es auf GitHub unter "Releases".
#
#  Gebraucht werden Python 3 mit tkinter und pip, zum Beispiel:
#    sudo apt install python3 python3-venv python3-tk
#  Dann:  bash bauen_linux.sh
# ===========================================================
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null || PY=python

if ! "$PY" -c "import tkinter" 2>/dev/null; then
    echo "FEHLER: Python fehlt tkinter (Paket python3-tk)."
    exit 1
fi
if ! "$PY" -c "import PIL, tkinterdnd2, customtkinter, PyInstaller" 2>/dev/null
then
    echo "[1/3] Pakete holen (in den Ordner build/linux) ..."
    "$PY" -m venv build/linux
    PY="$PWD/build/linux/bin/python"
    "$PY" -m pip install --quiet --upgrade pip
    "$PY" -m pip install --quiet pillow tkinterdnd2 customtkinter==5.2.2 \
        pyinstaller
fi

# dieselben Module wie in bauen_pc.bat
MODULE=()
for m in dragend_kern dragend_pc_netz dragend_pc_arbeit dragend_pc_cover \
    dragend_pc_karte dragend_pc_update dragend_pc_kartenmini \
    dragend_pc_mister dragend_pc_sicherung dragend_pc_town \
    dragend_pc_pruefen dragend_pc_seiten dragend_pc_fenster \
    dragend_pc_fusion dragend_pc_patch dragend_pc_dateien \
    dragend_pc_stream dragend_pc_erfolge dragend_pc_lesen \
    dragend_pc_merken dragend_pc_laden dragend_pc_auswahl \
    dragend_pc_uebersicht dragend_pc_linux dragend_town_pc; do
    MODULE+=(--hidden-import "$m")
done

echo "[2/3] Packen ..."
"$PY" -m PyInstaller --noconfirm --onefile --windowed \
    --name Dragend-PC \
    --add-data "dragend.png:." \
    --add-data "../frontend/fe/sicherung.py:." \
    --add-data "../frontend/fe/faul.py:fe_town" \
    --add-data "../frontend/fe/town_wertung.py:fe_town" \
    --add-data "../frontend/fe/town.py:fe_town" \
    --add-data "../frontend/fe/town_anmelden.py:fe_town" \
    --collect-all tkinterdnd2 \
    --collect-all customtkinter \
    --hidden-import PIL._tkinter_finder \
    "${MODULE[@]}" \
    dragend_pc.py

# als Paket: So bleibt die Datei ausfuehrbar
cp dragend.png LINUX.txt dist/
tar -C dist -czf dist/Dragend-PC-Linux.tar.gz Dragend-PC dragend.png LINUX.txt
echo "[3/3] Fertig: $PWD/dist/Dragend-PC-Linux.tar.gz"
