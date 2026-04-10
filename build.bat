@echo off
:: ============================================================
:: Build ELITE IPTV Recorder for Windows
:: ============================================================
:: Prerequisites (run once):
::   pip install pyinstaller customtkinter requests
:: ============================================================

echo.
echo  Building ELITE IPTV Recorder v1.0.0...
echo  ========================================

set OUT=C:\Users\eddyd\Documents\VS Code\iptv-recorder\Packaged Builds

:: Clean previous build artifacts
if exist build  rmdir /s /q build
if exist "%OUT%\ELITE IPTV Recorder"  rmdir /s /q "%OUT%\ELITE IPTV Recorder"

:: Ensure output folder exists
if not exist "%OUT%"  mkdir "%OUT%"

:: Run PyInstaller with the spec file
pyinstaller iptv_recorder.spec --distpath "%OUT%"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [ERROR] Build failed. Check output above.
    pause
    exit /b 1
)

echo.
echo  Build complete!
echo  Output: %OUT%\ELITE IPTV Recorder\ELITE IPTV Recorder.exe
echo.
pause
