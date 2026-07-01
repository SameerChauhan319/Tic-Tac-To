# -*- mode: python ; coding: utf-8 -*-
"""
tic_tac_toe.spec - PyInstaller build specification file.
Bundles the Tic-Tac-Toe game into a single standalone executable.
To build:
    pip install pyinstaller
    pyinstaller tic_tac_toe.spec
"""

block_cipher = None

a = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=[],  # Sound assets are programmatically generated on start, so no data bundling is needed!
    hiddenimports=[
        'tic_tac_toe',
        'tic_tac_toe.constants',
        'tic_tac_toe.game',
        'tic_tac_toe.storage',
        'tic_tac_toe.ui',
        'tic_tac_toe.utils',
        'tic_tac_toe.main'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ClassicTicTacToe',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to False to hide the terminal window in production
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
