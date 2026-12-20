@echo off
cd /d "%~dp0"
python -B web_start.py
if errorlevel 1 pause
