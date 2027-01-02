@echo off
REM ===========================================================
REM  Dragend PC: die EXE selbst bauen
REM
REM  Normalerweise nicht noetig: die fertige Dragend-PC.exe gibt
REM  es auf GitHub unter "Releases". Wer selbst bauen will:
REM  Doppelklick genuegt. Python von https://www.python.org/downloads/
REM  (beim Installieren "Add python.exe to PATH" ankreuzen).
REM ===========================================================
setlocal
cd /d "%~dp0"

echo.
echo === Dragend PC: EXE bauen ===
echo.

REM Manche Installationen kennen nur "py", andere nur "python".
set "PY=py"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte von https://www.python.org/downloads/ installieren
    echo und dabei "Add python.exe to PATH" ankreuzen.
    pause
    exit /b 1
)

echo [1/3] Pakete holen ...
%PY% -m pip install --quiet --upgrade pip
%PY% -m pip install --quiet pillow tkinterdnd2 customtkinter==5.2.2 pyinstaller
if errorlevel 1 (
    echo FEHLER beim Installieren der Pakete.
    pause
    exit /b 1
)

echo [2/3] Packen ...
%PY% -m PyInstaller --noconfirm --onefile --windowed ^
    --name Dragend-PC ^
    --icon dragend.ico ^
    --add-data "dragend.png;." ^
    --add-data "dragend.ico;." ^
    --add-data "..\frontend\fe\sicherung.py;." ^
    --add-data "..\frontend\fe\faul.py;fe_town" ^
    --add-data "..\frontend\fe\town_wertung.py;fe_town" ^
    --add-data "..\frontend\fe\town.py;fe_town" ^
    --add-data "..\frontend\fe\town_anmelden.py;fe_town" ^
    --collect-all tkinterdnd2 ^
    --collect-all customtkinter ^
    --hidden-import dragend_kern ^
    --hidden-import dragend_pc_netz ^
    --hidden-import dragend_pc_arbeit ^
    --hidden-import dragend_pc_cover ^
    --hidden-import dragend_pc_karte ^
    --hidden-import dragend_pc_update ^
    --hidden-import dragend_pc_kartenmini ^
    --hidden-import dragend_pc_mister ^
    --hidden-import dragend_pc_sicherung ^
    --hidden-import dragend_pc_town ^
    --hidden-import dragend_pc_pruefen ^
    --hidden-import dragend_pc_seiten ^
    --hidden-import dragend_pc_fenster ^
    --hidden-import dragend_pc_fusion ^
    --hidden-import dragend_pc_patch ^
    --hidden-import dragend_pc_dateien ^
    --hidden-import dragend_pc_stream ^
    --hidden-import dragend_pc_erfolge ^
    --hidden-import dragend_pc_lesen ^
    --hidden-import dragend_pc_merken ^
    --hidden-import dragend_pc_laden ^
    --hidden-import dragend_pc_auswahl ^
    --hidden-import dragend_pc_uebersicht ^
    --hidden-import dragend_pc_linux ^
    --hidden-import dragend_town_pc ^
    dragend_pc.py
if errorlevel 1 (
    echo FEHLER beim Packen.
    pause
    exit /b 1
)

echo [3/3] Fertig: %~dp0dist\Dragend-PC.exe
echo.
pause
