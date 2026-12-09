# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules
from PyInstaller.utils.hooks.tcl_tk import tcltk_info


PROJECT_ROOT = Path(SPECPATH).parent
DEBUG_BUILD = os.environ.get("ELECTRONICS_CALC_DEBUG", "0") == "1"
EXE_NAME = "Electronics Calculator Debug" if DEBUG_BUILD else "Electronics Calculator"

if not tcltk_info.available:
    raise SystemExit(
        "ERROR: This Python cannot load Tcl/Tk. Install a Python build with "
        "Tk support before creating Electronics Calculator."
    )

datas = [
    (str(PROJECT_ROOT / "database" / "components.db"), "database"),
    (str(PROJECT_ROOT / "assets" / "electronics_calculator.ico"), "assets"),
    (str(PROJECT_ROOT / "assets" / "electronics_calculator_512.png"), "assets"),
]
datas += collect_data_files("customtkinter")

hiddenimports = [
    "PIL._tkinter_finder",
    "matplotlib.backends._backend_tk",
    "matplotlib.backends.backend_tkagg",
    "tkinter.filedialog",
    "tkinter.messagebox",
]
hiddenimports += collect_submodules("customtkinter")

a = Analysis(
    [str(PROJECT_ROOT / "main.py")],
    pathex=[str(PROJECT_ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[str(PROJECT_ROOT / "packaging" / "pyi_runtime.py")],
    excludes=["tests", "matplotlib.tests", "numpy.tests", "reportlab.test"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=EXE_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=DEBUG_BUILD,
    disable_windowed_traceback=False,
    icon=str(PROJECT_ROOT / "assets" / "electronics_calculator.ico"),
    version=str(PROJECT_ROOT / "packaging" / "version_info.txt"),
)

