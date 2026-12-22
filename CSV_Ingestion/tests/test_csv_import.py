
import unittest
import tempfile
import csv
from pathlib import Path

from connectors.csv_import import import_csv
from connectors.source_permissions import is_provider_enabled


BASE_DIR = Path(__file__).resolve().parent.parent


class TestCSVImport(unittest.TestCase):

    def test_import_five_records(self):
        file_path = BASE_DIR / "fixtures" / "sample_suppliers.csv"

        accepted, rejected = import_csv(file_path)

        self.assertEqual(len(accepted), 4)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0]["row_number"], 6)
        self.assertIn("name", rejected[0]["reason"])

    def test_missing_header_rejects_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "invalid.csv"

            file_path.write_text(
                "name,country,city,industry\n"
                "ABC,India,Mumbai,IT\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                import_csv(file_path)

    def test_whitespace_is_trimmed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "spaces.csv"

            file_path.write_text(
                "name,country,city,industry,source_ref\n"
                " ABC Technologies , India , Mumbai , IT , manual_001 \n",
                encoding="utf-8"
            )

            accepted, rejected = import_csv(file_path)

            self.assertEqual(len(accepted), 1)
            self.assertEqual(len(rejected), 0)
            self.assertEqual(accepted[0]["name"], "ABC Technologies")
            self.assertEqual(accepted[0]["country"], "India")

    def test_disabled_providers_are_blocked(self):
        permissions_file = BASE_DIR / "source_permissions.csv"

        for provider in ["Google Places", "LinkedIn", "IndiaMART"]:
            with self.subTest(provider=provider):
                self.assertFalse(
                    is_provider_enabled(provider, permissions_file)
                )

    def test_manual_csv_is_enabled(self):
        permissions_file = BASE_DIR / "source_permissions.csv"

        self.assertTrue(
            is_provider_enabled("Manual CSV", permissions_file)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
