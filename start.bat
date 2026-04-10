@echo off
cd /d "%~dp0"

if exist iptv_recorder.py (
    start "" pythonw iptv_recorder.py
) else (
    echo Error: iptv_recorder.py not found in this folder!
    pause
)