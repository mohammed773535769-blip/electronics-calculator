import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.db_manager import DatabaseManager
from toolkit.paths import (
    app_icon_path,
    bundled_database_path,
    log_dir,
    user_database_path,
    user_export_dir,
)


class RuntimePathTests(unittest.TestCase):
    def test_writable_paths_follow_localappdata(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.dict(os.environ, {"LOCALAPPDATA": temp}):
                app_folder = Path(temp) / "ElectronicsCalculator"
                self.assertEqual(user_database_path(), app_folder / "components.db")
                self.assertEqual(user_export_dir(), app_folder / "exports")
                self.assertEqual(log_dir(), app_folder / "logs")

    def test_bundled_resources_exist(self):
        self.assertTrue(bundled_database_path().is_file())
        self.assertTrue(app_icon_path().is_file())

    def test_first_run_copies_seed_and_persists_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.dict(os.environ, {"LOCALAPPDATA": temp}):
                first = DatabaseManager()
                expected = Path(temp) / "ElectronicsCalculator" / "components.db"
                self.assertEqual(first.path, expected)
                self.assertEqual(first.component_count(), 51)
                first.set_preference("runtime_test", "saved")

                second = DatabaseManager()
                self.assertEqual(second.path, expected)
                self.assertEqual(second.get_preference("runtime_test"), "saved")

    def test_database_path_with_unicode_spaces(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "مشروع الكترونيات" / "نسخة تجريبية"
            folder.mkdir(parents=True)
            db = DatabaseManager(folder / "components.db")
            db.set_preference("unicode_path", "ok")
            self.assertEqual(db.get_preference("unicode_path"), "ok")
            self.assertEqual(db.component_count(), 51)


if __name__ == "__main__":
    unittest.main()

