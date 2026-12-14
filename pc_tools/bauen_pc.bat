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

python --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte von https://www.python.org/downloads/ installieren
    echo und dabei "Add python.exe to PATH" ankreuzen.
    pause
    exit /b 1
)

echo [1/3] Pakete holen ...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet pillow tkinterdnd2 customtkinter==5.2.2 pyinstaller
if errorlevel 1 (
    echo FEHLER beim Installieren der Pakete.
    pause
    exit /b 1
)

echo [2/3] Packen ...
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name Dragend-PC ^
    --icon dragend.ico ^
    --add-data "dragend.png;." ^
    --add-data "dragend.ico;." ^
    --collect-all tkinterdnd2 ^
    --collect-all customtkinter ^
    --hidden-import dragend_kern ^
    --hidden-import dragend_pc_netz ^
    --hidden-import dragend_pc_arbeit ^
    --hidden-import dragend_pc_cover ^
    dragend_pc.py
if errorlevel 1 (
    echo FEHLER beim Packen.
    pause
    exit /b 1
)

echo [3/3] Fertig: %~dp0dist\Dragend-PC.exe
echo.
pause
