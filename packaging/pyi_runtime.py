"""Runtime paths configured before the packaged application starts."""

import os
import sys
from pathlib import Path


if getattr(sys, "frozen", False):
    bundle = Path(sys._MEIPASS)
    for environment_name, folder_name in (
        ("TCL_LIBRARY", "_tcl_data"),
        ("TK_LIBRARY", "_tk_data"),
    ):
        folder = bundle / folder_name
        if folder.is_dir():
            os.environ[environment_name] = str(folder)

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        matplotlib_cache = Path(local_app_data) / "ElectronicsCalculator" / "matplotlib"
        matplotlib_cache.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_cache))

