import math
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app_theme import apply_theme
from csv_loader import load_csv_file
from data_cleaning import DataSession
from data_export import export_results
from data_profile import generate_profile
from data_visualization import create_plot


class DataQualityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Studio jakości i wizualizacji danych")
        self.root.geometry("1100x700")
        self.root.minsize(800, 500)
        apply_theme(root)
        root.state("zoomed")

        self.session = None
        self.chart_canvas = None
        self.create_widgets()

    @staticmethod
    def _button(parent, text, command, **options):
        """Przycisk w poziomym pasku narzędzi."""
        button = ttk.Button(parent, text=text, command=command, **options)
        button.pack(side="left", padx=5)
        return button

    @staticmethod
    def _field(parent, label, variable, width):
        ttk.Label(parent, text=label).pack(side="left", padx=5)
        ttk.Entry(parent, textvariable=variable, width=width).pack(side="left", padx=5)

    @staticmethod
    def _chart_label(parent, text, row):
        ttk.Label(parent, text=text).grid(row=row, column=0, padx=5, pady=8, sticky="w")

    def create_widgets(self):
        self._create_header()
        self._create_toolbars()
        self._create_tabs()

        self.status = tk.StringVar(value="Gotowy")
        ttk.Label(
            self.root, textvariable=self.status, style="Footer.TLabel",
            padding=(15, 9), anchor="w"
        ).pack(fill="x", side="bottom")

    def _create_header(self):
        header = ttk.Frame(self.root, style="Header.TFrame", padding=(24, 18))
        header.pack(fill="x")
        ttk.Label(header, text="DATA LAB", style="HeaderTitle.TLabel").pack(anchor="w")
        ttk.Label(
            header, text="Studio jakości i wizualizacji danych",
            style="HeaderSubtitle.TLabel"
        ).pack(anchor="w", pady=(4, 0))

    def _create_toolbars(self):
        toolbar = ttk.Frame(self.root, padding=10)
        toolbar.pack(fill="x")
        self._button(toolbar, "Wczytaj CSV", self.load_csv, style="Accent.TButton")
        self.reset_button = self._button(
            toolbar, "Przywróć dane", self.reset_data, state="disabled"
        )
        self.export_results_button = self._button(
            toolbar, "Eksport wyników", self.export_results_gui,
            state="disabled", style="Accent.TButton"
        )
        self.duplicates_button = self._button(
            toolbar, "Usuń duplikaty", self.remove_duplicates_gui, state="disabled"
        )

        cleaning_bar = ttk.Frame(self.root, padding=10)
        cleaning_bar.pack(fill="x")
        ttk.Label(cleaning_bar, text="Kolumna:").pack(side="left", padx=5)
        self.column_var = tk.StringVar()
        self.column_combo = ttk.Combobox(
            cleaning_bar, textvariable=self.column_var, state="readonly", width=20
        )
        self.column_combo.pack(side="left", padx=5)
        ttk.Label(cleaning_bar, text="Strategia:").pack(side="left", padx=5)
        self.strategy_var = tk.StringVar(value="mediana")
        self.strategy_combo = ttk.Combobox(
            cleaning_bar, textvariable=self.strategy_var,
            values=["mediana", "dominanta"], state="readonly", width=15
        )
        self.strategy_combo.pack(side="left", padx=5)
        self.fill_button = self._button(
            cleaning_bar, "Uzupełnij braki", self.fill_missing_gui,
            state="disabled", style="Accent.TButton"
        )

        quality_bar = ttk.Frame(self.root, padding=10)
        quality_bar.pack(fill="x")
        self.min_var = tk.StringVar(value="0")
        self.max_var = tk.StringVar(value="52")
        self.iqr_var = tk.StringVar(value="1.5")
        self._field(quality_bar, "Minimum:", self.min_var, 8)
        self._field(quality_bar, "Maksimum:", self.max_var, 8)
        self.check_range_button = self._button(
            quality_bar, "Sprawdź zakres", self.check_range_gui
        )
        self.correct_range_button = self._button(
            quality_bar, "Zamień błędne na braki", self.correct_range_gui
        )
        self._field(quality_bar, "IQR:", self.iqr_var, 6)
        self.outlier_button = self._button(
            quality_bar, "Oznacz outliery", self.mark_outliers_gui
        )

    def _create_tabs(self):
        self.info_label = ttk.Label(
            self.root, text="Nie wczytano danych.", style="Info.TLabel", padding=(15, 11)
        )
        self.info_label.pack(fill="x", padx=14, pady=(8, 6))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        tabs = {}
        for name in ("Podgląd danych", "Profil danych", "Historia zmian", "Wykresy"):
            tabs[name] = ttk.Frame(notebook)
            notebook.add(tabs[name], text=name)

        self.data_table = ttk.Treeview(tabs["Podgląd danych"], show="headings")
        self.profile_table = ttk.Treeview(tabs["Profil danych"], show="headings")
        self.history_table = ttk.Treeview(tabs["Historia zmian"], show="headings")
        for name, table in (
            ("Podgląd danych", self.data_table),
            ("Profil danych", self.profile_table),
            ("Historia zmian", self.history_table),
        ):
            self.create_table_scrollbars(tabs[name], table)

        self.history_columns = [
            "Czas", "Operacja", "Parametry", "Rekordy przed",
            "Rekordy po", "Rekordy dotkniete"
        ]
        self.history_table["columns"] = self.history_columns
        for column in self.history_columns:
            self.history_table.heading(column, text=column.replace("_", " "))
            self.history_table.column(
                column, width=300 if column == "Parametry" else 150, anchor="center"
            )

        self._create_chart_tab(tabs["Wykresy"])

    def _create_chart_tab(self, chart_tab):
        panel = ttk.LabelFrame(chart_tab, text="Parametry wykresu", padding=15)
        panel.pack(side="left", fill="y", padx=10, pady=10)
        self.chart_type_var = tk.StringVar(value="histogram")
        self.chart_x_var = tk.StringVar()
        self.chart_y_var = tk.StringVar()
        self.chart_title_var = tk.StringVar()
        self.export_format_var = tk.StringVar(value="png")

        self._chart_label(panel, "Rodzaj wykresu:", 0)
        self.chart_type_combo = ttk.Combobox(
            panel, textvariable=self.chart_type_var,
            values=["histogram", "scatter", "box", "bar"], state="readonly", width=25
        )
        self.chart_type_combo.grid(row=0, column=1, padx=5, pady=8)
        self.chart_type_combo.bind("<<ComboboxSelected>>", self.update_chart_controls)

        for row, text, var, state in (
            (1, "Kolumna X:", self.chart_x_var, "readonly"),
            (2, "Kolumna Y:", self.chart_y_var, "disabled"),
        ):
            self._chart_label(panel, text, row)
            combo = ttk.Combobox(panel, textvariable=var, state=state, width=25)
            combo.grid(row=row, column=1, padx=5, pady=8)
            if row == 1:
                self.chart_x_combo = combo
            else:
                self.chart_y_combo = combo

        self._chart_label(panel, "Tytuł wykresu:", 3)
        ttk.Entry(panel, textvariable=self.chart_title_var, width=28).grid(
            row=3, column=1, padx=5, pady=8
        )
        ttk.Button(panel, text="Sprawdź parametry", command=self.validate_chart_gui).grid(
            row=4, column=0, padx=5, pady=15
        )
        ttk.Button(panel, text="Generuj wykres", command=self.generate_chart_gui).grid(
            row=4, column=1, padx=5, pady=15
        )

        self._chart_label(panel, "Format zapisu:", 5)
        self.export_format_combo = ttk.Combobox(
            panel, textvariable=self.export_format_var,
            values=["png", "pdf", "svg"], state="readonly", width=20
        )
        self.export_format_combo.grid(row=5, column=1, padx=5, pady=8)
        self.export_chart_button = ttk.Button(
            panel, text="Zapisz wykres", command=self.export_chart_gui,
            state="disabled", style="Accent.TButton"
        )
        self.export_chart_button.grid(row=6, column=0, columnspan=2, pady=10)
        self.chart_info = ttk.Label(
            chart_tab, text="Wczytaj plik CSV, aby wybrać kolumny.", padding=15
        )
        self.chart_info.pack(anchor="w")
        self.chart_plot_frame = ttk.Frame(chart_tab, padding=10)
        self.chart_plot_frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)

    def create_table_scrollbars(self, parent, table):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        vertical = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=table.xview)
        table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        table.pack(side="left", fill="both", expand=True)


    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Wybierz plik CSV", filetypes=[("Pliki CSV", "*.csv")]
        )
        if not path:
            return
        try:
            self.session = DataSession(load_csv_file(path))
            self.update_tables()
            for button in (
                self.reset_button, self.duplicates_button,
                self.fill_button, self.export_results_button
            ):
                button.config(state="normal")
            self.status.set(f"Wczytano plik: {path}")
        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Błąd wczytywania", f"Nie udało się wczytać pliku.\n\n{error}"
            )
            self.status.set("Błąd wczytywania pliku CSV.")

    def update_tables(self):
        df = self.session.current
        self.info_label.config(text=(
            f"Rekordy: {len(df)} | Kolumny: {len(df.columns)} | "
            f"Braki: {df.isna().sum().sum()} | Duplikaty: {df.duplicated().sum()}"
        ))
        columns = list(df.columns)
        self.column_combo["values"] = columns
        if self.column_var.get() not in columns:
            self.column_var.set(columns[0] if columns else "")

        self.data_table.delete(*self.data_table.get_children())
        self.data_table["columns"] = columns
        for column in columns:
            self.data_table.heading(column, text=column)
            self.data_table.column(column, width=120, anchor="center")
        for record in df.head(100).itertuples(index=False, name=None):
            values = ["" if pd.isna(value) else str(value) for value in record]
            self.data_table.insert("", "end", values=values)

        profile = generate_profile(df)
        self.profile_table.delete(*self.profile_table.get_children())
        profile_columns = ["Kolumna", *profile.columns]
        self.profile_table["columns"] = profile_columns
        for column in profile_columns:
            self.profile_table.heading(column, text=column)
            self.profile_table.column(column, width=150)
        for name, row in profile.iterrows():
            self.profile_table.insert("", "end", values=[name, *row])

        self.update_history_table()
        self.update_chart_controls()
        self.clear_chart()
        self.chart_info.config(text="Wybierz parametry i wygeneruj wykres.")

    def remove_duplicates_gui(self):
        if self.session is None:
            return
        removed = self.session.remove_duplicates()
        self.update_tables()
        self.status.set(f"Usunięto duplikaty: {removed}")
        messagebox.showinfo("Usuwanie duplikatów", f"Usunięto {removed} duplikatów.")

    def fill_missing_gui(self):
        if self.session is None:
            return
        column, strategy = self.column_var.get(), self.strategy_var.get()
        if not column:
            messagebox.showwarning("Brak kolumny", "Wybierz kolumnę do czyszczenia.")
            return
        try:
            filled = self.session.fill_missing(column, strategy)
            self.update_tables()
            self.status.set(f"Uzupełniono {filled} braków w kolumnie {column}")
            messagebox.showinfo("Uzupełnianie braków", f"Uzupełniono {filled} brakujących wartości.")
        except ValueError as error:
            messagebox.showerror("Błąd czyszczenia", str(error))

    def get_range_bounds(self):
        def parse_number(text):
            if not text:
                return None
            value = float(text.replace(",", "."))
            if not math.isfinite(value):
                raise ValueError("Podaj skonczona liczbe.")
            return value

        minimum = parse_number(self.min_var.get().strip())
        maximum = parse_number(self.max_var.get().strip())
        if minimum is None and maximum is None:
            raise ValueError("Podaj minimum lub maksimum.")
        if minimum is not None and maximum is not None and minimum > maximum:
            raise ValueError("Minimum nie moze byc wieksze od maksimum.")
        return minimum, maximum

    def check_range_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        try:
            column = self.column_var.get()
            minimum, maximum = self.get_range_bounds()
            count = int(self.session.invalid_range_mask(column, minimum, maximum).sum())
            self.status.set(f"Nieprawidlowe wartosci w {column}: {count}")
            messagebox.showinfo(
                "Kontrola zakresu",
                f"Kolumna: {column}\nNieprawidlowe wartosci: {count}\n"
                "Dane nie zostaly zmienione."
            )
        except ValueError as error:
            messagebox.showerror("Blad zakresu", str(error))

    def correct_range_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        try:
            column = self.column_var.get()
            minimum, maximum = self.get_range_bounds()
            count = int(self.session.invalid_range_mask(column, minimum, maximum).sum())
            if count == 0:
                messagebox.showinfo("Kontrola zakresu", "Nie znaleziono nieprawidlowych wartosci.")
                return
            if not messagebox.askyesno(
                "Potwierdzenie",
                f"Znaleziono {count} nieprawidlowych wartosci.\nZamienic je na braki danych?"
            ):
                return
            corrected = self.session.replace_invalid_with_missing(column, minimum, maximum)
            self.update_tables()
            self.status.set(f"Zamieniono {corrected} wartosci na braki.")
            messagebox.showinfo("Kontrola zakresu", f"Zamieniono {corrected} wartosci na NaN.")
        except ValueError as error:
            messagebox.showerror("Blad zakresu", str(error))

    def mark_outliers_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        try:
            column = self.column_var.get()
            factor = float(self.iqr_var.get().strip().replace(",", "."))
            if not math.isfinite(factor) or factor <= 0:
                raise ValueError("Wspolczynnik IQR musi byc dodatnia liczba.")
            count = self.session.mark_outliers_iqr(column, factor)
            self.update_tables()
            self.status.set(f"Oznaczono {count} outlierow w {column}.")
            messagebox.showinfo(
                "Wartosci odstajace",
                f"Wykryto {count} wartosci odstajacych.\n"
                f"Dodano kolumne {column}_outlier.\nNie usunieto zadnych rekordow."
            )
        except ValueError as error:
            messagebox.showerror("Blad IQR", str(error))

    def update_history_table(self):
        self.history_table.delete(*self.history_table.get_children())
        if self.session is None:
            return
        for operation in self.session.audit_log:
            self.history_table.insert(
                "", "end", values=[operation.get(column, "") for column in self.history_columns]
            )

    def reset_data(self):
        if self.session is None:
            return
        self.session.reset()
        self.update_tables()
        self.status.set("Przywrócono dane oryginalne.")


    def update_chart_controls(self, event=None):
        if self.session is None:
            self.chart_x_combo["values"] = []
            self.chart_y_combo["values"] = []
            self.chart_x_var.set("")
            self.chart_y_var.set("")
            self.chart_y_combo.config(state="disabled")
            return

        df = self.session.current
        numeric_columns = [
            column for column in df.columns
            if pd.api.types.is_numeric_dtype(df[column])
            and not pd.api.types.is_bool_dtype(df[column])
        ]
        text_columns = [
            column for column in df.columns
            if not pd.api.types.is_numeric_dtype(df[column])
            and not pd.api.types.is_bool_dtype(df[column])
        ]
        chart_type = self.chart_type_var.get()
        x_columns = text_columns if chart_type == "bar" else numeric_columns
        self.chart_x_combo["values"] = x_columns
        if self.chart_x_var.get() not in x_columns:
            self.chart_x_var.set(x_columns[0] if x_columns else "")

        if chart_type in ("scatter", "bar"):
            self.chart_y_combo.config(state="readonly")
            self.chart_y_combo["values"] = numeric_columns
            if self.chart_y_var.get() not in numeric_columns:
                self.chart_y_var.set(numeric_columns[0] if numeric_columns else "")
        else:
            self.chart_y_combo.config(state="disabled")
            self.chart_y_combo["values"] = []
            self.chart_y_var.set("")

    def validate_chart_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        chart_type, x, y = (
            self.chart_type_var.get(), self.chart_x_var.get(), self.chart_y_var.get()
        )
        if not x:
            messagebox.showerror("Błąd", "Wybierz kolumnę X.")
            return
        df = self.session.current
        try:
            if chart_type in ("histogram", "box", "scatter") and df[x].dropna().nunique() < 2:
                raise ValueError("Kolumna X ma za mało różnych wartości.")
            if chart_type in ("scatter", "bar"):
                if not y:
                    raise ValueError("Wybierz kolumnę Y.")
                if df[y].dropna().nunique() < 2:
                    raise ValueError("Kolumna Y ma za mało różnych wartości.")
            if chart_type == "scatter" and x == y:
                raise ValueError("Wybierz dwie różne kolumny.")
            if chart_type == "scatter" and df[[x, y]].dropna().shape[0] < 2:
                raise ValueError("Za mało kompletnych obserwacji.")
            if chart_type == "bar" and df[x].nunique() > 20:
                raise ValueError("Zbyt dużo kategorii do wykresu słupkowego.")

            title = self.chart_title_var.get().strip() or f"{chart_type}: {x}"
            self.chart_info.config(text=(
                f"Typ: {chart_type}\nKolumna X: {x}\n"
                f"Kolumna Y: {y if y else 'Nie dotyczy'}\nTytuł: {title}"
            ))
            self.status.set("Parametry wykresu są poprawne.")
            messagebox.showinfo("Parametry wykresu", "Wybrane parametry są poprawne.")
        except ValueError as error:
            messagebox.showerror("Błąd parametrów", str(error))

    def generate_chart_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        chart_type, x = self.chart_type_var.get(), self.chart_x_var.get()
        y = self.chart_y_var.get() if chart_type in ("scatter", "bar") else None
        title = self.chart_title_var.get().strip()
        if not x:
            messagebox.showerror("Błąd", "Wybierz kolumnę X.")
            return
        try:
            fig = create_plot(self.session.current, chart_type, x, y, title or None)
            self.clear_chart()
            self.chart_plot_frame.update_idletasks()
            width = max(self.chart_plot_frame.winfo_width() - 20, 300)
            height = max(self.chart_plot_frame.winfo_height() - 20, 250)
            fig.set_size_inches(width / fig.dpi, height / fig.dpi)
            fig.tight_layout()
            self.chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_plot_frame)
            self.chart_canvas.draw()
            self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)
            self.export_chart_button.config(state="normal")
            self.chart_info.config(text=f"Wygenerowano wykres: {chart_type}")
            self.status.set("Wykres został wygenerowany.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("Błąd generowania wykresu", str(error))

    def clear_chart(self):
        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()
            self.chart_canvas.figure.clear()
            self.chart_canvas = None
        self.export_chart_button.config(state="disabled")


    def export_chart_gui(self):
        if self.chart_canvas is None:
            messagebox.showwarning("Brak wykresu", "Najpierw wygeneruj wykres.")
            return
        extension = self.export_format_var.get()
        if extension not in ("png", "pdf", "svg"):
            messagebox.showerror("Błąd", "Nieobsługiwany format pliku.")
            return
        file_path = filedialog.asksaveasfilename(
            title="Zapisz wykres", defaultextension=f".{extension}",
            filetypes=[(f"Plik {extension.upper()}", f"*.{extension}")]
        )
        if not file_path:
            return
        try:
            self.chart_canvas.figure.savefig(
                file_path, format=extension, dpi=200, bbox_inches="tight"
            )
            self.status.set(f"Zapisano wykres: {file_path}")
            messagebox.showinfo("Eksport wykresu", "Wykres został zapisany pomyślnie.")
        except (OSError, ValueError) as error:
            messagebox.showerror("Błąd eksportu", f"Nie udało się zapisać wykresu.\n\n{error}")

    def export_results_gui(self):
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        folder = filedialog.askdirectory(title="Wybierz folder do zapisu wyników")
        if not folder:
            return
        filenames = ("cleaned.csv", "profil_przed.csv", "profil_po.csv", "historia_zmian.csv")
        existing = [name for name in filenames if (Path(folder) / name).exists()]
        if existing and not messagebox.askyesno(
            "Nadpisywanie plików",
            "Następujące pliki już istnieją:\n\n" + "\n".join(existing)
            + "\n\nCzy chcesz je nadpisać?"
        ):
            return
        try:
            exported_files = export_results(self.session, folder)
            self.status.set("Wyeksportowano dane i raporty.")
            messagebox.showinfo(
                "Eksport zakończony",
                "Pomyślnie zapisano pliki:\n\n"
                + "\n".join(path.name for path in exported_files)
            )
        except (OSError, ValueError) as error:
            messagebox.showerror("Błąd eksportu", f"Nie udało się zapisać wyników.\n\n{error}")


if __name__ == "__main__":
    root = tk.Tk()
    app = DataQualityApp(root)
    root.mainloop()