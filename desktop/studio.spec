# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Tanzir AI Studio.

Publisher: Tanzir Ahmed.

    python -m PyInstaller studio.spec --noconfirm

The UI folder is bundled as data, the icon and version resource are stamped
into the executable, and the console window stays hidden (the app opens its
own WebView2 window).
"""

from pathlib import Path

HERE = Path(SPECPATH)  # noqa: F821 - injected by PyInstaller

block_cipher = None

a = Analysis(  # noqa: F821
    ["app.py"],
    pathex=[str(HERE)],
    binaries=[],
    datas=[(str(HERE / "ui"), "ui")],
    hiddenimports=["webview.platforms.edgechromium"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "test", "unittest", "pydoc_data"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)  # noqa: F821

exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="Tanzir AI Studio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(HERE / "assets" / "studio.ico"),
    version=str(HERE / "version_info.txt"),
)
