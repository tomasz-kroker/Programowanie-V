import sqlite3
from pathlib import Path
from contextlib import closing
from models.note import Note

class NoteRepository:

    def __init__(self, db_path: Path):
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS notes (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                        content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS ai_results (
                        note_id INTEGER NOT NULL,
                        operation TEXT NOT NULL,
                        result TEXT NOT NULL,
                        model TEXT NOT NULL,
                        generated_at TEXT NOT NULL,
                        PRIMARY KEY (note_id, operation),
                        FOREIGN KEY (note_id) REFERENCES notes(id)
                            ON DELETE CASCADE
                    )
                """)

    def add(self, title: str, content: str) -> int:
        with closing(self.connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO notes(title, content) VALUES (?, ?)",
                    (title.strip(), content.strip())
                )
                return int(cursor.lastrowid)

    def get(self, note_id: int) -> Note | None:
        with closing(self.connect()) as connection:
            row = connection.execute(
                "SELECT * FROM notes WHERE id = ?",
                (note_id,)
            ).fetchone()

            return Note(**dict(row)) if row else None

    def get_all(self) -> list[Note]:
        return self.search("")

    def update(self, note_id: int, title: str, content: str) -> None:
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    UPDATE notes
                    SET title = ?, content = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (title.strip(), content.strip(), note_id))

    def delete(self, note_id: int) -> None:
        with closing(self.connect()) as connection:
            with connection:
                connection.execute(
                    "DELETE FROM notes WHERE id = ?",
                    (note_id,)
                )

    def search(self, phrase: str) -> list[Note]:
        pattern = f"%{phrase}%"

        with closing(self.connect()) as connection:
            rows = connection.execute("""
                SELECT * FROM notes
                WHERE title LIKE ? OR content LIKE ?
                ORDER BY updated_at DESC
            """, (pattern, pattern)).fetchall()

            return [Note(**dict(row)) for row in rows]

    def save_ai_result(
        self, note_id: int, operation: str,
        result: str, model: str, generated_at: str
    ) -> None:
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    INSERT INTO ai_results
                        (note_id, operation, result, model, generated_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(note_id, operation)
                    DO UPDATE SET
                        result = excluded.result,
                        model = excluded.model,
                        generated_at = excluded.generated_at
                """, (note_id, operation, result, model, generated_at))

    def get_ai_result(self, note_id: int, operation: str) -> dict | None:
        with closing(self.connect()) as connection:
            row = connection.execute("""
                SELECT * FROM ai_results
                WHERE note_id = ? AND operation = ?
            """, (note_id, operation)).fetchone()

            return dict(row) if row else None