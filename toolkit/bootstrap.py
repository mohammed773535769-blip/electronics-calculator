"""Shared entry point for source and PyInstaller builds."""

from __future__ import annotations

import logging
import sys

from toolkit.error_reporting import (
    configure_logging,
    install_exception_hooks,
    show_error_dialog,
)
from toolkit.paths import APP_NAME, APP_VERSION
from toolkit.runtime import configure_tcl_environment


def _make_console_encoding_safe():
    """Avoid startup errors when a Windows console uses a legacy code page."""
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(errors="backslashreplace")
            except Exception:
                pass


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    _make_console_encoding_safe()
    configure_logging()
    install_exception_hooks()
    configure_tcl_environment()

    if "--version" in args:
        print(f"{APP_NAME} {APP_VERSION}")
        return 0

    try:
        from toolkit.ui.app import run

        if "--self-test" in args:
            from toolkit.self_test import run_packaged_self_test

            return 0 if run_packaged_self_test() else 1

        run()
        return 0
    except Exception as error:
        logging.getLogger("electronics_calculator").exception("Application startup failed")
        show_error_dialog(
            f"{APP_NAME} - Startup Error",
            f"{APP_NAME} could not start.\n\n{type(error).__name__}: {error}",
        )
        return 1

