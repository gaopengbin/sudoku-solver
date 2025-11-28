# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main_modern.py'],
    pathex=[],
    binaries=[],
    datas=[('favicon-32x32.png', '.'), ('icon.ico', '.')],
    hiddenimports=['PIL', 'PIL._tkinter_finder', 'cv2', 'numpy'],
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
    a.binaries,
    a.datas,
    [],
    name='SudokuSolver_Modern',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)
