import json
import httpx
from ollama import Client, ResponseError


class LocalNoteAssistant:

    def __init__(self, model: str, timeout_seconds: float):
        self.model = model
        self.client = Client(
            host="http://localhost:11434",
            timeout=timeout_seconds
        )

    def generate(self, text: str, operation: str) -> str:
        if not text.strip():
            raise ValueError("Notatka jest pusta.")

        prompts = {
            "summary": "Streść notatkę w maksymalnie 3 zdaniach.",
            "tags": (
                "Wygeneruj od 3 do 5 tagów. "
                "Zwróć wyłącznie tablicę JSON zawierającą napisy."
            ),
            "key_points": (
                "Wypisz najważniejsze informacje z notatki "
                "w punktach."
            )
        }

        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Odpowiadaj po polsku. "
                            "Nie dopisuj faktów spoza notatki."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"{prompts[operation]}\n\n{text}"
                    }
                ],
                options={"temperature": 0.2}
            )

        except httpx.TimeoutException:
            raise RuntimeError("Przekroczono limit czasu odpowiedzi.")

        except (ConnectionError, httpx.RequestError):
            raise RuntimeError("Nie można połączyć się z Ollama.")

        except ResponseError as error:
            if error.status_code == 404:
                raise RuntimeError(
                    f"Brak modelu {self.model}. Sprawdź config.json."
                )

            raise RuntimeError("Wystąpił błąd Ollama.")

        result = (response.message.content or "").strip()

        if not result:
            raise RuntimeError("Model zwrócił pustą odpowiedź.")

        if operation == "tags":
            try:
                tags = json.loads(result)
            except json.JSONDecodeError:
                raise RuntimeError("Niepoprawny format tagów.")

            if (
                not isinstance(tags, list)
                or not 3 <= len(tags) <= 5
                or not all(
                    isinstance(tag, str) and tag.strip()
                    for tag in tags
                )
            ):
                raise RuntimeError("Niepoprawny format tagów.")

            result = ", ".join(tag.strip() for tag in tags)

        return result