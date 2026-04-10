# -*- mode: python ; coding: utf-8 -*-
#
# PyInstaller spec for ELITE IPTV Recorder v1.0.0
#
# Build command:
#   pyinstaller iptv_recorder.spec
#
# Prerequisites:
#   pip install pyinstaller customtkinter requests
#
# Output:
#   dist\ELITE IPTV Recorder\ELITE IPTV Recorder.exe   (--onedir, faster launch)
#
# To add an app icon, drop a .ico file into this folder and set:
#   icon='your_icon.ico'
# in both the EXE and (optionally) the COLLECT blocks below.

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Bundle the customtkinter UI assets (images, themes, etc.)
ctk_datas = collect_data_files("customtkinter")

a = Analysis(
    ["iptv_recorder.py"],
    pathex=[],
    binaries=[],
    datas=[
        # ember.json theme — ends up at _MEIPASS root (matches _BUNDLE_DIR logic)
        ("ember.json", "."),
        # customtkinter bundled assets
        *ctk_datas,
    ],
    hiddenimports=[
        "customtkinter",
        "darkdetect",
        "tkinter",
        "tkinter.filedialog",
        "tkinter.messagebox",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # --onedir: binaries live in the COLLECT folder
    name="ELITE IPTV Recorder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,           # no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="app.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ELITE IPTV Recorder",
)
