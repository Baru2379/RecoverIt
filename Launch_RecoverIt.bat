@echo off
cd /d "%~dp0"
python recoverit_gui.py
if errorlevel 1 pause
