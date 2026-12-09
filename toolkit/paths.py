"""Application paths that work both from source and inside PyInstaller."""

from __future__ import annotations

import os
import sys
from pathlib import Path


APP_NAME = "Electronics Calculator"
APP_VERSION = "2.0.0"
APP_FOLDER = "ElectronicsCalculator"


def project_root() -> Path:
    """Return the folder containing the source tree or bundled resources."""
    if getattr(sys, "frozen", False):
        bundle = getattr(sys, "_MEIPASS", None)
        if bundle:
            return Path(bundle).resolve()
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def resource_path(*parts: str) -> Path:
    """Find a read-only file bundled with the application."""
    return project_root().joinpath(*parts)


def local_app_data_dir() -> Path:
    """Return the writable per-user data folder for the application."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA")
        root = Path(base) if base else Path.home() / "AppData" / "Local"
    else:
        root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / APP_FOLDER


def user_data_dir() -> Path:
    """Alias with a name that makes the storage location obvious."""
    return local_app_data_dir()


def user_database_path() -> Path:
    return user_data_dir() / "components.db"


def user_export_dir() -> Path:
    return user_data_dir() / "exports"


def log_dir() -> Path:
    return user_data_dir() / "logs"


def app_log_path() -> Path:
    return log_dir() / "app.log"


def bundled_database_path() -> Path:
    return resource_path("database", "components.db")


def app_icon_path() -> Path:
    return resource_path("assets", "electronics_calculator.ico")


def ensure_user_data_dirs() -> None:
    """Create writable folders before the application uses them."""
    for folder in (user_data_dir(), user_export_dir(), log_dir()):
        folder.mkdir(parents=True, exist_ok=True)

