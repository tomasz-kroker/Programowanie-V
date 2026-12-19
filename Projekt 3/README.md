# Inteligentny notatnik lokalny

## 1. Opis projektu

Inteligentny notatnik lokalny to aplikacja desktopowa
umożliwiająca tworzenie, przeglądanie, edytowanie,
wyszukiwanie i usuwanie notatek.

Program posiada interfejs graficzny wykonany w Tkinter/ttk.
Dane przechowywane są w lokalnej bazie SQLite.

Aplikacja wykorzystuje model językowy Qwen 2.5 3B,
uruchamiany lokalnie za pomocą Ollama. Model umożliwia
generowanie streszczeń, tagów oraz najważniejszych
informacji na podstawie treści notatki.

Podstawowe funkcje notatnika działają również wtedy,
gdy Ollama lub model językowy są niedostępne.

## 2. Wymagania

- Python 3.14.3 (wersja wykorzystana podczas testów)
- SQLite
- tkinter (standardowo dostępny z Pythonem na Windows)
- ollama
- httpx
- Ollama
- Model qwen2.5:3b

Projekt został przygotowany i przetestowany w systemie
Windows przy użyciu Visual Studio Code.

## 3. Instalacja

Otwórz terminal w folderze projektu.

Zainstaluj wymagane biblioteki:

    py -m pip install -r requirements.txt

Pobierz i zainstaluj Ollama ze strony:

https://ollama.com/download

Następnie pobierz model językowy:

    ollama pull qwen2.5:3b

Poprawność instalacji modelu można sprawdzić poleceniem:

    ollama list

## 4. Uruchomienie aplikacji

Aby uruchomić interfejs graficzny, wpisz:

    py main.py

Przy pierwszym uruchomieniu programu automatycznie
tworzona jest baza danych notes.db.

Model językowy oraz limit czasu odpowiedzi można zmienić
w pliku config.json.

Domyślna konfiguracja:

```json
{
    "model": "qwen2.5:3b",
    "timeout_seconds": 120
}
```

## 5. Funkcje aplikacji

### 5.1. Zarządzanie notatkami

- Tworzenie nowych notatek.
- Wyświetlanie listy zapisanych notatek.
- Otwieranie i edytowanie notatek.
- Usuwanie notatek z potwierdzeniem.
- Anulowanie zmian.
- Walidacja pustego tytułu i treści.
- Potwierdzanie odrzucenia niezapisanych zmian.

### 5.2. Wyszukiwanie notatek

Program umożliwia wyszukiwanie notatek na podstawie
fragmentu tytułu lub treści.

Lista wyników jest aktualizowana po wykonaniu
wyszukiwania oraz po zapisaniu lub usunięciu notatki.

### 5.3. Przechowywanie danych

Notatki przechowywane są w lokalnej bazie SQLite.

Baza danych zawiera dwie tabele:

- notes – przechowuje notatki.
- ai_results – przechowuje wyniki wygenerowane przez AI.

Dla każdej notatki zapisywane są:

- Identyfikator.
- Tytuł.
- Treść.
- Data utworzenia.
- Data ostatniej modyfikacji.

Zapytania do bazy danych są parametryzowane.

### 5.4. Sztuczna inteligencja

Aplikacja obsługuje trzy funkcje AI:

- Generowanie streszczenia notatki.
- Generowanie od 3 do 5 tagów.
- Wyodrębnianie najważniejszych informacji.

Użytkownik wybiera rodzaj operacji i uruchamia
generowanie wyniku za pomocą przycisku.

Wygenerowany tekst można edytować przed zapisaniem
go w bazie danych.

Dla każdego wyniku zapisywane są:

- Identyfikator notatki.
- Rodzaj operacji.
- Wygenerowany wynik.
- Nazwa modelu.
- Data wygenerowania.

Usunięcie notatki powoduje również usunięcie
powiązanych z nią wyników AI.

### 5.5. Wielowątkowość

Generowanie odpowiedzi przez model językowy odbywa się
w osobnym wątku.

Podczas przetwarzania wyświetlana jest informacja
o stanie operacji, a przycisk generowania jest
tymczasowo blokowany.

Interfejs graficzny pozostaje responsywny podczas
oczekiwania na odpowiedź modelu.

### 5.6. Obsługa błędów

Program obsługuje:

- Brak połączenia z Ollama.
- Brak wskazanego modelu.
- Przekroczenie limitu czasu odpowiedzi.
- Pustą odpowiedź modelu.
- Niepoprawny format tagów.
- Błędy zwracane przez Ollama.

Błąd związany z AI nie powoduje zamknięcia aplikacji
ani usunięcia zapisanych notatek.

### 5.7. Prywatność danych

Przy domyślnej konfiguracji model językowy uruchamiany
jest lokalnie na komputerze użytkownika.

Notatki oraz wygenerowane wyniki przechowywane są
w lokalnej bazie SQLite. Aplikacja nie wymaga korzystania
z usług AI działających w chmurze.

## 6. Struktura projektu

    Projekt 3/
    ├── database/
    │   ├── __init__.py
    │   └── repository.py
    ├── models/
    │   ├── __init__.py
    │   └── note.py
    ├── services/
    │   ├── __init__.py
    │   └── llm_service.py
    ├── tests/
    │   ├── __init__.py
    │   ├── test_repository.py
    │   └── test_llm.py
    ├── app_gui.py
    ├── main.py
    ├── seed.py
    ├── config.json
    ├── requirements.txt
    ├── README.md
    └── RAPORT_TESTOW.md

Plik notes.db jest tworzony automatycznie i nie znajduje
się w repozytorium Git.

## 7. Testowanie

Projekt wykorzystuje framework unittest.

Aby uruchomić wszystkie testy, należy wpisać:

    py -m unittest discover -s tests -v

Testy obejmują:

- Tworzenie bazy danych.
- Dodawanie, odczytywanie, edytowanie i usuwanie notatek.
- Wyszukiwanie po tytule i treści.
- Walidację pustych danych.
- Obsługę polskich znaków i apostrofów.
- Aktualizację dat.
- Trwałość danych.
- Zapisywanie, aktualizowanie i usuwanie wyników AI.
- Generowanie streszczeń, tagów i najważniejszych informacji.
- Walidację odpowiedzi modelu.
- Obsługę błędów komunikacji z Ollama.
- Obsługę przekroczenia limitu czasu.

Projekt zawiera 29 testów jednostkowych.

Testy usługi AI wykorzystują unittest.mock, dzięki czemu
nie wymagają uruchomionego modelu językowego.

## 8. Dane testowe

W projekcie przygotowano skrypt seed.py, który dodaje
przykładowe notatki do bazy danych.

Aby przygotować dane testowe, należy wpisać:

    py seed.py

Przygotowano trzy przykładowe notatki:

| Notatka | Oczekiwany wynik |
|---|---|
| Python - przykład | Streszczenie zastosowań języka Python oraz powiązane tagi |
| Plan projektu - przykład | Lista zadań i odpowiadających im terminów |
| Polskie znaki - przykład | Poprawny zapis i odczyt polskich znaków oraz apostrofów |

Wyniki generowane przez model mogą różnić się między
wywołaniami, ale powinny zachowywać informacje zawarte
w treści notatki.

## 9. Znane ograniczenia

- Generowanie odpowiedzi zależy od wydajności komputera.
- Model językowy może generować niedokładne odpowiedzi.
- Funkcje AI wymagają uruchomionej Ollama i pobranego modelu.
- Model może zwrócić tagi w niepoprawnym formacie.
- Niezapisany wynik AI może zostać utracony po zmianie
  notatki lub rodzaju operacji.
- Po zmianie treści notatki zapisany wcześniej wynik AI
  należy w razie potrzeby wygenerować ponownie.

## 10. Wykorzystane biblioteki i źródła

- Python – https://docs.python.org/3/
- SQLite – https://docs.python.org/3/library/sqlite3.html
- Tkinter – https://docs.python.org/3/library/tkinter.html
- Ollama – https://docs.ollama.com/
- Ollama Python – https://github.com/ollama/ollama-python
- HTTPX – https://www.python-httpx.org/
- unittest – https://docs.python.org/3/library/unittest.html
- Instrukcja projektowa przedmiotu Programowanie V.

W trakcie realizacji wykorzystano również ChatGPT (OpenAI)
jako narzędzie wspomagające analizę błędów,
przygotowanie testów i dokumentacji.

Kod został sprawdzony za pomocą testów automatycznych
oraz podczas ręcznego testowania aplikacji.