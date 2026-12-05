# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

project_root = Path.cwd()

datas = [
    (str(project_root / "i18n"), "i18n"),
    (str(project_root / "gui" / "qml"), "gui/qml"),
    (str(project_root / "assets"), "assets"),
]

packaged_shader = os.environ.get("AYOMONITOR_PACKAGED_SHADER")
if packaged_shader:
    datas.append((packaged_shader, "gui/qml"))

hiddenimports = [
    "PySide6.QtQuickWidgets",
    "themes.dark",
    "themes.light",
    "themes.creative",
    "themes.relax",
    "themes.arctic",
    "themes.emerald",
    "themes.system",
    "ayomonitor_api",
]

a = Analysis(
    ["AyoMonitor.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AyoMONITOR",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="AyoMONITOR",
)
