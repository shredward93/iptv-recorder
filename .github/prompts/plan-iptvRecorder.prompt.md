## Plan: Package IPTV Recorder for Windows Distribution

Create a Windows installer for the Python IPTV Recorder app that bundles the app as a standalone executable and automatically installs FFmpeg if not present on the system.

**Steps**
1. Create requirements.txt with pinned versions of customtkinter and requests
2. Create PyInstaller .spec file to build standalone exe, fixing the ember.json theme path for frozen binaries
3. Create Inno Setup script (.iss) that installs the exe and checks/installs FFmpeg via winget if missing
4. Create build script (build.bat) to automate PyInstaller build and Inno Setup compilation
5. Update ROADMAP.md to note packaging completion

**Relevant files**
- `requirements.txt` — New file for Python dependencies
- `iptv_recorder.spec` — New PyInstaller spec file
- `installer.iss` — New Inno Setup script
- `build.bat` — New build automation script
- `iptv_recorder.py` — Modify _check_ffmpeg to handle frozen exe paths

**Verification**
1. Run build.bat to generate installer exe
2. Test installer. verify app runs, FFmpeg auto-installs if absent
3. Test app functionality: record a short IPTV stream to ensure FFmpeg integration works
4. Check installer uninstalls cleanly and removes FFmpeg if it installed it (optional)

**Decisions**
- Use PyInstaller for standalone exe to avoid requiring Python on target systems
- Use Inno Setup for installer as it's free, scriptable, and can run winget commands
- Auto-install FFmpeg via winget (same as current code) to keep bundle size small
- Assume user consent for FFmpeg install during setup (no prompt, as it's part of installer)
- Exclude hardcoded credentials from build (ensure credentials.json override works)

**Further Considerations**
1. FFmpeg licensing: Confirm Gyan.FFmpeg license allows redistribution via installer