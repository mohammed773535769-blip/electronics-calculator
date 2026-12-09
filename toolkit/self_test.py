"""Diagnostics that can run inside a frozen executable with --self-test."""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path

from PIL import Image

from database.db_manager import DatabaseManager
from toolkit.catalog import ALL_TOOLS, TOOL_BY_KEY
from toolkit.exports import export_result_pdf
from toolkit.paths import (
    app_icon_path,
    bundled_database_path,
    ensure_user_data_dirs,
    resource_path,
    user_data_dir,
)
from toolkit.ui.tool_inputs import collect_tool_inputs


LOGGER = logging.getLogger(__name__)


SAMPLE_INPUTS = {
    "ohms_law": ({"voltage": "12", "current": "2"}, {"voltage": "V", "current": "A"}, {}),
    "rc_time": ({"r": "1", "c": "1"}, {"r": "kΩ", "c": "µF"}, {}),
    "zener": (
        {"vin": "12", "vz": "5.1", "load_current": "10", "zener_min_current": "5"},
        {"vin": "V", "vz": "V", "load_current": "mA", "zener_min_current": "mA"},
        {},
    ),
    "opamp_inverting": (
        {"vin": "1", "rin": "1", "rf": "10"},
        {"vin": "V", "rin": "kΩ", "rf": "kΩ"},
        {},
    ),
    "thevenin": ({"voc": "12", "isc": "0.5"}, {"voc": "V", "isc": "A"}, {}),
    "adc": (
        {"bits": "10", "vref": "5", "input_voltage": "2.5"},
        {"vref": "V", "input_voltage": "V"},
        {},
    ),
}


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


def run_packaged_self_test() -> bool:
    """Exercise packaged resources, storage, exports, and every UI page."""
    ensure_user_data_dirs()
    LOGGER.info("Starting packaged self-test")
    print("Electronics Calculator packaged self-test")

    default_db = DatabaseManager()
    _check(default_db.component_count() == 51, "Default database does not contain 51 components")
    _check(
        default_db.path.resolve().is_relative_to(user_data_dir().resolve()),
        f"Default database is not under LOCALAPPDATA: {default_db.path}",
    )
    print(f"Database: {default_db.path} ({default_db.component_count()} components)")

    with tempfile.TemporaryDirectory() as temp:
        temp_root = Path(temp)
        unicode_folder = temp_root / "اختبار مسار"
        unicode_folder.mkdir()
        test_db = DatabaseManager(unicode_folder / "components.db")
        _check(test_db.component_count() == 51, "Unicode-path database initialization failed")
        test_db.set_preference("self_test", "persisted")
        reopened_db = DatabaseManager(unicode_folder / "components.db")
        _check(reopened_db.get_preference("self_test") == "persisted", "SQLite persistence failed")

        for tool_key, (raw, units, choices) in SAMPLE_INPUTS.items():
            tool = TOOL_BY_KEY[tool_key]
            inputs, display_inputs = collect_tool_inputs(tool, raw, units, choices)
            result = tool.calculate(inputs, {})
            _check(result.summary and result.rows and result.steps, f"Calculation failed: {tool_key}")
            print(f"Calculation OK: {tool.title} - {result.summary}")

        pdf_path = temp_root / "self-test.pdf"
        tool = TOOL_BY_KEY["ohms_law"]
        inputs, display_inputs = collect_tool_inputs(tool, *SAMPLE_INPUTS["ohms_law"])
        result = tool.calculate(inputs, {})
        export_result_pdf(pdf_path, tool, display_inputs, result)
        _check(pdf_path.read_bytes().startswith(b"%PDF"), "PDF export failed")
        print("PDF export: OK")

    icon = app_icon_path()
    _check(icon.is_file(), f"Application icon is missing: {icon}")
    with Image.open(icon) as image:
        _check(image.width > 0 and image.height > 0, "Application icon is unreadable")
    _check(bundled_database_path().is_file(), "Bundled seed database is missing")
    _check(resource_path("_tcl_data").is_dir(), "Bundled Tcl data is missing")
    _check(resource_path("_tk_data").is_dir(), "Bundled Tk data is missing")
    print("Bundled icon, database, and Tcl/Tk assets: OK")

    from toolkit.ui.app import EngineeringToolkit

    app = EngineeringToolkit(db_path=default_db.path.with_name("diagnostic_ui.db"))
    try:
        app.withdraw()
        for tool in ALL_TOOLS:
            app.show_tool(tool.key)
            app.update_idletasks()
            _check(app._current_page is not None, f"Page did not open: {tool.key}")
        print(f"UI navigation: {len(ALL_TOOLS)} catalog pages opened")
    finally:
        app.destroy()

    LOGGER.info("Packaged self-test passed")
    print("PACKAGED SELF-TEST PASSED")
    return True

