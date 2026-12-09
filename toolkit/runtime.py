"""Runtime helpers shared by the source and packaged application."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from toolkit.paths import resource_path


def configure_tcl_environment() -> bool:
    """Point Tcl/Tk at the data bundled with the EXE, or the Python install."""
    if getattr(sys, "frozen", False):
        tcl_candidates = [resource_path("_tcl_data")]
        tk_candidates = [resource_path("_tk_data")]
    else:
        python_root = Path(sys.base_prefix)
        tcl_candidates = [python_root / "tcl" / "tcl8.6"]
        tk_candidates = [python_root / "tcl" / "tk8.6"]

    configured = False
    if not os.environ.get("TCL_LIBRARY"):
        for candidate in tcl_candidates:
            if candidate.is_dir():
                os.environ["TCL_LIBRARY"] = str(candidate)
                configured = True
                break
    if not os.environ.get("TK_LIBRARY"):
        for candidate in tk_candidates:
            if candidate.is_dir():
                os.environ["TK_LIBRARY"] = str(candidate)
                configured = True
                break
    return configured

