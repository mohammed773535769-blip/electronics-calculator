import csv
import tempfile
import unittest
from pathlib import Path

from database.db_manager import DatabaseManager
from toolkit.exports import export_history_csv, export_result_pdf, result_to_text
from toolkit.models import CalcResult, ToolSpec


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(Path(self.temp.name) / "test.db")

    def tearDown(self):
        self.temp.cleanup()

    def test_component_seed_and_categories(self):
        self.assertEqual(self.db.component_count(), 51)
        self.assertIn("Resistors", self.db.component_categories())
        self.assertIn("Logic ICs", self.db.component_categories())
        for component in self.db.get_components():
            self.assertFalse(bool(component["verified"]))

    def test_component_search_filter_and_detail(self):
        results = self.db.get_components(search="1N4148")
        self.assertTrue(results)
        self.assertEqual(results[0]["part_number"], "1N4148")
        result = self.db.get_component(results[0]["id"])
        self.assertEqual(result["name"], "1N4148")
        self.assertIn("Unverified", result["notes"])
        self.assertIsNone(result["max_voltage"])

        diodes = self.db.get_components(category="Diodes")
        self.assertTrue(diodes)
        self.assertTrue(all(item["category"] == "Diodes" for item in diodes))

    def test_history_and_clear(self):
        result = CalcResult(
            summary="Vout = 5 V",
            values={"vout": 5.0},
            rows=[("Output voltage", "5 V")],
            steps=["Use the divider equation."],
            assumptions="Ideal components.",
        )
        self.db.add_history("voltage_divider", "Voltage Divider", result.summary, {"Vin": "10 V"}, result)
        rows = self.db.get_history()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["tool_key"], "voltage_divider")
        self.assertEqual(self.db.history_count(), 1)
        self.db.clear_history()
        self.assertEqual(self.db.history_count(), 0)

    def test_favorites_and_preferences(self):
        self.assertFalse(self.db.is_favorite("ohms_law"))
        self.assertTrue(self.db.toggle_favorite("ohms_law"))
        self.assertTrue(self.db.is_favorite("ohms_law"))
        self.assertIn("ohms_law", self.db.favorite_keys())
        self.assertFalse(self.db.toggle_favorite("ohms_law"))
        self.assertNotIn("ohms_law", self.db.favorite_keys())

        self.assertIsNone(self.db.get_preference("theme"))
        self.db.set_preference("theme", "light")
        self.assertEqual(self.db.get_preference("theme"), "light")
        self.db.set_preference("theme", "dark")
        self.assertEqual(self.db.get_preference("theme"), "dark")


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tool = ToolSpec(
            key="test",
            title="Test Calculator",
            category="basics",
            description="Test result export.",
            formula="Y = X",
            icon="T",
        )
        self.result = CalcResult(
            summary="Y = 10 V",
            values={"y": 10.0},
            rows=[("Output", "10 V"), ("Input", "5 V")],
            steps=["Multiply by two.", "Verify the unit."],
            assumptions="Ideal test model.",
        )

    def test_result_text(self):
        text = result_to_text(self.tool, {"Input": "5 V"}, self.result)
        self.assertIn("Test Calculator", text)
        self.assertIn("Y = 10 V", text)
        self.assertIn("Multiply by two.", text)
        self.assertIn("Ideal test model.", text)

    def test_pdf_export(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "result.pdf"
            export_result_pdf(path, self.tool, {"Input": "5 V"}, self.result)
            data = path.read_bytes()
            self.assertTrue(data.startswith(b"%PDF"))
            self.assertGreater(len(data), 1000)

    def test_history_csv_export(self):
        history = [
            {
                "created_at": "2026-01-01 10:00:00",
                "title": "Test Calculator",
                "summary": "Y = 10 V",
                "inputs_json": '{"Input": "5 V"}',
            }
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.csv"
            export_history_csv(path, history)
            with path.open(newline="", encoding="utf-8-sig") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(rows[0][0], "timestamp")
            self.assertEqual(rows[1][1], "Test Calculator")


if __name__ == "__main__":
    unittest.main()
