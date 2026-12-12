from pathlib import Path
from database.repository import NoteRepository

def main():
    db_path = Path(__file__).parent / "notes.db"

    repository = NoteRepository(db_path)
    repository.initialize()

    print("Baza danych została zainicjalizowana.")


if __name__ == "__main__":
    main()