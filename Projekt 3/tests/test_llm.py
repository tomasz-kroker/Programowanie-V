import unittest
from unittest.mock import patch
import httpx
from ollama import ResponseError
from services.llm_service import LocalNoteAssistant

class TestLocalNoteAssistant(unittest.TestCase):

    def setUp(self):
        patcher = patch("services.llm_service.Client")
        self.addCleanup(patcher.stop)

        self.client = patcher.start().return_value
        self.assistant = LocalNoteAssistant("qwen2.5:3b", 120)

    def test_summary(self):
        self.client.chat.return_value.message.content = "Streszczenie"

        result = self.assistant.generate("Treść notatki", "summary")

        self.assertEqual(result, "Streszczenie")

    def test_tags(self):
        self.client.chat.return_value.message.content = (
            '["Python", "SQLite", "Programowanie"]'
        )

        result = self.assistant.generate("Treść notatki", "tags")

        self.assertEqual(result, "Python, SQLite, Programowanie")

    def test_key_points(self):
        self.client.chat.return_value.message.content = (
            "- Python\n- SQLite"
        )

        result = self.assistant.generate("Treść notatki", "key_points")

        self.assertEqual(result, "- Python\n- SQLite")

    def test_empty_note(self):
        with self.assertRaises(ValueError):
            self.assistant.generate("", "summary")

        self.client.chat.assert_not_called()

    def test_empty_response(self):
        self.client.chat.return_value.message.content = ""

        with self.assertRaises(RuntimeError):
            self.assistant.generate("Treść notatki", "summary")

    def test_invalid_tags_format(self):
        self.client.chat.return_value.message.content = "Python, SQLite"

        with self.assertRaises(RuntimeError):
            self.assistant.generate("Treść notatki", "tags")

    def test_invalid_tags_count(self):
        self.client.chat.return_value.message.content = '["Python"]'

        with self.assertRaises(RuntimeError):
            self.assistant.generate("Treść notatki", "tags")

    def test_invalid_tags_type(self):
        self.client.chat.return_value.message.content = '[1, 2, 3]'

        with self.assertRaises(RuntimeError):
            self.assistant.generate("Treść notatki", "tags")

    def test_server_unavailable(self):
        self.client.chat.side_effect = ConnectionError()

        with self.assertRaisesRegex(RuntimeError, "Ollama"):
            self.assistant.generate("Treść notatki", "summary")

    def test_model_not_found(self):
        self.client.chat.side_effect = ResponseError(
            "Model not found", status_code=404
        )

        with self.assertRaisesRegex(RuntimeError, "qwen2.5:3b"):
            self.assistant.generate("Treść notatki", "summary")

    def test_timeout(self):
        self.client.chat.side_effect = httpx.ReadTimeout("Timeout")

        with self.assertRaisesRegex(RuntimeError, "limit czasu"):
            self.assistant.generate("Treść notatki", "summary")

    def test_response_error(self):
        self.client.chat.side_effect = ResponseError(
            "Server error", status_code=500
        )

        with self.assertRaises(RuntimeError):
            self.assistant.generate("Treść notatki", "summary")


if __name__ == "__main__":
    unittest.main()