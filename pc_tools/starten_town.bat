@echo off
REM Dragend-Town am PC direkt mit Python starten (ohne EXE).
REM Manche Installationen kennen nur "py", andere nur "python".
cd /d "%~dp0"
py --version >nul 2>&1
if not errorlevel 1 (
    start "" pyw dragend_town_pc.py
) else (
    start "" pythonw dragend_town_pc.py
)
