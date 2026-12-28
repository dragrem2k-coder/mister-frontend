@echo off
REM ===========================================================
REM  Dragend-Town am PC: die EXE selbst bauen
REM
REM  Doppelklick genuegt. Python von https://www.python.org/downloads/
REM ===========================================================
setlocal
cd /d "%~dp0"

REM Manche Installationen kennen nur "py", andere nur "python".
set "PY=py"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte von https://www.python.org/downloads/ installieren.
    pause
    exit /b 1
)

echo [1/3] PyInstaller holen ...
%PY% -m pip install --quiet pyinstaller
if errorlevel 1 (
    echo FEHLER beim Installieren von PyInstaller.
    pause
    exit /b 1
)

echo [2/3] Packen ...
%PY% -m PyInstaller --noconfirm --onefile --windowed ^
    --name Dragend-Town ^
    --icon dragend.ico ^
    --add-data "dragend.png;." ^
    --add-data "dragend.ico;." ^
    dragend_town_pc.py
if errorlevel 1 (
    echo FEHLER beim Packen.
    pause
    exit /b 1
)

echo [3/3] Fertig: %~dp0dist\Dragend-Town.exe
pause
