# Studio jakości i wizualizacji danych

## 1. Opis projektu

Studio jakości i wizualizacji danych to aplikacja desktopowa
umożliwiająca wczytywanie, analizowanie, czyszczenie oraz
wizualizowanie danych zapisanych w plikach CSV.

Program posiada interfejs graficzny wykonany w Tkinter/ttk.
Do przetwarzania danych wykorzystuje Pandas, a do tworzenia
wykresów Matplotlib i Seaborn.

Aplikacja pozwala porównywać dane przed i po czyszczeniu
oraz zapisuje historię wykonanych operacji.

## 2. Wymagania

- Python 3.14.3 (wersja wykorzystana podczas testów)
- pandas
- matplotlib
- seaborn
- tkinter (standardowo dostępny z Pythonem na Windows)

Projekt został przygotowany i przetestowany w systemie
Windows 11 przy użyciu Visual Studio Code.

## 3. Instalacja

Otwórz terminal w folderze projektu.

Zainstaluj wymagane biblioteki:

    python -m pip install -r requirements.txt

## 4. Uruchomienie aplikacji

Aby uruchomić interfejs graficzny, wpisz:

    python app_gui.py

Można również uruchomić przykładową analizę danych
w trybie konsolowym:

    python main.py

Tryb konsolowy wykorzystuje przykładowy zbiór California
Housing znajdujący się w folderze data.

## 5. Funkcje aplikacji

### 5.1. Wczytywanie danych

- Wczytywanie plików CSV.
- Obsługa separatorów: przecinek i średnik.
- Obsługa kodowania UTF-8 oraz Windows-1250.
- Obsługa pustych i niepoprawnych plików.
- Podgląd pierwszych 100 rekordów.

### 5.2. Profilowanie danych

- Liczba rekordów i kolumn.
- Typy danych.
- Statystyki opisowe.
- Liczba i procent brakujących wartości.
- Liczba pełnych duplikatów.
- Liczba unikalnych wartości w kolumnach.

### 5.3. Czyszczenie danych

- Usuwanie pełnych duplikatów.
- Usuwanie rekordów z brakującymi wartościami
  w wybranej kolumnie (moduł czyszczenia).
- Uzupełnianie braków medianą.
- Uzupełnianie braków dominantą.
- Wykrywanie wartości spoza określonego zakresu.
- Zamiana nieprawidłowych wartości na braki danych.
- Wykrywanie i oznaczanie wartości odstających metodą IQR.
- Przywracanie oryginalnych danych.

Dane oryginalne są przechowywane oddzielnie od danych
aktualnie przetwarzanych.

### 5.4. Wizualizacja

Aplikacja obsługuje cztery rodzaje wykresów:

- Histogram.
- Wykres punktowy (scatter plot).
- Wykres pudełkowy (box plot).
- Wykres słupkowy (bar plot).

Użytkownik może wybrać rodzaj wykresu, kolumny X i Y
oraz własny tytuł.

Wykres jest wyświetlany bezpośrednio w oknie aplikacji.

Program zawiera również funkcję obliczającą korelację
Pearsona pomiędzy dwiema kolumnami liczbowymi.

### 5.5. Historia operacji

Każda operacja zmieniająca dane jest zapisywana
w historii zawierającej:

- Datę i godzinę.
- Rodzaj operacji.
- Parametry operacji.
- Liczbę rekordów przed operacją.
- Liczbę rekordów po operacji.
- Liczbę rekordów objętych operacją.

### 5.6. Eksport wyników

Aplikacja umożliwia eksport:

- Oczyszczonych danych do CSV.
- Profilu danych przed czyszczeniem.
- Profilu danych po czyszczeniu.
- Historii operacji do CSV.
- Wykresów do PNG, PDF i SVG.

## 6. Struktura projektu

    Projekt 2/
    ├── data/
    ├── charts/
    ├── reports/
    ├── tests/
    │   ├── test_csv_loader.py
    │   ├── test_data.py
    │   ├── test_export.py
    │   ├── test_gui.py
    │   └── test_visualization.py
    ├── app_gui.py
    ├── csv_loader.py
    ├── data_cleaning.py
    ├── data_export.py
    ├── data_profile.py
    ├── data_visualization.py
    ├── main.py
    └── requirements.txt

## 7. Testowanie

Projekt wykorzystuje framework unittest.

Aby uruchomić wszystkie testy, należy wpisać:

    python -m unittest discover -s tests -v

Testy obejmują:

- Wczytywanie plików CSV.
- Profilowanie danych.
- Czyszczenie i przywracanie danych.
- Kontrolę zakresów.
- Wykrywanie wartości odstających.
- Tworzenie i eksport wykresów.
- Obsługę interfejsu Tkinter.
- Eksport danych i raportów.
- Obsługę niepoprawnych parametrów.

## 8. Dane testowe

W projekcie wykorzystano zbiór California Housing
z celowo wprowadzonymi problemami jakości danych.

Zbiór zawiera brakujące wartości, pełne duplikaty,
wartości nieprawidłowe oraz odstające.

Dodatkowe pliki CSV służą do testowania separatorów,
braków danych, błędnych wierszy i walidacji kolumn.

## 9. Znane ograniczenia

- Podgląd danych pokazuje maksymalnie 100 pierwszych rekordów.
- Program obsługuje pliki CSV.
- Automatyczne wykrywanie separatora może nie działać
  dla niektórych nietypowych lub uszkodzonych plików.
- Wartości odstające są oznaczane, a nie automatycznie
  usuwane, ponieważ nie zawsze oznaczają błąd.
- Przy niektórych wersjach Matplotlib i Seaborn może
  pojawić się ostrzeżenie MatplotlibDeprecationWarning.

## 10. Wykorzystane biblioteki i źródła

- Python – https://docs.python.org/3/
- Pandas – https://pandas.pydata.org/docs/
- Matplotlib – https://matplotlib.org/stable/
- Seaborn – https://seaborn.pydata.org/
- Tkinter – https://docs.python.org/3/library/tkinter.html
- unittest – https://docs.python.org/3/library/unittest.html

W trakcie realizacji wykorzystano również ChatGPT (OpenAI) jako narzędzie wspomagające analizę błędów, opracowanie testów i dokumentacji.

Kod został sprawdzony za pomocą testów automatycznych
oraz podczas ręcznego testowania aplikacji.