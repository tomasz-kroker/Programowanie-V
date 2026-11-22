import unittest
import tempfile
import pandas as pd
from pathlib import Path
from data_cleaning import DataSession
from data_export import export_results, HISTORY_COLUMNS

class TestDataExport(unittest.TestCase):

    def setUp(self):
        self.df = pd.DataFrame({
            "Wiek": [20.0, None, 20.0, -5.0],
            "Region": ["north", "south", "north", "north"]
        })

        self.session = DataSession(self.df)

    def test_export_files(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = export_results(self.session, folder)

            self.assertEqual(len(paths), 4)

            for path in paths:
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 0)

    def test_cleaned_csv(self):
        self.session.remove_duplicates()
        self.session.fill_missing("Wiek", "mediana")

        with tempfile.TemporaryDirectory() as folder:
            export_results(self.session, folder)

            path = Path(folder) / "cleaned.csv"

            loaded = pd.read_csv(
                path,
                sep=";",
                encoding="utf-8-sig"
            )

            self.assertEqual(len(loaded), 3)
            self.assertEqual(loaded["Wiek"].isna().sum(), 0)
            self.assertEqual(loaded.duplicated().sum(), 0)

            pd.testing.assert_frame_equal(
                loaded,
                self.session.current.reset_index(drop=True)
            )

    def test_profile_before_after(self):
        self.session.fill_missing("Wiek", "mediana")

        with tempfile.TemporaryDirectory() as folder:
            export_results(self.session, folder)

            before = pd.read_csv(
                Path(folder) / "profil_przed.csv",
                sep=";",
                index_col="Kolumna"
            )

            after = pd.read_csv(
                Path(folder) / "profil_po.csv",
                sep=";",
                index_col="Kolumna"
            )

            self.assertEqual(before.loc["Wiek", "Braki"], 1)
            self.assertEqual(after.loc["Wiek", "Braki"], 0)

    def test_history_export(self):
        self.session.remove_duplicates()
        self.session.fill_missing("Wiek", "mediana")

        with tempfile.TemporaryDirectory() as folder:
            export_results(self.session, folder)

            history = pd.read_csv(
                Path(folder) / "historia_zmian.csv",
                sep=";"
            )

            self.assertEqual(len(history), 2)
            self.assertEqual(
                list(history.columns),
                HISTORY_COLUMNS
            )

            self.assertEqual(
                history.loc[0, "Rekordy dotkniete"],
                1
            )

    def test_empty_history(self):
        with tempfile.TemporaryDirectory() as folder:
            export_results(self.session, folder)

            history = pd.read_csv(
                Path(folder) / "historia_zmian.csv",
                sep=";"
            )

            self.assertTrue(history.empty)
            self.assertEqual(
                list(history.columns),
                HISTORY_COLUMNS
            )

    def test_invalid_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            invalid_path = Path(folder) / "nie_istnieje"

            with self.assertRaises(ValueError):
                export_results(self.session, invalid_path)


if __name__ == "__main__":
    unittest.main()