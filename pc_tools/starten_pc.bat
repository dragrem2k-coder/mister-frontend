@echo off
REM Dragend PC direkt mit Python starten (ohne EXE).
cd /d "%~dp0"
python -m pip install --quiet pillow tkinterdnd2 customtkinter==5.2.2
python dragend_pc.py
