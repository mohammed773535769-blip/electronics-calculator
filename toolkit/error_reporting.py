"""File logging and user-visible startup error reporting."""

from __future__ import annotations

import ctypes
import logging
import sys
import threading
from logging.handlers import RotatingFileHandler

from toolkit.paths import APP_NAME, app_log_path, ensure_user_data_dirs


APP_LOGGER_NAME = "electronics_calculator"


def configure_logging() -> logging.Logger:
    """Create the rotating log file under LOCALAPPDATA."""
    ensure_user_data_dirs()
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    target = str(app_log_path())

    for handler in logger.handlers:
        if isinstance(handler, logging.FileHandler) and handler.baseFilename == target:
            return logger

    file_handler = RotatingFileHandler(
        target,
        maxBytes=2_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(file_handler)

    if sys.stderr is not None:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logger.addHandler(console_handler)

    logger.info("%s logging initialized at %s", APP_NAME, target)
    return logger


def show_error_dialog(title: str, message: str) -> None:
    """Show a Windows message box without depending on Tk being available."""
    text = f"{message}\n\nLog file:\n{app_log_path()}"
    try:
        if sys.platform == "win32":
            ctypes.windll.user32.MessageBoxW(None, text, title, 0x10)
        else:
            print(f"{title}: {text}", file=sys.stderr)
    except Exception:
        print(f"{title}: {text}", file=sys.stderr)


def log_exception(exc_type, exc_value, exc_traceback, context="Unexpected error") -> None:
    logging.getLogger(APP_LOGGER_NAME).critical(
        context,
        exc_info=(exc_type, exc_value, exc_traceback),
    )


def handle_uncaught_exception(exc_type, exc_value, exc_traceback) -> None:
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    log_exception(exc_type, exc_value, exc_traceback, "Uncaught application exception")
    show_error_dialog(
        f"{APP_NAME} - Unexpected Error",
        f"An unexpected error occurred:\n{exc_value}",
    )


def handle_thread_exception(args) -> None:
    log_exception(
        args.exc_type,
        args.exc_value,
        args.exc_traceback,
        f"Unhandled thread exception in {args.thread.name if args.thread else 'unknown thread'}",
    )


def install_exception_hooks() -> None:
    sys.excepthook = handle_uncaught_exception
    threading.excepthook = handle_thread_exception

