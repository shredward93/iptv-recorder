@echo off
cd /d "%~dp0"

if exist main.py (
    start "" pythonw main.py
) else (
    echo Error: main.py not found in this folder!
    pause
)