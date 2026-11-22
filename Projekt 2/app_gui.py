import tkinter as tk
import math
import pandas as pd

from tkinter import ttk, filedialog, messagebox
from data_cleaning import DataSession
from data_profile import generate_profile
from csv_loader import load_csv_file
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from data_visualization import create_plot
from pathlib import Path
from data_export import export_results


class DataQualityApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Studio jakości i wizualizacji danych")
        self.root.geometry("1100x700")
        self.root.minsize(800, 500)
        self.root.state("zoomed")
        self.session = None
        self.chart_canvas = None

        self.create_widgets()


    def create_widgets(self):
        header = ttk.Frame(self.root, padding=10)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Studio jakości i wizualizacji danych",
            font=("Arial", 16, "bold")
        ).pack(anchor="w")

        toolbar = ttk.Frame(self.root, padding=10)
        toolbar.pack(fill="x")

        ttk.Button(
            toolbar,
            text="Wczytaj CSV",
            command=self.load_csv
        ).pack(side="left", padx=5)

        self.reset_button = ttk.Button(
            toolbar,
            text="Przywróć dane",
            command=self.reset_data,
            state="disabled"
        )
        self.reset_button.pack(side="left", padx=5)

        self.export_results_button = ttk.Button(
            toolbar,
            text="Eksport wyników",
            command=self.export_results_gui,
            state="disabled"
        )

        self.export_results_button.pack(
            side="left",
            padx=5
        )


        self.duplicates_button = ttk.Button(
            toolbar,
            text="Usuń duplikaty",
            command=self.remove_duplicates_gui,
            state="disabled"
        )
        self.duplicates_button.pack(side="left", padx=5)

        cleaning_bar = ttk.Frame(self.root, padding=10)
        cleaning_bar.pack(fill="x")

        ttk.Label(
            cleaning_bar,
            text="Kolumna:"
        ).pack(side="left", padx=5)

        self.column_var = tk.StringVar()

        self.column_combo = ttk.Combobox(
            cleaning_bar,
            textvariable=self.column_var,
            state="readonly",
            width=20
        )
        self.column_combo.pack(side="left", padx=5)

        ttk.Label(
            cleaning_bar,
            text="Strategia:"
        ).pack(side="left", padx=5)

        self.strategy_var = tk.StringVar(value="mediana")

        self.strategy_combo = ttk.Combobox(
            cleaning_bar,
            textvariable=self.strategy_var,
            values=["mediana", "dominanta"],
            state="readonly",
            width=15
        )
        self.strategy_combo.pack(side="left", padx=5)

        self.fill_button = ttk.Button(
            cleaning_bar,
            text="Uzupełnij braki",
            command=self.fill_missing_gui,
            state="disabled"
        )
        self.fill_button.pack(side="left", padx=5)

        quality_bar = ttk.Frame(self.root, padding=10)
        quality_bar.pack(fill="x")

        ttk.Label(
            quality_bar,
            text="Minimum:"
        ).pack(side="left", padx=5)

        self.min_var = tk.StringVar(value="0")

        ttk.Entry(
            quality_bar,
            textvariable=self.min_var,
            width=8
        ).pack(side="left", padx=5)

        ttk.Label(
            quality_bar,
            text="Maksimum:"
        ).pack(side="left", padx=5)

        self.max_var = tk.StringVar(value="52")

        ttk.Entry(
            quality_bar,
            textvariable=self.max_var,
            width=8
        ).pack(side="left", padx=5)

        self.check_range_button = ttk.Button(
            quality_bar,
            text="Sprawdź zakres",
            command=self.check_range_gui
        )
        self.check_range_button.pack(side="left", padx=5)

        self.correct_range_button = ttk.Button(
            quality_bar,
            text="Zamień błędne na braki",
            command=self.correct_range_gui
        )
        self.correct_range_button.pack(side="left", padx=5)

        ttk.Label(
            quality_bar,
            text="IQR:"
        ).pack(side="left", padx=5)

        self.iqr_var = tk.StringVar(value="1.5")

        ttk.Entry(
            quality_bar,
            textvariable=self.iqr_var,
            width=6
        ).pack(side="left", padx=5)

        self.outlier_button = ttk.Button(
            quality_bar,
            text="Oznacz outliery",
            command=self.mark_outliers_gui
        )
        self.outlier_button.pack(side="left", padx=5)


        self.info_label = ttk.Label(
            self.root,
            text="Nie wczytano danych.",
            padding=10
        )
        self.info_label.pack(anchor="w")

        notebook = ttk.Notebook(self.root)
        notebook.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        data_tab = ttk.Frame(notebook)
        profile_tab = ttk.Frame(notebook)
        history_tab = ttk.Frame(notebook)
        chart_tab = ttk.Frame(notebook)

        notebook.add(data_tab, text="Podgląd danych")
        notebook.add(profile_tab, text="Profil danych")
        notebook.add(history_tab, text="Historia zmian")
        notebook.add(chart_tab, text="Wykresy")

        self.data_table = ttk.Treeview(
            data_tab,
            show="headings"
        )

        self.create_table_scrollbars(
            data_tab,
            self.data_table
        )

        self.profile_table = ttk.Treeview(
            profile_tab,
            show="headings"
        )

        self.create_table_scrollbars(
            profile_tab,
            self.profile_table
        )

        self.history_table = ttk.Treeview(
            history_tab,
            show="headings"
        )

        self.history_columns = [
            "Czas",
            "Operacja",
            "Parametry",
            "Rekordy przed",
            "Rekordy po",
            "Rekordy dotkniete"
        ]

        self.history_table["columns"] = self.history_columns

        for column in self.history_columns:
            self.history_table.heading(
                column,
                text=column.replace("_", " ")
            )

            width = 300 if column == "Parametry" else 150

            self.history_table.column(
                column,
                width=width,
                anchor="center"
            )

        self.create_table_scrollbars(
            history_tab,
            self.history_table
        )

        chart_frame = ttk.LabelFrame(
            chart_tab,
            text="Parametry wykresu",
            padding=15
        )
        chart_frame.pack(
            side="left",
            fill="y",
            padx=10,
            pady=10
            )

        ttk.Label(
            chart_frame,
            text="Rodzaj wykresu:"
        ).grid(row=0, column=0, padx=5, pady=8, sticky="w")

        self.chart_type_var = tk.StringVar(value="histogram")

        self.chart_type_combo = ttk.Combobox(
            chart_frame,
            textvariable=self.chart_type_var,
            values=["histogram", "scatter", "box", "bar"],
            state="readonly",
            width=25
        )
        self.chart_type_combo.grid(row=0, column=1, padx=5, pady=8)

        self.chart_type_combo.bind(
            "<<ComboboxSelected>>",
            self.update_chart_controls
        )

        ttk.Label(
            chart_frame,
            text="Kolumna X:"
        ).grid(row=1, column=0, padx=5, pady=8, sticky="w")

        self.chart_x_var = tk.StringVar()

        self.chart_x_combo = ttk.Combobox(
            chart_frame,
            textvariable=self.chart_x_var,
            state="readonly",
            width=25
        )
        self.chart_x_combo.grid(row=1, column=1, padx=5, pady=8)

        ttk.Label(
            chart_frame,
            text="Kolumna Y:"
        ).grid(row=2, column=0, padx=5, pady=8, sticky="w")

        self.chart_y_var = tk.StringVar()

        self.chart_y_combo = ttk.Combobox(
            chart_frame,
            textvariable=self.chart_y_var,
            state="disabled",
            width=25
        )
        self.chart_y_combo.grid(row=2, column=1, padx=5, pady=8)

        ttk.Label(
            chart_frame,
            text="Tytuł wykresu:"
        ).grid(row=3, column=0, padx=5, pady=8, sticky="w")

        self.chart_title_var = tk.StringVar()

        ttk.Entry(
            chart_frame,
            textvariable=self.chart_title_var,
            width=28
        ).grid(row=3, column=1, padx=5, pady=8)

        ttk.Button(
            chart_frame,
            text="Sprawdź parametry",
            command=self.validate_chart_gui
        ).grid(row=4, column=0, padx=5, pady=15)

        ttk.Button(
            chart_frame,
            text="Generuj wykres",
            command=self.generate_chart_gui
        ).grid(row=4, column=1, padx=5, pady=15)

        ttk.Label(
            chart_frame,
            text="Format zapisu:"
        ).grid(row=5, column=0, padx=5, pady=8, sticky="w")

        self.export_format_var = tk.StringVar(value="png")

        self.export_format_combo = ttk.Combobox(
            chart_frame,
            textvariable=self.export_format_var,
            values=["png", "pdf", "svg"],
            state="readonly",
            width=20
        )
        self.export_format_combo.grid(
            row=5, column=1, padx=5, pady=8
        )

        self.export_chart_button = ttk.Button(
            chart_frame,
            text="Zapisz wykres",
            command=self.export_chart_gui,
            state="disabled"
        )
        self.export_chart_button.grid(
            row=6,
            column=0,
            columnspan=2,
            pady=10
        )

        self.chart_info = ttk.Label(
            chart_tab,
            text="Wczytaj plik CSV, aby wybrać kolumny.",
            padding=15
        )
        self.chart_info.pack(anchor="w")

        self.chart_plot_frame = ttk.Frame(
            chart_tab,
            padding=10
        )

        self.chart_plot_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        self.status = tk.StringVar(value="Gotowy")

        ttk.Label(
            self.root,
            textvariable=self.status,
            relief="sunken",
            anchor="w",
            padding=5
        ).pack(fill="x", side="bottom")

    def create_table_scrollbars(self, parent, table):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)

        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        table.pack(side="left", fill="both", expand=True)

    
    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Wybierz plik CSV",
            filetypes=[("Pliki CSV", "*.csv")]
        )

        if not path:
            return

        try:
            df = load_csv_file(path)

            self.session = DataSession(df)

            self.update_tables()

            self.reset_button.config(state="normal")
            self.duplicates_button.config(state="normal")
            self.fill_button.config(state="normal")
            self.export_results_button.config(state="normal")

            self.status.set(f"Wczytano plik: {path}")

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Błąd wczytywania",
                f"Nie udało się wczytać pliku.\n\n{error}"
            )

            self.status.set(
                "Błąd wczytywania pliku CSV."
            )


    def update_tables(self):
        df = self.session.current

        self.info_label.config(
            text=(
                f"Rekordy: {len(df)} | "
                f"Kolumny: {len(df.columns)} | "
                f"Braki: {df.isna().sum().sum()} | "
                f"Duplikaty: {df.duplicated().sum()}"
            )
        )

        self.data_table.delete(
            *self.data_table.get_children()
        )

        columns = list(df.columns)
        self.column_combo["values"] = columns

        if self.column_var.get() not in columns:
            self.column_var.set(columns[0] if columns else "")
        self.data_table["columns"] = columns

        for column in columns:
            self.data_table.heading(column, text=column)
            self.data_table.column(
                column,
                width=120,
                anchor="center"
            )

        for row in df.head(100).itertuples(
            index=False,
            name=None
        ):
            values = [
                "" if pd.isna(value) else str(value)
                for value in row
            ]

            self.data_table.insert(
                "",
                "end",
                values=values
            )

        profile = generate_profile(df)

        self.profile_table.delete(
            *self.profile_table.get_children()
        )

        profile_columns = ["Kolumna"] + list(profile.columns)
        self.profile_table["columns"] = profile_columns

        for column in profile_columns:
            self.profile_table.heading(column, text=column)
            self.profile_table.column(column, width=150)

        for name, row in profile.iterrows():
            self.profile_table.insert(
                "",
                "end",
                values=[name] + list(row)
            )

        self.update_history_table()
        self.update_chart_controls()
        self.clear_chart()

        self.chart_info.config(
            text="Wybierz parametry i wygeneruj wykres."
        )
    
    def remove_duplicates_gui(self):
        if self.session is None:
            return

        removed = self.session.remove_duplicates()

        self.update_tables()

        self.status.set(
            f"Usunięto duplikaty: {removed}"
        )

        messagebox.showinfo(
            "Usuwanie duplikatów",
            f"Usunięto {removed} duplikatów."
        )

    def fill_missing_gui(self):
        if self.session is None:
            return

        column = self.column_var.get()
        strategy = self.strategy_var.get()

        if not column:
            messagebox.showwarning(
                "Brak kolumny",
                "Wybierz kolumnę do czyszczenia."
            )
            return

        try:
            filled = self.session.fill_missing(
                column,
                strategy
            )

            self.update_tables()

            self.status.set(
                f"Uzupełniono {filled} braków w kolumnie {column}"
            )

            messagebox.showinfo(
                "Uzupełnianie braków",
                f"Uzupełniono {filled} brakujących wartości."
            )

        except ValueError as error:
            messagebox.showerror(
                "Błąd czyszczenia",
                str(error)
            )


    def get_range_bounds(self):
        minimum_text = self.min_var.get().strip()
        maximum_text = self.max_var.get().strip()

        def parse_number(text):
            if not text:
                return None

            value = float(text.replace(",", "."))

            if not math.isfinite(value):
                raise ValueError("Podaj skonczona liczbe.")

            return value

        minimum = parse_number(minimum_text)
        maximum = parse_number(maximum_text)

        if minimum is None and maximum is None:
            raise ValueError("Podaj minimum lub maksimum.")

        if minimum is not None and maximum is not None:
            if minimum > maximum:
                raise ValueError(
                    "Minimum nie moze byc wieksze od maksimum."
                )

        return minimum, maximum


    def check_range_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        try:
            column = self.column_var.get()
            minimum, maximum = self.get_range_bounds()

            mask = self.session.invalid_range_mask(
                column,
                minimum,
                maximum
            )

            count = int(mask.sum())

            self.status.set(
                f"Nieprawidlowe wartosci w {column}: {count}"
            )

            messagebox.showinfo(
                "Kontrola zakresu",
                f"Kolumna: {column}\n"
                f"Nieprawidlowe wartosci: {count}\n"
                f"Dane nie zostaly zmienione."
            )

        except ValueError as error:
            messagebox.showerror(
                "Blad zakresu",
                str(error)
            )


    def correct_range_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        try:
            column = self.column_var.get()
            minimum, maximum = self.get_range_bounds()

            mask = self.session.invalid_range_mask(
                column,
                minimum,
                maximum
            )

            count = int(mask.sum())

            if count == 0:
                messagebox.showinfo(
                    "Kontrola zakresu",
                    "Nie znaleziono nieprawidlowych wartosci."
                )
                return

            confirm = messagebox.askyesno(
                "Potwierdzenie",
                f"Znaleziono {count} nieprawidlowych wartosci.\n"
                f"Zamienic je na braki danych?"
            )

            if not confirm:
                return

            corrected = self.session.replace_invalid_with_missing(
                column,
                minimum,
                maximum
            )

            self.update_tables()

            self.status.set(
                f"Zamieniono {corrected} wartosci na braki."
            )

            messagebox.showinfo(
                "Kontrola zakresu",
                f"Zamieniono {corrected} wartosci na NaN."
            )

        except ValueError as error:
            messagebox.showerror(
                "Blad zakresu",
                str(error)
            )


    def mark_outliers_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        try:
            column = self.column_var.get()

            factor = float(
                self.iqr_var.get().strip().replace(",", ".")
            )

            if not math.isfinite(factor) or factor <= 0:
                raise ValueError(
                    "Wspolczynnik IQR musi byc dodatnia liczba."
                )

            count = self.session.mark_outliers_iqr(
                column,
                factor
            )

            self.update_tables()

            self.status.set(
                f"Oznaczono {count} outlierow w {column}."
            )

            messagebox.showinfo(
                "Wartosci odstajace",
                f"Wykryto {count} wartosci odstajacych.\n"
                f"Dodano kolumne {column}_outlier.\n"
                f"Nie usunieto zadnych rekordow."
            )

        except ValueError as error:
            messagebox.showerror(
                "Blad IQR",
                str(error)
            )

    def update_history_table(self):
        self.history_table.delete(
            *self.history_table.get_children()
        )

        if self.session is None:
            return

        for operation in self.session.audit_log:
            values = [
                operation.get(column, "")
                for column in self.history_columns
            ]

            self.history_table.insert(
                "",
                "end",
                values=values
            )

    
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

        if chart_type == "bar":
            x_columns = text_columns
        else:
            x_columns = numeric_columns

        self.chart_x_combo["values"] = x_columns

        if self.chart_x_var.get() not in x_columns:
            self.chart_x_var.set(
                x_columns[0] if x_columns else ""
            )

        if chart_type in ("scatter", "bar"):
            self.chart_y_combo.config(state="readonly")
            self.chart_y_combo["values"] = numeric_columns

            if self.chart_y_var.get() not in numeric_columns:
                self.chart_y_var.set(
                    numeric_columns[0] if numeric_columns else ""
                )
        else:
            self.chart_y_combo.config(state="disabled")
            self.chart_y_combo["values"] = []
            self.chart_y_var.set("")


    def validate_chart_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        chart_type = self.chart_type_var.get()
        x = self.chart_x_var.get()
        y = self.chart_y_var.get()

        if not x:
            messagebox.showerror(
                "Błąd",
                "Wybierz kolumnę X."
            )
            return

        df = self.session.current

        try:
            if chart_type in ("histogram", "box", "scatter"):
                if df[x].dropna().nunique() < 2:
                    raise ValueError(
                        "Kolumna X ma za mało różnych wartości."
                    )

            if chart_type in ("scatter", "bar"):
                if not y:
                    raise ValueError("Wybierz kolumnę Y.")

                if df[y].dropna().nunique() < 2:
                    raise ValueError(
                        "Kolumna Y ma za mało różnych wartości."
                    )

            if chart_type == "scatter" and x == y:
                raise ValueError(
                    "Wybierz dwie różne kolumny."
                )

            if chart_type == "scatter":
                if df[[x, y]].dropna().shape[0] < 2:
                    raise ValueError(
                        "Za mało kompletnych obserwacji."
                    )

            if chart_type == "bar" and df[x].nunique() > 20:
                raise ValueError(
                    "Zbyt dużo kategorii do wykresu słupkowego."
                )

            title = self.chart_title_var.get().strip()

            if not title:
                title = f"{chart_type}: {x}"

            info = (
                f"Typ: {chart_type}\n"
                f"Kolumna X: {x}\n"
                f"Kolumna Y: {y if y else 'Nie dotyczy'}\n"
                f"Tytuł: {title}"
            )

            self.chart_info.config(text=info)
            self.status.set("Parametry wykresu są poprawne.")

            messagebox.showinfo(
                "Parametry wykresu",
                "Wybrane parametry są poprawne."
            )

        except ValueError as error:
            messagebox.showerror(
                "Błąd parametrów",
                str(error)
            )

        
    def generate_chart_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        chart_type = self.chart_type_var.get()
        x = self.chart_x_var.get()

        if chart_type in ("scatter", "bar"):
            y = self.chart_y_var.get()
        else:
            y = None

        title = self.chart_title_var.get().strip()

        if not x:
            messagebox.showerror(
                "Błąd",
                "Wybierz kolumnę X."
            )
            return

        try:
            fig = create_plot(
                self.session.current,
                chart_type,
                x,
                y,
                title if title else None
            )

            self.clear_chart()

            self.chart_plot_frame.update_idletasks()

            width = max(
                self.chart_plot_frame.winfo_width() - 20,
                300
            )

            height = max(
                self.chart_plot_frame.winfo_height() - 20,
                250
            )

            fig.set_size_inches(
                width / fig.dpi,
                height / fig.dpi
            )

            fig.tight_layout()


            self.chart_canvas = FigureCanvasTkAgg(
                fig,
                master=self.chart_plot_frame
            )

            self.chart_canvas.draw()

            self.chart_canvas.get_tk_widget().pack(
                fill="both",
                expand=True
            )

            self.export_chart_button.config(state="normal")

            self.chart_info.config(
                text=f"Wygenerowano wykres: {chart_type}"
            )

            self.status.set(
                "Wykres został wygenerowany."
            )

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Błąd generowania wykresu",
                str(error)
            )


    def clear_chart(self):
        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()
            self.chart_canvas.figure.clear()
            self.chart_canvas = None

        self.export_chart_button.config(state="disabled")


    def export_chart_gui(self):
        if self.chart_canvas is None:
            messagebox.showwarning(
                "Brak wykresu",
                "Najpierw wygeneruj wykres."
            )
            return

        extension = self.export_format_var.get()

        if extension not in ("png", "pdf", "svg"):
            messagebox.showerror(
                "Błąd",
                "Nieobsługiwany format pliku."
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Zapisz wykres",
            defaultextension=f".{extension}",
            filetypes=[
                (f"Plik {extension.upper()}", f"*.{extension}")
            ]
        )

        if not file_path:
            return

        try:
            fig = self.chart_canvas.figure

            fig.savefig(
                file_path,
                format=extension,
                dpi=200,
                bbox_inches="tight"
            )

            self.status.set(
                f"Zapisano wykres: {file_path}"
            )

            messagebox.showinfo(
                "Eksport wykresu",
                "Wykres został zapisany pomyślnie."
            )

        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Błąd eksportu",
                f"Nie udało się zapisać wykresu.\n\n{error}"
            )


    def export_results_gui(self):
        if self.session is None:
            messagebox.showwarning(
                "Brak danych",
                "Najpierw wczytaj plik CSV."
            )
            return

        folder = filedialog.askdirectory(
            title="Wybierz folder do zapisu wyników"
        )

        if not folder:
            return

        filenames = [
            "cleaned.csv",
            "profil_przed.csv",
            "profil_po.csv",
            "historia_zmian.csv"
        ]

        existing = [
            name for name in filenames
            if (Path(folder) / name).exists()
        ]

        if existing:
            confirm = messagebox.askyesno(
                "Nadpisywanie plików",
                "Następujące pliki już istnieją:\n\n"
                + "\n".join(existing)
                + "\n\nCzy chcesz je nadpisać?"
            )

            if not confirm:
                return

        try:
            exported_files = export_results(
                self.session,
                folder
            )

            filenames_text = "\n".join(
                path.name for path in exported_files
            )

            self.status.set(
                "Wyeksportowano dane i raporty."
            )

            messagebox.showinfo(
                "Eksport zakończony",
                "Pomyślnie zapisano pliki:\n\n"
                + filenames_text
            )

        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Błąd eksportu",
                f"Nie udało się zapisać wyników.\n\n{error}"
            )

    def reset_data(self):
        if self.session is None:
            return

        self.session.reset()
        self.update_tables()

        self.status.set("Przywrócono dane oryginalne.")


if __name__ == "__main__":
    root = tk.Tk()
    app = DataQualityApp(root)
    root.mainloop()