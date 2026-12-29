@echo off
REM ===========================================================
REM  Dragend-Server: die EXE selbst bauen
REM  (nur fuer den, der einen Town-Server betreibt)
REM
REM  Doppelklick genuegt. Python von https://www.python.org/downloads/
REM ===========================================================
setlocal
cd /d "%~dp0"

set "PY=py"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte von https://www.python.org/downloads/ installieren.
    pause
    exit /b 1
)

echo [1/3] Pakete holen ...
%PY% -m pip install --quiet pyinstaller pillow customtkinter tkinterdnd2
if errorlevel 1 (
    echo FEHLER beim Installieren der Pakete.
    pause
    exit /b 1
)

echo [2/3] Packen ...
%PY% -m PyInstaller --noconfirm --onefile --windowed ^
    --name Dragend-Server ^
    --icon dragend.ico ^
    --add-data "dragend.png;." ^
    --add-data "dragend.ico;." ^
    --add-data "dragend_server_fern.py;." ^
    --collect-data customtkinter ^
    --collect-all tkinterdnd2 ^
    dragend_server_pc.py
if errorlevel 1 (
    echo FEHLER beim Packen.
    pause
    exit /b 1
)

echo [3/3] Fertig: dist\Dragend-Server.exe
pause
