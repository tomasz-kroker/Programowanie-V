import unittest
import tkinter as tk
import pandas as pd
import tempfile
from pathlib import Path
from tkinter import ttk
from app_gui import DataQualityApp
from data_cleaning import DataSession
from unittest.mock import patch

class TestGUI(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()

        self.app = DataQualityApp(self.root)

        self.df = pd.DataFrame({
            "MedInc": [2.0, None, 4.0, 4.0],
            "HouseAge": [20.0, -5.0, 30.0, 30.0],
            "AveRooms": [2.0, 3.0, 4.0, 4.0],
            "Region": ["north", "south", "north", "north"]
        })

        self.app.session = DataSession(self.df)
        self.app.update_tables()

    def tearDown(self):
        self.root.destroy()

    def test_tabs(self):
        notebooks = [
            widget for widget in self.root.winfo_children()
            if isinstance(widget, ttk.Notebook)
        ]

        self.assertEqual(len(notebooks), 1)

        notebook = notebooks[0]

        names = [
            notebook.tab(tab, "text")
            for tab in notebook.tabs()
        ]

        self.assertEqual(names, [
            "Podgląd danych",
            "Profil danych",
            "Historia zmian",
            "Wykresy"
        ])

    def test_tables(self):
        data_rows = self.app.data_table.get_children()
        profile_rows = self.app.profile_table.get_children()

        self.assertEqual(len(data_rows), 4)
        self.assertEqual(len(profile_rows), 4)

        self.assertIn(
            "Rekordy: 4",
            self.app.info_label.cget("text")
        )

    def test_remove_duplicates_and_reset(self):
        with patch("app_gui.messagebox.showinfo"):
            self.app.remove_duplicates_gui()

        self.assertEqual(len(self.app.session.current), 3)
        self.assertEqual(
            len(self.app.history_table.get_children()),
            1
        )

        self.app.reset_data()

        self.assertEqual(len(self.app.session.current), 4)

        self.assertEqual(
            len(self.app.history_table.get_children()),
            2
        )

        pd.testing.assert_frame_equal(
            self.app.session.current,
            self.df
        )

    def test_fill_missing(self):
        self.app.column_var.set("MedInc")
        self.app.strategy_var.set("mediana")

        with patch("app_gui.messagebox.showinfo"):
            self.app.fill_missing_gui()

        self.assertEqual(
            self.app.session.current["MedInc"].isna().sum(),
            0
        )

        self.assertEqual(
            self.app.session.current.loc[1, "MedInc"],
            4.0
        )

    def test_correct_range(self):
        self.app.column_var.set("HouseAge")
        self.app.min_var.set("0")
        self.app.max_var.set("52")

        with (
            patch("app_gui.messagebox.askyesno", return_value=True),
            patch("app_gui.messagebox.showinfo")
        ):
            self.app.correct_range_gui()

        self.assertTrue(
            pd.isna(self.app.session.current.loc[1, "HouseAge"])
        )

        self.assertEqual(
            self.app.session.audit_log[-1]["Rekordy dotkniete"],
            1
        )

    def test_invalid_range_parameters(self):
        self.app.column_var.set("HouseAge")
        self.app.min_var.set("abc")

        with patch("app_gui.messagebox.showerror") as error:
            self.app.check_range_gui()

        error.assert_called_once()

        pd.testing.assert_frame_equal(
            self.app.session.current,
            self.df
        )

    def test_mark_outliers(self):
        df = pd.DataFrame({
            "AveRooms": [1, 2, 3, 4, 5, 100],
            "Region": ["north"] * 6
        })

        self.app.session = DataSession(df)
        self.app.update_tables()

        self.app.column_var.set("AveRooms")
        self.app.iqr_var.set("1.5")

        with patch("app_gui.messagebox.showinfo"):
            self.app.mark_outliers_gui()

        self.assertIn(
            "AveRooms_outlier",
            self.app.session.current.columns
        )

        self.assertTrue(
            bool(self.app.session.current.loc[5, "AveRooms_outlier"])
        )

        self.assertEqual(len(self.app.session.current), 6)

    def test_chart_columns(self):
        self.app.chart_type_var.set("bar")
        self.app.update_chart_controls()

        self.assertIn(
            "Region",
            self.app.chart_x_combo["values"]
        )

        self.assertIn(
            "MedInc",
            self.app.chart_y_combo["values"]
        )

        self.app.chart_type_var.set("histogram")
        self.app.update_chart_controls()

        self.assertEqual(
            str(self.app.chart_y_combo.cget("state")),
            "disabled"
        )

    def test_chart_validation(self):
        self.app.chart_type_var.set("scatter")
        self.app.update_chart_controls()

        self.app.chart_x_var.set("MedInc")
        self.app.chart_y_var.set("HouseAge")

        with patch("app_gui.messagebox.showinfo") as info:
            self.app.validate_chart_gui()

        info.assert_called_once()

        self.app.chart_y_var.set("MedInc")

        with patch("app_gui.messagebox.showerror") as error:
            self.app.validate_chart_gui()

        error.assert_called_once()

    def test_load_csv_success(self):
        with (
            patch(
                "app_gui.filedialog.askopenfilename",
                return_value="test.csv"
            ),
            patch(
                "app_gui.load_csv_file",
                return_value=self.df.copy()
            )
        ):
            self.app.load_csv()

        self.assertEqual(len(self.app.session.current), 4)

        self.assertEqual(
            str(self.app.reset_button.cget("state")),
            "normal"
        )

    def test_load_csv_error(self):
        previous_session = self.app.session

        with (
            patch(
                "app_gui.filedialog.askopenfilename",
                return_value="invalid.csv"
            ),
            patch(
                "app_gui.load_csv_file",
                side_effect=ValueError("Błędny plik")
            ),
            patch("app_gui.messagebox.showerror") as error
        ):
            self.app.load_csv()

        error.assert_called_once()

        self.assertIs(
            self.app.session,
            previous_session
        )
    
    def test_generate_chart(self):
        self.app.chart_type_var.set("histogram")
        self.app.update_chart_controls()
        self.app.chart_x_var.set("MedInc")

        self.app.generate_chart_gui()

        self.assertIsNotNone(self.app.chart_canvas)

        self.assertEqual(
            str(self.app.export_chart_button.cget("state")),
            "normal"
        )

        self.app.clear_chart()

        self.assertIsNone(self.app.chart_canvas)

        self.assertEqual(
            str(self.app.export_chart_button.cget("state")),
            "disabled"
        )

    def test_export_chart_gui(self):
        self.app.chart_type_var.set("histogram")
        self.app.update_chart_controls()
        self.app.chart_x_var.set("MedInc")

        self.app.generate_chart_gui()

        with tempfile.TemporaryDirectory() as folder:
            for extension in ("png", "pdf", "svg"):
                with self.subTest(format=extension):
                    path = Path(folder) / f"wykres.{extension}"

                    self.app.export_format_var.set(extension)

                    with (
                        patch(
                            "app_gui.filedialog.asksaveasfilename",
                            return_value=str(path)
                        ),
                        patch("app_gui.messagebox.showinfo")
                    ):
                        self.app.export_chart_gui()

                    self.assertTrue(path.is_file())
                    self.assertGreater(path.stat().st_size, 0)

    def test_export_without_chart(self):
        self.assertIsNone(self.app.chart_canvas)

        with patch("app_gui.messagebox.showwarning") as warning:
            self.app.export_chart_gui()

        warning.assert_called_once()

    def test_invalid_chart_generation(self):
        self.app.chart_type_var.set("scatter")
        self.app.update_chart_controls()

        self.app.chart_x_var.set("MedInc")
        self.app.chart_y_var.set("MedInc")

        with patch("app_gui.messagebox.showerror") as error:
            self.app.generate_chart_gui()

        error.assert_called_once()
        self.assertIsNone(self.app.chart_canvas)

    def test_chart_cleared_after_reset(self):
        self.app.chart_type_var.set("histogram")
        self.app.update_chart_controls()
        self.app.chart_x_var.set("MedInc")

        self.app.generate_chart_gui()

        self.assertIsNotNone(self.app.chart_canvas)

        self.app.reset_data()

        self.assertIsNone(self.app.chart_canvas)

        self.assertEqual(
            str(self.app.export_chart_button.cget("state")),
            "disabled"
        )

if __name__ == "__main__":
    unittest.main()