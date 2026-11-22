from pathlib import Path
import pandas as pd
from data_profile import generate_profile


HISTORY_COLUMNS = [
    "Czas",
    "Operacja",
    "Parametry",
    "Rekordy przed",
    "Rekordy po",
    "Rekordy dotkniete"
]


def export_results(session, folder):
    folder = Path(folder)

    if not folder.is_dir():
        raise ValueError("Wybrany folder nie istnieje.")

    cleaned_path = folder / "cleaned.csv"
    before_path = folder / "profil_przed.csv"
    after_path = folder / "profil_po.csv"
    history_path = folder / "historia_zmian.csv"

    session.current.to_csv(
        cleaned_path,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    profile_before = generate_profile(session.raw)

    profile_before.to_csv(
        before_path,
        sep=";",
        index_label="Kolumna",
        encoding="utf-8-sig"
    )

    profile_after = generate_profile(session.current)

    profile_after.to_csv(
        after_path,
        sep=";",
        index_label="Kolumna",
        encoding="utf-8-sig"
    )

    history = pd.DataFrame(
        session.audit_log,
        columns=HISTORY_COLUMNS
    )

    history.to_csv(
        history_path,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    return [
        cleaned_path,
        before_path,
        after_path,
        history_path
    ]