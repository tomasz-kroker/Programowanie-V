# Raport testów – Inteligentny notatnik lokalny

## 1. Cel testowania

Celem testów było sprawdzenie poprawności działania aplikacji służącej
do tworzenia, przechowywania, edytowania i wyszukiwania notatek.

Sprawdzono działanie bazy SQLite, poprawność operacji na notatkach,
trwałość danych oraz integrację z lokalnym modelem językowym.

Przetestowano również interfejs graficzny, generowanie i zapisywanie
wyników AI oraz zachowanie aplikacji w przypadku niedostępności modelu
lub wystąpienia błędu podczas komunikacji z Ollama.

## 2. Środowisko testowe

- System operacyjny: Windows
- Python: 3.14.3
- SQLite: 3.50.4
- Ollama: 0.40.24
- Biblioteka ollama: 0.6.5
- Biblioteka httpx: 0.29.0
- Model językowy: qwen2.5:3b
- Interfejs graficzny: Tkinter/ttk
- Framework testowy: unittest
- Środowisko programistyczne: Visual Studio Code

## 3. Dane testowe

Do testowania wykorzystano notatki zawierające przykładowe treści
dotyczące programowania oraz organizacji zadań.

Przygotowano również dane zawierające:

- Polskie znaki.
- Apostrofy.
- Puste tytuły i treści.
- Różne tytuły i fragmenty tekstu.
- Poprawne i niepoprawne odpowiedzi modelu językowego.
- Wyniki AI zapisane w bazie danych.

Testy repozytorium wykonywano na tymczasowej bazie SQLite.
Dzięki temu testy automatyczne nie modyfikowały rzeczywistych
notatek użytkownika.

W projekcie przygotowano także skrypt seed.py, umożliwiający
dodanie trzech przykładowych notatek do bazy danych.

## 4. Testy automatyczne

Testy zostały podzielone na dwie główne grupy.

| Moduł | Liczba testów | Wynik |
|---|---:|---|
| Repozytorium SQLite | 17 | OK |
| Usługa AI | 12 | OK |
| **Razem** | **29** | **OK** |

### 4.1. Repozytorium SQLite

Testy repozytorium obejmowały:

- Automatyczne tworzenie bazy danych.
- Dodawanie notatek.
- Pobieranie pojedynczej notatki.
- Pobieranie listy wszystkich notatek.
- Aktualizowanie notatek.
- Usuwanie notatek.
- Wyszukiwanie po tytule.
- Wyszukiwanie po treści.
- Obsługę polskich znaków i apostrofów.
- Blokowanie zapisu pustego tytułu.
- Blokowanie zapisu pustej treści.
- Poprawność dat utworzenia i modyfikacji.
- Trwałość danych po ponownej inicjalizacji repozytorium.

Potwierdzono poprawne działanie podstawowych operacji
na danych oraz ograniczeń zastosowanych w bazie SQLite.

### 4.2. Zapisywanie wyników AI

W ramach testów repozytorium sprawdzono również:

- Zapisywanie wygenerowanego wyniku AI.
- Zapisywanie nazwy modelu i daty wygenerowania.
- Aktualizowanie wcześniej zapisanego wyniku.
- Usuwanie wyników AI podczas usuwania notatki.
- Trwałość wyników po ponownym otwarciu bazy danych.

Wszystkie testy zakończyły się powodzeniem.

### 4.3. Usługa AI

Przetestowano trzy funkcje wykorzystujące lokalny model językowy:

- Generowanie streszczenia.
- Generowanie tagów.
- Generowanie najważniejszych informacji.

Sprawdzono również obsługę pustych notatek, pustych odpowiedzi
oraz niepoprawnego formatu, liczby i typu tagów.

W testach automatycznych wykorzystano mechanizm unittest.mock,
który umożliwiał symulowanie odpowiedzi modelu językowego.

Dzięki temu testy mogły być wykonywane bez pobierania modelu
i bez nawiązywania rzeczywistego połączenia z Ollama.

### 4.4. Obsługa błędów AI

Przetestowano następujące przypadki:

- Brak połączenia z serwerem Ollama.
- Brak wskazanego modelu językowego.
- Przekroczenie limitu czasu odpowiedzi.
- Błąd zwracany przez serwer.
- Pusta odpowiedź modelu.
- Niepoprawne dane zwrócone podczas generowania tagów.

Program poprawnie obsługiwał przygotowane przypadki testowe
i zgłaszał odpowiednie wyjątki.

## 5. Testy rzeczywistego modelu językowego

Przeprowadzono testy z wykorzystaniem modelu qwen2.5:3b
uruchomionego lokalnie przez Ollama.

Do testowania wykorzystano następującą treść:

    Python umożliwia tworzenie aplikacji, analizowanie danych
    i automatyzację zadań.

### 5.1. Generowanie streszczenia

Otrzymano następujący wynik:

    Python pozwala na tworzenie aplikacji, analizowanie danych
    oraz automatyzację zadań.

Wygenerowane streszczenie zachowało informacje zawarte
w oryginalnym tekście.

### 5.2. Generowanie tagów

Otrzymano następujące tagi:

    Python, Aplikacje, Analiza, Automatyzacja, Dane

Model wygenerował pięć tagów związanych z treścią notatki.

### 5.3. Generowanie najważniejszych informacji

Otrzymano następujący wynik:

    - Python pozwala na tworzenie aplikacji
    - Python pozwala na analizowanie danych
    - Python pozwala na automatyzację zadań

Wynik został przedstawiony w postaci listy punktowanej.

| Operacja | Wynik |
|---|---|
| Generowanie streszczenia | OK |
| Generowanie tagów | OK |
| Generowanie najważniejszych informacji | OK |

## 6. Testy ręczne aplikacji

Oprócz testów automatycznych przeprowadzono testy
interfejsu graficznego.

Sprawdzono tworzenie, otwieranie, edytowanie, usuwanie
i wyszukiwanie notatek.

Zweryfikowano również generowanie wyników AI bezpośrednio
w oknie aplikacji, możliwość ich edytowania i zapisywania
w bazie danych.

### 6.1. Testy interfejsu graficznego

| Przypadek testowy | Wynik |
|---|---|
| Dodawanie notatki | OK |
| Otwieranie notatki | OK |
| Edytowanie notatki | OK |
| Usuwanie notatki | OK |
| Wyszukiwanie notatek | OK |
| Walidacja pustej notatki | OK |
| Generowanie streszczenia | OK |
| Generowanie tagów | OK |
| Generowanie najważniejszych informacji | OK |
| Edytowanie wyniku AI | OK |
| Zapisywanie wyniku AI | OK |
| Odczyt danych po ponownym uruchomieniu | OK |
| Responsywność podczas generowania | OK |

### 6.2. Testy awarii

Przeprowadzono trzy testy rzeczywistych awarii
związanych z działaniem Ollama.

Pierwszy test polegał na wyłączeniu serwera Ollama.
Podczas próby wygenerowania streszczenia aplikacja
wyświetliła komunikat:

    Nie można połączyć się z Ollama.

W drugim teście zmieniono nazwę modelu w pliku
config.json na nieistniejący model.

Aplikacja wyświetliła komunikat:

    Brak modelu nieistniejacy-model:1b. Sprawdź config.json.

Trzeci test polegał na skróceniu limitu czasu odpowiedzi
do 0,001 sekundy.

Aplikacja wyświetliła komunikat:

    Przekroczono limit czasu odpowiedzi.

| Przypadek testowy | Wynik |
|---|---|
| Brak serwera Ollama | OK |
| Brak modelu językowego | OK |
| Przekroczenie limitu czasu | OK |
| Zachowanie wcześniejszego wyniku AI po błędzie | OK |

Podczas przeprowadzonych testów aplikacja nie została
zamknięta, a wcześniej zapisane wyniki AI pozostały dostępne.

Po zakończeniu testów należy przywrócić domyślną
konfigurację modelu oraz limitu czasu.

## 7. Napotkane problemy

Podczas realizacji projektu wystąpiło kilka problemów:

1. **Nierozpoznawanie polecenia python** – interpreter był
   zainstalowany, jednak polecenie python nie było dostępne
   w terminalu. Problem rozwiązano poprzez korzystanie
   z polecenia py.

2. **Nierozpoznawanie polecenia ollama** – bezpośrednio
   po instalacji program nie był dostępny w terminalu.
   Ponowne uruchomienie terminala umożliwiło korzystanie
   z polecenia ollama.

3. **Błąd metody connect w repozytorium** – po rozbudowie
   bazy danych wystąpił błąd AttributeError informujący
   o braku metody connect w klasie NoteRepository.
   Poprawiono zawartość pliku repository.py.

4. **Obsługa niepoprawnych odpowiedzi AI** – dodano walidację
   odpowiedzi modelu oraz obsługę wyjątków związanych
   z niedostępnością serwera, brakiem modelu i timeoutem.

Podczas instalacji bibliotek pojawiły się również ostrzeżenia
dotyczące katalogu Scripts, który nie znajdował się w zmiennej
środowiskowej PATH.

Ostrzeżenia nie wpłynęły na działanie aplikacji.

## 8. Wynik końcowy

Ostatnie uruchomienie testów wykonano poleceniem:

```powershell
py -m unittest discover -s tests -v
```

Uzyskano wynik:

```text
Ran 29 tests in 1.590s

OK
```

Wszystkie 29 testów zakończyło się pomyślnie.
Nie wystąpiły błędy ani niepowodzenia testów.

## 9. Podsumowanie

Przeprowadzone testy potwierdziły poprawne działanie
sprawdzonych funkcji aplikacji.

Program umożliwia tworzenie, przechowywanie, edytowanie,
wyszukiwanie i usuwanie notatek. Zintegrowano również trzy
funkcje wykorzystujące lokalny model językowy.

Testy automatyczne uzupełniono testami ręcznymi interfejsu
graficznego oraz rzeczywistymi testami awarii Ollama.

Zastosowanie osobnego wątku umożliwia generowanie odpowiedzi
bez blokowania interfejsu graficznego. Obsługa wyjątków
pozwala informować użytkownika o problemach związanych
z działaniem modelu językowego.

Wyniki AI są edytowalne i przechowywane lokalnie razem
z informacjami o wykorzystanym modelu i dacie wygenerowania.