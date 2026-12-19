import json
import tkinter as tk
from pathlib import Path

from database.repository import NoteRepository
from services.llm_service import LocalNoteAssistant
from app_gui import NoteApp


def main():
    directory = Path(__file__).parent

    with open(directory / "config.json", encoding="utf-8") as file:
        config = json.load(file)

    repository = NoteRepository(directory / "notes.db")
    repository.initialize()

    assistant = LocalNoteAssistant(
        config["model"],
        config["timeout_seconds"]
    )

    root = tk.Tk()
    app = NoteApp(root, repository, assistant)
    root.mainloop()


if __name__ == "__main__":
    main()