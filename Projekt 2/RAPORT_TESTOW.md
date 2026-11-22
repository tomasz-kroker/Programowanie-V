# Raport testów – Studio jakości i wizualizacji danych

## 1. Cel testowania

Celem testów było sprawdzenie poprawności działania aplikacji służącej do analizy, czyszczenia i wizualizacji danych z plików CSV.

Sprawdzono wczytywanie plików, wykrywanie brakujących wartości i duplikatów, działanie funkcji czyszczenia, generowanie wykresów oraz eksport wyników.

Przetestowano również interfejs graficzny, obsługę błędnych danych i możliwość przywrócenia oryginalnego zbioru.

## 2. Środowisko testowe

- System operacyjny: Windows 11 Pro
- Python: 3.14.3
- Biblioteki: Pandas, Matplotlib, Seaborn
- Interfejs graficzny: Tkinter/ttk
- Framework testowy: unittest
- Środowisko programistyczne: Visual Studio Code

## 3. Dane testowe

Do testowania wykorzystano zbiór California Housing z celowo wprowadzonymi problemami jakości danych.

Zbiór zawierał:

- 20 670 rekordów i 10 kolumn,
- 30 pełnych duplikatów,
- 80 brakujących wartości w kolumnie MedInc,
- 40 brakujących wartości w kolumnie Region,
- 40 nieprawidłowych wartości HouseAge,
- wartości odstające, m.in. w kolumnie AveRooms.

Dodatkowo wykorzystano mniejsze pliki CSV do sprawdzania separatorów, braków danych, błędnych wierszy oraz poprawności działania wykresów.

## 4. Testy automatyczne

Testy zostały podzielone na pięć grup.

| Moduł | Liczba testów | Wynik |
|---|---:|---|
| Wczytywanie CSV | 4 | OK |
| Profilowanie i czyszczenie danych | 12 | OK |
| Eksport danych i raportów | 6 | OK |
| Interfejs graficzny | 16 | OK |
| Wizualizacja danych | 14 | OK |
| **Razem** | **52** | **OK** |

### 4.1. Wczytywanie CSV

Sprawdzono odczytywanie plików z przecinkiem i średnikiem jako separatorem.

Przetestowano również obsługę pustego pliku oraz nieprawidłowych wierszy. Program poprawnie rozpoznawał przygotowane przypadki testowe i zgłaszał błędy.

### 4.2. Profilowanie i czyszczenie danych

Testy obejmowały:

- Wykrywanie brakujących wartości.
- Liczenie unikalnych wartości i duplikatów.
- Usuwanie pełnych duplikatów.
- Uzupełnianie braków medianą i dominantą.
- Usuwanie rekordów z brakami.
- Wykrywanie wartości poza określonym zakresem.
- Wykrywanie i oznaczanie outlierów metodą IQR.
- Przywracanie danych oryginalnych.
- Sprawdzanie poprawności parametrów.

Wszystkie testy zakończyły się powodzeniem. Potwierdzono również, że operacje na danych roboczych nie modyfikują oryginalnego zbioru.

### 4.3. Wizualizacja danych

Przetestowano generowanie czterech rodzajów wykresów: histogramu, punktowego, pudełkowego oraz słupkowego.

Sprawdzono walidację kolumn, obsługę nieprawidłowych parametrów, obliczanie korelacji Pearsona oraz eksport wykresów do formatów PNG, PDF i SVG.

### 4.4. Interfejs graficzny

Testy GUI obejmowały m.in.:

- Poprawność utworzenia zakładek.
- Wyświetlanie tabel i profilu danych.
- Wczytywanie poprawnych i błędnych plików.
- Usuwanie duplikatów i uzupełnianie braków.
- Kontrolę zakresów i oznaczanie outlierów.
- Przywracanie danych.
- Wybór kolumn do wykresów.
- Generowanie i usuwanie wykresów.
- Eksport wykresów.
- Obsługę błędnych parametrów.

W testach automatycznych wykorzystano również mechanizm `unittest.mock`, który umożliwiał sprawdzanie działania interfejsu bez ręcznego obsługiwania okien dialogowych.

### 4.5. Eksport danych

Przeprowadzono testy zapisywania oczyszczonego CSV, profili danych oraz historii operacji.

Sprawdzono poprawność zapisanych informacji, ponowny odczyt plików, eksport pustej historii oraz obsługę nieistniejącego folderu docelowego.

## 5. Testy na zbiorze California Housing

Przeprowadzono pełny proces czyszczenia danych.

| Operacja | Wynik |
|---|---:|
| Usunięte duplikaty | 30 |
| Uzupełnione braki MedInc | 80 |
| Uzupełnione braki Region | 40 |
| Poprawione wartości HouseAge | 40 |
| Oznaczone outliery AveRooms | 553 |
| Rekordy po czyszczeniu | 20 640 |
| Pozostałe braki | 0 |

Wartości odstające zostały oznaczone w dodatkowej kolumnie, bez usuwania rekordów.

## 6. Testy ręczne aplikacji

Oprócz testów automatycznych przeprowadzono testy interfejsu graficznego.

Sprawdzono wczytywanie CSV, wyświetlanie danych, wykonywanie operacji czyszczenia oraz aktualizację profilu i historii zmian.

Zweryfikowano generowanie wykresów bezpośrednio w oknie aplikacji. Poprawiono również ich rozmieszczenie i rozmiar, aby były czytelne.

Przetestowano zapis wykresów do PNG, PDF i SVG oraz eksport oczyszczonych danych i raportów CSV. Zapisane pliki otwierały się prawidłowo.

## 7. Napotkane problemy

Podczas realizacji projektu wystąpiło kilka problemów:

1. **Blokowanie modułu Pandas przez Windows** – zabezpieczenie Smart App Control uniemożliwiało załadowanie niepodpisanego modułu. Po zmianie ustawień systemowych biblioteka ponownie działała.
2. **Błędne wcięcie w kodzie Tkinter** – poprawiono wcięcia w metodzie aktualizującej listę kolumn.
3. **Obsługa pustego CSV** – początkowo występował nieobsłużony wyjątek podczas rozpoznawania separatora. Dodano sprawdzanie pustego pliku i obsługę wyjątku.
4. **Zbyt mały obszar wykresu** – zmieniono układ zakładki, przenosząc parametry na lewą stronę, a wykres na prawą.

Podczas testów pojawiało się także ostrzeżenie `MatplotlibDeprecationWarning`, związane z użyciem przestarzałego parametru przez Seaborn. Ostrzeżenie nie powodowało niepowodzenia testów.

## 8. Wynik końcowy

Ostatnie uruchomienie testów wykonano poleceniem:

```powershell
python -m unittest discover -s tests -v
```

Uzyskano wynik:

```text
Ran 52 tests in 3.674s

OK
```

Wszystkie 52 testy zakończyły się pomyślnie. Nie wystąpiły błędy ani niepowodzenia testów.

## 9. Podsumowanie

Przeprowadzone testy potwierdziły poprawne działanie sprawdzonych funkcji aplikacji.

Program umożliwia wczytywanie i analizowanie danych, wykrywanie problemów jakości, wykonywanie operacji czyszczenia, generowanie wykresów i eksport wyników.

Testy automatyczne uzupełniono testami ręcznymi interfejsu. Pozwoliło to sprawdzić nie tylko poprawność obliczeń, ale również działanie aplikacji z punktu widzenia użytkownika.