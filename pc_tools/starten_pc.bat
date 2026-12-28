@echo off
REM Dragend PC direkt mit Python starten (ohne EXE).
cd /d "%~dp0"
REM Manche Installationen kennen nur "py", andere nur "python".
set "PY=py"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% -m pip install --quiet pillow tkinterdnd2 customtkinter==5.2.2
%PY% dragend_pc.py
