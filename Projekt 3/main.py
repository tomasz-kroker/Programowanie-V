import tkinter as tk
from pathlib import Path
from database.repository import NoteRepository
from app_gui import NoteApp


def main():
    db_path = Path(__file__).parent / "notes.db"

    repository = NoteRepository(db_path)
    repository.initialize()

    root = tk.Tk()
    app = NoteApp(root, repository)
    root.mainloop()


if __name__ == "__main__":
    main()