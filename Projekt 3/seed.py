from pathlib import Path
from database.repository import NoteRepository

def main():
    repository = NoteRepository(Path(__file__).parent / "notes.db")
    repository.initialize()

    notes = [
        (
            "Python - przykład",
            "Python umożliwia tworzenie aplikacji, "
            "analizowanie danych i automatyzację zadań."
        ),
        (
            "Plan projektu - przykład",
            "W poniedziałek przygotować kod. "
            "W środę przeprowadzić testy. "
            "W piątek oddać dokumentację."
        ),
        (
            "Polskie znaki - przykład",
            "Plik 'notatki.txt' zawiera polskie znaki. "
            "Zażółć gęślą jaźń."
        )
    ]

    existing_titles = {note.title for note in repository.get_all()}

    for title, content in notes:
        if title not in existing_titles:
            repository.add(title, content)

    print("Dane przykładowe zostały przygotowane.")


if __name__ == "__main__":
    main()