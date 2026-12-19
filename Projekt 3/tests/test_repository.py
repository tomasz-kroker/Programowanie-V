import unittest
import tempfile
import sqlite3
import time
from pathlib import Path
from database.repository import NoteRepository

class TestNoteRepository(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.repository = NoteRepository(self.db_path)
        self.repository.initialize()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialize(self):
        self.assertTrue(self.db_path.exists())

    def test_add(self):
        note_id = self.repository.add("Tytuł", "Treść")
        self.assertGreater(note_id, 0)

    def test_get(self):
        note_id = self.repository.add("Tytuł", "Treść")
        note = self.repository.get(note_id)

        self.assertEqual(note.title, "Tytuł")
        self.assertEqual(note.content, "Treść")

    def test_get_all(self):
        self.repository.add("Notatka 1", "Treść 1")
        self.repository.add("Notatka 2", "Treść 2")

        self.assertEqual(len(self.repository.get_all()), 2)

    def test_update(self):
        note_id = self.repository.add("Stary tytuł", "Stara treść")
        self.repository.update(note_id, "Nowy tytuł", "Nowa treść")

        note = self.repository.get(note_id)

        self.assertEqual(note.title, "Nowy tytuł")
        self.assertEqual(note.content, "Nowa treść")

    def test_delete(self):
        note_id = self.repository.add("Tytuł", "Treść")
        self.repository.delete(note_id)

        self.assertIsNone(self.repository.get(note_id))

    def test_search_title(self):
        self.repository.add("Python", "Programowanie")
        self.repository.add("SQLite", "Baza danych")

        self.assertEqual(len(self.repository.search("Python")), 1)

    def test_search_content(self):
        self.repository.add("Notatka", "Programowanie w Pythonie")

        self.assertEqual(len(self.repository.search("Pythonie")), 1)

    def test_polish_characters_and_apostrophe(self):
        text = "Zażółć gęślą jaźń – O'Connor"
        note_id = self.repository.add("Test", text)

        self.assertEqual(self.repository.get(note_id).content, text)
        self.assertEqual(len(self.repository.search("O'Connor")), 1)

    def test_empty_title(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.repository.add("", "Treść")

    def test_empty_content(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.repository.add("Tytuł", "")

    def test_dates(self):
        note_id = self.repository.add("Tytuł", "Treść")
        before = self.repository.get(note_id)

        time.sleep(1.1)

        self.repository.update(note_id, "Nowy tytuł", "Nowa treść")
        after = self.repository.get(note_id)

        self.assertEqual(before.created_at, after.created_at)
        self.assertGreater(after.updated_at, before.updated_at)

    def test_persistence(self):
        note_id = self.repository.add("Tytuł", "Treść")

        repository = NoteRepository(self.db_path)
        repository.initialize()

        self.assertEqual(repository.get(note_id).title, "Tytuł")

    def test_save_ai_result(self):
        note_id = self.repository.add("Python", "Treść")

        self.repository.save_ai_result(
            note_id, "summary", "Streszczenie",
            "qwen2.5:3b", "2026-12-19 19:00:00"
        )

        result = self.repository.get_ai_result(note_id, "summary")

        self.assertEqual(result["result"], "Streszczenie")
        self.assertEqual(result["model"], "qwen2.5:3b")
        self.assertEqual(
            result["generated_at"], "2026-12-19 19:00:00"
        )

    def test_update_ai_result(self):
        note_id = self.repository.add("Python", "Treść")

        self.repository.save_ai_result(
            note_id, "summary", "Pierwszy wynik",
            "qwen2.5:3b", "2026-12-19 19:00:00"
        )

        self.repository.save_ai_result(
            note_id, "summary", "Nowy wynik",
            "qwen2.5:3b", "2026-12-19 19:01:00"
        )

        result = self.repository.get_ai_result(note_id, "summary")
        self.assertEqual(result["result"], "Nowy wynik")

    def test_delete_ai_result(self):
        note_id = self.repository.add("Python", "Treść")

        self.repository.save_ai_result(
            note_id, "tags", "Python, aplikacje, dane",
            "qwen2.5:3b", "2026-12-19 19:00:00"
        )

        self.repository.delete(note_id)

        self.assertIsNone(
            self.repository.get_ai_result(note_id, "tags")
        )

    def test_ai_result_persistence(self):
        note_id = self.repository.add("Python", "Treść")

        self.repository.save_ai_result(
            note_id, "summary", "Streszczenie",
            "qwen2.5:3b", "2026-12-19 19:00:00"
        )

        repository = NoteRepository(self.db_path)
        repository.initialize()

        result = repository.get_ai_result(note_id, "summary")
        self.assertEqual(result["result"], "Streszczenie")


if __name__ == "__main__":
    unittest.main()