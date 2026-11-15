import unittest
import tempfile
import csv

from pathlib import Path
from csv_loader import load_csv_file


class TestCSVLoader(unittest.TestCase):

    def setUp(self):
        self.data_dir = (
            Path(__file__).resolve().parent.parent / "data"
        )

    def test_comma_separator(self):
        path = self.data_dir / "test_01_przecinek.csv"

        df = load_csv_file(path)

        self.assertEqual(len(df), 3)
        self.assertEqual(len(df.columns), 3)

    def test_semicolon_separator(self):
        path = self.data_dir / "test_02_srednik.csv"

        df = load_csv_file(path)

        self.assertEqual(len(df), 3)
        self.assertEqual(len(df.columns), 3)

    def test_invalid_row(self):
        path = self.data_dir / "test_05_bledne_wiersze.csv"

        with self.assertRaises(ValueError):
            load_csv_file(path)

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.csv"
            path.write_text("", encoding="utf-8")

            with self.assertRaises(ValueError):
                load_csv_file(path)


if __name__ == "__main__":
    unittest.main()