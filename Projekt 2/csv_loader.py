from pathlib import Path

import pandas as pd
import csv

def load_csv_file(path):
    path = Path(path)

    if path.suffix.lower() != ".csv":
        raise ValueError("Wybierz plik w formacie CSV.")
        
    if path.stat().st_size == 0:
        raise ValueError("Plik CSV jest pusty.")

    for encoding in ("utf-8-sig", "cp1250"):
        try:
            df = pd.read_csv(
                path,
                sep=None,
                engine="python",
                encoding=encoding,
                on_bad_lines="error"
            )

            if df.empty:
                raise ValueError("Plik CSV nie zawiera rekordów.")

            return df

        except UnicodeError:
            continue

        except pd.errors.EmptyDataError as error:
            raise ValueError(
                "Plik CSV jest pusty."
            ) from error

        except pd.errors.ParserError as error:
            raise ValueError(
                f"Nieprawidłowa struktura pliku CSV: {error}"
            ) from error
        except csv.Error as error:
            raise ValueError(
                "Nie udało się rozpoznać separatora CSV."
            ) from error

    raise ValueError(
        "Nie udało się odczytać kodowania pliku CSV."
    )