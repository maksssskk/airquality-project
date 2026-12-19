# Monitor jakości powietrza

Projekt zaliczeniowy z Programowania w języku Python (laboratorium).

**Temat:** 5.4 Monitor jakości powietrza z danych publicznych
**Poziom:** 5
**Autor:** Maksym Kot (23898)

## O projekcie

Aplikacja pobiera dane o jakości powietrza z publicznego API GIOŚ (Główny Inspektorat Ochrony Środowiska) i pokazuje je w prostym panelu webowym. Pobrane dane zapisuję w lokalnej bazie SQLite, żeby nie pytać API za każdym razem. Dane są czyszczone i analizowane w Pandas, a panel pokazuje najnowsze pomiary, wykresy w czasie i porównanie stacji.

Gdy API nie odpowiada, aplikacja nie przestaje działać: pokazuje ostatnie zapisane dane i informuje o tym żółtym komunikatem.

### Co potrafi aplikacja

- strona główna z najnowszymi pomiarami na wybranych stacjach (na start cztery stacje domyślne),
- strona stacji: wykres wybranego parametru (np. PM10), statystyki i tabela ostatnich pomiarów,
- porównanie kilku stacji na jednym wykresie,
- dodawanie stacji z listy wszystkich stacji w Polsce (wyszukiwanie po mieście lub nazwie) i usuwanie dodanych stacji; razem może być maksymalnie 8 aktywnych stacji, a stacji domyślnych nie można usunąć,
- komunikat „dane nieaktualne", gdy nie udało się odświeżyć danych,
- oznaczenie wartości powyżej poziomu odniesienia.

## Technologie

- Flask – panel webowy (szablony Jinja2, sesja użytkownika)
- SQLAlchemy + SQLite – zapis pobranych danych (cache)
- Pandas i NumPy – czyszczenie i analiza danych
- Matplotlib – wykresy
- requests – komunikacja z API
- pytest, pytest-cov, ruff – testy i kontrola kodu

## Wymagania

- Python 3.12 lub nowszy
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Git

## Uruchomienie

```bash
git clone https://github.com/maksssskk/airquality-project
cd airquality-project
uv sync                    # instalacja zależności
uv run monitor-powietrza   # uruchomienie aplikacji
```

Adres aplikacji (zwykle `http://127.0.0.1:5000`) pojawi się w terminalu. Program zapisuje dane w pliku `dane/cache.db` (katalog jest tworzony automatycznie), dlatego uruchamiam go z głównego katalogu projektu.

Pierwsze otwarcie strony głównej może trwać dłużej, bo aplikacja pobiera wtedy dane z API. Kolejne otwarcia są szybkie, bo dane są już w cache.

### Testy i kontrola kodu

```bash
uv run pytest                                                  # testy
uv run pytest --cov=monitor_powietrza --cov-report=term-missing   # testy z pokryciem
uv run ruff check                                              # kontrola kodu
```

## Strony aplikacji

| Adres | Opis |
| --- | --- |
| `/` | najnowsze pomiary na aktywnych stacjach |
| `/stacja/<id>` | szczegóły stacji: wykres, statystyki, ostatnie pomiary |
| `/porownanie` | porównanie wybranych stacji dla jednego parametru |
| `/stacje/dodaj` | lista stacji z wyszukiwarką; dodawanie stacji |

## Jak działa program

Dane przechodzą przez kilka warstw. Każda ma jedno zadanie i nie wie nic o warstwach powyżej:

```text
API GIOŚ → klient_api → cache (SQLite) → serwis → przetwarzanie (Pandas) → web (Flask)
```

- **Klient** pobiera dane, ponawia nieudane zapytania i zamienia JSON na obiekty z modelu.
- **Cache** zapisuje dane w SQLite. Nowy pomiar o tym samym czasie nadpisuje stary (upsert), więc nie ma duplikatów.
- **Serwis** decyduje, czy dane z cache są jeszcze świeże. Stacje i stanowiska odświeżam co 24 godziny, pomiary co godzinę. Gdy API nie działa, a w cache są starsze dane, serwis zwraca je z flagą `nieaktualne`.
- **Przetwarzanie** to czyste funkcje na tabelach Pandas.
- **Web** tylko wywołuje serwis i pokazuje wyniki.

## Struktura projektu

```text
monitor-powietrza/
├── pyproject.toml
├── README.md
├── LICENSE
├── docs/
│   └── rozmowy-z-ai.md      # zapis rozmów z asystentem AI
├── src/
│   └── monitor_powietrza/
│       ├── __init__.py          # funkcja main() – uruchomienie aplikacji
│       ├── model.py             # klasy domeny
│       ├── wyjatki.py           # własne wyjątki
│       ├── klient_api.py        # pobieranie danych z API i parsowanie
│       ├── cache.py             # modele SQLAlchemy, zapis do SQLite
│       ├── serwis.py            # logika: świeżość danych, lista stacji
│       ├── przetwarzanie.py     # czyszczenie i analiza (Pandas, NumPy)
│       ├── wybor_stacji.py      # zasady listy aktywnych stacji
│       └── web/
│           ├── __init__.py      # aplikacja Flask (create_app) i widoki
│           ├── wykresy.py       # wykresy Matplotlib
│           └── templates/       # szablony HTML
└── tests/
    ├── conftest.py
    ├── dane/                    # przykładowe odpowiedzi API do testów
    ├── test_model.py
    ├── test_klient_api.py
    ├── test_klient_http.py
    ├── test_cache.py
    ├── test_serwis.py
    ├── test_przetwarzanie.py
    ├── test_wybor_stacji.py
    └── test_web.py
```

## Model domeny

| Klasa | Opis |
| --- | --- |
| `Stacja` | stacja pomiarowa: id, nazwa, miasto, lista stanowisk |
| `Stanowisko` | stanowisko na stacji: id, mierzony parametr (np. PM10), jednostka |
| `Pomiar` | pojedynczy wynik: stanowisko, czas, wartość (może być pusta) |
| `Norma` | poziom odniesienia dla parametru i sprawdzenie, czy wartość go przekracza |
| `Wynik` (w `serwis.py`) | dane razem z flagą `nieaktualne` |

Jedna stacja może mieć kilka stanowisk tego samego parametru (np. dwa stanowiska PM10). Metoda `Stacja.stanowiska_dla(parametr)` zwraca wszystkie.

## Własne wyjątki

Wszystkie dziedziczą po jednej klasie bazowej, więc w razie potrzeby można je złapać razem.

- `BladMonitoraPowietrza` – klasa bazowa
  - `BladSieci` – problem z połączeniem: brak sieci, przekroczony czas oczekiwania albo błąd serwera (5xx) po wszystkich próbach
  - `BladOdpowiedziApi` – niepoprawna odpowiedź API: zły format, brakujące pole albo błąd zapytania (4xx)
  - `BrakDanychPomiarowych` – brak stacji, stanowiska lub parametru
  - `BladCache` – błąd bazy SQLite
  - `BladListyStacji` – złamanie zasad listy stacji (przekroczony limit 8 stacji, próba usunięcia stacji domyślnej)

W aplikacji webowej: `BrakDanychPomiarowych` pokazuje stronę 404, a `BladSieci` i `BladOdpowiedziApi` stronę 503 (jeśli nie ma żadnych zapisanych danych).

## Konfiguracja i decyzje

- **Stacje domyślne** to lista `STACJE` w `serwis.py` (m.in. Lublin, Myślenice, Szlichtyngowa, Nowiny). Limit stacji to stała `MAX_STACJI` (8).
- **Lista dodanych stacji** jest przechowywana w sesji Flask (cookie w przeglądarce), więc każda przeglądarka ma własną listę. Sesja jest podpisywana kluczem `SECRET_KEY`. Jeśli go nie ustawię, klucz jest losowy przy każdym starcie i po restarcie lista dodanych stacji znika.
- **Czas pomiarów** jest czasem lokalnym, bez strefy czasowej (tak zwraca API).
- **Jednostki:** API podaje wszystkie wartości w µg/m³.
- **Czyszczenie danych:** usuwam duplikaty, zamieniam wartości ujemne na braki, uzupełniam brakujące godziny pustymi wierszami, a wartości odstające (metoda IQR) tylko oznaczam, nie usuwam.

### Ograniczenia

- Wartości z `NORMY` traktuję jako **poziomy odniesienia**: aplikacja porównuje z nimi ostatni pomiar godzinowy. To nie jest formalna ocena przekroczenia normy, bo część norm (np. dla PM10) dotyczy średniej dobowej.
- Dane z API nie są na bieżąco weryfikowane i mogą się zmienić później.
- Formularze nie mają ochrony CSRF (to projekt lokalny, edukacyjny).
- Metoda IQR może oznaczyć prawdziwy epizod smogowy jako wartość odstającą.

## Źródło danych

Główny Inspektorat Ochrony Środowiska (GIOŚ), API portalu „Jakość Powietrza": https://powietrze.gios.gov.pl/pjp/content/api

Zgodnie z warunkami korzystania z API źródło danych jest podane także w stopce strony.

## Licencja

Zobacz plik `LICENSE`.

## Wykorzystanie sztucznej inteligencji

Przy tym projekcie korzystałem z asystentów AI: głównie z Claude, pomocniczo z Gemini. Traktowałem AI jak korepetytora, nie jak generator gotowego programu.

Z pomocą AI:

- **zbudowałem plan projektu**: podział na warstwy (klient, cache, serwis, przetwarzanie, web) i kolejność prac,
- **dostawałem opisy kolejnych kroków**: co ma robić dany moduł, jakie decyzje trzeba podjąć i jakie testy napisać,
- **sprawdzałem swój kod**: Claude wskazywał błędy i słabe miejsca (np. testy, które nie wykrywały błędu, niewłaściwa kolejność obsługi wyjątków, błąd w indeksach Pandas) i podpowiadał, jak je poprawić,
- **wyjaśniałem sobie pojęcia**: m.in. upsert, `monkeypatch` w pytest, TTL cache, sesja we Flasku, 
- **sprawdziłem dokumentację API GIOŚ**: ustaliłem, że stare adresy zostały wycofane i trzeba używać wersji `v1`.

Kod i testy wpisywałem i poprawiałem sam, na podstawie podpowiedzi i instrukcji. Część instrukcji była dość szczegółowa, a część tylko ogólna (np. Pandas pisałem głównie samodzielnie). Starałem się rozumieć każdy fragment kodu, żeby umieć go wyjaśnić.

Skrócony, przetłumaczony na polski zapis rozmów z Claude znajduje się w pliku docs/rozmowy-z-ai.md.
