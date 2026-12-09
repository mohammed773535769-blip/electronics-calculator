import os
import tempfile
import unittest
from pathlib import Path
from toolkit.runtime import configure_tcl_environment

configure_tcl_environment()

import tkinter as tk

from toolkit.catalog import ALL_TOOLS, CATEGORY_ORDER
from toolkit.ui.pages import (
    CategoryPage,
    ComponentsPage,
    DashboardPage,
    FavoritesPage,
    HistoryPage,
    ReferencePage,
    ToolPage,
)


class UiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from toolkit.ui.app import EngineeringToolkit
        except tk.TclError as error:
            raise unittest.SkipTest(f"Tk is not available: {error}")

        cls.EngineeringToolkit = EngineeringToolkit
        cls.temp = tempfile.TemporaryDirectory()
        try:
            cls.app = EngineeringToolkit(db_path=Path(cls.temp.name) / "ui_test.db")
        except tk.TclError as error:
            cls.temp.cleanup()
            raise unittest.SkipTest(f"Tk is not available: {error}")
        cls.app.withdraw()
        cls.app.update_idletasks()
        cls.app.update()

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()
        cls.temp.cleanup()

    def test_dashboard_search_and_categories(self):
        app = self.app
        app.show_dashboard()
        app.update()
        self.assertIsInstance(app._current_page, DashboardPage)

        app._set_search_text("timer")
        if app._search_job is not None:
            app.after_cancel(app._search_job)
            app._search_job = None
        app._apply_search()
        app.update()
        self.assertEqual(app._current_page.query, "timer")
        self.assertEqual(app.search_var.get(), "timer")

        app.show_category("embedded")
        app.update()
        self.assertIsInstance(app._current_page, CategoryPage)

        for category in CATEGORY_ORDER:
            app.show_category(category)
            app.update()
            self.assertIsInstance(app._current_page, CategoryPage)
            self.assertEqual(app._current_page.category, category)

    def test_every_catalog_page_opens(self):
        app = self.app
        for tool in ALL_TOOLS:
            app.show_tool(tool.key)
            app.update()
            if tool.kind == "reference":
                self.assertIsInstance(app._current_page, ReferencePage, tool.key)
                self.assertEqual(app._current_page.selected, tool.reference_key)
            else:
                self.assertIsInstance(app._current_page, ToolPage, tool.key)
                self.assertEqual(app._current_page.tool.key, tool.key)

    def test_representative_tool_pages_and_calculations(self):
        app = self.app
        for key in ("ohms_law", "network", "color_code", "timer", "impedance", "adc", "base_converter"):
            app.show_tool(key)
            app.update()
            self.assertIsInstance(app._current_page, ToolPage)

        app.show_tool("ohms_law")
        page = app._current_page
        self._set(page, "voltage", "12")
        self._set(page, "current", "2")
        page.calculate()
        self.assertAlmostEqual(page.last_result.values["resistance"], 6)
        self.assertAlmostEqual(page.last_result.values["power"], 24)
        self.assertGreaterEqual(app.db.history_count(), 1)

        app.show_tool("voltage_divider")
        page = app._current_page
        self._set(page, "vin", "12")
        self._set(page, "r1", "10")
        page.widgets["mode"]["option"].set("Find R2")
        page._on_choice_change("mode", "Find R2")
        self._set(page, "vout_target", "5")
        page.calculate()
        self.assertAlmostEqual(page.last_result.values["vout"], 5)
        self.assertAlmostEqual(page.last_result.values["r2"], 10000 * 5 / 7)

    def test_color_code_and_unit_converter_widgets(self):
        app = self.app
        app.show_tool("color_code")
        page = app._current_page
        page.widgets["band_count"]["option"].set("4 bands")
        page.widgets["b1"]["option"].set("Brown")
        page.widgets["b2"]["option"].set("Black")
        page.widgets["multiplier"]["option"].set("Red")
        page.widgets["tolerance"]["option"].set("Gold")
        page.calculate()
        self.assertIn("1 kΩ", page.last_result.values["value_text"])

        app.show_tool("unit_converter")
        page = app._current_page
        page.widgets["quantity"]["option"].set("Current")
        page._on_choice_change("quantity", "Current")
        values = page.widgets["from_unit"]["option"].cget("values")
        self.assertIn("A", values)
        self._set(page, "value", "1000")
        page.widgets["from_unit"]["option"].set("mA")
        page.widgets["to_unit"]["option"].set("A")
        page.calculate()
        self.assertAlmostEqual(page.last_result.values["result"], 1.0)

    def test_favorites_history_components_reference_and_theme(self):
        app = self.app
        app.show_tool("led")
        app._current_page._toggle_favorite()
        self.assertTrue(app.db.is_favorite("led"))

        app.show_favorites()
        app.update()
        self.assertIsInstance(app._current_page, FavoritesPage)

        app.show_history()
        app.update()
        self.assertIsInstance(app._current_page, HistoryPage)

        app.show_components()
        app.update()
        self.assertIsInstance(app._current_page, ComponentsPage)
        self.assertGreater(app._current_page.count_label.cget("text"), "0")

        app.show_reference("uart")
        app.update()
        self.assertIsInstance(app._current_page, ReferencePage)
        self.assertEqual(app._current_page.selected, "uart")

        old_theme = app.colors["name"]
        app.show_dashboard()
        app.update()
        app.toggle_theme()
        app.update()
        self.assertNotEqual(app.colors["name"], old_theme)
        self.assertIsInstance(app._current_page, DashboardPage)

    def _set(self, page, key, value):
        record = page.widgets[key]
        if "entry" in record:
            entry = record["entry"]
            entry.delete(0, "end")
            entry.insert(0, value)
        elif "option" in record:
            record["option"].set(value)


if __name__ == "__main__":
    unittest.main()
